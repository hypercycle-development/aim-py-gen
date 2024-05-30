FROM python:3.8.17-slim-bullseye

ENV DEBIAN_FRONTEND=1
LABEL GPUS=1 GPU_MEMORY=8GB
LABEL description="SDXL consists of an ensemble of experts pipeline for latent diffusion: In a first step, the base model is used to generate (noisy) latents, which are then further processed with a refinement model (available here: https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0/) specialized for the final denoising steps. Note that the base model can be used as a standalone module."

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
COPY shims/ shims/

EXPOSE 4000/tcp

CMD python3 main.py