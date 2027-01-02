const $=id=>document.getElementById(id),fmt=(x,n=2)=>Number(x).toFixed(n);let data,current,shown=0,timer=null;
const sceneNames={sacre_coeur:'Sacré-Cœur',st_peters_square:'St Peter’s Square',reichstag:'Reichstag'};
function stop(){clearInterval(timer);timer=null;if($('play'))$('play').textContent='Play once';}
function noteKey(){return 'pair-compass-v1:'+current.id;}
function bars(){const policies=data.summary.heldout.policies;const names={all_valid:'All valid poses',count20:'At least 20 inliers',matched_count:'At least 41 inliers',spatial:'Spatial support'};$('bars').innerHTML=Object.entries(policies).map(([k,p])=>`<div class="bar-row"><span>${names[k]}</span><div class="bar" role="img" aria-label="${names[k]}: ${p.correct_accepted} correct, ${p.wrong_accepted} wrong, ${p.review} review out of 96"><span class="good" style="width:${p.correct_accepted/96*100}%"></span><span class="wrong" style="width:${p.wrong_accepted/96*100}%"></span></div><span class="counts">${p.accepted}/96 accepted</span></div>`).join('');}
function filter(){stop();const scene=$('scene').value,slice=$('slice').value;const cases=data.cases.filter(c=>(scene==='all'||(scene==='heldout'?c.split==='heldout':c.scene===scene))&&(slice==='all'||(slice==='spatial-only'?c.spatial_gate&&!c.matched_count_gate:slice==='wrong'?c.pose_error?.max_degrees>10:slice==='spatial-error'?c.spatial_gate&&c.pose_error?.max_degrees>10:c.pose_error?.max_degrees<=10)));$('pair').innerHTML=cases.map(c=>`<option value="${c.id}">${sceneNames[c.scene]} · pair ${data.cases.indexOf(c)+1} · ${c.inlier_count} inliers</option>`).join('');$('empty').hidden=cases.length>0;$('case').hidden=!cases.length;if(cases.length)choose();else current=null;}
function choose(){stop();current=data.cases.find(c=>c.id===$('pair').value);shown=0;try{$('note').value=localStorage.getItem(noteKey())||'';$('note-status').textContent='Notes stay in this browser.';}catch{$('note').value='';$('note-status').textContent='Browser storage unavailable; use Export to keep this review.';}renderPair();renderMatch();}
function renderMatch(){
 const c=current,boxes=c.image_shapes.map(([h,w],i)=>{const scale=Math.min(410/w,300/h);return {x:i?550:40,y:60+(300-h*scale)/2,w:w*scale,h:h*scale,scale};});
 const point=(side,p)=>[boxes[side].x+p[0]*boxes[side].scale,boxes[side].y+p[1]*boxes[side].scale];let marks='';
 boxes.forEach((b,i)=>{marks+=`<rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" fill="#f8f4ec" stroke="#9c8a75"/>`;const hull=(i?c.hull_b:c.hull_a).map(p=>point(i,p).join(',')).join(' ');marks+=`<polygon points="${hull}" fill="${i?'#274ea1':'#946415'}" fill-opacity=".13" stroke="${i?'#274ea1':'#946415'}" stroke-width="1.5"/>`;});
 c.points_a.forEach((p,i)=>{const a=point(0,p),b=point(1,c.points_b[i]),active=i===shown,color=c.inliers[i]?'#7b2835':'#7d776c';marks+=`<line class="plot-line" x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${color}" opacity="${active?1:.10}" stroke-width="${active?2.5:.7}"/>`;if(active)for(const [x,y]of[a,b])marks+=`<circle cx="${x}" cy="${y}" r="5" fill="#274ea1" stroke="#f8f4ec" stroke-width="2"/>`;});
 $('geometry').innerHTML=`<title id="geometry-title">Measured correspondence geometry for ${sceneNames[c.scene]}</title><desc id="geometry-desc">Two released-image coordinate frames, with their actual aspect ratios. Polygons enclose all F-inliers. Lines show up to150 sampled putative correspondences, not photographs or reconstructed 3D geometry. The active correspondence is highlighted.</desc>${marks}`;
 $('frame-key').replaceChildren(...c.image_shapes.map(([height,width],i)=>{
   const item=document.createElement('div');
   const title=document.createElement('dt');
   const detail=document.createElement('dd');
   title.textContent=i?'Image B · right':'Image A · left';
   const fraction=i?c.hull_fraction_b:c.hull_fraction_a;
   detail.textContent=`${width} × ${height} px · hull covers ${fmt(fraction*100,1)}%`;
   item.append(title,detail);
   return item;
 }));
 $('match').max=Math.max(0,c.points_a.length-1);$('match').value=shown;$('match-label').textContent=`${shown+1} / ${c.points_a.length}`;
 const residual=c.sampson_estimated_px[shown],reference=c.sampson_pseudo_gt_px[shown];$('match-detail').textContent=`Source match ${c.shown_indices[shown]}: ${c.inliers[shown]?'F-inlier':'F-outlier'} by the estimator. Sampson distance: ${residual==null?'unavailable':fmt(residual,3)+' px'} under the estimated F; ${reference==null?'unavailable':fmt(reference,3)+' px'} under reference geometry. Neither label certifies a physical correspondence.`;
 $('match').setAttribute('aria-valuetext', `Match ${shown+1} of ${c.points_a.length}, ${c.inliers[shown]?'estimator inlier':'estimator outlier'}`);
}
function renderPair(){
 const c=current;
 $('case-title').textContent=`${sceneNames[c.scene]} / pair ${data.cases.indexOf(c)+1}`;
 const error=c.pose_error?.max_degrees;$('verdict').textContent=c.failure?'Pose failed':error>10?'Above 10° reference error':'Within 10° reference error';
 $('plot-caption').textContent=`${c.points_a.length} of ${c.putative_matches} putative matches shown by fixed evenly spaced indices. Polygons use every estimator inlier. Coordinates preserve released-image aspect ratios; no photos are displayed.`;
 $('metrics').innerHTML=[['F-inliers',c.inlier_count],['Pose error',error==null?'Unavailable':fmt(error)+'°'],['Minimum hull',fmt(Math.min(c.hull_fraction_a,c.hull_fraction_b)*100,1)+'%'],['Split',c.split==='heldout'?'Held out':'Calibration']].map(([a,b])=>`<div><span class="small">${a}</span><strong>${b}</strong></div>`).join('');
 $('platform-comparison').textContent=`Linux comparison for this same pair: ${c.linux.inlier_count} F-inliers, ${fmt(c.linux.pose_error.max_degrees)}° pose error; spatial ${c.linux.spatial_gate?'accepts':'reviews'}, count41 ${c.linux.matched_count_gate?'accepts':'reviews'}. The plot and main readout show macOS. This is a preserved platform diagnostic, not an independently sampled experiment.`;
 $('decisions').innerHTML=[['All valid poses',!c.failure],['At least 20 inliers',c.count20_gate],['At least 41 inliers',c.matched_count_gate],['Spatial support',c.spatial_gate]].map(([a,b])=>`<tr><td>${a}</td><td>${b?'Accept':'Review'}</td></tr>`).join('');
 $('matches').innerHTML=c.points_a.map((p,i)=>`<tr><td>${c.shown_indices[i]}</td><td>${p.map(x=>fmt(x,3)).join(', ')}</td><td>${c.points_b[i].map(x=>fmt(x,3)).join(', ')}</td><td>${c.inliers[i]?'Yes':'No'}</td><td>${c.sampson_estimated_px[i]==null?'Unavailable':fmt(c.sampson_estimated_px[i],4)}</td><td>${fmt(c.sampson_pseudo_gt_px[i],4)}</td></tr>`).join('');
}
function advance(){shown=Math.min(shown+1,current.points_a.length-1);renderMatch();if(shown===current.points_a.length-1)stop();}
function save(){try{localStorage.setItem(noteKey(),$('note').value);$('note-status').textContent='Saved on this browser.';}catch{$('note-status').textContent='Could not save in this browser. Export this review instead.';}}
function download(){const review={schema:'pair-compass-review-v1',pair:current.id,scene:current.scene,source_projection:'site/study.json',note:$('note').value,measurements:current,limitations:data.summary.limitations};const url=URL.createObjectURL(new Blob([JSON.stringify(review,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='pair-compass-'+current.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('note-status').textContent='Review export requested. It contains the pair ID and saved measurements.';}
document.addEventListener('change',e=>{if(['scene','slice'].includes(e.target.id))filter();if(e.target.id==='pair')choose();});
document.addEventListener('input',e=>{if(e.target.id==='match'){stop();shown=Number(e.target.value);renderMatch();}});
document.addEventListener('click',e=>{const id=e.target.closest('button')?.id;if(id==='retry')load();if(!current)return;if(id==='step'){stop();advance();}if(id==='play'){if(timer)stop();else if(matchMedia('(prefers-reduced-motion: reduce)').matches){advance();$('match-detail').textContent+=' Reduced motion: stepped without playback.';}else{if(shown===current.points_a.length-1)shown=0;$('play').textContent='Pause';timer=setInterval(advance,100);}}if(id==='save')save();if(id==='export')download();if(id==='clear'){try{localStorage.removeItem(noteKey());$('note').value='';$('note-status').textContent='Note cleared.';}catch{$('note-status').textContent='Browser storage unavailable.';}}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe($('desk'));
async function load(){$('loading').hidden=false;$('error').hidden=true;$('workspace').hidden=true;try{const response=await fetch('study.json');if(!response.ok)throw Error(response.status);data=await response.json();if(data.cases.length!==144)throw Error('Incomplete projection');bars();
 if(new URLSearchParams(location.search).get('examples')==='spatial-errors'){
  $('scene').value='heldout';
  $('slice').value='spatial-error';
 }
 $('workspace').hidden=false;filter();}catch{$('error').hidden=false;}finally{$('loading').hidden=true;}}
load();
