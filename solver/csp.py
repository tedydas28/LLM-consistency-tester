"""
csp.py — Astronaut CSP Solver with MRV + Forward Checking
==========================================================
Backtracking search from scratch — no external CSP libraries.

Variables  : (person, attribute) pairs — 16 total.
Domains    : per-attribute value lists, shrunk via forward checking.
Constraints: list of fn(partial_assignment) -> bool.
             A constraint returns False only when positively violated;
             returns True if unsatisfied but not yet determinable.

Search improvements over naive backtracking:
  MRV     — at each step pick the (person, attr) pair whose remaining
             domain is smallest (Minimum Remaining Values heuristic).
  Forward — after assigning (person, attr) = value, remove that value
  checking  from all other people's domain for the same attribute
             (all-different propagation). If any domain empties, prune
             the branch immediately without recursing further.
"""

PEOPLE      = ['Yara', 'Finn', 'Leila', 'Osei']
ATTRIBUTES  = ['module', 'experiment', 'meal', 'origin']
MODULES     = ['Alpha', 'Beta', 'Gamma', 'Delta']
EXPERIMENTS = ['botany', 'robotics', 'geology', 'physics']
MEALS       = ['ramen', 'dumplings', 'flatbread', 'porridge']
ORIGINS     = ['Earth', 'Mars', 'Europa', 'Titan']

_MOD_POS = {'Alpha': 1, 'Beta': 2, 'Gamma': 3, 'Delta': 4}
_N_VARS  = len(PEOPLE) * len(ATTRIBUTES)   # 16


def adjacent(m1, m2):
    """True iff module positions differ by exactly 1."""
    return abs(_MOD_POS[m1] - _MOD_POS[m2]) == 1


# ── Domain helpers ────────────────────────────────────────────

def _initial_domains():
    return {
        p: {
            'module':     list(MODULES),
            'experiment': list(EXPERIMENTS),
            'meal':       list(MEALS),
            'origin':     list(ORIGINS),
        }
        for p in PEOPLE
    }


def _copy_domains(domains):
    return {p: {a: list(v) for a, v in attrs.items()}
            for p, attrs in domains.items()}


# ── CSP solver ────────────────────────────────────────────────

class AstronautCSP:
    """
    Backtracking CSP solver for the astronaut puzzle.

    Usage:
        from solver.problems import PUZZLE_CONSTRAINTS
        csp  = AstronautCSP(PUZZLE_CONSTRAINTS['E1'])
        sol  = csp.solve()           # nested dict or None
        ok   = csp.verify(solution)  # True / False
        all_ = csp.find_all_solutions()
    """

    def __init__(self, constraints):
        self.constraints = constraints

    # ── Public API ────────────────────────────────────────────

    def solve(self):
        """Return first solution as {person: {attr: val}}, or None."""
        return self._search({}, _initial_domains())

    def find_all_solutions(self):
        """Return every solution — used for uniqueness checks."""
        return self._search_all({}, _initial_domains())

    def verify(self, solution):
        """
        Return True if solution satisfies all constraints.
        Accepts both nested {person: {attr: val}} and flat {(p,a): v} dicts.
        """
        if not solution:
            return False
        flat = _nested_to_flat(solution) if _is_nested(solution) else dict(solution)
        return all(c(flat) for c in self.constraints)

    # ── Backtracking search ───────────────────────────────────

    def _search(self, assignment, domains):
        if len(assignment) == _N_VARS:
            return _flat_to_nested(assignment)

        person, attr = self._mrv(assignment, domains)

        for value in list(domains[person][attr]):
            if self._consistent(assignment, person, attr, value):
                assignment[(person, attr)] = value
                saved = _copy_domains(domains)

                if self._forward_check(domains, person, attr, value):
                    result = self._search(assignment, domains)
                    if result is not None:
                        return result

                del assignment[(person, attr)]
                for p in PEOPLE:
                    domains[p] = saved[p]

        return None

    def _search_all(self, assignment, domains):
        if len(assignment) == _N_VARS:
            return [_flat_to_nested(dict(assignment))]

        person, attr = self._mrv(assignment, domains)
        solutions = []

        for value in list(domains[person][attr]):
            if self._consistent(assignment, person, attr, value):
                assignment[(person, attr)] = value
                saved = _copy_domains(domains)

                if self._forward_check(domains, person, attr, value):
                    solutions.extend(self._search_all(assignment, domains))

                del assignment[(person, attr)]
                for p in PEOPLE:
                    domains[p] = saved[p]

        return solutions

    # ── MRV heuristic ─────────────────────────────────────────

    def _mrv(self, assignment, domains):
        """
        Minimum Remaining Values: return the unassigned (person, attr)
        pair whose current domain is smallest.
        """
        best, best_size = None, float('inf')
        for p in PEOPLE:
            for a in ATTRIBUTES:
                if (p, a) not in assignment:
                    size = len(domains[p][a])
                    if size < best_size:
                        best_size, best = size, (p, a)
        return best

    # ── Forward checking ──────────────────────────────────────

    def _forward_check(self, domains, person, attr, value):
        """
        Remove value from every other person's domain for attr.
        Returns False if any domain is wiped out (dead end).
        Modifies domains in place — caller saves/restores on backtrack.
        """
        for other in PEOPLE:
            if other != person and value in domains[other][attr]:
                domains[other][attr].remove(value)
                if not domains[other][attr]:
                    return False
        return True

    # ── Constraint checking ───────────────────────────────────

    def _consistent(self, assignment, person, attr, value):
        """Check all constraints with the proposed assignment extension."""
        test = dict(assignment)
        test[(person, attr)] = value
        return all(c(test) for c in self.constraints)


# ── Assignment format conversions ─────────────────────────────

def _flat_to_nested(flat):
    """Convert {(person, attr): val} → {person: {attr: val}}."""
    nested = {p: {} for p in PEOPLE}
    for (person, attr), val in flat.items():
        nested[person][attr] = val
    return nested


def _nested_to_flat(nested):
    """Convert {person: {attr: val}} → {(person, attr): val}."""
    return {(p, a): v for p, attrs in nested.items() for a, v in attrs.items()}


def _is_nested(solution):
    return isinstance(next(iter(solution)), str)


# ── Constraint factories ──────────────────────────────────────
#
# Each factory returns a function  c(assignment) -> bool.
# The assignment dict maps (person, attr) -> value and may be partial.
# A constraint returns False only when POSITIVELY VIOLATED; it returns
# True if the relevant variables haven't been assigned yet.

def direct(person, attr, value):
    """person.attr must equal value."""
    def c(a):
        v = a.get((person, attr))
        return v is None or v == value
    c.__name__ = f'{person}.{attr}=={value!r}'
    return c


def exclusion(person, attr, value):
    """person.attr must NOT equal value."""
    def c(a):
        v = a.get((person, attr))
        return v is None or v != value
    c.__name__ = f'{person}.{attr}!={value!r}'
    return c


def exclusion_multi(person, attr, values):
    """person.attr must not be any of values."""
    vset = frozenset(values)
    def c(a):
        v = a.get((person, attr))
        return v is None or v not in vset
    c.__name__ = f'{person}.{attr} not in {list(values)}'
    return c


def relational(attr1, val1, attr2, val2):
    """
    Bidirectional relational constraint:
      whoever has attr1=val1 must also have attr2=val2, and vice versa.
    Encodes clues such as 'The geologist eats flatbread.'
    """
    def c(a):
        for p in PEOPLE:
            v1 = a.get((p, attr1))
            v2 = a.get((p, attr2))
            if v1 == val1 and v2 is not None and v2 != val2:
                return False
            if v2 == val2 and v1 is not None and v1 != val1:
                return False
        return True
    c.__name__ = f'{attr1}=={val1!r} <-> {attr2}=={val2!r}'
    return c


def relational_excl(attr1, val1, attr2, val2):
    """
    Bidirectional exclusion constraint:
      whoever has attr1=val1 must NOT have attr2=val2, and vice versa.
    Encodes clues such as 'The Europa astronaut does not eat flatbread.'
    """
    def c(a):
        for p in PEOPLE:
            v1 = a.get((p, attr1))
            v2 = a.get((p, attr2))
            if v1 == val1 and v2 is not None and v2 == val2:
                return False
            if v2 == val2 and v1 is not None and v1 == val1:
                return False
        return True
    c.__name__ = f'{attr1}=={val1!r} <-> {attr2}!={val2!r}'
    return c


def adj_people(person1, person2):
    """
    Positional constraint: person1 and person2 must be in adjacent modules.
    """
    def c(a):
        m1 = a.get((person1, 'module'))
        m2 = a.get((person2, 'module'))
        if m1 is not None and m2 is not None:
            return adjacent(m1, m2)
        return True
    c.__name__ = f'adjacent({person1},{person2})'
    return c


def adj_experiment(experiment, person):
    """
    Positional constraint: the astronaut running `experiment` is in a module
    adjacent to `person`'s module.  If the geologist IS `person`, the clue
    is unsatisfiable (a person can't be adjacent to themselves), so it fails.
    """
    def c(a):
        p2_mod = a.get((person, 'module'))
        for p in PEOPLE:
            if a.get((p, 'experiment')) == experiment:
                p_mod = a.get((p, 'module'))
                if p_mod is not None and p2_mod is not None:
                    return p != person and adjacent(p_mod, p2_mod)
        return True
    c.__name__ = f'adjacent(exp={experiment!r},{person})'
    return c
