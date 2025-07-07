"""
Database connection and ORM setup using SQLAlchemy
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import os
from typing import Optional, Dict, Any
from .core.encryption import encrypt_data, decrypt_data

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./medora_ai.db")

engine = create_engine(DATABASE_URL, pool_size=20, max_overflow=0)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    encrypted_phone = Column(Text)
    encrypted_address = Column(Text)
    role = Column(String(20), default="patient")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    conversations = relationship("Conversation", back_populates="user")
    medical_analyses = relationship("MedicalAnalysis", back_populates="user")

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_id = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    language = Column(String(10), default="en")
    context = Column(JSON)
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="conversations")

class MedicalAnalysis(Base):
    __tablename__ = "medical_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    analysis_type = Column(String(50), nullable=False)
    image_path = Column(String(255))
    analysis_result = Column(JSON, nullable=False)
    ai_explanation = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=False)
    severity_level = Column(String(20), nullable=False)
    language = Column(String(10), default="en")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="medical_analyses")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    resource = Column(String(100), nullable=False)
    details = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class NutritionSuggestion(Base):
    __tablename__ = "nutrition_suggestions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    user_profile = Column(JSON, nullable=False)
    nutrition_analysis = Column(JSON, nullable=False)
    nutrition_plan = Column(JSON, nullable=False)
    recommendations = Column(JSON, nullable=False)
    meal_suggestions = Column(JSON, nullable=False)
    language = Column(String(10), default="en")
    created_at = Column(DateTime, default=datetime.utcnow)

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    Base.metadata.create_all(bind=engine)

async def init_db():
    """Initialize database by creating all tables"""
    create_tables()

def encrypt_user_data(user_data: Dict[str, Any]) -> Dict[str, Any]:
    encrypted_data = user_data.copy()
    if "phone" in encrypted_data:
        encrypted_data["encrypted_phone"] = encrypt_data(encrypted_data.pop("phone"))
    if "address" in encrypted_data:
        encrypted_data["encrypted_address"] = encrypt_data(encrypted_data.pop("address"))
    return encrypted_data

def decrypt_user_data(user: User) -> Dict[str, Any]:
    user_data = {
        "id": str(user.id),
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat()
    }
    
    if user.encrypted_phone:
        user_data["phone"] = decrypt_data(user.encrypted_phone)
    if user.encrypted_address:
        user_data["address"] = decrypt_data(user.encrypted_address)
    
    return user_data
