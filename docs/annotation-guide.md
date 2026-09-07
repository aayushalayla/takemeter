# TakeMeter Planning

# Purpose
Takemeter identifies which point of a viewpoint an initial counterargument attempts to challenge.

- Can people and models identify these challenge types?
- Are any challenge types associated with a counterargument eventually changing the original poster's view?

# Annotation Unit

- Annotate only the initial counterargument shown in `argument_text`
Use `view_title` and `view_text` to understand the position being challenged.
- Each item was sampled without showing whether its discussion path earned a delta.
Annotators must refrain from searching from the original comment or the outcome of discourse.

# Required Values

For every challenge field,
`1` when one or multiple challenges is present
`0` when challenge is absent

For `confidence`,
- `high`
- `medium`
- `low` - When confidence is low, notes are required to explain the difficulty of classification.

# Core Labels

`definition_challenge`
The counterargument disputes how a term, category, concept, or distinction has been defined or applied in reasoning.

This label should be used when the argument:
- offers a competing definition
- identifies a category mistake
- claims that two things have been incorrectly grouped together
-  draws a distinction that changes the original claim

This label should not be used just because the counterargument uses different words. There must be something different about the meaning of the term/concept.

Example:
    View: Public criticism is censorship.
    Counterargument: Censorship involves suppressing someone’s ability to speak; criticism responds to speech without preventing it.
    Reasoning: The counterargument creates a distinction between  "criticism" and "censorship" in order to dispute the original view.

### `evidence_scope_challenge`
The counterargument disputes the accuracy, representativeness, quality, or scope of the evidence supporting the view.

This label should be used when the argument:
- corrects a factual claim.
- requests evidence for an empirical assertion.
- challenges the reliability of a source.
- provides relevant counterevidence.
- argues that the view generalizes beyond the claim the evidence supports.

When category dispute includes the presentation of new or dispute of old evidence, it should be labeled as `evidence_scope_challenge`.

Do not use when stated evidence may be true but the conclusion does not follow directly from it. That is an inference_challenge.

Example:
    View: Remote work always reduces productivity because it failed at my office.
    Counterargument: One office is not representative, especially when the company changed managers during the same period.
    Reasoning: Directly challenges the validity of general claim based from narrow evidence scope.

### `causal_reframe`
The counterargument disputes a proposed cause or offers a materially different explanation for an existing event, condition, or pattern.

Use this label when the argument:

- Claims that correlation has been mistaken for causation.
- Proposes an alternative cause.
- Identifies reverse causation.
- Argues that several causes were reduced to one.
- Reframes why an observed outcome occurred.

Do not use it merely because the argument predicts what a proposed action would cause. That is usually a `practical_consequence`. Here, the focus should be on the cause.

Example:

View: Crime increased because the city changed its bail policy.
Counterargument: The increase began before the policy changed and more closely tracked unemployment.
Reasoning: Shifts the cause of an event.

#### `practical_consequence`
The counterargument challenges a view by identifying problems with feasibility, implementation, incentives, trade-offs, side effects, or likely real-world results.

Use this label when the argument:

- Explains why a proposal would be difficult to implement.
- Identifies unintended consequences.
- Describes incentives the view overlooks.
- Shows how a rule would operate differently in practice.
- Argues that the costs or trade-offs undermine the proposal.

Do not use it solely because the writer morally condemns an outcome. That is a normative_premise_challenge.

Example:

View: Cities should immediately ban all private cars.
Counterargument: Without reliable late-night transit, many hospital and service workers would be unable to reach work.
Reasoning: widens the effects of an action by introducing necessary consequences of such an action/ view.

### `normative_premise_challenge`
The counterargument disputes an explicit or implicit judgment about what is good, fair, permissible, obligatory, deserved, or worth prioritizing.

Use this label when the argument:

- Rejects the moral principle underlying the view.
- Disputes which rights or values should take priority.
- Challenges a claim about fairness, duty, harm, or desert.
- Exposes an unstated value judgment necessary for the conclusion.

Do not use it for practical objections that accept the goal but dispute whether the proposal will work.

Example:

View: Universities should prioritize applicants whose families donate because those families contribute more.
Counterargument: Greater ability to pay does not create a greater entitlement to education.
Reasoning: Reframes the accepted moral judgement.

`inference_challenge`

The counterargument claims that the conclusion does not follow from the premises, even if those premises are accepted temporarily.

Use this label when the argument:

- Identifies a non sequitur.
- Exposes an internal contradiction.
- Identifies a false dilemma.
- Shows that an unstated premise is required.
- Demonstrates that the same reasoning would produce an unacceptable or inconsistent conclusion.

If the missing premise is specifically causal or normative, assign both applicable labels when both challenges are explicit.

Example:

View: No study has proved that the substance is completely safe, so it must be dangerous.
Counterargument: Failure to prove complete safety does not establish that something is dangerous.
Reasoning: Exposes the inconsistent conclusion emerging from the lack of a premise.

## Coverage labels

### `other_challenge`

Use `1` when the counterargument makes a substantive challenge whose central target is not captured by the six core labels.

This may include attacks on personal motivation or identity that do not amount to an evidence-source objection.

`other_challenge` may coexist with a core label when the comment contains separate covered and uncovered challenges. Explain the uncovered challenge in `notes`.

Do not select this label merely because classification is difficult.

### `no_substantive_challenge`

Use `1` when the comment does not meaningfully challenge the viewpoint.

This includes:

- Agreement without qualification.
- Acknowledgment without an argument.
- An unrelated anecdote.
- A clarification request that does not challenge an assumption.
- Text too incomplete to contain an identifiable challenge.

When `no_substantive_challenge` is `1`, every other challenge label must be `0`.

## Confidence

### `high`

The challenged component is explicit and the classification is straightforward.

### `medium`

The challenge is identifiable, but another reasonable annotator might select an adjacent category or disagree about a secondary label.

### `low`

The argument is ambiguous, lacks necessary context, or exposes a weakness in the taxonomy. Explain the problem in `notes`.

Confidence is not a challenge label. A low-confidence item should still receive the most defensible classification.

## Common distinctions

### Definition versus normative premise

Ask whether the disagreement concerns what something means or whether it is good, fair, or justified.

Whether an action counts as theft is definitional. Whether theft can be justified is normative.

### Evidence versus inference

Ask whether the problem concerns the truth or adequacy of the support, or the movement from that support to the conclusion.

Weak statistics create an evidence problem. A conclusion that would not follow even if those statistics were correct creates an inference problem.

### Causal reframe versus practical consequence

A causal reframe explains why an existing condition occurred.

A practical consequence predicts or examines what would happen if a proposal, rule, or belief were acted upon.

### Normative premise versus practical consequence

“This is unfair” is normative argument.

Whereas “This will create a shortage” is a practical argument.

A counterargument may make both claims.

## Annotation procedure

For each row:

1. Read the viewpoint title and text.
2. Read the initial counterargument once without labeling.
3. Identify which components of the viewpoint it challenges.
4. Mark every applicable challenge label.
5. Mark all remaining labels `0`.
6. Record confidence.
7. Add notes when required.

Do not:

- Classify from keywords alone.
- Judge whether the counterargument is correct.
- Label politeness, hostility, eloquence, or emotional intensity.
- Reward an argument because it seems persuasive.
- Search for its outcome.
- Discuss ambiguous items with another annotator before both independent annotations are complete.

## Pilot protocol

The pilot contains 200 arguments from 100 matched pairs.

A second annotator should independently label at least 100 items. Preserve both sets of raw annotations before discussing disagreements.

The pilot will measure:

- Per-label frequency.
- Percent agreement.
- Per-label Cohen’s kappa.
- Common label combinations and confusions.
- Taxonomy coverage.
- Frequency of low-confidence decisions.

If a category is extremely rare or cannot be applied consistently, revise it before creating the final training dataset.

## Research lineage

This taxonomy is informed by:

- Tan et al. (2016), [Winning Arguments](https://arxiv.org/abs/1602.01103)
- Hidey et al. (2017), [Analyzing the Semantic Types of Claims and Premises](https://aclanthology.org/W17-5102/)
- Chakrabarty et al. (2019), [AMPERSAND](https://aclanthology.org/D19-1291/)
- Morio et al. (2019), [Revealing and Predicting Online Persuasion Strategy](https://aclanthology.org/D19-1653/)