"""Smoke-test every private Colab experiment path without GPU or credentials."""
import json
import os
import re
import shutil
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

from evaluate import HERE, load_questions, run_cases
from notebook_adapter import notebook_adapter
from review import packet


class Inputs(dict):
    def to(self, device):
        return self


class ColabExperimentTests(unittest.TestCase):
    def test_all_paths(self):
        nb = json.loads((HERE / "colab_diagnostic.ipynb").read_text(encoding="utf-8"))
        cells = ["".join(c["source"]) for c in nb["cells"]]
        original_dir = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                self.check_experiment(cells)
            finally:
                os.chdir(original_dir)

    def check_experiment(self, cells):
        dataset = Path("four_cases.jsonl")
        data_cell = next(c for c in cells if c.startswith("%%writefile four_cases"))
        dataset.write_text(data_cell.split("\n", 1)[1], encoding="utf-8")
        cases = load_questions(dataset)
        case_ids = {q["question"]: i for i, q in cases.items()}
        index = [dict(text="fixture", section="fixture", printed_page=1, page=1,
                      game="CATAN", edition="fixture") for _ in range(162)]
        model = MagicMock()
        tokenizer = MagicMock(eos_token_id=1)
        tokenizer.side_effect = lambda *a, **kw: Inputs(input_ids=SimpleNamespace(shape=(1, 1)))
        tokenizer.decode.return_value = "Fixture [E1]"
        torch = MagicMock()
        torch.cuda.get_device_name.return_value = "fixture"
        torch.__version__ = "fixture"
        torch.inference_mode.side_effect = nullcontext
        env = dict(globals(), **locals(), active_index=index, TOP_K=3, GENERATION_MIN_SCORE=.35,
                   encoder=None, GAMES=("CATAN", "Monopoly"), files=MagicMock(), model_id="fixture",
                   revision="fixture", index_version="fixture", encoder_revision="fixture",
                   scores_by_question={q: [0.6]*len(index) for q in case_ids},
                   transformers=SimpleNamespace(__version__="fixture"), pd=SimpleNamespace(notna=lambda x: x is not None))
        exec(next(c for c in cells if c.startswith("def original_route_game")), env)
        exec(cells[-1], env)
        records = [json.loads(p.read_text(encoding="utf-8")) for p in Path("referee_diagnostic").glob("*/Q*.json")]
        self.assertEqual(len(records), 17)
        self.assertEqual(model.generate.call_count, 16)
        q10 = {r["config"]["condition"]: r for r in records if r["question_id"] == "Q010"}
        self.assertIsNone(q10["original"]["trace"]["raw_response"])
        self.assertEqual(q10["fixed_route"]["trace"]["raw_response"], "Fixture [E1]")
        self.assertTrue(q10["oracle"]["citation_ids_valid"])
        self.assertTrue(Path("referee_diagnostic_results.zip").is_file())
