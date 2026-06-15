from config import client, MODEL, TEMPERATURE_GENERATOR


def run_generator(domain_config: dict, user_input: str) -> str:
    """
    Generates the initial structured output given a domain config and user input.
    This is the first step in all three methods.
    """
    prompt = f"""You are an expert {domain_config['generator_role']}.

Your task is to generate a comprehensive, high-quality structured output based on the user's request.

OUTPUT SCHEMA — your response MUST follow this structure exactly:
{domain_config['schema']}

USER REQUEST:
{user_input}

Generate the full structured output now. Be specific, realistic, and thorough.
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_GENERATOR
    )
    return response.choices[0].message.content