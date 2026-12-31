"""Give a Yosys sky130 netlist readable names, as a synthesis tool's netlist would have.

Flip-flops are named after the net on their Q pin, in the usual bus style: a flop driving cnt_q[3] becomes
cnt_q_reg_3_, one driving bl_clk becomes bl_clk_reg. Other synthesised cells become _NNNN_, and synthesised nets
(the ones Yosys named after a cell) become _nNNNN_. Instances written by hand in the RTL (u_*) keep their names.

usage: rename_netlist.py in.v out.v
"""
import re
import sys

CELL = r"sky130_fd_sc_hd__[a-z0-9_]+"
inst_re = re.compile(r"^(\s*)(" + CELL + r")\s+(\\\S+|[A-Za-z_][\w$]*)\s*\((.*?)\);", re.M | re.S)
FLOP = re.compile(r"__(df|edf|sdf)")


def esc(n):
    return n if re.fullmatch(r"[A-Za-z_][\w$]*", n) else "\\" + n + " "


def rename_module(m):
    used, names, cnt = set(), {}, 0
    for mo in inst_re.finditer(m):
        cell, name, body = mo.group(2), mo.group(3), mo.group(4)
        if name.lstrip("\\").startswith("u_"):
            continue
        new = None
        if FLOP.search(cell):
            q = re.search(r"\.Q\(\s*(\\\S+|[A-Za-z_][\w$]*)\s*(\[\s*(\d+)\s*\])?\s*\)", body)
            if q and "_sky130_" not in q.group(1) and not q.group(1).startswith("$"):
                base = q.group(1).lstrip("\\")
                b = re.match(r"^(.*?)\[(\d+)\]$", base)     # an escaped single-bit name like \cnt[3]
                if b:
                    base, idx = b.group(1), b.group(2)
                else:
                    idx = q.group(3)
                new = f"{base}_reg_{idx}_" if idx is not None else f"{base}_reg"
                if new in used:
                    new = None
        if new is None:
            cnt += 1
            new = f"_{cnt:04d}_"
        used.add(new)
        names[(mo.start(), name)] = new

    def rep_inst(mo):
        new = names.get((mo.start(), mo.group(3)))
        if new is None:
            return mo.group(0)
        return f"{mo.group(1)}{mo.group(2)} {esc(new)} ({mo.group(4)});"
    m = inst_re.sub(rep_inst, m)
    netmap = {}

    def rep_net(mo):
        key = mo.group(0).strip()
        if key not in netmap:
            netmap[key] = f"_n{len(netmap) + 1:04d}_"
        return netmap[key] + (" " if mo.group(0).endswith(" ") else "")
    return re.sub(r"\\\S*_sky130_fd_sc_hd__\S* |(?<![\\\w$])[A-Za-z_][\w$]*_sky130_fd_sc_hd__[\w$]*", rep_net, m)


src = open(sys.argv[1]).read()
mods = re.split(r"(?m)^(?=module )", src)
open(sys.argv[2], "w").write("".join(rename_module(m) for m in mods))
