# The Raspberry Pi Pico 2 agent box: pico-sdk 2.3.1 for the RP2350
# (github.com/Talentrator/dop-docker-images, pico-sdk/). The agent builds with
# `pico-build /app/<project>`; the grader rebuilds the same way and flashes the bench's Pico 2.
FROM ghcr.io/talentrator/dop-docker-images/pico-sdk@sha256:fbad52e47ec2e6a2ee81df95a75846ba746a4c1e76436c274d9faa4274f0bbca
USER root
WORKDIR /app
COPY environment/data/ /app/data/
