# The withheld grader for a PLC · ST task: the same STruC++, g++ and plcsim as the agent's box, with your own IO.st,
# plant model (sim/cell.py) and hidden scenarios (scenarios/*.json and scenarios/index.json, which names each
# scenario's group) in verifier/. Built with the task directory as context.
FROM debian:forky-slim@sha256:d337dc50fa1d5493005d8356c64244e64ec221f72204033e93a62845f2358b05

ARG TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN echo "deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261124T000000Z forky main" > /etc/apt/sources.list \
 && rm -f /etc/apt/sources.list.d/* \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get install -y --no-install-recommends g++ make python3 curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN set -eu; \
    case "${TARGETARCH:-amd64}" in \
      amd64) f=strucpp-linux-x64.tar.gz;   s=5b91f5f4feceb0e44d6ca4fb265048b1e02224b3175a3993a7ada25155fa4625 ;; \
      arm64) f=strucpp-linux-arm64.tar.gz; s=32a122744b65bc5c16efc1a382f6a6affbc3c221ee634b1b0633f424df218faa ;; \
      *) echo "no STruC++ build for ${TARGETARCH}"; exit 1 ;; \
    esac; \
    curl -fsSL --retry 5 -o /tmp/strucpp.tgz "https://github.com/Autonomy-Logic/STruCpp/releases/download/v0.8.1/$f"; \
    echo "$s  /tmp/strucpp.tgz" | sha256sum -c -; \
    tar -xzf /tmp/strucpp.tgz -C /opt && rm /tmp/strucpp.tgz && ln -s /opt/strucpp/strucpp /usr/local/bin/strucpp
COPY environment/plcsim /opt/plcsim
RUN chmod 755 /opt/plcsim/bin/plcsim && ln -s /opt/plcsim/bin/plcsim /usr/local/bin/plcsim && plcsim selftest
COPY verifier/ /tests/
RUN mkdir -p /app /out
