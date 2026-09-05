import csv
import json
from collections import Counter
from pathlib import Path

DATASET_PATH = Path(__file__).parent / "data" / "takemeter_data.csv"

EXPECTED_COLUMNS = (
    "text",
    "label",
    "notes",
    "cmv_title",
    "source_url",
)

VALID_LABELS = {
    "definition_challenge",
    "evidence_scope_challenge",
    "causal_reframe",
    "practical_consequence",
}


def load_dataset(path=DATASET_PATH):
    with Path(path).open(encoding="utf-8", newline="") as dataset:
        reader = csv.DictReader(dataset)

        if tuple(reader.fieldnames or ()) != EXPECTED_COLUMNS:
            raise ValueError(
                f"Expected columns {EXPECTED_COLUMNS}, found {reader.fieldnames}."
            )

        return list(reader)


def build_report(rows):
    errors = []
    label_counts = Counter()
    seen_text = set()
    duplicate_text_count = 0

    for row_number, row in enumerate(rows, start=2):
        for column in EXPECTED_COLUMNS:
            if not (row.get(column) or "").strip():
                errors.append(f"Row {row_number}: missing {column}.")

        label = (row.get("label") or "").strip()
        if label not in VALID_LABELS:
            errors.append(f"Row {row_number}: invalid label {label!r}.")
        else:
            label_counts[label] += 1

        text = (row.get("text") or "").strip()
        if text in seen_text:
            duplicate_text_count += 1
        elif text:
            seen_text.add(text)

    return {
        "row_count": len(rows),
        "label_counts": {
            label: label_counts[label] for label in sorted(VALID_LABELS)
        },
        "duplicate_text_count": duplicate_text_count,
        "errors": errors,
    }


def main():
    report = build_report(load_dataset())
    print(json.dumps(report, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())