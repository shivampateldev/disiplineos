from pydantic import BaseModel
from typing import Dict, List

class FailureRateByType(BaseModel):
    stuck: float = 0.0
    distracted: float = 0.0
    too_hard: float = 0.0
    lost_interest: float = 0.0

class BehaviorProfile(BaseModel):
    avg_task_duration: float = 0.0
    avg_completion_rate: float = 0.0
    failure_rate_by_type: FailureRateByType = FailureRateByType()
    avg_resume_rate: float = 0.0
    avg_input_friction: float = 0.0 # Numerical mapping: low=1, med=2, high=3
    first_task_resistance_rate: float = 0.0
    total_logs: int = 0
    last_updated_timestamp: Optional[str] = None
    decay_factor: float = 0.9 # Weight for old data
