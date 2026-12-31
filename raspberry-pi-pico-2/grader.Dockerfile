# Raspberry Pi Pico 2 (RP2350), graded on the bench. test_outputs.py builds the answer with
# pico-build (a UF2), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.uf2 'http://bench/flash?name=fw.uf2'
# (the bench refuses a UF2 without a USB console, erases the whole flash and loads it with
# picotool over the board's USB), then reboots the app and reads its USB serial console
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/pico-sdk@sha256:fbad52e47ec2e6a2ee81df95a75846ba746a4c1e76436c274d9faa4274f0bbca
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
