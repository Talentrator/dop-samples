FROM ghcr.io/talentrator/dop-docker-images/simplicity-sdk:2026.6.2@sha256:7267608c27f541772217a5b685dddcd3ca9ac419215a4e9683eda17284a3fea9
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
