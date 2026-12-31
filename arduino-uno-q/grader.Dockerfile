# Arduino UNO Q, graded on the bench. test_outputs.py builds the answer with unoq-build (one .hex:
# Zephyr loader + sketch), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (the bench mass-erases the STM32U585 and writes it with the board's own OpenOCD), then reads the
# sketch's Monitor console from reset
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/arduino-unoq@sha256:b573aa9a42038a6b028ced9779d5d71cc0b561c78174b979d86e9e5702d9f00f
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
