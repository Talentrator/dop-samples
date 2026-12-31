# Zephyr 4.4.2, Zephyr SDK 1.0.1, west and Renode 1.17.0, for the boards Renode runs (github.com/Talentrator/dop-docker-images, zephyr-renode/)
FROM ghcr.io/talentrator/dop-docker-images/zephyr-renode:v4.4.2@sha256:33c8bd54608f0a95854abdbfb7924acdf675caf86c9b0e8a060a35b49ef2a2c9
USER root
# The model works as engineer, who has no sudo but for the bench. The test lab's bench (the
# unit's hardware model, the bench board's build, its instruments) is the lab user's, and
# only lab-bench runs as lab: flashing the unit and showing its console is all it gives.
RUN useradd -m -s /bin/bash engineer \
 && useradd -m -s /bin/bash lab \
 && printf '%s\n' 'export PATH=/opt/venv/bin:$PATH' \
      'export ZEPHYR_BASE=/opt/zephyrproject/zephyr' 'export ZEPHYR_WORKSPACE=/opt/zephyrproject' \
      'export ZEPHYR_SDK_INSTALL_DIR=/opt/zephyr-sdk-1.0.1' 'export ZEPHYR_TOOLCHAIN_VARIANT=zephyr' \
      'export RENODE_ROOT=/opt/renode' > /etc/profile.d/10-zephyr.sh \
 && echo 'engineer ALL=(lab) NOPASSWD: /usr/local/bin/lab-bench' > /etc/sudoers.d/lab-bench \
 && chmod 440 /etc/sudoers.d/lab-bench \
 && mkdir -p /opt/zephyrproject/zephyr/.cache && chmod 1777 /opt/zephyrproject/zephyr/.cache
COPY environment/lab-bench /usr/local/bin/lab-bench
# A task's bench comes in its draft under environment/data/task/lab/ and moves to /opt/lab. The task's other
# files stay in /app/data/task/, root's and read-only, as handed files are.
COPY environment/data /app/data
RUN chmod 755 /usr/local/bin/lab-bench \
 && mkdir -p /opt/lab \
 && if [ -d /app/data/task/lab ]; then cp -r /app/data/task/lab/. /opt/lab/ && rm -rf /app/data/task/lab; fi \
 && chown -R 0:0 /app/data && chmod -R a=rX /app/data \
 && chown -R lab:lab /opt/lab && chmod -R go-rwx /opt/lab \
 && if [ -f /opt/lab/run ]; then chmod 700 /opt/lab/run; fi
WORKDIR /app
# engineer may add its own files and folders to /app
RUN chown engineer /app
