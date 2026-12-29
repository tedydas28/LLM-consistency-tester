# LLM Consistency Tester — Astronaut CSP Puzzles

Tests whether an LLM solves the same logic puzzle consistently when the clues are phrased differently. Ground truth comes from a Prolog solver and an independent Python CSP solver.

---

## Version 2 (in progress, no results yet)

v1 had 8 hand-written puzzles, too few to separate a real wording effect from luck. v2 adds 110 generated ones: 55 easy, 55 hard, each in the same three wordings. They are in `puzzles/generated.json`, made by `puzzles/generator.py` with a fixed seed.

Each clue is stored once as data, and both the English sentence and the solver's rule are built from it. A separate checker (`tests/english_solver.py`) then solves every puzzle from its English sentences alone, in all three wordings, and confirms there is exactly one answer.

```bash
python main.py --set v2 --n 20 --dry-run    # check the pipeline, no API calls
python main.py --set v2 --n 20              # pilot: 20 puzzles x 3 wordings = 60 calls
python main.py --set v2 --n 20 --model openai/gpt-oss-20b
python -m puzzles.generator                 # rebuild the 110 puzzles
python -m pytest                            # run the tests
```

v2 saves after every answer. If you hit Groq's daily limit, run the same command the next day and it continues where it stopped.

The rest of this README describes v1.

---

## What it does

Eight logic puzzles, each presented three ways: original wording, a noisy version with irrelevant filler sentences, and a fully paraphrased version. Each phrasing runs twice. For every response, the project checks whether the LLM's answer matches the Prolog ground truth and records the outcome.

Three things get measured: does the model get the right answer, does it give the same answer when asked twice with the same wording, and does accuracy drop when clues are reworded or noise is added.

---

## The puzzles

Four astronauts — Yara, Finn, Leila, and Osei — live on a space station. Each has a unique module (Alpha, Beta, Gamma, Delta), experiment (botany, robotics, geology, physics), meal (ramen, dumplings, flatbread, porridge), and planet of origin (Earth, Mars, Europa, Titan). Given 10–14 clues, find the full assignment.

Eight puzzles total: 4 easy (direct and relational clues) and 4 hard (which also include adjacency clues like "Leila's module is next to Finn's").

---

## Project structure
.
├── main.py                  # Entry point
├── solver.pl                # Prolog ground truth solver (SWI-Prolog)
├── solver/
│   ├── prolog_bridge.py     # Calls solver.pl via subprocess, parses output
│   ├── csp.py               # Python CSP solver (backtracking + MRV heuristic)
│   └── problems.py          # Constraint definitions for all 8 puzzles
├── puzzles/
│   ├── bank.py              # All 8 v1 puzzles with 3 phrasings each
│   ├── generator.py         # Makes the v2 puzzles
│   ├── generated.json       # The 110 v2 puzzles
│   └── loader.py            # Loads puzzles, runs both solvers, cross-checks
├── rephraser/
│   └── variants.py          # Builds the 48 prompt variants (8 × 3 × 2)
├── llm/
│   └── tester.py            # Sends prompts to the LLM, parses and checks answers
├── analysis/
│   └── results.py           # Tables, bar charts, and Markdown report
├── tests/                   # Run with: python -m pytest
├── requirements.txt
├── results_clean.json       # Saved results from the experiment (48 queries)
└── .env.example             # API key template (copy to .env and fill in)

---

## Viewing the results without running anything

The experiment results are already saved in `results_clean.json`. To regenerate all tables and figures from the saved data (no API key or SWI-Prolog needed):

```bash
pip install -r requirements.txt
python main.py --load results_clean.json
```

---

Two notes on the saved v1 results. They came from Llama 3.3 70B, which Groq shut down for free accounts on August 16, 2026, so a new run uses a different model and will give different numbers. Also, puzzle H2 was missing a clue at the time and had two valid answers. The clue has since been added; counting either answer as correct doesn't change any v1 score.

---

## Running the full experiment from scratch

If you want to re-run the 48 LLM queries yourself, you need:

### Prerequisites

- **Python 3.10+**
- [SWI-Prolog](https://www.swi-prolog.org/Download.html) — install and make sure `swipl` is on your PATH. On Windows: `winget install SWIProlog.SWIProlog`
- A free [Groq](https://console.groq.com) account (no billing required)

### Setup

```bash
pip install -r requirements.txt

# macOS / Linux
cp .env.example .env

# Windows
copy .env.example .env
```

Then open `.env` and paste your Groq API key.

### Run

```bash
python main.py
```

Sends 48 prompts to the LLM, saves results to `results.json`, and prints the full report. Takes about 20 minutes, because it waits between calls to stay within the free plan's limits.

---

## Other commands

**Check all puzzle solutions (Prolog only, no API):**
```bash
python main.py --solver-only
```

**Validate the pipeline without spending API quota (writes no files):**
```bash
python main.py --dry-run
```

---

## How ground truth works

Every puzzle has a unique solution, verified two independent ways:

1. **SWI-Prolog** (`solver.pl`) — uses Prolog's built-in backtracking with `permutation/2` to enforce all-different constraints. Primary ground truth.
2. **Python CSP solver** (`solver/csp.py`) — independent backtracking implementation with MRV heuristic and forward checking.

At startup, both solvers run on every v1 puzzle. If their answers differ, or either finds more than one, the program stops.

---

## Phrasings

| Phrasing | Description |
|---|---|
| `canonical` | Original clue wording, in logical order |
| `noisy` | Same clues with 2 irrelevant filler sentences inserted |
| `paraphrased` | Clues fully rewritten in different sentence structures |

---

## Output

| File | Contents |
|---|---|
| `results_clean.json` | Saved results for all 48 queries (included in submission) |
| `results_report.md` | Markdown report with all three tables |
| `figure1_failure_rate.png` | Failure rate by phrasing and difficulty |
| `figure2_consistency.png` | Within-phrasing consistency rate |

---

## Outcome definitions

| Outcome | Meaning |
|---|---|
| `correct` | LLM answer matches Prolog ground truth exactly |
| `wrong` | Valid JSON returned but the assignment is incorrect |
| `unparseable` | No valid JSON could be extracted from the response |
| `error` | API failure or network error |

