from agents.generator import run_generator
from agents.self_refiner import run_self_critique, run_self_refine
from config import MAX_ITERATIONS


def _extract_overall_score(critique_text: str) -> float:
    try:
        for line in critique_text.split("\n"):
            if "OVERALL SCORE" in line.upper():
                # Strip markdown bold asterisks and whitespace
                cleaned = line.replace("*", "").replace("_", "").strip()
                score_part = cleaned.split(":")[-1].strip()
                if "/" in score_part:
                    numerator = float(score_part.split("/")[0].strip())
                    denominator = float(score_part.split("/")[1].strip())
                    return numerator / denominator
                else:
                    return float(score_part.strip()) / 5.0
    except Exception:
        pass
    return 0.0


def run_self_refine_loop(domain_config: dict, user_input: str) -> dict:
    """
    Method 4: Self-Refine baseline (Madaan et al., 2023).

    Flow:
      1. Single agent generates initial output  (same as Method 1)
      2. Same agent critiques its own output
      3. Same agent refines based on self-critique
      4. Repeat steps 2-3 for MAX_ITERATIONS cycles
      5. Return final output + full trace

    Key architectural difference from AdversarialMAS (Method 3):
      - No role separation: one agent handles generation, critique, AND revision
      - Critic and generator share the same identity and perspective
      - Tests whether separating the critic role drives additional quality gains
    """
    history = []

    print(f"\n{'='*60}")
    print(f"[SELF-REFINE] Domain: {domain_config['name']}")
    print(f"Input: {user_input[:80]}...")
    print(f"{'='*60}")

    # Step 1: Initial generation — identical to Method 1
    print("\n[Self-Refine] Generating initial output...")
    current_output = run_generator(domain_config, user_input)

    history.append({
        "iteration": 0,
        "type": "generation",
        "output": current_output,
        "critique": None,
        "score": None
    })
    print("  ✓ Initial output generated.")

    # Steps 2-3: Self-critique and self-refine cycles
    for i in range(1, MAX_ITERATIONS + 1):
        print(f"\n[Self-Refine] Self-critique iteration {i}/{MAX_ITERATIONS}...")
        critique = run_self_critique(domain_config, current_output, user_input)
        score = _extract_overall_score(critique)
        print(f"  ✓ Self-critique done. Score: {score}/5")

        # Same early stopping logic as adversarial for fairness
        if score >= 0.9 and i >= 2:
            print(f"  → Quality threshold reached. Stopping early.")
            history[-1]["critique"] = critique
            history[-1]["score"] = score
            break

        print(f"[Self-Refine] Self-refining iteration {i}/{MAX_ITERATIONS}...")
        refined = run_self_refine(domain_config, current_output, critique, user_input)
        print(f"  ✓ Refinement done.")

        history.append({
            "iteration": i,
            "type": "refinement",
            "output": refined,
            "critique": critique,
            "score": score
        })

        current_output = refined

    final_output = history[-1]["output"]
    final_score = history[-1].get("score") or 0.0

    print(f"\n✓ Self-Refine loop complete. Iterations: {len(history)-1} | Final score: {final_score}/5")

    return {
        "method": "self_refine",
        "domain": domain_config["name"],
        "input": user_input,
        "final_output": final_output,
        "final_score": final_score,
        "iterations": len(history) - 1,
        "history": history
    }