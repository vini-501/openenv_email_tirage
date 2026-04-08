from __future__ import annotations

from env.graders.grader_easy import grade_easy
from env.graders.grader_hard import grade_hard
from env.graders.grader_medium import grade_medium
from env.models import Action, Email, EmailView, Observation, Reward, StateSnapshot
from env.task_config import TASK_SPECS
from env.tasks.easy import get_easy_emails
from env.tasks.hard import get_hard_emails
from env.tasks.medium import get_medium_emails


class EmailEnv:
    def __init__(self, difficulty: str = "easy"):
        if difficulty not in TASK_SPECS:
            raise ValueError(f"Unsupported difficulty: {difficulty}")

        self.difficulty = difficulty
        self.task_spec = TASK_SPECS[difficulty]
        self.max_steps = self.task_spec["max_steps"]

        self.emails = []
        self.history = []
        self.predictions = {}
        self.replies = {}
        self.archived_ids = set()
        self.actions = []
        self.penalties = []

    def reset(self) -> Observation:
        raw = self._load_task_emails()

        self.emails = [Email(**email) for email in raw]
        self.history = []
        self.predictions = {}
        self.replies = {}
        self.archived_ids = set()
        self.actions = []
        self.penalties = []

        return self._build_observation(done=False, reward=None)

    def step(self, action: Action):
        info = {"valid_action": True, "penalty": 0.0}
        self._validate_action(action, info)
        self.actions.append(action)

        if action.action_type == "classify":
            self.predictions[action.email_id] = action.content
        elif action.action_type == "reply":
            self.replies[action.email_id] = (action.content or "").strip()
        elif action.action_type == "archive":
            self.archived_ids.add(action.email_id)

        self.history.append(f"{action.action_type} on {action.email_id}")

        reward_score, reward_breakdown = self.compute_reward()
        done = len(self.actions) >= self.max_steps or self._is_task_complete()

        info["completion_ratio"] = reward_breakdown.get("completion", 0.0)
        info["missing_requirements"] = self._missing_requirements()

        return (
            self._build_observation(
                done=done,
                reward=reward_score,
                metadata={
                    "feedback": self._get_feedback(reward_breakdown),
                    "info": info,
                },
            ),
            Reward(
                score=reward_score,
                feedback=self._get_feedback(reward_breakdown),
                breakdown=reward_breakdown,
            ),
            done,
            info,
        )

    async def reset_async(self) -> Observation:
        return self.reset()

    async def step_async(self, action: Action):
        return self.step(action)

    async def state_async(self):
        return self.state()

    def close(self) -> None:
        return None

    def state(self):
        return StateSnapshot(
            emails=self._public_emails(),
            history=list(self.history),
            predictions=dict(self.predictions),
            replies=dict(self.replies),
            archived_ids=sorted(self.archived_ids),
            current_step=len(self.actions),
            difficulty=self.difficulty,
            max_steps=self.max_steps,
            task_goal=self.task_spec["objective"],
            allowed_labels=list(self.task_spec["allowed_labels"]),
            missing_requirements=self._missing_requirements(),
            penalties=list(self.penalties),
        ).model_dump()

    def compute_reward(self):
        ground_truth = {email.id: email.true_label for email in self.emails}
        reply_targets = self.task_spec["reply_targets"]
        archive_targets = self.task_spec["archive_targets"]

        classification_reward = self._compute_classification_reward(ground_truth)
        progress_reward = self._compute_progress_reward(ground_truth)
        completion_reward = self._compute_completion_ratio()
        penalty_score = self._penalty_score()

        if self.difficulty == "easy":
            task_reward = grade_easy(self.predictions, ground_truth)
        elif self.difficulty == "medium":
            task_reward = grade_medium(
                self.predictions,
                self.replies,
                self.archived_ids,
                ground_truth,
                reply_targets,
                archive_targets,
            )
        else:
            task_reward = grade_hard(
                self.predictions,
                self.replies,
                self.archived_ids,
                self.actions,
                ground_truth,
                reply_targets,
                archive_targets,
                self.max_steps,
            )

        total_reward = (
            0.55 * task_reward
            + 0.20 * classification_reward
            + 0.15 * progress_reward
            + 0.10 * completion_reward
            - penalty_score
        )

        breakdown = {
            "task": task_reward,
            "classification": classification_reward,
            "progress": progress_reward,
            "completion": completion_reward,
            "penalty": penalty_score,
            "total": total_reward,
        }

        return min(1.0, max(0.0, total_reward)), breakdown

    def _load_task_emails(self):
        if self.difficulty == "easy":
            return get_easy_emails()
        if self.difficulty == "medium":
            return get_medium_emails()
        return get_hard_emails()

    def _build_observation(self, done: bool = False, reward: float | None = None, metadata=None) -> Observation:
        return Observation(
            emails=self._public_emails(),
            history=list(self.history),
            current_step=len(self.actions),
            difficulty=self.difficulty,
            task_goal=self.task_spec["objective"],
            allowed_labels=list(self.task_spec["allowed_labels"]),
            done=done,
            reward=reward,
            metadata=metadata or {},
        )

    def _public_emails(self) -> list[EmailView]:
        return [
            EmailView(
                id=email.id,
                subject=email.subject,
                body=email.body,
                sender=email.sender,
                recipient=email.recipient,
                timestamp=email.timestamp,
                category=email.category,
                urgency=email.urgency,
                thread_id=email.thread_id,
                attachments=list(email.attachments),
            )
            for email in self.emails
        ]

    def _compute_classification_reward(self, ground_truth):
        if not ground_truth:
            return 0.0
        correct = sum(
            1 for email_id, label in self.predictions.items() if ground_truth.get(email_id) == label
        )
        return correct / len(ground_truth)

    def _compute_progress_reward(self, ground_truth):
        if not self.predictions:
            return 0.0

        early_bonus = 0.0
        for index, action in enumerate(self.actions):
            if action.action_type != "classify":
                continue
            if ground_truth.get(action.email_id) == action.content:
                early_bonus += max(0.0, 1.0 - (index * 0.05)) / len(ground_truth)

        return min(1.0, early_bonus)

    def _compute_completion_ratio(self):
        total_requirements = len(self.emails)
        completed = len(self.predictions)

        reply_targets = self.task_spec["reply_targets"]
        if reply_targets:
            total_requirements += len(reply_targets)
            completed += sum(1 for email_id in reply_targets if self.replies.get(email_id))

        archive_targets = self.task_spec["archive_targets"]
        if archive_targets:
            total_requirements += len(archive_targets)
            completed += len(self.archived_ids & archive_targets)

        return completed / max(1, total_requirements)

    def _penalty_score(self):
        return min(0.4, sum(self.penalties))

    def _is_task_complete(self):
        if len(self.predictions) < len(self.emails):
            return False

        if any(not self.replies.get(email_id) for email_id in self.task_spec["reply_targets"]):
            return False

        if not self.task_spec["archive_targets"].issubset(self.archived_ids):
            return False

        return True

    def _missing_requirements(self):
        missing = []

        remaining_classifications = [
            email.id for email in self.emails if email.id not in self.predictions
        ]
        if remaining_classifications:
            missing.append(f"classify:{','.join(remaining_classifications)}")

        remaining_replies = [
            email_id
            for email_id in self.task_spec["reply_targets"]
            if not self.replies.get(email_id)
        ]
        if remaining_replies:
            missing.append(f"reply:{','.join(remaining_replies)}")

        remaining_archives = sorted(self.task_spec["archive_targets"] - self.archived_ids)
        if remaining_archives:
            missing.append(f"archive:{','.join(remaining_archives)}")

        return missing

    def _validate_action(self, action: Action, info: dict):
        valid_ids = {email.id for email in self.emails}
        if action.email_id not in valid_ids:
            self.penalties.append(0.10)
            info["valid_action"] = False
            info["penalty"] = 0.10
            raise ValueError(f"Unknown email_id: {action.email_id}")

        if action.action_type == "classify":
            if action.content not in self.task_spec["allowed_labels"]:
                self.penalties.append(0.08)
                info["valid_action"] = False
                info["penalty"] = 0.08
                raise ValueError(
                    f"Invalid label '{action.content}' for difficulty '{self.difficulty}'"
                )
            if action.email_id in self.predictions:
                self.penalties.append(0.03)

        if action.action_type == "reply":
            if not (action.content or "").strip():
                self.penalties.append(0.08)
                info["valid_action"] = False
                info["penalty"] = 0.08
                raise ValueError("Reply actions require non-empty content")
            if action.email_id in self.replies:
                self.penalties.append(0.03)

        if action.action_type == "archive" and action.email_id in self.archived_ids:
            self.penalties.append(0.03)

    def _get_feedback(self, breakdown):
        feedback_parts = []

        if breakdown["task"] >= self.task_spec["success_threshold"]:
            feedback_parts.append("Task objective is on track")
        elif breakdown["task"] >= 0.5:
            feedback_parts.append("Core task progress is reasonable")
        else:
            feedback_parts.append("Important task requirements are still missing")

        if breakdown["classification"] >= 0.8:
            feedback_parts.append("Classification quality is strong")
        elif breakdown["classification"] >= 0.6:
            feedback_parts.append("Classification quality is acceptable")
        else:
            feedback_parts.append("Classification quality needs improvement")

        if breakdown["penalty"] > 0.0:
            feedback_parts.append("Repeated or invalid actions reduced the score")

        if breakdown["completion"] >= 0.8:
            feedback_parts.append("Most required actions are complete")
        else:
            feedback_parts.append("Additional triage actions are still needed")

        return "; ".join(feedback_parts)
