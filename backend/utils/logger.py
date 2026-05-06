import os
from datetime import datetime
from services.profile_manager import update_profile
from services.metrics_engine import log_execution_result

LOG_FILE = "execution_history.log"

def log_execution(
    energy_level: int,
    important_day: bool,
    mode: str,
    input_friction: str,
    first_task_resistance: bool,
    reason: str,
    starter_task: str = None,
    action_prompt: str = None,
    continuation_prompt: str = None,
    fallback_prompt: str = None,
    duration_minutes: int = None,
    stop_reason: str = None,
    resumed: bool = None,
    task_completed: bool = False
):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    resistance_str = "yes" if first_task_resistance else "no"
    resumed_str = str(resumed) if resumed is not None else "N/A"
    completed_str = "yes" if task_completed else "no"
    
    log_entry = (
        f"[{timestamp}]\n"
        f"Inputs: Energy={energy_level}, ImportantDay={important_day}\n"
        f"Mode: {mode}\n"
        f"Input Friction: {input_friction}\n"
        f"First Task Resistance: {resistance_str}\n"
        f"Starter Task: {starter_task}\n"
        f"Action Prompt: {action_prompt}\n"
        f"Continuation: {continuation_prompt}\n"
        f"Fallback: {fallback_prompt}\n"
        f"Duration (min): {duration_minutes}\n"
        f"Stop Reason: {stop_reason}\n"
        f"Resumed: {resumed_str}\n"
        f"Task Completed: {completed_str}\n"
        f"Reason: {reason}\n"
        f"{'-' * 40}\n"
    )
    
    # Update behavioral profile
    log_data = {
        "duration_minutes": duration_minutes,
        "stop_reason": stop_reason,
        "resumed": resumed,
        "task_completed": task_completed,
        "input_friction": input_friction,
        "first_task_resistance": first_task_resistance
    }
    update_profile(log_data)
    log_execution_result(log_data)
    
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)
