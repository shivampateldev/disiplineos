import sys
import os

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.request_models import PlanRequest, FeedbackRequest
from routes.plan_routes import generate_plan, handle_feedback

def run_layered_initiation_tests():
    # Ensure log is fresh
    if os.path.exists("execution_history.log"):
        os.remove("execution_history.log")
        
    print("=== RUNNING LAYERED INITIATION TESTS ===\n")
    
    # --- TEST 1: Single Line Trigger ---
    print("TEST 1: Single Line Trigger (Low Energy)")
    req1 = PlanRequest(
        energy_level=3,
        important_day=True,
        tasks=["Complex Project", "Research frameworks"],
        input_friction="low"
    )
    res1 = generate_plan(req1)
    print(f"TRIGGER (Layer 1): {res1.plan.action_prompt}")
    print(f"FALLBACK (Layer 2): {res1.plan.fallback_prompt}")
    print(f"CONTINUATION (Layer 3): {res1.plan.continuation_prompt}\n")

    # --- TEST 2: High Energy Trigger ---
    print("TEST 2: Single Line Trigger (High Energy)")
    req2 = PlanRequest(
        energy_level=8,
        important_day=True,
        tasks=["Complex Project", "Research frameworks"],
        input_friction="low"
    )
    res2 = generate_plan(req2)
    print(f"TRIGGER (Layer 1): {res2.plan.action_prompt}")
    print(f"FALLBACK (Layer 2): {res2.plan.fallback_prompt}")
    print(f"CONTINUATION (Layer 3): {res2.plan.continuation_prompt}\n")

    print("=== FINAL RAW LOGS ===\n")
    with open("execution_history.log", "r") as f:
        print(f.read())

if __name__ == "__main__":
    run_layered_initiation_tests()
