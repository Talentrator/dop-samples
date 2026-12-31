# The Raspberry Pi Pico 2 agent box: pico-sdk 2.3.1 for the RP2350
# (github.com/Talentrator/dop-docker-images, pico-sdk/). The agent builds with
# `pico-build /app/<project>`; the grader rebuilds the same way and flashes the bench's Pico 2.
FROM ghcr.io/talentrator/dop-docker-images/pico-sdk@sha256:d691a38845e45375644a52d9d8b51cbc8e1ff6c0051e10a31e1828a8bd8d7239
USER root
WORKDIR /app
COPY environment/data/ /app/data/
