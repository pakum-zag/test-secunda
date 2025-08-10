FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
# Using psycopg2-binary avoids system libpq

COPY app /app/app
COPY alembic.ini /app/alembic.ini
COPY alembic /app/alembic

# Install Python dependencies directly
RUN pip install --no-cache-dir \
    fastapi==0.111.0 \
    uvicorn[standard]==0.30.1 \
    SQLAlchemy==2.0.30 \
    pydantic==2.7.1 \
    pydantic-settings==2.3.1 \
    alembic==1.13.1 \
    psycopg2-binary==2.9.9 \
    python-dotenv==1.0.1

EXPOSE 8000

CMD alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000 