import bz2
import csv
import hashlib
import html
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "webis-cmv-20-pairs.jsonl.bz2"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "study2"
CANDIDATE_PATH = OUTPUT_DIR / "op_candidates.csv"
PAIR_KEY_PATH = OUTPUT_DIR / "pair_key.csv"

RANDOM_SEED = 20260910

OUTCOME_LEAK_PATTERN = re.compile(
    r"\bdelta(?:s)?\b|"
    r"\bchanged\s+my\s+view\b|"
    r"\b(?:my\s+)?view\s+(?:has\s+|had\s+|was\s+|is\s+)?"
    r"(?:been\s+)?changed\b|"
    r"\b(?:after|through)\s+(?:reading|seeing)\s+"
    r"(?:the\s+)?comments\b",
    re.IGNORECASE,
)

CUE_PATTERNS = (
    (
        "anticipated_objection",
        re.compile(
            r"\b(?:you|someone|some\s+people|others?|critics?)\s+"
            r"(?:might|may|could|would|will)\s+"
            r"(?:say|argue|claim|object|ask|respond|point\s+out)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "before_you_raise",
        re.compile(
            r"\bbefore\s+(?:you|anyone|someone|people)\s+"
            r"(?:say|argue|mention|raise|bring(?:s)?\s+up|"
            r"point(?:s)?\s+out)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "named_objection",
        re.compile(
            r"\b(?:common|obvious|usual|standard|possible|potential)?"
            r"\s*(?:objection|counterargument|counter-argument|"
            r"criticism|rebuttal)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "concession_with_turn",
        re.compile(
            r"\b(?:i|we)\s+"
            r"(?:know|understand|recognize|acknowledge|admit|agree)"
            r"\s+(?:that\s+)?[^.!?]{0,240}\b"
            r"(?:but|however|yet|still|nevertheless)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "limited_claim",
        re.compile(
            r"\b(?:i(?:'m|\s+am)|we(?:'re|\s+are))\s+not\s+"
            r"(?:saying|claiming|arguing|suggesting)\b"
            r"[^.!?]{0,240}\b(?:but|however|rather)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "concessive_clause",
        re.compile(
            r"\b(?:although|even\s+though|granted|admittedly|"
            r"to\s+be\s+fair)\b"
            r"[^.!?]{0,240}\b"
            r"(?:but|however|yet|still|nevertheless)\b",
            re.IGNORECASE,
        ),
    ),
)


def clean_text(value):
    """Normalize whitespace and decode archived HTML entities."""
    text = value or ""

    for _ in range(2):
        text = html.unescape(str(text))

    return " ".join(text.replace("\xa0", " ").split())


def is_usable(value):
    """Return whether archived text contains usable content."""
    text = clean_text(value)
    return bool(text) and text.lower() not in {
        "[deleted]",
        "[removed]",
    }


def parse_timestamp(value):
    """Return a positive Unix timestamp or None."""
    if isinstance(value, bool) or value is None:
        return None

    try:
        timestamp = float(value)
    except (TypeError, ValueError):
        return None

    return timestamp if timestamp > 0 else None


def temporal_status(edited, reply_timestamps):
    """Determine whether the final OP text predates both replies."""
    if edited is False or edited is None or edited == 0:
        return "original", None

    if edited is True:
        return None, "unresolved_edit_timestamp"

    edit_timestamp = parse_timestamp(edited)

    if edit_timestamp is None:
        return None, "unresolved_edit_timestamp"

    if edit_timestamp <= min(reply_timestamps):
        return "verified_pre_reply_edit", None

    return None, "post_reply_edit"


def stable_identifier(prefix, *source_ids):
    """Build a stable identifier from immutable source IDs."""
    material = "\x1f".join(str(value) for value in source_ids)
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}-{digest}"


def find_retrieval_cues(text):
    """Find high-recall cues and return an audit excerpt."""
    matches = []

    for name, pattern in CUE_PATTERNS:
        for match in pattern.finditer(text):
            matches.append((match.start(), match.end(), name))

    if not matches:
        return (), ""

    matches.sort()
    cue_names = tuple(sorted({match[2] for match in matches}))

    first_start, first_end, _ = matches[0]
    excerpt_start = max(0, first_start - 120)
    excerpt_end = min(len(text), first_end + 180)
    excerpt = text[excerpt_start:excerpt_end]

    return cue_names, excerpt


def comment_is_eligible(comment, op_author):
    """Check minimum root-comment integrity requirements."""
    if not comment or not is_usable(comment.get("body")):
        return False

    author = clean_text(comment.get("author")).lower()

    if not is_usable(author) or author == op_author:
        return False

    try:
        level = int(comment.get("level"))
    except (TypeError, ValueError):
        return False

    return level == 0 and is_usable(comment.get("id"))


def build_pair(record):
    """Return an eligible pair or its exclusion reason."""
    submission = record["submission"]
    successful_path = record["delta_comment"]["comments"]
    unsuccessful_path = record["nodelta_comment"]["comments"]

    if not successful_path or not unsuccessful_path:
        return None, "missing_path"

    submission_id = clean_text(record.get("submission_id"))
    title = clean_text(submission.get("title"))
    view_text = clean_text(submission.get("selftext"))
    op_author = clean_text(submission.get("author")).lower()

    if not all(
        is_usable(value)
        for value in (
            submission_id,
            title,
            view_text,
            op_author,
        )
    ):
        return None, "unusable_submission"

    if OUTCOME_LEAK_PATTERN.search(f"{title} {view_text}"):
        return None, "outcome_leakage"

    successful_root = successful_path[0]
    unsuccessful_root = unsuccessful_path[0]

    if not comment_is_eligible(
        successful_root,
        op_author,
    ):
        return None, "invalid_successful_root"

    if not comment_is_eligible(
        unsuccessful_root,
        op_author,
    ):
        return None, "invalid_unsuccessful_root"

    successful_id = clean_text(successful_root.get("id"))
    unsuccessful_id = clean_text(unsuccessful_root.get("id"))

    if successful_id == unsuccessful_id:
        return None, "duplicate_reply"

    successful_created = parse_timestamp(successful_root.get("created_utc"))
    unsuccessful_created = parse_timestamp(unsuccessful_root.get("created_utc"))

    if successful_created is None or unsuccessful_created is None:
        return None, "missing_reply_timestamp"

    reply_timestamps = (
        successful_created,
        unsuccessful_created,
    )

    status, timing_error = temporal_status(
        submission.get("edited"),
        reply_timestamps,
    )

    if timing_error:
        return None, timing_error

    try:
        similarity = float(record.get("comments_similarity"))
    except (TypeError, ValueError):
        return None, "invalid_similarity"

    cues, cue_excerpt = find_retrieval_cues(f"{title} {view_text}")

    if not cues:
        return None, "no_retrieval_cue"

    sorted_comment_ids = tuple(
        sorted(
            (
                successful_id,
                unsuccessful_id,
            )
        )
    )

    return (
        {
            "submission_id": submission_id,
            "view_title": title,
            "view_text": view_text,
            "submission_created_utc": (parse_timestamp(submission.get("created_utc"))),
            "submission_edited_utc": (parse_timestamp(submission.get("edited"))),
            "temporal_status": status,
            "earliest_reply_utc": min(reply_timestamps),
            "similarity": similarity,
            "successful_id": successful_id,
            "unsuccessful_id": unsuccessful_id,
            "successful_text": clean_text(successful_root.get("body")),
            "unsuccessful_text": clean_text(unsuccessful_root.get("body")),
            "successful_created_utc": (successful_created),
            "unsuccessful_created_utc": (unsuccessful_created),
            "cue_names": cues,
            "cue_excerpt": cue_excerpt,
            "tie_breaker": sorted_comment_ids,
        },
        None,
    )


def choose_pair(pairs):
    """Choose the most similar pair deterministically."""
    return min(
        pairs,
        key=lambda pair: (
            -pair["similarity"],
            pair["tie_breaker"],
        ),
    )


def write_csv(path, fieldnames, rows):
    """Write rows and create the destination directory."""
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as destination:
        writer = csv.DictWriter(
            destination,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    """Build blinded candidates and a private pair key."""
    pairs_by_submission = defaultdict(list)
    exclusion_counts = Counter()
    record_count = 0

    with bz2.open(
        RAW_PATH,
        "rt",
        encoding="utf-8",
    ) as source:
        for line in source:
            record_count += 1
            record = json.loads(line)

            pair, exclusion_reason = build_pair(record)

            if pair is None:
                exclusion_counts[exclusion_reason] += 1
                continue

            pairs_by_submission[pair["submission_id"]].append(pair)

    selected_pairs = [choose_pair(pairs) for pairs in pairs_by_submission.values()]
    selected_pairs.sort(key=lambda pair: pair["submission_id"])

    randomizer = random.Random(RANDOM_SEED)
    randomizer.shuffle(selected_pairs)

    candidate_rows = []
    pair_key_rows = []

    for screen_order, pair in enumerate(
        selected_pairs,
        start=1,
    ):
        submission_id = pair["submission_id"]

        pair_id = stable_identifier(
            "PAIR",
            submission_id,
            *pair["tie_breaker"],
        )
        successful_item_id = stable_identifier(
            "ITEM",
            pair["successful_id"],
        )
        unsuccessful_item_id = stable_identifier(
            "ITEM",
            pair["unsuccessful_id"],
        )

        candidate_rows.append(
            {
                "screen_order": screen_order,
                "submission_id": submission_id,
                "view_title": pair["view_title"],
                "view_text": pair["view_text"],
                "temporal_status": pair["temporal_status"],
                "screening_status": "",
                "preemption_count": "",
                "exclusion_reason": "",
                "confidence": "",
                "notes": "",
            }
        )

        pair_key_rows.append(
            {
                "submission_id": submission_id,
                "pair_id": pair_id,
                "successful_item_id": (successful_item_id),
                "unsuccessful_item_id": (unsuccessful_item_id),
                "successful_comment_id": pair["successful_id"],
                "unsuccessful_comment_id": pair["unsuccessful_id"],
                "successful_reply_text": pair["successful_text"],
                "unsuccessful_reply_text": pair["unsuccessful_text"],
                "successful_reply_created_utc": (pair["successful_created_utc"]),
                "unsuccessful_reply_created_utc": (pair["unsuccessful_created_utc"]),
                "comments_similarity": pair["similarity"],
                "submission_created_utc": pair["submission_created_utc"],
                "submission_edited_utc": (pair["submission_edited_utc"] or ""),
                "retrieval_cues": ";".join(pair["cue_names"]),
                "cue_excerpt": pair["cue_excerpt"],
            }
        )

    candidate_fields = (
        "screen_order",
        "submission_id",
        "view_title",
        "view_text",
        "temporal_status",
        "screening_status",
        "preemption_count",
        "exclusion_reason",
        "confidence",
        "notes",
    )
    pair_key_fields = (
        "submission_id",
        "pair_id",
        "successful_item_id",
        "unsuccessful_item_id",
        "successful_comment_id",
        "unsuccessful_comment_id",
        "successful_reply_text",
        "unsuccessful_reply_text",
        "successful_reply_created_utc",
        "unsuccessful_reply_created_utc",
        "comments_similarity",
        "submission_created_utc",
        "submission_edited_utc",
        "retrieval_cues",
        "cue_excerpt",
    )

    write_csv(
        CANDIDATE_PATH,
        candidate_fields,
        candidate_rows,
    )
    write_csv(
        PAIR_KEY_PATH,
        pair_key_fields,
        pair_key_rows,
    )

    print(f"Matched-pair records read: {record_count:,}")
    print(f"Candidate submissions after deduplication: {len(candidate_rows):,}")
    print(f"Wrote blinded candidates: {CANDIDATE_PATH}")
    print(f"Wrote private pair key: {PAIR_KEY_PATH}")
    print("\nRecord-level exclusions:")

    for reason, count in exclusion_counts.most_common():
        print(f"  {reason}: {count:,}")


if __name__ == "__main__":
    main()
