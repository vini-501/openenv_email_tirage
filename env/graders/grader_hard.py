"""Deterministic grader for the hard task."""

from env.graders.common import (
    archive_accuracy,
    classification_accuracy,
    efficiency_score,
    keyword_reply_score,
)


def grade_hard(
    predictions,
    replies,
    archived_ids,
    actions,
    ground_truth,
    reply_targets,
    archive_targets,
    max_steps,
):
    classification = classification_accuracy(predictions, ground_truth)
    replies_score = keyword_reply_score(replies, reply_targets)
    archive_score = archive_accuracy(archived_ids, archive_targets, len(ground_truth))
    efficient = efficiency_score(len(actions), len(ground_truth) + len(reply_targets), max_steps)
    return 0.50 * classification + 0.30 * replies_score + 0.10 * archive_score + 0.10 * efficient
