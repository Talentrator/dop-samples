# The same Zephyr and Renode as the agent box. No bench: the board is simulated.
FROM ghcr.io/talentrator/dop-docker-images/zephyr-renode@sha256:0aad469e551c573395f46a299d4f2e481da4971ea716f20b2a1fbc04f4b5de1a
USER root
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN pip install --no-cache-dir pytest-json-ctrf==0.5.2 && mkdir -p /app /out
COPY verifier/ /tests/
