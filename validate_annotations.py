import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ANNOTATION_PATH = Path("data/processed/annotation_sample.csv")

CORE_LABEL_FIELDS = (
    "definition_challenge",
    "evidence_scope_challenge",
    "causal_reframe",
    "practical_consequence",
    "normative_premise_challenge",
    "inference_challenge",
)

SPECIAL_LABEL_FIELDS = (
    "other_challenge",
    "no_substantive_challenge",
)

LABEL_FIELDS = CORE_LABEL_FIELDS + SPECIAL_LABEL_FIELDS

PRIMARY_CHALLENGE_FIELD = "primary_challenge"

EXPECTED_COLUMNS = (
    "item_id",
    "view_title",
    "view_text",
    "argument_text",
    *LABEL_FIELDS,
    PRIMARY_CHALLENGE_FIELD,
    "confidence",
    "notes",
)

TEXT_FIELDS = ("view_title", "view_text", "argument_text")
VALID_BINARY_VALUES = {"0", "1"}
VALID_CONFIDENCE_VALUES = {"high", "medium", "low"}


def load_annotations(path=ANNOTATION_PATH):
    with Path(path).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        fieldnames = tuple(reader.fieldnames or ())
        return fieldnames, list(reader)


def build_report(fieldnames, rows, require_complete=True):
    errors = []
    seen_item_ids = set()
    label_counts = Counter()
    primary_counts = Counter()
    confidence_counts = Counter()
    completed_rows = 0

    if tuple(fieldnames) != EXPECTED_COLUMNS:
        errors.append(
            f"Expected columns {EXPECTED_COLUMNS}, found {tuple(fieldnames)}."
        )

    for row_number, row in enumerate(rows, start=2):
        row_error_count = len(errors)
        item_id = (row.get("item_id") or "").strip()

        if not item_id:
            errors.append(f"Row {row_number}: missing item_id.")
        elif item_id in seen_item_ids:
            errors.append(f"Row {row_number}: duplicate item_id {item_id!r}.")
        else:
            seen_item_ids.add(item_id)

        for field in TEXT_FIELDS:
            if not (row.get(field) or "").strip():
                errors.append(f"Row {row_number}: missing {field}.")

        normalized_labels = {}
        labels_are_complete_and_valid = True

        for field in LABEL_FIELDS:
            value = (row.get(field) or "").strip()
            normalized_labels[field] = value

            if not value:
                labels_are_complete_and_valid = False
                if require_complete:
                    errors.append(f"Row {row_number}: missing {field}.")
            elif value not in VALID_BINARY_VALUES:
                labels_are_complete_and_valid = False
                errors.append(
                    f"Row {row_number}: {field} has invalid binary value {value!r}."
                )
            elif value == "1":
                label_counts[field] += 1

        selected_labels = [
            field for field in LABEL_FIELDS if normalized_labels[field] == "1"
        ]

        if require_complete and labels_are_complete_and_valid and not selected_labels:
            errors.append(f"Row {row_number}: no challenge label selected.")

        primary = (row.get(PRIMARY_CHALLENGE_FIELD) or "").strip()
        primary_is_valid = primary in LABEL_FIELDS
        primary_is_selected = primary_is_valid and normalized_labels.get(primary) == "1"

        if not primary:
            if require_complete:
                errors.append(f"Row {row_number}: missing primary_challenge.")
        elif not primary_is_valid:
            errors.append(f"Row {row_number}: invalid primary_challenge {primary!r}.")
        elif not primary_is_selected:
            errors.append(
                f"Row {row_number}: primary_challenge {primary!r} "
                "must also be marked 1."
            )
        else:
            primary_counts[primary] += 1

        confidence = (row.get("confidence") or "").strip().lower()
        notes = (row.get("notes") or "").strip()
        confidence_is_valid = confidence in VALID_CONFIDENCE_VALUES

        if not confidence:
            if require_complete:
                errors.append(f"Row {row_number}: missing confidence.")
        elif not confidence_is_valid:
            errors.append(f"Row {row_number}: invalid confidence {confidence!r}.")
        else:
            confidence_counts[confidence] += 1

        if normalized_labels["no_substantive_challenge"] == "1":
            conflicting = [
                field
                for field in (*CORE_LABEL_FIELDS, "other_challenge")
                if normalized_labels[field] == "1"
            ]
            if conflicting:
                errors.append(
                    f"Row {row_number}: no_substantive_challenge conflicts "
                    f"with {conflicting}."
                )

            if primary and primary != "no_substantive_challenge":
                errors.append(
                    f"Row {row_number}: no_substantive_challenge must "
                    "be the primary challenge when selected."
                )

        if normalized_labels["other_challenge"] == "1" and not notes:
            errors.append(f"Row {row_number}: other_challenge requires notes.")

        if confidence == "low" and not notes:
            errors.append(f"Row {row_number}: low confidence requires notes.")

        if (
            labels_are_complete_and_valid
            and selected_labels
            and primary_is_selected
            and confidence_is_valid
            and len(errors) == row_error_count
        ):
            completed_rows += 1

    return {
        "row_count": len(rows),
        "completed_rows": completed_rows,
        "label_counts": {field: label_counts[field] for field in LABEL_FIELDS},
        "primary_counts": {field: primary_counts[field] for field in LABEL_FIELDS},
        "confidence_counts": {
            value: confidence_counts[value] for value in ("high", "medium", "low")
        },
        "errors": errors,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Validate a TakeMeter annotation CSV.")
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=ANNOTATION_PATH,
    )
    parser.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Allow blank labels and confidence values during annotation.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    fieldnames, rows = load_annotations(args.path)
    report = build_report(
        fieldnames,
        rows,
        require_complete=not args.allow_incomplete,
    )
    print(json.dumps(report, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
