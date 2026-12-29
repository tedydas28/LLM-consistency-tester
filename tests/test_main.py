"""Running main.py: dry runs write nothing, a missing key stops early, v2 can resume."""
import json
import sys

import pytest

import main
from llm import tester


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["main.py", *args])
    main.main()


def test_dry_run_writes_no_files(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    run(monkeypatch, "--set", "v2", "--dry-run")
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("key", ["", "your_groq_api_key_here"])
def test_missing_key_stops_before_any_question(monkeypatch, tmp_path, key):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GROQ_API_KEY", key)
    with pytest.raises(SystemExit, match="API key"):
        run(monkeypatch, "--set", "v2")
    assert list(tmp_path.iterdir()) == []


def test_v2_saves_as_it_goes_and_resumes(monkeypatch, tmp_path):
    asked = []

    def fake_query(variant, model, dry_run):
        asked.append(variant["prompt"])
        outcome = "error" if len(asked) == 4 else "correct"      # one failure, e.g. daily limit
        return {**variant, "model": model, "outcome": outcome, "raw_response": "", "error": None}

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GROQ_API_KEY", "fake")
    monkeypatch.setattr(tester, "query_variant", fake_query)

    run(monkeypatch, "--set", "v2", "--n", "2")          # 2 puzzles x 3 wordings
    assert len(asked) == 6
    run(monkeypatch, "--set", "v2", "--n", "3")          # retries the error, adds 3 new
    assert len(asked) == 10

    saved = json.loads((tmp_path / "results_v2_gpt-oss-120b.json").read_text())
    assert len(saved) == 9
    assert all(r["outcome"] == "correct" for r in saved)
    assert len(list(tmp_path.iterdir())) == 1            # v1's report files are not touched
