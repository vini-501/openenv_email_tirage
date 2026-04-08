def grade_hard(predictions, replies, actions, ground_truth):
    score = 0
    
    # Classification accuracy (50% weight)
    for pid, label in predictions.items():
        if ground_truth.get(pid) == label:
            score += 0.5
    
    # Reply quality (30% weight)
    for pid, reply in replies.items():
        if reply and len(reply) > 10:
            score += 0.3
    
    # Action efficiency (20% weight)
    if len(actions) <= len(ground_truth) * 2:
        score += 0.2
    
    return score / len(ground_truth)
