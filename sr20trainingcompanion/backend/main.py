#!/usr/bin/env python3
"""
Cirrus SR20 Training Companion - Main Application
"""
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path

from app.core.config import settings
from app.core.database import init_db
from app.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("Starting Cirrus SR20 Training Companion API...")

    # Create upload directories
    upload_dirs = [
        Path(settings.UPLOAD_DIR) / "documents",
        Path(settings.UPLOAD_DIR) / "notes"
    ]

    for directory in upload_dirs:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")

    # Initialize database
    init_db()
    print("Database initialized")

    # Create ChromaDB directory
    Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)
    print(f"Vector database directory: {settings.CHROMA_PERSIST_DIR}")

    print(f"Server ready at http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}")
    print(f"API docs available at http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}/docs")

    yield

    # Shutdown
    print("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT
    }


# Serve the built React frontend, if present (production deployment).
# In local development the frontend runs on its own dev server instead.
FRONTEND_BUILD_DIR = Path(__file__).parent.parent / "frontend" / "build"

if FRONTEND_BUILD_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=FRONTEND_BUILD_DIR / "static"),
        name="static"
    )

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve the React app for any route not already handled above."""
        index_file = FRONTEND_BUILD_DIR / "index.html"
        if not index_file.exists():
            raise HTTPException(status_code=404, detail="Frontend build not found")
        return FileResponse(index_file)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG
    )
