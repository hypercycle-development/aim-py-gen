FROM python:3.8.17-slim-bullseye

ENV DEBIAN_FRONTEND=1
LABEL GPUS=1 GPU_MEMORY=8GB
LABEL description="A project to explor Stable Diffusion models that allow users to generate image from text"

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
COPY utils/ utils/
COPY precache_model.py precache_model.py

RUN python precache_model.py

EXPOSE 4008/tcp

CMD python main.py