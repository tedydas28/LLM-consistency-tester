"""
problems.py — Constraint Sets for All 8 Astronaut Puzzles
==========================================================
Each puzzle's constraint list encodes its canonical clues using the
factory functions from solver.csp.  The constraint order matches the
canonical phrasing in puzzles/bank.py.
"""

from solver.csp import (
    direct, exclusion, exclusion_multi,
    relational, relational_excl,
    adj_people, adj_experiment,
)

PUZZLE_CONSTRAINTS = {

    # ── E1 — First Rotation ───────────────────────────────────────────────────
    # Solution: Yara:Alpha/botany/ramen/Earth  Finn:Beta/robotics/dumplings/Mars
    #           Leila:Gamma/geology/flatbread/Europa  Osei:Delta/physics/porridge/Titan
    "E1": [
        direct('Yara',  'experiment', 'botany'),
        direct('Leila', 'experiment', 'geology'),
        direct('Leila', 'origin',     'Europa'),
        relational('experiment', 'geology',  'meal',   'flatbread'),
        direct('Finn',  'module',     'Beta'),
        relational('module',     'Beta',     'meal',   'dumplings'),
        relational('experiment', 'physics',  'module', 'Delta'),
        direct('Osei',  'origin',     'Titan'),
        relational('origin',     'Earth',    'module', 'Alpha'),
        direct('Osei',  'meal',       'porridge'),
    ],

    # ── E2 — Night Shift ──────────────────────────────────────────────────────
    # Solution: Yara:Beta/physics/porridge/Titan  Finn:Alpha/geology/flatbread/Europa
    #           Leila:Delta/botany/ramen/Earth     Osei:Gamma/robotics/dumplings/Mars
    "E2": [
        direct('Leila', 'experiment', 'botany'),
        direct('Finn',  'origin',     'Europa'),
        direct('Finn',  'experiment', 'geology'),
        relational('module',     'Gamma',    'meal',   'dumplings'),
        direct('Yara',  'origin',     'Titan'),
        direct('Osei',  'module',     'Gamma'),
        relational('origin',     'Earth',    'meal',   'ramen'),
        relational('experiment', 'physics',  'meal',   'porridge'),
        direct('Leila', 'module',     'Delta'),
        direct('Yara',  'module',     'Beta'),
    ],

    # ── E3 — Greenhouse Crew ─────────────────────────────────────────────────
    # Solution: Yara:Gamma/robotics/dumplings/Mars  Finn:Delta/physics/porridge/Earth
    #           Leila:Alpha/botany/ramen/Titan       Osei:Beta/geology/flatbread/Europa
    "E3": [
        direct('Leila', 'experiment', 'botany'),
        direct('Osei',  'origin',     'Europa'),
        relational('experiment', 'geology',  'meal',   'flatbread'),
        direct('Finn',  'module',     'Delta'),
        relational('module',     'Alpha',    'meal',   'ramen'),
        direct('Yara',  'origin',     'Mars'),
        relational('experiment', 'physics',  'module', 'Delta'),
        relational('module',     'Gamma',    'meal',   'dumplings'),
        direct('Osei',  'experiment', 'geology'),
        direct('Leila', 'module',     'Alpha'),
        direct('Leila', 'origin',     'Titan'),
    ],

    # ── E4 — Titan Transfer ──────────────────────────────────────────────────
    # Solution: Yara:Delta/geology/flatbread/Europa  Finn:Alpha/botany/ramen/Earth
    #           Leila:Beta/physics/porridge/Titan     Osei:Gamma/robotics/dumplings/Mars
    "E4": [
        direct('Finn',  'experiment', 'botany'),
        direct('Yara',  'origin',     'Europa'),
        relational('experiment', 'geology',  'meal',   'flatbread'),
        direct('Leila', 'module',     'Beta'),
        relational('module',     'Alpha',    'meal',   'ramen'),
        direct('Osei',  'origin',     'Mars'),
        relational('experiment', 'physics',  'meal',   'porridge'),
        direct('Leila', 'origin',     'Titan'),
        direct('Yara',  'experiment', 'geology'),
        relational('origin',     'Earth',    'module', 'Alpha'),
        relational('module',     'Gamma',    'origin', 'Mars'),
        relational('experiment', 'physics',  'origin', 'Titan'),
    ],

    # ── H1 — Adjacent Labs ───────────────────────────────────────────────────
    # Solution: Yara:Beta/geology/flatbread/Mars   Finn:Alpha/robotics/ramen/Earth
    #           Leila:Delta/botany/porridge/Europa  Osei:Gamma/physics/dumplings/Titan
    "H1": [
        direct('Leila', 'experiment', 'botany'),
        direct('Osei',  'origin',     'Titan'),
        relational('experiment', 'physics',  'meal',   'dumplings'),
        relational('origin',     'Earth',    'module', 'Alpha'),
        direct('Yara',  'origin',     'Mars'),
        adj_experiment('geology', 'Finn'),
        direct('Leila', 'origin',     'Europa'),
        relational('module',     'Alpha',    'meal',   'ramen'),
        relational('experiment', 'geology',  'meal',   'flatbread'),
        exclusion_multi('Osei',  'module',   ['Alpha', 'Beta']),
        direct('Leila', 'module',     'Delta'),
    ],

    # ── H2 — Orbital Chain ───────────────────────────────────────────────────
    # Solution: Yara:Alpha/physics/ramen/Titan  Finn:Gamma/geology/flatbread/Europa
    #           Leila:Beta/robotics/dumplings/Mars  Osei:Delta/botany/porridge/Earth
    "H2": [
        direct('Osei',  'experiment', 'botany'),
        direct('Finn',  'origin',     'Europa'),
        relational('experiment', 'geology',  'meal',   'flatbread'),
        relational('experiment', 'physics',  'module', 'Alpha'),
        direct('Osei',  'origin',     'Earth'),
        relational('module',     'Beta',     'meal',   'dumplings'),
        adj_people('Leila', 'Yara'),
        adj_people('Finn',  'Leila'),
        relational('experiment', 'botany',   'meal',   'porridge'),
        direct('Yara',  'origin',     'Titan'),
        direct('Yara',  'module',     'Alpha'),
    ],

    # ── H3 — Europa Chain ────────────────────────────────────────────────────
    # Solution: Yara:Delta/robotics/porridge/Europa  Finn:Beta/botany/ramen/Earth
    #           Leila:Alpha/physics/dumplings/Titan   Osei:Gamma/geology/flatbread/Mars
    "H3": [
        direct('Finn',  'experiment', 'botany'),
        relational_excl('origin',    'Europa', 'meal',   'flatbread'),
        relational_excl('origin',    'Europa', 'module', 'Gamma'),
        direct('Leila', 'origin',     'Titan'),
        relational('experiment', 'geology',   'meal',   'flatbread'),
        relational('experiment', 'physics',   'module', 'Alpha'),
        adj_people('Leila', 'Finn'),
        direct('Osei',  'origin',     'Mars'),
        relational('origin',     'Earth',     'meal',   'ramen'),
        exclusion_multi('Yara',  'module',    ['Alpha', 'Beta']),
        direct('Leila', 'module',     'Alpha'),
        direct('Yara',  'meal',       'porridge'),
    ],

    # ── H4 — Deep Orbit ──────────────────────────────────────────────────────
    # Solution: Yara:Gamma/physics/dumplings/Europa  Finn:Delta/geology/porridge/Titan
    #           Leila:Alpha/robotics/ramen/Earth      Osei:Beta/botany/flatbread/Mars
    "H4": [
        direct('Osei',  'experiment', 'botany'),
        direct('Leila', 'origin',     'Earth'),
        relational('experiment', 'geology',  'meal',   'porridge'),
        direct('Yara',  'origin',     'Europa'),
        relational('module',     'Alpha',    'meal',   'ramen'),
        adj_people('Osei',  'Leila'),
        adj_people('Finn',  'Yara'),
        relational('experiment', 'physics',  'meal',   'dumplings'),
        relational('origin',     'Titan',    'module', 'Delta'),
        exclusion('Osei', 'module', 'Alpha'),
        direct('Finn',  'module',     'Delta'),
        relational('module',     'Gamma',    'meal',   'dumplings'),
    ],
}
