"""
Figures for the paper "AI Agents for Requirements-to-Code Traceability".

Every number is read from the result files; nothing is typed in by hand:
  TraceabilityApp/final_tests/v1/results/<project>/per_requirement.csv, eval_search.json
  TraceabilityApp/final_tests/v1/runs.json                          (stage minutes)
  TraceabilityApp/final_tests/exp_verifier/results/summary.json     (verifier experiment)
  TraceabilityApp/final_tests/exp_verifier/results/14b-strict/<project>/per_requirement.csv
  TraceabilityApp/benchmark/results/verifier/objective/objective.json (model benchmark)

    python paper/figures/make_figures.py          # needs matplotlib >= 3.7 and numpy

Writes fig_*.pdf (vector, for LaTeX) and fig_*.png (300 dpi, for preview) next to this file,
plus figure_data.json with every plotted value, so the paper text can be checked against it.

Sizes follow the IEEE two-column template: one column = 3.5 in, full width = 7.16 in.
Colours are the Okabe-Ito colour-blind-safe palette; verdicts keep the same colour everywhere,
and every bar or cell is also labelled with its number, so the figures read in greyscale too.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
WS = next(p for p in [HERE, *HERE.parents] if (p / "TraceabilityApp").is_dir())
V1 = WS / "TraceabilityApp" / "final_tests" / "v1"
EXP = WS / "TraceabilityApp" / "final_tests" / "exp_verifier"
BENCH = WS / "TraceabilityApp" / "benchmark" / "results" / "verifier" / "objective" / "objective.json"

PAIRS = ["Travel-Agency-Automation-System", "Books-Recommender-System", "Virtual-clinic", "ProClinic"]
SHORT = {"Travel-Agency-Automation-System": "Travel-Agency", "Books-Recommender-System": "Books-Recommender",
         "Virtual-clinic": "Virtual-clinic", "ProClinic": "ProClinic"}

ONE, FULL = 3.5, 7.16                         # IEEE column widths (inches)
C = {"ok": "#009E73", "part": "#E69F00", "bad": "#D55E00", "undec": "#9E9E9E", "blue": "#0072B2",
     "sky": "#56B4E9", "purple": "#CC79A7", "yellow": "#F0E442", "black": "#000000", "grid": "#E5E5E5"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})
DATA: dict = {}


# --------------------------------------------------------------------------- data

def rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def v1_rows(pair: str) -> list[dict]:
    return rows(V1 / "results" / pair / "per_requirement.csv")


def exp_rows(config: str, pair: str) -> list[dict]:
    return rows(EXP / "results" / config / pair / "per_requirement.csv")


def truthy(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes")


VERDICT_GROUP = {"supported": "Supported", "partially_supported": "Partially supported",
                 "not_supported_by_candidate": "Not supported", "not_found": "Not supported",
                 "insufficient_evidence": "Undecided", "unverified": "Undecided", "needs_review": "Undecided"}
PRED_COLS = ["Supported", "Partially supported", "Not supported", "Undecided"]
GOLD_ROWS = [("implemented", "Implemented"), ("partial", "Partial"), ("not_implemented", "Not implemented")]


def save(fig, name: str) -> None:
    fig.savefig(HERE / f"{name}.pdf")
    fig.savefig(HERE / f"{name}.png", dpi=300)
    plt.close(fig)
    print("wrote", name)



# --------------------------------------------------------------------------- Fig. 1 architecture

def fig_architecture() -> None:
    fig, ax = plt.subplots(figsize=(FULL, 3.0))
    ax.set_xlim(0, 7.16)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    styles = {
        "data": ("#F2F2F2", "#7F7F7F"),
        "llm": ("#FCE9D2", C["part"]),
        "det": ("#DCEBF7", C["blue"]),
        "human": ("#DDF1E8", C["ok"]),
        "store": ("#EDE3F0", C["purple"]),
    }

    def box(x, y, w, h, title, sub, kind):
        face, edge = styles[kind]
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=face, ec=edge, lw=1.0))
        ax.text(x + w / 2, y + h / 2 + (0.1 if sub else 0), title, ha="center", va="center",
                fontsize=6.9, fontweight="bold")
        if sub:
            ax.text(x + w / 2, y + h / 2 - 0.13, sub, ha="center", va="center", fontsize=5.9, color="#333333",
                    linespacing=1.15)
        return (x, y, w, h)

    def arrow(p, q, rad=0.0, label=None):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=8, lw=0.9, color="#444444",
                                     connectionstyle=f"arc3,rad={rad}", shrinkA=1, shrinkB=1))
        if label:
            ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.07, label, ha="center", fontsize=5.6, color="#444444")

    def right(b):
        return (b[0] + b[2], b[1] + b[3] / 2)

    def left(b):
        return (b[0], b[1] + b[3] / 2)

    ya, yb, h = 2.05, 0.95, 0.75
    srs = box(0.05, ya, 1.15, h, "SRS document", ".pdf · .docx\n.md · .txt", "data")
    repo = box(0.05, yb, 1.15, h, "Python\nrepository", "", "data")
    ax.text(0.05 + 1.15 / 2, yb + 0.11, "folder · ZIP · Git URL", ha="center", fontsize=5.9, color="#333333")
    srs_agent = box(1.42, ya, 1.32, h, "SRS Agent", "segment → detect →\nLLM judge → LLM extract", "llm")
    docagent = box(1.42, yb, 1.32, h, "DocAgent", "reader · searcher ·\nwriter · verifier", "llm")
    review = box(2.96, ya, 1.12, h, "Human review", "keep · edit ·\nmerge · discard", "human")
    graph = box(2.96, yb, 1.12, h, "Code graph", "components, calls,\ndocstrings", "det")
    store = box(4.3, yb, 0.82, ya + h - yb, "PostgreSQL\n+ pgvector", "", "store")
    x4, w4, h4 = 5.4, 1.72, 0.52
    search = box(x4, 2.33, w4, h4, "Hybrid search", "6 channels, RRF fusion", "det")
    mapping = box(x4, 1.62, w4, h4, "Mapping", "direct + supporting links", "det")
    verifier = box(x4, 0.91, w4, h4, "Verifier agent", "claims → verdicts → quote check", "llm")
    results = box(x4, 0.2, w4, h4, "Results UI + report", "verdicts, cited lines, overrides", "human")

    arrow(right(srs), left(srs_agent))
    arrow(right(repo), left(docagent))
    arrow(right(srs_agent), left(review))
    arrow(right(docagent), left(graph))
    arrow(right(review), (store[0], ya + h / 2))
    arrow(right(graph), (store[0], yb + h / 2))
    arrow((store[0] + store[2], ya + h - 0.12), (x4, 2.33 + h4 / 2))
    for a, b in ((search, mapping), (mapping, verifier), (verifier, results)):
        arrow((a[0] + w4 / 2, a[1]), (b[0] + w4 / 2, b[1] + h4))

    ax.text(0.05, 2.9, "Lane B: specification", fontsize=6.4, color="#555555", style="italic")
    ax.text(0.05, 1.8, "Lane A: code", fontsize=6.4, color="#555555", style="italic")
    handles = [Patch(fc=styles[k][0], ec=styles[k][1], label=l) for k, l in
               (("llm", "LLM agent (local, Ollama)"), ("det", "Deterministic stage (no LLM)"),
                ("human", "Human in the loop"), ("store", "Storage"), ("data", "Input"))]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.02), ncol=3, frameon=False,
              fontsize=6.3, handlelength=1.3, columnspacing=1.0)
    save(fig, "fig_architecture")


# --------------------------------------------------------------------------- Fig. funnel

def fig_funnel() -> None:
    """Where correct links are lost: implemented + partial requirements that have gold primary code."""
    v1 = [r for p in PAIRS for r in v1_rows(p)]
    exp = {(r["pair"], r["requirement_id"]): r for p in PAIRS for r in exp_rows("14b-strict", p)}
    base = [r for r in v1 if r["gold_status"] in ("implemented", "partial") and int(r["n_gold_primary"] or 0) > 0]
    steps = [
        ("In the gold standard\n(implemented or partial, with code)", len(base)),
        ("Extracted by the SRS Agent", sum(r["match_how"] != "unmatched" for r in base)),
        ("Gold code among the\ntop-10 search candidates", sum(bool(r["first_primary_rank"]) for r in base)),
        ("Gold code mapped\n(shown to the verifier)", sum(truthy(r["primary_in_mapping"]) for r in base)),
        ("Correct verdict, 7B verifier", sum(truthy(r["primary_in_mapping"]) and truthy(r["correct"]) for r in base)),
        ("Correct verdict, 14B verifier",
         sum(truthy(r["primary_in_mapping"]) and truthy(exp[(r["pair"], r["requirement_id"])]["correct"]) for r in base)),
    ]
    DATA["funnel"] = steps
    fig, ax = plt.subplots(figsize=(ONE, 2.35))
    labels = [s[0] for s in steps][::-1]
    vals = [s[1] for s in steps][::-1]
    colors = [C["ok"], "#9E9E9E", C["blue"], C["blue"], C["blue"], "#4D4D4D"]   # bottom (14B) to top (gold)
    bars = ax.barh(range(len(vals)), vals, color=colors, height=0.62)
    n0 = steps[0][1]
    for b, v in zip(bars, vals):
        ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{v}  ({100 * v / n0:.0f}%)",
                va="center", fontsize=6.6)
    ax.set_yticks(range(len(vals)), labels, fontsize=6.4)
    ax.set_xlim(0, n0 * 1.32)
    ax.set_xlabel("Requirements (4 projects pooled)")
    ax.xaxis.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    save(fig, "fig_funnel")


# --------------------------------------------------------------------------- Fig. search channels

def fig_search_channels() -> None:
    chans = [("code_lexical", "Code, lexical"), ("code_vector", "Code, dense"), ("code_hybrid", "Code, both"),
             ("doc_hybrid", "Docstrings, both"), ("all_hybrid", "All channels (used)")]
    colors = ["#A6CEE3", "#6BAED6", C["blue"], C["part"], "#333333"]
    vals = {}
    for p in PAIRS:
        ch = json.loads((V1 / "results" / p / "eval_search.json").read_text())["channels"]
        vals[p] = [ch[k]["mrr"] for k, _ in chans]
    DATA["search_mrr_by_channel"] = {SHORT[p]: dict(zip([k for k, _ in chans], v)) for p, v in vals.items()}
    comps = {p: json.loads((V1 / "runs.json").read_text())["pairs"][p].get("python_components") for p in PAIRS}
    fig, ax = plt.subplots(figsize=(FULL, 2.2))
    x = np.arange(len(PAIRS))
    w = 0.16
    for i, ((_, lab), col) in enumerate(zip(chans, colors)):
        bars = ax.bar(x + (i - 2) * w, [vals[p][i] for p in PAIRS], w, label=lab, color=col,
                      edgecolor="white", lw=0.4, hatch="////" if i == 4 else None)
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.012, f"{b.get_height():.2f}",
                    ha="center", va="bottom", fontsize=5.8)
    ax.set_xticks(x, [f"{SHORT[p]}\n({comps[p]} components)" for p in PAIRS])
    ax.set_ylabel("MRR of the first\ngold component")
    ax.set_ylim(0, 0.88)
    ax.yaxis.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=5, loc="lower center", frameon=False, bbox_to_anchor=(0.5, 1.0))
    save(fig, "fig_search_channels")


# --------------------------------------------------------------------------- Fig. confusion matrices

def confusion(rs: list[dict]) -> np.ndarray:
    m = np.zeros((3, 4), dtype=int)
    for r in rs:
        gi = [g for g, _ in GOLD_ROWS].index(r["gold_status"]) if r["gold_status"] in dict(GOLD_ROWS) else None
        if gi is None:
            continue
        m[gi, PRED_COLS.index(VERDICT_GROUP.get(r["predicted"], "Undecided"))] += 1
    return m


def fig_confusion() -> None:
    v1 = confusion([r for p in PAIRS for r in v1_rows(p)])
    x14 = confusion([r for p in PAIRS for r in exp_rows("14b-strict", p)])
    DATA["confusion_v1_7b"] = v1.tolist()
    DATA["confusion_14b_strict"] = x14.tolist()
    fig, axes = plt.subplots(1, 2, figsize=(FULL, 2.05), sharey=True)
    expected = {0: 0, 1: 1, 2: 2}                     # gold row -> correct column
    for ax, m, title in ((axes[0], v1, "(a) qwen2.5-coder:7b (V1)"), (axes[1], x14, "(b) qwen2.5-coder:14b (selected)")):
        share = m / m.sum(axis=1, keepdims=True)
        ax.imshow(share, cmap="Greys", vmin=0, vmax=1.25, aspect="auto")
        for i in range(3):
            for j in range(4):
                txt_col = "white" if share[i, j] > 0.62 else "black"
                ax.text(j, i, f"{m[i, j]}\n({100 * share[i, j]:.0f}%)", ha="center", va="center", fontsize=6.6,
                        color=txt_col, fontweight="bold" if j == expected[i] else "normal")
            ax.add_patch(Rectangle((expected[i] - 0.5, i - 0.5), 1, 1, fill=False, ec=C["ok"], lw=1.8))
        ax.set_xticks(range(4), ["Supported", "Partially\nsupported", "Not supported\nor not found", "Undecided*"],
                      fontsize=6.3)
        ax.set_yticks(range(3), [f"{l} (n={m[i].sum()})" for i, (_, l) in enumerate(GOLD_ROWS)])
        ax.set_title(title, pad=4)
        ax.set_xlabel("Predicted verdict")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_ylabel("Gold status")
    fig.text(0.5, -0.2, "Green boxes mark the correct cell. Shading = share of the row. *Undecided = insufficient "
             "evidence, or the requirement was not extracted.", ha="center", fontsize=6.2, color="#444444")
    save(fig, "fig_confusion")


# --------------------------------------------------------------------------- Fig. error attribution

def fig_errors() -> None:
    cats = [("extraction miss", "Extraction miss", C["purple"]), ("gold has no links", "Gold has no links", "#BDBDBD"),
            ("retrieval miss", "Retrieval miss", C["sky"]), ("mapping miss", "Mapping miss", C["blue"]),
            ("verifier error", "Verifier error", C["bad"])]
    counts = {p: Counter(r["error_label"] for r in v1_rows(p) if r.get("error_label")) for p in PAIRS}
    labels = PAIRS + ["All"]
    counts["All"] = sum(counts.values(), Counter())
    DATA["errors_v1"] = {SHORT.get(k, k): dict(v) for k, v in counts.items()}
    fig, ax = plt.subplots(figsize=(ONE, 2.0))
    y = np.arange(len(labels))[::-1]
    left = np.zeros(len(labels))
    for key, lab, col in cats:
        v = np.array([counts[p][key] for p in labels], dtype=float)
        bars = ax.barh(y, v, left=left, color=col, label=lab, height=0.6, edgecolor="white", lw=0.5)
        for b, n in zip(bars, v):
            if n >= 3:
                ax.text(b.get_x() + b.get_width() / 2, b.get_y() + b.get_height() / 2, f"{int(n)}", ha="center",
                        va="center", fontsize=6.0, color="white" if col in (C["blue"], C["bad"], C["purple"]) else "black")
        left += v
    for yy, tot in zip(y, left):
        ax.text(tot + 0.8, yy, f"{int(tot)}", va="center", fontsize=6.4, fontweight="bold")
    ax.set_yticks(y, [SHORT.get(l, "All projects") for l in labels])
    ax.set_xlabel("Wrong verdicts (earliest stage that failed)")
    ax.set_xlim(0, left.max() * 1.12)
    ax.xaxis.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.45, 1.0), frameon=False, fontsize=6.2,
              handlelength=1.2, columnspacing=0.8)
    save(fig, "fig_errors")


# --------------------------------------------------------------------------- Fig. runtime

def fig_runtime() -> None:
    runs = json.loads((V1 / "runs.json").read_text())["pairs"]
    parts = [("docstrings", "Docstrings (DocAgent)", C["part"]), ("extract", "Requirement extraction", C["sky"]),
             ("verify", "Verification", C["bad"]), ("other", "Indexing, search, mapping", "#7F7F7F")]
    vals = {}
    for p in PAIRS:
        sm = runs[p]["stage_minutes"]
        other = sum(v for k, v in sm.items() if k not in ("docstrings", "extract", "verify"))
        vals[p] = {"docstrings": sm["docstrings"], "extract": sm["extract"], "verify": sm["verify"], "other": other,
                   "wall": runs[p]["wall_minutes"], "components": runs[p].get("python_components")}
    DATA["runtime_minutes"] = {SHORT[p]: v for p, v in vals.items()}
    fig, ax = plt.subplots(figsize=(ONE, 1.85))
    y = np.arange(len(PAIRS))[::-1]
    left = np.zeros(len(PAIRS))
    for key, lab, col in parts:
        v = np.array([vals[p][key] for p in PAIRS])
        ax.barh(y, v, left=left, color=col, label=lab, height=0.6, edgecolor="white", lw=0.4)
        left += v
    for yy, p in zip(y, PAIRS):
        wall = vals[p]["wall"]
        ax.text(left[PAIRS.index(p)] + 6, yy, f"wall {wall / 60:.1f} h" if wall >= 60 else f"wall {wall:.0f} min",
                va="center", fontsize=6.2)
    ax.set_yticks(y, [f"{SHORT[p]} ({vals[p]['components']})" for p in PAIRS])
    ax.set_xlabel("Minutes per stage")
    ax.set_xlim(0, max(left) * 1.25)
    ax.xaxis.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.45, 1.0), frameon=False, fontsize=6.2, handlelength=1.2)
    save(fig, "fig_runtime")


# --------------------------------------------------------------------------- Fig. verifier benchmark

def _tradeoff_axes(ax, limit=None):
    ax.set_xlabel("False-support rate (lower is better)")
    ax.set_ylabel("Implemented recall (higher is better)")
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(0, 1.05)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    ax.annotate("better", xy=(0.02, 1.0), xytext=(0.05, 0.74), fontsize=6.2, color="#444444",
                arrowprops=dict(arrowstyle="-|>", color="#777777", lw=0.7))


def fig_verifier_benchmark() -> None:
    obj = json.loads(BENCH.read_text())
    pts = {k: (v["false_support_rate"], v["implemented_recall"]) for k, v in obj.items()
           if v.get("false_support_rate") is not None}
    DATA["verifier_benchmark"] = pts
    fig, ax = plt.subplots(figsize=(ONE, 2.5))
    _tradeoff_axes(ax)
    ax.set_ylim(0.5, 1.04)
    # Label positions in data coordinates, with thin leader lines (the points are crowded at the top).
    spots = {"qwen2.5-coder-7b": (0.30, 0.62), "qwen3-8b": (0.22, 0.84), "llama3.1-8b": (0.33, 1.015),
             "mistral-7b": (0.47, 0.83), "yi-coder-9b": (0.58, 1.015), "codegemma-7b": (0.64, 0.88),
             "codellama-7b": (0.80, 0.80), "deepseek-coder-6.7b": (0.86, 1.015)}
    for name, (fs, rec) in pts.items():
        chosen = name == "qwen2.5-coder-7b"
        ax.scatter(fs, rec, s=34 if chosen else 22, color=C["bad"] if chosen else C["blue"], zorder=3,
                   edgecolor="black" if chosen else "none", lw=0.6)
        ax.annotate(name, (fs, rec), xytext=spots.get(name, (fs + 0.03, rec)), textcoords="data", ha="center",
                    va="center", fontsize=5.9, fontweight="bold" if chosen else "normal",
                    arrowprops=dict(arrowstyle="-", lw=0.45, color="#9A9A9A", shrinkA=1, shrinkB=3))
    ax.set_title("Verifier candidates, 7–9B (196 fixed cases)", pad=4)
    save(fig, "fig_verifier_benchmark")


# --------------------------------------------------------------------------- Fig. verifier experiment

def fig_verifier_experiment() -> None:
    s = json.loads((EXP / "results" / "summary.json").read_text())["configs"]
    limit = json.loads((EXP / "results" / "summary.json").read_text()).get("fsr_limit", 0.10)
    style = {  # config -> (label, colour, marker)
        "v1": ("7B, strict (V1)", C["blue"], "o"),
        "7b-behavioral": ("7B, behaviour-first", C["blue"], "s"),
        "14b-strict": ("14B, strict (selected)", C["bad"], "o"),
        "14b-behavioral": ("14B, behaviour-first", C["bad"], "s"),
        "qwen3-14b-strict": ("qwen3 14B, strict", C["purple"], "o"),
        "qwen3-14b-behavioral": ("qwen3 14B, behaviour-first", C["purple"], "s"),
    }
    pts = {k: (s[k]["pooled"]["false_support_rate"], s[k]["pooled"]["implemented_recall"], s[k]["pooled"]["macro_f1"])
           for k in style if k in s}
    DATA["verifier_experiment"] = {k: {"false_support": a, "implemented_recall": b, "macro_f1": c}
                                   for k, (a, b, c) in pts.items()}
    fig, ax = plt.subplots(figsize=(ONE, 2.55))
    ax.axvspan(limit, 1, color="#F3F3F3", zorder=0)
    ax.axvline(limit, color="#777777", lw=0.8, ls="--")
    ax.text(limit + 0.006, 0.69, f"false-support limit ({limit:.0%}),\nfixed before the run", fontsize=5.8, color="#555555")
    for k, (fs, rec, f1) in pts.items():
        lab, col, mk = style[k]
        ax.scatter(fs, rec, s=36 if k == "14b-strict" else 24, color=col, marker=mk, zorder=3,
                   edgecolor="black" if k == "14b-strict" else "none", lw=0.7, label=f"{lab}  (F1 {f1:.2f})")
    a, b = pts["v1"], pts["14b-strict"]
    ax.add_patch(FancyArrowPatch(a[:2], b[:2], arrowstyle="-|>", mutation_scale=8, color="#333333", lw=0.8,
                                 shrinkA=4, shrinkB=5, zorder=2))
    ax.set_xlabel("False-support rate (lower is better)")
    ax.set_ylabel("Implemented recall (higher is better)")
    ax.set_xlim(-0.01, 0.25)
    ax.set_ylim(0.15, 0.75)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(True, color=C["grid"], lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=5.9,
              handletextpad=0.3, columnspacing=0.8, title="Macro-F1 in brackets; ● strict prompt, ■ behaviour-first",
              title_fontsize=5.9)
    save(fig, "fig_verifier_experiment")


# --------------------------------------------------------------------------- main

def main() -> None:
    for f in (fig_architecture, fig_funnel, fig_search_channels, fig_confusion, fig_errors, fig_runtime,
              fig_verifier_benchmark, fig_verifier_experiment):
        f()
    (HERE / "figure_data.json").write_text(json.dumps(DATA, indent=2, default=str))
    print("wrote figure_data.json")


if __name__ == "__main__":
    main()
