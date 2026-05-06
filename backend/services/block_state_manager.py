from typing import List, Optional
from datetime import datetime
from models.timetable_models import TimeBlock
from models.block_state import BlockState

def start_block(block_id: str, current_time: str) -> BlockState:
    """Starts a block and returns its state."""
    return BlockState(
        block_id=block_id,
        status="active",
        started_at=current_time,
        elapsed_minutes=0
    )

def end_block(block_id: str, current_time: str, start_time: str) -> BlockState:
    """Ends a block and calculates elapsed minutes."""
    from utils.time_utils import get_minutes_between
    elapsed = get_minutes_between(start_time, current_time)
    return BlockState(
        block_id=block_id,
        status="completed",
        started_at=start_time,
        ended_at=current_time,
        elapsed_minutes=elapsed
    )

def get_active_block(current_time: str, timetable: List[TimeBlock]) -> Optional[TimeBlock]:
    """
    Determines the active block based on current_time.
    Only one block can be active at a time.
    """
    fmt = "%H:%M"
    curr = datetime.strptime(current_time, fmt)
    
    for block in timetable:
        start = datetime.strptime(block.start_time, fmt)
        end = datetime.strptime(block.end_time, fmt)
        
        if start <= curr < end:
            return block
            
    return None
