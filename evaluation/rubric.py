import json
import random
import string
from datetime import datetime


RUBRIC_DIMENSIONS = [
    {
        "id": "quality",
        "name": "Overall Quality",
        "description": "How comprehensive, accurate, and professionally produced is this output overall?",
        "scale": "1=Very poor | 2=Below average | 3=Average | 4=Good | 5=Excellent"
    },
    {
        "id": "coherence",
        "name": "Coherence and Structure",
        "description": "Does the output flow logically? Are sections well-connected and internally consistent?",
        "scale": "1=Incoherent | 2=Mostly disjointed | 3=Adequate | 4=Mostly coherent | 5=Fully coherent"
    },
    {
        "id": "usefulness",
        "name": "Practical Usefulness",
        "description": "How useful would this output be to someone actually working in this domain?",
        "scale": "1=Useless | 2=Marginally useful | 3=Somewhat useful | 4=Useful | 5=Very useful"
    },
    {
        "id": "faithfulness",
        "name": "Faithfulness to Requirements",
        "description": "Does the output address what was asked? Does it follow the required structure?",
        "scale": "1=Ignores requirements | 2=Partial | 3=Mostly | 4=Fully | 5=Exceeds requirements"
    }
]


def _random_id() -> str:
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


def generate_evaluation_sheet(results_bundle: list, domain_name: str, evaluator_name: str = "") -> dict:
    """
    Takes list of results (one per method, same domain + prompt),
    assigns blind IDs, shuffles order, generates evaluation sheet.
    Evaluator never sees which method produced which output.
    """
    entries = [{"blind_id": _random_id(), "method": r.get("method"), "output": r.get("final_output")}
               for r in results_bundle]
    random.shuffle(entries)

    return {
        "sheet_id": _random_id(),
        "domain": domain_name,
        "evaluator": evaluator_name,
        "created_at": datetime.now().isoformat(),
        "rubric_dimensions": RUBRIC_DIMENSIONS,
        "outputs_to_evaluate": [
            {
                "blind_id": e["blind_id"],
                "output": e["output"],
                "scores": {d["id"]: None for d in RUBRIC_DIMENSIONS},
                "notes": ""
            }
            for e in entries
        ],
        "_blind_id_to_method": {e["blind_id"]: e["method"] for e in entries}  # hidden from evaluator
    }


def process_evaluation_sheet(sheet: dict) -> dict:
    """
    After human fills in scores, resolves blind IDs and returns method-level results.
    """
    mapping = sheet.get("_blind_id_to_method", {})
    results = {}

    for entry in sheet.get("outputs_to_evaluate", []):
        blind_id = entry["blind_id"]
        method = mapping.get(blind_id, "unknown")
        scores = {k: v for k, v in entry.get("scores", {}).items() if v is not None}
        avg = sum(scores.values()) / len(scores) if scores else 0.0

        results[method] = {
            "blind_id": blind_id,
            "individual_scores": entry.get("scores"),
            "average_human_score": round(avg, 2),
            "notes": entry.get("notes", "")
        }

    return {"domain": sheet["domain"], "evaluator": sheet.get("evaluator"), "method_scores": results}


def save_evaluation_sheet(sheet: dict, path: str):
    """Save evaluation sheet to JSON for the human evaluator to fill in."""
    # Remove the blind mapping before sending to evaluator
    public_sheet = {k: v for k, v in sheet.items() if k != "_blind_id_to_method"}
    with open(path, "w") as f:
        json.dump(public_sheet, f, indent=2)
    print(f"Evaluation sheet saved: {path}")
    print("Fill in the 'scores' fields (1-5) for each output, then run process_results.py")