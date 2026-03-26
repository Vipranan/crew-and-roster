
"""FastAPI application — FTO AI Scheduling Engine."""

import pathlib

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.scheduler import solve_schedule
from app.schemas import ScheduleRequest, ScheduleResponse
from app.test_data import build_sample_request

app = FastAPI(
    title="FTO Scheduling Engine",
    description="AI-powered constraint-based scheduling for Flight Training Organisations.",
    version="1.0.0",
)

# CORS — allow the frontend to communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
FRONTEND_DIR = pathlib.Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/ui", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate-schedule", response_model=ScheduleResponse)
def generate_schedule(request: ScheduleRequest) -> ScheduleResponse:
    """
    Accept students, instructors, aircraft, and timeslots.
    Return an optimised daily schedule using CP-SAT.
    """
    if not request.students or not request.instructors or not request.aircraft:
        raise HTTPException(status_code=400, detail="Must provide at least one student, instructor, and aircraft.")
    if not request.timeslots:
        raise HTTPException(status_code=400, detail="Must provide at least one timeslot.")

    result = solve_schedule(request)
    return result


@app.post("/generate-schedule/demo", response_model=ScheduleResponse)
def generate_demo_schedule(include_weather: bool = True) -> ScheduleResponse:
    """Run the solver with built-in mock data (useful for quick testing)."""
    request = build_sample_request(include_weather=include_weather)
    return solve_schedule(request)
