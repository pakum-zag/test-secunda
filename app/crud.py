from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Tuple
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

import math

from .models import Building, Activity, Organization, OrganizationPhone, organization_activities
from .utils.geo import haversine_km


def create_activity(db: Session, name: str, parent_id: Optional[int] = None) -> Activity:
    if parent_id is not None:
        parent = db.get(Activity, parent_id)
        if parent is None:
            raise ValueError("Parent activity not found")
        level = parent.level + 1
    else:
        level = 1
    if level > 3:
        raise ValueError("Activity nesting level cannot exceed 3")
    activity = Activity(name=name, parent_id=parent_id, level=level)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


def get_activity_descendants(db: Session, activity_id: int) -> List[int]:
    # naive recursive fetch up to 3 levels
    target = db.get(Activity, activity_id)
    if target is None:
        return []
    ids = [target.id]
    level1 = db.execute(select(Activity).where(Activity.parent_id == target.id)).scalars().all()
    ids.extend([a.id for a in level1])
    level2_ids = []
    if level1:
        level1_ids = [a.id for a in level1]
        level2 = db.execute(select(Activity).where(Activity.parent_id.in_(level1_ids))).scalars().all()
        level2_ids = [a.id for a in level2]
        ids.extend(level2_ids)
    level3_ids = []
    if level2_ids:
        level3 = db.execute(select(Activity).where(Activity.parent_id.in_(level2_ids))).scalars().all()
        level3_ids = [a.id for a in level3]
        ids.extend(level3_ids)
    return ids


def get_activity_ids_by_name_with_descendants(db: Session, name: str) -> List[int]:
    roots = db.execute(select(Activity).where(func.lower(Activity.name) == name.lower())).scalars().all()
    ids: List[int] = []
    for a in roots:
        ids.extend(get_activity_descendants(db, a.id))
    # dedupe
    return list(dict.fromkeys(ids))


def list_buildings(db: Session, offset: int = 0, limit: int = 50) -> Tuple[int, List[Building]]:
    total = db.scalar(select(func.count()).select_from(Building)) or 0
    items = db.execute(select(Building).offset(offset).limit(limit)).scalars().all()
    return int(total), items


def get_organization_by_id(db: Session, org_id: int) -> Optional[Organization]:
    return db.execute(
        select(Organization)
        .options(selectinload(Organization.building))
        .options(selectinload(Organization.phones))
        .options(selectinload(Organization.activities))
        .where(Organization.id == org_id)
    ).scalar_one_or_none()


def search_organizations(
    db: Session,
    *,
    building_id: Optional[int] = None,
    activity_id: Optional[int] = None,
    activity_name: Optional[str] = None,
    name_query: Optional[str] = None,
    center_lat: Optional[float] = None,
    center_lon: Optional[float] = None,
    radius_km: Optional[float] = None,
    bbox: Optional[Tuple[float, float, float, float]] = None,  # (min_lat, max_lat, min_lon, max_lon)
    offset: int = 0,
    limit: int = 50,
) -> Tuple[int, List[Organization]]:
    stmt = select(Organization).options(
        selectinload(Organization.building),
        selectinload(Organization.phones),
        selectinload(Organization.activities),
    )

    if building_id is not None:
        stmt = stmt.where(Organization.building_id == building_id)

    # Activity filters
    activity_ids: List[int] = []
    if activity_id is not None:
        activity_ids = get_activity_descendants(db, activity_id)
    elif activity_name is not None:
        activity_ids = get_activity_ids_by_name_with_descendants(db, activity_name)

    if activity_ids:
        stmt = stmt.join(organization_activities).where(organization_activities.c.activity_id.in_(activity_ids)).distinct(Organization.id)

    if name_query:
        like = f"%{name_query.lower()}%"
        stmt = stmt.where(func.lower(Organization.name).like(like))

    # Spatial filters
    if bbox is not None:
        min_lat, max_lat, min_lon, max_lon = bbox
        stmt = stmt.join(Organization.building).where(
            (Building.latitude >= min_lat)
            & (Building.latitude <= max_lat)
            & (Building.longitude >= min_lon)
            & (Building.longitude <= max_lon)
        )

    all_items: List[Organization]
    if center_lat is not None and center_lon is not None and radius_km is not None:
        # Pull a coarse bounding box first to reduce rows
        lat_delta = radius_km / 111.0
        lon_delta = radius_km / (111.0 * max(0.1, abs(math.cos(math.radians(center_lat)))))
        coarse_stmt = stmt.join(Organization.building).where(
            (Building.latitude >= center_lat - lat_delta)
            & (Building.latitude <= center_lat + lat_delta)
            & (Building.longitude >= center_lon - lon_delta)
            & (Building.longitude <= center_lon + lon_delta)
        )
        all_items = db.execute(coarse_stmt).scalars().all()
        filtered = [
            org
            for org in all_items
            if haversine_km(center_lat, center_lon, org.building.latitude, org.building.longitude) <= radius_km
        ]
        total = len(filtered)
        return total, filtered[offset : offset + limit]

    # Non-radius path: count efficiently
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.execute(stmt.offset(offset).limit(limit)).scalars().all()
    return int(total), items 