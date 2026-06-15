# analyse_results.py
# Loads all experiment results and generates the final comparison tables.
# Run this after all experiments AND LLM-as-Judge evaluation are complete.
#
# Usage:
#   python analyse_results.py

import os
import json
import statistics
from collections import defaultdict


RESULTS_DIR = "results"

METHOD_LABELS = {
    "single_llm":   "Method 1: Single LLM",
    "sequential":   "Method 2: Sequential",
    "adversarial":  "Method 3: Adversarial",
    "self_refine":  "Method 4: Self-Refine"
}

METHOD_ORDER  = ["single_llm", "sequential", "adversarial", "self_refine"]
DOMAIN_ORDER  = ["startup", "research", "software"]


def load_all_results(results_dir: str) -> list:
    results = []
    for root, dirs, files in os.walk(results_dir):
        dirs[:] = [d for d in dirs if d != 'old']  # skip 'old' subdirectory if it exists
        for f in files:
            if f.endswith(".json") and not f.startswith("summary") and not f.startswith("self_refine_summary"):
                filepath = os.path.join(root, f)
                with open(filepath, "r", encoding="utf-8") as fp:
                    try:
                        data = json.load(fp)
                        results.append(data)
                    except Exception as e:
                        print(f"Could not load {f}: {e}")
    return results


def build_score_matrix(results: list) -> dict:
    scores = defaultdict(lambda: defaultdict(list))

    for r in results:
        if "metadata" in r:
            method = r["metadata"]["method"]
            domain = r["metadata"]["domain"]
            automated = r.get("automated_metrics", {})
        elif r.get("method") == "self_refine":
            method = r.get("method")
            domain = r.get("domain")
            automated = r.get("automated_metrics", {})
        else:
            continue  # skip files that don't match expected structure

        if not method or not domain:
            continue

        judge = r.get("llm_judge", {})

        scores[method][domain].append({
            "composite_automated": automated.get("composite_automated_score"),
            "completeness":        automated.get("structural_completeness", {}).get("score"),
            "coherence_auto":      automated.get("coherence", {}).get("score"),
            "word_count":          automated.get("output_length", {}).get("word_count"),
            "llm_judge_overall":   judge.get("overall"),
            "llm_judge_quality":   judge.get("scores", {}).get("quality"),
            "llm_judge_usefulness":judge.get("scores", {}).get("usefulness"),
            "llm_judge_coherence": judge.get("scores", {}).get("coherence"),
            "llm_judge_faithful":  judge.get("scores", {}).get("faithfulness"),
            "revision_delta":      automated.get("revision_delta", {}).get("score")
        })

    return scores


def avg(values: list) -> str:
    clean = [v for v in values if v is not None]
    if not clean:
        return "N/A"
    return f"{statistics.mean(clean):.2f}"


def print_coverage(scores: dict):
    print("\n" + "="*95)
    print("DATA COVERAGE (results per cell, target = 5)")
    print("="*95)
    print(f"{'Domain':<12} {'Single LLM':>14} {'Sequential':>14} {'Adversarial':>14} {'Self-Refine':>14}")
    print("-"*95)
    for domain in DOMAIN_ORDER:
        row = [len(scores[m][domain]) for m in METHOD_ORDER]
        judged = [len([s for s in scores[m][domain] if s["llm_judge_overall"] is not None])
                  for m in METHOD_ORDER]
        print(f"{domain:<12} {row[0]:>5}({judged[0]}j)    {row[1]:>5}({judged[1]}j)    {row[2]:>5}({judged[2]}j)    {row[3]:>5}({judged[3]}j)")
    print("  (j = judged by LLM-as-Judge)")
    print("="*95)


def print_automated_table(scores: dict):
    print("\n" + "="*95)
    print("TABLE 1 — AUTOMATED METRICS (Composite Score 0-1)")
    print("="*95)
    print(f"{'Domain':<12} {'Single LLM':>14} {'Sequential':>14} {'Adversarial':>14} {'Self-Refine':>14}")
    print("-"*95)

    all_scores = defaultdict(list)

    for domain in DOMAIN_ORDER:
        row = []
        for method in METHOD_ORDER:
            vals = [s["composite_automated"] for s in scores[method][domain]]
            a = avg(vals)
            row.append(a)
            if a != "N/A":
                all_scores[method].append(float(a))
        print(f"{domain:<12} {row[0]:>14} {row[1]:>14} {row[2]:>14} {row[3]:>14}")

    print("-"*95)
    averages = [avg(all_scores[m]) for m in METHOD_ORDER]
    print(f"{'AVERAGE':<12} {averages[0]:>14} {averages[1]:>14} {averages[2]:>14} {averages[3]:>14}")
    print("="*95)


def print_judge_table(scores: dict):
    print("\n" + "="*95)
    print("TABLE 2 — LLM-AS-JUDGE SCORES (Overall Quality 1-5)")
    print("="*95)
    print(f"{'Domain':<12} {'Single LLM':>14} {'Sequential':>14} {'Adversarial':>14} {'Self-Refine':>14}")
    print("-"*95)

    all_scores = defaultdict(list)

    for domain in DOMAIN_ORDER:
        row = []
        for method in METHOD_ORDER:
            vals = [s["llm_judge_overall"] for s in scores[method][domain]]
            a = avg(vals)
            row.append(a)
            if a != "N/A":
                all_scores[method].append(float(a))
        print(f"{domain:<12} {row[0]:>14} {row[1]:>14} {row[2]:>14} {row[3]:>14}")

    print("-"*95)
    averages = [avg(all_scores[m]) for m in METHOD_ORDER]
    print(f"{'AVERAGE':<12} {averages[0]:>14} {averages[1]:>14} {averages[2]:>14} {averages[3]:>14}")
    print("="*95)


def print_judge_breakdown(scores: dict):
    print("\n" + "="*95)
    print("TABLE 3 — LLM-AS-JUDGE BREAKDOWN BY DIMENSION (averaged across domains)")
    print("="*95)
    dims = [
        ("llm_judge_quality",    "Quality"),
        ("llm_judge_usefulness", "Usefulness"),
        ("llm_judge_coherence",  "Coherence"),
        ("llm_judge_faithful",   "Faithfulness"),
    ]
    print(f"{'Dimension':<15} {'Single LLM':>14} {'Sequential':>14} {'Adversarial':>14} {'Self-Refine':>14}")
    print("-"*95)

    for key, label in dims:
        row = []
        for method in METHOD_ORDER:
            all_vals = []
            for domain in DOMAIN_ORDER:
                vals = [s[key] for s in scores[method][domain] if s[key] is not None]
                all_vals.extend(vals)
            row.append(avg(all_vals))
        print(f"{label:<15} {row[0]:>14} {row[1]:>14} {row[2]:>14} {row[3]:>14}")

    print("="*95)


def print_revision_delta(scores: dict):
    print("\n" + "="*95)
    print("TABLE 4 — REVISION DELTA (Adversarial only — how much outputs improved)")
    print("Higher = more meaningful revision by the critic loop")
    print("="*95)
    print(f"{'Domain':<12} {'Avg Delta':>12} {'Interpretation'}")
    print("-"*95)

    for domain in DOMAIN_ORDER:
        vals = [s["revision_delta"] for s in scores["adversarial"][domain]
                if s["revision_delta"] is not None]
        a = avg(vals)
        if a != "N/A":
            val = float(a)
            if val > 0.4:
                interp = "High — critic drove substantial revision"
            elif val > 0.2:
                interp = "Moderate — critic drove meaningful revision"
            else:
                interp = "Low — critic had limited impact"
        else:
            interp = "No data"
        print(f"{domain:<12} {a:>12}   {interp}")

    print("="*95)


if __name__ == "__main__":
    print("\nLoading results...")
    results = load_all_results(RESULTS_DIR)
    print(f"Loaded {len(results)} result files.")

    if not results:
        print("No results found. Run experiments first.")
        exit()

    scores = build_score_matrix(results)

    print_coverage(scores)
    print_automated_table(scores)
    print_judge_table(scores)
    print_judge_breakdown(scores)
    print_revision_delta(scores)

    print("\nAnalysis complete.")
    print("\nNext steps:")
    print("  1. If LLM-Judge scores show N/A — run: python evaluation/llm_judge.py")
    print("  2. If any cells have < 5 results — rerun missing experiments")
    print("  3. Use these tables directly in your results section")