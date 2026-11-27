# Figures for the paper

All charts are generated from the result files by `make_figures.py`. Nothing is typed in by hand.

```
python paper/figures/make_figures.py
```

- For each figure it writes `fig_*.pdf`, which is vector and goes in LaTeX, and `fig_*.png`, a 300 dpi preview.
- It also writes `figure_data.json`, which lists every plotted value, so you can check the text against the figures.
- Re-run it whenever results change.

**Sizes:**
- one column = 3.5 in → `\includegraphics[width=\columnwidth]{fig_x.pdf}`;
- full width = 7.16 in → `figure*` with `\includegraphics[width=\textwidth]{fig_x.pdf}`.

---

## 1. Final figure list (in paper order)

An 8-page IEEE paper fits about 7–8 figures and tables besides text. **Core** figures carry the argument. **Optional** ones go in if space allows, or into an online appendix.

| # | File / source | Width | Section | Priority |
|---|---|---|---|---|
| Fig. 1 | `fig_architecture.pdf` | full | §III-A | Core |
| Fig. 2 | Screenshot: Requirement page | one col | §III-G | Core |
| Fig. 3 | Screenshot: generated report (first page) | one col | §III-G | Optional |
| Fig. 4 | `fig_search_channels.pdf` | full | §V-B | Core |
| Fig. 5 | `fig_confusion.pdf` | full | §V-C (and referred to in §V-H) | Core |
| Fig. 6 | `fig_funnel.pdf` | one col | §V-E | Core |
| Fig. 7 | `fig_errors.pdf` | one col | §V-E | Optional (the funnel tells most of the story) |
| Fig. 8 | `fig_runtime.pdf` | one col | §V-D | Optional (Table VIII has the same data) |
| Fig. 9 | `fig_verifier_benchmark.pdf` | one col | §V-G | Core |
| Fig. 10 | `fig_verifier_experiment.pdf` | one col | §V-H | Core |

Renumber the figures in the paper to match whatever you finally keep.

---

## 2. Captions (ready to paste)

**Fig. 1: `fig_architecture`.**
Tracelight's pipeline. Two lanes run in parallel: the specification lane extracts requirements, which a person reviews; the code lane documents the code and builds its graph. Retrieval and mapping are deterministic. Only the SRS Agent, DocAgent and the verifier use an LLM, and all models run locally.

**Fig. 2: Requirement page (screenshot).**
One requirement in Tracelight. On the left, the claims the requirement was split into, each with its verdict and rationale. On the right, the linked code with the cited lines highlighted, and the Helper panel explaining why each component was linked.

**Fig. 3: Generated report (screenshot, optional).**
First page of the generated traceability report: run details, the verdict summary and the requirements overview. The full report also lists the requirements that need attention, each requirement's claims with the code they cite, and coverage by file.

**Fig. 4: `fig_search_channels`.**
Retrieval quality (MRR of the first gold component) per search channel. Fusing all channels (hatched) helps on the small projects but is worse than code-only retrieval on ProClinic, where the docstring channels pull good rankings down.

**Fig. 5: `fig_confusion`.**
Requirement verdicts against gold status, pooled over the four projects (111 requirements). (a) The 7B verifier rejects most implemented requirements. (b) The selected 14B verifier accepts about twice as many, at the cost of some partial requirements being called supported. Green boxes mark correct verdicts.

**Fig. 6: `fig_funnel`.**
Where correct links are lost. Of the 90 implemented or partial requirements with gold code, all were extracted, 81% had their gold code among the top-10 candidates, and 54% had it mapped and shown to the verifier. Of those shown, the verifier then gave the correct verdict for 16 (7B) or 24 (14B).

**Fig. 7: `fig_errors`.**
Stage that caused each of the 82 wrong verdicts (7B verifier). On the small projects, almost all errors come from the verifier. On Virtual-clinic, most happen before the verifier sees any code.

**Fig. 8: `fig_runtime`.**
Minutes per stage for each project. The two lanes overlap, so the bars can be longer than the wall-clock time. Docstring generation dominates: 99% of the time on ProClinic.

**Fig. 9: `fig_verifier_benchmark`.**
Model selection for the verifier, on 196 fixed cases built from the draft golds. Every 7–9B model lies on a trade-off between accepting correct code and rejecting incorrect code. We chose qwen2.5-coder:7b, the most cautious model.

**Fig. 10: `fig_verifier_experiment`.**
Verifier configurations on the test projects. The arrow shows the change from the V1 verifier to the selected 14B verifier. The grey region lies beyond the false-support limit fixed before the experiment. The behaviour-first prompts (squares) gain recall but cross the limit.

---

## 3. Screenshots to take (Fig. 2, Fig. 3)

1. Start the app (README §4) and open a **completed run** with real data (Books-Recommender is a good choice; any finished run works).
2. **Fig. 2:** Results → click a **Supported** requirement that has 2–3 claims, then:
   - click a claim's citation so its lines are highlighted in the code panel;
   - leave the Helper panel open.
3. **Fig. 3:** Results → **Generate report**.
   - Screenshot the first screen (the header, the summary tiles and bar, and the start of the overview table).
   - Hide the Print button first: press F12 and add `.toolbar{display:none}`, or crop it out.
4. Use the light theme, and a browser zoom of 110–125% so the text is readable at column width.
5. Capture a 1400–1600 px wide window and save as PNG.
6. Crop the browser chrome, the URL bar and anything showing local paths or user names.
7. In LaTeX, use `width=\columnwidth`. If the text is too small, crop tighter rather than shrinking.

---

## 4. Prompt to regenerate or extend the figures with an AI assistant

Paste the text below into a coding assistant opened in the `DOC_Agent` folder. Use it when results change, or when you need a new figure in the same style.

```
Read paper/figures/make_figures.py and paper/figures/FIGURES.md first.

Task: (re)generate the paper's figures with make_figures.py, and [describe any change, e.g. "add a figure
for X" or "use the new results in final_tests/v2"].

Rules for every figure:
- Read every number from the result files; never type values in by hand. The sources are:
    TraceabilityApp/final_tests/v1/results/<project>/per_requirement.csv and eval_search.json
    TraceabilityApp/final_tests/v1/runs.json (stage_minutes, wall_minutes, python_components)
    TraceabilityApp/final_tests/exp_verifier/results/summary.json and results/<config>/<project>/per_requirement.csv
    TraceabilityApp/benchmark/results/verifier/objective/objective.json
  If a value is missing, stop and say so; do not estimate it.
- IEEE two-column sizes: one column 3.5 in wide, full width 7.16 in. Fonts 6–8 pt (DejaVu Sans), embedded as
  TrueType (pdf.fonttype 42). Save each figure as vector PDF plus a 300-dpi PNG preview, next to the script.
- Colours: the Okabe-Ito palette already defined in the script. The same verdict always has the same colour
  (supported = green #009E73, partial = orange #E69F00, not supported = vermillion #D55E00,
  undecided = grey). Never rely on colour alone: label bars and cells with their values, and use hatching or
  marker shapes where colour is the only difference.
- Every axis has a label with its unit or meaning, and says whether higher or lower is better where that
  matters. Percentages are formatted as %. No chart titles inside one-column figures unless needed (the
  caption carries the message). No 3-D, no pie charts, no dual y-axes.
- Labels must not overlap: after generating, open every PNG and check it. Fix overlaps with explicit
  positions or leader lines, and look again. Repeat until clean.
- Update figure_data.json with every plotted value, and check the numbers quoted in paper/PAPER_DRAFT.md
  against it. List any mismatch.
- Keep the code in make_figures.py: one function per figure, named fig_<name>, called from main().
- Do not change any result file.

When finished, list each figure with its file name, size (one column / full width) and a one-sentence
caption, and show any number in the paper text that disagrees with the figures.
```

---

## 5. Values behind the figures (for checking the text)

All are in `figure_data.json`. The key ones:

- **Funnel (90 requirements):** extracted 90 · gold code in the top 10: 73 (81%) · mapped: 49 (54%) · correct verdict: 16 with 7B (18%), 24 with 14B (27%).
- **Confusion, 7B:**
  - implemented 14 / 3 / 29 / 1;
  - partial 2 / 4 / 41 / 1;
  - not implemented 0 / 1 / 11 / 4.
- **Confusion, 14B:**
  - implemented 26 / 7 / 8 / 6;
  - partial 5 / 8 / 21 / 14;
  - not implemented 1 / 2 / 6 / 7.

  Columns, in order: supported / partially supported / not supported or not found / undecided.
- **Errors (7B):** 5 extraction · 4 gold without links · 16 retrieval · 23 mapping · 34 verifier = 82.
- **Verifier experiment** (false support, implemented recall, macro-F1):

  | Configuration | False support | Implemented recall | Macro-F1 |
  |---|---|---|---|
  | V1 7B strict | 3.1% | 29.8% | 0.271 |
  | 7B behaviour-first | 17.2% | 59.6% | 0.370 |
  | **14B strict** | **9.4%** | **55.3%** | **0.380** |
  | 14B behaviour-first | 15.6% | 61.7% | 0.430 |
  | qwen3 14B strict | 0.0% | 27.7% | 0.311 |
  | qwen3 14B behaviour-first | 9.4% | 42.6% | 0.349 |
