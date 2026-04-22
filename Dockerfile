# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose port
EXPOSE 5001

# Command to run application via Gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "app:app"]
