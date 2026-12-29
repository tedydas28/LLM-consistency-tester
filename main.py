"""
main.py - Entry Point
=====================
Usage:
    python main.py --set v2 --n 20 --dry-run   # check the pipeline, no API calls
    python main.py --set v2 --n 20             # pilot: 20 puzzles x 3 wordings
    python main.py --set v2 --n 20 --model openai/gpt-oss-20b

    python main.py                             # the original 8 puzzles (v1)
    python main.py --solver-only               # print v1 solutions & exit
    python main.py --load results_clean.json   # re-run the analysis on saved results
"""

import argparse
import json
from pathlib import Path

from puzzles.loader import load_puzzles
from rephraser.variants import generate_all_variants
from llm.tester import query_all, has_api_key, MODELS
from analysis.results import print_report, save_figures, save_markdown_report

GENERATED = Path(__file__).parent / "puzzles" / "generated.json"


def parse_args():
    p = argparse.ArgumentParser(description="LLM Consistency Tester - Astronaut CSP")
    p.add_argument("--set", choices=["v1", "v2"], default="v1",
                   help="v1 = the original 8 puzzles, v2 = generated puzzles")
    p.add_argument("--n", type=int, default=20,
                   help="v2 only: how many puzzles to use (default: 20, the pilot)")
    p.add_argument("--model", choices=MODELS, default=MODELS[0])
    p.add_argument("--solver-only", action="store_true",
                   help="Run Prolog solver only; print v1 solutions and exit")
    p.add_argument("--dry-run", action="store_true",
                   help="Skip API calls and write no files")
    p.add_argument("--load", metavar="FILE",
                   help="Load saved results JSON and re-run analysis")
    p.add_argument("--out", help="Output path for results JSON")
    return p.parse_args()


def load_v1():
    print("\n--- Step 1: Prolog Solver ---")
    print("  Loading puzzles and verifying solutions via SWI-Prolog...")
    puzzles = load_puzzles(verify_unique=True)

    print(f"\n  {'ID':<4} {'Difficulty':<10} {'Solutions':<12} {'Yara module'}")
    print("  " + "-" * 50)
    for p in puzzles:
        print(f"  {p['id']:<4} {p['difficulty']:<10} {p['num_solutions']:<12} "
              f"{p['solution']['Yara']['module']}")
    return puzzles


def load_v2(n):
    """The first n generated puzzles. The tests check that each has one answer."""
    print("\n--- Step 1: Generated Puzzles ---")
    puzzles = json.loads(GENERATED.read_text(encoding="utf-8"))["puzzles"][:n]
    print(f"  Loaded {len(puzzles)} puzzles from {GENERATED.name}")
    return puzzles


def report(results):
    print("\n--- Analysis ---")
    print_report(results)
    # The figures and results_report.md belong to v1, so v2 must not replace them.
    if any(r["puzzle_id"].startswith("G") for r in results):
        return
    save_figures(results)
    save_markdown_report(results)


def main():
    args = parse_args()

    print("\n" + "=" * 60)
    print("  LLM CONSISTENCY TESTER - ASTRONAUT CSP PUZZLES")
    print("=" * 60)

    # Saved results already hold their scores, so no solver or API key is needed.
    if args.load:
        results = json.loads(Path(args.load).read_text(encoding="utf-8"))
        print(f"\n  Loaded {len(results)} results from {args.load}")
        report(results)
        return

    if not (args.dry_run or args.solver_only or has_api_key()):
        raise SystemExit("\n  No Groq API key found. Copy .env.example to .env and put your key in it.")

    # ── Step 1: Puzzles ───────────────────────────────────────
    use_v2 = args.set == "v2" and not args.solver_only
    puzzles = load_v2(args.n) if use_v2 else load_v1()

    if args.solver_only:
        print("\n  Full solutions:")
        for p in puzzles:
            print(f"\n  [{p['id']}] {p['difficulty'].upper()}")
            for person, attrs in p["solution"].items():
                print(f"    {person:6s}: {attrs}")
        print("\n  [--solver-only] Done.")
        return

    # ── Step 2: Prompts ───────────────────────────────────────
    # v2 asks each question once: more puzzles tell us more than repeats do.
    print("\n--- Step 2: Variant Generator ---")
    variants = generate_all_variants(puzzles, runs=[1]) if use_v2 else generate_all_variants(puzzles)
    print(f"  Generated {len(variants)} prompts from {len(puzzles)} puzzles")

    if args.dry_run:
        print("\n--- Step 3: DRY RUN ---")
        query_all(variants, model=args.model, dry_run=True)
        print("\n  Dry run finished. No API calls made, no files written.")
        return

    # ── Step 3: Query the LLM ─────────────────────────────────
    short_name = args.model.split("/")[-1]
    out = Path(args.out or (f"results_v2_{short_name}.json" if use_v2 else "results.json"))

    # v2 picks up where it stopped: anything already answered is kept, errors are retried.
    results = []
    if use_v2 and out.exists():
        wanted = {v["prompt"] for v in variants}
        saved = json.loads(out.read_text(encoding="utf-8"))
        if any(r["model"] != args.model or r["prompt"] not in wanted for r in saved):
            raise SystemExit(f"\n  {out} is from a different model or puzzle set. "
                             "Use --out to choose another file.")
        results = [r for r in saved if r["outcome"] != "error"]
        done = {r["prompt"] for r in results}
        variants = [v for v in variants if v["prompt"] not in done]
        print(f"  {len(results)} already answered in {out}, {len(variants)} to go")

    def save(result):
        results.append(result)
        out.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print(f"\n--- Step 3: LLM Queries [{args.model}] ---")
    query_all(variants, model=args.model, on_result=save)
    print(f"\n  Results saved -> {out}")

    report(results)


if __name__ == "__main__":
    main()
