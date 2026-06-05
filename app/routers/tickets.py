import json
import random

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Result
from app.schemas import CheckRequest, CheckResponse, TicketOut
from app.services.ai_checker import check_answer
from app.services.ticket_store import find_ticket, read_tickets

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.get("", response_model=list[TicketOut])
def list_tickets(
    search: str = "",
    topic: str = "",
    db: Session = Depends(get_db),
) -> list[TicketOut]:
    del db
    tickets = read_tickets()
    if search:
        normalized_search = search.lower()
        tickets = [
            ticket
            for ticket in tickets
            if normalized_search in ticket.question.lower()
            or normalized_search in ticket.reference_answer.lower()
        ]
    if topic:
        tickets = [ticket for ticket in tickets if ticket.topic == topic]
    return tickets


@router.get("/topics", response_model=list[str])
def list_topics(db: Session = Depends(get_db)) -> list[str]:
    del db
    return sorted({ticket.topic for ticket in read_tickets() if ticket.topic})


@router.get("/random", response_model=TicketOut)
def random_ticket(
    topic: str = Query(default=""),
    db: Session = Depends(get_db),
) -> TicketOut:
    del db
    tickets = read_tickets()
    if topic:
        tickets = [ticket for ticket in tickets if ticket.topic == topic]
    if not tickets:
        raise HTTPException(status_code=404, detail="Билеты не найдены")
    return random.choice(tickets)


@router.post("/check", response_model=CheckResponse)
async def check_ticket_answer(payload: CheckRequest, db: Session = Depends(get_db)) -> CheckResponse:
    ticket = find_ticket(payload.ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")

    feedback = await check_answer(ticket.question, ticket.reference_answer, payload.student_answer)
    result = Result(
        ticket_id=ticket.id,
        ticket_number=ticket.number,
        ticket_topic=ticket.topic,
        question=ticket.question,
        reference_answer=ticket.reference_answer,
        student_answer=payload.student_answer,
        score=feedback.score,
        errors=json.dumps(feedback.errors, ensure_ascii=False),
        missing_info=json.dumps(feedback.missing_info, ensure_ascii=False),
        recommendations=json.dumps(feedback.recommendations, ensure_ascii=False),
        final_comment=feedback.final_comment,
    )
    db.add(result)
    db.commit()
    db.refresh(result)

    return CheckResponse(
        result_id=result.id,
        reference_answer=ticket.reference_answer,
        **feedback.model_dump(),
    )
