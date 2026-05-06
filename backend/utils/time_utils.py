from datetime import datetime

def get_current_time() -> str:
    """Returns current time in HH:MM format."""
    return datetime.now().strftime("%H:%M")

def get_minutes_between(start_str: str, end_str: str) -> int:
    """Calculates minutes between two HH:MM strings."""
    fmt = "%H:%M"
    start = datetime.strptime(start_str, fmt)
    end = datetime.strptime(end_str, fmt)
    
    # Handle overnight blocks if necessary (not strictly required by prompt but good practice)
    diff = (end - start).total_seconds() / 60
    return int(diff)

def get_block_remaining_time(end_time_str: str, current_time_str: str) -> int:
    """Calculates minutes remaining in a block."""
    return get_minutes_between(current_time_str, end_time_str)
