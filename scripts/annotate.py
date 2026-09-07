import argparse
import csv
import textwrap
from pathlib import Path

from validate_annotations import (
    ANNOTATION_PATH,
    EXPECTED_COLUMNS,
    LABEL_FIELDS,
    VALID_CONFIDENCE_VALUES,
    build_report,
    load_annotations,
)

LABEL_DESCRIPTIONS = {
    "definition_challenge": "definition or category",
    "evidence_scope_challenge": "evidence quality or scope",
    "causal_reframe": "cause or alternative explanation",
    "practical_consequence": "feasibility or consequences",
    "normative_premise_challenge": "values or moral premise",
    "inference_challenge": "logic or inference",
    "other_challenge": "another substantive challenge",
    "no_substantive_challenge": "no substantive challenge",
}

CONFIDENCE_SHORTCUTS = {
    "h": "high",
    "m": "medium",
    "l": "low",
}


def annotation_is_complete(row):
    labels_complete = all(
        (row.get(label) or "").strip() in {"0", "1"} for label in LABEL_FIELDS
    )
    confidence = (row.get("confidence") or "").strip().lower()
    primary = (row.get("primary_challenge") or "").strip()

    return (
        labels_complete
        and confidence in VALID_CONFIDENCE_VALUES
        and primary in LABEL_FIELDS
        and (row.get(primary) or "").strip() == "1"
    )


def parse_selection(value):
    tokens = [token.strip() for token in value.split(",") if token.strip()]

    if not tokens:
        raise ValueError("Select at least one label.")

    selections = []
    for token in tokens:
        if not token.isdigit():
            raise ValueError("Use label numbers separated by commas.")

        index = int(token) - 1
        if not 0 <= index < len(LABEL_FIELDS):
            raise ValueError(f"Label number {token} is out of range.")

        label = LABEL_FIELDS[index]
        if label not in selections:
            selections.append(label)

    if "no_substantive_challenge" in selections and len(selections) > 1:
        raise ValueError("No substantive challenge must be selected alone.")

    return tuple(selections)


def parse_primary_selection(value, selected_labels):
    token = value.strip()

    if not token.isdigit():
        raise ValueError("Use one label number.")

    index = int(token) - 1
    if not 0 <= index < len(LABEL_FIELDS):
        raise ValueError(f"Label number {token} is out of range.")

    primary = LABEL_FIELDS[index]

    if primary not in selected_labels:
        raise ValueError("The primary challenge must be one of the selected labels.")

    return primary


def normalize_confidence(value):
    normalized = value.strip().lower()
    normalized = CONFIDENCE_SHORTCUTS.get(normalized, normalized)

    if normalized not in VALID_CONFIDENCE_VALUES:
        raise ValueError("Confidence must be high, medium, or low.")

    return normalized


def apply_annotation(
    row,
    selected_labels,
    primary_challenge,
    confidence,
    notes,
):
    selected = set(selected_labels)
    unknown = selected.difference(LABEL_FIELDS)

    if unknown:
        raise ValueError(f"Unknown labels: {sorted(unknown)}")
    if not selected:
        raise ValueError("Select at least one label.")
    if "no_substantive_challenge" in selected and len(selected) > 1:
        raise ValueError("No substantive challenge must be selected alone.")
    if primary_challenge not in selected:
        raise ValueError("Primary challenge must be one of the selected labels.")

    confidence = normalize_confidence(confidence)
    notes = notes.strip()

    if "other_challenge" in selected and not notes:
        raise ValueError("Other challenge requires a note.")
    if confidence == "low" and not notes:
        raise ValueError("Low confidence requires a note.")

    annotated = row.copy()

    for label in LABEL_FIELDS:
        annotated[label] = "1" if label in selected else "0"

    annotated["primary_challenge"] = primary_challenge
    annotated["confidence"] = confidence
    annotated["notes"] = notes
    return annotated


def save_annotations(path, fieldnames, rows):
    temporary_path = path.with_suffix(f"{path.suffix}.tmp")

    with temporary_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    temporary_path.replace(path)


def display_item(row, position, total):
    print("\n" + "=" * 78)
    print(f"Item {position} of {total} | {row['item_id']}")
    print("=" * 78)
    print("\nVIEW TITLE")
    print(textwrap.fill(row["view_title"], width=88))
    print("\nVIEW")
    print(textwrap.fill(row["view_text"], width=88))
    print("\nCOUNTERARGUMENT")
    print(textwrap.fill(row["argument_text"], width=88))
    print("\nLABELS")

    for number, label in enumerate(LABEL_FIELDS, start=1):
        print(f"  {number}. {label}: {LABEL_DESCRIPTIONS[label]}")


def collect_annotation():
    while True:
        raw_selection = input(
            "\nLabels (comma-separated numbers; s=skip, q=quit): "
        ).strip()

        if raw_selection.lower() in {"q", "s"}:
            return raw_selection.lower()

        try:
            selected_labels = parse_selection(raw_selection)
            break
        except ValueError as error:
            print(f"Invalid selection: {error}")

    if len(selected_labels) == 1:
        primary_challenge = selected_labels[0]
        print(f"Primary challenge: {primary_challenge}")
    else:
        while True:
            raw_primary = input("Primary challenge (one selected label number): ")
            try:
                primary_challenge = parse_primary_selection(
                    raw_primary,
                    selected_labels,
                )
                break
            except ValueError as error:
                print(f"Invalid primary challenge: {error}")

    while True:
        raw_confidence = input("Confidence (h/m/l): ")
        try:
            confidence = normalize_confidence(raw_confidence)
            break
        except ValueError as error:
            print(f"Invalid confidence: {error}")

    while True:
        notes = input("Notes (required for other or low confidence): ").strip()

        if "other_challenge" in selected_labels and not notes:
            print("Other challenge requires a note.")
            continue
        if confidence == "low" and not notes:
            print("Low confidence requires a note.")
            continue
        break

    return (
        selected_labels,
        primary_challenge,
        confidence,
        notes,
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Annotate the blinded TakeMeter pilot sample."
    )
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=ANNOTATION_PATH,
    )
    return parser.parse_args()


def main():
    args = parse_args()
    fieldnames, rows = load_annotations(args.path)

    if fieldnames != EXPECTED_COLUMNS:
        raise ValueError(f"Expected columns {EXPECTED_COLUMNS}, found {fieldnames}.")

    incomplete_indices = [
        index for index, row in enumerate(rows) if not annotation_is_complete(row)
    ]
    completed = len(rows) - len(incomplete_indices)

    print(f"Completed: {completed}/{len(rows)}")
    print("Read docs/annotation-guide.md before beginning.")

    for queue_position, row_index in enumerate(incomplete_indices, start=1):
        display_item(rows[row_index], completed + queue_position, len(rows))
        result = collect_annotation()

        if result == "q":
            print("Progress already saved.")
            return 0
        if result == "s":
            continue

        (
            selected_labels,
            primary_challenge,
            confidence,
            notes,
        ) = result

        try:
            rows[row_index] = apply_annotation(
                rows[row_index],
                selected_labels,
                primary_challenge,
                confidence,
                notes,
            )
        except ValueError as error:
            print(f"Invalid annotation: {error}")
            continue

        save_annotations(args.path, fieldnames, rows)
        print("Saved.")

    report = build_report(fieldnames, rows, require_complete=True)
    remaining = len(rows) - report["completed_rows"]

    if remaining:
        print(f"\nSession finished with {remaining} incomplete items.")
        print("Run the command again to resume.")
        return 0

    if report["errors"]:
        print("\nAnnotation errors remain:")
        for error in report["errors"][:20]:
            print(f"- {error}")
        return 1

    print("\nAll annotations are complete and valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
