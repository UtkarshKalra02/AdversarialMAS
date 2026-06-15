"""
run_self_refine.py
Runs Self-Refine (Madaan et al., 2023) across all three domains.
Saves results in the same format as your existing experiment files.
Run this from your project root: python run_self_refine.py
"""

import json
import os
from datetime import datetime
from baselines.self_refine import run_self_refine_loop
from config import ALL_DOMAINS, RESULTS_DIR
import time

# ── Paste your existing domain configs here ──────────────────────────────────
# These should be identical to whatever you use in your main runner.
# Example structure shown — replace with your actual domain configs.

DOMAIN_CONFIGS = {
    "startup": {
        "name": "startup",
        "generator_role": "startup strategist and business analyst with deep expertise in market analysis, go-to-market strategy, and financial modelling",
        "critic_role": "venture capitalist and adversarial business critic who has seen thousands of failed startups. You are ruthless about unrealistic assumptions, vague strategies, and weak financial thinking",
        "schema": """
## 1. EXECUTIVE SUMMARY
[2-3 sentences capturing the core idea, target market, and key differentiator]
## 2. PROBLEM STATEMENT
[Specific problem being solved, evidence of the problem's existence and scale]
## 3. SOLUTION
[Detailed description of the product/service, key features, how it solves the problem]
## 4. TARGET MARKET
- Primary segment: [specific demographic/psychographic description]
- Market size TAM: [number with source reasoning]
- Market size SAM: [realistic addressable segment]
- Market size SOM: [year 1-2 realistic capture]
## 5. COMPETITIVE LANDSCAPE
- Direct competitors: [list with their weaknesses]
- Indirect competitors: [list]
- Key differentiator: [specific, defensible advantage]
## 6. BUSINESS MODEL
- Revenue streams: [how money is made]
- Pricing: [specific pricing with justification]
- Unit economics: [CAC, LTV, gross margin estimates]
## 7. GO-TO-MARKET STRATEGY
- Phase 1 (Month 1-3): [specific actions]
- Phase 2 (Month 4-12): [specific actions]
- Key channels: [list with reasoning]
## 8. FINANCIAL PROJECTIONS (Year 1-3)
- Year 1 Revenue: [estimate with assumptions]
- Year 2 Revenue: [estimate]
- Year 3 Revenue: [estimate]
- Path to profitability: [timeline and key milestones]
## 9. KEY RISKS
[Top 3 risks with mitigation strategies]
## 10. FUNDING ASK
[Amount, use of funds breakdown, key milestones it enables]
"""
    },
    "research": {
        "name": "research",
        "generator_role": "senior academic researcher with expertise in writing rigorous research proposals, identifying literature gaps, and designing sound methodologies for computer science and AI research",
        "critic_role": "adversarial peer reviewer for a top-tier academic conference (AAAI / ACL / NeurIPS). You reject papers with weak novelty, vague methodology, missing related work, or unjustified claims",
        "schema": """
## 1. TITLE
[Specific, descriptive title that clearly signals the contribution]
## 2. ABSTRACT
[150-200 words: problem, gap, proposed approach, method, expected contribution]
## 3. PROBLEM STATEMENT
- What problem is being addressed?
- Why does it matter?
- What are the current limitations in the field?
## 4. LITERATURE REVIEW AND GAP
- Key existing works: [3-5 most relevant papers with what they do and don't address]
- Identified gap: [Specific, precise statement of what is missing]
- Why this gap matters: [Consequence of the gap remaining unfilled]
## 5. RESEARCH QUESTIONS
- RQ1 (Primary): [Main question the research answers]
- RQ2: [Secondary question]
- RQ3: [Generalisability or extension question]
## 6. PROPOSED METHODOLOGY
- Overall approach: [High-level research design]
- Data and Materials: [What data or resources are needed]
- Method Step 1: [Specific action]
- Method Step 2: [Specific action]
- Method Step 3: [Specific action]
- Evaluation plan: [How results will be measured]
## 7. EXPECTED CONTRIBUTIONS
- Contribution 1: [Specific, novel claim]
- Contribution 2: [Specific, novel claim]
- Significance: [Why the field will care]
## 8. FEASIBILITY AND TIMELINE
- Resources required: [Compute, data, tools]
- Phase 1 (Weeks 1-4): [Activity]
- Phase 2 (Weeks 5-10): [Activity]
- Phase 3 (Weeks 11-14): [Activity]
- Key risks: [Top 2 risks with mitigations]
## 9. REFERENCES
[5-8 key references]
"""
    },
    "software": {
        "name": "software",
        "generator_role": "senior software architect with 10+ years experience designing scalable production-grade systems",
        "critic_role": "adversarial technical reviewer and staff engineer who is ruthless about over-engineering, missing non-functional requirements, and unrealistic tech choices",
        "schema": """
## 1. SYSTEM OVERVIEW
[2-3 sentences: what the system does, who uses it, key constraints]
## 2. FUNCTIONAL REQUIREMENTS
- FR1: [specific capability]
- FR2: [specific capability]
- FR3: [specific capability]
## 3. NON-FUNCTIONAL REQUIREMENTS
- Performance: [specific targets e.g. p99 latency]
- Scalability: [specific targets e.g. concurrent users]
- Availability: [e.g. 99.9% uptime]
- Security: [key requirements]
## 4. HIGH-LEVEL ARCHITECTURE
[Major components and how they interact]
- Component 1: [responsibility]
- Component 2: [responsibility]
- Component 3: [responsibility]
## 5. TECHNOLOGY STACK
- Frontend: [tech + justification]
- Backend: [tech + justification]
- Database: [tech + justification]
- Infrastructure: [tech + justification]
## 6. DATA MODEL
[Key entities and relationships with primary fields]
## 7. API DESIGN
[Key endpoints, REST/GraphQL/gRPC choice with justification]
## 8. SCALABILITY AND RELIABILITY
[How the system handles load, failure modes, bottlenecks]
## 9. SECURITY CONSIDERATIONS
[Authentication, authorisation, data protection, key threats]
## 10. DEVELOPMENT PHASES
- Phase 1 MVP: [what gets built first]
- Phase 2: [next iteration]
- Phase 3: [scale and polish]
## 11. KNOWN TRADE-OFFS
[Design decisions with honest acknowledgement of costs]
"""
    }
}

# ── Test prompts — use the SAME prompts as your existing experiments ──────────
# Replace these with your actual 5 prompts per domain

TEST_PROMPTS = {
    "startup": [
        "Build a startup strategy for an AI-powered personal finance app targeting Gen Z users in India.",
        "Create a startup strategy for a B2B SaaS platform that automates compliance reporting for small businesses.",
        "Develop a startup strategy for a marketplace connecting freelance developers with non-technical founders.",
        "Build a startup strategy for a subscription-based mental health platform for remote workers.",
        "Create a startup strategy for an EdTech platform using AI tutors to teach coding to school children."
    ],
    "research": [
        "Propose a research project investigating whether adversarial multi-agent LLM systems produce higher quality structured outputs than sequential collaboration across multiple domains.",
        "Design a research study examining the effect of chain-of-thought prompting on factual accuracy in large language models.",
        "Propose a research project on using LLM agents to automate systematic literature reviews in academic research.",
        "Design a study investigating how retrieval-augmented generation affects hallucination rates in domain-specific QA tasks.",
        "Propose a research project examining the impact of persona assignment on the consistency and quality of LLM outputs."
    ],
    "software": [
        "Design the system architecture for a real-time collaborative code editor supporting 10,000 concurrent users.",
        "Design a scalable notification system for a social media platform handling 50 million daily active users.",
        "Architect a multi-tenant SaaS application for project management with role-based access control and data isolation.",
        "Design the backend architecture for a ride-sharing application with real-time location tracking and dynamic pricing.",
        "Architect a data pipeline system for ingesting, processing, and serving ML model predictions at scale."
    ]
}


def save_result(result: dict, domain: str, prompt_idx: int):
    """Save result in same format as existing experiments."""
    domain_dir = os.path.join(RESULTS_DIR, domain)
    os.makedirs(domain_dir, exist_ok=True)

    filename = f"self_refine_prompt_{prompt_idx + 1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = os.path.join(domain_dir, filename)

    with open(filepath, "w") as f:
        json.dump(result, f, indent=2)

    print(f"  ✓ Saved: {filepath}")
    return filepath


def run_all():
    print("\n" + "="*60)
    print("SELF-REFINE BASELINE — Full Experiment Run")
    print("Method: Madaan et al. (2023) — Single agent self-critique loop")
    print("="*60)

    all_results = []
    total = len(ALL_DOMAINS) * 5
    completed = 0

    for domain in ALL_DOMAINS:
        domain_config = DOMAIN_CONFIGS[domain]
        prompts = TEST_PROMPTS[domain]

        print(f"\n{'─'*60}")
        print(f"DOMAIN: {domain.upper()}")
        print(f"{'─'*60}")

        for idx, prompt in enumerate(prompts):
            print(f"\n[{completed + 1}/{total}] Prompt {idx + 1}: {prompt[:60]}...")

            try:
                result = run_self_refine_loop(domain_config, prompt)
                time.sleep(3)  # brief pause to avoid rate limits
                filepath = save_result(result, domain, idx)
                all_results.append({
                    "domain": domain,
                    "prompt_idx": idx + 1,
                    "filepath": filepath,
                    "final_score": result["final_score"],
                    "iterations": result["iterations"]
                })
                completed += 1
                print(f"  ✓ Done. Final score: {result['final_score']:.2f} | Iterations: {result['iterations']}")

            except Exception as e:
                print(f"  ✗ FAILED: {e}")
                all_results.append({
                    "domain": domain,
                    "prompt_idx": idx + 1,
                    "error": str(e)
                })

    # Summary
    print(f"\n{'='*60}")
    print(f"COMPLETE: {completed}/{total} experiments successful")
    print(f"{'='*60}")

    # Save run summary
    summary_path = os.path.join(RESULTS_DIR, f"self_refine_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(summary_path, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"Summary saved: {summary_path}")


if __name__ == "__main__":
    run_all()

    # Rerun failed experiments — delete this block after successful rerun
    FAILED = [
        ("startup", 0, TEST_PROMPTS["startup"][0]),
        ("startup", 2, TEST_PROMPTS["startup"][2]),
    ]
    for domain, idx, prompt in FAILED:
        print(f"\nRerunning {domain} prompt {idx+1}...")
        try:
            result = run_self_refine_loop(DOMAIN_CONFIGS[domain], prompt)
            time.sleep(3)
            save_result(result, domain, idx)
            print(f"  Done. Score: {result['final_score']}")
        except Exception as e:
            print(f"  Failed: {e}")