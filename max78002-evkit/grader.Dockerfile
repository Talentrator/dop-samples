# Analog Devices MAX78002 EV Kit, graded on the bench. test_outputs.py builds the answer with
# max78002-build (which refuses firmware the bench would refuse), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (OpenOCD through the kit's CMSIS-DAP probe; main flash is erased around every grade), then
# resets the kit and reads its console, UART0 at 115200 8N1
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/msdk-max78002@sha256:0bc95a84b828f246af7b93af75eccf8fd11882b27686ff5972fb380441516c39
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/grader \
    && pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
