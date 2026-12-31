# ST NUCLEO-H503RB (STM32H503RB), graded on the bench. test_outputs.py builds the answer with
# stm32h5-build (a .hex), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (the bench mass-erases the flash, programs and verifies it with probe-rs over the on-board
# STLINK-V3EC, and resets the chip), then resets it and reads the STLINK's virtual COM port
# (USART3, 115200 8N1)
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-h5@sha256:ed7c271441bfb04af2b14a84be0279d63d4af8218978f696ec676aa709015c22
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
