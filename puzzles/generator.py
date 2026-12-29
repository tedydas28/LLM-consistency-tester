"""
generator.py: make new puzzles with exactly one answer
======================================================
How one puzzle is made:
  1. Pick a random answer.
  2. List every clue that is true for that answer.
  3. Pick some at random, following the recipe for the difficulty.
  4. Solve it. If there is more than one answer, go back to step 1.

A clue is a small tuple, for example ("same", ("experiment", "geology"), ("meal", "ramen")).
Both the English sentence and the solver's constraint are made from that tuple,
so the prompt and the solver can't end up with different clues.

Usage:
    python -m puzzles.generator                  # 110 puzzles, seed 2027
    python -m puzzles.generator --n 20 --seed 5
"""

import argparse
import json
import random
from itertools import combinations
from pathlib import Path

from solver.csp import (
    PEOPLE, ATTRIBUTES, MODULES, EXPERIMENTS, MEALS, ORIGINS, adjacent,
    AstronautCSP, direct, exclusion, relational, relational_excl,
    adj_people, adj_experiment,
)

VALUES = {"module": MODULES, "experiment": EXPERIMENTS, "meal": MEALS, "origin": ORIGINS}

# How many clues of each kind. Close to v1: its easy puzzles had 10-12 clues,
# only "is" and "same". Its hard ones added "not" and adjacency clues.
RECIPES = {
    "easy": {"is": 6, "same": 5},
    "hard": {"is": 4, "same": 4, "not": 1, "differ": 1, "next": 1, "next_job": 1},
}

# ── Clue -> English ───────────────────────────────────────────

_JOB = {"botany": "botanist", "robotics": "roboticist",
        "geology": "geologist", "physics": "physicist"}

_DOES = {
    "module": "lives in module {}", "experiment": "runs the {} experiment",
    "meal": "eats {}", "origin": "is from {}",
}
_DOES_NOT = {
    "module": "does not live in module {}", "experiment": "does not run the {} experiment",
    "meal": "does not eat {}", "origin": "is not from {}",
}


def _someone(attr, value):
    """Describe a person by one of their values, e.g. "The geologist"."""
    if attr == "experiment":
        return f"The {_JOB[value]}"
    return {"module": "The astronaut in module {}", "origin": "The astronaut from {}",
            "meal": "The astronaut who eats {}"}[attr].format(value)


def clue_text(clue):
    kind = clue[0]
    if kind == "is":
        _, person, attr, value = clue
        return f"{person} {_DOES[attr].format(value)}."
    if kind == "not":
        _, person, attr, value = clue
        return f"{person} {_DOES_NOT[attr].format(value)}."
    if kind == "same":
        _, first, (attr, value) = clue
        return f"{_someone(*first)} {_DOES[attr].format(value)}."
    if kind == "differ":
        _, first, (attr, value) = clue
        return f"{_someone(*first)} {_DOES_NOT[attr].format(value)}."
    if kind == "next":
        _, a, b = clue
        return f"{a} lives in the module adjacent to {b}'s."
    if kind == "next_job":
        _, job, person = clue
        return f"The {_JOB[job]}'s module is adjacent to {person}'s module."
    raise ValueError(f"unknown clue: {clue}")


# ── Clue -> solver constraint ─────────────────────────────────

def clue_constraint(clue):
    kind = clue[0]
    if kind == "is":
        return direct(*clue[1:])
    if kind == "not":
        return exclusion(*clue[1:])
    if kind == "same":
        return relational(*clue[1], *clue[2])
    if kind == "differ":
        return relational_excl(*clue[1], *clue[2])
    if kind == "next":
        return adj_people(*clue[1:])
    if kind == "next_job":
        return adj_experiment(*clue[1:])
    raise ValueError(f"unknown clue: {clue}")


# ── Making puzzles ────────────────────────────────────────────

def random_answer(rng):
    answer = {p: {} for p in PEOPLE}
    for attr in ATTRIBUTES:
        for person, value in zip(PEOPLE, rng.sample(VALUES[attr], 4)):
            answer[person][attr] = value
    return answer


def true_clues(answer):
    """Every clue that is true for this answer, grouped by kind."""
    clues = {kind: [] for kind in ["is", "not", "same", "differ", "next", "next_job"]}

    for person in PEOPLE:
        for attr in ATTRIBUTES:
            for value in VALUES[attr]:
                kind = "is" if answer[person][attr] == value else "not"
                clues[kind].append((kind, person, attr, value))

    for attr1, attr2 in combinations(ATTRIBUTES, 2):
        for p in PEOPLE:
            for q in PEOPLE:
                kind = "same" if p == q else "differ"
                clues[kind].append((kind, (attr1, answer[p][attr1]), (attr2, answer[q][attr2])))

    for p, q in combinations(PEOPLE, 2):
        if adjacent(answer[p]["module"], answer[q]["module"]):
            clues["next"].append(("next", p, q))
            clues["next_job"].append(("next_job", answer[p]["experiment"], q))
            clues["next_job"].append(("next_job", answer[q]["experiment"], p))
    return clues


def make_puzzle(rng, difficulty):
    while True:
        answer = random_answer(rng)
        available = true_clues(answer)

        clues = []
        for kind, how_many in RECIPES[difficulty].items():
            clues += rng.sample(available[kind], how_many)
        rng.shuffle(clues)

        solutions = AstronautCSP([clue_constraint(c) for c in clues]).find_all_solutions()
        if len(solutions) == 1:
            return {
                "difficulty": difficulty,
                "solution": solutions[0],
                "clues": clues,
                "phrasings": {"canonical": [clue_text(c) for c in clues]},
            }


def make_puzzles(n, seed):
    """n puzzles, alternating easy and hard. The same seed always gives the same list."""
    rng = random.Random(seed)
    puzzles = []
    seen = set()
    while len(puzzles) < n:
        puzzle = make_puzzle(rng, ["easy", "hard"][len(puzzles) % 2])
        key = frozenset(puzzle["clues"])
        if key not in seen:
            seen.add(key)
            puzzles.append({"id": f"G{len(puzzles) + 1:03d}", **puzzle})
    return puzzles


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=110)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--out", default="puzzles/generated.json")
    args = parser.parse_args()

    puzzles = make_puzzles(args.n, args.seed)
    data = {"seed": args.seed, "puzzles": puzzles}
    Path(args.out).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Saved {len(puzzles)} puzzles to {args.out}")
