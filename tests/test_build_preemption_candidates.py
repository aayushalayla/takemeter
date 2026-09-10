import unittest

from scripts.build_preemption_candidates import (
    build_pair,
    choose_pair,
    clean_text,
    find_retrieval_cues,
    stable_identifier,
    temporal_status,
)


def make_record(
    *,
    edited=False,
    successful_author="challenger_a",
    unsuccessful_author="challenger_b",
    successful_created=200,
    unsuccessful_created=220,
):
    return {
        "submission_id": "t3_test",
        "comments_similarity": 0.72,
        "submission": {
            "title": "CMV: A synthetic view",
            "selftext": (
                "Some people might argue that X is harmful, "
                "but existing safeguards prevent that harm."
            ),
            "author": "original_poster",
            "created_utc": 100,
            "edited": edited,
        },
        "delta_comment": {
            "comments": [
                {
                    "id": "successful_comment",
                    "author": successful_author,
                    "body": "A substantive successful reply.",
                    "created_utc": successful_created,
                    "level": 0,
                }
            ]
        },
        "nodelta_comment": {
            "comments": [
                {
                    "id": "unsuccessful_comment",
                    "author": unsuccessful_author,
                    "body": "A substantive unsuccessful reply.",
                    "created_utc": unsuccessful_created,
                    "level": 0,
                }
            ]
        },
    }


class CandidateBuilderTests(unittest.TestCase):
    def test_clean_text_decodes_repeated_html(self):
        self.assertEqual(
            clean_text("A &amp;amp; B"),
            "A & B",
        )

    def test_retrieval_cue_is_detected(self):
        cues, excerpt = find_retrieval_cues(
            "Some people might argue that this is unfair."
        )

        self.assertIn("anticipated_objection", cues)
        self.assertIn("might argue", excerpt)

    def test_unedited_pair_is_eligible(self):
        pair, reason = build_pair(make_record())

        self.assertIsNone(reason)
        self.assertEqual(
            pair["temporal_status"],
            "original",
        )

    def test_edit_before_both_replies_is_eligible(self):
        pair, reason = build_pair(make_record(edited=150))

        self.assertIsNone(reason)
        self.assertEqual(
            pair["temporal_status"],
            "verified_pre_reply_edit",
        )

    def test_edit_after_a_reply_is_rejected(self):
        pair, reason = build_pair(make_record(edited=210))

        self.assertIsNone(pair)
        self.assertEqual(
            reason,
            "post_reply_edit",
        )

    def test_op_authored_reply_is_rejected(self):
        pair, reason = build_pair(make_record(unsuccessful_author="original_poster"))

        self.assertIsNone(pair)
        self.assertEqual(
            reason,
            "invalid_unsuccessful_root",
        )

    def test_highest_similarity_pair_is_selected(self):
        selected = choose_pair(
            [
                {
                    "similarity": 0.42,
                    "tie_breaker": ("a", "b"),
                },
                {
                    "similarity": 0.91,
                    "tie_breaker": ("c", "d"),
                },
            ]
        )

        self.assertEqual(
            selected["similarity"],
            0.91,
        )

    def test_ties_are_resolved_deterministically(self):
        selected = choose_pair(
            [
                {
                    "similarity": 0.8,
                    "tie_breaker": ("c", "d"),
                },
                {
                    "similarity": 0.8,
                    "tie_breaker": ("a", "b"),
                },
            ]
        )

        self.assertEqual(
            selected["tie_breaker"],
            ("a", "b"),
        )

    def test_stable_identifier_ignores_call_order(self):
        first = stable_identifier(
            "PAIR",
            "submission",
            "comment_a",
            "comment_b",
        )
        second = stable_identifier(
            "PAIR",
            "submission",
            "comment_a",
            "comment_b",
        )

        self.assertEqual(first, second)

    def test_boolean_true_edit_is_unresolved(self):
        status, reason = temporal_status(
            True,
            (200, 220),
        )

        self.assertIsNone(status)
        self.assertEqual(
            reason,
            "unresolved_edit_timestamp",
        )


if __name__ == "__main__":
    unittest.main()
