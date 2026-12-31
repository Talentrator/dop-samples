# The nRF52840 DK agent box: Nordic's nRF Connect SDK v3.4.3 with the Zephyr SDK's Arm GCC
# (github.com/Talentrator/dop-docker-images, nrf-connect-sdk/). The agent builds with
# `ncs-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/nrf-connect-sdk@sha256:160352f9a61ad85641328aecdb818c7df0e96a060f057716d02c004541efef16
USER root
ENV NCS_BOARD=nrf52840dk
WORKDIR /app
COPY environment/data/ /app/data/
