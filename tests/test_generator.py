"""The generated puzzles have one answer, and the English says what the clue data says."""
import json
from pathlib import Path

from puzzles.generator import make_puzzles, clue_text
from rephraser.variants import build_prompt
from tests.english_solver import solve_english

FILE = Path(__file__).parent.parent / "puzzles" / "generated.json"


def test_same_seed_gives_same_puzzles():
    assert make_puzzles(10, seed=1) == make_puzzles(10, seed=1)
    assert make_puzzles(10, seed=1) != make_puzzles(10, seed=2)


def test_pilot_is_the_start_of_the_full_set():
    assert make_puzzles(20, seed=1)[:10] == make_puzzles(10, seed=1)


def test_saved_puzzles_have_one_answer_from_the_english_alone():
    puzzles = json.loads(FILE.read_text(encoding="utf-8"))["puzzles"]
    assert len(puzzles) >= 100
    for p in puzzles:
        assert solve_english(p["phrasings"]["canonical"]) == [p["solution"]], p["id"]


def test_saved_file_matches_the_generator():
    """Fails if someone edits the generator and forgets to regenerate, or edits the file."""
    saved = json.loads(FILE.read_text(encoding="utf-8"))
    fresh = make_puzzles(len(saved["puzzles"]), saved["seed"])
    assert json.loads(json.dumps(fresh)) == saved["puzzles"]


def test_clue_wording():
    geologist = ("experiment", "geology")
    assert clue_text(("is", "Yara", "meal", "ramen")) == "Yara eats ramen."
    assert clue_text(("not", "Osei", "module", "Beta")) == "Osei does not live in module Beta."
    assert clue_text(("same", geologist, ("origin", "Mars"))) == "The geologist is from Mars."
    assert clue_text(("differ", geologist, ("meal", "ramen"))) == "The geologist does not eat ramen."
    assert clue_text(("next", "Yara", "Finn")) == "Yara lives in the module adjacent to Finn's."
    assert clue_text(("next_job", "geology", "Finn")) == "The geologist's module is adjacent to Finn's module."


def test_works_with_the_existing_prompt_builder():
    puzzle = make_puzzles(1, seed=1)[0]
    prompt = build_prompt(puzzle, "canonical")
    assert all(c in prompt for c in puzzle["phrasings"]["canonical"])
