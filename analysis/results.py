"""
results.py — Analysis, Tables, and Figures
==========================================
Produces:
  Table 1 — Accuracy by phrasing × difficulty (2×4 grid)
  Table 2 — Within-phrasing consistency (both runs same outcome)
  Table 3 — Full raw results
  Figure 1 — Bar chart: failure rate by phrasing, split by difficulty
  Figure 2 — Bar chart: within-phrasing consistency by phrasing type
  results_report.md — Markdown summary
"""

import json
from collections import defaultdict
from pathlib import Path

# matplotlib is optional — gracefully skip if not installed
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _HAS_MPL = True
except ImportError:
    _HAS_MPL = False

PHRASING_TYPES = ["canonical", "noisy", "paraphrased"]
DIFFICULTIES   = ["easy", "hard"]
OUTCOMES       = ["correct", "wrong", "unparseable", "error"]


def _pct(n, d):
    return round(100 * n / d, 1) if d else 0


# ── Table helpers ─────────────────────────────────────────────

def _md_table(headers, rows):
    widths = [max(len(h), max((len(str(r[i])) for r in rows), default=0))
              for i, h in enumerate(headers)]
    sep = "| " + " | ".join("-" * w for w in widths) + " |"
    hdr = "| " + " | ".join(f"{h:<{w}}" for h, w in zip(headers, widths)) + " |"
    body = ["| " + " | ".join(f"{str(r[i]):<{w}}"
             for i, w in enumerate(widths)) + " |" for r in rows]
    return "\n".join([hdr, sep] + body)


def _ascii_table(headers, rows):
    widths = [max(len(h), max((len(str(r[i])) for r in rows), default=0))
              for i, h in enumerate(headers)]
    bar = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    hdr = "|" + "|".join(f" {h:<{w}} " for h, w in zip(headers, widths)) + "|"
    lines = [bar, hdr, bar]
    for r in rows:
        lines.append("|" + "|".join(f" {str(r[i]):<{w}} "
                     for i, w in enumerate(widths)) + "|")
    lines.append(bar)
    return "\n".join(lines)


# ── Aggregation ───────────────────────────────────────────────

def _accuracy_grid(results):
    """Returns {phrasing: {difficulty: (correct, total)}}"""
    grid = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in results:
        if r["outcome"] in ("dry_run",):
            continue
        p, d = r["phrasing"], r["difficulty"]
        grid[p][d][1] += 1
        if r["outcome"] == "correct":
            grid[p][d][0] += 1
    return grid


def _consistency(results):
    """
    Within-phrasing consistency: for each (puzzle_id, phrasing) pair,
    check if run 1 and run 2 gave the same outcome.
    Returns {phrasing: (consistent_pairs, total_pairs)}
    """
    pairs = defaultdict(dict)   # (puzzle_id, phrasing) -> {run: outcome}
    for r in results:
        if r["outcome"] in ("dry_run",):
            continue
        key = (r["puzzle_id"], r["phrasing"])
        pairs[key][r["run"]] = r["outcome"]

    cons = defaultdict(lambda: [0, 0])
    for (_, phrasing), runs in pairs.items():
        if 1 in runs and 2 in runs:
            cons[phrasing][1] += 1
            if runs[1] == runs[2]:
                cons[phrasing][0] += 1
    return cons


# ── Print report ──────────────────────────────────────────────

def print_report(results):
    grid = _accuracy_grid(results)
    cons = _consistency(results)

    print("\n" + "=" * 62)
    print("  LLM CONSISTENCY TEST - RESULTS REPORT")
    print("=" * 62)

    total   = sum(1 for r in results if r["outcome"] not in ("dry_run",))
    correct = sum(1 for r in results if r["outcome"] == "correct")
    print(f"\n  Total queries : {total}")
    print(f"  Correct       : {correct} ({_pct(correct, total)}%)")
    print(f"  Wrong         : {sum(1 for r in results if r['outcome']=='wrong')}")
    print(f"  Unparseable   : {sum(1 for r in results if r['outcome']=='unparseable')}")

    # Table 1 — accuracy grid
    print("\n-- Table 1: Accuracy % by Phrasing x Difficulty --")
    headers = ["Phrasing", "Easy %", "Hard %", "Overall %"]
    rows = []
    for pt in PHRASING_TYPES:
        easy_c, easy_t = grid[pt]["easy"]
        hard_c, hard_t = grid[pt]["hard"]
        rows.append([
            pt,
            f"{_pct(easy_c, easy_t)}%",
            f"{_pct(hard_c, hard_t)}%",
            f"{_pct(easy_c + hard_c, easy_t + hard_t)}%",
        ])
    print(_ascii_table(headers, rows))

    # Table 2 — consistency
    print("\n-- Table 2: Within-Phrasing Consistency --")
    headers2 = ["Phrasing", "Pairs", "Consistent", "Consistency %"]
    rows2 = []
    for pt in PHRASING_TYPES:
        c_ok, c_tot = cons[pt]
        rows2.append([pt, c_tot, c_ok, f"{_pct(c_ok, c_tot)}%"])
    print(_ascii_table(headers2, rows2))

    # Table 3 — raw
    print("\n-- Table 3: Raw Results --")
    headers3 = ["Puzzle", "Diff", "Phrasing", "Run", "Outcome"]
    rows3 = [[r["puzzle_id"], r["difficulty"], r["phrasing"],
               r["run"], r["outcome"]]
              for r in results if r["outcome"] not in ("dry_run",)]
    print(_ascii_table(headers3, rows3))
    print()


# ── Figures ───────────────────────────────────────────────────

def save_figures(results, out_dir="."):
    if not _HAS_MPL:
        print("  [figures] matplotlib not installed - skipping figures.")
        return

    grid = _accuracy_grid(results)
    cons = _consistency(results)
    out  = Path(out_dir)

    # Figure 1 — failure rate by phrasing × difficulty
    fig, ax = plt.subplots(figsize=(8, 5))
    x = range(len(PHRASING_TYPES))
    width = 0.35
    easy_fail = [100 - _pct(*grid[pt]["easy"]) for pt in PHRASING_TYPES]
    hard_fail = [100 - _pct(*grid[pt]["hard"]) for pt in PHRASING_TYPES]
    ax.bar([i - width/2 for i in x], easy_fail, width, label="Easy", color="#4C9BE8")
    ax.bar([i + width/2 for i in x], hard_fail, width, label="Hard", color="#E8654C")
    ax.set_xticks(list(x))
    ax.set_xticklabels(PHRASING_TYPES, fontsize=11)
    ax.set_ylabel("Failure Rate (%)", fontsize=12)
    ax.set_title("Figure 1 — Failure Rate by Phrasing Type and Difficulty", fontsize=13)
    ax.legend()
    ax.set_ylim(0, 105)
    fig.tight_layout()
    fig.savefig(out / "figure1_failure_rate.png", dpi=150)
    plt.close(fig)
    print(f"  Figure 1 saved -> {out / 'figure1_failure_rate.png'}")

    # Figure 2 — within-phrasing consistency
    fig, ax = plt.subplots(figsize=(8, 5))
    c_pcts = [_pct(cons[pt][0], cons[pt][1]) for pt in PHRASING_TYPES]
    colors  = ["#5DBB63", "#E8C84C", "#E8654C", "#9B59B6"]
    bars = ax.bar(PHRASING_TYPES, c_pcts, color=colors)
    ax.set_ylabel("Consistency Rate (%)", fontsize=12)
    ax.set_title("Figure 2 — Within-Phrasing Consistency (Both Runs Same Outcome)", fontsize=12)
    ax.set_ylim(0, 105)
    for bar, val in zip(bars, c_pcts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"{val}%", ha="center", va="bottom", fontsize=11)
    fig.tight_layout()
    fig.savefig(out / "figure2_consistency.png", dpi=150)
    plt.close(fig)
    print(f"  Figure 2 saved -> {out / 'figure2_consistency.png'}")


# ── Markdown report ───────────────────────────────────────────

def save_markdown_report(results, path="results_report.md"):
    grid = _accuracy_grid(results)
    cons = _consistency(results)

    total   = sum(1 for r in results if r["outcome"] not in ("dry_run",))
    correct = sum(1 for r in results if r["outcome"] == "correct")

    # Table 1
    h1 = ["Phrasing", "Easy %", "Hard %", "Overall %"]
    r1 = []
    for pt in PHRASING_TYPES:
        easy_c, easy_t = grid[pt]["easy"]
        hard_c, hard_t = grid[pt]["hard"]
        r1.append([pt,
                   f"{_pct(easy_c, easy_t)}%",
                   f"{_pct(hard_c, hard_t)}%",
                   f"{_pct(easy_c + hard_c, easy_t + hard_t)}%"])

    # Table 2
    h2 = ["Phrasing", "Pairs", "Consistent", "Consistency %"]
    r2 = [[pt, cons[pt][1], cons[pt][0], f"{_pct(cons[pt][0], cons[pt][1])}%"]
          for pt in PHRASING_TYPES]

    # Table 3 — raw
    h3 = ["Puzzle", "Difficulty", "Phrasing", "Run", "Outcome"]
    r3 = [[r["puzzle_id"], r["difficulty"], r["phrasing"], r["run"], r["outcome"]]
          for r in results if r["outcome"] not in ("dry_run",)]

    lines = [
        "# LLM Consistency Test — Results Report",
        "",
        "## Overall Summary",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Total queries | {total} |",
        f"| Correct | {correct} ({_pct(correct, total)}%) |",
        f"| Wrong | {sum(1 for r in results if r['outcome']=='wrong')} |",
        f"| Unparseable | {sum(1 for r in results if r['outcome']=='unparseable')} |",
        "",
        "## Table 1: Accuracy by Phrasing × Difficulty",
        "",
        _md_table(h1, r1),
        "",
        "## Table 2: Within-Phrasing Consistency",
        "",
        _md_table(h2, r2),
        "",
        "## Table 3: Raw Results",
        "",
        _md_table(h3, r3),
        "",
        "## Figures",
        "",
        "![Figure 1](figure1_failure_rate.png)",
        "",
        "![Figure 2](figure2_consistency.png)",
        "",
        "## Analysis",
        "",
        "> Fill in your analysis here.",
        "",
    ]
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    print(f"  Markdown report saved -> {path}")
