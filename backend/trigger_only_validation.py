import sys
import os

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.request_models import PlanRequest, FeedbackRequest
from routes.plan_routes import generate_plan, handle_feedback

def run_trigger_only_validation():
    # Ensure log is fresh
    if os.path.exists("execution_history.log"):
        os.remove("execution_history.log")
        
    print("=== RUNNING TRIGGER-ONLY VALIDATION ===\n")
    
    # --- SESSION 1: Trigger leads to momentum ---
    print("SESSION 1: Strong Trigger Response")
    req1 = PlanRequest(
        energy_level=5,
        important_day=True,
        tasks=["Complex Project"],
        input_friction="low"
    )
    res1 = generate_plan(req1)
    print(f"TRIGGER: {res1.plan.action_prompt}")
    
    # Simulate user working for 15 minutes
    fb1 = FeedbackRequest(
        mode="Steady",
        energy_level=5,
        was_accurate=True,
        followed_plan="yes",
        first_task_resistance=False,
        duration_minutes=15
    )
    handle_feedback(fb1)
    print("Result: Worked for 15 min.\n")

    # --- SESSION 2: Trigger leads to early stall ---
    print("SESSION 2: Trigger Start but Early Stall")
    req2 = PlanRequest(
        energy_level=3,
        important_day=False,
        tasks=["Heavy Research"],
        input_friction="medium"
    )
    res2 = generate_plan(req2)
    print(f"TRIGGER: {res2.plan.action_prompt}")
    
    # Simulate user working for only 2 minutes
    fb2 = FeedbackRequest(
        mode="Recovery",
        energy_level=3,
        was_accurate=True,
        followed_plan="partial",
        first_task_resistance=False,
        duration_minutes=2
    )
    handle_feedback(fb2)
    print("Result: Stopped after 2 min.\n")

    # --- SESSION 3: Trigger Failure ---
    print("SESSION 3: Trigger Resistance (No start)")
    req3 = PlanRequest(
        energy_level=2,
        important_day=True,
        tasks=["Fix critical bug"],
        input_friction="high"
    )
    res3 = generate_plan(req3)
    print(f"TRIGGER: {res3.plan.action_prompt}")
    
    # Simulate user unable to start
    fb3 = FeedbackRequest(
        mode="Recovery",
        energy_level=2,
        was_accurate=False,
        followed_plan="no",
        first_task_resistance=True,
        duration_minutes=0
    )
    handle_feedback(fb3)
    print("Result: Did not start.\n")

    print("=== RAW LOGS (The Data) ===\n")
    with open("execution_history.log", "r") as f:
        print(f.read())

if __name__ == "__main__":
    run_trigger_only_validation()
