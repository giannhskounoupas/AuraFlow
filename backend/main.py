"""
AuraFlow - Main Application Entry Point
Smart Traffic Management System with AI
"""
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from services.api import router as api_router
from services.traffic_control.server import start_grpc_server
from utils.logging import setup_logging
from utils.config import get_settings

settings = get_settings()
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting AuraFlow Traffic Management System")
    
    # Start gRPC server in background
    grpc_server = await start_grpc_server()
    
    yield
    
    # Shutdown
    logger.info("Shutting down AuraFlow")
    if grpc_server:
        grpc_server.stop(grace=5)


app = FastAPI(
    title="AuraFlow API",
    description="Smart Traffic Management System with AI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AuraFlow",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "components": {
            "api": "operational",
            "database": "operational",  # TODO: Add actual health checks
            "redis": "operational",
            "grpc_server": "operational"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

