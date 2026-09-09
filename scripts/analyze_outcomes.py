import argparse
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_ANNOTATIONS = PROJECT_ROOT / "data" / "frozen" / "annotator_a.csv"
DEFAULT_OUTCOMES = PROJECT_ROOT / "data" / "frozen" / "outcome_key.csv"
DEFAULT_REPORT = PROJECT_ROOT / "docs" / "pilot.md"
DEFAULT_JSON = PROJECT_ROOT / "results" / "pilot-analysis.json"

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

EXPECTED_OUTCOMES = {"successful", "unsuccessful"}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def index_unique(rows, key):
    indexed = {}

    for row_number, row in enumerate(rows, start=2):
        value = (row.get(key) or "").strip()

        if not value:
            raise ValueError(f"Row {row_number}: missing {key}.")

        if value in indexed:
            raise ValueError(f"Duplicate {key}: {value}.")

        indexed[value] = row

    return indexed


def validate_annotation(row, item_id):
    selected = []

    for label in LABEL_FIELDS:
        value = (row.get(label) or "").strip()

        if value not in {"0", "1"}:
            raise ValueError(f"{item_id}: {label} must contain 0 or 1.")

        if value == "1":
            selected.append(label)

    primary = (row.get("primary_challenge") or "").strip()

    if primary not in LABEL_FIELDS:
        raise ValueError(f"{item_id}: invalid primary challenge.")

    if primary not in selected:
        raise ValueError(f"{item_id}: primary challenge is not selected.")

    if "no_substantive_challenge" in selected and len(selected) != 1:
        raise ValueError(
            f"{item_id}: no_substantive_challenge conflicts with another label."
        )


def load_pairs(annotation_path, outcome_path):
    annotations = index_unique(read_csv(annotation_path), "item_id")
    outcomes = index_unique(read_csv(outcome_path), "item_id")

    annotation_ids = set(annotations)
    outcome_ids = set(outcomes)

    if annotation_ids != outcome_ids:
        missing_annotations = sorted(outcome_ids - annotation_ids)
        missing_outcomes = sorted(annotation_ids - outcome_ids)

        raise ValueError(
            "Annotation/outcome ID mismatch. "
            f"Missing annotations: {missing_annotations}. "
            f"Missing outcomes: {missing_outcomes}."
        )

    grouped = defaultdict(dict)

    for item_id, annotation in annotations.items():
        validate_annotation(annotation, item_id)

        outcome_row = outcomes[item_id]
        outcome = (outcome_row.get("outcome") or "").strip()
        pair_code = (outcome_row.get("pair_code") or "").strip()

        if outcome not in EXPECTED_OUTCOMES:
            raise ValueError(f"{item_id}: invalid outcome {outcome!r}.")

        if not pair_code:
            raise ValueError(f"{item_id}: missing pair_code.")

        if outcome in grouped[pair_code]:
            raise ValueError(f"{pair_code}: duplicate {outcome} argument.")

        grouped[pair_code][outcome] = annotation

    pairs = []

    for pair_code, arguments in sorted(grouped.items()):
        if set(arguments) != EXPECTED_OUTCOMES:
            raise ValueError(
                f"{pair_code}: expected one successful and one unsuccessful argument."
            )

        pairs.append(
            {
                "pair_code": pair_code,
                "successful": arguments["successful"],
                "unsuccessful": arguments["unsuccessful"],
            }
        )

    return pairs


def exact_mcnemar_p(success_only, unsuccessful_only):
    discordant = success_only + unsuccessful_only

    if discordant == 0:
        return 1.0

    smaller = min(success_only, unsuccessful_only)
    probability = sum(math.comb(discordant, count) for count in range(smaller + 1)) / (
        2**discordant
    )

    return min(1.0, 2 * probability)


def holm_adjust(p_values):
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    adjusted = {}
    previous = 0.0
    comparison_count = len(ordered)

    for rank, (label, p_value) in enumerate(ordered):
        candidate = min(1.0, (comparison_count - rank) * p_value)
        candidate = max(previous, candidate)
        adjusted[label] = candidate
        previous = candidate

    return adjusted


def percentile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return ordered[lower]

    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def bootstrap_difference(differences, sample_count, seed):
    randomizer = random.Random(seed)
    item_count = len(differences)
    estimates = []

    for _ in range(sample_count):
        estimate = (
            sum(
                differences[randomizer.randrange(item_count)] for _ in range(item_count)
            )
            / item_count
        )
        estimates.append(estimate)

    return (
        percentile(estimates, 0.025),
        percentile(estimates, 0.975),
    )


def analyze_binary_family(pairs, value_for, bootstrap_samples, seed):
    results = []

    for label_number, label in enumerate(LABEL_FIELDS):
        successful_count = 0
        unsuccessful_count = 0
        success_only = 0
        unsuccessful_only = 0
        differences = []

        for pair in pairs:
            successful = int(value_for(pair["successful"], label))
            unsuccessful = int(value_for(pair["unsuccessful"], label))

            successful_count += successful
            unsuccessful_count += unsuccessful
            differences.append(successful - unsuccessful)

            if successful == 1 and unsuccessful == 0:
                success_only += 1
            elif successful == 0 and unsuccessful == 1:
                unsuccessful_only += 1

        difference = sum(differences) / len(pairs)
        confidence_interval = bootstrap_difference(
            differences,
            bootstrap_samples,
            seed + (label_number * 1009),
        )

        results.append(
            {
                "label": label,
                "successful_count": successful_count,
                "unsuccessful_count": unsuccessful_count,
                "paired_difference": difference,
                "ci_low": confidence_interval[0],
                "ci_high": confidence_interval[1],
                "success_only": success_only,
                "unsuccessful_only": unsuccessful_only,
                "corrected_odds_ratio": (success_only + 0.5)
                / (unsuccessful_only + 0.5),
                "raw_p_value": exact_mcnemar_p(
                    success_only,
                    unsuccessful_only,
                ),
            }
        )

    adjusted = holm_adjust(
        {result["label"]: result["raw_p_value"] for result in results}
    )

    for result in results:
        result["holm_p_value"] = adjusted[result["label"]]

    return results


def analyze_labels(pairs, bootstrap_samples, seed):
    return analyze_binary_family(
        pairs,
        lambda row, label: row[label] == "1",
        bootstrap_samples,
        seed,
    )


def analyze_primary_labels(pairs, bootstrap_samples, seed):
    return analyze_binary_family(
        pairs,
        lambda row, label: row["primary_challenge"] == label,
        bootstrap_samples,
        seed,
    )


def format_p_value(value):
    if value < 0.0001:
        return "<0.0001"

    return f"{value:.4f}"


def format_percent(value):
    return f"{value * 100:.1f}"


def comparison_table(results, pair_count):
    lines = [
        (
            "| Challenge label | Successful | Unsuccessful | "
            "Difference (pp) | 95% CI | S-only / U-only | "
            "Matched OR | Exact p | Holm p |"
        ),
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for result in results:
        successful_rate = result["successful_count"] / pair_count
        unsuccessful_rate = result["unsuccessful_count"] / pair_count

        lines.append(
            "| `{label}` | {successful} ({successful_rate}%) | "
            "{unsuccessful} ({unsuccessful_rate}%) | "
            "{difference} | [{ci_low}, {ci_high}] | "
            "{success_only} / {unsuccessful_only} | "
            "{odds_ratio:.2f} | {raw_p} | {holm_p} |".format(
                label=result["label"],
                successful=result["successful_count"],
                successful_rate=format_percent(successful_rate),
                unsuccessful=result["unsuccessful_count"],
                unsuccessful_rate=format_percent(unsuccessful_rate),
                difference=format_percent(result["paired_difference"]),
                ci_low=format_percent(result["ci_low"]),
                ci_high=format_percent(result["ci_high"]),
                success_only=result["success_only"],
                unsuccessful_only=result["unsuccessful_only"],
                odds_ratio=result["corrected_odds_ratio"],
                raw_p=format_p_value(result["raw_p_value"]),
                holm_p=format_p_value(result["holm_p_value"]),
            )
        )

    return lines


def describe_family(name, results):
    significant = [result for result in results if result["holm_p_value"] < 0.05]

    if significant:
        lines = []

        for result in significant:
            direction = "more" if result["paired_difference"] > 0 else "less"
            lines.append(
                f"- In the {name} analysis, `{result['label']}` appeared "
                f"{direction} often among successful arguments after Holm "
                f"correction (adjusted p = "
                f"{format_p_value(result['holm_p_value'])})."
            )

        return lines

    largest = max(results, key=lambda result: abs(result["paired_difference"]))
    direction = "higher" if largest["paired_difference"] > 0 else "lower"

    return [
        (
            f"- No {name} comparison remained statistically significant after "
            "Holm correction. The largest estimated difference was "
            f"`{largest['label']}` ({format_percent(abs(largest['paired_difference']))} "
            f"percentage points {direction} among successful arguments; "
            f"raw p = {format_p_value(largest['raw_p_value'])}, "
            f"adjusted p = {format_p_value(largest['holm_p_value'])})."
        )
    ]


def build_markdown(
    pair_count,
    primary_results,
    label_results,
    bootstrap_samples,
):
    lines = [
        "# TakeMeter Outcome Analysis",
        "",
        (
            f"This analysis compares {pair_count} successful arguments "
            f"with {pair_count} semantically matched unsuccessful arguments."
        ),
        "",
        "## Method",
        "",
        (
            "Each pair contains one argument associated with a delta and one "
            "without a delta. Labels were assigned before outcomes were joined "
            "to the annotation file."
        ),
        "",
        (
            "Primary labels represent the main argumentative mechanism. The "
            "multi-label analysis includes every challenge marked as present "
            "and is treated as a secondary analysis."
        ),
        "",
        (
            "Each binary comparison uses an exact McNemar test. Holm adjustment "
            "controls family-wise error separately within the primary-label and "
            "multi-label families."
        ),
        "",
        (
            f"Confidence intervals were estimated using {bootstrap_samples:,} "
            "paired bootstrap samples."
        ),
        "",
        "## Primary-label paired comparisons",
        "",
    ]

    lines.extend(comparison_table(primary_results, pair_count))
    lines.extend(
        [
            "",
            "## Secondary multi-label paired comparisons",
            "",
        ]
    )
    lines.extend(comparison_table(label_results, pair_count))
    lines.extend(["", "## Interpretation", ""])
    lines.extend(describe_family("primary-label", primary_results))
    lines.extend(describe_family("multi-label", label_results))
    lines.extend(
        [
            "",
            (
                "The estimates identify hypotheses for replication, not "
                "confirmed persuasive strategies."
            ),
            "",
            "## Limitations",
            "",
            (
                "- These are observational associations. They do not show that "
                "using a challenge type causes persuasion."
            ),
            ("- Reddit deltas are an imperfect proxy for genuine perspective change."),
            (
                "- The formal dataset currently has one human annotator, so "
                "inter-annotator reliability has not yet been measured."
            ),
            (
                "- The taxonomy and analysis were not preregistered, so all "
                "statistical results should be treated as exploratory."
            ),
            (
                "- Rare labels produce imprecise estimates even within the "
                "matched design."
            ),
            "",
        ]
    )

    return "\n".join(lines)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze TakeMeter matched argument outcomes."
    )
    parser.add_argument(
        "--annotations",
        type=Path,
        default=DEFAULT_ANNOTATIONS,
    )
    parser.add_argument(
        "--outcomes",
        type=Path,
        default=DEFAULT_OUTCOMES,
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT,
    )
    parser.add_argument(
        "--json-output",
        type=Path,
        default=DEFAULT_JSON,
    )
    parser.add_argument(
        "--bootstrap-samples",
        type=int,
        default=20_000,
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=20260909,
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.bootstrap_samples < 1:
        raise ValueError("bootstrap-samples must be positive.")

    pairs = load_pairs(args.annotations, args.outcomes)
    primary_results = analyze_primary_labels(
        pairs,
        args.bootstrap_samples,
        args.seed,
    )
    label_results = analyze_labels(
        pairs,
        args.bootstrap_samples,
        args.seed + 50_000,
    )

    analysis = {
        "pair_count": len(pairs),
        "argument_count": len(pairs) * 2,
        "bootstrap_samples": args.bootstrap_samples,
        "random_seed": args.seed,
        "primary_label_results": primary_results,
        "multi_label_results": label_results,
    }

    report = build_markdown(
        len(pairs),
        primary_results,
        label_results,
        args.bootstrap_samples,
    )

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.parent.mkdir(parents=True, exist_ok=True)

    args.report.write_text(report, encoding="utf-8")
    args.json_output.write_text(
        json.dumps(analysis, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Validated matched pairs: {len(pairs)}")
    print(f"Wrote report: {args.report}")
    print(f"Wrote machine-readable results: {args.json_output}")


if __name__ == "__main__":
    main()
