import re
from typing import Literal

def get_intervention(stop_reason: str, last_task: str = None) -> str:
    """Returns a targeted intervention based on the reason for stopping."""
    interventions = {
        "got stuck": "Do the next physical step you can see. If unclear, just open the task.",
        "got distracted": f"Resume now: [{last_task or 'current task'}]. Just open it.",
        "felt too hard": "Do just the first small step—nothing more.",
        "lost interest": "Switch to one task—then come back here."
    }
    return interventions.get(stop_reason.lower(), "Just open the task and look at what's in front of you.")

def _extract_context(task: str) -> str:
    """Extracts specific context like Chapter, Part, Section from task string."""
    patterns = [r"chapter\s+\d+", r"part\s+\d+", r"section\s+\d+", r"page\s+\d+"]
    for p in patterns:
        match = re.search(p, task, re.IGNORECASE)
        if match:
            return match.group(0).capitalize()
    return ""

def _generate_micro_starter(task: str, is_fallback: bool = False) -> str:
    """Reduces a heavy task to its first physical step."""
    low_task = task.lower()
    context = _extract_context(task)
    
    if any(k in low_task for k in ["fix", "debug", "crash", "bug"]):
        target = task.split()[-1] if len(task.split()) > 1 else 'issue'
        return f"Open codebase and locate {target}" if not is_fallback else f"Find the specific line causing the {target}"
    
    if any(k in low_task for k in ["study", "read", "learn", "chapter"]):
        target = context or "material"
        return f"Open {target} and read the first page" if not is_fallback else f"Scan the table of contents for {target}"
    
    if any(k in low_task for k in ["write", "update", "draft", "document"]):
        target = task.split()[-1] if len(task.split()) > 1 else 'doc'
        return f"Open {target} and write the first line" if not is_fallback else f"Draft the title for {target}"
        
    return f"Open {task} and review the first step" if not is_fallback else f"Read the last note you wrote about {task}"

def _identify_starter(tasks: list[str], energy: int, important_day: bool) -> tuple[str | None, bool]:
    """Returns (starter_task, is_generated_micro_starter)"""
    if not tasks:
        return None, False

    # Heuristic: Be conservative. If uncertain, it's heavy.
    easy_keywords = ["email", "notes", "organize", "check", "read", "update"]
    heavy_markers = ["architecture", "refactor", "debug", "implement", "system", "research", "paper", "fix", "bug", "complex"]
    
    # 1. Identify potential easy tasks with aggressive safety bias
    easy_candidates = []
    for t in tasks:
        low_t = t.lower()
        has_easy = any(k in low_t for k in easy_keywords)
        has_heavy = any(k in low_t for k in heavy_markers)
        has_numbers = any(char.isdigit() for char in t)
        
        if has_easy and not (has_heavy or has_numbers):
            easy_candidates.append(t)
            
    heavy_tasks = [t for t in tasks if t not in easy_candidates]
    
    starter = None
    is_generated = False

    # 2. Selection Logic
    if energy <= 4:
        starter = easy_candidates[0] if easy_candidates else None
    elif 5 <= energy <= 6:
        starter = easy_candidates[0] if (tasks[0] in heavy_tasks and easy_candidates) else tasks[0]
    else: # energy >= 7
        starter = tasks[0]

    # Handle "All Heavy" case for low/medium energy: Create micro-starter
    if not starter and energy <= 6:
        starter = _generate_micro_starter(tasks[0])
        is_generated = True

    return starter, is_generated

def generate_plan_details(mode: str, energy: int, important_day: bool, user_tasks: list[str] = None) -> dict:
    """
    Generates plan details with surgical resistance management.
    """
    raw_tasks = user_tasks or []
    if not raw_tasks:
        return {"tasks": [], "starter_task": None, "action_prompt": "Review your tasks.", "habit_intensity": "medium"}

    # 1. Identify starter task from TOP 3
    candidates = raw_tasks[:3]
    starter, is_generated = _identify_starter(candidates, energy, important_day)
    
    # 2. Select the relevant tasks based on mode
    if mode == "Push":
        limit = 5
        intensity = "high"
    elif mode == "Steady":
        limit = 3
        intensity = "medium"
    else: # Recovery
        limit = 2
        intensity = "low"
        
    focus_tasks = [t for t in raw_tasks if t != starter][:limit]
    
    # 3. Generate pressure-aware prompt
    if starter:
        main_task = raw_tasks[0]
        next_task = focus_tasks[0] if focus_tasks else None
        
        # Fallback Logic: Guaranteed lower friction
        easy_keywords = ["email", "notes", "organize", "check", "read", "update"]
        other_easy = [t for t in focus_tasks if any(k in t.lower() for k in easy_keywords) and t != starter and t != main_task]
        
        if other_easy:
            fallback_task = other_easy[0]
        else:
            # If no other easy task, generate a micro-step of the main task as fallback
            fallback_task = _generate_micro_starter(main_task, is_fallback=True)

        # Layer 1: Immediate Trigger
        if energy <= 6:
            prompt = f"Start now: {starter}."
        else:
            prompt = f"Focus now: {starter}."

        # Layer 3: Deferred Continuation
        continuation = ""
        if starter:
            continuation = "Continue with the next step you see. Good—keep going. Stay on this—momentum matters. Stick with it until it feels easier to continue."

        # Layer 2: Deferred Fallback
        fallback = "Too heavy? Switch to: Just open the task and look at what's in front of you." if energy <= 4 else None

        return {
            "tasks": focus_tasks,
            "starter_task": starter,
            "action_prompt": prompt,
            "continuation_prompt": continuation,
            "fallback_prompt": fallback,
            "habit_intensity": intensity
        }
    else:
        return {
            "tasks": focus_tasks,
            "starter_task": None,
            "action_prompt": "Review your tasks and begin when ready.",
            "continuation_prompt": "",
            "fallback_prompt": None,
            "habit_intensity": intensity
        }
