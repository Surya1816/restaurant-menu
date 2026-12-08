FROM python:3.11-slim-bookworm

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py index.html login.html style.css script.js ./

EXPOSE 5000

CMD ["python", "app.py"]