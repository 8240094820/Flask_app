# ----------------------------
# Stage 1: Base Environment
# ----------------------------
FROM python:3.10.9-slim AS base

# Set work directory
WORKDIR /app

# Install OS dependencies (for pdf2image + easyocr)
RUN apt-get update && apt-get install -y \
    poppler-utils \
    tesseract-ocr \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency list
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy entire application
COPY . .

# Expose Flask port
EXPOSE 8080

# Set environment variables
ENV FLASK_ENV=production \
    PYTHONUNBUFFERED=1

# Default command to run app
CMD ["python", "main.py"]


