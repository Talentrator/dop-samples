# Nordic nRF52840 DK, graded on the bench. test_outputs.py builds the answer with ncs-build
# (which refuses firmware the bench would refuse), flashes it through the bench
#   curl --unix-socket /run/bench.sock --data-binary @fw.hex 'http://bench/flash?name=fw.hex'
# (probe-rs through the kit's J-Link; the chip is erased around every grade), then resets the
# kit and reads its console, UART0 at 115200 8N1
#   curl --unix-socket /run/bench.sock 'http://bench/console?expected=...&settle=...&deadline=...'
FROM ghcr.io/talentrator/dop-docker-images/nrf-connect-sdk@sha256:160352f9a61ad85641328aecdb818c7df0e96a060f057716d02c004541efef16
USER root
ENV NCS_BOARD=nrf52840dk
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PATH=/opt/grader/bin:$PATH
RUN python3 -m venv /opt/grader \
    && /opt/grader/bin/pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
COPY verifier/ /tests/
RUN mkdir -p /app /out
