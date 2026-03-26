"""Mock data for testing the scheduling engine."""

from app.models import TrainingStage, WeatherCondition
from app.schemas import (
    Aircraft,
    Instructor,
    ScheduleRequest,
    Student,
    TimeSlot,
    WeatherSlot,
)

# ---------------------------------------------------------------------------
# Time slots (6 × 1-hour blocks across a training day)
# ---------------------------------------------------------------------------
TIMESLOTS: list[TimeSlot] = [
    TimeSlot(start_time="07:00", end_time="08:00"),
    TimeSlot(start_time="08:00", end_time="09:00"),
    TimeSlot(start_time="09:00", end_time="10:00"),
    TimeSlot(start_time="10:00", end_time="11:00"),
    TimeSlot(start_time="11:00", end_time="12:00"),
    TimeSlot(start_time="13:00", end_time="14:00"),  # after lunch
]

# ---------------------------------------------------------------------------
# Students (5)
# ---------------------------------------------------------------------------
STUDENTS: list[Student] = [
    Student(
        id="STU-001",
        name="Alice Nguyen",
        training_stage=TrainingStage.PPL,
        total_hours=12.0,
        required_next_lesson="Stalls and slow flight",
        availability=TIMESLOTS[:4],  # morning only
    ),
    Student(
        id="STU-002",
        name="Bob Kapoor",
        training_stage=TrainingStage.PPL,
        total_hours=35.0,
        required_next_lesson="Solo cross-country prep",
        availability=TIMESLOTS,  # all day
    ),
    Student(
        id="STU-003",
        name="Clara Osei",
        training_stage=TrainingStage.CPL,
        total_hours=120.0,
        required_next_lesson="Asymmetric flight",
        availability=TIMESLOTS[2:],  # late morning + afternoon
    ),
    Student(
        id="STU-004",
        name="David Chen",
        training_stage=TrainingStage.IR,
        total_hours=180.0,
        required_next_lesson="ILS approach",
        availability=TIMESLOTS[:5],  # no afternoon
    ),
    Student(
        id="STU-005",
        name="Eva Rossi",
        training_stage=TrainingStage.CPL,
        total_hours=95.0,
        required_next_lesson="Navigation exercise",
        availability=[TIMESLOTS[0], TIMESLOTS[1], TIMESLOTS[4], TIMESLOTS[5]],
    ),
]

# ---------------------------------------------------------------------------
# Instructors (3)
# ---------------------------------------------------------------------------
INSTRUCTORS: list[Instructor] = [
    Instructor(
        id="INS-001",
        name="Capt. James Wright",
        certifications=[TrainingStage.PPL, TrainingStage.CPL, TrainingStage.IR],
        availability=TIMESLOTS,
        max_daily_hours=6.0,
    ),
    Instructor(
        id="INS-002",
        name="FO Sarah Blake",
        certifications=[TrainingStage.PPL, TrainingStage.CPL],
        availability=TIMESLOTS[:5],  # no afternoon
        max_daily_hours=5.0,
    ),
    Instructor(
        id="INS-003",
        name="Capt. Amir Patel",
        certifications=[TrainingStage.CPL, TrainingStage.IR],
        availability=TIMESLOTS[2:],  # late morning + afternoon
        max_daily_hours=4.0,
    ),
]

# ---------------------------------------------------------------------------
# Aircraft (2)
# ---------------------------------------------------------------------------
AIRCRAFT: list[Aircraft] = [
    Aircraft(
        id="AC-001",
        type="C172",
        availability=TIMESLOTS,
        maintenance_slots=[TIMESLOTS[3]],  # maintenance 10:00-11:00
    ),
    Aircraft(
        id="AC-002",
        type="DA40",
        availability=TIMESLOTS,
        maintenance_slots=[],
    ),
]

# ---------------------------------------------------------------------------
# Weather (optional — one bad-weather slot to test restriction)
# ---------------------------------------------------------------------------
WEATHER: list[WeatherSlot] = [
    WeatherSlot(timeslot=TIMESLOTS[0], condition=WeatherCondition.VFR),
    WeatherSlot(timeslot=TIMESLOTS[1], condition=WeatherCondition.VFR),
    WeatherSlot(timeslot=TIMESLOTS[2], condition=WeatherCondition.IFR),  # bad
    WeatherSlot(timeslot=TIMESLOTS[3], condition=WeatherCondition.MVFR),
    WeatherSlot(timeslot=TIMESLOTS[4], condition=WeatherCondition.VFR),
    WeatherSlot(timeslot=TIMESLOTS[5], condition=WeatherCondition.VFR),
]


def build_sample_request(include_weather: bool = True) -> ScheduleRequest:
    """Construct a complete sample ScheduleRequest."""
    return ScheduleRequest(
        students=STUDENTS,
        instructors=INSTRUCTORS,
        aircraft=AIRCRAFT,
        timeslots=TIMESLOTS,
        weather=WEATHER if include_weather else None,
    )
