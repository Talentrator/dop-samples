# The NUCLEO-WB09KE agent box: STM32CubeWB0 1.5.0 for the STM32WB09
# (github.com/Talentrator/dop-docker-images, stm32cube-wb0/). The agent builds with
# `stm32wb0-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-wb0@sha256:c976d22a1f99f28e30a412ab45405a8bc20e71a6d3801220f1c356811970636b
USER root
WORKDIR /app
COPY environment/data/ /app/data/
