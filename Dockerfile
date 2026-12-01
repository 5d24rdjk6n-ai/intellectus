FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Flask application
COPY . .

# Flask application port
EXPOSE 5000

# Production application server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app", "--timeout", "2700"]
