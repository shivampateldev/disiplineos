from typing import List, Optional
from models.timetable_models import TimeBlock
from models.task_models import Task, TaskSegment, DailyPlan
from services.plan_generator.plan_generator import generate_plan_details
from services.block_state_manager import get_active_block
from services.pending_manager import handle_missed_task, suggest_pending_tasks
from services.failure_analyzer import detect_failure_pattern
from utils.time_utils import get_block_remaining_time
from state_manager import load_state, save_state

def get_current_execution_context(current_time: str):
    state = load_state()
    if not state.timetable: return None
    timetable = [TimeBlock(**b) for b in state.timetable]
    active_block = get_active_block(current_time, timetable)
    
    if state.daily_plan:
        plan_changed = False
        daily_plan = DailyPlan(**state.daily_plan)
        for block in timetable:
            if block.end_time < current_time:
                segments = daily_plan.block_assignments.get(block.id, [])
                remaining_segments = []
                for s in segments:
                    if s.status != "completed":
                        daily_plan = handle_missed_task(s, daily_plan, timetable)
                        plan_changed = True
                    else:
                        remaining_segments.append(s)
                daily_plan.block_assignments[block.id] = remaining_segments
        if plan_changed:
            state.daily_plan = daily_plan.dict()
            save_state(state)

    suggested = None
    if state.daily_plan:
        suggested = suggest_pending_tasks(DailyPlan(**state.daily_plan), timetable)

    if not active_block:
        return {"active_block": None, "current_task": None, "remaining_time": 0, "task_progress": "N/A", "suggested_task": suggested}
        
    segments_dicts = state.daily_plan["block_assignments"].get(active_block.id, [])
    segments = [TaskSegment(**s) for s in segments_dicts]
    current_segment = next((s for s in segments if s.status != "completed"), None)
    remaining_time = get_block_remaining_time(active_block.end_time, current_time)
    
    total = len(segments)
    completed = len([s for s in segments if s.status == "completed"])
    progress = f"{completed}/{total} tasks" if total > 0 else "0 tasks"
    
    return {
        "active_block": active_block,
        "current_task": current_segment,
        "remaining_time": remaining_time,
        "task_progress": progress,
        "suggested_task": suggested
    }

def activate_execution_for_block(block: TimeBlock, tasks: List[TaskSegment]):
    state = load_state()
    raw_tags = detect_failure_pattern(state.behavior_profile)
    
    # Tag Priority Hierarchy
    active_tag = None
    hierarchy = ["overload_prone", "friction_sensitive", "focus_unstable", "engagement_unstable"]
    for t in hierarchy:
        if t in raw_tags:
            active_tag = t
            break

    adaptation_log = []
    
    # 1. Base Mode Selection
    if block.priority_level >= 4:
        mode = "Push"
    elif block.activity_type == "rest":
        mode = "Recovery"
    else:
        mode = "Steady"
        
    # 2. Adaptive Mode Downgrade (Guardrail: Max 1 level)
    if active_tag == "overload_prone" and mode == "Push":
        mode = "Steady"
        adaptation_log.append({
            "adaptation_type": "Mode Downgrade",
            "reason": "Repeated overload signals",
            "effect": "Downgraded Push → Steady to prevent burnout"
        })
        
    # 3. Adaptive Parameter tuning
    energy = 7
    if active_tag == "overload_prone":
        energy = 5
        adaptation_log.append({
            "adaptation_type": "Conservative Estimation",
            "reason": "Overload prone history",
            "effect": "Reduced energy threshold to 5/10"
        })
        
    task_names = [t.name for t in tasks]
    if active_tag == "focus_unstable":
        if len(task_names) > 2:
            task_names = task_names[:2]
            adaptation_log.append({
                "adaptation_type": "Focus Narrowing",
                "reason": "Focus unstable pattern detected",
                "effect": f"Hidden {len(tasks)-2} tasks to reduce switching overhead"
            })
        
    execution_plan = generate_plan_details(
        mode=mode,
        energy=energy,
        important_day=(block.priority_level >= 4),
        user_tasks=task_names
    )
    
    execution_plan["adapted"] = len(raw_tags) > 0
    execution_plan["adaptation_log"] = adaptation_log
    
    return execution_plan
