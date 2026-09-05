
### 2. Replace `docs/results.md`

```markdown
# Experiment Results

## Setup

- Dataset: 100 manually labeled comments
- Split: 70 training / 15 validation / 15 testing
- Fine-tuned model: `distilbert-base-uncased`
- Epochs: 3
- Learning rate: `2e-5`
- Batch size: 16
- Original warmup steps: 50

## Model comparison

| Model | Test examples | Accuracy |
|---|---:|---:|
| Zero-shot Groq baseline | 15 | 0.533 |
| Fine-tuned DistilBERT | 15 | 0.267 |

## Fine-tuned per-class results

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `definition_challenge` | 0.00 | 0.00 | 0.00 | 4 |
| `evidence_scope_challenge` | 0.00 | 0.00 | 0.00 | 4 |
| `causal_reframe` | 0.00 | 0.00 | 0.00 | 3 |
| `practical_consequence` | 0.31 | 1.00 | 0.47 | 4 |

## Confusion matrix

Rows are true labels; columns are predicted labels.

| True label | Definition | Evidence/scope | Causal reframe | Practical consequence |
|---|---:|---:|---:|---:|
| Definition | 0 | 0 | 0 | 4 |
| Evidence/scope | 0 | 0 | 2 | 2 |
| Causal reframe | 0 | 0 | 0 | 3 |
| Practical consequence | 0 | 0 | 0 | 4 |

The model predicted `practical_consequence` for 13 of 15 examples. This is class collapse, not successful learning.

## Interpretation

The experiment shows that task-specific fine-tuning is not inherently superior to zero-shot classification. The training set was small, the labels overlapped semantically, and 50 warmup steps were excessive relative to the total number of updates.

The dataset and training configuration did not provide enough signal to establish that capability.