"""Subset of the pinned open_pdks model deck. Geometry attributes are in micrometres."""
from pathlib import Path
PDK=Path('/opt/sky130/sky130A')
TECH=PDK/'libs.tech/ngspice'
PR=PDK/'libs.ref/sky130_fd_pr/spice'
N='sky130_fd_pr__nfet_01v8'
P='sky130_fd_pr__pfet_01v8'
C='sky130_fd_pr__cap_mim_m3_1'
R='sky130_fd_pr__res_high_po_0p35'
CORNERS=('tt','ss','ff','sf','fs')

def header(corner):
    if corner not in CORNERS:
        raise ValueError('unsupported corner')
    files=[TECH/'parameters/lod.spice']
    for line in (TECH/f'corners/{corner}.spice').read_text().splitlines():
        if line.startswith('.include') and any('/'+model+'__' in line for model in (N,P)):
            files.append(PR/line.split('"')[1].split('/')[-1])
    files += [TECH/'r+c/res_typical__cap_typical.spice', TECH/'r+c/res_typical__cap_typical__lin.spice', PR/f'{C}.model.spice',PR/f'{R}.model.spice']
    return '.option scale=1u\n.param mc_mm_switch=0 mc_pr_switch=0\n'+'\n'.join(f'.include "{f}"' for f in files)
