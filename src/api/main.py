"""Main FastAPI application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
import logging

from src.config import settings
from src.api.routes import chat, health, metrics, debug
from src.utils.logger import setup_logger
from fastapi.responses import HTMLResponse
from pathlib import Path

# Setup logger
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Starting Genie Multi-Agent System...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug Mode: {settings.debug}")
    
    # Initialize components here
    # - Vector stores
    # - Redis connection
    # - Agent initialization
    
    yield
    
    logger.info("Shutting down Genie Multi-Agent System...")


# Create FastAPI app
app = FastAPI(
    title="Genie Multi-Agent RAG System",
    description="AI-powered support system with multi-agent architecture using LangGraph",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(metrics.router, prefix="/api/v1", tags=["Metrics"])

# Include debug router (only in debug mode)
if settings.debug:
    app.include_router(debug.router, prefix="/api/v1", tags=["Debug"])

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.debug else "An error occurred"
        }
    )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Genie Multi-Agent RAG System",
        "version": "0.1.0",
        "status": "operational",
        "docs": "/docs" if settings.debug else None,
        "debug_ui": "/debug" if settings.debug else None
    }


@app.get("/debug", response_class=HTMLResponse, include_in_schema=False)
async def debug_ui():
    """Debug UI interface."""
    if not settings.debug:
        return HTMLResponse(content="<h1>Debug UI not available in production</h1>", status_code=403)
    
    template_path = Path(__file__).parent / "templates" / "debug_ui.html"
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        workers=1 if settings.debug else settings.api_workers,
        log_level=settings.log_level.lower()
    )
