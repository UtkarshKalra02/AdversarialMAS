import re
import math
from collections import Counter


# ── 1. Structural Completeness ────────────────────────────────────────────────

def score_structural_completeness(output: str, schema: str) -> dict:
    """
    Checks what percentage of required schema sections appear in the output.
    Extracts ## N. HEADER patterns from schema and checks presence in output.
    """
    schema_headers = re.findall(r'##\s+\d+\.\s+([A-Z][A-Z\s\-&/]+)', schema)
    if not schema_headers:
        schema_headers = re.findall(r'##\s+(.+)', schema)

    if not schema_headers:
        return {"score": 0.0, "found": 0, "total": 0, "missing": []}

    output_upper = output.upper()
    found, missing = [], []

    for header in schema_headers:
        key_words = header.strip().upper().split()[:3]
        if all(w in output_upper for w in key_words):
            found.append(header)
        else:
            missing.append(header)

    score = len(found) / len(schema_headers)
    return {
        "score": round(score, 3),
        "found": len(found),
        "total": len(schema_headers),
        "missing": missing
    }


# ── 2. Output Length ──────────────────────────────────────────────────────────

def score_output_length(output: str) -> dict:
    """
    Word count normalised to 0-1. 800+ words = 1.0.
    Proxy for depth and comprehensiveness.
    """
    words = len(output.split())
    normalised = min(words / 800, 1.0)
    return {"score": round(normalised, 3), "word_count": words}


# ── 3. Coherence Score ────────────────────────────────────────────────────────

def _tokenise(text: str) -> Counter:
    stopwords = {
        "the","a","an","and","or","but","in","on","at","to","for","of","with",
        "by","from","is","are","was","were","be","been","have","has","had",
        "do","does","did","will","would","could","should","may","might",
        "this","that","these","those","it","its"
    }
    words = re.findall(r'\b[a-z]{3,}\b', text.lower())
    return Counter(w for w in words if w not in stopwords)


def _cosine_similarity(c1: Counter, c2: Counter) -> float:
    if not c1 or not c2:
        return 0.0
    intersection = set(c1.keys()) & set(c2.keys())
    dot = sum(c1[w] * c2[w] for w in intersection)
    mag1 = math.sqrt(sum(v**2 for v in c1.values()))
    mag2 = math.sqrt(sum(v**2 for v in c2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)


def score_coherence(output: str) -> dict:
    """
    Splits output into sections and measures average vocabulary overlap
    between consecutive sections. Higher = more thematically coherent.
    """
    sections = re.split(r'##\s+\d+\.', output)
    sections = [s.strip() for s in sections if len(s.strip()) > 50]

    if len(sections) < 2:
        return {"score": 0.5, "section_count": len(sections), "note": "insufficient sections"}

    similarities = []
    for i in range(len(sections) - 1):
        sim = _cosine_similarity(_tokenise(sections[i]), _tokenise(sections[i+1]))
        similarities.append(sim)

    avg = sum(similarities) / len(similarities)
    return {
        "score": round(avg, 3),
        "section_count": len(sections),
        "pairwise_similarities": [round(s, 3) for s in similarities]
    }


# ── 4. Revision Delta ─────────────────────────────────────────────────────────

def score_revision_delta(initial_output: str, final_output: str) -> dict:
    """
    How much did the output change from initial to final?
    High delta = critic produced meaningful revision.
    Only meaningful for Method 3 (adversarial).
    """
    if not initial_output or not final_output or initial_output == final_output:
        return {"score": None, "note": "not applicable for this method"}

    similarity = _cosine_similarity(_tokenise(initial_output), _tokenise(final_output))
    delta = round(1.0 - similarity, 3)
    return {
        "score": delta,
        "initial_final_similarity": round(similarity, 3),
        "note": "higher delta = more meaningful revision"
    }


# ── Master Evaluation Function ────────────────────────────────────────────────

def evaluate_output(result: dict, domain_config: dict) -> dict:
    """
    Runs all automated metrics on a single experiment result.
    Returns a dict of all scores for this result.
    """
    output = result["final_output"]
    schema = domain_config["schema"]

    initial_output = None
    if result.get("history") and len(result["history"]) > 1:
        initial_output = result["history"][0].get("output", "")

    completeness = score_structural_completeness(output, schema)
    length       = score_output_length(output)
    coherence    = score_coherence(output)
    delta        = score_revision_delta(initial_output, output)

    # Weighted composite: completeness 40%, coherence 40%, length 20%
    composite = round(
        (completeness["score"] * 0.4) +
        (coherence["score"]    * 0.4) +
        (length["score"]       * 0.2),
        3
    )

    return {
        "method": result.get("method"),
        "domain": result.get("domain"),
        "structural_completeness": completeness,
        "output_length": length,
        "coherence": coherence,
        "revision_delta": delta,
        "composite_automated_score": composite
    }