from config import client, MODEL, TEMPERATURE_GENERATOR


def run_single_llm(domain_config: dict, user_input: str) -> dict:
    """
    Method 1: Single-pass LLM generation.
    One prompt, one response. No agents, no critique, no iteration.
    Represents what you'd get asking ChatGPT directly.
    """
    print(f"\n{'='*60}")
    print(f"[SINGLE LLM] Domain: {domain_config['name']}")
    print(f"Input: {user_input[:80]}...")
    print(f"{'='*60}")

    prompt = f"""You are an expert {domain_config['generator_role']}.

Your task is to generate a comprehensive, high-quality structured output based on the user's request.

OUTPUT SCHEMA — your response MUST follow this structure exactly:
{domain_config['schema']}

USER REQUEST:
{user_input}

Generate the full structured output now. Be specific, realistic, and thorough.
"""

    print("\n[Generator] Single-pass generation...")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_GENERATOR
    )
    output = response.choices[0].message.content
    print("  ✓ Done.")

    return {
        "method": "single_llm",
        "domain": domain_config["name"],
        "input": user_input,
        "final_output": output,
        "final_score": None,
        "iterations": 0,
        "history": [{"iteration": 0, "type": "generation", "output": output}]
    }