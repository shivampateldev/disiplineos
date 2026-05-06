from typing import List, Dict
from models.timetable_models import TimeBlock, DailyTimetable
from models.task_models import Task, DailyPlan, TaskSegment
from datetime import datetime, timedelta
from state_manager import load_state, save_state
from services.failure_analyzer import detect_failure_pattern
from services.metrics_engine import load_metrics, save_metrics
from services.personalization_engine import get_personalization_strategy, apply_priority_control, apply_load_limits
from services.progression_engine import update_progression_metrics, should_inject_challenge, get_identity_message
from services.resilience_engine import detect_resilience_states, get_resilience_message, get_failure_reframing
from services.calendar_service import get_effective_timetable

def rebuild_minimal_day(state, storage):
    # Phase 10: Instant Recovery
    if not state.daily_plan:
        return
        
    current_time = datetime.now().strftime("%H:%M")
    assignments = state.daily_plan.get("block_assignments", {})
    
    new_assignments = {}
    for block_id, segments in assignments.items():
        # Block ID format: HH:MM_Name
        block_start = block_id.split("_")[0]
        if block_start < current_time:
            new_assignments[block_id] = segments # Keep history
        else:
            # Future blocks: keep only high priority (4+) or recovery
            minimal = [s for s in segments if s.get("priority", 0) >= 4]
            new_assignments[block_id] = minimal
            
    state.daily_plan["block_assignments"] = new_assignments
    state.recovery_needed = False
    state.integrity_score -= 5 # Cost of rebuild
    save_state(state)

def map_tasks_to_timetable(tasks: List[Task], timetable_blocks: List[TimeBlock]) -> DailyPlan:
    metrics_storage = load_metrics()
    
    # 1. Update Stats & Resilience (Phase 7/8)
    update_progression_metrics(metrics_storage)
    detect_resilience_states(metrics_storage)
    
    # 2. Get Personalization Strategy (Phase 6)
    strategy = get_personalization_strategy(metrics_storage)
    adaptation_log = []
    
    if strategy["adjustment_type"]:
        adaptation_log.append({
            "type": strategy["adjustment_type"],
            "reason": strategy["reason"],
            "effect": strategy["effect"]
        })

    # 3. Apply Priority Control
    sorted_tasks = apply_priority_control(tasks)
    
    # 4. Resilience Overrides (Phase 8)
    resilience_msg = get_resilience_message(metrics_storage)
    if resilience_msg:
        adaptation_log.append({
            "type": "Resilience Adjustment",
            "reason": "Maintaining system stability",
            "effect": resilience_msg
        })

    # 5. Apply Load Tuning + Resilience Factors
    load_multiplier = strategy["load_multiplier"] * metrics_storage.difficulty_baseline
    
    if metrics_storage.missed_day_flag:
        load_multiplier *= 0.9
        
    # Challenge Injection (Phase 7)
    if should_inject_challenge(metrics_storage) and not metrics_storage.missed_day_flag and not metrics_storage.chaotic_mode_flag:
        load_multiplier = min(1.2, load_multiplier * 1.15)
        metrics_storage.last_challenge_day = datetime.now().strftime("%Y-%m-%d")
        adaptation_log.append({
            "type": "Progression Challenge",
            "reason": "Execution consistency is high. Injecting growth workload.",
            "effect": "Increased load by 15% to test new capacity."
        })

    # Chaotic Mode Implementation (Phase 8)
    if metrics_storage.chaotic_mode_flag:
        load_multiplier = 0.3
        essential_tasks = [t for t in sorted_tasks if t.priority == 5][:2]
        if not essential_tasks:
            essential_tasks = sorted_tasks[:1]
        sorted_tasks = essential_tasks
        adaptation_log.append({
            "type": "CHAOTIC MODE",
            "reason": "System instability detected. Minimal mode active.",
            "effect": "Showing only 1-2 essential tasks."
        })

    load_multiplier = max(0.3 if metrics_storage.chaotic_mode_flag else 0.6, min(1.5, load_multiplier))
    tuned_tasks = apply_load_limits(sorted_tasks, load_multiplier)
    
    if len(tuned_tasks) < len(sorted_tasks):
        adaptation_log.append({
            "type": "Personalized Load Tuning",
            "reason": "Matching current performance capacity",
            "effect": f"Capped load to {len(tuned_tasks)} tasks"
        })
        sorted_tasks = tuned_tasks

    # Identity + Reframing (Phase 7/8)
    identity_msg = get_identity_message(metrics_storage)
    reframing_msg = get_failure_reframing(metrics_storage)
    
    adaptation_log.append({
        "type": "Identity Reinforcement",
        "reason": f"Current state: {metrics_storage.progression_state}",
        "effect": identity_msg
    })
    
    if reframing_msg:
        adaptation_log.append({
            "type": "Behavioral Reframing",
            "reason": "Addressing performance friction",
            "effect": reframing_msg
        })

    # Allocation Logic
    assignments = {block.id: [] for block in timetable_blocks}
    unassigned = []
    
    def get_duration(start: str, end: str) -> int:
        s = datetime.strptime(start, "%H:%M")
        e = datetime.strptime(end, "%H:%M")
        if e < s: e += timedelta(days=1)
        return int((e - s).total_seconds() / 60)
        
    block_remaining = {block.id: get_duration(block.start_time, block.end_time) for block in timetable_blocks}
    
    for task in sorted_tasks:
        remaining_task_duration = task.estimated_duration
        segment_index = 1
        
        # Try to fit into work blocks first
        for block in timetable_blocks:
            if block.activity_type == "work" and block_remaining[block.id] > 0:
                duration_to_assign = min(remaining_task_duration, block_remaining[block.id])
                segment = TaskSegment(
                    parent_task_id=task.id,
                    segment_id=f"{task.id}_s{segment_index}",
                    name=f"{task.name} (Part {segment_index})" if task.estimated_duration > duration_to_assign or segment_index > 1 else task.name,
                    duration=duration_to_assign,
                    assigned_block=block.id,
                    priority=task.priority
                )
                assignments[block.id].append(segment)
                block_remaining[block.id] -= duration_to_assign
                remaining_task_duration -= duration_to_assign
                segment_index += 1
                if remaining_task_duration <= 0: break
        
        if remaining_task_duration > 0:
            unassigned.append(task)
            
    plan = DailyPlan(block_assignments=assignments, unassigned_tasks=unassigned, adaptation_log=adaptation_log)
    return plan
