FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/user YOLO_CONFIG_DIR=/home/user/.config/Ultralytics \
    ENVIRONMENT=production CPU_THREADS=2 DEVICE=cpu MODEL=yolov8n.pt \
    OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 TMPDIR=/tmp
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgomp1 ca-certificates \
    && rm -rf /var/lib/apt/lists/* && useradd -m -u 1000 user
WORKDIR /home/user/app
COPY requirements.txt .
RUN python -m pip install -r requirements.txt && python -m pip check
RUN python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt','yolov8n.pt')" \
    && echo 'f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36  yolov8n.pt' | sha256sum -c -
COPY app ./app
USER user
EXPOSE 7860
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--port","7860","--workers","1","--no-proxy-headers","--no-access-log"]
