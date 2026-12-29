"""
english_solver.py: solve a puzzle from its English clues only.

This is a referee for the tests. It never looks at the clue data or at
solver/problems.py. The only thing it's told is which sentences are filler. It reads the sentences the LLM would read, then tries every
possible assignment. If the prompt is missing a clue, this notices.
"""
import re
from itertools import permutations

from puzzles.bank import _FILLER

PEOPLE = ["Yara", "Finn", "Leila", "Osei"]
VALUES = {
    "module":     ["Alpha", "Beta", "Gamma", "Delta"],
    "experiment": ["botany", "robotics", "geology", "physics"],
    "meal":       ["ramen", "dumplings", "flatbread", "porridge"],
    "origin":     ["Earth", "Mars", "Europa", "Titan"],
}
ATTR_OF = {v: attr for attr, values in VALUES.items() for v in values}
SPELLING = {v.lower(): v for v in ATTR_OF}      # so "Ramen" and "ramen" are the same
JOBS = {"botanist": "botany", "roboticist": "robotics",
        "geologist": "geology", "physicist": "physics"}


def read_clue(sentence):
    """Turn one sentence into (kind, who, target)."""
    words = re.findall(r"[A-Za-z]+", sentence)
    people = [w for w in words if w in PEOPLE]
    values = [SPELLING[w.lower()] for w in words if w.lower() in SPELLING]
    values = [JOBS[w] for w in words if w in JOBS] + values

    if "adjacent" in words or "next" in words:
        # either two people, or a job and a person
        first, second = people if len(people) == 2 else (values[0], people[0])
        return "adjacent", first, [second]

    kind = "not" if "not" in words else "is"
    if people:
        return kind, people[0], values
    return kind, values[0], values[1:]


def solve_english(sentences):
    """Return every assignment that fits. There are 24^4 = 331,776 to rule out.

    One attribute is added at a time, dropping whatever already breaks a clue."""
    clues = [read_clue(s) for s in sentences if s not in _FILLER]

    # where[x] = seat number (0-3) of the person who is x, or has value x.
    # The four people sit in fixed seats, and each attribute is shuffled over them.
    base = {p: i for i, p in enumerate(PEOPLE)}

    def fits(where):
        for kind, who, targets in clues:
            if who not in where or any(t not in where for t in targets):
                continue            # not decided yet
            if kind == "is" and where[who] != where[targets[0]]:
                return False
            if kind == "not" and any(where[who] == where[t] for t in targets):
                return False
            if kind == "adjacent":
                modules = {where[m]: n for n, m in enumerate(VALUES["module"])}
                if len(modules) == 4 and abs(modules[where[who]] - modules[where[targets[0]]]) != 1:
                    return False
        return True

    partial = [base]
    for attr, values in VALUES.items():
        bigger = []
        for where in partial:
            for seats in permutations(range(4)):
                new = {**where, **dict(zip(values, seats))}
                if fits(new):
                    bigger.append(new)
        partial = bigger

    return [{p: {attr: next(v for v in values if where[v] == i)
                 for attr, values in VALUES.items()}
             for i, p in enumerate(PEOPLE)}
            for where in partial]
