# Preemption Annotation Guide

## Purpose

This guide governs the OP-only screening pass for TakeMeter’s responsiveness study.

The goal is to identify objections that an original poster explicitly anticipates and answers before either sampled reply appears. This pass establishes which preemptions were available to the replies. It does not evaluate whether the OP is correct or whether either reply is persuasive.

## Blinding

During this pass, annotators may see:

* the original post;
* post and reply timestamps needed to determine temporal eligibility.

Annotators must not see:

* either sampled reply;
* delta outcomes;
* usernames;
* previous response annotations.

Do not search for the original Reddit discussion.

## Annotation Unit

The primary unit is one original post.

A post may contain:

* no eligible preemptions;
* one eligible preemption;
* multiple eligible preemptions.

Each eligible preemption receives its own stable `preemption_id`.

## Definition

An explicit preemptive defense contains both:

1. a specific objection, counterclaim, exception, or criticism anticipated by the OP; and
2. the OP’s reason that this objection does not defeat or materially weaken the stated view.

A general acknowledgment of disagreement, uncertainty, or controversy is not enough.

## Decision Procedure

### Question 1: Is there a specific objection?

Ask whether the OP identifies a claim that another person could reasonably make against the view.

Qualifies:

> Some people argue that this policy would hurt small businesses.

> You might say that individual cases are exceptions.

Does not qualify:

> Some people disagree.

> I know this is controversial.

> There are arguments on both sides.

If no specific objection can be recovered from the text, do not annotate a preemption.

### Question 2: Does the OP answer the objection?

The OP must state or clearly imply why the objection does not change the conclusion.

Qualifies:

> Some people argue that this policy would hurt small businesses, but existing exemptions already protect them.

The objection is harm to small businesses. The dismissal reason is that existing exemptions provide protection.

Does not qualify:

> Some people argue that this policy would hurt small businesses.

This names an objection but does not answer it.

### Question 3: Was the defense available to both replies?

The preemption must have appeared before both sampled root replies.

Qualifies when:

* the post was never edited; or
* a reliable timestamp shows that the relevant edit preceded both replies.

Exclude when:

* the preemption was added after either reply;
* the edit time is missing or ambiguous;
* the post refers retrospectively to comments made during the discussion;
* the text reveals that the OP’s view changed after reading replies.

When temporal eligibility cannot be established, exclude rather than infer.

## Qualifications and Carve-Outs

A qualification counts only when it anticipates a recognizable objection and explains why that objection does not undermine the remaining claim.

Qualifies:

> I am not claiming that every instance causes harm; rare exceptions do not undermine the general pattern.

Does not qualify:

> This does not apply in every case.

The second statement narrows the claim but does not identify and answer a specific objection.

## Concessive Preemptions

Set `preemption_conceded = 1` when the OP explicitly grants that the anticipated objection has some validity or force but explains why it remains insufficient.

Example:

> Limited access is a fair concern, but the program should still be adopted because existing subsidies cover the affected group.

Set `preemption_conceded = 0` when the OP rejects, dismisses, or merely mentions the objection without granting it any validity.

This field is exploratory. Do not decide eligibility based on whether the OP sounds open-minded.

## Multiple Preemptions

Annotate every independently answerable preemption.

Create separate preemptions when:

* the OP anticipates different objections; and
* each objection receives its own dismissal reason.

Keep material together as one preemption when several sentences develop the same objection and answer.

Assign `preemption_order` according to the order in which the preemptions first appear in the post.

Do not choose the “most important” or “most persuasive” preemption during this pass.

## Overlapping Preemptions

Two passages should not become separate preemptions merely because they use different wording.

Treat them as one when:

* they anticipate the same underlying objection;
* the later passage clarifies or expands the earlier passage;
* the same dismissal reason answers both.

Treat them separately when a reply could answer one without answering the other.

Explain uncertain splits in `notes`.

## Extracting the Text

For each eligible preemption, record:

* `objection_text`: the shortest passage that preserves the anticipated objection;
* `dismissal_reason_text`: the shortest passage that preserves the OP’s answer.

Preserve the OP’s wording. Do not paraphrase except when the objection is clearly implied rather than stated verbatim. Any necessary paraphrase must be marked in `notes`.

Do not include unrelated surrounding material.

## Screening Outcomes

Each candidate post receives one screening status:

| Status          | Meaning                                                                  |
| --------------- | ------------------------------------------------------------------------ |
| `eligible`      | Contains at least one temporally eligible preemptive defense             |
| `no_preemption` | Contains no passage meeting both definitional requirements               |
| `exclude`       | May contain a preemption, but temporal or data-quality requirements fail |

Permitted exclusion reasons are:

| Reason                  | Meaning                                                                 |
| ----------------------- | ----------------------------------------------------------------------- |
| `no_specific_objection` | No recoverable counterclaim is identified                               |
| `no_dismissal_reason`   | An objection appears but the OP does not answer it                      |
| `temporal_unknown`      | The preemption’s availability before both replies cannot be established |
| `post_reply_edit`       | The relevant text was added after at least one reply                    |
| `outcome_leakage`       | The post reveals discussion outcomes or later view change               |
| `unusable_text`         | Essential text is deleted, removed, corrupted, or missing               |
| `other`                 | Another documented problem prevents inclusion                           |

Use `other` only with explanatory notes.

## Screening File

The OP-level screening file contains:

| Field              | Allowed value                             |
| ------------------ | ----------------------------------------- |
| `submission_id`    | Stable source identifier                  |
| `screening_status` | `eligible`, `no_preemption`, or `exclude` |
| `preemption_count` | Nonnegative integer                       |
| `exclusion_reason` | Approved reason or blank                  |
| `confidence`       | `high`, `medium`, or `low`                |
| `notes`            | Free text                                 |

For an eligible post, `preemption_count` must be at least one and `exclusion_reason` must be blank.

For an excluded post, `preemption_count` must be zero and `exclusion_reason` is required.

## Preemption File

The preemption-level file contains one row per eligible preemption:

| Field                   | Allowed value                              |
| ----------------------- | ------------------------------------------ |
| `submission_id`         | Stable source identifier                   |
| `preemption_id`         | System-generated stable identifier         |
| `preemption_order`      | Positive integer reflecting document order |
| `objection_text`        | Extracted objection                        |
| `dismissal_reason_text` | Extracted dismissal reason                 |
| `preemption_conceded`   | `0` or `1`                                 |
| `temporal_status`       | `original` or `verified_pre_reply_edit`    |
| `confidence`            | `high`, `medium`, or `low`                 |
| `notes`                 | Free text                                  |

A low-confidence annotation requires notes.

## Confidence

Use `high` when the objection, dismissal reason, and temporal status are explicit.

Use `medium` when the passage qualifies but requires limited interpretation or has uncertain boundaries.

Use `low` when eligibility remains difficult to determine after applying the guide. Explain the uncertainty in `notes`.

Confidence measures annotation difficulty, not confidence that the OP’s argument is correct.

## Prohibited Judgments

Do not consider:

* whether the OP’s dismissal is logically successful;
* whether the anticipated objection is strong;
* whether a reply would probably earn a delta;
* whether the OP appears stubborn or open-minded;
* whether the topic is morally or politically agreeable.

This pass records textual structure and temporal availability only.

## Calibration

Calibration will use 50 matched pairs excluded from the formal study.

Annotators will independently assess the same OPs. Agreement will be calculated for:

* screening eligibility;
* the number and boundaries of identified preemptions;
* `preemption_conceded`;
* temporal eligibility.

Disagreements will be reviewed once, followed by one documented revision of this guide. The revised guide will then be frozen before formal annotation begins.
