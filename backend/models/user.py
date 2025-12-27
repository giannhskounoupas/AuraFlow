"""
User database model
"""
from sqlalchemy import Column, String, Boolean
from models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """
    User model - operators, admins, maintenance staff
    """
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    role = Column(String, nullable=False, default="operator")  # super_admin, operator, maintenance
    disabled = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"

