from config import client, MODEL, TEMPERATURE_GENERATOR, TEMPERATURE_CRITIC, TEMPERATURE_REVISOR


def run_self_critique(domain_config: dict, current_output: str, user_input: str) -> str:
    """
    Single agent critiques its OWN previous output.
    Key difference from AdversarialMAS: same agent, no separation of roles.
    """
    prompt = f"""You are an expert {domain_config['generator_role']}.

You previously generated the following output in response to a user request.
Your task is to critically evaluate your own work and identify every weakness, gap, or flaw.

ORIGINAL REQUEST:
{user_input}

YOUR PREVIOUS OUTPUT:
{current_output}

Evaluate your output on the following dimensions:
1. Completeness - are all required sections present and sufficiently detailed?
2. Internal Consistency - are there any contradictions or logical gaps?
3. Practical Feasibility - are the recommendations realistic and actionable?
4. Analytical Depth - is the analysis shallow or genuinely insightful?
5. Faithfulness - does the output fully address the original request?

For each dimension, identify specific problems. Be harsh and specific.
Do not praise your own work. Focus entirely on what is wrong and what is missing.

End your critique with:
OVERALL SCORE: X/5
PRIORITY FIXES: [list the 3 most important things to fix]
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_CRITIC
    )
    return response.choices[0].message.content


def run_self_refine(domain_config: dict, current_output: str, critique: str, user_input: str) -> str:
    """
    Same agent refines its output based on its own critique.
    """
    prompt = f"""You are an expert {domain_config['generator_role']}.

You generated an output and then critiqued it yourself. Now you must produce an improved version
that directly addresses every issue identified in your critique.

ORIGINAL REQUEST:
{user_input}

OUTPUT SCHEMA — your response MUST follow this structure exactly:
{domain_config['schema']}

YOUR CRITIQUE OF YOUR PREVIOUS OUTPUT:
{critique}

Now produce a substantially improved version. Do not simply reword the previous output.
Address each identified weakness explicitly. Be specific, realistic, and thorough.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_REVISOR
    )
    return response.choices[0].message.content