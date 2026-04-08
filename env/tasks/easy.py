def get_easy_emails():
    return [
        {
            "id": "1",
            "subject": "Q4 Financial Report Due Friday",
            "sender": "finance@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T09:30:00",
            "body": "Hi team, Please submit your quarterly financial reports by end of day Friday. Include revenue projections and expense summaries. Let me know if you need any clarification. Best regards, Finance Department",
            "true_label": "important",
            "urgency": "high"
        },
        {
            "id": "2",
            "subject": "Congratulations! You've Won $1,000,000!!!",
            "sender": "winner@lottery-scam.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T10:15:00",
            "body": "URGENT CLAIM NOW!!! You have been selected as our lucky winner! Click here immediately to claim your prize before it expires! This offer is valid for the next 24 hours only!!! DON'T MISS OUT!!!",
            "true_label": "spam",
            "urgency": "low"
        },
        {
            "id": "3",
            "subject": "Team Meeting - Project Alpha Status Update",
            "sender": "manager@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T11:00:00",
            "body": "Hi everyone, Just a reminder about our team meeting tomorrow at 2 PM in Conference Room B. We'll be discussing the Project Alpha timeline and resource allocation. Please come prepared with your status updates. Thanks, Sarah",
            "true_label": "important",
            "urgency": "medium"
        },
        {
            "id": "4",
            "subject": "Limited Time Offer - 90% OFF Everything!!!",
            "sender": "deals@suspicious-store.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T12:30:00",
            "body": "HURRY! HURRY! HURRY! Our biggest sale ever! Everything must go! Use code SAVE90 for instant savings! This deal won't last long! Buy now before prices go back up!!!",
            "true_label": "spam",
            "urgency": "low"
        },
        {
            "id": "5",
            "subject": "Security Alert: Password Expiration Notice",
            "sender": "it-security@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T13:45:00",
            "body": "This is an automated security notice. Your company password will expire in 3 days. Please update your password through the IT portal to maintain access to company systems. If you need assistance, contact the IT help desk. IT Security Team",
            "true_label": "important",
            "urgency": "high"
        }
    ]
