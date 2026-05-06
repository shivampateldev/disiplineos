from datetime import datetime, timedelta
from typing import List, Optional
from models.metric_models import MetricStorage, DailyMetrics

def update_progression_metrics(storage: MetricStorage):
    today_dt = datetime.now()
    history: List[DailyMetrics] = []
    
    # Get last 7 days of history
    for i in range(7):
        d = (today_dt - timedelta(days=i)).strftime("%Y-%m-%d")
        if d in storage.daily_history:
            history.append(storage.daily_history[d])
            
    if not history:
        return

    # 1. Trajectory Signaling
    # Compare last 3 days vs previous 4
    recent = history[:3]
    previous = history[3:]
    
    def avg_score(data: List[DailyMetrics]):
        if not data: return 0
        return sum(m.execution_score + m.progress_score for m in data) / (2 * len(data))

    recent_avg = avg_score(recent)
    prev_avg = avg_score(previous) if previous else recent_avg
    
    if recent_avg > prev_avg + 5:
        storage.trajectory_signal = "improving"
    elif recent_avg < prev_avg - 5:
        storage.trajectory_signal = "declining"
    else:
        storage.trajectory_signal = "stable"

    # 2. Progression State
    avg_consistency = sum(m.consistency_score for m in history) / len(history)
    avg_execution = sum(m.execution_score for m in history) / len(history)
    
    if storage.streak_count >= 5 and avg_consistency > 80 and avg_execution > 70:
        storage.progression_state = "advancing"
    elif storage.streak_count >= 3 and avg_consistency > 60:
        storage.progression_state = "building"
    else:
        storage.progression_state = "stabilizing"

    # 3. Difficulty Baseline Tracking
    if recent_avg > 80:
        storage.difficulty_baseline = min(1.5, storage.difficulty_baseline + 0.05)
    elif recent_avg < 40:
        storage.difficulty_baseline = max(0.5, storage.difficulty_baseline - 0.02) # Declines slowly

def get_identity_message(storage: MetricStorage) -> str:
    state = storage.progression_state
    traj = storage.trajectory_signal
    today = datetime.now().strftime("%Y-%m-%d")
    m = storage.daily_history.get(today)
    
    if state == "advancing":
        if traj == "improving": return "You're handling harder days with ease."
        return "You're becoming a reliable performer."
    
    if state == "building":
        if m and m.execution_score > 70: return "You're building reliability under pressure."
        return "You're becoming consistent."
        
    if m and m.execution_score > 50:
        return "You're proving you can stay focused."
        
    return "You're stabilizing your routine."

def should_inject_challenge(storage: MetricStorage) -> bool:
    today = datetime.now().strftime("%Y-%m-%d")
    if storage.last_challenge_day:
        last = datetime.strptime(storage.last_challenge_day, "%Y-%m-%d")
        if (datetime.now() - last).days < 2:
            return False
            
    # Check today's potential (using yesterday's stats)
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    if yesterday not in storage.daily_history:
        return False
        
    prev = storage.daily_history[yesterday]
    # IF execution_score > 80, consistency high, no recent overload
    if prev.execution_score > 80 and prev.consistency_score >= 70:
        # Check overload failure in last 3 days
        for i in range(3):
            d = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if d in storage.daily_history:
                if storage.daily_history[d].failure_counts.get("too_hard", 0) > 0:
                    return False
        return True
        
    return False
