"""Difficulty-specific task metadata for the email triage benchmark."""

TASK_SPECS = {
    "easy": {
        "objective": (
            "Classify each inbound message as important or spam so the user can "
            "quickly separate real work from junk."
        ),
        "allowed_labels": ["important", "spam"],
        "max_steps": 7,
        "reply_targets": {},
        "archive_targets": set(),
        "success_threshold": 0.80,
    },
    "medium": {
        "objective": (
            "Classify every message, send a short acknowledgement to the urgent "
            "account-suspension thread, and archive the promotional or spam mail."
        ),
        "allowed_labels": ["urgent", "normal", "promotional", "spam"],
        "max_steps": 10,
        "reply_targets": {
            "1": ["restore", "review", "today"],
        },
        "archive_targets": {"3", "6"},
        "success_threshold": 0.75,
    },
    "hard": {
        "objective": (
            "Triage an executive inbox: classify all messages, respond to the lead "
            "investor-prep and security-incident threads, and archive the scam email."
        ),
        "allowed_labels": ["urgent", "normal", "spam"],
        "max_steps": 12,
        "reply_targets": {
            "1": ["investor", "report", "thursday"],
            "4": ["breach", "containment", "notify"],
        },
        "archive_targets": {"6"},
        "success_threshold": 0.80,
    },
}
