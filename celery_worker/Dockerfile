FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY celery_worker/ ./celery_worker/

CMD ["celery", "-A", "celery_worker.tasks", "worker", "--loglevel=info"]
