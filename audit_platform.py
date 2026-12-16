"""Describe the preserved failed Linux run without retuning its solver or gates."""
import json
from pathlib import Path

def counts(cases):
 out={}
 for policy in ['matched_count','spatial']:
  accepted=[c for c in cases if (c['failure'] is None and c['inlier_count']>=41 if policy=='matched_count' else c['spatial_gate'])]
  out[policy]={'accepted':len(accepted),'correct':sum(c['pose_error']['max_degrees']<=10 for c in accepted),'wrong':sum(c['pose_error']['max_degrees']>10 for c in accepted)}
 return out

def audit():
 rows=[]
 for split in ['calibration','heldout']:
  original=json.loads(Path('results',split+'.json').read_text())['cases'];cloud=json.loads(Path('cloud',split+'.json').read_text())['cases']
  assert [c['id'] for c in original]==[c['id'] for c in cloud]
  changed_masks=changed_pose_bins=changed_spatial=changed_count=changed_matching=0;max_error_difference=0
  for a,b in zip(original,cloud):
   changed_matching+=a['matches']!=b['matches'];changed_masks+=a['inliers']!=b['inliers'];changed_spatial+=a['spatial_gate']!=b['spatial_gate'];changed_count+=(a['inlier_count']>=41)!=(b['inlier_count']>=41)
   if a['pose_error'] and b['pose_error']:
    ea=a['pose_error']['max_degrees'];eb=b['pose_error']['max_degrees'];max_error_difference=max(max_error_difference,abs(ea-eb));changed_pose_bins+=(ea<=10)!=(eb<=10)
   else:changed_pose_bins+=(a['pose_error'] is None)!=(b['pose_error'] is None)
  rows.append({'split':split,'pairs':len(original),'pairs_with_match_set_changes':changed_matching,'pairs_with_inlier_mask_changes':changed_masks,'pairs_with_10deg_label_changes':changed_pose_bins,'pairs_with_spatial_decision_changes':changed_spatial,'pairs_with_count41_decision_changes':changed_count,'maximum_pose_error_difference_degrees':max_error_difference,'local':counts(original),'linux':counts(cloud)})
 return {'registered_numerical_reproduction_passed':False,'post_failure_discrete_gate_passed':False,'source_failed_run':49831584665,'scope':'Post-hoc audit of first preserved Linux diagnostic; no rerun/tuning. Original macOS outcomes remain canonical and sealed.','splits':rows}
if __name__=='__main__':
 report=audit();Path('cloud/PLATFORM_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
