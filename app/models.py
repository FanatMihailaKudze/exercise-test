from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Result(Base):
    __tablename__ = "results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    ticket_id: Mapped[int] = mapped_column(Integer, index=True)
    ticket_number: Mapped[int] = mapped_column(Integer, index=True)
    ticket_topic: Mapped[str] = mapped_column(String(120), default="Общее")
    question: Mapped[str] = mapped_column(Text)
    reference_answer: Mapped[str] = mapped_column(Text)
    student_answer: Mapped[str] = mapped_column(Text)
    score: Mapped[int] = mapped_column(Integer)
    errors: Mapped[str] = mapped_column(Text, default="[]")
    missing_info: Mapped[str] = mapped_column(Text, default="[]")
    recommendations: Mapped[str] = mapped_column(Text, default="[]")
    final_comment: Mapped[str] = mapped_column(Text, default="")
