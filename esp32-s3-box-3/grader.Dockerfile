# Espressif ESP32-S3-BOX-3, graded on the bench. test_outputs.py builds the answer with
# box3-build, flashes the merged image through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.bin 'http://bench/flash?name=fw.bin'
# (esptool over the chip's USB port; the chip is erased around every grade), then resets the
# board and reads its console, USB Serial/JTAG
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/esp-idf-box3@sha256:34dc8f618d1576e70ab5616f64b95859e5cd604d24098157abbc8ebd55b114e0
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/grader \
    && /opt/grader/bin/pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
