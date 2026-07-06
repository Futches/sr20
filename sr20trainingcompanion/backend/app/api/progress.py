from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func as sql_func

from ..core.database import get_db
from ..models import TrainingSession, TrainingMilestone

router = APIRouter()


class TrainingSessionCreate(BaseModel):
    """Request model for creating a training session."""
    session_date: datetime
    duration_hours: Optional[float] = None
    lesson_topic: Optional[str] = None
    flight_type: Optional[str] = None
    summary: str
    maneuvers_completed: Optional[str] = None
    issues_encountered: Optional[str] = None
    instructor_notes: Optional[str] = None
    notes: Optional[str] = None


class TrainingMilestoneCreate(BaseModel):
    """Request model for creating a milestone."""
    name: str
    description: Optional[str] = None
    lesson_topic: Optional[str] = None
    estimated_date: Optional[datetime] = None
    requires_checkride: bool = False
    checkride_notes: Optional[str] = None


@router.post("/sessions")
async def create_training_session(session: TrainingSessionCreate, db: Session = Depends(get_db)):
    """Create a new training session."""
    db_session = TrainingSession(
        session_date=session.session_date,
        duration_hours=session.duration_hours,
        lesson_topic=session.lesson_topic,
        flight_type=session.flight_type,
        summary=session.summary,
        maneuvers_completed=session.maneuvers_completed,
        issues_encountered=session.issues_encountered,
        instructor_notes=session.instructor_notes,
        notes=session.notes
    )

    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    return {
        "id": db_session.id,
        "session_date": db_session.session_date.isoformat(),
        "lesson_topic": db_session.lesson_topic,
        "summary": db_session.summary
    }


@router.get("/sessions")
async def list_training_sessions(
    lesson_topic: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List training sessions."""
    query = db.query(TrainingSession)

    if lesson_topic:
        query = query.filter(TrainingSession.lesson_topic == lesson_topic)

    sessions = query.order_by(TrainingSession.session_date.desc()).limit(limit).all()

    return {
        "sessions": [
            {
                "id": s.id,
                "session_date": s.session_date.isoformat() if s.session_date else None,
                "duration_hours": s.duration_hours,
                "lesson_topic": s.lesson_topic,
                "flight_type": s.flight_type,
                "summary": s.summary,
                "maneuvers_completed": s.maneuvers_completed,
                "issues_encountered": s.issues_encountered,
                "instructor_notes": s.instructor_notes,
                "notes": s.notes
            }
            for s in sessions
        ]
    }


@router.get("/sessions/{session_id}")
async def get_training_session(session_id: int, db: Session = Depends(get_db)):
    """Get a specific training session."""
    session = db.query(TrainingSession).filter(TrainingSession.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")

    return {
        "id": session.id,
        "session_date": session.session_date.isoformat() if session.session_date else None,
        "duration_hours": session.duration_hours,
        "lesson_topic": session.lesson_topic,
        "flight_type": session.flight_type,
        "summary": session.summary,
        "maneuvers_completed": session.maneuvers_completed,
        "issues_encountered": session.issues_encountered,
        "instructor_notes": session.instructor_notes,
        "notes": session.notes
    }


@router.post("/milestones")
async def create_milestone(milestone: TrainingMilestoneCreate, db: Session = Depends(get_db)):
    """Create a training milestone."""
    db_milestone = TrainingMilestone(
        name=milestone.name,
        description=milestone.description,
        lesson_topic=milestone.lesson_topic,
        estimated_date=milestone.estimated_date,
        requires_checkride=1 if milestone.requires_checkride else 0,
        checkride_notes=milestone.checkride_notes
    )

    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)

    return {
        "id": db_milestone.id,
        "name": db_milestone.name,
        "lesson_topic": db_milestone.lesson_topic,
        "estimated_date": db_milestone.estimated_date.isoformat() if db_milestone.estimated_date else None
    }


@router.get("/milestones")
async def list_milestones(
    completed: Optional[bool] = None,
    requires_checkride: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """List training milestones."""
    query = db.query(TrainingMilestone)

    if completed is not None:
        query = query.filter(TrainingMilestone.is_completed == (1 if completed else 0))

    if requires_checkride is not None:
        query = query.filter(TrainingMilestone.requires_checkride == (1 if requires_checkride else 0))

    milestones = query.order_by(TrainingMilestone.estimated_date).all()

    return {
        "milestones": [
            {
                "id": m.id,
                "name": m.name,
                "description": m.description,
                "lesson_topic": m.lesson_topic,
                "estimated_date": m.estimated_date.isoformat() if m.estimated_date else None,
                "completed_date": m.completed_date.isoformat() if m.completed_date else None,
                "is_completed": bool(m.is_completed),
                "requires_checkride": bool(m.requires_checkride),
                "checkride_notes": m.checkride_notes
            }
            for m in milestones
        ]
    }


@router.put("/milestones/{milestone_id}/complete")
async def complete_milestone(milestone_id: int, db: Session = Depends(get_db)):
    """Mark a milestone as completed."""
    milestone = db.query(TrainingMilestone).filter(TrainingMilestone.id == milestone_id).first()

    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")

    milestone.is_completed = 1
    milestone.completed_date = datetime.now()

    db.commit()

    return {
        "id": milestone.id,
        "name": milestone.name,
        "completed_date": milestone.completed_date.isoformat()
    }


@router.get("/stats")
async def get_progress_stats(db: Session = Depends(get_db)):
    """Get overall training progress statistics."""
    total_sessions = db.query(TrainingSession).count()
    total_hours = db.query(
        sql_func.sum(TrainingSession.duration_hours)
    ).scalar() or 0

    total_milestones = db.query(TrainingMilestone).count()
    completed_milestones = db.query(TrainingMilestone).filter(
        TrainingMilestone.is_completed == 1
    ).count()

    # Sessions by topic
    topics = db.query(
        TrainingSession.lesson_topic,
        sql_func.count(TrainingSession.id)
    ).group_by(TrainingSession.lesson_topic).all()

    return {
        "total_sessions": total_sessions,
        "total_hours": float(total_hours),
        "total_milestones": total_milestones,
        "completed_milestones": completed_milestones,
        "completion_percentage": (completed_milestones / total_milestones * 100) if total_milestones > 0 else 0,
        "sessions_by_topic": {topic: count for topic, count in topics if topic}
    }
