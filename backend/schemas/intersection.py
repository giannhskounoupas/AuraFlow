"""
Intersection Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class IntersectionBase(BaseModel):
    """Base intersection schema"""
    name: str
    location: Dict  # {"lat": float, "lng": float, "address": str}
    status: str = "active"
    min_green_time: float = 5.0
    max_green_time: float = 90.0
    yellow_time: float = 3.0
    camera_urls: Optional[list] = None


class IntersectionCreate(IntersectionBase):
    """Schema for creating an intersection"""
    id: str


class IntersectionUpdate(BaseModel):
    """Schema for updating an intersection"""
    name: Optional[str] = None
    status: Optional[str] = None
    min_green_time: Optional[float] = None
    max_green_time: Optional[float] = None
    yellow_time: Optional[float] = None
    camera_urls: Optional[list] = None


class IntersectionResponse(IntersectionBase):
    """Schema for intersection response"""
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

