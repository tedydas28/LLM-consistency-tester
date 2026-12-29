"""Bugs 2 and 3: the token limit and the answer parser. No API key needed."""
import json
from pathlib import Path
from types import SimpleNamespace

from llm import tester
from solver.csp import AstronautCSP
from solver.problems import PUZZLE_CONSTRAINTS

SAVED = json.loads((Path(__file__).parent.parent / "results_clean.json").read_text(encoding="utf-8"))

RIGHT = {p: {"module": "Alpha", "experiment": "botany", "meal": "ramen", "origin": "Earth"}
         for p in ["Yara", "Finn", "Leila", "Osei"]}
DRAFT = {p: {**attrs, "module": "Delta"} for p, attrs in RIGHT.items()}


# ── Bug 2: token limit ────────────────────────────────────────

class FakeClient:
    """Stands in for Groq. Cuts the answer at the limit, like the real API does."""

    def __init__(self, answer):
        self.answer = answer
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, max_tokens, **settings):
        room = max_tokens * 4                    # roughly 4 characters per token
        cut = len(self.answer) > room
        return SimpleNamespace(
            choices=[SimpleNamespace(
                message=SimpleNamespace(content=self.answer[:room]),
                finish_reason="length" if cut else "stop")],
            usage=SimpleNamespace(completion_tokens=min(len(self.answer), room) // 4))


def ask(monkeypatch, answer):
    monkeypatch.setattr(tester, "_client", FakeClient(answer), raising=False)
    monkeypatch.setattr(tester, "_RATE_LIMIT_DELAY", 0)
    return tester.query_variant({"puzzle_id": "T1", "difficulty": "easy", "phrasing": "canonical",
                                 "run": 1, "prompt": "...", "solution": RIGHT})


def test_long_answer_is_not_cut_off(monkeypatch):
    longest = max(len(r["raw_response"]) for r in SAVED)     # 17,305 characters
    result = ask(monkeypatch, "x" * longest + json.dumps(RIGHT))
    assert result["outcome"] == "correct"
    assert result["stop_reason"] == "stop"


def test_cut_off_answer_is_recorded(monkeypatch):
    result = ask(monkeypatch, "x" * 1_000_000)
    assert result["outcome"] == "unparseable"
    assert result["stop_reason"] == "length"


# ── Bug 3: parser ─────────────────────────────────────────────

def test_parser_takes_the_last_complete_answer():
    text = f"First try: {json.dumps(DRAFT)} That breaks clue 3. Final: {json.dumps(RIGHT)}"
    assert tester._parse_response(text)["Yara"]["module"] == "alpha"


def test_parser_ignores_other_braces():
    text = f"Modules left: {{Beta, Gamma}}.\n```json\n{json.dumps(RIGHT)}\n```\nDone {{checked}}."
    assert tester._parse_response(text)["Yara"]["module"] == "alpha"


def test_parser_rejects_an_incomplete_answer():
    assert tester._parse_response(json.dumps(RIGHT)[:-40]) is None


def test_v1_scores_do_not_change():
    """The new parser reads 3 more saved answers. All 3 are wrong, so 30/48 stays."""
    recovered = 0
    for r in SAVED:
        parsed = tester._parse_response(r["raw_response"])
        if r["outcome"] == "unparseable":
            if parsed is not None:
                recovered += 1
                truth = AstronautCSP(PUZZLE_CONSTRAINTS[r["puzzle_id"]]).solve()
                assert not tester._verify(parsed, truth)
        else:
            assert parsed == r["parsed"]
    assert recovered == 3
