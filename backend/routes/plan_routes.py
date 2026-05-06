from fastapi import APIRouter
from models.request_models import PlanRequest, FeedbackRequest
from models.response_models import PlanResponse, PlanDetails
from services.rule_engine.rule_engine import determine_mode, CalibrationConfig
from services.plan_generator.plan_generator import generate_plan_details
from state_manager import load_state, update_calibration, UserState
from utils.logger import log_execution

router = APIRouter()

@router.post("/generate-plan", response_model=PlanResponse)
def generate_plan(request: PlanRequest):
    # Load user state and map to CalibrationConfig
    state = load_state()
    cal_config = CalibrationConfig(
        push_bias=state.push_bias,
        recovery_bias=state.recovery_bias,
        strain_sensitivity=state.strain_sensitivity
    )

    # Determine the mode based on inputs and calibration
    mode, reason = determine_mode(
        energy_level=request.energy_level,
        important_day=request.important_day,
        calibration=cal_config
    )
    
    # Generate the plan details based on the mode and user tasks
    plan_dict = generate_plan_details(
        mode=mode, 
        energy=request.energy_level,
        important_day=request.important_day,
        user_tasks=request.tasks
    )
    
    # Construct the response
    response = PlanResponse(
        mode=mode,
        reason=reason,
        plan=PlanDetails(**plan_dict)
    )

    # Initial log (without feedback yet)
    log_execution(
        energy_level=request.energy_level,
        important_day=request.important_day,
        mode=mode,
        input_friction=request.input_friction,
        first_task_resistance=False, # Default until feedback
        reason=reason,
        starter_task=plan_dict.get("starter_task"),
        action_prompt=plan_dict.get("action_prompt"),
        continuation_prompt=plan_dict.get("continuation_prompt"),
        fallback_prompt=plan_dict.get("fallback_prompt")
    )
    
    return response

@router.post("/feedback")
def handle_feedback(request: FeedbackRequest):
    # Load state to get the reasoning (this is a bit hacky but for logging purposes)
    # In a real app, we might store the session ID to link them
    state = load_state()
    
    new_state = update_calibration(
        mode=request.mode,
        energy_level=request.energy_level,
        was_accurate=request.was_accurate,
        followed_plan=request.followed_plan
    )
    
    # Generate intervention if stop_reason is provided
    intervention = None
    if request.stop_reason and request.stop_reason != "none":
        from services.plan_generator.plan_generator import get_intervention
        intervention = get_intervention(request.stop_reason, request.last_task)

    # Log the updated metrics
    log_execution(
        energy_level=request.energy_level,
        important_day=False, # We don't have this in feedback, but it's okay for now
        mode=request.mode,
        input_friction="low", # Not captured in feedback
        first_task_resistance=request.first_task_resistance,
        duration_minutes=request.duration_minutes,
        stop_reason=request.stop_reason,
        resumed=request.resumed,
        reason="Feedback received"
    )
    
    return {
        "status": "success", 
        "new_state": new_state.dict(),
        "intervention": intervention
    }
