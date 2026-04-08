from env.models import Email, Observation, Action, Reward
from env.tasks.easy import get_easy_emails
from env.tasks.medium import get_medium_emails
from env.tasks.hard import get_hard_emails

from env.graders.grader_easy import grade_easy
from env.graders.grader_medium import grade_medium
from env.graders.grader_hard import grade_hard


class EmailEnv:
    def __init__(self, difficulty="easy"):
        self.difficulty = difficulty
        self.emails = []
        self.history = []
        self.predictions = {}
        self.replies = {}
        self.actions = []
        self.max_steps = 10

    def reset(self):
        if self.difficulty == "easy":
            raw = get_easy_emails()
        elif self.difficulty == "medium":
            raw = get_medium_emails()
        else:
            raw = get_hard_emails()

        self.emails = [Email(**e) for e in raw]
        self.history = []
        self.predictions = {}
        self.replies = {}
        self.actions = []

        return Observation(
            emails=self.emails, 
            history=self.history, 
            current_step=0,
            difficulty=self.difficulty
        )

    def step(self, action: Action):
        self.actions.append(action)

        if action.action_type == "classify":
            self.predictions[action.email_id] = action.content

        elif action.action_type == "reply":
            self.replies[action.email_id] = action.content

        self.history.append(f"{action.action_type} on {action.email_id}")

        done = len(self.actions) >= self.max_steps or self._is_task_complete()

        reward_score, reward_breakdown = self.compute_reward()

        return (
            Observation(
                emails=self.emails, 
                history=self.history, 
                current_step=len(self.actions),
                difficulty=self.difficulty
            ),
            Reward(
                score=reward_score, 
                feedback=self._get_feedback(reward_breakdown),
                breakdown=reward_breakdown
            ),
            done,
            {}
        )

    def compute_reward(self):
        ground_truth = {e.id: e.true_label for e in self.emails}
        
        # Base classification accuracy (60% weight)
        classification_reward = self._compute_classification_reward(ground_truth)
        
        # Efficiency bonus (20% weight) - fewer actions = better
        efficiency_reward = self._compute_efficiency_reward()
        
        # Progress bonus (20% weight) - early correct predictions
        progress_reward = self._compute_progress_reward()
        
        total_reward = (classification_reward * 0.6 + 
                       efficiency_reward * 0.2 + 
                       progress_reward * 0.2)
        
        breakdown = {
            "classification": classification_reward,
            "efficiency": efficiency_reward,
            "progress": progress_reward,
            "total": total_reward
        }
        
        return min(1.0, max(0.0, total_reward)), breakdown

    def _compute_classification_reward(self, ground_truth):
        if not self.predictions:
            return 0.0
        
        correct = sum(1 for pid, pred in self.predictions.items() 
                      if ground_truth.get(pid) == pred)
        return correct / len(ground_truth)

    def _compute_efficiency_reward(self):
        # Reward for using minimal actions
        optimal_actions = len(self.emails)
        actual_actions = len(self.actions)
        if actual_actions <= optimal_actions:
            return 1.0
        else:
            return max(0.0, 1.0 - (actual_actions - optimal_actions) * 0.1)

    def _compute_progress_reward(self):
        # Reward for early correct classifications
        if not self.predictions:
            return 0.0
        
        ground_truth = {e.id: e.true_label for e in self.emails}
        early_bonus = 0.0
        
        for i, action in enumerate(self.actions):
            if action.action_type == "classify":
                is_correct = ground_truth.get(action.email_id) == action.content
                if is_correct:
                    # Earlier actions get higher bonus
                    early_bonus += (1.0 - i * 0.05) / len(self.emails)
        
        return min(1.0, early_bonus)

    def _is_task_complete(self):
        # Task is complete if all emails have been classified
        return len(self.predictions) >= len(self.emails)

    def _get_feedback(self, breakdown):
        feedback_parts = []
        
        if breakdown["classification"] >= 0.8:
            feedback_parts.append("Excellent classification accuracy")
        elif breakdown["classification"] >= 0.6:
            feedback_parts.append("Good classification accuracy")
        else:
            feedback_parts.append("Needs improvement in classification")
            
        if breakdown["efficiency"] >= 0.8:
            feedback_parts.append("Very efficient action usage")
        elif breakdown["efficiency"] >= 0.5:
            feedback_parts.append("Reasonable efficiency")
        else:
            feedback_parts.append("Could be more efficient")
            
        if breakdown["progress"] >= 0.7:
            feedback_parts.append("Good early progress")
        else:
            feedback_parts.append("Room for faster progress")
        
        return "; ".join(feedback_parts)

    def state(self):
        return {
            "emails": [email.dict() for email in self.emails],
            "history": self.history,
            "predictions": self.predictions,
            "replies": self.replies,
            "current_step": len(self.actions),
            "difficulty": self.difficulty,
            "max_steps": self.max_steps
        }
