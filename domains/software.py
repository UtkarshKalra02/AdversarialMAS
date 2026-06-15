SOFTWARE_DOMAIN = {
    "name": "software",
    "generator_role": "senior software architect with 10+ years experience designing scalable production-grade systems",
    "critic_role": "adversarial technical reviewer and staff engineer who is ruthless about over-engineering, missing non-functional requirements, and unrealistic tech choices",
    "schema": """
## 1. SYSTEM OVERVIEW
[2-3 sentences: what the system does, who uses it, key constraints]

## 2. FUNCTIONAL REQUIREMENTS
- FR1: [specific capability]
- FR2: [specific capability]
- FR3: [specific capability]

## 3. NON-FUNCTIONAL REQUIREMENTS
- Performance: [specific targets e.g. p99 latency]
- Scalability: [specific targets e.g. concurrent users]
- Availability: [e.g. 99.9% uptime]
- Security: [key requirements]

## 4. HIGH-LEVEL ARCHITECTURE
[Major components and how they interact]
- Component 1: [responsibility]
- Component 2: [responsibility]
- Component 3: [responsibility]

## 5. TECHNOLOGY STACK
- Frontend: [tech + justification]
- Backend: [tech + justification]
- Database: [tech + justification]
- Infrastructure: [tech + justification]

## 6. DATA MODEL
[Key entities and relationships with primary fields]

## 7. API DESIGN
[Key endpoints, REST/GraphQL/gRPC choice with justification]

## 8. SCALABILITY AND RELIABILITY
[How the system handles load, failure modes, bottlenecks]

## 9. SECURITY CONSIDERATIONS
[Authentication, authorisation, data protection, key threats]

## 10. DEVELOPMENT PHASES
- Phase 1 MVP: [what gets built first]
- Phase 2: [next iteration]
- Phase 3: [scale and polish]

## 11. KNOWN TRADE-OFFS
[Design decisions with honest acknowledgement of costs]
""",
    "evaluation_dimensions": [
        "Requirements completeness — Are functional and non-functional requirements well-specified?",
        "Architectural soundness — Are component boundaries clean with appropriate separation?",
        "Technology appropriateness — Is the tech stack justified and proportionate?",
        "Scalability thinking — Are bottlenecks identified and scalability strategy realistic?",
        "Trade-off awareness — Are design decisions explained with honest costs?"
    ]
}