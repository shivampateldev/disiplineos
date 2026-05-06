from typing import List, Optional
from datetime import datetime
from models.task_models import TaskSegment
from models.disruption_models import DisruptionTask

def calculate_deadline_pressure(deadline: str, duration: int, current_time: str) -> float:
    """
    deadline_pressure = time_remaining_to_deadline / task_duration
    lower value = higher urgency.
    """
    fmt = "%H:%M"
    try:
        # Handle full ISO or HH:MM
        if "T" in deadline:
            dl_dt = datetime.fromisoformat(deadline)
            dl_time = dl_dt.strftime(fmt)
        else:
            dl_time = deadline
            
        dl = datetime.strptime(dl_time, fmt)
        curr = datetime.strptime(current_time, fmt)
        
        remaining = (dl - curr).total_seconds() / 60
        if remaining <= 0: return 0.0
        
        return remaining / duration
    except:
        return 10.0 # Default low pressure if invalid deadline

def resolve_priority_score(task, current_time: str) -> float:
    """
    Calculates a numeric priority score including deadline pressure.
    Higher score = higher priority.
    """
    base_priority = getattr(task, 'priority', 1)
    deadline = getattr(task, 'deadline', None)
    duration = getattr(task, 'duration', getattr(task, 'estimated_duration', 30))
    
    # Rule: priority 5 is max base
    score = float(base_priority)
    
    # Deadline Pressure System
    if deadline:
        pressure = calculate_deadline_pressure(deadline, duration, current_time)
        # Pressure < 1 -> critical (boost by 5)
        # Pressure < 0.5 -> immediate (boost by 10)
        if pressure < 0.5:
            score += 10.0
        elif pressure < 1.0:
            score += 5.0
            
    # Urgency boost
    urgency_map = {"high": 2, "medium": 1, "low": 0}
    score += urgency_map.get(getattr(task, 'urgency', 'low'), 0)
    
    return score

def compare_tasks(task_a, task_b, current_time: str) -> int:
    sa = resolve_priority_score(task_a, current_time)
    sb = resolve_priority_score(task_b, current_time)
    
    if sa > sb: return 1
    if sb > sa: return -1
    return 0
