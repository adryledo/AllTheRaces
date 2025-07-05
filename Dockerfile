# Use the official Python image as a base
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc build-essential && \
    rm -rf /var/lib/apt/lists/*

# Copy backend code
COPY backend/ ./backend/

# Set working directory to backend
WORKDIR /app/backend

# Set PYTHONPATH so local imports work
ENV PYTHONPATH=/app/backend

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Expose the port Flask runs on
EXPOSE 5000

# Set environment variable for Flask
ENV FLASK_APP=main.py

# Command to run the Flask app in development mode
# CMD ["flask", "run", "--host=0.0.0.0"]

# Command to run the Flask app with Gunicorn for production
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "main:app"]

# -w 4 means 4 worker processes (adjust as needed).
# -b 0.0.0.0:5000 binds to all interfaces on port 5000.
# main:app refers to the app object in main.py.