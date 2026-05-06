from models.behavior_profile import BehaviorProfile
from typing import List

def detect_failure_pattern(profile: BehaviorProfile) -> List[str]:
    """
    Classifies the user into behavior tags based on observed patterns.
    """
    tags = []
    
    # Threshold for "high" rate is set to 0.2 (20% of total sessions)
    THRESHOLD = 0.2
    
    if profile.failure_rate_by_type.stuck > THRESHOLD:
        tags.append("friction_sensitive")
        
    if profile.failure_rate_by_type.distracted > THRESHOLD:
        tags.append("focus_unstable")
        
    if profile.failure_rate_by_type.too_hard > THRESHOLD:
        tags.append("overload_prone")
        
    if profile.failure_rate_by_type.lost_interest > THRESHOLD:
        tags.append("engagement_unstable")
        
    return tags
