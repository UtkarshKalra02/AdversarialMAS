from agents.generator import run_generator
from agents.critic import run_critic
from agents.revisor import run_revisor
from config import MAX_ITERATIONS


def _extract_overall_score(critique_text: str) -> float:
    """Parse the OVERALL SCORE from critic output. Normalises X/5 to 0-1 scale."""
    try:
        for line in critique_text.split("\n"):
            if "OVERALL SCORE:" in line.upper():
                score_part = line.split(":")[-1].strip()
                # Handle formats: "1/5", "2/5", "3/5" etc
                if "/" in score_part:
                    numerator = float(score_part.split("/")[0].strip())
                    denominator = float(score_part.split("/")[1].strip())
                    return numerator / denominator  # Returns 0.0-1.0
                else:
                    # Fallback: assume it's already out of 5
                    return float(score_part.strip()) / 5.0
    except Exception:
        pass
    return 0.0


def run_adversarial_loop(domain_config: dict, user_input: str) -> dict:
    """
    Method 3: Full adversarial critic-revision loop.

    Flow:
      1. Generator produces initial output
      2. Critic adversarially critiques it
      3. Revisor improves based on critique
      4. Repeat steps 2-3 for MAX_ITERATIONS cycles
      5. Return final output + full trace

    Returns a result dict with full history for analysis.
    """
    history = []

    print(f"\n{'='*60}")
    print(f"[ADVERSARIAL] Domain: {domain_config['name']}")
    print(f"Input: {user_input[:80]}...")
    print(f"{'='*60}")

    # ── Step 1: Initial generation ─────────────────────────────────────────
    print("\n[Generator] Producing initial output...")
    current_output = run_generator(domain_config, user_input)
    history.append({
        "iteration": 0,
        "type": "generation",
        "output": current_output,
        "critique": None,
        "score": None
    })
    print("  ✓ Initial output generated.")

    # ── Steps 2-3: Adversarial critique-revision cycles ────────────────────
    for i in range(1, MAX_ITERATIONS + 1):
        print(f"\n[Critic] Iteration {i}/{MAX_ITERATIONS}...")
        critique = run_critic(domain_config, current_output)
        score = _extract_overall_score(critique)
        print(f"  ✓ Critique done. Score: {score}/5")

        # Early stopping if quality is already very high
        if score >= 0.9 and i >= 2:
            print(f"  → Quality threshold reached. Stopping early.")
            history[-1]["critique"] = critique
            history[-1]["score"] = score
            break

        print(f"[Revisor] Iteration {i}/{MAX_ITERATIONS}...")
        revised = run_revisor(domain_config, current_output, critique)
        print(f"  ✓ Revision done.")

        history.append({
            "iteration": i,
            "type": "revision",
            "output": revised,
            "critique": critique,
            "score": score
        })
        current_output = revised

    final_output = history[-1]["output"]
    final_score  = history[-1].get("score") or 0.0

    print(f"\n✓ Adversarial loop complete. Iterations: {len(history)-1} | Final score: {final_score}/5")

    return {
        "method": "adversarial",
        "domain": domain_config["name"],
        "input": user_input,
        "final_output": final_output,
        "final_score": final_score,
        "iterations": len(history) - 1,
        "history": history
    }