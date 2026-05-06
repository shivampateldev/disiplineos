from datetime import datetime, timedelta
from typing import List, Optional, Dict
from models.metric_models import MetricStorage, DailyMetrics

def detect_resilience_states(storage: MetricStorage):
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # 1. Missed Day Detection
    if storage.last_active_date and storage.last_active_date != today and storage.last_active_date != yesterday:
        storage.missed_day_flag = True
    else:
        storage.missed_day_flag = False

    # 2. Chaotic Day Detection
    # Trigger: multiple disruptions, very low execution_score (<30), or high drop-off frequency
    m = storage.daily_history.get(today)
    if m:
        # Check disruptions (from actions or failure counts)
        disruptions = m.failure_counts.get("distracted", 0) + m.failure_counts.get("stuck", 0)
        if m.execution_score < 30 or disruptions >= 3 or m.log_count >= 5: # high frequency of short bursts
            storage.chaotic_mode_flag = True
        else:
            storage.chaotic_mode_flag = False
    else:
        storage.chaotic_mode_flag = False

def get_resilience_message(storage: MetricStorage) -> Optional[str]:
    today = datetime.now().strftime("%Y-%m-%d")
    m = storage.daily_history.get(today)
    
    if storage.chaotic_mode_flag:
        return "Today is unstable — focus only on what must be done."
        
    if storage.missed_day_flag:
        return "Missed yesterday — reset and move."
        
    if m and m.log_count > 0 and m.execution_score < 40:
        return "You showed up — now tighten execution."
        
    return None

def get_failure_reframing(storage: MetricStorage) -> Optional[str]:
    today = datetime.now().strftime("%Y-%m-%d")
    m = storage.daily_history.get(today)
    if not m or m.log_count == 0:
        return None
        
    # Reframing triggers: low score or repeated drop-offs
    if m.execution_score < 50:
        if m.failure_counts.get("too_hard", 0) > 0:
            return "This isn't inconsistency — it's overload."
        if m.failure_counts.get("stuck", 0) > 0:
            return "You didn't fail — you overreached."
        return "Reduce scope, not intent."
        
    return None

def log_identity_confirmation(storage: MetricStorage, confirmed: bool):
    storage.identity_confirmation_history.append({
        "timestamp": datetime.now().isoformat(),
        "confirmed": confirmed
    })
    # Keep history manageable
    if len(storage.identity_confirmation_history) > 30:
        storage.identity_confirmation_history.pop(0)

# Phase 10 Functions
def update_system_integrity(state, execution_score: float, consistency_score: float):
    # Integrity is a rolling measure of "system trust"
    # It drops faster than it climbs
    target = (execution_score * 0.7 + consistency_score * 0.3)
    current = state.integrity_score
    
    if target < current:
        state.integrity_score = current * 0.9 + target * 0.1 # Slow drop
    else:
        state.integrity_score = current * 0.98 + target * 0.02 # Very slow climb
        
    # Flag recovery if integrity is low
    if state.integrity_score < 60:
        state.recovery_needed = True

def generate_wake_math() -> Dict:
    import random
    a = random.randint(2, 9)
    b = random.randint(2, 9)
    return {"question": f"{a} + {b}", "answer": str(a + b)}

def get_integrity_status(score: float) -> str:
    if score >= 90: return "Solid - Momentum is High"
    if score >= 75: return "Holding Steady"
    if score >= 60: return "Minor Drift - Realign Today"
    if score >= 40: return "Critical Instability - Salvage Recommended"
    return "Identity Collapse Risk - Immediate Reset Required"
