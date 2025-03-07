FROM python:3.8.17-slim-bullseye

ENV DEBIAN_FRONTEND=1
LABEL GPUS=1 GPU_MEMORY=8GB
LABEL description="Llama question and answer."
LABEL ENV_VARS="PORT=4000;USE_TESTNET=;"


WORKDIR /opt

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    python3-pip \
    python3-dev \
    build-essential \
    cmake \
    git \
    curl \
    vim \
    ffmpeg \
    sox \
    ca-certificates \
    libjpeg-dev \
    libpng-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r ./requirements.txt

COPY ./app .
# COPY shims/ shims/

EXPOSE 9002/tcp

CMD ["python3", "main.py"]