# The CY8CKIT-062S2-AI agent box: Infineon's ModusToolbox libraries (PDL, HAL, BSP, FreeRTOS) and
# Arm GCC for the PSoC 62S2 (github.com/Talentrator/dop-docker-images, mtb-psoc6/). The agent builds
# with `psoc6-build /app/<project>`; the grader rebuilds the same way and flashes the bench's kit.
FROM ghcr.io/talentrator/dop-docker-images/mtb-psoc6@sha256:98f3956bcb435a70a2c444c012273dad377015a47a42593642205f1cab85e83a
USER root
WORKDIR /app
COPY environment/data/ /app/data/
