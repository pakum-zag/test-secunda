from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..deps import require_api_key
from ..db import get_db
from .. import schemas
from .. import crud

router = APIRouter(prefix="/organizations", tags=["organizations"], dependencies=[Depends(require_api_key)])


@router.get(
    "/{organization_id}",
    response_model=schemas.OrganizationOut,
    summary="Организация по идентификатору",
    description="Возвращает полную информацию об организации: здание, телефоны, виды деятельности.",
)
def get_organization(organization_id: int, db: Session = Depends(get_db)):
    org = crud.get_organization_by_id(db, organization_id)
    if not org:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.get(
    "",
    response_model=schemas.PaginatedOrganizations,
    summary="Поиск организаций",
    description=(
        "Фильтры:\n"
        "- по зданию: `building_id`\n"
        "- по виду деятельности: `activity_id` или `activity_name` (с учетом всех вложенных дочерних видов)\n"
        "- по названию: `name` (поиск по подстроке, регистронезависимый)\n"
        "- по радиусу от точки: `center_lat`, `center_lon`, `radius_km` (км)\n"
        "- по прямоугольной области (bbox): `min_lat`, `max_lat`, `min_lon`, `max_lon`\n\n"
        "Пагинация: `offset`, `limit`."
    ),
)
def search_organizations(
    db: Session = Depends(get_db),
    building_id: Optional[int] = Query(default=None, description="Идентификатор здания"),
    activity_id: Optional[int] = Query(default=None, description="Идентификатор вида деятельности (с потомками)"),
    activity_name: Optional[str] = Query(default=None, description="Название вида деятельности (с потомками)"),
    name: Optional[str] = Query(default=None, description="Поиск по подстроке в названии"),
    center_lat: Optional[float] = Query(default=None, description="Широта центра радиуса"),
    center_lon: Optional[float] = Query(default=None, description="Долгота центра радиуса"),
    radius_km: Optional[float] = Query(default=None, description="Радиус поиска в километрах"),
    min_lat: Optional[float] = Query(default=None, description="Минимальная широта bbox"),
    max_lat: Optional[float] = Query(default=None, description="Максимальная широта bbox"),
    min_lon: Optional[float] = Query(default=None, description="Минимальная долгота bbox"),
    max_lon: Optional[float] = Query(default=None, description="Максимальная долгота bbox"),
    offset: int = Query(default=0, ge=0, description="Смещение выборки"),
    limit: int = Query(default=50, ge=1, le=200, description="Размер страницы"),
):
    bbox = None
    if all(v is not None for v in [min_lat, max_lat, min_lon, max_lon]):
        bbox = (min_lat, max_lat, min_lon, max_lon)

    total, items = crud.search_organizations(
        db,
        building_id=building_id,
        activity_id=activity_id,
        activity_name=activity_name,
        name_query=name,
        center_lat=center_lat,
        center_lon=center_lon,
        radius_km=radius_km,
        bbox=bbox,
        offset=offset,
        limit=limit,
    )
    return {"total": total, "items": items} 