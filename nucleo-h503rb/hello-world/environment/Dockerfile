# The NUCLEO-H503RB agent box: STM32CubeH5 1.7.0, Arm GNU Toolchain 14.3.Rel1, CMake, Ninja
# (github.com/Talentrator/dop-docker-images, stm32cube-h5/). The agent builds with
# `stm32h5-build /app/<project>`; the grader rebuilds the same way and flashes the bench kit.
FROM ghcr.io/talentrator/dop-docker-images/stm32cube-h5:1.7.0@sha256:ed7c271441bfb04af2b14a84be0279d63d4af8218978f696ec676aa709015c22
USER root
WORKDIR /app
COPY environment/data/ /app/data/
