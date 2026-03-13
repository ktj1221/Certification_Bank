import uuid
import enum

from sqlalchemy import Column, String, Text, DateTime, Enum
from sqlalchemy.sql import func

from app.database import Base


class ProcessingStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Content(Base):
    __tablename__ = "contents"

    # String(36) 사용 → SQLite / PostgreSQL 모두 호환
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(Enum(ProcessingStatus), default=ProcessingStatus.pending)
    summary_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
