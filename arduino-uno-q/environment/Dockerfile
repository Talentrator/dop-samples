# The Arduino UNO Q agent box: arduino-cli 1.6.0 + arduino:zephyr 0.55.0 + ArduinoGraphics 1.1.5
# (github.com/Talentrator/dop-docker-images, arduino-unoq/). The agent builds with
# `unoq-build /app/<sketch>`; the grader rebuilds the same way and flashes the bench's UNO Q.
FROM ghcr.io/talentrator/dop-docker-images/arduino-unoq@sha256:b573aa9a42038a6b028ced9779d5d71cc0b561c78174b979d86e9e5702d9f00f
USER root
WORKDIR /app
COPY environment/data/ /app/data/
