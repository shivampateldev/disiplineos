from models.timetable_models import TimeBlock, DailyTimetable, CalendarEvent
from typing import List
import json
import os

CALENDAR_FILE = "user_calendar.json"

def load_calendar() -> List[CalendarEvent]:
    if not os.path.exists(CALENDAR_FILE):
        return []
    with open(CALENDAR_FILE, "r") as f:
        data = json.load(f)
        return [CalendarEvent(**e) for e in data]

def save_calendar(events: List[CalendarEvent]):
    with open(CALENDAR_FILE, "w") as f:
        json.dump([e.dict() for e in events], f, indent=4)

def get_effective_timetable(timetable: DailyTimetable, date_str: str) -> List[TimeBlock]:
    events = load_calendar()
    daily_events = [e for e in events if e.date == date_str]
    
    effective_blocks = []
    
    # Simple override logic: events replace timetable blocks they overlap with
    # For now, we'll just add events and the planning engine will rebalance
    # But to follow "override", we should ideally mark timetable blocks as 'occluded'
    
    for block in timetable.blocks:
        occluded = False
        for event in daily_events:
            # Check overlap
            if event.start_time < block.end_time and event.end_time > block.start_time:
                occluded = True
                break
        
        if not occluded:
            effective_blocks.append(block)
            
    # Add events as 'fixed' blocks
    for event in daily_events:
        effective_blocks.append(TimeBlock(
            id=event.id,
            name=f"Event: {event.name}",
            start_time=event.start_time,
            end_time=event.end_time,
            activity_type="fixed",
            is_flexible=False
        ))
        
    return sorted(effective_blocks, key=lambda x: x.start_time)
