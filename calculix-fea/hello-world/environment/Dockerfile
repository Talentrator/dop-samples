# CAE · CLI: CalculiX 2.23, Gmsh 4.15.2 and Python (numpy, scipy, meshio, matplotlib) on Debian forky, linux/amd64.
# The base is pinned by digest and apt reads a dated snapshot, so a rebuild installs the same versions.
FROM debian:forky-slim@sha256:d337dc50fa1d5493005d8356c64244e64ec221f72204033e93a62845f2358b05

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 CCX_NPROC_EQUATION_SOLVER=1
RUN echo "deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261124T000000Z forky main" > /etc/apt/sources.list \
 && rm -f /etc/apt/sources.list.d/* \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get install -y --no-install-recommends \
      calculix-ccx calculix-cgx gmsh python3-gmsh \
      python3 python3-numpy python3-scipy python3-meshio python3-matplotlib \
      xvfb xauth procps less vim-tiny bc file ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# The agent's shell is a login shell, which drops Docker ENV, so set the solver threads there too.
# Multithreaded SPOOLES gave wrong answers on one build, so the equation solver stays single-threaded.
# OMP_NUM_THREADS is left unset: nproc reads it, and set to 1 it made the 4-CPU box report one CPU.
# Unset, CalculiX still runs on one thread unless a run asks for more.
RUN printf '%s\n' 'export CCX_NPROC_EQUATION_SOLVER=1' 'export LANG=C.UTF-8' > /etc/profile.d/10-cae.sh

WORKDIR /app