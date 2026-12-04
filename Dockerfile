FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

ENV PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
WORKDIR /app
RUN --mount=type=secret,id=ca,mode=0444,target=/etc/ssl/certs/ca-certificates.crt sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources \
    && apt-get update && apt-get install -y --no-install-recommends \
       git libopengl0 libegl1 libgl1 libsm6 libice6 libx11-6 libxext6 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN --mount=type=secret,id=ca,mode=0444,target=/etc/ssl/certs/ca-certificates.crt PIP_CERT=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir -r requirements.txt && python -c "import pyorbslam3"
COPY . .
RUN sha256sum results/*.csv > /tmp/expected && python -m pilot.report results && sha256sum -c /tmp/expected
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
