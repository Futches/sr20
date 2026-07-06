from sqlalchemy import Column, Integer, String, DateTime, Text, Enum
from sqlalchemy.sql import func
from ..core.database import Base
import enum


class DocumentType(str, enum.Enum):
    """Types of training documents that can be uploaded."""
    POH = "poh"
    CHECKLIST = "checklist"
    SYLLABUS = "syllabus"
    LESSON_NOTES = "lesson_notes"
    OTHER = "other"


class Document(Base):
    """Model for storing document metadata."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    document_type = Column(Enum(DocumentType), nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    mime_type = Column(String(100))
    description = Column(Text, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Processing status
    is_processed = Column(Integer, default=0)  # 0=pending, 1=processed, 2=error
    processing_error = Column(Text, nullable=True)

    # For vector search reference
    vector_ids = Column(Text, nullable=True)  # JSON array of ChromaDB IDs

    def __repr__(self):
        return f"<Document {self.filename} ({self.document_type})>"
