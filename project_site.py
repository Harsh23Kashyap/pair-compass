"""Project numerical source records into a bounded interactive geometry view."""
import json
from pathlib import Path

def projection():
 linux={c["id"]:c for split in ["calibration","heldout"] for c in json.loads(Path("cloud",split+".json").read_text())["cases"]}
 cases=[]
 for split in ['calibration','heldout']:
  for c in json.loads(Path('results',split+'.json').read_text())['cases']:
   indices=list(range(len(c['matches'])))
   if len(indices)>150:indices=[round(i*(len(indices)-1)/149) for i in range(150)]
   row={k:c[k] for k in ['id','scene','split','image_a','image_b','image_shapes','inlier_count','hull_fraction_a','hull_fraction_b','hull_a','hull_b','pose_error','failure','spatial_gate','count20_gate']}
   row['putative_matches']=len(c['matches']);row['shown_indices']=indices
   for key in ['points_a','points_b','inliers','sampson_estimated_px','sampson_pseudo_gt_px']:row[key]=[c[key][i] for i in indices] if c[key] else []
   row['matched_count_gate']=c['failure'] is None and c['inlier_count']>=41
   other=linux[c["id"]];row["linux"]={k:other[k] for k in ["inlier_count","pose_error","spatial_gate","count20_gate"]};row["linux"]["matched_count_gate"]=other["failure"] is None and other["inlier_count"]>=41
   cases.append(row)
 return {'cases':cases,'summary':json.loads(Path('results/summary.json').read_text()),'projection':'At most150 evenly index-spaced matches per pair; full statistics and hulls use all matches.'}
if __name__=='__main__':
 Path('site/study.json').write_text(json.dumps(projection(),separators=(',',':'))+'\n')
