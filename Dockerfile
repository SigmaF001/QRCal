# QRCal — single container: FastAPI serves the API and the built React app.
# Listens on $PORT (set by Render; 10000 if unset). At build time the CLIP model is downloaded,
# its image part is shrunk to 8-bit weights and the menu's text embeddings are cached, so the
# app starts offline and holds only the small image model in RAM (fits Render's free 512 MB).

# ---- 1) build the frontend ----
FROM node:22-slim AS frontend
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- 2) backend + model ----
FROM python:3.13-slim

# run as an unprivileged user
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
# Download CLIP, write the int8 image model and cache the menu's text embeddings
ENV QRCAL_VISION_MODEL=/home/user/app/model/vision_model_int8.onnx \
    QRCAL_LABEL_CACHE=/home/user/app/model/label_embeddings.npz
RUN python -m app.prepare_model

COPY --from=frontend --chown=user /src/dist ./static

# Free instances have no persistent disk: history and uploads live in /tmp and reset on restart
# QRCAL_ONNX_THREADS=1: Render's free instance has 0.1 CPU; more threads only fight over it
ENV HF_HUB_OFFLINE=1 \
    QRCAL_ONNX_THREADS=1 \
    QRCAL_STATIC_DIR=/home/user/app/static \
    QRCAL_DB_PATH=/tmp/qrcal/qrcal.db \
    QRCAL_UPLOAD_DIR=/tmp/qrcal/uploads \
    QRCAL_CORS_ORIGINS=""

EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
