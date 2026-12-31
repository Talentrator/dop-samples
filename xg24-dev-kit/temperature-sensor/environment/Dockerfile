# The xG24 Dev Kit agent box: Simplicity SDK 2026.6.2, slc-cli 6.0.22 and Silicon Labs' GCC 14.2.Rel1
# (github.com/Talentrator/dop-docker-images, simplicity-sdk/). The agent builds with
# `sisdk-build /app/<project>`; the grader rebuilds the same way and flashes the bench kit.
FROM ghcr.io/talentrator/dop-docker-images/simplicity-sdk:2026.6.2@sha256:eda2cd38b8698cbdfe1948663b3b4c3d0a7b9bc0d6be23ddd1edd02bd40133b5
USER root
WORKDIR /app
COPY environment/data/ /app/data/
