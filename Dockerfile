FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

# 1. Outils système : Python + compilateur C++20 pour compiler le checker d'Orange
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    git \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# 2. Environnement virtuel Python + bibliothèques du projet
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt

# 3. Compilation du checker officiel d'Orange (disponible partout via la commande `checker`)
COPY PROJET/checker/src /opt/checker-src
RUN git clone --depth 1 https://gitlab.com/Orange-OpenSource/network-optimization-tools/networktools.git /opt/networktools \
    && NT_DIR="$(dirname "$(find /opt/networktools -name networktools.h | head -n 1)")" \
    && make -C /opt/checker-src IDIRNT="$NT_DIR" \
    && cp /opt/checker-src/checker-v*-x86-64_linux /usr/local/bin/checker \
    && chmod +x /usr/local/bin/checker \
    && rm -rf /opt/networktools /opt/checker-src

# 4. Dossier de travail (monté en volume par docker-compose.yml)
WORKDIR /workspace

CMD ["bash"]
