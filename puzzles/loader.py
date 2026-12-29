"""
loader.py — Load puzzles, solve with both Prolog and Python CSP
===============================================================
Ground truth comes from the Prolog solver (solver.pl via swipl).
The Python CSP (AstronautCSP with MRV + forward checking) solves
independently and is cross-checked against the Prolog answer.
"""

import copy
from puzzles.bank import PUZZLES
from solver.prolog_bridge import solve_puzzle as prolog_solve, count_solutions as prolog_count
from solver.csp import AstronautCSP, _nested_to_flat
from solver.problems import PUZZLE_CONSTRAINTS


def _normalise(sol):
    """Lowercase all keys and values for comparison."""
    return {p: {a.lower(): v.lower() for a, v in attrs.items()} for p, attrs in sol.items()}


def load_puzzles(verify_unique: bool = True):
    """
    Return a list of puzzle dicts with solution fields filled in.

    Each dict gains:
      solution        — nested {person: {attr: val}} from Prolog (ground truth)
      num_solutions   — solution count from Prolog (must be 1)
      python_solution — nested dict from the Python CSP solver
      python_match    — True if both solvers agree

    Raises RuntimeError if either solver reports 0 or 2+ solutions.
    Raises RuntimeError if Python and Prolog solutions disagree.
    """
    puzzles = copy.deepcopy(PUZZLES)
    for p in puzzles:
        pid      = p["id"].lower()      # e.g. "e1"
        pid_up   = p["id"]              # e.g. "E1"

        # ── Prolog ground truth ───────────────────────────────
        p["solution"]      = prolog_solve(pid)
        p["num_solutions"] = prolog_count(pid)

        if verify_unique:
            if p["solution"] is None:
                raise RuntimeError(
                    f"Puzzle {p['id']} has NO solution — check solver.pl"
                )
            if p["num_solutions"] != 1:
                raise RuntimeError(
                    f"Puzzle {p['id']} has {p['num_solutions']} solutions — not unique"
                )

        # ── Python CSP solver ─────────────────────────────────
        constraints = PUZZLE_CONSTRAINTS.get(pid_up)
        if constraints is None:
            p["python_solution"] = None
            p["python_match"]    = None
            continue

        # Ask for every solution, not just the first: solver.pl can hold a clue
        # that the prompt lacks, so its count alone doesn't prove uniqueness.
        py_all = AstronautCSP(constraints).find_all_solutions()
        if verify_unique and len(py_all) > 1:
            raise RuntimeError(
                f"Puzzle {p['id']}: Python CSP found {len(py_all)} solutions, not 1"
            )
        py_sol = py_all[0] if py_all else None
        p["python_solution"] = py_sol

        if py_sol is None:
            p["python_match"] = False
            if verify_unique:
                raise RuntimeError(
                    f"Puzzle {p['id']}: Python CSP found no solution"
                )
        elif p["solution"] is not None:
            p["python_match"] = (
                _normalise(py_sol) == _normalise(p["solution"])
            )
            if verify_unique and not p["python_match"]:
                raise RuntimeError(
                    f"Puzzle {p['id']}: Python CSP disagrees with Prolog\n"
                    f"  Prolog : {p['solution']}\n"
                    f"  Python : {py_sol}"
                )
        else:
            p["python_match"] = None

    return puzzles
