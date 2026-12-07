# Use the lightweight official Python slim image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements first and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all website and Python files into /app
COPY app.py index.html login.html style.css script.js ./

# Create a directory for the SQLite database so it persists across container restarts
RUN mkdir -p /app/data

# Expose Flask port 5000
EXPOSE 5000

# Run the Python Flask application
CMD ["python", "app.py"]
