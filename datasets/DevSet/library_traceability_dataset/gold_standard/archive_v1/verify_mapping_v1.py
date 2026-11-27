import ast
import json
import sys
from pathlib import Path

DATASET_ROOT = Path(__file__).resolve().parent.parent.parent  # archived: lives in gold_standard/archive_v1/


def node_name(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return node.name
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        return node.targets[0].id
    return None


def nodes_starting_at(tree, line):
    return [n for n in ast.walk(tree) if isinstance(n, ast.stmt) and n.lineno == line]


def check_entry(req_id, entry, code_root, errors):
    path = code_root / entry["path"]
    if not path.exists():
        errors.append(f"{req_id}: missing file {entry['path']}")
        return
    if entry["path"] != f"{entry['folder']}/{entry['file']}":
        errors.append(f"{req_id}: folder/file do not match path {entry['path']}")
    source = path.read_text()
    lines = source.splitlines()
    start, end = entry["start_line"], entry["end_line"]
    if not 1 <= start <= end <= len(lines):
        errors.append(f"{req_id}: line range {start}-{end} out of bounds in {entry['path']}")
        return
    if lines[start - 1].strip() != entry["anchor_text"]:
        errors.append(f"{req_id}: line {start} of {entry['path']} is '{lines[start - 1].strip()}'")
    candidates = nodes_starting_at(ast.parse(source), start)
    if not any(n.end_lineno == end for n in candidates):
        errors.append(f"{req_id}: no statement spans {start}-{end} in {entry['path']}")
    if entry["element_type"] in ("class", "method", "function", "constant"):
        expected = entry["symbol"].split(".")[-1]
        if not any(node_name(n) == expected and n.end_lineno == end for n in candidates):
            errors.append(f"{req_id}: {entry['symbol']} not found at {start}-{end} in {entry['path']}")


def check_coverage(code_root, mapped):
    uncovered = []
    for path in sorted(code_root.rglob("*.py")):
        rel = path.relative_to(code_root).as_posix()
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                if ast.get_docstring(node) is not None:
                    uncovered.append(f"docstring present: {rel}:{node.lineno} {node.name}")
                if (rel, node.lineno) not in mapped:
                    uncovered.append(f"not mapped: {rel}:{node.lineno} {node.name}")
    return uncovered


def main():
    gold = json.loads((DATASET_ROOT / "gold_standard" / "archive_v1" / "gold_standard_mapping.json").read_text())
    code_root = DATASET_ROOT / gold["code_root"]
    errors, mapped, count = [], set(), 0
    for req in gold["requirements"]:
        for entry in req["mappings"]:
            check_entry(req["requirement_id"], entry, code_root, errors)
            mapped.add((entry["path"], entry["start_line"]))
            count += 1
    errors.extend(check_coverage(code_root, mapped))
    for error in errors:
        print("FAIL", error)
    print(f"Checked {count} mappings across {len(gold['requirements'])} requirements: "
          f"{'OK' if not errors else str(len(errors)) + ' problem(s)'}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
