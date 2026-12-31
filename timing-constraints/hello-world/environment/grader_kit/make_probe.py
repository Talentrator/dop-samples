"""Make a probe netlist: the delivered netlist with a chain of sky130 delay cells inserted into one path.

usage: make_probe.py <netlist.v> <out.v> <module> <in|out> <instance> <pin> <ncells> [cell]

  in   the chain goes in front of input pin <pin> of <instance>: the path into that pin gets slower
  out  the chain goes after output pin <pin> of <instance>: every path from that pin gets slower

Only that one connection changes. The cell is sky130_fd_sc_hd__dlygate4sd3_1 unless named.
"""
import re
import sys

src, dst, module, mode, inst, pin, n = sys.argv[1:8]
n = int(n)
cell = sys.argv[8] if len(sys.argv) > 8 else "sky130_fd_sc_hd__dlygate4sd3_1"
text = open(src).read()
m = re.search(r"(?ms)^module " + re.escape(module) + r"\b.*?^endmodule", text)
if not m:
    raise SystemExit(f"module {module} not found")
mod = m.group(0)
name_re = re.escape(inst) if re.fullmatch(r"[A-Za-z_][\w$]*", inst) else re.escape("\\" + inst) + r" "
im = re.search(r"(?ms)^(\s*[A-Za-z_][\w$]*\s+" + name_re + r"\s*\()(.*?)(\);)", mod)
if not im:
    raise SystemExit(f"instance {inst} not found in {module}")
body = im.group(2)
pm = re.search(r"\." + re.escape(pin) + r"\((.*?)\)(?=\s*(?:,|\Z))", body, re.S)
if not pm:
    raise SystemExit(f"pin {pin} not found on {inst}")
net = pm.group(1).strip()
tag = re.sub(r"\W", "_", f"{inst}_{pin}")
w = [f"__probe_{tag}_{i}" for i in range(n + 1)]
new_body = body[:pm.start(1)] + (w[0] if mode == "in" else w[0]) + body[pm.end(1):]
chain = []
if mode == "in":
    src_net, last = net, w[0]          # net -> chain -> w0 -> pin
    nodes = [src_net] + w[1:n] + [w[0]]
else:
    nodes = [w[0]] + w[1:n] + [net]   # pin -> w0 -> chain -> net
for i in range(n):
    chain.append(f"  {cell} __probe_{tag}_c{i} (.A({nodes[i]}), .X({nodes[i + 1]}));")
decl = "".join(f"  wire {x};\n" for x in w[:n])
mod2 = mod[:im.start(2)] + new_body + mod[im.end(2):]
mod2 = mod2.replace("endmodule", decl + "\n".join(chain) + "\nendmodule", 1) if mod2.count("endmodule") == 1 else None
if mod2 is None:
    raise SystemExit("unexpected module text")
open(dst, "w").write(text[:m.start()] + mod2 + text[m.end():])
print(f"{module}/{inst}/{pin}: {n} x {cell} on net {net} ({mode})")
