import os
import random
import time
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


class OpenRouterBaseline:
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if OPENAI_AVAILABLE and api_key and api_key != "YOUR_OPENROUTER_KEY_HERE":
            self.client = OpenAI(
                base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                api_key=api_key
            )
            self.use_openrouter = True
            self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-120b:free")
            self.temperature = float(os.getenv("OPENROUTER_TEMPERATURE", "0.1"))
        else:
            self.use_openrouter = False
            self.model = "openai/gpt-oss-120b:free"
            self.temperature = 0.1
    
    def classify_email(self, email, difficulty):
        if self.use_openrouter:
            return self._classify_with_openrouter(email, difficulty)
        else:
            return self._classify_with_rules(email, difficulty)
    
    def _classify_with_openrouter(self, email, difficulty):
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
            
            # Handle different response formats from OpenRouter
            if hasattr(response.choices[0].message, 'content'):
                content = response.choices[0].message.content
            elif hasattr(response.choices[0].message, 'text'):
                content = response.choices[0].message.text
            else:
                print(f"Unexpected response format: {response.choices[0].message}")
                return random.choice(options)
            
            # Ensure content is a string before stripping
            if content is None:
                return random.choice(options)
                
            result = str(content).strip().lower()
            return result if result in options else random.choice(options)
            
        except Exception as e:
            error_msg = str(e)
            print(f"OpenRouter API error: {error_msg}")
            
            # Check for rate limiting
            if "rate-limited" in error_msg.lower() or "429" in error_msg:
                print("Rate limited. Waiting 5 seconds before retry...")
                time.sleep(5)
                return self._classify_with_rules(email, difficulty)
            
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


def run_benchmark(difficulty, use_openrouter=True):
    env = EmailEnv(difficulty)
    obs = env.reset()
    
    agent = OpenRouterBaseline()
    if not use_openrouter or not agent.use_openrouter:
        print(f"Using rule-based agent for {difficulty}")
    
    total_reward = 0
    steps = 0
    
    while not steps >= env.max_steps:
        # Classify all unclassified emails
        unclassified_emails = [e for e in obs.emails if e.id not in env.predictions]
        
        if not unclassified_emails:
            break
            
        # Pick most urgent unclassified email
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


def run_multiple_episodes(difficulty, episodes=5, use_openrouter=True):
    scores = []
    for episode in range(episodes):
        score = run_benchmark(difficulty, use_openrouter)
        scores.append(score)
        print(f"Episode {episode + 1}: {score:.3f}")
    
    avg_score = sum(scores) / len(scores)
    std_dev = (sum((s - avg_score) ** 2 for s in scores) / len(scores)) ** 0.5
    
    return avg_score, std_dev, scores


if __name__ == "__main__":
    print("Email Triage Environment - OpenRouter Baseline Agent")
    print("=" * 50)
    
    use_openrouter = OPENAI_AVAILABLE and os.getenv("OPENROUTER_API_KEY")
    
    if use_openrouter:
        print("Using OpenRouter API for classification")
        print(f"Model: {os.getenv('OPENROUTER_MODEL', 'stepfun/step-3.5-flash:free')}")
    else:
        print("Using rule-based classification")
        print("To use OpenRouter, set OPENROUTER_API_KEY environment variable")
    
    print("\nRunning baseline tests...")
    
    all_results = {}
    for difficulty in ["easy", "medium", "hard"]:
        print(f"\n{difficulty.upper()} DIFFICULTY:")
        print("-" * 30)
        
        avg_score, std_dev, scores = run_multiple_episodes(difficulty, episodes=3, use_openrouter=use_openrouter)
        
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
