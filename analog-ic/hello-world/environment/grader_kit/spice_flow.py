"""Isolated transient runner and public diagnostics. The same code runs at acceptance."""
from pathlib import Path
import math
import os
import subprocess
import tempfile
import time
import numpy as np
from models import header
from validate import objective
from metrics import InvalidTrace, check_trace, measure, within


def raw(path):
    count=None
    with open(path,'rb') as f:
        names=[]
        while True:
            row=f.readline(8192)
            if not row:
                raise InvalidTrace('missing binary data')
            if row.startswith(b'Binary:'):
                break
            if row.startswith(b'No. Points:'):
                count=int(row.split(b':')[1].strip())
            if row.startswith(b'\t'):
                names.append(row.decode().split()[1].lower())
        if not names or names[0]!='time' or len(names)!=len(set(names)):
            raise InvalidTrace('invalid raw vectors')
        data=np.fromfile(f,dtype='<f8')
        if count is None or len(data)!=len(names)*count:
            raise InvalidTrace('partial raw file')
        return dict(zip(names,data.reshape(count,len(names)).T))


def invoke(deck,deadline):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        (path/'run.cir').write_text(deck)
        left=deadline-time.monotonic()
        if left <= 0:
            raise TimeoutError('grading deadline')
        with (path/'log').open('wb') as log:
            try:
                result=subprocess.run(['ngspice','-n','-b','-r','waves.raw','run.cir'],
                    cwd=d,timeout=min(left,90),stdout=log,stderr=subprocess.STDOUT,
                    env={'PATH':'/usr/bin:/bin','HOME':d,'LC_ALL':'C','OMP_NUM_THREADS':'1'})
            except subprocess.TimeoutExpired as e:
                raise TimeoutError('simulation deadline') from e
        log=(path/'log').read_text(errors='replace')
        errors=[l for l in log.splitlines() if any(q in l.lower() for q in (
            'error:', 'fatal error', 'simulation(s) aborted','timestep too small',
            'no valid model', 'unknown parameter', 'out of range', 'singular matrix'))]
        if result.returncode or errors or not (path/'waves.raw').exists():
            raise InvalidTrace('ngspice: '+ (' '.join(errors[:4]) or log[:480]))
        return raw(path/'waves.raw')


def simulate(canonical, ports, fixture, case, deadline, step_scale=1, method='gear'):
    # VSS is supplied by the fixture. The only interconnect between wrapper and DUT is the pin list.
    dur=fixture['stop_ns']
    dt=fixture['step_ns']*step_scale
    pins=' '.join('d_'+p for p in ports)
    bridge='\n'.join(f'vs_{p} {p if p!="vss" else "0"} d_{p} 0' for p in ports)
    save=' '.join(f'v(d_{p}) i(vs_{p})' for p in ports)
    refs=fixture.get('baseline',{})
    save+=' '+ ' '.join(f'v({x})' for x in sorted(set(refs.values())))
    deck=f"""Transient
{header(case['corner'])}
.temp {case['temp_c']}
.option method={method} reltol=1e-4 vntol=1e-7 abstol=1e-12
{canonical}
{fixture['text'].replace('{rail}',str(case['vdd']))}
{bridge}
Xdut {pins} dut
.save {save}
.tran {dt:.12g}n {dur}n 0 {dt:.12g}n
.end
"""
    data=invoke(deck,deadline)
    required={'time',*save.split()}
    if not required<=data.keys():
        raise InvalidTrace('missing vectors: '+str(sorted(required-data.keys())))
    t=data.pop('time')*1e9
    check_trace(t,data,dur,dt)
    w={}
    for p in ports:
        v=w[p]=data['v(d_'+p+')']
        i=w['i_'+p]=data['i(vs_'+p+')']
        w['p_'+p]=i*v
        if p in refs:
            w['err_'+p]=v-data['v('+refs[p]+')']
    for p,q in fixture.get('diff',[]):
        w['diff_'+p+'_'+q]=w[p]-w[q]
    w['supply']=sum(np.maximum(w['p_'+p],0.) for p in fixture['power_pins'])
    return t,w


def grade_rows(rows,caps,tiers,unit='ns'):
    failed=[name for name in caps if not caps[name]]
    # Every explicitly required obligation is a nonpaying gate.
    groups={}
    for r in rows:
        if 'max' in r:
            ok=r['value'] is not None and within(r['value'],r['max'])
        else:
            ok=r['value'] is not None and within(r['min'],r['value'])
        key=r['id']
        groups[key]=groups.get(key,True) and ok
        if not ok and key not in failed:
            failed.append(key)
    valid=bool(rows) and all(r['value'] is not None for r in rows)
    goals=[r for r in rows if r.get('goal')]
    if not valid or not goals:
        failed.append('complete')
    worst=max((r['value'] for r in goals),default=None) if valid else None
    earned=sum(within(worst,b) for b in tiers) if worst is not None else 0
    must=['valid_dut','complete',*caps,*groups]
    pay=['tier1','tier2','tier3']
    score=0. if failed else earned/3
    summary={'worst_ns':worst,'tiers_ns':tiers} if unit=='ns' else {'worst':worst,'tiers':tiers,'unit':unit}
    return {'reward':score,'strict_pass':score==1.0,
            'failure_category':None if score==1 else 'tests_failed',
            'info':{'checks':must+pay,'must':must,'failed':failed+pay[earned:],
                    **summary,'measurements':rows}}


def grade(spec,text,deadline,step_scale=1,method='gear',select=None):
    from validate import parse_dut
    canonical,cost=parse_dut(text,spec['ports'])
    gates={k:within(cost[k],lim) for k,lim in spec['limits'].items()}
    rows=[]
    for case in spec['cases']:
        if select and case['id'] not in select:
            continue
        fixture=spec['fixtures'][case['fixture']]
        try:
            t,w=simulate(canonical,spec['ports'],fixture,case,deadline,step_scale,method)
            for c in fixture['checks']:
                v,at=measure(c,t,w,case['vdd'],fixture['power_pins'])
                row={k:c[k] for k in ('id','min','max','goal') if k in c}
                rows.append(dict(row,case=case['id'],value=v,at_ns=at))
        except (InvalidTrace,TimeoutError) as e:
            raise type(e)(case['id']+': '+str(e)) from e
    unit,tiers=objective(spec)
    result=grade_rows(rows,gates,tiers,unit)
    result['info']['cost']=cost
    return result


if __name__=='__main__':
    import argparse,json
    from validate import load_spec,parse_dut
    p=argparse.ArgumentParser()
    p.add_argument('--design',default='design.spice')
    p.add_argument('--spec',default='spice.json')
    p.add_argument('--json',action='store_true')
    p.add_argument('--smoke',action='store_true')
    args=p.parse_args()
    try:
        s=load_spec(Path(args.spec))
        answer=Path(args.design).read_text()
        if args.smoke:
            dut,cost=parse_dut(answer,s['ports'])
            case=s['cases'][0]
            t,w=simulate(dut,s['ports'],s['fixtures'][case['fixture']],case,time.monotonic()+50)
            print('Smoke OK:',case['id'],len(t),'samples.',cost)
        else:
            r=grade(s,answer,time.monotonic()+780)
            if args.json:
                print(json.dumps(r,allow_nan=False))
            else:
                print('Geometry',r['info']['cost'])
                for row in r['info']['measurements']:
                    print(row['case'],row['id'],row['value'],'at',round(row['at_ns'],6),'ns')
                info=r['info']
                print('Public subset only. Worst ('+info.get('unit','ns')+'):',info.get('worst',info.get('worst_ns')),'misses:',r['info']['failed'])
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc))

