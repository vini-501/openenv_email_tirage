import os
import random
from dotenv import load_dotenv
from env.environment import EmailEnv
from env.models import Action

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
            self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.1"))
        else:
            self.use_openai = False
            self.model = "gpt-4o-mini"
            self.temperature = 0.1
    
    def classify_email(self, email, difficulty):
        if self.use_openai:
            return self._classify_with_openai(email, difficulty)
        else:
            return self._classify_with_rules(email, difficulty)
    
    def _classify_with_openai(self, email, difficulty):
        if difficulty == "easy":
            prompt = f"""
Classify this email as "important" or "spam":

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:200]}...

Respond with only: important or spam
"""
            options = ["important", "spam"]
        elif difficulty == "medium":
            prompt = f"""
Classify this email as one of: urgent, normal, promotional, or spam

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:200]}...

Respond with only one word: urgent, normal, promotional, or spam
"""
            options = ["urgent", "normal", "promotional", "spam"]
        else:  # hard
            prompt = f"""
Classify this email as one of: urgent, normal, or spam

Subject: {email.subject}
From: {email.sender}
Body: {email.body[:300]}...

Consider thread context, urgency, and business importance.
Respond with only one word: urgent, normal, or spam
"""
            options = ["urgent", "normal", "spam"]
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=self.temperature
            )
            
            result = response.choices[0].message.content.strip().lower()
            return result if result in options else random.choice(options)
            
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._classify_with_rules(email, difficulty)
    
    def _classify_with_rules(self, email, difficulty):
        subject_lower = email.subject.lower()
        body_lower = email.body.lower()
        sender_lower = email.sender.lower()
        
        # Spam indicators
        spam_indicators = [
            "congratulations", "winner", "lottery", "prize", "free", "!!!", "urgent claim",
            "limited time", "act now", "don't miss", "exclusive", "click here", "wire transfer",
            "western union", "shipping fee", "processing fee"
        ]
        
        # Important/urgent indicators
        urgent_indicators = [
            "urgent", "critical", "immediate", "asap", "deadline", "security", "breach",
            "suspended", "account", "meeting", "report due", "investor", "alert"
        ]
        
        # Promotional indicators
        promo_indicators = [
            "sale", "discount", "offer", "deal", "off", "save", "black friday", "promotion",
            "limited edition", "special offer"
        ]
        
        # Count indicators
        spam_score = sum(1 for indicator in spam_indicators if indicator in subject_lower or indicator in body_lower)
        urgent_score = sum(1 for indicator in urgent_indicators if indicator in subject_lower or indicator in body_lower)
        promo_score = sum(1 for indicator in promo_indicators if indicator in subject_lower or indicator in body_lower)
        
        # Check sender domain
        if any(domain in sender_lower for domain in ["scam", "spam", "winner", "lottery", "deals"]):
            spam_score += 2
        
        if difficulty == "easy":
            if urgent_score > 0:
                return "important"
            elif spam_score > 0:
                return "spam"
            else:
                return "important"  # Default to important for easy
                
        elif difficulty == "medium":
            if urgent_score >= 2:
                return "urgent"
            elif spam_score >= 2:
                return "spam"
            elif promo_score >= 2:
                return "promotional"
            else:
                return "normal"
                
        else:  # hard
            if urgent_score >= 2:
                return "urgent"
            elif spam_score >= 2:
                return "spam"
            else:
                return "normal"


def run_benchmark(difficulty, use_openai=True):
    env = EmailEnv(difficulty)
    obs = env.reset()
    
    agent = OpenAIBaseline()
    if not use_openai or not agent.use_openai:
        print(f"Using rule-based agent for {difficulty}")
    
    total_reward = 0
    steps = 0
    
    while not steps >= env.max_steps:
        # Classify all unclassified emails
        unclassified_emails = [e for e in obs.emails if e.id not in env.predictions]
        
        if not unclassified_emails:
            break
            
        # Pick the most urgent unclassified email
        email = max(unclassified_emails, key=lambda e: (
            e.urgency == "high", e.urgency == "medium", len(e.subject)
        ))
        
        # Get classification from agent
        classification = agent.classify_email(email, difficulty)
        
        action = Action(
            action_type="classify",
            email_id=email.id,
            content=classification
        )
        
        obs, reward, done, info = env.step(action)
        total_reward += reward.score
        steps += 1
        
        if done:
            break
    
    return total_reward / max(1, steps)


def run_multiple_episodes(difficulty, episodes=5, use_openai=True):
    scores = []
    for episode in range(episodes):
        score = run_benchmark(difficulty, use_openai)
        scores.append(score)
        print(f"Episode {episode + 1}: {score:.3f}")
    
    avg_score = sum(scores) / len(scores)
    std_dev = (sum((s - avg_score) ** 2 for s in scores) / len(scores)) ** 0.5
    
    return avg_score, std_dev, scores


if __name__ == "__main__":
    print("Email Triage Environment - Baseline Agent")
    print("=" * 50)
    
    use_openai = OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY")
    
    if use_openai:
        print("Using OpenAI API for classification")
    else:
        print("Using rule-based classification")
        print("To use OpenAI, set OPENAI_API_KEY environment variable")
    
    print("\nRunning baseline tests...")
    
    all_results = {}
    for difficulty in ["easy", "medium", "hard"]:
        print(f"\n{difficulty.upper()} DIFFICULTY:")
        print("-" * 30)
        
        avg_score, std_dev, scores = run_multiple_episodes(difficulty, episodes=3, use_openai=use_openai)
        
        all_results[difficulty] = {
            "avg": avg_score,
            "std": std_dev,
            "scores": scores
        }
        
        print(f"Average Score: {avg_score:.3f} ± {std_dev:.3f}")
        print(f"All Scores: {[f'{s:.3f}' for s in scores]}")
    
    print("\n" + "=" * 50)
    print("SUMMARY:")
    for difficulty, results in all_results.items():
        print(f"{difficulty.upper()}: {results['avg']:.3f} ± {results['std']:.3f}")
    
    print("\nBaseline complete!")