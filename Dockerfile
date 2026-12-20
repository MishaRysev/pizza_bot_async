FROM python:3.11-slim

LABEL org.opencontainers.image.source="https://github.com/MishaRysev/pizza_bot_async"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ ./bot/
COPY storage/ ./storage/
COPY config.py main.py ./

CMD ["python", "main.py"]
