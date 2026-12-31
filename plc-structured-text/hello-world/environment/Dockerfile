# PLC · ST: STruC++ 0.8.1 (IEC 61131-3 Structured Text to C++14), g++ 16, Python 3 with numpy, and plcsim
# (a scan-by-scan plant simulator, /opt/plcsim) on Debian forky. Built for linux/amd64; the same file builds
# linux/arm64 for local checks. The base is pinned by digest, apt reads a dated snapshot, and the STruC++
# release archive is checked against its sha256, so a rebuild installs the same versions.
# Build context: the task directory (environment/plcsim is copied in).
FROM debian:forky-slim@sha256:d337dc50fa1d5493005d8356c64244e64ec221f72204033e93a62845f2358b05

ARG TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN echo "deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261124T000000Z forky main" > /etc/apt/sources.list \
 && rm -f /etc/apt/sources.list.d/* \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get install -y --no-install-recommends \
      g++ make python3 python3-numpy \
      curl ca-certificates procps less vim-tiny file bc \
 && rm -rf /var/lib/apt/lists/*

# STruC++ v0.8.1 (GPL-3.0; the runtime headers carry the STruC++ Runtime Library Exception), release of 24 Nov 2026.
RUN set -eu; \
    case "${TARGETARCH:-amd64}" in \
      amd64) f=strucpp-linux-x64.tar.gz;   s=5b91f5f4feceb0e44d6ca4fb265048b1e02224b3175a3993a7ada25155fa4625 ;; \
      arm64) f=strucpp-linux-arm64.tar.gz; s=32a122744b65bc5c16efc1a382f6a6affbc3c221ee634b1b0633f424df218faa ;; \
      *) echo "no STruC++ build for ${TARGETARCH}"; exit 1 ;; \
    esac; \
    curl -fsSL --retry 5 -o /tmp/strucpp.tgz "https://github.com/Autonomy-Logic/STruCpp/releases/download/v0.8.1/$f"; \
    echo "$s  /tmp/strucpp.tgz" | sha256sum -c -; \
    mkdir -p /opt && tar -xzf /tmp/strucpp.tgz -C /opt && rm /tmp/strucpp.tgz; \
    chmod -R a+rX /opt/strucpp; \
    ln -s /opt/strucpp/strucpp /usr/local/bin/strucpp; \
    strucpp --version

# plcsim: compiles a program with STruC++, runs it one scan per step against a plant model.
COPY environment/plcsim /opt/plcsim
RUN chmod -R a+rX /opt/plcsim && chmod 755 /opt/plcsim/bin/plcsim && ln -s /opt/plcsim/bin/plcsim /usr/local/bin/plcsim && plcsim selftest

# The agent's shell is a login shell, which drops Docker ENV: set what it needs there too.
RUN printf '%s\n' 'export LANG=C.UTF-8' 'export PLCSIM_HOME=/opt/plcsim' > /etc/profile.d/10-plc.sh

WORKDIR /app
