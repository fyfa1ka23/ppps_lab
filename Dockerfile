FROM python:3.12-slim

WORKDIR /app

COPY registry/ ./registry/
COPY main.py .

CMD ["python", "main.py"]