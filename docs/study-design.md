## Background
The TakeMeter pilot tested whether eight argumentative challenge types were associated with successful persuasion on r/ChangeMyView. No comparison remained statistically significant after correction. Challenge type appeared less informative than whether a reply responded carefully to the reasoning already present in the original post.

During annotation, one recurring distinction was not captured by the taxonomy: some replies repeated objections the original poster had already anticipated, while others attacked the OP’s answer to that objection or reframed the issue so that the answer no longer applied.

Existing CMV research provides adjacent findings but does not directly test this relationship. Tan et al. found that word-use dissimilarity from the original post predicted persuasion, but did not classify higher-level reasoning strategies. Musi et al. found that argumentative concessions occurred at similar rates in winning and losing comments.

Inoculation theory provides a possible explanation for resistance to anticipated arguments, but its application to self-authored preemptions in CMV remains untested.

This study therefore examines how replies respond to explicit preemptive defenses.

## Research Questions

### Primary question

Among r/ChangeMyView posts in which the OP explicitly anticipates and rejects an objection, are root replies on delta-associated paths more likely than matched root replies on non-delta paths from the same post to substantively engage that preemption?

### Secondary question
Across the same matched pairs, are delta-associated replies more likely than non-delta replies to rebut the OP’s stated reason for rejecting an anticipated objection?

The secondary variable is nested within the primary variable:

```text
rebuts_refutation = 1 implies engages_preemption = 1
```

A secondary association may therefore reflect the general benefit of engagement rather than a distinct benefit of rebuttal. It will not, by itself, establish that rebuttal performs better than other forms of engagement.

### Descriptive questions

The study will also describe:

* how non-engagement, acknowledgment only, rebuttal, and reframing are distributed across outcomes;
* how often both matched replies engage the same preemption;
* among clean same-preemption comparisons, whether the delta-associated reply rebuts while the non-delta reply reframes, or vice versa;
* whether results differ when the OP partially concedes the anticipated objection.

These comparisons are exploratory and will not receive confirmatory significance claims.

## Data Source

The study uses the Webis-CMV-20 matched-pairs dataset. Each source record contains:

* an original CMV post;
* a root reply belonging to a discussion path associated with a delta;
* a semantically matched root reply from a path without a delta.

The unit called a “successful reply” is therefore the initial root reply on a delta-associated path. The root reply itself need not contain or immediately receive the delta.

The matched design holds constant the OP, topic, original post, and general discussion context. It does not control differences in reply quality, length, timing, evidence, or writing style.

Because one submission may appear in multiple Webis pair records, the study will retain at most one matched pair per submission. Records will first be filtered for usable replies and temporal eligibility. For each remaining submission, the pair with the highest `comments_similarity` value will be selected. Ties will be resolved deterministically using the two source comment identifiers. This selection rule is applied before preemption annotation and without reference to argumentative content.

## Target Sample

The formal study will target 250 eligible matched pairs, excluding all calibration items.

Candidate posts will first be retrieved using a deliberately high-recall automated screen. Human review of the OP text will determine final eligibility. The resulting sample represents confirmed preemptions found by this screening procedure, not necessarily every preemption in the full CMV corpus.

If fewer than 250 eligible pairs remain after screening and exclusions, all eligible pairs will be included and the reduced sample will be reported.

## Definition of a Preemptive Defense

An explicit preemptive defense occurs when the OP:

1. identifies a specific objection or counterclaim; and
2. provides a reason that the objection does not undermine the stated view.

Examples that qualify:

> Some people argue that the policy would harm small businesses, but existing exemptions already protect them.

> I know that individual cases differ, but those exceptions do not affect my general claim because they are rare.

Examples that do not qualify:

> I know this is controversial.

> Some people disagree with me.

> There may be exceptions.

These statements acknowledge disagreement or uncertainty without identifying and answering a specific objection.

## Temporal Eligibility

A preemption is eligible only if it was available before both sampled root replies were written.

A post qualifies when:

* it was never edited; or
* a reliable edit timestamp shows that the relevant preemption existed before both replies.

A post is excluded when:

* the preemption was added after either reply;
* the edit time cannot be resolved reliably;
* the text refers to arguments made later in the discussion;
* an edit summary or retrospective statement reveals that the OP’s view changed.

This rule prevents a reply from being classified as ignoring text that did not yet exist.

## Blinding Procedure

Annotation occurs in two separate passes.

### Pass One: OP-only annotation

Annotators see only the original post. They do not see either reply or the outcome key.

For every eligible preemption, annotators record:

| Field                   | Meaning                                                       |
| ----------------------- | ------------------------------------------------------------- |
| `submission_id`         | Stable source-post identifier                                 |
| `preemption_id`         | Stable identifier derived from the submission and text span   |
| `objection_text`        | The objection anticipated by the OP                           |
| `dismissal_reason_text` | The OP’s reason for rejecting it                              |
| `preemption_conceded`   | Whether the OP grants some validity or force to the objection |
| `temporal_status`       | `original`, `verified_pre_reply_edit`, or `unresolved`        |
| `confidence`            | `high`, `medium`, or `low`                                    |
| `notes`                 | Explanation of ambiguity or unusual cases                     |

`preemption_conceded = 1` only when the OP explicitly grants that the objection is at least partly valid while maintaining that it does not defeat the conclusion.

### Pass Two: reply annotation

Annotators see the OP, its previously identified preemptions, and one blinded root reply. They do not see the matched reply or outcome.

Each reply is evaluated separately against every preemption available in its OP.

| Field                 | Meaning                                                                                          |
| --------------------- | ------------------------------------------------------------------------------------------------ |
| `item_id`             | Stable reply identifier                                                                          |
| `preemption_id`       | Preemption being evaluated                                                                       |
| `acknowledges_only`   | Mentions the preemption without challenging or bypassing the dismissal                           |
| `rebuts_refutation`   | Challenges the truth, completeness, or adequacy of the OP’s dismissal reason                     |
| `reframes_preemption` | Shows that the objection still matters through reasoning for which the dismissal is inapplicable |
| `confidence`          | `high`, `medium`, or `low`                                                                       |
| `notes`               | Required for low confidence and unusual combinations                                             |

Rebuttal and reframing are unordered. Both may be present.

## Decision Procedure

For each reply–preemption combination:

1. Does the reply substantively take up the anticipated objection or the OP’s reason for dismissing it?

   * If no, the reply does not engage this preemption.
   * Repeating the objection without responding to the dismissal also counts as non-engagement.

2. Does the reply require the OP’s dismissal reason to be false, incomplete, irrelevant, or insufficient?

   * If yes, set `rebuts_refutation = 1`.

3. Could the OP’s dismissal reason be entirely true while the reply still shows that the anticipated objection threatens the OP’s view through another inferential route?

   * If yes, set `reframes_preemption = 1`.
   * The reply must remain substantively connected to the anticipated objection. An unrelated new argument is not engagement.

4. Does the reply merely recognize the objection or dismissal without performing either kind of argumentative work?

   * If yes, set `acknowledges_only = 1`.

## Multiple Preemptions

All eligible preemptions are identified during the OP-only pass and assigned separate stable identifiers.

A reply is evaluated against every available preemption. It is not penalized for selecting one preemption rather than another.

The primary reply-level variable is derived as:

```text
engages_preemption = any(
    rebuts_refutation == 1
    or reframes_preemption == 1
)
```

The secondary variable is:

```text
rebuts_any_refutation = any(
    rebuts_refutation == 1
)
```

The number of available preemptions and the identifiers engaged by each reply will be retained for auditing.

Rebuttal-versus-reframing descriptions will be restricted to clean comparisons where both matched replies engage the same `preemption_id`. Pairs targeting different preemptions will be reported separately rather than treated as direct mode comparisons.

## Calibration and Reliability

Before formal annotation:

1. Two annotators will independently screen and annotate a 50-pair calibration sample.
2. Calibration items will not appear in the formal study.
3. Agreement will be reported for:

   * preemption eligibility;
   * `engages_preemption`;
   * `rebuts_refutation`;
   * `reframes_preemption`;
   * `preemption_conceded`.
4. Raw agreement and Cohen’s kappa will both be reported.
5. Disagreements will be reviewed to identify unclear boundaries.
6. The annotation guide will be revised once.
7. The final protocol will then be committed and frozen before formal annotation.

If a second annotator cannot complete the entire formal dataset, reliability will still be measured on the calibration subset. The remaining formal items may be singly annotated, with that limitation reported explicitly.

## Primary Analysis

For each matched pair, the binary `engages_preemption` value of the delta-associated reply will be compared with that of the non-delta reply.

The analysis will report:

* prevalence in each outcome group;
* the number of delta-only and non-delta-only discordant pairs;
* paired prevalence difference;
* matched odds ratio;
* 95% paired-bootstrap confidence interval;
* two-sided exact McNemar p-value.

The primary significance threshold is `α = 0.05`.

Only discordant pairs contribute information to the McNemar test. The final report will state the observed number of discordant pairs and avoid claiming that a null result proves equivalence.

## Secondary Analysis

The same paired analysis will be run for `rebuts_any_refutation`.

Because rebuttal implies engagement, this result will be described as nested within the primary result. It tests whether rebuttal is associated with delta outcomes, not whether rebuttal provides an advantage beyond engagement.

No claim that rebuttal outperforms reframing will be made from this test.

## Descriptive Mechanism Analysis

Among matched pairs where both replies engage the same preemption, the study will report:

* delta reply rebuttal / non-delta reply reframing;
* delta reply reframing / non-delta reply rebuttal;
* both replies using the same mode;
* replies using both modes;
* pairs excluded because the replies targeted different preemptions.

These counts will be descriptive. No underpowered four-way significance test will be used.

## Sensitivity Analyses

The primary matched analysis does not adjust for reply-level characteristics. The following variables will be reported and, if the sample permits, examined in sensitivity models:

* reply word count;
* number of external links;
* reply delay from post creation;
* number of available preemptions;
* annotation confidence;
* whether the OP partially conceded the objection.

These analyses are exploratory. They will not be used to transform an otherwise null primary result into a positive finding.

## Interpretation Boundaries

The study estimates observational associations. It cannot show that engaging or rebutting a preemption causes persuasion.

A delta is an explicit signal of some degree of view change, not proof of complete conversion or durable belief revision.

Possible findings will be stated conservatively:

* A significant primary result would show that substantive engagement is associated with delta receipt within matched CMV discussions.
* A significant secondary result would show that rebutting the OP’s dismissal is associated with delta receipt, but may partly reproduce the primary engagement effect.
* A null result would indicate that the study did not detect an association at its available precision; it would not prove that no association exists.
* Rebuttal-versus-reframing patterns will generate hypotheses for a larger study rather than confirm a superior strategy.

## Planned Outputs

The study will produce:

* a frozen annotation guide;
* a blinded OP-screening file;
* a blinded reply-annotation file;
* a private outcome key;
* validation scripts and automated tests;
* a calibration and reliability report;
* a machine-readable analysis file;
* a general-audience study report;
* a comparison between the taxonomy pilot and the responsiveness study.

## References

* Chenhao Tan, Vlad Niculae, Cristian Danescu-Niculescu-Mizil, and Lillian Lee. “[Winning Arguments: Interaction Dynamics and Persuasion Strategies in Good-faith Online Discussions](https://arxiv.org/abs/1602.01103).” 2016.
* Elena Musi, Debanjan Ghosh, and Smaranda Muresan. “[ChangeMyView Through Concessions: Do Concessions Increase Persuasion?](https://arxiv.org/abs/1806.03223).” 2018.
* Webis. “[Webis-CMV-20 Corpus](https://webis.de/data/webis-cmv-20.html).”
