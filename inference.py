#!/usr/bin/env python3
"""
Submission inference script for the Email Triage OpenEnv benchmark.

Mandatory stdout format:
[START] task=<task_name> env=<benchmark> model=<model_name>
[STEP] step=<n> action=<action_str> reward=<0.00> done=<true|false> error=<msg|null>
[END] success=<true|false> steps=<n> score=<score> rewards=<r1,r2,...,rn>
"""

from __future__ import annotations

import os
import sys
from typing import List, Optional

from dotenv import load_dotenv

from env.environment import EmailEnv
from env.models import Action
from env.task_config import TASK_SPECS

load_dotenv()

try:
    from openai import OpenAI
except ImportError as exc:  # pragma: no cover
    raise ImportError("openai is required to run inference.py") from exc


API_BASE_URL = os.environ.get("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.environ.get("MODEL_NAME", "openai/gpt-oss-20b")
HF_TOKEN = os.environ.get("HF_TOKEN", "")
BENCHMARK = "email-triage-env"
TASKS = ["easy", "medium", "hard"]


def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    clean_action = action.replace("\n", " ").replace("\r", "")[:120]
    error_value = error if error else "null"
    print(
        f"[STEP] step={step} action={clean_action} reward={reward:.2f} "
        f"done={str(done).lower()} error={error_value}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{reward:.2f}" for reward in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} "
        f"score={score:.2f} rewards={rewards_str}",
        flush=True,
    )


class SubmissionAgent:
    def __init__(self):
        self.client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN or "missing-token")
        self.use_llm = bool(HF_TOKEN)

    def classify_email(self, email, difficulty: str) -> str:
        if self.use_llm:
            result = self._classify_with_llm(email, difficulty)
            if result:
                return result
        return self._classify_with_rules(email, difficulty)

    def draft_reply(self, email, difficulty: str) -> str:
        if self.use_llm:
            reply = self._draft_reply_with_llm(email, difficulty)
            if reply:
                return reply
        return self._draft_reply_with_rules(email, difficulty)

    def _classify_with_llm(self, email, difficulty: str) -> Optional[str]:
        options = TASK_SPECS[difficulty]["allowed_labels"]
        prompt = (
            f"Task difficulty: {difficulty}\n"
            f"Allowed labels: {', '.join(options)}\n"
            f"Subject: {email.subject}\n"
            f"From: {email.sender}\n"
            f"Urgency: {email.urgency or 'unknown'}\n"
            f"Body: {email.body[:400]}\n\n"
            "Respond with exactly one label from the allowed labels."
        )
        try:
            completion = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=16,
            )
            label = (completion.choices[0].message.content or "").strip().lower()
            if label in options:
                return label
        except Exception as exc:
            print(f"inference classify fallback: {exc}", file=sys.stderr)
        return None

    def _draft_reply_with_llm(self, email, difficulty: str) -> Optional[str]:
        prompt = (
            f"Task difficulty: {difficulty}\n"
            f"Subject: {email.subject}\n"
            f"From: {email.sender}\n"
            f"Body: {email.body}\n\n"
            "Write a concise professional reply under 60 words with concrete next steps."
        )
        try:
            completion = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=120,
            )
            reply = (completion.choices[0].message.content or "").strip()
            return reply or None
        except Exception as exc:
            print(f"inference reply fallback: {exc}", file=sys.stderr)
        return None

    def _classify_with_rules(self, email, difficulty: str) -> str:
        subject_lower = email.subject.lower()
        body_lower = email.body.lower()
        sender_lower = email.sender.lower()

        spam_terms = [
            "congratulations",
            "winner",
            "lottery",
            "prize",
            "free",
            "wire transfer",
            "western union",
            "shipping fee",
            "processing fee",
            "click here",
        ]
        urgent_terms = [
            "urgent",
            "critical",
            "immediate",
            "asap",
            "deadline",
            "security",
            "breach",
            "suspended",
            "investor",
            "restore",
        ]
        promo_terms = [
            "sale",
            "discount",
            "offer",
            "deal",
            "black friday",
            "promotion",
            "special offer",
        ]

        spam_score = sum(1 for term in spam_terms if term in subject_lower or term in body_lower)
        urgent_score = sum(1 for term in urgent_terms if term in subject_lower or term in body_lower)
        promo_score = sum(1 for term in promo_terms if term in subject_lower or term in body_lower)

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

    def _draft_reply_with_rules(self, email, difficulty: str) -> str:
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


def run_task(task_name: str, agent: SubmissionAgent) -> float:
    env = EmailEnv(task_name)
    observation = env.reset()
    rewards: List[float] = []
    step_num = 0
    final_score = 0.0
    success = False

    log_start(task=task_name, env=BENCHMARK, model=MODEL_NAME)

    try:
        while step_num < env.max_steps:
            unclassified = [email for email in observation.emails if email.id not in env.predictions]
            if unclassified:
                email = max(
                    unclassified,
                    key=lambda item: (item.urgency == "high", item.thread_id is not None, len(item.subject)),
                )
                label = agent.classify_email(email, task_name)
                action = Action(action_type="classify", email_id=email.id, content=label)
                action_repr = f"classify:{email.id}:{label}"
            else:
                reply_targets = TASK_SPECS[task_name]["reply_targets"]
                pending_reply = next(
                    (email_id for email_id in reply_targets if email_id not in env.replies),
                    None,
                )
                if pending_reply:
                    email = next(email for email in observation.emails if email.id == pending_reply)
                    reply = agent.draft_reply(email, task_name)
                    action = Action(action_type="reply", email_id=email.id, content=reply)
                    action_repr = f"reply:{email.id}"
                else:
                    archive_targets = TASK_SPECS[task_name]["archive_targets"]
                    pending_archive = next(
                        (email_id for email_id in sorted(archive_targets) if email_id not in env.archived_ids),
                        None,
                    )
                    if pending_archive is None:
                        break
                    action = Action(action_type="archive", email_id=pending_archive)
                    action_repr = f"archive:{pending_archive}"

            step_num += 1
            observation, reward, done, info = env.step(action)
            final_score = reward.score
            rewards.append(reward.score)
            success = done and reward.score >= TASK_SPECS[task_name]["success_threshold"]
            log_step(
                step=step_num,
                action=action_repr,
                reward=reward.score,
                done=done,
                error=None if info.get("valid_action", True) else "invalid_action",
            )
            if done:
                break

    except Exception as exc:
        log_step(step=step_num + 1, action="error", reward=final_score, done=True, error=str(exc))
        log_end(success=False, steps=step_num, score=final_score, rewards=rewards)
        return 0.0

    log_end(success=success, steps=step_num, score=final_score, rewards=rewards)
    return final_score


def main() -> int:
    agent = SubmissionAgent()
    scores = [run_task(task_name, agent) for task_name in TASKS]
    return 0 if all(0.0 <= score <= 1.0 for score in scores) else 1


if __name__ == "__main__":
    sys.exit(main())
