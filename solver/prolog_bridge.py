"""
prolog_bridge.py — Python ↔ SWI-Prolog Interface
==================================================
Calls solver.pl via swipl subprocess to get ground-truth solutions.
Output from Prolog is a JSON string we parse with json.loads().
"""

import subprocess
import json
import shutil
from pathlib import Path

# ── Find swipl executable ────────────────────────────────────
def _find_swipl():
    # Try PATH first
    if shutil.which("swipl"):
        return "swipl"
    # Common Windows install paths
    candidates = [
        r"C:\Program Files\swipl\bin\swipl.exe",
        r"C:\Program Files (x86)\swipl\bin\swipl.exe",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    raise FileNotFoundError(
        "swipl not found. Install SWI-Prolog: winget install SWIProlog.SWIProlog"
    )

SOLVER_PL = str(Path(__file__).resolve().parent.parent / "solver.pl")


def _run_prolog(goal: str, timeout: int = 30) -> str:
    """Run a Prolog goal and return stdout."""
    swipl = _find_swipl()
    result = subprocess.run(
        [swipl, "-g", goal, "-t", "halt", "-q"],
        capture_output=True, text=True, timeout=timeout
    )
    return result.stdout.strip()


def solve_puzzle(puzzle_id: str) -> dict | None:
    """
    Run the Prolog solver for puzzle_id.
    Returns the unique solution as a nested dict, or None if no solution.

    Example return value:
      {
        "Yara":  {"module": "alpha", "experiment": "botany", ...},
        "Finn":  {...}, ...
      }
    """
    solver_path = SOLVER_PL.replace("\\", "/")
    goal = (
        f"consult('{solver_path}'), "
        f"( solve({puzzle_id}, Y, F, L, O) -> "
        f"  print_solution(Y,F,L,O) ; "
        f"  write('NOSOLUTION') ), nl, halt."
    )
    raw = _run_prolog(goal)
    if not raw or raw == "NOSOLUTION":
        return None
    try:
        data = json.loads(raw)
        return {
            "Yara":  data["Yara"],
            "Finn":  data["Finn"],
            "Leila": data["Leila"],
            "Osei":  data["Osei"],
        }
    except (json.JSONDecodeError, KeyError):
        return None


def count_solutions(puzzle_id: str) -> int:
    """Return the number of solutions for the puzzle (should be 1)."""
    solver_path = SOLVER_PL.replace("\\", "/")
    goal = (
        f"consult('{solver_path}'), "
        f"count_solutions({puzzle_id}, N), write(N), nl, halt."
    )
    raw = _run_prolog(goal)
    try:
        return int(raw)
    except ValueError:
        return -1


def verify_solution(puzzle_id: str, assignment: dict) -> bool:
    """
    Check whether `assignment` satisfies all constraints for puzzle_id.
    Re-runs the Prolog solver and compares against the ground truth.
    """
    truth = solve_puzzle(puzzle_id)
    if truth is None:
        return False
    # Normalise both for comparison (lowercase values)
    def _lower(d):
        return {k: {ak: av.lower() for ak, av in v.items()} for k, v in d.items()}
    return _lower(assignment) == _lower(truth)
