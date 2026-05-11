"""
main.py - Entry Point
=====================
Usage:
    python main.py                     # full run
    python main.py --solver-only       # run Prolog solver, print solutions & exit
    python main.py --dry-run           # skip API calls, validate pipeline
    python main.py --load results.json # load saved results, re-run analysis only
"""

import argparse
import json
from pathlib import Path

from puzzles.loader import load_puzzles
from rephraser.variants import generate_all_variants
from llm.tester import query_all, _MODEL_NAME
from analysis.results import print_report, save_figures, save_markdown_report


def parse_args():
    p = argparse.ArgumentParser(description="LLM Consistency Tester - Astronaut CSP")
    p.add_argument("--solver-only", action="store_true",
                   help="Run Prolog solver only; print solutions and exit")
    p.add_argument("--dry-run", action="store_true",
                   help="Skip API calls (test pipeline without using quota)")
    p.add_argument("--load", metavar="FILE",
                   help="Load saved results JSON and re-run analysis")
    p.add_argument("--out", default="results.json",
                   help="Output path for results JSON (default: results.json)")
    return p.parse_args()


def main():
    args = parse_args()

    print("\n" + "=" * 60)
    print("  LLM CONSISTENCY TESTER - ASTRONAUT CSP PUZZLES")
    print("=" * 60)

    # ── Step 1: Prolog solver ─────────────────────────────────
    print("\n--- Step 1: Prolog Solver ---")
    print("  Loading puzzles and verifying solutions via SWI-Prolog...")
    puzzles = load_puzzles(verify_unique=True)

    print(f"\n  {'ID':<4} {'Difficulty':<10} {'Solutions':<12} {'Yara module'}")
    print("  " + "-" * 50)
    for p in puzzles:
        sol = p["solution"]
        yara_mod = sol["Yara"]["module"] if sol else "???"
        print(f"  {p['id']:<4} {p['difficulty']:<10} {p['num_solutions']:<12} {yara_mod}")

    if args.solver_only:
        print("\n  Full solutions:")
        for p in puzzles:
            print(f"\n  [{p['id']}] {p['difficulty'].upper()}")
            for person, attrs in p["solution"].items():
                print(f"    {person:6s}: {attrs}")
        print("\n  [--solver-only] Done.")
        return

    # ── Step 2: Variant generation ────────────────────────────
    print("\n--- Step 2: Variant Generator ---")
    variants = generate_all_variants(puzzles)
    print(f"  Generated {len(variants)} variants "
          f"(8 puzzles x 3 phrasings x 2 runs)\n")

    # ── Step 3: Query LLM or load saved results ───────────────
    if args.load:
        print(f"--- Step 3: Loading results from {args.load} ---")
        results = json.loads(Path(args.load).read_text(encoding="utf-8"))
        print(f"  Loaded {len(results)} results.\n")
    else:
        mode = "DRY RUN" if args.dry_run else _MODEL_NAME
        print(f"--- Step 3: LLM Queries [{mode}] ---")
        results = query_all(variants, dry_run=args.dry_run)
        Path(args.out).write_text(
            json.dumps(results, indent=2), encoding="utf-8"
        )
        print(f"\n  Results saved -> {args.out}")

    # ── Step 4: Analysis ──────────────────────────────────────
    print("\n--- Step 4: Analysis ---")
    print_report(results)
    save_figures(results)
    save_markdown_report(results)


if __name__ == "__main__":
    main()