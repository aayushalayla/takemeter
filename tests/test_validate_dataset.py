import unittest

from validate_dataset import VALID_LABELS, build_report, load_dataset

EXPECTED_DISTRIBUTION = {
    "causal_reframe": 20,
    "definition_challenge": 24,
    "evidence_scope_challenge": 30,
    "practical_consequence": 26,
}


class DatasetValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report(load_dataset())

    def test_dataset_contains_100_examples(self):
        self.assertEqual(self.report["row_count"], 100)

    def test_label_distribution_is_expected(self):
        self.assertEqual(self.report["label_counts"], EXPECTED_DISTRIBUTION)
        self.assertEqual(set(self.report["label_counts"]), VALID_LABELS)

    def test_dataset_has_no_validation_errors(self):
        self.assertEqual(self.report["errors"], [])


if __name__ == "__main__":
    unittest.main()