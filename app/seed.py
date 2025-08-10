from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import select

from .db import SessionLocal
from .models import Building, Activity, Organization, OrganizationPhone


def get_or_create_building(db: Session, address: str, lat: float, lon: float) -> Building:
    existing = db.execute(select(Building).where(Building.address == address)).scalar_one_or_none()
    if existing:
        return existing
    b = Building(address=address, latitude=lat, longitude=lon)
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


def get_or_create_activity(db: Session, name: str, parent: Activity | None = None, level: int | None = None) -> Activity:
    q = select(Activity).where(Activity.name == name)
    if parent is None:
        q = q.where(Activity.parent_id.is_(None))
    else:
        q = q.where(Activity.parent_id == parent.id)
    existing = db.execute(q).scalar_one_or_none()
    if existing:
        return existing
    act = Activity(name=name, parent_id=parent.id if parent else None, level=(level if level else (parent.level + 1 if parent else 1)))
    db.add(act)
    db.commit()
    db.refresh(act)
    return act


def create_org_with_details(db: Session, name: str, building: Building, phones: list[str], activities: list[Activity]) -> Organization:
    org = db.execute(select(Organization).where(Organization.name == name)).scalar_one_or_none()
    if org:
        return org
    org = Organization(name=name, building_id=building.id)
    db.add(org)
    db.flush()
    for p in phones:
        db.add(OrganizationPhone(organization_id=org.id, phone_number=p))
    for a in activities:
        org.activities.append(a)
    db.commit()
    db.refresh(org)
    return org


def seed() -> None:
    db = SessionLocal()
    try:
        # Buildings
        b1 = get_or_create_building(db, "г. Москва, ул. Ленина 1, офис 3", 55.7558, 37.6173)
        b2 = get_or_create_building(db, "г. Москва, ул. Блюхера 32/1", 55.7600, 37.6200)
        b3 = get_or_create_building(db, "г. Санкт-Петербург, Невский проспект 10", 59.9343, 30.3351)

        # Activities tree
        food = get_or_create_activity(db, "Еда", None, level=1)
        meat = get_or_create_activity(db, "Мясная продукция", parent=food)
        milk = get_or_create_activity(db, "Молочная продукция", parent=food)

        cars = get_or_create_activity(db, "Автомобили", None, level=1)
        trucks = get_or_create_activity(db, "Грузовые", parent=cars)
        light = get_or_create_activity(db, "Легковые", parent=cars)
        parts = get_or_create_activity(db, "Запчасти", parent=light)
        accessories = get_or_create_activity(db, "Аксессуары", parent=light)

        # Organizations
        create_org_with_details(db, "ООО Рога и Копыта", b2, ["2-222-222", "3-333-333", "8-923-666-13-13"], [meat, milk])
        create_org_with_details(db, "ИП Сыродель", b1, ["8-999-111-22-33"], [milk])
        create_org_with_details(db, "ООО Мясной Дом", b1, ["8-800-555-35-35"], [meat])
        create_org_with_details(db, "ООО АвтоМир", b3, ["8-921-000-00-01"], [light, accessories])
        create_org_with_details(db, "ООО Грузовик-Сервис", b3, ["8-921-000-00-02"], [trucks, parts])
    finally:
        db.close()


if __name__ == "__main__":
    seed() 