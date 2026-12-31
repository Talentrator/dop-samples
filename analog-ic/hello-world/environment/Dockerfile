FROM debian:forky-20261005-slim@sha256:3c80e257eff6274d593eb33a94bda5174ccd619836e6a728a73e11c97f2213e3
RUN . /etc/os-release && [ "$ID" = debian ] && [ -f /etc/apt/sources.list.d/debian.sources ] && printf 'Types: deb\nURIs: http://snapshot.debian.org/archive/debian/20261006T000000Z\nSuites: %s %s-updates\nComponents: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\nCheck-Valid-Until: no\n\nTypes: deb\nURIs: http://snapshot.debian.org/archive/debian-security/20261006T000000Z\nSuites: %s-security\nComponents: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\nCheck-Valid-Until: no\n' "$VERSION_CODENAME" "$VERSION_CODENAME" "$VERSION_CODENAME" > /etc/apt/sources.list.d/debian.sources; true
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ngspice python3 python3-numpy python3-scipy make zstd curl ca-certificates && rm -rf /var/lib/apt/lists/*
RUN set -eu; url=https://github.com/fossi-foundation/ciel-releases/releases/download/sky130-ff08c23db8359afce3f134c454e7930586d0641c; \
    mkdir -p /opt/sky130; cd /tmp; \
    curl -fsSL --retry 3 "$url/common.tar.zst" -o common.tar.zst; \
    curl -fsSL --retry 3 "$url/sky130_fd_pr.tar.zst" -o sky130_fd_pr.tar.zst; \
    echo "7f7e8dcbb7b98ab15a5f9ed0acd3bd3f933f1925171724a9af25b18a1cd6f457  common.tar.zst" | sha256sum -c -; \
    echo "a6bdab2e6ff8f8eeb818898b2b4841d9d53fa3dfef6dd2548380ae32f344eb4f  sky130_fd_pr.tar.zst" | sha256sum -c -; \
    for a in common.tar.zst sky130_fd_pr.tar.zst; do tar --zstd -xf "$a" -C /opt/sky130 sky130A; rm "$a"; done; \
    test -s /opt/sky130/sky130A/libs.tech/ngspice/sky130.lib.spice; ngspice -v
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
RUN sed -i -E 's/^set num_threads=.*/set num_threads=1/' /usr/share/ngspice/scripts/spinit && grep -q '^set num_threads=1$' /usr/share/ngspice/scripts/spinit
RUN printf 'all spice:\n\t@$(MAKE) -s -C /app/data $@\n.PHONY: all spice\n' > /app/Makefile
COPY environment/data /app/data
