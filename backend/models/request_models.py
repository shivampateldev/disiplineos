from pydantic import BaseModel, Field
from typing import Literal, Optional

class PlanRequest(BaseModel):
    energy_level: int = Field(..., ge=1, le=10)
    important_day: bool
    tasks: list[str] = Field(default_factory=list)
    input_friction: Literal["low", "medium", "high"] = "low"

class FeedbackRequest(BaseModel):
    mode: Literal["Push", "Steady", "Recovery"]
    energy_level: int = Field(..., ge=1, le=10)
    was_accurate: bool
    followed_plan: Literal["yes", "partial", "no", "none"] = "none"
    first_task_resistance: bool = False
    duration_minutes: Optional[int] = None
    stop_reason: Optional[Literal["got stuck", "got distracted", "felt too hard", "lost interest", "none"]] = "none"
    last_task: Optional[str] = None
    resumed: Optional[bool] = None
