# Use official Python 3.12 slim base image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/backend \
    HOST=0.0.0.0 \
    PORT=8000

# Set working directory
WORKDIR /app

# Install system dependencies & uv package manager
RUN apt-get update && apt-get install -y --no-install-recommends curl build-essential && rm -rf /var/lib/apt/lists/*

# Patch OpenSSL security level from 2 → 1 to allow MongoDB Atlas TLS handshake.
# Debian trixie ships OpenSSL 3.x with SECLEVEL=2 by default which causes
# TLSV1_ALERT_INTERNAL_ERROR when connecting to MongoDB Atlas.
RUN sed -i 's/^\s*CipherString\s*=.*/CipherString = DEFAULT@SECLEVEL=1/' /etc/ssl/openssl.cnf || true && \
    grep -q 'CipherString' /etc/ssl/openssl.cnf || echo 'CipherString = DEFAULT@SECLEVEL=1' >> /etc/ssl/openssl.cnf
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency definition files and README from root
COPY pyproject.toml uv.lock README.md ./

# Install python dependencies into virtualenv using uv
RUN uv sync --no-install-project

# Copy backend application code and environment files
COPY backend ./backend
COPY .env ./backend/.env
COPY .env ./.env

# Switch working directory to backend
WORKDIR /app/backend

# Expose backend port 8000
EXPOSE 8000

# Run FastAPI server directly with Python using installed virtualenv
CMD ["/app/.venv/bin/python", "main.py"]
