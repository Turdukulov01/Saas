FROM python:3.12-slim

LABEL authors="Ainz"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# менеджер пакетов
RUN pip install --no-cache-dir uv

# юзер для рантайма
RUN useradd -ms /bin/bash appuser

WORKDIR /app

# манифесты для кеша
COPY pyproject.toml uv.lock* /app/

# ставим зависимости на билде
RUN uv sync --frozen --no-dev || uv sync --no-dev

# код
COPY . /app

# .venv в PATH
ENV PATH="/app/.venv/bin:${PATH}"

# передаём владение, чтобы рантайм-процессы могли писать при необходимости
RUN chown -R appuser:appuser /app

# отключаем автосинк uv при запуске
ENV UV_NO_SYNC=1

USER appuser

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
