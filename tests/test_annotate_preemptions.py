import unittest
from unittest.mock import patch

from scripts.annotate_preemptions import (
    QuitWithoutSaving,
    collect_annotation,
    replace_annotation,
    stable_identifier,
)


def make_candidate():
    return {
        "screen_order": "1",
        "submission_id": "t3_test",
        "view_title": "CMV: Synthetic view",
        "view_text": "Synthetic original post.",
        "temporal_status": "original",
    }


class PreemptionAnnotatorTests(unittest.TestCase):
    def test_eligible_annotation_is_collected(self):
        responses = [
            "e",
            "1",
            "Some people argue X.",
            "X does not matter because Y.",
            "n",
            "h",
            "",
            "m",
            "",
        ]

        with patch(
            "builtins.input",
            side_effect=responses,
        ):
            screen, preemptions = collect_annotation(make_candidate())

        self.assertEqual(
            screen["screening_status"],
            "eligible",
        )
        self.assertEqual(
            screen["preemption_count"],
            "1",
        )
        self.assertEqual(len(preemptions), 1)
        self.assertEqual(
            preemptions[0]["preemption_conceded"],
            "0",
        )
        self.assertEqual(
            preemptions[0]["confidence"],
            "high",
        )

    def test_no_preemption_is_recorded(self):
        responses = [
            "n",
            "1",
            "h",
            "",
        ]

        with patch(
            "builtins.input",
            side_effect=responses,
        ):
            screen, preemptions = collect_annotation(make_candidate())

        self.assertEqual(
            screen["screening_status"],
            "no_preemption",
        )
        self.assertEqual(
            screen["exclusion_reason"],
            "no_specific_objection",
        )
        self.assertEqual(preemptions, [])

    def test_discussion_dependent_edit_can_be_excluded(
        self,
    ):
        responses = [
            "x",
            "3",
            "h",
            "",
        ]

        with patch(
            "builtins.input",
            side_effect=responses,
        ):
            screen, preemptions = collect_annotation(make_candidate())

        self.assertEqual(
            screen["screening_status"],
            "exclude",
        )
        self.assertEqual(
            screen["exclusion_reason"],
            "discussion_dependent_edit",
        )
        self.assertEqual(preemptions, [])

    def test_low_confidence_requires_notes(self):
        responses = [
            "e",
            "1",
            "Some people argue X.",
            "The OP dismisses X because Y.",
            "y",
            "l",
            "",
            "The boundary is ambiguous.",
            "h",
            "",
        ]

        with patch(
            "builtins.input",
            side_effect=responses,
        ):
            _, preemptions = collect_annotation(make_candidate())

        self.assertEqual(
            preemptions[0]["notes"],
            "The boundary is ambiguous.",
        )

    def test_quit_does_not_produce_annotation(self):
        with (
            patch(
                "builtins.input",
                return_value="q",
            ),
            self.assertRaises(QuitWithoutSaving),
        ):
            collect_annotation(make_candidate())

    def test_revising_removes_old_preemptions(self):
        screen_by_id = {
            "t3_test": {
                "submission_id": "t3_test",
                "screening_status": "eligible",
            }
        }
        existing = [
            {
                "submission_id": "t3_test",
                "preemption_id": "old",
            }
        ]
        replacement_screen = {
            "submission_id": "t3_test",
            "screening_status": "no_preemption",
        }

        revised = replace_annotation(
            screen_by_id,
            existing,
            replacement_screen,
            [],
        )

        self.assertEqual(revised, [])
        self.assertEqual(
            screen_by_id["t3_test"],
            replacement_screen,
        )

    def test_preemption_identifier_is_stable(self):
        first = stable_identifier(
            "PRE",
            "t3_test",
            1,
        )
        second = stable_identifier(
            "PRE",
            "t3_test",
            1,
        )

        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
