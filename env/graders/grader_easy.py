"""Deterministic grader for the easy task."""

from env.graders.common import classification_accuracy


def grade_easy(predictions, ground_truth):
    return classification_accuracy(predictions, ground_truth)
