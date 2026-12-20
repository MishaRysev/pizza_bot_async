FROM python:3.11-slim

ARG GITHUB_REPOSITORY=MishaRysev/pizza_bot
LABEL org.opencontainers.image.source="https://github.com/${GITHUB_REPOSITORY}"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ ./bot/
COPY storage/ ./storage/
COPY config.py main.py ./

CMD ["python", "main.py"]
