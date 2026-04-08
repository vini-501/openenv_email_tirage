"""Deterministic grader for the medium task."""

from env.graders.common import archive_accuracy, classification_accuracy, keyword_reply_score


def grade_medium(predictions, replies, archived_ids, ground_truth, reply_targets, archive_targets):
    classification = classification_accuracy(predictions, ground_truth)
    replies_score = keyword_reply_score(replies, reply_targets)
    archive_score = archive_accuracy(archived_ids, archive_targets, len(ground_truth))
    return 0.60 * classification + 0.25 * replies_score + 0.15 * archive_score
