#!/usr/bin/env python3
"""
Validation script for Email Triage Environment.
Tests all components and OpenEnv compliance.
"""

import subprocess
import sys
import traceback
from pathlib import Path
import re

from env.environment import EmailEnv
from env.models import Action, Email, Observation, Reward
from env.task_config import TASK_SPECS


def test_models():
    print("Testing Pydantic models...")

    email = Email(
        id="test1",
        subject="Test Subject",
        body="Test body",
        sender="test@example.com",
        recipient="user@example.com",
        timestamp="2024-01-15T10:00:00",
        true_label="important",
    )
    assert email.id == "test1"
    assert email.true_label == "important"
    print("  Email model: OK")

    action = Action(action_type="classify", email_id="test1", content="important")
    assert action.action_type == "classify"
    print("  Action model: OK")

    reward = Reward(
        score=0.8,
        feedback="Good performance",
        breakdown={"classification": 0.9, "progress": 0.7},
    )
    assert reward.score == 0.8
    print("  Reward model: OK")
    print("All models: OK")


def test_environment_api():
    print("Testing environment API...")

    env = EmailEnv("easy")
    assert env.difficulty == "easy"
    print("  Initialization: OK")

    obs = env.reset()
    assert isinstance(obs, Observation)
    assert len(obs.emails) > 0
    assert obs.current_step == 0
    assert obs.difficulty == "easy"
    assert obs.task_goal
    assert obs.allowed_labels == TASK_SPECS["easy"]["allowed_labels"]
    print("  Reset: OK")

    action = Action(action_type="classify", email_id=obs.emails[0].id, content="important")
    obs_new, reward, done, info = env.step(action)
    assert isinstance(obs_new, Observation)
    assert isinstance(reward, Reward)
    assert isinstance(done, bool)
    assert isinstance(info, dict)
    assert 0 <= reward.score <= 1
    print("  Step: OK")

    state = env.state()
    assert isinstance(state, dict)
    assert "emails" in state
    assert "history" in state
    assert "predictions" in state
    assert "current_step" in state
    assert "task_goal" in state
    assert "missing_requirements" in state
    print("  State: OK")
    print("Environment API: OK")


def test_difficulties():
    print("Testing difficulty levels...")

    expected_counts = {"easy": 5, "medium": 6, "hard": 8}
    for difficulty in ["easy", "medium", "hard"]:
        env = EmailEnv(difficulty)
        obs = env.reset()
        assert len(obs.emails) == expected_counts[difficulty], f"Wrong email count for {difficulty}"
        for email in env.emails:
            assert email.id
            assert email.subject
            assert email.body
            assert email.sender
            assert email.recipient
            assert email.true_label
        print(f"  {difficulty.title()}: OK")

    print("All difficulties: OK")


def test_reward_system():
    print("Testing reward system...")

    env = EmailEnv("hard")
    obs = env.reset()
    final_reward = None

    for email in env.emails:
        obs, reward, done, _ = env.step(
            Action(action_type="classify", email_id=email.id, content=email.true_label)
        )
        final_reward = reward

    obs, reward, done, _ = env.step(
        Action(
            action_type="reply",
            email_id="1",
            content="Acknowledged. We will prepare the investor report draft by Thursday.",
        )
    )
    final_reward = reward

    obs, reward, done, _ = env.step(
        Action(
            action_type="reply",
            email_id="4",
            content="Acknowledged. We are starting containment and preparing the notify steps now.",
        )
    )
    final_reward = reward

    obs, reward, done, _ = env.step(Action(action_type="archive", email_id="6"))
    final_reward = reward

    assert final_reward is not None
    assert final_reward.breakdown
    assert "task" in final_reward.breakdown
    assert "classification" in final_reward.breakdown
    assert "progress" in final_reward.breakdown
    assert "completion" in final_reward.breakdown
    assert "penalty" in final_reward.breakdown
    assert "total" in final_reward.breakdown
    assert final_reward.score > 0.8, f"Low reward for strong play: {final_reward.score}"
    print(f"  Strong-play final reward: {final_reward.score:.3f}")
    print("Reward system: OK")


def test_graders():
    print("Testing graders...")

    from env.graders.grader_easy import grade_easy
    from env.graders.grader_hard import grade_hard
    from env.graders.grader_medium import grade_medium

    easy_score = grade_easy(
        {"1": "important", "2": "spam", "3": "important"},
        {"1": "important", "2": "spam", "3": "spam"},
    )
    assert 0 <= easy_score <= 1
    print(f"  Easy grader: {easy_score:.3f}")

    medium_score = grade_medium(
        {"1": "urgent", "2": "spam"},
        {"1": "Please review and restore access today."},
        {"2"},
        {"1": "urgent", "2": "spam"},
        {"1": ["restore", "review", "today"]},
        {"2"},
    )
    assert 0 <= medium_score <= 1
    print(f"  Medium grader: {medium_score:.3f}")

    hard_score = grade_hard(
        {"1": "urgent", "2": "spam"},
        {"1": "Acknowledged. Investor report will be ready Thursday."},
        {"2"},
        [{"action_type": "classify", "email_id": "1"}],
        {"1": "urgent", "2": "spam"},
        {"1": ["acknowledged", "investor", "thursday"]},
        {"2"},
        6,
    )
    assert 0 <= hard_score <= 1
    print(f"  Hard grader: {hard_score:.3f}")
    print("All graders: OK")


def test_baseline():
    print("Testing baseline agent...")
    try:
        from baseline import OpenAIBaseline, run_benchmark

        agent = OpenAIBaseline()
        assert agent is not None
        print("  Baseline initialization: OK")

        for difficulty in ["easy", "medium", "hard"]:
            score = run_benchmark(difficulty, use_openai=False)
            assert 0 <= score <= 1
            print(f"  Rule-based baseline ({difficulty}): {score:.3f}")

        print("Baseline agent: OK")
    except Exception as exc:
        print(f"  Baseline test failed: {exc}")
        raise


def test_openenv_config():
    print("Testing OpenEnv configuration...")
    try:
        import yaml

        with open("openenv.yaml", "r", encoding="utf-8") as handle:
            config = yaml.safe_load(handle)

        assert "name" in config
        assert "description" in config
        assert "entrypoint" in config
        assert "tasks" in config
        assert ":" in config["entrypoint"]
        print("  Configuration format: OK")
        print(f"  Environment name: {config['name']}")
        print(f"  Tasks: {config['tasks']}")
    except Exception as exc:
        print(f"  Configuration test failed: {exc}")
        raise

    print("OpenEnv configuration: OK")


def test_openenv_cli():
    print("Testing openenv CLI validator...")
    result = subprocess.run(
        ["openenv", "validate"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.stdout:
        print(result.stdout.strip())
    if result.stderr:
        print(result.stderr.strip())
    assert result.returncode == 0, "openenv validate failed"
    print("OpenEnv CLI validation: OK")


def test_server_health_and_reset():
    print("Testing server health/reset endpoints...")

    from fastapi.testclient import TestClient
    from server.app import app

    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200, f"Health failed: {health.text}"

    empty_reset = client.post("/reset")
    assert empty_reset.status_code == 200, f"Empty-body reset failed: {empty_reset.text}"

    reset = client.post("/reset", json={})
    assert reset.status_code == 200, f"Reset failed: {reset.text}"

    payload = reset.json()
    assert "observation" in payload
    assert "reward" in payload
    assert "done" in payload
    assert payload["done"] is False
    assert all("true_label" not in email for email in payload["observation"]["emails"])

    step = client.post(
        "/step",
        json={
            "action": {
                "action_type": "classify",
                "email_id": payload["observation"]["emails"][0]["id"],
                "content": payload["observation"]["allowed_labels"][0],
            }
        },
    )
    assert step.status_code == 200, f"Step failed: {step.text}"

    state = client.get("/state")
    assert state.status_code == 200, f"State failed: {state.text}"
    print("Server health/reset: OK")


def test_submission_requirements():
    print("Testing submission requirements...")

    assert Path("inference.py").exists(), "Missing root inference.py"

    env_template = Path(".env.example").read_text(encoding="utf-8")
    for variable in ["API_BASE_URL", "MODEL_NAME", "HF_TOKEN"]:
        assert variable in env_template, f"Missing {variable} in .env.example"

    result = subprocess.run(
        [sys.executable, "inference.py"],
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, f"inference.py failed: {result.stderr.strip()}"

    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    assert lines, "inference.py produced no stdout"

    start_pattern = re.compile(r"^\[START\] task=\w+ env=[\w\-]+ model=.+$")
    step_pattern = re.compile(
        r"^\[STEP\] step=\d+ action=.+ reward=\d+\.\d{2} done=(true|false) error=.*$"
    )
    end_pattern = re.compile(
        r"^\[END\] success=(true|false) steps=\d+ score=\d+\.\d{2} rewards=.*$"
    )

    assert any(start_pattern.match(line) for line in lines), "Missing [START] log lines"
    assert any(step_pattern.match(line) for line in lines), "Missing [STEP] log lines"
    assert any(end_pattern.match(line) for line in lines), "Missing [END] log lines"
    print("Submission requirements: OK")


def main():
    print("=" * 50)
    print("Email Triage Environment Validation")
    print("=" * 50)

    tests = [
        test_models,
        test_environment_api,
        test_difficulties,
        test_reward_system,
        test_graders,
        test_baseline,
        test_openenv_config,
        test_openenv_cli,
        test_server_health_and_reset,
        test_submission_requirements,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
            print()
        except Exception as exc:
            print(f"FAILED: {exc}")
            traceback.print_exc()
            failed += 1
            print()

    print("=" * 50)
    print(f"Validation Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("All tests passed! Environment is ready for deployment.")
        return 0

    print("Some tests failed. Please fix issues before deployment.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
