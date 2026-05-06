from typing import List
from models.task_models import Task, TaskSegment

def start_task(task_id: str, segments: List[TaskSegment]) -> List[TaskSegment]:
    """Sets a task segment to in_progress."""
    for segment in segments:
        if segment.segment_id == task_id:
            segment.status = "in_progress"
        elif segment.status == "in_progress":
            segment.status = "not_started" # Only one in_progress
    return segments

def update_task_time(task_id: str, segments: List[TaskSegment], minutes: int) -> List[TaskSegment]:
    """Updates time spent on a task segment."""
    for segment in segments:
        if segment.segment_id == task_id:
            segment.time_spent += minutes
    return segments

def complete_task(task_id: str, segments: List[TaskSegment]) -> List[TaskSegment]:
    """Sets a task segment to completed."""
    for segment in segments:
        if segment.segment_id == task_id:
            segment.status = "completed"
    return segments
