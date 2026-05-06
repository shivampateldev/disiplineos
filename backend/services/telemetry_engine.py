from datetime import datetime, date
from typing import Dict, Any, List, Optional
from models.metric_models import MetricStorage, DailyMetrics
from services.metrics_engine import load_metrics, save_metrics

def get_today_str() -> str:
    return date.today().isoformat()

def log_telemetry_event(event_type: str, data: Any = None):
    storage = load_metrics()
    today = get_today_str()
    
    if today not in storage.telemetry_log:
        storage.telemetry_log[today] = {
            "wake_up": {"success": False, "attempts": 0, "time": None},
            "time_to_first_action": None,
            "task_delays": [],
            "completions": 0,
            "total_tasks": 0,
            "pre_drift_triggered": False,
            "salvage_used": False,
            "chaotic_mode_triggered": False,
            "return_frequency": 0
        }
    
    log = storage.telemetry_log[today]
    
    if event_type == "wake_up_attempt":
        log["wake_up"]["attempts"] += 1
        if data.get("success"):
            log["wake_up"]["success"] = True
            log["wake_up"]["time"] = datetime.now().strftime("%H:%M")
    elif event_type == "first_action":
        if log["wake_up"]["time"]:
            wake_time = datetime.strptime(log["wake_up"]["time"], "%H:%M")
            now = datetime.now()
            diff = (now.hour * 60 + now.minute) - (wake_time.hour * 60 + wake_time.minute)
            log["time_to_first_action"] = diff
    elif event_type == "task_start":
        log["total_tasks"] += 1
        if data.get("delay"):
            log["task_delays"].append(data["delay"])
    elif event_type == "task_complete":
        log["completions"] += 1
    elif event_type == "pre_drift":
        log["pre_drift_triggered"] = True
    elif event_type == "salvage":
        log["salvage_used"] = True
    elif event_type == "chaotic_mode":
        log["chaotic_mode_triggered"] = True
    elif event_type == "session_start":
        log["return_frequency"] += 1
        
    save_metrics(storage)

def analyze_day_breakpoints(storage: MetricStorage, target_date: str) -> str:
    """Classifies drop-off type for a specific day."""
    log = storage.telemetry_log.get(target_date)
    if not log: return "BEFORE_WAKE"
    
    if not log["wake_up"]["success"]: return "BEFORE_WAKE"
    
    if log["time_to_first_action"] is None or log["time_to_first_action"] > 30:
        return "AFTER_WAKE"
        
    if log["total_tasks"] > 0 and (log["completions"] / log["total_tasks"]) < 0.5:
        return "MID_BLOCK"
        
    if log["salvage_used"] and log["completions"] == 0:
        return "POST_FAILURE"
        
    return "NONE"

def run_iteration_loop():
    storage = load_metrics()
    today = get_today_str()
    # Analysis usually happens for yesterday
    yesterday = list(storage.telemetry_log.keys())[-1] if storage.telemetry_log else None
    
    if not yesterday or yesterday == today: return
    
    drop_off = analyze_day_breakpoints(storage, yesterday)
    storage.drop_off_type_history.append(drop_off)
    
    # Adjust personalization based on drop-off
    p_state = storage.personalization_state
    
    if drop_off == "AFTER_WAKE":
        # Initiation failure -> easier starter
        p_state.starter_preference = "easy"
        p_state.applied_adjustments.append("Initiation support: Easy starter enabled")
    elif drop_off == "MID_BLOCK":
        # Mid-block stall -> reduce load multiplier slightly
        p_state.load_multiplier = max(0.7, p_state.load_multiplier - 0.05)
        p_state.applied_adjustments.append("Stall protection: Load reduced 5%")
    elif drop_off == "POST_FAILURE":
        # Post-failure drop -> faster salvage (lower threshold in engine)
        p_state.applied_adjustments.append("Recovery hardening: Salvage priority high")
        
    # Breakpoint Detection (Risk State)
    if storage.drop_off_type_history.count("BEFORE_WAKE") >= 2 or storage.drop_off_type_history.count("AFTER_WAKE") >= 2:
        storage.user_risk_state = "at-risk"
    
    # Safety Guards
    if storage.drop_off_type_history.count("NONE") < 2 and len(storage.drop_off_type_history) >= 3:
        # High failure density -> safety reduction
        p_state.load_multiplier = 0.7
        storage.user_risk_state = "critical"
        p_state.applied_adjustments.append("Safety Guard: Pressure reduced globally")

    save_metrics(storage)

def get_experiment_variant(user_id_seed: int = 0) -> str:
    # Deterministic cohort assignment
    # 0: Control, 1: Fast Pre-drift (5m), 2: Minimalist UI
    variant = user_id_seed % 3
    return ["CONTROL", "FAST_DRIFT", "MINIMALIST"][variant]

def get_system_tuning_status() -> Optional[str]:
    storage = load_metrics()
    if storage.user_risk_state != "healthy" or storage.personalization_state.applied_adjustments:
        return "System tuning active: Optimizing for stability"
    return None
