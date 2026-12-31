# The grader's box for a timing-constraints task: the environment's image, and /tests (the grader kit, your
# plan.json, your copy of the netlist, your reference SDC and your probe netlists).
FROM openroad/orfs@sha256:64f4812889de74be048c50d9e1ebaabbbfef4edb7a22e7ec1c66ee4f88d4d1c4
ENV PATH=/OpenROAD-flow-scripts/tools/install/OpenROAD/bin:/OpenROAD-flow-scripts/tools/install/yosys/bin:/opt/orfs-python/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
COPY verifier/ /tests/
RUN chmod -R a+rX /tests && mkdir -p /out
