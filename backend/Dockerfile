FROM python:3.12-slim

WORKDIR /app

# System deps kept minimal — mock mode needs no native libraries.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV MINDLY_MOCK_MODE=true \
    MINDLY_AUTO_SEED=true \
    MINDLY_DATA_DIR=/data \
    PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
