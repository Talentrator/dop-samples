# CAE + CFD · CLI: the CAE · CLI image (CalculiX 2.23, Gmsh 4.15.2, Python with numpy, scipy, meshio, matplotlib on
# Debian forky, linux/amd64) plus OpenCFD's OpenFOAM v2512 runtime package (their Ubuntu 26.04 build, whose library
# names match forky's). The base is pinned by digest, apt reads a dated snapshot and both OpenFOAM packages are checked
# by sha256, so a rebuild installs the same versions. CalculiX and Gmsh are installed by the same line as in CAE · CLI.
FROM debian:forky-slim@sha256:d337dc50fa1d5493005d8356c64244e64ec221f72204033e93a62845f2358b05

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 CCX_NPROC_EQUATION_SOLVER=1
RUN echo "deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261124T000000Z forky main" > /etc/apt/sources.list \
 && rm -f /etc/apt/sources.list.d/* \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get install -y --no-install-recommends \
      calculix-ccx calculix-cgx gmsh python3-gmsh \
      python3 python3-numpy python3-scipy python3-meshio python3-matplotlib \
      xvfb xauth procps less vim-tiny bc file ca-certificates \
 && apt-get install -y --no-install-recommends curl \
 && cd /tmp \
 && curl -fsSL --retry 5 -o openfoam2512-common_2512.0-2_all.deb https://dl.openfoam.com/repos/deb/dists/resolute/main/pool/2512_0/binary-all/openfoam2512-common_2512.0-2_all.deb \
 && curl -fsSL --retry 5 -o openfoam2512_2512.0-2_amd64.deb https://dl.openfoam.com/repos/deb/dists/resolute/main/pool/2512_0/binary-amd64/openfoam2512_2512.0-2_amd64.deb \
 && printf '%s\n' \
      'b153344bfece13165784c6f8eb8f464c9d18cbc37856555f7b2d3eb4cb9524ac  openfoam2512-common_2512.0-2_all.deb' \
      '34e0bc90565c7cc653653ace29498d3ffd2a1f9d04d9f21a98e65b901f1889a4  openfoam2512_2512.0-2_amd64.deb' | sha256sum -c - \
 && apt-get install -y --no-install-recommends ./openfoam2512-common_2512.0-2_all.deb ./openfoam2512_2512.0-2_amd64.deb \
 && apt-get purge -y curl && apt-get autoremove -y \
 && rm -f /tmp/*.deb && rm -rf /var/lib/apt/lists/*

# The agent's shell is a login shell, which drops Docker ENV: set the solver threads and load OpenFOAM there.
# Multithreaded SPOOLES gave wrong answers on one build, so CalculiX stays single-threaded.
# OMP_NUM_THREADS is left unset: nproc reads it, and set to 1 it made the 4-CPU box report one CPU.
# OpenFOAM runs serial unless a case is decomposed; mpirun is allowed as root.
RUN printf '%s\n' 'export CCX_NPROC_EQUATION_SOLVER=1' 'export LANG=C.UTF-8' > /etc/profile.d/10-cae.sh \
 && printf '%s\n' '# OpenFOAM v2512 in every login shell (bash only: its bashrc is not POSIX sh).' \
      'export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1' \
      '[ -n "$BASH_VERSION" ] && [ -f /usr/lib/openfoam/openfoam2512/etc/bashrc ] && . /usr/lib/openfoam/openfoam2512/etc/bashrc' \
      > /etc/profile.d/20-openfoam.sh

WORKDIR /app