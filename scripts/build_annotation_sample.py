import bz2
import csv
import json
import random
from pathlib import Path

RAW_PATH = Path("data/raw/webis-cmv-20-pairs.jsonl.bz2")
ANNOTATION_PATH = Path("data/processed/annotation_sample.csv")
OUTCOME_PATH = Path("data/processed/outcome_key.csv")

SAMPLE_SIZE = 100
RANDOM_SEED = 20260906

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

def clean_text(value):
    return " ".join((value or "").split())


def is_usable(value):
    text = clean_text(value)
    return bool(text) and text.lower() not in {"[deleted]", "[removed]"}


def load_eligible_pairs():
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

            if not all(
                is_usable(text)
                for text in (
                    title,
                    view_text,
                    successful_text,
                    unsuccessful_text,
                )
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
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    randomizer = random.Random(RANDOM_SEED)
    eligible = load_eligible_pairs()

    if len(eligible) < SAMPLE_SIZE:
        raise ValueError(
            f"Requested {SAMPLE_SIZE} pairs, but only "
            f"{len(eligible)} are eligible."
        )

    selected = randomizer.sample(eligible, SAMPLE_SIZE)
    selected.sort(key=lambda pair: pair["source_number"])

    annotation_rows = []
    outcome_rows = []

    for pair_number, pair in enumerate(selected, start=1):
        pair_code = f"P{pair_number:03d}"
        arguments = list(pair["arguments"])
        randomizer.shuffle(arguments)

        for argument_number, argument in enumerate(arguments, start=1):
            item_id = f"TM{pair_number:03d}-{argument_number}"

            annotation_row = {
                "item_id": item_id,
                "view_title": pair["view_title"],
                "view_text": pair["view_text"],
                "argument_text": argument["text"],
                **{label: "" for label in LABEL_FIELDS},
                "confidence": "",
                "notes": "",
            }
            annotation_rows.append(annotation_row)

            outcome_rows.append(
                {
                    "item_id": item_id,
                    "pair_code": pair_code,
                    "outcome": argument["outcome"],
                    "similarity": pair["similarity"],
                    "path_length": argument["path_length"],
                    "root_received_delta": argument[
                        "root_received_delta"
                    ],
                    "submission_id": pair["submission_id"],
                    "comment_id": argument["comment_id"],
                }
            )

    randomizer.shuffle(annotation_rows)

    annotation_fields = (
        "item_id",
        "view_title",
        "view_text",
        "argument_text",
        *LABEL_FIELDS,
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

    write_csv(ANNOTATION_PATH, annotation_fields, annotation_rows)
    write_csv(OUTCOME_PATH, outcome_fields, outcome_rows)

    print(f"Eligible matched pairs: {len(eligible):,}")
    print(f"Sampled pairs: {SAMPLE_SIZE:,}")
    print(f"Annotation items: {len(annotation_rows):,}")
    print(f"Wrote blinded sample: {ANNOTATION_PATH}")
    print(f"Wrote private outcome key: {OUTCOME_PATH}")


if __name__ == "__main__":
    main()