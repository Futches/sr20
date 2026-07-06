from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..models import TrainingRequirement, RequirementCategory, RequirementStatus

router = APIRouter()


class TrainingRequirementCreate(BaseModel):
    """Request model for creating a training requirement."""
    name: str
    category: RequirementCategory
    description: Optional[str] = None
    hours_required: Optional[float] = None
    hours_completed: float = 0
    status: RequirementStatus = RequirementStatus.NOT_STARTED
    instructor: Optional[str] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class TrainingRequirementUpdate(BaseModel):
    """Request model for updating a training requirement."""
    hours_completed: Optional[float] = None
    status: Optional[RequirementStatus] = None
    instructor: Optional[str] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


@router.post("/items")
async def create_requirement(item: TrainingRequirementCreate, db: Session = Depends(get_db)):
    """Create a new training requirement."""
    db_item = TrainingRequirement(
        name=item.name,
        category=item.category,
        description=item.description,
        hours_required=item.hours_required,
        hours_completed=item.hours_completed,
        status=item.status,
        instructor=item.instructor,
        due_date=item.due_date,
        notes=item.notes
    )

    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    return {
        "id": db_item.id,
        "name": db_item.name,
        "category": db_item.category,
        "status": db_item.status
    }


@router.get("/items")
async def list_requirements(
    category: Optional[RequirementCategory] = None,
    status: Optional[RequirementStatus] = None,
    db: Session = Depends(get_db)
):
    """List training requirements with optional filters."""
    query = db.query(TrainingRequirement)

    if category:
        query = query.filter(TrainingRequirement.category == category)

    if status:
        query = query.filter(TrainingRequirement.status == status)

    items = query.order_by(TrainingRequirement.name).all()

    return {
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "category": item.category,
                "description": item.description,
                "hours_required": item.hours_required,
                "hours_completed": item.hours_completed,
                "status": item.status,
                "instructor": item.instructor,
                "due_date": item.due_date.isoformat() if item.due_date else None,
                "completed_date": item.completed_date.isoformat() if item.completed_date else None,
                "notes": item.notes
            }
            for item in items
        ]
    }


@router.get("/items/{item_id}")
async def get_requirement(item_id: int, db: Session = Depends(get_db)):
    """Get a specific training requirement."""
    item = db.query(TrainingRequirement).filter(TrainingRequirement.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Requirement not found")

    return {
        "id": item.id,
        "name": item.name,
        "category": item.category,
        "description": item.description,
        "hours_required": item.hours_required,
        "hours_completed": item.hours_completed,
        "status": item.status,
        "instructor": item.instructor,
        "due_date": item.due_date.isoformat() if item.due_date else None,
        "completed_date": item.completed_date.isoformat() if item.completed_date else None,
        "notes": item.notes
    }


@router.put("/items/{item_id}")
async def update_requirement(
    item_id: int,
    item_update: TrainingRequirementUpdate,
    db: Session = Depends(get_db)
):
    """Update a training requirement."""
    item = db.query(TrainingRequirement).filter(TrainingRequirement.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Requirement not found")

    if item_update.hours_completed is not None:
        item.hours_completed = item_update.hours_completed
        # Auto-update status based on hours completed
        if item.hours_required and item.hours_completed >= item.hours_required:
            item.status = RequirementStatus.COMPLETED
        elif item.hours_completed > 0:
            item.status = RequirementStatus.IN_PROGRESS
    if item_update.status is not None:
        item.status = item_update.status
        if item_update.status in (RequirementStatus.COMPLETED, RequirementStatus.ENDORSED):
            item.completed_date = datetime.now()
    if item_update.instructor is not None:
        item.instructor = item_update.instructor
    if item_update.due_date is not None:
        item.due_date = item_update.due_date
    if item_update.notes is not None:
        item.notes = item_update.notes

    db.commit()
    db.refresh(item)

    return {
        "id": item.id,
        "name": item.name,
        "hours_completed": item.hours_completed,
        "status": item.status
    }


@router.delete("/items/{item_id}")
async def delete_requirement(item_id: int, db: Session = Depends(get_db)):
    """Delete a training requirement."""
    item = db.query(TrainingRequirement).filter(TrainingRequirement.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Requirement not found")

    db.delete(item)
    db.commit()

    return {"message": "Requirement deleted successfully"}


@router.get("/stats")
async def get_requirement_stats(db: Session = Depends(get_db)):
    """Get training requirement statistics."""
    total_items = db.query(TrainingRequirement).count()

    # Count by status
    status_counts = {}
    for status in RequirementStatus:
        count = db.query(TrainingRequirement).filter(TrainingRequirement.status == status).count()
        status_counts[status.value] = count

    # Count by category
    category_counts = {}
    for category in RequirementCategory:
        count = db.query(TrainingRequirement).filter(TrainingRequirement.category == category).count()
        category_counts[category.value] = count

    # Items not yet completed
    outstanding = db.query(TrainingRequirement).filter(
        TrainingRequirement.status.in_([RequirementStatus.NOT_STARTED, RequirementStatus.IN_PROGRESS])
    ).all()

    return {
        "total_items": total_items,
        "by_status": status_counts,
        "by_category": category_counts,
        "outstanding_items": [
            {
                "id": item.id,
                "name": item.name,
                "hours_required": item.hours_required,
                "hours_completed": item.hours_completed,
                "status": item.status
            }
            for item in outstanding
        ]
    }
