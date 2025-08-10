from fastapi import FastAPI
from .routers import organizations, buildings, activities

app = FastAPI(
    title="Каталог организаций",
    description=(
        "REST API для работы со справочником организаций, зданий и видов деятельности.\n\n"
        "Аутентификация выполняется статическим API-ключом через заголовок `X-API-Key`.\n"
        "Документация доступна в Swagger UI и ReDoc."
    ),
    version="1.0.0",
    openapi_tags=[
        {"name": "organizations", "description": "Работа с организациями: поиск, получение по идентификатору."},
        {"name": "buildings", "description": "Работа со зданиями: список зданий."},
        {"name": "activities", "description": "Работа с видами деятельности: создание, список."},
    ],
)

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)


@app.get("/", summary="Проверка работоспособности", description="Возвращает статус сервиса.")
def read_root():
    return {"status": "ok"} 