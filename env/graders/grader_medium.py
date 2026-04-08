def grade_medium(predictions, replies, ground_truth):
    score = 0

    for pid, label in predictions.items():
        if ground_truth.get(pid) == label:
            score += 0.5

    for pid, reply in replies.items():
        if reply and len(reply) > 5:
            score += 0.5

    return score / (len(ground_truth))
