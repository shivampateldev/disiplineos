import sys
import os

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.request_models import PlanRequest, FeedbackRequest
from routes.plan_routes import generate_plan, handle_feedback

def run_failure_analysis_validation():
    # Ensure log is fresh
    if os.path.exists("execution_history.log"):
        os.remove("execution_history.log")
        
    print("=== RUNNING PHASE 12.5: FAILURE ANALYSIS ===\n")
    
    # --- SESSION 1: Friction-based Failure ---
    print("SESSION 1: Friction-based Failure")
    res1 = generate_plan(PlanRequest(energy_level=4, important_day=True, tasks=["Complex Code"]))
    handle_feedback(FeedbackRequest(
        mode="Steady", energy_level=4, was_accurate=True, followed_plan="partial",
        first_task_resistance=False, duration_minutes=3, stop_reason="got stuck"
    ))
    print("Result: 3 min, Reason: got stuck\n")

    # --- SESSION 2: Distraction-based Failure ---
    print("SESSION 2: Distraction-based Failure")
    res2 = generate_plan(PlanRequest(energy_level=5, important_day=False, tasks=["Email team"]))
    handle_feedback(FeedbackRequest(
        mode="Steady", energy_level=5, was_accurate=True, followed_plan="partial",
        first_task_resistance=False, duration_minutes=1, stop_reason="got distracted"
    ))
    print("Result: 1 min, Reason: got distracted\n")

    # --- SESSION 3: Difficulty-based Failure ---
    print("SESSION 3: Difficulty-based Failure")
    res3 = generate_plan(PlanRequest(energy_level=3, important_day=True, tasks=["Deep Research"]))
    handle_feedback(FeedbackRequest(
        mode="Recovery", energy_level=3, was_accurate=True, followed_plan="partial",
        first_task_resistance=False, duration_minutes=6, stop_reason="felt too hard"
    ))
    print("Result: 6 min, Reason: felt too hard\n")

    # --- SESSION 4: Success ---
    print("SESSION 4: Success")
    res4 = generate_plan(PlanRequest(energy_level=8, important_day=True, tasks=["Building API"]))
    handle_feedback(FeedbackRequest(
        mode="Push", energy_level=8, was_accurate=True, followed_plan="yes",
        first_task_resistance=False, duration_minutes=20, stop_reason="none"
    ))
    print("Result: 20 min, Reason: none\n")

    print("=== RAW LOGS (The Evidence) ===\n")
    with open("execution_history.log", "r") as f:
        print(f.read())

if __name__ == "__main__":
    run_failure_analysis_validation()
