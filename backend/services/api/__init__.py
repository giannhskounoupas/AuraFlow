"""
REST API Routes
"""
from fastapi import APIRouter
from services.api import intersections, monitoring, auth

router = APIRouter()

# Include sub-routers
router.include_router(intersections.router, prefix="/intersections", tags=["intersections"])
router.include_router(monitoring.router, prefix="/monitoring", tags=["monitoring"])
router.include_router(auth.router, prefix="/auth", tags=["authentication"])

