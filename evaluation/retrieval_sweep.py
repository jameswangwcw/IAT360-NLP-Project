"""Development-only comparison using the pinned MiniLM index and a BM25 ranker."""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

from evaluate import HERE, load_questions
from retrieval_check import run


def lexical_scores(query, documents):
    terms = set(re.findall(r"\w+", query.casefold()))
    bags = [Counter(re.findall(r"\w+", doc.casefold())) for doc in documents]
    lengths = [sum(b.values()) for b in bags]
    avg = sum(lengths) / len(bags)
    scores = [0.0] * len(bags)
    for term in terms:
        df = sum(term in bag for bag in bags)
        idf = math.log1p((len(bags) - df + 0.5) / (df + 0.5))
        for i, bag in enumerate(bags):
            tf = bag[term]
            scores[i] += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * lengths[i] / avg))
    return scores


def main():
    parser = argparse.ArgumentParser()
    for arg in ("index", "encoder", "tokenizer", "output"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    questions = load_questions(HERE / "questions.jsonl")
    index = json.loads(args.index.read_bytes())
    dense = run(SimpleNamespace(**vars(args), k=len(index), threshold=0.0, dataset=HERE / "questions.jsonl",
                                gold_index_sha="d23108d7f82056cd21ea48ae5e4fde3b3e9800d26c9f825ad1b4942e8b17e3f6"))
    configs = [(1,.35,False), (3,.25,False), (3,.35,False), (3,.45,False), (5,.35,False), (3,.35,True)]
    report = []
    for k, threshold, hybrid in configs:
        details = []
        for result in dense["rows"]:
            q = questions[result["question_id"]]
            gold = {e["index_row"] for e in q["evidence"]}
            candidates = [h for h in result["top"] if h["score"] >= threshold]
            if hybrid:
                game_rows = [i for i,r in enumerate(index) if r["game"] == q["game"]]
                scores = lexical_scores(q["question"], [index[i]["section"]+" "+index[i]["text"] for i in game_rows])
                lexical = sorted(zip(game_rows, scores), key=lambda pair: -pair[1])
                rank = {i: j for j,(i,s) in enumerate(lexical,1) if s > 0}
                fused = []
                for j,h in enumerate(candidates,1):
                    lex = rank.get(h["row"])
                    fused.append((1/(60+j) + (1/(60+lex) if lex else 0), h))
                candidates = [h for _,h in sorted(fused, key=lambda pair: -pair[0])]
            top = candidates[:k]
            hits = [i for i,h in enumerate(top,1) if h["row"] in gold]
            details.append(dict(id=q["id"], top=top, first=min(hits,default=0), recall=len(hits)/len(gold)))
        n = len(details)
        report.append(dict(k=k, threshold=threshold, ranking="RRF" if hybrid else "dense", n=n,
                           hits=sum(bool(r["first"]) for r in details), empty=sum(not r["top"] for r in details),
                           mean_recall=sum(r["recall"] for r in details)/n,
                           mrr=sum(1/r["first"] for r in details if r["first"])/n, rows=details))
    args.output.write_text(json.dumps(report, separators=(",",":"))+"\n", encoding="utf-8")
    for item in report:
        print({k:v for k,v in item.items() if k!="rows"})


if __name__ == "__main__":
    main()
