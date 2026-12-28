# 早期研究与原料接入 · 11

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/离线验证-01/algo.py

原文 SHA-256 faa7c64860a88e1ff75dcc3fc709978a389782f2001bfa0772178624a6397da6

~~~~~python
from base import *
from extrema import tube,turns
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d,median_filter
from scipy.signal import savgol_coeffs
from concurrent.futures import ProcessPoolExecutor
def compact(y):
 a=y[np.r_[True,np.diff(y)!=0]]
 if len(a)<3:return [y[0].item(),y[-1].item()]
 return a[np.r_[True,np.diff(np.sign(np.diff(a)))!=0,True]].tolist()
def variation(y):return abs(np.diff(y)).sum()
def pair(y,v):
 h=y[-1]-y[0];assert v>=abs(h)-1e-6
 return [(v+h)*.5,(v-h)*.5]
def revturn(l,h):return .5*(turns(l,h)+turns(l[::-1],h))
def feat(y):
 w=[variation(y)]+[variation(gaussian_filter1d(y,s,mode='nearest')) for s in (1.,3.,9.)]
 return np.log([max(w[2],1)/(20*(len(y)-1)),*[max(x,1)/max(z,1) for x,z in zip(w,w[1:])]])
@lru_cache(None)
def kernel(m,n):
 if m=='SG':return savgol_coeffs(n,2)
 w=np.bartlett(n+2)[1:-1] if m=='tri' else np.ones(n)
 return w/w.sum()
def smooth(y,m,n):
 if len(y)<n:return y
 a=np.convolve(np.pad(y,n//2,mode='reflect',reflect_type='odd'),kernel(m,n),'valid')
 a[0]=y[0];a[-1]=y[-1];return a
def clean(y,n):
 a=median_filter(y,n,mode='nearest');a[0]=y[0];a[-1]=y[-1];return a
def calc(y):
 if len(y)<2 or not np.isfinite(y).all():raise ValueError('invalid continuous profile')
 out={}
 def add(key,v):out[key]=pair(y,v)
 add('raw',variation(y))
 for n in [3,5,7,9,11,15,21,31,41]:
  a=smooth(y,'tri',n)
  add('tri/'+str(n),variation(a))
  if n>=5:add('SG/'+str(n),variation(smooth(y,'SG',n)))
  if n in (3,7,15):
   l=compact(a)
   for h in [2,5,10]:add(f'combo{n}/{h}',tube(l,h/2))
 l=compact(y)
 for h in [1,2,3,4,5,7,10,15,20]:
  add('tube/'+str(h/2),tube(l,h/2));add('turn/'+str(h),revturn(l,h))
 assert len(out)==45
 return out
def scan(y):
 ans={'raw':pair(y,variation(y))}
 def add(k,a):ans[k]=pair(y,variation(a))
 for n in (3,5,7):add('median/'+str(n),clean(y,n))
 for n in (3,5,7,9):
  z=np.lib.stride_tricks.sliding_window_view(np.pad(y,n//2,mode='edge'),n)
  w=np.exp(-.5*(((z-y[:,None])/5)**2+((np.arange(n)-n//2)/(n/4))**2))
  a=(w*z).sum(1)/w.sum(1);a[0]=y[0];a[-1]=y[-1];add('bilateral/'+str(n),a)
 for pre,z in [('',y),('med3+',clean(y,3))]:
  for m in ('SG','box','tri'):
   for n in [3,5,7,9,11,15,21]:
    if m=='SG' and n==3:continue
    add(pre+m+'/'+str(n),smooth(z,m,n))
  for sigma in [.5,.8,1.,1.5,2.,3.]:
   a=gaussian_filter1d(z,sigma,mode='nearest');a[0]=y[0];a[-1]=y[-1];add(pre+'gauss/'+str(sigma),a)
  l=compact(z)
  for h in [1,2,3,5,8,10,15]:ans[pre+'turn/'+str(h)]=pair(y,revturn(l,h))
 assert len(ans)==74
 return ans
def one(r):
 k=r['index'];p=np.load('profiles/'+k+'.npz')
 t=time.perf_counter()
 cases=['20']+[a for a in p if a.startswith(('phase','shift','density'))]
 a=[p[c] for c in cases]
 if P('extra/'+k+'.npz').exists():
  e=np.load('extra/'+k+'.npz')
  for key in ['wave','simplify3','simplify10']:cases.append(key);a.append(e[key])
 else:raise RuntimeError('missing variants')
 pred=[];features=[];timing=[]
 for ys in a:
  f=[];b=[]
  for y in ys:
   s=time.perf_counter();vals=calc(y);f.append(feat(y));b.append(list(vals.values()));timing.append(1000*(time.perf_counter()-s))
  pred.append(b);features.append(f)
 control=[]
 for key in ('near30','30','near20','20'):
  for name in ['raw','med3+tri9','med3+SG21']:
   v=[]
   for y in p[key]:
    z=y if name=='raw' else smooth(clean(y,3),'tri' if 'tri' in name else 'SG',9 if 'tri' in name else 21)
    v.append(pair(y,variation(z)))
   control.append((key+'_'+name,v))
 grid={};times=[]
 if r['part']=='训练':
  for h in ['10','15','20','30','45','60','90']:
   start=time.perf_counter();l,m=map(scan,p[h]);times.append(1000*(time.perf_counter()-start))
   for j in l:grid[h+'m/'+j]=[l[j],m[j]]
 np.savez('candidates/'+k+'.npz',keys=list(vals),cases=cases,pred=pred,features=features,control_keys=[u[0] for u in control],control=[u[1] for u in control],grid_keys=list(grid),grid=list(grid.values()),timing=timing,sweep_ms=times)
 return [r['id'],time.perf_counter()-t]
if __name__=='__main__':
 P('candidates').mkdir(exist_ok=True)
 start=time.time()
 with ProcessPoolExecutor(8) as ex:
  for i,u in enumerate(ex.map(one,get('split.csv')),1):
   if not i%100:print(i,round(time.time()-start,1),flush=True)
 print(time.time()-start)
~~~~~

## 早期/离线验证-01/aux_fetch.py

原文 SHA-256 57bf7af33db9f5830c371320c8a5fbbbdb74ae528989045d6dd1ac26fe7a52a6

~~~~~python
from base import *
from PIL import Image
import re
def tile(x,y):return f'aw_{x}_{y}.tif'
import time,threading,requests,shutil,concurrent.futures as cf,sys
work=folder/'timing_tiles'
out=[work/'aw3d30-v3.2',work/'nasadem-hgt-v001']
def safe(p):
 assert p.absolute()==p.resolve() and p.resolve().is_relative_to(work)
def init():
 for p in out+[work/'工具',work/'清单',work/'下载记录']:
  safe(p);p.mkdir(exist_ok=True,parents=True)
def check(p,s,x,y):
 with Image.open(p) as im:
  t=im.tag_v2;dx,dy,_=t[33550];i,j,_,a,b,_=t[33922]
  geo={k:v for k,o,n,v in zip(*[iter(t[34735][4:])]*4) if o==0 and n==1}
  assert geo.get(2048)==4326 and geo.get(1025)==1+s and im.size==(3600+s,)*2,('geo',geo,im.size)
  assert t[258]==(16,) and t[339]==(2,) and abs(dx-1/3600)<1e-10 and abs(dy-1/3600)<1e-10
  assert abs(a-i*dx-x)<1e-8 and abs(b+j*dy-y-1)<1e-8
  nodata=int(float(t.get(42113,-32768)))
  v=np.asarray(im);valid=v[v!=nodata];assert len(valid)>0 and valid.min()>=-1000 and valid.max()<=10000,(v.min(),v.max(),nodata)
  return dict(nodata=nodata,min=int(valid.min()),max=int(valid.max()),void=int(v.size-valid.size),grid=im.width,registration=geo[1025])
lock=threading.Lock();tokens={};local=threading.local()
def url(s,x,y,ot=False):
 if s:return 'https://nasademeuwest.blob.core.windows.net/nasadem-cog/v001/NASADEM_HGT_'+('n' if y>=0 else 's')+f'{abs(y):02}'+('e' if x>=0 else 'w')+f'{abs(x):03}.tif'
 return ('https://opentopography.s3.sdsc.edu/raster/AW3D30/' if ot else 'https://ai4edataeuwest.blob.core.windows.net/alos-dem/')+'AW3D30_global/ALPSMLC30_'+('N' if y>=0 else 'S')+f'{abs(y):03}'+('E' if x>=0 else 'W')+f'{abs(x):03}_DSM.tif'
def token(s):
 with lock:
  if s not in tokens or time.monotonic()>tokens[s][0]:
   path=['ai4edataeuwest/alos-dem','nasademeuwest/nasadem-cog'][s]
   r=requests.get('https://planetarycomputer.microsoft.com/api/sas/v1/token/'+path,timeout=20);r.raise_for_status()
   tokens[s]=(time.monotonic()+1200,r.json()['token'])
  return tokens[s][1]
def get(p,u,s,ot):
 if not hasattr(local,'http'):local.http=requests.Session()
 info=P(str(p)+'.json');safe(info)
 if p.exists() and not info.exists():raise ValueError('missing metadata')
 meta=json.loads(read(info)) if info.exists() else {}
 start=p.stat().st_size if p.exists() else 0
 while not meta or start<meta['size']:
  headers={'Range':f'bytes={start}-{start+4194303}'}
  if meta:headers['If-Match']=meta['etag']
  r=local.http.get(u+('' if ot else '?'+token(s)),headers=headers,timeout=(12,45))
  if r.status_code!=206:raise ValueError('status '+str(r.status_code))
  a,b,n=map(int,re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',r.headers['Content-Range']).groups())
  assert a==start and b-a+1==len(r.content) and 0<n<100000000 and b<n
  m=dict(size=n,etag=r.headers['ETag'],url=u)
  if not meta:meta=m;dump(info,m)
  assert m==meta
  with p.open('ab') as f:f.write(r.content)
  start=b+1
 assert start==meta['size']
def task(arg):
 s,x,y=arg;f=tile(x,y);p=out[s]/f;rc=P(str(p)+'.sha256');log=work/'下载记录'/f'{s}_{f}.json'
 for a in (p,rc,log):safe(a)
 if p.exists():
  assert sha(p)==read(rc).strip() and json.loads(read(log))['sha256']==sha(p)
  return
 for attempt in range(5):
  ot=bool(s==0 and attempt>=3 and not P(str(p)+'.part').exists())
  tmp=P(str(p)+('.ot.part' if ot else '.part'));safe(tmp)
  try:
   u=url(s,x,y,ot)
   get(tmp,u,s,ot)
   md=check(tmp,s,x,y);h=sha(tmp)
   dump(log,dict(source=u,sha256=h,bytes=tmp.stat().st_size,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**md))
   rc.write_text(h,encoding='ascii');tmp.rename(p)
   print('OK',s,x,y,flush=True);return
  except Exception as e:
   print('retry',s,x,y,type(e).__name__,str(e)[:90] if type(e) in (ValueError,AssertionError) else '',flush=True)
   time.sleep(2**attempt)
 print('FAILED',s,x,y,flush=True)

if __name__=='__main__':
 from base import get as rows
 init()
 plans=sorted({(s,*map(int,k.split(','))) for r in rows('timing_inventory.csv') if r['eligible']=='1' for k in r['missing'].split() for s in (0,1)})
 with cf.ThreadPoolExecutor(10) as pool:list(pool.map(task,plans))
 print('missing',sum(not (out[s]/tile(x,y)).exists() for s,x,y in plans))
~~~~~

## 早期/离线验证-01/base.py

原文 SHA-256 61aaca80d4f7238782f8738eb84a832d8861c3e392f5405ee18cf687086fcc04

~~~~~python
from pathlib import Path as P
import json,csv,os,sys,hashlib,time,math
import numpy as np
from collections import Counter,defaultdict
folder=P(__file__).resolve().parent
root=folder.parents[1] if (folder.parents[1]/'index.json').exists() else P(os.environ['TRACKS_DIR'])
work=root/'高程研究';data=work/'清单'
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def read(p):return P(p).read_text(encoding='utf-8-sig')
def load(p):return json.loads(read(p))
def dump(p,v):P(p).write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf8')
def get(p):return list(csv.DictReader(P(p).open(encoding='utf-8-sig')))
def write(p,a):
 with P(p).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in a for k in r)));w.writeheader();w.writerows(a)
def split():
 a=get(data/'逐线审计.csv');valid=[r for r in a if r['状态']=='双源初筛通过' and r['范围']=='主表']
 fam={r['家族'] for r in valid}
 challenge='512 517 520 534 541 550 556 561 572 578 585 593 094'.split()
 test='066 090 118 142 158 207 217 226 537 588 138'.split()
 val='070 080 103 152 181 221 384 527 567 171'.split()
 groups={'挑战':['F0'+s for s in challenge],'常规':['F0'+s for s in test],'验证':['F0'+s for s in val]}
 used=sum(groups.values(),[]);assert len(used)==len(set(used)) and set(used)<=fam
 out=[];evidence={r['编号']:r for r in load(root/'index.json')}
 for i,r in enumerate(a):
  f=r['家族'];rid=r['编号']
  if r not in valid:continue
  role=next((k for k,v in groups.items() if f in v),'训练')
  assert role=='训练' or r['分集限制']!='开发侧'
  src=evidence[rid]['数据出处']
  platform='TDT' if 'tracedetrail' in src else 'UTMB' if 'utmb.world' in src else '其他'
  out.append(dict(id=rid,index=i,family=f,part=role,region=r['地区'],event=r['赛事'],platform=platform,km=float(r['水平公里']),hash=r['SHA256']))
 by={r['id']:r['part'] for r in out}
 for r in get(data/'overlap.csv'):
  if r['需同组']=='1' and r['甲'] in by and r['乙'] in by:assert by[r['甲']]==by[r['乙']]
 for name in ['训练','验证','常规','挑战']:
  b=[r for r in out if r['part']==name]
  print(name,len(b),len(set(r['family'] for r in b)),Counter(r['platform'] for r in b))
 assert not {r['region'] for r in out if r['part']=='挑战'}&{r['region'] for r in out if r['part']!='挑战'}
 # The split manifest contains no target values.
 write('split.csv',out)
 dump('inputs.json',{p.relative_to(root).as_posix():sha(p) for p in [root/'index.json',data/'逐线审计.csv',data/'瓦片状态.csv',data/'overlap.csv',data/'coords.npz']})
if __name__=='__main__':split()
~~~~~

## 早期/离线验证-01/benchmark.py

原文 SHA-256 c9fe4fa6fd71c13accf914ee2bb78702918f138de486a3cf9914cc821f38eb09

~~~~~python
from model import *
from algo import feat,calc,smooth,pair,variation
def dual(primary,other):
 if other is None:return primary
 if primary is None:return other
 # Preserve the primary endpoint difference. Blend only the reversible relief.
 return primary+(.5*(other.min(-1)-primary.min(-1)))[...,None]
def mem():
 if sys.platform!='win32':return None
 import ctypes
 a=(ctypes.c_size_t*12)()
 k=ctypes.windll.kernel32
 ok=ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(a),ctypes.sizeof(a))
 return int(a[1]) if ok else None
def main():
 assert dual(None,7)==7 and dual(8,None)==8
 assert np.allclose(dual(np.array([11,3]),np.array([3,7])),[11,3])
 stats=[]
 for s,src in enumerate(dem):
  m=fit(train,s,pred,x);fixed=names[m['mu'].argmin()];assert fixed=='tri/9'
  for i in np.r_[train,val]:
   r=rows[i];y=np.load('profiles/'+r['index']+'.npz')['20'][s]
   for method in ['fixed','selector']:
    t=time.perf_counter()
    if method=='fixed':
     for _ in range(10):z=pair(y,variation(smooth(y,'tri',9)))
    else:
     f=feat(y);a=calc(y);w,g=apply(m,f[None]);z=w[0,-1]@np.array([a[k] for k in names])
    ms=(time.perf_counter()-t)*1000/(10 if method=='fixed' else 1)
    stats.append(dict(id=r['id'],source=src,method=method,ms=ms,km=r['km'],ms100=ms*100/float(r['km'])))
 write('runtime.csv',stats)
 perf={}
 for method in ['fixed','selector']:
  a=np.array([r['ms100'] for r in stats if r['method']==method])
  perf[method]=np.percentile(a,[50,95,100]).tolist()
 perf['peak_bytes']=mem()
 import scipy,PIL,platform as pl
 perf.update(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,pillow=PIL.__version__,platform=pl.platform())
 dump('performance.json',perf);print(perf)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/check.py

原文 SHA-256 94843c97cc8f34472d95111bce64b654c76bca0a7da0e404afb267e9e391914d

~~~~~python
from algo import *
import sample
def check():
 rng=np.random.default_rng(233)
 cases={'flat':np.full(81,-7.),'negative':np.linspace(-51,-10,51),'fall':np.linspace(10,-12,41),'step':np.repeat([-3.,10.],40),'crest':np.r_[np.zeros(19),9.,np.zeros(19)],'valley':np.r_[np.zeros(19),-9.,np.zeros(19)],'repeat':np.tile([0.,2.,5.,2.,0.],10),'mixed':np.r_[np.arange(30.),np.tile([30.,38.,30.],10),np.arange(30.,0,-1)],'noise':rng.normal(10,3,100),'short':np.array([3.,1.])}
 log=[];invalid=set()
 for name,y in cases.items():
  f=calc(y);b=calc(y[::-1]);v=variation(y)
  for k,(a,d) in f.items():
   good=abs(a-d-y[-1]+y[0])<1.e-6 and np.allclose([d,a],b[k],atol=1.e-6) and a+d<=v+1.e-6 and min(a,d)>=-1e-7
   if not good:invalid.add(k)
   log.append(dict(case=name,method=k,up=a,down=d,actual_v=v,kept=(a+d)/v if v else '',valid=int(good)))
 for n in range(1,100):
  y=rng.integers(-6,7,3*n).astype(float)
  for h in [1,3,5]:
   assert tube(y.tolist(),h)==tube(compact(y),h)
   assert revturn(y.tolist(),h)==revturn(compact(y),h)
  for k,(a,d) in calc(y).items():
   if a+d>variation(y)+1e-6:invalid.add(k)
 assert invalid and all(k.startswith('SG') for k in invalid)
 # Conservative exclusion of the full filter family.
 for y in [np.array([0.,np.nan]),np.array([1.])]:
  try:calc(y)
  except ValueError:continue
  raise AssertionError
 u=np.array([-2.,0.,11.]);v=np.array([80.,72.,70.])
 assert np.allclose(np.add(calc(u)['raw'],calc(v)['raw']),[13,10])
 assert calc(np.r_[u,u[-2::-1]])['raw']==[13,13]
 assert calc(np.tile([0.,5.,0.],3))['raw']==[15,15]
 # Virtual affine raster, including signed coordinates and both registrations.
 class Plane:
  def __init__(self,s,x,y):self.s=s;self.x=x;self.y=y
  def __getitem__(self,ij):
   j,i=ij
   return 2*(self.x*3600+i+(1-self.s)/2)+3*(self.y*3600+3599+self.s-j+(1-self.s)/2)
 sample.tile=lambda s,x,y:(Plane(s,x,y),-32768)
 xy=np.array([[0.,0.],[1.,-1.],[-1.,2.],[.5/3600,-.5/3600],[-1.e-6,1.e-6],[1.00001,-.999999]])
 for s in range(2):
  assert np.allclose(sample.sample(xy,s),xy@np.array([7200.,10800.]),atol=1.e-8)
  sample.tile=lambda s,x,y:(Plane(s,x,y),0 if s else 2.5)
  assert np.isnan(sample.sample(np.array([[(1-s)*.5/3600]*2]),s)[0])
  sample.tile=lambda s,x,y:(Plane(s,x,y),-32768)
 write('synthetic.csv',log)
 print('Failed safety checks:',sorted(invalid))
 dump('safety.json',dict(exclude='SG',failed=sorted(invalid),passed='projection, reversal, monotone, segments, missing, loops, raster edges, nodata'))
if __name__=='__main__':check()
~~~~~

## 早期/离线验证-01/develop.py

原文 SHA-256 d493c2f48d55be81dfd6553f48108cd1a0f073410d32c1e2e9ef18ed8a4c4953

~~~~~python
from model import *
def oracle():
 base=b['pred'][train,0].transpose(0,2,1,3)
 grid=b['grid'];gkeys=b['grid_keys'];allp=np.concatenate([base,grid],1)
 labels=reference(train);l=ratio(allp,labels);delta=allp-labels[:,None,None]
 np.savez_compressed('losses.npz',ids=[rows[i]['id'] for i in train],keys=list(keys)+list(gkeys),labels=labels,pred=allp,error=delta,L=l,V=allp.sum(-1),H=allp[...,0]-allp[...,1],sweep_ms=b['sweep_ms'])
 log=[];win=[]
 for title,ix,ids in [('20m-safe',np.where(good)[0],names),('20m',np.arange(len(keys)),keys),('scan',np.arange(len(keys),allp.shape[1]),gkeys)]:
  a=l[:,ix];q=a<=1;print(title,'any',q.any(1).sum(0),'same',q.all(2).any(1).sum(),'separate',q.any(1).all(1).sum())
  for j,src in enumerate(dem):
   wins=a[:,:,j].argmin(1);labels0=np.array([k.rsplit('/',1)[0] for k in ids])
   for tag in np.unique(labels0):
    sl=labels0==tag
    win.append(dict(pool=title,source=src,method=tag,hit=q[:,sl,j].any(1).sum(),best=sum(sl[wins]),n=len(train)))
   for h,i in enumerate(train):
    idx=np.flatnonzero(q[h,:,j])
    log.append(dict(id=rows[i]['id'],pool=title,source=src,best=ids[wins[h]],minL=a[h,wins[h],j],count=len(idx),solutions=' '.join(ids[idx]),shared_count=sum(q[h].all(1)),separate_ok=int(q[h].any(0).all())))
 write('oracle.csv',log);write('families.csv',win)
def evaluate(ids,learn,tag):
 out=[]
 ref=reference(ids);w=prior(fam[ids])
 for s,src in enumerate(dem):
  m=fit(learn,s,pred,x)
  v,delta,prev,jump,gap,weights=score(m,x[ids,:,s],pred[ids,:,s])
  for j,key in enumerate(methods):
   y=v[:,0,j];r=ratio(y,ref);a=abs(y-ref).max(1)
   info=dict(stage=tag,source=src,method=key,n=len(ids),n_family=len(set(fam[ids])),train_family=len(set(fam[learn])),fixed=names[m['mu'].argmin()],macro_log=w@np.log1p(r),macro_pass=w@(r<=1),passes=sum(r<=1),p90=np.percentile(a,90),fallback=sum(gap[:,0]>2.5) if key=='guarded' else 0)
   for k,idx in block.items():
    z=delta[:,idx,j].max(1);info[k]=np.percentile(z,90);info[k+'_max']=max(z)
   out.append(info)
 return out
def main():
 oracle();dev=evaluate(val,train,'valid')
 for r in dev:print(r['source'],r['method'],r['fixed'],*[round(r[k],3) for k in ('macro_log','macro_pass','passes','p90','phase','location','density')])
 splits=[];groups=np.unique(fam[train]);rng=np.random.default_rng(241224)
 for j,held in enumerate(np.array_split(rng.permutation(groups),5)):
  ids=train[np.isin(fam[train],held)]
  splits.extend(evaluate(ids,np.setdiff1d(train,ids),'fold'+str(j+1)))
 for k in np.unique(platform[train]):
  ids=train[platform[train]==k];learn=train[~np.isin(fam[train],fam[ids])]
  splits.extend(evaluate(ids,learn,'without_'+k))
 write('development.csv',dev+splits)
 learning=[]
 for j in range(12):
  order=rng.permutation(groups)
  for n in (8,16,24,32,len(groups)):
   learn=train[np.isin(fam[train],order[:n])]
   learning.extend(evaluate(val,learn,'curve'+str(j)))
 write('learning.csv',learning)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/diagnose.py

原文 SHA-256 6626b3c3da8c21c7d5bd906369bde5362a6c097c24a6ea5710186ba48d47c893

~~~~~python
from model import *
def main():
 d={r['编号']:r for r in get(data/'标签审计.csv')}
 idx={r['id']:r for r in rows}
 cross=[]
 for r in get(data/'overlap.csv'):
  a,c=idx.get(r['甲']),idx.get(r['乙'])
  if not a or not c or a['part']==c['part']:continue
  ov=max(float(r['甲50m']),float(r['乙50m']))
  cross.append(dict(**r,part_a=a['part'],part_b=c['part'],max_overlap=ov))
  assert r['需同组']=='0'
 write('cross.csv',sorted(cross,key=lambda r:-r['max_overlap']))
 touched={r[k] for r in cross if r['max_overlap']>=.3 for k in ['甲','乙']}
 a=get('details.csv');o=[];worst=[]
 for label in ['验证','常规','挑战']:
  for src in dem:
   sub=[r for r in a if r['method']=='fixed' and r['part']==label and r['source']==src]
   for scope in ['all','同年','页面年份差异','未标年','低跨集重合','高累计','低海拔起伏']:
    q=[r for r in sub if scope=='all' or d[r['id']]['届次标记']==scope or (scope=='低跨集重合' and r['id'] not in touched) or (scope=='高累计' and float(r['ref_up'])>=3000) or (scope=='低海拔起伏' and float(r['ref_up'])/float(r['km'])<5)]
    if not q:continue
    h=np.array([float(r['H_error']) for r in q])
    v=np.array([float(r['V_error']) for r in q])
    diff=np.array([float(r['error_up']) for r in q])
    o.append(dict(part=label,source=src,scope=scope,n=len(q),families=len({r['family'] for r in q}),passes=sum(float(r['L'])<=1 for r in q),median_H=round(np.median(abs(h)),2),median_abs_V_half=round(np.median(abs(v))/2,2),bias_up=round(diff.mean(),1),under=sum(diff<0),over=sum(diff>0)))
   for r in sorted(sub,key=lambda t:-float(t['worst_m']))[:8]:
    worst.append(dict(**r,year_status=d[r['id']]['届次标记'],file=next(z['文件'] for z in get(data/'逐线审计.csv') if z['编号']==r['id'])))
 write('sensitivity.csv',o);write('worst.csv',worst)
 print(len(cross),len(touched))
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/domestic.py

原文 SHA-256 7a3fbd042ce0e7343473692bda8abdae636c29678ab0b013190e7d02b5b52a9f

~~~~~python
from model import *
from evaluate import perf
import sample as geo
from algo import pair,smooth,variation
def china():
 ids=train[np.array([rows[t]['region']=='中国' for t in train])];ref=reference(ids)
 a=[];summary=[]
 for s,src in enumerate(dem):
  p=np.zeros((len(ids),len(methods),2))
  for family in np.unique(fam[ids]):
   use=fam[ids]==family;hold=ids[use]
   learn=train[fam[train]!=family];m=fit(learn,s,pred,x)
   p[use]=score(m,x[hold,:1,s],pred[hold,:1,s])[0][:,0]
   for j,i in zip(np.flatnonzero(use),hold):
    row=rows[i]
    for h,key in enumerate(methods):
     a.append(dict(id=row['id'],event=row['event'],family=family,source=src,method=key,fixed=names[m['mu'].argmin()],ref_up=ref[j,0],ref_down=ref[j,1],up=p[j,h,0],down=p[j,h,1],L=ratio(p[j:j+1,h],ref[j:j+1])[0]))
  for h,key in enumerate(methods):summary.append(dict(source=src,method=key,**perf(p[:,h],ref,fam[ids])))
 write('china_development.csv',a);write('china_summary.csv',summary)
 print([(r['source'],r['families'],r['n'],r['passes'],r['p90']) for r in summary if r['method']=='fixed'])
def review():
 geo.manifest={(int(r['grid'])-3600,int(r['经度']),int(r['纬度'])):r for r in get(data/'瓦片状态.csv')}
 co=np.load(data/'coords.npz');a=[]
 for i,r in enumerate(get(data/'逐线审计.csv')):
  if r['范围']!='主表' or r['状态']=='双源初筛通过':continue
  q=geo.grid(co[str(i)],20)
  for s,src in enumerate(dem):
   y=geo.sample(q,s);assert np.isfinite(y).all()
   up,dn=pair(y,variation(smooth(y,'tri',9)))
   a.append(dict(id=r['编号'],source=src,reason=r['复核'],ref_up=r['官方爬升米'],ref_down=r['官方下降米'],diagnostic_up=up,diagnostic_down=dn))
 assert len(a)==80
 write('excluded.csv',a)
if __name__=='__main__':china();review()
~~~~~

## 早期/离线验证-01/evaluate.py

原文 SHA-256 4fc8f2b997c7d5e5a94467d5fc3751dff1be87f8d2c56e8b1f3bbf19c68a5d03

~~~~~python
from model import *
def pct(a):
 return dict(median=np.median(a),p90=np.percentile(a,90),p95=np.percentile(a,95),worst=max(a))
def perf(p,r,g):
 v=ratio(p,r);a=abs(p-r);w=prior(g)
 return dict(n=len(v),families=len(set(g)),excellent=sum(ratio(p,r,(.02,5,50))<=1),passes=sum(v<=1),acceptable=sum(ratio(p,r,(.05,15,150))<=1),macro_pass=w@(v<=1),macro_log=w@np.log1p(v),MAE_up=a[:,0].mean(),MAE_down=a[:,1].mean(),bias_up=(p-r)[:,0].mean(),bias_down=(p-r)[:,1].mean(),MAPE_pct=100*np.mean(a[r>0]/r[r>0]) if (r>0).any() else '',MAPE_n=(r>0).sum(),**pct(a.max(1)))
def ci(v,g):
 u=np.unique(g);rng=np.random.default_rng(241224)
 group=np.array([v[g==k].mean() for k in u])
 scores=group[rng.integers(0,len(u),(10000,len(u)))].mean(1)
 lo,hi=np.percentile(scores,[2.5,97.5]);return group.mean(),lo,hi
def main():
 rules=load('freeze.json')
 for k,v in rules['files'].items():assert sha(k)==v,k
 for k,v in load('inputs.json').items():assert sha(root/k)==v,k
 forecast={(r['id'],r['source'],r['method']):[float(r['up']),float(r['down'])] for r in get('predictions.csv')}
 drift={(r['id'],r['source'],r['method'],r['case']):[float(r[k]) for k in ['change','locked','weight_change','fallback']] for r in get('perturbations.csv')}
 scorecard=[];details=[];pairs=[];strata=[];stress=[];criteria=rules['require'];judge=defaultdict(dict)
 audit={r['编号']:r for r in get(data/'逐线审计.csv')}
 for label in ['验证','常规','挑战']:
  ids=np.where(part==label)[0];g=fam[ids];r=reference(ids,label!='验证')
  km=np.array([float(rows[i]['km']) for i in ids]);den=r[:,0]/km
  for s,src in enumerate(dem):
   def getp(method):return np.array([forecast[rows[i]['id'],src,method] for i in ids])
   baseline=getp('fixed');pb=perf(baseline,r,g);lb=ratio(baseline,r)
   for method in methods+['dual']+list(b['control_keys']):
    p=getp(method);l=ratio(p,r);info=perf(p,r,g);tag=dict(part=label,source=src,method=method)
    scorecard.append(dict(**tag,**info))
    if method not in methods+['dual']:continue
    diff={}
    for key,vals in [('log',np.log1p(l)-np.log1p(lb)),('pass',(l<=1)*1.-(lb<=1)),('absolute',abs(p-r).max(1)-abs(baseline-r).max(1))]:
     diff[key],diff[key+'_lo'],diff[key+'_hi']=ci(vals,g)
    pairs.append(dict(**tag,**diff))
    stable=True
    for z,ix in {**block,**{c:[i] for i,c in enumerate(cases) if i}}.items():
     t=np.array([[drift[rows[i]['id'],src,method,cases[k]] for k in ix] for i in ids]).max(1)
     limit=criteria['mandatory_drift_p90_m'].get(z)
     a=pct(t[:,0]);stable &= limit is None or a['p90']<=limit
     stress.append(dict(**tag,case=z,**a,locked_p90=np.percentile(t[:,1],90),weight_change_p90=np.percentile(t[:,2],90),fallback=sum(t[:,3]>0),over_limit=np.mean(t[:,0]>limit) if limit else '',worst_id=rows[ids[t[:,0].argmax()]]['id']))
    if method==rules['choice'][src]['candidate']:
     judge[src][label]=dict(stability=bool(stable),tail=bool(info['p90']<=pb['p90']+20 and info['p95']<=pb['p95']+30 and info['worst']<=pb['worst']+100),improvement=bool((diff['log']<=-.03 and diff['log_hi']<0 and diff['pass']>=.03) if label=='常规' else (diff['log']<=.03 and diff['pass']>=-.03)),coverage=bool(np.isfinite(p).all()))
    if method not in ['fixed','guarded','dual','global']:continue
    for h,i in enumerate(ids):
     row=rows[i];a,d=p[h];u,v=r[h];f=a-u;j=d-v
     details.append(dict(**tag,id=row['id'],event=row['event'],region=row['region'],family=row['family'],km=km[h],ref_up=u,ref_down=v,up=a,down=d,error_up=f,error_down=j,abs_up=abs(f),abs_down=abs(j),rel_up=f/u if u else '',rel_down=j/v if v else '',H_error=f-j,V_error=f+j,L=l[h],worst_m=max(abs(f),abs(j)),excess_up_per_km=max(f,0)/km[h],evidence=audit[row['id']]['证据']))
    dim=dict(platform=platform[ids],region=np.array([rows[i]['region'] for i in ids]),distance=np.digitize(km,[5,15,30,50,80,120,180]),density=np.digitize(den,rules['density_bins']),low=r.min(1)<100,shape=np.where(abs(r[:,0]-r[:,1])>.25*np.maximum(1,r.sum(1)),'directional','balanced'))
    for name,z in dim.items():
     for value in np.unique(z):
      mask=z==value;strata.append(dict(**tag,dimension=name,group=value,**perf(p[mask],r[mask],g[mask])))
 for label in ['常规','挑战']:
  ids=np.where(part==label)[0];g=fam[ids];r=reference(ids,True)
  a,b0=[np.array([forecast[rows[i]['id'],src,'fixed'] for i in ids]) for src in dem]
  l,m=ratio(a,r),ratio(b0,r);diff={}
  for key,vals in [('log',np.log1p(l)-np.log1p(m)),('pass',(l<=1)*1.-(m<=1)),('absolute',abs(a-r).max(1)-abs(b0-r).max(1))]:
   diff[key],diff[key+'_lo'],diff[key+'_hi']=ci(vals,g)
  pairs.append(dict(part=label,source='JAXA-NASADEM',method='fixed',**diff))
 for path,arr in [('results',scorecard),('details',details),('paired',pairs),('strata',strata),('stability',stress)]:write(path+'.csv',arr)
 rt=load('performance.json')
 for src in dem:
  rule=rules['choice'][src]
  checks=judge[src]
  speed=2*rt['fixed'][1] if rule['candidate']=='dual' else rt['selector'][1]
  ok=bool(rule['validation_better'] and all(all(a.values()) for a in checks.values()) and speed<50 and (rt['peak_bytes'] or np.inf)<512*2**20)
  checks.update(candidate=rule['candidate'],valid_selection=rule['validation_better'],budget=bool(speed<50 and (rt['peak_bytes'] or np.inf)<512*2**20),adopt=ok)
 dump('decision.json',judge);print(judge)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/extrema.py

原文 SHA-256 b707f7273bd3c00459d9c58d45d1161ee2870888aabf4e3c9ae4ba318b8adaf5

~~~~~python
def tube(y,h):
 # Project the last feasible height onto each successive admissible interval.
 v=0.;last=y[0]
 for z in y[1:-1]:
  q=max(z-h,min(z+h,last));v+=abs(q-last);last=q
 return v+abs(y[-1]-last)
def turns(y,h):
 # Confirm consecutive extrema when the direction reverses by h.
 a=b=last=y[0];up=0;v=0.
 for z in y[1:]:
  a=min(a,z);b=max(b,z)
  if not up and b-a>=h:
   up=1 if z==b else -1
   last=a if up==1 else b
   v=abs(last-y[0])
  if up==1 and b-z>=h:
   v+=abs(b-last);last=b;a=b=z;up=-1
  elif up==-1 and z-a>=h:
   v+=abs(a-last);last=a;a=b=z;up=1
 if up:
  end=b if up==1 else a
  v+=abs(last-end);last=end
 return v+abs(last-y[-1])
~~~~~

## 早期/离线验证-01/freeze.py

原文 SHA-256 5582f86c439b66e5773eb5f61460b59ee3828e6b332950aebee829acf413fdd9

~~~~~python
from benchmark import *
from datetime import datetime,timezone
def run():
 if P('freeze.json').exists():raise RuntimeError('Existing freeze. Replay in a fresh directory.')
 # No reference calls for the regular/challenge partitions.
 out=[];drift=[];validation=[];choice={};raw=b['control']
 fits=[fit(train,s,pred,x) for s in [0,1]]
 fixed=[names.tolist().index('tri/9')]*2
 assert all(f['mu'].argmin()==k for f,k in zip(fits,fixed))
 limits=dict(phase=10,location=30,density=45)
 for s,src in enumerate(dem):
  for ids in (val,test):
   v,d,prev,change,gap,w=score(fits[s],x[ids,:,s],pred[ids,:,s])
   joint=dual(v[:,:,0],pred[ids,:,1-s,fixed[1-s]])
   for j,method in enumerate(methods+['dual']):
    z=v[:,:,j] if j<len(methods) else joint
    sv=abs(z-z[:,[0]]).max(-1)
    if ids is val:
     r=reference(ids);l=ratio(z[:,0],r);wt=prior(fam[ids])
     record=dict(source=src,method=method,macro_log=wt@np.log1p(l),macro_pass=wt@(l<=1),p90=np.percentile(abs(z[:,0]-r).max(1),90))
     for k,idx in block.items():record[k]=np.percentile(sv[:,idx].max(1),90)
     validation.append(record)
    for h,i in enumerate(ids):
     row=rows[i]
     a,t=z[h,0];out.append(dict(id=row['id'],source=src,method=method,up=a,down=t,H=a-t,V=a+t,nearest_distance=gap[h,0],fallback=int(method=='guarded' and gap[h,0]>2.5)))
     for c in range(1,len(cases)):
      drift.append(dict(id=row['id'],source=src,method=method,case=cases[c],up=z[h,c,0],down=z[h,c,1],change=sv[h,c],locked=prev[h,c,j] if j<len(methods) else sv[h,c],weight_change=change[h,c,j] if j<len(methods) else 0,fallback=int(method=='guarded' and gap[h,c]>2.5)))
   for k,m in enumerate(b['control_keys']):
    for h,i in enumerate(ids):
     a,t=raw[i,k,s]
     out.append(dict(id=rows[i]['id'],source=src,method=m,up=a,down=t,H=a-t,V=a+t))
  sub=[r for r in validation if r['source']==src]
  eligible=[r for r in sub if r['method'] in ['global','guarded','dual'] and all(r[k]<=u for k,u in limits.items())]
  best=min(eligible,key=lambda r:r['macro_log']) if eligible else None
  choice[src]=dict(fixed='tri/9',candidate=best['method'] if best else None,validation_better=bool(best and best['macro_log']<sub[0]['macro_log'] and best['macro_pass']>=sub[0]['macro_pass'] and best['p90']<=sub[0]['p90']+20))
 write('predictions.csv',out);write('perturbations.csv',drift);write('selection.csv',validation)
 files=['inputs.json','split.csv','profiles.csv','pack.npz','development.csv','learning.csv','safety.json','performance.json','selection.csv','predictions.csv','perturbations.csv','swiss.csv','swiss_check.csv','base.py','sample.py','variants.py','model.py','algo.py','extrema.py','check.py','benchmark.py','develop.py','freeze.py','evaluate.py']
 rules=dict(version='1.0.0',time_utc=datetime.now(timezone.utc).isoformat(),scope='research pilot only',choice=choice,
 thresholds=[[.02,5,50],[.03,10,100],[.05,15,150]],density_bins=[5,15,30,50,80],low_ref=100,
 primary='mean over families of route log(1+L)',bootstrap_family=10000,seed=241224,
 require=dict(validation_better=True,regular_min_macro_log_improvement=.03,regular_log_CI_upper_below=0,regular_min_macro_pass_gain=.03,challenge_log_worsen_at_most=.03,challenge_macro_pass_drop_at_most=.03,max_P90_increase_m=20,max_P95_increase_m=30,worst_allowed_increase_m=100,coverage=1.,ms100km_p95=50,process_MiB=512,mandatory_drift_p90_m=limits),
 files={p:sha(p) for p in files})
 dump('freeze.json',rules);print(choice)
if __name__=='__main__':run()
~~~~~

## 早期/离线验证-01/legacy.py

原文 SHA-256 bad01ef2e1402fda654792fc8d390f5d4f7e5de6c75b7809b110b9387b731d53

~~~~~python
"""Post-freeze DT raster rule reconstruction for continuously covered JAXA GPX."""
from predict import *
from algo import clean
from model import rows,fam,part,reference
from evaluate import perf
def current(xy):
 d=dist(xy);step=max(30,d[-1]/50000)
 t=np.r_[np.arange(0,d[-1],step),d[-1]]
 p=np.array([np.interp(t,d,v) for v in xy.T]).T
 x,y=np.floor(p).astype(int).T
 a=np.zeros(len(p))
 for u,v in np.unique(np.column_stack([x,y]),axis=0):
  m=(x==u)&(y==v);lon,lat=p[m].T
  col=np.clip(((lon-u)*3600).astype(int),0,3599)
  row=np.clip(((v+1-lat)*3600).astype(int),0,3599)
  z,n=dem.tile(0,u,v);a[m]=z[row,col]
  assert (a[m]!=n).all() and a[m].min()>=-500 and a[m].max()<=9000
 b=clean(a,3)
 if len(b)>=9:b=np.convolve(np.pad(b,4,mode='edge'),[1,2,3,4,5,4,3,2,1],'valid')/25
 return pair(b,variation(b))
if __name__=='__main__':
 setup();files=get(data/'逐线审计.csv');pred=[];log=[]
 for r in rows:
  f=root/files[int(r['index'])]['文件']
  doc=ET.parse(str(f),ET.XMLParser(no_network=True,resolve_entities=False))
  seg=(doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte'))[0]
  xy=np.array([(float(z.get('lon')),float(z.get('lat'))) for z in seg if z.tag.endswith(('trkpt','rtept'))])
  a,d=current(xy);pred.append([a,d]);log.append(dict(id=r['id'],part=r['part'],up=a,down=d))
 write('legacy.csv',log);summ=[]
 for key in ['训练','验证','常规','挑战']:
  ids=np.where(part==key)[0];ref=reference(ids,key in ['常规','挑战'])
  info=perf(np.array(pred)[ids],ref,fam[ids]);summ.append(dict(part=key,**info));print(key,info['passes'],info['p90'],info['worst'])
 write('legacy_summary.csv',summ)
~~~~~

## 早期/离线验证-01/model.py

原文 SHA-256 bc7636a401f2cb7d6be4f1034664f506d4df7de15ee32f3644f820cf20742ece

~~~~~python
from base import *
dem=['JAXA','NASADEM']
def arrays():
 rows=get('split.csv')
 pack=defaultdict(list)
 for r in rows:
  with np.load('candidates/'+r['index']+'.npz') as z:
   for k in ['pred','features','control','timing']:pack[k].append(z[k])
   if r['part']=='训练':
    for k in ['grid','sweep_ms']:pack[k].append(z[k])
    g=z['grid_keys']
   cases=z['cases'];keys=z['keys'];c=z['control_keys']
 np.savez('pack.npz',**pack,cases=cases,keys=keys,control_keys=c,grid_keys=g)
def reference(ids,holdout=False):
 # Only requested partitions are copied from the reference archive.
 allow={'常规','挑战'} if holdout else {'训练','验证'}
 assert all(rows[i]['part'] in allow for i in ids)
 keep=set(r['id'] for i,r in enumerate(rows) if i in set(ids))
 d={r['编号']:r for r in get(data/'逐线审计.csv') if r['编号'] in keep}
 return np.array([[float(d[rows[i]['id']][k]) for k in ('官方爬升米','官方下降米')] for i in ids])
def ratio(p,r,level=(.03,10,100)):
 r=r.reshape((len(r),)+(1,)*(p.ndim-2)+(2,))
 return (abs(p-r)/np.clip(r*level[0],*level[1:])).max(-1)
def prior(g):
 cnt=Counter(g);return np.array([1/cnt[v] for v in g])/len(cnt)
def soft(a):
 w=np.exp(a-a.max(-1,keepdims=True));return w/w.sum(-1,keepdims=True)
def fit(ids,src,p,x):
 y=reference(ids)
 g=fam[ids];f=x[ids,0,src];w=prior(g)
 loss=np.log1p(ratio(p[ids,0,src],y))
 return dict(groups=g,f=f,scale=f.std(0).clip(.03),w=w,loss=loss,mu=w@loss)
methods=['fixed','global','knn','knn_mix','kernel_pick','kernel_mix','guarded']
def apply(model,z):
 x=z.reshape(-1,z.shape[-1]);m=model
 d2=np.sum(((x[:,None,:]-m['f'])/m['scale'])**2,axis=-1)
 w=m['w'];u=m['mu'];loss=m['loss'];count=len(d2)
 hard=np.zeros_like(d2)
 uniq=np.unique(m['groups'])
 for a in range(4):
  k=d2.argmin(1)
  hard[np.arange(count),k]=.25
  if a==0:
   gap=np.sqrt(d2.min(1))
   kernel=soft(np.log(w)-d2/2)
  d2[np.equal.outer(m['groups'][k],m['groups'])]=np.inf
 assert len(uniq)>=4
 kh=.25*u+.75*hard@loss;kc=.25*u+.75*kernel@loss
 def pick(a):return np.eye(len(u))[a.argmin(-1)]
 fixed=np.tile(pick(u),(count,1));glob=np.tile(soft(-u/.1),(count,1))
 cont=soft(-kc/.1)
 weights=np.stack([fixed,glob,pick(kh),soft(-kh/.1),pick(kc),cont,np.where((gap>2.5)[:,None],fixed,cont)],1)
 return weights.reshape(z.shape[:-1]+weights.shape[1:]),gap.reshape(z.shape[:-1])
def score(m,x,p):
 w,gap=apply(m,x)
 out=np.einsum('nvma,nvak->nvmk',w,p)
 keep=np.einsum('nma,nvak->nvmk',w[:,0],p)
 assert np.max(abs(np.diff(out,axis=-1)[...,0]-np.diff(p[:,:,0],axis=-1)))<1e-5
 assert np.allclose(out[:,0],keep[:,0])
 delta=abs(out-out[:,[0]]).max(-1)
 prev=abs(keep-keep[:,[0]]).max(-1)
 jump=abs(w-w[:,[0]]).sum(-1)/2
 return out,delta,prev,jump,gap,w[:,0]
if __name__=='__main__':arrays()
else:
 rows=get('split.csv');fam=np.array([r['family'] for r in rows]);part=np.array([r['part'] for r in rows])
 platform=np.array([r['platform'] for r in rows])
 train=np.where(part=='训练')[0];val=np.where(part=='验证')[0];test=np.where(np.isin(part,['常规','挑战']))[0]
 b=np.load('pack.npz');keys=b['keys'];good=np.array([not k.startswith('SG') for k in keys])
 names=keys[good];pred=b['pred'][:,:,:,good];x=b['features'];cases=b['cases']
 assert np.isfinite(pred).all() and np.isfinite(x).all()
 block={'phase':[i for i,c in enumerate(cases) if c.startswith('phase')],'location':[i for i,c in enumerate(cases) if c in ('shift3','shift-3','wave')],'density':[i for i,c in enumerate(cases) if c in ('density10','density20')],'stress':[i for i,c in enumerate(cases) if c.startswith('simplify') or c in ('density50','density100','shift-5','shift5','shift-10','shift10')]}
~~~~~

## 早期/离线验证-01/predict.py

原文 SHA-256 2cda12f6c42a7e4619977886ea844e5381b93b06a693e1eb0e8ae51120937aec

~~~~~python
"""Read-only GPX research runner. No network, no elevation tags, no official labels."""
from sample import *
import sample as dem
from algo import pair,smooth,variation
from lxml import etree as ET
import argparse
from functools import lru_cache
def setup():
 dem.manifest={(int(r['grid'])-3600,int(r['经度']),int(r['纬度'])):r for r in get(data/'瓦片状态.csv')}
 for f in (folder/'timing_tiles'/'下载记录').glob('*.json'):
  s,_,x,y=f.name.split('.')[0].split('_')
  p=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][int(s)]/f.name[2:-5]
  meta=load(f)
  dem.manifest[int(s),int(x),int(y)]={'文件':str(p),'nodata':meta['nodata'],'sha256':meta['sha256']}
 dem.tile=safe_tile
source_tile=dem.tile
@lru_cache(None)
def checked(p,expected):
 if not p.is_file() or sha(p)!=expected:raise ValueError('瓦片缺失或校验失败 '+p.name)
 return True
def safe_tile(s,x,y):
 if (s,x,y) not in dem.manifest:raise ValueError(f'超出本地覆盖 {x},{y}')
 row=dem.manifest[s,x,y];p=root/row['文件'];checked(p,row['sha256'])
 return source_tile(s,x,y)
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
def predict(a,s):
 km=0.;up=down=0.;details=[]
 for xy in a:
  l=dist(xy)[-1];q=grid(xy,20);y=sample(q,s)
  if not np.isfinite(y).all():raise ValueError('采样遇到 NoData')
  z=smooth(y,'tri',9);u,d=pair(y,variation(z));km+=l/1000;up+=u;down+=d
  details.append(dict(km=l/1000,step_m=l/(len(y)-1),samples=len(y),window=9 if len(y)>=9 else 1,up_m=u,down_m=d,net_m=y[-1]-y[0]))
 return dict(km=km,up_m=up,down_m=down,segments=details)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description='离线研究基线 1.0.0')
 parser.add_argument('gpx',type=P);parser.add_argument('--source',choices=['JAXA','NASADEM','both'],default='both')
 args=parser.parse_args();setup()
 try:a=segments(args.gpx)
 except (OSError,ValueError,ET.XMLSyntaxError,TypeError) as e:sys.exit(str(e))
 out={}
 for s,key in enumerate(['JAXA','NASADEM']):
  if args.source not in [key,'both']:continue
  try:out[key]=predict(a,s)
  except (OSError,ValueError) as e:out[key]=dict(error=str(e))
 print(json.dumps(out,ensure_ascii=False,indent=2))
 sys.exit(int(any('error' in r for r in out.values())))
~~~~~

## 早期/离线验证-01/recheck.py

原文 SHA-256 5101ea663f3839f37f0b05aeb4fffbf0c7ffceb36722d9e769f586fc59d535b2

~~~~~python
from predict import *
def main():
 setup()
 rows=get(folder/'split.csv');ref=get(data/'逐线审计.csv');pack=np.load(folder/'pack.npz')
 keys=pack['keys'].tolist();i9=keys.index('tri/9')
 expected=pack['pred'][:,0,:,i9];worst=0;count=0
 for i,row in enumerate(rows):
  r=ref[int(row['index'])];p=root/r['文件']
  assert row['hash']==sha(p)==r['SHA256'] and row['id']==r['编号']
  a=segments(p)
  for s in [0,1]:
   o=predict(a,s);err=max(abs(np.array([o['up_m'],o['down_m']])-expected[i,s]))
   assert err<1e-5,(p.name,s,err)
   worst=max(worst,err);count+=1
   if i%47==0:
    u=predict([seg[::-1] for seg in a[::-1]],s)
    assert abs(u['up_m']-o['down_m'])<1.e-4 and abs(u['down_m']-o['up_m'])<1.e-4
    v=predict(a+a,s)
    assert abs(v['up_m']-2*o['up_m'])<1.e-6
  if (i+1)%100==0:print(i+1,flush=True)
 print('source-route pairs',count,'max difference (m)',worst)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/replay.py

原文 SHA-256 2ab08f5e53e460c3574d5b70cd6fa0ed790c02691804aeed219692498e1e44c9

~~~~~python
"""Check the local archive, then optionally reproduce in a NEW sibling folder."""
from base import *
import subprocess,shutil
def verify():
 archive=load(folder/'archive.json')
 for k,v in archive.items():
  p=folder/k
  assert p.resolve()==p and p.is_relative_to(folder) and sha(p)==v,k
 for k,v in load(folder/'inputs.json').items():assert sha(root/k)==v,k
 for r in get(data/'瓦片状态.csv'):assert sha(root/r['文件'])==r['sha256']
 for r in load(root/'index.json'):assert sha(root/r['文件'])==r['sha256']
 print('Archive, official files and DEM checks passed.',flush=True)
def replay(full):
 from datetime import datetime
 dest=folder.with_name('复算-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
 assert dest.resolve()==dest and dest.parent==folder.parent and not dest.exists()
 dest.mkdir()
 print('Output',dest,flush=True)
 for p in folder.glob('*.py'):shutil.copy2(p,dest/p.name)
 if full:
  for name in ['swiss','timing_tiles']:shutil.copytree(folder/name,dest/name)
 shutil.copy2(folder/'swiss.csv',dest/'swiss.csv')
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONUTF8='1')
 def call(script,*args):subprocess.run([sys.executable,'-B',script+'.py',*args],cwd=dest,env=env,check=True)
 call('base')
 if full:
  for cmd in ['sample','variants','algo','model','check','benchmark','develop','terrain','freeze']:call(cmd)
  call('timing');call('timing','run');call('timing','totals');call('secondary')
 else:
  for p in [*load(folder/'freeze.json')['files'],'freeze.json']:
   if not (dest/p).exists():shutil.copy2(folder/p,dest/p)
  for p in ['swiss_profiles.csv']:shutil.copy2(folder/p,dest/p)
 for cmd in ['evaluate','diagnose','viewer']:call(cmd)
 for name in ['split.csv','results.csv','predictions.csv','stability.csv','paired.csv','decision.json']+(['timing_plus.csv','swiss_check.csv'] if full else []):
  print(name,'identical bytes' if sha(folder/name)==sha(dest/name) else 'different bytes, check environment and numerical tolerance',flush=True)
 if full:
  call('recheck');call('domestic');call('legacy')
  a,b=[get(d/'predictions.csv') for d in [folder,dest]]
  assert len(a)==len(b)
  for i,j in zip(a,b):
   assert all(i[k]==j[k] for k in ['id','method','source'])
   assert all(abs(float(i[k])-float(j[k]))<1e-5 for k in ['up','down'])
 print('Completed',dest)
if __name__=='__main__':
 if not __debug__:sys.exit('Run without -O')
 verify()
 if '--full' in sys.argv:replay(True)
 elif '--score' in sys.argv:replay(False)
~~~~~

## 早期/离线验证-01/sample.py

原文 SHA-256 80d944e073d78997e63d6377c7feeff4274decda942a96646411f658e26a6d23

~~~~~python
from base import *
from PIL import Image
from functools import lru_cache
steps=[10,15,20,30,45,60,90]
def dist(xy):
 lon,lat=np.radians(xy.T)
 return np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2)))]
def grid(xy,h,phase=0):
 d=dist(xy);n=max(1,round(d[-1]/h))
 t=np.linspace(0,d[-1],n+1)
 if phase:t=np.r_[0,t[:-1]+phase*d[-1]/n,d[-1]]
 return np.array([np.interp(t,d,a) for a in xy.T]).T
@lru_cache(maxsize=10)
def tile(s,x,y):
 r=manifest[s,x,y]
 with Image.open(root/r['文件']) as im:a=np.array(im,dtype=np.int16)
 assert a.shape==(3600+s,)*2
 return a,int(r['nodata'])
def sample(xy,s,nearest=False):
 u,v=xy.T*3600-(1-s)/2
 if nearest:u,v=np.floor(u+.5),np.floor(v+.5)
 i=np.floor(u).astype('int32');j=np.floor(v).astype('int32')
 out=np.zeros(len(u))
 for a,b in ([(0,0)] if nearest else [(0,0),(1,0),(0,1),(1,1)]):
  w=(1-abs(u-i-a))*(1-abs(v-j-b))
  code=((i+a)//3600+180)*1000+((j+b)//3600+90)
  for c in np.unique(code):
   t=(code==c)&(w>1e-10)
   if not t.any():continue
   try:A,nodata=tile(s,int(c//1000-180),int(c%1000-90))
   except KeyError:out[t]=np.nan;continue
   z=A[3599+s-(j[t]+b)%3600,(i[t]+a)%3600]
   out[t]+=np.where(z==nodata,np.nan,z*w[t])
 return out
def batch(xy):
 q={str(h):grid(xy,h) for h in steps}
 for n in [1,2,3]:q['phase'+str(n)]=grid(xy,20,n/4)
 p=q['20'];scale=np.column_stack([np.cos(np.radians(p[:,1])),np.ones(len(p))])*111195
 tangent=np.gradient(p,axis=0)*scale
 norm=np.column_stack([-tangent[:,1],tangent[:,0]])/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1e-9)/scale
 for m in [-10,-5,-3,3,5,10]:q['shift'+str(m)]=p+norm*m
 for h in [10,20,50,100]:q['density'+str(h)]=grid(grid(xy,h),20)
 xy=np.concatenate(list(q.values()))
 profiles=np.vstack([sample(xy,s) for s in range(2)])
 res=dict(zip(q,np.split(profiles,np.cumsum([len(v) for v in q.values()])[:-1],axis=1)))
 for h in [20,30]:res['near'+str(h)]=np.vstack([sample(q[str(h)],s,True) for s in range(2)])
 return res
if __name__=='__main__':
 start=time.time();manifest={}
 for r in get(data/'瓦片状态.csv'):
  assert r['状态']=='已校验' and sha(root/r['文件'])==r['sha256']
  manifest[int(r['grid'])-3600,int(r['经度']),int(r['纬度'])]=r
 P('profiles').mkdir(exist_ok=True)
 coords=np.load(data/'coords.npz');log=[]
 for r in get('split.csv'):
  k=r['index'];p=P('profiles')/(k+'.npz');xy=coords[k]
  assert abs(dist(xy)[-1]/1000-float(r['km']))<.002
  vals=batch(xy)
  np.savez(p,**vals)
  log.append(dict(id=r['id'],file=str(p.as_posix()),n=len(vals['20'][0]),missing=' '.join(k for k,v in vals.items() if not np.isfinite(v).all()),sha256=sha(p)))
  if len(log)%100==0:print(len(log),round(time.time()-start,1),flush=True)
 write('profiles.csv',log);print(Counter(r['missing'] for r in log),tile.cache_info(),time.time()-start)
~~~~~

## 早期/离线验证-01/secondary.py

原文 SHA-256 c872936f227fdfa1b6104f1cf5a4ae8fdfd8ab4680f6f81b086262a99e05c78c

~~~~~python
from base import *
def main():
 rows=get('timing_plus.csv');assert len(rows)==len(get('map_overlap.csv'))==1036
 res=[]
 for group in ['全部','低重合','中国','美国','法国','瑞士','西班牙']:
  sub=[q for q in rows if group=='全部' or (group=='低重合' and q['screened']=='1') or q['region']==group]
  for s in ['JAXA','NASADEM']:
   ref=np.array([float(r['timing_up']) for r in sub]);d=np.array([float(r[s+'_delta']) for r in sub]);tol=np.clip(.03*ref,10,100)
   assert np.isfinite(d).all()
   res.append(dict(scope=group,source=s,n=len(ref),events=len({q['event'] for q in sub}),passes=sum(abs(d)<=tol),median=np.median(abs(d)),p90=np.percentile(abs(d),90),under=sum(d<0),bias=d.mean()))
 write('timing_summary.csv',res)
 for r in res[:4]:print(r)
 other=[]
 for r in rows:
  try:y=float(r['card_up'])
  except ValueError:continue
  if y<=0:continue
  x=float(r['timing_up']);other.append(dict(id=r['id'],timing=x,card=y,diff=x-y,disjoint=int(abs(x-y)>np.clip(x*.03,10,100)+np.clip(y*.03,10,100)),url=r['source']))
 if other:write('label_conflicts.csv',other)
 print('race card / timing map',len(other),sum(r['disjoint'] for r in other))
def repeat():
 r={q['编号']:q for q in get(data/'逐线审计.csv') if q['范围']=='主表' and q['状态']=='双源初筛通过'}
 log=[]
 for q in get(data/'overlap.csv'):
  a,b=r.get(q['甲']),r.get(q['乙'])
  if not a or not b or min(float(q[k]) for k in ('甲30m','乙30m'))<.95:continue
  if abs(float(a['水平公里'])/float(b['水平公里'])-1)>.01:continue
  v=np.array([[float(x[k]) for k in ['官方爬升米','官方下降米']] for x in [a,b]])
  delta=abs(v[0]-v[1]);tol=np.clip(v*.03,10,100).sum(0)
  log.append(dict(a=q['甲'],b=q['乙'],event1=a['赛事'],event2=b['赛事'],same_family=int(a['家族']==b['家族']),km1=a['水平公里'],km2=b['水平公里'],up1=v[0,0],up2=v[1,0],down1=v[0,1],down2=v[1,1],worst=max(delta),disjoint=int((delta>tol).any())))
 if log:write('similar.csv',sorted(log,key=lambda z:-z['worst']))
 print('similar',len(log),sum(r['disjoint'] for r in log))
if __name__=='__main__':repeat();main()
~~~~~

## 早期/离线验证-01/swiss.py

原文 SHA-256 67cf2a2d24123eaec651fb05cf41e8767c46993261d8d32150b14045834168cc

~~~~~python
from sample import *
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
# Approximate WGS84 -> LV95 polynomial published by swisstopo. Roughly metre-level.
def lv(p):
 l,b=p.T
 l=(l*3600-26782.5)/10000;b=(b*3600-169028.66)/10000
 return np.array([2600072.37+211455.93*l-10938.51*l*b-.36*l*b*b-44.54*l**3,1200147.07+308807.95*b+3745.25*l*l+76.63*b*b-194.56*l*l*b+119.79*b**3]).T
directory=P('swiss');indices=['247','248','251','210','404']
def cells(xy):
 p=lv(xy)
 return {(int(a),int(b)) for dx in [-3,3] for dy in [-3,3] for a,b in np.unique(np.floor((p+[dx,dy])/1000),axis=0)}
def fetch(url):
 import requests
 for i in range(3):
  try:
   r=requests.get(url,timeout=45);r.raise_for_status();return r
  except Exception as e:
   if i==2:raise
   time.sleep(2)
def inventory(xy,idx):
 path=directory/('catalog'+idx+'.json')
 if path.exists():return load(path)
 bbox=np.r_[xy.min(0)-.0001,xy.max(0)+.0001]
 url='<source-url>
 items=[]
 while url:
  r=fetch(url).json()
  for f in r['features']:
   for a,b in f['assets'].items():
    if a.endswith('_2_2056_5728.tif'):items.append([a,b['href']])
  url=next((l['href'] for l in r['links'] if l['rel']=='next'),None)
 dump(path,items);return items
def pull(item):
 name,url=item;p=directory/name
 assert p.name==name and url.startswith('https://data.geo.admin.ch/')
 if not p.exists():
  buf=fetch(url).content
  from io import BytesIO
  with Image.open(BytesIO(buf)) as im:assert im.size==(500,500);im.load()
  p.write_bytes(buf)
 return dict(name=name,source=url,sha256=sha(p),utc=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat())
def download():
 directory.mkdir(exist_ok=True);coords=np.load(data/'coords.npz');need=set();items={}
 for k in indices:
  xy=coords[k];need|=cells(xy)
  for n,u in sorted(inventory(xy,k)):items[n.split('_')[2]]=(n,u)
  print(k,len(need),len(items),flush=True)
 req=[items[f'{a}-{b}'] for a,b in sorted(need)]
 with ThreadPoolExecutor(4) as ex: log=list(ex.map(pull,req))
 write('swiss.csv',log);print('fetched',len(log))
if __name__=='__main__':download()
~~~~~

## 早期/离线验证-01/terrain.py

原文 SHA-256 de8e89d1f3fd879b2ff01e5075d4e1d9814c4e051f4c3934b8147a177d5d6422

~~~~~python
from swiss import *
from algo import smooth,pair,variation
from scipy.signal import find_peaks
def profile(xy,tiles):
 u,v=lv(xy).T/2-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int)
 z=np.zeros(len(u))
 for a in (0,1):
  for b in (0,1):
   w=(1-abs(u-i-a))*(1-abs(v-j-b))
   for x,y in np.unique(np.array([(i+a)//500,(j+b)//500]).T,axis=0):
    m=((i+a)//500==x)&((j+b)//500==y)
    h=tiles[x,y][499-(j[m]+b)%500,(i[m]+a)%500]
    assert np.isfinite(h).all() and min(h)>-999
    z[m]+=h*w[m]
 return z
def extrema(y):
 return [find_peaks(s*y,prominence=10,distance=5)[0] for s in [1,-1]]
def main():
 tiles={}
 for r in get('swiss.csv'):
  p=directory/r['name'];assert sha(p)==r['sha256']
  x,y=map(int,p.name.split('_')[2].split('-'))
  with Image.open(p) as im:
   assert im.tag_v2[33550][:2]==(2.,2.) and im.tag_v2[33922][3:5]==(x*1000.,y*1000.+1000)
   assert 2056 in im.tag_v2[34735] and im.mode=='F' and im.size==(500,500)
   tiles[x,y]=np.array(im)
 audit=get(data/'逐线审计.csv');coords=np.load(data/'coords.npz')
 summary=[];seg=[];samples=[]
 for k in indices:
  r=audit[int(k)];xy=coords[k];assert r['地区']=='瑞士'
  p=grid(xy,20);ref=profile(p,tiles);l=dist(xy)[-1];step=l/(len(p)-1)
  profiles=np.load('profiles/'+k+'.npz')['20']
  result=[ref,smooth(ref,'tri',9),*[smooth(y,'tri',9) for y in profiles]]
  for i,(pt,*hs) in enumerate(zip(p,*result)):
   samples.append(dict(id=r['编号'],m=i*step,lon=pt[0],lat=pt[1],DTM=hs[0],DTM9=hs[1],JAXA9=hs[2],NASA9=hs[3]))
  for src,f in zip(['DTM','DTM9','JAXA9','NASA9'],result):
   up,dn=pair(f,variation(f));d=f-result[1];errors=[]
   for i in range(0,len(f)-1,50):
    a,b=pair(f[i:i+51],variation(f[i:i+51]));c,e=pair(result[1][i:i+51],variation(result[1][i:i+51]))
    errors.append(max(abs(a-c),abs(b-e)))
    seg.append(dict(id=r['编号'],source=src,start_m=step*i,end_m=step*min(i+50,len(f)-1),up=a,down=b,DTM9_up=c,DTM9_down=e))
   peaks=[min(abs(ys-j))*step if len(ys) else np.inf for xs,ys in zip(extrema(result[1]),extrema(f)) for j in xs]
   summary.append(dict(id=r['编号'],source=src,km=l/1000,official_up=r['官方爬升米'],official_down=r['官方下降米'],up=up,down=dn,median_offset_m=np.median(d),centered_MAE=abs(d-np.median(d)).mean(),segment_worst_MAE=np.mean(errors),segment_worst_max=max(errors),peaks=len(peaks),within60m=sum(x<=60 for x in peaks)))
   print(k,src,round(up,1),round(dn,1),round(np.mean(errors),1),sum(x<=60 for x in peaks),len(peaks))
 write('swiss_check.csv',summary);write('swiss_sections.csv',seg);write('swiss_profiles.csv',samples)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-01/timing.py

原文 SHA-256 ab04ea96ad9aa1ced6ebdac9a11c803f1ad2f68675e85b7db400ce9e54ee8f21

~~~~~python
from sample import *
import sample
from algo import pair,smooth,variation
from lxml import etree as ET
from scipy.spatial import cKDTree
def globe(a):
 lon,lat=np.radians(a.T)
 return 6371000*np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
def mapping():
 rows=[r for r in load(root/'index.json') if r['范围']=='计时地图']
 zones={(int(r['经度']),int(r['纬度'])) for r in get(data/'瓦片状态.csv')}
 need=Counter();a=[];pts={}
 for i,r in enumerate(rows):
  p=root/r['文件'];assert sha(p)==r['sha256'] and not r['官方累计下降米']
  tree=ET.parse(str(p),ET.XMLParser(resolve_entities=False,no_network=True))
  seg=tree.findall('.//{*}trkseg');assert len(seg)==1
  xy=np.array([(float(z.get('lon')),float(z.get('lat'))) for z in seg[0] if z.tag.endswith('trkpt')])
  d=dist(xy);km=d[-1]/1000
  assert len(xy)==r['点数']
  dev=abs(km/r['公布公里']-1);maxstep=max(np.diff(d))
  q=grid(xy,20)
  tiles=set()
  for dx,dy in [(-.0003,-.00015),(.0003,.00015),(.0003,-.00015),(-.0003,.00015)]:
   tiles.update(map(tuple,np.unique(np.floor(q+[dx,dy]).astype(int),axis=0)))
  ok=dev<=.03 and maxstep<=500 and r['累计爬升米']>0
  if ok:need.update(tiles-zones)
  a.append(dict(id=r['编号'],index=i,event=r['赛事'],year=r['年份'],region=r['国家或地区'],km=km,km_diff=dev,maxstep=maxstep,timing_up=r['官方累计爬升米'],card_up=r.get('计时赛事卡爬升米',''),eligible=int(ok),missing=' '.join(f'{x},{y}' for x,y in sorted(tiles-zones)),source=r['数据出处']))
  pts[str(i)]=q
 write('timing_inventory.csv',a);np.savez('timing_points.npz',**pts)
 print(len(rows),sum(r['eligible'] for r in a),sum(r['eligible'] and not r['missing'] for r in a),len(need));print(need.most_common(10))
def run():
 sample.manifest={(int(r['grid'])-3600,int(r['经度']),int(r['纬度'])):r for r in get(data/'瓦片状态.csv')}
 main=get('split.csv');co=np.load(data/'coords.npz')
 records=get('timing_inventory.csv');xy=np.load('timing_points.npz')
 refs=[];trees=[];lo=[];hi=[];events=[];labels=[]
 def add(p,idx,event):
  refs.append(p);trees.append(cKDTree(p));lo.append(p.min(0)-50);hi.append(p.max(0)+50);events.append(event.casefold().replace(' ',''));labels.append(idx)
 for r in main:add(globe(co['f'+r['index']]),r['id'],r['event'])
 log=[]
 for r in records:
  if r['eligible']!='1':continue
  q=xy[r['index']];a=globe(q[::2]);t=cKDTree(a)
  nearby=np.flatnonzero(np.all((np.array(lo)<=a.max(0))&(np.array(hi)>=a.min(0)),axis=1))
  overlaps=[(0.,-1)]
  for i in nearby:
   hit=t.query(refs[i],distance_upper_bound=50)[0] if len(refs[i])*50<=len(a)*40 else trees[i].query(a,distance_upper_bound=50)[0]
   overlaps.append((np.isfinite(hit).mean(),i))
  main_ov=max(o for o,j in overlaps if j<len(main));earlier=max([0]+[o for o,j in overlaps if j>=len(main)])
  check=r['event'].casefold().replace(' ','') in events[:len(main)]
  result=dict(**r,main_overlap=main_ov,prior_overlap=earlier,same_name=int(check),screened=int(not check and max(main_ov,earlier)<.4))
  add(a,r['id'],r['event'])
  log.append(result)
 write('map_overlap.csv',log)
def totals():
 import aux_fetch as fetch
 sample.manifest={(int(r['grid'])-3600,int(r['经度']),int(r['纬度'])):r for r in get(data/'瓦片状态.csv')}
 records=get('map_overlap.csv');xy=np.load('timing_points.npz');log=[]
 for f in (fetch.work/'下载记录').glob('*.json'):
  s,_,x,y=f.name.split('.')[0].split('_');p=fetch.out[int(s)]/f.name[2:-5]
  if p.exists():
   meta=load(f);assert sha(p)==meta['sha256'];sample.manifest[int(s),int(x),int(y)]={'文件':str(p),'nodata':meta['nodata']}
 old={r['id']:r for r in get('timing_plus.csv')} if P('timing_plus.csv').exists() else {}
 for result in records:
  r=result;q=xy[r['index']]
  if any((s,*map(int,t.split(','))) not in sample.manifest for t in r['missing'].split() for s in [0,1]):continue
  for s,name in enumerate(['JAXA','NASADEM']):
   if r['id'] in old:
    for k in (name,name+'_delta'):result[k]=old[r['id']][k]
    continue
   y=sample.sample(q,s);assert np.isfinite(y).all()
   up=pair(y,variation(smooth(y,'tri',9)))[0]
   result[name]=up;result[name+'_delta']=up-float(r['timing_up'])
  log.append(result)
 write('timing_plus.csv',log)
 print(len(log),sum(int(r['screened']) for r in log))
if __name__=='__main__':
 if 'totals' in sys.argv:totals()
 elif 'run' in sys.argv:run()
 else:mapping()
~~~~~

## 早期/离线验证-01/variants.py

原文 SHA-256 b10bac9dc7e04e78778afed1d82fd18abf1045ad8b9dc3797f08a68e326c04a0

~~~~~python
from sample import *
import sample as dem
from scipy.spatial import cKDTree
def simplify(a,eps):
 # Iterative Douglas-Peucker in a local equirectangular frame
 ix={0,len(a)-1};stack=[(0,len(a)-1)]
 while stack:
  i,j=stack.pop()
  if j<=i+1:continue
  d=a[j]-a[i];l=d@d
  v=a[i+1:j]-a[i];r=v-np.clip(v@d/max(l,1e-18),0,1)[:,None]*d
  sq=r[:,0]**2+r[:,1]**2;k=sq.argmax()
  if sq[k]>eps**2:
   m=i+k+1;ix.add(m);stack.extend([(i,m),(m,j)])
 return sorted(ix)
if __name__=='__main__':
 dem.manifest={(int(r['grid'])-3600,int(r['经度']),int(r['纬度'])):r for r in get(data/'瓦片状态.csv')}
 coords=np.load(data/'coords.npz');log=[];P('extra').mkdir(exist_ok=True)
 for r in get('split.csv'):
  k=r['index'];xy=coords[k];p=grid(xy,20);scale=np.array([math.cos(math.radians(p[:,1].mean())),1])*111195
  tangent=np.gradient(p,axis=0)*scale
  norm=np.column_stack([-tangent[:,1],tangent[:,0]])/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1e-9)/scale
  q={'wave':p+norm*(3*np.sin(dist(p)*2*np.pi/300))[:,None]}
  for h in [3,10]:q['simplify'+str(h)]=xy[simplify((xy-xy[0])*scale,h)]
  vals={};orig=dist(xy)[-1];a=grid(xy,5)*scale
  for name,v in {**q,**{'density'+str(h):grid(xy,h) for h in [10,20,50,100]}}.items():
   b=grid(v,5)*scale
   dev=max(cKDTree(b).query(a)[0].max(),cKDTree(a).query(b)[0].max())
   log.append(dict(id=r['id'],case=name,distance_change_m=dist(v)[-1]-orig,sampled_hausdorff_m=dev))
   if name in q:
    t=v if name=='wave' else grid(v,20)
    vals[name]=np.vstack([sample(t,s) for s in range(2)])
    assert np.isfinite(vals[name]).all(),(k,name)
  np.savez('extra/'+k+'.npz',**vals)
  if len(log)%700==0:print(len(log),flush=True)
 write('geometry_changes.csv',log)
~~~~~

## 早期/离线验证-01/verify_scores.py

原文 SHA-256 d8bf85d7b67f025f8d225e44e44344d182c92b864c7176d33d392a6cbf8f36b7

~~~~~python
"""Re-score the frozen predictions in memory, never overwrite the archive."""
from base import *
import evaluate
def checkcsv(path,items):
 old=get(folder/path)
 assert len(old)==len(items),path
 for r,q in zip(old,items):
  for k,v in q.items():
   if r[k]!=str(v):
    assert np.isclose(float(r[k]),float(v),atol=1.e-7,rtol=1.e-9),(path,k,r[k],v)
 print(path,len(items),'rows OK')
def checkjson(path,item):
 assert load(folder/path)==item
 print(path,'OK')
if __name__=='__main__':
 assert P.cwd()==folder
 evaluate.write=checkcsv;evaluate.dump=checkjson
 evaluate.main()
 for r in get('profiles.csv'):assert not r['missing'] and sha(folder/r['file'])==r['sha256']
 a=get('timing_plus.csv')
 assert len(a)==1036 and len({r['id'] for r in a})==1036
 assert all(abs(float(r[k])-float(r['timing_up'])-float(r[k+'_delta']))<1.e-6 for r in a for k in ['JAXA','NASADEM'])
 for p in (folder/'timing_tiles'/'下载记录').glob('*.json'):
  tile=p.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][int(p.name[0])]/p.name[2:-5]
  assert sha(tile)==load(p)['sha256']
 print('Profiles, auxiliary coverage and timing map arithmetic OK')
~~~~~

## 早期/离线验证-01/viewer.py

原文 SHA-256 1d359b521f481315dfbebe3fe876d44ea21bb6e0e457d849129b8916e37bc6db

~~~~~python
from base import *
from html import escape
def build():
 records={}
 info={r['id']:r for r in get('split.csv')}
 for r in get('details.csv'):
  if r['method']!='fixed':continue
  p=info[r['id']];k=r['id']
  if k not in records:records[k]=[r['part'],r['event'],r['region'],p['platform'],r['km'],r['ref_up'],r['ref_down'],k]
  records[k].extend(round(float(r[n]),4) for n in ('up','down','L','worst_m'))
 assert all(len(r)==16 for r in records.values())
 curves=defaultdict(list)
 for r in get('swiss_profiles.csv'):curves[r['id']].append([round(float(r[k]),2) for k in ('m','DTM9','JAXA9','NASA9','DTM')])
 choices=''.join('<option value="'+escape(k)+'">'+escape(info[k]['event'])+' · '+info[k]['km']+' km</option>' for k in curves)
 h="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>累计升降 · 离线复核</title>
 <style>body{max-width:1110px;margin:auto;padding:3vw;font:15px/1.65 system-ui,'Microsoft YaHei',sans-serif;color:#142b42;background:#f5f7f8}
 h1,h2{margin:6px 0 8px;letter-spacing:.02em}header{color:#08726e;font-weight:bold;letter-spacing:.14em}article{margin:24px 0;padding:22px;background:white;border-radius:12px;border:1px solid #dde5e9}p{margin:4px 0 12px;color:#425869}select,input{max-width:100%;margin:4px 4px 4px 0;background:white;color:#142b42;border:1px solid #9fb0bf;border-radius:5px;padding:8px;font:inherit}#stats{padding:12px 0;font-weight:600}canvas{width:100%;height:280px;display:block}table{border-spacing:0;white-space:nowrap;text-align:right;width:100%;font-variant-numeric:tabular-nums}th,td{padding:9px;border-bottom:1px solid #e2ebee}th{position:sticky;top:0;background:#eef4f5}td:first-child,th:first-child{text-align:left}small{display:block;color:#52677b}em{font-style:normal;color:#08726e;font-weight:bold}.bad{color:#a54218}.tag{background:#eaf5f3;border-radius:5px;padding:5px 9px;display:inline-block;margin-right:6px}#point{min-height:30px;font-variant-numeric:tabular-nums}#pane{overflow:auto;max-height:485px}a{color:#116694}</style>
 <header>高程研究　/　01　　离线数据</header><h1>累计爬升与下降</h1><p>两套独立 DEM，约 20 米等距采样，9 点三角窗。按官方公布值核对，两项都在 3% 容差内才通过，容差最低 10 米、最高 100 米。</p>
 <article><h2>逐线对照</h2>
 <select id="part" aria-label="分组"><option>常规</option><option>挑战</option><option>验证</option></select>
 <select id="platform" aria-label="发布平台"><option value="">全部平台</option><option>UTMB</option><option>TDT</option></select>
 <input id="q" placeholder="搜索赛事、地区或编号" aria-label="搜索"><div id="stats"></div>
 <p>按两源中最大的单项绝对误差排序。数值为爬升 / 下降，单位米，显示值四舍五入。达标按未取整值计算。</p>
 <div id="pane"><table><thead><tr><th>赛事与路线</th><th>公里</th><th>官方</th><th>JAXA</th><th>NASADEM</th><th>最大偏差</th></tr></thead><tbody id="rows"></tbody></table></div></article>
 <article><h2>瑞士地形剖面对照</h2><p>开发集的 5 条线路。以瑞士联邦测绘局 swissALTI3D 2 米地形栅格为外部参考，使用同一批经纬度。地形栅格无法确认桥面或隧道内的真实通行高度。</p>
 <select id="pick" aria-label="瑞士路线">OPTIONS</select><label><input type="checkbox" id="raw">显示地形原始采样</label>
 <canvas id="plot" aria-label="横轴里程，纵轴高程"></canvas><div id="point"></div><small>沿图移动查看高度。各源采用各自的垂直基准，未消除常量偏差。参考数据 © swisstopo。</small></article>
 <p>常规组和挑战组的地区、赛事平台构成不同。表内为路线计数，家族等权结果和不确定性见同目录研究报告。</p>
 <script>const records=RECORDS,curves=CURVES,el=id=>document.getElementById(id);
 function update(){const q=el('q').value.toLowerCase(),platform=el('platform').value;
 let rs=records.filter(r=>r[0]===el('part').value&&(!platform||r[3]===platform)&&[r[1],r[2],r[7]].join(' ').toLowerCase().includes(q)).sort((a,b)=>Math.max(b[11],b[15])-Math.max(a[11],a[15]));
 el('stats').textContent=rs.length+' 条路线　　JAXA 达标 '+rs.filter(r=>r[10]<=1).length+' 条　　NASADEM 达标 '+rs.filter(r=>r[14]<=1).length+' 条';
 const tb=el('rows');tb.replaceChildren();for(let r of rs){let tr=tb.insertRow(),first=tr.insertCell();first.textContent=r[1]+' · '+r[2];let id=document.createElement('small');id.textContent=r[7];first.append(id);tr.insertCell().textContent=r[4];
 for(let i of [5,8,12]){let td=tr.insertCell();td.textContent=Math.round(r[i])+' / '+Math.round(r[i+1]);if(i!==5){td.className=r[i+2]<=1?'':'bad';td.textContent+=(r[i+2]<=1?' ✓':' ×')}}tr.insertCell().textContent=Math.round(Math.max(r[11],r[15]))}}
 for(const id of ['q','part','platform'])el(id).oninput=update;update();
 const canvas=el('plot'),colors=['','#162c48','#0b9183','#cc6126','#9ba6b1'],names=['','瑞士地形','JAXA','NASADEM','地形原始采样'];
 function paint(mouse){const d=curves[el('pick').value],w=canvas.clientWidth,h=canvas.clientHeight,k=devicePixelRatio;canvas.width=w*k;canvas.height=h*k;const c=canvas.getContext('2d');c.scale(k,k);let lo=Math.floor(Math.min(...d.flatMap(r=>r.slice(1)))/20)*20,hi=Math.ceil(Math.max(...d.flatMap(r=>r.slice(1)))/20)*20;const x=i=>54+(w-72)*i/(d.length-1),y=z=>h-32-(z-lo)/(hi-lo)*(h-57);
 c.font='12px system-ui';for(let i=0;i<=4;i++){let z=lo+i*(hi-lo)/4;c.fillStyle='#52677b';c.fillText(Math.round(z)+' m',0,y(z)+4);c.fillStyle='#e2ebee';c.fillRect(52,y(z),w-68,1);c.fillStyle='#52677b';c.fillText((d[d.length-1][0]*i/4000).toFixed(1),x((d.length-1)*i/4)-12,h-10)}
 let cols=el('raw').checked?[4,1,2,3]:[1,2,3];for(let j of cols){c.strokeStyle=colors[j];c.lineWidth=j==4?1:2;c.beginPath();d.forEach((r,i)=>c.lineTo(x(i),y(r[j])));c.stroke()}
 let i=mouse===undefined?Math.floor(d.length/2):Math.min(d.length-1,Math.max(0,Math.round((mouse-54)/(w-72)*(d.length-1))));c.fillStyle='#8193a6';c.fillRect(x(i),18,1,h-45);el('point').textContent=(d[i][0]/1000).toFixed(2)+' km　';
 for(let j of cols){let t=document.createElement('span');t.textContent=names[j]+' '+d[i][j].toFixed(1)+' m　';t.style.color=colors[j];el('point').append(t)}}
 el('pick').onchange=el('raw').onchange=window.onresize=()=>paint();canvas.onpointermove=e=>paint(e.offsetX);paint()</script></html>"""
 def encode(d):return json.dumps(d,ensure_ascii=False).replace('<',r'\u003c')
 P('逐线对照.html').write_text(h.replace('OPTIONS',choices).replace('RECORDS',encode(list(records.values()))).replace('CURVES',encode(curves)),encoding='utf8')
if __name__=='__main__':build()
~~~~~

## 早期/离线验证-02/alps.py

原文 SHA-256 e6dd8577421cdedeecb8ba38a428b207cd0dda7674c2c37b81d2ce668b31f91d

~~~~~python
from common import *
import swiss as sw
from concurrent.futures import ThreadPoolExecutor
sw.directory=P('alti2')
def tracks():
 co=np.load(data/'coords.npz');tim=np.load(old/'timing_points.npz')
 return {**{k:co[k] for k in ['75','77','78','249','250','252']},**{'L'+k:tim[k] for k in ['283','284','285','286','287','288','289']}}
def main():
 sw.directory.mkdir(exist_ok=True)
 routes=tracks()
 prior={r['name'].split('_')[2]:r for r in get(old/'swiss.csv')}
 need=set();ref={}
 for key,p in routes.items():
  need.update(f'{x}-{y}' for x,y in sw.cells(p))
 # Query only occupied geographic blocks.
 tiles={}
 for k,v in routes.items():
  for p in v[::10]:
   t=tuple(np.floor(p*[10,13]).astype(int))
   tiles.setdefault(t,[]);tiles[t].append(p)
 def catalog(t):
  x,y=t
  a=np.array([[x/10-.001,y/13-.001],[(x+1)/10+.001,(y+1)/13+.001]])
  return sw.inventory(a,'b%d-%d'%t)
 with ThreadPoolExecutor(3) as ex:
  for catalog0 in ex.map(catalog,tiles):
   for n,u in sorted(catalog0):
    t=n.split('_')[2]
    if t not in ref or n>ref[t][0]:ref[t]=(n,u)
 missing=need-prior.keys()-ref.keys()
 print('unique cells',len(need),'catalog gaps',len(missing),flush=True)
 for t in sorted(missing):
  x,y=map(int,t.split('-'));p=np.array([7.5,46.5])
  for _ in range(6):p+=([x*1000+500,y*1000+500]-sw.lv(p[None])[0])/[77000,111000]
  for n,u in sorted(sw.inventory(p[None],t)):
   if n.split('_')[2]==t:ref[t]=(n,u)
 todo=[ref[t] for t in sorted(need-prior.keys())]
 with ThreadPoolExecutor(5) as ex:
  log=[]
  for item in ex.map(sw.pull,todo):
   log.append(item)
   if len(log)%40==0:print('downloaded',len(log),flush=True)
 write('swiss_extra.csv',log);print('done',len(log))
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-02/batch.py

原文 SHA-256 727f4cb79bf5c42d71d4f82adfaf2c26821eadd138a06cd4992e4f995dd56de2

~~~~~python
from joint import *
from seal import verify
from concurrent.futures import ProcessPoolExecutor
def task(k):
 files=[np.load(old/d/(k+'.npz')) for d in ['profiles','extra']]
 profiles={c:q[c] for q in files for c in q if c=='20' or c.startswith(('phase','shift','density','wave','simplify'))}
 assert len(profiles)==17
 out=[];keys=None;conf=load('models.json')
 for u,a in profiles.items():
  part=[]
  for s,name in enumerate(sources):
   vals=process(a[s],a[1-s],name,conf);keys=list(vals)
   part.append([pair(y,variation(y)) for y in vals.values()])
  out.append(part)
 return list(profiles),keys,np.array(out)
def main():
 verify();pred=[]
 with ProcessPoolExecutor(6) as ex:
  for i,(c,k,z) in enumerate(ex.map(task,ids)):
   pred.append(z)
   if i%100==99:print(i+1,flush=True)
 np.savez('all_predictions.npz',case=c,method=k,pred=pred,idx=ids)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-02/certify.py

原文 SHA-256 6010189897fb1b457b54af6305371f8aa0ed567b6466ae5fba92151c065d01b3

~~~~~python
from common import *
from seal import verify
from joint import process,sections,target,grade
from compare_gpx import compare
from poly import coords,poly,compare as shape
def audit(raw=True):
 verify()
 for f,digest in load('manifest.json').items():
  p=here/f;assert p.is_relative_to(here) and p.resolve()==p and sha(p)==digest,f
 assert len(get('regions.csv'))==46
 for r in get('france.csv')+get('coast.csv'):assert sha(r['path'])==r['sha256']
 for r in get('swiss_extra.csv'):assert sha(here/'alti2'/r['name'])==r['sha256']
 for f in (here/'tiles'/'下载记录').glob('*.json'):
  p=here/'tiles'/['aw3d30-v3.2','nasadem-hgt-v001'][int(f.name[0])]/f.name[2:-5]
  assert sha(p)==load(f)['sha256']
 scores=get('terrain_scores.csv');conf=load('models.json');q=np.load('terrain.npz')
 computed={}
 for r in get('regions.csv'):
  k=r['key'];a=q[k]
  for i,s in enumerate(sources):
   for m,pos in process(a[i],a[1-i],s,conf).items():
    for span in [40,80,160]:
     computed[k,s,m,span]=grade(sections(pos)[0],target(q[k+'_ref'],span))
 for r in scores:
  assert abs(float(r['score'])-computed[r['key'],r['source'],r['method'],int(r['span'])])<1e-7
 print('terrain',len(scores),'checks passed')
 assert len(scores)==len(computed)==1656
 for f,digest in load('new_hashes.json').items():assert sha(f)==digest
 proof=load('official_evidence.json');res=get('new_scores.csv');newcoords=np.load('new_coords.npz')
 for r in get('new_index.csv'):
  k=r['id'];p=root/r['file'] if raw else here/'leads'/(r['origin']+'.gpx')
  assert sha(p)==r['hash']
  a=coords(p);assert np.array_equal(a[:,::-1],newcoords[k])
  t=proof[k]['track'];assert proof[k]['gpxUrl']==r['download'] and proof[k]['link']==r['source']
  assert float(r['official_up'])==t['gainElevation'] and float(r['official_down'])==t['lossElevation']
  assert shape(a,poly(t['polyline']))==[float(r['p50']),float(r['p95'])]
  pred=compare(p)
  assert len(pred['results'])==12
  for u in res:
   if u['id']!=k:continue
   calc=pred['results'][u['source']+'/'+u['method']]
   assert max(abs(calc[j+'_m']-float(u[j])) for j in ['up','down'])<.05,(k,u['method'])
 print('new GPX',len(res),'predictions checked')
 assert len(res)==108 and len(get('new_index.csv'))==9
 a=np.load('all_predictions.npz');v=a['pred'];v0=np.load(old/'pack.npz')
 assert v.shape==(548,17,2,6,2) and np.isfinite(v).all()
 for i,n in enumerate(a['case']):
  assert np.allclose(v[:,i,:,0],v0['pred'][:,list(v0['cases']).index(n),:,list(v0['keys']).index('tri/9')],atol=1e-5,rtol=0)
 assert np.max(abs(np.diff(v,axis=-1)-np.diff(v[:,:,:,:1],axis=-1)))<1e-5
 print('548 routes, 17 conditions, 2 sources, 6 methods, all endpoints OK')
if __name__=='__main__':
 if not __debug__:sys.exit('Run without -O')
 audit('stage' not in sys.argv)
~~~~~

## 早期/离线验证-02/coast.py

原文 SHA-256 5ccbce52a89a0f4119880b8d6d2006084a1d6d5f28503e042c947da8e3ada8ac

~~~~~python
from france import *
from joint import process,sections,target,grade
from seal import verify
k='utmb_2026_montsaintmichel_tdm'
def main(fetch):
 verify();xy=np.load('new_coords.npz')[k];p=points(xy)
 if fetch:
  with ThreadPoolExecutor(3) as ex:
   log=list(ex.map(task,[('tdm',i,p[i:i+190]) for i in range(0,len(p),190)]))
  assert all(log);write('coast.csv',log)
 a=[]
 for r in get('coast.csv'):
  assert sha(r['path'])==r['sha256']
  for t in load(r['path'])['elevations']:
   assert np.max(abs(p[len(a)]-[t['lon'],t['lat']]))<1.e-6 and t['measures'][0]['source_name']=='RGE Alti IGN'
   a.append(t['z'])
 print('coast',len(a),min(a),max(a),max(abs(np.diff(a))))
 if min(a)<-50 or max(abs(np.diff(a)))>30:return
 if fetch:return
 y=np.array(a);e=np.load('external.npz')[k];conf=load('models.json')
 log=[]
 for j,src in enumerate(sources):
  for key,z in process(e[j],e[1-j],src,conf).items():
   v=sections(z)[0]
   for span in [40,80,160]:
    t=target(y,span);log.append(dict(source=src,method=key,span=span,score=grade(v,t),ref_up=t[:,0].sum(),up=v[:,0].sum(),ref_down=t[:,1].sum(),down=v[:,1].sum()))
 write('coast_scores.csv',log)
if __name__=='__main__':main('download' in sys.argv)
~~~~~

## 早期/离线验证-02/coastal_sections.py

原文 SHA-256 5e90da91efa0105bb08c22245fdacae6cd4960281e13377dcbe41a570ff5eb32

~~~~~python
from coast import *
from algo import smooth
def diagnostic():
 y=np.asarray([t['z'] for r in get('coast.csv') for t in load(r['path'])['elevations']])
 p=points(np.load('new_coords.npz')[k])
 assert len(p)==len(y)
 write('coast_invalid.csv',[dict(index=i,lon=p[i,0],lat=p[i,1],height=y[i]) for i in range(len(y)) if y[i]<-50])
 raw=np.load('external.npz')[k];conf=load('models.json');log=[];scores=[]
 for j,src0 in enumerate(sources):
  for key,z in process(raw[j],raw[1-j],src0,conf).items():
   v=sections(z)[0];errors=[];bias=[]
   for h,start in enumerate(range(0,len(y)-50,50)):
    c=max(start-4,0);a=y[c:start+55]
    valid=bool(a.min()>=-50 and max(abs(np.diff(a)))<=30)
    row=dict(block=h,start_m=start*10,source=src0,method=key,valid=int(valid))
    if valid:
     t=sections(smooth(a,'tri',9)[start-c:start-c+51],2)[0,0]
     row.update(up=v[h,0],down=v[h,1],ref_up=t[0],ref_down=t[1],worst=max(abs(v[h]-t)))
     errors.append(row['worst']);bias.append(v[h,0]-t[0])
    log.append(row)
   scores.append(dict(source=src0,method=key,n=len(errors),mae=np.mean(errors),p90=np.percentile(errors,90),bias_up=np.mean(bias)))
 write('coastal_segments.csv',log);write('coastal_summary.csv',scores)
if __name__=='__main__':diagnostic()
~~~~~

## 早期/离线验证-02/common.py

原文 SHA-256 387ff88f3327835650f86ea555698170b5c36176d5d1d08957fe36e087791c42

~~~~~python
from pathlib import Path as P
import os,sys
here=P(__file__).resolve().parent
root=here.parents[1] if (here.parents[1]/'index.json').is_file() else P(os.environ['TRACKS_DIR'])
old=root/'高程研究'/'离线验证-01'
sys.path.insert(0,str(old))
from base import *
from sample import grid,dist
os.chdir(here)
assert old.is_dir() and here.resolve()==here
rows=get(old/'split.csv');ids=[r['index'] for r in rows]
sources=['JAXA','NASADEM']
def pools():
 a=get(data/'逐线审计.csv')
 return {r['编号']:r for r in a if r['状态']=='双源初筛通过' and r['范围']=='主表'}
~~~~~

## 早期/离线验证-02/compare_gpx.py

原文 SHA-256 6ac1f63e6f63614e6293c25b36535a967b52d8d2e1aae7e0049683b554e1008f

~~~~~python
"""Research comparison for complete local coverage. No web requests or file writes."""
from prepare import setup,predict,sample,grid,dist
from common import *
from joint import process,pair,variation
from seal import verify
import argparse
def compare(path):
 setup()
 ar=predict.segments(path);params=load('models.json')
 if sha('models.json')!=load('lock.json')['hashes']['models.json']:raise ValueError('模型文件校验失败')
 res={};fail={}
 for i,seg in enumerate(ar):
  pts=grid(seg,20);v=[]
  for s,key in enumerate(sources):
   try:
    y=sample.sample(pts,s)
    if not np.isfinite(y).all():raise ValueError('NoData')
    v.append(y)
   except (ValueError,OSError) as err:
    fail[key]=str(err);v.append(None)
  for s,key in enumerate(sources):
   if v[s] is None:continue
   for m,y in process(v[s],v[1-s],key,params).items():
    out=res.setdefault(key+'/'+m,[])
    u,d=pair(y,variation(y))
    out.append(dict(segment=i+1,km=dist(seg)[-1]/1000,up_m=u,down_m=d))
 a={k:dict(up_m=sum(r['up_m'] for r in x),down_m=sum(r['down_m'] for r in x),segments=x) for k,x in res.items() if len(x)==len(ar)}
 return dict(file=path.name,coverage_errors=fail,results=a)
if __name__=='__main__':
 cli=argparse.ArgumentParser();cli.add_argument('file',type=P)
 try:r=compare(cli.parse_args().file)
 except Exception as e:sys.exit(str(e))
 print(json.dumps(r,ensure_ascii=False,indent=1))
 sys.exit(0 if r['results'] else 1)
~~~~~

## 早期/离线验证-02/diffuse.py

原文 SHA-256 25ed42f4067c247ee744f296a1a672158c878933dc4f274fa5dd9093dc7add17

~~~~~python
from common import *
from scipy.ndimage import gaussian_filter1d
from algo import smooth,variation,pair
def features(y):
 # 120 m Gaussian neighbourhood, symmetric under reversal.
 def energy(v):
  a=abs(np.diff(v))
  return gaussian_filter1d(np.r_[a[0],.5*(a[1:]+a[:-1]),a[-1]],6,mode='reflect')
 e=energy(y);m=energy(smooth(y,'tri',5))
 slope=np.clip(np.log((m+.3)/2.3),-2,2)
 noise=np.clip(np.log((e+.2)/(m+.2))-.25,-.5,1.25)*2
 return slope,noise
def rates(y,params):
 a,b,c=np.asarray(params,dtype=float).T
 g,r=features(y)
 # Diffusion budget = exp(log scale), up to 7.84 per vertex.
 return np.clip(a[:,None]*np.exp(b[:,None]*g+c[:,None]*r)/16,0,.49)
def paths(y,params):
 y=np.asarray(y,dtype=float)
 if len(y)<2 or not np.isfinite(y).all():raise ValueError('missing or short profile')
 q=rates(y,params)[:,1:-1]
 z=np.tile(y,(len(q),1))
 for _ in range(16):
  z[:,1:-1]+=q*((z[:,:-2]-z[:,1:-1])+(z[:,2:]-z[:,1:-1]))
 assert np.all(np.sum(abs(np.diff(z,axis=1)),axis=1)<=variation(y)+1.e-6)
 return z
def sections(z,step=1):
 # For a 10 m reference, step=2, so boundaries align with 20 m DEM samples.
 y=np.atleast_2d(z);d=np.diff(y,axis=-1)
 idx=np.arange(0,d.shape[-1],25*step)
 return np.stack([np.add.reduceat(np.maximum(d,0),idx,axis=-1),np.add.reduceat(np.maximum(-d,0),idx,axis=-1)],axis=-1)
def target(y,span=80):
 return sections(smooth(y,'tri',1+span//10),2)[0]
def grade(s,t):
 # Mean worst-axis error per 500 m plus a distance-scaled whole-route term.
 a=abs(s-t).max(-1).mean(-1)
 b=abs(s.sum(-2)-t.sum(-2)).max(-1)/len(t)
 return a+.35*b
def params():
 return [(a,b,c) for a in [.125,.25,.375,.5,.75,1.,1.5,2.,3.,4.,6.,7.5] for b in [0,-.5,-1.,-1.5,.5,1.] for c in [0,.5,1.,1.5,-.5,-1.]]
def run(y,cfg):
 return dict(tri9=smooth(y,'tri',9),tri5=smooth(y,'tri',5),**dict(zip(['fixed','local'],paths(y,[cfg['fixed'],cfg['local']]))))
def test(par):
 rng=np.random.default_rng(14)
 a=np.arange(0.,70.)
 for y in [a,np.full(110,-10.),np.cumsum(rng.random(100)*7),np.repeat([-9.,0.,45.],33),np.array([1.,2.]),rng.normal(1,3,151),np.linspace(10,-70,100)]:
  z=paths(y,par)
  assert np.allclose(z[:,::-1],paths(y[::-1],par),atol=1e-8)
  assert np.all(z[:,[0,-1]]==y[[0,-1]]) and z.max()<=y.max()+1.e-6 and z.min()>=y.min()-1.e-6
  if np.all(np.diff(y)>=0):assert np.min(np.diff(z,axis=1))>=-1.e-8
 try:paths([0,np.nan,7],par)
 except ValueError:return
 raise ValueError
def train():
 par=params();test(par)
 ar=np.load('terrain.npz');conf={};log=[];res=[]
 for s,name in enumerate(sources):
  sets={}
  for tag in ['fit','valid']:
   values=[]
   for r in get('regions.csv'):
    if r['role']!=tag:continue
    k=r['key'];y=ar[k][s];t=target(ar[k+'_ref'])
    z=paths(y,par);v=grade(sections(z),t)
    values.append(v)
    for n,score in zip([9,5],[grade(sections(smooth(y,'tri',n)),t)[0] for n in [9,5]]):
     res.append(dict(source=name,role=tag,key=k,method='tri'+str(n),score=score))
   sets[tag]=np.array(values)
  fit=sets['fit'].mean(0);valid=sets['valid'].mean(0)
  fixed=np.where([b==0 and c==0 for a,b,c in par])[0];adaptive=np.setdiff1d(np.arange(len(par)),fixed)
  # Family-equal training criterion with coefficient penalty. No use of validation to tune coefficients.
  reg=fit+.025*np.array([b*b+c*c for a,b,c in par])
  j=fixed[fit[fixed].argmin()];i=adaptive[reg[adaptive].argmin()]
  conf[name]=dict(fixed=par[j],local=par[i],valid_improvement=float(1-valid[i]/valid[j]))
  print(name,par[j],par[i],fit[j],fit[i],valid[j],valid[i],flush=True)
  for a,(v,f,n) in enumerate(par):
   log.append(dict(source=name,scale=v,slope=f,roughness=n,fit=fit[a],validation=valid[a],selected='fixed' if a==j else 'local' if a==i else ''))
  for tag in ('fit','valid'):
   for u,r in enumerate([r for r in get('regions.csv') if r['role']==tag]):
    for code,t in [('fixed',j),('local',i)]:res.append(dict(source=name,role=tag,key=r['key'],method=code,score=sets[tag][u,t]))
 write('sweep.csv',log);write('development.csv',res);dump('config.json',conf)
if __name__=='__main__':train()
~~~~~

## 早期/离线验证-02/fetch.py

原文 SHA-256 ee21d78769cd484264f8609b9b783f76999dbebc77c0b9cc4ec251e7f4fc1165

~~~~~python
from common import *
import aux_fetch as af
af.work=here/'tiles'
af.out=[af.work/'aw3d30-v3.2',af.work/'nasadem-hgt-v001']
if __name__=='__main__':
 af.init()
 jobs=[(s,x,y) for x,y in load('needs.json') for s in [0,1]]
 with af.cf.ThreadPoolExecutor(8) as ex:list(ex.map(af.task,jobs))
 assert all((af.out[s]/af.tile(x,y)).exists() for s,x,y in jobs)
~~~~~

## 早期/离线验证-02/france.py

原文 SHA-256 373ff81a21c5e51e7c067373d060ad9b999604d4d26b06b09353ce91fee3bc89

~~~~~python
from common import *
from concurrent.futures import ThreadPoolExecutor
import requests,threading
from datetime import datetime,timezone
url='https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json'
src=P('ign')
def choose():
 groups=defaultdict(list)
 for r in rows:
  if r['region']=='法国':groups[r['family']].append(r)
 return [min(g,key=lambda r:(abs(float(r['km'])-15),int(r['index']))) for g in groups.values()]
def points(xy):
 d=dist(xy);n=max(1,round(d[-1]/20))
 t=np.linspace(0,d[-1],2*n+1)
 return np.array([np.interp(t,d,z) for z in xy.T]).T
local=threading.local()
def task(arg):
 k,i,p=arg;name=src/(k+'_'+str(i)+'.json')
 make=lambda z:'|'.join('%.7f'%v for v in z)
 m=dict(lon=make(p[:,0]),lat=make(p[:,1]),resource='ign_rge_alti_wld',measures='true',zonly='false')
 if not name.exists():
  if not hasattr(local,'ss'):local.ss=requests.Session()
  for trial in range(4):
   try:
    time.sleep(.4)
    r=local.ss.get(url,params=m,timeout=40);r.raise_for_status()
    obj=r.json()
    assert len(obj['elevations'])==len(p)
    name.write_bytes(r.content);break
   except Exception as e:
    if trial==3:print('failed',name,type(e).__name__,flush=True);return None
    time.sleep(3+trial**2)
 return dict(index=k,start=i,n=len(p),path=name.as_posix(),source=url,product=m['resource'],utc=datetime.fromtimestamp(name.stat().st_mtime,timezone.utc).isoformat(),sha256=sha(name))
def main():
 co=np.load(data/'coords.npz')
 src.mkdir(exist_ok=True);jobs=[]
 for r in choose():
  k=r['index'];p=points(co[k]);jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print('requests',len(jobs),flush=True)
 with ThreadPoolExecutor(4) as ex:
  rec=[]
  for t in ex.map(task,jobs):
   if t:rec.append(t)
   if len(rec)%50==0:print(len(rec),flush=True)
 write('france.csv',rec);print('received',len(rec),len(jobs),flush=True)
 assert len(rec)==len(jobs)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-02/joint.py

原文 SHA-256 263e22fbf3abebc2f970afb12c5da624a86f16dc66728ae045991ff70544deb1

~~~~~python
from diffuse import *
def blend(a,b):
 # Centre the second profile on the endpoints of the first, using a linear ramp.
 if b is None:return a.copy()
 return a+.5*((b-a)-np.linspace(b[0]-a[0],b[-1]-a[-1],len(a)))
def local_both(a,b,params):
 # Limit smoothing where both grids support the same local slope.
 # For an isolated source, the caller falls back to single-source processing.
 y=blend(a,b)
 def power(p):
  u=np.diff(p)**2
  return gaussian_filter1d(np.r_[u[0],(u[:-1]+u[1:])*.5,u[-1]],5)
 mismatch=power(a-b)/(power(a)+power(b)+1.)-.5
 g,_=features(y)
 t,u,v=np.asarray(params).T
 q=np.clip(t[:,None]*np.exp(u[:,None]*g+v[:,None]*mismatch)/16,0,.49)[:,1:-1]
 z=np.tile(y,(len(q),1))
 for _ in range(16):
  z[:,1:-1]+=q*((z[:,:-2]-z[:,1:-1])+(z[:,2:]-z[:,1:-1]))
 assert np.all(abs(np.diff(z,axis=1)).sum(1)<=variation(y)+1e-6)
 return z
def process(a,b,s,conf):
 p=conf[s];result=run(a,p)
 if b is not None:
  result['joint_fixed'],result['joint_local']=local_both(a,b,[p['joint_fixed'],p['joint_local']])
 return result
def train_pair():
 config=load('config.json');q=np.load('terrain.npz');par=params();stats=[]
 for s,name in enumerate(sources):
  losses={}
  for tag in ['fit','valid']:
   ar=[]
   for r in get('regions.csv'):
    if r['role']!=tag:continue
    k=r['key'];a,b=q[k][[s,1-s]]
    u=local_both(a,b,par);t=target(q[k+'_ref'])
    ar.append(grade(sections(u),t))
   losses[tag]=np.mean(ar,axis=0)
  err=losses['fit'];dev=losses['valid']
  ix=np.array([b==0 and c==0 for a,b,c in par])
  pri=err+.025*np.array([b*b+c*c for a,b,c in par])
  j=int(np.argmin(err+(~ix)*1000));i=int(np.argmin(pri+ix*1000))
  config[name].update(joint_fixed=par[j],joint_local=par[i],joint_valid_improvement=float(1-dev[i]/dev[j]))
  print(name,par[j],par[i],err[j],err[i],dev[j],dev[i])
  for h,(a,b,c) in enumerate(par):stats.append(dict(source=name,scale=a,slope=b,disagreement=c,train=err[h],valid=dev[h]))
  zz=local_both(q[k][s],q[k][1-s],par)
  assert np.allclose(zz,local_both(q[k][s,::-1],q[k][1-s,::-1],par)[:,::-1])
  assert np.allclose(zz[:,[0,-1]],q[k][s,[0,-1]])
  assert np.allclose(zz,local_both(q[k][s],q[k][1-s]+200,par))
  assert list(process(q[k][s],None,name,config))==['tri9','tri5','fixed','local']
 dump('models.json',config);write('joint_sweep.csv',stats)
if __name__=='__main__':train_pair()
~~~~~

## 早期/离线验证-02/official.py

原文 SHA-256 0f05103a5684e8dbcae91119b5afed8efcdb99c39c7f5c29b12663169fdd8c52

~~~~~python
from joint import *
from seal import verify
def metrics(p,r,g):
 a=abs(p-r);L=(a/np.clip(r*.03,10,100)).max(-1)
 return dict(n=len(r),families=len(set(g)),passes=int((L<=1).sum()),family_pass=np.mean([np.mean(L[g==q]<=1) for q in sorted(set(g))]),mae=a.max(-1).mean(),p90=np.percentile(a.max(-1),90),bias=(p-r)[:,0].mean(),max=a.max())
def study():
 rule=verify();a=np.load('all_predictions.npz')
 assert list(a['idx'])==ids and a['case'][0]=='20'
 p=a['pred'];assert np.isfinite(p).all()
 oldp=np.load(old/'pack.npz')
 for t,k in enumerate(a['case']):
  assert np.allclose(p[:,t,:,[0,1],:].transpose(1,2,0,3),oldp['pred'][:,list(oldp['cases']).index(k)][:,:,[list(oldp['keys']).index(j) for j in ['tri/9','tri/5']]],atol=1e-5,rtol=0)
 g=np.array([r['family'] for r in rows]);role=np.array([r['part'] for r in rows]);db=pools()
 r=np.array([[float(db[row['id']][s]) for s in ('官方爬升米','官方下降米')] for row in rows])
 out=[];sensitivity=[]
 for tag in ['全部','训练','验证','常规','挑战','挑战高爬升','中国']:
  mask=np.ones(len(g),bool) if tag=='全部' else np.array([v['region']=='中国' for v in rows]) if tag=='中国' else (role=='挑战')&(r[:,0]>=3000) if tag=='挑战高爬升' else role==tag
  for s,src in enumerate(sources):
   for j,k in enumerate(a['method']):
    v=p[mask,:,s,j];t=v[:,0]
    res=metrics(t,r[mask],g[mask])
    out.append(dict(group=tag,source=src,method=k,**res))
    delta=abs(v-t[:,None]).max(-1)
    for name,keys,limit in [('phase',['phase1','phase2','phase3'],10),('location',['shift3','shift-3','wave'],30),('density',['density10','density20'],45),('stress',['shift5','shift-5','shift10','shift-10','simplify3','simplify10','density50','density100'],None)]:
     change=delta[:,[list(a['case']).index(u) for u in keys]].max(-1)
     sensitivity.append(dict(group=tag,source=src,method=k,case=name,p90=np.percentile(change,90),max=change.max(),limit=limit,pass_limit=int(np.percentile(change,90)<=limit) if limit else ''))
 write('official_summary.csv',out);write('stability.csv',sensitivity)
 dec=[];stats=get('terrain_summary.csv')
 for s in sources:
  def val(role,m,key):return float(next(r[key] for r in stats if r['source']==s and r['method']==m and r['role']==role and r['span']=='80'))
  for method in rule['challengers']:
   c=rule['control'][s];f=val('test',method,'improvement')>=.05 and val('test',method,'hi')<0
   h=val('alpine',method,'improvement')>=-.05
   tail=all(val(z,method,'section_p90')<=val(z,c,'section_p90')+2 for z in ['alpine','test'])
   peaks=all(val(z,method,'short_recall')>=val(z,c,'short_recall')-.05 for z in ['alpine','test'])
   stable=all(r['pass_limit']==1 for r in sensitivity if r['group'] in ['验证','常规','挑战'] and r['source']==s and r['method']==method and r['case']!='stress')
   dec.append(dict(source=s,method=method,control=c,improvement=int(f),alpine=int(h),tail=int(tail),short=int(peaks),stability=int(stable),passed=int(f and h and tail and peaks and stable)))
 write('decision.csv',dec)
def new():
 verify();co=np.load('external.npz');conf=load('models.json');log=[]
 for r in get('intake.csv'):
  h=co[r['id']]
  for s,src in enumerate(sources):
   for key,y in process(h[s],h[1-s],src,conf).items():
    u,d=pair(y,variation(y));log.append(dict(id=r['id'],source=src,method=key,up=u,down=d))
 write('new_predictions.csv',log)
 dump('new_hashes.json',{f:sha(f) for f in ['new_predictions.csv','external.npz','overlap.csv','official.py','lock.json']})
def reveal():
 verify()
 for k,v in load('new_hashes.json').items():assert sha(k)==v
 proof=load('official_evidence.json');out=[];a=get('intake.csv')
 for row in get('new_predictions.csv'):
  t=proof[row['id']]['track'];r=np.array([t['gainElevation'],t['lossElevation']])
  d=np.array([float(row['up']),float(row['down'])])-r;v=max(abs(d)/np.clip(r*.03,10,100))
  out.append(dict(**row,ref_up=r[0],ref_down=r[1],error_up=d[0],error_down=d[1],worst=max(abs(d)),L=v,passed=int(v<=1)))
 write('new_scores.csv',out)
 write('new_index.csv',[dict(**r,official_up=proof[r['id']]['track']['gainElevation'],official_down=proof[r['id']]['track']['lossElevation']) for r in a])
if __name__=='__main__':
 if 'forecast' in sys.argv:new()
 elif 'score' in sys.argv:reveal()
 else:study()
~~~~~

## 早期/离线验证-02/official_initial.py

原文 SHA-256 fcf9b501dc389abc7c6b238b62cc767057d7a306a76857f945632646aea8c292

~~~~~python
from joint import *
from seal import verify
def metrics(p,r,g):
 a=abs(p-r);L=(a/np.clip(r*.03,10,100)).max(-1)
 return dict(n=len(r),families=len(set(g)),passes=int((L<=1).sum()),family_pass=np.mean([np.mean(L[g==q]<=1) for q in set(g)]),mae=a.max(-1).mean(),p90=np.percentile(a.max(-1),90),bias=(p-r)[:,0].mean(),max=a.max())
def study():
 rule=verify();a=np.load('all_predictions.npz')
 assert list(a['idx'])==ids and a['case'][0]=='20'
 p=a['pred'];assert np.isfinite(p).all()
 oldp=np.load(old/'pack.npz')
 for t,k in enumerate(a['case']):
  assert np.allclose(p[:,t,:,[0,1],:].transpose(1,2,0,3),oldp['pred'][:,list(oldp['cases']).index(k)][:,:,[list(oldp['keys']).index(j) for j in ['tri/9','tri/5']]],atol=1e-5,rtol=0)
 g=np.array([r['family'] for r in rows]);role=np.array([r['part'] for r in rows]);db=pools()
 r=np.array([[float(db[row['id']][s]) for s in ('官方爬升米','官方下降米')] for row in rows])
 out=[];sensitivity=[]
 for tag in ['全部','训练','验证','常规','挑战','挑战高爬升','中国']:
  mask=np.ones(len(g),bool) if tag=='全部' else np.array([v['region']=='中国' for v in rows]) if tag=='中国' else (role=='挑战')&(r[:,0]>=3000) if tag=='挑战高爬升' else role==tag
  for s,src in enumerate(sources):
   for j,k in enumerate(a['method']):
    v=p[mask,:,s,j];t=v[:,0]
    res=metrics(t,r[mask],g[mask])
    out.append(dict(group=tag,source=src,method=k,**res))
    delta=abs(v-t[:,None]).max(-1)
    for name,keys,limit in [('phase',['phase1','phase2','phase3'],10),('location',['shift3','shift-3','wave'],30),('density',['density10','density20'],45),('stress',['shift5','shift-5','shift10','shift-10','simplify3','simplify10','density50','density100'],None)]:
     change=delta[:,[list(a['case']).index(u) for u in keys]].max(-1)
     sensitivity.append(dict(group=tag,source=src,method=k,case=name,p90=np.percentile(change,90),max=change.max(),limit=limit,pass_limit=int(np.percentile(change,90)<=limit) if limit else ''))
 write('official_summary.csv',out);write('stability.csv',sensitivity)
 dec=[];stats=get('terrain_summary.csv')
 for s in sources:
  def val(role,m,key):return float(next(r[key] for r in stats if r['source']==s and r['method']==m and r['role']==role and r['span']=='80'))
  for method in rule['challengers']:
   c=rule['control'][s];f=val('test',method,'improvement')>=.05 and val('test',method,'hi')<0
   h=val('alpine',method,'improvement')>=-.05
   tail=all(val(z,method,'section_p90')<=val(z,c,'section_p90')+2 for z in ['alpine','test'])
   peaks=all(val(z,method,'short_recall')>=val(z,c,'short_recall')-.05 for z in ['alpine','test'])
   stable=all(r['pass_limit']==1 for r in sensitivity if r['group'] in ['验证','常规','挑战'] and r['source']==s and r['method']==method and r['case']!='stress')
   dec.append(dict(source=s,method=method,control=c,improvement=int(f),alpine=int(h),tail=int(tail),short=int(peaks),stability=int(stable),passed=int(f and h and tail and peaks and stable)))
 write('decision.csv',dec)
def new():
 verify();co=np.load('external.npz');conf=load('models.json');log=[]
 for r in get('intake.csv'):
  h=co[r['id']]
  for s,src in enumerate(sources):
   for key,y in process(h[s],h[1-s],src,conf).items():
    u,d=pair(y,variation(y));log.append(dict(id=r['id'],source=src,method=key,up=u,down=d))
 write('new_predictions.csv',log)
 dump('new_hashes.json',{f:sha(f) for f in ['new_predictions.csv','external.npz','overlap.csv','official.py','lock.json']})
def reveal():
 verify()
 for k,v in load('new_hashes.json').items():assert sha(k)==v
 proof=load('official_evidence.json');out=[];a=get('intake.csv')
 for row in get('new_predictions.csv'):
  t=proof[row['id']]['track'];r=np.array([t['gainElevation'],t['lossElevation']])
  d=np.array([float(row['up']),float(row['down'])])-r;v=max(abs(d)/np.clip(r*.03,10,100))
  out.append(dict(**row,ref_up=r[0],ref_down=r[1],error_up=d[0],error_down=d[1],worst=max(abs(d)),L=v,passed=int(v<=1)))
 write('new_scores.csv',out)
 write('new_index.csv',[dict(**r,official_up=proof[r['id']]['track']['gainElevation'],official_down=proof[r['id']]['track']['lossElevation']) for r in a])
if __name__=='__main__':
 if 'forecast' in sys.argv:new()
 elif 'score' in sys.argv:reveal()
 else:study()
~~~~~

## 早期/离线验证-02/page.py

原文 SHA-256 4d4ab1210510ec62db45cf5ae542ff1db11f1dfc7b7f0090429c6ea757a69c99

~~~~~python
from common import *
from algo import smooth
from html import escape
def build():
 q=np.load('terrain.npz');pred=np.load('filtered.npz');out=[];options=[]
 tags={'test':'法国测试','alpine':'瑞士山区','fit':'法国训练','valid':'法国验证','prior':'瑞士复用','extension':'瑞士扩展'}
 rows0=sorted(get('regions.csv'),key=lambda r:list(tags).index(r['role']))
 for r in rows0:
  k=r['key'];a=q[k+'_ref'];obj=dict(id=r['id'],name=r['event'],km=float(r['km']))
  options.append('<option>'+escape(tags[r['role']]+' · '+r['event']+' · %.1f km'%float(r['km']))+'</option>')
  for n in [40,80,160]:obj[str(n)]=smooth(a,'tri',1+n//10).round(3).tolist()
  for s in sources:
   for m in ['tri9','local','joint_local','fixed']:
    obj[s+m]=pred[k+'_'+s+'_'+m].round(3).tolist()
  out.append(obj)
 h="""<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
 <title>地形尺度与短坡对照</title><style>body{margin:0 auto;padding:3vw;max-width:1120px;color:#18324a;font:15px/1.65 system-ui,'Microsoft YaHei';background:#f4f7f9}
 h1,h3,p{margin:6px 0 12px}header{color:#007870;font-weight:bold}section{margin:18px 0;background:#fff;padding:20px;border-radius:12px;border:1px solid #d9e3ec}select,button{margin:4px 4px 4px 0;border:1px solid #aebdca;border-radius:6px;background:#fff;padding:8px;color:#19334b;font:inherit;max-width:100%}canvas{display:block;width:100%;height:315px}small{color:#456178}b{font-weight:600}button{cursor:pointer}#bars{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0}#bars>div{background:#f5f8fa;flex:1;padding:12px;min-width:160px}#bars b{font-size:19px}#pos{width:98%;accent-color:#008577}#src{overflow-wrap:anywhere}</style>
 <header>离线高程研究　/　02</header><h1>同一路线，不同尺度</h1>
 <p>将 JAXA 和 NASADEM 与法国 IGN 或瑞士联邦测绘局提供的地形剖面对齐。切换参考窗口，查看总爬升和局部峰谷如何变化。</p>
 <section><select id="sel" aria-label="路线">OPTIONS</select><select id="dem" aria-label="主源"><option>JAXA</option><option>NASADEM</option></select><br>
 参考窗口 <select id="width"><option>40</option><option selected>80</option><option>160</option></select> 米　
 对比方法 <select id="mode"><option value="local">局部自适应</option><option value="fixed">固定扩散</option><option value="joint_local">双源局部自适应</option></select>
 <small id="src"></small><div id="bars"></div><canvas id="plot" aria-label="海拔和沿线距离"></canvas><div id="meter"></div>
 <button id="zoom">查看局部 2 公里</button><button id="max">定位最大分段偏差</button>
 <input id="pos" type="range" min="0" max="1000" value="500" aria-label="平移剖面">
 <small>横轴为沿线路程，纵轴为海拔。颜色与上方数值对应。移动光标查看各源高程。局部视图只改变显示范围，卡片显示全程爬升与下降。</small></section>
 <p>参考地形约每 10 米取样，DEM 约每 20 米取样。各源保留本身的垂直基准。曲线为地形估计，不能代表桥面、隧道内实测值或官方累计值。数值经显示精度取整。</p>
 <small>来源 © IGN France RGE ALTI · © swisstopo swissALTI3D · JAXA AW3D30 · NASADEM HGT</small>
 <script>const ar=DATA,$=x=>document.getElementById(x),colors=['#172842','#c0672b','#00857a'];let zoom=false;
 function gain(a){let u=0,d=0;for(let i=1;i<a.length;i++){let x=a[i]-a[i-1];if(x>0)u+=x;else d-=x}return [u,d]}
 function state(){const r=ar[$('sel').selectedIndex],s=$('dem').value;return [r,[r[$('width').value],r[s+'tri9'],r[s+$('mode').value]]]}
 function render(mx){let [r,series]=state();const names=['参考地形','九点三角窗',$('mode').selectedOptions[0].text],can=$('plot'),c=can.getContext('2d'),w=can.clientWidth,h=315,k=devicePixelRatio;can.width=w*k;can.height=h*k;c.scale(k,k);
 $('src').textContent='　'+r.id;$('bars').replaceChildren();$('zoom').textContent=zoom?'查看全程':'查看局部 2 公里';$('pos').disabled=!zoom;
 const n=series[1].length-1,L=zoom?Math.min(100,n):n,start=Math.round((n-L)*Number($('pos').value)/1000),end=start+L;
 let lo=1e9,hi=-1e9;series.forEach((a,j)=>{let d=j?1:2,v=a.slice(start*d,end*d+1);lo=Math.min(lo,...v);hi=Math.max(hi,...v);let b=document.createElement('div');b.style.color=colors[j];let g=gain(a);b.innerHTML=names[j]+'<br><b>↑ '+Math.round(g[0])+'　↓ '+Math.round(g[1])+' m</b>';$('bars').append(b)});
 lo-=3;hi+=3;let X=i=>54+(i-start)/L*(w-80),Y=z=>h-36-(z-lo)/(hi-lo)*(h-60);
 c.font='12px system-ui';for(let j=0;j<=4;j++){let z=lo+(hi-lo)*j/4,i=start+L*j/4;c.fillStyle='#e3eaf0';c.fillRect(51,Y(z),w-76,1);c.fillStyle='#52677a';c.fillText(Math.round(z)+' m',1,Y(z)+4);c.fillText((r.km*i/n).toFixed(2),X(i)-13,h-10)}
 series.forEach((a,j)=>{let d=j?1:2;c.strokeStyle=colors[j];c.lineWidth=2;c.beginPath();for(let i=start*d;i<=end*d;i++)c.lineTo(X(i/d),Y(a[i]));c.stroke()});
 let i=mx===undefined?Math.round((start+end)/2):Math.max(start,Math.min(end,start+Math.round((mx-54)*L/(w-80))));c.fillStyle='#718196';c.fillRect(X(i),12,1,h-44);$('meter').textContent=(r.km*i/n).toFixed(2)+' km　'+series.map((a,j)=>names[j]+' '+a[i*(j?1:2)].toFixed(1)+' m').join('　')}
 $('max').onclick=()=>{let [r,a]=state(),n=a[1].length-1,best=-1,j=0;for(let i=0;i<n;i+=25){let p=gain(a[0].slice(2*i,2*i+51)),q=gain(a[2].slice(i,i+26)),v=Math.max(Math.abs(q[0]-p[0]),Math.abs(q[1]-p[1]));if(v>best){best=v;j=i+12}}zoom=true;$('pos').value=(j-50)*1000/Math.max(1,n-100);render()};
 $('zoom').onclick=()=>{zoom=!zoom;render()};$('plot').onpointermove=e=>render(e.offsetX);for(let k of ['sel','mode','dem','width','pos'])$(k).oninput=()=>render();window.onresize=()=>render();render()</script></html>"""
 P('地形对照.html').write_text(h.replace('OPTIONS',''.join(options)).replace('DATA',json.dumps(out,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
if __name__=='__main__':build()
~~~~~

## 早期/离线验证-02/poly.py

原文 SHA-256 ae786ec559be375133ab1de9963abcb340f531df1049490edc344b39d01fd171

~~~~~python
from common import *
from scipy.spatial import cKDTree
from lxml import etree as ET
def poly(s):
 val=shift=0;pts=[]
 for c in s:
  n=ord(c)-63;val|=(n&31)<<shift;shift+=5
  if n<32:
   pts.append(~(val>>1) if val&1 else val>>1);val=shift=0
 return np.cumsum(np.array(pts).reshape(-1,2),axis=0)/1e5
def compare(a,b):
 scale=np.array([111000,111000*np.cos(np.deg2rad(a[0,0]))])
 def delta(x,y):return cKDTree(y*scale).query(x[::max(1,len(x)//600)]*scale)[0]
 return np.round(np.maximum(np.percentile(delta(a,b),[50,95]),np.percentile(delta(b,a),[50,95])),2).tolist()
def coords(p):
 s=ET.parse(str(p),ET.XMLParser(no_network=True,resolve_entities=False))
 seg=s.findall('.//{*}trkseg')+s.findall('.//{*}rte')
 assert len(seg)==1,'segment'
 return np.array([(float(z.get('lat')),float(z.get('lon'))) for z in seg[0] if z.tag.endswith(('trkpt','rtept'))])
~~~~~

## 早期/离线验证-02/prepare.py

原文 SHA-256 04bf366b87260785baccf940ea729531fde785d9406d2f3a8677e6207e2a6618

~~~~~python
from common import *
import alps,france,terrain,swiss,predict,sample
from PIL import Image
from scipy.spatial import cKDTree
def setup():
 predict.setup()
 for p in P('tiles/下载记录').glob('*.json'):
  s,_,x,y=p.name.split('.')[0].split('_')
  tile=p.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][int(s)]/p.name[2:-5]
  info=load(p)
  sample.manifest[int(s),int(x),int(y)]={'文件':str(tile.resolve()),'sha256':info['sha256'],'nodata':info['nodata']}
def build():
 co=np.load(data/'coords.npz');tiles={};logs=[];samples={};index={r['index']:r for r in rows}
 for path,sub in [(old/'swiss.csv',old/'swiss'),(P('swiss_extra.csv'),P('alti2'))]:
  for r in get(path):
   p=sub/r['name'];assert sha(p)==r['sha256']
   x,y=map(int,p.name.split('_')[2].split('-'))
   with Image.open(p) as im:
    assert im.tag_v2[33550][:2]==(2.,2.) and im.tag_v2[33922][3:5]==(x*1000.,y*1000.+1000)
    assert 2056 in im.tag_v2[34735] and im.mode=='F' and im.size==(500,500)
    tiles[x,y]=np.array(im)
 def add(k,xy,z,group):
  tm=k.startswith('L')
  r=next(q for q in get(old/'timing_plus.csv') if q['index']==k[1:]) if tm else index[k]
  pts=france.points(xy)[::2];assert len(pts)*2-1==len(z)
  if tm:heights=np.array([sample.sample(pts,s) for s in [0,1]])
  else:
   heights=np.load(old/'profiles'/(k+'.npz'))['20']
   assert np.max(abs(pts-grid(xy,20)))<1e-9
  assert np.isfinite(z).all() and min(z)>-500 and np.isfinite(heights).all()
  samples[k]=heights;samples[k+'_ref']=z
  logs.append(dict(key=k,id=r['id'],family='wild' if tm else r['family'],event=r['event'],km=dist(xy)[-1]/1000,role=group,n=len(z)))
 for r in france.choose():
  k=r['index'];xy=co[k];pts=france.points(xy);z=[]
  for a in get('france.csv'):
   if a['index']!=k:continue
   assert sha(a['path'])==a['sha256'] and int(a['start'])==len(z)
   for t in load(a['path'])['elevations']:
    assert np.max(abs(pts[len(z)]-[t['lon'],t['lat']]))<1.e-6
    assert t['measures'][0]['source_name']=='RGE Alti IGN' and t['z']==t['measures'][0]['z'],(k,t)
    z.append(t['z'])
  if min(z)<-500:
   assert k=="323";write("invalid_reference.csv",[dict(key=k,index=i,lon=pts[i,0],lat=pts[i,1],z=h) for i,h in enumerate(z) if h< -500]);continue
  add(k,xy,np.array(z),{'训练':'fit','验证':'valid','常规':'test'}[r['part']])
 for k,xy in {**{j:co[j] for j in swiss.indices},**alps.tracks()}.items():
  add(k,xy,terrain.profile(france.points(xy),tiles),'alpine' if k.startswith('L') else ('prior' if k in swiss.indices else 'extension'))
 write('regions.csv',logs);np.savez('terrain.npz',**samples)
 for tag in ['fit','valid','test','prior','extension','alpine']:
  a=[r for r in logs if r['role']==tag];print(tag,len(a),round(sum(r['km'] for r in a),1))
def sphere(xy):
 x,y=np.radians(xy.T)
 return 6371000*np.column_stack([np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)])
def external():
 co=np.load(data/'coords.npz');arr=np.load('new_coords.npz');a=[];z={}
 prior={r['id']:sphere(co['f'+r['index']]) for r in rows}
 tim=np.load(old/'timing_points.npz')
 aux={r['id']:sphere(tim[r['index']][::2]) for r in get(old/'timing_plus.csv')}
 for r in get('intake.csv'):
  k=r['id'];xy=arr[k];q=grid(xy,20)
  z[k]=np.array([sample.sample(q,s) for s in [0,1]])
  assert np.isfinite(z[k]).all()
  m=sphere(q[::2]);t=cKDTree(m)
  low=m.min(0)-50;hi=m.max(0)+50
  def overlap(ref,stride):
   pairs=[(0.,'')]
   for key,y in ref.items():
    if np.any((y.max(0)<low)|(y.min(0)>hi)):continue
    d=t.query(y,distance_upper_bound=50)[0] if len(y)*stride<=len(m)*40 else cKDTree(y).query(m,distance_upper_bound=50)[0]
    pairs.append((float(np.isfinite(d).mean()),key))
   return max(pairs)
  u,p=overlap(prior,50);v,w=overlap(aux,40)
  a.append(dict(id=k,primary=u,nearest=p,auxiliary=v,aux_id=w))
 write('overlap.csv',a);np.savez('external.npz',**z)
if __name__=='__main__':
 setup()
 if 'new' in sys.argv:external()
 else:build()
~~~~~

## 早期/离线验证-02/reproduce.py

原文 SHA-256 e226fdae43dd3b83ca331a9e4537b1a40c003c5157af096232bdde4d910abd30

~~~~~python
"""Offline recomputation into a new sibling. Never write into the frozen source folder."""
from common import *
import shutil,subprocess
from datetime import datetime
def run():
 assert __debug__
 out=here.with_name('复算02-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
 assert out.resolve()==out and not out.exists() and out.parent==here.parent
 out.mkdir();print('Output',out,flush=True)
 for f,h in load('manifest.json').items():
  p=here/f;assert sha(p)==h
  if p.suffix=='.py' or p.parts[-2] in ['ign','alti2'] or 'tiles' in p.relative_to(here).parts or f in ['new_coords.npz','france.csv','swiss_extra.csv','coast.csv','intake.csv','official_evidence.json','lock.json']:
   new=out/f;new.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,new)
 def call(f,*args):
  subprocess.run([sys.executable,'-B',f+'.py',*args],cwd=out,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONUTF8='1'),check=True)
 call('prepare');call('prepare','new');call('diffuse');call('joint')
 for name,h in load('lock.json')['hashes'].items():
  if sha(out/name)!=h:raise ValueError('Input or numeric environment differs from frozen run: '+name)
 call('terrain_eval');call('batch');call('official');call('official','forecast');call('official','score');call('coast');call('coastal_sections');call('page')
 for f in ['new_predictions.csv','new_scores.csv','terrain_summary.csv','decision.csv','official_summary.csv','stability.csv','coastal_summary.csv']:
  print(f,'identical' if sha(out/f)==sha(here/f) else 'different bytes, review environment and values')
if __name__=='__main__':run()
~~~~~

## 早期/离线验证-02/seal.py

原文 SHA-256 011af2a8b4982663e4cb10021f2bae721c22c20f213c04ad0c84520eb2f27dc1

~~~~~python
from common import *
from datetime import datetime,timezone
def main():
 assert not P('lock.json').exists()
 # 20 m along-route steps, 10 m terrain samples, common endpoints.
 rule=dict(version='1.0.0',utc=datetime.now(timezone.utc).isoformat(),train='fit',selection='valid',primary='test',external='alpine',repeat=['prior','extension'],effective_support_m=80,alternative_spans_m=[40,160],
  primary_metric='family mean of mean worst up/down error by ~500 m block plus 0.35 * worst route total error / blocks',
  required='5% or better vs best fixed validation choice per source, family bootstrap 95% upper difference <0, alpine mean no more than 5% worse and section P90 not worse by over 2 m, peak recall no more than 5 percentage points worse, stability limits from 01',
  short='prominence >=5 m, half-prominence width <=160 m, matched one-to-one within 40 m, same turning direction',
  control={'JAXA':'tri9','NASADEM':'fixed'},challengers=['local','joint_fixed','joint_local'],bootstrap_seed=122402,replicates=10000,official='3% per channel with 10 m floor and 100 m cap, exploratory only',
  hashes={str(f):sha(f) for f in ['regions.csv','models.json','diffuse.py','joint.py','terrain.npz','intake.csv','official_evidence.json','new_coords.npz','france.csv','swiss_extra.csv','common.py','prepare.py','seal.py']},previous=sha(old/'archive.json'))
 dump('lock.json',rule)
def verify():
 rule=load('lock.json')
 assert all(sha(p)==h for p,h in rule['hashes'].items()) and sha(old/'archive.json')==rule['previous']
 return rule
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-02/terrain_eval.py

原文 SHA-256 da3c5b76b4667fefa8f5254f726474ed6cfdfe5991dd9723e066148389375526

~~~~~python
from joint import *
from scipy.signal import find_peaks,peak_widths
from seal import verify
def peaks(z,step):
 items=[]
 for sign in [-1,1]:
  ix,_=find_peaks(sign*z,prominence=5.)
  widths=peak_widths(sign*z,ix)[0]*step
  items.extend((int(j)*step,sign,w) for j,w in zip(ix,widths))
 return items
def match(a,b):
 cand=sorted((abs(x-y),i,j) for i,(x,s,w) in enumerate(a) for j,(y,t,v) in enumerate(b) if s==t and abs(x-y)<=40)
 used=set();got=set()
 for d,i,j in cand:
  if i in got or j in used:continue
  used.add(j);got.add(i)
 short={i for i,r in enumerate(a) if r[2]<=160}
 return dict(true=len(a),predicted=len(b),hit=len(got),short=len(short),short_hit=len(got&short))
def run_all():
 verify();q=np.load('terrain.npz');conf=load('models.json');out=[];sections_log=[];curves={}
 for r in get('regions.csv'):
  k=r['key'];y=q[k+'_ref'];a=q[k];unit=1000*float(r['km'])/(len(y)-1)
  for s,src in enumerate(sources):
   pred=process(a[s],a[1-s],src,conf)
   for method,z in pred.items():
    curves[k+'_'+src+'_'+method]=z
    part=sections(z)[0];b=peaks(z,unit*2)
    for span in [40,80,160]:
     t=target(y,span)
     ref=smooth(y,'tri',span//10+1);m=match(peaks(ref,unit),b)
     key=dict(key=k,role=r['role'],family=r['family'],span=span,source=src,method=method)
     out.append(dict(**key,score=grade(part,t),mae=abs(part-t).max(1).mean(),worst=max(abs(part.sum(0)-t.sum(0))),bias_up=part[:,0].sum()-t[:,0].sum(),up=part[:,0].sum(),down=part[:,1].sum(),ref_up=t[:,0].sum(),ref_down=t[:,1].sum(),**m))
     if span==80:
      for i,(v,h) in enumerate(zip(part,t)):
       sections_log.append(dict(**key,start_m=unit*50*i,end_m=unit*min(50*(i+1),len(y)-1),up=v[0],down=v[1],ref_up=h[0],ref_down=h[1],worst=max(abs(v-h))))
 np.savez_compressed('filtered.npz',**curves);write('terrain_scores.csv',out);write('sections.csv',sections_log)
 return out,sections_log
def summary():
 rules=verify();out,parts=run_all();scores=[]
 for role in ['fit','valid','test','alpine','extension','prior']:
  for src in sources:
   for span in [40,80,160]:
    sub=[r for r in out if r['role']==role and r['source']==src and r['span']==span]
    for m in sorted(set(r['method'] for r in sub)):
     a=[r for r in sub if r['method']==m]
     ref=[r for r in sub if r['method']==rules['control'][src]]
     assert [r['key'] for r in a]==[r['key'] for r in ref]
     delta=np.array([q['score']-r['score'] for q,r in zip(a,ref)])
     mean=np.mean([r['score'] for r in a])
     if len(set(r['family'] for r in a))==len(a):
      rng=np.random.default_rng(122402)
      lo,hi=np.percentile(delta[rng.integers(0,len(a),(10000,len(a)))].mean(1),[2.5,97.5])
     else:lo=hi=''
     per=[r['worst'] for r in parts if r['role']==role and r['source']==src and r['method']==m] if span==80 else []
     rec=dict(role=role,span=span,source=src,method=m,n=len(a),families=len({r['family'] for r in a}),score=mean,improvement=1-mean/np.mean([r['score'] for r in ref]),difference=delta.mean(),lo=lo,hi=hi,section_MAE=np.mean([r['mae'] for r in a]),section_p90=np.percentile(per,90) if per else '',route_MAE=np.mean([r['worst'] for r in a]),route_bias=np.mean([r['bias_up'] for r in a]))
     for tag in ['short','short_hit','true','hit','predicted']:rec[tag]=sum(r[tag] for r in a)
     rec.update(short_recall=rec['short_hit']/max(rec['short'],1),precision=rec['hit']/max(rec['predicted'],1))
     scores.append(rec)
     if role in ['test','alpine'] and span==80:print(role,src,m,*(round(rec[k],3) for k in ('score','improvement','section_p90','short_recall','precision')))
 write('terrain_summary.csv',scores)
if __name__=='__main__':summary()
~~~~~

## 早期/离线验证-03/dutch.py

原文 SHA-256 c70e406cc2059cd191e7e8bbd2785aa8aa94eb7d3c0b7c47b43655ebc7272e8e

~~~~~python
from project import *
from poly import coords
from PIL import Image
import requests,io,concurrent.futures as cf
from datetime import datetime,timezone
def rd(p):
 lon,lat=p.T;u=.36*(lat-52.1551744);v=.36*(lon-5.38720621)
 return np.array([155000+190094.945*v-11832.228*u*v-114.221*u*u*v-32.391*v**3-.705*u-2.340*u**3*v-.608*u*v**3-.008*v*v+.148*u*u*v**3,463000+309056.544*u+3638.893*v*v+73.077*u*u-157.984*u*v*v+59.788*u**3+.433*v-6.439*u*u*v*v-.032*u*v+.092*v**4-.054*u*v**4]).T
def tracks():
 return {k:coords(work/'待核公路赛'/r['文件'])[:,::-1] for k,r in zip(['NL42','NL10'],get(work/'待核公路赛'/'待核.csv'))}
def pull(item):
 i,j=item
 x,y=i*2000,j*2000
 u='https://service.pdok.nl/rws/ahn/wcs/v1_0'
 m=dict(request='GetCoverage',service='WCS',version='2.0.1',coverageid='dtm_05m',subset=[f'X({x},{x+2000})',f'Y({y},{y+2000})'],scalefactor='.25',format='image/tiff')
 p=P('ahn')/f'{i}_{j}.tif'
 url=requests.Request('GET',u,params=m).prepare().url
 if not p.exists():
  for t in range(3):
   try:
    time.sleep(.4);r=requests.get(url,timeout=50)
    if 'tiff' not in r.headers.get('Content-Type',''):raise ValueError((r.status_code,r.text[:450]))
    with Image.open(io.BytesIO(r.content)) as im:
     assert im.size==(1000,1000) and im.mode=='F',(im.size,im.mode)
     im.load()
    p.write_bytes(r.content);break
   except Exception as e:
    if t==2:raise
    time.sleep(2)
 with Image.open(p) as im:
  if 'test' in sys.argv:print(url,im.size,im.mode,im.tag_v2[33550],im.tag_v2[33922],im.tag_v2.get(42113))
 return dict(i=i,j=j,file=p.as_posix(),url=url,sha256=sha(p),utc=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat())
if __name__=='__main__':
 P('ahn').mkdir(exist_ok=True);need=set()
 for xy in tracks().values():
  pts=rd(grid(xy,5))
  for a in (-5,5):
   for b in (-5,5):need.update(map(tuple,np.floor((pts+[a,b])/2000).astype(int)))
 print(len(need),flush=True)
 if 'test' in sys.argv:pull(sorted(need)[0])
 else:
  with cf.ThreadPoolExecutor(3) as ex:write('ahn.csv',list(ex.map(pull,sorted(need))))
~~~~~

## 早期/离线验证-03/evaluate.py

原文 SHA-256 d49521e34ea90d3c46451a32fd4e1a0de03713e3d5104ff48368d2abcc9a4db6

~~~~~python
from measure import *
def analyze():
 rules=verify();settings=rules['criteria']
 a=get('blocks.csv');peak=get('peak_check.csv');official=get('official.csv');drift=get('drift.csv')
 out=[];pairs=[]
 for src in sources:
  for key in ['gate','guarded','conservative','urban']:
   def part(typ,m,kind):
    return [r for r in a if r['group']==typ and r['span']=='80' and r['source']==src and r['method']==m and (r['kind']=='flat')==kind]
   g=part('road',key,True);flat=part('road','tri9',True)
   families=sorted({r['family'] for r in flat});eligible=len(families)>=5 and len(flat)>=100
   def mean(rs,k):return np.mean([float(r[k]) for r in rs])
   def ratio(kind,k):
    def calc(name):
     sub=part('road',name,kind);f=sorted({r['family'] for r in sub})
     return np.mean([mean([r for r in sub if r['family']==n],k) for n in f])
    return calc(key)/calc('tri9')-1
   def recall(m):
    y=[r for r in peak if r['source']==src and r['method']==m]
    return sum(int(r['short_hit']) for r in y)/sum(int(r['short']) for r in y)
   def passes(m):return int(next(r['passes'] for r in official if r['group']=='全部' and r['source']==src and r['method']==m))
   stable=all(r['pass_limit']=='1' for r in drift if r['group']=='全部' and r['source']==src and r['method']==key and r['case']!='stress')
   change=ratio(True,'worst');other=ratio(False,'worst');excess=ratio(True,'excess');fall=recall(key)-recall('tri9')
   dp=(passes(key)-passes('tri9'))/548
   ok=change<=-.1 and excess<=0 and other<=.05 and fall>=-.05 and dp>=-.03 and stable
   out.append(dict(source=src,method=key,families=len(families),flat_n=len(flat),flat_error_change=change,other_error_change=other,excess_change=excess,short_recall=recall(key),short_change=fall,official_change=dp,stable=int(stable),within_effect_limits=int(ok),sample_sufficient=int(eligible),eligible=int(ok and eligible and key=='gate')))
   for t in ['road','timing','supplement']:
    base=part(t,'tri9',True)+part(t,'tri9',False);z=part(t,key,True)+part(t,key,False)
    assert [(r['key'],r['index']) for r in z]==[(r['key'],r['index']) for r in base]
    for b,c in zip(base,z):
     pairs.append(dict(source=src,method=key,group=t,key=b['key'],family=b['family'],block=b['index'],kind=b['kind'],change=float(c['worst'])-float(b['worst'])))
 write('decision.csv',out);write('paired_blocks.csv',pairs)
 details=get('old_details.csv')
 report=[]
 for src in sources:
  for key in ['gate','guarded']:
   b=[r for r in details if r['source']==src and r['method']=='tri9']
   y=[r for r in details if r['source']==src and r['method']==key]
   cats=defaultdict(list)
   for v,u,j in zip(b,y,rows):
    assert v['id']==u['id']==j['id']
    proxy=(float(v['up'])+float(v['down']))/(2*float(j['km']))
    cats[['<10','10-20','20-40','40-60','>=60'][np.searchsorted([10,20,40,60],proxy,side='right')]].append((float(v['L'])<=1,float(u['L'])<=1,abs(float(v['up'])-float(u['up']))))
   for tag,ls in cats.items():
    report.append(dict(source=src,method=key,proxy=tag,n=len(ls),before=sum(r[0] for r in ls),after=sum(r[1] for r in ls),gain=sum((not r[0]) and r[1] for r in ls),lost=sum(r[0] and not r[1] for r in ls),changed=sum(r[2]>.01 for r in ls)))
 write('density.csv',report)
if __name__=='__main__':analyze()
~~~~~

## 早期/离线验证-03/fit.py

原文 SHA-256 4f4e4d38865cccb5f1585227ad362af0d35109941358619e69edd6a823acc1a6

~~~~~python
from method import *
from diffuse import target
def params():
 for base in [5,7,9,11,15,21,31]:yield (base,0,0,0,0,0)
 for base in [7,9]:
  for wide in [15,31,51]:
   for n in [4,10]:
    for cutoff in [1,1.5,2.5,4,6]:
     for t in [1.,3.,8.,20.,45.,100.]:
      for p in [2,6]:yield (base,wide,n,cutoff,t,p)
def train():
 tests();a=np.load(two/'terrain.npz');records=[];stats=[];models={}
 candidates=list(params())
 for s,src in enumerate(sources):
  loss=[];ids0=[]
  for r in get(two/'regions.csv'):
   if r['role'] not in ['fit','valid','test']:continue
   k=r['key'];y=a[k][s];ref=target(a[k+'_ref']);cache={}
   u=sections(np.stack([apply(y,c,cache) for c in candidates]))
   per=abs(u-ref).max(-1)
   full=abs(u.sum(1)-ref.sum(0)).max(1)/len(ref)
   complete=(len(y)-1)//25
   level=ref[:complete].sum(1)<=10
   rough=ref[:complete].sum(1)>=40
   loss.append(np.stack([per.mean(1),full,per[:,:complete][:,level].mean(1) if level.any() else np.full(len(u),np.nan),per[:,:complete][:,rough].mean(1) if rough.any() else np.full(len(u),np.nan)],-1))
   ids0.append(k)
  ar=np.array(loss)
  def obj(mask):
   avg=np.nanmean(ar[mask],axis=0)
   return avg@np.array([.45,.20,.25,.10])
  allscore=obj(np.ones(len(ar),bool));refidx=2
  fixed=int(allscore[:7].argmin())
  local=int(allscore[7:].argmin())+7
  model=dict(fixed=candidates[fixed],gate=candidates[local])
  print(src,model,'score',allscore[[refidx,fixed,local]],'stats',np.nanmean(ar[:,[refidx,fixed,local]],axis=0))
  models[src]=model
  for j,c in enumerate(candidates):
   mae,full,flat,hill=np.nanmean(ar[:,j],axis=0)
   stats.append(dict(source=src,config=' '.join(map(str,c)),score=allscore[j],mean=mae,total=full,flat=flat,steep=hill))
  for i,k in enumerate(ids0):
   v=obj(np.arange(len(ar))!=i)
   for j,t in zip([refidx,int(v[:7].argmin()),int(v[7:].argmin())+7],['tri9','fixed','gate']):
    q=ar[i,j]
    records.append(dict(source=src,key=k,method=t,params=' '.join(map(str,candidates[j])),mean=q[0],total=q[1],flat=q[2],steep=q[3]))
 dump('params.json',models);write('fit.csv',stats);write('leave_one.csv',records)
if __name__=='__main__':train()
~~~~~

## 早期/离线验证-03/french.py

原文 SHA-256 77e6118cf0ae6d045be64b12d9dbfe357b2b136a2d2805f03270dd67343538a8

~~~~~python
from project import *
import france
from poly import coords
from datetime import datetime,timezone
import concurrent.futures as cf
def raw(r):
 p=root/r['file']
 if not p.is_file():p=P(r['file'])
 assert sha(p)==r['hash']
 return coords(p)[:,::-1]
def tracks():
 x={r['key']:raw(r) for r in get('road.csv')}
 c=np.load(data/'coords.npz');t=np.load(old/'timing_points.npz')
 x.update({k:c[k] for k in ['311','462','69','206','408','492']})
 x.update({'L'+k:t[k] for k in ['137','313','636']})
 return x
def roads():
 from look import fetch,BeautifulSoup
 import re
 rec=[];P('官方原版').mkdir(exist_ok=True)
 for r,k,dep in zip([r for r in get('leads.csv') if r['link'].endswith('.gpx')],['AL42','AL21','AL10'],[350,200,80]):
  b,url=fetch(r['link']);assert url==r['link'] and b
  path=P('官方原版')/P(url).name
  if not path.exists():path.write_bytes(b)
  xy=coords(path)[:,::-1];assert b==path.read_bytes()
  t=BeautifulSoup(fetch(r['page'])[0],'html.parser').get_text(' ',strip=True)
  z=re.search('.{0,24}'+str(dep)+r'm D\+.{0,29}',t);assert z
  print(k,len(xy),dist(xy)[-1],max(np.diff(dist(xy))),xy.min(0),xy.max(0),flush=True)
  rec.append(dict(key=k,file=path.as_posix(),url=url,source=r['page'],quote=z[0],gain=dep,loss='',km=dist(xy)[-1]/1000,n=len(xy),max_gap=max(np.diff(dist(xy))),hash=sha(path),utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()))
 write('road.csv',rec)
def download():
 P('ign').mkdir(exist_ok=True)
 jobs=[]
 for k,v in tracks().items():
  p=france.points(v)
  jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print('queries',len(jobs),flush=True)
 with cf.ThreadPoolExecutor(4) as ex:ans=list(ex.map(france.task,jobs))
 assert all(ans)
 write('ign.csv',ans)
if __name__=='__main__':roads();download()
~~~~~

## 早期/离线验证-03/guard.py

原文 SHA-256 26f61460fb600ddfcaf30ccc23dec3877378f66e8704db637442c0db877948a0

~~~~~python
from run import *
from datetime import datetime,timezone
def candidate(y,src,km):
 if km<=0:raise ValueError('positive distance required')
 p=config()[0][src]['gate'];cache={}
 base=apply(y,[9,0,0,0,0,0],cache)
 # Low-frequency total variation per kilometre, symmetric when reversing the route.
 density=variation(base)/(2*km)
 factor=float(np.clip((20-density)/10,0,1))
 return apply(y,[9,*p[1:4],p[4]*factor,p[5]],cache),density,factor
changes={(r['id'],r['case']):float(r['distance_change_m'])/1000 for r in get(old/'geometry_changes.csv')}
def task(row):
 k=row['index']
 ar={c:q[c] for p in ['profiles','extra'] for q in [np.load(old/p/(k+'.npz'))] for c in q if c=='20' or c.startswith(('phase','shift','density','wave','simplify'))}
 out=[]
 geo=np.load(data/'coords.npz')[k]
 km0=dist(geo)[-1]/1000
 shift=grid(geo,20)
 sc=np.column_stack([np.cos(np.radians(shift[:,1])),np.ones(len(shift))])*111195
 tangent=np.gradient(shift,axis=0)*sc
 norm=np.column_stack([-tangent[:,1],tangent[:,0]])/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-9)/sc
 for c,ys in ar.items():
  line=[]
  for s,name in enumerate(sources):
   km=dist(shift+norm*int(c[5:]))[-1]/1000 if c.startswith('shift') else km0+changes.get((row['id'],c),0)
   z,d,w=candidate(ys[s],name,km)
   u,v=pair(z,variation(z))
   line.append([u,v,d,w])
  out.append(line)
 return np.array(out)
def seal():
 assert not P('explore.json').exists()
 dump('explore.json',dict(version='1.1.0',date=datetime.now(timezone.utc).isoformat(),context='Exploratory, after initial French results, before Netherlands terrain analysis',sha256=sha('guard.py'),baseline='tri9',ramp=[10,20],design='Extra diffusion only, smoothly reduced with whole-segment variation density.'))
def main():
 if 'seal' in sys.argv:seal()
 assert sha('guard.py')==load('explore.json')['sha256']
 with ProcessPoolExecutor(6) as pool:p=np.array(list(pool.map(task,rows)))
 np.savez('guarded.npz',results=p,idx=ids)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-03/lock.py

原文 SHA-256 1e4640d5eb013d2864cb46e2775896b745b7133f5523754d2a38ced12cf0f1ce

~~~~~python
from project import *
from datetime import datetime,timezone
def verify():
 spec=load('freeze.json')
 assert all(sha(p)==h for p,h in spec['files'].items())
 assert sha(two/'manifest.json')==spec['previous']
 return spec
def seal():
 assert not P('freeze.json').exists()
 dump('freeze.json',dict(version='1.0.0',utc=datetime.now(timezone.utc).isoformat(),files={f:sha(f) for f in ['method.py','fit.py','params.json','run.py','lock.py','road.csv','project.py','dutch.py','french.py']},previous=sha(two/'manifest.json'),baseline='tri9',primary='gate',exploratory=['prior','conservative','urban'],target='DTM every ~10 m with symmetric 80 m full triangular window',limit='No interpolation of missing reference. Discard 500m blocks with invalid points, adjacent >30 m jumps or insufficient halo. No whole-track reference across gaps.',flat='500m block with reference A+D <=10m',steep='500m block with reference A+D >=40m',test='New road course families, grouped by event. Other routes reported separately. Needs at least 5 independent families with flat sections and 100 flat blocks for generalization.',
  criteria=dict(flat_min_mae_reduction=.10,flat_positive_excess_not_increase=True,max_other_mae_worsening=.05,max_old_short_recall_drop=.05,max_old_official_pass_drop=.03,phase_p90_m=10,location_p90_m=30,density_p90_m=45,bootstrap_seed=2403),
  sample_plan=dict(road=['AL42','AL21','AL10','NL10','NL42'],timing=['L137','L313','L636'],supplement=['69','311','206','408','462','492'])))
if __name__=='__main__':seal()
~~~~~

## 早期/离线验证-03/look.py

原文 SHA-256 f0b69fc7d8d14951555d465c8ac58c8769c161fb53b43e4ec0dc17abf11dd0a5

~~~~~python
from project import *
import requests,re,threading,concurrent.futures as cf
from urllib.parse import urljoin,urlparse
from bs4 import BeautifulSoup
hosts='''www.marathondulac-annecy.com
www.runinlyon.com
www.marathondubeaujolais.org
www.marathondelaloire.com
www.marathondenantes.com
www.marathon-larochelle.com
www.marathontoulousemetropole.fr
www.marathon-toulousemetropole.fr
www.marathon-alsace.com
www.coursesdestrasbourg.eu
www.semimarathondeparis.com
www.harmoniemutuellesemideparis.com
www.20kmparis.com
www.schneiderelectricparismarathon.com
www.10km-paris.fr
www.10kmpariscentre.com
www.runinreims.com
www.marathonvertderennes.com
www.marathon-tours.fr
www.runningloirevalley.com
www.marathon-de-colmar.fr
www.marathondelagrandemotte.com
www.marathon06.com
www.marathon-de-montpellier.com
www.marathondemedoc.com
www.marathondulacduder.com
www.marathondesvinsdalsace.fr
www.marathon-annecy.com
www.marathondulacdannecy.com
www.semimarathon-lille.fr
www.semimarathondelille.com
www.10kperigueux.fr
www.marathon-toulouse.com
www.marathon-de-bordeaux.com
www.marathondeseineeteure.fr
www.marathondepoitiers.com
www.marathonbiarritz.com
www.marathondesalpesmaritimes.com
www.marathondelabaiedusomme.com
www.marathondesportesdebretagne.fr'''.split()
loc=threading.local()
folder3=P('web')
def fetch(u):
 p=folder3/hashlib.sha256(u.encode()).hexdigest()[:18]
 if p.is_file():return p.read_bytes(),read(str(p)+'.url')
 if not hasattr(loc,'s'):loc.s=requests.Session()
 try:
  r=loc.s.get(u,timeout=(6,14))
  if r.status_code!=200 or len(r.content)>12000000:return b'',u
  p.write_bytes(r.content);P(str(p)+'.url').write_text(r.url,encoding='utf8');return r.content,r.url
 except Exception:return b'',u
def page(url):
 body,u=fetch(url)
 if not body:return [],[]
 soup=BeautifulSoup(body,'html.parser');links=[]
 for a in soup.select('a[href]'):
  link=urljoin(u,a['href']).split('#')[0]
  if link.startswith('https://') and link!=u:links.append((link,a.get_text(strip=True)))
 files=[(l,t) for l,t in links if re.search(r'gpx|\.kml|trace.?de.?trail|openrunner|strava.com/routes|tracegpx',l+' '+t,re.I)]
 return links,files
def task(h):
 u='https://'+h+'/'
 links,fl=page(u);seen=set();todo=[]
 for l,t in links:
  if h.removeprefix('www.')!=urlparse(l).hostname.removeprefix('www.') or re.search(r'\.(?:zip|jpg|png|pdf)|/en/|/de/|/es/',l,re.I):continue
  if re.search('parcours|marathon|10[- ]?km|21[- ]?km|course|épreuve|trace|semi-',l.split('/',3)[-1]+' '+t,re.I) and l not in seen:
   todo.append(l);seen.add(l)
 todo.sort(key=lambda l:int('parcours' not in l))
 out=[(u,l,t) for l,t in fl]
 for a in todo[:5]:
  time.sleep(.55);_,f=page(a)
  out.extend((a,l,t) for l,t in f)
 if out:print(h,len(out),flush=True)
 return [dict(host=h,page=a,link=l,title=t[:90]) for a,l,t in out]
if __name__=='__main__':
 folder3.mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(6) as pool:res=sum(pool.map(task,hosts),[])
 if res:write('leads.csv',res)
~~~~~

## 早期/离线验证-03/measure.py

原文 SHA-256 1bab0731485de9cd039e9e727e0bb71eb0ba9e45aba435368ccbc38fe15cdcaa

~~~~~python
from guard import *
methods=[*methods,'guarded']
from terrain_eval import peaks,match
def summary(sub):
 e=np.array([r['worst'] for r in sub]);g=np.array([r['excess'] for r in sub])
 return dict(n=len(e),mae=e.mean(),p90=np.percentile(e,90),max=e.max(),excess_m_per_km=g.sum()/sum(r['km'] for r in sub),bias_up_m_per_km=sum(r['error_up'] for r in sub)/sum(r['km'] for r in sub))
def parts():
 spec=verify();x=np.load('sampled.npz');log=[];allrows=[];skip=[]
 for r in get('routes.csv'):
  k=r['key'];z=x[k+'_reference'];data=x[k+'_methods'];dt=float(r['step'])
  g1=np.stack([candidate(x[k][s],src,float(r['km']))[0] for s,src in enumerate(sources)])
  data=np.concatenate([data,g1[:,None]],axis=1)
  g=next((float(t['gain']) for t in get('road.csv') if t['key']==k),None)
  for span in [40,80,160]:
   halo=span//20
   base=dict(key=k,group=r['group'],family=r['family'],span=span)
   for i in range(0,len(z)-50,50):
    start=max(0,i-halo);seg=z[start:i+51+halo]
    reason='gap' if not np.isfinite(seg).all() else 'jump' if max(abs(np.diff(seg)))>30 else ''
    if reason:
     skip.append(dict(**base,start_m=i*dt,reason=reason));continue
    a=smooth(seg,'tri',2*halo+1)[i-start:i-start+51]
    u,v=pair(a,variation(a));kind='flat' if u+v<=10 else 'steep' if u+v>=40 else 'rolling'
    for s,src in enumerate(sources):
     for j,key in enumerate(methods):
      h=data[s,j,i//2:i//2+26];up,down=pair(h,variation(h))
      log.append(dict(**base,source=src,method=key,index=i//50,start_m=dt*i,km=dt*.05,kind=kind,ref_up=u,ref_down=v,up=up,down=down,worst=max(abs(up-u),abs(down-v)),excess=max(0.,up+down-u-v)/2,error_up=up-u,error_down=down-v))
   complete=not int(r['invalid']) and not int(r['jump_n'])
   if complete:
    f=smooth(z,'tri',2*halo+1);u,v=pair(f,variation(f));pk=peaks(f,dt)
   for s,src in enumerate(sources):
    for j,key in enumerate(methods):
     y=data[s,j];up,down=pair(y,variation(y));rec=dict(**base,source=src,method=key,km=r['km'],up=up,down=down,official_up=g,error_official=up-g if g else '',complete=int(complete))
     if complete:rec.update(ref_up=u,ref_down=v,error_up=up-u,error_down=down-v,worst=max(abs(up-u),abs(down-v)),**match(pk,peaks(y,2*dt)))
     allrows.append(rec)
 write('blocks.csv',log);write('totals.csv',allrows)
 if skip:write('excluded.csv',skip)
 summarylog=[]
 for group in ['all','road','timing','supplement','Alsace','Rotterdam']+[r['key'] for r in get('routes.csv')]:
  sub=[r for r in log if group=='all' or group in [r['group'],r['key'],r['family']]]
  for span in [40,80,160]:
   for src in sources:
    for kind in ['all','flat','rolling','steep']:
     buckets=defaultdict(list)
     for v in sub:
      if v['span']==span and v['source']==src and (kind=='all' or v['kind']==kind):buckets[v['method']].append(v)
     for method,a in buckets.items():
      summarylog.append(dict(group=group,kind=kind,source=src,span=span,method=method,**summary(a)))
 write('aggregate.csv',summarylog)
 for q in summarylog:
  if q['span']==80 and q['method'] in ['tri9','gate','urban'] and q['kind']=='flat' and q['group'] in ['Alsace','Rotterdam','all']:
   print(q['group'],q['source'],q['method'],q['n'],round(q['mae'],2),round(q['excess_m_per_km'],2))
def prior():
 a=np.load('all.npz');ar=np.concatenate([a['pred'],np.load('guarded.npz')['results'][:,:,:,None,:2]],axis=3);db=pools()
 ref=np.array([[float(db[r['id']][key]) for key in ['官方爬升米','官方下降米']] for r in rows])
 groups=np.array([r['part'] for r in rows]);log=[];drift=[];full=[]
 for tag in ['全部','常规','挑战','高爬升挑战','中国']:
  mask=np.ones(len(rows),bool) if tag=='全部' else np.array([r['region']=='中国' for r in rows]) if tag=='中国' else ((groups=='挑战')&(ref[:,0]>=3000)) if tag=='高爬升挑战' else groups==tag
  for s,src in enumerate(sources):
   for j,m in enumerate(methods):
    p=ar[mask,:,s,j];pred=p[:,0];err=pred-ref[mask]
    L=(abs(err)/np.clip(ref[mask]*.03,10,100)).max(-1)
    if tag=='全部':
     for r,u,v,d,e,t in zip(rows,*pred.T,*err.T,L):
      full.append(dict(id=r['id'],source=src,method=m,up=u,down=v,error_up=d,error_down=e,L=t))
    log.append(dict(group=tag,source=src,method=m,n=len(p),passes=sum(L<=1),mae=abs(err).max(-1).mean(),p90=np.percentile(abs(err).max(-1),90),bias_up=err[:,0].mean(),median=np.median(abs(err).max(-1))))
    d=abs(p-p[:,[0]]).max(-1)
    for name,keys,limit in [('phase',['phase1','phase2','phase3'],10),('location',['shift3','shift-3','wave'],30),('density',['density10','density20'],45),('stress',['shift5','shift-5','shift10','shift-10','simplify3','simplify10','density50','density100'],None)]:
     change=d[:,[list(a['cases']).index(u) for u in keys]].max(-1)
     drift.append(dict(group=tag,source=src,method=m,case=name,p90=np.percentile(change,90),max=change.max(),limit=limit,pass_limit=int(np.percentile(change,90)<=limit) if limit else ''))
 write('official.csv',log);write('drift.csv',drift);write('old_details.csv',full)
 q=np.load(two/'terrain.npz');peakslog=[]
 for r in get(two/'regions.csv'):
  k=r['key'];dt=1000*float(r['km'])/(int(r['n'])-1)
  high=peaks(smooth(q[k+'_ref'],'tri',9),dt)
  for s,src in enumerate(sources):
   for j,y in enumerate([*filters(q[k][s],src),candidate(q[k][s],src,float(r['km']))[0]]):
    peakslog.append(dict(key=k,role=r['role'],source=src,method=methods[j],**match(high,peaks(y,2*dt))))
 write('peak_check.csv',peakslog)
if __name__=='__main__':parts();prior()
~~~~~

## 早期/离线验证-03/method.py

原文 SHA-256 ef93e4d9a9b84d205b0b25c7f93441a72e43fd99558034393d0f40e25acd5bb5

~~~~~python
from project import *
from scipy.linalg import solve_banded
from scipy.ndimage import gaussian_filter1d
from diffuse import smooth,sections,variation,pair,paths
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
def apply(y,config,cache=None):
 if len(y)<2 or not np.all(np.isfinite(y)):raise ValueError('invalid segment')
 if cache is None:cache={}
 base,wide,radius,cutoff,t,power=config
 if base not in cache:cache[base]=smooth(y,'tri',base)
 if t==0:return cache[base]
 k=(wide,radius)
 if k not in cache:cache[k]=strength(y,radius,wide)
 slope=cache[k]
 rate=t/(1+(slope/cutoff)**power)
 ans=relax(cache[base],rate)
 assert np.allclose(y[[0,-1]],ans[[0,-1]],atol=1e-6,rtol=0) and variation(ans)<=variation(y)+1.e-6
 return ans
def predict(y,src,models):
 cache={}
 return dict(tri9=apply(y,[9,0,0,0,0,0],cache),prior=paths(y,[load(two/'models.json')[src]['local']])[0],
             fixed=apply(y,models[src]['fixed'],cache),gate=apply(y,models[src]['gate'],cache))
def tests():
 y=np.random.default_rng(104).integers(-5,11,503).astype(float)
 records=[]
 for arr in [np.array([1.,2.]),np.full(140,-12.),np.linspace(12.,-7.,31),np.repeat([-3.,4.,45.],30),y]:
  for cfg in [[7,21,5,2.,28,6],[9,41,10,3.,100,4],[9,0,0,0,0,0]]:
   p=apply(arr,cfg)
   assert np.allclose(p,apply(arr[::-1],cfg)[::-1],atol=1e-7)
   assert np.allclose(p,apply(arr+100,cfg)-100,atol=1e-7)
   assert min(p)>=min(arr)-1e-7 and max(p)<=max(arr)+1e-7
   if variation(arr)<=abs(arr[0]-arr[-1])+1e-6:assert abs(variation(p)-variation(arr))<1e-6
 try:apply(np.array([1.,np.nan,3.]),cfg)
 except ValueError:return
 raise AssertionError
if __name__=='__main__':tests()
~~~~~

## 早期/离线验证-03/project.py

原文 SHA-256 3e72d50ed699c95262d4e26d07add88e567d20ea39c1b714375a5b7c524ade14

~~~~~python
from pathlib import Path as P
import sys,os
base3=P(__file__).resolve().parent
home=base3.parents[1] if (base3.parents[1]/'index.json').is_file() else P(os.environ['TRACKS_DIR'])
two=home/'高程研究'/'离线验证-02'
sys.path.insert(0,str(two))
from common import *
os.chdir(base3)
assert base3.resolve()==base3 and two.resolve()==two and root==home
~~~~~

## 早期/离线验证-03/run.py

原文 SHA-256 cca08147b6c538c4a559c86892d867261aa16a543f792cd7483b5c26f6b90b17

~~~~~python
from method import *
import predict as provider,sample
from lock import verify
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
methods=['tri9','prior','gate','conservative','urban']
def setup():
 provider.setup()
 for group in [two,base3]:
  for f in (group/'tiles'/'下载记录').glob('*.json'):
   s,_,x,y=f.name.split('.')[0].split('_')
   tile=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][int(s)]/f.name[2:-5]
   info=load(f)
   sample.manifest[int(s),int(x),int(y)]={'文件':str(tile),'sha256':info['sha256'],'nodata':info['nodata']}
@lru_cache(None)
def config():return load('params.json'),load(two/'models.json')
def filters(y,src):
 m,oldc=config();par=m[src]['gate'];cache={}
 def proc(q):return apply(y,q,cache)
 t=proc([9,0,0,0,0,0]);p=paths(y,[oldc[src]['local']])[0];g=proc(par)
 # Same slope estimator, extra smoothing on flat terrain only.
 c=proc([9,*par[1:]])
 # Fixed stronger negative control for very low gradients, never selected as primary.
 u=proc([9,51,10,1.25,45.,6])
 return np.stack([t,p,g,c,u])
def one(k):
 ar={c:q[c] for p in ['profiles','extra'] for q in [np.load(old/p/(k+'.npz'))] for c in q if c=='20' or c.startswith(('phase','shift','density','wave','simplify'))}
 pred=[]
 for case,a in ar.items():
  b=[]
  for s,src in enumerate(sources):
   v=filters(a[s],src);b.append([pair(z,variation(z)) for z in v])
  pred.append(b)
 return list(ar),np.array(pred)
def main():
 verify();a=[]
 with ProcessPoolExecutor(6) as ex:
  for i,(names,p) in enumerate(ex.map(one,ids)):
   a.append(p)
   if i%100==99:print(i+1,flush=True)
 p=np.array(a);assert p.shape==(548,17,2,len(methods),2)
 b=np.load(two/'all_predictions.npz')
 assert list(b['case'])==names and list(b['idx'])==ids
 for j,key in enumerate(['tri9','local']):
  assert np.allclose(p[:,:,:,j],b['pred'][:,:,:,list(b['method']).index(key)],rtol=0,atol=1e-6)
 assert np.max(abs(np.diff(p,axis=-1)-np.diff(p[:,:,:,:1],axis=-1)))<1e-5
 np.savez('all.npz',idx=ids,methods=methods,cases=names,pred=p)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-03/sample_routes.py

原文 SHA-256 e15ae8fb802aabffeb735a3fcca7f1ffc33abfb82cbf55d602c8bd94f78931d9

~~~~~python
from run import *
import french,dutch,france
from PIL import Image
def ahn_raster():
 tiles={}
 for r in get('ahn.csv'):
  i,j=int(r['i']),int(r['j'])
  assert sha(r['file'])==r['sha256']
  with Image.open(r['file']) as im:
   meta=im.tag_v2
   assert im.size==(1000,1000) and im.mode=='F'
   assert meta[33550][:2]==(2.,2.) and meta[33922][3:5]==(2000*i,2000*(j+1))
   assert 28992 in meta[34735] and float(meta[42113])>1e30
   a=np.array(im);a[abs(a)>1e6]=np.nan
   tiles[i,j]=a
 return tiles
def ahn(p,tiles):
 x,y=dutch.rd(p).T/2-.5
 i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 z=np.zeros(len(x))
 for a in (0,1):
  for b in (0,1):
   w=(1-abs(x-i-a))*(1-abs(y-j-b))
   for l,m in np.unique(np.column_stack([(i+a)//1000,(j+b)//1000]),axis=0):
    idx=((i+a)//1000==l)&((j+b)//1000==m)&(w>1.e-9)
    if idx.any():z[idx]+=w[idx]*tiles[l,m][999-(j[idx]+b)%1000,(i[idx]+a)%1000]
 return z
def rge(k,p):
 z=[]
 for r in get('ign.csv'):
  if r['index']!=k:continue
  assert sha(r['path'])==r['sha256'] and int(r['start'])==len(z)
  for q in load(r['path'])['elevations']:
   assert q['measures'][0]['source_name']=='RGE Alti IGN' and q['z']==q['measures'][0]['z']
   assert np.max(abs(p[len(z)]-[q['lon'],q['lat']]))<1.e-6
   z.append(q['z'])
 assert len(z)==len(p)
 return np.array(z)
def family(k):
 if k.startswith('NL'):return 'Rotterdam'
 if k.startswith('AL'):return 'Alsace'
 if k.startswith('L'):return 'EcoTrail Paris'
 return next(r['event'] for r in rows if r['index']==k)
def build(nl):
 spec=verify();setup();tracks=french.tracks()
 if nl:
  tracks.update(dutch.tracks());tiles=ahn_raster()
 log=[];bundle={}
 for k,xy in tracks.items():
  points=france.points(xy)
  z=ahn(points,tiles) if k.startswith('NL') else rge(k,points)
  z[(z<-50)|(z>7000)]=np.nan
  a=np.array([sample.sample(points[::2],s) for s in (0,1)])
  assert np.isfinite(a).all(),k
  bundle[k]=a;bundle[k+'_reference']=z;bundle[k+'_points']=points
  bundle[k+'_methods']=np.stack([filters(a[s],src) for s,src in enumerate(sources)])
  length=dist(xy)[-1]
  meta=dict(key=k,family=family(k),group=next(t for t,keys in spec['sample_plan'].items() if k in keys),km=length/1000,max_gap=np.diff(dist(xy)).max(),reference_n=len(z),invalid=(~np.isfinite(z)).sum(),jump_n=sum(abs(np.diff(z))>30),step=length/(len(z)-1))
  log.append(meta)
  print(k,round(length/1000,1),meta['invalid'],meta['jump_n'])
 write('routes.csv',log);np.savez('sampled.npz',**bundle)
if __name__=='__main__':build('partial' not in sys.argv)
~~~~~

## 早期/离线验证-03/sparse.py

原文 SHA-256 2b8b11445b0012a9912000f0a1b9014d4c79f24628af0c1519de09c7cc9100a8

~~~~~python
from project import *
from dutch import tracks
from french import tracks as fr
from scipy.spatial import cKDTree
def audit():
 groups={**tracks(),**{k:v for k,v in fr().items() if k.startswith('AL')}}
 # Segment spacing on original GPX, and short-line coverage in either direction.
 abc={}
 xyz={}
 for k,p in groups.items():
  d=dist(p);step=np.diff(d);dt=d[-1]/round(d[-1]/20)
  for b in range(round(d[-1]/20)//25):
   mask=(d[:-1]<dt*25*(b+1))&(d[1:]>dt*25*b)
   abc[k,str(b)]=max(step[mask])
  a,c=np.radians(grid(p,20).T)
  xyz[k]=6371000*np.stack([np.cos(c)*np.cos(a),np.cos(c)*np.sin(a),np.sin(c)],axis=1)
 log=[]
 for k,p in xyz.items():
  for j,t in xyz.items():
   if k>=j or k[:2]!=j[:2]:continue
   log.append(dict(a=k,b=j,fraction_a_within_50=np.mean(cKDTree(t).query(p)[0]<=50),fraction_b_within_50=np.mean(cKDTree(p).query(t)[0]<=50)))
 write('road_overlap.csv',log)
 a=get('blocks.csv');out=[]
 for family in ['Alsace','Rotterdam']:
  for s in sources:
   for m in ['tri9','gate','guarded','urban']:
    for gap in [50,100,500,2000]:
     z=[float(r['worst']) for r in a if r['family']==family and r['source']==s and r['method']==m and r['span']=='80' and r['kind']=='flat' and abc[r['key'],r['index']]<=gap]
     out.append(dict(family=family,source=s,method=m,max_gap=gap,n=len(z),mean=np.mean(z) if z else ''))
 write('sparse.csv',out)
if __name__=='__main__':audit()
~~~~~

## 早期/离线验证-03/tiles.py

原文 SHA-256 74a6bd2da714e59fbf8d0663ad6f38b2ba6d0fde51a15a02001c9c9b3a9f05ab

~~~~~python
from project import *
import aux_fetch as af
af.work=base3/'tiles'
af.out=[af.work/'aw3d30-v3.2',af.work/'nasadem-hgt-v001']
if __name__=='__main__':
 af.init()
 jobs=[(s,x,y) for x,y in load('need.json') for s in [0,1]]
 with af.cf.ThreadPoolExecutor(6) as ex:list(ex.map(af.task,jobs))
 assert all((af.out[s]/af.tile(x,y)).exists() for s,x,y in jobs)
~~~~~

## 早期/离线验证-03/trial.py

原文 SHA-256 1c6934f8994dc1d78808a4dc559da63d533bf1349e5f999bebd2b7c55ec5dbe0

~~~~~python
"""Offline, read-only GPX trial. Both sources are kept separate."""
from measure import *
import argparse
def trial(path):
 setup();verify()
 if sha('guard.py')!=load('explore.json')['sha256']:raise ValueError('model version')
 ar=provider.segments(path);output={}
 for s,name in enumerate(sources):
  totals=np.zeros((len(methods),2));log=[]
  try:
   for index,xy in enumerate(ar):
    km=dist(xy)[-1]/1000
    y=sample.sample(grid(xy,20),s)
    if not np.isfinite(y).all():raise ValueError('NoData')
    g,d,w=candidate(y,name,km)
    v=[pair(u,variation(u)) for u in [*filters(y,name),g]]
    totals+=v;log.append(dict(segment=index+1,km=km,proxy_m_per_km=d,extra_filter_weight=w,up_down_m=dict(zip(methods,v))))
   output[name]=dict(up_down_m=dict(zip(methods,totals.tolist())),segments=log)
  except (OSError,ValueError) as e:output[name]=dict(error=str(e))
 return output
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('gpx',type=P)
 try:v=trial(p.parse_args().gpx)
 except Exception as e:sys.exit(str(e))
 print(json.dumps(v,ensure_ascii=False,indent=1))
 sys.exit(int(all('error' in r for r in v.values())))
~~~~~

## 早期/离线验证-03/verify3.py

原文 SHA-256 87e7f28f63dd7fa212f0ebd9b9172969cf7b3ea15c2bc4eb2f4d092e9876e355

~~~~~python
from measure import *
from trial import trial
import subprocess,shutil
from datetime import datetime
def check():
 verify()
 for k,h in load('manifest.json').items():
  p=base3/k;assert p.is_relative_to(base3) and p.resolve()==p and sha(p)==h,k
 for r in get('road.csv'):
  p=root/r['file'];p=p if p.exists() else base3/r['file']
  assert sha(p)==r['hash']
  cli=trial(p)
  for t in get('totals.csv'):
   if t['span']=='80' and t['key']==r['key']:
    u,d=cli[t['source']]['up_down_m'][t['method']]
    assert abs(u-float(t['up']))<.01 and abs(d-float(t['down']))<.01
 for r in get('ign.csv'):assert sha(r['path'])==r['sha256']
 for r in get('ahn.csv'):assert sha(r['file'])==r['sha256']
 cases=np.load('all.npz');p=cases['pred'];w=np.load('guarded.npz')['results']
 z=np.concatenate([p,w[:,:,:,None,:2]],axis=3)
 assert z.shape==(548,17,2,6,2) and np.isfinite(z).all()
 assert np.max(abs(np.diff(z,axis=-1)-np.diff(z[:,:,:,:1],axis=-1)))<1e-5
 tests()
 for s,src in enumerate(sources):
  for k in ('AL42','AL10','NL10','NL42','311'):
   y=np.load('sampled.npz')[k][s]
   assert np.allclose(filters(y,src),filters(y[::-1],src)[:,::-1],atol=1e-6,rtol=0)
   assert np.allclose(candidate(y,src,40)[0],candidate(y[::-1],src,40)[0][::-1],atol=1e-6,rtol=0)
 print('Verified manifest, raw road GPX, terrain, 548 x 17 x 2 x 6 endpoint checks and reversals.')
def replay():
 out=base3.with_name('复算03-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
 assert out.resolve()==out and out.parent==base3.parent and not out.exists()
 out.mkdir();print('Output',out,flush=True)
 for k in load('manifest.json'):
  src=base3/k
  if src.suffix=='.py' or k.startswith(('ahn/','ign/','tiles/')) or k in ['ign.csv','ahn.csv','road.csv','explore.json','freeze.json']:
   p=out/k;p.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,p)
 for r in get('road.csv'):
  if not (root/r['file']).exists():
   dst=out/r['file'];dst.parent.mkdir(exist_ok=True);shutil.copyfile(base3/r['file'],dst)
 for cmd in ['fit','run','guard','sample_routes','measure','evaluate','sparse','viewer3']:
  subprocess.run([sys.executable,'-B',cmd+'.py'],cwd=out,env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1'),check=True)
 for f in ['params.json','totals.csv','aggregate.csv','decision.csv','official.csv','drift.csv','density.csv','peak_check.csv','blocks.csv','低起伏对照.html']:
  assert sha(out/f)==sha(base3/f),f
 print('All 10 output checks identical.')
if __name__=='__main__':
 if not __debug__:sys.exit('Run without -O')
 check()
 if '--full' in sys.argv:replay()
~~~~~

## 早期/离线验证-03/viewer3.py

原文 SHA-256 ca26c07eb2142dd14ecc3b481a1700f2ec08fc5835bb42cdc3a77d24ccbfb4a2

~~~~~python
from measure import *
def page():
 x=np.load('sampled.npz');ar=[];blocks=get('blocks.csv')
 for r in get('routes.csv'):
  k=r['key'];z=x[k+'_reference'];obj=dict(title=r['family']+' · '+k+' · %.1f km'%float(r['km']),km=float(r['km']))
  valid={int(q['index']):q['kind'] for q in blocks if q['key']==k and q['span']=='80' and q['source']=='JAXA' and q['method']=='tri9'}
  n=(len(z)-1)//50;obj['kinds']=[valid.get(i,'gap') for i in range(n)]
  ref=np.full(len(z),np.nan)
  for i in valid:
   j=i*50;start=max(0,j-4)
   ref[j:j+51]=smooth(z[start:j+55],'tri',9)[j-start:j-start+51]
  if len(valid)==n and np.isfinite(z).all():ref=smooth(z,'tri',9)
  obj['ref']=[round(e,2) if np.isfinite(e) else None for e in ref]
  for s,src in enumerate(sources):
   for m,y in zip(methods,x[k+'_methods'][s]):obj[src+m]=y.round(2).tolist()
   obj[src+'guarded']=candidate(x[k][s],src,float(r['km']))[0].round(2).tolist()
  ar.append(obj)
 ar.sort(key=lambda r:0 if 'AL42' in r['title'] else 1 if 'NL' in r['title'] else 2)
 h="""<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>低起伏路段对照</title>
 <style>body{background:#eff4f6;color:#16314b;font:15px/1.6 system-ui,'Microsoft YaHei';max-width:1120px;margin:auto;padding:3vw}header{font-weight:700;color:#087466;letter-spacing:.1em}h1,h3,p{margin:6px 0 12px}section{padding:2vw;background:white;border-radius:14px;margin:18px 0}button,select{background:white;color:#14374d;padding:7px;max-width:100%;font:inherit;border:1px solid #99b4c0;border-radius:6px;margin:4px}button{cursor:pointer}canvas{width:100%;height:275px;display:block}input{width:100%;accent-color:#087466}small{color:#455c70}#bars{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px}#bars div{flex:1;background:#f5f8fa;min-width:150px;padding:12px}#bars b{font-size:20px}.swatch{padding:3px;color:#123851}</style>
 <header>离线高程研究　/　03</header><h1>平路上多算了多少爬升？</h1><p>比较同一轨迹上的地形参考、九点三角窗和候选算法。每段约 500 米，参考爬升与下降之和不超过 10 米的区间以浅绿标出。</p>
 <section><select id="route" aria-label="路线"></select><select id="source" aria-label="高程来源"><option>JAXA</option><option>NASADEM</option></select><select id="algo" aria-label="候选方案"><option value="gate">坡度自适应</option><option value="guarded">整段起伏限制</option><option value="conservative">九点窗后局部平滑</option><option value="urban">强平滑对照</option><option value="prior">上一轮局部扩散</option></select>
 <div id="bars"></div><small>上方为全程累计升降，单位米。地形参考缺测时留空。卡片使用厘米精度剖面复算，以统计表原精度为准。</small>
 <h3>沿线海拔</h3><canvas id="plot"></canvas><h3>分段累计爬升</h3><canvas id="asc" style="height:172px"></canvas><div id="cursor"></div>
 <p><span class="swatch" style="background:#e0f5eb">低起伏</span>　<span class="swatch" style="background:#e3e7ed">参考无效</span>　横轴为公里，纵轴为米。仅展示完整分段的爬升对照。</p>
 <button id="zoom">放大至 3 公里</button><button id="worst">最大爬升偏差段</button><input type=range id="pan" value=500 min=0 max=1000 aria-label="平移"><small id="hint"></small></section>
 <p>不同数据源的垂直基准可能不同。桥梁、隧道和道路边坡可能偏离地形表面，灰色区间不参与误差计分。参考来源 © IGN France RGE ALTI 和荷兰 PDOK AHN。</p>
 <script>const R=DATA,$=s=>document.getElementById(s),colors=['#19374a','#bc5b22','#00786f']; R.forEach(r=>$('route').add(new Option(r.title)));let zoom=false;
 function gain(a){if(a.includes(null))return null;let u=0,d=0;for(let j=1;j<a.length;j++){let v=a[j]-a[j-1];if(v>0)u+=v;else d-=v}return[u,d]}
 function state(){let r=R[$('route').selectedIndex],s=$('source').value,v=[r.ref,r[s+'tri9'],r[s+$('algo').value]],blocks=r.kinds.map((k,i)=>v.map((a,j)=>{let n=j?25:50;return gain(a.slice(i*n,i*n+n+1))?.[0]??null}));return {r,v,blocks}}
 function draw(mx){let {r,v,blocks}=state(),n=blocks.length,len=zoom?Math.min(6,n):n,b=Math.round((n-len)*$('pan').value/1000),end=b+len,T=r.km*50/(r.ref.length-1),labels=['地形参考','九点三角窗',$('algo').selectedOptions[0].text];
 $('pan').disabled=!zoom;$('zoom').textContent=zoom?'查看全程':'放大至 3 公里';$('bars').replaceChildren();
 v.forEach((a,j)=>{let g=gain(a),d=document.createElement('div');d.style.color=colors[j];d.innerHTML=labels[j]+'<br><b>'+(g?'↑ '+g[0].toFixed(1)+'　↓ '+g[1].toFixed(1):'—　缺测')+'</b>';$('bars').append(d)});
 for(let mode of [0,1]){let can=$(mode?'asc':'plot'),w=can.clientWidth,h=can.clientHeight,k=window.devicePixelRatio,c=can.getContext('2d');can.width=w*k;can.height=h*k;c.scale(k,k);
 let vals=mode?blocks.slice(b,end).flat():v.flatMap((a,j)=>a.slice(b*(j?25:50),end*(j?25:50)+1));vals=vals.filter(t=>t!==null);
 let lo=mode?0:Math.floor(Math.min(...vals)-1),hi=Math.ceil(Math.max(...vals)+1),X=i=>46+(i-b)/len*(w-69),Y=z=>h-29-(h-43)*(z-lo)/(hi-lo);
 for(let i=b;i<end;i++){let t=r.kinds[i];c.fillStyle=t=='gap'?'#e3e7ed':t=='flat'?'#e0f5eb':'#fff';c.fillRect(X(i),12,X(i+1)-X(i),h-41)}
 c.font='11px system-ui';for(let i=0;i<=4;i++){let z=lo+(hi-lo)*i/4;c.fillStyle='#cbdae0';c.fillRect(45,Y(z),w-68,1);c.fillStyle='#476171';c.fillText(z.toFixed(1),0,Y(z)+4);c.fillText(((b+len*i/4)*T).toFixed(1),X(b+len*i/4)-10,h-8)}
 v.forEach((a,j)=>{c.strokeStyle=colors[j];c.fillStyle=colors[j];c.lineWidth=1.7;c.beginPath();let prev=false;
 if(mode){for(let i=b;i<end;i++){let val=blocks[i][j],dx=(w-69)/len/3;if(val!==null)c.fillRect(X(i)+dx*j,Y(val),dx*.9,Y(0)-Y(val))}}
 else {let q=j?25:50;for(let i=b*q;i<=end*q;i++){if(a[i]===null){prev=false;continue}if(prev)c.lineTo(X(i/q),Y(a[i]));else c.moveTo(X(i/q),Y(a[i]));prev=true}c.stroke()}});
 let focus=mx===undefined?b+len/2:Math.min(end-.001,Math.max(b,b+(mx-46)*len/(w-69)));let i=Math.floor(focus);c.fillStyle='#17394f';c.fillRect(X(focus),12,1,h-41);$('cursor').textContent=(i*T).toFixed(2)+'–'+((i+1)*T).toFixed(2)+' km　爬升　'+labels.map((l,j)=>l+' '+(blocks[i][j]??NaN).toFixed(1).replace('NaN','—')+' m').join('　')}
 $('hint').textContent=r.title.includes('NL')?'荷兰路线可能经过桥梁，部分原始点距较长。':'法国参考来自沿线约 10 米间距的查询值。'}
 $('worst').onclick=()=>{let {r,v,blocks}=state(),z=-1,ix=0;blocks.forEach(([a,b,c],i)=>{if(r.kinds[i]!='gap'&&Math.abs(a-c)>z){z=Math.abs(a-c);ix=i}});zoom=true;$('pan').value=1000*(ix-3)/Math.max(1,blocks.length-6);draw()};
 $('zoom').onclick=()=>{zoom=!zoom;draw()};for(let i of ['pan','route','algo','source'])$(i).oninput=()=>draw();for(let i of ['plot','asc'])$(i).onpointermove=e=>draw(e.offsetX);window.onresize=()=>draw();draw()</script></html>"""
 P('低起伏对照.html').write_text(h.replace('DATA',json.dumps(ar,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')),encoding='utf8')
if __name__=='__main__':page()
~~~~~

## 早期/离线验证-04/audit4.py

原文 SHA-256 f8dd6c17a707e1d45ef488e00b70d1c423f790b27fd21a08f471d42595599676

~~~~~python
from check4 import *
from terrain_eval import peaks,match
from scipy.spatial import cKDTree
import tracemalloc,platform,scipy
os.chdir(here)
params=load('settings.json')
def audit():
 check();db=np.load(old/'timing_points.npz');z=np.load('sealed.npz');co=np.load(data/'coords.npz')
 train=[(r['key'],co[r['key']]) for r in get(two/'regions.csv') if r['role']=='fit']
 o=[];a=[]
 for r in get('selected.csv'):
  k=r['key'];p=france.points(db[k]);ref=rge(k,p);sc=[111200*np.cos(np.deg2rad(p[0,1])),111200]
  tree=cKDTree(p*sc)
  ov,j=max((max(np.mean(tree.query(q*sc)[0]<50),np.mean(cKDTree(q*sc).query(p*sc)[0]<50)),j) for j,q in train)
  o.append(dict(key=k,fit_overlap=ov,nearest=j if ov else '',points=len(p),invalid=sum(ref< -500),km=dist(p)[-1]/1000))
  if ref.min()< -500:continue
  true=peaks(smooth(ref,'tri',9),10)
  for name,u in zip(names,z[k]):a.append(dict(key=k,method=name,**match(true,peaks(u,20))))
 write('independence.csv',o);write('extrema.csv',a)
 print('km',sum(r['km'] for r in o if not r['invalid']),max(r['fit_overlap'] for r in o))
 b=[]
 for name in names:
  t=[r for r in a if r['method']==name]
  sums={s:sum(r[s] for r in t) for s in ('true','hit','predicted','short','short_hit')}
  b.append(dict(method=name,**sums,recall=sums['short_hit']/sums['short'],precision=sums['hit']/sums['predicted']))
 write('peak_rates.csv',b)
 def vals(m):return np.array([float(r['mae']) for r in get('terrain.csv') if r['span']=='80' and r['method']==m])
 for m in ('J9','Jgate','N9'):
  d=vals('adaptive')-vals(m);print(m,d.mean(),ci(d),sum(d<0))
 for m in ('J9','N9','adaptive'):print(m,np.mean([float(r['mae']) for r in get('partial.csv') if r['method']==m]))
 ext=np.load(two/'external.npz');out=[]
 for r in get(two/'new_index.csv'):
  k=r['id'];t=np.array([float(r['official_up']),float(r['official_down'])])
  for name,u in zip(names,totals(curves(ext[k],params)[0])):
   out.append(dict(id=k,series=r['series'],method=name,up=u[0],down=u[1],ref_up=t[0],ref_down=t[1],L=max(abs(u-t)/np.clip(.03*t,10,100))))
 write('extended.csv',out)
 q=np.load(three/'sampled.npz');scores=defaultdict(list)
 for r in get(three/'routes.csv'):
  if r['group']!='road':continue
  k=r['key'];y=sections(curves(q[k],params)[0])
  for t in get(three/'blocks.csv'):
   if t['key']==k and t['span']=='80' and t['source']=='JAXA' and t['method']=='tri9':
    e=abs(y[:,int(t['index'])]-[float(t['ref_up']),float(t['ref_down'])]).max(-1)
    scores[r['family'],'flat' if t['kind']=='flat' else 'other'].append(e)
 write('road.csv',[dict(family=f,kind=c,n=len(v),**dict(zip(names,np.mean(v,0)))) for (f,c),v in scores.items()])
 a=np.load('primary.npz')['p'][:,0];t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get('routes.csv') if r['method']=='J9'])
 out=[]
 for m,name in enumerate(names):
  e=abs(a[:,m]-t);w=e.max(1);b=t[:,0]>=5000
  out.append(dict(method=name,n=sum(b),passed=sum((e[b]<=np.clip(.03*t[b],10,100)).all(1)),over500=sum(w[b]>=500),up_mape=np.mean(e[:,0]/t[:,0]),down_mape=np.mean(e[:,1]/t[:,1]),worst=rows[w.argmax()]['id'],max=w.max()))
 write('high.csv',out)
 bench=[np.load(old/'profiles'/(k+'.npz'))['20'] for k in ids]
 start=time.perf_counter();replay=np.stack([totals(curves(h,params)[0]) for h in bench]);elapsed=time.perf_counter()-start
 assert np.allclose(a,replay,atol=1e-6,rtol=0)
 tracemalloc.start();h=max(bench,key=lambda h:h.shape[1]);curves(h,params);peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
 print(elapsed,peak)
 if not P('bench.json').exists():dump('bench.json',dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,seconds=elapsed,profiles=len(bench),max_points=h.shape[1],peak_bytes=peak))
if __name__=='__main__':audit()
~~~~~

## 早期/离线验证-04/check4.py

原文 SHA-256 4595e592d5633422aa79bcaa0d41632b701adb93df77cbd600164e1e71157e66

~~~~~python
from relief import *
import france
from sample_routes import rge
os.chdir(here)
def check():
 f=load('freeze.json')
 for k,v in f['sha256'].items():assert sha(k)==v,k
def ci(a):
 a=np.asarray(a);rng=np.random.default_rng(2404)
 return np.quantile(a[rng.integers(len(a),size=(10000,len(a)))].mean(1),[.025,.975])
def terrain():
 db=np.load(old/'timing_points.npz');pred=np.load('sealed.npz');out=[];detail=[];summary=[];partial=[]
 for r in get('selected.csv'):
  k=r['key'];p=france.points(db[k]);ref=rge(k,p);bad=(~np.isfinite(ref))|(ref< -500);ref=ref.astype(float);ref[bad]=np.nan
  for span in [40,80,120]:
   t=target(ref,span);b=sections(pred[k]);e=abs(b-t).max(-1)
   for i,name in enumerate(names):
    if span==80:partial.append(dict(key=k,method=name,bad=bad.sum(),valid=np.isfinite(e[i]).sum(),n=len(t),mae=np.nanmean(e[i])))
    if bad.any():continue
    out.append(dict(key=k,event=r['event'],span=span,method=name,n=len(t),jumps=int(sum(abs(np.diff(ref))>30)),mae=e[i].mean(),p90=np.percentile(e[i],90),route_err=abs(b[i].sum(0)-t.sum(0)).max()))
    if span==80:
     for j,v in enumerate(t):
      detail.append(dict(key=k,block=j,method=name,kind='flat' if sum(v)<=10 else 'rolling' if sum(v)<=40 else 'steep',ref_up=v[0],ref_down=v[1],up=b[i,j,0],down=b[i,j,1],error=e[i,j]))
 write('partial.csv',partial);write('terrain.csv',out);write('blocks.csv',detail)
 for span in [40,80,120]:
  for name in names:
   def vals(m):return np.array([r['mae'] for r in out if r['span']==span and r['method']==m])
   a=vals(name);b=vals('N9');lo,hi=ci(a-b)
   summary.append(dict(span=span,method=name,n=len(a),mae=a.mean(),pct=100*(a.mean()/b.mean()-1),lo=lo,hi=hi,wins=sum(a<b)))
 write('physical.csv',summary)
 strat=[]
 for tag in ['flat','rolling','steep']:
  for m in names:
   by=defaultdict(list)
   for r in detail:
    if r['kind']==tag and r['method']==m:by[r['key']].append(r['error'])
   strat.append(dict(tag=tag,method=m,n=len(by),blocks=sum(map(len,by.values())),mae=np.mean([np.mean(v) for v in by.values()])))
 write('by_kind.csv',strat)
def stats(d,ref):
 e=abs(d);w=e.max(-1);q=np.max(e/np.clip(.03*ref,10,100),axis=-1)
 return dict(n=len(w),passes=sum(q<=1),rate=np.mean(q<=1),excellent=sum(np.all(e<=np.clip(.02*ref,5,50),axis=-1)),outside=sum(np.any(e>np.clip(.05*ref,15,150),axis=-1)),mae=w.mean(),median=np.median(w),p90=np.percentile(w,90),p95=np.percentile(w,95),maximum=w.max(),bias_up=d[:,0].mean(),bias_down=d[:,-1].mean())
def evaluate():
 db=np.load('primary.npz');p=db['p'];cases=list(db['cases']);pool=pools()
 ref=np.array([[float(pool[r['id']][k]) for k in ('官方爬升米','官方下降米')] for r in rows])
 assert [r['index'] for r in rows]==list(db['ids'])
 out=[];res=[];stress=[];d=p[:,0]-ref[:,None];L=(abs(d)/np.clip(.03*ref[:,None],10,100)).max(-1)
 fam=np.array([r['family'] for r in rows]);events=np.array([r['event'] for r in rows])
 gap=abs(p[:,0,0]-p[:,0,1]).max(-1)
 for m,name in enumerate(names):
  passed=L[:,m]<=1
  for i,r in enumerate(rows):
   out.append(dict(**r,method=name,ref_up=ref[i,0],ref_down=ref[i,1],up=p[i,0,m,0],down=p[i,0,m,1],delta_up=d[i,m,0],delta_down=d[i,m,1],L=L[i,m],gap=gap[i]))
  def rates(a,g):return np.array([np.mean(a[g==k]) for k in sorted(set(g))])
  x=rates(passed,fam);lo,hi=ci(x-rates(L[:,1]<=1,fam))
  res.append(dict(group='all',method=name,**stats(d[:,m],ref),families=len(x),family_rate=x.mean(),event_rate=rates(passed,events).mean(),lo=lo,hi=hi))
  bins=defaultdict(list)
  for i,r in enumerate(rows):
   for k in ['region','platform','part']:bins[k+'='+r[k]].append(i)
   bins['gap='+str(np.searchsorted([25,50,100],gap[i]))].append(i)
   bins['km='+str(np.searchsorted([15,40,80],float(r['km'])))].append(i)
   bins['density='+str(np.searchsorted([10,30,60],ref[i,0]/float(r['km'])))].append(i)
  for key,j in bins.items():res.append(dict(group=key,method=name,**stats(d[j,m],ref[j])))
  for label,cs,limit in [('phase',cases[1:4],10),('location',['shift3','shift-3','wave'],30),('density',['density10','density20'],45),('stress',['shift5','shift-5','shift10','shift-10','simplify3','simplify10','density50','density100'],None)]:
   delta=abs(p[:,[cases.index(c) for c in cs],m]-p[:,0:1,m]).max((1,2))
   stress.append(dict(method=name,case=label,p90=np.percentile(delta,90),maximum=delta.max(),limit=limit))
 write('routes.csv',out);write('metrics.csv',res);write('stability.csv',stress)
 db=np.load('maps.npz');p=db['p'];assert list(db['ids'])==[r['index'] for r in tim]
 lab=np.array([float(r['timing_up']) for r in tim]);good=np.isfinite(p).all((1,2));a=[]
 write('map_details.csv',[dict(id=r['id'],key=r['index'],event=r['event'],timing_up=lab[i],screened=r['screened'],**dict(zip(names,p[i,:,0]))) for i,r in enumerate(tim)])
 for tag,mask in [('all',good),('screened',good & np.array([r['screened']=='1' for r in tim]))]:
  for m,name in enumerate(names):
   e=p[mask,m,0]-lab[mask];a.append(dict(group=tag,method=name,n=len(e),passes=sum(abs(e)<=np.clip(.03*lab[mask],10,100)),mae=abs(e).mean(),p90=np.percentile(abs(e),90),bias=e.mean()))
 write('maps.csv',a)
if __name__=='__main__':check();evaluate();terrain()
~~~~~

## 早期/离线验证-04/expand.py

原文 SHA-256 a362a7c4021e7dbf577a40034a84cc9a64e9aa4eb9b90c60470dfc60d0863644

~~~~~python
from station import *
from run import setup,sample
import france
os.chdir(here)
def collect():
 setup();xy=np.load(old/'timing_points.npz');bundle={}
 for i,r in enumerate(tim):
  k=r['index'];p=xy[k]
  bundle[k]=np.array([sample.sample(p,s) for s in (0,1)])
  if i%200==0:print(i,flush=True)
 np.savez_compressed('timing.npz',**bundle)
def select():
 from scipy.spatial import cKDTree
 xyz=np.load(old/'timing_points.npz')
 co=np.load(data/'coords.npz')
 hist=[co[r['key']] for r in get(two/'regions.csv')+get(three/'routes.csv') if r['key'].isdigit() and int(r['key'])<600]
 hist.extend(xyz[k] for k in ['137','313','636'])
 seen={'EcoTrail Paris'};picked=[]
 for r in sorted(tim,key=lambda r:abs(float(r['km'])-16)):
  if r['region']!='法国' or r['event'] in seen or not 7<float(r['km'])<55:continue
  k=r['index'];p=xyz[k]
  if not (-5<p[0,0]<9.7 and 42<p[0,1]<51.2):continue
  scale=[111200*np.cos(np.deg2rad(p[0,1])),111200]
  tree=cKDTree(p*scale)
  def frac(q):
   return max(np.mean(cKDTree(q*scale).query(p*scale)[0]<50),np.mean(tree.query(q*scale)[0]<50))
  ov=max([frac(q) for q in hist if np.linalg.norm(q[0]-p[0])<2] or [0])
  if ov>.2: continue
  hist.append(p);seen.add(r['event'])
  picked.append(dict(key=k,event=r['event'],km=r['km'],overlap=ov))
 write('selected.csv',picked);print(len(picked),sum(float(r['km']) for r in picked))
def acquire():
 xyz=np.load(old/'timing_points.npz');jobs=[]
 P('ign').mkdir(exist_ok=True)
 for r in get('selected.csv'):
  k=r['key'];p=france.points(xyz[k])
  jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 with france.ThreadPoolExecutor(4) as ex: rec=[r for r in ex.map(france.task,jobs) if r]
 write('ign.csv',rec);print(len(rec),len(jobs));assert len(rec)==len(jobs)
if __name__=='__main__':dict(select=select,collect=collect,acquire=acquire)[sys.argv[1]]()
~~~~~

## 早期/离线验证-04/freeze4.py

原文 SHA-256 13f61c5da33cabeaaab77589a6cbf8cd4cd95e201bc5c777040338383a17da09

~~~~~python
from relief import *
from concurrent.futures import ProcessPoolExecutor
import france
par=load('settings.json')
def official(k):
 a={c:q[c] for p in ['profiles','extra'] for q in [np.load(old/p/(k+'.npz'))] for c in q if c=='20' or c.startswith(('phase','shift','density','wave','simplify'))}
 return np.stack([totals(curves(h,par)[0]) for h in a.values()]),list(a)
def timing(r):
 k=r['index'];h=np.load('timing.npz')[k]
 if not np.isfinite(h).all():return None
 return totals(curves(h,par)[0])
def lock():
 with ProcessPoolExecutor(5) as ex:
  v=list(ex.map(official,ids,chunksize=5))
  p=np.stack([z[0] for z in v]);cases=v[0][1]
  ref=np.load(three/'all.npz')
  assert cases==list(ref['cases']) and list(ref['idx'])==ids
  assert np.allclose(p[:,:,:4],ref['pred'][:,:,:,[0,2]].transpose(0,1,3,2,4).reshape(548,17,4,2),atol=.001)
  np.savez('primary.npz',p=p,cases=cases,ids=ids)
  print('primary',p.shape,flush=True)
  a=list(ex.map(timing,tim,chunksize=10));print('missing',a.count(None) if not any(type(i)==np.ndarray for i in a) else sum(i is None for i in a))
  np.savez('maps.npz',p=np.stack([v if v is not None else np.full((8,2),np.nan) for v in a]),ids=[r['index'] for r in tim])
 from run import setup,sample
 setup();db=np.load(old/'timing_points.npz');result={};meta=[]
 for r in get('selected.csv'):
  k=r['key'];xy=france.points(db[k]);h=np.array([sample.sample(xy[::2],j) for j in (0,1)])
  z,f,tags=curves(h,par);result[k]=z
  meta.append(dict(**r,J_weight=f,**{s+'_'+g:np.mean(tags[j]==i) for j,s in enumerate(sources) for i,g in enumerate(groups)}))
 write('morphology.csv',meta);np.savez('sealed.npz',**result)
 files=['selected.csv','station.py','expand.py','relief.py','settings.json','freeze4.py','primary.npz','maps.npz','sealed.npz']
 dump('freeze.json',dict(utc=time.time(),sha256={f:sha(f) for f in files},primary='adaptive',baseline='N9',checks='IGN RGE 80m 500m worst-axis mean by course, paired bootstrap upper 95% below 0, minimum 5% improvement, span 40/120 no regression, official family pass drop <= 0.03, phase/location/density P90 <= 10/30/45 m. No new official sealed test => no deployment.',seed=2404))
if __name__=='__main__':lock()
~~~~~

## 早期/离线验证-04/relief.py

原文 SHA-256 97db506823d58ff2094bae17d33f32326fb2f01a92bf68ef51d6322c68fb5a01

~~~~~python
from station import *
from method import relax,apply,smooth,sections,variation,pair,gaussian_filter1d
from diffuse import target
os.chdir(here)
groups=['flat','rolling','sustained','short','steep']
names=['J9','N9','Jgate','Ngate','Jterrain','Nterrain','blend9','adaptive']
grid4=np.array([0,.5,1.5,3,6,12,30,60])
def blur(x,n=7):return gaussian_filter1d(x,n,mode='reflect')
def features(y):
 d=np.gradient(smooth(y,'tri',9))*5
 s=blur(abs(d));coh=abs(blur(d))/(s+.001)
 a=np.select([s<1.5,s>=14,coh>.82,(coh<.55)&(s>=3)],[0,4,2,3],1)
 return a,np.mean(abs(y-smooth(y,'tri',5))/(1+s*.15))
def fit():
 db=np.load(two/'terrain.npz');params=[];scores=[]
 for j in range(2):
  stats=[[] for _ in groups]
  for r in get(two/'regions.csv'):
   if r['role']!='fit':continue
   k=r['key'];y=db[k][j].astype(float);z=db[k+'_ref']
   g,_=features(y);a=smooth(y,'tri',5)
   e=abs(sections(np.array([relax(a,np.full_like(y,t)) for t in grid4]))-target(z)).max(-1)
   tags=np.array([np.bincount(g[i:i+25]).argmax() for i in range(0,len(y)-1,25)])
   for c in set(tags):stats[c].append(e[:,tags==c].mean(1))
  param=[]
  for c,vals in enumerate(stats):
   err=np.mean(vals,0);reg=err+.025*np.abs(np.log((grid4+1)/2.5))
   param.append(float(grid4[reg.argmin()]))
   for t,u,v in zip(grid4,err,reg):scores.append(dict(source=j,kind=groups[c],families=len(vals),t=t,error=u,objective=v))
  params.append(param)
 write('fit.csv',scores);return params
def curves(h,par):
 b=[];g=[];u=[];w=[];tags=[]
 for j,y in enumerate(h.astype(float)):
  kind,noise=features(y);tags.append(kind)
  b.append(smooth(y,'tri',9));g.append(apply(y,par['gate'][j]))
  u.append(relax(smooth(y,'tri',5),blur(np.array(par['terrain'][j])[kind],3)))
  w.append(1/(.3+noise)**2)
 f=np.clip(w[0]/sum(w),.25,.75)
 return np.array(b+g+u+[(b[0]+b[1])/2,f*u[0]+(1-f)*u[1]]),f,tags
def totals(z):return np.array([pair(y,variation(y)) for y in z])
if __name__=='__main__':
 par=dict(terrain=fit(),gate=[load(three/'params.json')[s]['gate'] for s in sources])
 dump('settings.json',par);print(par)
 for x in (np.arange(301.),np.zeros(301),np.random.default_rng(147).normal(size=301)):
  h=np.stack([x,x+.5]);z=curves(h,par)[0]
  assert np.allclose(z,curves(h[:,::-1],par)[0][:,::-1])
  assert np.allclose(z+37,curves(h+37,par)[0])
  assert np.all(abs(np.diff(z,axis=1)).sum(1)<=variation(x)+1e-5)
~~~~~

## 早期/离线验证-04/risk4.py

原文 SHA-256 b984dd3f85dc4fda8da2db060ca468a98885c69c43df6de8862c397467894f1b

~~~~~python
from check4 import *
def run():
 check();raw=[r for r in get('routes.csv') if r['method']=='adaptive']
 p=np.load('primary.npz')['p'];a=p[:,0];t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in raw])
 e=abs(a-t[:,None]).max(2);L=(abs(a-t[:,None])/np.clip(.03*t[:,None],10,100)).max(-1)
 high=t[:,0]>=5000;gap=abs(a[:,0]-a[:,1]).max(-1)
 w=e[:,-1];big=w>=500
 out=[]
 for i,r in enumerate(raw):
  out.append(dict(id=r['id'],event=r['event'],family=r['family'],up=t[i,0],down=t[i,1],J_up=a[i,0,0],N_up=a[i,1,0],adaptive_up=a[i,-1,0],adaptive_down=a[i,-1,1],worst=w[i],gap=gap[i],all_miss=int(L[i].min()>1),high=int(high[i]),high_miss=int(high[i]&big[i])))
 write('risk.csv',sorted(out,key=lambda r:-r['worst']))
 for b in (high,np.ones_like(high)):
  print('n',sum(b),'500m',sum(b&big),'all miss',sum(b&(L.min(1)>1)))
  for g in [25,50,100]:print(g,sum(b&(gap>g)),sum(b&big&(gap>g)))
 # Leave one family out. No event, region, official climb or absolute coordinates in features.
 f=np.array([r['family'] for r in raw]);km=np.array([float(r['km']) for r in raw])
 v=a.sum(-1);h=abs(a[:,0,0]-a[:,0,1])
 x=np.column_stack([np.log(km),np.log1p(v[:,0]/km),h/(10+v[:,0]),np.log1p(gap/km),np.log((v[:,0]+10)/(v[:,1]+10)),np.log((v[:,4]+10)/(v[:,0]+10)),np.log((v[:,5]+10)/(v[:,1]+10))])
 fam=sorted(set(f));folds=[];pick=np.zeros(len(f),int)
 for k in fam:
  tr=f!=k;te=~tr;assert not set(f[tr])&set(f[te])
  z=(x-x[tr].mean(0))/(x[tr].std(0)+1e-6)
  dist=((z[te,None,:]-z[tr][None,:,:])**2).mean(-1)
  weights=np.exp(-np.minimum(dist,50)/2)/np.array([sum(f==j) for j in f[tr]])
  cost=.5*(L[tr]>1)+.5*np.minimum(L[tr],3)/3
  pick[te]=(weights@cost).argmin(1)
  ix=np.flatnonzero(te)
  for i in ix:folds.append(dict(id=raw[i]['id'],family=k,chosen=names[pick[i]],L=L[i,pick[i]],N9=L[i,1],adaptive=L[i,-1]))
 write('held_family.csv',folds);u=L[np.arange(len(f)),pick]
 def byfamily(y):return np.array([np.mean(y[f==k]<=1) for k in fam])
 print('choice',Counter(pick),sum(u<=1),byfamily(u).mean(),ci(byfamily(u)-byfamily(L[:,1])))
 keep={r['key'] for r in get('independence.csv') if float(r['fit_overlap'])==0}
 for m in ['J9','N9','adaptive']:
  r=[float(r['mae']) for r in get('terrain.csv') if r['key'] in keep and r['span']=='80' and r['method']==m]
  print('zero overlap',len(r),m,np.mean(r))
 print('timing agreement')
 for j,s in enumerate(sources):
  y=np.load('maps.npz')['p'][:,j,0];q=np.array([float(r[s]) for r in tim]);print(s,abs(y-q).max())
if __name__=='__main__':run()
~~~~~

## 早期/离线验证-04/station.py

原文 SHA-256 a5661d025838105210eea18234f4035f8ec4aaac9e4f8c2787b9d70c48013686

~~~~~python
from pathlib import Path as P
import os,sys
here=P(__file__).resolve().parent
base=here.parents[1] if (here.parents[1]/'index.json').is_file() else P(os.environ['TRACKS_DIR'])
three=base/'高程研究'/'离线验证-03'
sys.path.insert(0,str(three))
from project import *
here=P(__file__).resolve().parent;os.chdir(here)
tim=get(old/'timing_plus.csv')
~~~~~

## 早期/离线验证-04/ui_test.py

原文 SHA-256 eeb5f54d4eb4d203c192c6a71106ef060a79419b5d38ffbcb5d64a943d2210d1

~~~~~python
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as play:
 b=play.chromium.launch(channel='msedge',headless=True)
 p=b.new_page();p.goto((Path(__file__).resolve().parent/'逐线复核.html').as_uri())
 for width in (1150,380):
  p.set_viewport_size(dict(width=width,height=720))
  for i,n in enumerate([548,52,9,7]):
   p.locator('button').nth(i).click();assert p.locator('tbody tr:visible').count()==n
  p.locator('button').first.click();p.locator('#q').fill('中国');assert p.locator('tbody tr:visible').count()==41
  p.locator('#q').fill('');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 b.close();print('UI OK')
~~~~~

## 早期/离线验证-04/verify4.py

原文 SHA-256 a6d670e73dc3487c9a19cf4593a957c31ce8620d15f7cfaa1a6d99b1af21abcb

~~~~~python
from check4 import *
def validate():
 check()
 for file,h in load('manifest.json').items():
  assert sha(file)==h,file
 a=get('risk.csv');assert len(a)==548 and sum(int(r['high_miss']) for r in a)==9
 assert len(get('map_details.csv'))==1036
 assert len(get('ign.csv'))==144
 assert sum(int(r['points']) for r in get('independence.csv'))==26117
 assert len(get('blocks.csv'))==423*8
 db=np.load('primary.npz');ref=np.load(three/'all.npz')
 assert list(db['ids'])==ids==list(ref['idx'])
 assert np.max(abs(db['p'][:,:,:4]-ref['pred'][:,:,:,[0,2]].transpose(0,1,3,2,4).reshape(548,17,4,2)))<1e-6
 t=np.load('maps.npz')['p'];assert np.isfinite(t).all()
 for j,s in enumerate(sources):assert np.max(abs(t[:,j,0]-[float(r[s]) for r in tim]))<1e-6
 for r in get('ign.csv'):assert sha(r['path'])==r['sha256']
 print('OK',here,len(load('manifest.json')))
if __name__=='__main__':validate()
~~~~~

## 早期/离线验证-04/viewer4.py

原文 SHA-256 b0cc576fcd5f8dc02c67be61661df00af938c54a68d76fe57ed7fab7849873b3

~~~~~python
from station import *
from html import escape
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>累计升降 · 逐线复核</title>
<style>body{margin:4vw auto;width:94%;max-width:1140px;color:#183446;background:#f5f7f6;font:15px/1.6 "Microsoft YaHei",sans-serif}small,b{color:#00695d}h1{margin:4px 0}button,input{font:inherit;border:1px solid #bed5d3;border-radius:6px;padding:7px 12px;background:white;margin:4px}button{cursor:pointer}button.active{background:#00695d;color:white}section{overflow:auto;max-height:66vh;background:white;border-radius:9px}table{border-collapse:collapse;width:100%;white-space:nowrap;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:10px;border-bottom:1px solid #e3ecea}th{position:sticky;top:0;background:#19384a;color:white}td:first-child,th:first-child{text-align:left}td:first-child{white-space:normal;min-width:210px;overflow-wrap:anywhere}td span{display:block;font-size:12px;color:#536676}tr:hover{background:#e4f2f1}.warn{color:#aa321d;font-weight:bold}i{display:block;height:4px;background:#c96744;margin-left:auto}</style>
<small>高程研究　/　04　·　官方原版 GPX</small><h1>哪些赛道偏差最大？</h1>
<p>各列按爬升 / 下降显示，单位为米。按双源自适应两项绝对误差的较大值降序排列。分歧取两套单源九点窗结果的最大差值。筛选使用未取整数据。</p>
<input id="q" type="search" placeholder="搜索赛事、地区或路线编号"><button class="active">全部</button><button>官方爬升 ≥ 5000 米</button><button>高爬升且偏差 ≥ 500 米</button><button>分歧 ≤ 100 米但偏差 ≥ 500 米</button><p id="count"></p>
<section><table><thead><tr><th>赛事与路线</th><th>官方</th><th>JAXA</th><th>NASADEM</th><th>双源自适应</th><th>分歧</th><th>最大偏差</th></tr></thead><tbody>"""
meta={r['id']:r for r in rows};a={(r['id'],r['method']):r for r in get('routes.csv')}
def fmt(u,v):return str(round(float(u)))+' / '+str(round(float(v)))
for r in get('risk.csv'):
 k=r['id'];w=float(r['worst']);g=float(r['gap'])
 page+=f"""<tr data-mode="0{ '1' if int(r['high']) else '' }{ '2' if int(r['high_miss']) else '' }{ '3' if g<=100 and w>=500 else '' }"><td>{escape(r['event'])}<span>{escape(meta[k]['region'])} · {escape(k)}</span></td><td>{fmt(r['up'],r['down'])}</td>"""
 for m in ('J9','N9','adaptive'):
  s=a[k,m];page+='<td>'+fmt(s['up'],s['down'])+'</td>'
 page+=f"""<td>{g:.0f}</td><td class="{'warn' if w>=500 else ''}">{w:.0f}<i style="width:{min(w/10,100)}%"></i></td></tr>"""
page+="""</tbody></table></section><p>偏差条在 1000 米处封顶。两源一致也可能共同低估，官方数字也可能存在版本差异。详见同目录研究报告。</p>
<script>
const buttons=[...document.querySelectorAll('button')],box=document.querySelector('#q'),rows=[...document.querySelectorAll('tbody tr')];let mode=0;
function draw(){let n=0;for(const row of rows){row.hidden=!row.dataset.mode.includes(String(mode))||!row.cells[0].textContent.toLowerCase().includes(box.value.trim().toLowerCase());if(!row.hidden)n++}document.querySelector('#count').textContent='显示 '+n+' / '+rows.length+' 条';buttons.forEach((b,i)=>b.classList.toggle('active',mode===i))}
buttons.forEach((b,i)=>b.onclick=()=>{mode=i;draw()});box.oninput=draw;draw()</script></html>"""
P('逐线复核.html').write_text(page,encoding='utf8')
~~~~~

## 早期/离线验证-05/align.py

原文 SHA-256 879d3cbbfaa8cd93bab79eb526b7eda54366b8d3d32e0c96a4382483f0aba512

~~~~~python
from bands import *
from scipy.spatial import cKDTree
def compare():
 d=np.load(old/'timing_points.npz');co=np.load(data/'coords.npz');labels={r['id']:r for r in get('official.csv')};matches=[]
 audit=pools();candidates=[(r,co[r['index']]) for r in rows]
 for r in tim:
  if float(r['main_overlap'])<.85:continue
  p=d[r['index']];sc=np.array([111200*np.cos(np.deg2rad(p[0,1])),111200]);tree=cKDTree(p*sc)
  for t,q in candidates:
   if abs(float(t['km'])/float(r['km'])-1)>.02 or np.linalg.norm((q[0]-p[0])*sc)>500:continue
   x=tree.query(q*sc)[0];y=cKDTree(q*sc).query(p*sc)[0]
   p95=max(np.percentile(x,95),np.percentile(y,95))
   if p95>30:continue
   a=float(labels[t['id']]['ref_up']);b=float(r['timing_up'])
   matches.append(dict(gpx=t['id'],map=r['id'],year=r['year'],gpx_year=audit[t['id']]['年份'],event=r['event'],km=t['km'],p95=p95,gpx_up=a,map_up=b,delta=b-a,incompatible=int(abs(b-a)>sum(np.clip(.03*np.array([a,b]),10,100)))))
 write('matches.csv',matches)
 for k in (10,20,30):
  m=[r for r in matches if r['p95']<=k];print(k,len(m),len(set(r['gpx'] for r in m)),sum(r['incompatible'] for r in m))
if __name__=='__main__':compare()
~~~~~

## 早期/离线验证-05/bands.py

原文 SHA-256 5a96dda49b05d0602a0c6f4caad4a593ee8c4b1cbea92efbca930d83af18db89

~~~~~python
from pathlib import Path
import sys,os
dest=Path(__file__).resolve().parent
root5=dest.parents[1] if (dest.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
four=root5/'高程研究'/'离线验证-04'
sys.path.insert(0,str(four))
from check4 import *
from terrain_eval import peaks,match
from scipy.ndimage import uniform_filter1d
from concurrent.futures import ProcessPoolExecutor
os.chdir(dest)
candidates=[(w,floor,power) for w in [0,.25,.5,.75,1] for floor in [0,.25,.5,1] for power in [.5,1,2] if floor<1 or power==1]
def build(h):
 # Undecimated three-band decomposition. Odd endpoint reflection.
 bank=[np.stack([smooth(y,'tri',n) for y in h.astype(float)]) for n in (3,7,15,31)]
 parts=[]
 for k,(a,b) in enumerate(zip(bank,bank[1:])):
  x,y=a-b
  def avg(t):return uniform_filter1d(t,size=[7,15,31][k],mode='reflect')
  support=np.clip(2*avg(x*y)/(avg(x*x+y*y)+.05),0.,1.)
  parts.append((x,y,support))
 def reconstruct(p):
  w,floor,power=p
  z=w*bank[-1][0]+(1-w)*bank[-1][1]
  for x,y,c in parts:z+=(w*x+(1-w)*y)*(floor+(1-floor)*c**power)
  return z
 return reconstruct
def fit():
 db=np.load(two/'terrain.npz');loss=[]
 for r in get(two/'regions.csv'):
  if r['role']!='fit':continue
  k=r['key'];fn=build(db[k]);ref=target(db[k+'_ref'])
  loss.append(abs(sections(np.stack([fn(p) for p in candidates]))-ref).max(-1).mean(1))
 scores=np.mean(loss,0)
 write('fit.csv',[dict(w=w,floor=f,power=p,mae=s) for (w,f,p),s in zip(candidates,scores)])
 return candidates[scores.argmin()]
def one(args):
 k,par=args
 h={case:q[case] for sub in ('profiles','extra') for q in [np.load(old/sub/(k+'.npz'))] for case in q if case in ['20','phase1','phase2','phase3','shift3','shift-3','wave','density10','density20']}
 out=[]
 for case,y in h.items():
  z=build(y)(par);out.append(pair(z,variation(z)))
  if case=='20':
   assert np.allclose(z,build(y[:,::-1])(par)[::-1],atol=1e-6)
   assert np.allclose(z+125,build(y+125.)(par),atol=1e-5)
   assert np.allclose(z[[0,-1]],np.average(y,axis=0,weights=[par[0],1-par[0]])[[0,-1]])
 return list(h),out
def predict5():
 par=fit();print(par,flush=True)
 with ProcessPoolExecutor(5) as ex:a=list(ex.map(one,[(k,par) for k in ids],chunksize=10))
 assert all(x[0]==a[0][0] for x in a)
 np.savez('predictions.npz',ids=ids,par=par,cases=a[0][0],pred=[x[1] for x in a])
if __name__=='__main__':predict5()
~~~~~

## 早期/离线验证-05/calibrate.py

原文 SHA-256 90c39bdf55f0359fe3dbe6f4d8a797463d9b4ceaace3962226ed93aafe984c99

~~~~~python
from bands import *
from scipy.optimize import least_squares
# Separate predictors per DEM. Robust regression of residual total variation.
def feats(a):
 v=a.sum(-1);b=v[...,12];h=a[...,12,0]-a[...,12,1]
 x=np.log((v[...,[0,1,5,7,14,16,19,21,23,25,27,31,35,39,43]]+10)/(b[...,None]+10))
 # Index 19 is combined threshold, no geographical information.
 return x,b,h
def fit(x,y,lam):
 mu=x.mean(0);s=x.std(0)+.005
 z=np.column_stack([np.ones(len(x)),(x-mu)/s])
 def objective(beta):
  d=z@beta-y
  return np.sum(np.hypot(.04,d))+.5*lam*(beta[1:]@beta[1:]),z.T@(d/np.hypot(.04,d))+lam*np.r_[0,beta[1:]]
 from scipy.optimize import minimize
 opt=minimize(objective,np.zeros(z.shape[1]),jac=True,method='BFGS',tol=1e-6)
 assert np.max(abs(opt.jac))<.001
 return mu,s,opt.x
def apply6(p,model):
 x,b,h=feats(p);mu,s,beta=model
 correction=np.clip(beta[0]+((x-mu)/s)@beta[1:],-.18,.18)
 # Limit variation to physically realized envelope: broad 21 through light 3.
 v=np.clip((b+10)*np.exp(correction)-10,p[...,21,:].sum(-1),p[...,1,:].sum(-1))
 v=np.maximum(abs(h),v)
 return np.stack([(v+h)*.5,(v-h)*.5],axis=-1)
def experiment():
 db=np.load(old/'pack.npz');p=db['pred'];cases=list(db['cases']);assert list(db['keys'][[1,12,21]])==['tri/3','tri/9','tri/21']
 vals=get('official.csv');assert list(map(lambda r:r['id'],vals))==[r['id'] for r in rows]
 ref=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in vals]);fam=np.array([r['family'] for r in rows]);part=np.array([r['part'] for r in rows])
 out=[];pred={}
 for j,src in enumerate(sources):
  y=p[:,:,j];x,b,h=feats(y[:,0]);target=np.log((ref.sum(-1)+10)/(b+10))
  for lam in [0,3,30,300]:
   z=y[:,:,12].copy()
   if lam:
    for f in sorted(set(fam)):
     tr=fam!=f;te=~tr
     z[te]=apply6(y[te],fit(x[tr],target[tr],lam))
   pred[src+str(lam)]=z
   assert np.allclose(np.diff(z,axis=2),np.diff(y[:,:,12],axis=2))
   drift=[np.percentile(abs(z[:,ii]-z[:,0:1]).max((1,2)),90) for ii in ([1,2,3],[6,7,14],[10,11])]
   for group,g in [('all',np.ones(len(y),bool)),('high',ref[:,0]>=5000)]+[(k,part==k) for k in sorted(set(part))]:
    d=z[g,0]-ref[g]
    out.append(dict(source=src,reg=lam,group=group,**stats(d,ref[g]),phase=drift[0],location=drift[1],density=drift[2]))
 write('regression.csv',out);np.savez('regression.npz',**pred)
if __name__=='__main__':experiment()
~~~~~

## 早期/离线验证-05/score5.py

原文 SHA-256 49ac01db71b0cb3fe0b7cb298cd67fe75e2b28a8ed7d476cb343d0eba6b7d3c6

~~~~~python
from bands import *
def terrain5():
 par=np.load('predictions.npz')['par'];terrain=np.load(two/'terrain.npz');out=[]
 def score(k,h,ref,group):
  z=build(h)(par)
  for label,y in [('J9',smooth(h[0],'tri',9)),('N9',smooth(h[1],'tri',9)),('bands',z)]:
   for span in (40,80,120):
    err=abs(sections(y)[0]-target(ref,span)).max(-1)
    mt=match(peaks(smooth(ref,'tri',1+span//10),10),peaks(y,20))
    out.append(dict(key=k,group=group,method=label,span=span,mae=err.mean(),**mt))
 for r in get(two/'regions.csv'):
  k=r['key'];score(k,terrain[k],terrain[k+'_ref'],r['role'])
 from run import setup,sample
 setup();db=np.load(old/'timing_points.npz')
 for r in get(four/'independence.csv'):
  if int(r['invalid']):continue
  k=r['key'];p=france.points(db[k])
  os.chdir(four)
  try:ref=rge(k,p)
  finally:os.chdir(dest)
  score('L'+k,np.stack([sample.sample(p[::2],j) for j in range(2)]),ref,'four')
 write('physical.csv',out)
 for group in ('fit','valid','test','four','alpine'):
  for name in ['J9','N9','bands']:
   v=[r for r in out if r['group']==group and r['span']==80 and r['method']==name]
   print(group,name,round(np.mean([r['mae'] for r in v]),3),sum(r['short_hit'] for r in v),sum(r['short'] for r in v))
def results():
 q=np.load('predictions.npz');cases=list(q['cases']);p=q['pred'];z=p[:,cases.index('20')];assert list(q['ids'])==ids
 t=np.array([[float(r['up']),float(r['down'])] for r in sorted(get(four/'risk.csv'),key=lambda r:[u['id'] for u in rows].index(r['id']))])
 write('official.csv',[dict(**r,up=u[0],down=u[1],ref_up=v[0],ref_down=v[1],L=max(abs(u-v)/np.clip(.03*v,10,100))) for r,u,v in zip(rows,z,t)])
 print(stats(z-t,t))
 for keys in [['phase1','phase2','phase3'],['shift3','shift-3','wave'],['density10','density20']]:
  print(keys,np.percentile(abs(p[:,[cases.index(c) for c in keys]]-z[:,None]).max((1,2)),90))
if __name__=='__main__':results();terrain5()
~~~~~

## 早期/离线验证-06/america.py

原文 SHA-256 6a1d92febd8a8c0a3f7802831aedc86b3cfab11fa5c338dbd6e1f62a95792af9

~~~~~python
from terrain6 import *
import requests,threading,io
from PIL import Image
import concurrent.futures as cf
url='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
folder6=P('usgs')
def plan():
 co=np.load(data/'coords.npz');selected=['43','59','50','53','56','60','63']
 return {k:france.points(co[k]) for k in selected}
def pixels(p):
 # grid of 1/3 arcsecond pixels in geographic degrees
 x,y=(p*10800-.5).T
 i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 return x,y,i,j
size=512
def jobs():
 jobs=set()
 for p in plan().values():
  x,y,i,j=pixels(p)
  for a in (0,1):
   for b in (0,1):jobs.update(zip((i+a)//size,(j+b)//size))
 return sorted(jobs)
def bounds(i,j):return np.array([i,j,i+1,j+1])*size/10800
def decode(b,i,j):
 with Image.open(io.BytesIO(b)) as im:
  assert im.mode=='F' and im.size==(size,size)
  a=im.tag_v2
  assert np.allclose(a[33550][:2],1/10800,atol=1e-10)
  assert np.allclose(a[33922][3:5],bounds(i,j)[[0,3]],rtol=0,atol=1e-8)
  return np.array(im)
local=threading.local()
def gettile(key):
 i,j=map(int,key);file=folder6/f'{i}_{j}.tif'
 params=dict(bbox=','.join(f'{v:.12f}' for v in bounds(i,j)),bboxSR=4326,imageSR=4326,size='512,512',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',f='image')
 if not hasattr(local,'s'):local.s=requests.Session()
 for attempt in range(4):
  try:
   if not file.exists():
    r=local.s.get(url,params=params,timeout=(15,60));r.raise_for_status()
    decode(r.content,i,j);file.write_bytes(r.content)
   decode(file.read_bytes(),i,j)
   return dict(x=i,y=j,file=file.as_posix(),url=requests.Request('GET',url,params=params).prepare().url,sha256=sha(file),utc=file.stat().st_mtime)
  except Exception as e:
   print(key,type(e).__name__,str(e)[:100],flush=True)
   if isinstance(e,(AssertionError,KeyError)):raise
   time.sleep(2**attempt)
def download():
 folder6.mkdir(exist_ok=True);keys=jobs();print(len(keys),flush=True)
 with cf.ThreadPoolExecutor(4) as ex:rec=[r for r in ex.map(gettile,keys) if r]
 write('usgs.csv',rec);assert len(rec)==len(keys)
def extract():
 tiles={}
 for r in get('usgs.csv'):
  key=int(r['x']),int(r['y']);assert sha(r['file'])==r['sha256']
  tiles[key]=decode(P(r['file']).read_bytes(),*key)
 for k,p in plan().items():
  z=np.zeros(len(p));x,y,i,j=pixels(p)
  for a in (0,1):
   for b in (0,1):
    vals=np.array([tiles[u//size,v//size][size-1-v%size,u%size] for u,v in zip(i+a,j+b)])
    assert np.all((vals>-500)&(vals<7000))
    z+=vals*(1-abs(x-i-a))*(1-abs(y-j-b))
  yield k,z
if __name__=='__main__':download()
~~~~~

## 早期/离线验证-06/eval6.py

原文 SHA-256 ee6fe664c35bdbb4c0463ce2efa3a5c113d8752ed66b62b152443c9df7164f90

~~~~~python
from terrain6 import *
def worker(k):
 q=np.load(old/'profiles'/(k+'.npz'));extra=np.load(old/'extra'/(k+'.npz'))
 par=load('model.json');cases=['20','phase1','phase2','phase3','shift3','shift-3','wave','density10','density20']
 a=[]
 for case in cases:
  h=(extra if case=='wave' else q)[case]
  v=calc6(h,par);a.append(totals([v[m] for m in ['J9','N9','J','N','both']]))
 return np.array(a)
def measure6(p):
 t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')]);f=np.array([r['family'] for r in rows]);scores=[]
 for i,m in enumerate(['J9','N9','J','N','both']):
  y=p[:,:,i];e=y[:,0]-t;L=(abs(e)/np.clip(.03*t,10,100)).max(-1)
  drift=[np.percentile(abs(y[:,ii]-y[:,0:1]).max((1,2)),90) for ii in ([1,2,3],[4,5,6],[7,8])]
  for label,ix in [('all',np.ones(len(y),bool)),('high',t[:,0]>=5000)]+[(s,np.array([r['part']==s for r in rows])) for s in ['常规','挑战']]:
   a=[np.log1p(L[ix&(f==k)]).mean() for k in sorted(set(f[ix]))]
   scores.append(dict(group=label,method=m,logloss=np.mean(a),**stats(e[ix],t[ix]),phase=drift[0],location=drift[1],density=drift[2]))
 write('official.csv',scores)
if __name__=='__main__':
 with ProcessPoolExecutor(5) as ex:p=np.stack(list(ex.map(worker,ids,chunksize=8)))
 assert np.allclose(p[:,0,:2],np.load(four/'primary.npz')['p'][:,0,:2])
 np.savez('predictions.npz',p=p,ids=ids);measure6(p)
~~~~~

## 早期/离线验证-06/replicate.py

原文 SHA-256 4881e19c42c59a856c5d80e303ba262a5dbe4fef6c06e096ce05745a088d44ec

~~~~~python
from score6 import *
def report():
 q=np.load('hybrid.npz');p=q['p'][:,0]
 assert list(q['ids'])==ids
 t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 error=abs(p-t[:,None]);L=(error/np.clip(t[:,None]*.03,10,100)).max(-1)
 f=np.array([r['family'] for r in rows]);role=np.array([r['part'] for r in rows]);out=[]
 for j,m in [(2,'Jflat'),(3,'Nflat'),(4,'hybrid')]:
  base=int(j==3)
  for group,mask in [('all',role!=''),('high',t[:,0]>=5000)]+[(k,role==k) for k in sorted(set(role))]:
   pairwise=np.array([np.log1p(L[mask&(f==k)]).mean(0) for k in sorted(set(f[mask]))])
   delta=pairwise[:,j]-pairwise[:,base];lo,hi=ci(delta)
   out.append(dict(group=group,name=m,n=sum(mask),baseline=sum(L[mask,base]<=1),passes=sum(L[mask,j]<=1),logdiff=delta.mean(),lo=lo,hi=hi,tail=np.percentile(error[mask,j].max(1),90)))
 write('by_family.csv',out)
 rr=[];par=load('model.json')
 for k,role,family,h,z in data6():
  for m,y in hybrid(h,par).items():
   for span in [40,80,120]:
    t=target(z,span);e=abs(sections(y)[0]-t).max(1);valid=np.isfinite(e)
    for tag,ix in [('all',valid),('flat',valid&(t.sum(1)<=10)),('other',valid&(t.sum(1)>10))]:
     if ix.any():rr.append(dict(key=k,role=role,family=family,method=m,span=span,tag=tag,n=sum(ix),error=e[ix].mean()))
 write('by_terrain.csv',rr)
 for m in ['J9','Jflat','N9','Nflat','hybrid']:
  print(m)
  for tag in ['flat','other','all']:
   v=[r for r in rr if r['span']==80 and r['tag']==tag and r['method']==m and r['role']!='fit']
   a=[np.average([r['error'] for r in v if r['family']==k],weights=[r['n'] for r in v if r['family']==k]) for k in set(r['family'] for r in v)]
   print(tag,len(a),np.mean(a))
if __name__=='__main__':report()
~~~~~

## 早期/离线验证-06/retry6.py

原文 SHA-256 2af5b6b7a5ab61b2374de9617a44ed1b3698f38fefbfd7fd2594f0d1a034f131

~~~~~python
from america import *
import america
def retrieve(key):
 i,j=map(int,key);file=folder6/f'{i}_{j}.tif'
 log=file.with_suffix('.json')
 if log.exists():return load(log)
 if file.exists():return gettile(key)
 for prec in [10,11,13,14]:
  params=dict(bboxSR=4326,imageSR=4326,bbox=','.join(format(v,'.%df'%prec) for v in bounds(i,j)),size='512,512',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',compression='LZ77',f='image')
  try:
   r=requests.get(url,params=params,timeout=(15,65));r.raise_for_status()
   decode(r.content,i,j)
   file.write_bytes(r.content);rec=dict(x=i,y=j,file=file.as_posix(),url=r.url,sha256=sha(file),utc=file.stat().st_mtime)
   dump(log,rec);return rec
  except Exception as e:print(key,type(e).__name__,flush=True)
if __name__=='__main__':
 keys=jobs()
 with cf.ThreadPoolExecutor(4) as ex:rec=[r for r in ex.map(retrieve,keys) if r]
 print(len(rec),len(keys));assert len(rec)==len(keys);write('usgs.csv',rec)
~~~~~

## 早期/离线验证-06/score6.py

原文 SHA-256 6c358e1f404518d3f2fbaf0c467feae7b08ce085dbe22d3dbc90dfaad12dd6fe

~~~~~python
from seal6 import *
from eval6 import measure6
def validate():
 for f,h in load('lock.json')['hashes'].items():assert sha(f)==h
def us():
 validate();db=np.load('frozen_US.npz');out=[];models=load('model.json')
 for k,z in extract():
  h=np.load(old/'profiles'/(k+'.npz'))['20']
  for m,u in zip(db['methods'],db[k]):
   assert np.allclose(hybrid(h,models)[m],u)
   for span in [40,80,120]:
    t=target(z,span);e=abs(sections(u)[0]-t).max(1)
    out.append(dict(key=k,event=next(r['event'] for r in rows if r['index']==k),method=m,span=span,blocks=len(e),mae=e.mean(),jump=sum(abs(np.diff(z))>30),**match(peaks(smooth(z,'tri',span//10+1),10),peaks(u,20))))
 write('usa.csv',out)
 for span in [40,80,120]:
  def a(m):return np.array([r['mae'] for r in out if r['method']==m and r['span']==span])
  for m in ['J9','N9','Jflat','Nflat','hybrid']:
   print(span,m,round(a(m).mean(),3),np.round(ci(a(m)-a('J9')),3))
def worker(k):
 q=np.load(old/'profiles'/(k+'.npz'));extra=np.load(old/'extra'/(k+'.npz'))
 par=load('model.json');cases=['20','phase1','phase2','phase3','shift3','shift-3','wave','density10','density20']
 a=[]
 for case in cases:
  h=(extra if case=='wave' else q)[case]
  v=hybrid(h,par);a.append(totals([v[m] for m in ['J9','N9','Jflat','Nflat','hybrid']]))
  if case=='20':
   b=hybrid(h[:,::-1],par)
   for m in v:assert np.allclose(v[m],b[m][::-1],atol=1e-6)
 return np.array(a)
def test():
 validate()
 with ProcessPoolExecutor(5) as ex:p=np.stack(list(ex.map(worker,ids,chunksize=8)))
 np.savez('hybrid.npz',p=p,ids=ids)
 t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')]);f=np.array([r['family'] for r in rows]);scores=[]
 for i,m in enumerate(['J9','N9','Jflat','Nflat','hybrid']):
  y=p[:,:,i];e=y[:,0]-t;L=(abs(e)/np.clip(.03*t,10,100)).max(-1)
  drift=[np.percentile(abs(y[:,ii]-y[:,0:1]).max((1,2)),90) for ii in ([1,2,3],[4,5,6],[7,8])]
  a=[np.log1p(L[f==k]).mean() for k in sorted(set(f))]
  scores.append(dict(method=m,logloss=np.mean(a),**stats(e,t),phase=drift[0],location=drift[1],density=drift[2]))
 write('hybrid.csv',scores)
if __name__=='__main__':
 if 'us' in sys.argv:us()
 else:test()
~~~~~

## 早期/离线验证-06/seal6.py

原文 SHA-256 4a1055ff1e54d62737a60e1092c1cdc199f306d3c61927f28ab136bf75ce2ff3

~~~~~python
from america import *
def hybrid(h,model):
 # Widen only if both broad and local slopes are low.
 a,b=h.astype(float)
 def low(y):
  g=abs(np.gradient(smooth(y,'tri',15)))*5
  return 1/(1+(gaussian_filter1d(g,9)/2.2)**4)
 j,n=low(a),low(b)
 v=calc6(h,model)
 for name,w in [('J',j),('N',n)]:
  v[name+'flat']=v[name+'9']+w*(v[name]-v[name+'9'])
 # Mix only the medium wavelengths of the second DEM after removing regional elevation bias.
 A,B=v['Jflat'],v['Nflat'];delta=B-A
 residual=delta-smooth(delta,'tri',51)
 spread=np.sqrt(gaussian_filter1d(residual**2,8))
 w=(.25+.25*np.minimum(j,n))/(1+(spread/3)**2)
 v['hybrid']=A+w*residual
 return v
if __name__=='__main__':
 model=load('model.json');bundle={}
 for k,p in plan().items():
  h=np.load(old/'profiles'/(k+'.npz'))['20'];assert h.shape[1]==(len(p)+1)//2
  v=hybrid(h,model);bundle[k]=np.stack(list(v.values()))
 np.savez('frozen_US.npz',**bundle,methods=list(v))
 dump('lock.json',dict(utc=time.time(),hashes={f:sha(f) for f in ['america.py','terrain6.py','model.json','seal6.py','frozen_US.npz']},test=list(bundle),candidate='hybrid',base='J9',criteria='USGS 80m, mean route 500m worst-axis error reduction >=5%, paired bootstrap 95% upper difference <0, no loss 40/120m, official family loss nonincrease and pass rate decrease <=1 point, phase/shift/density p90 <=10/30/45m. Existing official labels are retrospective only.'))
~~~~~

## 早期/离线验证-06/terrain6.py

原文 SHA-256 a399f0b6c4be74ecf53ca3d3a00ab701961b53745c63bf8c7caac871aa65a614

~~~~~python
from pathlib import Path
import sys,os
six=Path(__file__).resolve().parent
home6=six.parents[1] if (six.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
five=home6/'高程研究'/'离线验证-05'
sys.path.insert(0,str(five))
from bands import *
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
os.chdir(six)
modes=['J','N','both']
def data6():
 db=np.load(two/'terrain.npz')
 for r in get(two/'regions.csv'):
  k=r['key'];yield k,r['role'],r['family'],db[k],db[k+'_ref']
 db=np.load(three/'sampled.npz')
 for r in get(three/'routes.csv'):
  k=r['key']
  if r['group'] in ['road','timing']:yield k,r['group'],r['family'],db[k],db[k+'_reference']
 from run import setup,sample
 setup();db=np.load(old/'timing_points.npz')
 for r in get(four/'independence.csv'):
  if int(r['invalid']):continue
  k=r['key'];p=france.points(db[k])
  os.chdir(four)
  try:ref=rge(k,p)
  finally:os.chdir(six)
  yield 'T'+k,'four',k,np.stack([sample.sample(p[::2],i) for i in range(2)]),ref
def basis(h,mode):
 # Normalized, smooth terrain memberships and convex kernel coefficients.
 sources6={'J':[0],'N':[1],'both':[0,1]}[mode]
 bank=np.vstack([[smooth(h[j].astype(float),'tri',n) for n in [3,5,9,15,31]] for j in sources6])
 anchor=bank[2];s=gaussian_filter1d(abs(np.gradient(anchor))*5,8)
 flat=1/(1+(s/2.)**3);steep=1/(1+(s/9.)**-3) if s.min()>0 else s**3/(s**3+729)
 g=np.stack([flat,(1-flat)*(1-steep),(1-flat)*steep])
 # Bring all banks to anchor endpoints, preserving natural differences inside.
 bank=bank-anchor
 if mode=='both':
  delta=bank[7];bank[5:]-=np.linspace(delta[0],delta[-1],len(delta))
 return anchor,(g[:,None]*bank).reshape(-1,len(s)).T
def train6():
 pool=list(data6());models={}
 for mode in modes:
  data_train=[]
  for k,role,family,h,z in pool:
   if role!='fit':continue
   a,x=basis(h,mode);ref=smooth(z,'tri',9)[::2]
   # Fit changes in elevation at 20, 100 and 500 metres. No offsets.
   for d in [1,5,25]:
    scale=np.sqrt(d);n=len(a)-d
    data_train.append(((x[d:]-x[:-d])/scale,((ref-a)[d:]-(ref-a)[:-d])/scale,np.full(n,1/n)))
  X,y,w=[np.concatenate(v) for v in zip(*data_train)]
  m=X.shape[1]//3
  b=np.zeros((3,m));b[:,2]=1
  def fun(t):
   e=X@t-y;z=np.hypot(e,.6)
   return w@z+.05*(t@t),X.T@(w*e/z)+.1*t
  mat=np.kron(np.eye(3),np.ones(m))
  opt=minimize(fun,b.ravel(),jac=True,method='SLSQP',bounds=[(0.,1.)]*X.shape[1],constraints=dict(type='eq',fun=lambda t:mat@t-1,jac=lambda t:mat),options=dict(ftol=1.e-10,maxiter=200))
  assert opt.success,opt.message
  models[mode]=opt.x.tolist()
 dump('model.json',models);print(np.round(np.array(models['both']).reshape(3,-1),2))
def calc6(h,models):
 out={}
 for m in modes:
  a,x=basis(h,m);z=a+x@models[m];assert np.allclose(z[[0,-1]],a[[0,-1]])
  out[m]=z
  if m!='both':out[m+'9']=a
 return out
def evaluate6():
 models=load('model.json');out=[]
 for k,role,family,h,z in data6():
  v=calc6(h,models);rev=calc6(h[:,::-1],models)
  for m,u in v.items():
   assert np.allclose(u,rev[m][::-1],atol=1e-6)
   for span in [40,80,120]:
    t=target(z,span);e=abs(sections(u)[0]-t).max(1);valid=np.isfinite(e)
    mt=match(peaks(smooth(z,'tri',span//10+1),10),peaks(u,20)) if np.isfinite(z).all() else {}
    out.append(dict(key=k,group=role,family=family,method=m,span=span,mae=np.nanmean(e),n=valid.sum(),bias=np.nanmean((sections(u)[0]-t)[:,0]),**mt))
 write('results.csv',out)
 for g in ('fit','valid','test','alpine','four','road'):
  print(g,[(m,round(float(np.mean([r['mae'] for r in out if r['group']==g and r['method']==m and r['span']==80])),3)) for m in ['J9','J','N9','N','both']])
if __name__=='__main__':train6();evaluate6()
~~~~~

## 早期/离线验证-07/analyze7.py

原文 SHA-256 eab1bebc1300a027a6827dbb89c5ee7c062965c946c9d790fea03a831f0d543c

~~~~~python
from offset import *
def analyze():
 v=get('sweep.csv');rows7=[]
 for s in sources:
  for m in ['mae','grad','vertical']:
   def summary(group):
    d=defaultdict(list)
    for r in v:
     if r['role']==group and r['src']==s:d[int(r['x']),int(r['y'])].append(float(r[m]))
    n=len(d[0,0]);return {k:np.mean(a) for k,a in d.items() if len(a)==n}
   d=summary('fit');k=min(d,key=d.get)
   for g in ['fit','valid','test','four','US','alpine','road']:
    t=summary(g);b=min(t,key=t.get)
    rows7.append(dict(src=s,metric=m,role=g,x=k[0],y=k[1],base=t[0,0],fit=t.get(k),best_x=b[0],best_y=b[1],oracle=t[b],worst3=max(val for (x,y),val in t.items() if abs(x)+abs(y)==3)))
 write('offsets.csv',rows7)
if __name__=='__main__':analyze()
~~~~~

## 早期/离线验证-07/measure7.py

原文 SHA-256 038bd339f8f0335d27ca623c3a3d638b465aeeb111e615721728f2a37e65abb9

~~~~~python
from offset import *
from seal6 import hybrid
def metrics7():
 p=np.load('official7.npz')['p'];t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 orig=np.load(six/'hybrid.npz')['p'][:,:,0];a=np.concatenate([orig[:,:,None],p],axis=2)
 role=np.array([r['part'] for r in rows]);f=np.array([r['family'] for r in rows]);L=(abs(a[:,0]-t[:,None])/np.clip(.03*t[:,None],10,100)).max(-1)
 res=[]
 for g,ix in [('all',role!=''),('high',t[:,0]>=5000)]+[(k,role==k) for k in sorted(set(role))]:
  loss=np.stack([np.log1p(L[ix&(f==k)]).mean(0) for k in sorted(set(f[ix]))])
  for i,m in enumerate(['base','offset','offset_flat','offset_hybrid']):
   y=a[ix,:,i];drift=[np.percentile(abs(y[:,ii]-y[:,0:1]).max((1,2)),90) for ii in ([1,2,3],[4,5,6],[7,8])]
   d=loss[:,i]-loss[:,0];lo,hi=ci(d)
   res.append(dict(group=g,method=m,**stats(y[:,0]-t[ix],t[ix]),logloss=loss[:,i].mean(),diff=d.mean(),lo=lo,hi=hi,phase=drift[0],location=drift[1],density=drift[2]))
 write('official.csv',res)
def terrain7():
 q=np.load('terrain.npz');rr=[];params=load(six/'model.json')
 for r in get('sweep.csv'):
  if r['src']!='JAXA' or int(r['x'])!=0 or int(r['y'])!=0:continue
  k=r['key'];raw=q[k];z=q[k+'_z']
  # i=3*9+6=33 for (-3,+6)
  h=np.stack([raw[0,33],raw[1,40]])
  assert np.isfinite(h).all()
  u=hybrid(h,params)
  for m,v in [('base',smooth(raw[0,40],'tri',9)),('offset',u['J9']),('offset_flat',u['Jflat']),('offset_hybrid',u['hybrid'])]:
   for span in [40,80,120]:
    t=target(z,span);e=abs(sections(v)[0]-t).max(1)
    rr.append(dict(key=k,group=r['role'],family=r['family'],span=span,method=m,mae=np.nanmean(e),**(match(peaks(smooth(z,'tri',span//10+1),10),peaks(v,20)) if np.isfinite(z).all() else {})))
 write('validation.csv',rr);out=[]
 for span in [40,80,120]:
  for m in ['offset','offset_flat','offset_hybrid']:
   def means(name):
    v=defaultdict(list)
    for r in rr:
     if r['span']==span and r['method']==name and r['group'] in ['valid','test','four','US']:v[r['key']].append(r['mae'])
    return np.array([np.mean(v[k]) for k in sorted(v)])
   x,y=means('base'),means(m);lo,hi=ci(y-x)
   out.append(dict(span=span,method=m,n=len(x),base=x.mean(),result=y.mean(),pct=(y.mean()/x.mean()-1)*100,lo=lo,hi=hi,wins=sum(y<x)))
 write('summary.csv',out)
if __name__=='__main__':terrain7();metrics7()
~~~~~

## 早期/离线验证-07/offset.py

原文 SHA-256 47d89b3b287c9df129e83697f5fbbb0b6c4679e62a51f0cd685fc5a486c94087

~~~~~python
from pathlib import Path
import os,sys
seven=Path(__file__).resolve().parent
home7=seven.parents[1] if (seven.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(home7/'高程研究'/'离线验证-06'))
from america import *
from run import setup,sample
os.chdir(seven)
def references():
 co=np.load(data/'coords.npz');mp=np.load(old/'timing_points.npz');extras=np.load(three/'sampled.npz')
 for k,role,family,h,z in data6():
  if role in ('road','timing'):p=extras[k+'_points'][::2]
  elif k.startswith(('L','T')):p=france.points(mp[k[1:]])[::2]
  else:p=grid(co[k],20)
  yield k,role,family,p,h,z
 os.chdir(six)
 try:us=list(extract())
 finally:os.chdir(seven)
 for k,z in us:yield k,'US',k,grid(co[k],20),np.load(old/'profiles'/(k+'.npz'))['20'],z
def moved(p,x,y):return p+np.array([x,y])/np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
def main():
 setup();db={};logs=[];steps=[(x,y) for x in range(-12,13,3) for y in range(-12,13,3)]
 for k,g,f,p,h,z in references():
  pts=np.concatenate([moved(p,x,y) for x,y in steps])
  a=np.array([sample.sample(pts,j).reshape(len(steps),len(p)) for j in range(2)])
  assert np.allclose(a[:,40],h,atol=1e-5,rtol=0),k
  db[k]=a;db[k+'_z']=z
  t=target(z);ref=smooth(z,'tri',9)[::2]
  for j,src in enumerate(sources):
   for (x,y),q in zip(steps,a[j]):
    if not np.isfinite(q).all():continue
    b=smooth(q,'tri',9);e=abs(sections(b)[0]-t).max(1);d=q-ref
    logs.append(dict(key=k,role=g,family=f,src=src,x=x,y=y,mae=np.nanmean(e),vertical=np.nanmedian(abs(d-np.nanmedian(d))),grad=np.nanmean(abs(np.diff(b)-np.diff(ref)))))
 write('sweep.csv',logs);np.savez_compressed('terrain.npz',**db)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-07/primary7.py

原文 SHA-256 f0dbc251044bcdc77b71ef74ff9b8ea13988b03e44ec5ba9e56221b7f6e975fd

~~~~~python
from offset import *
from seal6 import hybrid
def paths7(xy):
 p=grid(xy,20);scale=np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 t=np.gradient(p,axis=0)*scale;n=np.column_stack([-t[:,1],t[:,0]])/np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-9)/scale
 sc=np.array([math.cos(math.radians(p[:,1].mean())),1])*111195
 w=np.gradient(p,axis=0)*sc;wave=np.column_stack([-w[:,1],w[:,0]])/np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-9)/sc
 return [p]+[grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+wave*(3*np.sin(dist(p)*2*np.pi/300))[:,None]]+[grid(grid(xy,i),20) for i in (10,20)]
def run7():
 setup();co=np.load(data/'coords.npz');params=load(six/'model.json')
 results=[];stored={};missing=[]
 for i,k in enumerate(ids):
  line=paths7(co[k]);p=np.vstack(line);a=sample.sample(moved(p,-3,6),0)
  b=np.load(old/'profiles'/(k+'.npz'));extra=np.load(old/'extra'/(k+'.npz'))
  q=np.hstack([(extra if c=='wave' else b)[c] for c in ['20','phase1','phase2','phase3','shift3','shift-3','wave','density10','density20']])
  if not np.isfinite(a).all():missing.append(k);a=q[0]
  h=np.stack([a,q[1]])
  stored[k]=a[:len(line[0])]
  out=[]
  for y in np.split(h,np.cumsum([len(r) for r in line])[:-1],axis=1):
   u=hybrid(y,params)
   out.append(totals([u['J9'],u['Jflat'],u['hybrid']]))
  results.append(out)
  if i%100==0:print(i,flush=True)
 np.savez_compressed('aligned.npz',**stored)
 np.savez('official7.npz',p=results,ids=ids,missing=missing);print('fallback',missing)
if __name__=='__main__':run7()
~~~~~

## 早期/离线验证-08/eiger.py

原文 SHA-256 b3c69b694e0a19a3357944a642e9a25e0adf376ed654bddbf79662e1a13f90ad

~~~~~python
from pathlib import Path
import os,sys
eight=Path(__file__).resolve().parent
home8=eight.parents[1] if (eight.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(home8/'高程研究'/'离线验证-06'))
from america import *
import swiss,terrain
os.chdir(eight)
swiss.directory=P('alps')
def pts():return france.points(np.load(data/'coords.npz')['76'])
def required(p):
 a,b=(swiss.lv(p)/2-.5).T
 return {(int(i),int(j)) for x in (0,1) for y in (0,1) for i,j in zip((np.floor(a)+x)//500,(np.floor(b)+y)//500)}
def find():
 swiss.directory.mkdir(exist_ok=True);xy=pts();need=required(xy)
 known={r['name'].split('_')[2] for path in [old/'swiss.csv',two/'swiss_extra.csv'] for r in get(path)}
 names={f'{x}-{y}' for x,y in need}-known
 print('needed',len(names),flush=True)
 def chunk(i):
  p=xy[i:i+500]
  try:return swiss.inventory(p,'e'+str(i))
  except Exception as e:print(i,type(e).__name__,flush=True);return []
 with cf.ThreadPoolExecutor(4) as ex:catalog=sum(ex.map(chunk,range(0,len(xy),500)),[])
 catalog+=sum([load(p) for r in [old/'swiss',two/'alti2'] for p in r.glob('catalog*.json')],[])
 available={name.split('_')[2]:(name,u) for name,u in sorted(catalog)}
 req=[available[t] for t in sorted(names) if t in available]
 print('catalogued',len(req),flush=True);dump('need.json',sorted(names-available.keys()))
 def one(item):
  try:return swiss.pull(item)
  except Exception as e:print(item[0],type(e).__name__,flush=True)
 with cf.ThreadPoolExecutor(5) as ex:
  log=[]
  for r in ex.map(one,req):
   if r:log.append(r)
   if len(log)%40==0:print(len(log),flush=True)
 write('alps.csv',log);assert len(log)==len(names)
if __name__=='__main__':find()
~~~~~

## 早期/离线验证-08/evaluate8.py

原文 SHA-256 f909ebda84e0a5b3dedab37113010fe026f57f6c57fe417fe3cf0b875b6f350b

~~~~~python
from freeze8 import *
def alps8():
 tiles={};need=required(pts())
 for path,sub in [(old/'swiss.csv',old/'swiss'),(two/'swiss_extra.csv',two/'alti2'),(P('alps.csv'),P('alps'))]:
  for r in get(path):
   key=tuple(map(int,r['name'].split('_')[2].split('-')))
   if key not in need:continue
   f=sub/r['name'];assert sha(f)==r['sha256']
   with Image.open(f) as im:
    assert im.mode=='F' and im.size==(500,500) and im.tag_v2[33550][:2]==(2.,2.) and im.tag_v2[33922][3:5]==(1000*key[0],1000*(key[1]+1))
    assert 2056 in im.tag_v2[34735];tiles[key]=np.array(im)
 assert set(tiles)==need
 return terrain.profile(pts(),tiles)
def evaluate8():
 info=load('sealed.json');assert info['sha256']==sha('sealed.npz') and sha('freeze8.py')==info['script']
 q=np.load('sealed.npz');ref=dict(profiles8())
 if P('alps.csv').exists() and len(get('alps.csv'))==218:ref['76']=alps8()
 pool=pools();out=[];detail=[]
 for k,z in ref.items():
  print(k,len(z),np.nanmin(z),np.nanmax(z),np.sum(~np.isfinite(z)),sum(abs(np.diff(z))>30))
  assert np.isfinite(z).all()
  r=next(r for r in rows if r['index']==k);t=pool[r['id']]
  for span in [0,40,80,120,160]:
   a=target(z,span)
   for m in ['J9','N9','offset','flat','fusion','Nflat']:
    y=q[k+'_'+m];b=sections(y)[0];e=abs(b-a).max(1)
    out.append(dict(key=k,event=r['event'],method=m,span=span,mae=e.mean(),n=len(e),p90=np.percentile(e,90),up=b[:,0].sum(),down=b[:,1].sum(),ref_up=a[:,0].sum(),ref_down=a[:,1].sum(),official_up=t['官方爬升米'],official_down=t['官方下降米']))
    if span==80 and m=='offset':
     for i,(u,v) in enumerate(zip(a,b)):
      detail.append(dict(key=k,start_km=round(float(r['km'])*25*i/(len(y)-1),3),ref_up=u[0],ref_down=u[1],up=v[0],down=v[1],up_error=v[0]-u[0],down_error=v[1]-u[1]))
 write('metrics.csv',out);write('segments.csv',detail)
 for r in out:
  if r['span']==80 and r['method'] in ['J9','offset']:print(r['key'],r['method'],round(r['mae'],3),round(r['up']),round(r['ref_up']),r['official_up'])
if __name__=='__main__':evaluate8()
~~~~~

## 早期/离线验证-08/freeze8.py

原文 SHA-256 daeeb8759546232f7d21ba1e9c181532775135ce316c327c4f646c309c8c1c5c

~~~~~python
from japan import *
from seal6 import hybrid
from run import setup,sample
def predict8():
 setup();v={};p=load(six/'model.json')
 for k,xy in dict(tracks8(),**{'76':pts()}).items():
  h=np.load(old/'profiles'/(k+'.npz'))['20'];a,b=h
  r=xy[::2];delta=np.array([-3.,6.])/np.column_stack([111195*np.cos(np.deg2rad(r[:,1])),np.full(len(r),111195.)])
  y=sample.sample(r+delta,0);assert np.isfinite(y).all() and len(y)==len(a)
  u=hybrid(np.array([y,b]),p)
  for m,q in [('J9',smooth(a,'tri',9)),('N9',u['N9']),('offset',u['J9']),('flat',u['Jflat']),('fusion',u['hybrid']),('Nflat',u['Nflat'])]:v[k+'_'+m]=q
 np.savez('sealed.npz',**v);dump('sealed.json',dict(utc=time.time(),sha256=sha('sealed.npz'),script=sha('freeze8.py'),method='offset',reference='J9',gate='lower mean 80m worst-axis 500m error per event vs J9 in both events, pooled reduction >=5%, 40/120m no pooled regression. These 2 events only evaluate topography.'))
if __name__=='__main__':predict8()
~~~~~

## 早期/离线验证-08/japan.py

原文 SHA-256 5e5a224ef3bf05ac842dc7466995692e5ecf071dbed756a3fcd0be0cce2482d2

~~~~~python
from eiger import *
def pixels(p):
 x,y=np.deg2rad(p.T)
 return ((x/np.pi+1)*.5*(256<<14)-.5,(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5)
def tracks8():return {k:france.points(np.load(data/'coords.npz')[k]) for k in ['534','535']}
def gsi(a):
 x,y=a;u=f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{x}/{y}.txt'
 f=P('gsi')/f'{x}_{y}.txt'
 if not f.exists():
  b=swiss.fetch(u).content
  assert len(b.splitlines())==256
  f.write_bytes(b)
 return dict(x=x,y=y,url=u,path=f.as_posix(),sha256=sha(f),utc=f.stat().st_mtime)
def download8():
 P('gsi').mkdir(exist_ok=True);tiles=set()
 for p in tracks8().values():
  x,y=pixels(p)
  for i in [0,1]:
   for j in [0,1]:tiles.update(zip((np.floor(x).astype(int)+i)//256,(np.floor(y).astype(int)+j)//256))
 print(len(tiles),flush=True)
 with cf.ThreadPoolExecutor(4) as ex:write('gsi.csv',list(ex.map(gsi,sorted(tiles))))
def profiles8():
 db={}
 for r in get('gsi.csv'):
  assert sha(r['path'])==r['sha256']
  db[int(r['x']),int(r['y'])]=np.genfromtxt(r['path'],delimiter=',')
 for k,p in tracks8().items():
  x,y=pixels(p);z=np.zeros(len(x))
  for i in [0,1]:
   for j in [0,1]:
    a=np.floor(x).astype(int)+i;b=np.floor(y).astype(int)+j
    z+=np.array([db[u//256,v//256][v%256,u%256] for u,v in zip(a,b)])*(1-abs(a-x))*(1-abs(b-y))
  yield k,z
if __name__=='__main__':download8()
~~~~~

## 早期/离线验证-08/scale8.py

原文 SHA-256 023d5da06cb95b4ee3a21960f6e0b90d87a55f528b9aea30de72884befac5d5f

~~~~~python
from evaluate8 import *
def scan():
 xy=np.load(data/'coords.npz')['76'];p=grid(xy,2)
 need=required(p);tiles={}
 for path,sub in [(old/'swiss.csv',old/'swiss'),(two/'swiss_extra.csv',two/'alti2'),(P('alps.csv'),P('alps'))]:
  for r in get(path):
   k=tuple(map(int,r['name'].split('_')[2].split('-')))
   if k in need:
    assert sha(sub/r['name'])==r['sha256']
    with Image.open(sub/r['name']) as im:tiles[k]=np.array(im)
 print('missing',need-tiles.keys())
 if need-tiles.keys():return
 out=[]
 for step in (2,5,10,20):
  q=grid(xy,step);u,v=swiss.lv(q).T/2-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int)
  z=np.zeros(len(q))
  for a in [0,1]:
   for b in [0,1]:
    z+=np.array([tiles[x//500,y//500][499-y%500,x%500] for x,y in zip(i+a,j+b)])*(1-abs(u-i-a))*(1-abs(v-j-b))
  assert np.isfinite(z).all() and min(z)>0
  for span in [0,20,40,80,120,160]:
   if span%(2*step):continue
   y=smooth(z,'tri',1+span//step);up,down=pair(y,variation(y))
   out.append(dict(step=step,span=span,up=up,down=down))
  if step==10:
   write('jumps.csv',[dict(start_km=i*.01,lon=q[i,0],lat=q[i,1],dz=z[i+1]-z[i]) for i in np.flatnonzero(abs(np.diff(z))>30)])
 write('resolution.csv',out)
if __name__=='__main__':scan()
~~~~~

## 早期/离线验证-09/controls.py

原文 SHA-256 3c081782c691380333200d0d58531647aeafe0ffb6f0631d2be72c27aba5cd24

~~~~~python
from verify9 import *
from unittest.mock import patch
from tempfile import TemporaryDirectory
def controls():
 setup9();tests()
 xy=np.array([[0.,0.],[.001,.001],[.002,.002]])
 with patch.object(dem,'sample',side_effect=lambda p,s:np.linspace(0,5,len(p))):
  v=estimate_segments([xy,xy],'JAXA');assert abs(v['up_m']-10)<1e-8 and v['down_m']==0
 path=HOME/'官方原版/mount-yun_100k-2026.gpx'
 with patch.object(dem,'sample',side_effect=lambda p,s:np.full(len(p),np.nan) if s==0 else np.arange(len(p))):
  v=estimate_file(path);assert v['selected']=='NASADEM' and 'JAXA' in v['errors']
 with patch.object(dem,'sample',side_effect=lambda p,s:np.full(len(p),np.nan)):
  try:estimate_file(path)
  except ValueError:pass
  else:raise AssertionError('no valid source')
 rows=get(BASE/'replay.csv');assert len(rows)==548 and not any(r['error'] for r in rows) and max(float(r['diff']) for r in rows)<.01
 for r in get(BASE/'stress.csv'):
  if r['id']=='mount-yun_100k-2026' and r['case']=='2':print('Yunqiu',r)
 print('OK')
if __name__=='__main__':controls()
~~~~~

## 早期/离线验证-09/density.py

原文 SHA-256 fe1a15d5751d6e9e00265a7fea76c2f23e0400979275503f3a06f2ea58f19604

~~~~~python
from pathlib import Path
import os,sys
nine=Path(__file__).resolve().parent
home9=nine.parents[1] if (nine.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(home9/'高程研究'/'离线验证-07'))
from offset import *
os.chdir(nine)
def totals9(y):
 # Three physical scales, no altitude from GPX.
 return np.array([pair(y,variation(smooth(y,'tri',n))) for n in [7,9,21]])
def curve(p,km,lo,hi,boost):
 v=p.sum(-1);b=v[...,1];d=b/(2*km)
 alpha=np.clip((hi-d)/(hi-lo),0,1)
 alpha=alpha*alpha*(3-2*alpha)
 beta=np.clip((d-hi)/15,0,1)*boost
 # Convex blend of total variation measures with identical end heights.
 return p[...,1,:]+alpha[...,None]*(p[...,2,:]-p[...,1,:])+beta[...,None]*(p[...,0,:]-p[...,1,:])
def evaluate():
 y=np.load(seven/'aligned.npz');original=np.load(old/'pack.npz')['pred'][:,0];ref=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 km=np.array([float(r['km']) for r in rows]);f=np.array([r['family'] for r in rows]);groups=sorted(set(f));out=[];details={}
 for src,q in [('JAXA',np.stack([totals9(y[k]) for k in ids])),('NASADEM',original[:,1][:,[7,12,21]])]:
  base=original[:,int(src=='NASADEM'),12]
  choices=[(lo,hi,b) for lo in [5,10,15,20,25] for hi in [30,35,40,45,50] for b in [0,.1,.2,.35]]
  preds=np.stack([curve(q,km,*p) for p in choices],axis=1)
  score=lambda a:(abs(a-ref[:,None])/np.clip(.03*ref[:,None],10,100)).max(-1)
  L=score(preds);loss=np.log1p(L)+.25*(L>1)
  per=np.stack([loss[f==g].mean(0) for g in groups])
  cv=np.zeros_like(base);rec=[]
  for i,g in enumerate(groups):
   j=(per.sum(0)-per[i]).argmin();cv[f==g]=preds[f==g,j]
   rec.append(dict(family=g,low=choices[j][0],high=choices[j][1],boost=choices[j][2]))
  write(src+'_folds.csv',rec);print(src,choices[per.mean(0).argmin()],Counter((r['low'],r['high'],r['boost']) for r in rec).most_common(3))
  for key,a in [('base',base),('aligned',q[:,1]),('cv',cv),('fixed',curve(q,km,10,40,0))]:
   details[src+key]=a
   for g,mask in [('all',km>0),('high',ref[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
    loss=np.log1p(score(np.stack([base,a],axis=1)))
    delta=np.array([np.diff(loss[mask&(f==z)].mean(0))[0] for z in sorted(set(f[mask]))]);lo,hi=ci(delta)
    out.append(dict(source=src,method=key,group=g,**stats(a[mask]-ref[mask],ref[mask]),diff=delta.mean(),lo=lo,hi=hi))
 write('comparison.csv',out);np.savez('values.npz',**details)
if __name__=='__main__':evaluate()
~~~~~

## 早期/离线验证-09/estimator.py

原文 SHA-256 b0ec26caef27cebd05c318f1e17f82cca1db03aa072b909e7e27e861229a43ae

~~~~~python
"""Offline cumulative ascent/descent estimator, research version 1.0.0."""
import sys,os,argparse
from pathlib import Path
BASE=Path(__file__).resolve().parent
HOME=BASE.parents[1] if (BASE.parents[1]/'index.json').is_file() else Path(os.environ['TRACKS_DIR'])
DIR=HOME/'高程研究'
sys.path.insert(0,str(DIR/'离线验证-01'))
import predict
from predict import segments,dist,grid,dem,smooth,pair,variation,ET,json,np
VERSION='1.0.0'
def setup9():
 predict.setup()
 for n in ['02','03']:
  for f in (DIR/('离线验证-'+n)/'tiles'/'下载记录').glob('*.json'):
   s,_,x,y=f.name.split('.')[0].split('_');s=int(s)
   path=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][s]/f.name[2:-5]
   info=predict.load(f)
   dem.manifest[s,int(x),int(y)]=dict(文件=str(path),nodata=info['nodata'],sha256=info['sha256'])
def estimate_profile(y,km,source):
 if source not in ('JAXA','NASADEM') or not np.isfinite(km) or km<=0 or len(y)<2 or not np.isfinite(y).all():raise ValueError('invalid continuous segment')
 y=np.asarray(y,dtype=float)
 vs=np.array([variation(smooth(y,'tri',n)) for n in [7,9,21]])
 d=vs[1]/(2*km)
 u=float(np.clip((30-d)/25,0,1)) if source=='JAXA' and len(y)>=21 else 0.
 broad=u*u*(3-2*u);fine=.35*float(np.clip((d-30)/15,0,1)) if source=='JAXA' and len(y)>=21 else 0.
 w=[fine,1-fine-broad,broad]
 v=float(vs@w);a,b=pair(y,v)
 return dict(km=float(km),up_m=float(max(a,0)),down_m=float(max(b,0)),net_m=float(y[-1]-y[0]),weights=w,density=float(d),samples=len(y))
def estimate_segments(lines,src):
 parts=[];s=int(src=='NASADEM')
 for xy in lines:
  km=dist(xy)[-1]/1000;p=grid(xy,20)
  if src=='JAXA':
   p=p+np.array([-3.,6.])/np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
  y=dem.sample(p,s)
  parts.append(estimate_profile(y,km,src))
 return dict(source=src,km=sum(r['km'] for r in parts),up_m=sum(r['up_m'] for r in parts),down_m=sum(r['down_m'] for r in parts),segments=parts)
def estimate_file(path,source='both'):
 if source not in ('both','JAXA','NASADEM'):raise ValueError('unknown source')
 lines=segments(path);ok={};errors={}
 for src in ('JAXA','NASADEM'):
  if source not in ('both',src):continue
  try:ok[src]=estimate_segments(lines,src)
  except (ValueError,OSError) as e:errors[src]=str(e)
 if not ok:raise ValueError(str(errors))
 key=next(iter(ok))
 out=dict(version=VERSION,selected=key,up_m=ok[key]['up_m'],down_m=ok[key]['down_m'],sources=ok,errors=errors)
 if len(ok)==2:out['source_gap_m']=max(abs(ok['JAXA'][k]-ok['NASADEM'][k]) for k in ['up_m','down_m'])
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('gpx',type=Path);p.add_argument('--source',choices=['both','JAXA','NASADEM'],default='both')
 args=p.parse_args();setup9()
 try:print(json.dumps(estimate_file(args.gpx,args.source),ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,TypeError,OSError,ET.XMLSyntaxError) as exc:sys.exit(str(exc))
~~~~~

## 早期/离线验证-09/fresh.py

原文 SHA-256 63b52272b97b1135009f33ce7ea12b381777f19b150dcbf152f7c4f253ddd460

~~~~~python
from ground9 import *
from estimator import setup9,segments,estimate_profile
from predict import dem
import japan
def xy9():
 return {r['编号']:france.points(segments(root/r['文件'])[0]) for r in get(data/'逐线审计.csv') if 'hiroshima' in r['编号']}
def freeze9():
 setup9();a={}
 for k,p in xy9().items():
  h=dem.sample(moved(p[::2],-3,6),0);b=dem.sample(p[::2],0)
  w=estimate_profile(h,dist(p)[-1]/1000,'JAXA')['weights']
  a[k]=np.stack([sections(smooth(b,'tri',9))[0],sum(f*sections(smooth(h,'tri',m))[0] for f,m in zip(w,[7,9,21]))])
  assert np.isfinite(a[k]).all()
 np.savez('fresh.npz',**a)
 dump('fresh.json',dict(utc=time.time(),candidate=sha('estimator.py'),pred=sha('fresh.npz'),threshold='80m mean segment error improve on 2/3 or more, mean route improvement >= 5%, no mean regression 40 or 120m; one event with nested courses; no official test claim'))
def evaluate():
 assert sha('fresh.npz')==load('fresh.json')['pred'] and sha('estimator.py')==load('fresh.json')['candidate']
 out=[];a=np.load('fresh.npz')
 for k,z in japan.profiles8():
  for span in [40,80,120]:
   t=target(z,span);e=abs(a[k]-t).max(-1);v=np.isfinite(t).all(1)
   out.append(dict(key=k,span=span,points=len(z),missing=sum(~np.isfinite(z)),used=sum(v),total=len(v),base=e[0,v].mean(),candidate=e[1,v].mean()))
 write('fresh.csv',out);print(out)
if __name__=='__main__':
 japan.tracks8=xy9
 if 'get' in sys.argv:freeze9();japan.download8()
 else:evaluate()
~~~~~

## 早期/离线验证-09/ground9.py

原文 SHA-256 1a85504af12f3f072d50cbf6c648bc8eb814d60903b48fb0a5554156bceb597f

~~~~~python
from density import *
from estimator import estimate_profile
sys.path.insert(0,str(home9/'高程研究'/'离线验证-08'))
from evaluate8 import profiles8,alps8,eight
os.chdir(nine)
def physical():
 q=np.load(seven/'terrain.npz')
 for r in get(seven/'sweep.csv'):
  if r['src']!='JAXA' or int(r['x'])!=0 or int(r['y'])!=0:continue
  k=r['key'];h=q[k];yield k,r['role'],h[0,40],h[0,33],q[k+'_z']
 os.chdir(eight)
 try:refs=dict(profiles8());refs['76']=alps8()
 finally:os.chdir(nine)
 for k,z in refs.items():yield k,'new',np.load(old/'profiles'/(k+'.npz'))['20'][0],np.load(seven/'aligned.npz')[k],z
def main():
 out=[]
 for k,g,a,y,z in physical():
  w=estimate_profile(y,(len(y)-1)/50,'JAXA')['weights']
  pred=sum(f*sections(smooth(y,'tri',m))[0] for f,m in zip(w,[7,9,21]))
  for method,q in [('base',sections(smooth(a,'tri',9))[0]),('candidate',pred)]:
   for span in [40,80,120]:
    t=target(z,span);e=abs(q-t).max(1)
    out.append(dict(key=k,role=g,span=span,method=method,mae=np.nanmean(e),route=abs(np.nansum(np.where(np.isfinite(t),q-t,0),axis=0)).max(),n=np.isfinite(e).sum()))
 write('terrain.csv',out)
 for gr in [['valid','test','four','US'],['road'],['new']]:
  for span in [40,80,120]:
   def values(m):return np.array([r['mae'] for r in out if r['span']==span and r['method']==m and r['role'] in gr])
   a,b=values('base'),values('candidate')
   print(gr[0],span,len(a),round(a.mean(),3),round(b.mean(),3),np.round(ci(b-a),3))
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-09/reserve9.py

原文 SHA-256 16ac871611c28688a9281557a0e5d42160c90d6fbaaa490f37d9edcc507ce1b3

~~~~~python
from estimator import *
from predict import get,write,sha,dump,load
def reserve():
 setup9();out=[]
 for r in get(DIR/'清单'/'逐线审计.csv'):
  if r['状态']=='双源初筛通过':continue
  v=dict(id=r['编号'],group=r['状态'],reason=r['复核'])
  try:
   q=segments(HOME/r['文件'])
   for src in ['JAXA','NASADEM']:
    try:
     z=estimate_segments(q,src)
     base=np.zeros(2)
     for xy in q:
      y=dem.sample(grid(xy,20),int(src=='NASADEM'))
      base+=pair(y,variation(smooth(y,'tri',9)))
     v.update({src+'_up':z['up_m'],src+'_down':z['down_m'],src+'_base_up':base[0],src+'_base_down':base[1]})
    except (ValueError,OSError) as exc:v[src+'_error']=str(exc)
  except (TypeError,OSError,ValueError) as e:v['error']=str(e)
  out.append(v)
 write(BASE/'isolated.csv',out)
 dump(BASE/'isolation.json',dict(model=sha(BASE/'estimator.py'),pred=sha(BASE/'isolated.csv')))
def score():
 a=load(BASE/'isolation.json');assert a['pred']==sha(BASE/'isolated.csv') and a['model']==sha(BASE/'estimator.py')
 audit={r['编号']:r for r in get(DIR/'清单'/'逐线审计.csv')};out=[]
 for r in get(BASE/'isolated.csv'):
  t=audit[r['id']]
  if not t['官方爬升米'] or not t['官方下降米']:continue
  ref=np.array([float(t['官方爬升米']),float(t['官方下降米'])])
  for key in ['JAXA','JAXA_base','NASADEM']:
   if not r.get(key+'_up'):continue
   u=np.array([float(r[key+'_up']),float(r[key+'_down'])]);e=abs(u-ref)
   out.append(dict(id=r['id'],group=r['group'],method=key,ref_up=ref[0],ref_down=ref[1],up=u[0],down=u[1],worst=e.max(),passed=int(np.all(e<=np.clip(.03*ref,10,100)))))
 if out:write(BASE/'isolated_score.csv',out)
 for group in ['预告','待复核']:
  for m in ['JAXA','JAXA_base','NASADEM']:
   v=[r for r in out if r['group']==group and r['method']==m]
   print(group,m,len(v),sum(r['passed'] for r in v),np.mean([r['worst'] for r in v]) if v else '-')
if __name__=='__main__':reserve() if 'score' not in sys.argv else score()
~~~~~

## 早期/离线验证-09/shape9.py

原文 SHA-256 8d013b9929a2a29b622c95e41a9f8f0df761ff09c21d47570cf80b7c7b078240

~~~~~python
from density import *
# Piecewise-linear mixing in variation space, constrained to non-decreasing preference for finer scales.
def train(q,t,km,fam,penalty=.08):
 knots=np.array([0.,15,30,45,60,85]);levels=np.arange(-1,1.01,.1)
 d=np.clip(q[:,1].sum(-1)/(2*km),0,85-1e-6);s=np.searchsorted(knots,d,side='right')-1
 groups,idx,n=np.unique(fam,return_counts=True,return_inverse=True)
 weight=1/n[idx]
 loss=np.full(len(levels),0.);back=[]
 for k in range(len(knots)-1):
  m=s==k;alpha=(d[m]-knots[k])/(knots[k+1]-knots[k])
  g=levels[:,None,None]*(1-alpha)+levels[None,:,None]*alpha
  a=q[m,1]+np.maximum(g,0)[...,None]*(q[m,0]-q[m,1])+np.maximum(-g,0)[...,None]*(q[m,2]-q[m,1])
  L=(abs(a-t[m])/np.clip(t[m]*.03,10,100)).max(-1)
  cost=(np.log1p(L)+.25*(L>1))@weight[m]+loss[:,None]
  step=levels[None,:]-levels[:,None]
  cost+=penalty*(step**2*10+levels[:,None]**2+levels[None,:]**2)
  cost[(step<0)|(step>.61)]=np.inf
  back.append(cost.argmin(0));loss=cost.min(0)
 path=[loss.argmin()]
 for b in back[::-1]:path.append(b[path[-1]])
 return levels[path[::-1]].round(3)
def estimate(q,km,w):
 g=np.interp(q[...,1,:].sum(-1)/(2*km),[0.,15,30,45,60,85],w)
 return q[...,1,:]+np.maximum(g,0)[...,None]*(q[...,0,:]-q[...,1,:])+np.maximum(-g,0)[...,None]*(q[...,2,:]-q[...,1,:])
def main9():
 y=np.load(seven/'aligned.npz');original=np.load(old/'pack.npz')['pred'][:,0];ref=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 km=np.array([float(r['km']) for r in rows]);f=np.array([r['family'] for r in rows]);groups=sorted(set(f));out=[];detail=[]
 for src,q in [('JAXA',np.stack([totals9(y[k]) for k in ids])),('NASADEM',original[:,1][:,[7,12,21]])]:
  base=original[:,int(src=='NASADEM'),12];z=np.zeros_like(base)
  for pen in [.08,.4]:
   for g in groups:
    m=f!=g;w=train(q[m],ref[m],km[m],f[m],pen);z[~m]=estimate(q[~m],km[~m],w)
    detail.append(dict(source=src,pen=pen,family=g,weights=w.tolist()))
   print(src,pen,train(q,ref,km,f,pen))
   for name,mask in [('all',km>0),('high',ref[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
    loss=np.log1p((abs(np.stack([base,z],axis=1)-ref[:,None])/np.clip(ref[:,None]*.03,10,100)).max(-1))
    delta=np.array([np.diff(loss[mask&(f==k)].mean(0))[0] for k in sorted(set(f[mask]))]);lo,hi=ci(delta)
    out.append(dict(source=src,pen=pen,group=name,**stats(z[mask]-ref[mask],ref[mask]),diff=delta.mean(),lo=lo,hi=hi))
 write('shape.csv',out);write('weights.csv',detail)
if __name__=='__main__':main9()
~~~~~

## 早期/离线验证-09/stress9.py

原文 SHA-256 0fea6147afbe69286544dcbc2d30a84b788ba45429a13def603b1cc32245b0a6

~~~~~python
from density import *
from primary7 import paths7
from estimator import estimate_profile
def perturb():
 setup();co=np.load(data/'coords.npz');out=[];pred=[]
 for i,k in enumerate(ids):
  line=paths7(co[k]);p=np.vstack(line)
  a=sample.sample(moved(p,-3,6),0);assert np.isfinite(a).all()
  arr=np.split(a,np.cumsum([len(r) for r in line])[:-1]);xy=co[k];km=dist(xy)[-1]/1000
  lengths=[km]*4+[dist(line[j])[-1]/1000 for j in [4,5,6]]+[dist(grid(xy,x))[-1]/1000 for x in [10,20]]
  v=[estimate_profile(y,d,'JAXA') for y,d in zip(arr,lengths)]
  z=np.array([[r['up_m'],r['down_m']] for r in v])
  pred.append(z)
  for j in range(len(arr)):
   locked=np.array(v[0]['weights'])@totals9(arr[j])
   out.append(dict(id=rows[i]['id'],case=j,up=z[j,0],down=z[j,1],w7=v[j]['weights'][0],w21=v[j]['weights'][2],fixed_drift=max(abs(locked-z[0])),drift=max(abs(z[j]-z[0]))))
  if i%100==0:print(i,flush=True)
 write('stress.csv',out);p=np.stack(pred)
 assert np.allclose(p[:,0],np.load('values.npz')['JAXAcv'],atol=.01,rtol=0)
 for a in [[1,2,3],[4,5,6],[7,8]]:
  d=abs(p[:,a]-p[:,0:1]).max((1,2));print(np.percentile(d,90),max(d))
if __name__=='__main__':perturb()
~~~~~

## 早期/离线验证-09/verify9.py

原文 SHA-256 5554af82c6fad2ff731f3d290304cc8e552cd5a0daf0ca40f2df83c843ce83c9

~~~~~python
from estimator import *
from predict import get,write
def run():
 setup9();rows=get(DIR/'离线验证-01'/'split.csv');pool={r['编号']:r for r in get(DIR/'清单'/'逐线审计.csv')};q=np.load(BASE/'values.npz')
 j=q['JAXAcv'];n=q['NASADEMbase'];out=[]
 for i,r in enumerate(rows):
  p=HOME/pool[r['id']]['文件']
  try:
   v=estimate_file(p);assert len(v['sources'])==2
   d=max(np.max(abs(np.array([v['sources'][s][key] for key in ['up_m','down_m']])-target)) for s,target in [('JAXA',j[i]),('NASADEM',n[i])])
   a=v['sources']['JAXA'];b=v['sources']['NASADEM']
   out.append(dict(id=r['id'],up=a['up_m'],down=a['down_m'],nasa_up=b['up_m'],nasa_down=b['down_m'],diff=d,error=''))
  except (ValueError,AssertionError) as e:out.append(dict(id=r['id'],error=repr(e)))
  if i%100==0:print(i,flush=True)
 write(BASE/'replay.csv',out);print(len(out),sum(bool(r['error']) for r in out),max(r.get('diff',0) for r in out))
def tests():
 for src in ['JAXA','NASADEM']:
  for h in (np.linspace(-5,400,400),np.zeros(1100),np.tile([.5,1,0,10,25,25,25,25],200),np.random.default_rng(4).normal(size=41).cumsum()):
   def run1(q):return estimate_profile(q,len(h)*.02,src)
   a=run1(h);b=run1(h[::-1]);c=run1(h+890)
   assert np.allclose(a['up_m'],[b['down_m'],c['up_m']])
   assert np.isclose(a['up_m']-a['down_m'],h[-1]-h[0]) and a['up_m']>=0 and a['down_m']>=0
   if np.all(np.diff(h)>=0):assert np.isclose(a['down_m'],0)
  for bad in [[1],[1,np.nan],[0,np.inf]]:
   try:estimate_profile(bad,1,src)
   except ValueError:continue
   raise AssertionError('invalid profile accepted')
if __name__=='__main__':tests();run()
~~~~~

## 早期/离线验证-10/accept10.py

原文 SHA-256 760b77894763ba011e2926f0d8333974941db464d2736c156a1e2103e6fafd51

~~~~~python
import elevation as e
import numpy as np
import csv,time
from unittest.mock import patch
def main():
 e.setup9()
 with (e.ten/'replay.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 with (e.work/'清单'/'逐线审计.csv').open(encoding='utf-8-sig') as f:paths={r['编号']:r['文件'] for r in csv.DictReader(f)}
 track=e.root/paths[rows[0]['id']]
 for miss,expected in [(0,'NASADEM'),(1,'JAXA')]:
  def fake(p,s):return np.full(len(p),np.nan) if s==miss else np.linspace(0,23,len(p))
  with patch.object(e,'sample',side_effect=fake):
   v,p=e.run_file(track,'auto')
   assert v['source']==expected and abs(v['up_m']-23)<1e-6 and 'joint' in v['errors']
 with patch.object(e,'sample',side_effect=lambda p,s:np.full(len(p),np.nan)):
  try:e.run_file(track,'auto')
  except ValueError:pass
  else:raise RuntimeError('unexpected success')
 for sz in (2,3,7,9,15,21,1000):
  xy=np.column_stack([np.arange(sz)/5000,np.zeros(sz)])
  for mode in ('flat','up','noise'):
   def fake(p,s):
    n=len(p)
    if mode=='flat':return np.zeros(n)
    if mode=='up':return np.linspace(0,200,n)
    return np.random.default_rng(115+s).normal(size=n)
   with patch.object(e,'sample',side_effect=fake):
    r,points=e.run_profile([xy,xy],'joint')
    assert abs(r['up_m']-r['down_m']-(400 if mode=='up' else 2*(fake(points[:len(points)//2],0)[-1]-fake(points[:len(points)//2],0)[0])))<1.e-5
    if mode!='noise':assert r['down_m']<1e-6
 start=time.perf_counter();maxerr=0
 for i,r in enumerate(rows):
  v,p=e.run_file(e.root/paths[r['id']],'auto')
  assert v['source']=='joint'
  err=max(abs(v[k+'_m']-float(r[k])) for k in ['up','down'])
  assert err<1e-6 and abs(p[-1]['up_m']-v['up_m'])<1e-6
  maxerr=max(maxerr,err)
  if i%100==0:print(i,flush=True)
 assert len(rows)==548
 print('OK',len(rows),maxerr,time.perf_counter()-start)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-10/all_regions.py

原文 SHA-256 3a6cc2489981c0f50c77101ca5469af1d93b92eb2b107ca867889daceeeb6ae9

~~~~~python
from fusion10 import *
def main():
 sys.path.insert(0,str(home10/'高程研究'/'离线验证-08'))
 import evaluate8,japan
 os.chdir(evaluate8.eight)
 try:extra=dict(japan.profiles8());extra['76']=evaluate8.alps8()
 finally:os.chdir(ten)
 japan.tracks8=lambda:{r['编号']:france.points(__import__('predict').segments(root/r['文件'])[0]) for r in get(data/'逐线审计.csv') if 'hiroshima' in r['编号']}
 os.chdir(nine)
 try:fresh=dict(japan.profiles8())
 finally:os.chdir(ten)
 setup();logs=[];db=np.load(seven/'terrain.npz');par=load('params.json')[0];params=load(six/'model.json')
 def compare(k,role,y,a,b,z):
  km=(len(y)-1)*.02
  for m,u in [('base',smooth(a,'tri',9)),('J',consistent(y,km,par)),('joint',combine10(y,b,km,par,params))]:
   e=abs(sections(u)[0]-target(z)).max(1)
   logs.append(dict(key=k,group=role,method=m,mae=np.nanmean(e),**(match(peaks(smooth(z,'tri',9),10),peaks(u,20)) if np.isfinite(z).all() else {})))
 for r in get(seven/'sweep.csv'):
  if (r['src'],r['x'],r['y'])==('JAXA','0','0'):
   k=r['key'];h=db[k];compare(k,r['role'],h[0,33],h[0,40],h[1,40],db[k+'_z'])
 for k,z in extra.items():
  h=np.load(old/'profiles'/(k+'.npz'))['20'];compare(k,'Eiger' if k=='76' else 'Kagaspa',np.load(seven/'aligned.npz')[k],*h,z)
 for k,p in japan.tracks8().items():
  a=p[::2];compare(k,'Hiroshima',sample.sample(moved(a,-3,6),0),sample.sample(a,0),sample.sample(a,1),fresh[k])
 write('regions.csv',logs)
 for group in [['valid','test','four','US'],['Eiger','Kagaspa'],['Hiroshima'],['road'],['alpine']]:
  for m in ['base','J','joint']:
   a=[r for r in logs if r['group'] in group and r['method']==m]
   print(group[0],m,len(a),round(np.mean([r['mae'] for r in a]),3),sum(r.get('short_hit',0) for r in a),sum(r.get('short',0) for r in a))
if __name__=='__main__':main()
~~~~~
