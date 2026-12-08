"""CPU MiniLM retrieval check. Requires onnxruntime, tokenizers and numpy."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from evaluate import HERE, load_questions


def run(args):
    raw = args.index.read_bytes()
    index_hash = hashlib.sha256(raw).hexdigest()
    if index_hash != args.gold_index_sha.lower():
        raise ValueError("Gold row locators require their matching index SHA256")
    index = json.loads(raw)
    vectors = np.array([r["embedding"] for r in index], dtype=np.float32)
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenizer.no_padding()
    session = ort.InferenceSession(str(args.encoder), providers=["CPUExecutionProvider"])
    def encode(text):
        enc = tokenizer.encode(text)
        inputs = {"input_ids": [enc.ids], "attention_mask": [enc.attention_mask], "token_type_ids": [enc.type_ids]}
        feed = {v.name: np.asarray(inputs[v.name], dtype=np.int64) for v in session.get_inputs()}
        hidden = session.run(None, feed)[0]
        pooled = np.average(hidden[0], axis=0, weights=enc.attention_mask)
        return pooled / np.linalg.norm(pooled)

    sample = np.linspace(0, len(index) - 1, min(6, len(index)), dtype=int)
    self_cosines = [float(vectors[i] @ encode(index[i]["text"]) / np.linalg.norm(vectors[i])) for i in sample]
    rows = []
    for q in load_questions(args.dataset).values():
        if q["split"] != "development" or q["expected_behavior"] != "answer" or not q["evidence"]:
            continue
        gold = {e["index_row"] for e in q["evidence"]}
        if any(index[i]["game"] != q["game"] or index[i]["page"] != e["pdf_page"]
               or index[i]["section"] != e["section"] for e in q["evidence"] for i in [e["index_row"]]):
            raise ValueError(f"Gold locator mismatch for {q['id']}")
        scores = vectors @ encode(q["question"])
        candidates = [i for i, r in enumerate(index) if r["game"] == q["game"] and scores[i] >= args.threshold]
        best = sorted(candidates, key=lambda i: -scores[i])[:args.k]
        ranked_hits = [rank for rank, i in enumerate(best, 1) if i in gold]
        rows.append({"question_id": q["id"], "top": [{"row": i, "score": round(float(scores[i]), 6)} for i in best],
                     "first_listed_evidence_rank": min(ranked_hits, default=None),
                     "listed_row_recall": len(ranked_hits) / len(gold)})
    return {"index_sha256": index_hash, "encoder_sha256": hashlib.sha256(args.encoder.read_bytes()).hexdigest(),
            "tokenizer_sha256": hashlib.sha256(args.tokenizer.read_bytes()).hexdigest(),
            "k": args.k, "threshold": args.threshold, "n": len(rows),
            "self_check_rows": sample.tolist(), "self_check_cosines": self_cosines,
            "listed_hits": sum(r["first_listed_evidence_rank"] is not None for r in rows),
            "empty": sum(not r["top"] for r in rows), "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("index", "encoder", "tokenizer", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--dataset", type=Path, default=HERE / "questions.jsonl")
    parser.add_argument("--gold-index-sha", default="d23108d7f82056cd21ea48ae5e4fde3b3e9800d26c9f825ad1b4942e8b17e3f6")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--threshold", type=float, default=0.35)
    args = parser.parse_args()
    if args.k <= 0:
        parser.error("k must be positive")
    result = run(args)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({key: value for key, value in result.items() if key != "rows"})
