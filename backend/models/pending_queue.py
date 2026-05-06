from pydantic import BaseModel
from typing import Literal

class PendingTask(BaseModel):
    task_id: str
    task_name: str
    priority: int
    duration: int
    original_block: str
    reason: Literal["displaced", "overflow", "missed"]
