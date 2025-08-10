from __future__ import annotations

from typing import List, Optional
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Table,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .db import Base


# Association table for many-to-many between Organization and Activity
organization_activities = Table(
    "organization_activities",
    Base.metadata,
    Column("organization_id", ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
    Column("activity_id", ForeignKey("activities.id", ondelete="CASCADE"), primary_key=True),
    UniqueConstraint("organization_id", "activity_id", name="uq_org_activity"),
)


class Building(Base):
    __tablename__ = "buildings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    address: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    organizations: Mapped[List[Organization]] = relationship("Organization", back_populates="building")


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("activities.id", ondelete="SET NULL"))
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    __table_args__ = (
        UniqueConstraint("name", "parent_id", name="uq_activity_name_parent"),
        CheckConstraint("level >= 1 AND level <= 3", name="ck_activity_level_range"),
    )

    parent: Mapped[Optional[Activity]] = relationship("Activity", remote_side=[id], backref="children")
    organizations: Mapped[List[Organization]] = relationship(
        secondary=organization_activities, back_populates="activities"
    )


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    building_id: Mapped[int] = mapped_column(ForeignKey("buildings.id", ondelete="RESTRICT"), nullable=False)

    building: Mapped[Building] = relationship("Building", back_populates="organizations")
    phones: Mapped[List[OrganizationPhone]] = relationship(
        "OrganizationPhone", back_populates="organization", cascade="all, delete-orphan"
    )
    activities: Mapped[List[Activity]] = relationship(
        secondary=organization_activities, back_populates="organizations"
    )


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    phone_number: Mapped[str] = mapped_column(String(50), nullable=False)

    __table_args__ = (
        UniqueConstraint("organization_id", "phone_number", name="uq_org_phone"),
    )

    organization: Mapped[Organization] = relationship("Organization", back_populates="phones")
