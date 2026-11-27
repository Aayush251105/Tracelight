"""
Verify gold_standard_mapping.json (format v2, see GOLD_FORMAT_v2.md) against the
code and the SRS.

    python gold_standard/verify_mapping.py                      # all checks
    python gold_standard/verify_mapping.py --docagent ../DocAgent   # also compare with DocAgent's parser
    python gold_standard/verify_mapping.py --export-csv         # regenerate gold_standard_mapping.csv

Components are derived with DocAgent's rules (classes, top-level functions, and
methods defined directly in a class body; IDs are module paths relative to
code_root).  --docagent additionally runs DocAgent's own DependencyParser and
fails if the two disagree.
"""

import argparse
import ast
import csv
import json
import re
import sys
from pathlib import Path

DATASET_ROOT = Path(__file__).resolve().parent.parent
GOLD_PATH = DATASET_ROOT / "gold_standard" / "gold_standard_mapping.json"
CSV_PATH = DATASET_ROOT / "gold_standard" / "gold_standard_mapping.csv"

STATUSES = {"implemented", "partial", "not_implemented", "cross_cutting"}
VERDICTS = {"supported", "not_supported", "not_implemented"}
RELEVANCE = {"primary", "supporting"}
COMPONENT_TYPES = {"class", "function", "method"}


# ---------------------------------------------------------------------------
# Code model
# ---------------------------------------------------------------------------


def derive_components(code_root):
    """{component_id: (type, path, start, end)} using DocAgent's component rules."""
    out = {}
    for path in sorted(code_root.rglob("*.py")):
        rel = path.relative_to(code_root).as_posix()
        module = rel[:-3].replace("/", ".")
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[f"{module}.{node.name}"] = ("function", rel, node.lineno, node.end_lineno)
            elif isinstance(node, ast.ClassDef):
                out[f"{module}.{node.name}"] = ("class", rel, node.lineno, node.end_lineno)
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        out[f"{module}.{node.name}.{item.name}"] = (
                            "method", rel, item.lineno, item.end_lineno)
    return out


def docagent_components(docagent_root, code_root):
    sys.path.insert(0, str(docagent_root))
    from src.dependency_analyzer import DependencyParser  # noqa: E402

    parser = DependencyParser(str(code_root))
    parser.parse_repository()
    return {
        cid: (c.component_type, Path(c.relative_path).as_posix(), c.start_line, c.end_line)
        for cid, c in parser.components.items()
    }


class SourceCache:
    def __init__(self, code_root):
        self.code_root = code_root
        self._lines, self._trees = {}, {}

    def lines(self, rel):
        if rel not in self._lines:
            self._lines[rel] = (self.code_root / rel).read_text(encoding="utf-8").splitlines()
        return self._lines[rel]

    def tree(self, rel):
        if rel not in self._trees:
            self._trees[rel] = ast.parse((self.code_root / rel).read_text(encoding="utf-8"))
        return self._trees[rel]


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def check_span(where, item, src, errors):
    """File exists, range in bounds, anchor matches the start line."""
    rel = item["path"]
    if not (src.code_root / rel).is_file():
        errors.append(f"{where}: missing file {rel}")
        return False
    lines = src.lines(rel)
    start, end = item["start_line"], item["end_line"]
    if not 1 <= start <= end <= len(lines):
        errors.append(f"{where}: line range {start}-{end} out of bounds in {rel}")
        return False
    if "anchor_text" in item and lines[start - 1].strip() != item["anchor_text"]:
        errors.append(f"{where}: line {start} of {rel} is {lines[start - 1].strip()!r}, "
                      f"anchor says {item['anchor_text']!r}")
    return True


def check_link(rid, link, comps, src, errors):
    where = f"{rid} -> {link.get('component_id')}"
    if link.get("relevance") not in RELEVANCE:
        errors.append(f"{where}: relevance {link.get('relevance')!r} not in {sorted(RELEVANCE)}")
    if link.get("component_type") not in COMPONENT_TYPES:
        errors.append(f"{where}: component_type {link.get('component_type')!r} is not a DocAgent type")
    if not check_span(where, link, src, errors):
        return
    actual = comps.get(link["component_id"])
    expected = (link["component_type"], link["path"], link["start_line"], link["end_line"])
    if actual is None:
        errors.append(f"{where}: no such component")
    elif actual != expected:
        errors.append(f"{where}: component is {actual}, gold says {expected}")

    for ev in link.get("evidence", []):
        ewhere = f"{where} evidence {ev.get('kind')}@{ev.get('start_line')}"
        if not check_span(ewhere, ev, src, errors):
            continue
        if ev["kind"] == "block":
            if ev["path"] != link["path"] or not (
                    link["start_line"] <= ev["start_line"] <= ev["end_line"] <= link["end_line"]):
                errors.append(f"{ewhere}: block is outside its component")
        elif ev["kind"] == "constant":
            tree = src.tree(ev["path"])
            defined = any(
                isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == ev.get("symbol")
                and n.lineno == ev["start_line"] and n.end_lineno == ev["end_line"]
                for n in tree.body)
            if not defined:
                errors.append(f"{ewhere}: constant {ev.get('symbol')!r} not defined at that range")
            used = link["path"] == ev["path"] and any(
                isinstance(n, ast.Name) and n.id == ev.get("symbol")
                and link["start_line"] <= n.lineno <= link["end_line"]
                for n in ast.walk(src.tree(link["path"])))
            if not used:
                errors.append(f"{ewhere}: constant {ev.get('symbol')!r} is not used inside the component")
        else:
            errors.append(f"{ewhere}: unknown evidence kind")


def check_requirement(req, comps, src, errors):
    rid = req["requirement_id"]
    status, links, claims = req.get("status"), req.get("links", []), req.get("claims", [])
    if status not in STATUSES:
        errors.append(f"{rid}: status {status!r} not in {sorted(STATUSES)}")

    # 3. status agrees with links
    if status in ("implemented", "partial") and not any(l["relevance"] == "primary" for l in links):
        errors.append(f"{rid}: {status} requirement has no primary link")
    if status in ("not_implemented", "cross_cutting") and links:
        errors.append(f"{rid}: {status} requirement must have no links")
    ids = [l["component_id"] for l in links]
    if len(ids) != len(set(ids)):
        errors.append(f"{rid}: duplicate links")

    # 1, 2. links and evidence
    for link in links:
        check_link(rid, link, comps, src, errors)

    # 4. claims
    allowed = [(l["path"], l["start_line"], l["end_line"]) for l in links]
    allowed += [(e["path"], e["start_line"], e["end_line"])
                for l in links for e in l.get("evidence", []) if e["kind"] == "constant"]
    for c in claims:
        cwhere = f"{c.get('claim_id')}"
        if not c.get("claim_id", "").startswith(rid + "."):
            errors.append(f"{rid}: claim id {c.get('claim_id')!r} does not belong to it")
        if c.get("verdict") not in VERDICTS:
            errors.append(f"{cwhere}: verdict {c.get('verdict')!r} not in {sorted(VERDICTS)}")
        if c.get("verdict") == "not_implemented" and c.get("evidence"):
            errors.append(f"{cwhere}: not_implemented claims carry no evidence")
        if c.get("verdict") in ("supported", "not_supported") and not c.get("evidence"):
            errors.append(f"{cwhere}: {c['verdict']} claim needs evidence")
        for ev in c.get("evidence", []):
            if not check_span(f"{cwhere} evidence", ev, src, errors):
                continue
            if not any(p == ev["path"] and s <= ev["start_line"] <= ev["end_line"] <= e
                       for p, s, e in allowed):
                errors.append(f"{cwhere}: evidence {ev['path']}:{ev['start_line']}-{ev['end_line']} "
                              f"is outside every linked component and constant")
    verdicts = {c.get("verdict") for c in claims}
    if status == "implemented" and verdicts - {"supported"}:
        errors.append(f"{rid}: implemented but has claims that are not supported")
    if status == "partial" and (verdicts <= {"supported"} or "supported" not in verdicts):
        errors.append(f"{rid}: partial needs both supported and unsupported claims")
    if status == "not_implemented" and verdicts - {"not_implemented"}:
        errors.append(f"{rid}: not_implemented but has claims with other verdicts")

    for d in req.get("distractors", []):
        if d not in comps:
            errors.append(f"{rid}: distractor {d!r} is not a component")
        if d in ids:
            errors.append(f"{rid}: distractor {d!r} is also linked")


def srs_requirements(srs_md):
    """{requirement_id: body text} parsed from the SRS markdown."""
    md = srs_md.read_text(encoding="utf-8")
    out = {}
    for block in re.split(r"\n(?=\*\*(?:FR|NFR)-\d{3} — )", md)[1:]:
        head, _, body = block.partition("\n")
        rid = re.match(r"\*\*((?:FR|NFR)-\d{3})", head).group(1)
        out[rid] = body.split("\n---")[0].split("\n## ")[0].split("\n### ")[0].strip()
    return out


def norm(text):
    return " ".join(text.split())


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------


def export_csv(gold):
    fields = ["requirement_id", "title", "status", "component_id", "component_type",
              "relevance", "path", "start_line", "end_line", "evidence"]
    with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for req in gold["requirements"]:
            base = {"requirement_id": req["requirement_id"], "title": req["title"],
                    "status": req["status"]}
            if not req["links"]:
                writer.writerow(base)
            for link in req["links"]:
                ev = "; ".join(
                    f"{e['kind']}:{e.get('symbol', '')}@{e['start_line']}-{e['end_line']}".replace(":@", ":")
                    for e in link["evidence"])
                writer.writerow({**base, **{k: link[k] for k in fields[3:9]}, "evidence": ev})
    print(f"Wrote {CSV_PATH.relative_to(DATASET_ROOT)} (generated from the JSON; do not edit by hand)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docagent", type=Path, help="DocAgent checkout; compare components with its parser")
    ap.add_argument("--export-csv", action="store_true", help="regenerate the CSV view after checking")
    args = ap.parse_args()

    gold = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
    errors = []
    if gold.get("schema_version") != "2.0":
        errors.append(f"schema_version is {gold.get('schema_version')!r}, expected '2.0'")
    code_root = DATASET_ROOT / gold["code_root"]
    src = SourceCache(code_root)
    comps = derive_components(code_root)

    if args.docagent:
        da = docagent_components(args.docagent.resolve(), code_root)
        if da != comps:
            for cid in sorted(set(da) | set(comps)):
                if da.get(cid) != comps.get(cid):
                    errors.append(f"DocAgent disagrees on {cid}: docagent={da.get(cid)} derived={comps.get(cid)}")
        else:
            print(f"DocAgent parser agrees: {len(da)} components")

    reqs = gold["requirements"]
    gold_ids = [r["requirement_id"] for r in reqs]
    if len(gold_ids) != len(set(gold_ids)):
        errors.append("duplicate requirement IDs in gold")
    for req in reqs:
        check_requirement(req, comps, src, errors)

    # 5. requirement text matches the SRS
    srs = srs_requirements(DATASET_ROOT / "srs" / "SRS_Library_Management_System.md")
    if set(srs) != set(gold_ids):
        errors.append(f"SRS/gold requirement sets differ: only in SRS {sorted(set(srs) - set(gold_ids))}, "
                      f"only in gold {sorted(set(gold_ids) - set(srs))}")
    for req in reqs:
        if req["requirement_id"] in srs and norm(req["text"]) != norm(srs[req["requirement_id"]]):
            errors.append(f"{req['requirement_id']}: text differs from the SRS")

    # 6. component-level coverage, and the codebase must stay docstring-free
    linked = {l["component_id"] for r in reqs for l in r["links"]}
    for cid in sorted(set(comps) - linked):
        errors.append(f"component not linked to any requirement: {cid}")
    for path in sorted(code_root.rglob("*.py")):
        for node in ast.walk(src.tree(path.relative_to(code_root).as_posix())):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                    and ast.get_docstring(node) is not None:
                errors.append(f"docstring present: {path.relative_to(code_root).as_posix()}:{node.lineno}")

    for error in errors:
        print("FAIL", error)
    n_links = sum(len(r["links"]) for r in reqs)
    n_claims = sum(len(r.get("claims", [])) for r in reqs)
    print(f"Checked {len(reqs)} requirements, {n_links} links, {n_claims} claims, "
          f"{len(comps)} components: {'OK' if not errors else str(len(errors)) + ' problem(s)'}")
    if args.export_csv and not errors:
        export_csv(gold)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
