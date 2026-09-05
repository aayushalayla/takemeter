# Baseline Results

Dataset size: 100 labeled examples  
Test split size: 15 examples  
Baseline model: Groq / llama-3.3-70b-versatile  
Prompt type: zero-shot classification with label definitions  

## Overall Accuracy

Baseline accuracy: 0.533

The baseline produced parseable outputs for all 15 test examples.

## Per-Class Results

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| definition_challenge | 0.75 | 0.75 | 0.75 | 4 |
| evidence_scope_challenge | 0.00 | 0.00 | 0.00 | 4 |
| causal_reframe | 0.50 | 1.00 | 0.67 | 3 |
| practical_consequence | 0.50 | 0.50 | 0.50 | 4 |

## Baseline Reflection

The zero-shot baseline reached 53.3% accuracy on the 15-example test set. Because this prototype dataset only has 100 total examples, the test set is small, so these numbers are unstable. However, the results still show useful patterns.

The strongest baseline performance was on `definition_challenge`, where the model achieved 0.75 F1. This suggests that definition-based disputes are relatively easy for a general model to recognize because they often include explicit signals like “you are defining this wrong,” “that is not what this means,” or “you are conflating two things.”

The weakest class was `evidence_scope_challenge`, where the baseline got 0.00 F1. It did not correctly identify any of the four evidence/scope examples. My hypothesis is that the model confused evidence/scope challenges with nearby labels because comments that challenge evidence often also sound like they are challenging the OP’s framing or offering an alternate explanation.

The model did well on recall for `causal_reframe`, but only had 0.50 precision. This suggests it may be over-predicting `causal_reframe`, possibly labeling comments as causal reframes whenever they introduce another factor, even when the main argumentative move is actually about evidence, scope, or practical consequences.

I expect fine-tuning to help because the model will train directly on my annotation rules and examples. The main improvement I am looking for is better separation between `evidence_scope_challenge`, `causal_reframe`, and `practical_consequence`.