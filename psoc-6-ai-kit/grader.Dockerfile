# Infineon CY8CKIT-062S2-AI (PSoC 62S2), graded on the bench. test_outputs.py builds the answer with
# psoc6-build (one .hex: CM0+ sleep image + the CM4 application), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (the bench erases main and work flash and programs it with Infineon's OpenOCD over KitProg3),
# then reads the app's console (KitProg3's USB-UART, 115200 8N1) from reset
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/mtb-psoc6@sha256:98f3956bcb435a70a2c444c012273dad377015a47a42593642205f1cab85e83a
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
