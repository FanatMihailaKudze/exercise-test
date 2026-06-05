import json
import shutil
from pathlib import Path

from app.schemas import TicketCreate, TicketOut

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
TICKETS_FILE = DATA_DIR / "tickets.json"
EXAMPLE_FILE = DATA_DIR / "tickets.example.json"


def ensure_ticket_file() -> None:
    """Create the editable tickets JSON from the example file when it is missing."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not TICKETS_FILE.exists() and EXAMPLE_FILE.exists():
        shutil.copyfile(EXAMPLE_FILE, TICKETS_FILE)
    elif not TICKETS_FILE.exists():
        TICKETS_FILE.write_text("[]", encoding="utf-8")


def read_tickets() -> list[TicketOut]:
    ensure_ticket_file()
    raw_items = json.loads(TICKETS_FILE.read_text(encoding="utf-8") or "[]")
    tickets = [TicketCreate.model_validate(item) for item in raw_items]
    return [
        TicketOut(id=ticket.number, **ticket.model_dump())
        for ticket in sorted(tickets, key=lambda item: item.number)
    ]


def write_tickets(tickets: list[TicketOut | TicketCreate]) -> None:
    ensure_ticket_file()
    normalized = [
        TicketCreate.model_validate(ticket.model_dump()).model_dump()
        for ticket in sorted(tickets, key=lambda item: item.number)
    ]
    TICKETS_FILE.write_text(
        json.dumps(normalized, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def find_ticket(ticket_id: int) -> TicketOut | None:
    return next((ticket for ticket in read_tickets() if ticket.id == ticket_id), None)
