from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..deps import require_api_key
from ..db import get_db
from .. import schemas, crud

router = APIRouter(prefix="/buildings", tags=["buildings"], dependencies=[Depends(require_api_key)])


@router.get(
    "",
    response_model=schemas.PaginatedBuildings,
    summary="Список зданий",
    description="Возвращает список зданий с пагинацией.",
)
def list_buildings(db: Session = Depends(get_db), offset: int = Query(0, ge=0, description="Смещение"), limit: int = Query(50, ge=1, le=200, description="Размер страницы")):
    total, items = crud.list_buildings(db, offset=offset, limit=limit)
    return {"total": total, "items": items} 