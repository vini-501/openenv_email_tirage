#!/usr/bin/env python3
"""
Test script to verify OpenAI API integration
"""

import os
from dotenv import load_dotenv
from baseline import OpenAIBaseline
from env.environment import EmailEnv
from env.models import Action

# Load environment variables
load_dotenv()

def test_openai_integration():
    """Test OpenAI API integration with a simple example"""
    print("Testing OpenAI API Integration")
    print("=" * 40)
    
    # Check API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("ERROR: Please set your OpenAI API key in .env file")
        print("1. Get API key from: https://platform.openai.com/api-keys")
        print("2. Update .env file: OPENAI_API_KEY=your_actual_key")
        return False
    
    # Initialize agent
    agent = OpenAIBaseline()
    if not agent.use_openai:
        print("ERROR: OpenAI not available")
        return False
    
    print(f"OpenAI Model: {agent.model}")
    print(f"Temperature: {agent.temperature}")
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
    classification = agent.classify_email(email, "easy")
    print(f"Classification: {classification}")
    print(f"True Label: {email.true_label}")
    print(f"Correct: {classification == email.true_label}")
    print()
    
    # Test full episode
    print("Running full episode with OpenAI...")
    total_reward = 0
    steps = 0
    
    for email in obs.emails:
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
    
    print()
    print(f"Episode Results:")
    print(f"  Total Score: {total_reward/steps:.3f}")
    print(f"  Steps: {steps}")
    print(f"  OpenAI Integration: SUCCESS")
    
    return True

if __name__ == "__main__":
    success = test_openai_integration()
    
    if success:
        print("\n" + "=" * 40)
        print("OpenAI integration test PASSED!")
        print("You can now run: python baseline.py")
    else:
        print("\n" + "=" * 40)
        print("OpenAI integration test FAILED!")
        print("Please fix the issues above before proceeding.")
