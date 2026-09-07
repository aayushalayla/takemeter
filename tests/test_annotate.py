import unittest

from scripts.annotate import (
    annotation_is_complete,
    apply_annotation,
    normalize_confidence,
    parse_primary_selection,
    parse_selection,
)
from validate_annotations import EXPECTED_COLUMNS, LABEL_FIELDS


def make_row():
    row = {column: "" for column in EXPECTED_COLUMNS}
    row.update(
        {
            "item_id": "TM001-1",
            "view_title": "Synthetic title",
            "view_text": "Synthetic view",
            "argument_text": "Synthetic counterargument",
        }
    )
    return row


class AnnotatorTests(unittest.TestCase):
    def test_parse_selection_accepts_multiple_labels(self):
        self.assertEqual(
            parse_selection("2, 6"),
            (
                "evidence_scope_challenge",
                "inference_challenge",
            ),
        )

    def test_no_substantive_challenge_must_be_selected_alone(self):
        with self.assertRaises(ValueError):
            parse_selection("1, 8")

    def test_primary_selection_must_be_selected_label(self):
        selected = (
            "evidence_scope_challenge",
            "inference_challenge",
        )

        self.assertEqual(
            parse_primary_selection("6", selected),
            "inference_challenge",
        )

        with self.assertRaises(ValueError):
            parse_primary_selection("1", selected)

    def test_apply_annotation_populates_every_label(self):
        annotated = apply_annotation(
            make_row(),
            (
                "definition_challenge",
                "inference_challenge",
            ),
            "inference_challenge",
            "h",
            "",
        )

        self.assertEqual(
            annotated["definition_challenge"],
            "1",
        )
        self.assertEqual(
            annotated["inference_challenge"],
            "1",
        )
        self.assertEqual(
            annotated["causal_reframe"],
            "0",
        )
        self.assertEqual(
            annotated["primary_challenge"],
            "inference_challenge",
        )
        self.assertEqual(annotated["confidence"], "high")
        self.assertTrue(all(annotated[label] in {"0", "1"} for label in LABEL_FIELDS))

    def test_primary_challenge_must_be_selected(self):
        with self.assertRaises(ValueError):
            apply_annotation(
                make_row(),
                ("inference_challenge",),
                "definition_challenge",
                "high",
                "",
            )

    def test_other_challenge_requires_notes(self):
        with self.assertRaises(ValueError):
            apply_annotation(
                make_row(),
                ("other_challenge",),
                "other_challenge",
                "high",
                "",
            )

    def test_low_confidence_requires_notes(self):
        with self.assertRaises(ValueError):
            apply_annotation(
                make_row(),
                ("inference_challenge",),
                "inference_challenge",
                "low",
                "",
            )

    def test_confidence_shortcuts_are_supported(self):
        self.assertEqual(
            normalize_confidence("m"),
            "medium",
        )

    def test_completed_annotation_is_detected(self):
        annotated = apply_annotation(
            make_row(),
            ("practical_consequence",),
            "practical_consequence",
            "medium",
            "",
        )

        self.assertTrue(annotation_is_complete(annotated))

    def test_annotation_without_primary_is_incomplete(self):
        annotated = apply_annotation(
            make_row(),
            ("practical_consequence",),
            "practical_consequence",
            "high",
            "",
        )
        annotated["primary_challenge"] = ""

        self.assertFalse(annotation_is_complete(annotated))


if __name__ == "__main__":
    unittest.main()
