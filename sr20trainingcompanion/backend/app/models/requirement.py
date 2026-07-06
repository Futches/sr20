from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Enum
from sqlalchemy.sql import func
from ..core.database import Base
import enum


class RequirementCategory(str, enum.Enum):
    """Categories for training requirements."""
    FLIGHT_HOURS = "flight_hours"
    GROUND_SCHOOL = "ground_school"
    ENDORSEMENT = "endorsement"
    CHECKRIDE_PREP = "checkride_prep"
    SYSTEMS_KNOWLEDGE = "systems_knowledge"
    OTHER = "other"


class RequirementStatus(str, enum.Enum):
    """Status of a training requirement."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ENDORSED = "endorsed"


class TrainingRequirement(Base):
    """Model for tracking SR20 transition training requirements."""

    __tablename__ = "training_requirements"

    id = Column(Integer, primary_key=True, index=True)

    # Requirement details
    name = Column(String(200), nullable=False)
    category = Column(Enum(RequirementCategory), nullable=False)
    description = Column(Text, nullable=True)

    # Progress tracking
    hours_required = Column(Float, nullable=True)
    hours_completed = Column(Float, default=0)
    status = Column(Enum(RequirementStatus), default=RequirementStatus.NOT_STARTED)

    # Sign-off
    instructor = Column(String(200), nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    completed_date = Column(DateTime(timezone=True), nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    notes = Column(Text, nullable=True)

    def __repr__(self):
        return f"<TrainingRequirement {self.name} ({self.category})>"
