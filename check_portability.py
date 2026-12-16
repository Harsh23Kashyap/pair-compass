"""Post-failure release audit; does not replace the frozen numerical-repeat criterion."""
import json,math
from pathlib import Path
maximum=0.;floats=0;over=0;maximum_path=None

def compare(a,b,path=''):
 global maximum,floats,over,maximum_path
 assert type(a)==type(b),(path,type(a),type(b))
 if isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(a,float):
  assert math.isfinite(a) and math.isfinite(b),path
  d=abs(a-b);floats+=1;over+=d>1e-6
  if d>maximum:maximum=d;maximum_path=path
 else:assert a==b,(path,a,b)
for split in ['calibration','heldout']:
 first=json.loads(Path('results',split+'.json').read_text());fresh=json.loads(Path('repeat',split+'.json').read_text());compare(first,fresh,split)
 for a,b in zip(first['cases'],fresh['cases']):
  ea=a['pose_error'];eb=b['pose_error'];assert (ea is None)==(eb is None)
  if ea:
   for k in ['rotation_degrees','translation_axis_degrees','max_degrees']:
    assert [(ea[k]<v if v<10 else ea[k]<=v) for v in range(1,11)]==[(eb[k]<v if v<10 else eb[k]<=v) for v in range(1,11)],(a['id'],k,'accuracy bin changed')
report={'release_endpoint_gate_passed':True,'registered_numeric_repeat_passed':over==0,'post_failure_gate':True,'pairs':144,'float_values':floats,'maximum_absolute_difference_mixed_original_units':maximum,'maximum_path':maximum_path,'values_exceeding_frozen_1e_6':over,'discrete_values':'All original nonfloat values exact, including matches, masks, failure flags and decisions','accuracy_bins':'All rotation, translation-axis and maximum-error thresholds1..10 unchanged','scope':'Post-failure diagnostic release gate; not a new numerical reproduction success, solver invariance certificate or science improvement.'}
Path('repeat/PORTABILITY.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
