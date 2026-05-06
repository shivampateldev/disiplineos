import sys
import os

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.request_models import PlanRequest, FeedbackRequest
from routes.plan_routes import generate_plan, handle_feedback

def test_generated_starters():
    print("=== TESTING GENERATED MICRO-STARTERS ===\n")
    
    # --- TEST 1: Debug Micro-starter ---
    print("TEST 1: Debug/Fix Micro-starter")
    req1 = PlanRequest(
        energy_level=3,
        important_day=True,
        tasks=["Fix login bug", "Implement Auth", "Rewrite API"],
        input_friction="low"
    )
    res1 = generate_plan(req1)
    print(f"Starter Task: {res1.plan.starter_task}")
    print(f"Action Prompt: {res1.plan.action_prompt}\n")

    # --- TEST 2: Study Micro-starter ---
    print("TEST 2: Study/Read Micro-starter")
    req2 = PlanRequest(
        energy_level=4,
        important_day=False,
        tasks=["Study ML Chapter 5", "Research new framework"],
        input_friction="low"
    )
    res2 = generate_plan(req2)
    print(f"Starter Task: {res2.plan.starter_task}")
    print(f"Action Prompt: {res2.plan.action_prompt}\n")

if __name__ == "__main__":
    test_generated_starters()
