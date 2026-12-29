"""
variants.py — Build prompts from puzzle phrasings
=========================================================
For each puzzle × phrasing × run, produces a prompt dict.
v1: 8 puzzles × 3 phrasings × 2 runs = 48 entries.
"""

PHRASING_TYPES = ["canonical", "noisy", "paraphrased"]
RUNS           = [1, 2]

_INTRO = """\
Four astronauts live aboard a space station: Yara, Finn, Leila, and Osei.
Each astronaut has a unique module (Alpha, Beta, Gamma, or Delta), \
a unique experiment (botany, robotics, geology, or physics), \
a unique meal (ramen, dumplings, flatbread, or porridge), \
and a unique planet of origin (Earth, Mars, Europa, or Titan).
Modules are ordered: Alpha=1, Beta=2, Gamma=3, Delta=4. \
"Adjacent" means the module numbers differ by exactly 1.

Use the clues below to determine each astronaut's full assignment.\
"""

_SCHEMA = """\
Respond ONLY with valid JSON — no markdown fences, no explanation, no extra text.
Use exactly this structure (fill in the values):
{
  "Yara":  {"module": "...", "experiment": "...", "meal": "...", "origin": "..."},
  "Finn":  {"module": "...", "experiment": "...", "meal": "...", "origin": "..."},
  "Leila": {"module": "...", "experiment": "...", "meal": "...", "origin": "..."},
  "Osei":  {"module": "...", "experiment": "...", "meal": "...", "origin": "..."}
}\
"""


def build_prompt(puzzle: dict, phrasing_type: str) -> str:
    clues = puzzle["phrasings"][phrasing_type]
    clue_block = "\n".join(f"- {c}" for c in clues)
    return f"{_INTRO}\n\nClues:\n{clue_block}\n\n{_SCHEMA}"


def generate_all_variants(puzzles: list, runs: list = RUNS) -> list:
    variants = []
    for p in puzzles:
        for ptype in PHRASING_TYPES:
            for run in runs:
                variants.append({
                    "puzzle_id":  p["id"],
                    "difficulty": p["difficulty"],
                    "phrasing":   ptype,
                    "run":        run,
                    "prompt":     build_prompt(p, ptype),
                    "solution":   p["solution"],
                })
    return variants