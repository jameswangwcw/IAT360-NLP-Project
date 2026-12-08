"""Compare exported indexes with the same raw questions and MiniLM query vectors."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
from evaluate import HERE, load_questions

INDEX_HASHES = {"original":"d23108d7f82056cd21ea48ae5e4fde3b3e9800d26c9f825ad1b4942e8b17e3f6",
                "kelvin":"561c08c15cbd27a3d6bf4a8a68581da7c9cb64053d3dfd821d839a53b9bbeff6"}


def compare(original, kelvin, encoder, tokenizer):
    tok = Tokenizer.from_file(str(tokenizer))
    tok.no_padding()
    model = ort.InferenceSession(str(encoder), providers=["CPUExecutionProvider"])
    questions = load_questions(HERE / "questions.jsonl")
    corpora = {}
    for name, path in (("original", original), ("kelvin", kelvin)):
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == INDEX_HASHES[name]
        rows = json.loads(raw)
        corpora[name] = rows, np.array([r["embedding"] for r in rows],dtype=np.float32)
    result = {}
    for qid, q in questions.items():
        if q["split"] != "development":
            continue
        enc = tok.encode(q["question"])
        inputs = dict(input_ids=[enc.ids], attention_mask=[enc.attention_mask], token_type_ids=[enc.type_ids])
        feed = {v.name: np.asarray(inputs[v.name],dtype=np.int64) for v in model.get_inputs()}
        hidden = model.run(None,feed)[0][0]
        query = np.average(hidden,axis=0,weights=enc.attention_mask)
        query /= np.linalg.norm(query)
        result[qid] = {}
        for name,(rows, vectors) in corpora.items():
            scores = vectors @ query
            pool = [i for i,r in enumerate(rows) if r["game"]==q["game"] and scores[i]>=0.35]
            rank = sorted(pool,key=lambda i:-scores[i])[:3]
            result[qid][name] = [{"row":i,"score":round(float(scores[i]),6)} for i in rank]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("original","kelvin","encoder","tokenizer","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    a = parser.parse_args()
    result = compare(a.original,a.kelvin,a.encoder,a.tokenizer)
    a.output.write_text(json.dumps(result,separators=(",",":"))+"\n",encoding="utf-8")
