"""Audit one task folder offline. The author mode only accepts the documented literal writer."""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time
from validate import load_spec, parse_dut, objective
from spice_flow import grade, InvalidTrace
from models import N,P,C,R


def reference(file):
    # Never execute supplied author scripts during local audits.
    tree=ast.parse(file.read_text())
    target="open('/app/data/design.spice','w').write('')"
    if len(tree.body)!=1 or not isinstance(tree.body[0],ast.Expr):
        raise ValueError(f'{file}: use the single literal writer')
    call=tree.body[0].value
    if not isinstance(call,ast.Call) or len(call.args)!=1:
        raise ValueError(str(file))
    text=ast.literal_eval(call.args[0])
    call.args[0]=ast.Constant('')
    if not isinstance(text,str) or ast.dump(tree)!=ast.dump(ast.parse(target)):
        raise ValueError(f'{file}: unexpected writer')
    return text


def project(full,public):
    by_id={x['id']:x for x in full['cases']}
    if any(x!=by_id.get(x['id']) for x in public['cases']):
        raise ValueError('public cases do not match')
    if objective(full)!=objective(public):
        raise ValueError('public scoring objective differs')
    for k in ('ports','roles','limits'):
        if public[k]!=full[k]:
            raise ValueError(f'public {k} differs')
    for k,f in public['fixtures'].items():
        if f!=full['fixtures'][k]:
            raise ValueError('public fixture mismatch: '+k)


def loss(r,s):
    # Rank by continuous spec violations on public cases. Never optimise against hidden cases.
    cost=r['info']['cost']
    v=[max(0.,cost[k]-b)/max(b,1e-12) for k,b in s['limits'].items()]
    for m in r['info']['measurements']:
        x=m['value']
        b=m.get('min',m.get('max'))
        if m.get('goal'):
            b=objective(s)[1][-1]
        if x is None:
            v.append(20.)
        else:
            v.append(max(0,(b-x if 'min' in m else x-b))/max(abs(b),1e-8))
    return max(v)+sum(v)/len(v)


def mutate(text,s,rng):
    # Equal nominal sizes move together, so differential pairs remain matched.
    src=parse_dut(text,s['ports'])[0].splitlines()
    def change(row):
        *a,model,w,l=row.split()
        name=(model,w,l)
        if name not in trial:
            width,length=float(w[2:]),float(l[2:])
            width=max(.42,min(100,width*math.exp(rng.uniform(-1.35,1.35))))
            if model in (N,P):
                length=max(.15,min(2,length*math.exp(rng.uniform(-.6,.6))))
            if model==C:
                width=max(2,min(80,width))
                length=width
            if model==R:
                width=.35
                length=max(1,min(50,length*math.exp(rng.uniform(-1,1))))
            trial[name]=(width,length)
        width,length=trial[name]
        return ' '.join([*a,model,f'w={width:.5g}',f'l={length:.5g}'])
    trial={}
    return '\n'.join([src[0],*map(change,src[1:-1]),src[-1],''])


def search(base,public,full,n,seed):
    rng=random.Random(seed)
    best=base
    records=[]
    t0=time.monotonic()
    for j in range(n+1):
        cand=base if j==0 else mutate(base if j%3==0 else best,public,rng)
        try:
            r=grade(public,cand,time.monotonic()+120)
            records.append((loss(r,public),j,cand,r['reward']))
            if records[-1][0]==min(x[0] for x in records):
                best=cand
        except (InvalidTrace, TimeoutError):
            continue
    if len(records)<2:
        raise RuntimeError('insufficient valid search trials')
    finalists=[]
    for value,j,cand,public_score in sorted(records)[:3]:
        r=grade(full,cand,time.monotonic()+780)
        finalists.append(dict(trial=j,public_loss=value,public_score=public_score,score=r['reward'],
                               failed=r['info']['failed'],netlist=cand))
    return dict(seed=seed,total=n+1,valid=len(records),seconds=round(time.monotonic()-t0,2),
                best_full=max(x['score'] for x in finalists),finalists=finalists)


def full_run(root,n):
    pubdir=root/'environment/data/task'
    pub=load_spec(pubdir/'spice.json')
    full=load_spec(root/'verifier/spice.json')
    project(full,pub)
    designs={'starter':(pubdir/'design.spice').read_text(),'alt_b':reference(root/'verifier/alt_b.py')}
    for f in sorted((root/'references').glob('*.py')):
        designs[f.stem]=reference(f)
    required={'gold','naive_a','naive_b','naive_slow','naive_template'}
    if not required<=designs.keys():
        raise ValueError('missing references '+str(sorted(required-designs.keys())))
    if designs['naive_b'].strip()!=designs['starter'].strip():
        raise ValueError('naive_b must be the original')
    results={}
    for name,dut in designs.items():
        modes=[('default',1,'gear')]
        if name in ('gold','alt_b','naive_slow'):
            modes.extend([('half',.5,'gear'),('trap',.5,'trap')])
        if name=='gold':
            modes.append(('format',1,'gear'))
        for label,scale,method in modes:
            key=name+'/'+label
            text=('\n* Equivalent spelling\n'+dut.upper().replace(' L=', '\n+ L=')) if label=='format' else dut
            a=time.monotonic()
            row=grade(full,text,a+780,scale,method)
            row['seconds']=round(time.monotonic()-a,3)
            row['sha256']=hashlib.sha256(text.encode()).hexdigest()
            results[key]=row
            print(key,row['reward'],row['info'].get('worst',row['info'].get('worst_ns')),row['info'].get('unit','ns'),row['info']['failed'][:4],row['seconds'],flush=True)
    failed=[]
    for k,r in results.items():
        name=k.split('/')[0]
        if name in ('gold','alt_b'):
            ok=r['strict_pass']
        elif name in ('starter','naive_a','naive_passgate'):
            ok=r['reward']==0
        else:
            ok=r['reward']<1
        if not ok or r['reward']!=results[name+'/default']['reward']:
            failed.append(k)
    if not any(0<r['reward']<1 for r in results.values()):
        failed.append('no partial control')
    if not all(x['value'] is not None and
        (x['value']<=x['max'] if 'max' in x else x['value']>=x['min'])
        for x in results['starter/default']['info']['measurements']
        if x['case'].startswith('legacy_')):
        failed.append('starter regression')
    searches={}
    if n:
        for name in ('starter','naive_template'):
            result=search(designs[name],pub,full,n,114)
            searches[name]=result
            print('size sweep',name,result['valid'],result['best_full'],flush=True)
            if result['best_full']==1:
                failed.append('easy: '+name)
    # Report narrow deadline margins for review without inventing a stricter spec.
    timing={key:{c['id'] for c in f['checks'] if c['op'] in ('hold_logic','settle_and_stay','oscillate')
                 and not c.get('goal') and c['max']>0} for key,f in full['fixtures'].items()}
    cases={c['id']:c['fixture'] for c in full['cases']}
    margins=[]
    for run,row in results.items():
        if run.split('/')[0] not in ('gold','alt_b'):continue
        for m in row['info']['measurements']:
            if m['id'] in timing[cases[m['case']]] and m['value'] is not None and .95*m['max']<m['value']:
                margins.append(dict(run=run,case=m['case'],check=m['id'],delay_ns=m['value'],max_ns=m['max']))
    if margins:
        print('Review timing headroom (<5%):',margins[:4])
    return dict(results=results,searches=searches,issues=failed,review_timing=margins)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--public',action='store_true')
    group.add_argument('--full',type=Path,metavar='TASK')
    p.add_argument('--search',type=int,default=0,metavar='N')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.public:
        print(grade(load_spec(Path('spice.json')),Path('design.spice').read_text(),time.monotonic()+50))
    else:
        info=full_run(a.full,a.search)
        if a.out:
            a.out.write_text(json.dumps(info,indent=2,allow_nan=False))
        if info['issues']:
            raise SystemExit(str(info['issues']))

