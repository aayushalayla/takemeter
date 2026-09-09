
## Data source

The project uses the `pairs.jsonl.bz2` portion of the [Webis-CMV-20 corpus](https://doi.org/10.5281/zenodo.3778298). The corpus containsr/ChangeMyView discussions through September 2017. Each pair record includes a submission, a delta-associated comment path, a non-delta comment path, and a similarity score.

The local archive contained 10,303 matched records. TakeMeter first sampled 100 pairs, producing 200 arguments for the pilot.

Raw Reddit text, usernames, annotations, and the private outcome key are excluded from version control. The public repository contains processing code, aggregate results, and methodological documentation.

## Annotation process

Arguments were presented without their delta outcomes. The annotation file and outcome key remained separate until all 200 items had received primary and secondary labels.
 
 One human annotator read every item and made all final label decisions.

## Failure 1: unstable identifiers

The first sampler generated identifiers from an item’s position in a randomized sample. Regenerating the sample could therefore assign an old identifier to unrelated text, making annotation and outcome joins unreliable.

The revised pipeline derives item and pair identifiers from stable source identifiers using SHA-256 hashes. It also verifies that:

- every annotation identifier is unique;
- every outcome identifier is unique;
- the annotation and outcome identifier sets are identical;
- every pair contains exactly one successful and one unsuccessful argument.

Existing valid annotations were migrated to the stable identifiers before analysis.

## Failure 2: conversation paths were not always counterarguments

One sampled item was written by the original poster and summarized points made elsewhere in the discussion. It occupied a position that looked structurally usable but was not an independent counterargument.

The sampling pipeline now rejects a candidate when the root comment’s known author matches the submission author. It also checks that the selected comment occupies the expected top-level position.

The final repair removed one invalid pair, inserted one replacement pair, and preserved 198 completed annotations.

## Failure 3: an overstrict repair discarded valid data

An early repair treated parent-identifier mismatches and root-level delta flags as proof that a pair was invalid. That interpretation flagged 65 of the 100 selected pairs and preserved only 70 annotations.

A read-only audit showed that most flags reflected incorrect assumptions about how the archive represented comment paths, not genuine data defects. The original files were restored from backup, and the repair criteria were narrowed to conditions supported by the displayed text and author roles.

## Failure 4: outcome language can leak into displayed text

Some submissions or comments explicitly mention deltas, a changed view, or discussion outcomes. Showing that language during annotation could reveal the supposedly hidden outcome.
The sampler now screens displayed text for explicit outcome language. Generic references to edits or comments are not automatically excluded because an early broad filter produced excessive false positives.


## Failure 5: surfaceбель stance can be misleading

A reply may appear oppositional while actually agreeing, summarizing, or using a double negative. These cases cannot be resolved reliably through isolated keywords or sentiment polarity.

The current pilot does not claim to have solved stance detection. Future sampling will require an explicit substantive-counterargument check and documented handling of ambiguous agreement.

## Validation safeguards

Before analysis, the pipeline established that:

- all 200 annotation rows were complete;
- all primary labels were also selected as present;
- `no_substantive_challenge` never coexisted with another label;
- low-confidence and `other_challenge` decisions contained notes;
- the 200 stable identifiers joined exactly to 100 matched outcome pairs;
- automated formatting, linting, and 27 unit tests passed.

The outcome report is generated from frozen local files. Its bootstrap procedure uses a fixed random seed, and its machine-readable aggregate output is committed alongside the report.

## Remaining limitations

The formal pilot has one human annotator, so inter-annotator agreement has not been measured yet. 

Other limitations:
- Reddit deltas are an imperfect proxy for genuine perspective change;
- the corpus is historical and may not represent present-day Reddit;
- final archived post text may include material unavailable to earlier replies;
- automated author and structural checks cannot guarantee substantive opposition.