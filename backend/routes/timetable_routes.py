from fastapi import APIRouter, HTTPException
from models.timetable_models import TimeBlock
from services.timetable_engine import create_timetable
from state_manager import load_state, save_state
from typing import List

router = APIRouter()

@router.post("/create", response_model=List[TimeBlock])
def api_create_timetable(blocks: List[TimeBlock]):
    try:
        validated_blocks = create_timetable(blocks)
        state = load_state()
        state.timetable = [block.dict() for block in validated_blocks]
        save_state(state)
        return validated_blocks
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
