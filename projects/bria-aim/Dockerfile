FROM python:3.8.17-slim-bullseye

ENV DEBIAN_FRONTEND=1
LABEL GPUS=1 GPU_MEMORY=8GB
LABEL description="RMBG v1.4 is our state-of-the-art background removal model, designed to effectively separate foreground from background in a range of categories and image types."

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

EXPOSE 4000/tcp

CMD python3 main.py