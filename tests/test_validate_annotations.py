import unittest

from validate_annotations import (
    EXPECTED_COLUMNS,
    LABEL_FIELDS,
    build_report,
)


def make_valid_row(**overrides):
    row = {column: "" for column in EXPECTED_COLUMNS}

    for label in LABEL_FIELDS:
        row[label] = "0"

    row.update(
        {
            "item_id": "TM001-1",
            "view_title": "A synthetic viewpoint",
            "view_text": "A synthetic explanation of the viewpoint.",
            "argument_text": "That conclusion does not follow.",
            "inference_challenge": "1",
            "primary_challenge": "inference_challenge",
            "confidence": "high",
        }
    )

    row.update(overrides)
    return row


class AnnotationValidationTests(unittest.TestCase):
    def test_valid_multilabel_row_passes(self):
        row = make_valid_row(
            evidence_scope_challenge="1",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertEqual(report["errors"], [])
        self.assertEqual(report["completed_rows"], 1)
        self.assertEqual(
            report["label_counts"]["inference_challenge"],
            1,
        )
        self.assertEqual(
            report["label_counts"]["evidence_scope_challenge"],
            1,
        )
        self.assertEqual(
            report["primary_counts"]["inference_challenge"],
            1,
        )

    def test_incomplete_template_is_allowed_only_when_requested(self):
        row = make_valid_row(
            inference_challenge="",
            primary_challenge="",
            confidence="",
        )

        strict_report = build_report(
            EXPECTED_COLUMNS,
            [row],
        )
        draft_report = build_report(
            EXPECTED_COLUMNS,
            [row],
            require_complete=False,
        )

        self.assertTrue(strict_report["errors"])
        self.assertEqual(draft_report["errors"], [])
        self.assertEqual(draft_report["completed_rows"], 0)

    def test_invalid_binary_value_is_rejected(self):
        row = make_valid_row(
            definition_challenge="yes",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("invalid binary value" in error for error in report["errors"])
        )

    def test_primary_challenge_is_required(self):
        row = make_valid_row(primary_challenge="")
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("missing primary_challenge" in error for error in report["errors"])
        )

    def test_invalid_primary_challenge_is_rejected(self):
        row = make_valid_row(
            primary_challenge="not_a_label",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("invalid primary_challenge" in error for error in report["errors"])
        )

    def test_primary_challenge_must_also_be_selected(self):
        row = make_valid_row(
            primary_challenge="definition_challenge",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("must also be marked 1" in error for error in report["errors"])
        )

    def test_no_substantive_challenge_can_stand_alone(self):
        row = make_valid_row(
            inference_challenge="0",
            no_substantive_challenge="1",
            primary_challenge="no_substantive_challenge",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertEqual(report["errors"], [])
        self.assertEqual(report["completed_rows"], 1)

    def test_no_substantive_challenge_cannot_conflict(self):
        row = make_valid_row(
            no_substantive_challenge="1",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(any("conflicts" in error for error in report["errors"]))

    def test_other_challenge_requires_notes(self):
        row = make_valid_row(
            inference_challenge="0",
            other_challenge="1",
            primary_challenge="other_challenge",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("other_challenge requires notes" in error for error in report["errors"])
        )

    def test_low_confidence_requires_notes(self):
        row = make_valid_row(confidence="low")
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("low confidence requires notes" in error for error in report["errors"])
        )

    def test_at_least_one_label_is_required(self):
        row = make_valid_row(
            inference_challenge="0",
            primary_challenge="",
        )
        report = build_report(EXPECTED_COLUMNS, [row])

        self.assertTrue(
            any("no challenge label selected" in error for error in report["errors"])
        )

    def test_duplicate_item_id_is_rejected(self):
        row = make_valid_row()
        report = build_report(
            EXPECTED_COLUMNS,
            [row, row.copy()],
        )

        self.assertTrue(any("duplicate item_id" in error for error in report["errors"]))


if __name__ == "__main__":
    unittest.main()
