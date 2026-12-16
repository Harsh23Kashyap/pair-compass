"""Independent NN, quaternion, shoelace and policy oracle; no study/helper imports."""
from pathlib import Path
import argparse,json,hashlib,math
import numpy as np

def roots(d):
    x=d.astype(np.float32);return np.sqrt(x/np.maximum(x.sum(axis=1,keepdims=True),1e-12)).astype(np.float64)

def nn_two(a,b):
    bnorm=np.sum(b*b,axis=1);idx=[];ratios=[]
    for start in range(0,len(a),256):
        x=a[start:start+256];distance=np.maximum(np.sum(x*x,axis=1)[:,None]+bnorm[None,:]-2*x@b.T,0);first=np.argmin(distance,axis=1);d1=distance[np.arange(len(x)),first].copy();distance[np.arange(len(x)),first]=np.inf;second=np.argmin(distance,axis=1);d2=distance[np.arange(len(x)),second];idx.extend(first.tolist());ratios.extend((np.sqrt(d1)<.9*np.sqrt(d2)).tolist())
    return np.array(idx),np.array(ratios)

def hull(points):
    p=sorted(set(map(tuple,points)));cross=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    if len(p)<3:return 0.
    low=[];high=[]
    for x in p:
        while len(low)>=2 and cross(low[-2],low[-1],x)<=0:low.pop()
        low.append(x)
    for x in p[::-1]:
        while len(high)>=2 and cross(high[-2],high[-1],x)<=0:high.pop()
        high.append(x)
    q=low[:-1]+high[:-1];return abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[i][1]*q[(i+1)%len(q)][0] for i in range(len(q))))/2

def quaternion(R):
    r=np.array(R);K=np.array([[r[0,0]-r[1,1]-r[2,2],r[1,0]+r[0,1],r[2,0]+r[0,2],r[2,1]-r[1,2]],[r[1,0]+r[0,1],r[1,1]-r[0,0]-r[2,2],r[2,1]+r[1,2],r[0,2]-r[2,0]],[r[2,0]+r[0,2],r[2,1]+r[1,2],r[2,2]-r[0,0]-r[1,1],r[1,0]-r[0,1]],[r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1],np.trace(r)]])/3
    _,V=np.linalg.eigh(K);return V[:,-1]

def residual(F,a,b):
    x=np.c_[a,np.ones(len(a))];y=np.c_[b,np.ones(len(b))];fx=x@F.T;ft=y@F;return np.abs(np.einsum('ij,ij->i',y,fx))/np.sqrt(np.maximum(np.sum(fx[:,:2]**2,axis=1)+np.sum(ft[:,:2]**2,axis=1),1e-30))

def run(root):
    manifest=json.loads(Path('data/PAIR_MANIFEST.json').read_text());pairs={p['id']:p for p in manifest['pairs']};features={};roots_cache={}
    for row in json.loads(Path('data/FEATURE_LEDGER.json').read_text()):
        p=Path(row['feature_file']);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['feature_sha256'];f={k:v for k,v in np.load(p,allow_pickle=False).items()};features[row['id']]=f;roots_cache[row['id']]=roots(f['descriptors'])
    allcases=[];decisions=0;max_rotation=0.;max_hull=0.
    for split in ['calibration','heldout']:
        cases=json.loads((root/(split+'.json')).read_text())['cases'];assert len(cases)==(48 if split=='calibration' else 96)
        assert [c['id'] for c in cases]==[p['id'] for p in manifest['pairs'] if p['split']==split]
        for c in cases:
            p=pairs[c['id']];a,b=features[p['image_a']],features[p['image_b']];x,y=roots_cache[p['image_a']],roots_cache[p['image_b']];ab,ar=nn_two(x,y);ba,br=nn_two(y,x);expected=np.array([(i,int(j)) for i,j in enumerate(ab) if ar[i] and br[j] and ba[j]==i],dtype=int).reshape(-1,2);actual=np.array(c['matches'],dtype=int).reshape(-1,2);assert np.array_equal(expected,actual),c['id'];decisions+=len(x)+len(y)
            pa,pb=a['points'][actual[:,0]],b['points'][actual[:,1]];assert np.array_equal(pa,np.array(c['points_a']).reshape(-1,2)) and np.array_equal(pb,np.array(c['points_b']).reshape(-1,2))
            Rgt=b['R']@a['R'].T;tgt=b['T']-Rgt@a['T'];assert np.allclose(Rgt,c['R_gt'],atol=1e-12) and np.allclose(tgt,c['t_gt'],atol=1e-12)
            skew=np.array([[0,-tgt[2],tgt[1]],[tgt[2],0,-tgt[0]],[-tgt[1],tgt[0],0]]);Fgt=np.linalg.solve(b['K'].T,skew@Rgt)@np.linalg.inv(a['K']);assert np.allclose(residual(Fgt,pa,pb),c['sampson_pseudo_gt_px'],atol=1e-6,rtol=0)
            if c['F'] is not None:
                mask=np.array(c['inliers'],dtype=bool);assert len(mask)==len(actual) and int(mask.sum())==c['inlier_count'];F=np.array(c['F']);assert np.isfinite(F).all() and abs(np.linalg.det(F))<1e-6
                assert np.allclose(residual(F,pa,pb),c['sampson_estimated_px'],atol=1e-6,rtol=0)
                for points,f,label in [(pa,a,'a'),(pb,b,'b')]:
                    h,w=f['image_shape'];value=hull(points[mask])/(h*w);delta=abs(value-c['hull_fraction_'+label]);max_hull=max(max_hull,delta);assert delta<1e-8
            if c['pose_error'] is not None:
                q1,q2=quaternion(c['R']),quaternion(Rgt);rotation=math.degrees(2*math.acos(float(np.clip(abs(q1@q2),0,1))));t=np.array(c['t']);translation=math.degrees(math.acos(float(np.clip(abs(t@tgt)/(np.linalg.norm(t)*np.linalg.norm(tgt)),0,1))));delta=abs(rotation-c['pose_error']['rotation_degrees']);max_rotation=max(max_rotation,delta);assert delta<1e-6,(c['id'],delta);assert abs(translation-c['pose_error']['translation_axis_degrees'])<1e-6
                assert abs(max(rotation,translation)-c['pose_error']['max_degrees'])<1e-6 and c['failure'] is None and c['cheirality_survivors']>=5
            else:assert c['failure'] is not None
            assert c['spatial_gate']==bool(c['failure'] is None and c['inlier_count']>=20 and min(c['hull_fraction_a'],c['hull_fraction_b'])>=.1)
            assert c['count20_gate']==bool(c['failure'] is None and c['inlier_count']>=20)
            allcases.append(c)
    policy=json.loads(Path('POLICY.json').read_text());cal=allcases[:48];target=sum(c['spatial_gate'] for c in cal);maximum=max(c['inlier_count'] for c in cal);choices=[(abs(sum(c['failure'] is None and c['inlier_count']>=t for c in cal)-target),-t,t) for t in range(20,max(20,maximum)+2)];assert policy['matched_count_threshold']==min(choices)[2]
    report={'passed':True,'pairs':len(allcases),'input_feature_files':len(features),'nearest_neighbor_direction_decisions':decisions,'maximum_quaternion_rotation_difference_degrees':max_rotation,'maximum_hull_fraction_difference':max_hull,'independence':'No collector/helper imports. Float64 brute-force NN, eigen-quaternions, monotone-chain shoelace hull, source matrices and independent policy selection.'};(root/'VALIDATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');run(Path(p.parse_args().out))
