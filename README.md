# Tracelight: SRS-to-code traceability with local LLMs

Tracelight takes a **requirements document (SRS)** and a **Python codebase**,
and shows, for each requirement, which functions and classes implement it,
and whether the code really does what the requirement says. Every model runs
locally through [Ollama](https://ollama.com). No data leaves your machine.

```mermaid
flowchart LR
    SRS["SRS document<br/>PDF · DOCX · MD · TXT"] --> SA["SRS Agent<br/>extracts requirements"]
    SA --> HR["Human review<br/>keep · edit · merge · discard"]
    REPO["Python repository<br/>folder · ZIP · GitHub URL"] --> DA["DocAgent<br/>writes docstrings"]
    DA --> CG["Code graph<br/>+ docstrings"]
    HR --> DB[("PostgreSQL<br/>+ pgvector")]
    CG --> DB
    DB --> SE["Hybrid search<br/>6 channels, RRF"]
    SE --> MA["Mapping<br/>direct + supporting links"]
    MA --> VE["Verifier agent<br/>claims · cited lines"]
    VE --> UI["Results UI<br/>verdicts · evidence · report"]

    classDef llm fill:#FCE9D2,stroke:#E69F00,color:#000
    classDef det fill:#DCEBF7,stroke:#0072B2,color:#000
    classDef human fill:#DDF1E8,stroke:#009E73,color:#000
    classDef io fill:#F2F2F2,stroke:#7F7F7F,color:#000
    class SA,DA,VE llm
    class SE,MA,CG det
    class HR,UI human
    class SRS,REPO,DB io
```

<sub>Orange = LLM agent running locally in Ollama · blue = deterministic step (no LLM) · green = where a person is involved. The full architecture figure is in [`docs/figures/fig_architecture.png`](docs/figures/fig_architecture.png).</sub>

What you get in the browser:
- **Results**: one verdict per requirement: supported, partially supported, not supported, or not found.
- **Requirement page**: the code linked to the requirement, the claims the verifier checked, and the exact cited lines.
- **Search**: find requirements and code by keyword or by meaning.
- **Ask**: plain-language questions such as "which functions use `checkout()`?" or "which requirements are not implemented?".
- **Code view**: every file, with the code that is traced and the code that is not.

---

## 1. What the project is made of

This repository contains **four components**, each in its own folder.
Tracelight finds the agents by these folder names, so **do not rename them**.
Each component was first developed in its own repository; those repositories
are combined here with their full commit history.

| Folder | What it does | Developed in |
|---|---|---|
| `DocAgent/` | writes docstrings for the code (multi-agent, [arXiv 2504.08725](https://arxiv.org/abs/2504.08725)) | https://github.com/Aayush251105/DocAgent_Major_Project |
| `SRSAgent/` | extracts requirements from the SRS | https://github.com/Aayush251105/SRSAgent_Major_Project |
| `SRS_to_code_traceability/` | the `traceability` package: PostgreSQL + pgvector storage, hybrid search, mapping, verifier, evaluation CLI | https://github.com/nandhra702/SRS_to_code_traceability |
| `TraceabilityApp/` | **Tracelight**: the pipeline runner, the FastAPI backend and the React frontend | https://github.com/Aayush251105/TraceabilityApp |

```
Tracelight/
├── DocAgent/                     (own .venv)
├── SRSAgent/                     (own .venv)
├── SRS_to_code_traceability/     (.venv shared with the Tracelight backend)
├── TraceabilityApp/
│   ├── backend/                  Python package "tracelight"
│   ├── frontend/                 React + Vite app
│   ├── benchmark/                model comparison used to pick the default models
│   └── final_tests/
│       ├── v1/                   test results on 4 real code–SRS pairs
│       └── exp_verifier/         verifier experiment (model × prompt)
├── datasets/
│   ├── DevSet/                   development set: a library system with SRS and gold standard
│   └── Data/                     test set: the 4 code–SRS pairs with their gold workbooks
└── docs/figures/                 the evaluation figures and the script that draws them
```

Each Python project has **its own virtual environment**. Tracelight runs
DocAgent and the SRS Agent as separate processes in their own environments; it
never imports them.

---

## 2. Requirements

| | Minimum | Recommended |
|---|---|---|
| OS | Windows 10/11, Linux, macOS | Linux or Windows with an NVIDIA GPU |
| Python | 3.10 | **3.12** |
| Node.js | 20 | 20 LTS or newer |
| PostgreSQL | 16 + **pgvector** 0.7 | PostgreSQL 16–18, pgvector 0.8 |
| Ollama | recent version | — |
| GPU | none (CPU works, but is very slow) | NVIDIA with 12 GB VRAM or more for the default 14B verifier (8 GB works with the 7B verifier; 16 GB lets lanes run in parallel) |
| Disk | ~25 GB | for the models, PyTorch and the venvs |
| Git | any | — |

### Keys and credentials you need

**No API keys and no paid accounts.** Every model runs locally in Ollama.

| What | Needed? | Where it goes |
|---|---|---|
| **PostgreSQL password** | **Yes**: the password of the database user (by default `postgres`, set when you installed PostgreSQL) | environment variable `TRACEABILITY_PG_PASSWORD` (section 3.3) |
| PostgreSQL password for the tests | Only to run the tests | environment variable `TEST_PG_PASSWORD` (usually the same password) |
| PostgreSQL host / port / user / database name | Only if they differ from `localhost` / `5432` / `postgres` / `traceability_dev` | `TRACEABILITY_PG_HOST`, `..._PORT`, `..._USER`, `..._DBNAME` |
| OpenAI / Anthropic / Gemini / Grok key | **No** | — |
| Perplexity key (in DocAgent's example config) | **No**: Tracelight doesn't use web search; leave the placeholder as it is | — |
| `api_key: "ollama"` in DocAgent's config | Not a real key: the client library requires the field, and Ollama ignores it | already set |
| Hugging Face token | **No**: the embedding model is public and downloads once without logging in | — |
| GitHub token | **No**: Tracelight clones **public** repositories only. For a private repo, clone it yourself and use the *Folder* option | — |

Passwords are read only from environment variables. Never write them into a
file in the repository.

---

## 3. Setup (one time)

Commands are shown for **Linux/macOS** (bash). Each block also gives the
**Windows** (PowerShell) form where it differs. On Windows, a venv's Python is
`.venv\Scripts\python.exe` instead of `.venv/bin/python`.

### 3.1 Clone the repository

```bash
git clone https://github.com/Aayush251105/Tracelight.git
cd Tracelight
```

All the following commands are run from this `Tracelight` folder unless a
step says otherwise.

### 3.2 PostgreSQL and pgvector

1. Install PostgreSQL, then install the **pgvector** extension for that PostgreSQL version:
   - Ubuntu/Debian: `sudo apt install postgresql-16-pgvector` (match your version);
   - macOS: `brew install pgvector`;
   - Windows: build it with the Visual Studio C++ tools; see
     https://github.com/pgvector/pgvector#windows.
2. Create the database and enable the extension:

   ```bash
   psql -U postgres -c "CREATE DATABASE traceability_dev;"
   psql -U postgres -d traceability_dev -c "CREATE EXTENSION IF NOT EXISTS vector;"
   ```

   The second command must succeed. If it fails, pgvector is not installed
   for this PostgreSQL version.
3. **Only if you will run the tests**, also create a separate test database:

   ```bash
   psql -U postgres -c "CREATE DATABASE traceability_test;"
   psql -U postgres -d traceability_test -c "CREATE EXTENSION IF NOT EXISTS vector;"
   ```

### 3.3 Environment variables

The database password is read **only** from environment variables; it is never
stored in a file.

```bash
# Linux/macOS: add these lines to ~/.bashrc (or ~/.zshrc), then open a new terminal
export TRACEABILITY_PG_PASSWORD='your-postgres-password'
export TEST_PG_PASSWORD='your-postgres-password'      # only for the tests
```

```powershell
# Windows: run once, then close and reopen every terminal (and VS Code)
setx TRACEABILITY_PG_PASSWORD "your-postgres-password"
setx TEST_PG_PASSWORD "your-postgres-password"
```

Optional variables, shown with their defaults:

| Variable | Default |
|---|---|
| `TRACEABILITY_PG_HOST` | `localhost` |
| `TRACEABILITY_PG_PORT` | `5432` |
| `TRACEABILITY_PG_DBNAME` | `traceability_dev` |
| `TRACEABILITY_PG_USER` | `postgres` |
| `TRACELIGHT_DATA_DIR` | `TraceabilityApp/data` |

### 3.4 Ollama models

Start Ollama (`ollama serve`, or the desktop app), then pull the default models:

```bash
ollama pull yi-coder:9b         # docstrings (DocAgent)        ~5 GB
ollama pull qwen3:8b            # requirement extraction       ~5 GB
ollama pull qwen3:4b            # requirement judge            ~2.5 GB
ollama pull qwen2.5-coder:14b   # verifier                     ~9 GB
ollama list
```

The 14B verifier needs about 10 GB of GPU memory. On a smaller GPU, run
`ollama pull qwen2.5-coder:7b` and pick it as the verification model in
**Settings**. It fits in 6 GB, but it rejects more correct code.

The defaults were chosen with the model benchmark in
`TraceabilityApp/benchmark/`. You can choose any other pulled model in the
app's **Settings** page, or for a single run.

### 3.5 Python environments

**DocAgent**

```bash
cd DocAgent
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[all]"
cp config/example_config.yaml config/agent_config.yaml   # Windows: copy config\example_config.yaml config\agent_config.yaml
cd ..
```

`config/agent_config.yaml` must exist, or DocAgent fails at start. Tracelight
writes its own model settings for every run, so the copied example is enough.

**SRS Agent**

```bash
cd SRSAgent
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env                                      # Windows: copy .env.example .env
cd ..
```

You don't need to edit `.env`. It already uses the default models
(`qwen3:8b` with thinking off, `qwen3:4b`), and Tracelight passes its own model
choices when it runs the SRS Agent.

**Traceability package + Tracelight backend.** These two share one
environment. This step downloads PyTorch, so it takes a while.

```bash
cd SRS_to_code_traceability
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -e .
.venv/bin/python -m pip install -e "../TraceabilityApp/backend[test]"
cd ..
```

### 3.6 Create the tables and download the embedding model

Search uses a small local embedding model (`all-MiniLM-L6-v2`, ~90 MB).
Downloads are off by default, so allow the download **once**:

```bash
cd SRS_to_code_traceability
EMBED_ALLOW_DOWNLOAD=1 .venv/bin/python -m traceability.cli init-schema
cd ../TraceabilityApp/backend
../../SRS_to_code_traceability/.venv/bin/python -m tracelight.orchestrator.cli init
cd ../..
```

On Windows, set `$env:EMBED_ALLOW_DOWNLOAD = "1"` first and use
`.venv\Scripts\python.exe`. You should see `Run-state tables ready`. From now
on, everything works offline.

### 3.7 Frontend

```bash
cd TraceabilityApp/frontend
npm install
cd ../..
```

If Windows PowerShell says `npm.ps1 cannot be loaded`, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

---

## 4. Start the app

You need **two terminals**. Ollama and PostgreSQL must be running.

**Terminal 1: backend** (http://127.0.0.1:8000, API docs at `/docs`)

```bash
cd TraceabilityApp/backend
../../SRS_to_code_traceability/.venv/bin/python -m tracelight.api
# Windows: ..\..\SRS_to_code_traceability\.venv\Scripts\python.exe -m tracelight.api
```

**Terminal 2: frontend**

```bash
cd TraceabilityApp/frontend
npm run dev
```

Open **http://127.0.0.1:5173**. Press `Ctrl+C` in each terminal to stop.

---

## 5. Your first run

1. **Settings** (sidebar). Check that:
   - Ollama is *Connected* and every model is *Ready*;
   - the database is *Connected*, with a pgvector version;
   - DocAgent and the SRS Agent are both *Ready*.
2. **New run**:
   - drop an SRS (`.docx`, `.pdf`, `.md`, `.txt`);
   - give the code as a **folder path**, a **ZIP**, or a public **GitHub URL**;
   - wait for the size check, then click **Start traceability run**.

   On a GPU with 8 GB or less, open *Advanced* and choose **"SRS first, then
   code"**, so Ollama doesn't keep swapping models.
3. **Pipeline.** Two lanes run with live timers:
   - *Code*: DocAgent writes docstrings, roughly 30–60 s per function;
   - *SRS*: the SRS Agent extracts requirements.

   You can close the browser; the run continues on the backend.
4. **Review.** The run pauses once so a person can check uncertain
   requirements (Keep / Discard / Edit / Merge). Then click **Continue tracing**.
5. **Results.** Open any requirement to see:
   - its verdict;
   - the claims the verifier checked;
   - the cited code lines;
   - a *Helper* panel that explains why each piece of code is linked.

   Use *Search* / *Ask* to explore. Export results as CSV, JSON or PDF.

**How long it takes.** Docstring generation dominates the time:

| Codebase | Time |
|---|---|
| ~50 components | ~30 min |
| ~230 components | ~4.5 h |
| ~560 components | ~7 h |

These times are on a 16 GB GPU.

---

## 6. Without the UI (command line)

```bash
cd TraceabilityApp/backend
PY=../../SRS_to_code_traceability/.venv/bin/python
$PY -m tracelight.orchestrator.cli run --srs path/to/srs.docx --folder path/to/code --auto-approve
$PY -m tracelight.orchestrator.cli list           # all runs
$PY -m tracelight.orchestrator.cli status 1       # progress of run 1
$PY -m tracelight.orchestrator.cli resume 1       # continue after a failure or restart
```

Other ways to give the code: `--git https://github.com/owner/repo` or
`--zip code.zip` instead of `--folder`.

Per-run models:

- `--model-docagent`
- `--model-srs`
- `--model-judge`
- `--model-verifier`

Runs started here also appear in the UI.

---

## 7. Tests

The tests use only the separate `traceability_test` database, never your
real data.

| What | Command | Expected |
|---|---|---|
| Tracelight backend | `cd TraceabilityApp/backend && ../../SRS_to_code_traceability/.venv/bin/python -m pytest -q` | all pass (1 skipped) |
| Frontend | `cd TraceabilityApp/frontend && npm test && npm run typecheck` | all pass |
| SRS Agent | `cd SRSAgent && .venv/bin/python -m pytest -q tests` | all pass |
| Traceability package | `cd SRS_to_code_traceability && .venv/bin/python -m pytest -q` | all pass |

---

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| UI: "Cannot reach the Tracelight server" | Start the backend (section 4, terminal 1). |
| "Ollama unreachable" | Run `ollama serve`. Check the endpoint in Settings. |
| A model shows "Not pulled" | Run `ollama pull <model>`, or pick another model in Settings. |
| `password authentication failed` | `TRACEABILITY_PG_PASSWORD` is missing or wrong. Set it, then **open a new terminal**. |
| `extension "vector" is not available` | pgvector is not installed for this PostgreSQL version (3.2). |
| Embedding model not found | Run step 3.6 once with `EMBED_ALLOW_DOWNLOAD=1`. |
| Settings → Agents: "Folder not found" / ".venv missing" | Folder names or the layout differ from section 1, or a venv is missing. Other locations can be set with `TRACELIGHT_DOCAGENT_DIR`, `TRACELIGHT_SRSAGENT_DIR`, `TRACELIGHT_DOCAGENT_PYTHON`, `TRACELIGHT_SRSAGENT_PYTHON`. |
| The run fails at the docstrings stage at once | `DocAgent/config/agent_config.yaml` is missing (3.5). The log is in `TraceabilityApp/data/runs/run-N/logs/docagent.log`. |
| Very slow | Use "SRS first, then code". Check that `ollama ps` shows `100% GPU`. |
| The backend stopped during a run | Restart it, open the run and click **Resume run**. Finished stages are not repeated. |
| Port 8000 or 5173 is busy | An old copy is still running; stop it. On Windows each server is two processes, so end both. |

More detail, with Windows-specific steps, is in
[`TraceabilityApp/RUNCODE.md`](TraceabilityApp/RUNCODE.md).

---

## 9. Where data lives

| What | Where |
|---|---|
| Uploaded SRS, copied code, agent outputs, logs | `TraceabilityApp/data/runs/run-N/` |
| Settings saved in the UI | `TraceabilityApp/data/settings.json` (delete it to restore the defaults) |
| Requirements, code graph, embeddings, links, verdicts, run state | the `traceability_dev` database |

To delete a run, use the ✕ on the *Runs* page. It removes the run's files and
its database rows.

---

## 10. Evaluation results

The evaluation material is all in this repository:

- **Development set** (`datasets/DevSet/library_traceability_dataset/`): a small library
  system with its SRS and a gold standard (39 requirements, 67 links). All design
  decisions were made on it. Its `gold_standard/verify_mapping.py` checks the gold
  against the code.
- **Test set** (`datasets/Data/`): the 4 open-source Python projects, each with its SRS,
  the code at the annotated commit, and the manually annotated gold workbook. See
  `datasets/Data/readme.md` for the original repositories and credits.
  `datasets/README.md` explains how the two sets are used.
- **Model benchmark** (`TraceabilityApp/benchmark/`): how the default models were chosen.
- **Final testing V1** (`TraceabilityApp/final_tests/v1/REPORT.md`): the 4 projects scored on:
  - extraction;
  - search (MAP, MRR, R@k);
  - mapping (P/R/F1/F2);
  - verification (accuracy, κ, false-support rate, implemented recall).

  The scripts (`gold_v2.py`, `run_v1.py`, `score_v1.py`) rerun the whole evaluation.
- **Verifier experiment** (`TraceabilityApp/final_tests/exp_verifier/REPORT.md`): three
  verifier models × two prompts on the same runs. It selected `qwen2.5-coder:14b`, the
  current default verifier.
- **Figures** (`docs/figures/`): every evaluation chart, drawn from the result files by
  `make_figures.py`.
