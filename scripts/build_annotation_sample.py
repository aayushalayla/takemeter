import bz2
import csv
import hashlib
import html
import json
import random
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "webis-cmv-20-pairs.jsonl.bz2"
ANNOTATION_PATH = PROJECT_ROOT / "data" / "processed" / "annotation_sample.csv"
OUTCOME_PATH = PROJECT_ROOT / "data" / "processed" / "outcome_key.csv"

SAMPLE_SIZE = 100
RANDOM_SEED = 20260909

MAX_VIEW_WORDS = 1200
MAX_ARGUMENT_WORDS = 800

OUTCOME_LEAK_PATTERN = re.compile(
    r"\bchanged\s+my\s+view\b|"
    r"\b(?:my\s+)?view\s+(?:has\s+|had\s+|was\s+|is\s+)?"
    r"(?:been\s+)?changed\b|"
    r"\b(?:award(?:ed|ing)?|give|gave|given|giving|"
    r"receive(?:d)?|got|earn(?:ed)?)\s+"
    r"(?:(?:a|the|one|some|several|a few)\s+)?"
    r"delta(?:s)?\b|"
    r"\bthanks?(?:\s+you)?\s+for\s+"
    r"(?:(?:a|the)\s+)?delta\b|"
    r"\bdelta(?:s)?\s+(?:was|were|will\s+be|have\s+been)\s+"
    r"(?:awarded|given|received)\b|"
    r"\b(?:after|through)\s+(?:reading|seeing)\s+"
    r"(?:the\s+)?comments\b.{0,250}\b"
    r"(?:change|changed|revised|accept|concede|"
    r"recogniz|realis|realiz)\w*\b|"
    r"[∆Δ]",
    re.IGNORECASE,
)

LABEL_FIELDS = (
    "definition_challenge",
    "evidence_scope_challenge",
    "causal_reframe",
    "practical_consequence",
    "normative_premise_challenge",
    "inference_challenge",
    "other_challenge",
    "no_substantive_challenge",
)

PRIMARY_CHALLENGE_FIELD = "primary_challenge"


def clean_text(value):
    """Normalize whitespace and decode archived HTML entities."""
    text = value or ""

    # Some archived Reddit text was escaped more than once.
    for _ in range(2):
        text = html.unescape(text)

    return " ".join(text.replace("\xa0", " ").split())


def is_usable(value):
    """Return whether archived text contains usable content."""
    text = clean_text(value)

    return bool(text) and text.lower() not in {
        "[deleted]",
        "[removed]",
    }


def contains_outcome_leakage(*texts):
    """Detect language that may reveal post-discussion outcomes."""
    combined = " ".join(texts)
    return bool(OUTCOME_LEAK_PATTERN.search(combined))


def exceeds_length_limits(view_text, argument_texts):
    """Exclude extreme outliers that are impractical to annotate."""
    if len(view_text.split()) > MAX_VIEW_WORDS:
        return True

    return any(
        len(argument.split()) > MAX_ARGUMENT_WORDS for argument in argument_texts
    )


def stable_identifier(prefix, *source_ids):
    """Create an order-independent pseudonymous identifier."""
    material = "\x1f".join(str(value) for value in source_ids)
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]

    return f"{prefix}-{digest}"


def is_valid_root_comment(submission, comment):
    """Check that a comment is an independent top-level challenge."""
    op_author = clean_text(submission.get("author")).lower()
    comment_author = clean_text(comment.get("author")).lower()

    # Reject known self-comments, but do not reject deleted
    # author metadata merely because identity cannot be compared.
    if (
        is_usable(op_author)
        and is_usable(comment_author)
        and comment_author == op_author
    ):
        return False

    return comment.get("level") == 0


def load_eligible_pairs():
    """Load matched argument pairs satisfying the sampling rules."""
    eligible = []

    with bz2.open(
        RAW_PATH,
        "rt",
        encoding="utf-8",
    ) as source:
        for source_number, line in enumerate(
            source,
            start=1,
        ):
            record = json.loads(line)

            submission = record["submission"]
            successful_path = record["delta_comment"]["comments"]
            unsuccessful_path = record["nodelta_comment"]["comments"]

            if not successful_path or not unsuccessful_path:
                continue

            successful_root = successful_path[0]
            unsuccessful_root = unsuccessful_path[0]

            if successful_root.get("id") == unsuccessful_root.get("id"):
                continue

            if not is_valid_root_comment(
                submission,
                successful_root,
            ):
                continue

            if not is_valid_root_comment(
                submission,
                unsuccessful_root,
            ):
                continue

            submission_id = clean_text(record.get("submission_id"))
            successful_comment_id = clean_text(successful_root.get("id"))
            unsuccessful_comment_id = clean_text(unsuccessful_root.get("id"))

            identifiers = (
                submission_id,
                successful_comment_id,
                unsuccessful_comment_id,
            )

            if not all(is_usable(identifier) for identifier in identifiers):
                continue

            title = clean_text(submission.get("title"))
            view_text = clean_text(submission.get("selftext"))
            successful_text = clean_text(successful_root.get("body"))
            unsuccessful_text = clean_text(unsuccessful_root.get("body"))

            required_texts = (
                title,
                view_text,
                successful_text,
                unsuccessful_text,
            )

            if not all(is_usable(text) for text in required_texts):
                continue

            if contains_outcome_leakage(*required_texts):
                continue

            if exceeds_length_limits(
                view_text,
                (
                    successful_text,
                    unsuccessful_text,
                ),
            ):
                continue

            eligible.append(
                {
                    "source_number": source_number,
                    "submission_id": submission_id,
                    "similarity": record["comments_similarity"],
                    "view_title": title,
                    "view_text": view_text,
                    "arguments": [
                        {
                            "outcome": "successful",
                            "text": successful_text,
                            "comment_id": (successful_comment_id),
                            "path_length": len(successful_path),
                            "root_received_delta": bool(successful_root.get("delta")),
                        },
                        {
                            "outcome": "unsuccessful",
                            "text": unsuccessful_text,
                            "comment_id": (unsuccessful_comment_id),
                            "path_length": len(unsuccessful_path),
                            "root_received_delta": bool(unsuccessful_root.get("delta")),
                        },
                    ],
                }
            )

    return eligible


def write_csv(path, fieldnames, rows):
    """Write rows to CSV, creating the directory when needed."""
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as destination:
        writer = csv.DictWriter(
            destination,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(rows)


def build_annotation_row(
    item_id,
    pair,
    argument,
):
    """Create a blinded row for human annotation."""
    return {
        "item_id": item_id,
        "view_title": pair["view_title"],
        "view_text": pair["view_text"],
        "argument_text": argument["text"],
        **{label: "" for label in LABEL_FIELDS},
        PRIMARY_CHALLENGE_FIELD: "",
        "confidence": "",
        "notes": "",
    }


def build_outcome_row(
    item_id,
    pair_code,
    pair,
    argument,
):
    """Create the private outcome record for an item."""
    return {
        "item_id": item_id,
        "pair_code": pair_code,
        "outcome": argument["outcome"],
        "similarity": pair["similarity"],
        "path_length": argument["path_length"],
        "root_received_delta": argument["root_received_delta"],
        "submission_id": pair["submission_id"],
        "comment_id": argument["comment_id"],
    }


def main():
    randomizer = random.Random(RANDOM_SEED)
    eligible = load_eligible_pairs()

    if len(eligible) < SAMPLE_SIZE:
        raise ValueError(
            f"Requested {SAMPLE_SIZE} pairs, but only {len(eligible)} are eligible."
        )

    selected = randomizer.sample(
        eligible,
        SAMPLE_SIZE,
    )
    selected.sort(key=lambda pair: pair["source_number"])

    annotation_rows = []
    outcome_rows = []

    for pair in selected:
        pair_code = stable_identifier(
            "PAIR",
            pair["submission_id"],
        )

        arguments = list(pair["arguments"])
        randomizer.shuffle(arguments)

        for argument in arguments:
            item_id = stable_identifier(
                "TM",
                pair["submission_id"],
                argument["comment_id"],
            )

            annotation_rows.append(
                build_annotation_row(
                    item_id,
                    pair,
                    argument,
                )
            )
            outcome_rows.append(
                build_outcome_row(
                    item_id,
                    pair_code,
                    pair,
                    argument,
                )
            )

    randomizer.shuffle(annotation_rows)

    annotation_item_ids = [row["item_id"] for row in annotation_rows]
    outcome_item_ids = [row["item_id"] for row in outcome_rows]

    if len(set(annotation_item_ids)) != len(annotation_item_ids):
        raise ValueError("Stable annotation item-ID collision detected.")

    if set(annotation_item_ids) != set(outcome_item_ids):
        raise ValueError("Annotation and outcome identifiers do not match.")

    annotation_fields = (
        "item_id",
        "view_title",
        "view_text",
        "argument_text",
        *LABEL_FIELDS,
        PRIMARY_CHALLENGE_FIELD,
        "confidence",
        "notes",
    )

    outcome_fields = (
        "item_id",
        "pair_code",
        "outcome",
        "similarity",
        "path_length",
        "root_received_delta",
        "submission_id",
        "comment_id",
    )

    write_csv(
        ANNOTATION_PATH,
        annotation_fields,
        annotation_rows,
    )
    write_csv(
        OUTCOME_PATH,
        outcome_fields,
        outcome_rows,
    )

    print(f"Eligible matched pairs: {len(eligible):,}")
    print(f"Sampled pairs: {SAMPLE_SIZE:,}")
    print(f"Annotation items: {len(annotation_rows):,}")
    print(f"Wrote blinded sample: {ANNOTATION_PATH}")
    print(f"Wrote private outcome key: {OUTCOME_PATH}")


if __name__ == "__main__":
    main()
