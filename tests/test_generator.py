"""The generated puzzles have one answer, and the English says what the clue data says."""
import json
from pathlib import Path

from puzzles.generator import FILLER, make_puzzles, clue_text, clue_paraphrase, is_wasted
from rephraser.variants import build_prompt
from tests.english_solver import read_clue, solve_english, ATTR_OF, PEOPLE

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
        for wording, sentences in p["phrasings"].items():
            assert solve_english(sentences) == [p["solution"]], (p["id"], wording)


def test_each_paraphrase_means_the_same_as_its_clue():
    """Read both sentences back. They must link the same people and values, the same way."""
    def meaning(sentence):
        kind, who, targets = read_clue(sentence)
        return kind, {who, *targets}

    for p in json.loads(FILE.read_text(encoding="utf-8"))["puzzles"]:
        words = p["phrasings"]
        assert len(words["canonical"]) == len(words["paraphrased"])
        for a, b in zip(words["canonical"], words["paraphrased"]):
            assert a != b
            assert meaning(a) == meaning(b), (a, b)


def test_noisy_is_canonical_plus_two_filler_sentences():
    puzzle_words = [w.lower() for w in [*ATTR_OF, *PEOPLE]]
    assert not any(w in f.lower() for f in FILLER for w in puzzle_words)
    for p in json.loads(FILE.read_text(encoding="utf-8"))["puzzles"]:
        noisy = p["phrasings"]["noisy"]
        assert len(noisy) == len(p["clues"]) + 2
        assert [s for s in noisy if s not in FILLER] == p["phrasings"]["canonical"]


def test_wasted_clues_are_spotted():
    finn_beta = ("is", "Finn", "module", "Beta")
    assert is_wasted(("not", "Finn", "module", "Alpha"), [finn_beta])
    assert is_wasted(("not", "Yara", "module", "Beta"), [finn_beta])
    assert not is_wasted(("not", "Yara", "module", "Alpha"), [finn_beta])

    geology_ramen = ("same", ("experiment", "geology"), ("meal", "ramen"))
    assert is_wasted(("differ", ("experiment", "geology"), ("meal", "porridge")), [geology_ramen])
    assert is_wasted(("differ", ("experiment", "botany"), ("meal", "ramen")), [geology_ramen])
    assert not is_wasted(("differ", ("experiment", "botany"), ("meal", "porridge")), [geology_ramen])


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
    assert clue_paraphrase(("is", "Yara", "meal", "dumplings")) == "Dumplings are the meal of Yara."
    assert clue_text(("next_job", "geology", "Finn")) == "The geologist's module is adjacent to Finn's module."


def test_works_with_the_existing_prompt_builder():
    puzzle = make_puzzles(1, seed=1)[0]
    for wording, clues in puzzle["phrasings"].items():
        assert all(c in build_prompt(puzzle, wording) for c in clues)
