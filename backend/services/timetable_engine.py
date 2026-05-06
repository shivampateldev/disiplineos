from typing import List
from datetime import datetime
from models.timetable_models import TimeBlock

def validate_timetable(blocks: List[TimeBlock]) -> bool:
    """
    Ensures no overlapping blocks.
    """
    # Sort blocks by start time
    sorted_blocks = sorted(blocks, key=lambda x: x.start_time)
    
    for i in range(len(sorted_blocks) - 1):
        current_end = datetime.strptime(sorted_blocks[i].end_time, "%H:%M")
        next_start = datetime.strptime(sorted_blocks[i+1].start_time, "%H:%M")
        
        if current_end > next_start:
            return False
            
    return True

def create_timetable(blocks: List[TimeBlock]) -> List[TimeBlock]:
    """
    Validates and returns the timetable.
    """
    if not validate_timetable(blocks):
        raise ValueError("Timetable has overlapping blocks")
    return blocks
