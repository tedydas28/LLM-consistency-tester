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
import re
import json
import time

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# The model to query. llama-3.3-70b-versatile is Groq's most capable free-tier model.
_MODEL_NAME       = "llama-3.3-70b-versatile"
_RATE_LIMIT_DELAY = 5.0   # seconds between calls — keeps us within free-tier limits

_PEOPLE = ["Yara", "Finn", "Leila", "Osei"]
_ATTRS  = ["module", "experiment", "meal", "origin"]

# Groq client — initialized once at startup. Needs GROQ_API_KEY in your .env file.
_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


# ── Response parsing ──────────────────────────────────────────

def _strip_fences(text: str) -> str:
    """Remove markdown code fences that models sometimes wrap around JSON."""
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```", "", text)
    return text.strip()


def _parse_response(raw: str) -> dict | None:
    """
    Pull the assignment JSON out of the model's raw response.

    Returns a normalised {Person: {attr: value}} dict, or None if parsing fails.
    We try the whole response first, then fall back to scanning for any {...} block —
    because models often add explanatory text before or after the JSON.
    """
    cleaned = _strip_fences(raw)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Model probably added text around the JSON — try to find it
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if not match:
            return None
        try:
            data = json.loads(match.group())
        except json.JSONDecodeError:
            return None

    if not isinstance(data, dict):
        return None

    # Validate shape: must have all 4 people, each with all 4 attributes
    result = {}
    for person in _PEOPLE:
        if person not in data:
            return None
        attrs = data[person]
        if not isinstance(attrs, dict):
            return None
        for attr in _ATTRS:
            if attr not in attrs:
                return None
        result[person] = {a: str(attrs[a]).strip().lower() for a in _ATTRS}

    return result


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

def query_variant(variant: dict, dry_run: bool = False) -> dict:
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
    }

    if dry_run:
        result["outcome"]      = "dry_run"
        result["raw_response"] = "[DRY RUN]"
        return result

    try:
        response = _client.chat.completions.create(
            model=_MODEL_NAME,
            messages=[{"role": "user", "content": variant["prompt"]}],
            temperature=0.0,   # deterministic — we want repeatable reasoning
            max_tokens=300,
        )
        raw = response.choices[0].message.content.strip()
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


def query_all(variants: list, dry_run: bool = False) -> list:
    """
    Run every variant through the LLM in sequence.

    Prints each result live — including the full LLM response — so you can
    follow along and read the model's reasoning as it happens.
    """
    results = []
    total = len(variants)

    for i, v in enumerate(variants, 1):
        label = f"{v['puzzle_id']} | {v['phrasing']:12s} | run {v['run']}"
        print(f"\n  [{i:2d}/{total}] {label} -> ", end="", flush=True)

        r = query_variant(v, dry_run=dry_run)
        results.append(r)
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
