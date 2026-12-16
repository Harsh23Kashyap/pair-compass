"""Descriptive saved-pair results; no IID-pair/population confidence claims."""
from pathlib import Path
import argparse,json,math

def correct(c):return c['pose_error'] is not None and c['pose_error']['max_degrees']<=10

def metrics(cases,threshold):
    policies={'all_valid':lambda c:c['failure'] is None,'count20':lambda c:c['count20_gate'],'matched_count':lambda c:c['failure'] is None and c['inlier_count']>=threshold,'spatial':lambda c:c['spatial_gate']};result={}
    for name,accept in policies.items():
        chosen=[c for c in cases if accept(c)];ncorrect=sum(correct(c) for c in chosen);wrong=len(chosen)-ncorrect
        result[name]={'accepted':len(chosen),'correct_accepted':ncorrect,'wrong_accepted':wrong,'review':len(cases)-len(chosen),'coverage':len(chosen)/len(cases),'accepted_error_rate':wrong/len(chosen) if chosen else None}
    accuracies=[]
    for i in range(1,11):accuracies.append(sum(c['pose_error'] is not None and (c['pose_error']['max_degrees']<i if i<10 else c['pose_error']['max_degrees']<=i) for c in cases)/len(cases))
    return {'pairs':len(cases),'pose_failures':sum(c['failure'] is not None for c in cases),'AA1_to_10':accuracies,'mAA10':sum(accuracies)/10,'policies':result}

def analyse(root):
    policy=json.loads(Path('POLICY.json').read_text());threshold=policy['matched_count_threshold'];cal=json.loads((root/'calibration.json').read_text())['cases'];test=json.loads((root/'heldout.json').read_text())['cases'];assert len(cal)==48 and len(test)==96
    summary={'calibration':metrics(cal,threshold),'heldout':metrics(test,threshold),'by_scene':{scene:metrics([c for c in cal+test if c['scene']==scene],threshold) for scene in ['sacre_coeur','st_peters_square','reichstag']},'policy':policy,'limitations':['Single modern RootSIFT/USAC reference variant, not full original benchmark or neural-state-of-art reproduction.','144fixedprovider-eligiblePhotoTourismpairs; held-out means scenes disjoint from calibration, not a hidden challenge test set.','Pairs share images and onlytwoheldoutlandmarks; no population/IID-pair confidence interval or reliability certificate.','Camera poses are COLMAP pseudo-groundtruth; F-inliers and epipolar residuals are not verified physical matches.']}
    a=summary['heldout']['policies']['spatial'];b=summary['heldout']['policies']['matched_count'];wrong=a['wrong_accepted']-b['wrong_accepted'];loss=b['correct_accepted']-a['correct_accepted']
    summary['primary']={'wrong_accept_difference_spatial_minus_matched_count':wrong,'correct_accept_loss_matched_count_minus_spatial':loss,'maximum_allowed_correct_loss_for_pilot_usefulness':.05*len(test),'registered_pilot_usefulness_met':wrong<0 and loss<=.05*len(test),'scope':'Descriptive counts on fixed96heldoutpairs; coverage must be read alongside risk.'}
    joint={}
    for c in test:
        aa=c['spatial_gate'];bb=c['failure'] is None and c['inlier_count']>=threshold;k=('both' if aa and bb else 'spatial_only' if aa else 'count_only' if bb else 'neither')+('_correct' if correct(c) else '_wrong');joint[k]=joint.get(k,0)+1
    summary['heldout_joint']=joint;(root/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n');print(json.dumps({'primary':summary['primary'],'heldout':summary['heldout'],'joint':joint},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');analyse(Path(p.parse_args().out))
