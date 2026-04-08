from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class Email(BaseModel):
    id: str
    subject: str
    body: str
    sender: str
    recipient: str
    timestamp: str
    category: Optional[str] = None
    true_label: str
    urgency: Optional[Literal["low", "medium", "high"]] = None
    thread_id: Optional[str] = None
    attachments: List[str] = Field(default_factory=list)


class EmailView(BaseModel):
    id: str
    subject: str
    body: str
    sender: str
    recipient: str
    timestamp: str
    category: Optional[str] = None
    urgency: Optional[Literal["low", "medium", "high"]] = None
    thread_id: Optional[str] = None
    attachments: List[str] = Field(default_factory=list)


class Observation(BaseModel):
    emails: List[EmailView]
    history: List[str]
    current_step: int
    difficulty: str
    task_goal: str
    allowed_labels: List[str]
    done: bool = False
    reward: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Action(BaseModel):
    action_type: Literal["classify", "reply", "archive"]
    email_id: str
    content: Optional[str] = None


class Reward(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    breakdown: Dict[str, float] = Field(default_factory=dict)


class StateSnapshot(BaseModel):
    emails: List[EmailView]
    history: List[str]
    predictions: Dict[str, Optional[str]]
    replies: Dict[str, str]
    archived_ids: List[str]
    current_step: int
    difficulty: str
    max_steps: int
    task_goal: str
    allowed_labels: List[str]
    missing_requirements: List[str]
    penalties: List[float]
