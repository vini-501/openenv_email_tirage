def get_hard_emails():
    return [
        {
            "id": "1",
            "subject": "Critical: Q3 Investor Meeting Preparation Required",
            "sender": "ceo@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T07:30:00",
            "body": "Team, I need everyone's immediate attention on preparing for the Q3 investor meeting next Tuesday. This is our most important presentation of the year. Please prepare comprehensive reports covering: financial performance, product roadmap, market analysis, and risk assessment. I need drafts by end of day Thursday for review. This is critical for our upcoming funding round. Best regards, CEO",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "investor_thread"
        },
        {
            "id": "2",
            "subject": "Re: Critical: Q3 Investor Meeting Preparation Required",
            "sender": "cfo@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T08:15:00",
            "body": "CEO, I'll handle the financial performance section. I've already compiled the revenue data and profit margins. However, I need the product team's latest metrics on user acquisition and retention rates to complete the analysis. Can someone from product provide these by tomorrow? Also, we should discuss the risk assessment - I have concerns about market volatility affecting our projections. CFO",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "investor_thread"
        },
        {
            "id": "3",
            "subject": "Re: Critical: Q3 Investor Meeting Preparation Required",
            "sender": "cto@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T09:00:00",
            "body": "I'm working on the product roadmap presentation. We have some exciting developments to share, including our new AI features that are showing 40% better engagement. However, I'm concerned about the timeline - we might need to adjust expectations for Q4 delivery. Should I include the technical challenges we're facing with scalability? This transparency could build investor trust. CTO",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "investor_thread"
        },
        {
            "id": "4",
            "subject": "URGENT SECURITY BREACH - IMMEDIATE ACTION REQUIRED",
            "sender": "security-alert@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T10:45:00",
            "body": "ALERT: We have detected a sophisticated security breach affecting customer data. The attack appears to be from an advanced persistent threat group. All hands on deck - we need to: 1) Identify affected systems 2) Notify customers 3) Implement containment 4) Prepare regulatory compliance reports. This is a critical incident requiring immediate response. Security Team",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "security_thread"
        },
        {
            "id": "5",
            "subject": "Re: URGENT SECURITY BREACH - IMMEDIATE ACTION REQUIRED",
            "sender": "legal@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T11:30:00",
            "body": "Security team, I'm reviewing the breach notification requirements under GDPR and CCPA. We have 72 hours to notify regulators and affected customers. I need a complete list of compromised data types and customer counts. Also, we should prepare our PR strategy - this could significantly impact our stock price. Legal team is standing by for immediate review of all communications. Legal Counsel",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "security_thread"
        },
        {
            "id": "6",
            "subject": "BREAKING: You've Won $5,000,000 in International Lottery!!!",
            "sender": "claims@international-lottery-winner.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T12:00:00",
            "body": "CONGRATULATIONS ON YOUR MASSIVE WIN!!! You are the lucky winner of $5,000,000 USD in our international lottery drawing! To claim your prize, you must immediately wire $5,000 to cover processing fees and taxes. This is a limited time offer - act now before someone else claims your money!!! WESTERN UNION TRANSFER REQUIRED WITHIN 24 HOURS!!!",
            "true_label": "spam",
            "urgency": "low"
        },
        {
            "id": "7",
            "subject": "Re: URGENT SECURITY BREACH - IMMEDIATE ACTION REQUIRED",
            "sender": "pr@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T13:15:00",
            "body": "Team, I'm drafting the press release and customer communications. We need to balance transparency with maintaining customer trust. I recommend acknowledging the breach quickly, emphasizing our response actions, and offering free credit monitoring. However, we should avoid technical details that could help other attackers. PR team is coordinating with legal on messaging. PR Director",
            "true_label": "urgent",
            "urgency": "high",
            "thread_id": "security_thread"
        },
        {
            "id": "8",
            "subject": "Weekly Development Team Standup Notes",
            "sender": "dev-lead@company.com",
            "recipient": "user@company.com",
            "timestamp": "2024-01-15T14:00:00",
            "body": "Hi team, Quick summary from today's standup: 1) Feature X is ready for testing 2) Bug fixes for the payment gateway deployed 3) Database optimization showing 30% performance improvement 4) Code review backlog is growing - need more reviewers. Please update your tickets in Jira. Next standup tomorrow at 10 AM. Dev Lead",
            "true_label": "normal",
            "urgency": "medium"
        }
    ]
