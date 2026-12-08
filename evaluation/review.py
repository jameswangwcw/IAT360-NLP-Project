"""Export a blinded semantic review packet or score completed reviews."""
import argparse
import json
from collections import Counter
from pathlib import Path

from evaluate import HERE, fingerprint, load_questions, read_rows


def packet(run_dir, questions):
    rows = []
    for path in sorted(run_dir.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        q = questions[record["question_id"]]
        trace = record["trace"]
        rows.append({
            "review_id": fingerprint([record["config"], q["id"], trace]),
            "question_id": q["id"], "question": q["question"], "game": q["game"],
            "expected_behavior": q["expected_behavior"], "reference": q["reference_answer"],
            "claims": q["essential_claims"], "gold_locators": q["evidence"],
            "answer": trace["final_response"], "raw_response": trace["raw_response"],
            "retrieved": trace["retrieved"], "citation_ids_valid": record["citation_ids_valid"],
            "claim_covered": [None] * len(q["essential_claims"]),
            "behavior_correct": None, "material_contradiction": None,
            "unsupported_claim_count": None, "citation_support": None,
            "citation_page_match": None, "citation_section_match": None,
            "evidence_sufficient": None, "failure_classes": [], "reason": "", "reviewer": "",
        })
    return rows


def score(row):
    claims = row["claim_covered"]
    checks = [*claims, row["behavior_correct"], row["material_contradiction"]]
    unsupported = row["unsupported_claim_count"]
    if (not claims or len(claims) != len(row["claims"]) or any(type(x) is not bool for x in checks)
            or type(unsupported) is not int or unsupported < 0 or not row["reason"] or not row["reviewer"]):
        return None
    if row["material_contradiction"] or not any(claims):
        return 0
    if all(claims) and row["behavior_correct"] and not unsupported:
        return 2
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run-dir", type=Path)
    mode.add_argument("--completed", type=Path)
    parser.add_argument("--dataset", type=Path, default=HERE / "questions.jsonl")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.run_dir:
        rows = packet(args.run_dir, load_questions(args.dataset))
    else:
        rows = read_rows(args.completed)
        if len({r["review_id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate review IDs")
        for r in rows:
            r["correctness"] = score(r)
            r["completeness"] = (sum(r["claim_covered"]) / len(r["claims"])
                                 if r["correctness"] is not None else None)
        print(dict(Counter(str(r["correctness"]) for r in rows)))
    with args.output.open("x", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
