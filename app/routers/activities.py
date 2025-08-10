from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..deps import require_api_key
from ..db import get_db
from .. import schemas
from ..models import Activity
from .. import crud

router = APIRouter(prefix="/activities", tags=["activities"], dependencies=[Depends(require_api_key)])


@router.post(
    "",
    response_model=schemas.ActivityOut,
    summary="Создать вид деятельности",
    description="Создаёт новый вид деятельности. Максимальная глубина вложенности — 3 уровня.",
)
def create_activity(payload: schemas.ActivityCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_activity(db, name=payload.name, parent_id=payload.parent_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "",
    response_model=List[schemas.ActivityOut],
    summary="Список видов деятельности",
    description="Возвращает список видов деятельности. Если `parent_id` не указан — только корневые.",
)
def list_activities(db: Session = Depends(get_db), parent_id: Optional[int] = Query(default=None, description="Родительский вид")):
    stmt = select(Activity)
    if parent_id is None:
        stmt = stmt.where(Activity.parent_id.is_(None))
    else:
        stmt = stmt.where(Activity.parent_id == parent_id)
    return db.execute(stmt).scalars().all() 