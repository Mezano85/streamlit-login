# syntax=docker/dockerfile:1
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1

# Install system deps
RUN apt-get update -y && apt-get install -y --no-install-recommends \
	curl ca-certificates && \
	rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install Python deps first (better caching)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app ./app
COPY .env ./.env

# Streamlit config to listen on 0.0.0.0 and respect PORT
ENV STREAMLIT_SERVER_HEADLESS=true \
	STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
	STREAMLIT_SERVER_PORT=${PORT:-8501}

EXPOSE 8501

CMD ["bash", "-lc", "streamlit run app/app.py --server.address=0.0.0.0 --server.port=${PORT:-8501}"]