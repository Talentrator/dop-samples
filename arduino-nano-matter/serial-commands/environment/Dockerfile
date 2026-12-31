# The Arduino Nano Matter agent box: arduino-cli 1.6.0 + SiliconLabs:silabs 5.0.0 (nano_matter)
# (github.com/Talentrator/dop-docker-images, arduino-nano-matter/). The agent builds with
# `nano-matter-build /app/<sketch>`; the grader rebuilds the same way and flashes the bench's board.
FROM ghcr.io/talentrator/dop-docker-images/arduino-nano-matter@sha256:7e52c345a441010902495062e9c307ea561ad63d6b5f8b39bc6ab6dc33f5b1c2
USER root
WORKDIR /app
COPY environment/data/ /app/data/
