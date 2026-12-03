FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY data /app/data
COPY scripts /scripts
ENV PYTHONPATH=/app
CMD ["sh","-c","python /scripts/seed.py && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
