# The NUCLEO-WB09KE agent box: STM32CubeWB0 1.5.0 for the STM32WB09
# (github.com/Talentrator/dop-docker-images, stm32cube-wb0/). The agent builds with
# `stm32wb0-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-wb0@sha256:072b2e0f7cceb2fffd34007d58c71d8d85fc96f0c4fcdadd79b6afd70d3b62e3
USER root
WORKDIR /app
COPY environment/data/ /app/data/
