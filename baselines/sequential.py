from config import client, MODEL, TEMPERATURE_GENERATOR


def _call_agent(role: str, task: str, prior_context: str = "") -> str:
    """Single sequential agent call."""
    context_block = f"\nPRIOR WORK FROM PREVIOUS AGENTS:\n{prior_context}\n" if prior_context else ""
    prompt = f"""You are a {role}.

Your task: {task}
{context_block}
Complete your part thoroughly. Be specific and professional.
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE_GENERATOR
    )
    return response.choices[0].message.content


def run_sequential(domain_config: dict, user_input: str) -> dict:
    """
    Method 2: MetaGPT-style sequential multi-agent pipeline.

    Three specialised agents run in order:
      Agent 1 — Analyst: researches and frames the problem
      Agent 2 — Domain Expert: builds the core content
      Agent 3 — Synthesiser: integrates into final structured output

    No agent challenges another. Pure sequential handoff.
    This isolates whether adversarial pressure adds value over role specialisation alone.
    """
    print(f"\n{'='*60}")
    print(f"[SEQUENTIAL] Domain: {domain_config['name']}")
    print(f"Input: {user_input[:80]}...")
    print(f"{'='*60}")

    history = []

    # ── Agent 1: Analyst ────────────────────────────────────────────────────
    print("\n[Agent 1 - Analyst] Running...")
    analyst_output = _call_agent(
        role=f"senior analyst specialising in {domain_config['name']}",
        task=f"""Analyse the following request and produce a detailed brief covering:
- Key requirements and constraints
- Important context and background
- Critical success factors
- Potential challenges to consider

REQUEST: {user_input}"""
    )
    history.append({"agent": "Analyst", "output": analyst_output})
    print("  ✓ Analyst done.")

    # ── Agent 2: Domain Expert ───────────────────────────────────────────────
    print("[Agent 2 - Domain Expert] Running...")
    expert_output = _call_agent(
        role=domain_config["generator_role"],
        task=f"""Based on the analyst brief, develop the core content for this request.
Follow the output schema exactly. Be substantive and detailed.

ORIGINAL REQUEST: {user_input}

OUTPUT SCHEMA:
{domain_config['schema']}""",
        prior_context=analyst_output
    )
    history.append({"agent": "Domain Expert", "output": expert_output})
    print("  ✓ Domain Expert done.")

    # ── Agent 3: Synthesiser ─────────────────────────────────────────────────
    print("[Agent 3 - Synthesiser] Running...")
    final_output = _call_agent(
        role=f"senior editor and quality controller specialising in {domain_config['name']} documents",
        task=f"""Synthesise the analyst brief and domain expert output into a single polished document.
Follow the schema exactly. Fill gaps, remove contradictions, ensure it reads as unified.

OUTPUT SCHEMA:
{domain_config['schema']}

ORIGINAL REQUEST: {user_input}""",
        prior_context=f"ANALYST BRIEF:\n{analyst_output}\n\nDOMAIN EXPERT OUTPUT:\n{expert_output}"
    )
    history.append({"agent": "Synthesiser", "output": final_output})
    print("  ✓ Synthesiser done. Sequential pipeline complete.")

    return {
        "method": "sequential",
        "domain": domain_config["name"],
        "input": user_input,
        "final_output": final_output,
        "final_score": None,
        "iterations": 3,
        "history": history
    }