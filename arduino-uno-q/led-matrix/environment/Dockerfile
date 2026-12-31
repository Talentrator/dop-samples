# The Arduino UNO Q agent box: arduino-cli 1.6.0 + arduino:zephyr 0.55.0 + ArduinoGraphics 1.1.5
# (github.com/Talentrator/dop-docker-images, arduino-unoq/). The agent builds with
# `unoq-build /app/<sketch>`; the grader rebuilds the same way and flashes the bench's UNO Q.
FROM ghcr.io/talentrator/dop-docker-images/arduino-unoq@sha256:3347c1ec7003988637da1333be3f419d8fd17c60f8182ed3fb6ec925f70965be
USER root
WORKDIR /app
COPY environment/data/ /app/data/
