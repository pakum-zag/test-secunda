### Каталог организаций (FastAPI + SQLAlchemy + Alembic)

Приложение предоставляет REST API для работы со справочником:
- **Организации**: название, несколько телефонов, одно здание, несколько видов деятельности
- **Здания**: адрес, координаты (широта/долгота)
- **Виды деятельности**: древовидная структура до 3 уровней вложенности

Аутентификация: заголовок `X-API-Key` (статический ключ).
Документация: Swagger UI (`/docs`), ReDoc (`/redoc`).

### Запуск в Docker
```bash
docker compose up -d --build
```
- API: `http://localhost:8000`
- Документация (Swagger): `http://localhost:8000/docs`
- Документация (ReDoc): `http://localhost:8000/redoc`
- Ключ по умолчанию: `supersecretapikey` (передавайте в заголовке `X-API-Key`).

Переменные окружения для БД (используются контейнером приложения):
- `DB_HOST=db`
- `DB_PORT=5432`
- `DB_NAME=catalog`
- `DB_USER=postgres`
- `DB_PASSWORD=postgres`
- `DB_DIALECT=postgresql`
- `DB_DRIVER=psycopg2`

### Локальный запуск (без Docker)
```bash
pip install fastapi uvicorn[standard] SQLAlchemy pydantic pydantic-settings alembic psycopg2-binary python-dotenv
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=catalog
export DB_USER=postgres
export DB_PASSWORD=postgres
export DB_DIALECT=postgresql
export DB_DRIVER=psycopg2
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

### Использование Swagger
1) Откройте `http://localhost:8000/docs`
2) Нажмите Authorize (значок замка)
3) Введите `X-API-Key`: `supersecretapikey`
4) Вызывайте методы прямо из интерфейса

### Основные эндпоинты
- GET `/organizations/{id}` — организация по идентификатору
- GET `/organizations` — поиск организаций по фильтрам:
  - `building_id` — по зданию
  - `activity_id` или `activity_name` — по виду деятельности (учитываются все вложенные виды)
  - `name` — поиск по подстроке в названии (регистронезависимый)
  - Радиус от точки: `center_lat`, `center_lon`, `radius_km`
  - Прямоугольник (bbox): `min_lat`, `max_lat`, `min_lon`, `max_lon`
  - Пагинация: `offset`, `limit`
- GET `/buildings` — список зданий (пагинация)
- POST `/activities` — создать вид деятельности (макс. глубина 3)
- GET `/activities` — список видов деятельности (корневые или по `parent_id`)

### Примеры запросов (cURL)
- Список зданий:
```bash
curl -H "X-API-Key: supersecretapikey" http://localhost:8000/buildings
```
- Организации в здании `id=1`:
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?building_id=1"
```
- По виду деятельности по имени (с потомками), например «Еда»:
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?activity_name=Еда"
```
- По виду деятельности по `activity_id` (с потомками):
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?activity_id=1"
```
- По названию:
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?name=ООО"
```
- По радиусу 2 км от точки:
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?center_lat=55.7558&center_lon=37.6173&radius_km=2"
```
- По прямоугольнику (bbox):
```bash
curl -H "X-API-Key: supersecretapikey" "http://localhost:8000/organizations?min_lat=55.7&max_lat=55.8&min_lon=37.6&max_lon=37.7"
```
- Организация по `id`:
```bash
curl -H "X-API-Key: supersecretapikey" http://localhost:8000/organizations/1
```

### Структура проекта
- `app/models.py` — модели SQLAlchemy
- `app/schemas.py` — Pydantic-схемы 
- `app/crud.py` — бизнес-логика/запросы
- `app/routers/*` — маршруты FastAPI
- `alembic/` — миграции 
- `app/seed.py` — тестовые данные
- `Dockerfile`, `docker-compose.yml` — контейнеризация 