from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import TicketCreate, TicketOut, TicketUpdate
from app.services.ticket_store import read_tickets, write_tickets

router = APIRouter(prefix="/api/admin/tickets", tags=["admin"])


def _ensure_unique_number(tickets: list[TicketOut], number: int, current_id: int | None = None) -> None:
    ticket = next((item for item in tickets if item.number == number), None)
    if ticket and ticket.id != current_id:
        raise HTTPException(status_code=409, detail="Билет с таким номером уже существует")


@router.post("", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)) -> TicketOut:
    del db
    tickets = read_tickets()
    _ensure_unique_number(tickets, payload.number)
    ticket = TicketOut(id=payload.number, **payload.model_dump())
    tickets.append(ticket)
    write_tickets(tickets)
    return ticket


@router.put("/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, payload: TicketUpdate, db: Session = Depends(get_db)) -> TicketOut:
    del db
    tickets = read_tickets()
    ticket = next((item for item in tickets if item.id == ticket_id), None)
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")

    data = payload.model_dump(exclude_unset=True)
    if "number" in data:
        _ensure_unique_number(tickets, data["number"], current_id=ticket.id)

    updated_data = ticket.model_dump()
    updated_data.update(data)
    updated_data["id"] = updated_data["number"]
    updated = TicketOut.model_validate(updated_data)
    tickets = [updated if item.id == ticket_id else item for item in tickets]
    write_tickets(tickets)
    return updated


@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)) -> None:
    del db
    tickets = read_tickets()
    next_tickets = [ticket for ticket in tickets if ticket.id != ticket_id]
    if len(next_tickets) == len(tickets):
        raise HTTPException(status_code=404, detail="Билет не найден")
    write_tickets(next_tickets)


@router.post("/import", response_model=list[TicketOut])
def import_tickets(payload: list[TicketCreate], db: Session = Depends(get_db)) -> list[TicketOut]:
    del db
    tickets = read_tickets()
    for item in payload:
        next_ticket = TicketOut(id=item.number, **item.model_dump())
        existing_index = next((index for index, ticket in enumerate(tickets) if ticket.number == item.number), None)
        if existing_index is not None:
            tickets[existing_index] = next_ticket
        else:
            tickets.append(next_ticket)
    write_tickets(tickets)
    return read_tickets()
