from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class DailyMetrics(BaseModel):
    date: str # YYYY-MM-DD
    consistency_score: float = 0.0
    execution_score: float = 0.0
    progress_score: float = 0.0
    actions: Dict[str, bool] = {
        "opened_app": False,
        "submitted_plan": False,
        "completed_feedback": False
    }
    failure_counts: Dict[str, int] = {
        "stuck": 0,
        "distracted": 0,
        "too_hard": 0,
        "lost_interest": 0
    }
    drop_off_type: Optional[str] = None
    log_count: int = 0
    sum_execution_points: float = 0.0
    sum_progress_points: float = 0.0

class PersonalizationState(BaseModel):
    load_multiplier: float = 1.0
    starter_preference: str = "balanced" # easy, balanced, structured
    dominant_failure_history: Optional[str] = None
    last_adjustment_date: Optional[str] = None
    applied_adjustments: List[str] = []

class MetricStorage(BaseModel):
    daily_history: Dict[str, DailyMetrics] = {} # Key: YYYY-MM-DD
    streak_count: int = 0
    last_active_date: Optional[str] = None
    rolling_7_day_dominant_failure: Optional[str] = None
    personalization_state: PersonalizationState = PersonalizationState()
    last_applied_adjustment: Optional[str] = None
    difficulty_baseline: float = 1.0
    progression_state: str = "stabilizing"
    trajectory_signal: str = "stable"
    last_challenge_day: Optional[str] = None
    missed_day_flag: bool = False
    chaotic_mode_flag: bool = False
    identity_confirmation_history: List[Dict[str, bool]] = []
    # Phase 11
    telemetry_log: Dict[str, Any] = {} # date -> data
    user_risk_state: str = "healthy" # healthy, at-risk, critical
    drop_off_type_history: List[str] = []
    experiment_variant_id: int = 0
    # Phase 12
    onboarding_day: int = 1
    user_status: str = "active" # active, at-risk, dropped
    raw_feedback_log: List[Dict[str, str]] = [] # date, question, answer
    user_day_log: Dict[str, Dict[str, Any]] = {} # date -> {onboarding_completed, returned, etc.}
    first_session_date: Optional[str] = None
    # Phase 15
    user_segment: str = "new" # new, high_adherence, low_adherence
    presence_mode: str = "normal" # light, normal, strict
    session_counters: Dict[str, int] = {"nudges": 0, "identity": 0}
    current_session_start: Optional[str] = None
