import csv
import tempfile
import unittest
from pathlib import Path

from scripts.analyze_outcomes import (
    LABEL_FIELDS,
    exact_mcnemar_p,
    holm_adjust,
    load_pairs,
)


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def make_annotation(item_id):
    row = {
        "item_id": item_id,
        "primary_challenge": "inference_challenge",
        "confidence": "high",
        "notes": "",
    }

    for label in LABEL_FIELDS:
        row[label] = "0"

    row["inference_challenge"] = "1"
    return row


class OutcomeAnalysisTests(unittest.TestCase):
    def test_exact_mcnemar_with_no_discordant_pairs(self):
        self.assertEqual(exact_mcnemar_p(0, 0), 1.0)

    def test_exact_mcnemar_for_three_pairs_in_one_direction(self):
        self.assertAlmostEqual(
            exact_mcnemar_p(3, 0),
            0.25,
        )

    def test_holm_adjustment_is_correct_and_monotonic(self):
        adjusted = holm_adjust(
            {
                "first": 0.01,
                "second": 0.04,
                "third": 0.20,
            }
        )

        self.assertAlmostEqual(adjusted["first"], 0.03)
        self.assertAlmostEqual(adjusted["second"], 0.08)
        self.assertAlmostEqual(adjusted["third"], 0.20)

    def test_load_pairs_joins_by_stable_item_id(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            annotation_path = root / "annotations.csv"
            outcome_path = root / "outcomes.csv"

            annotations = [
                make_annotation("TM-first"),
                make_annotation("TM-second"),
            ]
            outcomes = [
                {
                    "item_id": "TM-second",
                    "pair_code": "PAIR-one",
                    "outcome": "unsuccessful",
                },
                {
                    "item_id": "TM-first",
                    "pair_code": "PAIR-one",
                    "outcome": "successful",
                },
            ]

            write_csv(
                annotation_path,
                tuple(annotations[0]),
                annotations,
            )
            write_csv(
                outcome_path,
                ("item_id", "pair_code", "outcome"),
                outcomes,
            )

            pairs = load_pairs(
                annotation_path,
                outcome_path,
            )

            self.assertEqual(len(pairs), 1)
            self.assertEqual(
                pairs[0]["successful"]["item_id"],
                "TM-first",
            )
            self.assertEqual(
                pairs[0]["unsuccessful"]["item_id"],
                "TM-second",
            )

    def test_load_pairs_rejects_an_id_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            annotation_path = root / "annotations.csv"
            outcome_path = root / "outcomes.csv"

            annotation = make_annotation("TM-annotation")
            outcome = {
                "item_id": "TM-different",
                "pair_code": "PAIR-one",
                "outcome": "successful",
            }

            write_csv(
                annotation_path,
                tuple(annotation),
                [annotation],
            )
            write_csv(
                outcome_path,
                ("item_id", "pair_code", "outcome"),
                [outcome],
            )

            with self.assertRaisesRegex(
                ValueError,
                "ID mismatch",
            ):
                load_pairs(
                    annotation_path,
                    outcome_path,
                )


if __name__ == "__main__":
    unittest.main()
