"""Frozen real-pair collector; human inspection of held-out outcomes comes last."""
import argparse,json,hashlib
from pathlib import Path
import cv2,numpy as np
from geometry import mutual_matches,usac,normalized,pose_errors,hull_fraction
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)

def sampson(F,a,b):
    x=np.column_stack([a,np.ones(len(a))]);y=np.column_stack([b,np.ones(len(b))]);fx=x@F.T;fty=y@F;n=np.sum(y*fx,axis=1)**2;den=fx[:,0]**2+fx[:,1]**2+fty[:,0]**2+fty[:,1]**2;return np.sqrt(n/np.maximum(den,1e-30))

def collect(split,out):
    manifest=json.loads(Path('data/PAIR_MANIFEST.json').read_text());ledger=json.loads(Path('data/FEATURE_LEDGER.json').read_text());hashes={x['id']:x['feature_sha256'] for x in ledger};cache={}
    for image in manifest['images']:
        p=Path('data/features')/(image['id']+'.npz');assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[image['id']];cache[image['id']]={k:v for k,v in np.load(p,allow_pickle=False).items()}
    out.mkdir(parents=True,exist_ok=True);cases=[]
    for pair in manifest['pairs']:
        if pair['split']!=split:continue
        a,b=cache[pair['image_a']],cache[pair['image_b']];matches=mutual_matches(a['descriptors'],b['descriptors']);p1=a['points'][matches[:,0]];p2=b['points'][matches[:,1]];Rgt=b['R']@a['R'].T;tgt=b['T']-Rgt@a['T'];skew=np.array([[0,-tgt[2],tgt[1]],[tgt[2],0,-tgt[0]],[-tgt[1],tgt[0],0]]);Fgt=np.linalg.inv(b['K']).T@skew@Rgt@np.linalg.inv(a['K'])
        row={**pair,'feature_counts':[len(a['points']),len(b['points'])],'image_shapes':[a['image_shape'].tolist(),b['image_shape'].tolist()],'matches':matches.tolist(),'points_a':p1.tolist(),'points_b':p2.tolist(),'F':None,'R':None,'t':None,'F_gt':Fgt.tolist(),'R_gt':Rgt.tolist(),'t_gt':tgt.tolist(),'inliers':[],'inlier_count':0,'hull_fraction_a':0.,'hull_fraction_b':0.,'hull_a':[],'hull_b':[],'pose_error':None,'cheirality_survivors':0,'failure':None,'sampson_estimated_px':[],'sampson_pseudo_gt_px':sampson(Fgt,p1,p2).tolist()}
        if len(matches)<8:row['failure']='Fewer than8putative matches'
        else:
            F,mask=cv2.findFundamentalMat(p1,p2,usac(pair['seed']))
            if F is None or F.shape!=(3,3) or not np.isfinite(F).all() or mask is None:row['failure']='Invalid fundamental matrix'
            else:
                F=F/np.linalg.norm(F);F=F if F.flat[np.argmax(np.abs(F))]>=0 else -F;inliers=mask.ravel().astype(bool);row['F']=F.tolist();row['inliers']=inliers.tolist();row['inlier_count']=int(inliers.sum());row['sampson_estimated_px']=sampson(F,p1,p2).tolist()
                for points,image,label in [(p1,a,'a'),(p2,b,'b')]:
                    support=points[inliers];height,width=map(int,image['image_shape']);row['hull_fraction_'+label]=hull_fraction(support,width,height) if width*height else 0.
                    if len(support)>=3:row['hull_'+label]=cv2.convexHull(support.astype(np.float32)).reshape(-1,2).tolist()
                if row['inlier_count']<8:row['failure']='Fewer than8F-inliers'
                else:
                    E=b['K'].T@F@a['K']
                    try:
                        count,R,t,_=cv2.recoverPose(E,normalized(p1[inliers],a['K']),normalized(p2[inliers],b['K']));row['cheirality_survivors']=int(count)
                        if count<5 or not np.isfinite(R).all() or not np.isfinite(t).all() or abs(np.linalg.det(R)-1)>1e-6:row['failure']='Insufficient finite proper cheirality solution'
                        else:
                            error=pose_errors(R,t,Rgt,tgt)
                            if error is None:row['failure']='Zero translation axis'
                            else:row['R']=R.tolist();row['t']=t.ravel().tolist();row['pose_error']=error
                    except cv2.error as e:row['failure']='recoverPose error: '+str(e).splitlines()[0]
        row['spatial_gate']=bool(row['failure'] is None and row['inlier_count']>=20 and min(row['hull_fraction_a'],row['hull_fraction_b'])>=.1);row['count20_gate']=bool(row['failure'] is None and row['inlier_count']>=20);cases.append(row);print('Collected',pair['id'],flush=True)
    (out/(split+'.json')).write_text(json.dumps({'split':split,'cases':cases},separators=(',',':'),allow_nan=False)+'\n');print('Collection terminal',split,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--split',choices=['calibration','heldout'],required=True);p.add_argument('--out',default='results');args=p.parse_args();collect(args.split,Path(args.out))
