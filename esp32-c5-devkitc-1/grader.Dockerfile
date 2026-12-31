# Espressif ESP32-C5-DevKitC-1, graded on the bench. test_outputs.py builds the answer with
# esp32c5-build, flashes the merged image through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.bin 'http://bench/flash?name=fw.bin'
# (esptool over the chip's USB port; the chip is erased around every grade), then resets the
# board and reads its console, USB Serial/JTAG
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/esp-idf-esp32c5@sha256:1a3fdec92a915b501798641ead06aaa344da6f3925c99f4d70da413809f9424c
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/grader \
    && /opt/grader/bin/pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
