from datetime import datetime

from pydantic import BaseModel, Field


class TicketBase(BaseModel):
    number: int = Field(..., ge=1)
    topic: str = Field(default="Общее", min_length=1, max_length=120)
    question: str = Field(..., min_length=5)
    reference_answer: str = Field(..., min_length=5)


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    number: int | None = Field(default=None, ge=1)
    topic: str | None = Field(default=None, min_length=1, max_length=120)
    question: str | None = Field(default=None, min_length=5)
    reference_answer: str | None = Field(default=None, min_length=5)


class TicketOut(TicketBase):
    id: int

    model_config = {"from_attributes": True}


class CheckRequest(BaseModel):
    ticket_id: int
    student_answer: str = Field(..., min_length=1)


class AiFeedback(BaseModel):
    score: int = Field(..., ge=0, le=100)
    errors: list[str] = Field(default_factory=list)
    missing_info: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    final_comment: str = ""


class CheckResponse(AiFeedback):
    result_id: int
    reference_answer: str


class ResultOut(AiFeedback):
    id: int
    created_at: datetime
    ticket_id: int
    ticket_number: int
    ticket_topic: str
    question: str
    reference_answer: str
    student_answer: str

    model_config = {"from_attributes": True}


class StatsOut(BaseModel):
    average_score: float
    completed_count: int
    best_score: int | None
    worst_score: int | None
    progress: list[dict]
