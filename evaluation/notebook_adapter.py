"""Use the original notebook functions in Colab without editing notebook cells."""
from types import FunctionType


def notebook_adapter(notebook, model, tokenizer, index):
    """Pass globals() from Colab after loading the reference notebook's function definitions."""
    original = notebook["generate_ruling"]

    def answer(game, question, config):
        trace = {"retrieved": [], "raw_response": None}
        settings = config["retrieval"]

        def retrieve(*args, **kwargs):
            kwargs["min_score"] = settings["min_score"]
            records = notebook["retrieve"](*args, **kwargs)
            trace["retrieved"] = [
                {"text": r["text"], "score": float(r["score"]), "game": r["game"],
                 "page": int(r["page"]), "section": r["section"]} for r in records
            ]
            return records

        def render(raw, evidence):
            trace["raw_response"] = raw
            return notebook["render_cited_answer"](raw, evidence)

        namespace = {**original.__globals__, "retrieve": retrieve, "render_cited_answer": render}
        instrumented = FunctionType(original.__code__, namespace, original.__name__,
                                    original.__defaults__, original.__closure__)
        trace["final_response"] = instrumented(game, question, model, tokenizer, index=index, top_k=settings["top_k"])
        return trace

    return answer
