from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.plan_routes import router as plan_router
from routes.timetable_routes import router as timetable_router
from routes.planning_routes import router as planning_router

app = FastAPI(title="Disruption Recovery Engine (DRE)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include plan routes
app.include_router(plan_router)
app.include_router(timetable_router, prefix="/timetable", tags=["Timetable"])
app.include_router(planning_router, prefix="/plan", tags=["Planning"])

if __name__ == "__main__":
    import uvicorn
    # Command to run locally: uvicorn main:app --reload
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
