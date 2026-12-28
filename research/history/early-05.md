# 早期研究与原料接入 · 6

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/JAXA单源-04/portable_cli.py

原文 SHA-256 433d5a10d4e27ea5bdc28fc963cdffa1b9b8b2944282884659ba98b153df9b2b

~~~~~python
"""AW3D30 离线累计升降计算，版本 1.3.0。"""
import argparse,hashlib,json,sys
from pathlib import Path
def entry():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('gpx',type=Path,help='原版轨迹文件')
 p.add_argument('--tiles',type=Path,help='原始 AW3D30 瓦片目录，文件名和校验值需与清单一致')
 opt=p.add_mutually_exclusive_group()
 opt.add_argument('--profile',type=Path,help='原线剖面 CSV，新文件')
 opt.add_argument('--check',action='store_true',help='对照平滑尺度及左右 3 米偏移')
 opt.add_argument('--blocks',type=Path,help='逐块复核 CSV，新文件，含尺度及偏移对照')
 args=p.parse_args()
 try:
  for file,expected in ASSET_MAP.items():
   if hashlib.sha256((Path(__file__).resolve().parent/file).read_bytes()).hexdigest()!=expected:raise ValueError('模型文件校验失败 '+file)
  import single,run4,review
  from lxml.etree import XMLSyntaxError
  if args.tiles:single.use_tiles(args.tiles)
  try:lines=single.segments(args.gpx)
  except XMLSyntaxError as e:raise ValueError('GPX 无法解析') from e
  if args.check or args.blocks:
   result,rows=review.review(lines)
   result['version']=run4.VERSION
   if args.blocks:review.export(args.blocks,rows)
  else:
   result,rows=run4.run(lines)
   if args.profile:review.export(args.profile,rows)
  print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
 except (ValueError,OSError,TypeError,KeyError) as e:p.error(str(e))
if __name__=='__main__':entry()
~~~~~

## 早期/JAXA单源-04/replay4.py

原文 SHA-256 317cb53916ad5b217983c7a3dad305ce3fc1f2d38beb6d64a0cebe46ebe81641

~~~~~python
from lab4 import *
from comparator import nsample,used
from study import *
from model4 import field,profile
from freeze import check
def replay():
 check('fit_lock.json');check('lock.json')
 co=np.load(W/'清单'/'coords.npz')
 results=[]
 for source in ['NASA','JAXA']:
  for r in rows:
   xy=co[r['index']];p=grid(xy,20);km=dist(xy)[-1]/1000
   info=dict(id=r['id'],key=r['index'],region=r['region'],family=r['family'],source=source,km=km)
   vals={str(span)+suffix:'' for span in ['base','40','80','120'] for suffix in ['up','down']}
   try:h,m=field(p,nsample,(0,0)) if source=='NASA' else field(p)
   except MissingData:
    results.append(dict(**info,status='NoData',missing_ring='',**vals));continue
   for span,y in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
    vals[span+'up'],vals[span+'down']=pair(y,tv(y))
   results.append(dict(**info,status='OK',missing_ring=m,**vals))
  print(source,len(results),flush=True)
 save('replay.csv',results);save('nasa_replay.csv',list(used.values()))
def historic():
 db={(r['id'],r['source']):r for r in read('replay.csv') if r['status']=='OK'}
 evidence=[];summary=[]
 for r in read(J/'full_routes.csv'):
  if r['role']!='未用于本次训练' or r['span']=='0':continue
  if not all((r['key'],s) in db for s in ['JAXA','NASA']):continue
  for s in ['JAXA','NASA']:
   v=db[r['key'],s]
   for m,k in [('base','base'),('main','80'),('matched',r['span'])]:
    up,down=[float(v[k+d])-float(r[d]) for d in ['up','down']]
    evidence.append(dict(id=r['key'],ref=r['source'],span=r['span'],source=s,method=m,up_error=up,down_error=down,worst=max(abs(up),abs(down))))
 for span in ['40','80','120']:
  for src in ['JAXA','NASA']:
   for m in ['base','main','matched']:
    a=[r for r in evidence if r['span']==span and r['source']==src and r['method']==m]
    summary.append(dict(span=span,source=src,method=m,n=len(a),error=np.mean([r['worst'] for r in a]),bias=np.mean([(r['up_error']+r['down_error'])/2 for r in a])))
 save('history.csv',evidence);save('history_summary.csv',summary)
if __name__=='__main__':replay();historic()
~~~~~

## 早期/JAXA单源-04/review.py

原文 SHA-256 7a2e81f5278e3ea26652d55a450b385f61ff434d05840b6731761209452d181f

~~~~~python
"""Single-source diagnostics. Report sensitivity, never an asserted error bound."""
import argparse,csv,json
import numpy as np
import run4 as r
from pathlib import Path
def offsets(p):
 sc=np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
 t=np.gradient(p,axis=0)*sc
 norm=np.column_stack([-t[:,1],t[:,0]])/np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-10)/sc
 norm[[0,-1]]=0
 return p+3*norm,p-3*norm
def calculate(p,length,source,version):
 if source not in ('JAXA','NASA'):raise ValueError('无效来源')
 if version not in (3,4):raise ValueError('无效版本')
 if source=='NASA':
  from comparator import nsample
  inputs=nsample,(0,0)
 else:inputs=r.sample,(-3,6)
 model=r if version==4 else r.V3
 h,missing=model.field(p,*inputs)
 return model.profile(h,length),missing
def block(y):
 d=np.diff(y);return np.stack([np.add.reduceat(np.maximum(0,d*s),np.arange(0,len(d),25)) for s in [1,-1]],axis=1)
def review(lines,source='JAXA',version=4):
 allrows=[];km=0.;gaps=[];log=[]
 for seg,xy in enumerate(lines):
  p=r.grid(xy,20);length=r.dist(xy)[-1]/1000
  ys,missing=calculate(p,length,source,version)
  parts={a:block(y) for a,y in zip(['s40','main','s120'],ys)}
  for name,pp in zip(['left','right'],offsets(p)):
   try:parts[name]=block(calculate(pp,length,source,version)[0][1])
   except r.MissingData:gaps.append(dict(segment=seg,side=name))
  err=parts['main'].sum(0)
  if abs(err[0]-err[1]-(ys[1][-1]-ys[1][0]))>1e-6:raise ValueError('分段净高差不符')
  log.append(dict(segment=seg,km=length,up=err[0],down=err[1],missing_neighbourhoods=missing))
  for i,values in enumerate(parts['main']):
   start=25*i;end=min(start+25,len(p)-1)
   j=(start+end)//2
   row=dict(segment=seg,start_km=km+length*start/(len(p)-1),end_km=km+length*end/(len(p)-1),lon=p[j,0],lat=p[j,1])
   for name in ['main','left','right','s40','s120']:
    row[name+'_up_m'],row[name+'_down_m']=parts[name][i] if name in parts else (None,None)
   row['shift_m']=float(max(np.max(abs(parts[k][i]-values)) for k in ['left','right'])) if len(parts)==5 else None
   allrows.append(row)
  km+=length
 if not allrows:raise ValueError('无有效路段')
 def total(name):
  if any(row[name+'_up_m'] is None for row in allrows):return None
  return {d+'_m':sum(row[name+'_'+d+'_m'] for row in allrows) for d in ['up','down']}
 totals={k:total(k) for k in ['main','left','right','s40','s120']}
 valid=[row for row in allrows if row['shift_m'] is not None]
 result=dict(source=source,round=version,km=km,totals=totals,segments=log,missing_sides=gaps,block_count=len(allrows),most_sensitive=sorted(valid,key=lambda row:-row['shift_m'])[:3])
 return result,allrows
def export(path,rows):
 with Path(path).open('x',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('gpx',type=Path);parser.add_argument('--csv',type=Path)
 parser.add_argument('--source',choices=['JAXA','NASA'],default='JAXA')
 parser.add_argument('--round',choices=[3,4],type=int,default=4)
 args=parser.parse_args()
 try:
  out,rows=review(r.segments(args.gpx),args.source,args.round)
  if args.csv:export(args.csv,rows)
  print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,OSError,r.ET.XMLSyntaxError) as exc:parser.error(str(exc))
~~~~~

## 早期/JAXA单源-04/run4.py

原文 SHA-256 b3037dad62a28af3e961900309c2f8a8ef7516629ce8cc2b3aa02dbf1102dc18

~~~~~python
"""Offline AW3D30 candidate, with a separate NASAdem validation mode."""
from model4 import *
import argparse,csv
VERSION='1.3.0'
def run(lines,mode='main',source='JAXA'):
 if mode not in ('main','baseline','40','120') or source not in ('JAXA','NASA'):raise ValueError('无效模式')
 if source=='NASA':
  from comparator import nsample
 result=[];log=[];km=up=down=0.
 for i,line in enumerate(lines):
  p=grid(line,20);length=dist(line)[-1]/1000
  h,missing=field(p,sample) if source=='JAXA' else field(p,nsample,(0,0))
  z=baseline(h,length) if mode=='baseline' else profile(h,length)[('40','main','120').index(mode)]
  steps=np.r_[0,np.diff(z)];u=np.maximum(0,steps).cumsum();d=np.maximum(0,-steps).cumsum()
  if abs(u[-1]-d[-1]-(h[0,-1]-h[0,0]))>1e-6 or not np.isfinite(z).all():raise ValueError('高程剖面不一致')
  for j,(lon,lat) in enumerate(p):
   result.append(dict(segment=i,km=km+length*j/(len(p)-1),lon=lon,lat=lat,dem_m=h[0,j],profile_m=z[j],up_m=up+u[j],down_m=down+d[j]))
  log.append(dict(segment=i,samples=len(z),missing_ring=missing,up_m=u[-1],down_m=d[-1],net_m=z[-1]-z[0]))
  up+=u[-1];down+=d[-1];km+=length
 return dict(version=VERSION,source=source,mode=mode,km=km,up_m=up,down_m=down,segments=log),result
def run_file(path,mode='main',source='JAXA'):return run(segments(path),mode,source)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('gpx',type=Path)
 ap.add_argument('--mode',choices=['main','baseline','40','120'],default='main')
 ap.add_argument('--csv',type=Path);ap.add_argument('--source',choices=['JAXA','NASA'],default='JAXA')
 args=ap.parse_args()
 try:
  r,p=run_file(args.gpx,args.mode,args.source)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(p[0]));w.writeheader();w.writerows(p)
  print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,OSError,TypeError,ET.XMLSyntaxError) as exc:ap.error(str(exc))
~~~~~

## 早期/JAXA单源-04/sample4.py

原文 SHA-256 9e68acc318fa9acbac93061a5a06e7d613171e2981395bd9e3082ea7f9321d56

~~~~~python
from lab4 import *
from scipy.spatial import cKDTree
from collections import defaultdict
def xyz(p):
 u,v=np.deg2rad(p.T)
 return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
def select():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for file in ['new_sections.npz','reserved.npz']:
  db0=np.load(P2/file);past.extend(db0[k] for k in db0.files)
 for f in ['new.npz','confirm.npz']:
  db1=np.load(P3/f);past.extend(db1[k] for k in db1.files)
 for f in [C/'holdout.npz',J/'holdout.npz', B/'holdout.npz', B/'spain.npz',B/'development.npz']:
  db=np.load(f);past.extend(db[k] for k in db.files if f.name!='development.npz' or k.endswith('_p'))
 past.extend(co[k] for k in ['168','169'])
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(425,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):

   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('holdout.csv',picks);np.savez('holdout.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/JAXA单源-04/score4.py

原文 SHA-256 e80e0d49909dfa80e854cb5e5d058e8f602598b908e46f6a5ed6fde7155922dc

~~~~~python
from ign4 import *
def score(refs,v):
 rows4=[];out=[];coverage=[];refs4=[]
 names={r['key']:r['event'] for r in read('holdout.csv')}
 names.update({'X'+r['key']:r['event'] for r in read('complete.csv')})
 for k,t in refs:
  group='whole' if k.startswith('X') else 'fresh'
  miss=int(sum(~np.isfinite(t)));allok=not miss
  good=np.isfinite(t)
  gaps=np.flatnonzero(np.diff(np.r_[False,~good,False])).reshape(-1,2)
  coverage.append(dict(group=group,key=k,event=names[k],n=len(t),missing=miss,intervals=' '.join(f'{i}-{j-1}' for i,j in gaps),complete=int(allok)))
  for span in [0,40,80,120]:
   n=span//10+1;z=smooth(t,'tri',n);up,down=pair(z,tv(z)) if allok else ('','')
   refs4.append(dict(group=group,key=k,span=span,up=up,down=down))
   if not span:continue
   for src in ['JAXA','NASA']:
    for m in range(5):
     name=src+'_'+k+'_'+str(m)
     if name not in v:continue
     y=v[name];u,d=pair(y,tv(y));r=measure(t,y,n)
     eligible=(r['valid']>=.9*r['n'] if group=='fresh' else allok)
     rows4.append(dict(group=group,key=k,event=names[k],source=src,model=m,span=span,up=u,down=d,ref_up=up,ref_down=down,eligible=int(eligible),**r))
 for g in ['fresh','whole']:
  for span in [40,80,120]:
   usable=[r for r in rows4 if r['group']==g and r['span']==span and r['eligible']]
   keys=set.intersection(*[{r['key'] for r in usable if r['source']==s} for s in ['JAXA','NASA']])
   if not keys:continue
   for src in ['JAXA','NASA']:
    def pick(m):return sorted([r for r in usable if r['source']==src and r['model']==m and r['key'] in keys],key=lambda a:a['key'])
    def err(m):return np.array([r['mae'] for r in pick(m)])
    b=err(0);prev=err(3)
    idx=np.random.default_rng(243).integers(len(keys),size=(10000,len(keys)))
    for m in range(5):
     q=pick(m);e=err(m);full=[r for r in q if np.isfinite(r['route'])]
     lo,hi=np.percentile((e-b)[idx].mean(1),[2.5,97.5]);l3,h3=np.percentile((e-prev)[idx].mean(1),[2.5,97.5])
     hit={f:sum(r[f] for r in full) for f in ['true','predicted','hits','short','short_hits']}
     out.append(dict(group=g,span=span,source=src,model=m,n=len(e),mae=e.mean(),gain=100*(1-e.mean()/b.mean()),wins=sum(e<b),low=lo,high=hi,vs3low=l3,vs3high=h3,full=len(full),route=np.mean([r['route'] for r in full]) if full else '',**hit,f1=2*hit['hits']/max(1,hit['true']+hit['predicted'])))
 return rows4,out,coverage,refs4
if __name__=='__main__':
 results=score(ref(),np.load('predictions.npz'))
 for f,a in zip(['scores.csv','summary.csv','reference_status.csv','reference.csv'],results):save(f,a)
 for r in results[1]:
  if r['span']==80 or (r['source']=='JAXA' and r['model']==4):
   print(*[round(v,3) if not isinstance(v,str) else v for v in r.values()])
 print([(r['key'],r['missing']) for r in results[2] if r['missing']])
~~~~~

## 早期/JAXA单源-04/screen4.py

原文 SHA-256 9774943cd566402c4cf71895d314903515cbb9df479b88391faa974bf0f5ce58

~~~~~python
from lab4 import *
from model4 import basis,mix
from itertools import product
from collections import defaultdict
def run():
 db=np.load('validated.npz');nets=load('nets.json');scores=defaultdict(list)
 cases=[]
 for r in read('data.csv'):
  if r['train']=='1':continue
  k=r['key'];km=float(r['km']);h=db[k];z=db[k+'_z']
  u=basis(h,km,nets);ref=smooth(z,'tri',9)
  cases.append((k,km,h,u,ref))
  target=parts(ref,50)
  def test(p,y):
   d=parts(y)-target;e=abs(d).max(1)
   scores[p].append([km,np.nanmean(e),max(abs(d.sum(0))),np.sum(d.mean(1)),r['group'] in ['third','FR']])
  test('base',u[0]);test('prev',u[1])
  for p in product([0.,.25,.5,.75,1.],[-.25,0.,.2,.4,.6],[-.35,-.2,-.1,0.,.1]):
   test(p,mix(h,u,*p))
 out=[]
 for p,v in scores.items():
  km,e,t,b,f=np.array(v).T;m=km>=40
  r=dict(params=p,mae=e.mean(),fr=e[f==1].mean(),full=np.nanmean(t),long=np.nanmean(t[m]),bias=np.nanmean(b[m]))
  r['score']=r['mae']+.004*r['full']+.001*r['long']+.0008*abs(r['bias'])
  out.append(r)
 out.sort(key=lambda x:x['score']);save('grid.csv',out)
 shortlist=[r for r in out if isinstance(r['params'],str)]+[r for r in out if not isinstance(r['params'],str)][:16]
 for r in shortlist:
  q=r['params']
  vals=[]
  for k,km,h,u,ref in cases:
   y=u[0] if q=='base' else u[1] if q=='prev' else mix(h,u,*q)
   vals.append(matches(ref,y))
  for key in vals[0]:r[key]=sum(v[key] for v in vals)
  r['f1']=2*r['hits']/(r['true']+r['predicted'])
  r['objective']=r['score']-.5*r['f1']-.25*r['short_hits']/r['short']
 shortlist.sort(key=lambda r:r['objective'])
 save('selection.csv',shortlist)
 for r in shortlist[:6]+[r for r in shortlist if type(r['params'])==str]:print(r['params'],*[round(float(r[k]),4) for k in ['mae','fr','full','long','bias','hits','short_hits','f1','objective']])
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/stable4.py

原文 SHA-256 d4581c00e9a426462121fc3c26c098def4a1e0a320dc44285413e665f2b6af5f

~~~~~python
from lab4 import *
from model4 import field,profile
from concurrent.futures import ProcessPoolExecutor
def cases(xy):
 p=grid(xy,20)
 def normal(sc):
  t=np.gradient(p,axis=0)*sc
  return np.column_stack([-t[:,1],t[:,0]])/np.maximum(1e-9,np.linalg.norm(t,axis=1)[:,None])/sc
 n=normal(np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195)
 w=normal(np.array([np.cos(np.deg2rad(p[:,1].mean())),1])*111195)
 return [p]+[grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+w*(3*np.sin(dist(p)*2*np.pi/300))[:,None]]+[grid(grid(xy,i),20) for i in (10,20)]
def chunk(n):
 co=np.load(W/'清单'/'coords.npz');out=[]
 for r in rows[n::3]:
  xy=co[r['index']];p=cases(xy)
  lengths=[dist(xy)[-1]/1000]*4+[dist(u)[-1]/1000 for u in p[4:7]]+[dist(grid(xy,i))[-1]/1000 for i in (10,20)]
  h=(field(u)[0] for u in p)
  for j,(v,km) in enumerate(zip(h,lengths)):
   a=baseline(v,km);u,b,c=profile(v,km)
   q=np.array([pair(y,tv(y)) for y in [a,b]])
   if j==0:
    ref=q;rev=profile(v[:,::-1],km)[1]
    assert max(abs(rev[::-1]-b))<1e-5
   w=estimate_profile(v[0],km)['weights']
   assert abs(tv(b)-q[1].sum())<1e-5 and max(abs(b[[0,-1]]-v[0,[0,-1]]))<1e-6
   out.append(dict(id=r['id'],case=j,up40=pair(u,tv(u))[0],up120=pair(c,tv(c))[0],up=q[1,0],down=q[1,1],baseline=q[0,0],drift=max(abs(q[1]-ref[1])),old_drift=max(abs(q[0]-ref[0])),w7=w[0],w21=w[2]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:out=[r for a in ex.map(chunk,range(3)) for r in a]
 assert len(out)==4932
 save('stress.csv',out);log=[]
 for name in ['old_drift','drift']:
  for label,cols in [('phase',[1,2,3]),('lateral',[4,5,6]),('density',[7,8])]:
   z=np.array([r[name] for r in out]).reshape(548,9)[:,cols].max(1)
   log.append(dict(method=name,scenario=label,p90=np.percentile(z,90),maximum=max(z),worst=out[np.argmax(z)*9]['id']))
 save('sensitivity.csv',log)
~~~~~

## 早期/JAXA单源-04/standalone_test.py

原文 SHA-256 bb7152aab361ae9c0a6716369f287960adf593f74d720895f9800433edf59273

~~~~~python
"""Read official GPX on the calculation kit path without entering a research module."""
from pathlib import Path as P
import sys,os,csv,hashlib,json
from concurrent.futures import ProcessPoolExecutor
home=P(__file__).resolve().parent
root=home.parents[1] if home.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(home/'JAXA'))
import single,run4
import numpy as np
def read(f):
 with P(f).open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def job(records):
 if home.parent.name!='高程研究':single.use_tiles(root/'高程研究/aw3d30-v3.2')
 assert P(single.__file__).resolve().parent==home/'JAXA'
 out=[]
 for v,q in records:
  path=root/v['文件'];assert hashlib.sha256(path.read_bytes()).hexdigest()==v['sha256']
  try:
   a,_=run4.run_file(path)
   e=max(abs(float(q['80'+k])-a[k+'_m']) for k in ['up','down'])
   out.append(dict(id=q['id'],status='OK',km=a['km'],up=a['up_m'],down=a['down_m'],difference=e))
  except Exception as exc:
   out.append(dict(id=q['id'],status=str(exc),km='',up='',down='',difference=''))
 assert not {'comparator','study','requests','lab4','lab'}&set(sys.modules)
 return out
def run():
 idx={r['编号']:r for r in read(root/'index.csv')}
 cases=[(idx[r['id']],r) for r in read(home/'replay.csv') if r['source']=='JAXA']
 with ProcessPoolExecutor(3) as ex:out=[r for block in ex.map(job,[cases[i::3] for i in range(3)]) for r in block]
 bad=[r for r in out if r['status']!='OK' or r['difference']>1e-5]
 print('actual GPX',len(out),'failed or different',len(bad),bad[:3])
 with open('standalone.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/summarize4.py

原文 SHA-256 a9964303db68710e0e4ed5ecf8da79bece7aabd9369e19a79eb4c88e57ccfb93

~~~~~python
from lab4 import *
def run():
 src=read('scores.csv');out=[]
 for group in ['fresh','whole']:
  q=[r for r in src if r['group']==group and r['span']=='80' and r['eligible']=='1']
  for s in ['JAXA','NASA']:
   def subset(m):return sorted([r for r in q if r['source']==s and int(r['model'])==m],key=lambda r:r['key'])
   base=np.array([float(r['mae']) for r in subset(0)])
   idx=np.random.default_rng(243).integers(len(base),size=(10000,len(base)))
   for m in range(5):
    a=subset(m);v=np.array([float(r['mae']) for r in a]);r=np.mean([float(t['route']) for t in a])
    lo,hi=np.percentile(100*(1-v[idx].mean(1)/base[idx].mean(1)),[2.5,97.5])
    out.append(dict(样本='新路段' if group=='fresh' else '整程',数据源=s,模型=['第十轮基线','单源一','单源二','单源三','单源四'][m],数量=len(a),分块平均误差=v.mean(),改善百分比=100*(1-v.mean()/base.mean()),改善下界百分比=lo,改善上界百分比=hi,全段平均误差=r,短峰谷命中=sum(int(t['short_hits']) for t in a),短峰谷参考=sum(int(t['short']) for t in a)))
    if m==4:print(group,s,lo,hi)
 save('四轮同批对照.csv',out)
 by=[]
 for k in sorted(set(t['key'] for t in src)):
  q=[r for r in src if r['key']==k and r['span']=='80' and r['model']=='4']
  a=q[0];item=dict(编号=k,赛事=a['event'],类别='全程' if k.startswith('X') else '新段',计分='是' if int(a['eligible']) else '缺测排除',参考升=a['ref_up'],参考降=a['ref_down'])
  for r in q:
   for n,label in [('up','升'),('down','降'),('mae','分块平均误差'),('route','全段误差')]:
    item[r['source']+label]=r[n] if int(r['eligible']) or n in ['up','down'] else ''
  by.append(item)
 save('两源实测对照.csv',by)
 print('largest GPX diff',max(float(r['difference']) for r in read('standalone.csv')))
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/test4.py

原文 SHA-256 0b0ed686a2725e6f7316f3e2876fdf9727a4f496dabf45016fa1cfa0d96feb7c

~~~~~python
import unittest,sys
from unittest.mock import patch
import run4 as j
from single import np,ROOT,HOME
class Tests(unittest.TestCase):
 def setUp(self):
  self.xy=np.column_stack([np.linspace(0,.12,300),np.zeros(300)])
 def test_flat_and_monotone(self):
  for speed in [0,200,-200,2000]:
   with patch('run4.sample',side_effect=lambda p:speed*p[:,0]-40):
    r,pts=j.run([self.xy,self.xy])
    self.assertAlmostEqual(r['up_m']+r['down_m'],.24*abs(speed),places=5)
 def test_reverse(self):
  with patch('run4.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   r,a=j.run([self.xy]);q,b=j.run([self.xy[::-1]])
   self.assertAlmostEqual(r['up_m'],q['down_m'],places=6)
   np.testing.assert_allclose([u['profile_m'] for u in a],[u['profile_m'] for u in b[::-1]],rtol=0,atol=1.e-5)
 def test_missing(self):
  with patch('run4.sample',side_effect=lambda p:np.full(len(p),np.nan)):
   with self.assertRaises(j.MissingData):j.run([self.xy])
  with patch('run4.sample',side_effect=lambda p:np.where(abs(p[:,1])<.00008,5,np.nan)):
   r,_=j.run([self.xy])
   self.assertGreater(r['segments'][0]['missing_ring'],0)
 def test_gpx(self):
  def result(h):
   doc=j.ET.fromstring(('<gpx><trk><trkseg>'+''.join(f'<trkpt lat="0" lon="{i/500}"><ele>{i*h}</ele></trkpt>' for i in range(30))+'</trkseg></trk></gpx>').encode())
   with patch.object(j.ET,'parse',return_value=doc),patch('run4.sample',side_effect=lambda p:np.sin(320*p[:,0])):
    return j.run_file('unused')
  self.assertEqual(result(123),result(-50))
 def test_only_jaxa(self):
  self.assertTrue(all('aw3d30-v3.2' in m['file'] for m in j.manifest.values()))
  self.assertEqual([len(m['mu']) for m in j.settings()[0]],[163]*3)
  self.assertFalse(any(k in sys.modules for k in ('elevation','elevation11','phase','engine3','requests')))
  r,p=j.run_file(ROOT/'官方原版'/'mount-yun_100k-2026.gpx')
  self.assertEqual(r['source'],'JAXA')
  self.assertAlmostEqual(r['up_m'],4515.118321,places=4)
 def test_short(self):
  with patch('run4.sample',side_effect=lambda p:p[:,0]*130):
   a,_=j.run([self.xy[:2]]);b,_=j.run([self.xy[:2]],'baseline')
   self.assertEqual(a['up_m'],b['up_m'])

 def test_independent(self):
  gpx=ROOT/'官方原版'/'mount-yun_100k-2026.gpx'
  with patch('single.tile',side_effect=AssertionError):
   r,p=j.run_file(gpx,source='NASA')
   self.assertAlmostEqual(r['up_m'],4615.532126,places=4)
  with patch('comparator.ntile',side_effect=AssertionError):
   r,p=j.run_file(gpx)
   self.assertAlmostEqual(r['up_m'],4515.118321,places=4)
 def test_scales(self):
  with patch('run4.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   vals=[]
   for m in ['40','main','120']:
    r,a=j.run([self.xy],m);q,b=j.run([self.xy[::-1]],m)
    self.assertAlmostEqual(q['down_m'],r['up_m'],places=5)
    vals.append(r['up_m'])
   self.assertTrue(all(np.diff(vals)<=1e-6))
 def test_gaps(self):
  with patch('run4.sample',side_effect=lambda p:p[:,0]*200):
   r,_=j.run([self.xy,self.xy+[1,0]])
   self.assertAlmostEqual(r['up_m'],48,places=5)
 def test_node_registration(self):
  import comparator as c
  a=np.zeros((3601,3601),dtype='int16');a[3600,0]=20;a[3599,1]=12
  with patch.object(c,'ntile',return_value=(a,-32768)):
   np.testing.assert_allclose(c.nsample(np.array([[0,0],[.5,.5],[1,1]])/3600),[20,8,12])
if __name__=='__main__':unittest.main()
~~~~~

## 早期/JAXA单源-04/test_review.py

原文 SHA-256 8f1310a506d55fbeb077c8a9c670dfef96f6716d257246e5eda2cf8d0c2c8b63

~~~~~python
import unittest
from unittest.mock import patch
import tempfile
import review as d
import numpy as np
from pathlib import Path
r=d.r
class Review(unittest.TestCase):
 def test_source(self):
  xy=r.segments(r.ROOT/'官方原版'/'mount-yun_100k-2026.gpx')
  for s in ['JAXA','NASA']:
   with patch('comparator.ntile' if s=='JAXA' else 'single.tile',side_effect=AssertionError):
    a,q=d.review(xy,s)
    b,_=r.run(xy,source=s)
    for axis in ['up_m','down_m']:
     self.assertAlmostEqual(a['totals']['main'][axis],b[axis],places=6)
     self.assertAlmostEqual(sum(t['main_'+axis] for t in q),b[axis],places=6)
    self.assertAlmostEqual(q[-1]['end_km'],b['km'],places=6)
    self.assertEqual(a['missing_sides'],[])
    self.assertEqual(a['most_sensitive'][0]['shift_m'],max(row['shift_m'] for row in q))
 def test_reverse(self):
  x=np.column_stack([np.linspace(0,.03,100),np.zeros(100)])
  with patch.object(r,'sample',side_effect=lambda p:np.cos(260*p[:,0])*21+500*p[:,1]+1000*p[:,0]):
   for model in [3,4]:
    a,v=d.review([x,x+[1,0]],version=model)
    b,_=d.review([(x+[1,0])[::-1],x[::-1]],version=model)
    self.assertEqual(len(a['segments']),2)
    for m,n in [('left','right'),('right','left'),('main','main')]:
     self.assertAlmostEqual(a['totals'][m]['up_m'],b['totals'][n]['down_m'],places=5)
    self.assertAlmostEqual(sum(g['up'] for g in a['segments']),a['totals']['main']['up_m'],places=6)
 def test_nodata(self):
  x=np.column_stack([np.linspace(0,.04,101),np.zeros(101)])
  sim=([np.linspace(0,5,10)]*3,0)
  with patch.object(d,'calculate',side_effect=[sim,r.MissingData(),sim]):
   a,v=d.review([x]);self.assertEqual(a['totals']['left'],None);self.assertEqual(a['most_sensitive'],[])
   self.assertEqual(a['totals']['main']['up_m'],5)
  with patch.object(d,'calculate',side_effect=r.MissingData()):
   with self.assertRaises(r.MissingData):d.review([x])
 def test_csv(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'test.csv';d.export(p,[dict(x=3)])
   with self.assertRaises(FileExistsError):d.export(p,[dict(x=4)])
   self.assertTrue('3' in p.read_text(encoding='utf-8-sig'))
if __name__=='__main__':unittest.main()
~~~~~

## 早期/JAXA单源-04/verify4.py

原文 SHA-256 5b217ad2d27ccad33e4584ad7bab8f1b2c69730149327a7011aa67621009ab72

~~~~~python
from score4 import *
from audit4 import audit,joined
def verify4():
 os.chdir(WORK)
 if P('manifest.json').exists():
  for k,d in load('manifest.json').items():assert sha(k)==d,k
 oldcheck();check('fit_lock.json');check('lock.json')
 assert load('fit_lock.json')['utc']<=load('lock.json')['utc']
 from sample4 import xyz,cKDTree
 assert len({r['event'] for r in read('holdout.csv')})==22
 assert min(float(r['nearest_prev']) for r in read('holdout.csv'))>=150
 past=cKDTree(xyz(np.vstack([p for k,p in lines()])))
 trees=[]
 for k,p in routes():
  q=xyz(p)
  if not k.startswith('X'):assert past.query(q)[0].min()>=150
  assert all(t.query(q)[0].min()>=150 for t in trees)
  trees.append(cKDTree(q))
 db=np.load('validated.npz')
 for r in read('data.csv'):
  k=r['key'];z=db[k+'_z']
  assert np.isfinite(db[k]).all() and np.nanmin(z)>-500 and np.nanmax(z)<7000
  if k=='thirdL273':assert np.isnan(z).sum()==22 and r['train']=='0'
 actual,log=predictions();v=np.load('predictions.npz')
 assert len(actual)==280 and set(v.files)==set(actual)
 for k,y in actual.items():np.testing.assert_allclose(v[k],y,rtol=0,atol=1e-6)
 def same(name,records):
  old=read(name);assert len(old)==len(records),name
  for row,t in zip(old,records):
   for k,u in t.items():
    if row[k]!=str(u):assert np.isclose(float(row[k]),float(u),equal_nan=True,atol=1e-6,rtol=0),(name,k,row[k],u)
 for name,records in zip(['scores.csv','summary.csv','reference_status.csv','reference.csv'],score(ref(),v)):same(name,records)
 same('全程核查.csv',audit());same('主样本两源.csv',joined())
 gaps={r['key'] for r in read('reference_status.csv') if int(r['missing'])}
 for r in read('reference.csv'):
  if r['key'] in gaps:assert r['up']==r['down']==''
 s=read('stress.csv');q=read('replay.csv')
 assert len(s)==4932 and len(q)==1096 and all(r['status']=='OK' for r in q)
 t={r['id']:r for r in q if r['source']=='JAXA'}
 for r in s[::9]:
  assert r['case']=='0' and max(abs(float(r[d])-float(t[r['id']]['80'+d])) for d in ['up','down'])<1e-5
 for r in read('nasa_replay.csv'):assert sha(ROOT/r['path'])==r['sha256']
 print('PASS 280 profiles, 840 scores, 1096 replays, 4932 perturbation rows. Incomplete:',sorted(gaps))
if __name__=='__main__':verify4()
~~~~~

## 早期/JAXA单源-05/adapt5.py

原文 SHA-256 eb7a6bda8469c1465255de924800f2eca557f56300b87f5c9e01a03656493d79

~~~~~python
"""Research only. Single-source local relief calibration."""
import os,sys
from pathlib import Path
HERE5=Path(__file__).resolve().parent
W5=HERE5.parent if HERE5.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(W5/'JAXA单源-04'))
from lab4 import *
import model4
from scipy.optimize import minimize
def context5(h,y,a):
 g=h[13:38].reshape(5,5,-1)
 d=np.vstack([np.diff(g,axis=i).reshape(20,-1) for i in (0,1)])
 t=np.vstack([np.diff(g,n=2,axis=i).reshape(15,-1) for i in (0,1)])
 p=h[0]
 f=[np.abs(np.gradient(q)) for q in [p,y,blur(y,4),blur(y,14),a]]
 f.extend([np.abs(q-blur(q,2)) for q in (p,y,a)])
 f.extend([np.abs(y-a),np.abs(p-y),np.std(g,axis=(0,1)),np.std(t,axis=0),np.max(abs(d),axis=0),np.mean(abs(d),axis=0),np.mean(abs(t),axis=0)/(1+np.mean(abs(d),axis=0)),np.abs(p-g.mean((0,1)))])
 return np.stack([np.log1p(blur(x,s)) for s in [8,40] for x in f],axis=1)
def prepare(h,km):
 y=model4.profile(h,km)[1]
 a=baseline(h,km)
 u=y-smooth(y,'tri',7)
 u[[0,-1]]=0
 return y,u,context5(h,y,a)
def adjust(h,basis,model):
 y,u,x=basis
 if len(y)<=51:return y
 z=np.clip((x-model['mu'])/model['sd'],-4,4)
 f=np.tanh(z@model['coef'][:-1]+model['coef'][-1])
 t=y+model['weight']*u*f
 out=restore(h[0],t,min(tv(h[0]),tv(t)))
 assert np.isfinite(out).all() and tv(out)<=tv(h[0])+1e-5 and max(abs(out[[0,-1]]-y[[0,-1]]))<1.e-6
 return out
def cases(train):
 data=np.load(W5/'JAXA单源-04'/'validated.npz')
 for r in read(W5/'JAXA单源-04'/'data.csv'):
  if int(r['train'])!=train:continue
  k=r['key'];h=data[k]
  yield k,h,prepare(h,float(r['km'])),data[k+'_z']
def design5():
 X=[];raw=[];detail=[];intervals=[];offset=0
 for k,h,(y,u,x),z in cases(1):
  ref=smooth(z,'tri',9)
  n=len(y);bad=np.r_[0,np.cumsum(~np.isfinite(ref))];vt=np.r_[0,np.cumsum(abs(np.diff(np.nan_to_num(ref))))]
  for size,scale in [(25,1.),(250,.45),(n-1,.18)]:
   i=np.arange(0,n-1,size);j=np.minimum(n-1,i+size)
   ok=(bad[2*j+1]==bad[2*i]);i=i[ok];j=j[ok]
   if not len(i):continue
   weight=scale/len(i)/np.sqrt(np.maximum(1.,(j-i)/25))
   intervals.extend(zip(i+offset,j+offset,ref[2*j]-ref[2*i],vt[2*j]-vt[2*i],weight))
  X.append(x);raw.append(y);detail.append(u);offset+=n
 x=np.vstack(X);sd=x.std(0)+.001;mu=x.mean(0)
 x=np.column_stack([np.clip((x-mu)/sd,-4,4),np.ones(len(x))])
 return x,np.hstack(raw),np.hstack(detail),np.array(intervals).T,mu,sd
def fit5(data,penalty):
 x,y,u,ps,mu,sd=data
 i,j=ps[:2].astype(int);net,total,w=ps[2:]
 w=w/w.sum();n=len(y)
 def loss(b):
  a=np.tanh(x@b);z=y+u*a
  dz=np.diff(z);tv0=np.r_[0,np.cumsum(abs(dz))]
  de=z[j]-z[i]-net;dv=tv0[j]-tv0[i]-total
  ne=np.hypot(de,1.5);nv=np.hypot(dv,2.0)
  def grad(g):return np.bincount(j,g,minlength=n)-np.bincount(i,g,minlength=n)
  v=grad(w*dv/nv)
  # The interval start and end always belong to the same route.
  d=-np.cumsum(v)[:-1]*np.sign(dz)
  g=grad(w*de/ne)+np.r_[0,d]-np.r_[d,0]
  f=w@(ne+nv)+penalty*(b@b)+.1*np.mean((u*a)**2)
  return f,x.T@((g+.2*u*a/n)*u*(1-a*a))+2*penalty*b
 b=np.zeros(x.shape[1]);delta=np.random.default_rng(13).normal(size=len(b));eps=1e-7
 assert abs((loss(b+eps*delta)[0]-loss(b-eps*delta)[0])/(2*eps)-loss(b)[1]@delta)<.001
 res=minimize(loss,b,jac=True,method='L-BFGS-B',options={'maxiter':150})
 print('fit',penalty,res.nit,res.fun,res.success,flush=True)
 return dict(mu=mu.tolist(),sd=sd.tolist(),coef=res.x.tolist(),penalty=penalty)
def train5():
 os.chdir(HERE5)
 assert not Path('frozen5.json').exists()
 for p,d in load(W5/'JAXA单源-04'/'manifest.json').items():assert sha(W5/'JAXA单源-04'/p)==d
 data=design5();candidates=[None]
 for pen in (.2,1.):
  fit=fit5(data,pen)
  candidates.extend(dict(**fit,weight=w) for w in [.5,1.])
 logs=[]
 for k,h,b,z in cases(0):
  for m,model in enumerate(candidates):
   a=b[0] if m==0 else adjust(h,b,model)
   if m:np.testing.assert_allclose(adjust(h[:,::-1],[q[::-1] for q in b],model)[::-1],a,rtol=0,atol=1e-6)
   logs.append(dict(key=k,model=m,**measure(z,a)))
 save('dev5.csv',logs)
 out=[]
 for m in range(5):
  rows0=[r for r in logs if r['model']==m]
  mae=np.mean([r['mae'] for r in rows0]);total=np.nanmean([r['route'] for r in rows0])
  def count(a):return sum(r[a] for r in rows0)
  f1=2*count('hits')/(count('true')+count('predicted'));hits=count('short_hits')
  if not m:base=(mae,total,f1,hits)
  ok=bool(mae<=base[0] and total<=base[1] and f1>=base[2] and hits>=base[3])
  out.append(dict(model=m,mae=mae,total=total,f1=f1,hits=hits,objective=mae+.01*total,passed=ok))
  print(out[-1])
 save('choice5.csv',out)
 r=min(out[1:],key=lambda a:(not a['passed'],a['objective']))
 dump('frozen5.json',dict(chosen=r,params=candidates[r['model']],hashes={f:sha(f) for f in ['adapt5.py','第五轮设计.md','dev5.csv','choice5.csv']}))
if __name__=='__main__':train5()
~~~~~

## 早期/JAXA单源-05/evaluate5.py

原文 SHA-256 92f042f49da55f4eade067c746f31935b644ed089d528fe0070cfe63b32c78c8

~~~~~python
from seal5 import *
import ign4
def evaluate():
 os.chdir(HERE5)
 for f in ['lock5.json','frozen5.json']:
  for name,d in load(f)['hashes'].items():assert sha(name)==d
 c5=np.load('forecast5.npz');prior=np.load(cn/'predictions.npz');old=np.load(d4/'predictions.npz')
 os.chdir(d4);fr=dict(ign4.ref())
 os.chdir(cn);sys.path.insert(0,str(cn))
 import lidar
 from score_cn import meta
 lidar.verify()
 data=lidar.Sampling(lidar.worklist());seen={r['tile']:r for r in read(cn/'激光验证'/'图幅.csv')}
 unknown=set()
 for r in lidar.worklist():
  name=r['tile']
  if name not in seen:
   unknown.update(k for k,*_ in data.groups.get(name,[]));continue
  f=lidar.tiles/(name+'.zip');assert sha(f)==seen[name]['sha256']
  data.add(f,r)
 hk={k:z for k,z in data.sample().items() if k not in unknown}
 ids={r['index']:r['id'] for r in meta()}
 logs=[];out=[]
 for area,db,v in [('fr',fr,old),('cn',hk,prior)]:
  for k,z in db.items():
   g=('法国整程' if k.startswith('X') else '法国段') if area=='fr' else ('已观察香港' if k in '25 27 28 29 30 32 35 37 38'.split() else '后续香港')
   for src in ['JAXA','NASA']:
    a=c5[area+'_'+src+'_'+k]
    for m,y in [(0,v[f'{src}_{k}_0']),(4,v[f'{src}_{k}_4']),(5,a)]:
     for span in [40,80,120]:
      q=measure(z,y,1+span//10)
      ok=q['valid']>=.9*q['n'] if g!='法国整程' else np.isfinite(z).all()
      logs.append(dict(group=g,key=k,id=ids[k] if area=='cn' else k,source=src,model=m,span=span,eligible=int(ok),**q))
 for g in ['法国段','法国整程','已观察香港','后续香港','香港合计']:
  for src in ['JAXA','NASA']:
   for span in [40,80,120]:
    for m in [0,4,5]:
     q=[r for r in logs if (r['group']==g or g=='香港合计' and '香港' in r['group']) and r['model']==m and r['span']==span and r['source']==src and r['eligible']]
     if not q:continue
     e=np.array([r['mae'] for r in q])
     full=[r for r in q if np.isfinite(r['route'])]
     if m==4:base=e
     def count(key):return sum(r[key] for r in full)
     out.append(dict(group=g,source=src,span=span,model=m,n=len(q),mae=e.mean(),wins4=sum(e<base) if m==5 else '',full=len(full),route=np.mean([r['route'] for r in full]) if full else '',short_hits=count('short_hits'),short=count('short'),f1=2*count('hits')/max(1,count('predicted')+count('true'))))
 os.chdir(HERE5)
 save('details5.csv',logs);save('summary5.csv',out)
 print(len(seen),len(hk))
 for r in out:
  if r['span']==80 and r['model']!=0:print(*[round(v,4) if isinstance(v,float) else v for v in r.values()])
if __name__=='__main__':evaluate()
~~~~~

## 早期/JAXA单源-05/seal5.py

原文 SHA-256 a533ae6e909ba71731e511851a516e2f8c28c79bccbfea405bc93e2cb9ac345c

~~~~~python
from adapt5 import *
from comparator import nsample
from datetime import datetime,timezone
cn=W5/'中国赛道验证';d4=W5/'JAXA单源-04'
def prepare5():
 os.chdir(HERE5)
 cfg=load('frozen5.json')
 for path,d in cfg['hashes'].items():assert sha(path)==d
 assert not (HERE5/'lock5.json').exists()
 xy=dict(np.load(cn/'points.npz'));prior=np.load(cn/'predictions.npz')
 km={row['key']:float(row['km']) for row in read(cn/'forecast.csv')}
 records=[];curves={}
 fkm={row['key']:float(row['km']) for row in read(d4/'coverage.csv')}
 french={**dict(np.load(d4/'holdout.npz')),**dict(np.load(d4/'complete.npz'))}
 for area,points,v,length in [('cn',xy,prior,km),('fr',french,np.load(d4/'predictions.npz'),fkm)]:
  for src in ['JAXA','NASA']:
   for k,p in points.items():
    h=(model4.field(p[::2]) if src=='JAXA' else model4.field(p[::2],nsample,(0,0)))[0]
    b=prepare(h,length[k]);a=adjust(h,b,cfg['params'])
    np.testing.assert_allclose(b[0],v[f'{src}_{k}_4'],rtol=0,atol=.00001)
    r=prepare(h[:,::-1],length[k])
    np.testing.assert_allclose(adjust(h[:,::-1],r,cfg['params'])[::-1],a,rtol=0,atol=.00001)
    curves[area+'_'+src+'_'+k]=a;u,l=pair(a,tv(a))
    records.append(dict(area=area,source=src,key=k,up=u,down=l,change=(tv(a)-tv(b[0]))*.5))
 np.savez_compressed('forecast5.npz',**curves);save('forecast5.csv',records)
 dump('lock5.json',dict(utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in ['frozen5.json','seal5.py','forecast5.csv','forecast5.npz']}))
 print(len(curves),sha('lock5.json'))
if __name__=='__main__':prepare5()
~~~~~

## 早期/JAXA单源-05/verify5.py

原文 SHA-256 cc3ed1a7bb07da72952917a3e79f47728ede359524ac07f779eb4fcda3cfdc76

~~~~~python
from seal5 import *
def main():
 os.chdir(HERE5)
 for name,d in load('manifest5.json').items():assert sha(name)==d
 for f in ['frozen5.json','lock5.json']:
  for name,d in load(f)['hashes'].items():assert sha(name)==d
 cfg=load('frozen5.json');assert not cfg['chosen']['passed']
 v=np.load('forecast5.npz')
 assert len(v.files)==138
 records=read('forecast5.csv');assert len(records)==138
 for r in records:
  y=v[r['area']+'_'+r['source']+'_'+r['key']]
  np.testing.assert_allclose(pair(y,tv(y)),[float(r[k]) for k in ['up','down']],atol=.00001,rtol=0)
 import evaluate5 as ev
 checked=[]
 def compare(name,values):
  rows0=read(name);assert len(rows0)==len(values)
  for r,q in zip(rows0,values):
   for key,x in q.items():
    if str(x)!=r[key]:np.testing.assert_allclose(float(x),float(r[key]),atol=.00001,rtol=0,equal_nan=True)
  checked.append(len(rows0))
 ev.save=compare
 ev.evaluate()
 assert len(checked)==2
 print('PASS',len(records),checked)
if __name__=='__main__':main()
~~~~~

## 早期/JAXA单源/audit.py

原文 SHA-256 488969127a2ac71bbbda2e62022113bbcf21f3e319837fb52b949a0a432f25c7

~~~~~python
from replay import *
from collections import Counter,defaultdict
def num(s):
 try:return float(s)
 except (TypeError,ValueError):return None
def signed(x):return f'{x:+.1f}'
def pairstr(u,d):return f'{u} / {d or "—"}'
def scan():
 idx={r['编号']:r for r in read(ROOT/'index.csv')}
 table={r['key']:r for r in catalog()}
 for k,r in idx.items():
  if r['来源类型']=='原版' and k not in table:
   table[k]=dict(key=k,event=r['赛事'],year=r['年份'],course=r['组别'],file=r['文件'],sha=r['sha256'],up=r['官方累计爬升米'],down=r['官方累计下降米'],source=r['数据出处'],download=r['下载'],evidence=r['补充证据'],km=r['公布公里'],group=r['范围'],xy=r['坐标摘要'])
 refs=defaultdict(dict)
 for r in read('references.csv'):refs[r['key']][int(r['span'])]=r
 alg={r['key']:r for r in read('replay.csv')}
 old={r['id']:r for r in read(P2/'attribution.csv')}
 details=[];cases=[];coords=defaultdict(list)
 def issue(k,kind,why,other='',url='',status='待复核'):
  r=table.get(k,{});rr=idx.get(k,{})
  cases.append(dict(问题ID=kind+'-'+k+('-'+other if other else ''),类型=kind,状态=status,编号=k,赛事=r.get('event',rr.get('赛事','')),年份=r.get('year',rr.get('年份','')),组别=r.get('course',rr.get('组别','')),记录=why,关联编号=other,主出处=r.get('source',rr.get('数据出处','')),对照出处=url,原件=r.get('file',rr.get('文件','')),原件哈希=r.get('sha',rr.get('sha256',''))))
 for k,r in table.items():
  p=ROOT/r['file'];assert sha(p)==r['sha'],k
  rr=idx.get(k,{});ref=refs.get(k,{});v=alg.get(k,{})
  u=num(r['up']);d=num(r['down'])
  info=dict(编号=k,赛事=r['event'],年份=r['year'],组别=r['course'],范围=r['group'],原件=r['file'],原件哈希=r['sha'],官方公里=r['km'],官方升=r['up'],官方降=r['down'],资料依据=rr.get('升降依据','赛事页'),主出处=r['source'],原表升=rr.get('原表爬升米',''),原表降=rr.get('原表下降米',''),原表出处=rr.get('原表出处',''),补充证据=r['evidence'],下载=r['download'],单源状态=v.get('status','未列入回放'),单源升=v.get('up',''),单源降=v.get('down',''),测绘来源='',证据路径='',使用范围='')
  for span in [0,40,80,120]:
   for label in ['升','降']:info[f'测绘{span}米{label}']=''
  info.update(官方减测绘升='',官方减测绘降='',单源减测绘升='',单源减测绘降='',证据判断='')
  if ref:
   assert u is not None and d is not None and set(ref)=={0,40,80,120}
   main=ref[80];info.update(测绘来源=main['source'],证据路径=main['evidence'],使用范围=main['role'])
   for span,t in ref.items():
    info[f'测绘{span}米升']=round(float(t['up']),2);info[f'测绘{span}米降']=round(float(t['down']),2)
   target=np.array([u,d]);z=np.array([[float(ref[s][a]) for a in ['up','down']] for s in [0,40,80,120]])
   error=target-z;du,dd=error[2];info.update(官方减测绘升=round(du,2),官方减测绘降=round(dd,2))
   if v.get('status')=='ok':info.update(单源减测绘升=round(float(v['up'])-z[2,0],2),单源减测绘降=round(float(v['down'])-z[2,1],2))
   # Audit priority only. No reference to a fitted output.
   gate=np.maximum(50,.05*target)
   persistent=np.any((error[1:]>gate).all(0)|(error[1:]<-gate).all(0))
   across=np.any((error>gate).all(0)|(error<-gate).all(0))
   kind='跨尺度偏差' if across else '平滑后持续偏差' if persistent else '尺度敏感' if np.any(abs(error[2])>gate) else '未触发重点复核'
   info['证据判断']=kind
   if kind!='未触发重点复核':
    issue(k,kind,f"官方升降 {pairstr(r['up'],r['down'])} 米。{main['source']} 80 米跨度升降 {z[2,0]:.1f} / {z[2,1]:.1f} 米。官方减测绘 {signed(du)} / {signed(dd)} 米",url=main['evidence'])
  if not ref and k in ('official_nicebyutmb_2026_100k','official_2026_nice_nice-100m'):
   issue(k,'测绘不全','IGN 全程存在无效测绘点，不报告测绘累计值',url='JAXA单源/nice.csv',status='待补参考')
  if v.get('status')=='invalid_input':issue(k,'轨迹质量',v['error'],status='未计算')
  if v.get('status')=='no_coverage':issue(k,'覆盖缺失',v['error'],status='未计算')
  if not v:issue(k,'非主样本',r['group']+'，按原索引保留，不补推官方数据',status='单列')
  if k in old and float(old[k]['worst'])>=500:issue(k,'既往大偏差',f"前期双源与官方较差方向相差 {float(old[k]['worst']):.1f} 米",url='第二阶段/attribution.csv',status='算法线索')
  if v.get('status')=='ok':
   du=float(v['up'])-u;dd=float(v['down'])-d
   if max(abs(du),abs(dd))>=500:issue(k,'单源大偏差',f'单源减官方 {signed(du)} / {signed(dd)} 米',url='JAXA单源/replay.csv',status='算法线索')
  a,b=num(info['原表升']),num(info['原表降'])
  if u is not None and a is not None and (u!=a or b is not None and d is not None and b!=d):
   issue(k,'原表口径差',f"主资料 {pairstr(r['up'],r['down'])} 米，原表 {pairstr(info['原表升'],info['原表降'])} 米。须核对版本与精度",url=info['原表出处'])
  if u is not None and d is not None:
   doc=ET.parse(str(p),ET.XMLParser(no_network=True,resolve_entities=False))
   paths=doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte');h=hashlib.sha256();closed=True;count=0
   for seg in paths:
    pts=seg.findall('{*}trkpt')+seg.findall('{*}rtept')
    xy=np.array([(float(x.get('lon')),float(x.get('lat'))) for x in pts],dtype='<f8')
    if len(xy)<2:closed=False;continue
    h.update(len(xy).to_bytes(8,'little'));h.update(xy.tobytes());count+=len(xy);closed&=np.array_equal(xy[0],xy[-1])
   if count:coords[h.hexdigest()].append(k)
   if count and closed and abs(u-d)>2:issue(k,'闭环净差',f'各段平面起终点精确相同，官方升减降 {signed(u-d)} 米。需核通行面和线路版本')
  details.append(info)
 for keys in coords.values():
  for i,k in enumerate(keys):
   for l in keys[:i]:
    a,b=table[k],table[l]
    if (float(a['up']),float(a['down']))!=(float(b['up']),float(b['down'])):
     issue(k,'同坐标异值',f"点序和分段一致，升降 {pairstr(a['up'],a['down'])} 与 {pairstr(b['up'],b['down'])} 米",l,b['source'],'已确认数值冲突')
 for r in read(stage(5)/'matches.csv'):
  if float(r['delta'])!=0:
   issue(r['gpx'],'近线异值',f"主表 {r['gpx_up']} 米，计时图 {r['map_up']} 米。双向距离 P95 {float(r['p95']):.1f} 米，年份 {r['gpx_year']} 与 {r['year']}",r['map'],idx.get(r['map'],{}).get('数据出处','离线验证-05/matches.csv'))
 for r in read(stage(1)/'label_conflicts.csv'):
  if float(r['diff'])!=0:issue(r['id'],'计时卡口径差',f"计时表爬升 {r['timing']} 米，赛事卡 {r['card']} 米",url=r['url'])
 assert len(cases)==len(set(r['问题ID'] for r in cases))
 save('官方异常台账.csv',cases);save('全量证据.csv',details)
 print(len(details),len(cases),len(set(r['编号'] for r in cases)),Counter(r['类型'] for r in cases))
if __name__=='__main__':scan()
~~~~~

## 早期/JAXA单源/evaluate.py

原文 SHA-256 2548298d6cbcfb7db00b7a3d1a62bae3c87105ff0edb2599f45d73e858b9e074

~~~~~python
from lab import *
from scipy.signal import find_peaks,peak_widths
def peaks(z,step):
 a=[]
 for s in [-1,1]:
  idx,_=find_peaks(s*z,prominence=5)
  a.extend((i*step,s,w*step) for i,w in zip(idx,peak_widths(s*z,idx)[0]))
 return a
def matches(z,y):
 if not np.isfinite(z).all():return {k:0 for k in ['true','predicted','hits','short','short_hits']}
 a=peaks(z,10);b=peaks(y,20)
 v=sorted((abs(x-u),i,j) for i,(x,s,w) in enumerate(a) for j,(u,t,p) in enumerate(b) if s==t and abs(x-u)<=40)
 ids=set();seen=set()
 for d,i,j in v:
  if i not in ids and j not in seen:ids.add(i);seen.add(j)
 short={i for i,r in enumerate(a) if r[2]<=160}
 return dict(true=len(a),predicted=len(b),hits=len(ids),short=len(short),short_hits=len(ids&short))
def measure(z,y,n=9):
 ref=smooth(z,'tri',n);d=parts(y)-parts(ref,50)
 m=np.isfinite(d).all(1)
 return dict(n=len(m),valid=int(sum(m)),mae=abs(d[m]).max(1).mean() if m.any() else np.nan,route=max(abs(d.sum(0))) if m.all() else np.nan,**matches(ref,y))
def models(h,km,weights):
 a=baseline(h,km);d=np.mean([infer(h,m) for m in weights],axis=0)
 yield 'old',a
 for width in [.7,1.2,1.7]:
  for alpha in [.5,.85]:
   z=local(h,a,d,width,alpha)
   for scale in [0,.5,1.]:
    v=z-blur(z,3)
    t=np.arange(len(a));b=z+scale*v/(1+(v/2.5)**2)*np.minimum(1,np.minimum(t,t[::-1])/6)
    for mode in ['free','keep']:
     yield f'{mode}_{width}_{alpha}_{scale}',b if mode=='free' else restore(h[0],b,tv(a))
def run():
 weights=load('weights.json');dev=np.load('dev.npz');out=[]
 for r in read('records.csv'):
  if r['fit']=='1':continue
  k=r['key'];h=dev[k];z=dev[k+'_z']
  for m,y in models(h,float(r['km']),weights):
   out.append(dict(key=k,group=r['group'],method=m,**measure(z,y)))
 save('explore.csv',out);agg=[]
 for m in dict.fromkeys(r['method'] for r in out):
  v=[r for r in out if r['method']==m]
  g={name:np.nanmean([r['mae'] for r in v if r['group']==name]) for name in ['dev','US','alpine','road']}
  agg.append(dict(method=m,mae=np.mean([r['mae'] for r in v]),**g,route=np.nanmean([r['route'] for r in v]),**{f:sum(r[f] for r in v) for f in ['hits','true','predicted','short','short_hits']}))
 save('explore_summary.csv',agg)
 for r in [agg[0]]+sorted(agg[1:],key=lambda r:r['mae'])[:8]:print(r['method'],*[round(r[k],3) for k in ['mae','dev','US','alpine','road','route','hits','predicted','short_hits']])
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源/fit_j.py

原文 SHA-256 6c2e962853fc28c2ab182e5e2ba518643e955743ec2400161a67c75423f27a55

~~~~~python
from single import *
from scipy.optimize import minimize
def fit(records,seed=402,dim=12,iters=120,size=22000):
 x=[];target=[];pos=[];prior=[];offset=0
 rng=np.random.default_rng(seed)
 for key,h,km,z,g in records:
  a=h[0];t=gaussian_filter1d(z,1.7,mode='nearest')[::2]-a;d=len(t)
  x.append(inputs(h));target.append(t)
  # Train differences and ground level, both with robust loss.
  for s in [0,2,6,15,25,50]:
   i=np.arange(d-s);valid=np.isfinite(t[i]+t[i+s]);i=i[valid]
   pos.append(np.array([i+offset,i+offset+s]).T)
   prior.extend([1/(d+500)]*len(i))
  offset+=d
 X=np.vstack(x);Y=np.hstack(target)
 u=X.mean(0);s=X.std(0)+1e-4
 X=np.column_stack([np.clip((X-u)/s,-5,5),np.ones(len(X))])
 pairs=np.vstack(pos);prior=np.array(prior)
 L,R=pairs[rng.choice(len(pairs),size=size,replace=False,p=prior/prior.sum())].T
 Q,index=np.unique(np.r_[L,R],return_inverse=True);a,b=np.split(index,2)
 Z=X[Q];y=Y[Q];diff=(a!=b).astype(float)
 def loss(p):
  w=p[:-dim].reshape(-1,dim);v=p[-dim:]
  h=np.tanh(Z@w);e=h@v-y
  d=e[a]-e[b]*diff;norm=np.hypot(d,1.5)
  g=d/norm
  r=np.bincount(a,g,minlength=len(Q))-np.bincount(b,g*diff,minlength=len(Q))
  dw=Z.T@((1-h*h)*r[:,None]*v)
  return norm.mean()+.0002*(p@p),np.r_[dw.ravel(),r@h]/len(d)+.0004*p
 p=rng.normal(size=(X.shape[1]+1,dim))*.07;p[-2]=.3;p[-1]=-1.
 result=minimize(loss,p.ravel(),method='L-BFGS-B',jac=True,options={'maxiter':iters,'maxcor':8})
 print('fit',result.fun,result.nit,flush=True)
 p=result.x
 return dict(mu=u.tolist(),std=s.tolist(),w=p[:-dim].reshape(-1,dim).tolist(),v=p[-dim:].tolist())
~~~~~

## 早期/JAXA单源/full.py

原文 SHA-256 1b78d866d3a3f44c77173dfdb15b0c2a5b806daa43315d72d34829dbc07bcc31

~~~~~python
from lab import *
def run_full():
 replays={r['key']:r for r in read('replay.csv')};dual={r['key']:r for r in read(P2/'replay11.csv')}
 detail=[];metrics=[]
 for ref in read('references.csv'):
  k=ref['key']
  if k not in replays:continue
  b=replays[k];assert b['status']=='ok'
  data={m:np.array([float(b[m+q]) for q in ['up','down']]) for m in ['','base_']}
  data['old_dual']=np.array([float(dual[k][q]) for q in ['up','down']])
  z=np.array([float(ref[q]) for q in ['up','down']])
  rec=dict(**ref)
  for m,n in [('base_','baseline'),('','terrain'),('old_dual','prior_dual')]:
   e=data[m]-z;rec[n+'_up_error']=e[0];rec[n+'_down_error']=e[1];rec[n+'_worst']=max(abs(e))
  detail.append(rec)
 for span in ['0','40','80','120']:
  for source in ['all']+sorted(set(r['source'] for r in detail)):
   v=[r for r in detail if r['role']=='未用于本次训练' and r['span']==span and source in ['all',r['source']]]
   a,b,d=[np.array([r[n+'_worst'] for r in v]) for n in ['baseline','terrain','prior_dual']]
   metrics.append(dict(span=span,source=source,n=len(v),baseline=a.mean(),terrain=b.mean(),prior_dual=d.mean(),wins=int(sum(b<a)),gain_pct=100*(1-b.mean()/a.mean()),median=np.median(b),p90=np.percentile(b,90),max_error=b.max()))
 save('full_routes.csv',detail);save('full_metrics.csv',metrics)
if __name__=='__main__':run_full()
~~~~~

## 早期/JAXA单源/isolate_test.py

原文 SHA-256 37847c455d3cb0b8c5a525b3c47cad7a746d90fb5201305b8e4085ab1b5db398

~~~~~python
from pathlib import Path as P
import os,json,shutil,subprocess,sys
temp=P.cwd()/'isolation'
assert not temp.exists()
root=P(os.environ['TRACKS_DIR'])
d=temp/'高程研究'/'JAXA单源'
d.mkdir(parents=True)
for f in ['single.py','jaxa.py','weights.json','aw3d30.json']:shutil.copyfile(f,d/f)
name='mount-yun_100k-2026.gpx'
shutil.copyfile(root/'官方原版'/name,temp/name)
idx=json.loads(P('aw3d30.json').read_text(encoding='utf8'))
for key in ['110,35','110,36','111,35','111,36']:
 if key in idx:
  f=idx[key]['file'];t=temp/f;t.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(root/f,t)
env=dict(os.environ);env.pop('TRACKS_DIR',None)
proc=subprocess.run([sys.executable,'-B',str(d/'jaxa.py'),name],cwd=temp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
if proc.returncode:print(proc.stderr.decode('utf8'));sys.exit(1)
summary=json.loads(proc.stdout)
assert abs(summary['up_m']-4448.459901)<.0001
print(summary)
P('isolated.json').write_text(json.dumps(dict(files=[str(q.relative_to(temp)) for q in temp.rglob('*') if q.is_file()],result=summary),ensure_ascii=False,indent=1),encoding='utf8')
~~~~~

## 早期/JAXA单源/jaxa.py

原文 SHA-256 cf8df08ebe3ad28d399072631f6a5ffa4af928243d0269deea59f222ca0fdad2

~~~~~python
"""Offline AW3D30-only terrain profiles. Version 1.0.0."""
from single import *
import argparse,csv
VERSION='1.0.0'
def verify_file(name,expected):
 p=HOME/name
 if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('单源参数或索引不匹配 '+name)
verify_file('weights.json','d0f022257682dd0bc14443903a82bf7ea1db92c0a675fff6ec6d928c58a6db38')
verify_file('aw3d30.json','873914356e84641630b823141f56765dafb28572b69fb4199745183429b9844e')
weights=json.loads((HOME/'weights.json').read_text(encoding='utf8'))
def alternatives(h,km):
 a=baseline(h,km)
 if len(a)<=51:return a,a,a
 d=np.mean([infer(h,m) for m in weights],axis=0)
 y=local(h,a,d,1.7,.5)
 v=y-blur(y,3)
 t=np.arange(len(y))
 z=y+v/(1+(v/2.5)**2)*np.minimum(1,np.minimum(t,t[::-1])/6)
 # Fade in on short routes and suppress any increase beyond raw variation.
 b=a+(z-a)*min(1.,(len(a)-51)/50)
 b=restore(h[0],b,min(tv(h[0]),tv(b)))
 return a,b,restore(h[0],b,tv(a))
def run(lines,mode='terrain'):
 if mode not in ('terrain','baseline','fixed'):raise ValueError('无效模式')
 result=[];log=[];km=up=down=0.
 for i,line in enumerate(lines):
  p=grid(line,20);length=dist(line)[-1]/1000
  h,missing=terrain(p)
  z=alternatives(h,length)[('baseline','terrain','fixed').index(mode)]
  steps=np.r_[0,np.diff(z)];u=np.maximum(0,steps).cumsum();d=np.maximum(0,-steps).cumsum()
  if abs(u[-1]-d[-1]-(h[0,-1]-h[0,0]))>1e-6 or not np.isfinite(z).all():raise ValueError('高程剖面不一致')
  for j,(lon,lat) in enumerate(p):
   result.append(dict(segment=i,km=km+length*j/(len(p)-1),lon=lon,lat=lat,dem_m=h[0,j],profile_m=z[j],up_m=up+u[j],down_m=down+d[j]))
  log.append(dict(segment=i,samples=len(z),missing_neighbour=missing,up_m=u[-1],down_m=d[-1],net_m=z[-1]-z[0]))
  up+=u[-1];down+=d[-1];km+=length
 return dict(version=VERSION,source='JAXA',mode=mode,km=km,up_m=up,down_m=down,segments=log),result
def run_file(path,mode='terrain'):return run(segments(path),mode)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('gpx',type=Path)
 ap.add_argument('--mode',choices=['terrain','baseline','fixed'],default='terrain')
 ap.add_argument('--csv',type=Path)
 args=ap.parse_args()
 try:
  r,p=run_file(args.gpx,args.mode)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(p[0]));w.writeheader();w.writerows(p)
  print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,OSError,TypeError,ET.XMLSyntaxError) as exc:ap.error(str(exc))
~~~~~

## 早期/JAXA单源/lab.py

原文 SHA-256 efea41e3b38535b144d9cf7e3f7fed10a46450f0ee6172b797128e5d28f09965

~~~~~python
from single import *
import csv,sys
W=ROOT/'高程研究';P2=W/'第二阶段';P3=W/'第三阶段';P=Path
def stage(k):return W/('离线验证-%02d'%k)
def read(f):
 with P(f).open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def save(f,a):
 with P(f).open('w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def load(f):return json.loads(P(f).read_text(encoding='utf-8-sig'))
def dump(f,x):P(f).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
rows=read(stage(1)/'split.csv')
def parts(y,n=25):
 d=np.diff(y)
 return np.stack([np.add.reduceat(np.maximum(s*d,0),np.arange(0,len(d),n)) for s in [1,-1]],1)
def prior():
 p=np.load(P3/'coordinates.npz')
 for file,tab,g in [('development.npz','dev.csv','other'),('sections.npz','extra.csv','train'),('region_surface.npz','reserved.csv','dev')]:
  zz=np.load(P3/'previous.npz') if g=='dev' else np.load(P2/file)
  for r in read(P2/tab):
   k=r['key'];group=r.get('group',g)
   if group=='dev' and k=='234':continue
   name=group+'_'+k
   z=zz[k] if g=='dev' else zz[k+'_z']
   yield name,p[name],float(r['km']),z,group
def fit_models():
 from fit_j import fit
 train=[];out=[];dev={}
 for k,p,km,z,g in prior():
  h,missing=terrain(p)
  assert h.shape==(5,len(p)) and len(z)==2*len(p)-1
  tr=g not in ['dev','alpine','US','road']
  if tr:train.append((k,h,km,z,g))
  else:dev[k]=h;dev[k+'_z']=z
  out.append(dict(key=k,group=g,fit=int(tr),km=km,missing=missing,samples=len(p)))
 save('records.csv',out);np.savez_compressed('dev.npz',**dev)
 print('train',len(train),'withheld',len(dev)//2,flush=True)
 models=[fit(train,seed=s,dim=18,iters=140,size=46000) for s in [883,1124,3017]]
 dump('weights.json',models)
if __name__=='__main__':fit_models()
~~~~~

## 早期/JAXA单源/ledger.py

原文 SHA-256 d4c25c7f1a1566838f548c18767c782bd31dff509534484caf0fdfd13ba32de1

~~~~~python
from lab import *
from collections import Counter
def build():
 data=read('全量证据.csv');cases=read('官方异常台账.csv')
 lines=['# 官方升降异常与复核台账','',
 '2026-12-24　[逐项台账 CSV](JAXA单源/官方异常台账.csv) · [原件与测绘证据 CSV](JAXA单源/全量证据.csv) · [四种尺度原始读数](JAXA单源/references.csv) · [单源报告](JAXA单源/研究报告.md)','',
 '这里记录推演过程中发现的官方数据疑点、已确认的记录冲突及算法自身可能出错的线索。原值不覆盖。没有主办方勘误或足以认定同一版本同一口径的直接证据，不把差异写成官方错误。','',
 '## 复核规则','',
 '- 问题 ID 由类型、原件编号和必要时的对照编号组成。逐项表保留来源、文件、哈希和判断。按编号关联全量证据表，查看届次、组别、官方升降、原表值、四种测绘结果与本轮 JAXA 结果。升降单位为米，下降取正。空白表示未取得对应证据。','- 官方与测绘的差值按官方减测绘计算。全程参考采用约 10 米间距，0 表示不平滑，40、80、120 为三角窗首尾样点跨度。不同数据产品与通行面存在误差，约 500 米分块的局部参考绝不补成全赛道数字。','- 核查排序暂按任一方向绝对差超过 50 米和该方向公布值 5% 两者中较大者。四种跨度均同向超限为跨尺度偏差，后三种均同向超限为平滑后持续偏差，其余仅在 80 米触发的记为尺度敏感。门槛只用于安排复核，低于门槛的全部原始数值也在证据表内。','- 闭环净差要求每个分段首尾经纬度精确一致且升降差超过 2 米。仍需排除不同层桥梁和起终点记录误差。同坐标异值按完整浮点经纬度序列及段界比较。近线异值沿用第五轮的候选对，保留至 P95 30 米，跨年与同年均列入。','- 单源及历史算法相差至少 500 米的线索单列。计时表、赛事卡、旧表与路线图可能取整、修订、采用不同轨迹。未确认有效的原表数字不能替换主资料。算法值不得作为裁定官方错误的唯一依据。','',
 '## 优先案例','',
 '1. Grindstone 2024 100M 的[官网路线图](https://grindstone.utmb.world/races/100M)记为 5,532 / 5,527，[同届计时表](<source-url> 6,329 / 6,329，USGS 80 米参考为 6,384.84 / 6,384.74。官网低 852.84 / 857.74，计时表低 55.84 / 55.74。当前单源候选爬升 6,370.90。此前约 126 米是旧双源结果相对测绘的差距。不同资料公布里程也不同，仍须核对路线版本。','2. 同届 [100K](https://grindstone.utmb.world/races/100K) 路线图 2,928 / 2,924，[计时表](<source-url> 3,402 / 3,402，USGS 80 米参考 3,443.46 / 3,443.40。该赛事四个组别都出现路线图低于多尺度测绘值的现象。','3. [TransMartinique 组别 349845](https://tracedetrail.fr/fr/event/transmartinique-2026#nav-parcours-349845) 与[接力组 349846](https://tracedetrail.fr/fr/event/transmartinique-2026#nav-parcours-349846)具有相同的平面坐标序列和段界，标注为 4,662 / 4,683 与 4,851 / 4,872，两方向相差 189。已确认数值冲突，尚不能指定哪组应改。','4. Eiger E250 标注爬升 18,543。按 10 米步长时四档参考均偏低，换成瑞士 2 米格网按 2 米步长直接累加则约 19,346。跨度和采样步长都影响结论，详见[瑞士尺度试验](第二阶段/scale.csv)。','',
 '5. 尼斯 [100K](https://nice.utmb.world/races/nice-100k) 标注 4,864 / 6,195 米，法国 IGN 80 米参考为 5,840.60 / 7,170.27 米。同期 [100M](https://nice.utmb.world/races/nice-100m) 标注 8,611 / 10,191 米，参考为 9,594.83 / 11,179.84 米。两条均存在接近一千米的同向差异，净高差却分别只差约 1 和 5 米。按 10 米邻近判断，100K 采样点中约 56.5% 靠近 100M 线路，两例有相关性。仍待核实通行面、取样与主办方累计规则。[专项检查](JAXA单源/nice_checks.csv) · [测绘批次](JAXA单源/nice.csv)','',
 '## 测绘重点复核','',
 '|赛道与原始出处|官方升 / 降|测绘 80 米升 / 降|官方减测绘升 / 降|类型|','|---|---:|---:|---:|---|']
 selected=[r for r in data if r['证据判断'] not in ('','未触发重点复核')]
 for r in sorted(selected,key=lambda r:-max(abs(float(r['官方减测绘升'])),abs(float(r['官方减测绘降'])))):
  lines.append(f"|[{r['编号']}]({r['主出处']})|{r['官方升']} / {r['官方降']}|{r['测绘80米升']} / {r['测绘80米降']}|{float(r['官方减测绘升']):+.2f} / {float(r['官方减测绘降']):+.2f}|{r['证据判断']}|")
 lines+=['','## 闭环核查','']+[f"- [{r['编号']}]({r['主出处']})　{r['记录']}" for r in cases if r['类型']=='闭环净差']
 lines+=['','## 本次快照','',f"全量证据 {len(data)} 份原版记录，含预告、缺项、待复核等。{len(cases)} 条线索关联 {len(set(r['编号'] for r in cases))} 个主编号，含计时记录。一条路线可同时触发多项，不按问题数推断错误路线数。测绘可比较 {sum(bool(r['测绘来源']) for r in data)} 条，其中 3 条是广岛预告。", '','|类型|条数|','|---|---:|']+[f'|{k}|{v}|' for k,v in Counter(r['类型'] for r in cases).most_common()]
 lines+=['','## 后续复核流水','',
 '后续发现新疑点时保留原快照，按问题 ID 追加发现日期、证据链接、原文或摘要、赛道版本、判定人及处置。标记已确认官方错误应同时登记纠正依据与新值；若证实为尺度或赛道版本差，记录原因并关闭该条。任何处置均不得回调地形模型。','',
 '|日期|问题 ID|新证据|版本核对|判定与处置|','|---|---|---|---|---|']
 P('ledger.snapshot').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':build()
~~~~~

## 早期/JAXA单源/nice.py

原文 SHA-256 d64afa06863747692c72d2dd1b2bb0dfc52d6c8ad3370cb85de1ff11368e835b

~~~~~python
from reference_j import *
from trial import check
def tracks():
 co=np.load(W/'清单'/'coords.npz')
 return {r['index']:fine(co[r['index']]) for r in rows if r['id'] in {'official_nicebyutmb_2026_100k','official_2026_nice_nice-100m'}}
def fetch():
 check()
 for i in (1,2):sys.path.insert(0,str(stage(i)))
 import france
 os.chdir(HOME);france.src=P('nice');france.src.mkdir(exist_ok=True);jobs=[]
 for k,p in tracks().items():jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print(len(jobs),flush=True)
 with france.ThreadPoolExecutor(5) as pool:ans=[r for r in pool.map(france.task,jobs) if r]
 save('nice.csv',ans);print(len(ans));assert len(ans)==len(jobs)
def additional():
 for k,p in tracks().items():
  z=[]
  for r in read('nice.csv'):
   if r['index']!=k:continue
   assert len(z)==int(r['start']) and sha(r['path'])==r['sha256']
   for u in load(r['path'])['elevations']:
    assert max(abs(p[len(z)]-[u['lon'],u['lat']]))<1e-6
    z.append(u['z'] if u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
  assert len(p)==len(z)
  yield k,np.array(z)
if __name__=='__main__':
 if 'fetch' in sys.argv:fetch()
 else:
  for k,z in additional():print(k,len(z),np.sum(~np.isfinite(z)))
~~~~~

## 早期/JAXA单源/nice_check.py

原文 SHA-256 72bef1e2fa94741014c563b022fbf80e78434c855b31638547df291325255ed0

~~~~~python
from nice import *
from select_j import xyz,cKDTree
def verify_nice():
 route=tracks();heights=dict(additional());table=[]
 for key,p in route.items():
  b=next(q for k,q in route.items() if k!=key)
  close=cKDTree(xyz(b)).query(xyz(p))[0]<=10
  z=heights[key];assert np.isfinite(z).all()
  ref=smooth(z,'tri',9);h=terrain(p[::2])[0]
  from jaxa import alternatives
  y=alternatives(h,dist(p)[-1]/1000)[1]
  up=parts(ref,50);test=parts(y)
  table.append(dict(key=key,n=len(z),resampled_chord_km=dist(p)[-1]/1000,shared_pct=100*close.mean(),max_raw_step_m=max(abs(np.diff(z))),steps_above30=sum(abs(np.diff(z))>30),up=up[:,0].sum(),down=up[:,1].sum(),max_block_error=max(abs(up-test).max(1)),mean_block_error=np.mean(abs(up-test).max(1)),net=ref[-1]-ref[0]))
 save('nice_checks.csv',table)
if __name__=='__main__':verify_nice()
~~~~~

## 早期/JAXA单源/reference_j.py

原文 SHA-256 42ec9617a58a16b5a63b319b58bd5dc56e2ac1687c02cf743bc93e4d88c290c1

~~~~~python
from replay import *
def fine(xy):
 d=dist(xy);t=np.linspace(0,d[-1],round(d[-1]/20)*2+1)
 return np.array([np.interp(t,d,v) for v in xy.T]).T
def spain():
 q=np.load(W/'清单'/'coords.npz');tiles={}
 for r in read(stage(10)/'mdt.csv'):
  f=stage(10)/r['file'];assert sha(f)==r['sha256']
  with Image.open(f) as im:
   t=im.tag_v2;tiles[int(r['i']),int(r['j'])]=(*t[33922][3:5],*t[33550][:2],np.array(im).astype(float))
 for k in ['246','315','336']:
  p=fine(q[k]);z=np.full(len(p),np.nan)
  for key in set(map(tuple,np.floor(p/.04).astype(int))):
   x,y,dx,dy,a=tiles[key];m=(np.floor(p/.04).astype(int)==key).all(1)
   u=(p[m,0]-x)/dx-.5;v=(y-p[m,1])/dy-.5
   i=np.floor(u).astype(int);j=np.floor(v).astype(int)
   assert min(i)>=0 and min(j)>=0 and max(i)+1<a.shape[1] and max(j)+1<a.shape[0]
   z[m]=sum(a[j+b,i+c]*(1-abs(u-i-c))*(1-abs(v-j-b)) for b in [0,1] for c in [0,1])
  yield k,z
def japan():
 db={}
 for r in read(stage(9)/'gsi.csv'):
  f=stage(9)/r['path'];assert sha(f)==r['sha256']
  db[int(r['x']),int(r['y'])]=np.genfromtxt(f,delimiter=',')
 for r in [{'key':q['编号'],'file':q['文件']} for q in read(ROOT/'index.csv')]:
  if 'hiroshima' not in r['key']:continue
  p=fine(segments(ROOT/r['file'])[0]);x,y=np.deg2rad(p.T)
  x,y=(x/np.pi+1)*.5*(256<<14)-.5,(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5
  z=np.zeros(len(p))
  for i in [0,1]:
   for j in [0,1]:
    a=np.floor(x).astype(int)+i;b=np.floor(y).astype(int)+j
    z+=np.array([db[u//256,v//256][v%256,u%256] for u,v in zip(a,b)])*(1-abs(a-x))*(1-abs(b-y))
  yield r['key'],z
def collect():
 out=[];skip=[];keys={r['index']:r['id'] for r in rows}
 def add(k,source,span,u,d,evidence,role):
  out.append(dict(key=keys.get(k,k),source=source,span=span,up=u,down=d,evidence=evidence,role=role))
 def full(k,z,source,evidence,role):
  if not np.isfinite(z).all() or min(z)<-500 or max(z)>8000:
   skip.append(dict(key=keys.get(k,k),source=source,reason='参考缺测或越界，不能累加全程'));return
  for span in [0,40,80,120]:
   y=smooth(z,'tri',1+span//10);add(k,source,span,*pair(y,tv(y)),evidence,role)
 # Only full tracks can be compared with a race total.
 for r in read(P3/'us_results.csv'):
  if r['method']=='old':add(r['key'],'USGS 3DEP',int(r['span']),float(r['usgs_up']),float(r['usgs_down']),'第三阶段/us_results.csv','未用于本次训练')
 for r in read(stage(8)/'metrics.csv'):
  if r['method']=='J9' and int(r['span']) in [0,40,80,120]:
   add(r['key'],'swissALTI3D' if r['key']=='76' else 'GSI Japan',int(r['span']),float(r['ref_up']),float(r['ref_down']),'离线验证-08/metrics.csv','未用于本次训练')
 q=np.load(P2/'development.npz')
 for r in read(P2/'dev.csv'):
  k=r['key']
  if k.isdigit() and r['group']!='US':full(k,q[k+'_z'],'swissALTI3D' if r['group'] in ['prior','extension'] else 'IGN RGE ALTI','第二阶段/development.npz','训练参考')
 for r in read(stage(10)/'holdout.csv'):
  k=r['key']
  if not k.isdigit():continue
  z=[]
  for u in read(stage(10)/'ign.csv'):
   if u['index']!=k:continue
   f=stage(10)/u['path'];assert sha(f)==u['sha256'] and len(z)==int(u['start'])
   for a in load(f)['elevations']:z.append(a['z'] if a['measures'][0]['source_name']=='RGE Alti IGN' else np.nan)
  assert len(z)>0;full(k,np.array(z,dtype=float),'IGN RGE ALTI','离线验证-10/ign.csv','未用于本次训练')
 for k,z in spain():full(k,z,'IGN España MDT','离线验证-10/mdt.csv','未用于本次训练')
 for k,z in japan():full(k,z,'GSI Japan','离线验证-09/gsi.csv','未用于本次训练')
 from nice import additional
 for k,z in additional():full(k,z,'IGN RGE ALTI','JAXA单源/nice.csv','按既往偏差专项核查')
 assert len(out)==4*len(set(r['key'] for r in out)) and len(out)==len(set((r['key'],r['span']) for r in out))
 assert set(r['key'] for r in out)<=set(r['编号'] for r in read(ROOT/'index.csv'))
 save('references.csv',out);print(len(out)//4,'complete',skip)
 if skip:save('reference_incomplete.csv',skip)
if __name__=='__main__':collect()
~~~~~

## 早期/JAXA单源/replay.py

原文 SHA-256 a182f4c1286d46dcaa0bc51ffb4872072aed183b2b6d1ad0274231f50f9e006c

~~~~~python
from lab import *
from jaxa import alternatives,run_file
from concurrent.futures import ProcessPoolExecutor
def catalog():
 core={r['id'] for r in rows}
 for r in read(ROOT/'index.csv'):
  if r['范围']!='主表':continue
  yield dict(key=r['编号'],event=r['赛事'],year=r['年份'],course=r['组别'],file=r['文件'],sha=r['sha256'],up=r['累计爬升米'],down=r['累计下降米'],source=r['数据出处'],download=r['下载'],evidence=r['补充证据'],km=r['公布公里'],group='core' if r['编号'] in core else 'other',xy=r['坐标摘要'])
 for r in read(stage(2)/'new_index.csv'):
  if r['series']=='montsaintmichel':continue
  yield dict(key=r['id'],event=r['event'],year=r['year'],course=r['group'],file=r['file'],sha=r['hash'],up=r['official_up'],down=r['official_down'],source=r['source'],download=r['download'],evidence='',km=r['printed_km'],group='utmb',xy=r['coords'])
 for r in read(P2/'appendix.csv'):
  yield dict(key=r['key'],event=r['event'],year=r['year'],course=r['name'],file=r['file'],sha=r['sha256'],up=r['up'],down=r['down'],source=r['source'],download='',evidence=r['evidence'],km=r['printed'],group='extra',xy=r['xy'])
def one(r):
 key=r['key'];p=ROOT/r['file'];assert r['sha']==sha(p),key
 ans=dict(key=key,group=r['group'],status='ok',km='',up='',down='',base_up='',base_down='',missing_side='',error='')
 try:
  lines=segments(p)
  v,pts=run_file(p)
  a=np.zeros(2);b=np.zeros(2)
  for part in v['segments']:
   piece=pts[:part['samples']];pts=pts[part['samples']:]
   y=np.array([q['profile_m'] for q in piece]);b+=pair(y,tv(y))
   raw=np.array([q['dem_m'] for q in piece]);t=estimate_profile(raw,piece[-1]['km']-piece[0]['km'])
   a+=[t['up_m'],t['down_m']]
  assert max(abs(b-[v['up_m'],v['down_m']]))<1e-6
  ans.update(km=v['km'],up=b[0],down=b[1],base_up=a[0],base_down=a[1],missing_side=sum(u['missing_neighbour'] for u in v['segments']))
 except MissingData as e:ans.update(status='no_coverage',error=str(e))
 except (ValueError,TypeError,ET.XMLSyntaxError) as e:ans.update(status='invalid_input',error=str(e))
 return ans
def run_all():
 cases=list(catalog());assert len(cases)==len({r['key'] for r in cases})==629
 with ProcessPoolExecutor(3) as pool:out=list(pool.map(one,cases,chunksize=5))
 save('replay.csv',out)
 from collections import Counter
 print(Counter((r['group'],r['status']) for r in out))
if __name__=='__main__':run_all()
~~~~~

## 早期/JAXA单源/select_j.py

原文 SHA-256 5585665c855f187167c9b8eceb158724dcd80fd2bd8e110e6908a36a3018c2c1

~~~~~python
from lab import *
from scipy.spatial import cKDTree
from collections import defaultdict
def xyz(p):
 u,v=np.deg2rad(p.T)
 return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
def select():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for file in ['new_sections.npz','reserved.npz']:
  db0=np.load(P2/file);past.extend(db0[k] for k in db0.files)
 for f in ['new.npz','confirm.npz']:
  db1=np.load(P3/f);past.extend(db1[k] for k in db1.files)
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(425,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):

   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('holdout.csv',picks);np.savez('holdout.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/JAXA单源/single.py

原文 SHA-256 b7ca95f6df7770ede86627846fd910647af4c2d96af0e489963ae2b723b58edf

~~~~~python
"""Single-source AW3D30 engine. No event data, network or external DEM inputs."""
from pathlib import Path
from functools import lru_cache
from PIL import Image
from lxml import etree as ET
from scipy.linalg import solve_banded
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
import hashlib,json,os
import numpy as np
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1] if HOME.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])
manifest=json.loads((HOME/'aw3d30.json').read_text(encoding='utf8'))
class MissingData(ValueError):pass
@lru_cache(None)
def checked(file,digest):
 if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:raise ValueError('JAXA 瓦片哈希错误 '+file.name)
@lru_cache(8)
def tile(x,y):
 r=manifest[f'{x},{y}']
 file=(ROOT/r['file']).resolve()
 if not file.is_relative_to(ROOT.resolve()) or file.parent.name!='aw3d30-v3.2':raise ValueError('无效的 AW3D30 路径')
 try:checked(file,r['sha256'])
 except FileNotFoundError as e:raise KeyError((x,y)) from e
 with Image.open(file) as im:
  if im.size!=(3600,3600):raise ValueError('JAXA 格网尺寸错误')
  a=np.asarray(im,dtype=np.int16)
 return a,r['nodata']
def terrain(p):
 c=moved(p,-3,6)
 pts=[c]+[moved(c,x,y) for x,y in [(15,0),(-15,0),(0,15),(0,-15)]]
 h=sample(np.vstack(pts)).reshape(5,len(p))
 if not np.isfinite(h[0]).all():raise MissingData('JAXA 主采样缺失，无法计算完整路线')
 m=~np.isfinite(h[1:]).all(0)
 h[1:,m]=h[0,m]
 return h,int(m.sum())
def baseline(h,km):return consistent(h[0],km,[3,4.,0.,.5,3.])
def blur(a,w):return gaussian_filter1d(a,w,mode='reflect')
def dist(xy):
 lon,lat=np.radians(xy.T)
 return np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2)))]

def grid(xy,h,phase=0):
 d=dist(xy);n=max(1,round(d[-1]/h))
 t=np.linspace(0,d[-1],n+1)
 if phase:t=np.r_[0,t[:-1]+phase*d[-1]/n,d[-1]]
 return np.array([np.interp(t,d,a) for a in xy.T]).T

def segments(p):
 doc=ET.parse(str(p),ET.XMLParser(no_network=True,resolve_entities=False))
 trk=doc.findall('.//{*}trkseg');rte=doc.findall('.//{*}rte')
 if trk and rte:raise ValueError('文件同时有轨迹和路线，请分别核对')
 result=[]
 for seg in trk+rte:
  pts=seg.findall('{*}trkpt')+seg.findall('{*}rtept')
  xy=np.asarray([(float(z.get('lon')),float(z.get('lat'))) for z in pts])
  if len(xy)<2:raise ValueError('空段或单点段')
  if not np.isfinite(xy).all() or (abs(xy)>[180,90]).any() or (abs(np.diff(xy[:,0]))>180).any():raise ValueError('坐标越界或跨日期线')
  d=np.diff(dist(xy))
  if d.max()>500 or d.sum()<=0:raise ValueError('最大点距超过 500 m 或无有效长度')
  n=np.maximum(1,np.ceil(d/10).astype(int))
  i=np.repeat(np.arange(len(n)),n)
  t=(np.arange(len(i))-np.repeat(np.cumsum(n)-n,n))/n[i]
  result.append(np.vstack([xy[:-1][i]+np.diff(xy,axis=0)[i]*t[:,None],xy[-1]]))
 if not result:raise ValueError('未找到轨迹或路线段')
 return result

def moved(p,x,y):return p+np.array([x,y])/np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])

@lru_cache(None)
def kernel(m,n):
 if m!='tri':raise ValueError('unknown kernel')
 w=np.bartlett(n+2)[1:-1];return w/w.sum()

def smooth(y,m,n):
 if len(y)<n:return y
 a=np.convolve(np.pad(y,n//2,mode='reflect',reflect_type='odd'),kernel(m,n),'valid')
 a[0]=y[0];a[-1]=y[-1];return a

def variation(y):return abs(np.diff(y)).sum()

def pair(y,v):
 h=y[-1]-y[0];assert v>=abs(h)-1e-6
 return [(v+h)*.5,(v-h)*.5]

def strength(y,n,wide):
 # Vertical metres per 100 horizontal metres after broad filtering.
 z=smooth(y,'tri',wide)
 v=5*abs(np.diff(z))
 return gaussian_filter1d(np.r_[v[0],(v[1:]+v[:-1])/2,v[-1]],n,mode='reflect')

def relax(a,t):
 # Implicit diffusion with varying time per vertex and Dirichlet end values.
 if len(a)<3:return a.copy()
 v=t.copy()/2;v[0]=v[-1]=0
 m=np.zeros((3,len(a)))
 m[0,1:]=-v[:-1];m[1]=1+2*v;m[2,:-1]=-v[1:]
 for _ in range(2):a=solve_banded((1,1),m,a,check_finite=False)
 return a

def estimate_profile(y,km):
 if not np.isfinite(km) or km<=0 or len(y)<2 or not np.isfinite(y).all():raise ValueError('invalid continuous segment')
 y=np.asarray(y,dtype=float)
 vs=np.array([variation(smooth(y,'tri',n)) for n in [7,9,21]])
 d=vs[1]/(2*km)
 u=float(np.clip((30-d)/25,0,1)) if len(y)>=21 else 0.
 broad=u*u*(3-2*u);fine=.35*float(np.clip((d-30)/15,0,1)) if len(y)>=21 else 0.
 w=[fine,1-fine-broad,broad]
 v=float(vs@w);a,b=pair(y,v)
 return dict(km=float(km),up_m=float(max(a,0)),down_m=float(max(b,0)),net_m=float(y[-1]-y[0]),weights=w,density=float(d),samples=len(y))

def local10(y,par):
 base,tlow,tmid,thigh,k=par
 s=strength(y,6,11)
 flat=1/(1+(s/k)**4);steep=1/(1+(s/8)**4)
 rate=tlow*flat+(1-flat)*(tmid*steep+thigh*(1-steep))
 return relax(smooth(y,'tri',base),rate)

def predict10(y,par):
 # Blend variable smoothing with fixed triangle. Endpoints are unchanged.
 return .5*smooth(y,'tri',9)+.5*local10(y,par)

def reconcile(y,z,target_v):
 # Interpolate toward a smoother or finer profile, retain both endpoints.
 d=variation(z)-target_v
 if abs(d)<1e-8:return z
 if d>0:
  v=smooth(y,'tri',21)
  if variation(v)>target_v:v=np.linspace(y[0],y[-1],len(y))
 else:
  v=smooth(y,'tri',5)
  if variation(v)<target_v:v=y
 if abs(variation(v)-target_v)<1e-8:return v
 alpha=brentq(lambda t:variation(z+t*(v-z))-target_v,0.,1.,xtol=1.e-13)
 return z+alpha*(v-z)

def consistent(y,km,par):
 r=estimate_profile(y,km);total=r['up_m']+r['down_m']
 z=reconcile(y,predict10(y,par),total)
 assert abs(variation(z)-total)<1e-6 and np.allclose(y[[0,-1]],z[[0,-1]])
 return z

def sample(xy):
 u,v=xy.T*3600-.5
 i=np.floor(u).astype('int32');j=np.floor(v).astype('int32')
 out=np.zeros(len(u))
 for a,b in [(0,0),(1,0),(0,1),(1,1)]:
  w=(1-abs(u-i-a))*(1-abs(v-j-b))
  code=((i+a)//3600+180)*1000+((j+b)//3600+90)
  for c in np.unique(code):
   t=(code==c)&(w>1e-10)
   if not t.any():continue
   try:A,nodata=tile(int(c//1000-180),int(c%1000-90))
   except KeyError:out[t]=np.nan;continue
   z=A[3599-(j[t]+b)%3600,(i[t]+a)%3600]
   out[t]+=np.where(z==nodata,np.nan,z*w[t])
 return out

def inputs(h):
 f=[]
 for heights in [h]:
  y,a,b,c,d=heights
  x=(a-b)/2;v=(c-d)/2;r=(a+b+c+d)/4-y
  g=np.hypot(x,v);s=np.gradient(y)
  f.extend([x,v,g,r,abs(s),blur(y,2)-y,blur(y,5)-y])
  for width in [2,8]:
   f.extend([blur(z,width) for z in [x,v,g,r,abs(s),abs(r),abs(y-blur(y,1.3))]])
  f.extend([blur(g,24),blur(abs(r),24),blur(abs(s),24)])
 return np.stack(f,1)

def infer(h,m):
 x=np.clip((inputs(h)-m['mu'])/m['std'],-5,5)
 y=np.column_stack([x,np.ones(len(x))])@np.asarray(m['w'])
 return np.tanh(y)@np.asarray(m['v'])

def tv(z):return abs(np.diff(z)).sum()

def local(h,old,d,width,blend):
 b=h[0]+d
 mask=1/(1+(blur(abs(np.gradient(blur(b,2))),5)/.95)**2)
 z=blur(b,width)*(1-mask)+blur(b,2.6)*mask
 # Cross-fade at endpoints and remove local vertical datum offset.
 edge=np.arange(len(b))
 cap=np.minimum(edge,edge[::-1]);w=np.minimum(cap/15,1)
 diff=z-old
 offsets=np.linspace(np.median(diff[:12]),np.median(diff[-12:]),len(diff))
 return old+blend*w*(diff-offsets)

def restore(j,z,target):
 # Find a profile with baseline total variation. Move continuously through the envelope before resorting to raw heights.
 distance=tv(z)-target
 if abs(distance)<1e-8:return z
 q=blur(z,6)
 q+=np.linspace(z[0]-q[0],z[-1]-q[-1],len(z))
 if distance>0:
  goal=np.linspace(j[0],j[-1],len(j))
 else:
  q=2*z-q;goal=j
 if abs(tv(q)-target)<1e-8:return q
 if (tv(q)-target)*distance>0:z,q=q,goal
 if abs(tv(q)-target)<1e-8:return q
 from scipy.optimize import brentq
 return z+brentq(lambda t:tv(z+t*(q-z))-target,0.,1.,xtol=1.e-13)*(q-z)
~~~~~

## 早期/JAXA单源/stress.py

原文 SHA-256 74ad2a8fd4546c379528de0b5197078320bcd3a13b6dab1034509f18a25f187a

~~~~~python
from lab import *
from jaxa import alternatives
from concurrent.futures import ProcessPoolExecutor
def cases(xy):
 p=grid(xy,20)
 def normal(sc):
  t=np.gradient(p,axis=0)*sc
  return np.column_stack([-t[:,1],t[:,0]])/np.maximum(1e-9,np.linalg.norm(t,axis=1)[:,None])/sc
 n=normal(np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195)
 w=normal(np.array([np.cos(np.deg2rad(p[:,1].mean())),1])*111195)
 return [p]+[grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+w*(3*np.sin(dist(p)*2*np.pi/300))[:,None]]+[grid(grid(xy,i),20) for i in (10,20)]
def chunk(n):
 co=np.load(W/'清单'/'coords.npz');out=[]
 for r in rows[n::3]:
  xy=co[r['index']];p=cases(xy)
  lengths=[dist(xy)[-1]/1000]*4+[dist(u)[-1]/1000 for u in p[4:7]]+[dist(grid(xy,i))[-1]/1000 for i in (10,20)]
  h=np.split(terrain(np.vstack(p))[0],np.cumsum(list(map(len,p)))[:-1],axis=1)
  for j,(v,km) in enumerate(zip(h,lengths)):
   a,b,c=alternatives(v,km)
   q=np.array([pair(y,tv(y)) for y in [a,b]])
   if j==0:
    ref=q;rev=alternatives(v[:,::-1],km)[1]
    assert max(abs(rev[::-1]-b))<1e-5
   w=estimate_profile(v[0],km)['weights']
   assert abs(tv(b)-q[1].sum())<1e-5 and max(abs(b[[0,-1]]-v[0,[0,-1]]))<1e-6
   out.append(dict(id=r['id'],case=j,up=q[1,0],down=q[1,1],baseline=q[0,0],drift=max(abs(q[1]-ref[1])),old_drift=max(abs(q[0]-ref[0])),w7=w[0],w21=w[2]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:out=[r for a in ex.map(chunk,range(3)) for r in a]
 assert len(out)==4932
 save('stress.csv',out);log=[]
 for name in ['old_drift','drift']:
  for label,cols in [('phase',[1,2,3]),('lateral',[4,5,6]),('density',[7,8])]:
   z=np.array([r[name] for r in out]).reshape(548,9)[:,cols].max(1)
   log.append(dict(method=name,scenario=label,p90=np.percentile(z,90),maximum=max(z),worst=out[np.argmax(z)*9]['id']))
 save('sensitivity.csv',log)
~~~~~

## 早期/JAXA单源/test_j.py

原文 SHA-256 4047c41b324da2e78b7f9c57ae730af15b04480999ce35dd04c45b67fa1e2c68

~~~~~python
import unittest,sys
from unittest.mock import patch
import jaxa as j
from single import np,ROOT,HOME
class Tests(unittest.TestCase):
 def setUp(self):
  self.xy=np.column_stack([np.linspace(0,.12,300),np.zeros(300)])
 def test_flat_and_monotone(self):
  for speed in [0,200,-200,2000]:
   with patch('single.sample',side_effect=lambda p:speed*p[:,0]-40):
    r,pts=j.run([self.xy,self.xy])
    self.assertAlmostEqual(r['up_m']+r['down_m'],.24*abs(speed),places=5)
 def test_reverse(self):
  with patch('single.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   r,a=j.run([self.xy]);q,b=j.run([self.xy[::-1]])
   self.assertAlmostEqual(r['up_m'],q['down_m'],places=6)
   np.testing.assert_allclose([u['profile_m'] for u in a],[u['profile_m'] for u in b[::-1]],rtol=0,atol=1.e-5)
 def test_missing(self):
  with patch('single.sample',side_effect=lambda p:np.full(len(p),np.nan)):
   with self.assertRaises(j.MissingData):j.run([self.xy])
  with patch('single.sample',side_effect=lambda p:np.where(abs(p[:,1])<.00008,5,np.nan)):
   r,_=j.run([self.xy])
   self.assertGreater(r['segments'][0]['missing_neighbour'],0)
 def test_gpx(self):
  def result(h):
   doc=j.ET.fromstring(('<gpx><trk><trkseg>'+''.join(f'<trkpt lat="0" lon="{i/500}"><ele>{i*h}</ele></trkpt>' for i in range(30))+'</trkseg></trk></gpx>').encode())
   with patch.object(j.ET,'parse',return_value=doc),patch('single.sample',side_effect=lambda p:np.sin(320*p[:,0])):
    return j.run_file('unused')
  self.assertEqual(result(123),result(-50))
 def test_only_jaxa(self):
  self.assertTrue(all('aw3d30-v3.2' in m['file'] for m in j.manifest.values()))
  self.assertEqual([len(m['mu']) for m in j.weights],[24]*3)
  self.assertFalse(any(k in sys.modules for k in ('elevation','elevation11','phase','engine3','requests')))
  r,p=j.run_file(ROOT/'官方原版'/'mount-yun_100k-2026.gpx')
  self.assertEqual(r['source'],'JAXA')
  self.assertAlmostEqual(r['up_m'],4448.459901,places=4)
 def test_short(self):
  with patch('single.sample',side_effect=lambda p:p[:,0]*130):
   a,_=j.run([self.xy[:2]]);b,_=j.run([self.xy[:2]],'baseline')
   self.assertEqual(a['up_m'],b['up_m'])
if __name__=='__main__':unittest.main()
~~~~~

## 早期/JAXA单源/trial.py

原文 SHA-256 46d8209bc71be6cf531c190722b63dfcdc48c3cde3b4863bec77ab23494343c4

~~~~~python
from evaluate import *
from jaxa import alternatives
import time,datetime
methods=['baseline','terrain','fixed']
def predictions():
 result={}
 for k,p in np.load('holdout.npz').items():
  h,_=terrain(p[::2]);km=dist(p)[-1]/1000
  for label,y in zip(methods,alternatives(h,km)):result[k+'_'+label]=y
 return result
def freeze():
 assert not P('lock.json').exists() and not P('ign').exists()
 np.savez_compressed('predicted.npz',**predictions())
 files=['single.py','jaxa.py','weights.json','aw3d30.json','trial.py','evaluate.py','fit_j.py','lab.py','select_j.py','holdout.npz','holdout.csv','单源设计.md','predicted.npz','explore_summary.csv']
 dump('lock.json',dict(utc=time.time(),hashes={k:sha(k) for k in files},main='JAXA-only terrain vs JAXA baseline; fixed is diagnostic. Physical validation only, never rank by event labels. >=20 routes with >=90% 500m blocks valid; 10% less mean per-route block error at 80m; paired bootstrap upper bound <0; no regression at 40 and 120m.'))
def check():
 for k,h in load('lock.json')['hashes'].items():assert sha(k)==h,k
def fetch():
 check()
 for i in (1,2):sys.path.insert(0,str(stage(i)))
 import france
 os.chdir(HOME);france.src=P('ign');france.src.mkdir(exist_ok=True);jobs=[]
 for k,p in np.load('holdout.npz').items():jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print(len(jobs),flush=True)
 with france.ThreadPoolExecutor(5) as pool:ans=[r for r in pool.map(france.task,jobs) if r]
 save('ign.csv',ans);print(len(ans));assert len(ans)==len(jobs)
def ref():
 check();meta=read('ign.csv')
 for k,p in np.load('holdout.npz').items():
  arr=[]
  for r in meta:
   if r['index']!=k:continue
   assert sha(r['path'])==r['sha256'] and len(arr)==int(r['start'])
   assert datetime.datetime.fromisoformat(r['utc']).timestamp()>load('lock.json')['utc']
   a=load(r['path'])['elevations'];assert len(a)==int(r['n'])
   for u in a:
    assert max(abs(p[len(arr)]-[u['lon'],u['lat']]))<1e-6
    arr.append(u['z'] if u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
  assert len(arr)==len(p)
  yield k,np.array(arr)
def assess():
 scores=[];agg=[];d=np.load('predicted.npz')
 for k,z in ref():
  for span in [40,80,120]:
   for name in methods:
    scores.append(dict(key=k,method=name,span=span,**measure(z,d[k+'_'+name],span//10+1)))
 for span in [40,80,120]:
  for name in methods:
   q=[r for r in scores if r['method']==name and r['span']==span and r['valid']>=.9*r['n']]
   e=np.array([r['mae'] for r in q])
   if name=='baseline':a=e
   lo,hi=np.percentile(np.random.default_rng(243).choice(e-a,size=(10000,len(a))).mean(1),[2.5,97.5])
   agg.append(dict(span=span,method=name,n=len(q),mae=e.mean(),gain_pct=100*(1-e.mean()/a.mean()),lo=lo,hi=hi,wins=sum(e<a),route=np.nanmean([r['route'] for r in q]),**{k:sum(r[k] for r in q) for k in ['true','predicted','hits','short','short_hits']}))
 save('physical.csv',scores);save('summary.csv',agg)
if __name__=='__main__':{'freeze':freeze,'fetch':fetch,'assess':assess}[sys.argv[1]]()
~~~~~

## 早期/JAXA单源/verify_j.py

原文 SHA-256 d5775cf42ff47dc5faaa8397be974e8c35f5f11a3aedb8f7d008e26fc00ab5bd

~~~~~python
from trial import *
from replay import catalog
import re
def verify(exhaustive):
 if not __debug__:raise RuntimeError('run without -O')
 os.chdir(HOME);check()
 manifest=load('manifest.json')
 for f,h in manifest.items():
  assert Path(f).resolve().is_relative_to(HOME) and sha(f)==h,f
 for f in re.findall(r'\]\(([^)]+)\)',Path('研究报告.md').read_text(encoding='utf8')):
  assert Path(f).is_file(),f
 cases=read('官方异常台账.csv');full=read('全量证据.csv')
 assert len(set(r['问题ID'] for r in cases))==len(cases)
 assert len(full)==648 and len(read('replay.csv'))==629
 assert len(read('stress.csv'))==4932 and len(list(ref()))==29
 assert len({r['key'] for r in read('references.csv')})==sum(bool(r['测绘来源']) for r in full)
 assert len(read('full_routes.csv'))==4*sum(bool(r['测绘来源']) and r['范围']!='预告' for r in full)
 for r in full:
  if r['测绘来源']:
   assert (W/r['证据路径']).is_file() or (P(r['证据路径']).name=='nice.csv' and P('nice.csv').is_file())
   for label in ['升','降']:
    assert abs(float(r['官方减测绘'+label])-(float(r['官方'+label])-float(r['测绘80米'+label])))<=.011
 for r in read('nice.csv'):assert sha(r['path'])==r['sha256']
 if HOME.parent==W:
  assert (W/'官方数据异常台账.md').read_bytes().startswith(P('ledger.snapshot').read_bytes())
  for f in re.findall(r'\]\(([^)]+)\)',P('ledger.snapshot').read_text(encoding='utf8')):
   if not f.startswith('https:'):assert (W/f).is_file(),f
 print('OK',len(manifest),'files',len(cases),'issues',flush=True)
 if exhaustive:
  for r in full:assert sha(ROOT/r['原件'])==r['原件哈希']
  old=np.load('predicted.npz');v=predictions()
  assert set(v)==set(old.files)
  e=max(max(abs(v[k]-old[k])) for k in v);assert e<1.e-6
  print('verified',len(full),'file digests and',len(v),'profiles, maximum error',e)
if __name__=='__main__':verify('--full' in sys.argv)
~~~~~

## 早期/recheck241.py

同文位置 后期/recheck241.py

原文 SHA-256 fc75160a2aedc17aa7ec5648b4a52af2aa05052a546908c307774c22e3d7dd81

~~~~~python
"""In-memory CSV serialization for exact replays of study 65, including optional cells."""
from pathlib import Path
import csv,io,json,hashlib,sys
P=Path(__file__).resolve().parent
R=P if P.name=='高程研究'else Path('<local-path>')
folder=R/'1.5.0研究-65'
def sha(f):
 assert f.resolve()==f
 return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
 assert __debug__ and sys.flags.dont_write_bytecode
 f=folder/'研究清单241.json'
 assert sha(f)=='4f9bc65e8876a1860848a64e43406f91eecb9658ab91d8913a012ee4a7b14e8e'
 files=json.loads(f.read_bytes())
 for k,h in files.items():assert sha(folder/k)==h,k
 sys.path.insert(0,str(folder))
 import scale239
 assert Path(scale239.__file__).resolve()==folder/'scale239.py'
 counts={}
 def verify(k,rows):
  expected=files[k]
  tmp=io.StringIO(newline='')
  w=csv.DictWriter(tmp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  digest=hashlib.sha256(tmp.getvalue().encode('utf8')).hexdigest()
  assert digest==expected and k not in counts,k
  counts[k]=sum(v is None for row in rows for v in row.values())
  return digest
 # Replay the original computation unchanged, compare the actual CSV wire representation.
 scale239.table=verify
 scale239.main()
 assert counts=={'尺度交集239.csv':441,'尺度交集分组239.csv':0}
 for k,h in files.items():assert sha(folder/k)==h,k
 print('239 verified',counts)
if __name__=='__main__':main()
~~~~~

## 早期/verify_pack86.py

同文位置 后期/verify_pack86.py

原文 SHA-256 50a4d4202a9b5dc818f5fba48baf378f95549a48bc91bafd3474c74fab72653a

~~~~~python
"""Version 1.0.1. Resolve previous inputs by hash without modifying sealed scripts."""
from pathlib import Path
import sys,hashlib,json,importlib.util
ROOT=Path(sys.argv[1]).resolve()if len(sys.argv)>1 else Path(__file__).resolve().parent
P=ROOT/'1.5.0研究-86'
def matches(f,h):
 if f.resolve()!=f or not f.is_file():return False
 with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()==h
def resolve(name,h):
 assert __debug__ and name==Path(name).name
 f=P/name
 if f.exists():
  assert matches(f,h),name
  return f
 for j in (20,39,60,61,15,21,53,72,75,12,13,14,77,78):
  f=ROOT/f'1.5.0研究-{j}'/name
  if matches(f,h):return f
 raise ValueError(name)
def run():
 f=P/'研究清单327.json'
 assert __debug__ and matches(f,'2c11bd1765dec43917de76048c59f259d1a1983324976bf69379e09012ddc2a7')
 manifest=json.loads(f.read_bytes())
 for k,h in manifest.items():assert matches(P/k,h),k
 for i,key,entry in [(326,'922baf692c36e73a1877f1b9890c48a679f6ff50611cf2c54cbd63aed78686d8','audit'),(327,'4509b64bb2e7a2867b7150e6bfe1a670b514a5734485f7ec10a47808877c6970','run')]:
  name=f'audit{i}.py';path=resolve(name,manifest[name])
  spec=importlib.util.spec_from_file_location('audit'+str(i),path)
  worker=importlib.util.module_from_spec(spec);spec.loader.exec_module(worker)
  assert worker.P==P
  worker.check=resolve
  getattr(worker,entry)(key)
 print('86 verified',len(manifest))
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/board.py

原文 SHA-256 409cc69fef7504b0cab90199069e35177a039e1c404f231511b373fb5bdf8184

~~~~~python
"""Generate a self-contained course comparison from the frozen predictions."""
from project_cn import *
from collections import defaultdict
def render(ground=None):
 ground=ground or {}
 verify()
 z=read('中国41条逐线.csv');v=np.load('predictions.npz');hk=np.load('hk5.npz')
 blocks=defaultdict(list)
 for x in read('中国分块.csv'):blocks[x['编号']].append(x)
 data=[]
 for r,q in zip(meta(),z):
  k=r['index'];assert q['编号']==r['id']
  y=[v[f'{src}_{k}_4'] for src in ['JAXA','NASA']]
  if k in hk:y.append(smooth(hk[k],'tri',9))
  if k in ground:
   assert k in hk and np.isfinite(ground[k]).all()
   y.append(smooth(ground[k],'tri',9))
  assert all(np.isfinite(h).all() for h in y)
  b=blocks[r['id']]
  t=np.stack([parts(h,25 if j<2 else 50) for j,h in enumerate(y)],axis=1)
  totals=np.stack([pair(h,tv(h)) for h in y])
  np.testing.assert_allclose(t.sum(axis=0),totals,rtol=0,atol=1e-5)
  for j,name in enumerate(['JAXA','NASA','地表参考'][:len(y)]):
   np.testing.assert_allclose(t[:,j,:],[[float(a[name+c]) for c in '升降'] for a in b],atol=1e-6)
  pos=[[round(float(a[c]),6) for c in ['起点公里','终点公里','经度','纬度']] for a in b]
  data.append(dict(id=q['编号'],title=q['赛事']+' · '+q['组别'],diff=round(float(q['两源最大方向差']),3),off=[int(float(q['官方'+c])) for c in '升降'],p=pos,b=t.round(4).tolist(),total=totals.round(3).tolist(),z=[h.round(1).tolist() for h in y]))
 assert len(data)==41 and sum(len(u['b']) for u in data)==3706
 js=json.dumps(sorted(data,key=lambda u:-u['diff']),ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
 return (HERE_CN/'对照模板.html').read_text(encoding='utf8').replace('/*DATA*/[]',js)
if __name__=='__main__':
 os.chdir(HERE_CN)
 (HERE_CN/'中国赛道对照.html').write_text(render(),encoding='utf8')
~~~~~

## 早期/中国赛道验证/bump.py

原文 SHA-256 878e6760de371a316b2493f45a03fcefb32879e580d23d5a32b27221c460d9b4

~~~~~python
"""Candidate only. A direct test of large isolated local maxima."""
import numpy as np
from scipy.signal import find_peaks
def clip_peaks(y,h,mode):
 if mode==0:return y.copy()
 z=y.copy();g=h[13:38].reshape(5,5,-1)
 ids,info=find_peaks(y,prominence=15,wlen=15,plateau_size=(1,None))
 # Treat both sides and both even-plateau centres symmetrically.
 for j,k in enumerate(ids):
  l,r=info['left_bases'][j],info['right_bases'][j]
  if info['plateau_sizes'][j]>1:continue
  a=g[:,:,k];grad=np.r_[np.diff(a,axis=0).ravel(),np.diff(a,axis=1).ravel()]
  jump=np.max(abs(grad));level=(np.abs(grad)<=5).mean()
  if jump<35:continue
  if mode>=2 and (level<.25 or np.ptp(a)<65):continue
  if mode>=3 and (jump<43 or level<.35 or h[0,k]-y[k]<8):continue
  cap=y[k]-.8*info['prominences'][j]
  while l<k and y[l+1]<=cap:l+=1
  while r>k and y[r-1]<=cap:r-=1
  z[l:r+1]=np.minimum(z[l:r+1],cap)
 return z
~~~~~

## 早期/中国赛道验证/china.py

原文 SHA-256 8e14d95336768af52f92a10f76aff49618e488bce400f1ce7ba8857a85011bfe

~~~~~python
from pathlib import Path as P
import os,sys
HERE=P(__file__).resolve().parent
D=(HERE.parent if HERE.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-04'
sys.path.insert(0,str(D))
from lab4 import *
HERE=P(__file__).resolve().parent
import model4
from comparator import nsample
if (HERE/'deps').is_dir():sys.path.insert(0,str(HERE/'deps'))
import pyproj
hk=pyproj.Transformer.from_crs(4326,2326,always_xy=True)
def project(p):return np.column_stack(hk.transform(*p.T))
def meta():
 return [r for r in rows if r['region']=='中国']
def index():
 a={}
 for t in load('dtm.geojson')['features']:
  p=project(np.array(t['geometry']['coordinates'][0]))
  x,y=p.min(0);xx,yy=p.max(0)
  assert abs(xx-x-750)<.1 and abs(yy-y-600)<.1
  a[t['properties']['TILE_NAME']]=dict(x=x,y=y,url=t['properties']['URL'])
 return a
def select():
 data=index()
 x0=min(t['x'] for t in data.values());y0=min(t['y'] for t in data.values())
 x0=round(x0);y0=round(y0)
 mapping={}
 for k,v in data.items():
  col,row=round((v['x']-x0)/750),round((v['y']-y0)/600)
  assert abs(x0+750*col-v['x'])<1 and abs(y0+600*row-v['y'])<1
  mapping[col,row]=k
 chosen={};pdb=np.load('points.npz')
 for r in meta():
  if '香港' not in r['event']:continue
  k=r['index'];p=project(pdb[k])
  for dx in [-6,6]:
   for dy in [-6,6]:
    for key in np.unique(np.floor((p-[x0-dx,y0-dy])/[750,600]).astype(int),axis=0):
     if tuple(key) not in mapping:print(k,'uncovered',key);continue
     name=mapping[tuple(key)]
     chosen[name]=dict(tile=name,x=x0+int(key[0])*750,y=y0+int(key[1])*600,url=data[name]['url'])
 v=sorted(chosen.values(),key=lambda a:a['tile'])
 save('needed.csv',v);print(len(v),v[0],v[-1]);print(hk.description,hk.accuracy)
def predict():
 for f,h in load(D/'manifest.json').items():assert sha(D/f)==h
 cases={r['编号']:r for r in read(ROOT/'index.csv')};old={(r['key'],r['source']):r for r in read(D/'replay.csv')}
 stats=[];pts={};v={}
 for r in meta():
  q=cases[r['id']];k=r['index']
  assert sha(ROOT/q['文件'])==r['hash']
  lines=segments(ROOT/q['文件']);assert len(lines)==1
  xy=lines[0];d=dist(xy);km=d[-1]/1000
  p=pts[k]=np.column_stack([np.interp(np.linspace(0,d[-1],round(d[-1]/20)*2+1),d,y) for y in xy.T])
  for s in ['JAXA','NASA']:
   h,m=model4.field(p[::2]) if s=='JAXA' else model4.field(p[::2],nsample,(0,0))
   u=[baseline(h,km),jaxa.alternatives(h[:5],km)[1],E.profile(h[:13],km)[1],V3.profile(h[:38],km)[1],model4.profile(h,km)[1]]
   for i,y in enumerate(u):
    v[f'{s}_{k}_{i}']=y
    a,b=pair(y,tv(y))
    if i==4:assert max(abs(a-float(old[k,s]['80up'])),abs(b-float(old[k,s]['80down'])))<1e-5
    stats.append(dict(key=k,id=r['id'],event=r['event'],km=km,source=s,model=i,up=a,down=b,missing=m))
 return pts,v,stats
if __name__=='__main__':
 if 'select' in sys.argv:select()
 else:
  assert not P('lock.json').exists()
  pts,v,stats=predict()
  np.savez_compressed('points.npz',**pts);np.savez_compressed('predictions.npz',**v)
  save('forecast.csv',stats)
  print('profiles',len(v),flush=True)
  seal('lock.json',['china.py','验证设计.md','forecast.csv','points.npz','predictions.npz','dtm.geojson'])
  select()
~~~~~

## 早期/中国赛道验证/findings.py

原文 SHA-256 6af9943adc4084d1ef7843a1c78662a153962400dffb434cae8ac79e296ed53d

~~~~~python
from project_cn import *
from collections import Counter
def run():
 verify()
 z=read('中国41条逐线.csv');v=np.load('predictions.npz');p=np.load('points.npz')
 hk=np.load('hk5.npz');det=[];segs=[];allvals=[];flags=[]
 for r,q in zip(meta(),z):
  k=r['index'];assert q['编号']==r['id']
  assert q['官方升'] and q['官方降']
  g='香港' if k in hk else '台湾' if r['event'].startswith('台湾') else '内地'
  off=np.array([float(q['官方升']),float(q['官方降'])])
  y=[v[f'{s}_{k}_4'] for s in ['JAXA','NASA']];m=np.array([pair(a,tv(a)) for a in y])
  l,t=map(parts,y);diff=l-t
  blocks=abs(diff).max(1);j=blocks.argmax()
  xy=p[k];idx=min(int(50*j+25),len(xy)-1);u=np.maximum(0,diff[:,0]).sum();d=np.maximum(0,-diff[:,0]).sum()
  pos=[float(r['km'])*i*50/(len(xy)-1) for i in (j,j+1)]
  out=dict(编号=q['编号'],区域=g,赛事=q['赛事'],组别=q['组别'],差异最大区间起点公里=pos[0],终点公里=min(float(r['km']),pos[1]),经度=xy[idx,0],纬度=xy[idx,1],最大局部差=blocks[j],JAXA分块爬升=l[j,0],NASA分块爬升=t[j,0],JAXA分块下降=l[j,1],NASA分块下降=t[j,1],两源分块差均值=blocks.mean(),爬升局部正差和=u,爬升局部负差绝对值和=d,爬升全程差=u-d,官方净高差=off[0]-off[1],JAXA净高差=m[0,0]-m[0,1],NASA净高差=m[1,0]-m[1,1])
  det.append(out)
  delta=m-off;drift=np.array([float(q[a]) for a in ['JAXA相位','JAXA横移','JAXA点距']])
  allvals.append((g,*np.abs(delta).max(1),np.abs(m[0]-m[1]).max(),*drift))
  neterror=delta[:,0]-delta[:,1]
  if min(abs(neterror))>20 and np.prod(neterror)>0:
   flags.append(dict(编号=q['编号'],项='两源净高差同向偏离官方超过20米',两源相对净差=neterror.tolist(),出处=q['官方来源']))
  for i in range(len(t)):
   start=50*i;end=min(50*(i+1),len(xy)-1)
   if k in hk:
    if i==0:s=parts(smooth(hk[k],'tri',9),50)
    a,b=s[i]
   else:a=b=''
   mpt=xy[(start+end)//2]
   segs.append(dict(编号=q['编号'],起点公里=float(r['km'])*start/(len(xy)-1),终点公里=float(r['km'])*end/(len(xy)-1),经度=mpt[0],纬度=mpt[1],JAXA升=l[i,0],JAXA降=l[i,1],NASA升=t[i,0],NASA降=t[i,1],两源最大差=blocks[i],地表参考升=a,地表参考降=b))
 save('分歧最大路段.csv',sorted(det,key=lambda a:-a['最大局部差']));save('中国分块.csv',segs)
 info=[]
 for g in ['全部','内地','香港','台湾']:
  a=np.array([u[1:] for u in allvals if u[0]==g or g=='全部'])
  info.append(dict(区域=g,条数=len(a),JAXA与官方平均差=a[:,0].mean(),NASA与官方平均差=a[:,1].mean(),两源平均差=a[:,2].mean(),两源差中位数=np.median(a[:,2]),两源差最大值=a[:,2].max(),JAXA相位P90=np.percentile(a[:,3],90),JAXA横移P90=np.percentile(a[:,4],90),JAXA点距P90=np.percentile(a[:,5],90)))
 save('地区概览.csv',info)
 dump('净差线索.json',flags);print(len(flags),flags[:3],len(segs))
 for r in info:print(*[round(v,2) if not isinstance(v,str) else v for v in r.values()])
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/follow_regional.py

原文 SHA-256 1054843000a04f9436480616476d6b1206705891ab03ea7adfb427946ca34043

~~~~~python
"""Finite, local-only follow-up on the Hong Kong acquisition. No scheduler."""
from pathlib import Path
import sys,time,os,subprocess,json,hashlib
base=Path(__file__).resolve().parent
results=base/'激光验证'
stage5=base.parent/'JAXA单源-05'
statefile=results/'进度.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def execute(f,h):
 assert f.resolve()==f and digest(f)==h
 subprocess.run([sys.executable,'-B',str(f)],cwd=f.parent,check=True,timeout=600,stdin=subprocess.DEVNULL)
def snapshot():
 return json.loads(statefile.read_text(encoding='utf8'))
def run():
 assert base.resolve()==base and results.resolve()==results and stage5.resolve()==stage5
 last=-1
 for _ in range(365):
  status=snapshot()
  ending=status['state']!='进行中'
  if ending or status['verified']>=last+15:
   print(time.ctime(),status['verified'],status['state'],flush=True)
   execute(base/'regional.py','5f4c19645f66764af19a4af80e9c5d9707b9e832e7333fe70443837062da7fdd')
   last=status['verified']
  if ending:
   if status['verified']!=311:raise RuntimeError('incomplete acquisition')
   manifest=stage5/'manifest5.json'
   assert digest(manifest)=='3507734065ea8a6a2adfc5a552075cce132372b48cc7047f4449a52de55f70a3'
   for f,h in json.loads(manifest.read_text(encoding='utf8')).items():assert digest(stage5/f)==h
   for f in ['details5.csv','summary5.csv']:assert (stage5/f).resolve()==stage5/f
   execute(stage5/'evaluate5.py','92f042f49da55f4eade067c746f31935b644ed089d528fe0070cfe63b32c78c8')
   execute(stage5/'verify5.py','cc3ed1a7bb07da72952917a3e79f47728ede359524ac07f779eb4fcda3cfdc76')
   print('PASS',time.ctime(),flush=True);return
  if time.time()-statefile.stat().st_mtime>2100:raise RuntimeError('stale download status')
  time.sleep(120)
 raise TimeoutError('watch limit reached')
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/hk5.py

原文 SHA-256 ed663998c6acf43d5f06257cbda995af340055c207cfe72e3e258462354b37e9

~~~~~python
from china import *
import zipfile
def grid5():
 with zipfile.ZipFile('hk.zip') as f, f.open('Whole_HK_DTM_5m.asc') as src:
  meta={}
  for _ in range(6):
   a,b=src.readline().decode().split();meta[a]=float(b)
  assert meta==dict(ncols=12751,nrows=9601,xllcorner=799997.5,yllcorner=799997.5,cellsize=5,NODATA_value=-9999)
  d=np.empty((9601,12751),np.int16)
  for j,b in enumerate(src):
   a=np.fromstring(b,sep=' ',dtype=np.int16)
   assert len(a)==12751
   d[j]=a
  assert j==9600
 return d
def elevation(d,p):
 u=(p[:,0]-800000)/5;v=9600-(p[:,1]-800000)/5
 i=np.floor(u).astype(int);j=np.floor(v).astype(int)
 assert min(i)>=0 and min(j)>=0 and max(i)+1<d.shape[1] and max(j)+1<d.shape[0]
 z=np.zeros(len(u))
 for a in [0,1]:
  for b in [0,1]:
   val=d[j+b,i+a];w=(1-abs(u-i-a))*(1-abs(v-j-b))
   z+=np.where((val==-9999)&(w>0),np.nan,val*w)
 return z
def hkcases():
 p=np.load('points.npz')
 return {r['index']:project(p[r['index']]) for r in meta() if '香港' in r['event']}
def run():
 check('lock.json')
 d=grid5();out={};log=[]
 print(d.min(),d.max())
 for k,xy in hkcases().items():
  z=elevation(d,xy);out[k]=z
  a=np.gradient(xy,axis=0);n=np.column_stack([-a[:,1],a[:,0]])/np.maximum(np.linalg.norm(a,axis=1)[:,None],1e-10)
  n[[0,-1]]=0
  for key,offset in [('line',0),('left',5),('right',-5)]:
   t=elevation(d,xy+offset*n)
   for span in ([0,40,80,120] if not offset else [80]):
    y=smooth(t,'tri',span//10+1);up,down=pair(y,tv(y)) if np.isfinite(t).all() else ('','')
    log.append(dict(key=k,case=key,span=span,up=up,down=down,samples=len(z),missing=sum(~np.isfinite(t)),zero=sum(t==0),min=np.nanmin(t),max=np.nanmax(t)))
 save('surface.csv',log);np.savez_compressed('hk5.npz',**out)
 dump('transform.json',dict(source=4326,target=2326,pyproj=pyproj.__version__,proj=pyproj.proj_version_str,operation=hk.description,pipeline=hk.definition,accuracy_m=hk.accuracy))
 print('routes',len(out))
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/lidar.py

原文 SHA-256 d37a343fc35dd8633a7289c30ef2f9dd314d36e4bab998eeadd44cab91e823c8

~~~~~python
"""Public CEDD 2020 DTM validation. Model predictions remain frozen."""
from score_cn import score,audit
from project_cn import *
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import io,zipfile,time,requests,threading,re,traceback
from PIL import Image
from urllib.parse import urlsplit
BASE=HERE_CN
folder=BASE/'激光验证'
tiles=folder/'tiles'
logfile=folder/'进度.json'
def utc():return datetime.now(timezone.utc).isoformat()
def write_text(file,text):
 tmp=file.with_suffix(file.suffix+'.tmp')
 if tmp.is_symlink() or file.is_symlink():raise ValueError('link')
 tmp.write_text(text,encoding='utf8')
 for i in range(6):
  try:tmp.replace(file);return
  except PermissionError:time.sleep(1)
 raise PermissionError(file)
def write_json(file,data):write_text(file,json.dumps(data,ensure_ascii=False,indent=1))
def table(name,records):
 if not records:return
 f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
 write_text(folder/name,'\ufeff'+f.getvalue())
def validate_tile(f,r):
 with zipfile.ZipFile(f) as zz:
  names=[a for a in zz.infolist() if a.filename.lower().endswith(('.tif','.tiff'))]
  assert len(names)==1 and names[0].file_size<25*1024*1024 and r['tile'] in names[0].filename
  with Image.open(io.BytesIO(zz.read(names[0]))) as im:
   assert im.size==(1500,1200) and im.mode=='F'
   scale=im.tag_v2[33550];pt=im.tag_v2[33922]
   assert np.allclose([*scale[:2],*pt[:2],*pt[3:5]],[.5,.5,0,0,int(r['x']),int(r['y'])+600],rtol=0,atol=1.e-4)
   a=np.array(im)
   nodata=im.tag_v2.get(42113)
   if nodata is not None:a[a==float(nodata)]=np.nan
   a[(a< -100)|(a>1200)]=np.nan
   return a
def worklist():
 q=read('schedule.csv')
 assert len(q)==311 and len(set(r['tile'] for r in q))==311
 valid={v['properties']['TILE_NAME']:v['properties']['URL'] for v in load('dtm.geojson')['features']}
 for r in q:
  assert re.fullmatch('[0-9A-Z]+',r['tile']) and r['url']==valid[r['tile']]
  assert r['url'].startswith('https://bulkdata.csdi.gov.hk/cedd/lidar/2020dtm/') and r['url'].endswith('.zip')
 return q
def arrange(ps,items):
 # Assign each 0.5 m cell centre to the correct 750 by 600 m sheet.
 groups={};x0=min(int(r['x']) for r in items);y0=min(int(r['y']) for r in items)
 mesh={(int(r['x']),int(r['y'])):r['tile'] for r in items}
 for k,p in ps.items():
  u,v=(p*2-.5).T
  for dx in (0,1):
   for dy in (0,1):
    i=np.floor(u).astype(int)+dx;j=np.floor(v).astype(int)+dy
    w=(1-abs(u-i))*(1-abs(v-j))
    left=x0+((i-2*x0)//1500)*750;bottom=y0+((j-2*y0)//1200)*600
    col=i-left*2;row=1199-(j-bottom*2)
    for x,y in set(zip(left,bottom)):
     tile=mesh[int(x),int(y)]
     m=np.flatnonzero((left==x)&(bottom==y)&(w>0))
     if len(m):groups.setdefault(tile,[]).append((k,m,row[m],col[m],w[m]))
 return groups
class Sampling:
 def __init__(self,items):
  ps=dict(np.load('projected.npz'));self.groups=arrange(ps,items)
  self.values={k:np.zeros(len(p)) for k,p in ps.items()}
  self.weights={k:np.zeros(len(p)) for k,p in ps.items()}
  self.seen={}
 def add(self,f,r):
  k=r['tile'];assert k not in self.seen
  a=validate_tile(f,r)
  meta=dict(**r,file='tiles/'+f.name,sha256=sha(f),bytes=f.stat().st_size,utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat(),valid=int(np.isfinite(a).sum()))
  for key,m,j,i,w in self.groups.get(k,[]):
   val=a[j,i]
   self.values[key][m]+=np.nan_to_num(val)*w
   self.weights[key][m]+=np.isfinite(val)*w
  self.seen[k]=meta
 def sample(self):
  return {k:np.where(np.isclose(self.weights[k],1,atol=1.e-9,rtol=0),v,np.nan) for k,v in self.values.items()}
 def report(self,state,errors,initial):
  db=self.sample();rec=[]
  for r in meta():
   k=r['index']
   if k not in db:continue
   z=db[k];n=sum(np.isfinite(z))
   rec.append(dict(编号=r['id'],赛事=r['event'],有效点=int(n),总点数=len(z),覆盖率=round(float(n/len(z)),5),完整='是' if n==len(z) else '否'))
  table('覆盖.csv',rec);table('图幅.csv',list(self.seen.values()))
  # Never use a partial route as a complete race total. Primary release only on full routes.
  complete={k:z for k,z in db.items() if np.isfinite(z).all()}
  status=dict(started_utc=initial,updated_utc=utc(),state=state,verified=len(self.seen),target=311,bytes=sum(r['bytes'] for r in self.seen.values()),valid=sum(r['有效点'] for r in rec),total=sum(r['总点数'] for r in rec),full=len(complete),failures=errors)
  text=['# 香港 2020 激光测量地形复核','',f"状态 {state}，已校验 {status['verified']} / 311 幅，完整路线 {len(complete)} / 16，时间 {status['updated_utc']}。",'','[图幅覆盖](覆盖.csv) · [状态与失败记录](进度.json)','', '主表仅计全部参考点有效的路线。逐步取得的赛道顺序偏向短路线，此处的中途结果不可外推。0.5 米为栅格间距，不能代表垂直精度。']
  if complete:
   scores,refs,summary=score(complete)
   table('逐线得分.csv',scores);table('测绘升降.csv',refs);table('各轮比较.csv',summary)
   issues=audit(refs)
   for q in issues:
    q['核查ID']='HK2020-'+q['编号'] if q['判读']!='80 米未超限' else ''
    q['处置']='待核版本及通行面，不按官方数字调参' if q['核查ID'] else '保留测绘读数'
   table('官方复核.csv',issues)
   text+=['','[各轮比较](各轮比较.csv) · [逐线结果](逐线得分.csv) · [官方资料复核](官方复核.csv) · [图幅哈希](图幅.csv)','', '80 米参考，误差单位为米。分块取每约 500 米升降两项的较大绝对误差，每条路线等权。','', '|来源|轮次|分块误差|全程误差|短峰谷命中|','|---|---|---:|---:|---:|']
   for r in summary:
    if r['span']==80:text.append("|{}|{}|{:.3f}|{:.2f}|{}/{}|".format(r['source'],r['model'] or '原基线',r['mae'],r['total_mae'],r['short_hits'],r['short']))
   text+=['','仅记录超出复核门槛的疑点。路线版本、桥隧和定位误差尚未消除。']
  write_text(folder/'最新结果.md','\n'.join(text)+'\n')
  write_json(logfile,status)
def download(r):
 f=tiles/(r['tile']+'.zip')
 if f.exists():return f
 part=f.with_suffix('.part')
 if f.is_symlink() or part.is_symlink():raise ValueError('link')
 for trial in range(3):
  try:
   with requests.get(r['url'],stream=True,timeout=(15,75),allow_redirects=False) as resp:
    resp.raise_for_status();assert resp.status_code==200
    with part.open('wb') as h:
     for b in resp.iter_content(65536):
      h.write(b)
      if h.tell()>25000000:raise ValueError('oversized')
   validate_tile(part,r)
   part.rename(f);return f
  except Exception as e:
   if trial==2:raise
   time.sleep(5*2**trial)
def run():
 os.chdir(BASE);verify();items=worklist()
 for path in [folder,tiles]:
  if path.resolve()!=path or path.is_symlink() or path.is_junction():raise ValueError(path)
  path.mkdir(exist_ok=True)
 if '--offline' not in sys.argv:
  import msvcrt
  gate=(folder/'worker.lock').open('a+b')
  gate.seek(0)
  msvcrt.locking(gate.fileno(),msvcrt.LK_NBLCK,1)
 known={r['tile']:r['sha256'] for r in read(folder/'图幅.csv')} if (folder/'图幅.csv').exists() else {}
 data=Sampling(items);errors={};start=utc();todo=[]
 for r in items:
  f=tiles/(r['tile']+'.zip')
  if f.exists():
   if r['tile'] in known:assert sha(f)==known[r['tile']]
   data.add(f,r)
  else:todo.append(r)
 if '--offline' in sys.argv:
  print('verified',len(data.seen),'complete',sum(np.isfinite(z).all() for z in data.sample().values()));return
 data.report('进行中',errors,start)
 # Pending seed sheets can arrive from the earlier request. Fetch missing ones at the end.
 seeds={r['tile'] for r in items[:11]}|{'10SW12A'}
 todo.sort(key=lambda r:r['tile'] in seeds)
 with ThreadPoolExecutor(8) as pool:
  tasks={pool.submit(download,r):r for r in todo}
  while tasks:
   done,_=wait(tasks,timeout=45,return_when=FIRST_COMPLETED)
   for t in done:
    r=tasks.pop(t)
    try:
     f=t.result()
     if r['tile'] not in data.seen:data.add(f,r)
    except Exception as exc:errors[r['tile']]=type(exc).__name__+' '+str(exc)[:140]
   for r in items:
    if r['tile'] not in seeds or r['tile'] in data.seen:continue
    f=tiles/(r['tile']+'.zip')
    if f.exists():data.add(f,r)
   data.report('进行中',errors,start)
 data.report('已完成' if len(data.seen)==311 else '存在缺图',errors,start)
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/priorities.py

原文 SHA-256 2c5c1816027f0ce26332f0d6c4cd28670f6f77be55e95c9f3f0b594f6bbd9009

~~~~~python
from china import *
def priorities():
 v=read('needed.csv')
 xy=np.array([[float(r['x']),float(r['y'])] for r in v])
 order=[];u=np.load('points.npz');seen=set()
 keys=['30','27','32','37','28','38','35','25','29','36','33','39','34','26','40','31']
 for k in keys:
  p=project(u[k]);mask=set()
  for i,(x,y) in enumerate(xy):
   if np.any((p[:,0]>=x-6)&(p[:,0]<=x+756)&(p[:,1]>=y-6)&(p[:,1]<=y+606)):mask.add(i)
  print(k,len(mask),len(mask-seen))
  order.extend(sorted(mask-seen));seen.update(mask)
 order.extend(sorted(set(range(len(v)))-seen))
 return [v[i] for i in order]
if __name__=='__main__':save('schedule.csv',priorities())
~~~~~

## 早期/中国赛道验证/project_cn.py

原文 SHA-256 fe704d9ea99aadcf3c1fe96057f31b4051500f8f6c12f1cc70562cf90d6f33fd

~~~~~python
from pathlib import Path as P
import sys,os
HERE_CN=P(__file__).resolve().parent
D=(HERE_CN.parent if HERE_CN.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-04'
sys.path.insert(0,str(D))
from lab4 import *
def meta():return [r for r in rows if r['region']=='中国']
def verify():
 check('lock.json')
 for path,d in load('input.json').items():assert sha(path)==d,path
 for p,d in load(D/'manifest.json').items():assert sha(D/p)==d,p
~~~~~

## 早期/中国赛道验证/rank_cn.py

原文 SHA-256 892486c785ef4f2543dc293410f2bd351e257e20b0c76c0f241af94aa6a40f9c

~~~~~python
"""Offline research-only review ordering, never alters elevation."""
from project_cn import *
import model4
def feats(h,y):
 a=h[13:38].reshape(5,5,-1)
 dx=np.diff(a,axis=0);dy=np.diff(a,axis=1)
 g=np.vstack((dx.reshape(20,-1),dy.reshape(20,-1)))
 cur=np.vstack((np.diff(dx,axis=0).reshape(15,-1),np.diff(dy,axis=1).reshape(15,-1)))
 f=np.vstack([np.abs(h[0]-y),np.abs(blur(y,2)-y),np.abs(blur(y,5)-y),np.abs(np.gradient(y)),np.abs(np.gradient(np.gradient(y))),np.ptp(h[13:38],axis=0),np.std(h[1:5],axis=0),np.abs(g).max(0),g.std(0),np.abs(cur).max(0),cur.std(0),np.abs(g).mean(0),h[13:38].mean(0)-h[0]])
 v=[]
 for i in range(0,len(y)-1,25):
  block=y[i:i+26];s=f[:,i:i+26]
  v.append(np.r_[tv(block),np.ptp(block),abs(block[-1]-block[0]),tv(block)-np.ptp(block),len(block),s.mean(1),s.std(1),np.max(abs(s),axis=1)])
 x=np.array(v)
 return np.sign(x)*np.log1p(abs(x))
def errors(z,y):return abs(parts(smooth(z,'tri',9),50)-parts(y)).max(1)
def fit():
 db=np.load(D/'validated.npz');xs=[];ys=[];ws=[]
 for r in read(D/'data.csv'):
  if r['train']!='1':continue
  k=r['key'];h=db[k];z=db[k+'_z']
  y=model4.profile(h,float(r['km']))[1]
  err=errors(z,y);ok=np.isfinite(err)
  if not ok.any():continue
  xs.append(feats(h,y)[ok]);ys.extend(np.log1p(err[ok]));ws.extend(np.full(ok.sum(),1/ok.sum()))
 x=np.vstack(xs);w=np.array(ws)/sum(ws);mu=w@x;sd=np.sqrt(w@((x-mu)**2))+.0001
 x=(x-mu)/sd
 coef=np.linalg.solve((x.T*w)@x+.01*np.eye(x.shape[1]),(x.T*w)@ys)
 return dict(n=len(xs),blocks=len(x),mu=mu.tolist(),sd=sd.tolist(),coef=coef.tolist())
def priority(h,y,params):
 x=feats(h,y)
 return ((x-params['mu'])/params['sd'])@params['coef']
def rank(x):
 return np.argsort(np.argsort(-x,kind='stable'))+1
def metric(group,key,src,y,z,p):
 e=errors(z,y);ok=np.isfinite(e)
 if ok.sum()<5 or ok.mean()<.9:return []
 e=e[ok];size=(len(e)+4)//5
 rows1=[]
 for kind,x in [('起伏',parts(y).sum(1)),('预测',p)]:
  top=rank(x[ok])<=size
  rows1.append(dict(group=group,key=key,source=src,method=kind,n=len(e),chosen=size,worst=int(top[np.argmax(e)]),mass=e[top].sum()/max(e.sum(),1e-10),big=int(sum(e>=15)),hits=int(sum((e>=15)&top)),max_error=e.max()))
 return rows1
def summary(tab):
 out=[]
 for key in dict.fromkeys((a['group'],a['source'],a['method']) for a in tab):
  rows0=[a for a in tab if (a['group'],a['source'],a['method'])==key]
  out.append(dict(group=key[0],source=key[1],method=key[2],routes=len(rows0),**{col:sum(a[col] for a in rows0) for col in ['n','chosen','worst','big','hits']},mass=float(np.mean([a['mass'] for a in rows0]))))
 return out
def train(home):
 os.chdir(home);verify()
 assert not (HERE_CN/'priority.json').exists()
 p=fit();dump(HERE_CN/'priority.json',p)
 print('JAXA only',p['n'],p['blocks'],sha(HERE_CN/'priority.json'))
if __name__=='__main__':train(HERE_CN)
~~~~~

## 早期/中国赛道验证/rank_eval.py

原文 SHA-256 395adfecc62147f96ac69300738b1c441bbbeb0009e941312caf99959051e41b

~~~~~python
from recheck import sample_again
from rank_cn import *
from comparator import nsample

def fields(p,src):
 return (model4.field(p) if src=='JAXA' else model4.field(p,nsample,(0,0)))[0]
def evaluate(home):
 os.chdir(home);verify()
 assert sha(HERE_CN/'priority.json')=='25c4ef2122ed680ec2ac7fc7063ad8e65a6d696852862c08b7130f434b575ddb'
 params=load(HERE_CN/'priority.json')
 results=[];ranking=[]
 db=np.load(D/'validated.npz')
 for r in read(D/'data.csv'):
  if r['train']=='1':continue
  k=r['key'];h=db[k];z=db[k+'_z'];y=model4.profile(h,float(r['km']))[1]
  results+=metric('开发',k,'JAXA',y,z,priority(h,y,params))
 import ign4,freeze4
 os.chdir(D)
 fr=dict(ign4.ref());pts=dict(freeze4.routes());vf=np.load('predictions.npz')
 for src in ['JAXA','NASA']:
  for k,z in fr.items():
   if k.startswith('X') and not np.isfinite(z).all():continue
   y=vf[f'{src}_{k}_4'];h=fields(pts[k][::2],src)
   results+=metric('法国全程' if k.startswith('X') else '法国段',k,src,y,z,priority(h,y,params))
 os.chdir(home)
 pts=np.load('points.npz');v=np.load('predictions.npz')
 sample_again.__globals__['tiles']=home/'激光验证'/'tiles'
 zhk=sample_again(read(home/'激光验证'/'图幅.csv'),['27','30'])
 allrows=read('中国分块.csv')
 for src in ['JAXA','NASA']:
  for r in meta():
   k=r['index'];y=v[f'{src}_{k}_4']
   h=fields(pts[k][::2],src);p=priority(h,y,params)
   pr=rank(p);old=rank(parts(y).sum(1))
   if k in zhk:results+=metric('香港已知',k,src,y,zhk[k],p)
   pos=[a for a in allrows if a['编号']==r['id']]
   assert len(pos)==len(pr)
   for i,a in enumerate(pos):
    ranking.append(dict(编号=r['id'],源=src,序号=i+1,起点公里=a['起点公里'],终点公里=a['终点公里'],经度=a['经度'],纬度=a['纬度'],起伏排名=old[i],预测排名=pr[i],入选=int(pr[i]<=(len(p)+4)//5),分值=p[i]))
 save(HERE_CN/'分段复核顺序.csv',ranking);save(HERE_CN/'顺序试验明细.csv',results)
 agg=summary(results);save(HERE_CN/'顺序试验汇总.csv',agg)
 for row in agg:print(*row.values())
if __name__=='__main__':evaluate(HERE_CN)
~~~~~

## 早期/中国赛道验证/rank_report.py

原文 SHA-256 233d9d76c73b858f44cd1315778521f4cb530849a93bf619ee85e849c43e91f3

~~~~~python
"""Read the sealed review order and the independently checked laser blocks."""
from pathlib import Path
from collections import defaultdict
import time,hashlib,os,csv,sys,json,io,statistics
base=Path(__file__).resolve().parent
def read(f):
 with f.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def render(home):
 f=base/'分段复核顺序.csv'
 assert hashlib.sha256(f.read_bytes()).hexdigest()=='c66d0fe480b33f2b79ffe6ec0867af36556c47d2f07b63b04af0fc403d4385de'
 blocks=read(home/'激光验证'/'独立复算分段.csv')
 byid=defaultdict(list);rank=defaultdict(list)
 for a in blocks:byid[a['编号']].append(a)
 for a in read(f):rank[a['编号'],a['源']].append(a)
 rows=[]
 for rid,b in byid.items():
  for src in ['JAXA','NASA']:
   order=rank[rid,src]
   assert len(order)==len(b) and all(r['起点公里']==a['起点公里'] for r,a in zip(order,b))
   err=[float(a[src+'误差']) for a in b]
   for n in ['起伏','预测']:
    chosen=[i for i,a in enumerate(order) if int(a[n+'排名'])<=(len(b)+4)//5]
    worst=err.index(max(err))
    rows.append(dict(组别='诊断' if rid in ('hk50-6k-2026','aahy-6k-2026') else '后续',编号=rid,源=src,方法=n,总块数=len(b),复核块数=len(chosen),最大误差公里=b[worst]['起点公里'],最大误差=max(err),该段排名=order[worst][n+'排名'],命中=int(worst in chosen),误差覆盖=sum(err[i] for i in chosen)/max(1e-10,sum(err)),至少15米=sum(x>=15 for x in err),复核到15米=sum(err[i]>=15 for i in chosen)))
 buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 lines=['# 香港坡段复核顺序回放','',f'已独立复算 {len(byid)} / 16 条。只用各自的单源曲线及其邻域预测，使用 80 米跨度的激光地形核对。每条线检查约五分之一的块，数量向上取整。覆盖比例为入选块在全路线分块误差和中的占比，按路线等权。两条诊断线路看过结果，后续线路可能和已知路线重叠。','',
 '[逐线核对](复核顺序回放.csv) · [事前排序](../分段复核顺序.csv) · [说明与限制](../异常起伏与复核顺序.md)','',
 '|组别|源|排序|复核块 / 全部|命中最大误差的路线|覆盖误差比例|命中至少 15 米误差的块|','|---|---|---|---:|---:|---:|---:|']
 for g in ['后续','诊断']:
  for s in ['JAXA','NASA']:
   for kind in ['起伏','预测']:
    q=[a for a in rows if (a['组别'],a['源'],a['方法'])==(g,s,kind)]
    if not q:continue
    def count(name):return sum(a[name] for a in q)
    lines.append('|{}|{}|{}|{} / {}|{} / {}|{:.1%}|{} / {}|'.format(g,s,kind,count('复核块数'),count('总块数'),count('命中'),len(q),statistics.mean(a['误差覆盖'] for a in q),count('复核到15米'),count('至少15米')))
 lines+=['','该排序只决定先看哪些路段，不改变 JAXA 或 NASA 的输出。误差覆盖比例和命中率都不能解释成累计升降精度。']
 return {'复核顺序回放.csv':'\ufeff'+buf.getvalue(),'复核顺序回放.md':'\n'.join(lines)+'\n'}
def main():
 d=base/'激光验证'
 assert d.resolve()==d
 last=None;watch='--watch' in sys.argv
 for _ in range(740 if watch else 1):
  st=json.loads((d/'进度.json').read_text(encoding='utf8'))
  f=d/'独立复算分段.csv';state=f.stat().st_mtime_ns
  if state!=last:
   out=render(base)
   for n,s in out.items():
    p=d/n;t=p.with_suffix(p.suffix+'.tmp')
    assert p.resolve()==p and t.resolve()==t and not t.is_symlink() and not p.is_symlink()
    t.write_text(s,encoding='utf8',newline='');t.replace(p)
   last=state
   print(time.ctime(),out['复核顺序回放.md'].splitlines()[2].split('。')[0],flush=True)
  done=st['state']!='进行中' and len({r['编号'] for r in read(f)})==st['full']
  if not watch or done or time.time()-(d/'进度.json').stat().st_mtime>2100:break
  time.sleep(120)
if __name__=='__main__':main()
~~~~~

## 早期/中国赛道验证/recheck.py

原文 SHA-256 180fc21458937de963ae54fbb6e05f615a76cf92507d00ea052369427b6c1510

~~~~~python
"""Independent check of the closed-course scores and update of the local comparison."""
from lidar import *
from board import render
from collections import defaultdict
def totals(h,n):
 delta=np.diff(h)
 return np.array([[sum(np.clip(a*s,0,None)) for s in (1,-1)] for a in np.array_split(delta,range(n,len(delta),n))])
def triangle(x,span):
 m=span//20
 pad=np.r_[2*x[0]-x[m:0:-1],x,2*x[-1]-x[-2:-m-2:-1]]
 box=np.ones(m+1)/(m+1)
 return np.convolve(np.convolve(pad,box,'valid'),box,'valid')
def sample_again(valid,keys):
 points=dict(np.load('projected.npz'))
 files={(int(t['x']),int(t['y'])):t for t in valid}
 x0=min(x for x,y in files);y0=min(y for x,y in files)
 loc=defaultdict(list);res={k:np.zeros(len(points[k])) for k in keys}
 for k in keys:
  for seq,(x,y) in enumerate(points[k]):
   u=(x-x0)*2-.5;v=(y-y0)*2-.5
   i,j=int(np.floor(u)),int(np.floor(v))
   for col,wx in [(i,1-(u-i)),(i+1,u-i)]:
    for row,wy in [(j,1-(v-j)),(j+1,v-j)]:
     if wx*wy==0:continue
     tx,c=divmod(col,1500);ty,b=divmod(row,1200)
     loc[(x0+750*tx,y0+600*ty)].append((k,seq,1199-b,c,wx*wy))
 allowed={r['tile']:r for r in worklist()}
 for addr,items in loc.items():
  rec=files[addr];r=allowed[rec['tile']];f=tiles/(r['tile']+'.zip')
  assert rec['x']==r['x'] and rec['y']==r['y'] and f.resolve()==f and sha(f)==rec['sha256']
  a=validate_tile(f,r)
  for k,seq,j,i,w in items:res[k][seq]+=float(a[j,i])*w
 for z in res.values():assert np.isfinite(z).all()
 return res
def check_again(status):
 tab=read(folder/'逐线得分.csv')
 keys=list(dict.fromkeys(a['key'] for a in tab))
 if len(keys)!=status['full']:raise RuntimeError('updating')
 db=sample_again(read(folder/'图幅.csv'),keys)
 curves=dict(np.load('predictions.npz'))
 details={};blocks=[];totalchecks=0;main={};gaps={}
 for k,z in db.items():
  d=details[k]={}
  for span in [40,80,120]:
   ref=totals(triangle(z,span),50);d[span]=ref.sum(0)
   for source in ['JAXA','NASA']:
    for model in range(5):
     y=curves[f'{source}_{k}_{model}']
     pred=totals(y,25)
     block=np.abs(pred-ref).max(1)
     full=max(abs(pred.sum(0)-ref.sum(0)))
     rec,=[a for a in tab if a['key']==k and int(a['span'])==span and a['source']==source and int(a['model'])==model]
     np.testing.assert_allclose([*d[span],*pred.sum(0),block.mean(),full],[float(rec[n]) for n in ('ref_up','ref_down','up','down','mae','route')],atol=.00001,rtol=0)
     totalchecks+=1
     if span==80 and model==4:main[k,source]=(pred,block,full)
   if span==80:
    j,n=[main[k,s][0] for s in ['JAXA','NASA']]
    coords=[a for a in read('中国分块.csv') if a['编号']==rec['id']]
    assert len(coords)==len(j)
    for ii,a in enumerate(coords):
     blocks.append(dict(**a,激光升=ref[ii,0],激光降=ref[ii,1],JAXA误差=main[k,'JAXA'][1][ii],NASA误差=main[k,'NASA'][1][ii]))
    i=abs(j-n).max(1).argmax()
    gaps[k]=(rec['id'],coords[i],ref[i],j[i],n[i])
 assert len(tab)==totalchecks
 return db,details,blocks,gaps,tab
def report_again(status):
 db,details,blocks,gaps,tab=check_again(status)
 title=['# 香港激光地形复算','',f"核对至 {status['updated_utc']}。覆盖 {len(db)} / 16 条完整路线，独立复核 {len(tab)} 组分块和全程分数，{len(blocks)} 个坡段。",'',
 '[交互对照](../中国赛道对照.html) · [各段测绘与误差](独立复算分段.csv) · [官方线索](官方复核.csv) · [覆盖与进度](最新结果.md)','',
 '主尺度为 80 米。升降误差均取两个方向绝对差的较大值。分块先在每条路线内部平均。赛事等权先将同一赛事内的路线平均，再对赛事平均。逐个去掉赛事后重算赛事等权改善范围，观察结果是否由单一赛事主导。改善为正表示较原基线误差降低。','',
 '|数据与版本|分块误差 m|全程误差 m|赛事等权分块 m|逐个去掉赛事后分块改善|','|---|---:|---:|---:|---:|']
 events=set(q['event'] for q in tab)
 for source in ('JAXA','NASA'):
  for model in ('0','3','4'):
   rows0=[r for r in tab if r['source']==source and r['model']==model and r['span']=='80']
   regional=np.array([np.mean([float(r['mae']) for r in rows0 if r['event']==event]) for event in sorted(events)])
   if model=='0':base=regional
   leave=[100*(1-np.delete(regional,i).mean()/np.delete(base,i).mean()) for i in range(len(events))] if len(events)>=2 else []
   span=f'{min(leave):+.1f}% 至 {max(leave):+.1f}%' if leave else '仅一个赛事'
   title.append('|{} {}|{:.2f}|{:.2f}|{:.2f}|{}|'.format(source,model if model!='0' else '原基线',np.mean([float(r['mae']) for r in rows0]),np.mean([float(r['route']) for r in rows0]),regional.mean(),span))
 title+=['','## 参考尺度对累计爬升的影响','','|路线|40 米|80 米|120 米|JAXA 4|NASA 4|','|---|---:|---:|---:|---:|---:|']
 for k,h in details.items():
  title.append('|'+gaps[k][0]+'|'+''.join(f'{x:.2f}|' for x in [h[40][0],h[80][0],h[120][0]]+[float(next(r['up'] for r in tab if r['key']==k and r['model']=='4' and r['source']==src)) for src in ['JAXA','NASA']]))
 title+=['','## 两源分歧最大的一段','','每格为爬升 / 下降，单位为米。只用于定位问题，不代表整条路线。','','|路线|公里区间|JAXA|NASA|激光地形|','|---|---:|---:|---:|---:|']
 for rid,xy,ref,j,n in gaps.values():
  title.append('|{}|{:.2f}–{:.2f}|'.format(rid,float(xy['起点公里']),float(xy['终点公里']))+''.join(f'{a:.2f} / {b:.2f}|' for a,b in [j,n,ref]))
 title+=['','测绘资料来自香港土木工程拓展署 2020 年激光测量地形模型。0.5 米是格网间距。此处使用同一坐标、同一批 TIFF 独立重算内插、平滑及升降计分，不能排除年代、桥隧、定位及通行面差异。赛事相互间仍可能重叠。部分完成时结果偏向短线。']
 page=render(db)
 if load(logfile)['full']!=len(db):raise RuntimeError('updating')
 table('独立复算分段.csv',blocks)
 write_text(BASE/'中国赛道对照.html',page)
 write_text(folder/'独立复算.md','\n'.join(title)+'\n')
 print(utc(),'verified',len(db),len(tab),len(blocks),flush=True)
def main():
 os.chdir(BASE);verify()
 watch='--watch' in sys.argv
 last=-1
 for _ in range(1441 if watch else 1):
  status=load(logfile)
  if status['full'] and last!=status['full']:
   try:report_again(status);last=status['full']
   except RuntimeError as e:
    if str(e)!='updating' or not watch:raise
  if not watch or status['state']!='进行中' or (datetime.now(timezone.utc)-datetime.fromisoformat(status['updated_utc'])).total_seconds()>1800:break
  time.sleep(60)
if __name__=='__main__':main()
~~~~~

## 早期/中国赛道验证/regional.py

原文 SHA-256 5f4c19645f66764af19a4af80e9c5d9707b9e832e7333fe70443837062da7fdd

~~~~~python
"""Score valid measured sections without filling missing data or estimating full totals."""
from recheck import *
from rank_cn import metric,summary
import hashlib
def run(home,out):
 os.chdir(home);verify()
 fold=home/'激光验证'
 tbl={r['tile']:r for r in read(fold/'图幅.csv')}
 items=worklist();sam=Sampling(items);pending=set()
 assert sha(home/'分段复核顺序.csv')=='c66d0fe480b33f2b79ffe6ec0867af36556c47d2f07b63b04af0fc403d4385de'
 pred=np.load('predictions.npz')
 order=defaultdict(list);pos=defaultdict(list)
 for a in read('分段复核顺序.csv'):order[a['编号'],a['源']].append(float(a['分值']))
 for a in read('中国分块.csv'):pos[a['编号']].append(a)
 for t in items:
  name=t['tile']
  if name not in tbl:
   pending.update(key for key,*_ in sam.groups.get(name,[]));continue
  f=fold/'tiles'/(name+'.zip')
  assert f.resolve()==f and sha(f)==tbl[name]['sha256']
  sam.add(f,t)
 raw=sam.sample()
 db={k:y for k,y in raw.items() if k not in pending}
 details={r['index']:r for r in meta()}
 gaps=[];blocks=[];audit=[];ranks=[]
 verified=0
 for k,z in db.items():
  info=details[k];rid=info['id'];event=info['event']
  pts=np.load('points.npz')[k]
  idx=np.flatnonzero(~np.isfinite(z))
  for j in idx:
   names=[name for name,v in sam.groups.items() for key,m,*_ in v if key==k and j in m]
   gaps.append(dict(编号=rid,点序号从零=j,经度=pts[j,0],纬度=pts[j,1],图幅=' '.join(sorted(set(names))),有效权重=sam.weights[k][j]))
  for span in [40,80,120]:
   ref=totals(triangle(z,span),50);ok=np.isfinite(ref).all(1)
   for src in ['JAXA','NASA']:
    for m in range(5):
     y=pred[f'{src}_{k}_{m}']
     d=totals(y,25)-ref
     err=abs(d).max(1)
     q=measure(z,y,1+span//10)
     assert q['n']==len(ok) and q['valid']==ok.sum()
     np.testing.assert_allclose(q['mae'],err[ok].mean(),atol=.00001,rtol=0)
     if len(idx):assert np.isnan(q['route'])
     else:np.testing.assert_allclose(q['route'],max(abs(d.sum(0))),atol=.00001,rtol=0)
     verified+=1
     audit.append(dict(编号=rid,赛事=event,参考跨度=span,源=src,轮次=m,缺点=len(idx),块数=len(ok),有效块=int(sum(ok)),可计局部=int(ok.mean()>=.9),局部误差=q['mae'] if ok.mean()>=.9 else '',全程误差=q['route'] if not len(idx) else ''))
     if m!=4 or span!=80:continue
     rank0=np.array(order[rid,src]);assert len(rank0)==len(ok)
     ranks.extend(metric('诊断' if k in ('27','30') else '后续',rid,src,y,z,rank0))
     for i,a in enumerate(pos[rid]):
      blocks.append(dict(编号=rid,源=src,起点公里=a['起点公里'],终点公里=a['终点公里'],经度=a['经度'],纬度=a['纬度'],有效=int(ok[i]),激光升=ref[i,0] if ok[i] else '',激光降=ref[i,1] if ok[i] else '',分块误差=err[i] if ok[i] else '',升偏差=d[i,0] if ok[i] else '',降偏差=d[i,1] if ok[i] else ''))
 def csvout(n,v):
  buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(v[0]));writer.writeheader();writer.writerows(v)
  out(n+'.csv','\ufeff'+buf.getvalue())
 if gaps:csvout('无效测绘点',gaps)
 csvout('有效段逐线',audit);csvout('有效段分块',blocks);csvout('有效段排序',ranks)
 grouped=[]
 for span in [40,80,120]:
  for src in ['JAXA','NASA']:
   for m in range(5):
    q=[r for r in audit if r['参考跨度']==span and r['源']==src and r['轮次']==m and r['可计局部']]
    if not q:continue
    events=sorted({r['赛事'] for r in q})
    ev=np.array([np.mean([r['局部误差'] for r in q if r['赛事']==e]) for e in events])
    vals=np.array([r['局部误差'] for r in q])
    if m==0:baseline=vals;b=ev
    full=[r['全程误差'] for r in q if r['全程误差']!='']
    leave=[100*(1-np.delete(ev,i).mean()/np.delete(b,i).mean()) for i in range(len(ev))] if len(ev)>1 else []
    grouped.append(dict(参考跨度=span,源=src,轮次=m,局部路线=len(q),赛事数=len(ev),分块误差=vals.mean(),相对基线改善百分比=100*(1-vals.mean()/baseline.mean()),优于基线=int(sum(vals<baseline)),赛事等权=ev.mean(),去一赛事最小改善百分比=min(leave) if leave else '',去一赛事最大改善百分比=max(leave) if leave else '',完整路线=len(full),全程误差=np.mean(full) if full else ''))
 csvout('有效段对照',grouped)
 info=[r for r in audit if r['参考跨度']==80 and r['轮次']==4 and r['源']=='JAXA']
 complete=sum(not r['缺点'] for r in info)
 text=['# 香港激光地形 · 有效路段与全程分列','',f'校验 {len(tbl)} / 311 幅，所需图幅齐备 {len(db)} / 16 条。原图中有 {len(gaps)} 个采样位置缺值或权重不全。共复核 {verified} 组评分，{complete} 条路线可以统计全程。','',
 '[逐线](有效段逐线.csv) · [分块与方向偏差](有效段分块.csv) · [缺测位置](无效测绘点.csv) · [全轮次与尺度](有效段对照.csv) · [排序表现](有效段排序.csv) · [仅完整路线](独立复算.md)','',
 '遵循验证设计。仅纳入沿线所需图幅齐备的路线，不填补原图缺值。三角窗内任何采样缺失，剔除受影响的整块。至少 90% 有效块才纳入该尺度的分块统计，任何缺失均不统计全程。局部误差取各块爬升和下降绝对差的较大值，先按路线平均再等权。全程误差只取全程升降两项绝对差的较大值。单位米。','',
 '|跨度|数据|轮次|局部条数|分块误差|分块改善|赛事等权误差|全程条数|全程误差|','|---|---|---|---:|---:|---:|---:|---:|---:|']
 for r in grouped:
  if r['参考跨度']==80 or r['轮次']==4:
   text.append('|{参考跨度}|{源}|{轮次}|{局部路线}|{分块误差:.3f}|{相对基线改善百分比:+.1f}%|{赛事等权:.3f}|{完整路线}|{全程误差:.2f}|'.format(**r))
 text+=['','## 80 米参考下的 JAXA 第四轮','','|路线|缺测点|有效块 / 总块数|平均分块误差|全程误差|','|---|---:|---:|---:|---:|']
 fmt=lambda x:'—' if x=='' else f'{x:.2f}'
 for r in info:
  text.append('|{编号}|{缺点}|{有效块} / {块数}|'.format(**r)+fmt(r['局部误差'])+'|'+fmt(r['全程误差'])+'|')
 text+=['','## 对有效块重新排序','','只在有效块内按封存分数重排。完整路线的排序不变。后续组排除两条已知 6K。','','|分组|源|方式|命中最大误差的路线|误差覆盖|命中至少 15 米误差块|','|---|---|---|---:|---:|---:|']
 for r in summary(ranks):
  text.append('|{group}|{source}|{method}|{worst} / {routes}|{mass:.1%}|{hits} / {big}|'.format(**r))
 text+=['','0 是原基线，4 是冻结的 1.3.0。正改善代表相对同源原基线的误差降低。香港赛事常重叠，资料反映 2020 年地形，不保证还原桥面、隧道、实际路线和最新施工变化。未对官方值作拟合。']
 out('有效路段报告.md','\n'.join(text)+'\n')
 print(len(tbl),len(db),len(gaps),len(info),complete,verified)
if __name__=='__main__':run(BASE,lambda n,s:write_text(folder/n,s))
~~~~~

## 早期/中国赛道验证/score_cn.py

原文 SHA-256 9cf82dd62ba542de389c3fe0573ac1747a64c4940b38a954d193c5968b75bf38

~~~~~python
from project_cn import *
from collections import defaultdict
def score(db):
 v=np.load('predictions.npz');scores=[];ref=[];out=[]
 info={r['index']:r for r in meta()}
 for k,z in db.items():
  r=info[k];valid=np.isfinite(z);p=valid.all()
  for span in [0,40,80,120]:
   a=smooth(z,'tri',1+span//10);u,d=pair(a,tv(a)) if p else ('','')
   ref.append(dict(key=k,event=r['event'],id=r['id'],span=span,n=len(z),missing=int(sum(~valid)),up=u,down=d))
   if not span:continue
   for src in ['JAXA','NASA']:
    for m in range(5):
     y=v[f'{src}_{k}_{m}']
     q=measure(z,y,1+span//10);up,down=pair(y,tv(y))
     scores.append(dict(key=k,id=r['id'],event=r['event'],source=src,model=m,span=span,up=up,down=down,ref_up=u,ref_down=d,eligible=int(q['valid']>=.9*q['n']),**q))
 for span in [40,80,120]:
  for src in ['JAXA','NASA']:
   for m in range(5):
    a=[r for r in scores if r['span']==span and r['source']==src and r['model']==m and r['eligible']]
    if not a:continue
    e=np.array([r['mae'] for r in a]);g=defaultdict(list)
    for r in a:g[r['event']].append(r['mae'])
    ev=np.array([np.mean(v) for v in g.values()])
    if m==0:b=e;bg=ev
    full=[r for r in a if np.isfinite(r['route'])]
    out.append(dict(span=span,source=src,model=m,n=len(e),events=len(ev),mae=e.mean(),gain=100*(1-e.mean()/b.mean()),by_event=ev.mean(),event_gain=100*(1-ev.mean()/bg.mean()),wins=int(sum(e<b)),full=len(full),total_mae=np.mean([r['route'] for r in full]) if full else '',**{name:sum(r[name] for r in full) for name in ['short','short_hits','true','predicted','hits']}))
 return scores,ref,out
def comparison(db):
 idx={r['编号']:r for r in read(ROOT/'index.csv')}
 rows1=[];data=read('forecast.csv');stress=read(D/'stress.csv')
 for r in meta():
  k=r['index'];v=idx[r['id']]
  rec=dict(编号=r['id'],赛事=r['event'],组别=v['组别'],公里=r['km'],官方升=v['官方累计爬升米'],官方降=v['官方累计下降米'])
  for s in ['JAXA','NASA']:
   t=next(q for q in data if q['key']==k and q['source']==s and q['model']=='4')
   rec[s+'升']=float(t['up']);rec[s+'降']=float(t['down'])
  rec['两源最大方向差']=max(abs(rec['JAXA'+a]-rec['NASA'+a]) for a in '升降')
  for name,ids in [('相位',[1,2,3]),('横移',[4,5,6]),('点距',[7,8])]:
   rec['JAXA'+name]=max(float(q['drift']) for q in stress if q['id']==r['id'] and int(q['case']) in ids)
  z=db.get(k)
  rec['地表参考升'],rec['地表参考降']=('','') if z is None or not np.isfinite(z).all() else pair(z:=smooth(z,'tri',9),tv(z))
  rec['参考范围']='地政总署5米含植被' if k in db else '无独立测绘对照'
  rec['官方来源']=v['数据出处']
  rows1.append(rec)
 return rows1
def audit(ref):
 idx={r['编号']:r for r in read(ROOT/'index.csv')};out=[]
 for row in ref:
  if row['span']!=80 or row['missing']:continue
  v=idx[row['id']];notes=[]
  q={s:v[s] for s in ['编号','赛事','年份','组别','官方累计爬升米','官方累计下降米','数据出处','原表出处','下载','文件','sha256']}
  for lbl,name,num in [('升','up','官方累计爬升米'),('降','down','官方累计下降米')]:
   val=float(v[num]);diff=[]
   for u in ref:
    if u['key']==row['key']:
     q[str(u['span'])+'米'+lbl]=u[name];diff.append(val-u[name])
   q['官方减80米'+lbl]=diff[2]
   lim=max(50,.05*val)
   if abs(diff[2])>lim:
    same=np.array(diff)*np.sign(diff[2])>lim
    notes.append(lbl+('跨尺度偏差' if same.all() else '平滑后持续偏差' if same[1:].all() else '尺度敏感'))
  q['判读']='、'.join(notes) if notes else '80 米未超限'
  out.append(q)
 return out
def run():
 check('lock.json');db=dict(np.load('hk5.npz'));s,ref,out=score(db)
 save('hk5_scores.csv',s);save('hk5_summary.csv',out);save('中国41条逐线.csv',comparison(db))
 save('香港地表复核.csv',audit(ref))
 for q in out:
  if q['span']==80 or q['model']==4:print(*[round(v,3) if not isinstance(v,str) else v for v in q.values()])
if __name__=='__main__':run()
~~~~~

## 早期/中国赛道验证/screen_bump.py

原文 SHA-256 b10616b1643645558d093c922a2a0b16188c0029031fbe12f165da2b8282e236

~~~~~python
from recheck import sample_again
from project_cn import *
import model4
from bump import clip_peaks
def assess(key,group,h,y,z,rows0):
 old=None
 for mode in range(4):
  a=clip_peaks(y,h,mode)
  np.testing.assert_allclose(a,clip_peaks(y[::-1],h[:,::-1],mode)[::-1],rtol=0,atol=1.e-7)
  assert a[0]==y[0] and a[-1]==y[-1] and tv(a)<=tv(y)+.000001
  changed=np.abs(a-y)>.000001
  ref=parts(smooth(z,'tri',9),50)
  u=parts(a);dif=u-ref
  if mode==0 or changed.any():q=measure(z,a)
  else:q=old
  if not mode:old=q
  rows0.append(dict(key=key,group=group,mode=mode,changed=int(changed.sum()),cut=(tv(y)-tv(a))/2,block=q['mae'],route=q['route'],short_hits=q['short_hits'],hits=q['hits'],loss=q['mae']-old['mae'],total_change=q['route']-old['route'],segment=u[1][1],target=ref[1][1]))
def run(root):
 os.chdir(root);verify()
 db=np.load(D/'validated.npz');rows0=[]
 for r in read(D/'data.csv'):
  if r['train']=='1':continue
  k=r['key'];h=db[k]
  assess(k,'开发',h,model4.profile(h,float(r['km']))[1],db[k+'_z'],rows0)

 z=sample_again(read(root/'激光验证'/'图幅.csv'),['27','30'])
 for k,dbz in z.items():
  h,_=model4.field(np.load('points.npz')[k][::2])
  assess(k,'诊断',h,np.load('predictions.npz')['JAXA_'+k+'_4'],dbz,rows0)
 save(HERE_CN/'异常开发.csv',rows0)
 for mode in range(4):
  g=[r for r in rows0 if r['mode']==mode and r['group']=='开发']
  b=next(r for r in rows0 if r['mode']==mode and r['key']=='27')
  print(mode,len(g),sum(r['changed']>0 for r in g),np.mean([r['block'] for r in g]),np.nanmean([r['route'] for r in g]),sum(r['short_hits'] for r in g),sum(r['hits'] for r in g),b['segment'],b['target'])
if __name__=='__main__':run(HERE_CN)
~~~~~

## 早期/中国赛道验证/spot_check.py

原文 SHA-256 3fdfcb49c47061d0e9f7979c011429f476d90fdaadb747da8a7019db11ae92d6

~~~~~python
from recheck import *
import model4
def run(home):
 os.chdir(home); verify()
 u=np.load('points.npz')['27'][::2];points=np.load('projected.npz')['27']
 h,_=model4.field(u)
 v=np.load('predictions.npz')
 sw={f'{east},{north}':points[44:107]+[east,north] for east,north in [(0,0),(5,0),(-5,0),(0,5),(0,-5),(-3,6)]}
 rows1=[]
 status=read(home/'激光验证'/'图幅.csv')
 records={r['tile']:r for r in status}
 targets=worklist();tiles0=home/'激光验证'/'tiles'
 obj=Sampling(targets)
 obj.groups=arrange(sw,targets)
 obj.values={k:np.zeros(len(p)) for k,p in sw.items()}
 obj.weights={k:np.zeros(len(p)) for k,p in sw.items()}
 for r in targets:
  if r['tile'] not in obj.groups:continue
  f=tiles0/(r['tile']+'.zip')
  assert sha(f)==records[r['tile']]['sha256']
  obj.add(f,r)
 z=obj.sample()
 assert all(np.isfinite(a).all() for a in z.values())
 section=parts(smooth(z['0,0'],'tri',9)[6:57],50)[0]
 np.testing.assert_allclose(section,[<xy>],rtol=0,atol=1e-5)
 def add(name,a):
  q=a[6:57] if len(a)==63 else a[25:51]
  up,down=parts(q,50)[0]
  mid=q[::2] if len(q)==51 else q
  rows1.append(dict(来源=name,升=up,降=down,起伏580至680=mid[9]-mid[4],**{str(i*20+500)+'米':v0 for i,v0 in enumerate(mid)}))
 add('JAXA直接取样（含原模型平移）',h[0])
 for i in [0,3,4]:add('JAXA'+str(i),v['JAXA_27_'+str(i)])
 add('NASA4',v['NASA_27_4'])
 add('地政总署5米地表',smooth(np.load('hk5.npz')['27'],'tri',9)[44:107])
 for key,x in z.items():add('激光地形 东北偏移米 '+key,smooth(x,'tri',9))
 save(HERE_CN/'HK50局部定位.csv',rows1)
 for r in rows1:print(r['来源'],*[round(float(r[key]),2) for key in ['升','降','起伏580至680']])
if __name__=='__main__':run(HERE_CN)
~~~~~

## 早期/中国赛道验证/verify_cn.py

原文 SHA-256 ff07cf21baad32a64249c0e75e459253fa93674d5c6a5b9cad98b71d2c9f60c8

~~~~~python
"""Offline, read-only replay from the tracks tree. Do not use python -O."""
from project_cn import *
from score_cn import score,comparison,audit
import io,zipfile
def same(path,actual):
 old=read(path);assert len(old)==len(actual),path
 for r,x in zip(old,actual):
  for k,q in x.items():
   if r[k]!=str(q):assert np.isclose(float(r[k]),float(q),rtol=0,atol=1.e-5,equal_nan=True),(k,q,r[k])
def run():
 os.chdir(HERE_CN);verify()
 for p,d in load('manifest.json').items():assert sha(p)==d,p
 v=np.load('predictions.npz')
 assert len(v.files)==410
 data=read('forecast.csv')
 for r in data:
  y=v[r['source']+'_'+r['key']+'_'+r['model']]
  assert max(abs(np.array(pair(y,tv(y)))-np.array([float(r['up']),float(r['down'])])))<1e-6
 projected=dict(np.load('projected.npz'))
 db=dict(np.load('hk5.npz'))
 assert len(projected)==len(db)==16
 with zipfile.ZipFile('hk.zip') as z:
  with z.open('Whole_HK_DTM_5m.asc') as f:
   for _ in range(6):f.readline()
   a=np.stack([np.fromstring(line,sep=' ',dtype=np.int16) for line in f])
 assert a.shape==(9601,12751)
 for k,xy in projected.items():
  u,b=(xy-[800000,800000]).T/5;i=np.floor(u).astype(int);j=np.floor(b).astype(int)
  value=sum(a[9600-j-y,i+x]*(1-abs(i+x-u))*(1-abs(j+y-b)) for x in (0,1) for y in (0,1))
  np.testing.assert_allclose(value,db[k],rtol=0,atol=1.e-7)
 s,ref,out=score(db)
 same('hk5_scores.csv',s);same('hk5_summary.csv',out);same('中国41条逐线.csv',comparison(db));same('香港地表复核.csv',audit(ref))
 print('PASS 410 predictions, 41 tracks, 16 five-metre surface profiles, 480 scores')
 if '--predict' in sys.argv:
  from china import predict
  points,curves,records=predict()
  for key,y in curves.items():np.testing.assert_allclose(y,v[key],rtol=0,atol=1e-5)
  same('forecast.csv',records)
  print('PASS regenerated',len(curves),'profiles')
if __name__=='__main__':run()
~~~~~

## 早期/原料库接入-01/direct_check.py

原文 SHA-256 bd7055641135c88a9510b77f8f688f759c950702e48af341902ac4989a15cd63

~~~~~python
from library_route import *
def audit():
 run=load();pred={}
 for key,v,ref,h,i,n,u,hv in obj(HERE/'评分来源映射.json'):
  if i==0:
   p=run(v);require(p['sha256']==h,key)
   pred[key]=p
 require(len(pred)==484,'missing')
 with (STUDY/'封闭全线.csv').open(encoding='utf-8-sig') as f:
  ref={r['key']:r for r in csv.DictReader(f) if (r['dem'],r['window'],r['model'])==('JAXA','80','1.4.0')}
 require(set(ref)==set(pred),'versions')
 delta=max(abs(v[m+'_m']-float(ref[k][m])) for k,v in pred.items() for m in ('up','down'))
 print(len(pred),delta,sum(bool(p['extra_tiles']) for p in pred.values()),flush=True)
 require(delta<=1e-6,'changed')
 report=dict(manifest=PIN,delta=delta,results=pred)
 target=HERE/'直读核验.json'
 if target.exists():require(obj(target)==report,'不一致')
 else:
  with target.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,allow_nan=False,indent=1)
if __name__=='__main__':audit()
~~~~~

## 早期/原料库接入-01/library_route.py

原文 SHA-256 934d35ae7de1a6658b1e655cbf75514bece2ac65876e6f249c1ef7ffb093e2fc

~~~~~python
"""读取已发布的 1.0.0 原料库，按版本 ID 运行冻结 1.4.0。"""
from restore import *
from functools import lru_cache
from PIL import Image
import numpy as np
STUDY=ROOT/'高程研究/1.5.0研究-01'
ENGINE=ROOT/'高程研究/定型验证-01/JAXA地形算法-1.4.0'
def load():
 assets,versions,links=read_index()
 byid={r['版本ID']:r for r in versions}
 reserve={h for k,h in obj(STUDY/'交付清单.json').items() if k.startswith('holdout_next/raw/')}
 require(len(reserve)==40,'留出集变化')
 tiles={};used={};associated=collections.defaultdict(set)
 for s,r in assets.items():
  if r['类别']!='JAXA':continue
  xy=r['西南角经度'],r['西南角纬度']
  require(xy not in tiles and (r['产品版本'],r['坐标参考'],r['像元配准'])==('aw3d30-v3.2','EPSG:4326','PixelIsArea'),s)
  tiles[xy]=r
 for a in links:
  if assets[a['资源路径']]['类别']=='JAXA':
   require(byid[a['版本ID']]['SHA256']==a['路线摘要'] and assets[a['资源路径']]['SHA256']==a['资源摘要'],a['版本ID'])
   associated[a['版本ID']].add(a['资源路径'])
 f=path(DATA,'目录与索引/关联关系/轨迹分段.jsonl')
 require(sha(f)==next(s[:64] for s in (DATA/'SHA256SUMS.txt').read_text('utf8').splitlines() if s[66:]==f.relative_to(DATA).as_posix()),'分段索引')
 parts=collections.defaultdict(list)
 with f.open(encoding='utf8') as t:
  for r in map(json.loads,t):parts[r['版本ID']].append(r)
 sys.path.insert(0,str(ENGINE))
 import route
 route.setup()
 import single
 @lru_cache(8)
 def read(x,y):
  r=tiles[x,y];f=path(DATA,r['路径'])
  require(sha(f)==r['SHA256'],r['路径'])
  with Image.open(f) as im:
   require(im.size==(3600,3600),'无效图幅')
   return np.asarray(im,dtype=np.int16),r['无效值']
 def tile(x,y):
  r=tiles[x,y];used[r['路径']]=r['SHA256']
  return read(x,y)
 single.tile=tile
 def run(k):
  used.clear();r=byid[k];h=r['SHA256'];s=r['目标路径']
  require(h not in reserve and r['来源类型'] in ('公共步道','赛事原版') and s.lower().endswith('.gpx'),'此版本不在本入口适用范围')
  require(associated[k] and parts[k] and assets[s]['SHA256']==h and sha(path(DATA,s))==h,k)
  result=route.run(path(DATA,s))
  for i,(seg,info) in enumerate(zip(result['segments'],sorted(parts[k],key=lambda x:x['文件内顺序']),strict=True),1):
   require(info['路线摘要']==h and info['文件内顺序']==i,k)
   seg.update({s:info[s] for s in ('轨迹号','段号','首点偏移','点数')})
  result.update(batch=BATCH,version_id=k,sha256=h,resources=used.copy(),extra_tiles=sorted(set(used)-associated[k]))
  return result
 return run
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('python -B library_route.py 版本ID')
 try:print(json.dumps(load()(sys.argv[1]),ensure_ascii=False,allow_nan=False))
 except (ValueError,OSError,KeyError) as e:raise SystemExit('不可计算 '+str(e))
~~~~~

## 早期/原料库接入-01/replay.py

原文 SHA-256 be2a394c5992acd6e19618333e303207628a09852fdb00fcc2213c95a21a364d

~~~~~python
"""Run isolated validation against the materialized research tree only."""
from restore import *
import subprocess,runpy
if __name__=='__main__':
 if sys.argv[1]=='worker':
  script=sys.argv[2];sys.argv=sys.argv[2:];sys.path.insert(0,str(Path.cwd()))
  old=os.path.normcase(os.path.abspath(ROOT))
  local=os.path.normcase(os.path.abspath(Path.cwd().parents[1]))
  def audit(event,args):
   if event not in ('open','os.listdir','os.scandir') or not args or not isinstance(args[0],(str,bytes)):return
   p=os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
   if p==old or p.startswith(old+os.sep):raise PermissionError('No historical fallback: '+p)
  sys.addaudithook(audit)
  runpy.run_path(script,run_name='__main__')
 else:
  folder=Path(sys.argv[1]).resolve()
  require(folder.name=='tracks' and not folder.is_relative_to(ROOT),'expected isolated copy')
  b=folder/'高程研究/1.5.0研究-01'
  env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',TRACKS_DIR=str(folder))
  for cmd in ('verify15.py','replay15.py','recompute15.py','partition15.py','before_score.py isolate','forecast15.py 0 --freeze','forecast15.py 1 --freeze','stressblind.py','before_score.py ready','before_score.py seal','score15.py','verify15.py'):
   print(cmd,flush=True)
   subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'worker',*cmd.split()],cwd=b,env=env,check=True)
  result=obj(b/'封闭判定.json')
  require(result['valid']==484 and result['groups']==121 and not result['passed'],'unexpected result')
  checks={name:sha(b/name) for name in ('封闭判定.json','独立分组.csv','封闭全线.csv','实际入口核验.csv','JAXA逐点重建.csv','NASA逐点重建.csv','封闭对照.csv','封闭分层.csv','独立参考冻结.json')}
  for name,h in checks.items():require(h==sha(ROOT/'高程研究/1.5.0研究-01'/name),name)
  report=dict(manifest=PIN,mapping=sha(HERE/MAP),files=checks,score=result)
  reportfile=folder.parent/'隔离复算.json'
  with reportfile.open('xb') as f:f.write(json.dumps(report,ensure_ascii=False,indent=1).encode())
  print('Isolated replay OK',flush=True)
~~~~~

## 早期/原料库接入-01/restore.py

原文 SHA-256 2ab2dc9e618747b89832b2f5e11c3c193d6b316afa63fdd337135ea9f7ffc9d2

~~~~~python
"""Fetch exact historical input bytes from the approved local library. Usage: python -B restore.py NEW_PATH/tracks"""
import os,sys,hashlib,json,collections,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1] if HERE.parent.name=='高程研究' else Path('<local-path>')
DATA=Path(os.environ.get('TERRAIN_LIBRARY_DATA',ROOT/'路线原料库/数据')).absolute()
INDEX=DATA/'目录与索引'
BATCH='1.0.0'
PIN='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
MAP='历史输入映射.json'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def obj(p):return json.loads(p.read_bytes())
def require(ok,msg):
 if not ok:raise ValueError(msg)
def path(root,s):
 p=root/s
 require(p.is_relative_to(root) and p.resolve()==p and not p.is_symlink() and not p.is_junction(),s)
 return p
def read_index():
 require(DATA.resolve()==DATA and sha(DATA/'SHA256SUMS.txt')==PIN,'需要匹配清单的已发布 1.0.0 数据目录')
 ma={s[66:]:s[:64] for s in (DATA/'SHA256SUMS.txt').read_text('utf8').splitlines()}
 def parse(s):
  f=path(DATA,'目录与索引/'+s+'.jsonl')
  require(sha(f)==ma[f.relative_to(DATA).as_posix()],s)
  with f.open(encoding='utf8') as t:return list(map(json.loads,t))
 assets={v['路径']:v for v in parse('资源索引/资源')}
 for f,r in assets.items():require(ma[f]==r['SHA256'],f)
 return assets,parse('路线索引/路线分类'),parse('关联关系/路线资源')
def checkplan():
 p=HERE/MAP
 require(sha(p)==(HERE/'映射.sha256').read_text().strip(),'mapping')
 rec=obj(p)
 require(rec['manifest']==PIN and rec['version']==BATCH,'wrong batch')
 return rec['entries']
def prepare(output):
 entries=checkplan();assets,versions,links=read_index()
 require(output.name=='tracks' and output.resolve()==output and not output.exists() and not output.is_relative_to(ROOT) and not output.is_relative_to(DATA),'指定尚不存在且位于旧库之外的绝对路径，以 tracks 结尾')
 output.mkdir(parents=True,exist_ok=False)
 count=collections.Counter()
 for i,(key,h,n,ref) in enumerate(entries):
  if ref:
   require(assets[ref]['SHA256']==h and assets[ref]['字节数']==n,key)
   src=path(DATA,ref);count['library']+=1
  else:
   src=path(ROOT,key);count['retained']+=1
   if key in ('高程研究/研究进度.md','高程研究/官方数据异常台账.md','高程研究/独立使用说明.md') and (HERE/'历史说明').exists():src=path(HERE/'历史说明',Path(key).name)
  dst=path(output,key)
  dst.parent.mkdir(parents=True,exist_ok=True)
  data=src.read_bytes()
  require(len(data)==n and hashlib.sha256(data).hexdigest()==h,key)
  with dst.open('xb') as f:f.write(data)
  require(sha(dst)==h,key)
  if i%4000==0:print(i,flush=True)
 print(dict(count),flush=True)
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit(__doc__)
 prepare(Path(sys.argv[1]).absolute())
~~~~~

## 早期/原料库接入-01/viewer.py

原文 SHA-256 f9c369932c57b04d4a07972ac6ac8e5bb6db2878c0b953802dd223c909ec5cd5

~~~~~python
"""Generate a separate local profile viewer with GPX links to the matching release."""
from restore import *
def make():
 b=ROOT/'高程研究/1.5.0研究-01'
 page='逐线剖面对照.html'
 require(sha(b/page)==obj(b/'交付清单.json')[page],'历史页面变化')
 assets,_,_=read_index()
 targets={}
 for k,v,ref,h,i,n,u,rh in obj(HERE/'评分来源映射.json'):
  if i:continue
  file=path(DATA,ref)
  require(assets[ref]['SHA256']==h==sha(file) and file.suffix.lower()=='.gpx',k)
  targets[k]=file.as_uri()
 text=(b/page).read_text('utf8')
 old="'raw/'+r.key+'.gpx'"
 require(len(targets)==484 and text.count(old)==1,'页面结构变化')
 text=text.replace(old,'('+json.dumps(targets)+')[r.key]')
 dest=path(HERE,'新库逐线剖面对照.html')
 if dest.exists():require(dest.read_bytes()==text.encode('utf8'),'已有不同版本页面')
 else:
  with dest.open('xb') as f:f.write(text.encode('utf8'))
 print(len(targets),'links verified')
if __name__=='__main__':make()
~~~~~

## 早期/坡段复核/inspect_route.py

原文 SHA-256 781fce47d7748496f6680dec07506ec94a75d55d02525eeca446ddd7e0003d2e

~~~~~python
"""JAXA slope review utility 1.0.0. Elevation engine 1.3.0."""
import hashlib,sys,json,csv,argparse
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
VERSION='1.0.0'
REQUIRED={'aw3d30.json': '873914356e84641630b823141f56765dafb28572b69fb4199745183429b9844e', 'cfg.json': '08106bcb898127c822bdf2d0d735a12a7f5f1b03d83271a07ecf1ac9ec69db38', 'choice.json': '0571b2e4f9cf48d4b3162440a4705d173e62036462b1e03501aab74879ddaff0', 'combine.py': '45d60574ca035cb272d9f4e956eaa7080ecb702401af9217869fd88ab23d6090', 'config.json': 'f0f231c226900d77cb9a1dde5cfcd4c045898cfeb256c21e4c639ea356e841bd', 'engine.py': '12983c68413e070309e5dc94bf39973382bf17c2a286d98c9bc0358c96450d63', 'engine3a.py': '13ea46b8729cd1fe83d3d7a129f7f9ab0de6f4ec0cf9256c9278d472c3eb7bfa', 'features4.py': '57a08812f7060bc4d1dbbbb9a3227274e78f256d2ec4c7e83a1396c7de4f7cfa', 'model4.py': '456a1f5b5fc23c25b9a3e1152a58fe78faa70be659b8a3476acbb256f00154df', 'models.json': 'e656a82981f9b082c41603d41222dcd4cd32fb67333c556d8ea42e32f5303829', 'nets.json': '805895bb23ad1385b5420b864c2da19bab3f5d1d5f8ac84d316fbdca45524339', 'patch3.py': '2efc4f368ccda8511a95b1273203776e6ad08dbda19af743e16d38a1c5bebca7', 'patch_models.json': '0fab64f0c29ac1396865755d65449c12f2a9e945617097326ca8fccc33e11dde', 'priority.json': '25c4ef2122ed680ec2ac7fc7063ad8e65a6d696852862c08b7130f434b575ddb', 'relief3.py': '5d3f6e74582d35fcae3fedcbdd279a9433efd2010f4475a2e2fe1075d7e8bd31', 'review.py': '404f011a3e6f47528301ed137cb96cfeef9765bc958dae6f7b1cadbbca1740cd', 'run4.py': 'f6049531023fa1eb4798ad3e2b85f9d6dc9a69778c8b8550a1f541915e529ea1', 'single.py': '02696666ef61b7ffa00f68057c3711d8604bd90030bf51a2499ec3c71c049b40', 'terrain.py': '4eb5f866c61bef4527ed48f302b375683af948649536eb0a382a60774094f18b'}
@lru_cache(None)
def checked():
 for name,digest in REQUIRED.items():
  if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('文件校验未通过 '+name)
 return json.loads((ROOT/'priority.json').read_text(encoding='utf8'))
def calculate(gpx,tiles=None):
 params=checked()
 import run4 as e,single
 from lxml.etree import XMLSyntaxError
 if e.VERSION!='1.3.0':raise ValueError('计算版本不兼容')
 if tiles is not None:single.use_tiles(tiles)
 try:segments=single.segments(gpx)
 except XMLSyntaxError as ex:raise ValueError('GPX 无法解析') from ex
 km=up=down=0.;blocks=[];scores=[];warnings=[]
 for seg,line in enumerate(segments,1):
  length=e.dist(line)[-1]/1000
  p=e.grid(line,20)
  h,missing=e.field(p,e.sample)
  z=e.profile(h,length)[1]
  if missing:warnings.append(dict(segment=seg,missing_neighbourhoods=int(missing)))
  delta=np.diff(z);u=np.maximum(0,delta);d=np.maximum(0,-delta)
  if abs(float(u.sum()-d.sum()-(z[-1]-z[0])))>1.e-6:raise ValueError('端点差与累计升降不一致')
  step=length/(len(p)-1)
  for i in range(0,len(p)-1,25):
   j=min(i+25,len(p)-1)
   lon,lat=p[(i+j)//2]
   blocks.append(dict(rank=None,selected=False,segment=seg,start_km=km+i*step,end_km=km+j*step,lon=lon,lat=lat,up_m=float(u[i:j].sum()),down_m=float(d[i:j].sum())))
  scores.extend(priority(h,z,params))
  km+=length;up+=float(u.sum());down+=float(d.sum())
 if not blocks or len(scores)!=len(blocks) or not np.isfinite(scores).all():raise ValueError('坡段无法排序')
 take=(len(blocks)+4)//5 if len(blocks)>=5 else 0
 if take:
  blocks=[blocks[i] for i in np.argsort(-np.array(scores),kind='stable')]
  for i,b in enumerate(blocks,1):b['rank']=i;b['selected']=i<=take
 return dict(review_version=VERSION,elevation_version=e.VERSION,source='JAXA',km=km,up_m=up,down_m=down,blocks=len(blocks),missing_neighbourhoods=warnings,priority=blocks[:take]),blocks
def entry():
 p=argparse.ArgumentParser(description='单源坡段复核。优先级只用于人工查看。')
 p.add_argument('gpx',type=Path);p.add_argument('--tiles',type=Path)
 p.add_argument('--csv',type=Path,help='新建逐段 CSV，按建议查看顺序排列')
 args=p.parse_args()
 try:
  result,blocks=calculate(args.gpx,args.tiles)
  text=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(blocks[0]));writer.writeheader();writer.writerows(blocks)
  print(text)
 except (ValueError,OSError,KeyError,TypeError) as ex:p.error(str(ex))
import numpy as np
from scipy.ndimage import gaussian_filter1d
def tv(z):return abs(np.diff(z)).sum()
def blur(a,w):return gaussian_filter1d(a,w,mode='reflect')
def feats(h,y):
 a=h[13:38].reshape(5,5,-1)
 dx=np.diff(a,axis=0);dy=np.diff(a,axis=1)
 g=np.vstack((dx.reshape(20,-1),dy.reshape(20,-1)))
 cur=np.vstack((np.diff(dx,axis=0).reshape(15,-1),np.diff(dy,axis=1).reshape(15,-1)))
 f=np.vstack([np.abs(h[0]-y),np.abs(blur(y,2)-y),np.abs(blur(y,5)-y),np.abs(np.gradient(y)),np.abs(np.gradient(np.gradient(y))),np.ptp(h[13:38],axis=0),np.std(h[1:5],axis=0),np.abs(g).max(0),g.std(0),np.abs(cur).max(0),cur.std(0),np.abs(g).mean(0),h[13:38].mean(0)-h[0]])
 v=[]
 for i in range(0,len(y)-1,25):
  block=y[i:i+26];s=f[:,i:i+26]
  v.append(np.r_[tv(block),np.ptp(block),abs(block[-1]-block[0]),tv(block)-np.ptp(block),len(block),s.mean(1),s.std(1),np.max(abs(s),axis=1)])
 x=np.array(v)
 return np.sign(x)*np.log1p(abs(x))
def priority(h,y,params):
 x=feats(h,y)
 return ((x-params['mu'])/params['sd'])@params['coef']

if __name__=='__main__':entry()
~~~~~

## 早期/增补测绘-01/canada.py

原文 SHA-256 e4e02874485630c6a1f53225e38d3e4231f16f9518fb6ea1ad76066f35a01c6f

~~~~~python
"""Retrieve only native-resolution COG blocks on archived GPX geometries."""
import os,sys,io,math,json,hashlib,csv,threading,time
from pathlib import Path
import concurrent.futures as cf
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
N=W/'扩样-02'
sys.path[:0]=[str(H/'geo'),str(N),str(W/'JAXA单源-04'/'JAXA')]
import numpy as np
import single
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(f,h):assert f.resolve()==f and sha(f)==h,f
def read(f):
 with f.open(encoding='utf-8-sig') as t:return list(csv.DictReader(t))
def load(f):return json.loads(f.read_bytes())
def write(f,b):
 assert H in f.parents and f.resolve()==f
 if f.exists():assert f.read_bytes()==b
 else:
  with f.open('xb') as t:t.write(b)
def routes():
 f=W/'样本分层-01'/'待补参考.csv';check(f,'351c3febe498d9ee55b81df9d35222a88c2fed73e36a9437727ebf86dac89239')
 out={}
 for r in read(f):
  if r['地区']!='加拿大':continue
  k=r['编号'];f=W.parent/r['文件'];check(f,r['sha256'])
  xy,=single.segments(f);d=single.dist(xy);km=d[-1]/1000
  assert abs(km-float(r['公里']))<.0001 and r['状态']=='B' and not int(r['已有家族'])
  t=np.linspace(0,d[-1],2*round(d[-1]/20)+1)
  p=np.array([np.interp(t,d,a) for a in xy.T]).T
  np.testing.assert_allclose(p[::2],single.grid(xy,20),rtol=0,atol=1e-9)
  out[k]=(r,p)
 assert len(out)==5
 return out
def catalog():
 assert load(H/'ca.json')['license']=='OGL-Canada-2.0'
 return {name+str(i):v for name in ['bc','qc'] for i,v in enumerate(load(H/(name+'.json'))['features'])}
local=threading.local()
def getrange(url,a,b,etag=None):
 import requests
 if not hasattr(local,'s'):local.s=requests.Session()
 for i in range(4):
  try:
   hdr={'Range':f'bytes={a}-{b}','Accept-Encoding':'identity'}
   if etag:hdr['If-Match']=etag
   with local.s.get(url,headers=hdr,stream=True,timeout=(8,35)) as r:
    if r.status_code!=206 or not r.headers.get('Content-Range','').startswith(f'bytes {a}-{b}/'):raise ValueError((r.status_code,r.headers.get('Content-Range')))
    assert not etag or r.headers['ETag']==etag
    raw=r.content
    assert len(raw)==b-a+1
    return raw,r.headers['ETag']
  except Exception:
   if i==3:raise
   time.sleep(2**i)
def header(tag,v,web):
 import tifffile
 u=v['assets']['dtm']['href']
 assert u.startswith('https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-lidar/') and u.endswith('-dtm.tif')
 head=H/(tag+'.head');meta=H/(tag+'.etag')
 if web and not head.exists():
  buf,e=getrange(u,0,4194303)
  write(meta,e.encode());write(head,buf)
 e=meta.read_text()
 tf=tifffile.TiffFile(io.BytesIO(head.read_bytes()))
 page=tf.pages[0];prop=v['properties']
 assert prop['proj:epsg']==3979 and list(page.shape)==prop['proj:shape']
 assert len(page.dataoffsets)==len(page.databytecounts)==math.ceil(page.shape[0]/page.tilelength)*math.ceil(page.shape[1]/page.tilewidth)
 assert page.is_tiled and page.dtype==np.float32 and page.nodata==v['assets']['dtm']['nodata']
 return page,u,e
def pixels(v,page,p):
 from pyproj import Transformer
 crs=Transformer.from_crs(4326,3979,always_xy=True)
 x,y=crs.transform(*p.T)
 a,_,x0,_,b,y0,*_=v['properties']['proj:transform']
 assert (a,b)==(1,-1) and tuple(page.tags[33922].value[3:5])==(x0,y0)
 assert tuple(page.tags[33550].value[:2])==(1.,1.)
 xx=(x-x0)/a-.5;yy=(y-y0)/b-.5
 i=np.floor(xx).astype(int);j=np.floor(yy).astype(int)
 h,w=page.tilelength,page.tilewidth
 for dx in (0,1):
  for dy in (0,1):
   u=i+dx;v0=j+dy
   assert u.min()>=0 and v0.min()>=0 and u.max()<page.shape[1] and v0.max()<page.shape[0]
   yield v0//h*math.ceil(page.shape[1]/w)+u//w,v0%h,u%w,(1-abs(xx-u))*(1-abs(yy-v0))
def extract(tag,v,web):
 page,url,e=header(tag,v,web)
 pos={k:list(pixels(v,page,p)) for k,(r,p) in routes().items() if ('whistler' in k)==tag.startswith('bc')}
 idx=sorted(set(int(i) for corners in pos.values() for ids,*_ in corners for i in ids))
 print(tag,page.shape,page.tilewidth,len(idx),sum(page.databytecounts[i] for i in idx),page.compression,page.predictor,flush=True)
 out=H/tag
 if web:out.mkdir(exist_ok=True)
 assert out.resolve()==out
 def download(i):
  n=page.databytecounts[i];a=page.dataoffsets[i];f=out/(str(i)+'.tile')
  if n and web and not f.exists():write(f,getrange(url,a,a+n-1,e)[0])
  if n:assert f.stat().st_size==n
 if web:
  with cf.ThreadPoolExecutor(6) as ex:list(ex.map(download,idx))
 results={}
 for k,corners in pos.items():
  vals=np.zeros(len(corners[0][0]));denom=vals.copy()
  for ids,j,x,wt in corners:
   denom+=wt
   for i in np.unique(ids):
    mask=(ids==i)&(wt>1.e-10)
    if not page.databytecounts[i]:vals[mask]=np.nan;continue
    z=page.decode((out/(str(i)+'.tile')).read_bytes(),int(i))[0][0,:,:,0][j[mask],x[mask]]
    vals[mask]+=np.where(z==page.nodata,np.nan,z)*wt[mask]
  assert np.allclose(denom,1)
  print(k,tag,len(vals),np.isfinite(vals).sum(),flush=True)
  results[k]=vals
 return results
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as ex:
  jobs=[ex.submit(extract,tag,v,'--web' in sys.argv) for tag,v in catalog().items()]
  for j in jobs:j.result()
~~~~~

## 早期/增补测绘-01/compact.py

原文 SHA-256 78b491c0e1f3c271217b191d1ee2d49ba93a87f0d45cb636c80c8e6e39e8850d

~~~~~python
from canada import *
import struct
def index(tag,web):
 import tifffile
 v=catalog()[tag]
 url=v['assets']['dtm']['href']
 b=(H/(tag+'.16k')).read_bytes();e=(H/(tag+'.tag')).read_text()
 rows=[struct.unpack_from('<HHQQ',b,208+20*i) for i in range(struct.unpack_from('<Q',b,200)[0])]
 (_,_,n,o),(_,_,_,c)=[r for r in rows if r[0] in (324,325)]
 data=bytearray(4194304);data[:len(b)]=b
 tf=tifffile.TiffFile(io.BytesIO(data))
 page=tf.pages[0]
 idx=sorted(set(int(i) for k,(r,p) in routes().items() if ('whistler' in k)==tag.startswith('bc') for ids,*_ in pixels(v,page,p) for i in ids))
 print(tag,idx[0],idx[-1],len(idx),flush=True)
 for st,size in [(o,8),(c,4)]:
  lo=st+size*min(idx);hi=st+size*(max(idx)+1)
  f=H/(tag+'.'+str(lo)+'-'+str(hi-1))
  if web and not f.exists():write(f,getrange(url,lo,hi-1,e)[0])
  buf=f.read_bytes();assert len(buf)==hi-lo
  data[lo:hi]=buf
 tf=tifffile.TiffFile(io.BytesIO(data));page=tf.pages[0]
 print(tag,sum(page.databytecounts[i] for i in idx),sum(page.databytecounts[i]>0 for i in idx),[page.databytecounts[i] for i in idx][:6],flush=True)
 return page,url,e
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as ex:list(ex.map(lambda t:index(t,'--web' in sys.argv),catalog()))
~~~~~

## 早期/增补测绘-01/download.py

原文 SHA-256 325158b40afe5797c5d5d26b045a65ef450c1ecbcf34b4ea7e6d8afa86b92d09

~~~~~python
from compact import *
def run():
 jobs=[];queue=[]
 for tag in ('qc1','bc0','qc0'):
  page,url,e=index(tag,False)
  ids=sorted(set(int(i) for k,(r,p) in routes().items() if ('whistler' in k)==tag.startswith('bc') for all_ids,*_ in pixels(catalog()[tag],page,p) for i in all_ids))
  out=H/tag
  out.mkdir(exist_ok=True)
  assert out.resolve()==out
  for i in ids:
   n=page.databytecounts[i];a=page.dataoffsets[i];f=out/(str(i)+'.tile')
   if not n or f.exists():continue
   todo=[(url,e,a+j,a+min(j+131072,n)-1,H/'chunks'/(tag+'_'+str(i)+'_'+str(j))) for j in range(0,n,131072)]
   queue.extend(todo);jobs.append((f,todo,n))
 (H/'chunks').mkdir(exist_ok=True)
 def one(q):
  url,e,a,b,f=q
  if not f.exists():write(f,getrange(url,a,b,e)[0])
  assert f.stat().st_size==b-a+1
 with cf.ThreadPoolExecutor(12) as ex:
  todo=[ex.submit(one,q) for q in queue]
  print('requests',len(todo),flush=True)
  for i,fut in enumerate(cf.as_completed(todo)):
   if i%50==0:print(i,flush=True)
   try:fut.result()
   except Exception as e:print(str(e)[:160],flush=True)
 for f,todo,n in jobs:
  if all(a[-1].exists() for a in todo):
   buf=b''.join(a[-1].read_bytes() for a in todo)
   assert len(buf)==n
   write(f,buf)
if __name__=='__main__':run()
~~~~~

## 早期/增补测绘-01/evaluate.py

原文 SHA-256 8edc571c5ade0fd3cde2dab4fd5082a2611cb89d39e3887ae96c818b82e04ea4

~~~~~python
from predict import *
from collections import defaultdict
def table(f,rows):
 if not rows:return
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,list(rows[0]))
 w.writeheader();w.writerows(rows)
 write(H/(f+'.csv'),b.getvalue().encode('utf-8-sig'))
def process():
 raw=routes();catalogue=catalog()
 with np.load(H/'参考采样.npz') as a:surveys={k:a[k] for k in a.files}
 with np.load(H/'JAXA.npz') as a,np.load(H/'NASA.npz') as b:
  profiles={src:{k:db[k] for k in raw} for src,db in [('JAXA',a),('NASA',b)]}
 support=[];scores=[];blocks=[];chosen={};samples={}
 for k,(r,p) in raw.items():
  ops=[]
  for t,v in catalogue.items():
   name=t+'__'+k
   if name not in surveys:continue
   z=surveys[name];assert len(z)==len(p)
   ok=int(np.isfinite(z).sum());date=v['properties']['datetime']
   ops.append((-ok,-int(date[:10].replace('-','')),v['id'],t))
   support.append(dict(编号=k,项目=v['id'],目录时间=date,采样点=len(z),有效点=ok,缺点=len(z)-ok,采用='否'))
  *_,t=min(ops);z=surveys[t+'__'+k]
  chosen[k]=t;v=catalogue[t];km=float(r['公里'])
  next(a for a in support if a['编号']==k and a['项目']==v['id'])['采用']='是'
  samples[k]=np.column_stack([p,z])
  for span in [40,80,120]:
   ref=single.smooth(z,'tri',span//10+1)
   full=np.isfinite(ref).all()
   if full:
    assert np.isfinite(z).all()
    refu,refd=pair(ref)
   for src in profiles:
    orig,pred=profiles[src][k]
    assert len(p)==2*len(orig)-1 and np.isfinite([orig,pred]).all()
    seg=[]
    for i in range(0,len(orig)-1,25):
     end=min(i+25,len(orig)-1);y=ref[2*i:2*end+1];ok=np.isfinite(y).all()
     row=dict(编号=k,源=src,参考跨度=span,起点公里=km*i/(len(orig)-1),终点公里=km*end/(len(orig)-1),有效=int(ok),参考升='',参考降='')
     if ok:row['参考升'],row['参考降']=pair(y)
     for label,a in [('原',orig),('候选',pred)]:
      q=pair(a[i:end+1]);row[label+'升'],row[label+'降']=q
      row[label+'误差']=max(abs(q-pair(y))) if ok else ''
     seg.append(row)
    blocks.extend(seg)
    valid=[a for a in seg if a['有效']]
    can=len(valid)/len(seg)>=.9
    summary=dict(编号=k,家族=r['家族'],公里=km,源=src,参考跨度=span,项目=v['id'],块数=len(seg),有效块=len(valid),可计局部=int(can),完整=int(full),地形升=refu if full else '',地形降=refd if full else '')
    for label,a in [('原',orig),('候选',pred)]:
     q=pair(a);summary[label+'升'],summary[label+'降']=q
     summary[label+'误差']=max(abs(q-pair(ref))) if full else ''
     summary[label+'分块']=np.mean([x[label+'误差'] for x in valid]) if can else ''
     np.testing.assert_allclose(q,[sum(x[label+s] for x in seg) for s in '升降'],atol=1e-7,rtol=0)
    if full:np.testing.assert_allclose(pair(ref),[sum(x['参考'+s] for x in seg) for s in '升降'],atol=1e-7,rtol=0)
    scores.append(summary)
 assert len(scores)==30
 table('测绘覆盖',support);table('逐线测绘复核',scores);table('分块测绘复核',blocks)
 groups=[]
 for src in profiles:
  for kind in ('误差','分块'):
   for span in (40,80,120):
    sub=[r for r in scores if r['源']==src and r['参考跨度']==span and r['原'+kind]!='']
    fam=sorted(set(r['家族'] for r in sub))
    if not fam:continue
    def mean(c):return np.mean([np.mean([r[c+kind] for r in sub if r['家族']==f]) for f in fam])
    groups.append(dict(源=src,统计=kind,跨度=span,条数=len(sub),家族=len(fam),原=mean('原'),候选=mean('候选')))
 table('分组结果',groups)
 audit=[]
 off={r['编号']:r for r in read(H/'官网快照.csv') if r['编号'] in raw}
 for k,(r,p) in raw.items():
  o=off[k];assert o['sha256']==r['sha256']
  x=dict(编号=k,家族=r['家族'],官网=o['数据出处'],官方升=o['官方累计爬升米'] or o['累计爬升米'],官方降=o['官方累计下降米'] or o['累计下降米'])
  a=[q for q in scores if q['编号']==k and q['源']=='JAXA']
  for q in a:
   for s in '升降':x[str(q['参考跨度'])+s]=q['地形'+s]
  bad=[]
  for s in '升降':
   y=x['80'+s]
   x['官方减地形'+s]='' if y=='' else float(x['官方'+s])-y
   if y!='' and abs(x['官方减地形'+s])>max(50,.05*y):bad.append(s)
  x['复核']='参考不全' if x['80升']=='' else ('、'.join(bad) or '未触发')
  audit.append(x)
 table('官方差异复核',audit)
 for a in support:print(a['编号'],a['项目'],a['有效点'],a['采样点'])
 for a in groups:
  if a['跨度']==80:print(a)
if __name__=='__main__':process()
~~~~~

## 早期/增补测绘-01/predict.py

原文 SHA-256 f47c33de5ead83117218cfaa50205532b95dac6b559beeee713c81c939c45978

~~~~~python
"""Frozen independent model replays. No official values or terrain references."""
import sys,os
from pathlib import Path
if __name__=='__main__' and sys.argv[1]=='NASA':
 base_dir=Path(__file__).resolve().parent.parent
 if base_dir.name!='高程研究':base_dir=Path(os.environ['TRACKS_DIR'])/'高程研究'
 sys.path.insert(0,str(base_dir/'扩样-02'))
 import relief_cv
from canada import *
def inputs():
 data=routes()
 for r in read(W/'样本分层-01'/'待补参考.csv'):
  if r['编号']!='puglia_2026_CVT10':continue
  f=W.parent/r['文件'];check(f,r['sha256'])
  xy,=single.segments(f);d=single.dist(xy)
  t=np.linspace(0,d[-1],2*round(d[-1]/20)+1)
  p=np.array([np.interp(t,d,a) for a in xy.T]).T
  data[r['编号']]=(r,p)
 assert len(data)==6
 return data
def geocheck():
 from scipy.spatial import cKDTree
 def tree(r):
  xy,=single.segments(W.parent/r['文件']);x,y=np.radians(single.grid(xy,50).T)
  return cKDTree(6371000*np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1))
 new=[r for r,p in inputs().values()]
 old=read(W/'样本分层-01'/'样本快照.csv')
 rows=[]
 for q in old+new:
  t=tree(q)
  if q in new:
   for r,u in rows:
    assert r['sha256']!=q['sha256']
    if (t.maxes+51<u.mins).any() or (u.maxes+51<t.mins).any():continue
    ab=t.query(u.data,distance_upper_bound=51)[0]<=50
    ba=u.query(t.data,distance_upper_bound=51)[0]<=50
    assert min(ab.mean(),ba.mean())<.90
    if r['家族']==q['家族']:continue
    run=lambda b:int(np.diff(np.where(np.r_[True,~b,True])[0]).max()-1)
    length=min(run(ab),run(ba))*.05
    ov=ab.mean() if len(ab)<=len(ba) else ba.mean()
    assert ov<.70 and (ov<.40 or length<10)
  rows.append((q,t))
def pair(z):return np.maximum(0,np.diff(z)[:,None]*[1,-1]).sum(axis=0)
def predict(src):
 import guard_profile as gp
 seal=N/'横坡系数.json'
 check(seal,'c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659')
 cfg=gp.prepare() if src=='JAXA' else load(seal)
 if src=='JAXA':
  field,profile,base=gp.m.field,gp.m.profile,gp.m.baseline
  assert 'comparator' not in sys.modules
 elif src=='NASA':
  from relief_cv import initialize,nsample
  import extra_prediction as ex
  initialize('NASA')
  field,profile,base=lambda p:ex.field(p,nsample,(0,0)),ex.profile,ex.baseline
 else:raise ValueError(src)
 out={}
 for k,(r,p) in inputs().items():
  assert r['家族'] not in cfg['家族']
  q=p[::2];km=float(r['公里'])
  h,miss=field(q)
  assert not miss and np.isfinite(h).all()
  a,b,c=profile(h,km)
  change,edge,risk=gp.protection(q,h,cfg['全量'],a,b,c,base(h,km))
  z,t=gp.blend(b,edge,change)
  assert abs(pair(b).mean()/km-float(r['起伏密度']))<1.e-5 or src!='JAXA'
  assert np.max(abs(pair(z)-pair(b)-change))<1.e-6
  out[k]=np.array([b,z])
  print(k,src,np.round(pair(b),2),np.round(pair(z),2),flush=True)
 return out
if __name__=='__main__':
 src=sys.argv[1]
 if src=='JAXA':geocheck()
 data=predict(src)
 f=H/(src+'.npz')
 if f.exists():
  with np.load(f) as cached:
   assert set(cached.files)==set(data)
   for k,z in data.items():np.testing.assert_allclose(z,cached[k],atol=1.e-6,rtol=0)
 else:
  with f.open('xb') as out:np.savez_compressed(out,**data)
~~~~~

## 早期/增补测绘-01/province.py

原文 SHA-256 325d47e955498a30d6b43297efb5d1802c17f03d3c79e1740a15142cb1fdd0f4

~~~~~python
"""Upper bound on usable 500 m blocks in the provincial DEM index, no elevations merged."""
from canada import *
from evaluate import table
def audit(web=False):
 from pyproj import Transformer
 import tifffile
 data=load(H/'bcinfo6.json')['features'];index={}
 for g in data:
  key=g['properties']['maptile'];url=g['properties']['s3Url']
  assert url.startswith('https://nrs.objectstore.gov.bc.ca/')
  p=tifffile.TiffFile(io.BytesIO((H/(key+'.hdr')).read_bytes())).pages[0]
  ge=p.geotiff_tags
  assert ge['ProjectedCSTypeGeoKey']==3157 and ge['GTRasterTypeGeoKey']==2 and list(ge['ModelPixelScale'])[:2]==[1,1]
  index[key]=(p,url)
 assert not load(H/'bcinfo5.json')['features']
 crs=Transformer.from_crs(4326,3157,always_xy=True)
 out=[]
 for k,(r,pts) in routes().items():
  if 'whistler' not in k:continue
  x,y=crs.transform(*pts.T)
  padded=np.zeros(len(x),int);valid=np.zeros(len(x),int);keys=np.full(len(x),'',dtype=object)
  for key,(p,url) in index.items():
   x0,y0=p.geotiff_tags['ModelTiepoint'][3:5]
   i=np.floor(x-x0).astype(int);j=np.floor(y0-y).astype(int)
   m=(i>=0)&(i+1<p.shape[1])&(j>=0)&(j+1<p.shape[0])
   valid[m]+=1
   padded[(i>=-10)&(i<=p.shape[1]+10)&(j>=-10)&(j<=p.shape[0]+10)]+=1
   ids=j//512*math.ceil(p.shape[1]/512)+i//512
   for a in np.unique(ids[m]):
    if p.databytecounts[a]>1100:continue
    keys[m&(ids==a)]=key+'_'+str(a)
  n=math.ceil((len(x)-1)/50)
  free=set(range(n));used=[]
  while len(free)>=.9*n:
   votes={}
   for b in sorted(free):
    for j in range(50*b+1,min(50*b+50,len(x)-1)):
     if padded[j]==0:votes.setdefault('outside',set()).add(b)
     if padded[j]==1 and valid[j]==1 and keys[j]:votes.setdefault(keys[j],set()).add(b)
   if not votes:break
   best=max(votes,key=lambda z:len(votes[z]))
   if best!='outside':
    key,idx=best.split('_');idx=int(idx);p,url=index[key]
    f=H/(best+'.empty')
    if web and not f.exists():
     a=p.dataoffsets[idx];write(f,getrange(url,a,a+p.databytecounts[idx]-1)[0])
    z=p.decode(f.read_bytes(),idx)[0]
    assert (z==p.nodata).all()
   used.append(best);free-=votes[best]
  out.append(dict(编号=k,总块数=n,已证实缺值块=n-len(free),可用比例上界=len(free)/n,证据=' '.join(used)))
 print(out)
 table('省级保守复核',out)
if __name__=='__main__':audit('--web' in sys.argv)
~~~~~

## 早期/增补测绘-01/reference.py

原文 SHA-256 c425b0057e016589a8d6ad48528e41c3d69ce2d61a3c90c709a89ea72f297cc1

~~~~~python
"""No prediction inputs. Native DTM support and complete-profile extraction."""
import io,zipfile
from predict import inputs
from compact import index
from canada import *
def italy():
 from pyproj import Transformer
 k='puglia_2026_CVT10';p=inputs()[k][1]
 x,y=Transformer.from_crs(4326,32633,always_xy=True).transform(*p.T)
 allz=[]
 for t in range(1,5):
  f=H/('49212'+str(t)+'_asc.zip')
  assert f.name in (H/'dtm31.html').read_text(errors='ignore')
  with zipfile.ZipFile(f) as a:
   fn,=a.namelist()
   assert fn.lower().endswith('.asc') and a.getinfo(fn).file_size<10000000
   stream=io.BytesIO(a.read(fn).replace(b',',b'.'))
   hdr={k.lower():float(v) for k,v in [stream.readline().decode().split() for _ in range(6)]}
   z=np.loadtxt(stream).reshape(int(hdr['nrows']),int(hdr['ncols']))
  assert z.shape==(hdr['nrows'],hdr['ncols']) and hdr['cellsize']==8
  z[z==hdr['nodata_value']]=np.nan
  z=z[::-1]
  def idx(q,axis):return (q-hdr[axis+'llcenter'])/8 if axis+'llcenter' in hdr else (q-hdr[axis+'llcorner'])/8-.5
  a=idx(x,'x');b=idx(y,'y')
  i=np.floor(a).astype(int);j=np.floor(b).astype(int)
  v=(i>=0)&(j>=0)&(i+1<z.shape[1])&(j+1<z.shape[0])
  raw=np.full(len(p),np.nan)
  raw[v]=sum(z[j[v]+dy,i[v]+dx]*(1-abs(a[v]-i[v]-dx))*(1-abs(b[v]-j[v]-dy)) for dx in (0,1) for dy in (0,1))
  allz.append(raw)
  print(f.name,np.isfinite(raw).sum(),flush=True)
 overall=np.array(allz)
 print('Italy exploratory support',np.isfinite(overall).any(axis=0).sum(),len(p))
def compute():
 import canada
 def compact_header(tag,v,web):
  page,url,e=index(tag,False)
  assert page.is_tiled and page.dtype==np.float32 and page.nodata==v['assets']['dtm']['nodata']
  assert list(page.shape)==v['properties']['proj:shape']
  assert page.geotiff_tags['ProjectedCSTypeGeoKey']==3979
  return page,url,e
 canada.header=compact_header
 data={}
 for tag,v in catalog().items():
  for k,z in extract(tag,v,False).items():data[tag+'__'+k]=z
 return data
if __name__=='__main__':
 if '--italy' in sys.argv:italy()
 else:
  data=compute()
  f=H/'参考采样.npz'
  if f.exists():
   with np.load(f) as archive:
    assert set(archive.files)==set(data)
    for k,z in data.items():np.testing.assert_allclose(z,archive[k],atol=1e-7,rtol=0,equal_nan=True)
  else:
   with f.open('xb') as out:np.savez_compressed(out,**data)
~~~~~

## 早期/增补测绘-01/sensitivity.py

原文 SHA-256 aaa13f005369ceb96d55102993e552e0647966af27a93009539e8d94275ccb7d

~~~~~python
"""Position perturbation diagnostic. Never used for selection."""
from compact import *
from evaluate import table,pair
def run():
 from pyproj import Transformer
 import scipy.ndimage as ndi
 tag='qc1'
 k='utmb_2026_borealys_ptite-5k'
 page,url,e=index(tag,False)
 assert tag+'__'+k in np.load(H/'参考采样.npz').files
 gt=page.geotiff_tags
 assert gt['GTRasterTypeGeoKey']==1 and gt['ProjectedCSTypeGeoKey']==3979
 x0,y0=gt['ModelTiepoint'][3:5]
 x,y=Transformer.from_crs(4326,3979,always_xy=True).transform(*routes()[k][1].T)
 pts=np.column_stack([x-x0-.5,y0-y-.5])
 low=np.floor(pts.min(axis=0)).astype(int)-15
 canvas=np.full(tuple((np.ceil(pts.max(axis=0)).astype(int)-low+16)[::-1]),np.nan)
 for f in (H/tag).glob('*.tile'):
  i=int(f.stem);a,b=divmod(i,math.ceil(page.shape[1]/512))
  x,y=b*512-low[0],a*512-low[1]
  raw=page.decode(f.read_bytes(),i)[0][0,:,:,0]
  canvas[max(0,y):y+512,max(0,x):x+512]=np.where(raw==page.nodata,np.nan,raw)[max(-y,0):max(-y,0)+canvas[max(0,y):y+512,max(0,x):x+512].shape[0],max(-x,0):max(-x,0)+canvas[max(0,y):y+512,max(0,x):x+512].shape[1]]
 points=pts-low
 out=[]
 for s in [0,1,3,5,10]:
  for dx,dy in ([(0,0)] if not s else [(s,0),(-s,0),(0,s),(0,-s)]):
   z=ndi.map_coordinates(canvas,(points+[dx,-dy])[:,::-1].T,order=1,mode='constant',cval=np.nan)
   if s==0:
    ref=np.load(H/'参考采样.npz')[tag+'__'+k]
    np.testing.assert_allclose(z,ref,atol=1.e-6,rtol=0)
   u,d=pair(single.smooth(z,'tri',9))
   if not s:u0,d0=u,d
   ok=np.isfinite(z).all()
   out.append(dict(编号=k,东移米=dx,北移米=dy,缺测数=int(np.isnan(z).sum()),升=u if ok else '',降=d if ok else '',最大变动=max(abs(u-u0),abs(d-d0)) if ok else ''))
 table('定位敏感性',out)
 print([(s,max([r['最大变动'] for r in out if abs(r['东移米'])+abs(r['北移米'])==s and not r['缺测数']],default=None)) for s in [0,1,3,5,10]])
if __name__=='__main__':run()
~~~~~

## 早期/增补测绘-01/verify.py

原文 SHA-256 a410ed16b7f36752457b5cc2b5c047d5fa29736b241986f0ea68d33ba00a75fc

~~~~~python
"""Offline verification, base mode requires only the existing project runtime."""
from evaluate import *
import subprocess
def verify():
 if not __debug__:raise ValueError('Run without -O')
 manifest=load(H/'校验.json')
 for key,h in manifest.items():check(H/key,h)
 assert len([k for k in manifest if k.endswith('.tile')])==193
 assert len([k for k in manifest if k.endswith('.hdr')])==3
 check(N/'横坡系数.json','c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659')
 assert sum(r['状态']=='新增独立验证' for r in read(H/'准入.csv'))==1
 for src in ['JAXA','NASA']:subprocess.run([sys.executable,'-B',str(H/'predict.py'),src],check=True)
 process()
 a=read(H/'逐线测绘复核.csv')
 assert len(a)==30 and sum(x['完整']=='1' for x in a)==6
 assert all(x['完整']==x['可计局部']==str(int('borealys' in x['编号'])) for x in a)
 assert all(x['地形升']==x['地形降']==x['候选误差']==x['原误差']==x['原分块']==x['候选分块']=='' for x in a if x['完整']=='0')
 assert len(read(H/'分块测绘复核.csv'))==2376
 if '--raw' in sys.argv:
  for f,args in [('reference',[]),('reference',['--italy']),('province',[]),('sensitivity',[])]:
   subprocess.run([sys.executable,'-B',str(H/(f+'.py')),*args],check=True)
 for key,h in manifest.items():check(H/key,h)
 print('PASS',len(manifest),'files',flush=True)
if __name__=='__main__':verify()
~~~~~

## 早期/官方线路对照-01/复算工具/assign87.py

原文 SHA-256 77d822f6692717be95495a4a1bc4afec65b403ff638624d969f1cce461b66e3d

~~~~~python
"""Select folds from geometry alone before prediction, regardless of official results."""
from source87 import *
def space(rows,lib):
    import isolate71 as I
    from scipy.spatial import cKDTree
    for key in ['空间冻结65.json','扩样折52.json','窗口冻结68.json','窗口68.npz']:checked(15,key)
    group=doc(checked(15,'扩样折52.json'))['rows']
    splits=doc(checked(15,'空间冻结65.json'))['splits'][:10]
    meta=read(checked(16,'尺度覆盖70.csv'))
    assert len(meta)==len(group)==1297
    coords=[]
    for f in ['development40.npz','extra44.npz','extra51.npz']:
        with np.load(checked(15,f),allow_pickle=False)as a:coords.extend(a['p'+str(t)]for t in range(sum(k.startswith('p')for k in a)))
    assert len(coords)==len(group)
    versions={v['版本ID']:v for v in journal('路线分类')}
    ev=defaultdict(set);fam=defaultdict(set);g=[];oldcells=defaultdict(set)
    audited={q['SHA256']:q['家族']for q in read(D/'清单/逐线审计.csv')}
    for j,v in enumerate(meta):
        assert int(v['i'])==j and group[j]['key']==v['key']and group[j]['group']==v['group']
        grp=v['group'];g.append(grp)
        src=versions.get(v['version'])
        if src is not None:
            name=I.event(src)
            if name:ev[name].add(grp)
            if src['SHA256']in audited:fam[audited[src['SHA256']]].add(grp)
        for c in lib.cells16(coords[j]):oldcells[c].add(grp)
    xyz=[I.cart(p)for p in coords];grid=[set(I.code68(p))for p in xyz]
    centers,codes,index,permit=I.window_check()
    planned={};audit=[]
    for row in rows:
        f=raw(row);k=row['key'];a=versions[row['version']]
        p,km=lib.points(f);p=p[::2];q,=lib.single.segments(f)
        close(p,lib.single.grid(q,20),1.e-10)
        x=I.cart(p);ids=[j for j,v in enumerate(meta)if v['version']==row['version']]
        assert len(ids)<=1
        if ids:
            assert k==meta[ids[0]]['key']
            close(p,coords[ids[0]],1.e-10)
        named=ev[I.event(a)]|fam[row['family']]|{'group/'+row['family']}|{g[i]for i in ids}
        local=set().union(*(oldcells[c]for c in lib.cells16(p)))
        mesh=set(I.code68(x));blocked={j for j,bins in enumerate(grid)if bins&mesh}
        mask=np.isin(codes,sorted(mesh),assume_unique=True,kind='sort')[index].any(1)
        planned[k]=dict(coords=x,km=km,n=len(p),ids=ids,named=named,local=local,blocked=blocked,mask=mask,valid=[],family=[],current=[])
    for j,part in enumerate(splits):
        assert part['area']=='full'and part['fold']==j
        train=set(part['train']);test=set(part['test'])
        active=permit[j];groups={g[i]for i in train}
        tree=cKDTree(np.vstack([xyz[i]for i in sorted(train)]))
        window=cKDTree(centers[active])
        for key,b in planned.items():
            points=b['coords']
            same=len(b['named']&groups);nearby=len(b['local']&groups)
            occupied=len(train&b['blocked']);conflicts=int(b['mask'][active].sum())
            gap=float(tree.query(points,workers=2)[0].min())
            mind=float(window.query(points,workers=2)[0].min())
            is_test=bool(test.intersection(b['ids']))
            is_family=bool(b['named']&{g[i]for i in test})
            ok=same==nearby==occupied==conflicts==0 and gap>5100. and mind>5300.
            audit.append(dict(key=key,fold=j,exact=int(is_test),family=int(is_family),route_gap_m=gap,window_gap_m=mind,
                            training_family=same,cell_overlap=nearby,training_grid=occupied,window_grid=conflicts,valid=int(ok)))
            if ok:b['valid'].append(j)
            if is_family:b['family'].append(j)
            if is_test:b['current'].append(j)
        del tree,window
    result=[]
    for v in rows:
        b=planned[v['key']];old=b['current'];eligible=b['valid']
        first=[j for j in b['family']if j in eligible]
        if b['ids']:
            assert len(old)==1
            j=old[0]if old[0]in eligible else -1
            why='原十折外'
        else:
            j=first[0]if first else min(eligible,default=-1)
            why='同场家族留出'if first else'首个隔离合格折'
        a=[r for r in audit if r['key']==v['key']and r['fold']==j]
        out=dict(v,km=b['km'],n=b['n'],fold=j,reason=why,original=b['ids'],choices=eligible,
                 minimum_m=a[0]['route_gap_m'] if a else None,window_m=a[0]['window_gap_m'] if a else None)
        result.append(out)
        print(v['id'],v['key'],why,j,len(eligible),flush=True)
        if not a:print('unavailable',v['key'],[r for r in audit if r['key']==v['key']and (r['exact']or not b['ids'])][:3],flush=True)
    return result,audit
def main():
    if len(sys.argv)!=3:raise SystemExit('assign87.py old_folder new_output_folder')
    old=Path(sys.argv[1]).absolute();dest=Path(sys.argv[2]).absolute()
    assert dest==dest.resolve()and not dest.exists()and dest.parent.is_dir()and not dest.is_relative_to(D.parent)
    morning=baseline(old)
    rows,tiles=register(morning)
    assert len(rows)==33 and len(tiles)==40
    lib,_=sdk()
    result,audit=space(rows,lib)
    assert len(audit)==330 and sum(bool(q['original'])for q in result)==15
    dest.mkdir()
    save(dest/'隔离复核.csv',audit)
    save(dest/'早间基线.csv',morning)
    files={n:sha(HERE/n)for n in ['复测口径.md','source87.py','assign87.py']}
    lock=dict(old=LEGACY,archive=LOCKS,models=WEIGHTS,seed=SEEDS,protocol=files,main=4231,rows=result,
              tiles={n:v['SHA256']for n,v in sorted(tiles.items())},data={n:sha(dest/n)for n in ['隔离复核.csv','早间基线.csv']})
    write(dest/'复测分折.json',lock)
    print('locked',sha(dest/'复测分折.json'),'assigned',sum(v['fold']>=0 for v in result))
if __name__=='__main__':main()
~~~~~

## 早期/官方线路对照-01/复算工具/audit87.py

原文 SHA-256 393efc5b1470384a5f196635018c9200d629ad38b263ef5a3f6db5c7cf1178ac

~~~~~python
"""Independent check of profile totals, charted quantities, sources, and signs. Python 3.11+, NumPy, openpyxl."""
import csv, hashlib, json, sys, math, statistics as st, zipfile
from pathlib import Path
import openpyxl
import numpy as np

D=Path('<local-path>')
H=Path(__file__).resolve().parent
def h(f):
    with f.open('rb')as src:return hashlib.file_digest(src,'sha256').hexdigest()
def load(f):return json.loads(f.read_bytes())
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as g:return list(csv.DictReader(g))
def check(x,y,e=1e-7):
    if x is None or y is None:
        assert x is y,(x,y)
    elif isinstance(y,str):
        assert x==y,(x,y)
    else:
        assert math.isclose(float(x),float(y),rel_tol=1.e-13,abs_tol=e),(x,y)
def same(xs,ys,eps=1e-7):
    for x,y in zip(xs,ys,strict=True):check(x,y,eps)
def measure(a,length):
    d=np.diff(a);gap=length*1000/len(d)
    return [math.fsum(math.hypot(gap,z)for z in d)/1000,math.fsum(d[d>0]),-math.fsum(d[d<0])]
def verify(folder,legacy=None):
    if not __debug__:raise RuntimeError('Enable assertions')
    assert folder.resolve()==folder
    q=load(folder/'复测分折.json')
    for file,hash0 in [('复测分折.json','d5dc282abbd45455ad8b68d741b6851aefaa660bdfe30b2553d0f86a01623955'),('补充分折.json','766db78e9fcf89c61cb785e1be61274c05c0a9d0288e536b24bb86d12162e260'),('预测冻结.json','c764b1c88487a95d3cd2a4c982f214e9457e6f72d4227632fc9111161612b4b6'),('复测核对.json','f46f23312834b187e4fcd60fc402982d88adee66d045cb0e03d027d77ae39f89'),('同折核对.json','61f25b66230e14807364a6e245343361a6e152c752a6522c7222c00d8b1d2abf')]:
        assert h(folder/file)==hash0,file
        item=load(folder/file)
        for k,v in item.get('data',item.get('files',{})).items():assert h(folder/k)==v
    xl=(folder.parent if folder.name=='明细' and (folder.parent/'33场官方线路复测.xlsx').is_file()else folder)/'33场官方线路复测.xlsx'
    with zipfile.ZipFile(xl)as z:assert not z.testzip()and not any('externalLinks/'in k or k.endswith(('bin','vbaProject')) for k in z.namelist())
    wb=openpyxl.load_workbook(xl)
    titles=['总体对照','逐场变化','里程','累计爬升','累计下降','独立测绘','分组汇总','种子对照','来源与校验']
    assert wb.sheetnames==titles
    tabs=wb.worksheets
    for i,(w,num,cols)in enumerate(zip(tabs,[32,37,37,37,37,49,121,103,37],[12,17,22,18,18,15,21,18,19])):
        assert w.max_row==num and w.max_column==cols and w.freeze_panes and w.print_area
        if i:
            assert w.auto_filter.ref.endswith(str(num))
            assert tabs[0].cell(23+i,1).hyperlink.location=="'"+w.title+"'!A1"
        assert all(t.data_type not in ('e','f')for rr in w for t in rr)
    official=read(folder/'早间基线.csv');matrix=read(folder/'逐场复测.csv')
    old=load(folder/'预测冻结.json');order=old['tags']
    full=read(folder/'推理明细.csv')
    assert len(official)==len(matrix)==33 and len(order)==12 and len(full)==396
    p15=D/'1.5.0研究-15';p18=D/'1.5.0研究-18';p10=D/'1.5.0研究-10'
    files15=load(p15/'研究清单69.json');files18=load(p18/'研究清单80.json')
    assert h(p15/'研究清单69.json')=='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61' and h(p18/'研究清单80.json')=='d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b'
    for file in ['development40.npz','样本40.json','空间冻结65.json','扩样折52.json']:
        assert h(p15/file)==files15[file]
    assert h(p10/'研究清单36.json')=='3e7ee6112be8975f29cd2aeb247d256427b0f66d3d32321e3d44f064b99933f1'
    assert h(p10/'地表逐线36.csv')==load(p10/'研究清单36.json')['地表逐线36.csv']
    rc={r['key']:r for r in read(p10/'地表逐线36.csv')if r['region']=='full'and r['method']=='rate'}
    ds=load(p15/'样本40.json')['rows'];by={row['key']:n for n,row in enumerate(ds)}
    oldrows=read(folder/'同折升降15.csv')
    bank={};ground={};nstation=0;md=0;ag=0
    def vals(s,i):return [v.value for v in tabs[s][i]]
    with np.load(folder/'同线剖面.npz',allow_pickle=False)as z,np.load(p15/'development40.npz',allow_pickle=False)as dtm:
        for i,(r,b) in enumerate(zip(matrix,official,strict=True),1):
            m=q['rows'][i-1];nstation+=int(r['n'])
            assert m['key']==r['key'] and m['sha']==r['sha']==b['原件SHA256'] and r['family']==b['家族']
            assert h(D.parent/'路线原料库/数据'/m['path'])==m['sha']
            assert tabs[8].cell(i+4,6).hyperlink.target==r['url']==b['出处']
            ref=[float(r['pub_'+v])for v in ['km','up','down']]
            same(ref,[float(b['官方'+k])for k in ('km','升m','降m')])
            km=float(r['km2']);check(km,float(b['2Dkm']))
            y=z[str(i)];assert y.shape==(12,int(r['n']))
            out={'pub':ref,'2D':[km,None,None]}
            for a,tag in zip(y,order,strict=True):
                got=measure(a,km);out[tag]=got
                same(got,[float(r[tag+'_'+k]) for k in ('km','up','down')])
                check(got[1]-got[2],float(a[-1]-a[0]))
                assert got[0]>km and np.isfinite(a).all()
                if tag in ['direct','base','R36']:
                    prefix=dict(direct='直接',base='1.4',R36='R36')[tag]
                    same(got,[float(b[prefix+k])for k in ('km','升m','降m')])
            bank[i]=out
            if r['key']in by:
                idx=by[r['key']];assert m['original']==[idx]
                assert r['reference']=='1' and len(dtm['z'+str(idx)])==y.shape[1]*2-1
                survey=measure(dtm['z'+str(idx)],km)
                same(survey,[float(r['survey_'+k])for k in ('km','up','down')])
                ground[i]=survey
                local=rc[r['key']];check(local['fold'],r['fold'])
                held=[None,float(local['up']),float(local['down'])]
                dual=oldrows[md]
                assert dual['key']==r['key']
                same([dual['hold36_up'],dual['hold36_down']],held[1:])
                for t,k in enumerate([1,2,0]):
                    v=vals(5,5+md*3+t)
                    same(v[2:8],[ref[k],survey[k],out['base'][k],out['R36'][k],held[k],out['S4231'][k]])
                    x=out['S4231'][k];o=out['R36'][k];u=1 if k else 1000
                    delta=lambda y,b:(abs(x-y)-abs(b-y))*u
                    same(v[8:14],[(x-survey[k])*u,x/survey[k]-1,x/ref[k]-1,delta(survey[k],held[k])if k else None,delta(ref[k],o),delta(survey[k],o)])
                md+=1
                file='JAXA整线76_'+r['fold']+'.npz'
                assert h(p18/file)==files18[file]
                with np.load(p18/file,allow_pickle=False)as side:
                    n0=side[str(idx)]
                    assert n0.shape==(6,len(y[0]))
                    np.testing.assert_allclose(n0,y[[order.index(k+str(s))for s in [4231,4321,4379]for k in 'CS']],rtol=0,atol=1.e-6)
                    ag+=len(n0)
            else:assert r['reference']=='0'and not r['survey_up']and not r['survey_down']and not r['survey_km']
            a=vals(1,4+i);assert a[1]==b['赛事']
            for j,k in enumerate([1,2,0]):
                unit=1 if k else 1000
                x=out['S4231'][k];oldv=out['R36'][k]
                same(a[4+j*4:8+j*4],[ref[k],oldv,x,unit*(abs(x-ref[k])-abs(oldv-ref[k]))])
                v=vals(k+2,i+4);assert v[1]==b['赛事']
                same(v[4:8],[ref[k],x,(x-ref[k])*unit,x/ref[k]-1])
                for col,tag in enumerate(['R36','L4231','base','direct']):
                    same(v[8+col*2:10+col*2],[out[tag][k],out[tag][k]/ref[k]-1])
                if not k:
                    orig=float(b['原GPXkm'])if b['原GPXkm']else None
                    same(v[16:20],[km,km/ref[0]-1,orig,orig/ref[0]-1 if orig is not None else None])
                same(v[-2:],[ground[i][k],ground[i][k]/ref[k]-1]if i in ground else [None,None])
            for j,s in enumerate(['4231','4321','4379']):
                data=vals(7,5+(i-1)*3+j);assert data[0]==r['event']
                for k in range(3):
                    same(data[4+4*k:8+4*k],[out[c+s][k]for c in 'LCS']+[out['S'+s][k]/ref[k]-1])
    assert nstation==136202 and md==15 and ag==90
    groups=read(folder/'同组汇总.csv')
    assert len(groups)==117
    for j,z in enumerate(groups,5):
        a=vals(6,j);check(a[0],z['group']);check(a[3],int(z['count']))
        def keep(i):
            b=official[i-1];g=z['group']
            return g=='全部 33'or (g=='隔离 32'and i!=28) or g==b['来源组']or g==b['地区']or(g=='欧洲'and b['地区']not in ('中国','美国'))or(g=='有测绘 15' and i in ground)
        ids=[i for i in bank if keep(i)]
        tag=z['model'];check(a[3],len(ids))
        ref=ground if z['target']=='survey'else {i:bank[i]['pub']for i in ids}
        for k in range(1 if tag=='2D'else 3):
            diff=[abs(bank[i][tag][k]-ref[i][k]) for i in ids]
            rel=[delta/ref[i][k]for delta,i in zip(diff,ids)]
            center=st.median(rel);mean=st.fmean(rel);p90=st.quantiles(rel,n=10,method='inclusive')[-1]
            same([a[4+k],a[7+k],a[10+k],a[18+k]],[center,mean,p90,st.fmean(diff)*(1 if k else 1000.)])
            if tag!='R36':check(a[15+k],sum(diff[b]<abs(bank[i]['R36'][k]-ref[i][k]) for b,i in enumerate(ids)))
            if z['group']=='全部 33' and j<=11:
                s=vals(0,j)
                if k==0:
                    same(s[2:6],[center,mean,p90,sum(v<=.01 for v in rel)])
                    if tag!='2D':check(s[6],sum(diff[b]<abs(bank[i]['2D'][0]-ref[i][0]) for b,i in enumerate(ids)))
                else:same([s[6+k],s[8+k]],[center,p90])
        if tag!='2D':
            hit=sum(max(abs(bank[i][tag][k]/ref[i][k]-1)for k in [1,2])<=.03 for i in ids)
            check(a[14],hit)
            if z['group']=='全部 33'and j<=11:check(vals(0,j)[11],hit)
    if legacy:
        original=legacy/'赛事三维里程复测.xlsx'
        assert h(original)==q['old'][original.name]
        prior=openpyxl.load_workbook(original,data_only=True)
        for i in range(12):
            old=[c.value for c in prior.worksheets[0][i+5]]
            new=vals(6,5+13*[0,2,3][i//4]+i%4)
            for pos1,pos2 in [(2,3),(3,4),(4,7),(5,10),(6,13),(8,5),(9,6)]:check(new[pos2],old[pos1])
        prior.close()
    print('Verified',len(bank),'GPX,',len(ground),'survey profiles,',ag,'archived CNN profiles,',nstation,'stations,',len(groups),'summaries,',len(wb.worksheets),'tabs')
    wb.close()
if __name__=='__main__':verify(Path(sys.argv[1]).absolute(),Path(sys.argv[2]).absolute()if len(sys.argv)>2 else None)
~~~~~

## 早期/官方线路对照-01/复算工具/book87.py

原文 SHA-256 bab52a3e3a40bc81086aed82c15a7b41647ddeeb89ee6f157b24823152d90c96

~~~~~python
"""Report 1.0.0. Workbook is a static view of frozen figures. No macros or external formulas."""
from pair87 import *
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as C
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.dimensions import ColumnDimension
from openpyxl.worksheet.properties import PageSetupProperties
from datetime import datetime
from functools import lru_cache
OUTNAME='33场官方线路复测.xlsx'
DATE='2026.12.26'
MODELS={'2D':'二维球面','direct':'JAXA 直接','base':'1.4.0','R36':'早间 R36','L4231':'局部 L','C4231':'卷积 C','S4231':'最新 S','hold36':'R36 留出'}
for i0 in (4321,4379):
    for kind in 'LCS':MODELS[kind+str(i0)]=kind+' · '+str(i0)
PRIMARY=['2D','direct','base','R36',L,'C4231',S]
NAVY='14344A';TEAL='086A65';BLUE='255177';INK='163549';FINE='3B586D';SEA='D9F1EA';OCEAN='E8F1FA'
GREY='F2F6F9';AMBER='FCE7C9';ORANGE='884300';RED='FFE3DA';BRICK='932C19';WHITE='FFFFFF'
NUM='#,##0.0';DIFF='+#,##0.0;-#,##0.0;0.0';KM='0.000';PCT='0.000%';SIGNED='+0.000%;-0.000%;0.000%';COUNT='0'
@lru_cache(None)
def fill(c):return PatternFill(fill_type='solid',fgColor=c)
@lru_cache(None)
def font(col,bold=False,size=10,under=False):return Font(name='Microsoft YaHei UI',size=size,bold=bold,color=col,underline='single' if under else None)
@lru_cache(None)
def align(pos,wrap=False):return Alignment(horizontal=pos,vertical='center',wrap_text=wrap,indent=0 if pos=='center'else 1)
def cell(ws,r,j,v,color=INK,bg=None,bold=False,size=10,pos=None,fmt=None,wrap=False):
    t=ws.cell(r,j)
    if isinstance(v,np.generic):v=v.item()
    if isinstance(v,float):assert np.isfinite(v)
    t.value=v if v!=''else None
    if isinstance(v,str)and v:t.data_type='s'
    if bg:t.fill=fill(bg)
    t.font=font(color,bold,size)
    t.alignment=align(pos or ('right'if isinstance(v,(float,int))else 'left'),wrap)
    if fmt:t.number_format=fmt
    return t
def band(ws,row,n,text,bg=NAVY,col=WHITE,size=11,height=25,bold=True,start=1):
    ws.merge_cells(start_row=row,start_column=start,end_row=row,end_column=n)
    t=cell(ws,row,start,text,col,bg,bold,size,'left',wrap=True)
    ws.row_dimensions[row].height=height
    return t
def heading(ws,row,cols,focus=()):
    ws.row_dimensions[row].height=35
    for i,label in enumerate(cols,1):cell(ws,row,i,label,WHITE,TEAL if i in focus else BLUE,True,10,'center',wrap=True)
def sheet(wb,name,widths,title,sub,freeze,accent=TEAL,zoom=85):
    w=wb.create_sheet(name)
    w.sheet_view.showGridLines=False;w.sheet_view.zoomScale=zoom
    w.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    w.sheet_properties.tabColor=accent
    w.page_setup.orientation='landscape';w.page_setup.paperSize=w.PAPERSIZE_A3
    w.page_setup.fitToWidth=1;w.page_setup.fitToHeight=0
    w.page_margins=PageMargins(left=.28,right=.28,top=.48,bottom=.48,header=.2,footer=.2)
    w.print_options.horizontalCentered=True
    w.oddFooter.left.text='高程研究   /   1.5.0   /   '+DATE
    w.oddFooter.right.text='&P   /   &N'
    for j,v in enumerate(widths,1):w.column_dimensions[C(j)].width=v
    w.freeze_panes=freeze;w.print_title_rows='1:4'
    bar=min(len(widths),12 if name=='总体对照'else 9)
    band(w,1,bar,title,size=15,height=32)
    band(w,2,bar,sub,bg=GREY,col=FINE,bold=False,height=33)
    w.row_dimensions[3].height=7
    return w
def link(c,tab):
    c.hyperlink=Hyperlink(ref=c.coordinate,location="'"+tab+"'!A1",display=str(c.value))
    c.font=font('0B6360',True,10,True)
def style_row(ws,i,values,fmts,highlight=(),pct=(),lift=(),grey=(),labels=(),height=31,shade=None):
    assert len(values)==len(fmts),(ws.title,len(values),len(fmts))
    ws.row_dimensions[i].height=height
    for j,(v,fmt)in enumerate(zip(values,fmts),1):
        bg=shade or (WHITE if i%2 else GREY);color=INK;bold=False
        if j in grey:bg=OCEAN
        if j in highlight:bg=SEA;bold=True;color=TEAL
        if j in pct and v not in ('',None):
            if abs(v)<=.005:bg=SEA;color=TEAL
            if abs(v)>.02:bg=AMBER;color=ORANGE
        if j in lift and v not in ('',None):
            if v<0:bg=SEA;color=TEAL
            elif v>0:bg=RED;color=BRICK
        cell(ws,i,j,v,color,bg,bold,10,'left' if j in labels else ('right' if fmt else 'center'),fmt,fmt==None)
def end(ws,n,r):
    ws.auto_filter.ref=f'A4:{C(n)}{r}'
    ws.print_area=f'A1:{C(n)}{r}'
    if ws.title!='分组汇总':ws.page_setup.fitToHeight=1
def summary(wb,rows,m,same):
    w=sheet(wb,'总体对照',[20,9,14,14,14,14,14,14,14,14,14,14],
        '33 场官方原线  /  早间 R36 与最新深度学习模型',
        '同一批 GPX、同一份 JAXA 和同一套距离口径。差异均取绝对值，每场等权。最新 S 使用预先固定的主种子 4231。','B5',zoom=90)
    band(w,1+2,12,'01    相对赛事公告    ·    里程变化很小，升降与公告的差异中位数略增，P90 略降。',bg=TEAL,height=25)
    heading(w,4,['方法','场数','里程\n中位数','里程\n平均','里程\nP90','里程差\n≤ 1%','里程更近\n相比二维','爬升\n中位数','下降\n中位数','爬升\nP90','下降\nP90','升降均在\n±3% 内'],[3,8,9,12])
    for i,v in enumerate(PRIMARY,5):
        r=m['全部 33','pub',v]
        values=[MODELS[v],r['count'],r['km_p50'],r['km_avg'],r['km_p90'],r['within1'],r['closer2']if v!='2D' else None,
                r['up_p50'],r['down_p50'],r['up_p90'],r['down_p90'],r['within3']]
        style_row(w,i,values,[None,COUNT,PCT,PCT,PCT,COUNT,COUNT,PCT,PCT,PCT,PCT,COUNT],highlight=list(range(1,13))if v==S else [],labels=[1],height=23,shade=OCEAN if v=='R36'else None)
    band(w,12,12,'02    与早间 R36 逐场配对    ·    正负变化按未取整的绝对差判定。',bg=TEAL)
    heading(w,13,['公告指标','总数','更接近','更偏离','持平','R36 均差\n米','最新 S 均差\n米','新旧结果差\n中位数 · 米','新旧结果差\n最大值 · 米','R36\n平均相对差','最新 S\n平均相对差','S 更接近\n相比 L'],[3,4])
    for j,k in enumerate(['km','up','down']):
        x=m['全部 33','pub',S];y=m['全部 33','pub','R36']
        delta=abs(valueset(rows,S)[:,j]-valueset(rows,'R36')[:,j])*(1000 if j==0 else 1)
        style_row(w,14+j,[NAMES[j],33,*[x[k+'_R36_'+z]for z in ['better','worse','tie']],y[k+'_mae_m'],x[k+'_mae_m'],np.median(delta),max(delta),y[k+'_avg'],x[k+'_avg'],x[k+'_L4231_better']],
                  [None,COUNT,COUNT,COUNT,COUNT,NUM,NUM,NUM,NUM,PCT,PCT,COUNT],highlight=[3],labels=[1],height=24)
    band(w,17,12,'03    同版独立测绘 15 场    ·    旧模型另取对应留出结果。数值为平均绝对误差，取米。',bg=TEAL)
    heading(w,18,['对照','场数','爬升\n1.4.0','爬升\nR36 留出','爬升\n最新 S','爬升\nS 更接近','下降\n1.4.0','下降\nR36 留出','下降\n最新 S','下降\nS 更接近','爬升差变化\n区间下界','爬升差变化\n区间上界'],[5,9])
    for row,tag in enumerate([S,'S4321','S4379'],19):
        v=['种子 '+tag[1:],15]
        for k in ['up','down']:
            v.extend([same['survey',md,k]['mae_m']for md in ['base','hold36',tag]])
            v.append(same['survey',tag,k]['better'])
        v.extend([same['survey',tag,'up'][k]for k in ['lo','hi']])
        style_row(w,row,v,[None,COUNT,NUM,NUM,NUM,COUNT,NUM,NUM,NUM,COUNT,DIFF,DIFF],highlight=[5,9],labels=[1],height=24)
    band(w,22,12,'区间为最新 S 减 R36 留出的平均绝对误差变化，按家族配对重抽样 10,000 次取 95% 区间。负值有利于 S。三个区间均跨零。',bg=GREY,col=FINE,bold=False)
    band(w,23,12,'04    查阅明细    ·    点击下列工作表名称跳转。',bg=TEAL)
    for i,(tab,notes)in enumerate([
        ('逐场变化','逐场看升降、三维里程变化。厦门进入公告 ±3%，天津盘山移出，两项同时在范围内的场次维持 16。'),
        ('里程','球面半径 6,371 公里，约每 20 米按同一剖面的相邻高差合成斜距。保留早间二维、直接采样、GPX 原高程等列。'),
        ('累计爬升','每段高差大于零的部分求和。各方法均与同版公告比较。'),
        ('累计下降','每段高差小于零的部分取绝对值求和。原始高程和公告不参与模型推理。'),
        ('独立测绘','15 条同版测绘路线。早间 R36 用了整套开发样本训练，另列双方都留出相应家族的结果，不能视作新盲测。'),
        ('分组汇总','含 32 条隔离组、26 场 UTMB 官网、7 场其他官网、地区及 15 场测绘组。剔除 CCC 后主判断相同。'),
        ('种子对照','三种子逐线值。L 为局部基线，C 关闭新增邻域弯曲，S 启用。研究 19 分析的仍是研究 18 的第 76 轮权重。'),
        ('来源与校验','GPX、公告来源与分折。CCC 与训练线路共用一个附加经纬度粗网格，仅作展示。深圳不在早间表。')
    ],24):
        c=cell(w,i,1,tab,TEAL,SEA,True,10,'left');link(c,tab)
        band(w,i,12,notes,GREY if i%2 else WHITE,INK,10,26,False,2)
    band(w,32,12,'与公告的差异及 ±3% 计数只用于此次对照。研发标准仍按独立测绘的方向误差、空间隔离和工程稳定性判定。',NAVY,WHITE,10,25)
    w.print_area='A1:L32';w.page_setup.fitToHeight=1
def valueset(a,k):return np.stack([v['values'][k]for v in a])
def routeinfo(v):return [v['area'],v['event'],v['year'],v['category'].strip()]
def closer(d):return '更近'if d<-1.e-6 else '更远'if d>1.e-6 else '持平'
def entry(v):
    w=v['values'];t=w['pub'][1:]
    good=lambda k:np.max(abs(w[k][1:]/t-1.))<=.03
    return {(True,True):'均在内',(False,False):'均在外',(False,True):'新进入',(True,False):'移出'}[good('R36'),good(S)]
def changes(wb,rows):
    widths=[10,35,9,24,14,14,14,14,14,14,14,14,14,14,14,14,16]
    w=sheet(wb,'逐场变化',widths,'逐场变化  /  最新 S 与早间 R36',
            '三列“差距变化”均取 S 对公告的绝对差减去 R36 对公告的绝对差。负数表示更接近。升降 ±3% 要求爬升和下降同时在范围内。','E5',zoom=80)
    cols=['地区','赛事','年份','组别','公告升\n米','R36 升\n米','最新 S 升\n米','爬升差距\n变化 · 米','公告降\n米','R36 降\n米','最新 S 降\n米','下降差距\n变化 · 米','公告距离\n公里','R36 三维\n公里','S 三维\n公里','距离差距\n变化 · 米','升降 ±3%']
    heading(w,4,cols,[7,8,11,12,15,16,17])
    for i,r in enumerate(rows,5):
        v=r['values'];out=routeinfo(r);fm=[None]*4
        for k in [1,2,0]:
            a,b,c=(v[z][k]for z in ['pub','R36',S])
            out.extend([a,b,c,(abs(c-a)-abs(b-a))*(1000 if k==0 else 1)])
            fm.extend([KM if k==0 else NUM]*3+[DIFF])
        out.append(entry(r));fm.append(None)
        style_row(w,i,out,fm,[7,11,15],lift=[8,12,16],grey=[5,9,13],labels=[2,4],height=34)
        if out[-1]in ['新进入','移出']:
            ok=out[-1]=='新进入'
            cell(w,i,17,out[-1],TEAL if ok else BRICK,SEA if ok else RED,True,pos='center')
        if r['strict']==0:cell(w,i,4,'CCC · 单列',ORANGE,AMBER,True,pos='left')
    end(w,len(cols),4+len(rows))
def main_tables(wb,rows):
    meta=[('里程','公里',KM),('累计爬升','米',NUM),('累计下降','米',NUM)]
    for k,(sheetname,unit,fmt) in enumerate(meta):
        cols=['地区','赛事','年份','组别','官方\n'+unit,'最新 S\n'+unit,'S 减公告\n米','S 差异','早间 R36\n'+unit,'R36 差异','局部 L\n'+unit,'L 差异','1.4.0\n'+unit,'1.4.0 差异','直接采样\n'+unit,'直接差异']
        if k==0:cols.extend(['二维\n公里','二维差异','GPX 原高程\n公里','GPX 差异'])
        cols.extend(['测绘\n'+unit,'测绘对公告\n差异'])
        widths=[11,35,10,24]+[14]*(len(cols)-4)
        w=sheet(wb,sheetname,widths,sheetname+'  /  早间原线与三种高程算法',
          '差异为计算值减公告值后除以公告值。绿色表示绝对差不超过 0.5%，橙色表示超过 2%。空白表示缺少同版测绘或适用的 GPX 原高程。','F5',zoom=80)
        heading(w,4,cols,[6,7,8])
        for row,r in enumerate(rows,5):
            z=r['values'];ref=z['pub'][k];s=z[S][k]
            a=routeinfo(r)+[ref,s,(s-ref)*(1000 if k==0 else 1),s/ref-1]
            fm=[None]*4+[fmt,fmt,DIFF,SIGNED]
            for tag in ['R36',L,'base','direct']+(['2D','raw']if k==0 else [])+['survey']:
                v=r['km2']if tag=='2D'else (float(r['gpx']) if r['gpx']!='' else None)if tag=='raw'else z[tag][k]if tag in z else None
                a.extend([v,v/ref-1 if v!=None else None]);fm.extend([fmt,SIGNED])
            assert len(a)==len(cols)
            style_row(w,row,a,fm,[6,7],list(range(8,len(a)+1,2)),grey=[5],labels=[2,4],height=34)
            if not r['strict']:cell(w,row,4,'CCC · 单列',ORANGE,AMBER,True,pos='left')
        end(w,len(cols),4+len(rows))
def truth(wb,rows,dual):
    cols=['赛事','指标','公告','独立测绘','1.4.0','R36 早间','R36 留出','最新 S','S 减测绘\n米','S 对测绘\n相对差','S 对公告\n相对差','相比留出\n测绘差变化 · 米','相比早间\n公告差变化 · 米','相比早间\n测绘差变化 · 米','两边变化\n相比早间']
    w=sheet(wb,'独立测绘',[35,16,14,14,14,14,14,14,15,14,14,20,20,20,19],
       '15 场独立测绘  /  同一原线的两种参照',
       '负的“差变化”代表绝对差缩小。R36 留出为原家族留出记录，只存升降。早间 R36 为全开发权重。测绘三维与模型共用 GPX 平面几何。','C5',accent=BLUE,zoom=80)
    heading(w,4,cols,[4,8,12,15]);n=4
    for a in dual:
        r=rows[int(a['id'])-1]
        assert r['key']==a['key']
        v=r['values']
        for i in [1,2,0]:
            n+=1
            u=1000 if i==0 else 1
            b,ref,y,old,s=[v[k][i] for k in ['pub','survey','base','R36',S]]
            prior=float(a['hold36_'+('up' if i==1 else 'down')])if i>0 else None
            diff=lambda x,z:(abs(s-x)-abs(z-x))*u
            survey=diff(ref,old);pub=diff(b,old)
            tip='两边均更近'if survey<0 and pub<0 else '两边均更远'if survey>0 and pub>0 else '只贴近测绘'if survey<0 else '只贴近公告'
            line=[r['event'],['三维 · 公里','爬升 · 米','下降 · 米'][i],b,ref,y,old,prior,s,(s-ref)*u,s/ref-1,s/b-1,
                  diff(ref,prior) if i>0 else None,pub,survey,tip]
            style_row(w,n,line,[None,None]+[NUM if i else KM]*6+[DIFF,SIGNED,SIGNED,DIFF,DIFF,DIFF,None],
                      [8],lift=[12,13,14],grey=[4,7],labels=[1],height=29,shade=GREY if (n-5)//3%2 else WHITE)
            if survey*pub<0:cell(w,n,15,tip,ORANGE,AMBER,True,pos='center')
    end(w,len(cols),n)
def groups(wb,q):
    cols=['分组','参照','方法','场数','三维或二维\n差异中位数','爬升差异\n中位数','下降差异\n中位数','里程\n平均差','爬升\n平均差','下降\n平均差','里程\nP90','爬升\nP90','下降\nP90','里程差\n≤ 1%','升降均在\n±3% 内','比 R36 近\n里程','比 R36 近\n爬升','比 R36 近\n下降','里程均差\n米','爬升均差\n米','下降均差\n米']
    w=sheet(wb,'分组汇总',[17,11,18,8]+[14]*17,'分组汇总  /  每场等权',
           '筛选第一列查看地区、官网或严格隔离组。第 2 列区分公告与独立测绘。比 R36 近的场数以早间表为基准，各列取绝对差。','D5',accent=BLUE,zoom=79)
    heading(w,4,cols,[5,6,7,15])
    for i,r in enumerate(q,5):
        tag=r['model']
        a=[r['group'],'测绘'if r['target']=='survey'else'公告',MODELS[tag],r['count']]
        a+=[r[k+'_'+stat]for stat in ['p50','avg','p90'] for k in ('km','up','down')]
        a+=[r['within1'],r['within3']]
        a+=[r[k+'_R36_better'] if tag!='R36'else None for k in ('km','up','down')]
        a+=[r[k+'_mae_m']for k in ('km','up','down')]
        style_row(w,i,a,[None]*3+[COUNT]+[PCT]*9+[COUNT]*5+[NUM]*3,list(range(1,len(cols)+1)) if tag==S else [],
                  height=21,shade=OCEAN if tag=='R36'else None)
    end(w,len(cols),len(q)+4)
def seeds(wb,rows):
    cols=['赛事','年份','组别','种子','L 三维\n公里','C 三维\n公里','S 三维\n公里','S 距离差','L 升\n米','C 升\n米','S 升\n米','S 爬升差','L 降\n米','C 降\n米','S 降\n米','S 下降差','折号','严格隔离']
    w=sheet(wb,'种子对照',[35,10,24,12]+[14]*12+[9,14],'三种子对照  /  33 场 × 3 组冻结参数',
         '逐场结果均用同一折的 L、C、S。差异相对同版公告。主种子 4231，另两组用于观察随机种子敏感性。','E5',accent=BLUE,zoom=82)
    heading(w,4,cols,[7,11,15]);n=4
    for r in rows:
        for seed in SEEDS:
            n+=1
            a=routeinfo(r)[1:]+[seed];v=r['values']
            for k in range(3):
                a+=[v[c+str(seed)][k]for c in 'LCS']+[v['S'+str(seed)][k]/v['pub'][k]-1]
            a.extend([r['fold'],'是'if r['strict']else '否 · CCC'])
            style_row(w,n,a,[None]*3+[COUNT]+[KM]*3+[SIGNED]+([NUM]*3+[SIGNED])*2+[COUNT,None],
                      [7,11,15],pct=[8,12,16],labels=[1,3],height=29,shade=OCEAN if seed==4231 else None)
    end(w,len(cols),n);w.page_setup.fitToHeight=0
def sources(wb,rows,folder):
    labels=['地区','赛事','年份','组别','来源组','官方页面','同版测绘','分折方式','折号','最近训练点\n公里','窗口中心\n公里','家族','版本 ID','轨迹号','段号','原件点数','剖面站数','GPX 原件 SHA-256','JAXA 图幅与 SHA-256']
    w=sheet(wb,'来源与校验',[11,35,10,24,16,17,13,23,10,17,17,14,31,11,10,12,12,83,104],
         '原件与来源  /  官方公告摘录随原料版本固定',
         '点击“赛事官网”查看来源。距离为球面地心弦距。CCC 与 Verbier 的附加粗网格相交，完整组展示该线，严格隔离组剔除。','C5',accent=BLUE,zoom=77)
    heading(w,4,labels,[6,7,8])
    inputs=doc(folder/'复测分折.json')['rows']
    ccc=doc(folder/'补充分折.json')['verified'][0]
    original=read(folder/'早间基线.csv')
    for i,(item,r,o)in enumerate(zip(inputs,rows,original,strict=True),5):
        smallest,wd=(item['minimum_m'],item['window_m'])if r['strict'] else(ccc['route_gap_m'],ccc['window_gap_m'])
        a=routeinfo(r)+[r['source'],'赛事官网','有'if r['reference']else '无',item['reason']if r['strict']else '单列 · 粗网格相交',r['fold'],smallest/1000,wd/1000,
                        r['family'],r['version'],int(o['轨迹号']),int(o['段号']),int(o['原始点数']),r['n'],r['sha'],o['JAXA图幅与SHA256'].replace(' | ','\n')]
        style_row(w,i,a,[None]*8+[COUNT,KM,KM,None,None]+[COUNT]*4+[None,None],grey=[7],labels=[2,4,18,19],height=max(35,len(item['tiles'])*19))
        c=w.cell(i,6);c.hyperlink=r['url'];c.font=font(TEAL,True,10,True)
    end(w,len(labels),len(rows)+4)
def publish(f,h):
    assert f.resolve()==f and not f.is_relative_to(D.parent)
    receipt=f/'同折核对.json';assert sha(receipt)==h=='61f25b66230e14807364a6e245343361a6e152c752a6522c7222c00d8b1d2abf'
    m=doc(receipt);assert sha(HERE/'pair87.py')==m['script']
    for k,z in m['files'].items():assert sha(f/k)==z
    a=context(f,m['score']);allstats=measures(a);individual,pairs=paired(a)
    by={(i['group'],i['target'],i['model']):i for i in allstats}
    both={(r['target'],r['model'],r['metric']):r for r in pairs}
    wb=Workbook();wb.remove(wb.active)
    wb.properties.title='33 场官方线路复测'
    wb.properties.creator='高程研究'
    wb.properties.description='同一批 GPX 的里程、累计爬升、下降和独立测绘对照'
    wb.properties.created=datetime(2026,12,26)
    summary(wb,a,by,both)
    changes(wb,a)
    main_tables(wb,a)
    truth(wb,a,individual)
    groups(wb,allstats)
    seeds(wb,a)
    sources(wb,a,f)
    wb.active=0
    with (f/OUTNAME).open('xb')as stream:wb.save(stream)
    print(sha(f/OUTNAME))
if __name__=='__main__':publish(Path(sys.argv[1]).absolute(),sys.argv[2])
~~~~~

## 早期/官方线路对照-01/复算工具/ccc87.py

原文 SHA-256 af5ffda787badb992b0a6c2be18906ae855e9aab6ddd0a8d46154cb97c319a0f

~~~~~python
"""Select folds from geometry alone before prediction, regardless of official results."""
from source87 import *
def space(rows,lib):
    import isolate71 as I
    from scipy.spatial import cKDTree
    for key in ['空间冻结65.json','扩样折52.json','窗口冻结68.json','窗口68.npz']:checked(15,key)
    group=doc(checked(15,'扩样折52.json'))['rows']
    splits=doc(checked(15,'空间冻结65.json'))['splits']
    meta=read(checked(16,'尺度覆盖70.csv'))
    assert len(meta)==len(group)==1297
    coords=[]
    for f in ['development40.npz','extra44.npz','extra51.npz']:
        with np.load(checked(15,f),allow_pickle=False)as a:coords.extend(a['p'+str(t)]for t in range(sum(k.startswith('p')for k in a)))
    assert len(coords)==len(group)
    versions={v['版本ID']:v for v in journal('路线分类')}
    ev=defaultdict(set);fam=defaultdict(set);g=[];oldcells=defaultdict(set)
    audited={q['SHA256']:q['家族']for q in read(D/'清单/逐线审计.csv')}
    for j,v in enumerate(meta):
        assert int(v['i'])==j and group[j]['key']==v['key']and group[j]['group']==v['group']
        grp=v['group'];g.append(grp)
        src=versions.get(v['version'])
        if src is not None:
            name=I.event(src)
            if name:ev[name].add(grp)
            if src['SHA256']in audited:fam[audited[src['SHA256']]].add(grp)
        for c in lib.cells16(coords[j]):oldcells[c].add(grp)
    xyz=[I.cart(p)for p in coords];grid=[set(I.code68(p))for p in xyz]
    centers,codes,index,permit=I.window_check()
    planned={};audit=[]
    for row in rows:
        f=raw(row);k=row['key'];a=versions[row['version']]
        p,km=lib.points(f);p=p[::2];q,=lib.single.segments(f)
        close(p,lib.single.grid(q,20),1.e-10)
        x=I.cart(p);ids=[j for j,v in enumerate(meta)if v['version']==row['version']]
        assert len(ids)<=1
        if ids:
            assert k==meta[ids[0]]['key']
            close(p,coords[ids[0]],1.e-10)
        named=ev[I.event(a)]|fam[row['family']]|{'group/'+row['family']}|{g[i]for i in ids}
        local=set().union(*(oldcells[c]for c in lib.cells16(p)))
        mesh=set(I.code68(x));blocked={j for j,bins in enumerate(grid)if bins&mesh}
        mask=np.isin(codes,sorted(mesh),assume_unique=True,kind='sort')[index].any(1)
        planned[k]=dict(coords=x,km=km,n=len(p),ids=ids,named=named,local=local,blocked=blocked,mask=mask,valid=[],family=[],current=[])
    for j in [5,14]:
        part=splits[j]
        assert (j==5 and part['area']=='full' and part['fold']==5) or (j==14 and part['area']=='上萨瓦')
        train=set(part['train']);test=set(part['test'])
        active=permit[j];groups={g[i]for i in train}
        tree=cKDTree(np.vstack([xyz[i]for i in sorted(train)]))
        window=cKDTree(centers[active])
        for key,b in planned.items():
            points=b['coords']
            same=len(b['named']&groups);nearby=len(b['local']&groups)
            occupied=len(train&b['blocked']);conflicts=int(b['mask'][active].sum())
            gap=float(tree.query(points,workers=2)[0].min())
            mind=float(window.query(points,workers=2)[0].min())
            is_test=bool(test.intersection(b['ids']))
            is_family=bool(b['named']&{g[i]for i in test})
            ok=same==nearby==occupied==conflicts==0 and gap>5100. and mind>5300.
            audit.append(dict(key=key,fold=j,overlaps=sorted(b['local']&groups),intersections=[group[i]['key'] for i in sorted(train)if set(lib.cells16(coords[i]))&set(lib.cells16(p))],exact=int(is_test),family=int(is_family),route_gap_m=gap,window_gap_m=mind,
                            training_family=same,cell_overlap=nearby,training_grid=occupied,window_grid=conflicts,valid=int(ok)))
            if ok:b['valid'].append(j)
            if is_family:b['family'].append(j)
            if is_test:b['current'].append(j)
        del tree,window
    return audit
def main():
    if len(sys.argv)!=3:raise SystemExit('ccc87.py path assignment_hash')
    f=Path(sys.argv[1]).absolute()
    assert f.resolve()==f and not f.is_relative_to(D.parent)
    code=sys.argv[2];assert sha(f/'复测分折.json')==code=='d5dc282abbd45455ad8b68d741b6851aefaa660bdfe30b2553d0f86a01623955'
    lock=doc(f/'复测分折.json')
    for k,h in lock['protocol'].items():assert sha(HERE/k)==h
    for k,h in lock['data'].items():assert sha(f/k)==h
    row,=[r for r in lock['rows']if r['fold']==-1]
    assert row['key']=='official_2026_montblanc_ccc'
    audit=space([row],sdk()[0])
    a,b=audit
    print(a,b,flush=True)
    assert a['fold']==5 and a['family'] and a['route_gap_m']>5100 and a['window_gap_m']>5300
    assert not(a['training_family']or a['training_grid']or a['window_grid'])and a['cell_overlap']==1
    j=14 if b['valid']else 5
    write(f/'补充分折.json',dict(prior=code,verified=audit,fold=j,extra={k:sha(HERE/k)for k in ['补充口径.md','ccc87.py']}))
    print('CCC',j,sha(f/'补充分折.json'))
if __name__=='__main__':main()
~~~~~

## 早期/官方线路对照-01/复算工具/evaluate87.py

原文 SHA-256 7b85b019808a64d925355d0c463e92c9cf50f68a35d0336e3f3869c6ea91cd9c

~~~~~python
"""Check frozen 3D profiles and compute paired, unweighted, same-event differences."""
from predict87 import *
S='S4231';L='L4231'
def fields(r,ks):return np.array([float(r[k])for k in ks])
def facts(f,h):
    q=f/'预测冻结.json';assert sha(q)==h
    lock=doc(q)
    assert lock['script']==sha(HERE/'predict87.py')
    for k,v in lock['files'].items():assert sha(f/k)==v
    base=assignments(f,lock['input'])
    early=read(f/'早间基线.csv')
    predicted=read(f/'推理明细.csv')
    by={(int(r['id']),r['method']):r for r in predicted}
    assert len(by)==len(predicted)==33*12
    archive_result={(r['version'],r['tag']):r for r in read(checked(18,'JAXA对照公告76.csv'))}
    evidence={r['version']:r for r in read(checked(15,'官方证据69.csv'))}
    assert len(evidence)==264 and len(archive_result)==264*9
    rows=[];maxdiff=np.zeros(3);maxt=np.zeros(3)
    with np.load(f/'同线剖面.npz',allow_pickle=False)as curves:
        assert len(curves)==33
        for i,(original,m)in enumerate(zip(early,base['rows'],strict=True),1):
            k=original['版本ID'];n=m['n'];km=m['km']
            assert m['id']==i and k==m['version']and m['sha']==original['原件SHA256']
            close(km,original['2Dkm'],1.e-9)
            arr=curves[str(i)];assert arr.shape==(12,n)
            r=dict(id=i,area=original['地区'],event=original['赛事'],year=original['年份'],category=original['组别'],source=original['来源组'],
                   version=k,family=m['family'],key=m['key'],fold=m['fold'],strict=m['strict'],reference=int(k in evidence),n=n,km2=km)
            vals={'pub':fields(original,['官方km','官方升m','官方降m'])}
            if k in evidence:
                e=evidence[k]
                assert e['key']==r['key']and e['sha']==m['sha'] and e['link']==original['出处']and len(m['original'])==1
                close(fields(e,['announced_km','declared_up','declared_down']),vals['pub'])
                vals['survey']=fields(e,['ground3','ground_up','ground_down'])
            else:assert not m['original']
            for tag,z in zip(lock['tags'],arr,strict=True):
                t=by[i,tag]
                assert t['key']==r['key']and int(t['fold'])==r['fold']and int(t['n'])==n
                delta=np.diff(z)
                # Compute rise/fall using total variation and net elevation change independently.
                v=np.sum(abs(delta),dtype=np.float64)
                net=z[-1]-z[0]
                val=np.array([np.sqrt(delta**2+(km*1000/(n-1))**2).sum()/1000,(v+net)/2,(v-net)/2])
                close(val,fields(t,['km3','up','down']),1.e-7)
                vals[tag]=val
                if tag in ('direct','base','R36'):
                    prefix={'direct':'直接','base':'1.4','R36':'R36'}[tag]
                    orig=fields(original,[prefix+x for x in ('km','升m','降m')])
                    maxdiff=np.maximum(maxdiff,abs(val-orig))
                    close(val,orig,1.e-6)
                elif k in evidence:
                    name=('65s' if tag.startswith('L') else '76'+tag[0]+'s')+tag[1:]
                    prev=archive_result[k,name]
                    assert prev['key']==r['key']
                    prevval=fields(prev,['sphere3','up','down'])
                    maxt=np.maximum(maxt,abs(val-prevval))
                    close(val,prevval,1.e-6)
                    close(val[1:]-vals['pub'][1:],fields(prev,['up_vs_pub','down_vs_pub']),1.e-6)
                    close(val[1:]-vals['survey'][1:],fields(prev,['up_vs_DTM','down_vs_DTM']),1.e-6)
            r.update(gpx=original['原GPXkm'],url=original['出处'],sha=m['sha'],values=vals)
            rows.append(r)
    assert len(rows)==33 and sum(r['reference']for r in rows)==15
    print('max_abs_km_up_down',maxdiff,maxt,'station count',sum(v['n']for v in rows))
    return rows
def subgroups(rows):
    items={'全部 33':rows,'隔离 32':[r for r in rows if r['strict']]}
    for q in ['UTMB 官网','其他官网']:items[q]=[r for r in rows if r['source']==q]
    for q in ['中国','美国','欧洲']:items[q]=[r for r in rows if (r['area']if r['area'] in ('中国','美国')else '欧洲')==q]
    items['有测绘 15']=[r for r in rows if r['reference']]
    assert list(map(len,items.values()))==[33,32,26,7,11,6,16,15]
    return items
NAMES=['距离','爬升','下降']
def values(a,m):
    if m=='2D':return np.array([[r['km2'],np.nan,np.nan]for r in a])
    return np.array([v['values'][m]for v in a])
def errors(a,m,target='pub'):
    return np.abs(values(a,m)/values(a,target)-1.)
def views(a,m,target='pub'):
    e=errors(a,m,target);ref=values(a,target)
    res=dict(count=len(a),closer2=int((e[:,0]<errors(a,'2D',target)[:,0]-1.e-12).sum()),within1=int((e[:,0]<=.01).sum()),
             within3=int((e[:,1:].max(axis=1)<=.03).sum())if m!='2D'else '')
    for j,k in enumerate(['km','up','down']):
        v=e[:,j];ok=m!='2D'or j==0
        for name,fn in [('p50',np.median),('avg',np.mean),('p90',lambda q:np.percentile(q,90))]:
            res[k+'_'+name]=float(fn(v))if ok else ''
        res[k+'_mae_m']=float(np.mean(v*ref[:,j])*(1000 if j==0 else 1))if ok else ''
        for tag in ('base','R36',L):
            line=v-errors(a,tag,target)[:,j]
            for q,reg in [('better',line<-1.e-12),('worse',line>1.e-12),('tie',abs(line)<=1.e-12)]:
                res[k+'_'+tag+'_'+q]=int(reg.sum()) if ok else ''
    return res
def measures(rows):
    methods=['2D','direct','base','R36',L,'C4231',S,'L4321','C4321','S4321','L4379','C4379','S4379']
    out=[]
    for group,items in subgroups(rows).items():
        for target in (['pub','survey']if group=='有测绘 15'else ['pub']):
            for name in methods:
                out.append(dict(group=group,target=target,model=name,**views(items,name,target)))
    return out
def flat(rows):
    output=[]
    for v in rows:
        cols={k:v[k]for k in ('id','area','event','year','category','source','family','key','version','fold','strict','reference','n','km2','gpx')}
        for m in ['pub','direct','base','R36',L,'C4231',S,'L4321','C4321','S4321','L4379','C4379','S4379','survey']:
            for i,k in enumerate(['km','up','down']):
                value=v['values'][m][i]if m in v['values']else ''
                cols[m+'_'+k]=value
                if m not in ('pub','survey'):
                    for tag in ['pub','survey']:
                        cols[m+'_'+k+'_vs_'+tag+'_pct']=100*(value/v['values'][tag][i]-1.)if tag in v['values']else ''
        cols.update(url=v['url'],sha=v['sha'])
        output.append(cols)
    return output
def differences(a):
    for name in ('base','R36',L):
        both=np.stack([np.sign(errors(a,S,t)-errors(a,name,t))for t in ['pub','survey']],axis=-1)
        print(name,'paired official to survey:',[Counter(map(tuple,both[:,i].astype(int)))for i in range(3)])
def main():
    f=Path(sys.argv[1]).absolute();h=sys.argv[2]
    assert f==f.resolve()and not f.is_relative_to(D.parent)
    rows=facts(f,h)
    summary=measures(rows)
    for v in summary:
        if v['group']in ['全部 33','隔离 32','有测绘 15']and v['model']in ['2D','direct','base','R36',L,'C4231',S,'S4321','S4379']:
            print(v['group'],v['target'],v['model'],*(round(v[k]*100,5)if v[k]!=''else '-'for k in ['km_p50','up_p50','down_p50','km_avg','up_avg','down_avg','km_p90','up_p90','down_p90']),v['within1'],v['closer2'],v['within3'])
    differences(subgroups(rows)['有测绘 15'])
    save(f/'逐场复测.csv',flat(rows));save(f/'同组汇总.csv',summary)
    write(f/'复测核对.json',dict(prior=h,script=sha(HERE/'evaluate87.py'),files={n:sha(f/n)for n in ['逐场复测.csv','同组汇总.csv']},
              complete=33,strict=32,measured=15,stations=sum(v['n']for v in rows)))
    print(sha(f/'复测核对.json'))
if __name__=='__main__':main()
~~~~~
