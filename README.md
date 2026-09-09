# TakeMeter

TakeMeter studies the argumentative moves people use when challenging a viewpoint on r/ChangeMyView. The project began as a small text classifier, failed in an informative way, and developed into a blinded annotation and matched-pair research pipeline.

The current pilot asks whether different challenge types distinguish arguments that received a delta from semantically similar arguments that did not.

## Project arc

### 1. Classification prototype

The original version used 100 manually labeled comments and four argument categories.

A zero-shot LLM baseline reached 53.3% accuracy. A fine-tuned DistilBERT model reached 26.7% and predicted one category for 13 of 15 test examples.

The experiment exposed two problems:

- Seventy training examples were insufficient for stable fine-tuning.
- The four-category taxonomy compressed several distinct argumentative moves.

The original evaluation remains available in [the classifier results](docs/results.md). It is retained as project history rather than presented as a successful model.

### 2. Matched-pair pilot

The redesigned pilot uses the Webis-CMV-20 matched-pair corpus. From 10,303 available pairs, TakeMeter sampled 100 discussions containing:

- one argument associated with a delta;
- one semantically matched argument without a delta;
- the shared viewpoint being challenged.

This produced 200 blinded annotation items. Each argument received every applicable challenge label and one required `primary_challenge`.

Annotation outcomes were stored separately and joined only after all items were complete.

### 3. Responsiveness-study redesign

The pilot did not identify a statistically reliable type-level association after correcting for multiple comparisons. Rather than searching the same taxonomy for a more flattering result, the next study changes the question.

The planned study asks:

> Among matched counterarguments with access to the same explicitly pre-empted objections, are replies that substantively engage those objections more likely to receive a delta than replies that ignore or merely acknowledge them?

This redesign treats the null result as evidence about what the original taxonomy failed to measure.

## Argument taxonomy

| Label | Question being challenged |
|---|---|
| `definition_challenge` | Has a term, category, or distinction been defined incorrectly? |
| `evidence_scope_challenge` | Is the evidence inaccurate, unrepresentative, or overgeneralized? |
| `causal_reframe` | Is there a different explanation for the observed outcome? |
| `practical_consequence` | Would the proposal create feasibility problems, incentives, or side effects? |
| `normative_premise_challenge` | Is the underlying moral judgment or priority mistaken? |
| `inference_challenge` | Does the conclusion fail to follow from the premises? |
| `other_challenge` | Is another substantive mechanism present? |
| `no_substantive_challenge` | Does the reply fail to challenge the stated view? |

The complete decision rules and boundary cases are documented in the [annotation guide](docs/annotation-guide.md).

## Pilot results

No primary or secondary challenge label remained statistically significant after Holm correction.

Two exploratory patterns are worth testing in new data:

- Evidence-scope challenges appeared in 36% of successful arguments and 27% of unsuccessful arguments. The matched odds ratio was 1.78, but the interval included no difference.
- Normative-premise challenges were primary in 6% of successful arguments and 15% of unsuccessful arguments. The raw result was notable, but it did not survive correction. The pattern may reflect how an argument leads rather than whether a values-based objection appears anywhere within it.

These are replication hypotheses, not confirmed persuasive strategies.

Read the complete methods, effect estimates, confidence intervals, and limitations in the [pilot report](docs/pilot.md). Machine-readable aggregate results are available in [`results/pilot-analysis.json`](results/pilot-analysis.json).

## What the pilot established

The pilot’s strongest results were methodological:

- Positional sample identifiers were replaced with deterministic source-derived hashes.
- Annotation and outcome identifiers are validated before every join.
- The annotation interface requires a primary label in addition to secondary labels.
- Comments written by the original poster are excluded from the counterargument sample.
- Explicit outcome leakage is screened before annotation.
- Exact paired tests replace comparisons that incorrectly treat matched arguments as independent.
- Holm correction prevents eight exploratory labels from becoming eight opportunities for a false positive.

The mistakes that prompted these changes are documented in [data quality and failure analysis](docs/data-quality.md).

## Analysis

For every binary label, TakeMeter calculates:

- prevalence among successful and unsuccessful arguments;
- within-pair prevalence difference;
- paired bootstrap confidence interval;
- discordant-pair counts;
- continuity-corrected matched odds ratio;
- exact McNemar p-value;
- Holm-adjusted p-value.

Primary-label and multi-label comparisons are treated as separate families. All analyses remain exploratory because the pilot was not formally preregistered.

## Repository structure

```text
.
├── docs/
│   ├── annotation-guide.md
│   ├── data-quality.md
│   ├── pilot.md
│   └── results.md
├── results/
│   └── pilot-analysis.json
├── scripts/
│   ├── analyze_outcomes.py
│   ├── annotate.py
│   └── build_annotation_sample.py
├── tests/
│   ├── test_analyze_outcomes.py
│   ├── test_annotate.py
│   └── test_validate_annotations.py
├── validate_annotations.py
└── README.md