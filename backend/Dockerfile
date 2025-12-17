FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . /app

# Create directories for media and static files
RUN mkdir -p /app/media /app/static

# Expose port
EXPOSE 8000

# Run migrations, setup company with ZapSign token, and start server
CMD ["bash", "-lc", "python manage.py makemigrations signatures && python manage.py migrate && python manage.py setup_company && python manage.py runserver 0.0.0.0:8000"]
