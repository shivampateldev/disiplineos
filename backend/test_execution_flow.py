import sys
import os
import json

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.request_models import PlanRequest, FeedbackRequest
from routes.plan_routes import generate_plan, handle_feedback

def run_simulated_test():
    print("=== SIMULATED TEST RUN ===\n")
    
    # 1. Morning Input (Low energy, High friction)
    print("Morning Phase: User is tired, high friction input...")
    morning_request = PlanRequest(
        energy_level=3,
        important_day=True,
        tasks=["Review critical PR", "Fix bug #123", "Team meeting"],
        input_friction="high"
    )
    
    plan_response = generate_plan(morning_request)
    print(f"Generated Mode: {plan_response.mode}")
    print(f"Reason: {plan_response.reason}")
    print(f"Plan Tasks: {plan_response.plan.tasks}\n")
    
    # 2. Evening Feedback (Resistance encountered)
    print("Evening Phase: Feedback with First Task Resistance...")
    feedback_request = FeedbackRequest(
        mode=plan_response.mode,
        energy_level=3,
        was_accurate=True,
        followed_plan="partial",
        first_task_resistance=True
    )
    
    feedback_response = handle_feedback(feedback_request)
    print(f"Feedback Status: {feedback_response['status']}")
    print(f"New Bias: {feedback_response['new_state']['push_bias']}\n")

    # 3. Read the log
    print("=== RAW LOG OUTPUT ===\n")
    with open("execution_history.log", "r") as f:
        print(f.read())

if __name__ == "__main__":
    run_simulated_test()
