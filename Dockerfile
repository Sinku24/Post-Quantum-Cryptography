# Dockerfile for PQC Benchmark Suite
FROM ubuntu:22.04

# Avoid interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Install git and certs first (network/certs for clones and HTTPS)
RUN apt-get update && apt-get install -y git ca-certificates && rm -rf /var/lib/apt/lists/*

# Install remaining dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    ninja-build \
    libssl-dev \
    python3 \
    python3-pip \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Build liboqs from your local extracted source
WORKDIR /tmp
# Copy local liboqs source (manually downloaded to avoid network issues)
# You confirmed CMakeLists.txt is here: D:\AOU\GradProject\liboqs-main\liboqs-main\CMakeLists.txt
COPY liboqs-main/liboqs-main/ /tmp/liboqs-src/

# Sanity check that CMakeLists.txt exists in the copied source
RUN test -f /tmp/liboqs-src/CMakeLists.txt || (echo "CMakeLists.txt not found in /tmp/liboqs-src" && ls -la /tmp/liboqs-src && exit 1)

# Configure, build and install liboqs using explicit source/build dirs
RUN cmake -S /tmp/liboqs-src -B /tmp/liboqs-build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_SHARED_LIBS=ON \
      -DOQS_DIST_BUILD=ON \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
 && ninja -C /tmp/liboqs-build \
 && ninja -C /tmp/liboqs-build install \
 && ldconfig \
 && rm -rf /tmp/liboqs-build /tmp/liboqs-src

# Set up application
WORKDIR /app
COPY requirements.txt .

# Install liboqs-python AFTER liboqs is installed (pin matching version)
# Install liboqs-python AFTER liboqs is installed (pin matching version)
ARG LIBOQS_PY_VERSION=0.14.1
# Improve pip reliability and speed
ENV PIP_DEFAULT_TIMEOUT=120
RUN python3 -m pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip3 install --no-cache-dir --retries 5 --timeout 120 liboqs-python==${LIBOQS_PY_VERSION} && \
    pip3 install --no-cache-dir --retries 5 --timeout 120 -r requirements.txt

# Copy source code
COPY src/ ./src/
COPY README.md .

# Create results directory
RUN mkdir -p /app/results

# Set environment
ENV PYTHONPATH=/app
ENV LD_LIBRARY_PATH=/usr/local/lib

# Default command
CMD ["python3", "src/main.py", "benchmark", "--iterations", "1000", "--output", "/app/results"]