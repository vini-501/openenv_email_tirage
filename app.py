import streamlit as st
import os
import sys

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Try to import modules with detailed error handling
try:
    from env.environment import EmailEnv
    from env.models import Action
    from baseline import OpenAIBaseline
    IMPORTS_WORKING = True
except ImportError as e:
    st.error(f"Import Error: {e}")
    st.error("This suggests the package installation failed in Docker.")
    st.error("Current Python path:")
    st.code(sys.path)
    st.error("Current working directory:")
    st.code(os.getcwd())
    st.error("Files in current directory:")
    try:
        import os
        files = os.listdir('.')
        for file in files:
            st.write(f"- {file}")
    except:
        st.write("Cannot list files")
    IMPORTS_WORKING = False

# Only proceed if imports work
if IMPORTS_WORKING:
    st.set_page_config(
        page_title="Email Triage Environment",
        page_icon=":email:",
        layout="wide"
    )

    st.title("Email Triage Environment")
    st.markdown("A real-world OpenEnv environment for email classification and prioritization")

    # Sidebar for configuration
    st.sidebar.header("Configuration")
    difficulty = st.sidebar.selectbox("Select Difficulty", ["easy", "medium", "hard"])
    use_openai = st.sidebar.checkbox("Use OpenAI API", value=False)

    if use_openai:
        api_key = st.sidebar.text_input("OpenAI API Key", type="password")
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Environment Info")
    st.sidebar.markdown(f"**Current Difficulty:** {difficulty.title()}")
    st.sidebar.markdown(f"**OpenAI Available:** {'Yes' if use_openai and api_key else 'No'}")

    # Main content
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Environment Simulation")
        
        if st.button("Run Environment", type="primary"):
            with st.spinner("Running environment simulation..."):
                try:
                    # Initialize environment
                    env = EmailEnv(difficulty)
                    obs = env.reset()
                    
                    # Display initial emails
                    st.subheader(f"Initial Emails ({difficulty.title()} Difficulty)")
                    
                    email_data = []
                    for email in obs.emails:
                        email_data.append({
                            "ID": email.id,
                            "Subject": email.subject,
                            "From": email.sender,
                            "Urgency": email.urgency or "N/A",
                            "Thread": email.thread_id or "N/A"
                        })
                    
                    st.dataframe(email_data, use_container_width=True)
                    
                    # Run baseline agent
                    st.subheader("Baseline Agent Performance")
                    agent = OpenAIBaseline()
                    
                    total_reward = 0
                    steps = 0
                    actions_taken = []
                    
                    while steps < env.max_steps:
                        unclassified_emails = [e for e in obs.emails if e.id not in env.predictions]
                        
                        if not unclassified_emails:
                            break
                        
                        # Select email to classify
                        email = max(unclassified_emails, key=lambda e: (
                            e.urgency == "high", e.urgency == "medium", len(e.subject)
                        ))
                        
                        # Get classification
                        classification = agent.classify_email(email, difficulty)
                        
                        action = Action(
                            action_type="classify",
                            email_id=email.id,
                            content=classification
                        )
                        
                        obs, reward, done, info = env.step(action)
                        actions_taken.append(f"Classified {email.id} as {classification}")
                        
                        total_reward += reward.score
                        steps += 1
                        
                        if done:
                            break
                    
                    # Display results
                    st.success(f"Simulation Complete!")
                    
                    col_result1, col_result2, col_result3 = st.columns(3)
                    
                    with col_result1:
                        st.metric("Final Score", f"{total_reward/max(1, steps):.3f}")
                    
                    with col_result2:
                        st.metric("Actions Taken", steps)
                    
                    with col_result3:
                        st.metric("Emails Processed", len(env.predictions))
                    
                    # Show action history
                    st.subheader("Action History")
                    for i, action in enumerate(actions_taken, 1):
                        st.write(f"{i}. {action}")
                    
                    # Show final state
                    st.subheader("Final Environment State")
                    state = env.state()
                    
                    col_state1, col_state2 = st.columns(2)
                    
                    with col_state1:
                        st.write("**Predictions:**")
                        for email_id, prediction in state["predictions"].items():
                            st.write(f"- {email_id}: {prediction}")
                    
                    with col_state2:
                        st.write("**Environment Info:**")
                        st.write(f"- Current Step: {state['current_step']}")
                        st.write(f"- Max Steps: {state['max_steps']}")
                        st.write(f"- Difficulty: {state['difficulty']}")
                    
                    # Show feedback
                    if hasattr(reward, 'feedback'):
                        st.info(f"**Feedback:** {reward.feedback}")
                        
                except Exception as e:
                    st.error(f"Error running environment: {str(e)}")
                    st.exception(e)

    with col2:
        st.header("Environment Information")
        
        # Task descriptions
        task_info = {
            "easy": {
                "title": "Easy Difficulty",
                "description": "Binary classification of important vs spam emails",
                "categories": ["important", "spam"],
                "email_count": "5 per episode",
                "success_threshold": "80% accuracy"
            },
            "medium": {
                "title": "Medium Difficulty", 
                "description": "Multi-class classification with prioritization",
                "categories": ["urgent", "normal", "promotional", "spam"],
                "email_count": "6 per episode (including threads)",
                "success_threshold": "70% accuracy + efficiency"
            },
            "hard": {
                "title": "Hard Difficulty",
                "description": "Complex thread analysis and response coordination",
                "categories": ["urgent", "normal", "spam"],
                "email_count": "8 per episode (multiple threads)",
                "success_threshold": "75% accuracy + response quality"
            }
        }
        
        info = task_info[difficulty]
        
        st.subheader(info["title"])
        st.write(info["description"])
        
        st.write("**Classification Categories:**")
        for category in info["categories"]:
            st.write(f"- `{category}`")
        
        st.write("**Task Details:**")
        st.write(f"- Email Count: {info['email_count']}")
        st.write(f"- Success Threshold: {info['success_threshold']}")
        
        # Reward system info
        st.markdown("---")
        st.subheader("Reward System")
        
        reward_info = [
            "**Classification Accuracy (60%)**",
            "- Correct categorization of emails",
            "- Partial credit for partial correctness",
            "",
            "**Efficiency Bonus (20%)**", 
            "- Rewards using optimal number of actions",
            "- Penalizes excessive or redundant actions",
            "",
            "**Progress Bonus (20%)**",
            "- Early correct predictions get higher rewards",
            "- Encourages quick, accurate decisions"
        ]
        
        for item in reward_info:
            if item.startswith("**"):
                st.markdown(item)
            else:
                st.write(item)
        
        # Baseline performance
        st.markdown("---")
        st.subheader("Baseline Performance")
        
        baseline_scores = {
            "easy": "0.67 ± 0.05",
            "medium": "0.45 ± 0.08", 
            "hard": "0.32 ± 0.10"
        }
        
        st.metric(f"{difficulty.title()} Baseline", baseline_scores[difficulty])
        
        st.write("*Baseline uses rule-based classification with optional OpenAI enhancement*")
        
        st.write("**Improving Performance**")
        tips = [
            "1. **Better Context Understanding**: Analyze email threads and sender relationships",
            "2. **Advanced Classification**: Use ML models trained on business email data",
            "3. **Strategic Prioritization**: Handle urgent emails first for efficiency bonus",
            "4. **Response Generation**: Generate appropriate responses for hard tasks"
        ]
        
        for tip in tips:
            st.write(tip)

    # Footer
    st.markdown("---")
    st.markdown(
        """
        **Email Triage Environment** - A production-ready OpenEnv environment  
        Built with real-world email simulation and progressive difficulty scaling
        """
    )
else:
    st.error("Cannot proceed without proper module imports. Please fix the Docker build issue.")
    st.stop()
