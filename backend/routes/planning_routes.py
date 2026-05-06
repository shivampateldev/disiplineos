from fastapi import APIRouter, HTTPException
from models.task_models import Task, DailyPlan, TaskSegment
from models.timetable_models import TimeBlock
from models.disruption_models import DisruptionTask
from services.planning_engine import map_tasks_to_timetable
from services.rebalancer import rebalance_schedule
from services.pending_manager import add_to_pending, reinsert_pending_tasks
from integration.execution_bridge import activate_execution_for_block, get_current_execution_context
from services.task_progress_manager import start_task, complete_task
from services.personalization_engine import get_personalization_strategy, apply_priority_control, apply_load_limits
from services.resilience_engine import log_identity_confirmation, update_system_integrity, generate_wake_math, get_integrity_status
from services.metrics_engine import log_action, update_retention, get_daily_summary, load_metrics, save_metrics
from services.planning_engine import rebuild_minimal_day, submit_plan
from services.timetable_builder import generate_default_timetable, parse_natural_language_timetable
from services.telemetry_engine import log_telemetry_event, run_iteration_loop, get_system_tuning_status
from services.onboarding_engine import update_onboarding_state, get_onboarding_config, log_raw_friction, get_core_kpis, get_presence_config
from services.calendar_service import get_effective_timetable, load_calendar, save_calendar
from models.timetable_models import TimeBlock, DailyTimetable, CalendarEvent
from state_manager import load_state, save_state
from utils.time_utils import get_current_time
from services.failure_analyzer import detect_failure_pattern
from typing import List
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/create_plan", response_model=DailyPlan)
def api_create_plan(tasks: List[Task]):
    state = load_state()
    if not state.full_timetable:
        raise HTTPException(status_code=400, detail="Timetable must be created first")
    
    today = datetime.now().strftime("%Y-%m-%d")
    state.last_plan_date = today
    state.session_count += 1
    
    # Use effective timetable (accounting for calendar overrides)
    timetable_obj = DailyTimetable(**state.full_timetable)
    effective_blocks = get_effective_timetable(timetable_obj, today)
    
    plan = map_tasks_to_timetable(tasks, effective_blocks)
    state.daily_plan = plan.dict()
    save_state(state)
    
    # Metrics (Phase 5)
    log_action("submitted_plan")
    
    return plan

@router.get("/timeline")
def get_timeline():
    # Phase 11 & 12: Loop & Onboarding
    update_onboarding_state()
    run_iteration_loop()
    log_telemetry_event("session_start")
    
    state = load_state()
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # Metrics (Phase 5)
    storage = update_retention()
    summary = get_daily_summary()
    real_streak = storage.streak_count
    
    missed_yesterday = False
    if state.last_plan_date and state.last_plan_date == yesterday:
        pass
    elif state.last_plan_date and state.last_plan_date < yesterday:
        missed_yesterday = True

    onboarding_msg = None
    if state.session_count == 0:
        onboarding_msg = "Welcome. Define your day in 2 lines. We'll handle the rest."
    elif state.session_count == 1:
        onboarding_msg = "Highlight: We've tuned today's plan based on yesterday's execution."
    elif state.session_count == 2:
        onboarding_msg = "You're building a pattern. Stay consistent."

    return {
        "full_timetable": state.full_timetable,
        "daily_plan": state.daily_plan,
        "pending_queue": state.pending_queue,
        "last_rebalance_time": state.last_rebalance_time,
        "missed_yesterday": missed_yesterday,
        "onboarding_msg": onboarding_msg,
        "session_count": real_streak,
        "performance_summary": summary,
        "progression_state": storage.progression_state,
        "trajectory_signal": storage.trajectory_signal,
        "integrity_score": state.integrity_score,
        "integrity_status": get_integrity_status(state.integrity_score),
        "recovery_needed": state.recovery_needed,
        "tuning_status": get_system_tuning_status(),
        "onboarding_config": get_onboarding_config(),
        "presence_config": get_presence_config()
    }

@router.post("/reflect")
def api_reflect(data: dict):
    success = data.get("task_completed", False)
    state = load_state()
    today = datetime.now().strftime("%Y-%m-%d")
    state.last_reflection_date = today
    
    # Phase 14-15: Identity Anchors
    from services.onboarding_engine import get_identity_anchor
    event_type = "task_complete" if success else "recovery"
    msg = get_identity_anchor(event_type)
    
    log_action("completed_feedback")
    log_telemetry_event("reflection_logged", {"success": success})
    
    save_state(state)
    return {"message": msg}

@router.get("/metrics/today")
def api_metrics_today():
    return get_daily_summary()

@router.get("/metrics/summary")
def api_metrics_summary():
    storage = load_metrics()
    return storage.daily_history

@router.get("/metrics/streak")
def api_metrics_streak():
    storage = load_metrics()
    return {"streak": storage.streak_count}

@router.get("/current-context")
def get_context():
    curr_time = get_current_time()
    context = get_current_execution_context(curr_time)
    if not context:
        raise HTTPException(status_code=404, detail="No active context found")
    return context

@router.post("/disruption/add")
def add_disruption(disruption: DisruptionTask):
    state = load_state()
    if not state.daily_plan:
        raise HTTPException(status_code=400, detail="No active plan to rebalance")
        
    curr_time = get_current_time()
    if state.last_rebalance_time:
        last = datetime.fromisoformat(state.last_rebalance_time)
        if datetime.now() - last < timedelta(minutes=10):
            segment = TaskSegment(
                parent_task_id=f"cooldown_{int(datetime.now().timestamp())}",
                segment_id=f"cooldown_{int(datetime.now().timestamp())}",
                name=disruption.task_name,
                duration=disruption.estimated_duration,
                assigned_block=""
            )
            setattr(segment, 'priority', disruption.priority)
            add_to_pending(segment, "cooldown_active")
            return {"status": "cooldown_active", "message": "Cooldown active. Task added to pending queue."}

    timetable = [TimeBlock(**b) for b in state.timetable]
    current_plan = DailyPlan(**state.daily_plan)
    updated_plan, pending, change_log = rebalance_schedule(current_plan, timetable, disruption, curr_time)
    
    for s in pending:
        add_to_pending(s, "displaced")
        
    state.daily_plan = updated_plan.dict()
    state.last_rebalance_time = datetime.now().isoformat()
    save_state(state)
    
    return {
        "daily_plan": updated_plan,
        "change_log": [c.dict() for c in change_log]
    }

@router.get("/pending")
def get_pending():
    state = load_state()
    return state.pending_queue

@router.post("/pending/reinsert")
def api_reinsert_pending():
    state = load_state()
    if not state.daily_plan:
        raise HTTPException(status_code=400, detail="No active plan")
    timetable = [TimeBlock(**b) for b in state.timetable]
    current_plan = DailyPlan(**state.daily_plan)
    updated_plan = reinsert_pending_tasks(current_plan, timetable)
    state.daily_plan = updated_plan.dict()
    save_state(state)
    return updated_plan

@router.get("/behavior-profile")
def get_profile():
    state = load_state()
    return state.behavior_profile

@router.get("/behavior-tags")
def get_tags():
    state = load_state()
    tags = detect_failure_pattern(state.behavior_profile)
    return tags

@router.post("/activate-block")
def activate_block(block_id: str):
    state = load_state()
    if not state.timetable or not state.daily_plan:
        raise HTTPException(status_code=400, detail="Plan must be created first")
    block_dict = next((b for b in state.timetable if b["id"] == block_id), None)
    if not block_dict:
        raise HTTPException(status_code=404, detail="Block not found")
    tasks_dicts = state.daily_plan["block_assignments"].get(block_id, [])
    block = TimeBlock(**block_dict)
    tasks = [TaskSegment(**t) for t in tasks_dicts]
    result = activate_execution_for_block(block, tasks)
    return result

@router.post("/task/start")
def api_start_task(task_id: str, block_id: str):
    state = load_state()
    if not state.daily_plan:
        raise HTTPException(status_code=400, detail="Plan not found")
    segments_dicts = state.daily_plan["block_assignments"].get(block_id, [])
    segments = [TaskSegment(**s) for s in segments_dicts]
    updated_segments = start_task(task_id, segments)
    state.daily_plan["block_assignments"][block_id] = [s.dict() for s in updated_segments]
    save_state(state)
    
    # Phase 11
    log_telemetry_event("task_start", {"delay": 0})
    
    return {"status": "success"}

@router.post("/task/complete")
def api_complete_task(task_id: str, block_id: str):
    state = load_state()
    if not state.daily_plan:
        raise HTTPException(status_code=400, detail="Plan not found")
    segments_dicts = state.daily_plan["block_assignments"].get(block_id, [])
    segments = [TaskSegment(**s) for s in segments_dicts]
    updated_segments = complete_task(task_id, segments)
    state.daily_plan["block_assignments"][block_id] = [s.dict() for s in updated_segments]
    save_state(state)
    
    # Phase 11
    log_telemetry_event("task_complete")
    
    # Phase 14-15: Reinforcement
    from services.onboarding_engine import get_identity_anchor
    message = get_identity_anchor("task_complete")
    
    return {"status": "success", "message": message}

@router.post("/confirm_identity")
def api_confirm_identity(confirmed: bool):
    storage = load_metrics()
    log_identity_confirmation(storage, confirmed)
    save_metrics(storage)
    return {"status": "success"}

@router.post("/timetable/build")
def api_build_timetable(inputs: dict):
    state = load_state()
    timetable = generate_default_timetable(inputs)
    state.full_timetable = timetable.dict()
    state.lifestyle_preferences = timetable.preferences
    save_state(state)
    return timetable

@router.post("/timetable/parse")
def api_parse_timetable(data: dict):
    text = data.get("text", "")
    parsed = parse_natural_language_timetable(text)
    return parsed

@router.get("/timetable")
def api_get_timetable():
    state = load_state()
    return state.full_timetable

@router.post("/calendar/event")
def api_add_calendar_event(event: CalendarEvent):
    events = load_calendar()
    events.append(event)
    save_calendar(events)
    return {"status": "success"}

@router.post("/wake_up")
def api_wake_up(answer: str = ""):
    state = load_state()
    if answer != state.wake_verification_code:
        raise HTTPException(status_code=400, detail="Calculation incorrect")
    state.wake_up_confirmed = True
    state.wake_verification_code = ""
    save_state(state)
    log_action("wake_up_confirmed")
    log_telemetry_event("wake_up_attempt", {"success": True})
    log_telemetry_event("first_action")
    return {"status": "success"}

@router.get("/wake_up/status")
def api_get_wake_up_status():
    state = load_state()
    if not state.wake_up_confirmed and not state.wake_verification_code:
        math = generate_wake_math()
        state.wake_verification_code = math["answer"]
        state.lifestyle_preferences.append(math["question"]) # Hacky storage for question
        save_state(state)
    
    question = state.lifestyle_preferences[-1] if not state.wake_up_confirmed else ""
    return {
        "confirmed": state.wake_up_confirmed,
        "question": question
    }

    state = load_state()
    storage = load_metrics()
    rebuild_minimal_day(state, storage)
    log_telemetry_event("salvage")
    return {"status": "success"}

@router.post("/quick_start")
def api_quick_start(data: dict):
    # Phase 13: Combined flow to reduce morning friction (Top Failure: After Wake)
    # Goal: Max 1 decision to start the day
    tasks = data.get("tasks", [])
    energy = data.get("energy_level", "steady")
    
    # 1. Ensure timetable exists (rebuild if needed)
    rebuild_minimal_day()
    
    # 2. Direct submit (bypassing multiple confirmation screens)
    from services.planning_engine import submit_plan
    result = submit_plan(tasks, energy)
    
    # Phase 15: Session Start
    from datetime import datetime
    metrics = load_metrics()
    metrics.current_session_start = datetime.now().isoformat()
    metrics.session_counters = {"nudges": 0, "identity": 0}
    save_metrics(metrics)
    
    log_telemetry_event("quick_start_used")
    return result

@router.get("/integrity")
def api_get_integrity():
    state = load_state()
    return {"integrity": state.integrity_score}

@router.post("/feedback/friction")
def api_log_friction(data: dict):
    question = data.get("question", "General")
    answer = data.get("answer", "")
    log_raw_friction(question, answer)
    return {"status": "success"}

@router.get("/admin/kpis")
def api_get_kpis():
    return get_core_kpis()

@router.post("/presence/mode")
def api_set_presence_mode(data: dict):
    mode = data.get("mode", "normal")
    metrics = load_metrics()
    metrics.presence_mode = mode
    save_metrics(metrics)
    return {"status": "success", "mode": mode}

@router.post("/telemetry/nudge")
def api_log_nudge():
    metrics = load_metrics()
    metrics.session_counters["nudges"] += 1
    save_metrics(metrics)
    return {"status": "success"}
