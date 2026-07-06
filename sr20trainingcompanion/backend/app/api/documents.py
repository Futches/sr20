from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Optional
import aiofiles
import os
from pathlib import Path
import uuid

from ..core.database import get_db
from ..core.config import settings
from ..models import Document, DocumentType
from ..services import DocumentProcessor, VectorStore

router = APIRouter()

# Initialize services
doc_processor = DocumentProcessor(settings.UPLOAD_DIR)
vector_store = VectorStore(
    persist_directory=settings.CHROMA_PERSIST_DIR,
    collection_name=settings.COLLECTION_NAME,
    embedding_model=settings.EMBEDDING_MODEL
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    document_type: DocumentType = Form(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload and process a training document."""

    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_ext} not allowed. Allowed types: {settings.allowed_extensions_list}"
        )

    # Create upload directory structure
    upload_subdir = {
        DocumentType.POH: "documents",
        DocumentType.CHECKLIST: "documents",
        DocumentType.SYLLABUS: "documents",
        DocumentType.LESSON_NOTES: "notes",
        DocumentType.OTHER: "documents"
    }.get(document_type, "documents")

    upload_path = Path(settings.UPLOAD_DIR) / upload_subdir
    upload_path.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = upload_path / unique_filename

    # Save file
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

    # Get file size
    file_size = os.path.getsize(file_path)

    # Create database record
    db_document = Document(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        document_type=document_type,
        file_size=file_size,
        mime_type=file.content_type,
        description=description,
        is_processed=0
    )

    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    # Process document (extract text and add to vector store)
    try:
        # Extract text
        result = doc_processor.process_document(str(file_path))

        if result.get('error'):
            db_document.is_processed = 2  # Error state
            db_document.processing_error = result['error']
        else:
            text = result.get('text', '')

            # Only add to vector store if there's text content
            if text and text.strip():
                # Chunk the text
                chunks = doc_processor.chunk_text(text)

                # Prepare metadata for each chunk
                metadatas = []
                for i, chunk in enumerate(chunks):
                    metadatas.append({
                        'document_id': str(db_document.id),
                        'filename': file.filename,
                        'document_type': document_type.value,
                        'chunk_index': str(i),
                        'total_chunks': str(len(chunks)),
                        'page': str(i // 3 + 1)  # Rough page estimate
                    })

                # Add to vector store
                vector_ids = vector_store.add_documents(
                    texts=chunks,
                    metadatas=metadatas
                )

                db_document.vector_ids = ','.join(vector_ids)
                db_document.is_processed = 1  # Processed successfully
            else:
                # No text content extracted
                db_document.is_processed = 1
                db_document.processing_error = "No text content extracted"

        db.commit()

    except Exception as e:
        db_document.is_processed = 2
        db_document.processing_error = str(e)
        db.commit()

    return {
        "id": db_document.id,
        "filename": db_document.original_filename,
        "document_type": db_document.document_type,
        "file_size": db_document.file_size,
        "is_processed": db_document.is_processed,
        "processing_error": db_document.processing_error
    }


@router.get("/list")
async def list_documents(
    document_type: Optional[DocumentType] = None,
    db: Session = Depends(get_db)
):
    """List all uploaded documents."""
    query = db.query(Document)

    if document_type:
        query = query.filter(Document.document_type == document_type)

    documents = query.order_by(Document.created_at.desc()).all()

    return {
        "documents": [
            {
                "id": doc.id,
                "filename": doc.original_filename,
                "document_type": doc.document_type,
                "file_size": doc.file_size,
                "description": doc.description,
                "is_processed": doc.is_processed,
                "created_at": doc.created_at.isoformat() if doc.created_at else None
            }
            for doc in documents
        ]
    }


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document."""
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete from vector store
    try:
        vector_store.delete_by_document_id(document_id)
    except Exception as e:
        print(f"Error deleting from vector store: {e}")

    # Delete file
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except Exception as e:
        print(f"Error deleting file: {e}")

    # Delete database record
    db.delete(document)
    db.commit()

    return {"message": "Document deleted successfully"}


@router.get("/stats")
async def get_document_stats(db: Session = Depends(get_db)):
    """Get document statistics."""
    total_docs = db.query(Document).count()
    by_type = {}

    for doc_type in DocumentType:
        count = db.query(Document).filter(Document.document_type == doc_type).count()
        by_type[doc_type.value] = count

    vector_stats = vector_store.get_collection_stats()

    return {
        "total_documents": total_docs,
        "by_type": by_type,
        "vector_store": vector_stats
    }
