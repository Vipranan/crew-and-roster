"""Pydantic schemas for API request/response validation."""

from pydantic import BaseModel, Field

from app.models import TrainingStage, WeatherCondition


# ---------------------------------------------------------------------------
# Core value objects
# ---------------------------------------------------------------------------

class TimeSlot(BaseModel):
    """A discrete scheduling window."""
    start_time: str = Field(..., examples=["08:00"])
    end_time: str = Field(..., examples=["09:00"])


class WeatherSlot(BaseModel):
    """Weather condition for a specific timeslot."""
    timeslot: TimeSlot
    condition: WeatherCondition


# ---------------------------------------------------------------------------
# Resource schemas
# ---------------------------------------------------------------------------

class Student(BaseModel):
    id: str
    name: str
    training_stage: TrainingStage
    total_hours: float = Field(..., ge=0, description="Cumulative flight hours")
    required_next_lesson: str
    availability: list[TimeSlot]


class Instructor(BaseModel):
    id: str
    name: str
    certifications: list[TrainingStage]
    availability: list[TimeSlot]
    max_daily_hours: float = Field(..., gt=0)


class Aircraft(BaseModel):
    id: str
    type: str
    availability: list[TimeSlot]
    maintenance_slots: list[TimeSlot]


# ---------------------------------------------------------------------------
# API request / response
# ---------------------------------------------------------------------------

class ScheduleRequest(BaseModel):
    students: list[Student]
    instructors: list[Instructor]
    aircraft: list[Aircraft]
    timeslots: list[TimeSlot]
    weather: list[WeatherSlot] | None = Field(
        default=None,
        description="Optional weather data per timeslot. "
        "When provided, beginner students are blocked in bad weather.",
    )


class Assignment(BaseModel):
    student_id: str
    instructor_id: str
    aircraft_id: str
    timeslot: TimeSlot


class ScheduleResponse(BaseModel):
    assignments: list[Assignment]
    total_assignments: int
    solver_status: str
