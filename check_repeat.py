"""Compare fresh pair collection with preserved first outputs at frozen tolerances."""
import json,math
from pathlib import Path
maximum=0.;numbers=0

def compare(a,b,path=''):
    global maximum,numbers
    assert type(a)==type(b),(path,type(a),type(b))
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:compare(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
    elif isinstance(a,float):
        assert math.isfinite(a) and math.isfinite(b),path
        delta=abs(a-b);maximum=max(maximum,delta);numbers+=1
        assert delta<=1e-6,(path,a,b,delta)
    else:assert a==b,(path,a,b)
for split in ['calibration','heldout']:
    compare(json.loads(Path('results',split+'.json').read_text()),json.loads(Path('repeat',split+'.json').read_text()))
report={'passed':True,'pairs':144,'float_values':numbers,'maximum_absolute_difference':maximum,'tolerance':1e-6,'discrete_values':'exact','scope':'Fresh pair matching and pose estimation from sealed feature bundle; raw-image extraction is a separate local check.'}
Path('results/REPRODUCTION.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
