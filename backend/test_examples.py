from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_recovery_due_to_low_sleep():
    print("Testing: Low sleep + low energy -> Recovery")
    response = client.post("/generate-plan", json={
        "sleep_hours": 4.0,
        "energy_level": 3,
        "task_intensity": "low",
        "deadline_urgency": "medium"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "Recovery"
    print("Result:", data["reason"])
    print("---")

def test_push_override_due_to_urgency():
    print("Testing: Medium energy + high urgency -> Push override")
    response = client.post("/generate-plan", json={
        "sleep_hours": 6.5,
        "energy_level": 6,
        "task_intensity": "medium",
        "deadline_urgency": "high"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "Push"
    print("Result:", data["reason"])
    print("---")

def test_steady_downgrade():
    print("Testing: High energy + low urgency -> Steady downgrade")
    response = client.post("/generate-plan", json={
        "sleep_hours": 8.0,
        "energy_level": 8,
        "task_intensity": "low",
        "deadline_urgency": "low"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "Steady"
    print("Result:", data["reason"])
    print("---")

def test_invalid_input_handling():
    print("Testing: Invalid input -> error handling")
    response = client.post("/generate-plan", json={
        "sleep_hours": -2.0, # invalid sleep
        "energy_level": 11,  # invalid energy
        "task_intensity": "extreme", # invalid intensity
        "deadline_urgency": "low"
    })
    assert response.status_code == 422 # Unprocessable Entity
    data = response.json()
    print("Result: Server properly rejected invalid input with status 422.")
    print("Error details:", data["detail"])
    print("---")

if __name__ == "__main__":
    test_recovery_due_to_low_sleep()
    test_push_override_due_to_urgency()
    test_steady_downgrade()
    test_invalid_input_handling()
    print("All tests passed successfully!")
