# evaluation/llm_judge.py
# LLM-as-Judge evaluation following Zheng et al. (2023) MT-Bench methodology.
# Gemini evaluates each output independently across 4 quality dimensions.
# Outputs are evaluated blind — the judge does not know which method produced them.

import re
import json
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import client, MODEL


JUDGE_DIMENSIONS = [
    {
        "id": "quality",
        "name": "Overall Quality",
        "description": "How comprehensive, accurate, specific, and professionally produced is this output? Does it demonstrate genuine domain expertise or is it generic and shallow?"
    },
    {
        "id": "usefulness",
        "name": "Practical Usefulness",
        "description": "How useful would this output be to someone actually working in this domain? Could they act on this directly or is it too vague?"
    },
    {
        "id": "coherence",
        "name": "Coherence and Consistency",
        "description": "Does the output flow logically? Are sections internally consistent? Do the numbers, claims, and recommendations align with each other?"
    },
    {
        "id": "faithfulness",
        "name": "Faithfulness to Requirements",
        "description": "Does the output fully address what was requested? Does it follow the required structure and cover all necessary aspects?"
    }
]


def _build_judge_prompt(domain_name: str, user_input: str, output: str) -> str:
    dimensions_str = "\n".join([
        f"- {d['name']}: {d['description']}"
        for d in JUDGE_DIMENSIONS
    ])

    return f"""You are an expert evaluator assessing the quality of AI-generated outputs.
You will evaluate a {domain_name} output on 4 dimensions using a 1-5 scale.

Be fair but rigorous. A score of 3 means genuinely average — not good, not terrible.
Reserve 5 for truly excellent outputs that demonstrate real depth and expertise.
Give 1-2 for outputs that are vague, generic, unrealistic, or miss the point.

EVALUATION DIMENSIONS:
{dimensions_str}

SCORING SCALE:
1 = Very poor — generic, vague, unrealistic, or fundamentally flawed
2 = Below average — some substance but significant weaknesses
3 = Average — competent but not impressive, lacks depth or specificity
4 = Good — solid, specific, well-reasoned with minor weaknesses
5 = Excellent — thorough, specific, realistic, demonstrates genuine expertise

THE TASK THAT WAS GIVEN:
{user_input}

THE OUTPUT TO EVALUATE:
{output}

---

Respond in this EXACT format and nothing else:

SCORES:
quality: [1-5]
usefulness: [1-5]
coherence: [1-5]
faithfulness: [1-5]

REASONING:
quality: [one sentence explaining your score]
usefulness: [one sentence explaining your score]
coherence: [one sentence explaining your score]
faithfulness: [one sentence explaining your score]

OVERALL: [X]/5
"""


def _parse_judge_response(response_text: str) -> dict:
    """Parse the structured judge response into a scores dict."""
    scores = {}
    reasoning = {}

    try:
        # Extract individual scores
        for dim in JUDGE_DIMENSIONS:
            dim_id = dim["id"]
            # Match "quality: 4" or "quality: 4.5" patterns
            pattern = rf'{dim_id}:\s*([0-9.]+)'
            matches = re.findall(pattern, response_text.lower())
            if matches:
                scores[dim_id] = float(matches[0])

        # Extract reasoning lines
        reasoning_section = re.search(r'REASONING:(.*?)OVERALL:', response_text, re.DOTALL)
        if reasoning_section:
            reasoning_text = reasoning_section.group(1)
            for dim in JUDGE_DIMENSIONS:
                dim_id = dim["id"]
                pattern = rf'{dim_id}:\s*(.+?)(?:\n|$)'
                match = re.search(pattern, reasoning_text.lower())
                if match:
                    reasoning[dim_id] = match.group(1).strip()

        # Extract overall score
        overall_match = re.search(r'OVERALL:\s*([0-9.]+)\s*/\s*5', response_text)
        overall = float(overall_match.group(1)) if overall_match else None

        # If overall not found, compute from individual scores
        if overall is None and scores:
            overall = sum(scores.values()) / len(scores)

        # Validate all 4 dimensions present
        for dim in JUDGE_DIMENSIONS:
            if dim["id"] not in scores:
                scores[dim["id"]] = None

        return {
            "scores": scores,
            "reasoning": reasoning,
            "overall": round(overall, 2) if overall else None,
            "parse_success": len(scores) == 4
        }

    except Exception as e:
        return {
            "scores": {d["id"]: None for d in JUDGE_DIMENSIONS},
            "reasoning": {},
            "overall": None,
            "parse_success": False,
            "parse_error": str(e)
        }


def judge_single_output(domain_name: str, user_input: str, output: str, retries: int = 2) -> dict:
    """
    Judge a single output using LLM-as-Judge methodology.
    Returns parsed scores and reasoning.
    """
    prompt = _build_judge_prompt(domain_name, user_input, output)

    for attempt in range(retries + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            parsed = _parse_judge_response(response.choices[0].message.content)
            parsed["raw_response"] = response.choices[0].message.content
            return parsed

        except Exception as e:
            if attempt < retries:
                print(f"  ⚠ Judge attempt {attempt+1} failed: {e}. Retrying...")
                time.sleep(3)
            else:
                return {
                    "scores": {d["id"]: None for d in JUDGE_DIMENSIONS},
                    "reasoning": {},
                    "overall": None,
                    "parse_success": False,
                    "error": str(e)
                }


def judge_result_file(filepath: str, delay: float = 4.0) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Handle both flat (self_refine) and nested (other methods) structure
    if "metadata" in data:
        method = data["metadata"]["method"]
        domain = data["metadata"]["domain"]
        user_input = data["result"]["input"]
        final_output = data["result"]["final_output"]
        prompt_index = data["metadata"]["prompt_index"]
    else:
        method = data["method"]
        domain = data["domain"]
        user_input = data["input"]
        final_output = data["final_output"]
        prompt_index = "?"

    print(f"  Judging: {method} | {domain} | prompt {prompt_index}")

    judgment = judge_single_output(domain, user_input, final_output)

    data["llm_judge"] = judgment
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    time.sleep(delay)
    return judgment

def run_all_judgments(results_dir: str = "results", delay: float = 4.0):
    """
    Runs LLM-as-Judge on all result files that don't already have judgments.
    Prints a summary table when done.
    """
    result_files = []
    for root, dirs, files in os.walk(results_dir):
        for f in files:
            if f.endswith(".json") and not f.startswith("summary") and not f.startswith("self_refine_summary"):
                result_files.append(os.path.join(root, f))

    if not result_files:
        print("No result files found. Run experiments first.")
        return

    # Skip files already judged
    to_judge = []
    for filepath in result_files:
        with open(filepath, "r") as f:
            data = json.load(f)
        if "llm_judge" not in data:
            to_judge.append(filepath)

    print(f"\n{'='*60}")
    print(f"LLM-as-Judge Evaluation")
    print(f"Files to judge: {len(to_judge)} / {len(result_files)}")
    print(f"{'='*60}\n")

    judgments = []
    for i, filepath in enumerate(to_judge):
        print(f"[{i+1}/{len(to_judge)}]", end=" ")
        judgment = judge_result_file(filepath, delay=delay)
        judgments.append({
            "file": os.path.basename(filepath),
            "overall": judgment.get("overall")
        })

    print(f"\n✓ Judging complete.")
    return judgments


if __name__ == "__main__":
    run_all_judgments()