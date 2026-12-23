"""Consistency checks for the committed results.json.

These tests do not retrain any model. They verify that the numbers quoted
in the README and the model card are internally consistent with the
confusion matrices stored in results.json at the repository root.
"""

import json
import unittest
from pathlib import Path

RESULTS = json.loads(
    (Path(__file__).resolve().parents[1] / "results.json").read_text(
        encoding="utf-8"
    )
)


class TestResultsConsistency(unittest.TestCase):
    def test_sample_composition(self):
        ds = RESULTS["dataset"]
        self.assertEqual(ds["n_samples"], ds["n_normal"] + ds["n_anomalies"])
        self.assertAlmostEqual(
            ds["anomaly_rate"], ds["n_anomalies"] / ds["n_samples"], places=9
        )

    def test_split_sizes(self):
        split = RESULTS["split"]
        self.assertEqual(split["train_normal"], 20000)
        self.assertEqual(split["test"], 80000)
        self.assertEqual(split["test_anomalies"], RESULTS["dataset"]["n_anomalies"])

    def test_confusion_matrices_sum_to_test_size(self):
        for name, r in RESULTS["results"].items():
            with self.subTest(model=name):
                tn, fp, fn, tp = r["cm"]
                self.assertEqual(tn + fp + fn + tp, RESULTS["split"]["test"])
                self.assertEqual(fn + tp, RESULTS["split"]["test_anomalies"])

    def test_precision_recall_match_confusion_matrix(self):
        for name, r in RESULTS["results"].items():
            with self.subTest(model=name):
                _tn, fp, fn, tp = r["cm"]
                self.assertAlmostEqual(r["precision"], tp / (tp + fp), places=9)
                self.assertAlmostEqual(r["recall"], tp / (tp + fn), places=9)

    def test_best_model_has_highest_roc_auc(self):
        best = max(RESULTS["results"], key=lambda k: RESULTS["results"][k]["roc_auc"])
        self.assertEqual(RESULTS["best_model"], best)


if __name__ == "__main__":
    unittest.main()
