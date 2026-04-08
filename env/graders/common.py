"""Shared deterministic scoring helpers for environment graders."""


def classification_accuracy(predictions, ground_truth):
    if not ground_truth:
        return 0.0

    correct = sum(1 for email_id, label in predictions.items() if ground_truth.get(email_id) == label)
    return correct / len(ground_truth)


def keyword_reply_score(replies, reply_targets):
    if not reply_targets:
        return 1.0

    satisfied = 0
    for email_id, keywords in reply_targets.items():
        reply = replies.get(email_id, "").lower()
        if reply and all(keyword.lower() in reply for keyword in keywords):
            satisfied += 1

    return satisfied / len(reply_targets)


def archive_accuracy(archived_ids, archive_targets, total_items):
    archived = set(archived_ids)
    if not archive_targets:
        return 1.0 if not archived else max(0.0, 1.0 - (len(archived) / max(1, total_items)))

    correct = len(archived & set(archive_targets))
    incorrect = len(archived - set(archive_targets))
    raw_score = (correct - incorrect) / len(archive_targets)
    return max(0.0, min(1.0, raw_score))


def efficiency_score(action_count, target_count, max_steps):
    if action_count <= target_count:
        return 1.0

    budget = max(1, max_steps - target_count)
    overage = min(action_count - target_count, budget)
    return max(0.0, 1.0 - (overage / budget))
