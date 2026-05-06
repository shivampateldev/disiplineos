from pydantic import BaseModel
from typing import List, Optional

class AdaptationEntry(BaseModel):
    adaptation_type: str
    reason: str
    effect: str

class PlanDetails(BaseModel):
    tasks: List[str]
    starter_task: Optional[str] = None
    action_prompt: Optional[str] = None
    continuation_prompt: Optional[str] = None
    fallback_prompt: Optional[str] = None
    habit_intensity: str
    adapted: bool = False
    adaptation_log: List[AdaptationEntry] = []

class PlanResponse(BaseModel):
    mode: str
    reason: str
    plan: PlanDetails
