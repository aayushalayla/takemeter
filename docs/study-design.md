# Responsiveness Study Design


## Background

The TakeMeter pilot classified 200 arguments from 100 semantically matched r/ChangeMyView pairs.

No challenge category reliably distinguished delta-associated arguments after correcting for multiple comparisons. Evidence-scope challenges produced the largest positive estimate, while normative-premise challenges produced the largest negative estimate when selected as primary. Neither result survived correction.

The pilot suggests that argument type may be less informative than responsiveness: whether a reply recognizes and engages the qualifications, caveats, and anticipated objections already present in the original post.

## Primary research question

Among semantically matched counterarguments with access to the same explicitly pre-empted objections, are replies that substantively engage those objections more likely to receive a delta than replies that ignore or merely acknowledge them?

## Primary hypothesis

Replies that directly address or reframe at least one available pre-emption will be more likely to receive a delta than their matched counterparts.

This hypothesis will be tested on a new sample with no submission overlap with the pilot or calibration data.

## Secondary questions

1. Does directly answering a pre-emption differ from circumventing or reframing it?
2. Are normative-premise challenges associated with different outcomes when they appear first rather than later?
3. Are concessions made before the first challenge associated with delta receipt?
4. Does responsiveness add information beyond the original challenge taxonomy?
5. Does the association remain after accounting for reply timing, length, and links?

Secondary analyses are exploratory unless explicitly promoted before formal annotation begins.

## Unit of analysis

The primary statistical unit is a matched pair containing:

- one delta-associated counterargument;
- one semantically similar non-delta counterargument;
- the same original post;
- the same set of temporally available pre-emption units.

Each counterargument is one reply-level observation. Pre-emption passages are annotated separately and linked through stable identifiers.

## Pre-emption units

A pre-emption unit is a specific passage in which the original poster limits, anticipates, or revises the position being defended.

Each unit receives:

| Field | Values |
|---|---|
| `preemption_id` | Stable source-derived identifier |
| `preemption_text` | Exact supporting passage |
| `preemption_type` | `scope_caveat`, `anticipated_objection`, `concession_revision`, `other` |
| `preemption_origin` | `original`, `edit_before_replies`, `temporally_unknown` |
| `confidence` | `high`, `medium`, `low` |
| `notes` | Required for uncertain or unusual cases |

Multiple pre-emption units may be annotated within one post.

## Engagement modes

Each reply is evaluated against every temporally available pre-emption unit.

| Mode | Definition |
|---|---|
| `ignores` | Repeats or advances a challenge without recognizing the pre-emption |
| `acknowledges_only` | Mentions the pre-emption but does not answer or displace it |
| `directly_addresses` | Responds to the pre-emption on its own terms |
| `reframes_or_circumvents` | Changes the evidential or conceptual frame so the pre-emption no longer answers the challenge |
| `uncertain` | The relationship cannot be classified confidently |

These categories are nominal. `reframes_or_circumvents` is not assumed to be stronger than `directly_addresses`.

For the primary binary analysis:

```text
substantive_engagement = 1
    directly_addresses or reframes_or_circumvents

substantive_engagement = 0
    ignores or acknowledges_only