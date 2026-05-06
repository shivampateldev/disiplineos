from models.timetable_models import TimeBlock, DailyTimetable
from typing import List, Dict
import uuid
import re
from datetime import datetime

def parse_time(time_str: str) -> str:
    # Normalize 7am, 7:30pm, 17:00 etc to HH:MM
    time_str = time_str.lower().strip()
    match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', time_str)
    if not match: return "08:00"
    
    hour = int(match.group(1))
    minute = int(match.group(2)) if match.group(2) else 0
    period = match.group(3)
    
    if period == 'pm' and hour < 12: hour += 12
    if period == 'am' and hour == 12: hour = 0
    
    return f"{hour:02d}:{minute:02d}"

def parse_natural_language_timetable(text: str) -> Dict:
    # Simple extraction logic for Phase 9
    wake = re.search(r'wake\s*(?:up)?\s*(?:at|@)?\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)', text, re.I)
    sleep = re.search(r'sleep\s*(?:at|@)?\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)', text, re.I)
    work = re.findall(r'work\s*(?:from)?\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\s*(?:to|-)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)', text, re.I)
    gym = re.search(r'gym|workout|exercise', text, re.I)
    read = re.search(r'read|reading', text, re.I)
    
    recovery = []
    if gym: recovery.append("gym")
    if read: recovery.append("reading")
    
    return {
        "wake_time": parse_time(wake.group(1)) if wake else "07:00",
        "sleep_time": parse_time(sleep.group(1)) if sleep else "23:00",
        "work_slots": [{"start": parse_time(s), "end": parse_time(e)} for s, e in work],
        "fixed_commitments": [],
        "recovery_prefs": recovery
    }

def generate_default_timetable(inputs: Dict) -> DailyTimetable:
    # Inputs: wake_time, sleep_time, fixed_commitments, work_slots, recovery_prefs
    wake = inputs.get("wake_time", "07:00")
    sleep = inputs.get("sleep_time", "23:00")
    fixed = inputs.get("fixed_commitments", []) # list of {name, start, end}
    work_slots = inputs.get("work_slots", []) # list of {start, end}
    recovery_prefs = inputs.get("recovery_prefs", [])
    
    blocks = []
    
    # 1. Sleep Block
    blocks.append(TimeBlock(
        id=str(uuid.uuid4()),
        name="Sleep",
        start_time=sleep,
        end_time=wake,
        activity_type="sleep",
        is_flexible=False
    ))
    
    # 2. Fixed Commitments
    for f in fixed:
        blocks.append(TimeBlock(
            id=str(uuid.uuid4()),
            name=f["name"],
            start_time=f["start"],
            end_time=f["end"],
            activity_type="fixed",
            is_flexible=False
        ))
        
    # 3. Deep Work Slots
    for w in work_slots:
        blocks.append(TimeBlock(
            id=str(uuid.uuid4()),
            name="Deep Work",
            start_time=w["start"],
            end_time=w["end"],
            activity_type="work",
            is_flexible=True
        ))
        
    # 4. Lifestyle Blocks (Recovery)
    # Simple logic: put a recovery block after the first work slot if exists
    if recovery_prefs and work_slots:
        first_work_end = work_slots[0]["end"]
        # Add 1 hour recovery
        end_h, end_m = map(int, first_work_end.split(":"))
        rec_end = f"{(end_h + 1)%24:02d}:{end_m:02d}"
        blocks.append(TimeBlock(
            id=str(uuid.uuid4()),
            name=recovery_prefs[0].capitalize(),
            start_time=first_work_end,
            end_time=rec_end,
            activity_type="recovery",
            is_flexible=True
        ))
        
    return DailyTimetable(
        blocks=blocks,
        wake_time=wake,
        sleep_time=sleep,
        preferences=recovery_prefs
    )
