# ST NUCLEO-U385RG-Q (STM32U385RG), graded on the bench. test_outputs.py builds the answer with
# stm32u3-build (a .hex), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (the bench mass-erases the flash, programs and verifies it with probe-rs over the on-board
# STLINK-V3EC, and resets the chip), then resets it and reads the STLINK's virtual COM port
# (USART1, 115200 8N1)
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-u3@sha256:7dcdb84bdc5d4d0e4a116717afe2030e891d23f0cd507310093cbd5cc147a2b8
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
