import json
from pydantic import BaseModel, field_validator
from typing import List


class QuestionResponse(BaseModel):
    id: str
    question: str
    choices: List[str]
    answer: int
    explanation: str | None = None

    model_config = {"from_attributes": True}

    @field_validator("choices", mode="before")
    @classmethod
    def parse_choices(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v
