# The ESP32-C5-DevKitC-1 agent box: ESP-IDF v5.5.6 (github.com/Talentrator/dop-docker-images, esp-idf-esp32c5/).
# The agent builds with `esp32c5-build /app/<project>`; the grader rebuilds the same way and
# flashes the bench's board.
FROM ghcr.io/talentrator/dop-docker-images/esp-idf-esp32c5@sha256:1a3fdec92a915b501798641ead06aaa344da6f3925c99f4d70da413809f9424c
USER root
WORKDIR /app
COPY environment/data/ /app/data/
