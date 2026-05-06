import sys
sys.path.append('d:/disciplineos/backend')
from models.request_models import PlanRequest
from services.rule_engine.rule_engine import determine_mode, generate_reasoning
from services.plan_generator.plan_generator import generate_plan_details

scenarios = [
    {'name': '1. Slept 4h, urgent deadline', 'input': PlanRequest(sleep_hours=4, energy_level=4, task_intensity='high', deadline_urgency='high')},
    {'name': '2. Slept 8h, no pressure', 'input': PlanRequest(sleep_hours=8, energy_level=8, task_intensity='low', deadline_urgency='low')},
    {'name': '3. Slept 6h, medium work', 'input': PlanRequest(sleep_hours=6, energy_level=6, task_intensity='medium', deadline_urgency='medium')},
    {'name': '4. Slept 7h, high pressure', 'input': PlanRequest(sleep_hours=7, energy_level=6, task_intensity='high', deadline_urgency='high')},
    {'name': '5. Burnout day (energy 2)', 'input': PlanRequest(sleep_hours=6, energy_level=2, task_intensity='medium', deadline_urgency='medium')},
    {'name': '6. High motivation day', 'input': PlanRequest(sleep_hours=8, energy_level=9, task_intensity='medium', deadline_urgency='medium')},
    {'name': '7. Lazy day (low urg/int)', 'input': PlanRequest(sleep_hours=7, energy_level=5, task_intensity='low', deadline_urgency='low')},
    {'name': '8. Overloaded day (high all)', 'input': PlanRequest(sleep_hours=9, energy_level=9, task_intensity='high', deadline_urgency='high')},
    {'name': '9. Mid-energy, important mtg', 'input': PlanRequest(sleep_hours=6.5, energy_level=5, task_intensity='medium', deadline_urgency='high')},
    {'name': '10. Tired but physically okay', 'input': PlanRequest(sleep_hours=5, energy_level=7, task_intensity='medium', deadline_urgency='medium')}
]

for s in scenarios:
    inp = s['input']
    mode, reason = determine_mode(inp.sleep_hours, inp.energy_level, inp.task_intensity, inp.deadline_urgency)
    plan = generate_plan_details(mode)
    print(f'--- {s["name"]} ---')
    print(f'Mode: {mode}')
    print(f'Reason: {reason}')
    print()
