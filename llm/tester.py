"""
tester.py — LLM Query Interface
=================================
Sends each puzzle variant to an LLM, parses the JSON answer,
and checks it against the Prolog ground truth.

Each result gets one of these outcomes:
  correct     — the answer matched the Prolog solution exactly
  wrong       — the answer was valid JSON but factually wrong
  unparseable — couldn't extract valid JSON from the response
  error       — API or network failure
"""

import os
import json
import time
from datetime import datetime, timezone

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# v1 used llama-3.3-70b-versatile, which Groq shut down on Aug 16, 2026 for free accounts.
MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]
_REASONING_EFFORT = "medium"
_RATE_LIMIT_DELAY = 20.0  # seconds between calls. Free plan: 10 calls and 8,000 tokens a minute
_MAX_TOKENS       = 7000  # v1's longest answer was about 17,300 characters, roughly 4,300 tokens
_TEMPERATURE      = 0.0

_PEOPLE = ["Yara", "Finn", "Leila", "Osei"]
_ATTRS  = ["module", "experiment", "meal", "origin"]

# Groq client — created on the first real query, so that the tests and --load
# work without a key. Needs GROQ_API_KEY in your .env file.
_client = None


def _get_client():
    global _client
    if _client is None:
        # If we go over the per-minute limit, Groq says how long to wait. The client
        # waits that long and tries again, up to 5 times.
        _client = Groq(api_key=os.environ.get("GROQ_API_KEY"), max_retries=5)
    return _client


def has_api_key() -> bool:
    """False if the key is missing or is still the placeholder from .env.example."""
    return os.environ.get("GROQ_API_KEY", "") not in ("", "your_groq_api_key_here")


# ── Response parsing ──────────────────────────────────────────

def _read_answer(data) -> dict | None:
    """
    Return a normalised {Person: {attr: value}} dict, or None unless data
    has all 4 people with all 4 attributes each.
    """
    if not isinstance(data, dict):
        return None
    result = {}
    for person in _PEOPLE:
        attrs = data.get(person)
        if not isinstance(attrs, dict) or any(a not in attrs for a in _ATTRS):
            return None
        result[person] = {a: str(attrs[a]).strip().lower() for a in _ATTRS}
    return result


def _parse_response(raw: str) -> dict | None:
    """
    Return the last complete answer in the model's response, or None.

    Models often write a draft, find a mistake and write a new answer. So we try
    to read JSON starting at every "{" and keep the last one that is a full answer.
    raw_decode reads one JSON value and ignores whatever text comes after it.
    """
    decoder = json.JSONDecoder()
    last = None
    for i, char in enumerate(raw):
        if char != "{":
            continue
        try:
            data, _ = decoder.raw_decode(raw, i)
        except json.JSONDecodeError:
            continue
        last = _read_answer(data) or last
    return last


def _normalise(sol: dict) -> dict:
    """Lowercase all keys and values so comparison is case-insensitive."""
    return {
        person: {a.lower(): str(v).lower() for a, v in attrs.items()}
        for person, attrs in sol.items()
    }


def _verify(parsed: dict, ground_truth: dict) -> bool:
    """Return True if the parsed answer matches the Prolog ground truth."""
    return _normalise(parsed) == _normalise(ground_truth)


# ── Query functions ───────────────────────────────────────────

def query_variant(variant: dict, model: str = MODELS[0], dry_run: bool = False) -> dict:
    """
    Send one puzzle variant to the LLM and return a result dict.

    The result contains: puzzle_id, difficulty, phrasing, run,
    outcome, raw_response, parsed answer, and any error message.
    """
    result = {
        "puzzle_id":    variant["puzzle_id"],
        "difficulty":   variant["difficulty"],
        "phrasing":     variant["phrasing"],
        "run":          variant["run"],
        "outcome":      None,
        "raw_response": "",
        "parsed":       None,
        "error":        None,
        # Saved with every answer so a run can be reproduced
        "date":          datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prompt":        variant["prompt"],
        "model":         model,
        "temperature":   _TEMPERATURE,
        "reasoning_effort": _REASONING_EFFORT,
        "max_tokens":    _MAX_TOKENS,
        "stop_reason":   None,   # "stop" = finished, "length" = hit max_tokens
        "output_tokens": None,
        "reasoning":     None,   # gpt-oss thinks here, separately from its answer
    }

    if dry_run:
        result["outcome"]      = "dry_run"
        result["raw_response"] = "[DRY RUN]"
        return result

    try:
        response = _get_client().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": variant["prompt"]}],
            temperature=_TEMPERATURE,   # deterministic — we want repeatable reasoning
            max_tokens=_MAX_TOKENS,
            reasoning_effort=_REASONING_EFFORT,
        )
        result["stop_reason"]   = response.choices[0].finish_reason
        result["output_tokens"] = response.usage.completion_tokens
        result["reasoning"]     = getattr(response.choices[0].message, "reasoning", None)
        raw = (response.choices[0].message.content or "").strip()
        result["raw_response"] = raw

        parsed = _parse_response(raw)
        result["parsed"] = parsed

        if parsed is None:
            result["outcome"] = "unparseable"
        elif _verify(parsed, variant["solution"]):
            result["outcome"] = "correct"
        else:
            result["outcome"] = "wrong"

    except Exception as exc:
        result["outcome"] = "error"
        result["error"]   = str(exc)
    finally:
        time.sleep(_RATE_LIMIT_DELAY)

    return result


def query_all(variants: list, model: str = MODELS[0], dry_run: bool = False, on_result=None) -> list:
    """
    Run every variant through the LLM in sequence.

    Prints each result live — including the full LLM response — so you can
    follow along and read the model's reasoning as it happens.
    on_result is called with each result, so main.py can save as it goes.
    """
    results = []
    total = len(variants)

    for i, v in enumerate(variants, 1):
        label = f"{v['puzzle_id']} | {v['phrasing']:12s} | run {v['run']}"
        print(f"\n  [{i:2d}/{total}] {label} -> ", end="", flush=True)

        r = query_variant(v, model=model, dry_run=dry_run)
        results.append(r)
        if on_result:
            on_result(r)
        print(r["outcome"].upper())

        # Show the model's full response so you can read its chain of thought
        if r["raw_response"] and r["raw_response"] != "[DRY RUN]":
            print("  " + "-" * 56)
            for line in r["raw_response"].splitlines():
                print(f"    {line}")
            print("  " + "-" * 56)

        if r["error"]:
            print(f"    ERROR: {r['error'][:200]}")

    return results
