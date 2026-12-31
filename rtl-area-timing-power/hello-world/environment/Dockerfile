# RTL + PPA base image: pinned OpenROAD-flow-scripts (Yosys, ABC, OpenSTA inside openroad, sky130hd) plus the RTL
# graders' simulators, Icarus Verilog 13 and Verilator 5.048, built from their release tags. Ubuntu 26.04 (ORFS's base)
# carries only Icarus 12 and Verilator 5.032, whose $random(seed) the RTL grader cannot use.
FROM openroad/orfs@sha256:64f4812889de74be048c50d9e1ebaabbbfef4edb7a22e7ec1c66ee4f88d4d1c4

ENV PATH="/opt/orfs-python/bin:/OpenROAD-flow-scripts/tools/install/OpenROAD/bin:/OpenROAD-flow-scripts/tools/install/yosys/bin:${PATH}" \
    KMP_AFFINITY=disabled KMP_TOPOLOGY_METHOD=flat KMP_BLOCKTIME=0

RUN apt-get update \
 && apt-get install -y --no-install-recommends autoconf gperf flex bison help2man perl libfl-dev zlib1g-dev ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Icarus Verilog 13 (tag v13_0, commit pinned)
RUN git clone --depth 1 --branch v13_0 https://github.com/steveicarus/iverilog /tmp/iverilog \
 && cd /tmp/iverilog && test "$(git rev-parse HEAD)" = dfeee909ed9f20b4870dd93423156c0170c0e1ff \
 && sh autoconf.sh && ./configure --prefix=/usr/local && make -j"$(nproc)" && make install \
 && cd / && rm -rf /tmp/iverilog

# Verilator 5.048 (tag v5.048, commit pinned)
RUN git clone --depth 1 --branch v5.048 https://github.com/verilator/verilator /tmp/verilator \
 && cd /tmp/verilator && test "$(git rev-parse HEAD)" = d0aa828c217410fffc73d92077b6f4f54830357c \
 && autoconf && ./configure --prefix=/usr/local && make -j"$(nproc)" && make install \
 && cd / && rm -rf /tmp/verilator

RUN iverilog -V 2>&1 | head -1 && verilator --version && yosys -V

# sky130_fd_sc_hd Verilog cell models (primitives.v, sky130_fd_sc_hd.v) for gate-level simulation of a mapped netlist,
# kept for a later power stage: the ciel/open_pdks release of sky130 ff08c23d, its hd tarball pinned by sha256.
RUN apt-get update && apt-get install -y --no-install-recommends zstd && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL -o /tmp/hd.tar.zst https://github.com/fossi-foundation/ciel-releases/releases/download/sky130-ff08c23db8359afce3f134c454e7930586d0641c/sky130_fd_sc_hd.tar.zst \
 && echo "69500f75f639989fb2c01b5fa7347aa5972e80238abb4460a7304fa8de405977  /tmp/hd.tar.zst" | sha256sum -c \
 && mkdir -p /opt/sky130hd/verilog \
 && for f in primitives.v sky130_fd_sc_hd.v; do \
      zstd -dc /tmp/hd.tar.zst | tar -xO sky130A/libs.ref/sky130_fd_sc_hd/verilog/$f > /opt/sky130hd/verilog/$f; done \
 && test -s /opt/sky130hd/verilog/primitives.v && test -s /opt/sky130hd/verilog/sky130_fd_sc_hd.v && rm -f /tmp/hd.tar.zst

# `make` and `make ppa` work from /app too
RUN mkdir -p /app && printf 'all ppa:\n\t@$(MAKE) -s -C /app/data $@\n.PHONY: all ppa\n' > /app/Makefile
WORKDIR /app
