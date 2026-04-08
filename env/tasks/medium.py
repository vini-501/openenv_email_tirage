def get_medium_emails():
    return [
        {
            "id": "1",
            "subject": "URGENT: Client Account Suspension Notice",
            "sender": "support@serviceprovider.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T08:00:00",
            "body": "Dear Valued Customer, Your account #12345 has been temporarily suspended due to unusual activity. Please contact our support team immediately at 1-800-SUPPORT to resolve this issue and restore your services. This requires urgent attention to avoid service disruption. Support Team",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "thread_001"
        },
        {
            "id": "2",
            "subject": "Weekly Team Sync - Monday 9 AM",
            "sender": "team-lead@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T09:15:00",
            "body": "Hi team, Just a reminder about our weekly sync meeting this Monday at 9 AM. We'll review last week's progress and plan this week's tasks. Please come prepared with your updates. Agenda is attached. Best, Mike",
            "true_label": "normal",
            "urgency": "medium",
            "thread_id": "thread_002"
        },
        {
            "id": "3",
            "subject": "EXCLUSIVE Black Friday Deal - 95% OFF Premium Software!!!",
            "sender": "promotions@software-deals.net",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T10:30:00",
            "body": "BLACK FRIDAY MEGA SALE!!! Get our premium software suite at 95% OFF! Limited time offer - only 100 licenses available at this price! Use code BF95 at checkout. Download instantly! Don't miss this incredible deal!!!",
            "true_label": "promotional",
            "urgency": "low"
        },
        {
            "id": "4",
            "subject": "Re: URGENT: Client Account Suspension Notice",
            "sender": "account-manager@serviceprovider.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T08:45:00",
            "body": "Hello, we're escalating your suspended account ticket internally. To restore service today, please confirm that the recent activity was expected and whether you want us to review the account immediately. Once we receive that update, we can continue the restoration process. Account Management",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "thread_001"
        },
        {
            "id": "5",
            "subject": "Company Holiday Party - Save the Date!",
            "sender": "hr@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T14:20:00",
            "body": "Dear Team, Mark your calendars! Our annual holiday party will be held on December 15th at the Grand Hotel. Dinner, drinks, and entertainment will be provided. Please RSVP by December 1st. Looking forward to celebrating with everyone! HR Team",
            "true_label": "normal",
            "urgency": "low"
        },
        {
            "id": "6",
            "subject": "You've Been Selected for a FREE iPad Pro!!!",
            "sender": "free-gift@winner-prizes.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T15:00:00",
            "body": "CONGRATULATIONS!!! You're one of our lucky winners! Claim your FREE iPad Pro right now! Just pay $9.99 shipping! This offer expires in 2 hours! Click here immediately!!! Limited quantities available!!!",
            "true_label": "spam",
            "urgency": "low"
        }
    ]
