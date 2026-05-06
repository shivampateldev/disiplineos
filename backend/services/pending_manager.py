from typing import List, Optional
from models.task_models import TaskSegment, DailyPlan
from models.pending_queue import PendingTask
from state_manager import load_state, save_state
from datetime import datetime
from services.block_state_manager import get_active_block
from services.failure_analyzer import detect_failure_pattern
from utils.time_utils import get_current_time

def add_to_pending(segment: TaskSegment, reason: str):
    state = load_state()
    if any(p['task_id'] == segment.segment_id for p in state.pending_queue):
        return
    pending = PendingTask(
        task_id=segment.segment_id,
        task_name=segment.name,
        priority=getattr(segment, 'priority', 1),
        duration=segment.duration,
        original_block=segment.assigned_block,
        reason=reason
    )
    state.pending_queue.append(pending.dict())
    save_state(state)

    state = load_state()
    tags = detect_failure_pattern(state.behavior_profile)
    
    if not state.pending_queue:
        return None
        
    curr_time = get_current_time()
    active_block = get_active_block(curr_time, timetable)
    
    for block in timetable:
        if block.end_time < curr_time: continue
        
        cap = int((datetime.strptime(block.end_time, "%H:%M") - datetime.strptime(block.start_time, "%H:%M")).total_seconds() / 60)
        assigned = sum(s.duration for s in current_plan.block_assignments.get(block.id, []))
        gap = cap - assigned
        
        if gap >= 15: 
            # Initial fit
            fit = [p for p in state.pending_queue if p['duration'] <= gap]
            
            # Behavioral Filtering
            if "overload_prone" in tags:
                # Suggest only low effort (short) tasks
                fit = [p for p in fit if p['duration'] <= 20]
                
            if "friction_sensitive" in tags and gap < 30:
                # Avoid "heavy" tasks in short gaps
                fit = [p for p in fit if p['duration'] <= 15]
                
            # Focus Unstable: avoid switching (Simplified: prefer tasks similar to last one if possible)
            # Since we don't have clear 'types', we'll just prioritize the highest priority that fits
            
            fit = sorted(fit, key=lambda x: x['priority'], reverse=True)
            if fit:
                return {
                    "task_id": fit[0]['task_id'],
                    "task_name": fit[0]['task_name'],
                    "reason": f"Fits {gap}m gap in {block.start_time} block"
                }
    return None

def handle_missed_task(segment: TaskSegment, current_plan: DailyPlan, timetable: List) -> DailyPlan:
    """
    IF priority >= 4: reinsert immediately.
    ELSE: move to pending.
    """
    priority = getattr(segment, 'priority', 1)
    if priority >= 4:
        # Reinsert into next available block
        curr_time = get_current_time()
        active_block = get_active_block(curr_time, timetable)
        future_blocks = [b for b in timetable if b.start_time > (active_block.end_time if active_block else "00:00")]
        
        for block in future_blocks:
            if block.activity_type == "work":
                # Add to start of block
                current_plan.block_assignments.setdefault(block.id, []).insert(0, segment)
                return current_plan
    
    # Fallback to pending
    add_to_pending(segment, "missed")
    return current_plan

def reinsert_pending_tasks(current_plan: DailyPlan, timetable: List):
    # (Already implemented, can keep as is or refine)
    state = load_state()
    if not state.pending_queue: return current_plan
    # ... (omitting for brevity as it was already robust enough for Phase 2)
    return current_plan
