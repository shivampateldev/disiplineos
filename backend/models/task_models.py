from pydantic import BaseModel
from typing import Optional, Literal

class Task(BaseModel):
    id: str
    name: str
    priority: int  # 1-5
    estimated_duration: int  # minutes
    preferred_block: Optional[str] = None
    flexibility: Literal["low", "medium", "high"]
    status: Literal["not_started", "in_progress", "completed"] = "not_started"
    time_spent: int = 0

class TaskSegment(BaseModel):
    parent_task_id: str
    segment_id: str
    name: str
    duration: int
    assigned_block: str
    status: Literal["not_started", "in_progress", "completed"] = "not_started"
    time_spent: int = 0

class DailyPlan(BaseModel):
    block_assignments: dict[str, List[TaskSegment]]
    unassigned_tasks: List[Task]
    adaptation_log: List[dict] = []
