import json
import os
from datetime import datetime, timedelta
from models.metric_models import DailyMetrics, MetricStorage

METRICS_FILE = "user_metrics.json"

def load_metrics() -> MetricStorage:
    if not os.path.exists(METRICS_FILE):
        return MetricStorage()
    try:
        with open(METRICS_FILE, "r") as f:
            data = json.load(f)
            return MetricStorage(**data)
    except:
        return MetricStorage()

def save_metrics(storage: MetricStorage):
    with open(METRICS_FILE, "w") as f:
        json.dump(storage.dict(), f, indent=4)

def update_retention():
    storage = load_metrics()
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    if storage.last_active_date == today:
        return storage
    
    # Streak check happens in log_action or at end of day, but we initialize here
    storage.last_active_date = today
    if today not in storage.daily_history:
        storage.daily_history[today] = DailyMetrics(date=today, actions={"opened_app": True, "submitted_plan": False, "completed_feedback": False})
    else:
        storage.daily_history[today].actions["opened_app"] = True
        
    save_metrics(storage)
    return storage

def log_action(action_type: str):
    storage = update_retention()
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    m = storage.daily_history[today]
    
    if action_type in m.actions:
        m.actions[action_type] = True
    
    # Recalculate consistency score
    completed = sum(1 for v in m.actions.values() if v)
    m.consistency_score = (completed / 3) * 100
    
    # Streak Hardening (Phase 5.5)
    # Streak increases ONLY IF plan submitted AND execution_score >= 50 (from yesterday if checking today)
    # We apply this logic when the user "starts" their day (opened_app or submitted_plan)
    if action_type == "submitted_plan":
        if yesterday in storage.daily_history:
            prev = storage.daily_history[yesterday]
            if prev.actions["submitted_plan"] and prev.execution_score >= 50:
                storage.streak_count += 1
            else:
                storage.streak_count = 1 # Reset to 1 for today's attempt
        else:
            storage.streak_count = 1
            
    storage.daily_history[today] = m
    save_metrics(storage)

def log_execution_result(log_entry: dict):
    storage = load_metrics()
    today = datetime.now().strftime("%Y-%m-%d")
    if today not in storage.daily_history:
        storage.daily_history[today] = DailyMetrics(date=today)
    
    m = storage.daily_history[today]
    
    # 1. Drop-off Timing Analysis (Phase 5.5)
    duration = log_entry.get("duration_minutes", 0)
    stop_reason = log_entry.get("stop_reason")
    completed = log_entry.get("task_completed", False)
    
    if duration < 2:
        m.drop_off_type = "initiation_failure"
    elif 2 <= duration <= 10:
        m.drop_off_type = "friction_failure"
    elif duration > 10 and stop_reason:
        m.drop_off_type = "endurance_failure"
    
    # 2. Execution Score (Phase 5.5 - Priority: Completion > Duration > Resumed > Followed)
    e_points = 0
    if completed:
        e_points += 40
        if duration > 20: e_points += 30
        elif duration > 5: e_points += 15
    else:
        if duration > 20: e_points += 20 # Moderate reward for duration without completion
        elif duration > 5: e_points += 10
        
    if log_entry.get("resumed"): e_points += 10
    if log_entry.get("followed_plan"): e_points += 10
    
    sr = log_entry.get("stop_reason")
    if sr in ["stuck", "distracted"]:
        e_points -= 10
        m.failure_counts[sr] = m.failure_counts.get(sr, 0) + 1
    elif sr in ["too_hard", "lost_interest"]:
        m.failure_counts[sr] = m.failure_counts.get(sr, 0) + 1
        
    m.sum_execution_points += max(0, e_points)
    m.log_count += 1
    # Max per session: 40(comp) + 30(dur) + 10(res) + 10(foll) = 90. Normalize by 80.
    m.execution_score = min(100, (m.sum_execution_points / (80 * m.log_count)) * 100)
    
    # 3. Progress Score (Phase 5.5 - Measures Forward Movement)
    p_points = 0
    if completed: p_points += 60
    elif duration > 15: p_points += 30
    elif duration > 5: p_points += 10
    
    if log_entry.get("resumed"): p_points += 10
    
    m.sum_progress_points += p_points
    m.progress_score = min(100, (m.sum_progress_points / (70 * m.log_count)) * 100)
    
    storage.daily_history[today] = m
    save_metrics(storage)
    cluster_failures(storage)

def cluster_failures(storage: MetricStorage):
    counts = {"friction": 0, "distraction": 0, "overload": 0, "interest": 0}
    today_dt = datetime.now()
    for i in range(7):
        date_str = (today_dt - timedelta(days=i)).strftime("%Y-%m-%d")
        if date_str in storage.daily_history:
            dm = storage.daily_history[date_str]
            counts["friction"] += dm.failure_counts.get("stuck", 0)
            counts["distraction"] += dm.failure_counts.get("distracted", 0)
            counts["overload"] += dm.failure_counts.get("too_hard", 0)
            counts["interest"] += dm.failure_counts.get("lost_interest", 0)
            
    dominant = max(counts, key=counts.get)
    if counts[dominant] > 0:
        storage.rolling_7_day_dominant_failure = dominant
    else:
        storage.rolling_7_day_dominant_failure = None
    save_metrics(storage)

def get_daily_summary():
    storage = load_metrics()
    today = datetime.now().strftime("%Y-%m-%d")
    if today not in storage.daily_history:
        return None
    
    m = storage.daily_history[today]
    dot = m.drop_off_type
    dom = storage.rolling_7_day_dominant_failure
    
    # Precision Insight Generation (Phase 5.5)
    insight = "Solid day. Consistency and execution are aligned."
    
    if dot == "initiation_failure":
        insight = "You stopped within 2 minutes—starting isn't the issue, staying is."
    elif dot == "friction_failure":
        insight = "Early friction is breaking your sessions. Keep them simpler."
    elif dot == "endurance_failure":
        insight = "You worked for a while but lost momentum—this is an endurance gap."
    elif m.progress_score < 40 and m.consistency_score > 60:
        insight = "You're consistent, but not completing tasks."
    elif m.execution_score < 50:
        insight = f"Momentum drop detected. Dominant issue: {dom or 'friction'}."
        
    return {
        "consistency_score": round(m.consistency_score, 1),
        "execution_score": round(m.execution_score, 1),
        "progress_score": round(m.progress_score, 1),
        "drop_off_type": dot,
        "dominant_failure_type": dom,
        "insight_message": insight,
        "progression_state": storage.progression_state,
        "trajectory_signal": storage.trajectory_signal,
        "missed_day_flag": storage.missed_day_flag,
        "chaotic_mode_flag": storage.chaotic_mode_flag
    }
