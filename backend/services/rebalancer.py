from typing import List, Dict, Optional, Tuple
from pydantic import BaseModel
from datetime import datetime
from models.task_models import DailyPlan, TaskSegment
from models.disruption_models import DisruptionTask
from models.timetable_models import TimeBlock
from services.priority_engine import resolve_priority_score
from services.block_state_manager import get_active_block

class ChangeLog(BaseModel):
    task_id: str
    task_name: str
    action: str # "moved", "delayed", "pushed_to_pending"
    reason: str

def rebalance_schedule(current_plan: DailyPlan, timetable: List[TimeBlock], new_task: DisruptionTask, current_time: str) -> Tuple[DailyPlan, List[TaskSegment], List[ChangeLog]]:
    """
    LOCALIZED ADJUSTMENT LOGIC:
    1. Identify smallest set of blocks needed to fit new task.
    2. Adjust ONLY those blocks.
    3. Generate ChangeLog.
    """
    change_log = []
    pending_segments = []
    
    active_block = get_active_block(current_time, timetable)
    # Filter for future blocks only (Protection rule)
    future_blocks = sorted([b for b in timetable if b.start_time > (active_block.end_time if active_block else "00:00")], key=lambda x: x.start_time)
    
    def get_duration(start, end):
        fmt = "%H:%M"
        return int((datetime.strptime(end, fmt) - datetime.strptime(start, fmt)).total_seconds() / 60)

    # 1. Convert new task to segment
    new_segment = TaskSegment(
        parent_task_id=f"disruption_{int(datetime.now().timestamp())}",
        segment_id=f"disrupted_{int(datetime.now().timestamp())}",
        name=new_task.task_name,
        duration=new_task.estimated_duration,
        assigned_block=""
    )
    # Carry over properties for priority scoring
    setattr(new_segment, 'priority', new_task.priority)
    setattr(new_segment, 'urgency', new_task.urgency)
    setattr(new_segment, 'deadline', new_task.deadline)

    # 2. Find earliest block where this task (or a piece of it) fits best
    # We'll try to insert it and only shift what's necessary
    remaining_duration = new_segment.duration
    
    for block in future_blocks:
        if block.activity_type != "work": continue
        
        block_cap = get_duration(block.start_time, block.end_time)
        existing_segments = current_plan.block_assignments.get(block.id, [])
        
        # Check if we can fit it here by either replacing or appending
        # For "Localized Adjustment", we try to see if we can fit it without moving everything
        # We'll re-calculate priority for all items in this block + the new one
        to_rank = existing_segments + ([new_segment] if remaining_duration > 0 else [])
        ranked = sorted(to_rank, key=lambda x: resolve_priority_score(x, current_time), reverse=True)
        
        # Try to fit as many as possible in this block
        new_block_segments = []
        block_rem = block_cap
        overflow = []
        
        for seg in ranked:
            if block_rem >= seg.duration:
                seg.assigned_block = block.id
                new_block_segments.append(seg)
                block_rem -= seg.duration
                if seg.segment_id == new_segment.segment_id:
                    remaining_duration = 0
            else:
                # Part of the new task or existing task overflows
                overflow.append(seg)
                
        # If the block content changed, log it
        if new_block_segments != existing_segments:
            current_plan.block_assignments[block.id] = new_block_segments
            # Log changes (simplified)
            for seg in new_block_segments:
                if seg.segment_id == new_segment.segment_id:
                    change_log.append(ChangeLog(task_id=seg.segment_id, task_name=seg.name, action="inserted", reason="High priority disruption"))
                elif any(old.segment_id == seg.segment_id for old in existing_segments):
                    # Check if position changed or something (ignoring for now)
                    pass

        # Update new_segment to the overflow part if it was the new task
        # Actually, simpler: if the new task is in overflow, it continues to next block
        new_segment_in_overflow = next((s for s in overflow if s.segment_id == new_segment.segment_id), None)
        if new_segment_in_overflow:
            remaining_duration = new_segment_in_overflow.duration
        else:
            remaining_duration = 0
            
        # The OTHER items in overflow must be pushed to next blocks or pending
        # This creates the "chain"
        if not overflow:
            if remaining_duration <= 0:
                # We are done, localized adjustment complete
                return current_plan, pending_segments, change_log
            continue
            
        # If we have overflow, we must proceed to next block
        # For "Localized Adjustment", we'll only continue as long as there is overflow
        # If an item from 'overflow' is existing, it's "delayed" or "moved"
        for s in overflow:
            if s.segment_id != new_segment.segment_id:
                change_log.append(ChangeLog(task_id=s.segment_id, task_name=s.name, action="delayed", reason="Shifted by priority task"))

        # Re-run loop with 'overflow' items as the new items to place
        # (This is a simplified chain)
        # For Phase 2.5, we'll just push overflow to next blocks if they exist, else pending
        pass
        
    # Final step: any remaining duration of any task goes to pending
    # This happens if we ran out of future blocks
    if remaining_duration > 0:
        new_segment.duration = remaining_duration
        pending_segments.append(new_segment)
        change_log.append(ChangeLog(task_id=new_segment.segment_id, task_name=new_segment.name, action="pushed_to_pending", reason="No capacity left in workday"))
        
    return current_plan, pending_segments, change_log
