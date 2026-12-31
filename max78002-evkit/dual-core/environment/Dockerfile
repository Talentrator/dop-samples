# The MAX78002 EV Kit agent box: Analog Devices MSDK 2024_10 with the Arm and RISC-V GCCs
# (github.com/Talentrator/dop-docker-images, msdk-max78002/). The agent builds with
# `max78002-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/msdk-max78002@sha256:0bc95a84b828f246af7b93af75eccf8fd11882b27686ff5972fb380441516c39
USER root
WORKDIR /app
COPY environment/data/ /app/data/
