"""DOP sole grader entry point. Reads a submitted circuit, never a submitted result."""
import json
import os
import sys
import time
from pathlib import Path

START=time.monotonic()
ROOT=Path('/opt/analog')
if not ROOT.is_dir():
    ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from validate import load_spec,parse_dut
from spice_flow import grade
from metrics import InvalidTrace


def rejected(why, category='tests_failed', gate='valid_dut'):
    required=['valid_dut','complete'] if gate=='complete' else ['valid_dut']
    return {'strict_pass':False,'reward':0.,'failure_category':category,
            'info':{'checks':required,'failed':[gate],'must':required,'reason':str(why)[:700]}}


def score(answer,spec,deadline):
    if not answer.is_file():
        return rejected('missing design.spice','no_answer_file')
    try:
        if answer.stat().st_size>64000:
            return rejected('design exceeds 64000 bytes','build_failed')
        text=answer.read_text(encoding='ascii')
        parse_dut(text,spec['ports'])
    except (ValueError,OverflowError) as exc:
        return rejected(exc,'build_failed')
    try:
        return grade(spec,text,deadline)
    except (TimeoutError,InvalidTrace) as exc:
        return rejected(exc,gate='complete')


if __name__=='__main__':
    budget=min(780,int(os.environ.get('SPICE_BUDGET_S','780')))
    spec=load_spec(Path('/tests/spice.json'))
    result=score(Path('/app/data/design.spice'),spec,START+budget)
    result['info']['seconds']=round(time.monotonic()-START,3)
    info=result['info']
    result['counters']={'checks':len(info['checks']), 'checks_passed':len(info['checks'])-len(info['failed'])}
    output=Path('/out/reward.json')
    output.parent.mkdir(exist_ok=True,parents=True)
    tmp=output.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,allow_nan=False)+'\n')
    tmp.replace(output)
    print(result['reward'],result['info'].get('reason',result['info']['failed']))

