import json

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Result
from app.schemas import ResultOut, StatsOut

router = APIRouter(prefix="/api/history", tags=["history"])


def _result_to_schema(result: Result) -> ResultOut:
    return ResultOut(
        id=result.id,
        created_at=result.created_at,
        ticket_id=result.ticket_id,
        ticket_number=result.ticket_number,
        ticket_topic=result.ticket_topic,
        question=result.question,
        reference_answer=result.reference_answer,
        student_answer=result.student_answer,
        score=result.score,
        errors=json.loads(result.errors or "[]"),
        missing_info=json.loads(result.missing_info or "[]"),
        recommendations=json.loads(result.recommendations or "[]"),
        final_comment=result.final_comment,
    )


@router.get("", response_model=list[ResultOut])
def history(db: Session = Depends(get_db)) -> list[ResultOut]:
    results = db.scalars(select(Result).order_by(Result.created_at.desc())).all()
    return [_result_to_schema(result) for result in results]


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)) -> StatsOut:
    scores = db.execute(
        select(
            func.avg(Result.score),
            func.count(Result.id),
            func.max(Result.score),
            func.min(Result.score),
        )
    ).one()
    progress_rows = db.scalars(select(Result).order_by(Result.created_at)).all()
    progress = [
        {
            "date": result.created_at.isoformat(),
            "score": result.score,
            "ticket": result.ticket_number,
        }
        for result in progress_rows
    ]

    return StatsOut(
        average_score=round(float(scores[0] or 0), 1),
        completed_count=int(scores[1] or 0),
        best_score=scores[2],
        worst_score=scores[3],
        progress=progress,
    )
