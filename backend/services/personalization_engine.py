from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from models.metric_models import MetricStorage, DailyMetrics
from models.task_models import Task, TaskSegment, DailyPlan
from models.response_models import AdaptationEntry

def get_personalization_strategy(storage: MetricStorage) -> dict:
    state = storage.personalization_state
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 1. Load Tuning (based on yesterday's performance)
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    if yesterday in storage.daily_history and state.last_adjustment_date != today:
        prev = storage.daily_history[yesterday]
        if prev.execution_score < 40:
            state.load_multiplier = max(0.6, state.load_multiplier * 0.8)
            state.applied_adjustments.append(f"Reduced load to {int(state.load_multiplier*100)}%")
        elif prev.execution_score > 80 and prev.progress_score > 80:
            state.load_multiplier = min(1.2, state.load_multiplier * 1.1)
            state.applied_adjustments.append(f"Increased load to {int(state.load_multiplier*100)}%")
        state.last_adjustment_date = today

    # 2. Failure-Specific Adjustment
    adjustment = None
    reason = None
    effect = None
    
    # Check last 3 days for patterns
    failure_counts = {"initiation": 0, "friction": 0, "endurance": 0}
    for i in range(3):
        d = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        if d in storage.daily_history:
            dot = storage.daily_history[d].drop_off_type
            if dot == "initiation_failure": failure_counts["initiation"] += 1
            elif dot == "friction_failure": failure_counts["friction"] += 1
            elif dot == "endurance_failure": failure_counts["endurance"] += 1
            
    dominant = max(failure_counts, key=failure_counts.get)
    if failure_counts[dominant] > 0:
        if dominant == "initiation":
            adjustment = "MICRO_STARTER_ENFORCEMENT"
            reason = "Frequent initiation failures detected."
            effect = "Injecting micro-starters and forcing easiest tasks first."
            state.starter_preference = "easy"
        elif dominant == "friction":
            adjustment = "SCOPE_SIMPLIFICATION"
            reason = "Early friction patterns identified."
            effect = "Reducing task complexity and scope."
            state.starter_preference = "easy"
        elif dominant == "endurance":
            adjustment = "SEGMENTED_CONTINUATION"
            reason = "Endurance gaps detected in long sessions."
            effect = "Splitting tasks into smaller chunks with break-points."
            state.starter_preference = "structured"
            
    storage.last_applied_adjustment = adjustment
    return {
        "load_multiplier": state.load_multiplier,
        "adjustment_type": adjustment,
        "reason": reason,
        "effect": effect,
        "starter_preference": state.starter_preference
    }

def apply_priority_control(tasks: List[Task]) -> List[Task]:
    # P5 -> weight 5 (high), P1 -> weight 1 (low)
    # Sort by priority desc
    tasks.sort(key=lambda t: t.priority, reverse=True)
    return tasks

def apply_load_limits(tasks: List[Task], multiplier: float) -> List[Task]:
    if multiplier >= 1.0:
        return tasks
    
    # Reduce load by dropping low priority tasks first
    total_duration = sum(t.duration for t in tasks)
    target_duration = total_duration * multiplier
    
    current_duration = total_duration
    remaining_tasks = tasks[:]
    
    # Iterate backwards (low priority first)
    for i in range(len(remaining_tasks) - 1, -1, -1):
        if current_duration <= target_duration:
            break
        # Do NOT drop P5 tasks
        if remaining_tasks[i].priority < 5:
            removed = remaining_tasks.pop(i)
            current_duration -= removed.duration
            
    return remaining_tasks
