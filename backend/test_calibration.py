import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.rule_engine.rule_engine import determine_mode, CalibrationConfig

def run_test(name: str, sleep: float, energy: int, intensity: str, urgency: str, calibration: CalibrationConfig = None):
    mode, reason = determine_mode(sleep, energy, intensity, urgency, calibration)
    
    cal_str = ""
    if calibration:
        cal_str = f" [Cal: PB={calibration.push_bias}, RB={calibration.recovery_bias}, SS={calibration.strain_sensitivity}]"
    
    print(f"--- {name}{cal_str} ---")
    print(f"Inputs: Sleep={sleep}, Energy={energy}, Intensity={intensity}, Urgency={urgency}")
    print(f"Mode: {mode}")
    print(f"Reason: {reason}\n")

if __name__ == "__main__":
    print("=== SCENARIO 1: The 'Strain' Pivot ===\n")
    # Default: Pushes you despite having only energy 5
    run_test("Default System", 7.0, 5, "medium", "high")
    
    # Calibrated: Strain-sensitive or conservative user gets protected
    run_test(
        "Conservative User", 
        7.0, 5, "medium", "high", 
        CalibrationConfig(push_bias=-0.5, recovery_bias=0.0, strain_sensitivity=1.5)
    )
    
    print("=== SCENARIO 2: The 'Everyday' Pivot ===\n")
    # Default: A completely standard day -> Steady
    run_test("Default System", 7.0, 6, "medium", "medium")

    # Calibrated: Push-biased user turns a standard day into a forced push
    run_test(
        "Aggressive Push User", 
        7.0, 6, "medium", "medium", 
        CalibrationConfig(push_bias=0.8, recovery_bias=0.0, strain_sensitivity=0.8)
    )
