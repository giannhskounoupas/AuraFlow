"""
Intersection database model
"""
from sqlalchemy import Column, String, JSON, Boolean, Float
from models.base import Base, TimestampMixin


class Intersection(Base, TimestampMixin):
    """
    Intersection model - represents a traffic intersection
    """
    __tablename__ = "intersections"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    location = Column(JSON, nullable=False)  # {"lat": float, "lng": float, "address": str}
    status = Column(String, default="active")  # active, maintenance, disabled
    is_active = Column(Boolean, default=True)
    
    # Configuration
    min_green_time = Column(Float, default=5.0)
    max_green_time = Column(Float, default=90.0)
    yellow_time = Column(Float, default=3.0)
    
    # Camera configuration
    camera_urls = Column(JSON, nullable=True)  # List of camera stream URLs
    
    def __repr__(self):
        return f"<Intersection(id={self.id}, name={self.name})>"

