import os
import sys

import streamlit as st

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from baseline import OpenAIBaseline
    from env.environment import EmailEnv
    from env.models import Action
    from env.task_config import TASK_SPECS

    IMPORTS_WORKING = True
except ImportError as exc:
    st.error(f"Import Error: {exc}")
    st.error("This suggests the package installation failed in Docker.")
    st.code(sys.path)
    IMPORTS_WORKING = False


def run_demo_episode(difficulty: str):
    env = EmailEnv(difficulty)
    obs = env.reset()
    agent = OpenAIBaseline()

    actions_taken = []
    final_reward = None

    while env.state()["current_step"] < env.max_steps:
        unclassified = [email for email in obs.emails if email.id not in env.predictions]
        if unclassified:
            email = max(
                unclassified,
                key=lambda item: (item.urgency == "high", item.thread_id is not None, len(item.subject)),
            )
            label = agent.classify_email(email, difficulty)
            obs, reward, done, _ = env.step(
                Action(action_type="classify", email_id=email.id, content=label)
            )
            actions_taken.append(f"Classified {email.id} as {label}")
            final_reward = reward
            if done:
                break
            continue

        reply_targets = TASK_SPECS[difficulty]["reply_targets"]
        pending_reply = next(
            (email_id for email_id in reply_targets if email_id not in env.replies),
            None,
        )
        if pending_reply:
            email = next(email for email in obs.emails if email.id == pending_reply)
            reply = agent.draft_reply(email, difficulty)
            obs, reward, done, _ = env.step(
                Action(action_type="reply", email_id=email.id, content=reply)
            )
            actions_taken.append(f"Replied to {email.id}")
            final_reward = reward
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
            actions_taken.append(f"Archived {pending_archive}")
            final_reward = reward
            if done:
                break
            continue

        break

    return env, obs, final_reward, actions_taken


if IMPORTS_WORKING:
    st.set_page_config(
        page_title="Email Triage Environment",
        page_icon=":email:",
        layout="wide",
    )

    st.title("Email Triage Environment")
    st.markdown("A real-world OpenEnv environment for email classification and inbox triage")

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
    st.sidebar.markdown(f"**Task Goal:** {TASK_SPECS[difficulty]['objective']}")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Environment Simulation")

        if st.button("Run Environment", type="primary"):
            with st.spinner("Running environment simulation..."):
                try:
                    env, obs, final_reward, actions_taken = run_demo_episode(difficulty)
                    state = env.state()

                    st.subheader(f"Initial Emails ({difficulty.title()} Difficulty)")
                    st.dataframe(
                        [
                            {
                                "ID": email.id,
                                "Subject": email.subject,
                                "From": email.sender,
                                "Urgency": email.urgency or "N/A",
                                "Thread": email.thread_id or "N/A",
                            }
                            for email in obs.emails
                        ],
                        use_container_width=True,
                    )

                    st.success("Simulation Complete!")

                    metric_col1, metric_col2, metric_col3 = st.columns(3)
                    with metric_col1:
                        st.metric("Final Score", f"{(final_reward.score if final_reward else 0.0):.3f}")
                    with metric_col2:
                        st.metric("Actions Taken", state["current_step"])
                    with metric_col3:
                        st.metric("Emails Processed", len(state["predictions"]))

                    if final_reward and final_reward.breakdown:
                        st.subheader("Reward Breakdown")
                        st.dataframe(
                            [
                                {"Component": key.title(), "Score": f"{value:.3f}"}
                                for key, value in final_reward.breakdown.items()
                            ],
                            use_container_width=True,
                        )

                    st.subheader("Action History")
                    for index, action in enumerate(actions_taken, 1):
                        st.write(f"{index}. {action}")

                    st.subheader("Final Environment State")
                    state_col1, state_col2 = st.columns(2)

                    with state_col1:
                        st.write("**Predictions**")
                        for email_id, prediction in state["predictions"].items():
                            st.write(f"- {email_id}: {prediction}")
                        if state["archived_ids"]:
                            st.write("**Archived**")
                            for email_id in state["archived_ids"]:
                                st.write(f"- {email_id}")

                    with state_col2:
                        st.write("**Environment Info**")
                        st.write(f"- Current Step: {state['current_step']}")
                        st.write(f"- Max Steps: {state['max_steps']}")
                        st.write(f"- Difficulty: {state['difficulty']}")
                        if state["replies"]:
                            st.write("**Replies Sent**")
                            for email_id in state["replies"]:
                                st.write(f"- {email_id}")

                    if final_reward:
                        st.info(f"**Feedback:** {final_reward.feedback}")

                except Exception as exc:
                    st.error(f"Error running environment: {exc}")
                    st.exception(exc)

    with col2:
        st.header("Environment Information")

        task_info = {
            "easy": {
                "title": "Easy Difficulty",
                "description": "Binary inbox sorting with no reply or archive requirements.",
                "categories": ["important", "spam"],
                "email_count": "5 per episode",
                "success_threshold": "0.80",
            },
            "medium": {
                "title": "Medium Difficulty",
                "description": "Classification plus one urgent reply and promotional/spam archiving.",
                "categories": ["urgent", "normal", "promotional", "spam"],
                "email_count": "6 per episode",
                "success_threshold": "0.75",
            },
            "hard": {
                "title": "Hard Difficulty",
                "description": "Thread-aware executive triage with multiple urgent replies and spam removal.",
                "categories": ["urgent", "normal", "spam"],
                "email_count": "8 per episode",
                "success_threshold": "0.80",
            },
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

        st.markdown("---")
        st.subheader("Reward System")
        for item in [
            "**Task Score (55%)**",
            "- Difficulty-specific grader output",
            "**Classification (20%)**",
            "- Partial credit for correct labels so far",
            "**Progress (15%)**",
            "- Earlier correct actions receive more reward",
            "**Completion (10%) / Penalties**",
            "- Finishing required replies and archives raises score",
            "- Invalid or repeated actions reduce score",
        ]:
            if item.startswith("**"):
                st.markdown(item)
            else:
                st.write(item)

        st.markdown("---")
        st.subheader("Baseline Performance")
        baseline_scores = {
            "easy": "0.985 +/- 0.000",
            "medium": "0.872 +/- 0.000",
            "hard": "0.946 +/- 0.000",
        }
        st.metric(f"{difficulty.title()} Baseline", baseline_scores[difficulty])
        st.write("*Baseline uses deterministic heuristics with optional OpenAI assistance.*")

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
