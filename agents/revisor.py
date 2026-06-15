from config import client, MODEL, TEMPERATURE_REVISOR


def run_revisor(domain_config: dict, original_output: str, critique: str) -> str:
    """
    Takes the original output + critic feedback and produces an improved revision.
    Returns the revised structured output.
    """
    prompt = f"""You are an expert {domain_config['generator_role']}.

You previously generated a structured output. An adversarial critic has reviewed it and identified
specific weaknesses. Produce a significantly improved revision that addresses every point raised.

Do NOT make superficial changes. The critique identified real problems — fix them properly.

OUTPUT SCHEMA — your response MUST follow this structure exactly:
{domain_config['schema']}

YOUR PREVIOUS OUTPUT:
{original_output}

CRITIC'S FEEDBACK:
{critique}

---

Now produce the revised, improved output. Address every weakness identified.
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_REVISOR
    )
    return response.choices[0].message.content