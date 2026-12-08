"""Archived score replay and a resumable adapter interface for Colab experiments."""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONDITIONS = ("baseline", "rag3", "rag5", "rag8")
REFUSALS = {
    "The retrieved rulebook passages do not provide enough evidence to answer.": "generator_abstention",
    "INSUFFICIENT_EVIDENCE": "generator_abstention",
    "I could not find sufficiently relevant rulebook evidence for that question.": "empty_retrieval",
    "The generated answer did not include a verifiable evidence citation, so I cannot provide that ruling.": "missing_citation",
    "I could not verify the citation IDs in the generated answer, so I cannot provide that ruling.": "invalid_citation",
}


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_questions(path):
    rows = read_rows(path)
    questions = {r["id"]: r for r in rows}
    if len(rows) != len(questions) or not rows:
        raise ValueError("Missing questions or repeated question IDs")
    groups = defaultdict(set)
    for q in rows:
        groups[q["topic"]].add(q["split"])
    if any(len(splits) != 1 for splits in groups.values()):
        raise ValueError("Topic crosses splits")
    return questions


def replay(questions, archive):
    by_question = defaultdict(dict)
    for row in archive:
        qid, condition = row["question_id"], row["condition"]
        if condition in by_question[qid] or row["correctness"] not in (0, 1, 2):
            raise ValueError(f"Invalid archived grade or duplicate: {qid} {condition}")
        by_question[qid][condition] = row
    if set(questions) != set(by_question) or any(set(rows) != set(CONDITIONS) for rows in by_question.values()):
        raise ValueError("Incomplete question-condition grid")
    output = {}
    for condition in CONDITIONS:
        rows = [group[condition] for group in by_question.values()]
        paired = [group[condition] for group in by_question.values() if all(r["sheet_grade"] is not None for r in group.values())]
        counts = Counter(r["correctness"] for r in rows)
        rubric = Counter(r["rubric_grade"] for r in rows)
        graded_sheet = [r for r in rows if r["sheet_grade"] is not None]
        output[condition] = {
            "n": len(rows), "grade_counts": dict(sorted(counts.items())),
            "mean_grade": sum(r["correctness"] for r in rows) / len(rows),
            "combined_fully_correct": sum(r["combined_grade"] == 2 for r in rows),
            "reconciled_fully_correct": counts[2],
            "rubric_grade_counts": dict(sorted(rubric.items())),
            "rubric_mean": sum(r["rubric_grade"] for r in rows) / len(rows),
            "sheet_agreement_n": len(graded_sheet),
            "sheet_agreement_exact": sum(r["sheet_grade"] == r["rubric_grade"] for r in graded_sheet),
            "paired_sheet_n": len(paired), "paired_sheet_fully_correct": sum(r["sheet_grade"] == 2 for r in paired),
            "final_response_signatures": dict(Counter(REFUSALS.get(r["final_response"].strip(), "other") for r in rows)),
        }
    return output


def run_cases(answer, config, output_dir, dataset=HERE / "questions.jsonl", split="development", ids=None):
    """answer(game, question, config) returns raw_response, final_response, retrieved (ranked dicts with text and score)."""
    required = {"environment", "model", "model_revision", "git_commit", "preprocessing", "index_version",
                "retrieval", "generation", "prompt_version", "validation_version"}
    if required - config.keys():
        raise ValueError(f"Missing run metadata: {sorted(required - config.keys())}")
    questions = load_questions(dataset)
    if ids is not None and set(ids) - questions.keys():
        raise ValueError("Unknown requested ID")
    dataset_version = fingerprint(questions)
    run_dir = Path(output_dir) / fingerprint([dataset_version, config])
    run_dir.mkdir(parents=True, exist_ok=True)
    for qid, q in questions.items():
        if q["split"] != split or (ids is not None and qid not in ids):
            continue
        target = run_dir / (qid + ".json")
        if target.exists():
            continue
        result = answer(q["game"], q["question"], config)
        raw, final, passages = (result[key] for key in ("raw_response", "final_response", "retrieved"))
        if not isinstance(final, str) or not isinstance(passages, list):
            raise ValueError("Invalid adapter trace")
        for passage in passages:
            if not isinstance(passage["text"], str) or not isinstance(passage["score"], (int, float)):
                raise ValueError("Missing retrieval trace")
        cites = re.findall(r"\[E(\d+)\]", raw or "")
        signature = REFUSALS.get(final.strip())
        grade = 0 if signature and q["expected_behavior"] == "answer" else None
        record = {"question_id": qid, "dataset_version": dataset_version, "config": config,
                  "source": "fresh", "trace": result, "correctness": grade,
                  "explanation": "Required ruling absent" if grade == 0 else None,
                  "review_required": True, "response_signature": signature,
                  "citation_ids_valid": all(c in {str(i+1) for i in range(len(passages))} for c in cites) if cites else None,
                  "completeness": None, "expected_behavior_match": None, "citation_page_match": None,
                  "citation_section_match": None, "citation_support": None, "unsupported_claim_count": None,
                  "contradictory_claim_count": None, "retrieval_sufficiency": None, "failure_classes": []}
        from tempfile import NamedTemporaryFile
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=run_dir, delete=False) as tmp:
            json.dump(record, tmp, ensure_ascii=False)
        Path(tmp.name).replace(target)
    return run_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=HERE / "questions.jsonl")
    parser.add_argument("--archive", type=Path, default=HERE / "archive.jsonl")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(replay(load_questions(args.dataset), read_rows(args.archive)), indent=2)
    if args.output:
        args.output.write_text(report + "\n", encoding="utf-8")
    print(report)
