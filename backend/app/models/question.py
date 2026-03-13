import uuid
import json

from sqlalchemy import Column, String, Text, Integer, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import mapped_column

from app.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content_id = Column(String(36), ForeignKey("contents.id"), nullable=False)
    question = Column(Text, nullable=False)
    choices = Column(Text, nullable=False)   # JSON 문자열 → SQLite/PostgreSQL 호환
    answer = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @property
    def choices_list(self) -> list:
        return json.loads(self.choices)
