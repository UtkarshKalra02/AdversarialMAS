RESEARCH_DOMAIN = {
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
""",
    "evaluation_dimensions": [
        "Novelty — Is the contribution clearly differentiated from existing work?",
        "Methodological rigour — Is the methodology specific, sound, and reproducible?",
        "Problem clarity — Is the research gap precisely identified and well-motivated?",
        "Feasibility — Can this realistically be executed with stated resources?",
        "Literature grounding — Does it engage seriously with relevant prior work?"
    ]
}