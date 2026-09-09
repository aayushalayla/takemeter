# TakeMeter Outcome Analysis

This analysis compares 100 successful arguments with 100 semantically matched unsuccessful arguments.

## Method

Each pair contains one argument associated with a delta and one without a delta. Labels were assigned before outcomes were joined to the annotation file.

Primary labels represent the main argumentative mechanism. The multi-label analysis includes every challenge marked as present and is treated as a secondary analysis.

Each binary comparison uses an exact McNemar test. Holm adjustment controls family-wise error separately within the primary-label and multi-label families.

Confidence intervals were estimated using 20,000 paired bootstrap samples.

## Primary-label paired comparisons

| Challenge label | Successful | Unsuccessful | Difference (pp) | 95% CI | S-only / U-only | Matched OR | Exact p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `definition_challenge` | 23 (23.0%) | 20 (20.0%) | 3.0 | [-5.0, 11.0] | 10 / 7 | 1.40 | 0.6291 | 1.0000 |
| `evidence_scope_challenge` | 18 (18.0%) | 12 (12.0%) | 6.0 | [-2.0, 14.0] | 12 / 6 | 1.92 | 0.2379 | 1.0000 |
| `causal_reframe` | 10 (10.0%) | 10 (10.0%) | 0.0 | [-8.0, 8.0] | 8 / 8 | 1.00 | 1.0000 | 1.0000 |
| `practical_consequence` | 21 (21.0%) | 18 (18.0%) | 3.0 | [-4.0, 10.0] | 8 / 5 | 1.55 | 0.5811 | 1.0000 |
| `normative_premise_challenge` | 6 (6.0%) | 15 (15.0%) | -9.0 | [-16.0, -2.0] | 2 / 11 | 0.22 | 0.0225 | 0.1797 |
| `inference_challenge` | 20 (20.0%) | 20 (20.0%) | 0.0 | [-10.0, 10.0] | 13 / 13 | 1.00 | 1.0000 | 1.0000 |
| `other_challenge` | 1 (1.0%) | 2 (2.0%) | -1.0 | [-3.0, 0.0] | 0 / 1 | 0.33 | 1.0000 | 1.0000 |
| `no_substantive_challenge` | 1 (1.0%) | 3 (3.0%) | -2.0 | [-6.0, 2.0] | 1 / 3 | 0.43 | 0.6250 | 1.0000 |

## Secondary multi-label paired comparisons

| Challenge label | Successful | Unsuccessful | Difference (pp) | 95% CI | S-only / U-only | Matched OR | Exact p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `definition_challenge` | 30 (30.0%) | 31 (31.0%) | -1.0 | [-9.0, 7.0] | 8 / 9 | 0.89 | 1.0000 | 1.0000 |
| `evidence_scope_challenge` | 36 (36.0%) | 27 (27.0%) | 9.0 | [-2.0, 20.0] | 20 / 11 | 1.78 | 0.1496 | 1.0000 |
| `causal_reframe` | 22 (22.0%) | 22 (22.0%) | 0.0 | [-9.0, 10.0] | 12 / 12 | 1.00 | 1.0000 | 1.0000 |
| `practical_consequence` | 35 (35.0%) | 30 (30.0%) | 5.0 | [-4.0, 14.0] | 14 / 9 | 1.53 | 0.4049 | 1.0000 |
| `normative_premise_challenge` | 18 (18.0%) | 22 (22.0%) | -4.0 | [-12.0, 4.0] | 7 / 11 | 0.65 | 0.4807 | 1.0000 |
| `inference_challenge` | 35 (35.0%) | 34 (34.0%) | 1.0 | [-10.0, 12.0] | 16 / 15 | 1.06 | 1.0000 | 1.0000 |
| `other_challenge` | 1 (1.0%) | 3 (3.0%) | -2.0 | [-5.0, 0.0] | 0 / 2 | 0.20 | 0.5000 | 1.0000 |
| `no_substantive_challenge` | 1 (1.0%) | 3 (3.0%) | -2.0 | [-6.0, 2.0] | 1 / 3 | 0.43 | 0.6250 | 1.0000 |

## Interpretation

- No primary-label comparison remained statistically significant after Holm correction. The largest estimated difference was `normative_premise_challenge` (9.0 percentage points lower among successful arguments; raw p = 0.0225, adjusted p = 0.1797).
- No multi-label comparison remained statistically significant after Holm correction. The largest estimated difference was `evidence_scope_challenge` (9.0 percentage points higher among successful arguments; raw p = 0.1496, adjusted p = 1.0000).

The estimates identify hypotheses for replication, not confirmed persuasive strategies.

## Limitations

- These are observational associations. They do not show that using a challenge type causes persuasion.
- Reddit deltas are an imperfect proxy for genuine perspective change.
- The formal dataset currently has one human annotator, so inter-annotator reliability has not yet been measured.
- The taxonomy and analysis were not preregistered, so all statistical results should be treated as exploratory.
- Rare labels produce imprecise estimates even within the matched design.
