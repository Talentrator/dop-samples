"""Time in ns, voltage in V, currents into the DUT in A. No uniform-grid assumption."""
import math
import numpy as np


class InvalidTrace(ValueError):
    pass


def check_trace(t, waves, stop, step):
    if (len(t) < 2 or not np.isfinite(t).all() or t[0] > 1e-8 or
            not math.isclose(t[-1], stop, rel_tol=1e-8, abs_tol=1e-9)):
        raise InvalidTrace('missing start, truncated or non-finite time axis')
    dt = np.diff(t)
    if np.any(dt <= 0) or dt.max() > step * 1.001:
        raise InvalidTrace('non-increasing time or gap beyond tmax')
    for key, x in waves.items():
        if x.shape != t.shape or not np.isfinite(x).all():
            raise InvalidTrace(f'{key}: missing or non-finite data')


def window(t, x, a, b):
    if not t[0]-1e-9 <= a < b <= t[-1]+1e-9:
        raise InvalidTrace(f'window {a:g}..{b:g} ns outside trace')
    i, j = np.searchsorted(t, a, side='right'), np.searchsorted(t, b)
    return (np.r_[a, t[i:j], b],
            np.r_[np.interp(a,t,x), x[i:j], np.interp(b,t,x)])


def event_time(t, x, level, edge, index, at=None, radius=None):
    """Choose one crossing per nominal clock window. Ignore recrossings before final entry."""
    if at is not None:
        t,x=window(t,x,at-radius,at+radius)
    y=(x-level)*(1 if edge=='rise' else -1)
    hits=np.flatnonzero((y[:-1]<0) & (y[1:]>=0))
    if at is not None:
        if y[0]>=0 or y[-1]<0 or not len(hits):
            raise InvalidTrace(f'missing qualified {edge} crossing {index} near {at} ns')
        i=hits[-1]
    else:
        if not 1<=index<=len(hits):
            raise InvalidTrace(f'missing {edge} crossing {index}')
        i=hits[index-1]
    return float(t[i]-(t[i+1]-t[i])*y[i]/(y[i+1]-y[i]))


def within(value, bound):
    return value <= bound or math.isclose(value, bound, rel_tol=1e-12, abs_tol=1e-15)


def window_extrema(t, x, a, b, mode):
    tx, y = window(t,x,a,b)
    if mode == 'absmax':
        y = abs(y)
    i = np.argmin(y) if mode=='min' else np.argmax(y)
    return float(y[i]), float(tx[i])


def integral(t, x, a, b):
    # W ns = nJ
    tx, y = window(t,x,a,b)
    return float(np.sum((y[:-1]+y[1:]) * 0.5 * np.diff(tx)))


def _last_entry(tx, error, hold):
    outside = np.flatnonzero(error > 1e-14)
    when = tx[0]
    if len(outside):
        i = outside[-1]
        if i+1 == len(tx):
            return None
        when = tx[i] + (tx[i+1]-tx[i])*error[i]/(error[i]-error[i+1])
    return float(when-tx[0]) if within(when+hold,tx[-1]) else None


def settle_and_stay(t, x, a, b, target, band, hold):
    tx, y = window(t,x,a,b)
    # Interpolate each *signed* boundary separately, including a sample jumping across both.
    times = [_last_entry(tx, sign*(y-target)-band, hold) for sign in (-1,1)]
    return None if None in times else max(times)


def hold_logic(t, waves, a, b, high, low, rail, hold):
    times=[]
    for pins, threshold, sign in [(high,0.8*rail,-1),(low,0.2*rail,1)]:
        for pin in pins:
            tx, y = window(t,waves[pin],a,b)
            times.append(_last_entry(tx,sign*(y-threshold),hold))
    return None if None in times else max(times)


def clock_start(t, x, a, b, rail, period, duty, cycles):
    """First rising edge of the last uninterrupted run of acceptable cycles."""
    tx,y=window(t,x,a,b)
    # A rise needs a previous low, then a crossing of 80%. Re-arm at 20%.
    # Evaluate crossings of both levels, ignoring repeated hits on one side.
    hi,lo=.8*rail,.2*rail
    up=np.flatnonzero((y[:-1]<hi)&(y[1:]>=hi))
    down=np.flatnonzero((y[:-1]>lo)&(y[1:]<=lo))
    if min(len(up),len(down))<cycles:
        return None
    # Carry the last confirmed rail across the start boundary, even mid-ramp.
    armed=y[0]<=lo
    if lo<y[0]<hi:
        prior=x[:np.searchsorted(t,a,side='left')]
        known=np.flatnonzero((prior<=lo)|(prior>=hi))
        armed=bool(len(known) and prior[known[-1]]<=lo)

    # Count mid-level recrossings without rejecting slow monotone transitions.
    mid=rail*.5
    # Only a change of side counts. For a plateau at the midpoint use
    # the first touch when the eventual crossing is confirmed.
    sides=np.flatnonzero(y!=mid)
    changes=np.flatnonzero((y[sides[:-1]]<mid)!=(y[sides[1:]]<mid))
    k=sides[changes]
    crossings=tx[k]+(tx[k+1]-tx[k])*(mid-y[k])/(y[k+1]-y[k])
    def edge_index(at):
        return np.searchsorted(crossings,at)
    start=rise=fall=rise_i=fall_i=None
    good=0
    pmin,pmax=period
    dmin,dmax=duty
    for i in np.union1d(up,down):
        high=y[i+1]>=hi
        if high!=armed:
            continue
        level=hi if high else lo
        at=float(tx[i]+(tx[i+1]-tx[i])*(level-y[i])/(y[i+1]-y[i]))
        armed=not high
        if not high:
            fall,fall_i=at,i
            continue
        if rise is not None:
            duration=at-rise
            fraction=(fall-rise)/duration if duration>0 else -1
            # Require actual rail residence, not spikes separated by a mid-rail plateau.
            def sustained(mask,first):
                breaks=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
                return any(within(.05*duration,tx[first+j-1]-tx[first+k]) for k,j in breaks)
            high_ok=sustained(y[rise_i+1:fall_i+1]>=hi,rise_i+1)
            low_ok=sustained(y[fall_i+1:i+1]<=lo,fall_i+1)
            # Exactly one midpoint crossing between each pair of opposite
            # rail crossings. The below-midpoint interval is enclosed.
            f0,r0,f1=edge_index(rise),edge_index(fall),edge_index(at)
            clean=(r0==f0+1 and f1==r0+1 and duration>0)
            mid_duty=1-(crossings[r0]-crossings[f0])/duration if clean else -1
            if (clean and high_ok and low_ok and within(pmin,duration)
                    and within(dmin,mid_duty) and within(mid_duty,dmax) and within(duration,pmax)
                    and within(dmin,fraction) and within(fraction,dmax)):
                if not good:
                    start=rise
                good+=1
            else:
                good=0
        rise,rise_i,fall=at,i,None
    if good<cycles or not within(b-rise,pmax):
        return None
    # The unfinished final pulse must still be able to meet its duty limits.
    if fall is None:
        if len(crossings)-edge_index(rise)>1:
            return None
        if not within(b-rise,dmax*pmax):
            return None
    else:
        if edge_index(fall)-edge_index(rise)!=1 or len(crossings)-edge_index(fall)>1:
            return None
        width=fall-rise
        if not within(max(pmin,b-rise,width/dmax),min(pmax,width/dmin)):
            return None
    return start-a


def measure(check, t, waves, rail, power_pins=()):
    a,b=check['ns']
    if 'event' in check:
        e=check['event']
        base=event_time(t,waves[e['pin']],rail/2,e['edge'],e['index'],
                        e.get('at_ns'),e.get('radius_ns'))
        a,b=a+base,b+base
    op=check['op']
    when=b
    if op=='hold_logic':
        value=hold_logic(t,waves,a,b,check['high'],check['low'],rail,check['hold_ns'])
    elif op=='settle_and_stay':
        value=settle_and_stay(t,waves[check['signal']],a,b,check['target_v'],check['band_v'],check['hold_ns'])
    elif op=='oscillate':
        value=clock_start(t,waves[check['signal']],a,b,rail,check['period_ns'],check['duty'],check['cycles'])
    elif op=='window_extrema':
        signal=waves[check['signal']]
        if 'target_v' in check:
            signal=signal-check['target_v']
        value,when=window_extrema(t,signal,a,b,check.get('mode','absmax'))
    elif op=='integral':
        if check['signal']=='idle_supply':
            if not power_pins:
                raise InvalidTrace('idle_supply requires all supply, bias and input pins')
            # Integrate each pin before rectifying. Returned charge on one pin
            # cannot hide power drawn on another.
            value=sum(max(0.,integral(t,waves['p_'+pin],a,b)) for pin in power_pins)
        else:
            value=integral(t,waves[check['signal']],a,b)
        if check.get('mean',False):
            value/=b-a
    else:
        raise ValueError(f'unknown metric {op}')
    if op in ('settle_and_stay','hold_logic','oscillate') and value is not None:
        when=a+value
    if value is not None and not math.isfinite(value):
        raise InvalidTrace('nonfinite metric')
    return value,when

