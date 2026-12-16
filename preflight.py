import cv2,numpy as np,json
from pathlib import Path
from geometry import root_sift,mutual_matches,usac,pose_errors,hull_fraction,normalized
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
p=usac(77);params={n:getattr(p,n) for n in dir(p) if not n.startswith('_')};rng=np.random.default_rng(77);X=rng.uniform([-1,-1,4],[1,1,8],(100,3));theta=np.deg2rad(12);R=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]]);t=np.array([.4,.1,.05]);K=np.array([[800.,0,512],[0,800,384],[0,0,1]])
project=lambda X:(X[:,:2]/X[:,2,None])*800+[512,384]
a=project(X);b=project(X@R.T+t);F,mask=cv2.findFundamentalMat(a,b,p);assert F.shape==(3,3) and int(mask.sum())>=95
E=K.T@F@K;_,estimate,translation,_=cv2.recoverPose(E,normalized(a,K),normalized(b,K));errors=pose_errors(estimate,translation,R,t);assert errors['max_degrees']<.01,errors
assert pose_errors(R,-t,R,t)['max_degrees']<1e-5
square=np.array([[0,0],[10,0],[10,10],[0,10]],dtype=float);assert abs(hull_fraction(square,20,20)-.25)<1e-12;assert hull_fraction(square[:2],20,20)==0
D=np.eye(8,128,dtype=np.uint8)*100;assert np.array_equal(mutual_matches(D,D),np.column_stack([np.arange(8),np.arange(8)]));assert np.isfinite(root_sift(np.zeros((2,128)))).all()
report={'passed':True,'versions':{'opencv':cv2.__version__,'numpy':np.__version__},'synthetic_pose_errors':errors,'known_hull_fraction':.25,'identity_descriptor_matches':8,'translation_sign_invariance':True,'usac_parameters':params,'scope':'Synthetic geometry/API checks only, no real-image matching outcomes'}
Path('PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
