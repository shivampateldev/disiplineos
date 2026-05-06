from pydantic import BaseModel
from typing import Optional

class BlockState(BaseModel):
    block_id: str
    status: str  # "idle", "active", "completed"
    started_at: Optional[str] = None  # HH:MM
    ended_at: Optional[str] = None    # HH:MM
    elapsed_minutes: int = 0
