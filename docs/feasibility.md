# Responsiveness Study Feasibility Audit

**Status:** Completed
**Date:** September 10, 2026

## Purpose

The TakeMeter pilot found no corrected association between argumentative challenge type and delta receipt. A proposed follow-up study asks whether successful replies differ in how they respond to objections the original poster has already anticipated.

Before committing to several hundred additional annotations, this audit tested whether eligible preemptive defenses could be retrieved reliably and in sufficient numbers from the Webis-CMV-20 corpus.

This audit evaluates data availability and annotation workload. It does not test whether responsiveness predicts persuasion.

## Method

The source corpus contains 10,303 matched-pair records representing 5,990 unique CMV submissions. Because some submissions appear in as many as 18 pair records, the pipeline retained at most one pair per submission. After data-quality and temporal filtering, it selected the pair with the highest semantic-similarity score for each OP.

A rule-based, high-recall retrieval screen identified 631 candidate submissions containing language associated with anticipated objections, qualifications, concessions, or counterarguments.

The candidate order was randomized deterministically. The first 50 candidates were manually reviewed without displaying either sampled reply or its delta outcome.

A post was eligible only when the OP:

1. identified a specific objection or counterclaim;
2. supplied a reason that the objection did not undermine the stated view; and
3. made that defense available before both sampled replies.

Each independently answerable objection received a separate preemption annotation.

## Screening Results

| Screening decision       |  Posts |    Share |
| ------------------------ | -----: | -------: |
| Eligible                 |     43 |      86% |
| No qualifying preemption |      5 |      10% |
| Excluded                 |      2 |       4% |
| **Total**                | **50** | **100%** |

The observed eligibility yield was 86%, with a 95% Wilson interval of approximately 73.8%–93.1%.

The five false-positive candidates named possible disagreement but did not identify a specific objection. The two exclusions contained edits explicitly derived from earlier discussion. Although those edits predated the sampled replies, they were reactive rather than independent preemptive defenses.

## Preemption Frequency

The 43 eligible posts contained 88 independently answerable preemptions, or 2.05 per eligible post.

| Preemptions in one post | Posts |
| ----------------------: | ----: |
|                       1 |    14 |
|                       2 |    22 |
|                       3 |     2 |
|                       4 |     2 |
|                       5 |     2 |
|                       6 |     1 |

Twenty-nine of the 43 eligible posts contained multiple preemptions. This supports annotating replies against stable preemption identifiers rather than assigning one OP-level responsiveness label.

## Annotation Confidence

| Screening confidence | Decisions |
| -------------------- | --------: |
| High                 |        23 |
| Medium               |        27 |
| Low                  |         0 |

| Preemption confidence | Preemptions |
| --------------------- | ----------: |
| High                  |          58 |
| Medium                |          30 |
| Low                   |           0 |

The absence of low-confidence decisions suggests that the basic eligibility rule was usable. The frequency of medium-confidence judgments still indicates that preemption boundaries would benefit from independent calibration before a formal study.

## Feasibility

Applying the observed yield to all 631 candidates suggests that the retrieval pool probably contains enough eligible posts for the proposed sample. The point estimate is approximately 543 eligible submissions; projecting the Wilson interval produces a rough range of 466–587.

Data availability is therefore not the primary constraint. Annotation labor is.

At the observed average of 2.05 preemptions per eligible post, a study containing 300 posts and two replies per post would require approximately 1,230 reply–preemption judgments, before reliability annotation or disagreement resolution.

## Data-Quality Finding

Timestamp validation alone was insufficient to identify every discussion-dependent edit. Two posts passed the timestamp rule because their final edits preceded both sampled replies, but their text explicitly referred to arguments made earlier in the discussion.

Human OP-only review detected these cases. The pipeline now distinguishes:

* edits added after a sampled reply;
* edits whose timestamps cannot be resolved;
* edits that predate the sampled replies but depend on earlier discussion.

This distinction prevents reactive clarifications from being treated as independently anticipated objections.

## Limitations

* One annotator completed the audit.
* The audit estimates eligibility among retrieved candidates, not recall across the entire corpus.
* The rule-based screen may preferentially retrieve explicit or formulaic preemptions.
* Fifty candidates provide only a preliminary estimate of retrieval yield.
* The audit did not annotate replies or join delta outcomes.
* No persuasion claim can be derived from these results.
* A blinded model-annotation pass was conducted as a workflow stress test but human–model agreement was low and disagreements were not independently adjudicated so model annotations were excluded from the study analysis.

## Decision

The audit establishes that the proposed responsiveness study is technically feasible and that the corpus contains enough candidate material. It also shows that a full study would require substantially more annotation than is justified for the current portfolio release.

The full outcome study is therefore deferred. Its protocol remains documented as a proposed follow-up rather than presented as completed research.
