# The CY8CKIT-062S2-AI agent box: Infineon's ModusToolbox libraries (PDL, HAL, BSP, FreeRTOS) and
# Arm GCC for the PSoC 62S2 (github.com/Talentrator/dop-docker-images, mtb-psoc6/). The agent builds
# with `psoc6-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/mtb-psoc6@sha256:bd6185f02276b75d313fd857620f573480685d86c58b0dbf301108c511ad1a07
USER root
WORKDIR /app
COPY environment/data/ /app/data/
