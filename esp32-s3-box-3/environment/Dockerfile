# The ESP32-S3-BOX-3 agent box: ESP-IDF v5.5.6 (github.com/Talentrator/dop-docker-images, esp-idf-box3/).
# The agent builds with `box3-build /app/<project>`; the grader rebuilds the same way and
# flashes the bench's board.
FROM ghcr.io/talentrator/dop-docker-images/esp-idf-box3@sha256:34dc8f618d1576e70ab5616f64b95859e5cd604d24098157abbc8ebd55b114e0
USER root
WORKDIR /app
COPY environment/data/ /app/data/
