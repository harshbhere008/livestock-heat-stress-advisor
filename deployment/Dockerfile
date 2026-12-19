FROM python:3.12-slim

WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY config /app/config
COPY core /app/core
COPY data /app/data
COPY advisory /app/advisory
COPY backend /app/backend

ENV ENVIRONMENT=production
EXPOSE 8000
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
