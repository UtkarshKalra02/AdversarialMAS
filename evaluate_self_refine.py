"""
evaluate_self_refine.py
Runs automated metrics on all Self-Refine result files and saves scores back into each JSON.
Run from project root: python evaluate_self_refine.py
"""

import os
import json
from domains.startup  import STARTUP_DOMAIN
from domains.software import SOFTWARE_DOMAIN
from domains.research import RESEARCH_DOMAIN
from evaluation.automated import evaluate_output

DOMAIN_CONFIGS = {
    "startup":  STARTUP_DOMAIN,
    "research": RESEARCH_DOMAIN,
    "software": SOFTWARE_DOMAIN
}

RESULTS_DIR = "results"


def evaluate_self_refine_files():
    updated = 0
    skipped = 0
    failed = 0

    for domain in ["startup", "research", "software"]:
        domain_dir = os.path.join(RESULTS_DIR, domain)
        if not os.path.exists(domain_dir):
            print(f"  Directory not found: {domain_dir}")
            continue

        files = [
            f for f in os.listdir(domain_dir)
            if f.startswith("self_refine") and f.endswith(".json")
        ]

        print(f"\nDomain: {domain} — {len(files)} Self-Refine files found")

        for filename in sorted(files):
            filepath = os.path.join(domain_dir, filename)

            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Skip if already evaluated
            if "automated_metrics" in data:
                print(f"  SKIP (already evaluated): {filename}")
                skipped += 1
                continue

            try:
                domain_config = DOMAIN_CONFIGS[domain]

                # evaluate_output expects result["final_output"] and result["history"]
                # Self-Refine JSON is flat so pass it directly
                metrics = evaluate_output(data, domain_config)

                data["automated_metrics"] = metrics

                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

                print(f"  OK: {filename} — composite: {metrics['composite_automated_score']}")
                updated += 1

            except Exception as e:
                print(f"  FAILED: {filename} — {e}")
                failed += 1

    print(f"\n{'='*50}")
    print(f"Done. Updated: {updated} | Skipped: {skipped} | Failed: {failed}")


if __name__ == "__main__":
    evaluate_self_refine_files()