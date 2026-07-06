from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.sql import func
from ..core.database import Base


class TrainingSession(Base):
    """Model for tracking individual training flights/lessons."""

    __tablename__ = "training_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_date = Column(DateTime(timezone=True), nullable=False)
    duration_hours = Column(Float, nullable=True)

    # What was worked on
    lesson_topic = Column(String(100), nullable=True)  # e.g., "steep turns", "instrument approaches", "systems"
    flight_type = Column(String(50), nullable=True)  # e.g., "dual", "solo", "sim", "ground"
    summary = Column(Text, nullable=False)

    # Progress
    maneuvers_completed = Column(Text, nullable=True)  # JSON array
    issues_encountered = Column(Text, nullable=True)
    instructor_notes = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<TrainingSession {self.session_date} - {self.lesson_topic}>"


class TrainingMilestone(Base):
    """Model for tracking major training milestones."""

    __tablename__ = "training_milestones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    lesson_topic = Column(String(100), nullable=True)

    # Timeline
    estimated_date = Column(DateTime(timezone=True), nullable=True)
    completed_date = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Integer, default=0)

    # Checkride/stage check related
    requires_checkride = Column(Integer, default=0)
    checkride_notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<TrainingMilestone {self.name}>"
