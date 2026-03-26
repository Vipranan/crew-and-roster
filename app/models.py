"""Domain models for the FTO scheduling engine."""

from enum import Enum


class TrainingStage(str, Enum):
    """Flight training certification stages."""
    PPL = "PPL"  # Private Pilot License
    CPL = "CPL"  # Commercial Pilot License
    IR = "IR"    # Instrument Rating


class WeatherCondition(str, Enum):
    """Weather conditions affecting flight operations."""
    VFR = "VFR"    # Visual Flight Rules — clear skies
    MVFR = "MVFR"  # Marginal VFR — reduced visibility
    IFR = "IFR"    # Instrument Flight Rules — low ceilings/visibility
    LIFR = "LIFR"  # Low IFR — severe weather, no flying


# Training stages considered "beginner" for weather restriction purposes.
BEGINNER_STAGES: set[TrainingStage] = {TrainingStage.PPL}

# Aircraft type suitability per training stage (soft constraint).
# If a student's stage appears in the set, that aircraft type is preferred.
AIRCRAFT_STAGE_PREFERENCE: dict[str, set[TrainingStage]] = {
    "C172": {TrainingStage.PPL, TrainingStage.CPL},
    "DA40": {TrainingStage.PPL, TrainingStage.CPL, TrainingStage.IR},
    "DA42": {TrainingStage.CPL, TrainingStage.IR},
    "PA28": {TrainingStage.PPL},
}
