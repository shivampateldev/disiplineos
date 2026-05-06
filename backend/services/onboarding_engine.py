from datetime import datetime, date
from typing import Dict, Any, List, Optional
from services.metrics_engine import load_metrics, save_metrics
from state_manager import load_state, save_state

def update_user_segmentation():
    metrics = load_metrics()
    # Analyze last 3 days
    last_3_days = list(metrics.user_day_log.keys())[-3:]
    if not last_3_days:
        return
    completion_rates = [metrics.user_day_log[d].get('adherence', 0) for d in last_3_days]
    avg_completion = sum(completion_rates) / len(completion_rates) if completion_rates else 0
    if avg_completion > 80:
        metrics.user_segment = "high_adherence"
    elif avg_completion < 40:
        metrics.user_segment = "low_adherence"
    else:
        metrics.user_segment = "mid_adherence"
    save_metrics(metrics)

def update_onboarding_state():
    storage = load_metrics()
    today = date.today().isoformat()
    
    if not storage.first_session_date:
        storage.first_session_date = today
        storage.onboarding_day = 1
    else:
        first_date = date.fromisoformat(storage.first_session_date)
        storage.onboarding_day = (date.today() - first_date).days + 1
    
    # Exit Detection
    if storage.last_active_date:
        last_date = date.fromisoformat(storage.last_active_date)
        days_inactive = (date.today() - last_date).days
        if days_inactive >= 2:
            storage.user_status = "dropped"
        elif days_inactive >= 1:
            storage.user_status = "at_risk"
        else:
            storage.user_status = "active"
            
    # Daily Protocol Logging
    if today not in storage.user_day_log:
        storage.user_day_log[today] = {
            "returned": True,
            "onboarding_completed": storage.onboarding_day > 2,
            "followed_plan": False
        }
    
    save_metrics(storage)
    update_user_segmentation()

def get_onboarding_config() -> Dict[str, Any]:
    storage = load_metrics()
    day = storage.onboarding_day
    segment = storage.user_segment
    
    # Phase 13 Hardening: Max 3 decisions per session.
    # Top Failure: AFTER_WAKE drop-off.
    # Fix: quick_start combines plan + execution.
    
    config = {
        "mode": "full",
        "enforce_timetable": True,
        "wake_up_gate": True,
        "max_tasks": 10,
        "quick_start": False,
        "features": ["all"]
    }
    
    if day <= 2 or segment == "low_adherence":
        config.update({
            "mode": "simplified",
            "enforce_timetable": False,
            "wake_up_gate": False,
            "max_tasks": 3,
            "quick_start": True, # Flow: Input tasks -> Auto-generate timetable -> Start
            "features": ["energy_input", "simple_output"]
        })
    elif day <= 4:
        config.update({
            "mode": "light",
            "enforce_timetable": True,
            "wake_up_gate": False,
            "max_tasks": 5,
            "quick_start": True,
            "features": ["energy_input", "light_structure"]
        })
        
    return config

def log_raw_friction(question: str, answer: str):
    storage = load_metrics()
    storage.raw_feedback_log.append({
        "date": date.today().isoformat(),
        "question": question,
        "answer": answer
    })
    save_metrics(storage)

def classify_session() -> str:
    metrics = load_metrics()
    if not metrics.current_session_start:
        return "SHORT"
    
    start = datetime.fromisoformat(metrics.current_session_start)
    duration = (datetime.now() - start).total_seconds() / 60
    
    # Simple classification
    if duration <= 10:
        return "SHORT"
    
    # Check interaction density (simulated)
    return "FOCUSED"

def get_presence_config() -> Dict[str, Any]:
    metrics = load_metrics()
    mode = metrics.presence_mode
    segment = metrics.user_segment
    session_type = classify_session()
    
    # Graceful Degradation: If low adherence, force LIGHT presence
    if segment == "low_adherence":
        mode = "light"
        
    config = {
        "allow_nudge": True,
        "allow_identity": True,
        "throttle_minutes": 5,
        "mode": mode
    }
    
    if mode == "light" or session_type == "SHORT":
        config.update({
            "allow_nudge": False,
            "allow_identity": metrics.session_counters["identity"] < 1,
            "throttle_minutes": 15
        })
    elif mode == "normal":
        config.update({
            "allow_nudge": metrics.session_counters["nudges"] < 3,
            "allow_identity": metrics.session_counters["identity"] < 2
        })
    elif mode == "strict":
        config.update({
            "allow_nudge": True,
            "allow_identity": True,
            "throttle_minutes": 2
        })
        
    return config

def get_identity_anchor(event_type: str) -> str:
    config = get_presence_config()
    if not config["allow_identity"]:
        return ""
        
    metrics = load_metrics()
    metrics.session_counters["identity"] += 1
    save_metrics(metrics)
    
    anchors = {
        "task_start": [
            "This is discipline in action.",
            "You're honoring your own plan.",
            "You're becoming consistent."
        ],
        "task_complete": [
            "You followed through today.",
            "Identity shift: You are a finisher.",
            "Integrity restored through action."
        ],
        "recovery": [
            "You didn't quit. That's the real win.",
            "Resilience is your new default.",
            "Stronger for holding the line."
        ],
        "inactivity": [
            "You're already in it—keep going.",
            "Continue the next step.",
            "Small actions build the chain."
        ]
    }
    import random
    messages = anchors.get(event_type, ["Keep going."])
    return random.choice(messages)

def get_core_kpis() -> Dict[str, float]:
    storage = load_metrics()
    
    # Day-2 Retention
    total_users = 1 # Mocked for single user
    returned_day_2 = 1 if any(log.get("returned") for d, log in storage.user_day_log.items() if d != storage.first_session_date) else 0
    retention_d2 = (returned_day_2 / total_users) * 100
    
    # First Task Start Rate
    total_starts = 0
    total_eligible = 0
    for day, tele in storage.telemetry_log.items():
        total_eligible += 1
        if tele.get("total_tasks", 0) > 0:
            total_starts += 1
    start_rate = (total_starts / total_eligible * 100) if total_eligible > 0 else 0
    
    # Recovery Rate
    total_failures = sum(1 for day, tele in storage.telemetry_log.items() if tele.get("salvage_used"))
    total_recoveries = sum(1 for day, tele in storage.telemetry_log.items() if tele.get("salvage_used") and tele.get("completions", 0) > 0)
    recovery_rate = (total_recoveries / total_failures * 100) if total_failures > 0 else 0
    
    return {
        "retention_d2": retention_d2,
        "start_rate": start_rate,
        "recovery_rate": recovery_rate
    }
