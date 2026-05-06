from pydantic import BaseModel

class CalibrationConfig(BaseModel):
    push_bias: float = 0.0          # -1.0 to 1.0
    recovery_bias: float = 0.0      # -1.0 to 1.0
    strain_sensitivity: float = 1.0 # 0.5 to 2.0

def generate_reasoning(
    sleep: float, energy: int, important_day: bool, 
    final_mode: str, was_calibrated: bool, strain_detected: bool
) -> str:
    """
    Generates intelligent reasoning based on RAW inputs and calibration outcomes.
    """
    if sleep is None:
        sleep = 8.0 # default if not provided

    # 1. Translate raw inputs to simple truths
    has_urgent_work = important_day
    is_exhausted = energy <= 3
    is_low_energy = energy <= 5 or sleep < 6
    is_high_energy = energy >= 7
    has_low_work = not important_day

    # 2. Handle CALIBRATED overrides first
    if was_calibrated:
        if final_mode == "Steady" and has_urgent_work:
            return "You have urgent work, but given your current energy and your tendency to strain under pressure, the system is keeping your day balanced."
        
        if final_mode == "Recovery" and has_urgent_work:
            return "You have demanding work, but considering your current state, pushing would be counterproductive. The system is prioritizing your recovery."
        
        if final_mode == "Push" and not has_urgent_work:
            return "Even though there are no urgent deadlines, given your drive and current state, this is a good day to push your limits."
        
        if final_mode == "Push" and is_exhausted:
            return "You're completely exhausted and facing high demands. Given your high tolerance for strain, the system is allowing a push, but proceed with extreme caution."

        if final_mode == "Steady" and is_exhausted:
            return "You're exhausted, but considering your resilience, the system is keeping you in a steady state rather than full recovery. Don't overdo it."
            
        if final_mode == "Recovery" and is_high_energy:
            return "You have high energy, but given your preference for recovery, the system suggests taking it easy today."

        return f"Based on your inputs and current tuning, the system has adjusted your day to {final_mode} mode."

    # 3. Standard Logic (No calibration altered the outcome)
    if final_mode == "Recovery":
        if is_exhausted:
            if has_urgent_work:
                return "Focus only on what's necessary today. Keep effort controlled."
            return "You're completely drained today. Focus solely on recovery and rest."
        return "Your capacity is low today. Keep things light, stick to the essentials, and prioritize recharging."

    if final_mode == "Push":
        if is_high_energy:
            return "You’re in a strong state and your work demands it — this is a good time to push forward."
        if has_urgent_work: # forced push
            if sleep < 6 and energy >= 7: 
                return "You're functioning well despite a lack of sleep, but don't overextend. Focus only on what must be done."
            if energy > 3 and energy <= 6:
                return "You'll need to push today due to high demands, but since you're not at full energy, keep your effort controlled."
            return "You’re running low, but this is a critical day. Focus only on what must be done and avoid unnecessary effort."

    if final_mode == "Steady":
        if has_low_work:
            return "Today is a lighter day — use it to move comfortably without pressure."
        if sleep < 6 and energy >= 7:
            return "You're functioning well, but don't overextend. Maintain a steady pace today."
        return "You're in a stable condition with a standard workload. Keep a consistent, balanced pace today."

    return "Maintain a balanced approach today."

def _evaluate_decision(capacity: str, pressure: str, strain_sensitivity: float) -> tuple[str, str, bool]:
    strain = False
    push_type = None

    if capacity == "exhausted":
        if pressure == "high" and strain_sensitivity <= 0.6:
            final_mode = "Push"
            push_type = "forced"
            strain = True
        else:
            final_mode = "Recovery"
            if pressure == "high":
                strain = True
            
    elif pressure == "high":
        if capacity == "high":
            final_mode = "Push"
            push_type = "natural"
        else:
            strain = True
            if strain_sensitivity >= 1.4:
                final_mode = "Recovery" if capacity == "low" else "Steady"
            else:
                final_mode = "Push"
                push_type = "forced"
            
    elif pressure == "low":
        if capacity == "low" or capacity == "exhausted":
            final_mode = "Recovery"
        else:
            final_mode = "Steady"
            
    else: # pressure == "medium"
        if capacity == "low":
            final_mode = "Recovery"
        elif capacity == "high":
            final_mode = "Push"
            push_type = "natural"
        else:
            final_mode = "Steady"
            
    return final_mode, push_type, strain

def determine_mode(energy_level: int, important_day: bool, sleep_hours: float = None, calibration: CalibrationConfig = None) -> tuple[str, str]:
    """
    Determines the operating mode based on 3 forces: Human Capacity, Work Pressure, and System Intent.
    """
    if calibration is None:
        calibration = CalibrationConfig()

    actual_sleep = sleep_hours if sleep_hours is not None else 8.0
    sleep_deprived = actual_sleep < 6.0

    # --- 1. Compute RAW Capacity & Pressure (for baseline check) ---
    if energy_level <= 3:
        raw_capacity = "exhausted"
    elif energy_level >= 7:
        raw_capacity = "medium_but_deprived" if sleep_deprived else "high"
    elif energy_level <= 5:
        raw_capacity = "low" if sleep_deprived else "medium"
    else:
        raw_capacity = "medium"

    pressure_score = 1.5 if important_day else 0.5

    if pressure_score >= 1.5:
        raw_pressure = "high"
    elif pressure_score <= 0.5:
        raw_pressure = "low"
    else:
        raw_pressure = "medium"

    # --- 2. Compute EFFECTIVE Capacity & Pressure (Calibrated) ---
    effective_energy = energy_level - (calibration.recovery_bias * 2.0)
    
    if effective_energy <= 3.5:
        effective_capacity = "exhausted"
    elif effective_energy >= 6.5:
        effective_capacity = "medium_but_deprived" if sleep_deprived else "high"
    elif effective_energy <= 5.5:
        effective_capacity = "low" if sleep_deprived else "medium"
    else:
        effective_capacity = "medium"

    effective_pressure_score = pressure_score + (calibration.push_bias * 0.8)

    if effective_pressure_score >= 1.5:
        effective_pressure = "high"
    elif effective_pressure_score <= 0.5:
        effective_pressure = "low"
    else:
        effective_pressure = "medium"

    # --- 3. Evaluate Logic & Compare ---
    base_mode, _, _ = _evaluate_decision(raw_capacity, raw_pressure, 1.0)
    final_mode, push_type, strain = _evaluate_decision(effective_capacity, effective_pressure, calibration.strain_sensitivity)

    was_calibrated = (base_mode != final_mode)

    # --- 4. Generate Reasoning ---
    reason = generate_reasoning(
        actual_sleep, energy_level, important_day, 
        final_mode, was_calibrated, strain
    )

    return final_mode, reason
