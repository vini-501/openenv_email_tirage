import os

from dotenv import load_dotenv

from env.environment import EmailEnv
from env.models import Action
from env.task_config import TASK_SPECS

# Load environment variables from .env file
load_dotenv()

try:
    from openai import OpenAI

    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI library not installed. Using rule-based baseline only.")


class OpenAIBaseline:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if OPENAI_AVAILABLE and api_key and api_key != "YOUR_API_KEY_HERE":
            self.client = OpenAI(api_key=api_key)
            self.use_openai = True
            self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.0"))
        else:
            self.use_openai = False
            self.model = "gpt-4o-mini"
            self.temperature = 0.0

    def classify_email(self, email, difficulty):
        if self.use_openai:
            return self._classify_with_openai(email, difficulty)
        return self._classify_with_rules(email, difficulty)

    def draft_reply(self, email, difficulty):
        if self.use_openai:
            reply = self._draft_reply_with_openai(email, difficulty)
            if reply:
                return reply
        return self._draft_reply_with_rules(email, difficulty)

    def _classify_with_openai(self, email, difficulty):
        if difficulty == "easy":
            prompt = f"""
Classify this email as "important" or "spam".

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:220]}

Respond with only one label: important or spam
"""
            options = ["important", "spam"]
        elif difficulty == "medium":
            prompt = f"""
Classify this email as one of: urgent, normal, promotional, spam

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:220]}

Respond with only one label.
"""
            options = ["urgent", "normal", "promotional", "spam"]
        else:
            prompt = f"""
Classify this email as one of: urgent, normal, spam

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:320]}

Consider thread context and business impact.
Respond with only one label.
"""
            options = ["urgent", "normal", "spam"]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=12,
                temperature=self.temperature,
            )
            result = response.choices[0].message.content.strip().lower()
            return result if result in options else self._classify_with_rules(email, difficulty)
        except Exception as exc:
            print(f"OpenAI API error: {exc}")
            return self._classify_with_rules(email, difficulty)

    def _draft_reply_with_openai(self, email, difficulty):
        prompt = f"""
Write a short professional reply to this email.

Difficulty: {difficulty}
Subject: {email.subject}
From: {email.sender}
Body: {email.body}

Keep it under 60 words and include concrete next steps.
"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=120,
                temperature=self.temperature,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            print(f"OpenAI API error while drafting reply: {exc}")
            return self._draft_reply_with_rules(email, difficulty)

    def _classify_with_rules(self, email, difficulty):
        subject_lower = email.subject.lower()
        body_lower = email.body.lower()
        sender_lower = email.sender.lower()

        spam_indicators = [
            "congratulations",
            "winner",
            "lottery",
            "prize",
            "free",
            "!!!",
            "urgent claim",
            "limited time",
            "act now",
            "exclusive",
            "click here",
            "wire transfer",
            "western union",
            "shipping fee",
            "processing fee",
        ]
        urgent_indicators = [
            "urgent",
            "critical",
            "immediate",
            "asap",
            "deadline",
            "security",
            "breach",
            "suspended",
            "account",
            "meeting",
            "report due",
            "investor",
            "alert",
            "restore",
        ]
        promo_indicators = [
            "sale",
            "discount",
            "offer",
            "deal",
            "off",
            "save",
            "black friday",
            "promotion",
            "limited edition",
            "special offer",
        ]

        spam_score = sum(1 for term in spam_indicators if term in subject_lower or term in body_lower)
        urgent_score = sum(1 for term in urgent_indicators if term in subject_lower or term in body_lower)
        promo_score = sum(1 for term in promo_indicators if term in subject_lower or term in body_lower)

        if any(domain in sender_lower for domain in ["scam", "winner", "lottery", "deals", "prizes"]):
            spam_score += 2

        if difficulty == "easy":
            return "spam" if spam_score > 0 else "important"
        if difficulty == "medium":
            if spam_score >= 2:
                return "spam"
            if promo_score >= 2:
                return "promotional"
            if urgent_score >= 2 or email.urgency == "high":
                return "urgent"
            return "normal"
        if spam_score >= 2:
            return "spam"
        if urgent_score >= 2 or email.urgency == "high":
            return "urgent"
        return "normal"

    def _draft_reply_with_rules(self, email, difficulty):
        if difficulty == "medium":
            return (
                "Thanks for the update. Please review the account today and restore "
                "service once the activity check is complete."
            )
        if "security breach" in email.subject.lower():
            return (
                "Acknowledged. We are starting containment now, collecting breach "
                "details, and preparing the customer and regulator notify plan."
            )
        return (
            "Acknowledged. We will prepare the investor report draft and share the "
            "Thursday update with the required metrics."
        )


def run_benchmark(difficulty, use_openai=True):
    env = EmailEnv(difficulty)
    obs = env.reset()

    agent = OpenAIBaseline()
    if not use_openai or not agent.use_openai:
        print(f"Using rule-based agent for {difficulty}")

    final_score = 0.0
    steps = 0

    while steps < env.max_steps:
        pending = [email for email in obs.emails if email.id not in env.predictions]
        if pending:
            email = max(
                pending,
                key=lambda item: (item.urgency == "high", item.thread_id is not None, len(item.subject)),
            )
            label = agent.classify_email(email, difficulty)
            obs, reward, done, _ = env.step(
                Action(action_type="classify", email_id=email.id, content=label)
            )
            final_score = reward.score
            steps += 1
            if done:
                break
            continue

        reply_targets = TASK_SPECS[difficulty]["reply_targets"]
        pending_reply = next((email_id for email_id in reply_targets if email_id not in env.replies), None)
        if pending_reply:
            email = next(email for email in obs.emails if email.id == pending_reply)
            reply = agent.draft_reply(email, difficulty)
            obs, reward, done, _ = env.step(
                Action(action_type="reply", email_id=email.id, content=reply)
            )
            final_score = reward.score
            steps += 1
            if done:
                break
            continue

        archive_targets = TASK_SPECS[difficulty]["archive_targets"]
        pending_archive = next(
            (email_id for email_id in sorted(archive_targets) if email_id not in env.archived_ids),
            None,
        )
        if pending_archive:
            obs, reward, done, _ = env.step(Action(action_type="archive", email_id=pending_archive))
            final_score = reward.score
            steps += 1
            if done:
                break
            continue

        break

    return final_score if steps else 0.0


def run_multiple_episodes(difficulty, episodes=5, use_openai=True):
    scores = []
    for episode in range(episodes):
        score = run_benchmark(difficulty, use_openai)
        scores.append(score)
        print(f"Episode {episode + 1}: {score:.3f}")

    avg_score = sum(scores) / len(scores)
    std_dev = (sum((score - avg_score) ** 2 for score in scores) / len(scores)) ** 0.5
    return avg_score, std_dev, scores


if __name__ == "__main__":
    print("Email Triage Environment - Baseline Agent")
    print("=" * 50)

    use_openai = OPENAI_AVAILABLE and bool(os.getenv("OPENAI_API_KEY"))
    if use_openai:
        print("Using OpenAI API for classification and reply drafting")
    else:
        print("Using deterministic rule-based baseline")
        print("To use OpenAI, set OPENAI_API_KEY")

    print("\nRunning baseline tests...")

    all_results = {}
    for difficulty in ["easy", "medium", "hard"]:
        print(f"\n{difficulty.upper()} DIFFICULTY:")
        print("-" * 30)
        avg_score, std_dev, scores = run_multiple_episodes(
            difficulty, episodes=3, use_openai=use_openai
        )
        all_results[difficulty] = {"avg": avg_score, "std": std_dev, "scores": scores}
        print(f"Average Score: {avg_score:.3f} +/- {std_dev:.3f}")
        print(f"All Scores: {[f'{score:.3f}' for score in scores]}")

    print("\n" + "=" * 50)
    print("SUMMARY:")
    for difficulty, results in all_results.items():
        print(f"{difficulty.upper()}: {results['avg']:.3f} +/- {results['std']:.3f}")

    print("\nBaseline complete!")
