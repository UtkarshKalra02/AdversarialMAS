"""
AdversarialMAS — Master Experiment Runner
==========================================
Runs all 45 experiments (3 methods x 3 domains x 5 prompts) and saves results.

Usage:
  # Smoke test — one run to verify everything works
  python run_experiment.py --method adversarial --domain startup --prompt-idx 0

  # Run one full domain across all methods
  python run_experiment.py --domain startup

  # Run everything
  python run_experiment.py --all
"""

import os
import json
import time
import argparse
from datetime import datetime

from config import (
    ALL_DOMAINS, ALL_METHODS, RESULTS_DIR,
    DOMAIN_STARTUP, DOMAIN_RESEARCH, DOMAIN_SOFTWARE,
    METHOD_BASELINE, METHOD_SEQUENTIAL, METHOD_ADVERSARIAL
)
from domains.startup  import STARTUP_DOMAIN
from domains.research import RESEARCH_DOMAIN
from domains.software import SOFTWARE_DOMAIN
from orchestrator            import run_adversarial_loop
from baselines.single_llm    import run_single_llm
from baselines.sequential    import run_sequential
from evaluation.automated    import evaluate_output


# ── Test Prompts (5 per domain) ───────────────────────────────────────────────

PROMPTS = {
    DOMAIN_STARTUP: [
        "Build a startup strategy for an AI-powered personal finance app targeting Gen Z users in India.",
        "Create a startup strategy for a B2B SaaS platform that automates compliance reporting for small businesses.",
        "Develop a startup strategy for a marketplace connecting freelance developers with non-technical founders.",
        "Build a startup strategy for a subscription-based mental health platform for remote workers.",
        "Create a startup strategy for an EdTech platform using AI tutors to teach coding to school children."
    ],
    DOMAIN_RESEARCH: [
        "Propose a research project investigating whether adversarial multi-agent LLM systems produce higher quality structured outputs than sequential collaboration across multiple domains.",
        "Design a research study examining the effect of chain-of-thought prompting on factual accuracy in large language models.",
        "Propose a research project on using LLM agents to automate systematic literature reviews in academic research.",
        "Design a study investigating how retrieval-augmented generation affects hallucination rates in domain-specific QA tasks.",
        "Propose a research project examining the impact of persona assignment on the consistency and quality of LLM outputs."
    ],
    DOMAIN_SOFTWARE: [
        "Design the system architecture for a real-time collaborative code editor supporting 10,000 concurrent users.",
        "Design a scalable notification system for a social media platform handling 50 million daily active users.",
        "Architect a multi-tenant SaaS application for project management with role-based access control and data isolation.",
        "Design the backend architecture for a ride-sharing application with real-time location tracking and dynamic pricing.",
        "Architect a data pipeline system for ingesting, processing, and serving ML model predictions at scale."
    ]
}

DOMAIN_CONFIGS = {
    DOMAIN_STARTUP:  STARTUP_DOMAIN,
    DOMAIN_RESEARCH: RESEARCH_DOMAIN,
    DOMAIN_SOFTWARE: SOFTWARE_DOMAIN
}

METHOD_RUNNERS = {
    METHOD_BASELINE:    run_single_llm,
    METHOD_SEQUENTIAL:  run_sequential,
    METHOD_ADVERSARIAL: run_adversarial_loop
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def save_result(result: dict, metrics: dict, method: str, domain: str, prompt_idx: int) -> str:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{RESULTS_DIR}/{method}_{domain}_{prompt_idx}_{ts}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump({"metadata": {"method": method, "domain": domain,
                                "prompt_index": prompt_idx, "timestamp": ts},
                   "result": result, "automated_metrics": metrics}, f, indent=2, ensure_ascii=False)
    return filename


def run_single_experiment(method: str, domain: str, prompt: str, prompt_idx: int) -> dict:
    domain_config = DOMAIN_CONFIGS[domain]
    runner = METHOD_RUNNERS[method]

    result = runner(domain_config, prompt)
    result["method"] = method

    metrics = evaluate_output(result, domain_config)
    saved = save_result(result, metrics, method, domain, prompt_idx)

    print(f"  → Composite score: {metrics['composite_automated_score']} | Saved: {saved}")
    return {"method": method, "domain": domain, "prompt_index": prompt_idx,
            "composite_score": metrics["composite_automated_score"], "saved_to": saved}


# ── Main Runners ──────────────────────────────────────────────────────────────

def run_all_experiments(domains=None, methods=None, delay=3.0):
    domains = domains or ALL_DOMAINS
    methods = methods or ALL_METHODS
    total = len(domains) * len(methods) * 5
    completed, failed = 0, 0
    summary = []

    print(f"\n{'='*60}")
    print(f"AdversarialMAS — Running {total} experiments")
    print(f"Domains: {domains} | Methods: {methods}")
    print(f"{'='*60}\n")

    for domain in domains:
        for prompt_idx, prompt in enumerate(PROMPTS[domain]):
            for method in methods:
                completed += 1
                print(f"\n[{completed}/{total}] {method} | {domain} | prompt {prompt_idx+1}")
                try:
                    r = run_single_experiment(method, domain, prompt, prompt_idx)
                    summary.append(r)
                except Exception as e:
                    print(f"  ✗ FAILED: {e}")
                    failed += 1
                time.sleep(delay)

    # Summary table
    print(f"\n\n{'='*60}")
    print(f"COMPLETE — {completed - failed}/{total} succeeded | {failed} failed")
    print(f"\n{'Method':<15} {'Domain':<12} {'Prompt':<8} {'Score'}")
    print("-" * 45)
    for r in summary:
        print(f"{r['method']:<15} {r['domain']:<12} {r['prompt_index']+1:<8} {r['composite_score']}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_path = f"{RESULTS_DIR}/summary_{ts}.json"
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSummary saved: {summary_path}")
    return summary


# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run AdversarialMAS experiments")
    parser.add_argument("--method", type=str, default=None, help=f"One of: {ALL_METHODS}")
    parser.add_argument("--domain", type=str, default=None, help=f"One of: {ALL_DOMAINS}")
    parser.add_argument("--prompt-idx", type=int, default=0, help="Prompt index 0-4")
    parser.add_argument("--all", action="store_true", help="Run full 45-experiment suite")
    parser.add_argument("--delay", type=float, default=3.0, help="Seconds between API calls")
    args = parser.parse_args()

    if args.all:
        run_all_experiments(delay=args.delay)

    elif args.domain and not args.method:
        # Run all 3 methods for a single domain
        run_all_experiments(domains=[args.domain], delay=args.delay)

    elif args.method and args.domain:
        # Single run
        prompt = PROMPTS[args.domain][args.prompt_idx]
        print(f"\nSingle run: {args.method} | {args.domain} | prompt {args.prompt_idx}")
        print(f"Prompt: {prompt}\n")
        run_single_experiment(args.method, args.domain, prompt, args.prompt_idx)

    else:
        # Default: smoke test
        print("No args provided. Running smoke test: adversarial | startup | prompt 0\n")
        prompt = PROMPTS[DOMAIN_STARTUP][0]
        run_single_experiment(METHOD_ADVERSARIAL, DOMAIN_STARTUP, prompt, 0)