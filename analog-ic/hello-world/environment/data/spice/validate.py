"""One grammar for public diagnostics and grading. Re-emit parsed cards, never paste input."""
import json
import math
import re
from models import CORNERS, N,P,C,R

ID=re.compile(r'[a-z][a-z0-9_]{0,47}')
SCALES={'':1.,'f':1e-15,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'meg':1e6,'g':1e9}
NUM=re.compile(r'((?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?)(meg|[fpnumkg]?)')
BUDGETS=('device_count','mos_gate_um2','mos_width_um','mim_plate_um2','res_count','res_length_um')


def require(ok,why):
    if not ok:
        raise ValueError(why)


def scalar(token,geom=False):
    m=NUM.fullmatch(token)
    require(m,f"expected positive SPICE number, got {token!r}")
    suffix=m[2]
    require(not geom or suffix in ('','u','n'),'geometry uses um (bare), u or n')
    require(not (geom and suffix and 'e' in m[1]),'use an exponent or a suffix, not both')
    v=float(m[1])*SCALES[suffix]*(1e6 if geom and suffix else 1)
    require(math.isfinite(v),'nonfinite value')
    return v


def lines(text):
    require(len(text)<=64000 and text.isascii(),'expected ASCII text up to 64000 characters')
    result=[]
    for n,line in enumerate(text.lower().splitlines(),1):
        s=line.strip()
        if not s or s.startswith('*'):
            continue
        if s.startswith('+'):
            require(result and not result[-1][1].startswith('.'),f'line {n}: orphan continuation')
            result[-1][1]+=' '+s[1:]
        else:
            result.append([n,s])
    return result


def parse_dut(text,ports):
    cards=lines(text)
    require(len(cards)>=3,'empty or incomplete design')
    require(cards[0][1].split()==['.subckt','dut',*ports],
            'expected .subckt dut '+' '.join(ports))
    require(cards[-1][1].split() in (['.ends'],['.ends','dut']),'expected .ends dut')
    used=set()
    seen=set()
    costs=dict.fromkeys(BUDGETS,0)
    out=['.subckt dut '+' '.join(ports)]
    for line,card in cards[1:-1]:
        try:
            a=re.sub(r'\s*=\s*','=',card).split()
            name=a[0]
            require(ID.fullmatch(name) and name.startswith('x') and name not in seen,
                    'use a unique X instance name, no directives or ideal elements')
            seen.add(name)
            require(len(a)>=6 and len(seen)<=128,'incomplete card or >128 instances')
            model=a[-3]
            require(model in (N,P,C,R),'expected a supported SKY130 model followed by w=... l=...')
            nodes=a[1:-3]
            require(len(nodes)=={N:4,P:4,R:3,C:2}[model] and all(ID.fullmatch(x) and x not in
                    ('gnd','null','vdd_global','global','temper','time') for x in nodes),
                    'wrong pin count or invalid node (use VSS, not global ground)')
            if model!=C:
                require(nodes[-1]==('vdd' if model==P else 'vss'),'incorrect body tie')
            used.update(nodes)
            dims={}
            for part in a[-2:]:
                key,sep,num=part.partition('=')
                require(sep and key in ('w','l') and key not in dims,'use w= and l= exactly once')
                dims[key]=scalar(num,True)
            w,l=dims['w'],dims['l']
            costs['device_count']+=1
            if model in (N,P):
                require(.42-1e-12<=w<=100+1e-12 and .15-1e-12<=l<=2+1e-12,'MOS W 0.42..100, L 0.15..2 um')
                costs['mos_width_um']+=w
                costs['mos_gate_um2']+=w*l
            elif model==C:
                require(2-1e-12<=w<=80+1e-12 and 2-1e-12<=l<=80+1e-12,'MIM dimensions 2..80 um')
                costs['mim_plate_um2']+=w*l
            else:
                require(abs(w-.35)<1e-12 and 1-1e-12<=l<=50+1e-12,'poly W 0.35, L 1..50 um')
                costs['res_count']+=1
                costs['res_length_um']+=l
            out.append(' '.join([name,*nodes,model,f'w={w:.14g}',f'l={l:.14g}']))
        except ValueError as exc:
            raise ValueError(f'design.spice:{line}: {exc}') from exc
    require(not set(ports)-used, 'unused ports: '+str(sorted(set(ports)-used)))
    return '\n'.join(out+['.ends dut']),costs


def fixture_text(text,ports,roles,step,baseline):
    # A finite, passive exterior. Signals are driven through a series resistor.
    sources=set()
    touched=set()
    links=[]
    names=set()
    out=[]
    seen_rail=False
    for line,card in lines(text):
        try:
            a=card.split(None,3)
            require(len(a)==4,'only V/I/R/C two-terminal cards with a value')
            name,u,v,val=a
            kind=name[0]
            require(ID.fullmatch(name) and name not in names and not name.startswith('vs_'),'duplicate or reserved name')
            names.add(name)
            require(u!=v and all(x=='0' or (ID.fullmatch(x) and not x.startswith('d_') and x not in ('gnd','vss')) for x in [u,v]),'invalid nodes')
            touched.update((u,v))
            if kind=='v':
                require(v=='0' and (u=='vdd' or u not in ports) and u not in sources,'voltage sources to ground on unique external nodes or VDD only')
                sources.add(u)
                if u=='vdd':
                    require(val=='{rail}','VDD must use {rail}')
                    seen_rail=True
                elif val.startswith('pwl(') and val.endswith(')'):
                    words=val[4:-1].split()
                    require(len(words)>=4 and len(words)%2==0,'PWL expects time/value pairs')
                    last=None
                    for t,z in zip(words[::2],words[1::2]):
                        t=scalar(t)*1e9
                        require(t==0 if last is None else t-last>=step*1.999,'start at 0 and space PWL knots by >=2 tmax')
                        require(z=='{rail}' or 0<=scalar(z)<=1.95,'invalid PWL voltage')
                        last=t
                else:
                    require(scalar(val)<=1.95,'external voltage outside 0..1.95 V')
            elif kind=='i':
                require(u=='vdd' and v in roles['bias'] and 0<scalar(val)<=.001,'bias only, VDD to bias port')
            elif kind in ('r','c'):
                x=scalar(val)
                require((1<=x<=1e9) if kind=='r' else (1e-16<=x<=1e-6),'fixture R or C outside range')
                links.append((kind,u,v,x))
            else:
                raise ValueError('only V, I, R, C fixture elements allowed')
            out.append(' '.join(a))
        except ValueError as exc:
            raise ValueError(f'line {line}: {exc}') from exc
    require(seen_rail and set(ports)-{'vss'}<=touched,'missing rail or external port')
    for p in roles['inputs']:
        resist=[(u if v==p else v,x) for k,u,v,x in links if k=='r' and p in (u,v)]
        require(len(resist)==1 and resist[0][0] in sources-{'vdd'} and resist[0][1]>=10,
                f'{p} needs one explicit series source resistance >=10 ohm')
        require(not any(k=='c' and p in (u,v) for k,u,v,_ in links),'put input capacitance inside DUT')
        if p in baseline:
            require(baseline[p]==resist[0][0],'reference must be the actual source side of the resistor')
    for p in roles['outputs']:
        require(any(k=='c' and {u,v}=={p,'0'} for k,u,v,_ in links),f'{p}: explicit load capacitor required')
    return '\n'.join(out)


def fields(d,required,optional='',at='object'):
    require(isinstance(d,dict),at+': expected object')
    req=set(required.split())
    bad=set(d)-req-set(optional.split())
    missing=req-set(d)
    require(not bad and not missing,f'{at}: unknown {sorted(bad)}, missing {sorted(missing)}')


def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,f'duplicate key {k}')
        out[k]=v
    return out


def num(x):
    return type(x) in (float,int) and math.isfinite(x)


def ids(a):
    return isinstance(a,list) and all(isinstance(s,str) and ID.fullmatch(s) for s in a) and len(a)==len(set(a))


def objective(s):
    if 'tiers_ns' in s:
        require('objective' not in s,'choose tiers_ns or objective, never both')
        return 'ns',s['tiers_ns']
    obj=s.get('objective')
    fields(obj,'unit tiers',at='objective')
    require(obj['unit'] in ('nJ','W','V'),'objective unit must be nJ, W or V')
    return obj['unit'],obj['tiers']


def check_op(c,f,signals,ports,unit,roles):
    op=c.get('op')
    add={'oscillate':('signal period_ns duty cycles',''),
         'window_extrema':('signal','mode target_v'),'integral':('signal','mean'),
         'hold_logic':('high low hold_ns',''),'settle_and_stay':('signal target_v band_v hold_ns','')}
    require(op in add,'unknown measurement operator')
    fields(c,'id op ns '+add[op][0],'event goal min max '+add[op][1])
    require(isinstance(c['id'],str) and ID.fullmatch(c['id']) and c['id'] not in
            {'complete','valid_dut','tier1','tier2','tier3',*BUDGETS},'invalid or reserved id')
    ns=c['ns']
    require(isinstance(ns,list) and len(ns)==2 and all(map(num,ns)) and ns[0]<ns[1],'ns needs two increasing numbers')
    if 'event' in c:
        e=c['event']
        fields(e,'pin edge index','at_ns radius_ns')
        if 'at_ns' in e or 'radius_ns' in e:
            at,r=e.get('at_ns'),e.get('radius_ns')
            require(num(at) and num(r) and 0<r<at and at+r<f['stop_ns'] and
                    0<=at-r+ns[0] and at+r+ns[1]<=f['stop_ns'],
                    'event needs at_ns and a positive radius_ns with room for its whole measurement')
        require(e['pin'] in ports and e['edge'] in ('rise','fall') and type(e['index'])==int and e['index']>0,'bad edge event')
    else:
        require(0<=ns[0]<ns[1]<=f['stop_ns'],'absolute window outside transient')
    require(('min' in c)^('max'in c) and num(c.get('min',c.get('max'))),'one finite limit required')
    if 'signal' in c:
        if c['signal']=='idle_supply':
            require(op=='integral' and c.get('mean') is True and 'max' in c and c['max']>=0,
                    'idle_supply is a mean power limit in W')
        else:
            require(c['signal'] in signals,'undeclared signal '+str(c['signal']))
    if 'hold_ns' in c:
        require(num(c['hold_ns']) and 0<c['hold_ns']<=ns[1]-ns[0]+1e-12 and 'max' in c,'specify hold duration and max in ns')
    if op=='window_extrema' and 'target_v' in c:
        require(c['signal'] in roles['outputs'] and num(c['target_v']) and
                0<=c['target_v']<=1.95 and c.get('mode','absmax')=='absmax' and
                'max' in c and c['max']>=0,'target_v needs output voltage, absmax and max')
    if op=='oscillate':
        e=c.get('event',{})
        require(e.get('pin') in roles['inputs'] and e.get('edge')=='rise' and
                'at_ns' in e and ns[0]==0 and c['signal'] in roles['outputs'] and
                'max' in c and c['max']>0,'oscillate needs an anchored enable rise and an output')
        for field in ('period_ns','duty'):
            pair=c[field]
            require(isinstance(pair,list) and len(pair)==2 and all(map(num,pair)) and
                    0<pair[0]<pair[1],'invalid '+field)
        p0,p1=c['period_ns']
        d0,d1=c['duty']
        require(d1<1 and p0*min(d0,1-d1)>=4*f['step_ns'],'insufficient clock resolution')
        require(type(c['cycles'])==int and c['cycles']>=8 and c['cycles']*p0<ns[1],
                'need room for at least eight complete cycles')
    if op=='hold_logic':
        require(ids(c['high']) and ids(c['low']) and ids(c['high']+c['low']) and
                0<len(c['high']+c['low']) and set(c['high']+c['low'])<=set(ports),'bad high/low pin list')
    if op=='settle_and_stay':
        require(num(c['target_v']) and num(c['band_v']) and c['band_v']>0,'positive band_v and finite target_v required')
    if op=='integral':
        require(c['signal'] in ('supply','idle_supply') or c['signal'].startswith('p_'),'integrate a power signal')
        require(type(c.get('mean',False))==bool,'mean must be boolean')
    require(c.get('mode','max') in ('min','max','absmax'),'bad mode')
    if 'goal' in c:
        require(c['goal'] is True and 'max' in c,'goals need goal:true and max')
        if unit=='ns':
            require('hold_ns' in c or op=='oscillate','time goal requires a timing measurement')
        elif unit in ('nJ','W'):
            require(op=='integral' and c['signal']=='supply' and c.get('mean',False)==(unit=='W'),
                    'energy needs supply integral in nJ, power needs supply mean in W')
        else:
            require(op=='window_extrema' and c.get('mode','absmax')=='absmax' and
                    ('target_v' in c or c['signal'].startswith(('err_','diff_'))),
                    'use output target_v, err_ or diff_ for voltage goals')


def load_spec(path):
    try:
        s=json.loads(path.read_text(),object_pairs_hook=unique)
        fields(s,'ports roles limits fixtures cases','tiers_ns objective')
        ports=s['ports']
        require(ids(ports) and {'vss','vdd'}<=set(ports),'provide unique port names including vss and vdd')
        require(all(not p.startswith(('d_','i_','p_','err_','diff_')) and p not in ('supply','idle_supply','gnd') for p in ports),'reserved pin name')
        roles=s['roles']
        fields(roles,'inputs outputs feedback bias')
        all_pins=sum(roles.values(),[])
        require(ids(all_pins) and set(all_pins)==set(ports)-{'vdd','vss'} and roles['outputs'],'assign every non-rail pin one role')
        fields(s['limits'],' '.join(BUDGETS))
        require(all(num(x) and x>=0 for x in s['limits'].values()),'nonnegative finite budgets')
        unit,tiers=objective(s)
        require(isinstance(tiers,list) and len(tiers)==3,'need three tiers')
        a,b,d=tiers
        require(all(map(num,[a,b,d])) and a>b>d>0,'three decreasing positive tiers')
        if unit=='V':
            require(a<=1.95,'voltage tiers must be in V, not mV (4.5 mV = 0.0045 V)')
        require(0<len(s['cases'])<=64 and ids([x['id'] for x in s['cases']]),'need 1..64 unique cases')
        for x in s['cases']:
            fields(x,'id fixture corner temp_c vdd')
            require(x['corner'] in CORNERS and num(x['temp_c']) and -40<=x['temp_c']<=125 and num(x['vdd']) and
                    1.62<=x['vdd']<=1.90,f"bad PVT at {x['id']}")
        require(set(s['fixtures'])=={x['fixture'] for x in s['cases']},'unbound fixture or case')
        total=0
        for key,f in s['fixtures'].items():
            require(ID.fullmatch(key),'invalid fixture id')
            fields(f,'stop_ns step_ns power_pins checks','baseline diff',key)
            require(num(f['stop_ns']) and num(f['step_ns']) and 0<f['step_ns']<f['stop_ns'] and
                    f['stop_ns']/f['step_ns']<=200000,key+': invalid time range')
            require(ids(f['power_pins']) and set(f['power_pins'])==set(ports)-{'vss',*roles['outputs']},key+': count all supply, bias and input pins')
            require(set(f.get('baseline',{}))<=set(roles['inputs']),key+': bad reference')
            signals={*ports,'supply',*('p_'+p for p in ports),*('i_'+p for p in ports),
                     *('err_'+p for p in f.get('baseline',{}))}
            for u,v in f.get('diff',[]):
                require(u in ports and v in ports,'diff pins')
                signals.add('diff_'+u+'_'+v)
            require(0<len(f['checks'])<=200 and ids([c['id'] for c in f['checks']]),key+': missing or duplicate checks')
            for n,c in enumerate(f['checks']):
                try:
                    check_op(c,f,signals,ports,unit,roles)
                    if c.get('goal'):
                        require(c['max']>=a,'goal max must allow the first tier')
                        total+=1
                except ValueError as exc:
                    raise ValueError(f'{key}.checks[{n}]: {exc}') from exc
            # Every tested oscillator must stop between enables and after the last.
            for output in {c['signal'] for c in f['checks'] if c['op']=='oscillate'}:
                runs=sorted([c for c in f['checks'] if c['op']=='oscillate' and c['signal']==output],
                            key=lambda c:c['event']['at_ns'])
                enables={c['event']['pin'] for c in runs}
                require(len(runs)>=2 and len(enables)==1,'need two starts on one enable input')
                for i,c in enumerate(runs):
                    ev=c['event']
                    require(ev['index']==i+1,'number enable edges in time order')
                    end=ev['at_ns']+ev['radius_ns']+c['ns'][1]
                    limit=f['stop_ns']
                    if i+1<len(runs):
                        nx=runs[i+1]['event']
                        limit=nx['at_ns']-nx['radius_ns']
                    require(any(h['op']=='hold_logic' and 'event' not in h and h['max']==0
                                and output in h['high']+h['low'] and end<=h['ns'][0]<h['ns'][1]<=limit
                                for h in f['checks']),'need a static off check after each enabled window')
            tb=path.parent/f'tb_{key}.spice'
            try:
                f['text']=fixture_text(tb.read_text(),ports,roles,f['step_ns'],f.get('baseline',{}))
            except ValueError as exc:
                raise ValueError(f'{tb.name}: {exc}') from exc
        require(total>0,'no scoring goal')
        return s
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        raise ValueError(f'{path.name}: {exc}') from exc

