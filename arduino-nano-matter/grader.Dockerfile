# Arduino Nano Matter, graded on the bench. test_outputs.py builds the answer with nano-matter-build
# (one .hex: Gecko bootloader + sketch), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (the bench mass-erases the MGM240S and writes it with Silicon Labs' OpenOCD over the board's
# CMSIS-DAP), then reads the sketch's Serial console from reset
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/arduino-nano-matter@sha256:7a5d426c70e473691565c16a0e9c3138d37f5b3e2cae1149d9a8b64a15ed97ae
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
