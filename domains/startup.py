STARTUP_DOMAIN = {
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
""",

    "evaluation_dimensions": [
        "Market realism — Is the target market specific and the size estimate credible?",
        "Financial coherence — Are projections realistic with sound assumptions?",
        "Strategic clarity — Is the go-to-market strategy concrete and executable?",
        "Competitive differentiation — Is the competitive advantage specific and defensible?",
        "Risk awareness — Are the key risks identified and mitigations realistic?"
    ]
}