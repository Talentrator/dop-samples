# The NUCLEO-U385RG-Q agent box: STM32CubeU3 1.5.0 for the STM32U385
# (github.com/Talentrator/dop-docker-images, stm32cube-u3/). The agent builds with
# `stm32u3-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-u3@sha256:7dcdb84bdc5d4d0e4a116717afe2030e891d23f0cd507310093cbd5cc147a2b8
USER root
WORKDIR /app
COPY environment/data/ /app/data/
