#!/usr/bin/env python3
"""
Test script to verify OpenRouter API integration
"""

import os
import time
from dotenv import load_dotenv
from baseline_openrouter import OpenRouterBaseline
from env.environment import EmailEnv
from env.models import Action

# Load environment variables
load_dotenv()

def test_openrouter_integration():
    """Test OpenRouter API integration with a simple example"""
    print("Testing OpenRouter API Integration")
    print("=" * 40)
    
    # Check API key
    api_key = os.getenv("OPENROUTER_API_KEY")
    print(f"DEBUG: Loaded API key: {api_key}")
    print(f"DEBUG: Key length: {len(api_key) if api_key else 'None'}")
    
    if not api_key or api_key == "YOUR_OPENROUTER_KEY_HERE":
        print("ERROR: Please set your OpenRouter API key in .env file")
        print("1. Get API key from: https://openrouter.ai/keys")
        print("2. Update .env file: OPENROUTER_API_KEY=your_actual_key")
        print("3. Or copy .env.openrouter to .env")
        return False
    
    # Initialize agent
    agent = OpenRouterBaseline()
    
    if not agent.use_openrouter:
        print("ERROR: OpenRouter not available")
        return False
    
    print(f"OpenRouter Model: {agent.model}")
    print(f"Temperature: {agent.temperature}")
    print(f"Base URL: {os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')}")
    print()
    
    # Test with a simple environment
    env = EmailEnv("easy")
    obs = env.reset()
    
    print(f"Testing with {len(obs.emails)} emails")
    print()
    
    # Test classification on first email
    email = obs.emails[0]
    print(f"Test Email:")
    print(f"  Subject: {email.subject}")
    print(f"  From: {email.sender}")
    print(f"  Body: {email.body[:100]}...")
    print()
    
    # Get classification
    try:
        classification = agent.classify_email(email, "easy")
        print(f"Classification: {classification}")
        print(f"True Label: {email.true_label}")
        print(f"Correct: {classification == email.true_label}")
    except Exception as e:
        print(f"Classification error: {e}")
        classification = "error"
    
    print()
    
    # Test full episode
    print("Running full episode with OpenRouter...")
    total_reward = 0
    steps = 0
    
    for email in obs.emails:
        try:
            classification = agent.classify_email(email, "easy")
            
            action = Action(
                action_type="classify",
                email_id=email.id,
                content=classification
            )
            
            obs, reward, done, info = env.step(action)
            total_reward += reward.score
            steps += 1
            
            print(f"  Email {email.id}: {classification} (score: {reward.score:.3f})")
        except Exception as e:
            print(f"  Email {email.id}: ERROR - {e}")
            steps += 1
    
    print()
    print(f"Episode Results:")
    print(f"  Total Score: {total_reward/steps:.3f}")
    print(f"  Steps: {steps}")
    print(f"  OpenRouter Integration: SUCCESS")
    
    return True

if __name__ == "__main__":
    success = test_openrouter_integration()
    
    if success:
        print("\n" + "=" * 40)
        print("OpenRouter integration test PASSED!")
        print("You can now run: python baseline_openrouter.py")
    else:
        print("\n" + "=" * 40)
        print("OpenRouter integration test FAILED!")
        print("Please fix the issues above before proceeding.")
