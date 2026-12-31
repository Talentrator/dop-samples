# The withheld half, for a SystemVerilog verification task: Verilator, the grader, sv.json, the hidden
# designs, the harness and the coverage monitor. Only the agent's verif/ folder crosses.
# /tests is root's alone, and the agent's bench is built and run by `bench`, a user that cannot read it.
# report.py closes /tmp, /var/tmp and /dev/shm to new files from `bench` when it starts (/dev/shm is
# mounted at run time), so every run of the bench has only its own empty folder to write in.
FROM debian:forky-20261005-slim@sha256:3c80e257eff6274d593eb33a94bda5174ccd619836e6a728a73e11c97f2213e3
RUN . /etc/os-release && [ "$ID" = debian ] && [ -f /etc/apt/sources.list.d/debian.sources ] && printf 'Types: deb\nURIs: http://snapshot.debian.org/archive/debian/20261006T000000Z\nSuites: %s %s-updates\nComponents: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\nCheck-Valid-Until: no\n\nTypes: deb\nURIs: http://snapshot.debian.org/archive/debian-security/20261006T000000Z\nSuites: %s-security\nComponents: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\nCheck-Valid-Until: no\n' "$VERSION_CODENAME" "$VERSION_CODENAME" "$VERSION_CODENAME" > /etc/apt/sources.list.d/debian.sources; true
RUN apt-get update && apt-get install -y --no-install-recommends iverilog verilator g++ make python3 python3-pip && pip3 install --break-system-packages --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2 && rm -rf /var/lib/apt/lists/*
RUN useradd --system --no-create-home --shell /usr/sbin/nologin bench
COPY verifier/ /tests/
RUN chown -R root:root /tests && chmod -R go-rwx /tests && chmod 700 /tests && mkdir -p /app/data /out
