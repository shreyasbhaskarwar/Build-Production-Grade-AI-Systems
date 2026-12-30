FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY artifacts ./artifacts
COPY .env.example ./.env

ENV APP_ENV=prod
ENV ARTIFACTS_DIR=artifacts
ENV MODEL_VERSION=model_v1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
