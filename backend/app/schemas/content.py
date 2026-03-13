from pydantic import BaseModel
from datetime import datetime
from app.models.content import ProcessingStatus


class ContentResponse(BaseModel):
    id: str
    original_filename: str
    status: ProcessingStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class SummaryResponse(BaseModel):
    content_id: str
    text: str
