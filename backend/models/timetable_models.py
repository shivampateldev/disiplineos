from pydantic import BaseModel
from typing import List, Optional

class TimeBlock(BaseModel):
    id: str
    name: str
    start_time: str # "HH:MM"
    end_time: str
    activity_type: str # "work", "fixed", "recovery", "sleep", "buffer"
    is_flexible: bool = True

class DailyTimetable(BaseModel):
    blocks: List[TimeBlock] = []
    wake_time: str = "07:00"
    sleep_time: str = "23:00"
    preferences: List[str] = [] # ["gym", "reading", "meditation"]

class CalendarEvent(BaseModel):
    id: str
    name: str
    start_time: str
    end_time: str
    date: str # "YYYY-MM-DD"
