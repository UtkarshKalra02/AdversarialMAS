from config import client, MODEL, TEMPERATURE_CRITIC


def run_critic(domain_config: dict, output_to_critique: str) -> str:
    """
    Adversarially critiques the generated output.
    Returns structured critique with specific, actionable weaknesses.
    """
    dimensions_str = "\n".join([f"- {d}" for d in domain_config['evaluation_dimensions']])

    prompt = f"""You are a {domain_config['critic_role']}.

Your job is to rigorously and adversarially critique the following output.
You are NOT trying to be encouraging. Find every weakness, gap, unrealistic assumption, and logical flaw.
Be direct, specific, and harsh where warranted.

EVALUATE ACROSS THESE DIMENSIONS:
{dimensions_str}

For each dimension:
1. Assign a score from 1-5 (1 = very poor, 5 = excellent)
2. Identify specific weaknesses with examples from the text
3. State exactly what needs to change

OUTPUT TO CRITIQUE:
{output_to_critique}

---

Provide your critique in this EXACT format:

DIMENSION SCORES:
[dimension name]: [score]/5 — [one-line verdict]

CRITICAL WEAKNESSES:
[List every specific flaw, unrealistic claim, missing element, or logical gap. Be precise.]

REQUIRED IMPROVEMENTS:
[Numbered list of exactly what must change in the next revision. Be actionable.]

OVERALL SCORE: [X]/5
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_CRITIC
    )
    return response.choices[0].message.content