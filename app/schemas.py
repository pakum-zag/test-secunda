from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class BuildingCreate(BaseModel):
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")


class BuildingOut(BaseModel):
    id: int = Field(..., description="Идентификатор здания")
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")

    model_config = {
        "from_attributes": True,
        "title": "Здание",
        "json_schema_extra": {"description": "Модель здания"},
    }


class ActivityCreate(BaseModel):
    name: str = Field(..., description="Название вида деятельности")
    parent_id: Optional[int] = Field(None, description="Родитель (если есть)")


class ActivityOut(BaseModel):
    id: int = Field(..., description="Идентификатор вида деятельности")
    name: str = Field(..., description="Название")
    parent_id: Optional[int] = Field(None, description="Родительский вид")
    level: int = Field(..., description="Уровень вложенности (1..3)")

    model_config = {
        "from_attributes": True,
        "title": "Вид деятельности",
        "json_schema_extra": {"description": "Классификатор рода деятельности (до 3 уровней)"},
    }


class OrganizationPhoneOut(BaseModel):
    id: int = Field(..., description="Идентификатор телефона")
    phone_number: str = Field(..., description="Номер телефона")

    model_config = {
        "from_attributes": True,
        "title": "Телефон организации",
    }


class OrganizationCreate(BaseModel):
    name: str = Field(..., description="Название организации")
    building_id: int = Field(..., description="Идентификатор здания")
    phone_numbers: List[str] = Field(default_factory=list, description="Номера телефонов")
    activity_ids: List[int] = Field(default_factory=list, description="Идентификаторы видов деятельности")


class OrganizationOut(BaseModel):
    id: int = Field(..., description="Идентификатор организации")
    name: str = Field(..., description="Название организации")
    building: BuildingOut = Field(..., description="Здание, в котором находится организация")
    phones: List[OrganizationPhoneOut] = Field(default_factory=list, description="Телефоны организации")
    activities: List[ActivityOut] = Field(default_factory=list, description="Виды деятельности организации")

    model_config = {
        "from_attributes": True,
        "title": "Организация",
    }


class OrganizationSummaryOut(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True,
        "title": "Краткая организация",
    }


class PaginatedOrganizations(BaseModel):
    total: int = Field(..., description="Общее число записей")
    items: List[OrganizationOut] = Field(default_factory=list, description="Список организаций")


class PaginatedBuildings(BaseModel):
    total: int = Field(..., description="Общее число записей")
    items: List[BuildingOut] = Field(default_factory=list, description="Список зданий") 