import json
import os
from pydantic import BaseModel
from typing import List, Optional
from models.behavior_profile import BehaviorProfile

STATE_FILE = "user_state.json"

class UserState(BaseModel):
    push_bias: float = 0.0
    recovery_bias: float = 0.0
    strain_sensitivity: float = 1.0
    feedback_history: List[bool] = []
    total_feedbacks: int = 0
    timetable: List[dict] = [] # List of TimeBlock dicts
    daily_plan: Optional[dict] = None # DailyPlan dict
    pending_queue: List[dict] = [] # List of PendingTask dicts
    last_rebalance_time: Optional[str] = None # ISO format
    session_count: int = 0
    last_reflection_date: Optional[str] = None # YYYY-MM-DD
    last_plan_date: Optional[str] = None # YYYY-MM-DD
    behavior_profile: BehaviorProfile = BehaviorProfile()
    wake_up_confirmed: bool = False
    full_timetable: Optional[dict] = None # DailyTimetable dict
    lifestyle_preferences: List[str] = []
    
    # Phase 10: Behavioral Loop
    last_interaction_time: str = ""
    recovery_needed: bool = False
    integrity_score: float = 100.0 # 0-100
    wake_verification_code: str = ""

def load_state() -> UserState:
    if not os.path.exists(STATE_FILE):
        return UserState()
    
    try:
        with open(STATE_FILE, "r") as f:
            data = json.load(f)
            return UserState(**data)
    except Exception:
        return UserState()

def save_state(state: UserState):
    with open(STATE_FILE, "w") as f:
        json.dump(state.dict(), f, indent=4)

def update_calibration(mode: str, energy_level: int, was_accurate: bool, followed_plan: str):
    state = load_state()
    
    # Task 2: Append feedback result and keep last 5 entries
    state.feedback_history.append(was_accurate)
    if len(state.feedback_history) > 5:
        state.feedback_history.pop(0)
        
    state.total_feedbacks += 1
    
    # Task 4: Limit update frequency (once per 2 feedback entries)
    if state.total_feedbacks % 2 != 0:
        save_state(state)
        return state

    # Task 3: Conditional Updates (Hard trend: 2 consecutive false, Soft trend: >= 3 false in last 5)
    should_update = False
    if len(state.feedback_history) >= 2 and state.feedback_history[-2:] == [False, False]:
        should_update = True
    elif len(state.feedback_history) == 5 and state.feedback_history.count(False) >= 3:
        should_update = True
        
    if not should_update:
        save_state(state)
        return state

    # Task 1: Reduce step size from 0.1 to 0.05
    # Rule 1: Wrong Push
    if not was_accurate and mode == "Push":
        state.push_bias -= 0.05
        
    # Rule 2: Wrong Recovery
    if not was_accurate and mode == "Recovery":
        state.recovery_bias -= 0.05
        
    # Rule 3 & 4: Performance under strain
    if mode == "Push" and energy_level < 6:
        if followed_plan == "yes":
            state.strain_sensitivity -= 0.05 # less protective
        elif followed_plan in ["no", "partial"]:
            state.strain_sensitivity += 0.05 # more protective

    # Clamp values
    state.push_bias = max(-1.0, min(1.0, round(state.push_bias, 2)))
    state.recovery_bias = max(-1.0, min(1.0, round(state.recovery_bias, 2)))
    state.strain_sensitivity = max(0.5, min(2.0, round(state.strain_sensitivity, 2)))
    
    save_state(state)
    return state
