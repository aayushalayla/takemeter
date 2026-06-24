# TakeMeter

TakeMeter is a text classifier for r/changemyview comments. It classifies the main argumentative move a commenter is making, rather than the topic of the comment or whether the comment is persuasive.

The four labels are:

- `definition_challenge`
- `evidence_scope_challenge`
- `causal_reframe`
- `practical_consequence`

This version uses a 100-example prototype dataset to test the full workflow: dataset loading, baseline evaluation, fine-tuning, confusion matrix analysis, and reflection. The assignment target is 200 examples, so the next version should expand the dataset before treating the results as final.

## Data Source

The dataset comes from public top-level comments on Reddit’s r/changemyview community. I chose r/changemyview because the subreddit is built around argument and disagreement: users post views they are open to changing, and commenters respond by challenging the original poster’s reasoning.

I used comments rather than original posts because the goal of TakeMeter is to classify the argumentative move a commenter is making. Comments are better suited for this task because they contain rebuttals, reframes, evidence challenges, and practical objections.

I only used public Reddit comments. I excluded deleted or removed comments, AutoModerator posts, DeltaBot posts, joke-only comments, comments that only agreed with the OP, and comments that were too dependent on missing thread context.

## Label Taxonomy

### `definition_challenge`

A comment that argues the OP is using a key term, category, or distinction incorrectly.

This label applies when the commenter’s main challenge is that the OP has misunderstood what something means or how it should be classified. These comments focus on definitions, boundaries of meaning, semantic distinctions, or conceptual categories.

Examples:

- “You’re treating accent and fluency as the same thing, but they are different.”
- In the “No war but class war” thread, a commenter argued that “no war” refers to actual military war, not culture war. I labeled this `definition_challenge` because the comment was correcting the meaning of the slogan.

### `evidence_scope_challenge`

A comment that argues the OP’s evidence, sample, comparison, or generalization is too weak, narrow, broad, or unrepresentative to support the conclusion.

This label applies when the commenter does not necessarily reject the topic itself, but challenges whether the OP has enough evidence to make the claim. These comments often point out anecdotal reasoning, overgeneralization, mismatched comparisons, missing data, or counterexamples.

Examples:

- “You’re judging an entire generation based on a few TikToks and comment sections.”
- In the AI data center water-use thread, a commenter argued that national water-use statistics miss the local impact of data centers in drought-prone areas. I labeled this `evidence_scope_challenge` because the issue was the scale and scope of OP’s evidence.

### `causal_reframe`

A comment that accepts the phenomenon the OP describes but offers a different explanation for why it happens.

This label applies when the commenter agrees that something may be occurring, but disputes the OP’s explanation. The comment shifts the cause from one factor to another.

Examples:

- “The issue is not Gen Z self-victimization; it is social media platforms shaping behavior.”
- In the children/tablets thread, a commenter argued that parents often rely on tablets because they are exhausted by economic pressure and lack of support. I labeled this `causal_reframe` because the comment explains the cause differently rather than mainly criticizing the behavior itself.

### `practical_consequence`

A comment that challenges the OP’s view by explaining what would likely happen if the OP’s idea, rule, or proposal were applied in practice.

This label applies when the commenter focuses on implementation, side effects, tradeoffs, incentives, or real-world consequences. These comments often show that the OP’s proposal may create new problems even if the intention is understandable.

Examples:

- “If ice cream shops charged first, they would have more refund problems, customer complaints, and wasted orders.”
- In the assisted-suicide thread, one commenter argued that “a right to die can become a duty to die.” I labeled this `practical_consequence` because the comment focuses on what could happen if the right were implemented in practice.

## Labeling Process

Each comment was manually reviewed and assigned one of the four labels. The labels describe the main argumentative move in the comment, not whether the comment is persuasive or correct.

Each dataset row includes:

| Column | Description |
|---|---|
| `text` | The exact Reddit comment text |
| `label` | The assigned argumentative-move label |
| `notes` | A short explanation of why the label was chosen |
| `cmv_title` | The title of the r/changemyview thread |
| `source_url` | The Reddit thread URL |

I used AI assistance to draft possible labels and notes for some examples, but each label was manually reviewed before being added to the final CSV. When the AI suggestion did not match the actual argumentative move, I revised or rejected it.

## Label Distribution

The current prototype dataset contains 100 labeled examples.

| Label | Count |
|---|---:|
| `evidence_scope_challenge` | 30 |
| `practical_consequence` | 26 |
| `definition_challenge` | 24 |
| `causal_reframe` | 20 |
| **Total** | **100** |

No single label accounts for more than 70% of the dataset. The largest class is `evidence_scope_challenge`, with 30 out of 100 examples, or 30% of the dataset.

## Hard Labeling Cases

Some comments were difficult to label because they used more than one argumentative move at once. I resolved these by choosing the label that best described the comment’s main challenge to the OP.

### 1. `definition_challenge` vs. `causal_reframe`

One difficult example came from the “No war but class war” thread. The commenter argued that OP was misunderstanding the slogan because “no war” usually refers to actual military war, not culture war.

Possible labels:

- `definition_challenge`
- `causal_reframe`

Final label: `definition_challenge`

I chose `definition_challenge` because the commenter’s main move was to correct the OP’s interpretation of a phrase. The comment was not mainly explaining a different cause of the issue; it was saying OP had misunderstood what the slogan means.

### 2. `causal_reframe` vs. `practical_consequence`

One difficult example came from the children/tablets thread. The commenter argued that parents often rely on tablets because they are exhausted by economic pressure and lack of support.

Possible labels:

- `causal_reframe`
- `practical_consequence`

Final label: `causal_reframe`

I chose `causal_reframe` because the comment was mainly explaining why the behavior happens. It was not primarily predicting the consequences of a proposed rule or policy. The commenter shifted the cause from “bad parenting” or “lack of community effort” to economic exhaustion and caregiver limits.

### 3. `evidence_scope_challenge` vs. `definition_challenge`

One difficult example came from the AI data center water-use thread. The commenter argued that OP’s national water-use statistics missed the local impact of data centers in drought-prone areas.

Possible labels:

- `evidence_scope_challenge`
- `definition_challenge`

Final label: `evidence_scope_challenge`

I chose `evidence_scope_challenge` because the comment was not redefining water use. It was challenging the scale and scope of OP’s evidence. The main point was that national averages can hide serious local consequences.

### 4. `practical_consequence` vs. `definition_challenge`

One difficult example came from the assisted-suicide thread. The commenter argued that “a right to die can become a duty to die.”

Possible labels:

- `practical_consequence`
- `definition_challenge`

Final label: `practical_consequence`

I chose `practical_consequence` because the comment focused on what could happen if assisted dying were implemented broadly. The main concern was that vulnerable people might feel pressure to die to avoid burdening their families.

## Fine-Tuning Pipeline

Base model: `distilbert-base-uncased`  
Training platform: Google Colab with T4 GPU  
Library/tooling: HuggingFace Transformers `Trainer`

I fine-tuned `distilbert-base-uncased` as a sequence classification model with four output labels:

- `definition_challenge`
- `evidence_scope_challenge`
- `causal_reframe`
- `practical_consequence`

The notebook automatically split the dataset into train, validation, and test sets using a 70% / 15% / 15% split. The same locked test set was used for both the zero-shot baseline and the fine-tuned model.

## Training Decisions

I trained for 3 epochs with a learning rate of `2e-5` and batch size `16`.

I used 3 epochs because the dataset is small, so training for too many epochs could cause the model to memorize the training comments instead of learning generalizable label patterns. I kept the learning rate at `2e-5` because it is a conservative standard starting point for fine-tuning BERT-family models. I used batch size `16` because it fits comfortably on a Colab T4 GPU while still giving stable training behavior for a small dataset.

One issue I identified after evaluation is that the original notebook used `warmup_steps=50`, which is likely too high for this small prototype dataset. With only about 70 training examples, the model had very few total update steps. A better next run would reduce warmup steps to 0, increase the number of epochs cautiously, and expand the dataset.

## Baseline Approach

Before fine-tuning, I ran a zero-shot baseline using Groq’s `llama-3.3-70b-versatile` model. The baseline prompt included the four label definitions from `planning.md` and instructed the model to output only one exact label name.

The prompt described the task as classifying top-level r/changemyview comments by argumentative move. It included the valid labels:

- `definition_challenge`
- `evidence_scope_challenge`
- `causal_reframe`
- `practical_consequence`

The baseline was run on the same locked test set used later for the fine-tuned DistilBERT model. All 15 baseline outputs were parseable.

## Model Comparison

| Model | Test Set Size | Accuracy |
|---|---:|---:|
| Zero-shot Groq baseline | 15 | 0.533 |
| Fine-tuned DistilBERT | 15 | 0.267 |

The zero-shot baseline outperformed the fine-tuned model on this prototype dataset.

## Baseline Per-Class Metrics

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `definition_challenge` | 0.75 | 0.75 | 0.75 | 4 |
| `evidence_scope_challenge` | 0.00 | 0.00 | 0.00 | 4 |
| `causal_reframe` | 0.50 | 1.00 | 0.67 | 3 |
| `practical_consequence` | 0.50 | 0.50 | 0.50 | 4 |

## Fine-Tuned Model Per-Class Metrics

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `definition_challenge` | 0.00 | 0.00 | 0.00 | 4 |
| `evidence_scope_challenge` | 0.00 | 0.00 | 0.00 | 4 |
| `causal_reframe` | 0.00 | 0.00 | 0.00 | 3 |
| `practical_consequence` | 0.31 | 1.00 | 0.47 | 4 |

Fine-tuned accuracy: 0.267

## Confusion Matrix

Rows are true labels. Columns are predicted labels.

| True Label \ Predicted Label | definition_challenge | evidence_scope_challenge | causal_reframe | practical_consequence |
|---|---:|---:|---:|---:|
| definition_challenge | 0 | 0 | 0 | 4 |
| evidence_scope_challenge | 0 | 0 | 2 | 2 |
| causal_reframe | 0 | 0 | 0 | 3 |
| practical_consequence | 0 | 0 | 0 | 4 |

The confusion matrix image is also saved as `confusion_matrix.png`.

## Error Analysis

The fine-tuned model performed worse than the zero-shot baseline. The baseline reached 0.533 accuracy, while the fine-tuned model reached 0.267 accuracy.

The confusion matrix shows a clear failure pattern: the fine-tuned model collapsed toward `practical_consequence`. It predicted nearly every test example as `practical_consequence`, regardless of the true label. It correctly classified the 4 true `practical_consequence` examples, but missed every `definition_challenge`, every `causal_reframe`, and every `evidence_scope_challenge`.

This means the model did not learn the intended label taxonomy. It learned one dominant prediction behavior instead of learning the distinctions between argumentative moves.

### Wrong Prediction 1

True label: `definition_challenge`  
Predicted label: `practical_consequence`

Analysis: This mistake fits the model’s main failure pattern. The comment’s actual argumentative move was to challenge the OP’s framing or definition, but the model treated it as a practical objection. This suggests the model did not learn the difference between “you are using this concept incorrectly” and “your idea would cause bad outcomes in practice.”

### Wrong Prediction 2

True label: `causal_reframe`  
Predicted label: `practical_consequence`

Analysis: This example was difficult because causal reframes often mention real-world conditions, incentives, or effects. The intended label was `causal_reframe` because the comment explained the issue through a different cause. The model instead predicted `practical_consequence`, likely because it over-weighted language about outcomes or consequences.

### Wrong Prediction 3

True label: `evidence_scope_challenge`  
Predicted label: `causal_reframe`

Analysis: This mistake shows the boundary problem between evidence/scope challenges and causal reframes. The true label was `evidence_scope_challenge` because the comment challenged whether OP’s evidence or comparison was strong enough. The model predicted `causal_reframe`, probably because the comment introduced another factor and the model interpreted that as an alternate explanation.

## Evaluation Reflection

The most important failure pattern is that the fine-tuned model treated different argumentative moves as if they were practical objections. Definition challenges and causal reframes were often predicted as `practical_consequence`, which suggests that the model learned surface-level “developed disagreement” rather than the specific type of disagreement.

The intended task was to distinguish four kinds of argumentative moves:

- correcting a definition or category
- challenging evidence or scope
- reframing the cause
- warning about practical consequences

The model did not capture that distinction. Instead, it over-predicted the most outcome-oriented label.

A likely reason is the small prototype dataset and training setup. With only 100 total examples, the training split had about 70 examples and the test split had only 15. That makes evaluation unstable. The original notebook also used `warmup_steps=50`, which is too high for such a small dataset. With so few total training steps, the model may have spent most of training in warmup and never properly adapted to the labels.

A stronger next version would expand the dataset to 200+ examples, lower or remove warmup steps, and rerun fine-tuning.

## Sample Classifications

Replace the confidence values below with the confidence values printed by the notebook if available.

| Example | True Label | Predicted Label | Confidence | Correct? | Notes |
|---|---|---|---:|---|---|
| A comment about real-world side effects of assisted dying | `practical_consequence` | `practical_consequence` | N/A | Yes | The prediction is reasonable because the comment focuses on what could happen if the policy were implemented broadly. |
| A comment correcting the meaning of “no war but class war” | `definition_challenge` | `practical_consequence` | N/A | No | The model over-predicted `practical_consequence`; the true issue was the meaning of the slogan. |
| A comment about local water impacts of data centers | `evidence_scope_challenge` | `causal_reframe` | N/A | No | The model confused an evidence/scope challenge with an alternate explanation. |
| A comment about parents using tablets because of exhaustion | `causal_reframe` | `practical_consequence` | N/A | No | The model treated a causal explanation as a practical objection. |

## Evaluation Report Summary

TakeMeter was evaluated on a 15-example locked test set from the 100-example prototype dataset. I compared a zero-shot Groq baseline against a fine-tuned `distilbert-base-uncased` model using the same test split.

| Model | Test Set Size | Accuracy |
|---|---:|---:|
| Zero-shot Groq baseline | 15 | 0.533 |
| Fine-tuned DistilBERT | 15 | 0.267 |

The zero-shot Groq baseline outperformed the fine-tuned DistilBERT model. The baseline reached 53.3% accuracy, while the fine-tuned model reached 26.7% accuracy.

The fine-tuned model’s strongest class was `practical_consequence`, with 1.00 recall and 0.47 F1. However, the model failed to learn the other three labels: `definition_challenge`, `evidence_scope_challenge`, and `causal_reframe` all had 0.00 F1.

The main failure pattern was class collapse. The fine-tuned model predicted nearly every test example as `practical_consequence`, rather than learning the intended four-way distinction between argumentative moves. This suggests that the current 100-row prototype dataset and training setup were not enough for stable fine-tuning.

Key takeaway: the baseline produced better results, but the fine-tuned model’s failure was still informative. It showed that future versions need more labeled examples, lower or removed warmup steps, and stronger separation between label boundaries.

## AI Usage

I used AI assistance during the project, but I treated it as a drafting and review tool rather than an automatic labeling system.

First, I used AI to help refine the label taxonomy. I asked it to stress-test the boundaries between labels like `definition_challenge`, `evidence_scope_challenge`, `causal_reframe`, and `practical_consequence`. I revised the labels after noticing that some early categories overlapped too much. For example, I decided not to add extra labels like “counterexample” because those cases could usually fit under `evidence_scope_challenge`.

Second, I used AI during annotation to suggest labels and short notes for Reddit comments. I manually reviewed each suggestion before adding it to the dataset. In several cases, I overrode the AI suggestion. For example, some comments that looked like `causal_reframe` were actually `definition_challenge` because the commenter was correcting the meaning of a phrase rather than offering a different cause. I also rejected comments that were too short, too context-dependent, or mostly agreement rather than a challenge.

Third, I used AI to clean the CSV and check for formatting problems. I asked it to look for repeated headers, blank rows, invalid labels, inconsistent column names, and placeholder URLs. I then used the cleaned CSV as the file for training and evaluation.

Any AI assistance used during annotation was reviewed manually. The final labels reflect my own decisions about the main argumentative move in each comment.

## Spec Reflection

The project spec helped guide the work by forcing the project into stages: define a label taxonomy, collect and annotate data, run a baseline, fine-tune a model, and evaluate errors. This helped me avoid jumping straight into training before knowing what the labels actually meant. The requirement to document hard edge cases was especially useful because it made me clarify the difference between similar labels, such as `causal_reframe` and `practical_consequence`.

One way my implementation diverged from the spec was dataset size during the prototype stage. The spec asks for 200 labeled examples, but I worked with a 100-row prototype dataset so I could test the full notebook pipeline, baseline, fine-tuning, and evaluation process before expanding the dataset. This affected the model results because the test set was very small and the fine-tuned model performed unstably.

Another important divergence was that the fine-tuned model did not outperform the baseline. Instead, it collapsed toward predicting `practical_consequence` for most test examples. This showed that simply running the fine-tuning pipeline was not enough; the training setup and dataset size mattered. A stronger next version would expand the dataset, adjust the training settings for a small dataset, and rerun the baseline and fine-tuning on the final 200 examples.

## Confidence Calibration

I also checked whether the fine-tuned model’s confidence scores corresponded to accuracy. For each test example, I took the model’s confidence in its predicted label and compared it to whether the prediction was correct.

Because the test set only contains 15 examples, this calibration analysis is very small and should not be treated as conclusive. However, it still shows something useful about this model run.

| Confidence Bin | Number of Examples | Accuracy | Average Confidence |
|---|---:|---:|---:|
| 0.0–0.4 | 15 | 0.267 | 0.261 |
| 0.4–0.6 | 0 | N/A | N/A |
| 0.6–0.8 | 0 | N/A | N/A |
| 0.8–1.0 | 0 | N/A | N/A |

All 15 predictions fell into the lowest confidence bin, between 0.0 and 0.4. The average confidence was 0.261, and accuracy in that bin was 0.267. This means the model was not highly confident in any prediction.

The calibration result is consistent with the confusion matrix. The model did not make confident, well-separated predictions across the four labels. Instead, it gave low-confidence predictions while still collapsing toward `practical_consequence`. In this run, confidence was not very useful for distinguishing reliable predictions from unreliable ones because all predictions had nearly the same low confidence.

A better-calibrated model would ideally show higher accuracy in higher-confidence bins. This model did not reach that point, likely because the prototype dataset was too small and the fine-tuning setup did not give the model enough signal to learn stable label boundaries.

## Error Pattern Analysis

The most systematic error pattern was class collapse toward `practical_consequence`. The fine-tuned model predicted `practical_consequence` for 13 out of 15 test examples, even when the true label was `definition_challenge`, `evidence_scope_challenge`, or `causal_reframe`.

This was not random error. The model consistently treated developed disagreement as if it were a practical consequence argument. In the confusion matrix, every true `definition_challenge` example was predicted as `practical_consequence`:

| True Label | Predicted as `practical_consequence` |
|---|---:|
| `definition_challenge` | 4 / 4 |
| `causal_reframe` | 3 / 3 |
| `evidence_scope_challenge` | 2 / 4 |
| `practical_consequence` | 4 / 4 |

This suggests that the model learned a surface-level pattern: comments that mention harms, outcomes, incentives, pressure, or real-world effects tend to be classified as `practical_consequence`. The problem is that many other label types also use this kind of language. A `causal_reframe` may mention social or economic pressures while explaining why something happens. An `evidence_scope_challenge` may mention real-world counterexamples while challenging OP’s evidence. A `definition_challenge` may describe implications while correcting OP’s framing.

The clearest label pair problem was `causal_reframe` vs. `practical_consequence`. All 3 true `causal_reframe` examples were predicted as `practical_consequence`. This means the model struggled to distinguish “this happens because of a different cause” from “this policy would lead to a consequence.” That boundary is one of the hardest parts of the taxonomy.

Supporting examples from the error set:

- A true `causal_reframe` example was predicted as `practical_consequence`. The comment explained the cause of a behavior through different social or economic conditions, but the model likely focused on the language of outcomes and effects.
- A true `definition_challenge` example was predicted as `practical_consequence`. The comment’s main move was to correct OP’s framing, but the model treated the developed objection as a practical warning.
- A true `evidence_scope_challenge` example was predicted as `causal_reframe`. The comment challenged the strength or scope of OP’s evidence, but because it introduced another factor, the model interpreted it as an alternate causal explanation.

The generalizable pattern is that the model did not reliably identify the *main argumentative move*. Instead, it over-weighted surface cues associated with consequences and effects. A stronger version would need more training examples that clearly separate causal explanation, evidence/scope challenge, and practical consequence.