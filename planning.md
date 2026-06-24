# TakeMeter Planning

## Community

I chose r/changemyview, a subreddit where users post views they are open to having challenged. I am using top-level comments rather than original posts because the comments contain the argumentative moves I want the classifier to learn: rebutting, challenging, clarifying, reframing, or testing the OP’s assumptions.

This community is a good fit for classification because the discourse is text-heavy, argumentative, and varied in how directly comments engage with the original view. Many comments do more than simply agree or disagree. They challenge definitions, evidence, causes, and real-world consequences. That makes r/changemyview useful for a classifier that tries to identify the structure of an argument rather than the topic of the argument.

## Label Taxonomy

The classifier uses four labels. Each label describes the main argumentative move in the comment, not whether the comment is persuasive, correct, civil, or well-written.

### `definition_challenge`

A comment that argues the OP is using a key term, category, or distinction incorrectly.

This label applies when the commenter’s main challenge is that the OP has misunderstood what something means or how it should be classified. The comment focuses on definitions, boundaries of meaning, semantic distinctions, or conceptual categories.

Example pattern: “You’re treating accent and fluency as the same thing, but they are different.”

Example from dataset: In the “No war but class war” thread, a commenter argued that “no war” refers to actual military war, not culture war. I labeled this `definition_challenge` because the comment was correcting the meaning of the slogan.

Additional example from dataset: In the assisted-suicide thread, a commenter questioned what makes assisted dying a “right” and whether Belgium’s criteria about external factors are coherent. I labeled this `definition_challenge` because the comment challenges the OP’s conceptual framing of “right” and the boundaries of the category.

### `evidence_scope_challenge`

A comment that argues the OP’s evidence, sample, comparison, or generalization is too weak, narrow, broad, or unrepresentative to support the conclusion.

This label applies when the commenter does not necessarily reject the topic itself, but challenges whether the OP has enough evidence to make the claim. These comments often point out anecdotal reasoning, overgeneralization, mismatched comparisons, missing data, or counterexamples.

Example pattern: “You’re judging an entire generation based on a few TikToks and comment sections.”

Example from dataset: In the AI data center water-use thread, a commenter argued that national water-use statistics miss the local impact of data centers in drought-prone areas. I labeled this `evidence_scope_challenge` because the issue was the scale and scope of OP’s evidence.

Additional example from dataset: In the osteopathic doctors thread, a commenter argued that OP had not shown broad evidence that DOs use “phony marketing,” and that the brochures OP saw may have been educational rather than deceptive. I labeled this `evidence_scope_challenge` because the comment challenges whether OP’s examples are enough to support the larger claim.

### `causal_reframe`

A comment that accepts the phenomenon the OP describes but offers a different explanation for why it happens.

This label applies when the commenter agrees that something may be occurring, but disputes the OP’s explanation. The comment shifts the cause from one factor to another.

Example pattern: “The issue is not Gen Z self-victimization; it is social media platforms shaping behavior.”

Example from dataset: In the children/tablets thread, a commenter argued that parents often rely on tablets because they are exhausted by economic pressure and lack of support. I labeled this `causal_reframe` because the comment explains the cause differently rather than mainly criticizing the behavior itself.

Additional example from dataset: In the psychedelic-experience thread, a commenter argued that psychedelics are valuable because they temporarily change cognition, neuroplasticity, compassion, and perspective, not because they reveal literal divine truth. I labeled this `causal_reframe` because the comment accepts that psychedelic experiences can be meaningful but explains their value through brain states and perspective shifts.

### `practical_consequence`

A comment that challenges the OP’s view by explaining what would likely happen if the OP’s idea, rule, or proposal were applied in practice.

This label applies when the commenter focuses on implementation, side effects, tradeoffs, incentives, or real-world consequences. These comments often show that the OP’s proposal may create new problems even if the intention is understandable.

Example pattern: “If ice cream shops charged first, they would have more refund problems, customer complaints, and wasted orders.”

Example from dataset: In the assisted-suicide thread, one commenter argued that “a right to die can become a duty to die.” I labeled this `practical_consequence` because the comment focuses on what could happen if the right were implemented in practice.

Additional example from dataset: In the stove-timer thread, a commenter argued that mandatory timers could create a false sense of safety and make people more likely to walk away from active burners. I labeled this `practical_consequence` because the comment focuses on the real-world side effects of implementing OP’s proposed rule.

## Hard Edge Cases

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

## Data Collection Plan

I collected public top-level comments from r/changemyview threads. I focused on comments that directly challenged the OP’s view rather than comments that were only jokes, agreement, deleted/removed text, AutoModerator posts, DeltaBot posts, or context-dependent nested replies.

Each row in the dataset contains:

- `text`: the exact Reddit comment text
- `label`: one of the four label categories
- `notes`: a short explanation of why the label was chosen
- `cmv_title`: the title of the r/changemyview thread
- `source_url`: the Reddit thread URL

The current prototype dataset contains 100 labeled examples. The assignment target is 200 examples, so the next version should expand the dataset before treating the model results as final.

Current prototype label distribution:

```text
evidence_scope_challenge: 30
practical_consequence: 26
definition_challenge: 24
causal_reframe: 20
total: 100
```

No single label accounts for more than 70% of the dataset. The largest class is `evidence_scope_challenge`, with 30 out of 100 examples, or 30% of the dataset.

For the final 200-example version, I would collect additional examples with special attention to `causal_reframe`, because it is currently the smallest class. I would also avoid over-collecting easy `definition_challenge` examples, since many r/changemyview threads naturally produce comments about wording and categories.

## Evaluation Metrics

I will evaluate the model using overall accuracy, per-class precision, per-class recall, per-class F1 score, and a confusion matrix.

Accuracy gives a general sense of performance, but it is not enough by itself because the dataset has four labels and the model could get decent accuracy while ignoring one class. Per-class F1 is more useful because it shows whether the model is learning each argumentative move individually. This matters because the labels are subtle and overlapping. A model that only learns `practical_consequence` or only learns `definition_challenge` would not be useful even if its overall accuracy looked acceptable.

The confusion matrix is important because this task depends on subtle boundaries between labels. I expect the hardest confusions to be:

- `causal_reframe` vs. `practical_consequence`
- `definition_challenge` vs. `evidence_scope_challenge`
- `evidence_scope_challenge` vs. `causal_reframe`

I will also compare the fine-tuned model against a zero-shot Groq baseline on the same test set. This makes the fine-tuned model’s performance meaningful because it shows whether training on my labeled examples improved over a general-purpose model.

## Definition of Good Enough Performance

A good enough version of TakeMeter would reach at least 70% overall accuracy and avoid class collapse, meaning no class should have an F1 score near 0. The model should also beat the zero-shot baseline on the same test set.

More importantly, the model should make interpretable mistakes. If it confuses `causal_reframe` with `practical_consequence`, that is understandable because both can discuss real-world conditions. If it confuses `definition_challenge` with `evidence_scope_challenge`, that is also understandable because both can challenge OP’s framing. But if it predicts nearly every example as one label, then it has not learned the intended taxonomy.

For public deployment, I would want a larger dataset of at least 200 examples and more stable performance across all four labels.

## AI Tool Plan

I used AI tools for three parts of the project.

First, I used AI for label stress-testing. I asked it to compare possible labels and identify where categories overlapped. This helped me decide to keep four labels rather than adding extra categories like “counterexample” or “analogy,” because those usually fit under `evidence_scope_challenge`.

Second, I used AI during annotation as a drafting assistant. I gave it Reddit comments and asked it to suggest one label and a short note. I manually reviewed each suggestion before adding it to the dataset. When the suggestion did not match the comment’s main argumentative move, I revised or rejected it.

Third, I used AI for failure-pattern analysis and CSV cleanup. I used it to check for blank rows, repeated headers, invalid labels, and inconsistent column names. I also used it to interpret the baseline and fine-tuned model results, especially the fine-tuned model’s collapse toward `practical_consequence`.

AI assistance was disclosed because it influenced the workflow, but the final label decisions were manually reviewed.
