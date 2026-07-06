from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict

from ..core.config import settings
from ..services import VectorStore, QAService

router = APIRouter()

# Initialize services
vector_store = VectorStore(
    persist_directory=settings.CHROMA_PERSIST_DIR,
    collection_name=settings.COLLECTION_NAME,
    embedding_model=settings.EMBEDDING_MODEL
)

qa_service = QAService(vector_store=vector_store)


class QuestionRequest(BaseModel):
    """Request model for Q&A."""
    question: str
    conversation_history: Optional[List[Dict[str, str]]] = None
    n_context_docs: int = 5


class NextLessonRequest(BaseModel):
    """Request model for next lesson suggestions."""
    current_progress: str


@router.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    Ask a question about SR20 systems, procedures, or training.
    Uses RAG to find relevant context from uploaded training documents.
    """
    try:
        result = qa_service.answer_question(
            question=request.question,
            conversation_history=request.conversation_history,
            n_context_docs=request.n_context_docs
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@router.post("/next-lesson")
async def suggest_next_lesson(request: NextLessonRequest):
    """
    Suggest next training lessons based on current progress.
    """
    try:
        result = qa_service.suggest_next_lesson(
            current_progress=request.current_progress
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating suggestions: {str(e)}"
        )


@router.get("/search")
async def search_documents(query: str, n_results: int = 10):
    """
    Search through uploaded documents using semantic search.
    Useful for finding specific sections or topics.
    """
    try:
        results = vector_store.search(
            query=query,
            n_results=n_results
        )

        return {
            "query": query,
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching documents: {str(e)}"
        )
