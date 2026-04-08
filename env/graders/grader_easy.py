def grade_easy(predictions, ground_truth):
    score = 0
    
    for pid, label in predictions.items():
        if ground_truth.get(pid) == label:
            score += 1.0
    
    return score / len(ground_truth)
