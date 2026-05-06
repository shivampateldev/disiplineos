from pydantic import BaseModel
from typing import Optional, Literal

class DisruptionTask(BaseModel):
    task_name: str
    priority: int  # 1-5
    estimated_duration: int
    deadline: Optional[str] = None  # ISO format or HH:MM
    urgency: Literal["low", "medium", "high"]
