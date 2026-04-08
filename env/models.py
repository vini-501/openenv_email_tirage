from pydantic import BaseModel
from typing import List, Optional, Literal, Dict, Any
from datetime import datetime

class Email(BaseModel):
    id: str
    subject: str
    body: str
    sender: str
    recipient: str
    timestamp: str
    category: Optional[str] = None
    true_label: Optional[str] = None
    urgency: Optional[str] = None  # low, medium, high
    thread_id: Optional[str] = None
    attachments: List[str] = []

class Observation(BaseModel):
    emails: List[Email]
    history: List[str]
    current_step: int
    difficulty: str

class Action(BaseModel):
    action_type: Literal["classify", "reply", "archive"]
    email_id: str
    content: Optional[str] = None

class Reward(BaseModel):
    score: float
    feedback: str
    breakdown: Optional[Dict[str, float]] = None
