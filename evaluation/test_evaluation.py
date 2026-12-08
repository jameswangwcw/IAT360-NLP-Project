import ast
import json
import re
import tempfile
import unittest
from pathlib import Path

from evaluate import HERE, load_questions, read_rows, replay, run_cases
from notebook_adapter import notebook_adapter
from review import packet, score


def notebook_functions():
    notebook = json.loads((HERE.parent / "board_game_rules_referee.ipynb").read_text(encoding="utf-8"))
    scope = {"re": re, "GAMES": ("CATAN", "Monopoly"), "active_index": [], "TOP_K": 3,
             "encoder": None, "GENERATION_MIN_SCORE": 0.35}
    for cell in notebook["cells"]:
        code = "".join(cell["source"])
        if "def generate_ruling(" in code:
            functions = [node for node in ast.parse(code).body if isinstance(node, ast.FunctionDef)]
            exec(compile(ast.Module(body=functions, type_ignores=[]), "<notebook>", "exec"), scope)
    return scope


class EvaluationTests(unittest.TestCase):
    def test_source_disagreements(self):
        rows = read_rows(HERE / "archive.jsonl")
        conflicts = [r for r in rows if r["sheet_grade"] is not None and r["sheet_grade"] != r["combined_grade"]]
        self.assertEqual(len(conflicts), 11)
        self.assertTrue(all(r["grade_basis"] == "adjudicated" for r in conflicts))
        with self.assertRaises(ValueError):
            replay(load_questions(HERE / "questions.jsonl"), rows + rows[:1])

    def test_original_router_and_renderer(self):
        scope = notebook_functions()
        q = load_questions(HERE / "questions.jsonl")
        route = scope["route_game"]
        self.assertEqual(route("CATAN", q["Q010"]["question"]), ("CATAN", None))
        self.assertIn("Switch", route("CATAN", "How do auctions work in Monopoly?")[1])
        self.assertIn("one game", route("CATAN", "Compare CATAN Monopoly development cards with Monopoly auctions")[1])
        self.assertEqual(route("Monopoly", "How do Monopoly cards work?"), ("Monopoly", None))
        self.assertIn("one game", scope["route_game"]("Monopoly", q["Q119"]["question"])[1])
        self.assertIn("citation IDs", scope["render_cited_answer"]("Rule [E3]", [{}]))
        self.assertIn("did not include", scope["render_cited_answer"]("Rule (E1)", [{}]))

    def test_adapter_cache_and_review(self):
        scope = notebook_functions()
        calls = []
        def retrieve(*args, **kwargs):
            calls.append(kwargs)
            return []
        scope["retrieve"] = retrieve
        config = dict(environment="test", model="fixture", model_revision="fixture", git_commit="fixture",
                      preprocessing="fixture", index_version="fixture", retrieval={"min_score": 0.35, "top_k": 3},
                      generation={}, prompt_version="fixture", validation_version="fixture")
        with tempfile.TemporaryDirectory() as tmp:
            adapter = notebook_adapter(scope, None, None, [])
            for _ in range(2):
                run = run_cases(adapter, config, tmp, ids=["Q001", "Q010"])
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0]["min_score"], 0.35)
            rows = packet(run, load_questions(HERE / "questions.jsonl"))
            self.assertEqual(len(rows), 2)
            self.assertIsNone(score(rows[0]))
            row = rows[0]
            row.update(claim_covered=[True] * len(row["claims"]), behavior_correct=True, material_contradiction=False,
                       unsupported_claim_count=0, reviewer="fixture", reason="scoring fixture")
            self.assertEqual(score(row), 2)
            row["claim_covered"][0] = False
            self.assertEqual(score(row), 1)
            row["material_contradiction"] = True
            self.assertEqual(score(row), 0)


if __name__ == "__main__":
    unittest.main()
