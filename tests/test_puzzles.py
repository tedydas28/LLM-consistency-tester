"""Bug 1: H2's prompt was missing a clue, so it had two valid answers."""
import pytest

from puzzles.bank import PUZZLES
from solver.csp import AstronautCSP
from solver.problems import PUZZLE_CONSTRAINTS
from tests.english_solver import solve_english


@pytest.mark.parametrize("puzzle", PUZZLES, ids=lambda p: p["id"])
def test_prompt_has_exactly_one_answer(puzzle):
    from_english = solve_english(puzzle["phrasings"]["canonical"])
    from_python = AstronautCSP(PUZZLE_CONSTRAINTS[puzzle["id"]]).find_all_solutions()

    assert len(from_english) == 1
    assert from_english == from_python


def test_every_wording_of_h2_has_the_new_clue():
    h2 = next(p for p in PUZZLES if p["id"] == "H2")
    for wording, clues in h2["phrasings"].items():
        assert any("Yara" in c and "Alpha" in c for c in clues), wording
