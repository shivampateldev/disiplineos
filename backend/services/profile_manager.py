from models.behavior_profile import BehaviorProfile
from state_manager import load_state, save_state
from datetime import datetime

def update_profile(log_entry: dict):
    """
    Updates the behavior profile with DECAY and RECOVERY logic.
    """
    state = load_state()
    p = state.behavior_profile
    
    # 1. Decay Weights
    # new_value = (1-decay) * new + decay * old
    decay = p.decay_factor
    recent_weight = 1.0 - decay
    
    def update_val(old_val, new_val):
        if old_val == 0 and p.total_logs == 0:
            return new_val
        return (decay * old_val) + (recent_weight * new_val)

    # 2. Incremental Updates (with Decay)
    if log_entry.get("duration_minutes") is not None:
        p.avg_task_duration = update_val(p.avg_task_duration, log_entry["duration_minutes"])
        
    is_completed = 1 if log_entry.get("stop_reason") == "completed" else 0
    p.avg_completion_rate = update_val(p.avg_completion_rate, is_completed)
    
    # Failure rates
    sr = log_entry.get("stop_reason")
    p.failure_rate_by_type.stuck = update_val(p.failure_rate_by_type.stuck, (1 if sr == "stuck" else 0))
    p.failure_rate_by_type.distracted = update_val(p.failure_rate_by_type.distracted, (1 if sr == "distracted" else 0))
    p.failure_rate_by_type.too_hard = update_val(p.failure_rate_by_type.too_hard, (1 if sr == "too_hard" else 0))
    p.failure_rate_by_type.lost_interest = update_val(p.failure_rate_by_type.lost_interest, (1 if sr == "lost_interest" else 0))

    resumed = 1 if log_entry.get("resumed") else 0
    p.avg_resume_rate = update_val(p.avg_resume_rate, resumed)
    
    friction_map = {"low": 1, "medium": 2, "high": 3}
    friction_val = friction_map.get(log_entry.get("input_friction"), 2)
    p.avg_input_friction = update_val(p.avg_input_friction, friction_val)
    
    resistance = 1 if log_entry.get("first_task_resistance") else 0
    p.first_task_resistance_rate = update_val(p.first_task_resistance_rate, resistance)
    
    # 3. Recovery / Rebound Logic
    # IF success rate improves consistently (> 80% completion in weighted avg)
    # THEN gradually reduce "failure signals" to scale back adaptation
    if p.avg_completion_rate > 0.8 and p.total_logs > 5:
        # Scale down failure signals by 10% (rebound)
        p.failure_rate_by_type.stuck *= 0.9
        p.failure_rate_by_type.distracted *= 0.9
        p.failure_rate_by_type.too_hard *= 0.9
        p.failure_rate_by_type.lost_interest *= 0.9
        p.first_task_resistance_rate *= 0.9

    p.total_logs += 1
    p.last_updated_timestamp = datetime.now().isoformat()
    state.behavior_profile = p
    save_state(state)
    return p
