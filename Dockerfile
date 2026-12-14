# QRCal — single container: FastAPI serves the API and the built React app on port 7860
# (the port Hugging Face Spaces expects). The CLIP model is downloaded at build time,
# so the app starts without network access to Hugging Face.

# ---- 1) build the frontend ----
FROM node:22-slim AS frontend
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- 2) backend + model ----
FROM python:3.13-slim

# Hugging Face Spaces runs the container as user 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/home/user/.cache/huggingface
WORKDIR /home/user/app

COPY --chown=user backend/requirements.txt ./
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user backend/app ./app
# Download the CLIP ONNX files now (~600 MB) and check they load
RUN python -c "from app.clip_model import ClipModel; ClipModel().load(); print('CLIP model ready')"

COPY --from=frontend --chown=user /src/dist ./static

# Free Spaces have no persistent disk: history and uploads live in /tmp and reset on restart
ENV HF_HUB_OFFLINE=1 \
    QRCAL_STATIC_DIR=/home/user/app/static \
    QRCAL_DB_PATH=/tmp/qrcal/qrcal.db \
    QRCAL_UPLOAD_DIR=/tmp/qrcal/uploads \
    QRCAL_CORS_ORIGINS=""

EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
