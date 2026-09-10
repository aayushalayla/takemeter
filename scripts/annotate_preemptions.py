import argparse
import csv
import hashlib
import textwrap
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "study2"
CANDIDATE_PATH = DATA_DIR / "op_candidates.csv"
SCREEN_PATH = DATA_DIR / "op_screen_annotations.csv"
PREEMPTION_PATH = DATA_DIR / "preemptions.csv"

SCREEN_FIELDS = (
    "submission_id",
    "screening_status",
    "preemption_count",
    "exclusion_reason",
    "confidence",
    "notes",
)

PREEMPTION_FIELDS = (
    "submission_id",
    "preemption_id",
    "preemption_order",
    "objection_text",
    "dismissal_reason_text",
    "preemption_conceded",
    "temporal_status",
    "confidence",
    "notes",
)

NO_PREEMPTION_REASONS = (
    "no_specific_objection",
    "no_dismissal_reason",
)

EXCLUSION_REASONS = (
    "temporal_unknown",
    "post_reply_edit",
    "discussion_dependent_edit",
    "outcome_leakage",
    "unusable_text",
    "other",
)

CONFIDENCE_VALUES = {
    "h": "high",
    "high": "high",
    "m": "medium",
    "medium": "medium",
    "l": "low",
    "low": "low",
}


class QuitWithoutSaving(Exception):
    """Signal that the current item should not be saved."""


def parse_args():
    parser = argparse.ArgumentParser(
        description=("Annotate explicit preemptive defenses in CMV posts.")
    )
    parser.add_argument(
        "--limit",
        type=int,
        help=("Stop after saving this many new or revised posts."),
    )
    parser.add_argument(
        "--revise",
        metavar="SUBMISSION_ID",
        help="Revise one previously annotated submission.",
    )

    args = parser.parse_args()

    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1.")

    return args


def load_csv(path, required_fields=None):
    """Load a CSV and optionally validate its columns."""
    if not path.exists():
        return [], ()

    with path.open(
        encoding="utf-8",
        newline="",
    ) as source:
        reader = csv.DictReader(source)
        fieldnames = tuple(reader.fieldnames or ())

        if required_fields is not None and fieldnames != tuple(required_fields):
            raise ValueError(
                f"Expected columns {tuple(required_fields)}, found {fieldnames}."
            )

        return list(reader), fieldnames


def write_csv_atomic(path, fieldnames, rows):
    """Replace a CSV only after fully writing it."""
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    temporary_path = path.with_suffix(f"{path.suffix}.tmp")

    with temporary_path.open(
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

    temporary_path.replace(path)


def stable_identifier(prefix, *source_ids):
    """Create an ID independent of sample order."""
    material = "\x1f".join(str(value) for value in source_ids)
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"


def prompt(text):
    """Read input while allowing a safe quit."""
    value = input(text).strip()

    if value.lower() == "q":
        raise QuitWithoutSaving

    return value


def prompt_required(text):
    while True:
        value = prompt(text)

        if value:
            return value

        print("A value is required.")


def prompt_confidence(label="Confidence"):
    while True:
        value = prompt(f"{label} (h/m/l): ").lower()

        if value in CONFIDENCE_VALUES:
            return CONFIDENCE_VALUES[value]

        print("Enter h, m, or l.")


def prompt_yes_no(label):
    while True:
        value = prompt(f"{label} (y/n): ").lower()

        if value in {"y", "yes"}:
            return "1"

        if value in {"n", "no"}:
            return "0"

        print("Enter y or n.")


def prompt_positive_integer(label):
    while True:
        value = prompt(f"{label}: ")

        try:
            parsed = int(value)
        except ValueError:
            parsed = 0

        if parsed > 0:
            return parsed

        print("Enter a positive integer.")


def prompt_reason(reasons, heading):
    print(f"\n{heading}")

    for number, reason in enumerate(
        reasons,
        start=1,
    ):
        print(f"  {number}. {reason}")

    while True:
        value = prompt("Reason number: ")

        try:
            index = int(value) - 1
        except ValueError:
            index = -1

        if 0 <= index < len(reasons):
            return reasons[index]

        print("Choose one of the listed numbers.")


def display_candidate(
    candidate,
    position,
    total,
    completed_count,
):
    width = 88

    print("\n" + "=" * width)
    print(
        f"Candidate {position} of {total} | "
        f"completed: {completed_count} | "
        f"{candidate['submission_id']}"
    )
    print("=" * width)

    print("\nVIEW TITLE")
    print(
        textwrap.fill(
            candidate["view_title"],
            width=width,
        )
    )

    print("\nVIEW")
    print(
        textwrap.fill(
            candidate["view_text"],
            width=width,
        )
    )

    print("\nTEMPORAL STATUS")
    print(candidate["temporal_status"])

    print("\nDecision: e=eligible, n=no preemption, x=exclude, s=skip, q=quit")


def collect_preemption(
    submission_id,
    order,
    temporal_status,
):
    print(f"\nPREEMPTION {order}")

    objection_text = prompt_required("Objection text: ")
    dismissal_reason_text = prompt_required("Dismissal reason text: ")
    conceded = prompt_yes_no("Does the OP partially concede the objection?")
    confidence = prompt_confidence("Preemption confidence")
    notes = prompt("Preemption notes (optional): ")

    if confidence == "low" and not notes:
        print("Low confidence requires notes.")
        notes = prompt_required("Preemption notes: ")

    return {
        "submission_id": submission_id,
        "preemption_id": stable_identifier(
            "PRE",
            submission_id,
            order,
        ),
        "preemption_order": str(order),
        "objection_text": objection_text,
        "dismissal_reason_text": (dismissal_reason_text),
        "preemption_conceded": conceded,
        "temporal_status": temporal_status,
        "confidence": confidence,
        "notes": notes,
    }


def collect_annotation(candidate):
    """Collect one complete screening decision."""
    while True:
        decision = prompt("Screening decision: ").lower()

        if decision == "s":
            return "skip"

        if decision == "e":
            count = prompt_positive_integer("Number of eligible preemptions")

            preemptions = [
                collect_preemption(
                    candidate["submission_id"],
                    order,
                    candidate["temporal_status"],
                )
                for order in range(
                    1,
                    count + 1,
                )
            ]

            confidence = prompt_confidence("Overall screening confidence")
            notes = prompt("Screening notes (optional): ")

            if confidence == "low" and not notes:
                print("Low confidence requires notes.")
                notes = prompt_required("Screening notes: ")

            screen_row = {
                "submission_id": (candidate["submission_id"]),
                "screening_status": "eligible",
                "preemption_count": str(count),
                "exclusion_reason": "",
                "confidence": confidence,
                "notes": notes,
            }

            return screen_row, preemptions

        if decision == "n":
            reason = prompt_reason(
                NO_PREEMPTION_REASONS,
                ("Why does this post lack an eligible preemption?"),
            )
            confidence = prompt_confidence("Screening confidence")
            notes = prompt("Screening notes (optional): ")

            if confidence == "low" and not notes:
                print("Low confidence requires notes.")
                notes = prompt_required("Screening notes: ")

            screen_row = {
                "submission_id": (candidate["submission_id"]),
                "screening_status": ("no_preemption"),
                "preemption_count": "0",
                "exclusion_reason": reason,
                "confidence": confidence,
                "notes": notes,
            }

            return screen_row, []

        if decision == "x":
            reason = prompt_reason(
                EXCLUSION_REASONS,
                ("Why must this candidate be excluded?"),
            )
            confidence = prompt_confidence("Screening confidence")
            notes = prompt("Screening notes (optional): ")

            if reason == "other" and not notes:
                print("The 'other' reason requires notes.")
                notes = prompt_required("Screening notes: ")

            if confidence == "low" and not notes:
                print("Low confidence requires notes.")
                notes = prompt_required("Screening notes: ")

            screen_row = {
                "submission_id": (candidate["submission_id"]),
                "screening_status": "exclude",
                "preemption_count": "0",
                "exclusion_reason": reason,
                "confidence": confidence,
                "notes": notes,
            }

            return screen_row, []

        print("Enter e, n, x, s, or q.")


def save_state(
    candidates,
    screen_by_id,
    preemptions,
):
    """Save annotations in candidate order."""
    order_by_id = {
        candidate["submission_id"]: int(candidate["screen_order"])
        for candidate in candidates
    }

    screen_rows = sorted(
        screen_by_id.values(),
        key=lambda row: order_by_id[row["submission_id"]],
    )
    preemption_rows = sorted(
        preemptions,
        key=lambda row: (
            order_by_id[row["submission_id"]],
            int(row["preemption_order"]),
        ),
    )

    write_csv_atomic(
        SCREEN_PATH,
        SCREEN_FIELDS,
        screen_rows,
    )
    write_csv_atomic(
        PREEMPTION_PATH,
        PREEMPTION_FIELDS,
        preemption_rows,
    )


def replace_annotation(
    screen_by_id,
    preemptions,
    screen_row,
    new_preemptions,
):
    """Replace one submission's saved annotation."""
    submission_id = screen_row["submission_id"]
    screen_by_id[submission_id] = screen_row

    retained = [row for row in preemptions if row["submission_id"] != submission_id]
    retained.extend(new_preemptions)

    return retained


def print_summary(screen_by_id):
    counts = Counter(row["screening_status"] for row in screen_by_id.values())
    eligible_preemptions = sum(
        int(row["preemption_count"])
        for row in screen_by_id.values()
        if row["screening_status"] == "eligible"
    )

    print("\nSaved screening summary")
    print(f"  completed posts: {len(screen_by_id)}")
    print(f"  eligible posts: {counts['eligible']}")
    print(f"  no preemption: {counts['no_preemption']}")
    print(f"  excluded: {counts['exclude']}")
    print(f"  eligible preemptions: {eligible_preemptions}")


def main():
    args = parse_args()

    candidates, candidate_fields = load_csv(CANDIDATE_PATH)

    required_candidate_fields = {
        "screen_order",
        "submission_id",
        "view_title",
        "view_text",
        "temporal_status",
    }

    if not candidates or not required_candidate_fields.issubset(candidate_fields):
        raise ValueError("The candidate file is missing or has incompatible columns.")

    screen_rows, _ = load_csv(
        SCREEN_PATH,
        SCREEN_FIELDS,
    )
    preemptions, _ = load_csv(
        PREEMPTION_PATH,
        PREEMPTION_FIELDS,
    )

    screen_by_id = {row["submission_id"]: row for row in screen_rows}
    candidate_by_id = {row["submission_id"]: row for row in candidates}

    unknown_ids = set(screen_by_id) - set(candidate_by_id)

    if unknown_ids:
        raise ValueError(
            "Saved annotations contain submissions "
            "absent from the candidate file: "
            f"{sorted(unknown_ids)}"
        )

    if args.revise:
        if args.revise not in candidate_by_id:
            raise SystemExit(f"Unknown submission_id: {args.revise}")

        worklist = [candidate_by_id[args.revise]]
    else:
        worklist = [
            candidate
            for candidate in candidates
            if candidate["submission_id"] not in screen_by_id
        ]

    saved_this_session = 0
    total = len(candidates)

    for candidate in worklist:
        position = int(candidate["screen_order"])

        display_candidate(
            candidate,
            position,
            total,
            len(screen_by_id),
        )

        try:
            result = collect_annotation(candidate)
        except (
            EOFError,
            KeyboardInterrupt,
            QuitWithoutSaving,
        ):
            print("\nCurrent item was not saved.")
            break

        if result == "skip":
            continue

        screen_row, new_preemptions = result

        preemptions = replace_annotation(
            screen_by_id,
            preemptions,
            screen_row,
            new_preemptions,
        )

        save_state(
            candidates,
            screen_by_id,
            preemptions,
        )

        saved_this_session += 1
        print(f"Saved {candidate['submission_id']}.")

        if args.limit is not None and saved_this_session >= args.limit:
            print(f"Reached session limit of {args.limit}.")
            break

    print_summary(screen_by_id)


if __name__ == "__main__":
    main()
