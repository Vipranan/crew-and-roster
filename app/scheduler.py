"""
CP-SAT based scheduling engine for flight training organisations.

Uses Google OR-Tools' CP-SAT solver to produce an optimal assignment of
students → instructors → aircraft → timeslots while respecting both hard
and soft constraints.
"""

from ortools.sat.python import cp_model

from app.models import (
    AIRCRAFT_STAGE_PREFERENCE,
    BEGINNER_STAGES,
    WeatherCondition,
)
from app.schemas import (
    Aircraft,
    Assignment,
    Instructor,
    ScheduleRequest,
    ScheduleResponse,
    Student,
    TimeSlot,
    WeatherSlot,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _slot_key(slot: TimeSlot) -> str:
    """Canonical string key for a timeslot (used for dict lookups)."""
    return f"{slot.start_time}-{slot.end_time}"


def _slot_duration_hours(slot: TimeSlot) -> float:
    """Rough duration in hours (assumes HH:MM format)."""
    sh, sm = map(int, slot.start_time.split(":"))
    eh, em = map(int, slot.end_time.split(":"))
    return (eh * 60 + em - sh * 60 - sm) / 60.0


def _is_available(entity_slots: list[TimeSlot], target: TimeSlot) -> bool:
    """Check if *target* is among the entity's available timeslots."""
    target_key = _slot_key(target)
    return any(_slot_key(s) == target_key for s in entity_slots)


def _build_weather_map(
    weather: list[WeatherSlot] | None,
) -> dict[str, WeatherCondition]:
    """Map timeslot keys → weather conditions."""
    if not weather:
        return {}
    return {_slot_key(w.timeslot): w.condition for w in weather}


# ---------------------------------------------------------------------------
# Solver
# ---------------------------------------------------------------------------

def solve_schedule(request: ScheduleRequest) -> ScheduleResponse:
    """
    Build and solve the CP-SAT model.

    Decision variable:
        x[s, i, a, t] ∈ {0, 1}
        1 iff student *s* is taught by instructor *i* on aircraft *a*
        during timeslot *t*.
    """

    model = cp_model.CpModel()

    students: list[Student] = request.students
    instructors: list[Instructor] = request.instructors
    aircraft_list: list[Aircraft] = request.aircraft
    timeslots: list[TimeSlot] = request.timeslots
    weather_map = _build_weather_map(request.weather)

    # Index helpers
    s_idx = {s.id: idx for idx, s in enumerate(students)}
    i_idx = {i.id: idx for idx, i in enumerate(instructors)}
    a_idx = {a.id: idx for idx, a in enumerate(aircraft_list)}
    t_idx = {_slot_key(t): idx for idx, t in enumerate(timeslots)}

    # ------------------------------------------------------------------
    # 1. Pre-filter feasible (s, i, a, t) tuples and create variables
    # ------------------------------------------------------------------
    x: dict[tuple[int, int, int, int], cp_model.IntVar] = {}

    for si, student in enumerate(students):
        for ii, instructor in enumerate(instructors):
            # HARD: certification match
            if student.training_stage not in instructor.certifications:
                continue

            for ai, ac in enumerate(aircraft_list):
                for ti, ts in enumerate(timeslots):
                    ts_key = _slot_key(ts)

                    # HARD: all three must be available
                    if not _is_available(student.availability, ts):
                        continue
                    if not _is_available(instructor.availability, ts):
                        continue
                    if not _is_available(ac.availability, ts):
                        continue

                    # HARD: aircraft not in maintenance
                    if _is_available(ac.maintenance_slots, ts):
                        continue

                    # HARD (weather bonus): block beginners in bad weather
                    if ts_key in weather_map:
                        cond = weather_map[ts_key]
                        if (
                            student.training_stage in BEGINNER_STAGES
                            and cond in {WeatherCondition.IFR, WeatherCondition.LIFR}
                        ):
                            continue

                    var_name = f"x_s{si}_i{ii}_a{ai}_t{ti}"
                    x[si, ii, ai, ti] = model.new_bool_var(var_name)

    # If no feasible assignments exist, short-circuit.
    if not x:
        return ScheduleResponse(
            assignments=[], total_assignments=0, solver_status="NO_FEASIBLE_VARS"
        )

    # ------------------------------------------------------------------
    # 2. Hard constraints
    # ------------------------------------------------------------------

    # 2a. Each student scheduled at most once per timeslot.
    for si in range(len(students)):
        for ti in range(len(timeslots)):
            vars_for_student_time = [
                x[key] for key in x if key[0] == si and key[3] == ti
            ]
            if vars_for_student_time:
                model.add(sum(vars_for_student_time) <= 1)

    # 2b. Each instructor scheduled at most once per timeslot.
    for ii in range(len(instructors)):
        for ti in range(len(timeslots)):
            vars_for_instr_time = [
                x[key] for key in x if key[1] == ii and key[3] == ti
            ]
            if vars_for_instr_time:
                model.add(sum(vars_for_instr_time) <= 1)

    # 2c. Each aircraft scheduled at most once per timeslot.
    for ai in range(len(aircraft_list)):
        for ti in range(len(timeslots)):
            vars_for_ac_time = [
                x[key] for key in x if key[2] == ai and key[3] == ti
            ]
            if vars_for_ac_time:
                model.add(sum(vars_for_ac_time) <= 1)

    # 2d. Instructor daily workload limit.
    for ii, instructor in enumerate(instructors):
        all_instr_vars = [
            (key, x[key]) for key in x if key[1] == ii
        ]
        if all_instr_vars:
            # Multiply each var by its slot duration (scaled to integer minutes).
            durations: list[cp_model.LinearExpr] = []
            for key, var in all_instr_vars:
                ti = key[3]
                dur_minutes = int(_slot_duration_hours(timeslots[ti]) * 60)
                durations.append(var * dur_minutes)
            max_minutes = int(instructor.max_daily_hours * 60)
            model.add(sum(durations) <= max_minutes)

    # 2e. Each student scheduled at most once across the entire day
    #     (one lesson per day is realistic for flight training).
    for si in range(len(students)):
        all_student_vars = [x[key] for key in x if key[0] == si]
        if all_student_vars:
            model.add(sum(all_student_vars) <= 1)

    # ------------------------------------------------------------------
    # 3. Objective — weighted combination of soft goals
    # ------------------------------------------------------------------

    # Weights (tuned for reasonable trade-offs).
    W_ASSIGNMENT = 1000       # reward each assignment
    W_LOW_HOURS = 500         # extra reward for low-hour students
    W_AIRCRAFT_FIT = 200      # reward preferred aircraft-stage match
    W_WORKLOAD_BALANCE = 100  # penalty for imbalance (per instructor)
    W_IDLE_AIRCRAFT = 50      # penalty for each idle aircraft-slot

    objective_terms: list[cp_model.LinearExpr] = []

    # 3a. Maximize total assignments (each assignment is valuable).
    for var in x.values():
        objective_terms.append(W_ASSIGNMENT * var)

    # 3b. Prioritize students with fewer total hours.
    max_hours = max((s.total_hours for s in students), default=1) or 1
    for key, var in x.items():
        si = key[0]
        # Bonus inversely proportional to hours (scaled 0-W_LOW_HOURS).
        priority_bonus = int(
            W_LOW_HOURS * (1 - students[si].total_hours / (max_hours + 1))
        )
        objective_terms.append(priority_bonus * var)

    # 3c. Prefer suitable aircraft for the student's training stage.
    for key, var in x.items():
        ai = key[2]
        si = key[0]
        ac_type = aircraft_list[ai].type
        if ac_type in AIRCRAFT_STAGE_PREFERENCE:
            if students[si].training_stage in AIRCRAFT_STAGE_PREFERENCE[ac_type]:
                objective_terms.append(W_AIRCRAFT_FIT * var)

    # 3d. Penalize idle aircraft time.
    #     For each (aircraft, timeslot) that is available but not used, add penalty.
    for ai, ac in enumerate(aircraft_list):
        for ti, ts in enumerate(timeslots):
            ts_key = _slot_key(ts)
            if not _is_available(ac.availability, ts):
                continue
            if _is_available(ac.maintenance_slots, ts):
                continue
            # Aircraft is available — see if it's used.
            vars_using_ac_ts = [x[k] for k in x if k[2] == ai and k[3] == ti]
            if vars_using_ac_ts:
                # used = max of these vars (at most 1 due to constraint 2c)
                used = model.new_bool_var(f"used_a{ai}_t{ti}")
                model.add_max_equality(used, vars_using_ac_ts)
                # Penalty when NOT used: -W_IDLE_AIRCRAFT * (1 - used)
                # = -W_IDLE_AIRCRAFT + W_IDLE_AIRCRAFT * used
                objective_terms.append(W_IDLE_AIRCRAFT * used)
                # The constant part (-W_IDLE_AIRCRAFT per slot) doesn't
                # affect relative ranking, so we skip adding it.

    # 3e. Balance instructor workload.
    #     Minimise the max-min spread of assigned slots across instructors.
    instr_counts: list[cp_model.IntVar] = []
    for ii in range(len(instructors)):
        instr_vars = [x[k] for k in x if k[1] == ii]
        count = model.new_int_var(0, len(timeslots), f"instr_count_{ii}")
        model.add(count == sum(instr_vars) if instr_vars else count == 0)
        instr_counts.append(count)

    if len(instr_counts) >= 2:
        max_load = model.new_int_var(0, len(timeslots), "max_load")
        min_load = model.new_int_var(0, len(timeslots), "min_load")
        model.add_max_equality(max_load, instr_counts)
        model.add_min_equality(min_load, instr_counts)
        spread = model.new_int_var(0, len(timeslots), "spread")
        model.add(spread == max_load - min_load)
        # Penalize spread.
        objective_terms.append(-W_WORKLOAD_BALANCE * spread)

    model.maximize(sum(objective_terms))

    # ------------------------------------------------------------------
    # 4. Solve
    # ------------------------------------------------------------------
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 30.0
    solver.parameters.num_workers = 8

    status = solver.solve(model)
    status_name = solver.status_name(status)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return ScheduleResponse(
            assignments=[], total_assignments=0, solver_status=status_name
        )

    # ------------------------------------------------------------------
    # 5. Extract assignments
    # ------------------------------------------------------------------
    assignments: list[Assignment] = []
    for (si, ii, ai, ti), var in x.items():
        if solver.value(var) == 1:
            assignments.append(
                Assignment(
                    student_id=students[si].id,
                    instructor_id=instructors[ii].id,
                    aircraft_id=aircraft_list[ai].id,
                    timeslot=timeslots[ti],
                )
            )

    # Sort by timeslot start for readability.
    assignments.sort(key=lambda a: a.timeslot.start_time)

    return ScheduleResponse(
        assignments=assignments,
        total_assignments=len(assignments),
        solver_status=status_name,
    )
