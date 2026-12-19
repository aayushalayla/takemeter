# TakeMeter

This project explores what makes an argument persuasive, using discussions from Reddit's r/ChangeMyView, a forum where opinions that dissent from the original poster are rewarded with deltas if they succeed in swaying the original poster's view. The project began with an attempt to classify arguments based on how they challenge a viewpoint. I wanted to see whether certain kinds of objections were more effective at changing someone's view. 
In classifying responses, I found that the original taxonomy distinguished between types of objections without accounting for whether those objections engaged with OP's anticipated reasons for dismissing them. 

For example, if an OP posts: 
"I support universal basic income. I know people argue that it would discourage employment, but I think most people find a sense of purpose in their work." 

Possible replies may include: 

A: "UBI may discourage people from working because they don't need to work to maintain the necessities of living." 
B: "Even if people find purpose through working, it doesn't necessitate that they would continue to work in socially necessary jobs that they regard as unpleasant." 

Both replies challenge the practical consequence of UBI; under the first iteration of this project, replies A and B would fall under the same taxonomy. However, in that reply, B is specifically arguing against the anticipated dismissal of OP's view. 

This led to a narrower question of whether arguments are more likely to change someone's mind if they engage with the reasoning behind the person's position rather than a broader counterargument. 



## Findings at a glance

| Stage                       | Result                                                                                                           |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Classification prototype    | A zero-shot LLM reached 53.3% accuracy; fine-tuned DistilBERT reached 26.7% and collapsed toward one label.      |
| Matched-pair pilot          | Across 100 matched discussions, no challenge type remained statistically significant after Holm correction.      |
| Follow-up feasibility study | Of 50 candidate posts, 43 contained explicit preemptive defenses; those posts contained 88 distinct preemptions. |

The pilot does not establish that challenge type is irrelevant. It shows that this sample did not provide reliable evidence for a type-level association with deltas. The follow-up study tests whether responsiveness to the OP’s existing reasoning may be a more useful variable, but its outcome phase has deliberately been deferred.

## Project arc

### 1. Classification prototype

The original version used 100 manually labeled comments and four argument categories.

A zero-shot LLM baseline reached 53.3% accuracy. A fine-tuned DistilBERT model reached 26.7% and predicted `practical_consequence` for 13 of 15 test examples. With only 70 training examples, the model did not learn the intended distinctions.

The original evaluation remains in [the classifier results](docs/results.md). It is retained as project history, not presented as a successful classifier.

### 2. Matched-pair pilot

The redesigned pilot used 100 pairs from the Webis-CMV-20 corpus. Each pair contained:

* one root argument associated with a delta;
* one semantically matched root argument without a delta;
* the shared viewpoint being challenged.

This produced 200 blinded annotation items. Every argument received all applicable challenge labels and one required `primary_challenge`. Outcomes were stored separately and joined only after annotation was complete.

For each label, the analysis reported within-pair prevalence differences, paired bootstrap confidence intervals, discordant-pair counts, corrected matched odds ratios, exact McNemar p-values, and Holm-adjusted p-values. Primary-label and multi-label comparisons were treated as separate families.

No comparison remained statistically significant after correction. The complete estimates and limitations are in the [pilot report](docs/pilot.md), with aggregate results in [`results/pilot-analysis.json`](results/pilot-analysis.json).

![Paired prevalence differences for primary challenge labels](assets/pilot-primary-effects.svg)

*Positive estimates indicate greater prevalence among delta-associated arguments. Intervals are paired bootstrap 95% confidence intervals and are not adjusted for multiple comparisons.*

### 3. Preemption-study feasibility test

The pilot suggested that *what kind* of challenge a reply makes may be less informative than whether it responds to reasoning the OP has already supplied.

The follow-up question is:

> Among r/ChangeMyView posts in which the OP explicitly anticipates an objection, are delta-associated replies more likely than matched non-delta replies to engage that objection rather than ignore or merely acknowledge it?

A high-recall retrieval pipeline identified 631 unique candidate submissions after deduplication and temporal, authorship, and leakage filters. A blinded feasibility pass screened 50 candidates:

| Screening result                   | Posts |
| ---------------------------------- | ----: |
| Eligible preemption present        |    43 |
| No explicit preemption             |     5 |
| Excluded discussion-dependent edit |     2 |

The 43 eligible posts contained 88 distinct preemptions. Twenty-nine contained more than one, confirming that the full study requires preemption-level rather than merely post-level annotation.

This feasibility test establishes that the construct can be found and annotated in the corpus. It does **not** test whether engaging a preemption predicts a delta. The full outcome study was deferred rather than presented with inadequate reliability evidence.

See the [study design](docs/study-design.md), [preemption annotation guide](docs/preemption-annotation-guide.md), and [feasibility report](docs/feasibility.md).

## Argument taxonomy

| Label                         | Question being challenged                                                    |
| ----------------------------- | ---------------------------------------------------------------------------- |
| `definition_challenge`        | Has a term, category, or distinction been defined incorrectly?               |
| `evidence_scope_challenge`    | Is the evidence inaccurate, unrepresentative, or overgeneralized?            |
| `causal_reframe`              | Is there a different explanation for the observed outcome?                   |
| `practical_consequence`       | Would the proposal create feasibility problems, incentives, or side effects? |
| `normative_premise_challenge` | Is the underlying moral judgment or priority mistaken?                       |
| `inference_challenge`         | Does the conclusion fail to follow from the premises?                        |
| `other_challenge`             | Is another substantive mechanism present?                                    |
| `no_substantive_challenge`    | Does the reply fail to challenge the stated view?                            |

The complete definitions and boundary cases are documented in the [pilot annotation guide](docs/annotation-guide.md).

## Reliability and data-quality controls

The project includes safeguards added in response to failures found during development:

* deterministic identifiers derived from source IDs;
* separate blinded annotation and private outcome files;
* validation before every annotation/outcome join;
* one matched pair per submission;
* checks for root-comment structure and OP-authored replies;
* temporal checks for edits made after sampled replies;
* exclusion of edits that explicitly depend on earlier discussion;
* filters for deleted text and outcome leakage;
* required primary labels and multi-label consistency rules;
* exact paired tests and family-wise multiplicity correction;
* automated tests across Python 3.11 and 3.14.

The mistakes that motivated these controls are documented in [data quality and failure analysis](docs/data-quality.md).

## Run the project

### Requirements

* Python 3.11 or later—CI verifies Python 3.11 and 3.14
* Git

```bash
git clone https://github.com/aayushalayla/takemeter.git
cd takemeter

python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
```

Run the quality checks:

```bash
ruff check .
ruff format --check .
python3 -m unittest discover -s tests -v
```

Regenerate the public pilot figure:

```bash
python3 scripts/plot_pilot_results.py
```

## Obtain the research corpus

Raw data are not committed to this repository. Download the `pairs.jsonl.bz2` file from the [Webis ChangeMyView Corpus 2020](https://doi.org/10.5281/zenodo.3778298):

```bash
mkdir -p data/raw

curl -L \
  "https://zenodo.org/records/3778298/files/pairs.jsonl.bz2?download=1" \
  -o data/raw/webis-cmv-20-pairs.jsonl.bz2
```

Build the blinded pilot or Study Two candidate files:

```bash
python3 scripts/build_annotation_sample.py
python3 scripts/build_preemption_candidates.py
```

Run the annotation interfaces from the repository root:

```bash
python3 scripts/annotate.py
python3 scripts/annotate_preemptions.py --limit 50
```

Raw corpus files, human annotations, outcome keys, and model experiments remain private and are excluded by `.gitignore`. The repository publishes code, protocols, tests, aggregate statistics, and generated figures.

Consequently, the pipeline is inspectable and the public figure can be regenerated from aggregate output, but the source-level analysis and private human decisions are not redistributed.

## Repository structure

```text
.
├── .github/workflows/ci.yml
├── assets/
│   └── pilot-primary-effects.svg
├── docs/
│   ├── annotation-guide.md
│   ├── data-quality.md
│   ├── feasibility.md
│   ├── pilot.md
│   ├── preemption-annotation-guide.md
│   ├── results.md
│   └── study-design.md
├── results/
│   └── pilot-analysis.json
├── scripts/
│   ├── analyze_outcomes.py
│   ├── annotate.py
│   ├── annotate_preemptions.py
│   ├── build_annotation_sample.py
│   ├── build_preemption_candidates.py
│   └── plot_pilot_results.py
├── tests/
├── validate_annotations.py
├── requirements-dev.txt
└── README.md
```

## Limitations

* Delta association is an observational proxy for persuasion, not a causal effect.
* The pilot contains 100 matched pairs, leaving moderate effects unresolved.
* The formal annotations currently come from one human annotator; inter-annotator reliability has not been measured.
* The pilot taxonomy and analysis were not preregistered, so its results are exploratory.
* The Webis-CMV-20 corpus contains discussions posted through September 2017 and may not represent current platform behavior.
* The follow-up study completed feasibility screening but not reply annotation or outcome analysis.

## Data source and attribution

TakeMeter uses the `pairs.jsonl.bz2` subset of the Webis ChangeMyView Corpus 2020 (Webis-CMV-20), created by Nikolay Kolyada, Khalid Al-Khatib, Michael Völske, Shahbaz Syed, and Benno Stein.

Cite and access the original dataset through [DOI 10.5281/zenodo.3778298](https://doi.org/10.5281/zenodo.3778298).

## License

The project code and original documentation are available under the [MIT License](LICENSE). The license does not apply to Webis-CMV-20 or the underlying Reddit content, which remain governed by their original sources and terms.
