FROM nvidia/cuda:12.2.2-cudnn8-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=1
LABEL GPUS=1 GPU_MEMORY=8GB
LABEL description="Tortoise Text to Speech"


WORKDIR /opt

# Install system dependencies, including MeCab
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
    libpng-dev \
    mecab \
    libmecab-dev \
    mecab-ipadic-utf8 && \
    rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip3 install --upgrade pip

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r ./requirements.txt

# Install unidic for MeCab
# RUN pip install unidic-lite
RUN python3 -m unidic download

RUN python3 -m nltk.downloader averaged_perceptron_tagger cmudict -d /usr/local/share/nltk_data
RUN python3 -m nltk.downloader averaged_perceptron_tagger_eng cmudict -d /usr/local/share/nltk_data
# Copy application code
COPY ./app .

# Expose the port
EXPOSE 4000/tcp

# Run the application
CMD ["python3", "main.py"]
