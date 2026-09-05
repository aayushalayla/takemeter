# TakeMeter

[![CI](https://github.com/aayushalayla/takemeter/actions/workflows/ci.yml/badge.svg)](https://github.com/aayushalayla/takemeter/actions/workflows/ci.yml)

TakeMeter is an NLP experiment that classifies the main argumentative move in public r/changemyview comments. Rather than predicting topic, sentiment, or persuasiveness, it asks what kind of challenge a commenter is making.

The experiment produced a useful negative result: a zero-shot LLM baseline reached 53.3% accuracy, while a fine-tuned DistilBERT model reached 26.7% and collapsed toward one label.

## Labels

| Label | Meaning |
|---|---|
| `definition_challenge` | Corrects a definition, category, or distinction |
| `evidence_scope_challenge` | Challenges insufficient, narrow, or overgeneralized evidence |
| `causal_reframe` | Offers a different explanation for the same phenomenon |
| `practical_consequence` | Identifies implementation problems, incentives, or side effects |

## Dataset

The dataset contains 100 manually reviewed, top-level comments from public r/changemyview threads.

| Label | Examples |
|---|---:|
| `definition_challenge` | 24 |
| `evidence_scope_challenge` | 30 |
| `causal_reframe` | 20 |
| `practical_consequence` | 26 |

Each row contains the comment text, assigned label, annotation notes, thread title, and source URL. Usernames were not collected.

## Experiment

The dataset was divided into 70% training, 15% validation, and 15% testing.

Two approaches were compared on the same 15-example test set:

| Model | Accuracy |
|---|---:|
| Zero-shot Groq baseline | 53.3% |
| Fine-tuned DistilBERT | 26.7% |

The fine-tuned model predicted `practical_consequence` for 13 of 15 examples. It therefore failed to learn the intended distinctions between argumentative moves.

## What failed

Three factors likely contributed:

- The 70-example training set was too small for stable fine-tuning.
- `warmup_steps=50` consumed too much of the short training schedule.
- Several labels require subtle semantic distinctions, particularly causal explanations versus predicted consequences.

The result is more useful as evidence about experimental design than as a successful classifier. Fine-tuning did not automatically outperform a general model simply because it used task-specific examples.

See [the results report](docs/results.md) for the confusion matrix and class-level analysis.

## Validate the dataset

TakeMeter includes a standard-library validation script:

```bash
python3 validate_dataset.py
python3 -m unittest discover -s tests -v