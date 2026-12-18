# Stage 1: Build dependencies
FROM python:3.14-slim AS builder

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# Stage 2: Final application image
FROM python:3.14-slim

WORKDIR /app

COPY --from=builder /install /usr/local
COPY main.py .

# Create a non-root user
RUN useradd --create-home appuser

# Give ownership of application directory
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
