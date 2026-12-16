"""Explicit modern RootSIFT/USAC reference variant, not the original benchmark."""
import cv2,numpy as np,math

def root_sift(descriptors):
    d=np.asarray(descriptors,dtype=np.float32);return np.sqrt(d/np.maximum(d.sum(axis=1,keepdims=True),1e-12))

def mutual_matches(a,b):
    if len(a)<2 or len(b)<2:return np.empty((0,2),dtype=np.int32)
    bf=cv2.BFMatcher(cv2.NORM_L2);ab=bf.knnMatch(root_sift(a),root_sift(b),k=2);ba=bf.knnMatch(root_sift(b),root_sift(a),k=2)
    first={(x.queryIdx,x.trainIdx) for x,y in ab if x.distance<.9*y.distance};second={(x.trainIdx,x.queryIdx) for x,y in ba if x.distance<.9*y.distance}
    return np.array(sorted(first&second),dtype=np.int32).reshape(-1,2)

def usac(seed):
    p=cv2.UsacParams();p.confidence=.999999;p.maxIterations=20000;p.threshold=1.25;p.randomGeneratorState=int(seed);p.isParallel=False;p.sampler=cv2.SAMPLING_UNIFORM;p.score=cv2.SCORE_METHOD_MAGSAC;p.loMethod=cv2.LOCAL_OPTIM_SIGMA;p.loIterations=10;p.loSampleSize=14;p.neighborsSearch=cv2.NEIGH_GRID;p.final_polisher=cv2.COV_POLISHER;p.final_polisher_iterations=3;return p

def normalized(x,K):return (x-K[:2,2])/np.array([K[0,0],K[1,1]])

def pose_errors(R,t,Ra,ta):
    trace=(np.trace(R@Ra.T)-1)/2;rotation=math.degrees(math.acos(float(np.clip(trace,-1,1))));t=np.asarray(t).ravel();ta=np.asarray(ta).ravel();den=np.linalg.norm(t)*np.linalg.norm(ta)
    if den<1e-15:return None
    translation=math.degrees(math.acos(float(np.clip(abs(t@ta)/den,0,1))));return {'rotation_degrees':rotation,'translation_axis_degrees':translation,'max_degrees':max(rotation,translation)}

def hull_fraction(points,width,height):
    if len(points)<3:return 0.
    return float(cv2.contourArea(cv2.convexHull(np.asarray(points,dtype=np.float32))))/(width*height)
