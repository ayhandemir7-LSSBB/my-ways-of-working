# Only when the app needs programs besides Python, for example fonts, OCR or ffmpeg. Else Render needs no Dockerfile.
# Goes to the root of the repo, together with dockerignore.txt as .dockerignore.
FROM python:3.12-slim-bookworm
# RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ./
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY data/ ./data/
# Open the app once while it is built. A missing file stops the build, and the old version stays online.
RUN python -c "import app; app.read('theme.css', 'ui.css', 'icons.js', 'ui.js', 'app.js')"
ENV PYTHONUNBUFFERED=1
CMD ["python", "app.py"]
