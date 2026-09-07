import bz2
import csv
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
    r"\bdelta(?:s)?\b|"
    r"\bchanged\s+my\s+view\b|"
    r"\b(?:my\s+)?view\s+(?:has\s+|had\s+|was\s+|is\s+)?"
    r"(?:been\s+)?changed\b|"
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


def contains_outcome_leakage(title, view_text):
    """Detect language that reveals whether the author's view changed."""
    combined = f"{title} {view_text}"
    return bool(OUTCOME_LEAK_PATTERN.search(combined))


def exceeds_length_limits(view_text, argument_texts):
    """Exclude extreme outliers that are impractical to annotate."""
    if len(view_text.split()) > MAX_VIEW_WORDS:
        return True

    return any(
        len(argument.split()) > MAX_ARGUMENT_WORDS for argument in argument_texts
    )


def load_eligible_pairs():
    """Load matched argument pairs that satisfy the sampling rules."""
    eligible = []

    with bz2.open(RAW_PATH, "rt", encoding="utf-8") as source:
        for source_number, line in enumerate(source, start=1):
            record = json.loads(line)

            submission = record["submission"]
            successful_path = record["delta_comment"]["comments"]
            unsuccessful_path = record["nodelta_comment"]["comments"]

            if not successful_path or not unsuccessful_path:
                continue

            title = clean_text(submission.get("title"))
            view_text = clean_text(submission.get("selftext"))
            successful_text = clean_text(successful_path[0].get("body"))
            unsuccessful_text = clean_text(unsuccessful_path[0].get("body"))

            required_texts = (
                title,
                view_text,
                successful_text,
                unsuccessful_text,
            )

            if not all(is_usable(text) for text in required_texts):
                continue

            if contains_outcome_leakage(title, view_text):
                continue

            if exceeds_length_limits(
                view_text,
                (successful_text, unsuccessful_text),
            ):
                continue

            eligible.append(
                {
                    "source_number": source_number,
                    "submission_id": record["submission_id"],
                    "similarity": record["comments_similarity"],
                    "view_title": title,
                    "view_text": view_text,
                    "arguments": [
                        {
                            "outcome": "successful",
                            "text": successful_text,
                            "comment_id": successful_path[0]["id"],
                            "path_length": len(successful_path),
                            "root_received_delta": bool(
                                successful_path[0].get("delta")
                            ),
                        },
                        {
                            "outcome": "unsuccessful",
                            "text": unsuccessful_text,
                            "comment_id": unsuccessful_path[0]["id"],
                            "path_length": len(unsuccessful_path),
                            "root_received_delta": bool(
                                unsuccessful_path[0].get("delta")
                            ),
                        },
                    ],
                }
            )

    return eligible


def write_csv(path, fieldnames, rows):
    """Write rows to a CSV file, creating its directory if necessary."""
    path.parent.mkdir(parents=True, exist_ok=True)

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


def build_annotation_row(item_id, pair, argument):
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


def build_outcome_row(item_id, pair_code, pair, argument):
    """Create the private outcome record corresponding to an item."""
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

    selected = randomizer.sample(eligible, SAMPLE_SIZE)
    selected.sort(key=lambda pair: pair["source_number"])

    annotation_rows = []
    outcome_rows = []

    for pair_number, pair in enumerate(selected, start=1):
        pair_code = f"P{pair_number:03d}"
        arguments = list(pair["arguments"])
        randomizer.shuffle(arguments)

        for argument_number, argument in enumerate(
            arguments,
            start=1,
        ):
            item_id = f"TM{pair_number:03d}-{argument_number}"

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

    # Prevent successful and unsuccessful arguments from appearing
    # in a predictable order during annotation.
    randomizer.shuffle(annotation_rows)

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
