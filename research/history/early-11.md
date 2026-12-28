# 早期研究与原料接入 · 12

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/离线验证-10/consistent.py

原文 SHA-256 2084a4e784e788579e8f6e747ea3f0eaa9189a7958585d7601797ad49016a8d9

~~~~~python
from gradient10 import *
from scipy.optimize import brentq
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
 r=estimate_profile(y,km,'JAXA');total=r['up_m']+r['down_m']
 z=reconcile(y,predict10(y,par),total)
 assert abs(variation(z)-total)<1e-6 and np.allclose(y[[0,-1]],z[[0,-1]])
 return z
def before():
 setup();bundle={};params=load('params.json')[0]
 for k,p in select().items():
  a=p[::2];y=sample.sample(moved(a,-3,6),0)
  z=consistent(y,(len(a)-1)/50,params);bundle[k]=sections(z)[0]
  assert np.allclose(consistent(y[::-1],(len(a)-1)/50,params)[::-1],z)
 np.savez('constrained.npz',**bundle)
 dump('extra_lock.json',dict(utc=time.time(),script=sha('consistent.py'),pred=sha('constrained.npz'),status='added after official regression of J10 and before scoring Spain, exploratory, same test criteria as seal.json'))
def audit():
 q=np.load(seven/'aligned.npz');par=load('params.json')[0];a=np.load(nine/'values.npz')['JAXAcv']
 out=[]
 for i,k in enumerate(ids):
  y=q[k];km=float(rows[i]['km']);z=consistent(y,km,par)
  assert np.allclose(z,consistent(y[::-1],km,par)[::-1],atol=1e-6)
  e=abs(np.array(pair(z,variation(z)))-a[i]).max()
  out.append(dict(key=k,err=e))
 print('maximum residual',max(r['err'] for r in out));write('identity.csv',out)
if __name__=='__main__':before();audit()
~~~~~

## 早期/离线验证-10/dashboard.py

原文 SHA-256 e9a7b62074cec18b48f1fe2582af14b50c5ca7a0fa01858c5aeae0441d50ab07

~~~~~python
import csv,json
from pathlib import Path as P
from html import escape
def get(p):return list(csv.DictReader(P(p).open(encoding='utf-8-sig')))
a=sorted(get('replay.csv'),key=lambda r:-float(r['worst']))
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>累计升降研究 · 1.0.0</title><style>
*{box-sizing:border-box}body{font:15px/1.65 "Microsoft YaHei",sans-serif;max-width:1160px;width:94%;margin:34px auto;background:#f5f7f8;color:#143248}
h1,h2{line-height:1.4;margin:12px 0}small,b{color:#166f69}select,input,button{max-width:100%;padding:7px 12px;border:1px solid #bfd1d4;background:white;border-radius:6px;font:inherit;margin:4px 2px}button{cursor:pointer}button.on{background:#00665e;color:white}
article{background:white;border-radius:12px;padding:14px;margin:16px 0;border:1px solid #d9e5eb}canvas{display:block;width:100%;height:260px;touch-action:pan-y}#value{min-height:2em;font-weight:bold;color:#00665e}
section{overflow:auto;max-height:65vh;border-radius:8px}table{font-variant-numeric:tabular-nums;width:100%;white-space:nowrap;border-collapse:collapse;background:white}th,td{padding:9px;text-align:right;border-bottom:1px solid #dbe6e6}th{position:sticky;top:0;color:white;background:#153b50}td:first-child,th:first-child{text-align:left}td:first-child{min-width:200px;white-space:normal;overflow-wrap:anywhere}td small{display:block}tr:hover{background:#e4f4f2}.bad{color:#aa3d25;font-weight:bold}
</style>
<small>累计升降研究　/　离线算法 1.0.0</small><h1>地形起伏与赛事公布值</h1>
<p>548 条原版 GPX 中，273 条同时满足爬升、下降两项容差。每项取公布值的 3%，最少 10 米，最多 100 米。原始轨迹只提供平面位置，曲线由高程模型重建。</p>
<article><select id="name" aria-label="剖面示例"><option>云丘山 100K</option><option>Eiger E250</option></select>
<div id="value"></div><canvas id="plot"></canvas><small>沿曲线移动或点击查看累计值。灰线为 JAXA 取样，绿色为双源重建剖面。海拔单位为米。</small></article>
<h2>逐线核对</h2>
<input id="search" type="search" placeholder="搜索地区、赛事、编号">
<button class="on">全部</button><button>双项达标</button><button>官方爬升 ≥ 5000 米</button><button>偏差 ≥ 500 米</button>
<p id="count"></p>
<section><table><thead><tr><th>路线</th><th>距离 km</th><th>官方 ↑ / ↓</th><th>计算 ↑ / ↓</th><th>最大偏差 m</th><th>达标</th></tr></thead><tbody>"""
for r in a:
 up,down,u,d,w,l=[float(r[k]) for k in ['reference_up','reference_down','up','down','worst','L']]
 mode='0'+('1' if l<=1 else '')+('2' if up>=5000 else '')+('3' if w>=500 else '')
 page+=f"""<tr data-mode="{mode}"><td>{escape(r['event'])}<small>{escape(r['region']+' · '+r['id'])}</small></td><td>{float(r['km']):.2f}</td><td>{up:.0f} / {down:.0f}</td><td>{u:.1f} / {d:.1f}</td><td class="{'bad' if w>=500 else ''}">{w:.1f}</td><td>{'是' if l<=1 else '否'}</td></tr>"""
charts=[[[round(float(r[k]),3) for k in ['km','dem_m','profile_m','up_m','down_m']] for r in get(f)] for f in ['yunqiu.csv','eiger_joint.csv']]
page+='''</tbody></table></section><p>按两项绝对误差较大者降序。判定使用未取整数值。赛事口径与地形模型均存在误差，不能仅凭差值认定某方有误。</p>
<script>const data='''+json.dumps(charts,separators=(',',':'))+''';
const $=s=>document.querySelector(s),c=$('#plot'),ctx=c.getContext('2d'),sel=$('#name');
let pos=1;
function draw(){
 const v=data[sel.selectedIndex],w=c.clientWidth,h=c.clientHeight,d=devicePixelRatio;c.width=w*d;c.height=h*d;ctx.scale(d,d);
 const low=Math.floor(Math.min(...v.map(t=>t[1]))/100)*100,high=Math.ceil(Math.max(...v.map(t=>t[1]))/100)*100;
 const x=i=>48+(w-65)*i/(v.length-1),y=z=>h-27-(h-48)*(z-low)/(high-low);
 ctx.font='12px Arial';ctx.fillStyle='#374959';ctx.textAlign='right';
 for(let i=0;i<=4;i++){let z=low+(high-low)*i/4;ctx.fillText(Math.round(z),42,y(z)+4);ctx.strokeStyle='#dfe9ec';ctx.beginPath();ctx.moveTo(48,y(z));ctx.lineTo(w-17,y(z));ctx.stroke()}
 for(const j of [1,2]){ctx.beginPath();v.forEach((r,i)=>ctx.lineTo(x(i),y(r[j])));ctx.strokeStyle=j===1?'#9eaeb9':'#007968';ctx.lineWidth=j===1?1:1.5;ctx.stroke()}
 const i=Math.round(pos*(v.length-1)),r=v[i];ctx.strokeStyle='#d56c27';ctx.beginPath();ctx.moveTo(x(i),12);ctx.lineTo(x(i),h-25);ctx.stroke();ctx.fillText(v[v.length-1][0].toFixed(2)+' km',w-17,h-5);ctx.fillText('0',50,h-5);
 $('#value').textContent=r[0].toFixed(2)+' km　海拔 '+Math.round(r[2])+' m　↑ '+Math.round(r[3])+' m　↓ '+Math.round(r[4])+' m'
}
c.onpointermove=c.onpointerdown=e=>{pos=Math.max(0,Math.min(1,(e.offsetX-48)/(c.clientWidth-65)));draw()};sel.onchange=()=>{pos=1;draw()};window.onresize=draw;draw()
const rows=[...document.querySelectorAll('tbody tr')],buttons=[...document.querySelectorAll('button')];let mode=0;
function filter(){let n=0;for(const row of rows){row.hidden=!row.dataset.mode.includes(String(mode))||!row.cells[0].textContent.toLowerCase().includes($('#search').value.trim().toLowerCase());if(!row.hidden)n++}$('#count').textContent='显示 '+n+' / 548 条';buttons.forEach((b,i)=>b.classList.toggle('on',i===mode))}
buttons.forEach((b,i)=>b.onclick=()=>{mode=i;filter()});$('#search').oninput=filter;filter()</script></html>'''
P('累计升降对照.html').write_text(page,encoding='utf8')
~~~~~

## 早期/离线验证-10/elevation.py

原文 SHA-256 105d8fab24c6d4fe9ec86e41f82557870c5780e5211fd290f264b89be4ad1d51

~~~~~python
"""Offline research algorithm 1.0.0. No race labels, remote requests or altitude tags."""
from pathlib import Path as P,Path
from functools import lru_cache
from lxml import etree as ET
from lxml.etree import XMLSyntaxError
from PIL import Image
from scipy.linalg import solve_banded
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
import argparse,csv,hashlib,math,os,sys,json
import numpy as np
ten=P(__file__).resolve().parent
root=ten.parents[1] if (ten.parent/'清单').is_dir() else P(os.environ['TRACKS_DIR'])
work=root/'高程研究'
manifest={}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def setup9():
 with (work/'清单'/'瓦片状态.csv').open(encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):manifest[int(r['grid'])-3600,int(r['经度']),int(r['纬度'])]=r
 for sub in ['离线验证-01/timing_tiles','离线验证-02/tiles','离线验证-03/tiles']:
  for f in (work/sub/'下载记录').glob('*.json'):
   s,_,x,y=f.name.split('.')[0].split('_');s=int(s);meta=load(f)
   file=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][s]/f.name[2:-5]
   manifest[s,int(x),int(y)]=dict(文件=str(file),sha256=meta['sha256'],nodata=meta['nodata'])
@lru_cache(None)
def checked(file,expected):
 if hashlib.sha256(file.read_bytes()).hexdigest()!=expected:raise ValueError('瓦片哈希不匹配 '+file.name)
@lru_cache(10)
def tile(s,x,y):
 r=manifest[s,x,y];file=root/r['文件'];checked(file,r['sha256'])
 with Image.open(file) as im:a=np.asarray(im,dtype=np.int16)
 if a.shape!=(3600+s,)*2:raise ValueError('瓦片大小不符')
 return a,int(r['nodata'])
@lru_cache(None)
def kernel(m,n):
 if m!='tri':raise ValueError('unknown kernel')
 w=np.bartlett(n+2)[1:-1];return w/w.sum()

def dist(xy):
 lon,lat=np.radians(xy.T)
 return np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2)))]

def grid(xy,h,phase=0):
 d=dist(xy);n=max(1,round(d[-1]/h))
 t=np.linspace(0,d[-1],n+1)
 if phase:t=np.r_[0,t[:-1]+phase*d[-1]/n,d[-1]]
 return np.array([np.interp(t,d,a) for a in xy.T]).T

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

def moved(p,x,y):return p+np.array([x,y])/np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])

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
 r=estimate_profile(y,km,'JAXA');total=r['up_m']+r['down_m']
 z=reconcile(y,predict10(y,par),total)
 assert abs(variation(z)-total)<1e-6 and np.allclose(y[[0,-1]],z[[0,-1]])
 return z

N_WEIGHTS=[2.4889200979598114e-18, <xy>, <xy>, <xy>, <xy>, 3.4614987487512974e-18, <xy>, <xy>, 0.028248379751147874]
def nasa_flat(y):
 y=y.astype(float);a=np.stack([smooth(y,'tri',n) for n in [3,5,9,15,31]])
 anchor=a[2];s=gaussian_filter1d(abs(np.gradient(anchor))*5,8)
 flat=1/(1+(s/2.)**3);steep=s**3/(s**3+729.)
 g=np.stack([flat,(1-flat)*(1-steep),(1-flat)*steep])
 x=(g[:,None]*(a-anchor)).reshape(-1,len(y)).T
 low=1/(1+(gaussian_filter1d(abs(np.gradient(smooth(y,'tri',15)))*5,9)/2.2)**4)
 return anchor+low*(x@N_WEIGHTS)
def combine10(y,b,km,par):
 t=estimate_profile(y,km,'JAXA')
 n=nasa_flat(b)
 v=max(abs(y[-1]-y[0]),.90*(t['up_m']+t['down_m'])+.10*variation(n))
 # The target can exceed raw J variation (or be below the total variation of an interpolated profile).
 # Bound by raw J variation to avoid generating new ascent from nothing.
 v=min(v,variation(y))
 z=reconcile(y,predict10(y,par),v)
 assert abs(variation(z)-v)<1e-6
 return z

def run_profile(lines,src):
 par=[[3, 4.0, 0.0, 0.5, 3.0], [3, 8.0, 0.0, 0.5, 1.5]][int(src=='NASADEM')];pts=[];summ=[];km=0.;a=b=0.
 for idx,xy in enumerate(lines):
  p=grid(xy,20);length=dist(xy)[-1]/1000
  if src=='joint':
   y=sample(moved(p,-3,6),0);n=sample(p,1)
   if not np.isfinite(y).all() or not np.isfinite(n).all():raise ValueError('DEM NoData')
   z=combine10(y,n,length,par)
  elif src=='JAXA':
   y=sample(moved(p,-3,6),0);z=consistent(y,length,par) if np.isfinite(y).all() else None
  elif src=='NASADEM':
   y=sample(p,1);z=smooth(y,'tri',9)
  else:raise ValueError('unknown source')
  if not np.isfinite(y).all():raise ValueError('DEM NoData')
  expected=estimate_profile(y,length,'JAXA' if src=='joint' else src)
  if src=='joint':
   value=variation(nasa_flat(n))
   anchor=expected['up_m']+expected['down_m']
   tv=np.clip(.9*anchor+.1*value,abs(expected['net_m']),variation(y))
   expected['J_total_m']=anchor;expected['Nflat_total_m']=float(value)
   expected['up_m'],expected['down_m']=map(float,pair(y,tv))
  dz=np.r_[0,np.diff(z)];u=np.cumsum(np.maximum(dz,0));v=np.cumsum(np.maximum(-dz,0))
  if max(abs(u[-1]-expected['up_m']),abs(v[-1]-expected['down_m']))>1e-5:raise ValueError('profile totals mismatch')
  for i,(lon,lat) in enumerate(p):
   pts.append(dict(segment=idx,km=km+length*i/(len(z)-1),lon=lon,lat=lat,dem_m=y[i],profile_m=z[i],up_m=a+u[i],down_m=b+v[i]))
  a+=u[-1];b+=v[-1];km+=length;summ.append(expected)
 return dict(version='1.0.0',source=src,km=km,up_m=a,down_m=b,segments=summ),pts
def run_file(path,source):
 lines=segments(path);errors={}
 for s in (['joint','JAXA','NASADEM'] if source=='auto' else [source]):
  try:
   summary,pts=run_profile(lines,s);summary['errors']=errors;return summary,pts
  except (ValueError,OSError) as exc:errors[s]=str(exc)
 raise ValueError(str(errors))
if __name__=='__main__':
 import csv
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('gpx',type=Path);ap.add_argument('--source',choices=['joint','JAXA','NASADEM','auto'],default='auto');ap.add_argument('--csv',type=Path)
 args=ap.parse_args();setup9()
 try:
  summary,pts=run_file(args.gpx,args.source)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(pts[0]));w.writeheader();w.writerows(pts)
  print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False))
 except (TypeError,OSError,ValueError,XMLSyntaxError) as exc:sys.exit(str(exc))
~~~~~

## 早期/离线验证-10/ensemble.py

原文 SHA-256 2004eb4b7c84961a967cca20071c8d388801024565f4a37950806d1bc770c9a9

~~~~~python
from gradient10 import *
def ensemble():
 q=np.load(nine/'values.npz');j=q['JAXAcv'];n=q['NASADEMbase'];a=np.load(seven/'official7.npz')['p'][:,0,0];b=np.load(six/'hybrid.npz')['p'][:,0,3]
 t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 f=np.array([r['family'] for r in rows]);keys=sorted(set(f));out=[];tests=[]
 # All variants preserve aligned JAXA net change.
 h=(j[:,0]-j[:,1])[:,None];u=lambda v:v.sum(-1)[:,None]
 for other,name in [(n,'N9'),(b,'Nflat')]:
  pp=[];params=[]
  for w in np.arange(0,1.01,.1):
   for r in [0,.25,.5,.75,1.]:
    v=np.maximum(abs(h),(1-w)*(u(j)*(1-r)+u(a)*r)+w*u(other))
    pp.append(np.hstack([v+h,v-h])*.5);params.append((w,r))
  p=np.stack(pp,axis=1)
  L=(abs(p-t[:,None])/np.clip(t[:,None]*.03,10,100)).max(-1)
  for priority in [0,.25,1.]:
   loss=np.log1p(L)+priority*(L>1)
   g=np.stack([loss[f==k].mean(0) for k in keys]);pred=np.zeros_like(j)
   for i,k in enumerate(keys):
    m=f==k;idx=(g.sum(0)-g[i]).argmin();pred[m]=p[m,idx];tests.append(dict(source=name,pen=priority,family=k,nasa=params[idx][0],base=params[idx][1]))
   for tag,ix in [('all',t[:,0]>=0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
    out.append(dict(other=name,weight=priority,group=tag,**stats(pred[ix]-t[ix],t[ix])))
 write('ensemble.csv',out);write('ensemble_folds.csv',tests)
if __name__=='__main__':ensemble()
~~~~~

## 早期/离线验证-10/evaluate10.py

原文 SHA-256 290e46b534d0ee921c98ee3265192baaf081d5e078148cfe000a66578ce3cc50

~~~~~python
from consistent import *
def refs():
 tiles={}
 for r in get('mdt.csv'):
  assert sha(r['file'])==r['sha256']
  tiles[int(r['i']),int(r['j'])]=read_tile(P(r['file']).read_bytes())
 for k,p in select().items():
  z=np.full(len(p),np.nan)
  for key in needed(p):
   if key not in tiles:raise RuntimeError(key)
   x,y,dx,dy,a=tiles[key]
   m=(np.floor(p/.04).astype(int)==key).all(1)
   u=(p[m,0]-x)/dx-.5;v=(y-p[m,1])/dy-.5
   i=np.floor(u).astype(int);j=np.floor(v).astype(int)
   assert min(i)>=0 and min(j)>=0 and max(i)+1<a.shape[1] and max(j)+1<a.shape[0]
   t=np.zeros(len(i))
   for b in [0,1]:
    for c in [0,1]:
     h=a[j+b,i+c]
     t+=np.where((h< -500)|(h>5000),np.nan,h)*(1-abs(u-i-c))*(1-abs(v-j-b))
   z[m]=t
  yield k,z
def evaluate10():
 for f,h in load('seal.json')['hashes'].items():assert sha(f)==h
 x=load('extra_lock.json');assert x['script']==sha('consistent.py') and x['pred']==sha('constrained.npz')
 verify=load('joint_lock.json');assert verify['script']==sha('fusion10.py') and verify['pred']==sha('joint.npz')
 joint=np.load('joint.npz');out=[];parts=[];a=np.load('spain.npz');b=np.load('constrained.npz')
 methods=['J9','Jprevious','J10','constrained','joint','N9','N10']
 for k,z in refs():
  event=next(r['event'] for r in (tim if k.startswith('L') else rows) if r['index']==k.lstrip('L'))
  for span in [40,80,120]:
   t=target(z,span);valid=np.isfinite(t).all(1)
   for m in methods:
    y=joint[k] if m=='joint' else b[k] if m=='constrained' else a[k+'_'+m]
    e=abs(y-t).max(1)
    out.append(dict(key=k,event=event,method=m,span=span,points=len(z),invalid=sum(~np.isfinite(z)),jumps=sum(abs(np.diff(z))>30),valid=valid.sum(),blocks=len(e),mae=e[valid].mean() if valid.any() else None))
    if span==80:
     for i in np.flatnonzero(valid):
      parts.append(dict(key=k,method=m,block=i,ref_up=t[i,0],ref_down=t[i,1],up=y[i,0],down=y[i,1],err=e[i]))
 write('spain.csv',out);write('segments.csv',parts);summary=[]
 for span in [40,80,120]:
  def v(m):return np.array([r['mae'] for r in out if r['method']==m and r['span']==span and r['valid']])
  for m in methods:
   y=v(m);b0=v('N9' if m.startswith('N') else 'J9')
   lo,hi=ci(y-b0)
   summary.append(dict(span=span,method=m,n=len(y),base=b0.mean(),mae=y.mean(),change=100*(y.mean()/b0.mean()-1),lo=lo,hi=hi,wins=sum(y<b0)))
 write('summary.csv',summary)
if __name__=='__main__':evaluate10()
~~~~~

## 早期/离线验证-10/external10.py

原文 SHA-256 d871b66fbbaa4c50581120a4d848f577ae798abb010894bc588d1bc2708be8cd

~~~~~python
import elevation as e,csv
import numpy as np
def read(f):
 with f.open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def main():
 e.setup9();out=[]
 for r in read(e.work/'离线验证-02'/'new_index.csv'):
  path=e.root/r['file'];t=np.array([float(r['official_up']),float(r['official_down'])]);a=e.segments(path)
  for mode in ['joint','JAXA','NASADEM','base']:
   try:
    if mode=='base':
     y=e.sample(e.grid(a[0],20),0);q=e.smooth(y,'tri',9);p=e.pair(q,e.variation(q))
    else:
     v,_=e.run_profile(a,mode);p=[v['up_m'],v['down_m']]
    out.append(dict(id=r['id'],series=r['series'],mode=mode,ref_up=t[0],ref_down=t[1],up=p[0],down=p[1],L=max(abs(t-p)/np.clip(t*.03,10,100))))
   except ValueError as exc:print(r['id'],mode,exc)
 with (e.ten/'external.csv').open('w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-10/fetch10.py

原文 SHA-256 86b3ba16fe896944cd8d7b2e2dedc202ec688ffa4bdaf750af5bccbaeccfa30d

~~~~~python
from spanish import *
import concurrent.futures as cf
local=threading.local()
def fetch(key):
 f=P('mdt')/('%d_%d.tif'%key);u=url(key)
 if not hasattr(local,'session'):local.session=requests.Session()
 for i in range(4):
  try:
   if not f.exists():
    r=local.session.get(u,timeout=(10,60));r.raise_for_status()
    x,y,dx,dy,a=read_tile(r.content);f.write_bytes(r.content)
   x,y,dx,dy,a=read_tile(f.read_bytes());assert np.allclose([x,y],np.array(key)*.04+[-.0002,.0402],rtol=0,atol=1e-6)
   return dict(i=key[0],j=key[1],file=f.as_posix(),url=u,sha256=sha(f),utc=f.stat().st_mtime)
  except Exception as e:
   print(key,type(e).__name__,str(e)[:45],flush=True);time.sleep(2**i)
if __name__=='__main__':
 P('mdt').mkdir(exist_ok=True);needed10=sorted(set.union(*(needed(p) for p in select().values())))
 with cf.ThreadPoolExecutor(4) as ex:log=[r for r in ex.map(fetch,needed10) if r]
 write('mdt.csv',log);print(len(log),len(needed10));assert len(log)==len(needed10)
~~~~~

## 早期/离线验证-10/final_check.py

原文 SHA-256 b763f52fd69fe9cf42c8fc10201956465dbf47ab8178c1d34737f347025c5195

~~~~~python
from seal_final import *
def final():
 for file,v in load('final_lock.json')['hashes'].items():assert sha(file)==v
 db=np.load('holdout_predictions.npz');out=[];agg=[];meta=get('holdout.csv')
 for (k,xy),r in zip(paths(),meta):
  p=france.points(xy);z=rge(k,p).astype(float);z[(z< -500)|(z>7000)]=np.nan
  for span in [40,80,120]:
   t=target(z,span);valid=np.isfinite(t).all(1)
   for s in ['base','joint','JAXA','NASADEM']:
    v=db[k+'_'+s];h=sections(v)[0];err=abs(h-t).max(1)
    out.append(dict(key=k,event=r['event'],span=span,source=s,n=len(z),missing=np.isnan(z).sum(),segments=len(t),valid=valid.sum(),eligible=int(valid.mean()>=.9),mae=err[valid].mean(),route_error=abs(h[valid].sum(0)-t[valid].sum(0)).max(),**(match(peaks(smooth(z,'tri',span//10+1),10),peaks(v,20)) if np.isfinite(z).all() else {})))
 write('holdout_results.csv',out)
 for span in [40,80,120]:
  def scores(s):return np.array([r['mae'] for r in out if r['span']==span and r['eligible'] and r['source']==s])
  for s in ['joint','JAXA','NASADEM']:
   a,b=scores('base'),scores(s);lo,hi=ci(b-a)
   agg.append(dict(span=span,source=s,n=len(a),baseline=a.mean(),mae=b.mean(),change=100*(b.mean()/a.mean()-1),lo=lo,hi=hi,wins=sum(b<a)))
 write('holdout_summary.csv',agg)
 m=[r for r in agg if r['source']=='joint'];print('joint gate',all(r['n']>=6 and r['change']<=0 for r in m) and m[1]['change']<=-5 and m[1]['hi']<0)
if __name__=='__main__':final()
~~~~~

## 早期/离线验证-10/fusion10.py

原文 SHA-256 7aafd07268648845d988f5209703dcfdfa6372e327427bcf75abb2cba50b464f

~~~~~python
from consistent import *
from seal6 import hybrid
def combine10(y,b,km,par,params):
 t=estimate_profile(y,km,'JAXA')
 n=hybrid(np.stack([y,b]),params)['Nflat']
 v=max(abs(y[-1]-y[0]),.90*(t['up_m']+t['down_m'])+.10*variation(n))
 # The target can exceed raw J variation (or be below the total variation of an interpolated profile).
 # Bound by raw J variation to avoid generating new ascent from nothing.
 v=min(v,variation(y))
 z=reconcile(y,predict10(y,par),v)
 assert abs(variation(z)-v)<1e-6
 return z
def freeze_combination():
 setup();a={};par=load('params.json')[0];params=load(six/'model.json')
 for k,p in select().items():
  xy=p[::2];y=sample.sample(moved(xy,-3,6),0);b=sample.sample(xy,1)
  z=combine10(y,b,(len(y)-1)/50,par,params);a[k]=sections(z)[0]
 np.savez('joint.npz',**a)
 dump('joint_lock.json',dict(utc=time.time(),script=sha('fusion10.py'),pred=sha('joint.npz'),status='exploratory variant after original freeze, before scoring Spanish DTM'))
def replay_joint():
 out=[];sh=np.load(seven/'aligned.npz');par=load('params.json')[0];params=load(six/'model.json')
 q=np.load(nine/'values.npz')['JAXAcv'];n=np.load(six/'hybrid.npz')['p'][:,0,3]
 for i,k in enumerate(ids):
  y=sh[k];b=np.load(old/'profiles'/(k+'.npz'))['20'][1];km=float(rows[i]['km'])
  z=combine10(y,b,km,par,params);rev=combine10(y[::-1],b[::-1],km,par,params)
  assert np.allclose(z,rev[::-1],atol=1e-6)
  u,d=pair(z,variation(z));out.append(dict(id=rows[i]['id'],up=u,down=d,limit=abs(u+d-.9*q[i].sum()-.1*n[i].sum())))
 write('joint.csv',out);print(max(r['limit'] for r in out))
if __name__=='__main__':freeze_combination();replay_joint()
~~~~~

## 早期/离线验证-10/gradient10.py

原文 SHA-256 6eee377febaff04d2c655d6032e052770f6de862439b60f9337943caab174259

~~~~~python
from spanish import *
from method import relax,strength
from run import setup,sample
from scipy.ndimage import gaussian_filter1d
from itertools import product
from concurrent.futures import ProcessPoolExecutor
options=list(product([3,5,7],[1.,2.,4.,8.],[0.,1.,3.],[0.,.5],[1.5,3.]))
def local10(y,par):
 base,tlow,tmid,thigh,k=par
 s=strength(y,6,11)
 flat=1/(1+(s/k)**4);steep=1/(1+(s/8)**4)
 rate=tlow*flat+(1-flat)*(tmid*steep+thigh*(1-steep))
 return relax(smooth(y,'tri',base),rate)
def predict10(y,par):
 # Blend variable smoothing with fixed triangle. Endpoints are unchanged.
 return .5*smooth(y,'tri',9)+.5*local10(y,par)
def source10(k,j):
 a=np.load(seven/'terrain.npz')
 return a[k][j,40 if j else 33],a[k+'_z']
def loss10(arg):
 k,j=arg;y,z=source10(k,j);t=target(z)
 a=np.stack([predict10(y,par) for par in options])
 e=sections(a)-t;loss=abs(e).max(2).mean(1)+.25*abs(e.sum(1)).max(1)/len(t)
 return loss
def train10():
 regs=get(two/'regions.csv')
 fit=[r['key'] for r in regs if r['role']=='fit']
 with ProcessPoolExecutor(4) as ex:
  scores=np.stack(list(ex.map(loss10,[(k,j) for j in [0,1] for k in fit]))).reshape(2,len(fit),-1).mean(1)
 params=[options[i.argmin()] for i in scores];dump('params.json',params)
 write('training.csv',[dict(param=p,J=score[0],N=score[1]) for p,score in zip(options,scores.T)])
 print(params)
def all10(h,q,par):
 a,b=h;z=predict10(q,par[0]);w=estimate_profile(q,(len(q)-1)/50,'JAXA')['weights']
 return dict(J9=sections(smooth(a,'tri',9))[0],N9=sections(smooth(b,'tri',9))[0],J10=sections(z)[0],N10=sections(predict10(b,par[1]))[0],Jprevious=sum(f*sections(smooth(q,'tri',n))[0] for f,n in zip(w,[7,9,21])))
def freeze():
 setup();pred={};par=load('params.json')
 for k,p in select().items():
  a=p[::2];h=np.array([sample.sample(a,j) for j in [0,1]]);q=sample.sample(moved(a,-3,6),0)
  assert np.isfinite(h).all() and np.isfinite(q).all()
  for m,y in all10(h,q,par).items():pred[k+'_'+m]=y
 np.savez('spain.npz',**pred)
 files=['spanish.py','gradient10.py','params.json','spain.npz']
 dump('seal.json',dict(utc=time.time(),hashes={f:sha(f) for f in files},main='J10 vs J9',control='Jprevious and N10',gate='80m family mean >=5% reduction with paired bootstrap upper bound <0 and no mean regression 40/120. Report missing and exclude invalid blocks identically. Evaluate previous locked estimator separately.'))
if __name__=='__main__':train10();freeze()
~~~~~

## 早期/离线验证-10/holdout.py

原文 SHA-256 9b353d60d583a3b7d2175ae6de799ebf7de9738c9da7a4fe5321e742dfbfcd0e

~~~~~python
from spanish import *
from scipy.spatial import cKDTree
import elevation as engine
def choose():
 co=np.load(data/'coords.npz');mp=np.load(old/'timing_points.npz')
 past=[co[r['key']] for r in get(two/'regions.csv')+get(three/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in get(four/'selected.csv'))
 q=np.load(three/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 # Compare against all previous French points in Cartesian coordinates.
 def xyz(p):
  u,v=np.deg2rad(p.T)
  return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
 tree=cKDTree(xyz(np.vstack(past)));out=[];events=set();others=[]
 for r in sorted(rows+[dict(r,index='L'+r['index'],family='map-'+r['event']) for r in tim],key=lambda r:abs(float(r['km'])-17)):
  if r['region']!='法国' or r['event'] in events or not 6<float(r['km'])<65:continue
  k=r['index'];p=mp[k[1:]] if k.startswith('L') else co[k];a=xyz(p)
  if not (-5<p[0,0]<9.7 and 42<p[0,1]<51.2):continue
  gap=tree.query(a)[0].min()
  if gap<100 or any(h.query(a)[0].min()<100 for h in others):continue
  events.add(r['event']);others.append(cKDTree(a))
  out.append(dict(key=k,event=r['event'],km=r['km'],family=r['family'],min_m=gap))
 write('holdout.csv',out);print(len(out),sum(float(r['km']) for r in out))
if __name__=='__main__':choose()
~~~~~

## 早期/离线验证-10/maps10.py

原文 SHA-256 7a35e303deb6e4f7d740cb858d99bece5aecfdb92d43547daa38fb1013e91b43

~~~~~python
from fusion10 import *
def main():
 setup();db=np.load(old/'timing_points.npz');nasa=np.load(four/'timing.npz');par=load('params.json')[0];params=load(six/'model.json')
 out=[]
 for i,r in enumerate(tim):
  k=r['index'];p=db[k];y=sample.sample(moved(p,-3,6),0);b=nasa[k][1]
  a=dict(key=k,id=r['id'],event=r['event'],screened=r['screened'],reference=float(r['timing_up']),J9=float(r['JAXA']),N9=float(r['NASADEM']))
  if np.isfinite(y).all():
   z=combine10(y,b,float(r['km']),par,params);a['joint']=pair(z,variation(z))[0]
  out.append(a)
  if i%200==0:print(i,flush=True)
 write('timing.csv',out)
 for tag in [0,1]:
  for m in ['J9','N9','joint']:
   selected=[r for r in out if (not tag or r['screened']=='1') and m in r]
   e=np.array([abs(r['reference']-r[m]) for r in selected]);t=np.array([r['reference'] for r in selected])
   print(tag,m,len(e),sum(e<=np.clip(.03*t,10,100)),np.mean(e))
if __name__=='__main__':main()
~~~~~

## 早期/离线验证-10/official10.py

原文 SHA-256 c5a36d1335711623cebde444e173b4c16239cd0ca6205d28e03ef8f78cd06aaa

~~~~~python
from gradient10 import *
def score10():
 par=load('params.json')
 ref=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')]);p=np.load(old/'pack.npz')['pred'][:,0,:,12]
 trial=[];sh=np.load(seven/'aligned.npz')
 for k in ids:
  a,b=sh[k],np.load(old/'profiles'/(k+'.npz'))['20'][1]
  z=[predict10(y,m) for y,m in zip([a,b],par)]
  for y,m,x in zip([a,b],par,z):
   assert np.allclose(x,predict10(y[::-1],m)[::-1])
   assert np.allclose(x[[0,-1]],y[[0,-1]]) and variation(x)<=variation(y)+.000001
  trial.append(totals(z))
 trial=np.stack(trial);out=[]
 for j,s in enumerate(sources):
  for name,v in [('base',p[:,j]),('candidate',trial[:,j])]:
   for g,ix in [('all',np.ones(len(ref),bool)),('high',ref[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ('常规','挑战')]:
    out.append(dict(src=s,method=name,group=g,**stats(v[ix]-ref[ix],ref[ix])))
 write('official.csv',out);np.savez('pred.npz',p=trial)
def compare():
 db=np.load(seven/'terrain.npz');par=load('params.json');out=[]
 for r in get(seven/'sweep.csv'):
  if (r['src'],r['x'],r['y'])!=('JAXA','0','0'):continue
  k=r['key'];h=db[k];z=db[k+'_z'];t=target(z)
  for m,v in all10(h[:,40],h[0,33],par).items():
   out.append(dict(key=k,role=r['role'],method=m,error=np.nanmean(abs(v-t).max(1))))
 write('physical.csv',out)
 for role in ['fit','valid','test','US','four','alpine','road']:
  print(role,[(m,round(float(np.mean([r['error'] for r in out if r['role']==role and r['method']==m])),3)) for m in ['J9','Jprevious','J10','N9','N10']])
if __name__=='__main__':score10();compare()
~~~~~

## 早期/离线验证-10/profile10.py

原文 SHA-256 b054f741479454080d4161a12d0d4f62c12e4671bab97d6e64701b2ad480a93b

~~~~~python
"""Generate a continuous elevation profile consistent with the experimental totals."""
from pathlib import Path
import sys,os
cwd10=Path.cwd()
from fusion10 import *
from estimator import segments,setup9,estimate_profile
from lxml.etree import XMLSyntaxError
import argparse
os.chdir(cwd10)
def run_profile(lines,src):
 par=load(ten/'params.json')[int(src=='NASADEM')];params=load(six/'model.json');pts=[];summ=[];km=0.;a=b=0.
 for idx,xy in enumerate(lines):
  p=grid(xy,20);length=dist(xy)[-1]/1000
  if src=='joint':
   y=sample.sample(moved(p,-3,6),0);n=sample.sample(p,1)
   if not np.isfinite(y).all() or not np.isfinite(n).all():raise ValueError('DEM NoData')
   z=combine10(y,n,length,par,params)
  elif src=='JAXA':
   y=sample.sample(moved(p,-3,6),0);z=consistent(y,length,par) if np.isfinite(y).all() else None
  elif src=='NASADEM':
   y=sample.sample(p,1);z=smooth(y,'tri',9)
  else:raise ValueError('unknown source')
  if not np.isfinite(y).all():raise ValueError('DEM NoData')
  expected=estimate_profile(y,length,'JAXA' if src=='joint' else src)
  if src=='joint':
   value=variation(hybrid(np.stack([y,n]),params)['Nflat'])
   anchor=expected['up_m']+expected['down_m']
   tv=np.clip(.9*anchor+.1*value,abs(expected['net_m']),variation(y))
   expected['J_total_m']=anchor;expected['Nflat_total_m']=float(value)
   expected['up_m'],expected['down_m']=map(float,pair(y,tv))
  dz=np.r_[0,np.diff(z)];u=np.cumsum(np.maximum(dz,0));v=np.cumsum(np.maximum(-dz,0))
  if max(abs(u[-1]-expected['up_m']),abs(v[-1]-expected['down_m']))>1e-5:raise ValueError('profile totals mismatch')
  for i,(lon,lat) in enumerate(p):
   pts.append(dict(segment=idx,km=km+length*i/(len(z)-1),lon=lon,lat=lat,dem_m=y[i],profile_m=z[i],up_m=a+u[i],down_m=b+v[i]))
  a+=u[-1];b+=v[-1];km+=length;summ.append(expected)
 return dict(version='1.0.0',source=src,km=km,up_m=a,down_m=b,segments=summ),pts
def run_file(path,source):
 lines=segments(path);errors={}
 for s in (['joint','JAXA','NASADEM'] if source=='auto' else [source]):
  try:
   summary,pts=run_profile(lines,s);summary['errors']=errors;return summary,pts
  except (ValueError,OSError) as exc:errors[s]=str(exc)
 raise ValueError(str(errors))
if __name__=='__main__':
 import csv
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('gpx',type=Path);ap.add_argument('--source',choices=['joint','JAXA','NASADEM','auto'],default='auto');ap.add_argument('--csv',type=Path)
 args=ap.parse_args();setup9()
 try:
  summary,pts=run_file(args.gpx,args.source)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(pts[0]));w.writeheader();w.writerows(pts)
  print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False))
 except (TypeError,OSError,ValueError,XMLSyntaxError) as exc:sys.exit(str(exc))
~~~~~

## 早期/离线验证-10/replay10.py

原文 SHA-256 da485cdbaeea511854f102a33ae01c84247f85b7cf3307ec7fa92cc38e5f19b9

~~~~~python
from profile10 import *
import time
from unittest.mock import patch
def tests():
 setup9()
 p=home10/'官方原版/mount-yun_100k-2026.gpx'
 for j,expected in [(0,'NASADEM'),(1,'JAXA')]:
  def fake(x,s):return np.full(len(x),np.nan) if s==j else np.linspace(1,10,len(x))
  with patch.object(sample,'sample',side_effect=fake):
   a,b=run_file(p,'auto');assert a['source']==expected and 'joint' in a['errors'] and abs(a['up_m']-9)<1e-6
 with patch.object(sample,'sample',side_effect=lambda p,s:np.linspace(0,15,len(p))):
  xy=np.array([[0.,0.],[.001,.001],[.002,.002]])
  a,b=run_profile([xy,xy],'joint')
  assert abs(a['up_m']-30)<1.e-6 and abs(a['down_m'])<1.e-6
 with patch.object(sample,'sample',side_effect=lambda p,s:np.full(len(p),np.nan)):
  try:run_file(p,'auto')
  except ValueError:pass
  else:raise AssertionError('missing values accepted')
 print('fallback tests passed')
def replay():
 tests();pool=pools();out=[]
 for i,r in enumerate(get(ten/'joint.csv')):
  t=pool[r['id']];start=time.perf_counter()
  v,p=run_file(root/t['文件'],'auto');elapsed=time.perf_counter()-start
  assert v['source']=='joint' and abs(p[-1]['up_m']-v['up_m'])<1e-8
  e=max(abs(float(r['up'])-v['up_m']),abs(float(r['down'])-v['down_m']))
  assert e<.01,(r,e)
  a,b=float(t['官方爬升米']),float(t['官方下降米']);u,d=v['up_m'],v['down_m']
  out.append(dict(id=r['id'],event=t['赛事'],region=t['地区'],km=v['km'],reference_up=a,reference_down=b,up=u,down=d,worst=max(abs(u-a),abs(d-b)),L=max(abs(u-a)/np.clip(a*.03,10,100),abs(d-b)/np.clip(b*.03,10,100)),replay_error=e,seconds=elapsed))
  if i%100==0:print(i,flush=True)
 write(ten/'replay.csv',out);print('pass',sum(r['L']<=1 for r in out),'seconds',sum(r['seconds'] for r in out))
if __name__=='__main__':replay()
~~~~~

## 早期/离线验证-10/robust10.py

原文 SHA-256 b4d5f99570c14b0adc9c3da005b7716933938a65e530b0cceeff87a7491196c5

~~~~~python
from fusion10 import *
def audit10():
 s=get(nine/'stress.csv');v=np.array([[float(r['up']),float(r['down'])] for r in s]).reshape(548,9,2)
 n=np.load(six/'hybrid.npz')['p'][:,:,3]
 h=v[:,:,0]-v[:,:,1];V=np.maximum(abs(h),.9*v.sum(-1)+.1*n.sum(-1))
 a=np.stack([(V+h)/2,(V-h)/2],axis=2)
 registered=np.array([[float(r['up']),float(r['down'])] for r in get('joint.csv')])
 assert np.max(abs(a[:,0]-registered))<.01
 f=np.array([r['family'] for r in rows]);t=np.array([[float(r['ref_up']),float(r['ref_down'])] for r in get(five/'official.csv')])
 baseline=np.load(six/'hybrid.npz')['p'][:,0,0];D=np.stack([baseline,a[:,0]],axis=1)-t[:,None]
 L=(abs(D)/np.clip(.03*t[:,None],10,100)).max(-1)
 for k in [[1,2,3],[4,5,6],[7,8]]:
  diff=abs(a[:,k]-a[:,0:1]).max((1,2));print(np.percentile(diff,90),diff.max())
 out=[]
 for label,ix in [('all',t[:,0]>=0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
  x=np.stack([np.log1p(L[ix&(f==k)]).mean(0) for k in sorted(set(f[ix]))])
  d=x[:,1]-x[:,0];lo,hi=ci(d)
  out.append(dict(group=label,**stats(D[ix,1],t[ix]),over500=sum(abs(D[ix,1]).max(1)>=500),family_diff=d.mean(),lo=lo,hi=hi))
 write('joint_metrics.csv',out)
if __name__=='__main__':audit10()
~~~~~

## 早期/离线验证-10/seal_final.py

原文 SHA-256 bb0a1fc7d062798fefd987de1036c1d934b5092b00ade07192b50f1bb5f96b1a

~~~~~python
from holdout import *
def paths():
 co=np.load(data/'coords.npz');mp=np.load(old/'timing_points.npz')
 for r in get('holdout.csv'):
  k=r['key'];yield k,mp[k[1:]] if k.startswith('L') else co[k]
def seal():
 engine.setup9();v={}
 for k,xy in paths():
  a=france.points(xy)[::2];z=engine.sample(a,0);v[k+'_base']=smooth(z,'tri',9)
  for s in ('joint','JAXA','NASADEM'):
   summary,p=engine.run_profile([xy],s)
   assert np.max(abs(a-np.array([[t['lon'],t['lat']] for t in p])))<1e-8
   v[k+'_'+s]=np.array([t['profile_m'] for t in p])
 np.savez('holdout_predictions.npz',**v)
 names=['elevation.py','holdout.csv','holdout.py','holdout_predictions.npz','seal_final.py']
 dump('final_lock.json',dict(utc=time.time(),hashes={f:sha(f) for f in names},primary='joint vs JAXA unshifted tri9. Mean 80m span worst-axis errors per 500m, then equal route means. Require >=5% reduction and paired bootstrap 95% upper bound below zero, no regression on averaged 40/120m. Secondary measures and known official results cannot replace these gates. No more tuning on these references. Exclude blocks with missing reference or elevation outside -500..7000 m; publish all missing counts. Require 6 usable routes with >=90% valid blocks.',seed=2404))
def download():
 france.src.mkdir(exist_ok=True);jobs=[]
 for k,xy in paths():
  p=france.points(xy);jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print('batches',len(jobs),flush=True)
 with france.ThreadPoolExecutor(4) as ex:rec=[r for r in ex.map(france.task,jobs) if r]
 write('ign.csv',rec);print('received',len(rec));assert len(rec)==len(jobs)
if __name__=='__main__':
 if 'get' in sys.argv:download()
 else:seal()
~~~~~

## 早期/离线验证-10/spanish.py

原文 SHA-256 a18c62e888331cc65702a291b3c6c50f5f90bb758432757c82514a889cc29ed1

~~~~~python
from pathlib import Path
import os,sys,requests,threading,io
from PIL import Image
ten=Path(__file__).resolve().parent
home10=ten.parents[1] if (ten.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(home10/'高程研究'/'离线验证-09'))
from density import *
from estimator import estimate_profile
os.chdir(ten)
def select():
 co=np.load(data/'coords.npz');mp=np.load(old/'timing_points.npz')
 ans={}
 for r in rows:
  if r['region']=='西班牙' and r['index'] in ['246','315','336']:ans[r['index']]=co[r['index']]
 for event in sorted({r['event'] for r in tim if r['region']=='西班牙'}):
  if event in set(r['event'] for r in rows if r['region']=='西班牙'):continue
  r=min([r for r in tim if r['event']==event],key=lambda r:abs(float(r['km'])-20))
  if float(r['km'])<=55:ans['L'+r['index']]=mp[r['index']]
 return {k:france.points(xy) for k,xy in ans.items()}
def needed(p):return set(map(tuple,np.floor(p/.04).astype(int)))
def url(key):
 x,y=np.array(key)*.04
 return f'<source-url>
def read_tile(b):
 with Image.open(io.BytesIO(b)) as im:
  t=im.tag_v2;dx,dy,_=t[33550];x,y=t[33922][3:5]
  assert abs(dx-.000045)<1e-6 and abs(dy-.000045)<1e-6
  return x,y,dx,dy,np.array(im).astype(float)
if __name__=='__main__':
 for k,p in select().items():print(k,len(p),len(needed(p)),p[0])
~~~~~

## 早期/离线验证-10/standalone.py

原文 SHA-256 817ba6d25a868ac5db18abf518585069e1da62cc7f83a550689a88df4c0fa7d7

~~~~~python
from pathlib import Path
import ast,os,json
base=Path(__file__).resolve().parent
root=base.parents[1] if (base.parents[1]/'index.json').exists() else Path(os.environ['TRACKS_DIR'])
def path(n):return root/'高程研究'/('离线验证-%02d'%n) if n!=10 else base
def functions(n,file,names):
 src=(path(n)/(file+'.py')).read_text(encoding='utf-8-sig');code=ast.parse(src);items={v.name:ast.get_source_segment(src,v) for v in code.body if isinstance(v,ast.FunctionDef)}
 return '\n\n'.join(items[name] for name in names.split())+'\n\n'
s='''"""Offline research algorithm 1.0.0. No race labels, remote requests or altitude tags."""
from pathlib import Path as P,Path
from functools import lru_cache
from lxml import etree as ET
from lxml.etree import XMLSyntaxError
from PIL import Image
from scipy.linalg import solve_banded
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
import argparse,csv,hashlib,math,os,sys,json
import numpy as np
ten=P(__file__).resolve().parent
root=ten.parents[1] if (ten.parent/'清单').is_dir() else P(os.environ['TRACKS_DIR'])
work=root/'高程研究'
manifest={}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def setup9():
 with (work/'清单'/'瓦片状态.csv').open(encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):manifest[int(r['grid'])-3600,int(r['经度']),int(r['纬度'])]=r
 for sub in ['离线验证-01/timing_tiles','离线验证-02/tiles','离线验证-03/tiles']:
  for f in (work/sub/'下载记录').glob('*.json'):
   s,_,x,y=f.name.split('.')[0].split('_');s=int(s);meta=load(f)
   file=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][s]/f.name[2:-5]
   manifest[s,int(x),int(y)]=dict(文件=str(file),sha256=meta['sha256'],nodata=meta['nodata'])
@lru_cache(None)
def checked(file,expected):
 if hashlib.sha256(file.read_bytes()).hexdigest()!=expected:raise ValueError('瓦片哈希不匹配 '+file.name)
@lru_cache(10)
def tile(s,x,y):
 r=manifest[s,x,y];file=root/r['文件'];checked(file,r['sha256'])
 with Image.open(file) as im:a=np.asarray(im,dtype=np.int16)
 if a.shape!=(3600+s,)*2:raise ValueError('瓦片大小不符')
 return a,int(r['nodata'])
@lru_cache(None)
def kernel(m,n):
 if m!='tri':raise ValueError('unknown kernel')
 w=np.bartlett(n+2)[1:-1];return w/w.sum()

'''
s+=functions(1,'sample','dist grid sample')+functions(1,'predict','segments')+functions(1,'algo','smooth variation pair')
s+=functions(3,'method','strength relax')+functions(7,'offset','moved')+functions(9,'estimator','estimate_profile')
s+=functions(10,'gradient10','local10 predict10')+functions(10,'consistent','reconcile consistent')
s+='N_WEIGHTS='+repr(json.loads((path(6)/'model.json').read_text())['N'])+'\n'
s+='''def nasa_flat(y):
 y=y.astype(float);a=np.stack([smooth(y,'tri',n) for n in [3,5,9,15,31]])
 anchor=a[2];s=gaussian_filter1d(abs(np.gradient(anchor))*5,8)
 flat=1/(1+(s/2.)**3);steep=s**3/(s**3+729.)
 g=np.stack([flat,(1-flat)*(1-steep),(1-flat)*steep])
 x=(g[:,None]*(a-anchor)).reshape(-1,len(y)).T
 low=1/(1+(gaussian_filter1d(abs(np.gradient(smooth(y,'tri',15)))*5,9)/2.2)**4)
 return anchor+low*(x@N_WEIGHTS)
'''
s+=functions(10,'fusion10','combine10')
src=(base/'profile10.py').read_text();s+=src[src.index('def run_profile'):]
s=s.replace("hybrid(np.stack([y,b]),params)['Nflat']",'nasa_flat(b)').replace("hybrid(np.stack([y,n]),params)['Nflat']",'nasa_flat(n)').replace("load(six/'model.json')","None").replace("sample.sample(","sample(").replace("load(ten/'params.json')",repr(json.loads((base/'params.json').read_text())))
s=s.replace('combine10(y,b,km,par,params)','combine10(y,b,km,par)').replace('combine10(y,n,length,par,params)','combine10(y,n,length,par)').replace(';params=None;',';')
(base/'elevation.py').write_text(s,encoding='utf8')
~~~~~

## 早期/离线验证-10/ui10.py

原文 SHA-256 f307d998b771dece8a52ac9af868415330b301b17287313daad8fee48a19ea46

~~~~~python
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as ph:
 b=ph.chromium.launch(channel='msedge',headless=True);p=b.new_page()
 errors=[];p.on('pageerror',lambda e:errors.append(e))
 p.goto((Path(__file__).resolve().parent/'累计升降对照.html').as_uri())
 for w in [1150,380]:
  p.set_viewport_size(dict(width=w,height=780))
  p.locator('select').select_option(index=1)
  assert '15405' in p.locator('#value').inner_text()
  p.locator('canvas').click(position=dict(x=125,y=60))
  assert '15405' not in p.locator('#value').inner_text()
  p.locator('select').select_option(index=0)
  assert '4395' in p.locator('#value').inner_text()
  for i,n in enumerate([548,273,52,14]):
   p.locator('button').nth(i).click()
   assert p.locator('tbody tr:visible').count()==n
  p.locator('button').first.click();p.locator('#search').fill('中国')
  assert p.locator('tbody tr:visible').count()==41
  p.locator('#search').fill('')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close();print('UI OK')
~~~~~

## 早期/离线验证-10/verify_archive.py

原文 SHA-256 b8b764062def6f72a74621dd64c3c6e54677a863576e54010aa34c94cef83fff

~~~~~python
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parent
def verify():
 v=json.loads((root/'manifest.json').read_text(encoding='utf8'))
 for file,h in v.items():
  assert hashlib.sha256((root/file).read_bytes()).hexdigest()==h,file
 for f in root.glob('*.md'):
  for url in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
   if not url.startswith('https:'):assert (root/url).is_file(),url
 print('verified',len(v))
if __name__=='__main__':verify()
~~~~~

## 早期/第三阶段/accept3.py

原文 SHA-256 9f59468f05a22cefacbb5b865758a3a984eb9601177ade6c747f83b0870550b2

~~~~~python
from common3 import *
from route3 import compare
import concurrent.futures as cf,time
def chunk(t):
 i,count=t
 items={r['编号']:ROOT/r['文件'] for r in read(W/'清单'/'逐线审计.csv')}
 other={r['id']:ROOT/r['file'] for r in read(stage(2)/'new_index.csv')}
 other.update({r['key']:ROOT/r['file'] for r in read(P2/'appendix.csv')})
 cases=[r for r in read('stress'+str(i)+'.csv') if r['case']=='0']
 pairs=[(rows[int(r['idx'])]['id'],r,items[rows[int(r['idx'])]['id']]) for r in cases]
 for r in [r for r in read('extra3.csv') if r['method']=='candidate'][i::count]:pairs.append((r['key'],r,other[r['key']]))
 report=[]
 for key,r,path in pairs:
  s=time.perf_counter();a,pts=compare(path);t=time.perf_counter()-s
  u,d=[a['candidate'][k+'_m'] for k in ['up','down']]
  err=max(abs(u-float(r['up'])),abs(d-float(r['down'])))
  assert err<.01 and len(a['segments'])==1 and a['source']=='joint',(key,err)
  z=np.array([p['candidate_m'] for p in pts]);p=E.pair(z,E.variation(z))
  assert max(abs(p-np.array([u,d])))<1e-6
  report.append(dict(key=key,km=a['km'],old_up=a['baseline']['up_m'],old_down=a['baseline']['down_m'],up=u,down=d,err=err,seconds=t))
 return report
def run():
 with cf.ProcessPoolExecutor(3) as ex:
  a=[r for b in ex.map(chunk,[(i,3) for i in range(3)]) for r in b]
 assert len(a)==589
 print('ok',len(a),max(r['err'] for r in a));save('accept3.csv',a)
if __name__=='__main__':run()
~~~~~

## 早期/第三阶段/america3.py

原文 SHA-256 ad9eeaf27aab8b0a0842dbaf544ecf8ec0633b978147167b8a080d05845afb91

~~~~~python
from common3 import *
from joint3 import average,local,match
from PIL import Image
import io,requests,time,concurrent.futures as cf
URL='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
SIZE=512
def pixels(p):
 x,y=(p*10800-.5).T;i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 for a in (0,1):
  for b in (0,1):yield i+a,j+b,(1-abs(x-i-a))*(1-abs(y-j-b))
def jobs(points):
 keys=set()
 for p in points.values():
  for x,y,_ in pixels(p):keys.update(zip(x//SIZE,y//SIZE))
 return sorted(keys)
def make():
 co=np.load(W/'清单'/'coords.npz');db=np.load(P2/'surface.npz');points={};predictions={}
 for r in rows:
  if r['region']!='美国':continue
  k=r['index'];xy=co[k];d=E.dist(xy);n=round(d[-1]/20)
  p=np.array([np.interp(np.linspace(0,d[-1],n*2+1),d,a) for a in xy.T]).T
  points[k]=p;h=db[k];a=base(h,d[-1]/1000)
  assert len(a)==n+1
  change=average(h,None,load('two.json'));b=local(h,a,change,1.2,.5)
  for name,v in [('old',a),('free',b),('keep',match(h,a,b))]:predictions[k+'_'+name]=v
 np.savez_compressed('america.npz',**points);np.savez_compressed('america_pred.npz',**predictions)
 print(len(points),len(jobs(points)))
 files=['america3.py','bias.py','joint3.py','two.json','america.npz','america_pred.npz']
 dump('america_lock.json',dict(time=time.time(),hashes={f:sha(f) for f in files},note='USGS 1/3 arcsec, lengths 10m and 80m span, compare previous 7 vs other 14. Full tracks overlap old and among themselves. Old official totals known. Diagnostics only.'))
def bounds(i,j):return np.array([i,j,i+1,j+1])*SIZE/10800
def decode(blob,i,j):
 with Image.open(io.BytesIO(blob)) as im:
  assert im.mode=='F' and im.size==(SIZE,SIZE)
  assert np.allclose(im.tag_v2[33550][:2],1/10800,rtol=0,atol=1.e-10)
  assert np.allclose(im.tag_v2[33922][3:5],bounds(i,j)[[0,3]],rtol=0,atol=1.e-8)
  return np.array(im)
def fetch(key):
 i,j=map(int,key);f=P('usgs')/f'{i}_{j}.tif';log=f.with_suffix('.json')
 if log.exists():
  r=load(log);assert r['sha256']==sha(f);return r
 for prec in [11,12,10,13]:
  params=dict(bboxSR=4326,imageSR=4326,bbox=','.join(format(v,'.%df'%prec) for v in bounds(i,j)),size='512,512',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',compression='LZ77',f='image')
  try:
   r=requests.get(URL,params=params,timeout=(15,60));r.raise_for_status()
   decode(r.content,i,j)
   with f.open('xb') as output:output.write(r.content)
   rec=dict(x=i,y=j,file=f.as_posix(),url=r.url,sha256=sha(f),utc=f.stat().st_mtime)
   dump(log,rec);return rec
  except (requests.RequestException,OSError) as e:print(i,j,type(e).__name__,str(e)[:48],flush=True);time.sleep(3)
def check():
 for f,h in load('america_lock.json')['hashes'].items():assert sha(f)==h
def download():
 check();p=np.load('america.npz');P('usgs').mkdir(exist_ok=True)
 prev={(int(r['x']),int(r['y'])):r for r in read(stage(6)/'usgs.csv')}
 extra=[k for k in jobs(p) if k not in prev]
 print(len(extra),flush=True)
 with cf.ThreadPoolExecutor(4) as pool:rec=[r for r in pool.map(fetch,extra) if r]
 save('usgs.csv',rec);print(len(rec),len(extra));assert len(rec)==len(extra)
def profiles():
 check();tiles={}
 for folder in [stage(6),P('.')]:
  for r in read(folder/'usgs.csv'):
   k=int(r['x']),int(r['y']);f=folder/r['file'];assert sha(f)==r['sha256']
   tiles[k]=decode(f.read_bytes(),*k)
 for k,p in np.load('america.npz').items():
  v=np.zeros(len(p))
  for u,w,t in pixels(p):
   a=np.array([tiles[x//SIZE,y//SIZE][SIZE-1-y%SIZE,x%SIZE] for x,y in zip(u,w)])
   assert np.all((a>-500)&(a<7000))
   v+=t*a
  yield k,v
def assess():
 t,q=paired();d=np.load('america_pred.npz');out=[]
 for k,z in profiles():
  i=next(j for j,r in enumerate(rows) if r['index']==k)
  for span in [0,40,80,120]:
   ref=split(tri(z,span//10+1),50);tr=ref.sum(0)
   for name in ['old','free','keep']:
    a=split(d[k+'_'+name]);e=abs(a-ref).max(1)
    out.append(dict(key=k,id=rows[i]['id'],known=int(k in '43 59 50 53 56 60 63'.split()),span=span,method=name,official_up=t[i,0],official_down=t[i,1],usgs_up=tr[0],usgs_down=tr[1],up=a.sum(0)[0],down=a.sum(0)[1],mae=e.mean(),official_gap=max(abs(t[i]-tr)),algorithm_gap=max(abs(a.sum(0)-tr))))
 save('us_results.csv',out)
 for known in [0,1]:
  for name in ['old','free','keep']:
   g=[r for r in out if r['span']==80 and r['method']==name and r['known']==known]
   print(known,name,len(g),*[round(np.mean([r[a] for r in g]),2) for a in ['mae','official_gap','algorithm_gap']])
if __name__=='__main__':{'make':make,'fetch':download,'assess':assess}[sys.argv[1]]()
~~~~~

## 早期/第三阶段/assess3.py

原文 SHA-256 5dce268128c517618a47c68b2161e415384d12a633ab6528311c292dc2a19cbe

~~~~~python
from freeze3 import *
from scipy.signal import find_peaks,peak_widths
def peaks(z,step):
 items=[]
 for sign in [-1,1]:
  ix,_=find_peaks(sign*z,prominence=5.)
  widths=peak_widths(sign*z,ix)[0]*step
  items.extend((int(j)*step,sign,w) for j,w in zip(ix,widths))
 return items
def matched(a,b):
 cand=sorted((abs(x-y),i,j) for i,(x,s,w) in enumerate(a) for j,(y,t,v) in enumerate(b) if s==t and abs(x-y)<=40)
 used=set();got=set()
 for d,i,j in cand:
  if i in got or j in used:continue
  used.add(j);got.add(i)
 short={i for i,r in enumerate(a) if r[2]<=160}
 return dict(true=len(a),predicted=len(b),hit=len(got),short=len(short),short_hit=len(got&short))
def references3():
 check()
 meta=read('ign.csv');assert len(meta)==228
 for k,p in np.load('new.npz').items():
  arr=[]
  for r in meta:
   if k!=r['index']:continue
   assert sha(r['path'])==r['sha256'] and len(arr)==int(r['start'])
   assert float(load('lock3.json')['utc'])<__import__('datetime').datetime.fromisoformat(r['utc']).timestamp()
   a=load(r['path'])['elevations'];assert len(a)==int(r['n'])
   for x in a:
    assert max(abs(p[len(arr)]-[x['lon'],x['lat']]))<1e-6
    arr.append(x['z'] if x['measures'][0]['source_name']=='RGE Alti IGN' and -500<x['z']<7000 else np.nan)
  assert len(arr)==len(p)
  yield k,np.array(arr)
def score3():
 db=np.load('frozen.npz');out=[];summary=[]
 for k,z in references3():
  for span in (40,80,120):
   s=tri(z,span//10+1);t=split(s,50);valid=np.isfinite(t).all(1)
   for method in METHODS:
    b=db[k+'_'+method];e=split(b)-t
    p=matched(peaks(s,10),peaks(b,20)) if np.isfinite(s).all() else {}
    out.append(dict(key=k,span=span,method=method,eligible=valid.mean()>=.90,n=len(valid),valid=sum(valid),mae=np.nanmean(abs(e).max(1)) if valid.any() else np.nan,net=np.nanmean(abs(e[:,0]-e[:,1]))/2 if valid.any() else np.nan,variation=np.nanmean(abs(e.sum(1)))/2 if valid.any() else np.nan,**p))
 for span in (40,80,120):
  def get(m):return [r for r in out if r['eligible'] and r['span']==span and r['method']==m]
  def err(m):return np.array([r['mae'] for r in get(m)])
  a=err('old')
  for method in METHODS:
   b=err(method);d=b-a
   lo,hi=np.percentile(np.random.default_rng(31008).choice(d,size=(10000,len(a))).mean(1),[2.5,97.5])
   extra={f:sum(r.get(f,0) for r in get(method)) for f in ['short','short_hit','true','hit','predicted']}
   summary.append(dict(span=span,method=method,n=len(b),mae=b.mean(),gain_pct=(1-b.mean()/a.mean())*100,wins=sum(d<0),low=lo,high=hi,worst=get(method)[d.argmax()]['key'],degradation=d.max(),**extra))
   if span==80:print(method,len(b),round(b.mean(),3),round(100-100*b.mean()/a.mean(),2),sum(d<0),round(lo,3),round(hi,3),extra)
 save('holdout3.csv',out);save('summary3.csv',summary)
if __name__=='__main__':score3()
~~~~~

## 早期/第三阶段/bias.py

原文 SHA-256 a39373b44b35219125d3791c57b2da239cd9bad95c08b45d13b4191fd31e509f

~~~~~python
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.optimize import brentq
def smooth(a,w):
 return gaussian_filter1d(a,w,mode='reflect')
def inputs(h):
 j,n=h[:2,0];f=[]
 for heights in h[:2]:
  y,a,b,c,d=heights
  x=(a-b)/2;v=(c-d)/2;r=(a+b+c+d)/4-y
  g=np.hypot(x,v);s=np.gradient(y)
  f.extend([x,v,g,r,abs(s),smooth(y,2)-y,smooth(y,5)-y])
  for width in [2,8]:
   f.extend([smooth(z,width) for z in [x,v,g,r,abs(s),abs(r),abs(y-smooth(y,1.3))]])
  f.extend([smooth(g,24),smooth(abs(r),24),smooth(abs(s),24)])
 delta=n-j
 f.extend([delta,smooth(delta,2),smooth(delta,10),smooth(delta,40),smooth(abs(delta-smooth(delta,5)),4)])
 for a,b in [(1,2),(3,4)]:
  diff=(h[0,a]-h[0,b]-h[1,a]+h[1,b])*.5
  f.extend([smooth(diff,3),smooth(abs(diff),3)])
 if len(h)==3:
  c=h[2,0]
  for d in [j-c,n-c]:
   f.extend([d,smooth(d,2),smooth(d,8),smooth(d,30),smooth(abs(d-smooth(d,6)),4)])
  for w in (1,2,6):
   f.extend([smooth(c,w)-c,smooth(abs(np.gradient(c)),w),smooth(abs(c-smooth(c,1.4)),w)])
 return np.stack(f,1)
def fit(records,seed=402,dim=12,iters=120,size=22000):
 x=[];target=[];pos=[];prior=[];offset=0
 rng=np.random.default_rng(seed)
 for key,h,km,z,g in records:
  a=h[0,0];t=gaussian_filter1d(z,1.7,mode='nearest')[::2]-a;d=len(t)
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
def infer(h,m):
 x=np.clip((inputs(h)-m['mu'])/m['std'],-5,5)
 y=np.column_stack([x,np.ones(len(x))])@np.asarray(m['w'])
 return np.tanh(y)@np.asarray(m['v'])
def shape(h,old,correction,width=1.6,strength=1):
 j=h[0,0];d=np.arange(len(j))
 candidate=smooth(j+correction,width)
 w=np.minimum(d,d[::-1])
 # At the ends keep both elevation anchors with a short continuous transition.
 return old+strength*(candidate-old)*np.minimum(1,w/10)
def tv(z):return abs(np.diff(z)).sum()
def project(j,z,old,rate=0):
 v=tv(old)
 t=np.clip(tv(z),max(abs(j[-1]-j[0]),v*(1-rate)),min(tv(j),v*(1+rate)))
 if abs(tv(z)-t)<1e-7:return z
 # First try to redistribute variation across existing slopes.
 d=np.diff(z);vup=np.maximum(d,0);vdn=np.maximum(-d,0)
 step=(t-tv(z))/2
 if min(vup.sum(),vdn.sum())>.0001:
  residual=step*np.r_[0,np.cumsum(vup/vup.sum()-vdn/vdn.sum())]
  if max(abs(residual))<3:return z+residual
 # Modify local relief around a low frequency envelope, leaving end levels fixed.
 q=smooth(z,6)
 q+=np.linspace(z[0]-q[0],z[-1]-q[-1],len(z))
 if t<tv(z):
  if tv(q)>t:q=np.linspace(j[0],j[-1],len(z))
 else:
  q=2*z-q
  if tv(q)<t:q=j
 if abs(tv(q)-t)<1.e-7:return q
 a=brentq(lambda u:tv(z+u*(q-z))-t,0.,1.)
 return z+a*(q-z)
~~~~~

## 早期/第三阶段/browser_test.py

原文 SHA-256 14f3165a7710a472938da1a1e905a551b0adb991941706c525944502f7692439

~~~~~python
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
def run():
 with sync_playwright() as play:
  b=play.chromium.launch(channel='msedge',headless=True)
  page=b.new_page(viewport=dict(width=1152,height=800),offline=True)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((Path(sys.argv[1]) if len(sys.argv)>1 else Path('分段对照.html')).resolve().as_uri())
  assert page.locator('#route option').count()==86
  print(page.locator('#stats').inner_text())
  for i in range(86):
   page.select_option('#route',str(i))
   page.select_option('#axis',index=i%2)
   page.select_option('#method',index=2 if i<21 else 4)
   assert page.locator('#graph').evaluate('(e)=>e.width>0')
   if page.locator('#list button').count():page.locator('#list button').last.click()
  page.set_viewport_size(dict(width=375,height=750))
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  print('OK',page.locator('#detail').inner_text());b.close()
if __name__=='__main__':run()
~~~~~

## 早期/第三阶段/candidate.py

原文 SHA-256 bfa79eee72e250f56abeced2dc2a53c143151694eaf05d2b843dd9e1d01e9fd6

~~~~~python
from joint3 import *
def restore(j,z,a):
 # Find a profile with baseline total variation. Move continuously through the envelope before resorting to raw heights.
 target=tv(a);distance=tv(z)-target
 if abs(distance)<1e-8:return z
 q=smooth(z,6)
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
def model(h,km,ms,c=None,width=1.2,weight=.5):
 a=base(h,km)
 if len(a)<51:return a,a
 d=average(h,c,ms)
 if c is not None:
  # Reduce the influence of the added source in steep terrain and at isolated disagreements.
  disagreement=c-h[0,0]
  high=smooth(abs(disagreement-smooth(disagreement,12)),6)
  rough=smooth(np.hypot(h[0,1]-h[0,2],h[0,3]-h[0,4])/2,6)
  weight=weight/(1+(high/8)**2+(rough/10)**2)
 b=local(h,a,d,width,weight)
 # Short segments fade smoothly toward the base.
 b=a+(b-a)*min(1,(len(a)-51)/50)
 return b,restore(h[0,0],b,a)
def profile_test():
 db=np.load(P2/'surface.npz');t,q=paired();ms=load('two.json')
 out=[]
 for i,r in enumerate(rows):
  h=db[r['index']]
  km=float(lengths[i])
  a=base(h,km);u,b=model(h,km,ms);_,rev=model(h[:,:,::-1],km,ms)
  err=max(abs(q[i]-E.pair(b,tv(b))));gap=abs(b-a)
  assert max(abs(b-rev[::-1]))<1.e-5 and err<.01 and np.allclose(b[[0,-1]],a[[0,-1]])
  out.append(dict(id=r['id'],max_total_change=err,max_reverse=max(abs(b-rev[::-1])),max_move=max(gap),p95_move=np.percentile(gap,95),raw_change=(tv(u)-tv(a))/2))
 save('shape_check.csv',out)
 for k in ['max_total_change','max_reverse','max_move','p95_move']:
  print(k,np.round(np.percentile([r[k] for r in out],[50,95,100]),8))
if __name__=='__main__':
 lengths=[r['km'] for r in read(stage(10)/'replay.csv')];profile_test()
~~~~~

## 早期/第三阶段/check_grid.py

原文 SHA-256 2aa0cb40b38a7c24d0a5db7b9fde5d238536c733b6f44bf82d5e02715fc829f5

~~~~~python
from grid3 import *
import struct
def independent(x,y,i):
 # Ask libtiff to decode a single full-sized numeric tile from the COG.
 head=bytearray(path(x,y,-1).read_bytes())
 raw=path(x,y,i).read_bytes()
 off=struct.unpack_from('<I',head,4)[0];n=struct.unpack_from('<H',head,off)[0]
 for j in range(n):
  k=off+2+j*12;tag,kind,count,pos=struct.unpack_from('<HHII',head,k)
  if tag in (324,325):
   assert kind==4
   value=len(head) if tag==324 else len(raw)
   struct.pack_into('<'+'I'*count,head,pos,*[value]*count)
 with Image.open(io.BytesIO(bytes(head)+raw)) as im:
  q=np.asarray(im)[:1024,:1024]
  assert np.array_equal(q,decode(raw))
def verify():
 table=read('cog.csv')
 for r in table:
  x,y,i=map(int,(r['x'],r['y'],r['index']))
  assert sha(r['file'])==r['sha256'] and path(x,y,i)==P(r['file'])
  if i>=0:
   off,count=info(path(x,y,-1).read_bytes(),x,y)[i]
   assert (off,count)==(int(r['start']),int(r['count']))
   independent(x,y,i)
 print('verified headers, byte ranges and numeric values',len(table))
if __name__=='__main__':
 if len(sys.argv)>1:independent(-122,38,3)
 else:verify()
~~~~~

## 早期/第三阶段/common3.py

原文 SHA-256 89e4db841e733112d7ef9a9b3e0f16003b33312788020d828978c16ea3c35019

~~~~~python
from pathlib import Path
import os,sys
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1] if (HOME.parent/'清单').is_dir() else Path(os.environ['TRACKS_DIR'])
P2=ROOT/'高程研究'/'第二阶段'
sys.path.insert(0,str(P2))
from phase import *
from surface import terrain
from spatial import base,tri,split
def references(table,folder):
 for r in read(table):
  assert sha(folder/r['path'])==r['sha256']
def prepare():
 for k,v in load(P2/'manifest.json').items():assert sha(P2/k)==v,k
 print('second stage verified')
 files=np.load(P2/'reserved.npz');meta=read(P2/'reserved_ign.csv')
 db=np.load(P2/'region_surface.npz');out={}
 references(P2/'reserved_ign.csv',P2)
 for k in files.files:
  v=[]
  for r in meta:
   if r['index']==k:
    for a in load(P2/r['path'])['elevations']:
     v.append(a['z'] if a['measures'][0]['source_name']=='RGE Alti IGN' and -500<a['z']<7000 else np.nan)
  out[k]=np.asarray(v)
 np.savez_compressed('previous.npz',**out)
def records():
 for db,tab,group in [('development.npz','dev.csv','train'),('sections.npz','extra.csv','train'),('region_surface.npz','reserved.csv','dev')]:
  q=np.load(P2/db);zz=np.load(HOME/'previous.npz')
  for r in read(P2/tab):
   k=r['key'];z=zz[k] if group=='dev' else q[k+'_z']
   if group=='dev' and k=='234':continue
   h=q[k];km=float(r['km']);g=r.get('group',group)
   yield k,h,km,z,g
if __name__=='__main__':
 prepare();out=[]
 for k,h,km,z,g in records():
  assert h.shape[2]*2-1==len(z),(k,h.shape,len(z))
  a=base(h,km);u=tri(z,9);d=split(a)-split(u,50)
  out.append(dict(key=k,group=g,km=km,net=np.nanmean(abs(d[:,0]-d[:,1]))/2,tv=np.nanmean(abs(d.sum(1)))/2,mae=np.nanmean(abs(d).max(1)),avg=np.nanmean(a-u[::2]),sd=np.nanstd(a-u[::2])))
 save('components.csv',out)
 for g in sorted(set(r['group'] for r in out)):
  v=[r for r in out if r['group']==g];print(g,len(v),*[round(np.mean([r[m] for r in v]),2) for m in ['net','tv','mae','avg','sd']])
~~~~~

## 早期/第三阶段/confirm3.py

原文 SHA-256 174adb418d459632bd117beb96c35205def5d7148770a9d1da3efff5168d9efb

~~~~~python
from relief import *
import time
CHECKS=['old','fixed','third_fixed','soft2','soft3']
def predict_final(p):
 h=terrain(p[::2]);c=sample(p[::2]);a,_,b,_,v=estimate(p,c)
 return [a,b,v,sharpen(a,b,h,c,'soft',1.5),sharpen(a,v,h,c,'soft',1.5)]
def lock():
 check();assert not P('follow').exists() and not P('confirm_lock.json').exists()
 E.setup9();pred={};db=np.load('confirm.npz')
 for k,p in db.items():
  for name,z in zip(CHECKS,predict_final(p)):
   assert np.isfinite(z).all()
   pred[k+'_'+name]=z
   assert max(abs(z[[0,-1]]-pred[k+'_old'][[0,-1]]))<1.e-6 and abs(tv(z)-tv(pred[k+'_old']))<1e-5
 np.savez_compressed('confirm_pred.npz',**pred)
 files=['confirm3.py','confirm_select.py','confirm.npz','confirm.csv','confirm_pred.npz','relief.py','assess3.py','lock3.json','relief_summary.csv','cog.csv']
 dump('confirm_lock.json',dict(utc=time.time(),hashes={k:sha(k) for k in files},primary='soft3 vs old; soft2 prespecified two DEM alternative. 1.5x bounded residual, 3 sample sigma; keep totals. Same metrics and thresholds as lock3 + no regression in short_hits or all hits at 80m. New segments >=150m from prior reference locations. Event overlap allowed, paired per segment. n>=20.',seed=31008))
 print(len(pred),sum((len(p)+189)//190 for p in db.values()))
def verify_confirm():
 check()
 for k,h in load('confirm_lock.json')['hashes'].items():assert sha(k)==h
def fetch():
 verify_confirm()
 for i in (1,2):sys.path.insert(0,str(stage(i)))
 import france
 os.chdir(HOME);france.src=P('follow');france.src.mkdir(exist_ok=True);jobs=[]
 for k,p in np.load('confirm.npz').items():jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print(len(jobs),flush=True)
 with france.ThreadPoolExecutor(5) as pool:result=[x for x in pool.map(france.task,jobs) if x]
 save('follow.csv',result);print(len(result));assert len(result)==len(jobs)
if __name__=='__main__':{'fetch':fetch,'freeze':lock}[sys.argv[1]]()
~~~~~

## 早期/第三阶段/confirm_select.py

原文 SHA-256 2d4f027470563a62ec56830f46391953f16e4c458c3a6612f87664b0f96d2767

~~~~~python
from grid3 import *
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
 db1=np.load('new.npz');past.extend(db1[k] for k in db1.files)
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=E.grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(300,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):
   if not all(path(*index).exists() for index,*_ in indices(p[::2])):continue
   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=E.dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('confirm.csv',picks);np.savez('confirm.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/第三阶段/dashboard3.py

原文 SHA-256 0737164d17a90a2162cb709f2982e1576563c75da0bb85aa1409d1489be4b340

~~~~~python
from assess3 import *
import america3
def build():
 out=[]
 us=np.load('america_pred.npz');fr=np.load('frozen.npz')
 a=read('accept3.csv')
 def item(k,name,km,z,data,official=None):
  ref=tri(z,9)
  def values(y,step):
   q=split(y,step).round(2)
   return [[float(v) if np.isfinite(v) else None for v in row] for row in q]
  out.append(dict(key=k,title=name,km=round(km,2),ref=values(ref,50),models={m:values(d,25) for m,d in data.items()},official=official))
 t,_=paired()
 for k,z in america3.profiles():
  i=next(i for i,r in enumerate(rows) if r['index']==k)
  r=rows[i];name=r['id'];km=float(r['km'])
  b=next(x for x in a if x['key']==name)
  assert abs(float(b['old_up'])-sum(split(us[k+'_old'])[:,0]))<.01
  item('US'+k,'美国 · '+name,km,z,{'原算法':us[k+'_old'],'保持总量':us[k+'_keep'],'自由调整':us[k+'_free']},t[i].tolist())
 for k,z in references3():
  r=next(r for r in read('new.csv') if r['key']==k)
  item('FR'+k,'法国 · '+r['event'],float(r['km']),z,{label:fr[k+'_'+m] for m,label in zip(METHODS,['原算法','双源候选','保持总量','三源探索','三源保持总量'])})
 import grade_final
 last=np.load('confirm_pred.npz')
 for k,z in grade_final.references3():
  r=next(r for r in read('confirm.csv') if r['key']==k)
  item('FR2_'+k,'法国复核 · '+r['event'],float(r['km']),z,{label:last[k+'_'+m] for m,label in zip(grade_final.CHECKS,['原算法','双源保持总量','三源保持总量','双源短坡修正','三源短坡修正'])})
 body=P('view3.txt').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(out,ensure_ascii=False,allow_nan=False).replace('<','\\u003c'))
 P('分段对照.html').write_text(body,encoding='utf8')
if __name__=='__main__':build()
~~~~~

## 早期/第三阶段/download3.py

原文 SHA-256 e900514f23684157ac89521cbfa1447d995a1b9c6599f7150d9a6f7c40e9f13a

~~~~~python
from grid3 import *
import requests,concurrent.futures as cf,time,threading
from collections import defaultdict
local=threading.local()
def fetch(x,y,idx,start,count):
 f=path(x,y,idx)
 if f.exists():
  assert f.stat().st_size==count
  return f.read_bytes()
 if not hasattr(local,'s'):local.s=requests.Session()
 for trial in range(4):
  try:
   r=local.s.get(url(x,y),headers={'Range':f'bytes={start}-{start+count-1}'},timeout=45)
   r.raise_for_status()
   assert r.status_code==206 and len(r.content)==count and r.headers['Content-Range'].startswith(f'bytes {start}-{start+count-1}/'),(r.status_code,len(r.content),r.headers.get('Content-Range'))
   if idx<0:info(r.content,x,y)
   else:decode(r.content)
   try:
    with f.open('xb') as out:out.write(r.content)
   except FileExistsError:
    if f.read_bytes()!=r.content:raise ValueError('Concurrent block mismatch')
   return r.content
  except Exception as e:
   print(x,y,idx,trial,type(e).__name__,str(e)[:100],flush=True)
   if trial==3 or isinstance(e,AssertionError):raise
   time.sleep(2+trial*3)
def task(pair):
 x,y=pair;blocks=info(fetch(x,y,-1,0,16384),x,y);log=[]
 for i in [-1]+needs[pair]:
  start,count=blocks[i] if i>=0 else (0,16384)
  fetch(x,y,i,start,count)
  log.append(dict(x=x,y=y,index=i,url=url(x,y),start=start,count=count,file=str(path(x,y,i).as_posix()),sha256=sha(path(x,y,i))))
 print(x,y,len(log),flush=True)
 return log
if __name__=='__main__':
 P('cog').mkdir(exist_ok=True)
 needs=defaultdict(list)
 for x,y,i in load('need.json'):needs[x,y].append(i)
 with cf.ThreadPoolExecutor(5) as ex:log=[r for group in ex.map(task,needs) for r in group]
 save('cog.csv',log)
~~~~~

## 早期/第三阶段/engine3.py

原文 SHA-256 e080c32e73de1aba0ca33bdee353e2778c2e519131bf0fb37e5fc4c5ac1dd9d9

~~~~~python
"""Third-stage two-source research candidate. No elevation tags or race metadata."""
from pathlib import Path
import os,sys,json,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1] if (HERE.parent/'清单').is_dir() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(ROOT/'高程研究'/'第二阶段'))
import elevation11 as current
E=current.E
def load_models():
    data=(HERE/'two.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!='fb79aab6597258480a263305aac3cc4578e1cc522986975a2acc5a9cd8bf9637':
        raise ValueError('模型校验失败')
    return json.loads(data)
MS=load_models()

def smooth(a,w):
 return gaussian_filter1d(a,w,mode='reflect')

def inputs(h):
 j,n=h[:2,0];f=[]
 for heights in h[:2]:
  y,a,b,c,d=heights
  x=(a-b)/2;v=(c-d)/2;r=(a+b+c+d)/4-y
  g=np.hypot(x,v);s=np.gradient(y)
  f.extend([x,v,g,r,abs(s),smooth(y,2)-y,smooth(y,5)-y])
  for width in [2,8]:
   f.extend([smooth(z,width) for z in [x,v,g,r,abs(s),abs(r),abs(y-smooth(y,1.3))]])
  f.extend([smooth(g,24),smooth(abs(r),24),smooth(abs(s),24)])
 delta=n-j
 f.extend([delta,smooth(delta,2),smooth(delta,10),smooth(delta,40),smooth(abs(delta-smooth(delta,5)),4)])
 for a,b in [(1,2),(3,4)]:
  diff=(h[0,a]-h[0,b]-h[1,a]+h[1,b])*.5
  f.extend([smooth(diff,3),smooth(abs(diff),3)])
 if len(h)==3:
  c=h[2,0]
  for d in [j-c,n-c]:
   f.extend([d,smooth(d,2),smooth(d,8),smooth(d,30),smooth(abs(d-smooth(d,6)),4)])
  for w in (1,2,6):
   f.extend([smooth(c,w)-c,smooth(abs(np.gradient(c)),w),smooth(abs(c-smooth(c,1.4)),w)])
 return np.stack(f,1)

def infer(h,m):
 x=np.clip((inputs(h)-m['mu'])/m['std'],-5,5)
 y=np.column_stack([x,np.ones(len(x))])@np.asarray(m['w'])
 return np.tanh(y)@np.asarray(m['v'])

def tv(z):return abs(np.diff(z)).sum()

def augmented(h,c):
 return np.concatenate([h,np.broadcast_to(c,(1,5,len(c)))]) if c is not None else h

def average(h,c,ms):
 return np.mean([infer(augmented(h,c),m) for m in ms],axis=0)

def local(h,old,d,width,blend):
 b=h[0,0]+d
 mask=1/(1+(smooth(abs(np.gradient(smooth(b,2))),5)/.95)**2)
 z=smooth(b,width)*(1-mask)+smooth(b,2.6)*mask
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
 q=smooth(z,6)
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

def limit(q,x,cap=2500,width=1250):
 return x*np.clip((cap+width-q)/width,0,1)*np.clip(q/300,0,1)

def profiles(h,km):
    j,n=h[:,0]
    old=E.combine10(j,n,km,[3,4.,0.,.5,3.])
    if len(old)<52:return old,old,old
    adjustment=average(h,None,MS)
    b=local(h,old,adjustment,1.2,.5)
    b=old+(b-old)*min(1,(len(old)-51)/50)
    v=tv(old)
    target=np.clip(v+limit(v/2,tv(b)-v,1500),abs(old[-1]-old[0]),tv(j))
    keep=restore(j,b,v)
    test=restore(j,b,target) if abs(target-v)>1.e-7 else keep
    if abs(tv(test)-target)>1e-5 or abs(tv(keep)-v)>1e-5:raise ValueError("总起伏不匹配")
    return old,keep,test
~~~~~

## 早期/第三阶段/evaluate3.py

原文 SHA-256 bec6f2959a18f30348185c6de8a594a35645d3d431ec38e7bced223846a98904

~~~~~python
from grid3 import *
from bias import project,smooth,shape,tv
def prep():
 meta=read('cog.csv')
 for r in meta:
  assert sha(r['file'])==r['sha256']
 q=np.load('coordinates.npz');summ={};db={}
 for name in q.files:
  p=q[name];c=sample(p)
  db[name]=c
 np.savez_compressed('cop.npz',**db)
def stats(cases):
 out=[]
 for k,h,km,z,g in records():
  target=split(tri(z,9),50);c=np.load('cop.npz')[g+'_'+k];a=base(h,km)
  for label,v in cases(a,h,c):
   d=split(v)-target
   out.append(dict(key=k,group=g,method=label,net=np.nanmean(abs(d[:,0]-d[:,1]))/2,tv=np.nanmean(abs(d.sum(1)))/2,mae=np.nanmean(abs(d).max(1)),route=max(abs(np.nansum(d,0)))))
 return out
def candidates(a,h,c):
 yield 'base',a
 for n in [3,5,7,9]:
  v=tri(c,n)
  yield f'C{n}',v
  yield f'blend{n}',.5*(a+v)
  for w in [.5,1.]:
   b=stitch(a,v,w)
   yield f'bounded{n}_{w}',project(h[0,0],b,a)
def stitch(a,c,w):
 d=np.arange(len(a));w=w*np.minimum(1,np.minimum(d,d[::-1])/10)
 return a+w*(c-a-np.median(c-a))
def summary(out):
 methods=list(dict.fromkeys(r['method'] for r in out))
 print('method','train','dev','US','alpine','road','test','four','flat')
 for m in methods:
  print(m,*[round(np.mean([r['mae'] for r in out if r['group']==g and r['method']==m]),3) for g in ['train','dev','US','alpine','road','test','four','valid']])
if __name__=='__main__':
 prep();out=stats(candidates);save('cop_eval.csv',out);summary(out)
~~~~~

## 早期/第三阶段/external3.py

原文 SHA-256 d962f0615d7d058f419648f4becf444e69134d6e6c830f61d3938be848b3009a

~~~~~python
from common3 import *
import engine3 as engine
from fit import score
def compare():
 E.manifest.update(engine.E.manifest)
 out=[]
 for r in read(P2/'replay11.csv'):
  if r['group']=='main':continue
  key=r['key'];p=ROOT/('官方原版/'+key+'.gpx') if r['group']=='utmb' else ROOT/next(u['file'] for u in read(P2/'appendix.csv') if u['key']==key)
  if not p.exists():p=ROOT/next(u['file'] for u in read(stage(2)/'new_index.csv') if u['id']==key)
  xy,=E.segments(p);h=terrain(E.grid(xy,20));a,_,b=engine.profiles(h,E.dist(xy)[-1]/1000)
  for m,v in [('base',a),('candidate',b)]:
   q=np.array(E.pair(v,E.variation(v)));t=np.array([float(r[k]) for k in ['reference_up','reference_down']])
   out.append(dict(key=key,group=r['group'],method=m,up=q[0],down=q[1],worst=max(abs(q-t)),L=max(abs(q-t)/np.clip(.03*t,10,100))))
 save('extra3.csv',out)
 for g in ['utmb','new','duplicate']:
  for m in ['base','candidate']:
   v=[r for r in out if r['method']==m and r['group']==g];print(g,m,len(v),sum(r['L']<=1 for r in v),round(np.mean([r['worst'] for r in v]),2))
def timed():
 E.setup9();t=read(stage(10)/'timing.csv');xy=np.load(stage(1)/'timing_points.npz');aux=read(stage(1)/'timing_plus.csv')
 out=[];bigs={r['key'] for r in read(P2/'timed.csv')}
 for r,u in zip(t,aux):
  k=r['key'];assert k==u['index']
  if not r['joint']:continue
  a=float(r['joint'])
  if k in bigs:new=a
  else:
   h=terrain(xy[k]);q,_,z=engine.profiles(h,float(u['km']))
   assert abs(E.pair(q,E.variation(q))[0]-a)<.01
   new=E.pair(z,E.variation(z))[0]
  ref=float(r['reference'])
  out.append(dict(key=k,event=r['event'],screened=r['screened'],ref=ref,base=a,candidate=new))
  if len(out)%200==0:print(len(out),flush=True)
 save('timing3.csv',out)
 for g in ['all','screened']:
  for m in ['base','candidate']:
   v=[r for r in out if g=='all' or r['screened']=='1']
   e=np.array([abs(r['ref']-r[m]) for r in v]);u=np.array([r['ref'] for r in v])
   print(g,m,len(v),sum(e<=np.clip(.03*u,10,100)),sum(e>=500),np.mean(e))
if __name__=='__main__':compare();timed()
~~~~~

## 早期/第三阶段/fetch3.py

原文 SHA-256 1a93653e1feb30c356867697c6d3a39759dbc022491f5e1c14e5c3ae22856818

~~~~~python
from freeze3 import *
def fetch():
 check()
 for i in (1,2):sys.path.insert(0,str(stage(i)))
 import france
 os.chdir(HOME);france.src=P('ign');france.src.mkdir(exist_ok=True);jobs=[]
 for k,p in np.load('new.npz').items():jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print('requested',len(jobs),flush=True)
 with france.ThreadPoolExecutor(5) as pool:ans=[t for t in pool.map(france.task,jobs) if t]
 save('ign.csv',ans);print('received',len(ans));assert len(ans)==len(jobs)
if __name__=='__main__':fetch()
~~~~~

## 早期/第三阶段/freeze3.py

原文 SHA-256 bffb1e1b2804f2432cffa0906a664ed6136411d31ca01bddca4111ed92645748

~~~~~python
from candidate import *
import engine3,time
METHODS=['old','dual','fixed','third','third_fixed']
def estimate(p,c):
 h=terrain(p[::2]);km=E.dist(p)[-1]/1000
 a,v,b=engine3.profiles(h,km)
 u,w=model(h,km,load('three.json'),c,.8,.65)
 return [a,b,v,u,w]
def freeze():
 assert not P('lock3.json').exists() and not P('ign').exists()
 for k,h in load('dual_lock.json')['hashes'].items():assert sha(k)==h
 E.setup9();pr={};db=np.load('new.npz');c=np.load('cop.npz')
 for k,p in db.items():
  for label,v in zip(METHODS,estimate(p,c['holdout_'+k])):
   assert np.isfinite(v).all()
   pr[k+'_'+label]=v
 np.savez_compressed('frozen.npz',**pr)
 files=['freeze3.py','dual_lock.json','frozen.npz','cop.npz','grid3.py','bias.py','candidate.py','three.json','joint3.py','new.npz','new.csv','engine3.py','two.json','common3.py','研究设计.md']
 dump('lock3.json',dict(utc=time.time(),hashes={f:sha(f) for f in files},primary='dual versus old. 34 tracks from 34 events. Physical reference IGN RGE Alti only, -500 < z < 7000, 10 m nominal. 9 point triangular filter, also 5 and 13. Valid 500 m blocks >=90%, compute max of absolute climb and descent errors, average first within then over tracks. 10% mean reduction, paired bootstrap upper <0, no regression at 40 and 120 m; n>=20. Count short peaks. Other models diagnostic only. No retroactive threshold change.',seed=31008))
 print('frozen',len(pr))
def check():
 for lock in ['lock3.json','dual_lock.json']:
  for k,h in load(lock)['hashes'].items():assert sha(k)==h,k
if __name__=='__main__':freeze()
~~~~~

## 早期/第三阶段/freeze_dual.py

原文 SHA-256 15df6fed00a19f44843d108d290686d44ca9ee15e56cb6ca83e10eed754e3cb4

~~~~~python
from common3 import *
import ast,time
def generate():
 functions={'bias.py':['smooth','inputs','infer','tv'],'joint3.py':['augmented','average','local'],'candidate.py':['restore'],'limit3.py':['limit']}
 src='''"""Third-stage two-source research candidate. No elevation tags or race metadata."""
from pathlib import Path
import os,sys,json,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1] if (HERE.parent/'清单').is_dir() else Path(os.environ['TRACKS_DIR'])
sys.path.insert(0,str(ROOT/'高程研究'/'第二阶段'))
import elevation11 as current
E=current.E
def load_models():
    data=(HERE/'two.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!='''+repr(sha('two.json'))+''':
        raise ValueError('模型校验失败')
    return json.loads(data)
MS=load_models()
'''
 for filename,names in functions.items():
  raw=P(filename).read_text(encoding='utf8')
  for node in ast.parse(raw).body:
   if isinstance(node,ast.FunctionDef) and node.name in names:
    fragment=ast.get_source_segment(raw,node)
    if node.name=='restore':
     fragment=fragment.replace('restore(j,z,a)','restore(j,z,target)').replace('target=tv(a);','')
    src+='\n'+fragment+'\n'
 src+='''
def profiles(h,km):
    j,n=h[:,0]
    old=E.combine10(j,n,km,[3,4.,0.,.5,3.])
    if len(old)<52:return old,old,old
    adjustment=average(h,None,MS)
    b=local(h,old,adjustment,1.2,.5)
    b=old+(b-old)*min(1,(len(old)-51)/50)
    v=tv(old)
    target=np.clip(v+limit(v/2,tv(b)-v,1500),abs(old[-1]-old[0]),tv(j))
    keep=restore(j,b,v)
    test=restore(j,b,target) if abs(target-v)>1.e-7 else keep
    if abs(tv(test)-target)>1e-5 or abs(tv(keep)-v)>1e-5:raise ValueError("总起伏不匹配")
    return old,keep,test
'''
 P('engine3.py').write_text(src,encoding='utf8')
 hashes={k:sha(k) for k in ['engine3.py','two.json','caps.csv','new.csv','new.npz','研究设计.md']}
 dump('dual_lock.json',dict(hashes=hashes,utc=time.time(),method='cap1500. Taper from 1500 to 2750. Third-stage two-source primary. Official 548 development. New IGN physical criterion as in research design. Prior 8 and additional 33 and 1036 D+ only are diagnostics.'))
if __name__=='__main__':generate()
~~~~~

## 早期/第三阶段/grade_final.py

原文 SHA-256 d494f5c661b46f5fcca83fc35c8c292752f3095fc5c5b381b6a031ab0e1df690

~~~~~python
from confirm3 import *
def references3():
 verify_confirm()
 meta=read('follow.csv');assert len(meta)==123
 for k,p in np.load('confirm.npz').items():
  arr=[]
  for r in meta:
   if k!=r['index']:continue
   assert sha(r['path'])==r['sha256'] and len(arr)==int(r['start'])
   assert float(load('confirm_lock.json')['utc'])<__import__('datetime').datetime.fromisoformat(r['utc']).timestamp()
   a=load(r['path'])['elevations'];assert len(a)==int(r['n'])
   for x in a:
    assert max(abs(p[len(arr)]-[x['lon'],x['lat']]))<1e-6
    arr.append(x['z'] if x['measures'][0]['source_name']=='RGE Alti IGN' and -500<x['z']<7000 else np.nan)
  assert len(arr)==len(p)
  yield k,np.array(arr)
def score3():
 db=np.load('confirm_pred.npz');out=[];summary=[]
 for k,z in references3():
  for span in (40,80,120):
   s=tri(z,span//10+1);t=split(s,50);valid=np.isfinite(t).all(1)
   for method in CHECKS:
    b=db[k+'_'+method];e=split(b)-t
    p=matched(peaks(s,10),peaks(b,20)) if np.isfinite(s).all() else {}
    out.append(dict(key=k,span=span,method=method,eligible=valid.mean()>=.90,n=len(valid),valid=sum(valid),mae=np.nanmean(abs(e).max(1)) if valid.any() else np.nan,net=np.nanmean(abs(e[:,0]-e[:,1]))/2 if valid.any() else np.nan,variation=np.nanmean(abs(e.sum(1)))/2 if valid.any() else np.nan,**p))
 for span in (40,80,120):
  def get(m):return [r for r in out if r['eligible'] and r['span']==span and r['method']==m]
  def err(m):return np.array([r['mae'] for r in get(m)])
  a=err('old')
  for method in CHECKS:
   b=err(method);d=b-a
   lo,hi=np.percentile(np.random.default_rng(31008).choice(d,size=(10000,len(a))).mean(1),[2.5,97.5])
   extra={f:sum(r.get(f,0) for r in get(method)) for f in ['short','short_hit','true','hit','predicted']}
   summary.append(dict(span=span,method=method,n=len(b),mae=b.mean(),gain_pct=(1-b.mean()/a.mean())*100,wins=sum(d<0),low=lo,high=hi,worst=get(method)[d.argmax()]['key'],degradation=d.max(),**extra))
   if span==80:print(method,len(b),round(b.mean(),3),round(100-100*b.mean()/a.mean(),2),sum(d<0),round(lo,3),round(hi,3),extra)
 save('confirmation.csv',out);save('final_summary.csv',summary)
if __name__=='__main__':score3()
~~~~~

## 早期/第三阶段/grid3.py

原文 SHA-256 e60dd60c077138587fc2f1b832ff976ae8d069d79eeb7547892c2097ab6df27d

~~~~~python
from common3 import *
from functools import lru_cache
import io,zlib
from PIL import Image
def coordinates():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz');extras=np.load(stage(3)/'sampled.npz')
 old=np.load(P2/'new_sections.npz');reserve=np.load(P2/'reserved.npz')
 for k,h,km,z,g in records():
  if g=='train':p=old[k][::2]
  elif g=='dev':p=reserve[k][::2]
  elif g in ['road','timing']:p=extras[k+'_points'][::2]
  elif k.startswith(('L','T')):
   xy=mp[k[1:]];d=E.dist(xy);t=np.linspace(0,d[-1],2*max(1,round(d[-1]/20))+1);p=np.array([np.interp(t,d,z) for z in xy.T]).T[::2]
  else:p=E.grid(co[k],20)
  assert len(p)==h.shape[2],(k,len(p),h.shape)
  yield g+'_'+k,p
 test=np.load('new.npz')
 for k in test.files:yield 'holdout_'+k,test[k][::2]
def indices(p):
 # PixelIsPoint: north-west point at integral degrees. Mid-latitude subset only.
 assert np.all((p[:,1]>=0)&(p[:,1]<60)) and (np.ptp(p[:,1])<1 or max(p[:,1])<50)
 nx=2400 if p[0,1]>=50 else 3600;assert np.all((p[:,1]>=50)==(nx==2400));u,v=(p*[nx,-3600]).T
 i=np.floor(u).astype(int);j=np.floor(v).astype(int)
 for a in [0,1]:
  for b in [0,1]:
   x=(i+a)//nx
   col=(i+a)%nx;row=(j+b)%3600
   y=-((j+b)//3600)-1
   key=((x+180)*200+y+90)*16+row//1024*((nx+1023)//1024)+col//1024
   for code in np.unique(key):
    m=key==code;w=(1-abs(u-i-a))*(1-abs(v-j-b))
    yield (int(code//3200-180),int((code//16)%200-90),int(code%16)),m,row[m]%1024,col[m]%1024,w[m]
def make():
 q={};need=set()
 for name,p in coordinates():

  q[name]=p
  for idx,*_ in indices(p):need.add(idx)
 np.savez_compressed('coordinates.npz',**q)
 print(len(q),len(need),len(set(k[:2] for k in need)))
 dump('need.json',sorted(need))
def stem(x,y):
 return f'Copernicus_DSM_COG_10_{"N" if y>=0 else "S"}{abs(y):02d}_00_{"E" if x>=0 else "W"}{abs(x):03d}_00_DEM'
def url(x,y):
 name=stem(x,y)
 return 'https://copernicus-dem-30m.s3.amazonaws.com/'+name+'/'+name+'.tif'
def info(buf,x,y):
 with Image.open(io.BytesIO(buf)) as im:
  t=im.tag_v2;nx=2400 if y>=50 else 3600
  assert im.size==(nx,3600) and im.mode=='F' and t[322]==t[323]==1024 and t[317]==3 and t[259]==8
  assert np.allclose(t[33922][3:5],(x,y+1),atol=1e-8,rtol=0) and np.allclose(t[33550][:2],(1/nx,1/3600))
  assert (1025,0,1,2) in zip(*[iter(t[34735][4:])]*4)
  return list(zip(t[324],t[325]))
def decode(buf):
 d=np.frombuffer(zlib.decompress(buf),dtype=np.uint8).reshape(1024,4096)
 b=np.cumsum(d,axis=1,dtype=np.uint8).reshape(1024,4,1024).transpose(0,2,1).copy()
 a=b.view('>f4').reshape(1024,1024).astype(float)
 assert np.all(np.isfinite(a)) and a.min()>-1000 and a.max()<9000
 return a
def path(x,y,i):
 return P('cog')/f'{x}_{y}_{i}.bin'
@lru_cache(12)
def block(x,y,i):return decode(path(x,y,i).read_bytes())
def sample(p):
 z=np.zeros(len(p))
 for idx,m,y,x,w in indices(p):z[m]+=block(*idx)[y,x]*w
 return z
if __name__=='__main__':make()
~~~~~

## 早期/第三阶段/joint3.py

原文 SHA-256 2bbc7921e47af9af3b2930c7cea02f475ad82668713ad35c27fe62baf469501a

~~~~~python
from evaluate3 import *
from bias import fit,infer
def augmented(h,c):
 return np.concatenate([h,np.broadcast_to(c,(1,5,len(c)))]) if c is not None else h
def train_models(data,prefix,final=False):
 ms=[]
 for seed in (883,1124,3017):
  m=fit(data,seed=seed,dim=18,iters=140,size=46000)
  ms.append(m)
 dump(prefix+'.json',ms);return ms
def average(h,c,ms):
 return np.mean([infer(augmented(h,c),m) for m in ms],axis=0)
def local(h,old,d,width,blend):
 b=h[0,0]+d
 mask=1/(1+(smooth(abs(np.gradient(smooth(b,2))),5)/.95)**2)
 z=smooth(b,width)*(1-mask)+smooth(b,2.6)*mask
 # Cross-fade at endpoints and remove local vertical datum offset.
 edge=np.arange(len(b))
 cap=np.minimum(edge,edge[::-1]);w=np.minimum(cap/15,1)
 diff=z-old
 offsets=np.linspace(np.median(diff[:12]),np.median(diff[-12:]),len(diff))
 return old+blend*w*(diff-offsets)
def match(h,old,z):
 # Preserve baseline total. Prefer returning the original to amplifying a noisy profile.
 target=tv(old)
 if abs(tv(z)-target)<1.e-7:return z
 # Low frequency envelope for local adjustment, no shift at endpoints.
 j=h[0,0]
 lo=smooth(z,6)
 lo+=np.linspace(z[0]-lo[0],z[-1]-lo[-1],len(z))
 if tv(z)>target:
  q=lo if tv(lo)<target else np.linspace(j[0],j[-1],len(j))
 else:
  q=2*z-lo
  if tv(q)<target:q=j
 if abs(tv(q)-target)<1e-7:return q
 from scipy.optimize import brentq
 return z+brentq(lambda t:tv(z+t*(q-z))-target,0,1)*(q-z)
def alternatives(h,c,km,models):
 a=base(h,km);yield 'baseline',a
 d=average(h,c,models)
 for width in [.8,1.2,1.6,2.]:
  for weight in [.5,1.]:
   b=local(h,a,d,width,weight)
   yield f'free_{width}_{weight}',b
   yield f'hold_{width}_{weight}',match(h,a,b)
def evaluate(use_c=False):
 data=list(records());cdb=np.load('cop.npz') if use_c else {}
 prefix='three' if use_c else 'two'
 tr=[(k,augmented(h,cdb.get(g+'_'+k)),km,z,g) for k,h,km,z,g in data if g not in ['dev','US','road','alpine']]
 ms=train_models(tr,prefix) if 'fit' in sys.argv else load(prefix+'.json')
 out=[]
 for k,h,km,z,g in data:
  t=split(tri(z,9),50)
  for label,y in alternatives(h,cdb.get(g+'_'+k),km,ms):
   e=split(y)-t
   out.append(dict(group=g,key=k,method=label,mae=np.nanmean(abs(e).max(1)),net=np.nanmean(abs(e[:,0]-e[:,1]))/2,tv=np.nanmean(abs(e.sum(1)))/2,route=max(abs(np.nansum(e,0)))))
 save(prefix+'.csv',out);summary(out)
if __name__=='__main__':evaluate('cop' in sys.argv)
~~~~~

## 早期/第三阶段/limit3.py

原文 SHA-256 3f2311f4565ae97bc13e17d792f5ebbc79a3dee930d9ec4f0f6a1be539b45a28

~~~~~python
from common3 import *
from fit import score
def limit(q,x,cap=2500,width=1250):
 return x*np.clip((cap+width-q)/width,0,1)*np.clip(q/300,0,1)
def table():
 t,q=paired();d=np.array([float(x['raw_change']) for x in read('shape_check.csv')])
 f=np.array([r['family'] for r in rows])
 out=[]
 for m in ['base','free','cap1000','cap1500','cap2000','cap2500','cap3000','cap3500']:
  x=np.zeros_like(d) if m=='base' else (d if m=='free' else limit(q.mean(1),d,int(m[3:])))
  pred=q+x[:,None]
  for g,i in [('all',t[:,0]>=0),('high',t[:,0]>=5000)]+[(g,np.array([r['part']==g for r in rows])) for g in ('挑战','常规')]:
   out.append(dict(method=m,group=g,**score(pred[i],t[i],f[i])))
 save('caps.csv',out)
 for r in out:
  if r['group']=='all':print(r['method'],r['passes'],r['acceptable'],r['large'],round(r['loss'],4),round(r['mae'],1),round(r['p90'],1))
if __name__=='__main__':table()
~~~~~

## 早期/第三阶段/offset3.py

原文 SHA-256 b6674303a8b153fe302220154e4fa2141671e416766726260962a42568bcb5e2

~~~~~python
from evaluate3 import *
def audit():
 points=np.load('coordinates.npz');out=[]
 for k,h,km,z,g in records():
  p=points[g+'_'+k]
  t=split(tri(z,9),50)
  for dx in [-15,-7.5,0,7.5,15]:
   for dy in [-15,-7.5,0,7.5,15]:
    try:c=sample(E.moved(p,dx,dy))
    except FileNotFoundError:continue
    e=split(tri(c,7))-t
    out.append(dict(group=g,key=k,dx=dx,dy=dy,mae=np.nanmean(abs(e).max(1))))
 for group in [['US'],['alpine'],['extension'],['fit','test','four','train','dev','valid']]:
  valid=[r for r in out if r['group'] in group];ids={r['group']+'_'+r['key'] for r in valid}
  valid=[r for r in valid if sum(v['group']==r['group'] and v['key']==r['key'] for v in valid)==25]
  if not valid:continue
  q=np.array([r['mae'] for r in valid]).reshape(-1,5,5)
  print(group[0],len(q),len(ids),np.round(q.mean(0),2))
 if 'save' in sys.argv:save('offsets.csv',out)
if __name__=='__main__':audit()
~~~~~

## 早期/第三阶段/relief.py

原文 SHA-256 21fcd23a7f037da4535dd2c9b836a9b97b61c321e2ac2213f1a6f10c78791530

~~~~~python
from assess3 import *
from engine3 import restore
def sharpen(a,b,h,c,kind,scale):
  # Emphasise medium-scale features where two models agree on the direction.
  if kind=='relative':delta=(a-smooth(a,4))-(b-smooth(b,4))
  if kind=='broad':delta=b-smooth(b,3)
  if kind=='short':delta=b-smooth(b,1.7)
  if kind in ['agreement','agree3']:
   bank=[tri(z,5)-tri(z,13) for z in list(h[:,0])+([c] if kind=='agree3' else [])]
   mid=np.mean(bank,0);sd=np.std(bank,0)
   delta=mid/(1+(sd/(abs(mid)+.4))**2)
  if kind=='soft':
   u=b-smooth(b,3)
   delta=u/(1+(abs(u)/2.5)**2)
  if kind=='steep':
   u=b-smooth(b,3)
   delta=u/(1+(smooth(abs(np.gradient(b)),2)/3.5)**2)
  taper=np.arange(len(a))
  y=b+scale*delta*np.minimum(1,np.minimum(taper,taper[::-1])/6)
  return restore(h[0,0],y,tv(a))
def test():
 E.setup9();out=[];initial=np.load('frozen.npz');points=np.load('new.npz');cop=np.load('cop.npz')
 for k,z in references3():
  reference=tri(z,9);h=terrain(points[k][::2]);c=cop['holdout_'+k];a=initial[k+'_old']
  t=split(reference,50);r=peaks(reference,10) if np.isfinite(reference).all() else None
  for source in ['fixed','third_fixed']:
   b=initial[k+'_'+source]
   for kind in ['relative','broad','short','agreement','agree3','soft','steep']:
    if source=='fixed' and kind=='agree3':continue
    for scale in [.25,.5,1,1.5]:
     y=sharpen(a,b,h,c,kind,scale)
     d=split(y)-t;extra=matched(r,peaks(y,20)) if r is not None else {}
     out.append(dict(key=k,source=source,kind=kind,scale=scale,mae=np.nanmean(abs(d).max(1)),**extra))
 save('relief.csv',out)
 agg=[]
 for group in sorted({(r['source'],r['kind'],r['scale']) for r in out}):
  q=[r for r in out if (r['source'],r['kind'],r['scale'])==group]
  agg.append(dict(source=group[0],method=group[1],scale=group[2],mae=np.mean([r['mae'] for r in q]),**{f:sum(r.get(f,0) for r in q) for f in ['short_hit','hit','predicted']}))
 save('relief_summary.csv',agg)
 for src in ['fixed','third_fixed']:
  for a in sorted([r for r in agg if r['source']==src and r['short_hit']>=38],key=lambda a:a['mae'])[:4]:print(src,*[a[k] for k in ['method','scale','mae','short_hit','hit','predicted']])
if __name__=='__main__':test()
~~~~~

## 早期/第三阶段/route3.py

原文 SHA-256 e8921fee50fa250f092096ff1d71fd2c58a63a1c95c203f57e05afdb414afa11

~~~~~python
"""JAXA + NASADEM offline research comparison. Always reports the production-independent 1.1.0 baseline."""
from engine3 import E,current,np,profiles,restore,smooth,tv
from pathlib import Path
import json,csv,argparse,sys
def sample_neighbours(points,segment):
    p=np.array([[v['lon'],v['lat']] for v in points])
    j=np.array([v['dem_m'] for v in points])
    group=[]
    for s,c in enumerate([E.moved(p,-3,6),p]):
        centre=j if s==0 else E.sample(c,s)
        offsets=[E.moved(c,x,y) for x,y in [(15,0),(-15,0),(0,15),(0,-15)]]
        side=E.sample(np.vstack(offsets),s).reshape(4,-1)
        missing=~np.isfinite(side).all(0)
        segment.append(int(missing.sum()))
        side[:,missing]=centre[missing]
        group.append(np.vstack([centre,side]))
    return np.stack(group)
def compare(path,source='auto',mode='dual'):
    if mode not in ('dual','fixed','relief','third'):raise ValueError('unknown mode')
    old,pts=current.run_file(path,source)
    if mode=='third' and old['source']!='joint':
        raise ValueError('三源模式需要完整的 JAXA 和 NASADEM')
    logs=[];start=0;up=down=0.
    for i,r in enumerate(old['segments']):
        stop=start+r['samples'];points=pts[start:stop]
        before=np.array([v['profile_m'] for v in points])
        missing=[]
        use=old['source']=='joint' and len(before)>=52
        if use:
            h=sample_neighbours(points,missing)
            base,fixed,test=profiles(h,r['km'])
            if max(abs(base-before))>1e-6:raise ValueError('基线复算不一致')
            z=fixed if mode=='fixed' else test
            if mode=='third':
                from third3 import predict
                z=predict(np.array([[v['lon'],v['lat']] for v in points]),h,base)
            if mode=='relief' and len(before)>=101:
                u=fixed-smooth(fixed,3)
                delta=u/(1+(abs(u)/2.5)**2)
                t=np.arange(len(fixed))
                y=fixed+1.5*delta*np.minimum(1,np.minimum(t,t[::-1])/6)
                z=restore(h[0,0],y,tv(base))
        else:z=before
        dz=np.r_[0.,np.diff(z)]
        u=np.maximum(dz,0).cumsum()
        d=np.maximum(-dz,0).cumsum()
        for row,h1,a,b in zip(points,z,u,d):
            row.update(candidate_m=float(h1),candidate_up_m=float(up+a),candidate_down_m=float(down+b))
        logs.append(dict(segment=i,mode=mode if use else 'baseline',missing_side_samples=missing,
                         up_m=float(u[-1]),down_m=float(d[-1]),max_profile_change_m=float(max(abs(z-before)))))
        start=stop;up+=u[-1];down+=d[-1]
    result=dict(version='1.0.0',status='research',source=old['source'],km=old['km'],
                baseline=dict(version=old['version'],up_m=old['up_m'],down_m=old['down_m']),
                candidate=dict(up_m=up,down_m=down),segments=logs,errors=old['errors'])
    return result,pts
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gpx',type=Path)
    ap.add_argument('--source',choices=['auto','joint','JAXA','NASADEM'],default='auto')
    ap.add_argument('--mode',choices=['dual','fixed','relief','third'],default='dual')
    ap.add_argument('--csv',type=Path)
    args=ap.parse_args()
    try:
        summary,points=compare(args.gpx,args.source,args.mode)
        if args.csv:
            with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(points[0]))
                w.writeheader()
                w.writerows(points)
        print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False))
    except (OSError,ValueError,E.XMLSyntaxError) as e:sys.exit(str(e))
~~~~~

## 早期/第三阶段/select3.py

原文 SHA-256 d0125f324a49b6d942718a644c5b482cd1edbd2853ed2471142fcf06740458f3

~~~~~python
from common3 import *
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
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=E.grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(600,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):
   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=E.dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('new.csv',picks);np.savez('new.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/第三阶段/stress3.py

原文 SHA-256 f50ca3afe30f34736d6698604628c530475388558837d4f6196dcdecd1e21209

~~~~~python
from common3 import *
from engine3 import profiles
from mountain import cases7
def evaluate(chunk,chunks):
 co=np.load(W/'清单'/'coords.npz');E.setup9();t,q=paired();out=[]
 for i,r in enumerate(rows):
  if i%chunks!=chunk:continue
  xy=co[r['index']];pts=cases7(xy)
  lengths=[E.dist(xy)[-1]/1000]*4+[E.dist(p)[-1]/1000 for p in pts[4:7]]+[E.dist(E.grid(xy,d))[-1]/1000 for d in [10,20]]
  data=np.split(terrain(np.vstack(pts)),np.cumsum(list(map(len,pts)))[:-1],axis=2)
  for j,(h,km) in enumerate(zip(data,lengths)):
   a,keep,b=profiles(h,km)
   p=np.array([E.pair(v,E.variation(v)) for v in [a,b]])
   if j==0:
    assert np.max(abs(p[0]-q[i]))<.01
    ref=p;rev=profiles(h[:,:,::-1],km)[2]
    assert max(abs(rev[::-1]-b))<1.e-5
   assert np.max(abs(a[[0,-1]]-b[[0,-1]]))<1.e-6
   out.append(dict(idx=i,key=r['index'],case=j,base_up=p[0,0],base_down=p[0,1],up=p[1,0],down=p[1,1],drift=max(abs(p[1]-ref[1])),old_drift=max(abs(p[0]-ref[0])),worst=max(abs(p[1]-t[i]))))
  if len(out)%450==0:print(chunk,len(out),flush=True)
 save('stress'+str(chunk)+'.csv',out)
def report(n):
 from fit import score
 t,q=paired();records=sorted([r for c in range(n) for r in read('stress'+str(c)+'.csv')],key=lambda r:(int(r['idx']),int(r['case'])))
 assert len(records)==548*9
 a=np.array([[float(r['up']),float(r['down'])] for r in records[::9]])
 fam=np.array([r['family'] for r in rows])
 log=[]
 for m in ['old_drift','drift']:
  d=np.array([float(r[m]) for r in records]).reshape(548,9)
  for k,i in [('phase',[1,2,3]),('lateral',[4,5,6]),('density',[7,8])]:
   v=d[:,i].max(1);log.append(dict(method=m,test=k,p90=np.percentile(v,90),maximum=v.max(),key=rows[np.argmax(v)]['id']))
 save('sensitivity.csv',log)
 out=[]
 for method,p in [('base',q),('candidate',a)]:
  for g,i in [('all',t[:,0]>=0),('high',t[:,0]>=5000)]+[(g,np.array([r['part']==g for r in rows])) for g in ('挑战','常规')]:
   out.append(dict(method=method,group=g,**score(p[i],t[i],fam[i])))
 save('official3.csv',out)
if __name__=='__main__':
 if len(sys.argv)>1:evaluate(*map(int,sys.argv[1:]))
 else:report(3)
~~~~~

## 早期/第三阶段/tests3.py

原文 SHA-256 c8e0cb0e28459c788578c4ace257fb5f8208589aeabd560a5ebf6b4773e33ee2

~~~~~python
from route3 import *
from unittest.mock import patch
import unittest
class TestRoute(unittest.TestCase):
    def setUp(self):
        self.xy=np.column_stack([np.linspace(0,.12,301),np.zeros(301)])
    def evaluate(self,lines,sample,mode='dual'):
        with patch.object(E,'segments',return_value=lines),patch.object(E,'sample',side_effect=sample):
            return compare('unused',mode=mode)
    def test_fallback(self):
        for miss,expected in [(0,'NASADEM'),(1,'JAXA')]:
            r,_=self.evaluate([self.xy],lambda p,s:np.full(len(p),np.nan) if s==miss else 5*np.sin(1300*p[:,0]))
            self.assertEqual(r['source'],expected)
            self.assertAlmostEqual(r['candidate']['up_m'],r['baseline']['up_m'])
        with self.assertRaises(ValueError):self.evaluate([self.xy],lambda p,s:np.full(len(p),np.nan))
    def test_multisegment(self):
        r,_=self.evaluate([self.xy,self.xy],lambda p,s:p[:,0]*500)
        self.assertAlmostEqual(r['candidate']['up_m'],120)
        self.assertAlmostEqual(r['candidate']['down_m'],0)
        self.assertEqual(len(r['segments']),2)
    def test_small(self):
        for p in [self.xy[:2],self.xy]:
            r,_=self.evaluate([p],lambda p,s:np.full(len(p),55.))
            self.assertAlmostEqual(r['candidate']['down_m'],0)
            self.assertAlmostEqual(r['candidate']['up_m'],0)
    def test_reverse(self):
        def f(p,s):return 150+18*np.sin(p[:,0]*2000)+8*np.cos(p[:,0]*350+s)
        for mode in ('dual','fixed','relief'):
            a,x=self.evaluate([self.xy],f,mode)
            b,y=self.evaluate([self.xy[::-1]],f,mode)
            self.assertAlmostEqual(a['candidate']['up_m'],b['candidate']['down_m'],places=5)
            np.testing.assert_allclose([r['candidate_m'] for r in x],[r['candidate_m'] for r in y[::-1]],atol=1e-5,rtol=0)
            if mode!='dual':self.assertAlmostEqual(a['candidate']['up_m'],a['baseline']['up_m'])
    def test_missing_neighbour(self):
        def f(p,s):return np.where(abs(p[:,1])>.00007,np.nan,p[:,0]*15)
        r,_=self.evaluate([self.xy],f)
        self.assertEqual(r['source'],'joint')
        self.assertGreater(min(r['segments'][0]['missing_side_samples']),0)
    def test_altitude(self):
        def evaluate(h):
            doc=E.ET.fromstring(('<gpx><trk><trkseg>'+''.join(f'<trkpt lat="0" lon="{i/500}"><ele>{i*h}</ele></trkpt>' for i in range(30))+'</trkseg></trk></gpx>').encode())
            with patch.object(E.ET,'parse',return_value=doc),patch.object(E,'sample',side_effect=lambda p,s:5*np.cos(350*p[:,0])):
                return compare('unused')
        self.assertEqual(evaluate(270),evaluate(-9))
if __name__=='__main__':unittest.main()
~~~~~

## 早期/第三阶段/third3.py

原文 SHA-256 c23f61bc17d7e460833b6e687bdc8d087678f1895669fa4b19c2009414cdd17e

~~~~~python
"""Offline optional Copernicus comparison. No implicit network or silent fallback."""
from engine3 import np,average,local,restore,tv,smooth,HERE
from pathlib import Path
import json,hashlib,csv,os
def checked(name,h):
    f=HERE/name
    if hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError('数据校验失败 '+name)
def predict(p,h,old):
    from grid3 import indices,decode
    checked('cog.csv','27f69872fe12995ca2c0e09c7c6842a33c4afd21355a3acd2ca68a5cd554c872')
    checked('three.json','0b2a2dc0e5dee16af5429efbdc41a92550e0223b2fd528f4b8d210fca79a4a40')
    with (HERE/'cog.csv').open(encoding='utf-8-sig') as f:
        hashes={r['file']:r['sha256'] for r in csv.DictReader(f)}
    if np.min(p[:,1])<0 or np.max(p[:,1])>=60 or ((p[:,1]>=50).any() and (p[:,1]<50).any()) or (np.ptp(p[:,1])>=1 and np.max(p[:,1])>=50):
        raise ValueError('超出本批 Copernicus 数据的纬度支持范围')
    cache={};c=np.zeros(len(p))
    for idx,m,y,x,w in indices(p):
        name='cog/%d_%d_%d.bin'%idx
        if name not in hashes:raise ValueError('缺少 Copernicus 区块 '+name+'，可改用 --mode fixed')
        if name not in cache:
            checked(name,hashes[name]);cache[name]=decode((HERE/name).read_bytes())
        c[m]+=cache[name][y,x]*w
    ms=json.loads((HERE/'three.json').read_text(encoding='utf8'))
    d=average(h,c,ms)
    delta=c-h[0,0]
    high=smooth(abs(delta-smooth(delta,12)),6)
    slope=smooth(np.hypot(h[0,1]-h[0,2],h[0,3]-h[0,4])/2,6)
    weight=.65/(1+(high/8)**2+(slope/10)**2)
    z=local(h,old,d,.8,weight)
    z=old+(z-old)*min(1,(len(old)-51)/50)
    return restore(h[0,0],z,tv(old))
~~~~~

## 早期/第三阶段/train3.py

原文 SHA-256 88035f0e3174bf6222d002425c1b709677f0d50ba63843964e7de58ddf743bcb

~~~~~python
from common3 import *
from bias import *
def run():
 data=list(records())
 if 'fit' in sys.argv:
  m=fit([r for r in data if r[-1] not in ['dev','US','alpine','road']])
  dump('bias.json',m)
 else:m=load('bias.json')
 out=[]
 for k,h,km,z,g in data:
  if g not in ['dev','US','alpine','road','train']:continue
  t=split(tri(z,9),50)
  a=base(h,km);c=infer(h,m)
  for width in [1.1,1.4,1.7,2.,2.4]:
   q=shape(h,a,c,width)
   for label,x in [('old',a),('raw',q),('bounded',project(h[0,0],q,a)),('two',project(h[0,0],q,a,.02))]:
    e=split(x)-t
    out.append(dict(key=k,group=g,width=width,method=label,net=np.nanmean(abs(e[:,0]-e[:,1]))/2,tv=np.nanmean(abs(e.sum(1)))/2,mae=np.nanmean(abs(e).max(1))))
 save('explore.csv',out)
 for g in ['dev','US','alpine','road','train']:
  for w in (1.1,1.4,1.7,2.,2.4):
   print(g,w,*[round(np.mean([r['mae'] for r in out if r['group']==g and r['method']==m and r['width']==w]),3) for m in ['old','raw','bounded','two']])
if __name__=='__main__':run()
~~~~~

## 早期/第三阶段/us_detail.py

原文 SHA-256 040d541cc811a74ed2e5f15ae2aa2c9d6d1887ad43b10e5fff44aba588134e3c

~~~~~python
from relief import *
from america3 import profiles as references_us
from engine3 import profiles as infer_profiles
def run():
 d=np.load(P2/'surface.npz');lengths=read(P2/'replay11.csv')
 out=[]
 for k,z in references_us():
  i=next(i for i,r in enumerate(rows) if r['index']==k)
  assert rows[i]['id']==lengths[i]['key']
  h=d[k];a,b,c=infer_profiles(h,float(lengths[i]['km']))
  v=sharpen(a,b,h,None,'soft',1.5)
  for span in [40,80,120]:
   s=tri(z,span//10+1);t=split(s,50)
   for name,y in [('old',a),('dual',c),('fixed',b),('soft2',v)]:
    e=split(y)-t
    out.append(dict(key=k,known=int(k in '43 59 50 53 56 60 63'.split()),span=span,method=name,mae=abs(e).max(1).mean(),gap=max(abs(e.sum(0))),**matched(peaks(s,10),peaks(y,20))))
 save('us_detail.csv',out)
 for known in [0,1]:
  for name in ['old','dual','fixed','soft2']:
   v=[r for r in out if r['known']==known and r['span']==80 and r['method']==name]
   print(known,name,*[round(np.mean([r[k] for r in v]),3) for k in ['mae','gap']],*[sum(r[k] for r in v) for k in ['short_hit','short','hit','predicted']])
if __name__=='__main__':run()
~~~~~

## 早期/第三阶段/verify3.py

原文 SHA-256 933d61dab2da8d5c8072b6d9f30c2cfeed099eb09cb332b0acd5ddf35841070f

~~~~~python
from assess3 import *
import re
import grade_final
from check_grid import verify
from america3 import profiles as us_profiles
def run(full):
 os.chdir(HOME)
 if not __debug__:raise RuntimeError('run without -O')
 check()
 db=load('manifest.json')
 for k,h in db.items():
  assert (HOME/k).resolve().is_relative_to(HOME) and sha(k)==h,k
 for k,h in load(P2/'manifest.json').items():assert sha(P2/k)==h,k
 for link in re.findall(r'\]\(([^)]+)\)',P('研究报告.md').read_text(encoding='utf8')):
  if not link.startswith('https:'):assert P(link).is_file(),link
 assert len(list(references3()))==34
 assert len(list(us_profiles()))==21 and len(list(grade_final.references3()))==31
 assert len(read('accept3.csv'))==589
 print('checked',len(db),'files and previous experiment')
 if full:
  from third3 import predict
  verify()
  E.setup9();p=np.load('new.npz');pred=np.load('frozen.npz');err=[]
  for k,xy in p.items():
   assert max(abs(predict(xy[::2],terrain(xy[::2]),pred[k+'_old'])-pred[k+'_third_fixed']))<1.e-6
   for m,z in zip(METHODS,estimate(xy,sample(xy[::2]))):
    err.append(max(abs(z-pred[k+'_'+m])))
  p=np.load('confirm.npz');pred=np.load('confirm_pred.npz')
  for k,xy in p.items():
   assert max(abs(predict(xy[::2],terrain(xy[::2]),pred[k+'_old'])-pred[k+'_third_fixed']))<1.e-6
   for m,z in zip(grade_final.CHECKS,grade_final.predict_final(xy)):
    err.append(max(abs(z-pred[k+'_'+m])))
  assert max(err)<1.e-6
  print('replayed',len(err),'predictions',max(err))
if __name__=='__main__':run('--full' in sys.argv)
~~~~~

## 早期/第二阶段/audit_more.py

原文 SHA-256 eb02fe87b763cb88afb210408d55bb7101a587713b91577c0bb65b82f6cc725f

~~~~~python
from phase import *
from bs4 import BeautifulSoup as BS
from grade import verify
from validation import check
import re,collections
def audit_more():
 verify();check()
 old={r['sha256']:r['编号'] for r in read(ROOT/'index.csv')}
 points={r['坐标摘要']:r['编号'] for r in read(ROOT/'index.csv')};table=[];out=[]
 predictions=read('extended_predictions.csv')
 for f in sorted(P('.').glob('evt*')):
  soup=BS(f.read_bytes(),'html.parser')
  for q in soup.select('.toolGpx'):
   k=q['data-id'];pred=[r for r in predictions if r['key']==k]
   if not pred:continue
   part=soup.select_one('#nav-parcours-'+k);text=part.get_text(' ',strip=True)
   year,km,u,d=re.search(r'(202[4-6]) ([0-9.]+) km (\d+) m (\d+) m',text).groups()
   a=np.array([float(u),float(d)]);dest='官方原版/tdt_'+year+'_'+k+'.gpx'
   p=P('orig')/(k+'.gpx');p=p if p.is_file() else ROOT/dest
   h=sha(p);assert all(r['sha256']==h for r in pred)
   doc=E.ET.parse(str(p),E.ET.XMLParser(no_network=True,resolve_entities=False));xy=np.array([(float(z.get('lon')),float(z.get('lat'))) for z in doc.findall('.//{*}trkpt')]);assert len(xy)>1
   coord=hashlib.sha256(np.rint(xy[:,::-1]*1e5).astype('<i4').tobytes()).hexdigest()
   tag=f.name[3:];r=dict(key=k,year=year,event=soup.title.text,name=soup.select_one('#nav-parcours-'+k+'-tab').get_text(' ',strip=True),printed=km,km=pred[0]['km'],up=u,down=d,file=dest,source='https://tracedetrail.fr/fr/event/'+tag+'#nav-parcours-'+k,sha256=h,xy=coord,identical_file=old.get(h,''),same_coordinates=points.get(coord,''),evidence=f.name,evidence_sha=sha(f))
   table.append(r);points.setdefault(coord,k);old.setdefault(h,k)
   for z in pred:
    e=abs(np.array([float(z['up']),float(z['down'])])-a)
    out.append(dict(key=k,method=z['method'],worst=e.max(),L=max(e/np.clip(.03*a,10,100))))
 assert len(table)==33
 save('appendix.csv',table);save('appendix_eval.csv',out)
 print(len(table),sum(bool(r['identical_file']) for r in table),sum(bool(r['same_coordinates']) for r in table),len({r['xy'] for r in table}))
 for name in ['baseline','spatial','adaptive','stable']:
  print(name,sum(r['L']<=1 for r in out if r['method']==name))
 lines=['## 第二阶段增量 · 2026-12-24','','Trace de Trail 赛事页直接下载的 GPX，按组别保留下载原件。爬升和下降均取该页路线栏标注，单位米。按平面点序列约 1 米精度核对重复，重复组别不重复计入独立样本，历轮冻结表保持原样。原件和证据哈希见[增量审计](高程研究/第二阶段/appendix.csv)。','','|赛事|组别|官方公里|官方爬升|官方下降|原件|同坐标记录|','|---|---|---:|---:|---:|---|---|']
 for r in table:
  lines.append(f"|[{r['event']}]({r['source']})|{r['name']}|{r['printed']}|{r['up']}|{r['down']}|[{r['key']}]({r['file']})|{r['same_coordinates'] or '—'}|")
 P('append.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':audit_more()
~~~~~

## 早期/第二阶段/calibrate.py

原文 SHA-256 0666fd520e5f9306b20537eb7366f846c3234d096a315bd7c4cbac4e6f1bc87f

~~~~~python
from phase import *
from collections import Counter
def scale(km,v):return 10+km+.05*v
def quantile(x,f):
 weights=Counter(f);order=np.argsort(x)
 w=np.array([1/weights[k] for k in f])[order]
 return float(x[order[np.searchsorted(w.cumsum(),w.sum()*.90)]])
def run():
 t,q=paired();families=np.array([r['family'] for r in rows]);km=np.array([float(r['km']) for r in read(stage(10)/'replay.csv')])
 s=scale(km,q.mean(1));e=abs(t-q).max(1);coef=quantile(e/s,families)
 dump('calibration.json',dict(version='1.1.0',reference_factor=coef,n=len(t),families=len(set(families)),baseline=sha(stage(10)/'elevation.py')))
 c=np.zeros(len(e))
 for f in set(families):
  i=families!=f;c[~i]=quantile((e/s)[i],families[i])
 out=[]
 for i,r in enumerate(rows):
  d=s[i]*c[i]
  out.append(dict(id=r['id'],family=r['family'],part=r['part'],band=d,worst=e[i],covered=int(e[i]<=d),review=int(d>=500),large=int(e[i]>=500)))
 save('calibration_cv.csv',out)
 print(coef,len(set(families)),len(out),sum(r['covered'] for r in out),sum(r['review'] for r in out),sum(r['large']*r['review'] for r in out))
if __name__=='__main__':run()
~~~~~

## 早期/第二阶段/compare.py

原文 SHA-256 8f238b6aec75f862c70d0266a69d25286d2f0d9cedc1583a4890c25c5136cb7f

~~~~~python
from mountain import *
from fit import score
def compare():
 t,a=paired();mt=read('mountain.csv');idx={r['index']:i for i,r in enumerate(rows)}
 fam=np.array([r['family'] for r in rows])
 ii=np.array([idx[r['key']] for r in mt]);x,y=load_inputs();xp=np.load('perturb.npy')
 delta=np.array([float(r['change']) for r in mt])
 b=np.array([[float(r['up']),float(r['down'])] for r in mt])-delta[:,None]
 out=[];by=[]
 for name,j in [('both',slice(None)),('terrain',slice(0,45)),('smooth',list(range(45))+[45,50,53,56,59,62])]:
  p=np.zeros(len(ii))
  for g in sorted(set(fam[ii])):
   f=fam!=g;l=~f[ii];mu,s,z,w=train(x[f][:,j],y[f])
   p[l]=np.exp(-1.5*cdist((xp[l][:,j]-mu)/s,z,'sqeuclidean')/len(mu))@w
  q=b.mean(1);d=np.clip(p,-.08,.08)*(q+10)
  corr=d*np.clip((q-4000)/1000,0,1)*np.clip((abs(d)-75)/125,0,1)
  if name=='both':print('consistency',abs(corr-delta).max())
  for weight in [0,.25,.5,.75,1]:
   v=b+weight*corr[:,None];d=v.reshape(-1,9,2)
   change=abs(d-d[:,0:1,:]).max(2)
   pred=a.copy();pred[ii[::9]]=v[::9]
   z={}
   for label,s in [('phase',slice(1,4)),('lateral',slice(4,7)),('density',slice(7,9))]:
    h=change[:,s].max(1);z[label]=np.percentile(h,90);z[label+'_max']=h.max()
   for label,m in [('all',np.ones(len(t),bool)),('high',t[:,0]>=5000)]:
    out.append(dict(model=name,weight=weight,group=label,**z,**score(pred[m],t[m],fam[m])))
   if weight==1:
    for r,up,dn in zip(rows,*pred.T):by.append(dict(key=r['index'],method=name,up=up,down=dn))
 save('robust.csv',out);save('by_route.csv',by)
if __name__=='__main__':compare()
~~~~~

## 早期/第二阶段/cv.py

原文 SHA-256 950eeeaaf254a02b0845801de6ae12b994818fe6f04179857b43280db5ea04ae

~~~~~python
from fit import *
def laws(t,q,x):
 # interpolate between no correction and total supported by the average slope
 opts=[];v=[]
 for threshold in [.955,.96,.965,.97,.975,.98,.985]:
  for gain in [0,.5,1,1.5]:
   for hi in [.99,1,1.02]:
    for up in [0,.25,.5,.75]:
     factor=gain*np.minimum(x[:,37]-threshold,0)+up*np.maximum(x[:,37]-hi,0)
     delta=np.clip(factor,-.065,.065)*q.mean(1)
     v.append(q+delta[:,None]);opts.append([threshold,gain,hi,up])
 return opts,np.stack(v,axis=1)
def main():
 f=np.array([r['family'] for r in rows]);g=sorted(set(f));t,q=paired();x=np.load('X.npy');out=[];weights=[]
 opts,v=laws(t,q,x)
 err=abs(v-t[:,None]);L=(err/np.clip(t[:,None]*.03,10,100)).max(-1)
 for equal in [True,False]:
  for label,loss in [('log',np.log1p(L)),('mixed',np.log1p(L)+.5*(L>1)+.25*(L>1.67)),('count',(L>1)+.25*(L>1.67))]:
   group=np.stack([loss[f==k].mean(0) if equal else loss[f==k].sum(0) for k in g]);tot=group.sum(0);pred=np.zeros_like(q)
   for i,k in enumerate(g):
    j=(tot-group[i]).argmin();pred[f==k]=v[f==k,j];weights.append(dict(equal=equal,label=label,key=k,params=opts[j]))
   for tag,mask in [('all',t[:,0]>0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ('常规','挑战')]:
    out.append(dict(equal=equal,label=label,group=tag,params=opts[tot.argmin()],**score(pred[mask],t[mask],f[mask])))
 save('cv.csv',out);save('folds.csv',weights)
if __name__=='__main__':main()
~~~~~

## 早期/第二阶段/development.py

原文 SHA-256 e6823d8f887eb59f3778c4d0ffb40391191713f0796c90531616bcd4d71f5387

~~~~~python
from surface import *
def builddb():
 from offset import references
 os.chdir(HERE);E.setup9();q={};log=[]
 for k,g,f,p,h,z in references():
  key=k;u=terrain(p);q[k]=u;q[k+'_z']=z
  assert np.allclose(h[1],u[1,0],rtol=0,atol=1e-6)
  log.append(dict(key=key,group=g,family=f,km=E.dist(p)[-1]/1000))
 os.chdir(HERE)
 save('dev.csv',log);np.savez_compressed('development.npz',**q)
if __name__=='__main__':
 sys.path.insert(0,str(stage(7)));builddb()
~~~~~

## 早期/第二阶段/elevation11.py

原文 SHA-256 a6a13d73aca3622fa7b0e10ca447c3ed533f64963fcabd8ba955787d600e8c61

~~~~~python
"""本地 GPX 升降、平滑跨度对照、双源差异和历史赛事偏差参考。"""
from pathlib import Path
import argparse,csv,hashlib,json,sys,importlib.util
import numpy as np
HOME=Path(__file__).resolve().parent
VERSION="1.1.0"
def load_engine():
    import os
    root=HOME.parents[1] if (HOME.parent/'清单').is_dir() else Path(os.environ['TRACKS_DIR'])
    path=root/'高程研究'/'离线验证-10'/'elevation.py'
    config=json.loads((HOME/'calibration.json').read_text(encoding='utf8'))
    if config['version']!=VERSION or hashlib.sha256(path.read_bytes()).hexdigest()!=config['baseline']:
        raise ValueError('计算内核或标定版本不匹配')
    spec=importlib.util.spec_from_file_location('baseline10',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.setup9()
    for f in (HOME/'tiles'/'下载记录').glob('*.json'):
        s,_,x,y=f.name.split('.')[0].split('_')
        s=int(s)
        tile=f.parent.parent/['aw3d30-v3.2','nasadem-hgt-v001'][s]/f.name[2:-5]
        info=module.load(f)
        module.manifest[s,int(x),int(y)]=dict(文件=str(tile),nodata=info['nodata'],sha256=info['sha256'])
    return module,config['reference_factor']
E,FACTOR=load_engine()

def values(a):
    return dict(up_m=float(a[0]),down_m=float(a[1]))

def diagnostics(summary,pts):
    # Curves are separate by segment. Never add artificial elevation between segments.
    span_totals=np.zeros((3,2))
    sources=np.zeros((2,2))
    spans=[40,80,120]
    source=summary['source']
    start=0
    for part in summary['segments']:
        stop=start+part['samples']
        segment=pts[start:stop]
        h=np.array([r['dem_m'] for r in segment])
        if len(h)<7:
            span_totals[:]=np.nan
        else:
            for i,width in enumerate([3,5,7]):
                span_totals[i]+=E.pair(h,E.variation(E.smooth(h,'tri',width)))
        if source=='joint':
            xy=np.array([[r['lon'],r['lat']] for r in segment])
            n=E.sample(xy,1)
            if not np.isfinite(n).all():raise ValueError('复核时 NASADEM 不完整')
            sources[0]+=E.pair(h,part['J_total_m'])
            sources[1]+=E.pair(n,E.variation(E.smooth(n,'tri',9)))
        start=stop
    result=dict(primary='NASADEM' if source=='NASADEM' else 'JAXA',
                span_m={str(k):values(a) for k,a in zip(spans,span_totals)} if np.isfinite(span_totals).all() else None,
                single_source=None,source_gap_m=None,historical_official_gap_m=None,review_500m=None)
    if source=='joint':
        result.update(single_source=dict(JAXA=values(sources[0]),NASADEM=values(sources[1])),
                      source_gap_m=float(max(abs(sources[0]-sources[1]))))
        if len(summary['segments'])==1:
            gap=FACTOR*(10+summary['km']+.025*(summary['up_m']+summary['down_m']))
            result.update(historical_official_gap_m=float(gap),review_500m=bool(gap>=500))
    return result

def run_file(path,source='auto'):
    summary,pts=E.run_file(path,source)
    summary.update(version=VERSION,diagnostics=diagnostics(summary,pts))
    return summary,pts

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gpx',type=Path)
    ap.add_argument('--source',choices=['auto','joint','JAXA','NASADEM'],default='auto')
    ap.add_argument('--csv',type=Path)
    args=ap.parse_args()
    try:
        summary,pts=run_file(args.gpx,args.source)
        if args.csv:
            with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(pts[0]))
                w.writeheader()
                w.writerows(pts)
        print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False))
    except (TypeError,OSError,ValueError,E.XMLSyntaxError) as exc:
        sys.exit(str(exc))
~~~~~

## 早期/第二阶段/extend.py

原文 SHA-256 4d041241f7eef2ed98b39c284ffd739d84a7437730e7739930595267f7a55c87

~~~~~python
from surface import *
from grade import references
def expand():
 E.setup9();q={};meta=[]
 p=np.load('new_sections.npz')
 for k,z in references():
  q[k]=terrain(p[k][::2]);q[k+'_z']=z;meta.append(dict(key=k,km=E.dist(p[k])[ -1]/1000))
 np.savez_compressed('sections.npz',**q);save('extra.csv',meta)
def cached():
 E.setup9();p=np.load('reserved.npz');db={}
 for k in p.files:db[k]=terrain(p[k][::2])
 np.savez_compressed('region_surface.npz',**db)
if __name__=='__main__':expand();cached()
~~~~~

## 早期/第二阶段/features.py

原文 SHA-256 f9603566d4b306523c55cb96909f749cd5e14b4a588cd010c1cbb2136ecc55c2

~~~~~python
from spatial import *
def features(h,km):
 j,n=h[:,0];v=base(h,km);a=E.variation(v)/2
 result=[np.log(km+1),np.log1p(a/km),np.ptp(v)/max(a,2)]
 for s,b in enumerate([j,n]):
  x,y,z=differences(h[s]);grad=np.hypot(x,y);d=np.diff(tri(b,9))
  result.extend([np.mean(abs(z)),np.mean(grad),np.mean(abs(d)<.4),np.mean(grad>5),np.percentile(abs(d),95),np.mean(abs(d))/(np.mean(grad)+.1),np.mean(abs(z))/(np.mean(grad)+.1)])
  result.extend([np.log((E.variation(tri(b,w))+10)/(2*a+10)) for w in [1,3,7,9,15,31,61]])
 for w in [3,9,21]:
  u,v=[np.diff(tri(q,w)) for q in [j,n]]
  result.extend([np.mean(abs(u-v)),np.mean(u*v<0),np.sum(abs((u+v)/2))/(2*a+10),np.mean(np.minimum(abs(u),abs(v))*(u*v>0))])
 result.extend([np.std((j-n)-tri(j-n,21)),np.std(j-n)])
 return np.array(result)
if __name__=='__main__':
 data=np.load('surface.npz')
 np.save('X.npy',np.stack([features(data[r['index']],float(r['km'])) for r in rows]))
~~~~~

## 早期/第二阶段/final_model.py

原文 SHA-256 1f3e883f72fddde11dd9060c29b2824d472da5d33eebe64bb41b6a02eea5e91d

~~~~~python
from learn import *
import tiles,time
def fit():
 samples=[]
 for file,table in [('development.npz','dev.csv'),('sections.npz','extra.csv')]:
  q=np.load(file)
  for r in read(table):
   k=r['key'];samples.append((q[k],float(r['km']),q[k+'_z']))
 m=fit_data(samples,1,60);dump('surface_model.json',m)
def variants(h,km,m):
 a=base(h,km);b=build(h,km,m);v=E.variation(a)
 j=h[0,0];z=constrained(j,b,v)
 # Conservative blend, finite interval for residual high frequency contribution.
 s=np.clip(E.variation(b)-v,-.02*v,.02*v)
 c=constrained(j,b,min(E.variation(j),max(abs(j[-1]-j[0]),v+s)))
 return dict(baseline=a,spatial=b,stable=z,adaptive=c)
def freeze():
 tiles.setup();q=np.load('region_surface.npz');p=np.load('reserved.npz');m=load('surface_model.json');a={};meta=[]
 for k in q.files:
  for name,z in variants(q[k],E.dist(p[k])[-1]/1000,m).items():a[k+'_'+name]=z
 for f in sorted(P('orig').glob('*.gpx')):
  xy=E.segments(f)[0];h=__import__('surface').profiles(xy);km=E.dist(xy)[-1]/1000
  for name,z in variants(h,km,m).items():
   u,d=totals(z);meta.append(dict(key=f.stem,method=name,km=km,sha256=sha(f),up=u,down=d))
 np.savez('reserve_predictions.npz',**a);save('extended_predictions.csv',meta)
 files=['final_model.py','surface_model.json','learn.py','rule.py','phase.py','surface.py','spatial.py','reserved.csv','reserved.npz','reserve_predictions.npz','extended_predictions.csv']
 dump('reserve_lock.json',dict(utc=time.time(),hashes={f:sha(f) for f in files},primary='adaptive vs v1.0.0; 80m section MAE, 10% improvement + paired bootstrap upper<0; 40/120m no regression. stable and spatial diagnostic. Blocks missing any reference within smoothing support excluded. >=90% valid. 35 distinct events, not independent venues from train. Official 13 disclosed and remaining archived same races are diagnostics only.',seed=2418))
if __name__=='__main__':fit();freeze()
~~~~~

## 早期/第二阶段/fit.py

原文 SHA-256 9ae61ab930bbf028695c67f08333c463f41fb619e17e8388a81afdbd3b4690e7

~~~~~python
from phase import *
from scipy.stats import spearmanr
from scipy.optimize import minimize
def model(X,y,alpha,clip=.06):
 mu=np.median(X,0);s=np.maximum(X.std(0),1e-4)
 x=np.column_stack([np.ones(len(X)),np.clip((X-mu)/s,-3,3)])
 def cost(b):
  d=x@b-y;q=np.hypot(d,.025)
  return q.sum()+alpha*np.sum(b*b),x.T@(d/q)+2*alpha*b
 r=minimize(cost,np.zeros(x.shape[1]),jac=True,method='BFGS',tol=1e-5)
 return mu,s,r.x
def predict(X,m):
 mu,s,b=m;return b[0]+np.clip((X-mu)/s,-3,3)@b[1:]
def score(q,t,f):
 d=abs(q-t);e=d.max(1);L=(d/np.clip(t*.03,10,100)).max(1)
 return dict(n=len(t),passes=sum(L<=1),acceptable=sum((d<=np.clip(t*.05,15,150)).all(1)),mae=e.mean(),p90=np.percentile(e,90),large=sum(e>=500),loss=np.mean([np.log1p(L[f==g]).mean() for g in set(f)]))
def run():
 X=np.load('X.npy');f=np.array([r['family'] for r in rows]);t,q=paired()
 y=np.log((t.sum(1)+20)/(q.sum(1)+20))
 print(sorted([(round(float(spearmanr(X[:,j],y)[0]),3),j) for j in range(X.shape[1])],key=lambda x:-abs(x[0]))[:10])
 out=[]
 for alpha in [0,100,1000,10000,50000]:
  v=np.zeros(len(t))
  if alpha:
   for g in sorted(set(f)):
    m=f!=g;v[~m]=predict(X[~m],model(X[m],y[m],alpha))
  scale=q.sum(1)*np.expm1(np.clip(v,-.09,.09))/2
  a=q+scale[:,None]
  for label,i in [('all',t[:,0]>0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ('常规','挑战')]:
   out.append(dict(alpha=alpha,group=label,**score(a[i],t[i],f[i])))
 save('ridge.csv',out)
if __name__=='__main__':run()
~~~~~

## 早期/第二阶段/geometry.py

原文 SHA-256 7fbbc9ced771eccce24744fd72e3ab5ba6d80a59b582db3faf61b98eafcbe876

~~~~~python
from phase import *
def geo(p):
 m=np.diff(p,axis=0);m[:,0]*=np.cos(np.deg2rad((p[:-1,1]+p[1:,1])/2));m*=111195
 v=m/np.maximum(1e-6,np.linalg.norm(m,axis=1)[:,None]);a=np.linalg.norm(np.diff(v,axis=0),axis=1)
 x=[a.mean(),np.mean(a>1),np.mean(a>.4),np.mean(a<.01),np.mean(a<.001)]
 for s in [2,5,10,20,50]:
  d=(p[s:]-p[:-s])*111195;d[:,0]*=np.cos(np.deg2rad((p[:-s,1]+p[s:,1])/2))
  q=np.linalg.norm(d,axis=1)/(s*20)
  x+=[np.mean(q),np.mean(q<.5),np.mean(q>.98)]
 return x
if __name__=='__main__':
 co=np.load(W/'清单'/'coords.npz')
 t,b=paired();y=(t-b).mean(1)/(b.mean(1)+20)
 X=np.array([geo(E.grid(co[k['index']],20)) for k in rows])
 from scipy.stats import spearmanr
 print(X.shape,np.round([spearmanr(x,y)[0] for x in X.T],3))
 np.save('geo.npy',X)
~~~~~

## 早期/第二阶段/grade.py

原文 SHA-256 168aa8e73cadec97f83282293b423aa11a5ddba430357a4e3c7809a6c65a4c51

~~~~~python
from rule import *
from fit import score
from bs4 import BeautifulSoup
import re
def verify():
 for f,h in load('lock.json')['hashes'].items():assert sha(f)==h,f
def references():
 db=np.load('new_sections.npz');records=read('ign.csv')
 for k in db.files:
  v=[];p=db[k]
  for r in records:
   if r['index']!=k:continue
   assert len(v)==int(r['start']) and sha(r['path'])==r['sha256']
   for q in load(r['path'])['elevations']:
    assert np.max(abs(p[len(v)]-[q['lon'],q['lat']]))<1e-6
    z=q['z'];v.append(z if q['measures'][0]['source_name']=='RGE Alti IGN' and -500<z<7000 else np.nan)
  assert len(v)==len(p);yield k,np.array(v,dtype=float)
def ci(a):
 r=np.random.default_rng(2418);return np.quantile(r.choice(a,size=(10000,len(a))).mean(1),[.025,.975])
def grade():
 verify();db=np.load('sealed.npz');out=[];sums=[]
 for k,z in references():
  for span in [40,80,120]:
   t=split(tri(z,span//10+1),50);valid=np.isfinite(t).all(1)
   for m in ['baseline','local','constant','adaptive']:
    q=split(db[k+'_'+m]);e=abs(q-t).max(1)
    out.append(dict(key=k,span=span,method=m,missing=sum(~np.isfinite(z)),points=len(z),valid=sum(valid),n=len(t),eligible=valid.mean()>=.90,mae=np.nanmean(e),bias=np.nanmean((q-t)[:,0])))
 save('terrain.csv',out)
 for span in [40,80,120]:
  def vals(m):return np.array([r['mae'] for r in out if r['eligible'] and r['span']==span and r['method']==m])
  for m in ['local','constant','adaptive']:
   a,b=vals('baseline'),vals(m);lo,hi=ci(b-a)
   sums.append(dict(span=span,method=m,n=len(a),base=a.mean(),new=b.mean(),change=100*(b.mean()/a.mean()-1),lo=lo,hi=hi,wins=sum(b<a)))
 save('results.csv',sums)
def external():
 verify();out=[];index=[];pred=read('external_predictions.csv')
 hashes={r['sha256'] for r in read(ROOT/'index.csv')}
 for tag in ['ultra-trail-d-angkor-2026','transmartinique-2026']:
  f=P('evt'+tag);doc=BeautifulSoup(f.read_bytes(),'html.parser')
  for node in doc.select('.toolGpx'):
   k=node['data-id'];r=doc.select_one('#nav-parcours-'+k);text=r.get_text(' ',strip=True)
   km,u,d=re.search(r'2026 ([0-9.]+) km (\d+) m (\d+) m',text).groups();t=np.array([float(u),float(d)])
   file=P('orig')/(k+'.gpx');h=sha(file)
   for a in pred:
    if a['key']!=k:continue
    assert a['sha256']==h
    err=np.array([float(a['up']),float(a['down'])])-t
    out.append(dict(**a,ref_up=u,ref_down=d,worst=max(abs(err)),L=max(abs(err)/np.clip(t*.03,10,100))))
   index.append(dict(key=k,event=doc.title.text,name=doc.select_one('#nav-parcours-'+k+'-tab').get_text(' ',strip=True),km=km,climb=u,descent=d,source='https://tracedetrail.fr/fr/event/'+tag+'#nav-parcours-'+k,sha256=h,existing=int(h in hashes)))
 save('external.csv',out);save('intake.csv',index)
if __name__=='__main__':grade();external()
~~~~~

## 早期/第二阶段/guard.py

原文 SHA-256 bea003fe569bc47fc5b17d94c700b8fb537023c52553ec457c31eeb06486414c

~~~~~python
from phase import *
from fit import score
from scipy.spatial.distance import cdist
def groupcv():
 x=np.load('X.npy');g=np.load('geo.npy')
 t,a=paired();fam=np.array([r['family'] for r in rows]);q=a.sum(1)/2
 truth=(t.mean(1)-q)/(q+10)
 out=[];detail=[]
 for name,u in [('terrain',x),('geometry',g),('both',np.column_stack([x,g]))]:
  for gamma in [.15,.5,1.5,4.]:
   pred=np.zeros(len(q));risk=np.zeros(len(q));adj=np.zeros(len(q))
   for f in sorted(set(fam)):
    i=fam!=f;j=~i
    z=(u-u[i].mean(0))/(u[i].std(0)+1e-6)
    def kernel(v,w):return np.exp(-gamma*cdist(v,w,'sqeuclidean')/z.shape[1])
    m=kernel(z[i],z[i]);k=kernel(z[j],z[i])
    y=np.clip(truth[i],-.18,.18)
    b=np.linalg.solve(m+.2*np.eye(sum(i)),np.column_stack([y,np.log(.02+abs(y))]))
    pred[j],risk[j]=(k@b).T
    adj[j]=np.maximum(0,np.minimum(1,(abs(pred[j])-.03)/.05))*pred[j]
   for model,d in [('all',pred),('guard',adj)]:
    v=a+((q+10)*np.clip(d,-.09,.09))[:,None]
    out.append(dict(name=name,gamma=gamma,mode=model,**score(v,t,fam)))
   for r,p,rr in zip(rows,pred,risk):detail.append(dict(key=r['index'],name=name,gamma=gamma,delta=p,risk=rr))
 save('kernel.csv',out);save('risk.csv',detail)
if __name__=='__main__':groupcv()
~~~~~

## 早期/第二阶段/independent.py

原文 SHA-256 d8413f60fdc289450722b17d9144d9fb17e0552e706909f48d242ecd7474dceb

~~~~~python
from phase import *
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
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=E.grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<601:continue
   n=min(600,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):
   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=E.dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('new_sections.csv',picks);np.savez('new_sections.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/第二阶段/joint.py

原文 SHA-256 4a75f4e8fdad9fb3c3dfe071366b4bdccfa8f6b8cd0aaf35867947016d72d103

~~~~~python
from learn import *
from fit import score
def study():
 m=load('model1.json');db=np.load('surface.npz');v=[];t,q=paired()
 for r in rows:
  h=db[r['index']];z=build(h,float(r['km']),m)
  v.append(totals(z))
 v=np.stack(v);np.save('learned.npy',v);f=np.array([r['family'] for r in rows])
 out=[]
 for alpha in [-.5,-.25,0,.1,.25,.5,1]:
  u=q+alpha*(v-q)
  for g,ix in [('all',t[:,0]>0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
   out.append(dict(weight=alpha,group=g,**score(u[ix],t[ix],f[ix])))
 save('learn_official.csv',out)
if __name__=='__main__':study()
~~~~~

## 早期/第二阶段/learn.py

原文 SHA-256 ea4e0fc5b42b7f9e01c02d1a0df81ced140443a8a9caaa93e5201762b4b1cfe1

~~~~~python
from rule import *
from scipy.ndimage import gaussian_filter1d as blur
from scipy.optimize import minimize
def banks(h,km):
 j,n=h[:,0]
 j5=tri(j,5);j9=tri(j,9)
 X,Y,L=differences(h[0]);U,V,M=differences(h[1])
 def avg(x):return blur(x,4)
 def log(x):return np.log1p(x)
 def centered(x):return x-tri(x,51)
 g=avg(abs(np.gradient(j9)));high=avg(abs(centered(j-n)));rough=avg(np.hypot(X,Y))
 co=abs(avg(np.gradient(j9)))/(g+.01)
 x=np.vstack([np.ones(len(j)),log(g),log(high),co,log(rough),log(avg(abs(j-j5))),log(avg(abs(n-tri(n,5)))),log(avg(abs(L))),log(avg(abs(M))),log(avg(np.hypot(X-U,Y-V))),log(avg(abs(np.gradient(tri(n,9))))),avg(abs(j5-j9))/(g+.5)]).T
 old=base(h,km)
 D=np.stack([centered(q) for q in [j-j9,j5-j9,tri(j,15)-j9,tri(j,31)-j9,tri(n-j,5),tri(n-j,11),tri(L,5),tri(M,5),tri(X,5),tri(Y,5),tri(U,5),tri(V,5),j9-old,tri(j,3)-j5]],1)
 return old,x,D
def build(h,km,model):
 a,x,d=banks(h,km)
 x=np.clip((x-np.array(model['mu']))/model['scale'],-3,3)
 return a+np.sum(d*np.tanh(x@np.array(model['b'])),1)
def fit_data(inputs,reg,iterations):
 X=[];D=[];A=[];T=[];I=[];B=[];W=[];offset=0
 for h,km,z in inputs:
  a,x,d=banks(h,km);t=split(tri(z,9),50)
  X.append(x);D.append(d);A.append(a)
  ids=np.arange(0,len(a)-1,25)
  mask=np.isfinite(t).all(1)
  w=np.full(len(t),1/len(t));w[~mask]=0;w[-1]*=.5
  T.extend(np.nan_to_num(t));I.extend(np.arange(offset,offset+len(a)-1));B.extend(np.arange(len(a)-1)//25+len(W));W.extend(w);offset+=len(a)
 x=np.vstack(X);d=np.vstack(D);a=np.hstack(A)
 mu=x.mean(0);scale=x.std(0);mu[0]=0;scale[0]=1
 x=np.clip((x-mu)/scale,-3,3)
 i=np.array(I);b=np.array(B);w=np.array(W);w/=sum(w);t=np.array(T)
 def fun(p):
  m=p.reshape(x.shape[1],-1);coeff=np.tanh(x@m)
  z=a+np.sum(d*coeff,1)
  step=z[i+1]-z[i]
  rise=np.maximum(step,0);fall=rise-step
  loss=np.vstack([np.bincount(b,rise),np.bincount(b,fall)]).T-t
  # Smooth worst-axis absolute error plus restrained local shape change.
  residual=loss@np.array([[.5,.5],[.5,-.5]])
  r=np.hypot(residual,.4)
  err=(r.sum(1)@w)+reg*(p@p)
  grad=(residual/r)@np.array([[.5,.5],[.5,-.5]])*w[:,None]
  slope=np.where(step>=0,grad[b,0],-grad[b,1])
  dz=np.bincount(i+1,slope,minlength=len(z))-np.bincount(i,slope,minlength=len(z))
  g=x.T@(d*(1-coeff**2)*dz[:,None])
  return err,g.ravel()+2*reg*p
 result=minimize(fun,np.zeros(x.shape[1]*d.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':iterations})
 return dict(mu=mu.tolist(),scale=scale.tolist(),b=result.x.reshape(x.shape[1],-1).tolist())
def evaluate():
 db=np.load('development.npz');meta=read('dev.csv')
 def one(r):
  k=r['key'];return db[k],float(r['km']),db[k+'_z']
 train=[one(r) for r in meta if r['group'] in ['fit','valid','extension','prior','road','test']]
 out=[]
 for reg in (1,5,20):
  m=fit_data(train,reg,45);dump(f'model{reg}.json',m)
  for r in meta:
   h,km,z=one(r);a=base(h,km);b=build(h,km,m);c=constrained(h[0,0],b,E.variation(a));ref=split(tri(z,9),50)
   for method,q in zip(['base','learned','projected'],[a,b,c]):
    out.append(dict(**r,reg=reg,method=method,mae=np.nanmean(abs(split(q)-ref).max(1))))
  for g in ['fit','US','four','alpine','road']:
   print(reg,g,*[round(float(np.mean([r['mae'] for r in out if r['group']==g and r['reg']==reg and r['method']==m])),3) for m in ['base','learned','projected']],flush=True)
 save('learn.csv',out)
if __name__=='__main__':evaluate()
~~~~~

## 早期/第二阶段/lock.py

原文 SHA-256 3e41e5d6a0aff0573a02346cb789a16411fa6cf6a738179229a937a669e53686

~~~~~python
from rule import *
from surface import terrain
import tiles,time
def freeze():
 tiles.setup();params=load('coefficients.json')['0.2']
 preds={};db=np.load('new_sections.npz');summary=[]
 for k in db.files:
  p=db[k];h=terrain(p[::2])
  for m,z in cases(h,E.dist(p)[-1]/1000,params).items():preds[k+'_'+m]=z
  preds[k+'_raw']=h[:,0]
 for p in sorted(P('orig').glob('*.gpx')):
  lines=E.segments(p);assert len(lines)==1
  xy=lines[0];km=E.dist(xy)[-1]/1000;h=terrain(E.grid(xy,20))
  for m,z in cases(h,km,params).items():
   u,d=totals(z);summary.append(dict(key=p.stem,method=m,km=km,sha256=sha(p),up=u,down=d))
 save('external_predictions.csv',summary);np.savez('sealed.npz',**preds)
 files=['rule.py','surface.py','phase.py','spatial.py','coefficients.json','new_sections.csv','new_sections.npz','sealed.npz','external_predictions.csv','lock.py']
 dump('lock.json',dict(utc=time.time(),hashes={f:sha(f) for f in files},reference='IGN RGE ALTI, 80m reference span; 40 and 120 sensitivity. Exclude missing samples and z outside -500..7000 plus adjacent affected blocks. >=90% valid required.',main='adaptive vs baseline; constant is total-preserving alternative. 500m worst axis, mean by section. Seek >=10% reduction with paired bootstrap upper 95% <0, no mean 40/120m regression. No upward threshold changes. Official diagnostic separately, no inference from repeated routes.',seed=2418))
if __name__=='__main__':freeze()
~~~~~

## 早期/第二阶段/mountain.py

原文 SHA-256 83469e85ed17bdd1250faf4071fb28f6e9ddd4b1c507259ae4eba755498ad5d7

~~~~~python
from features import *
from rule import totals,constrained
from geometry import geo
from surface import terrain
from scipy.spatial.distance import cdist
def train(x,y):
 u=x.mean(0);s=x.std(0)+1e-6;z=(x-u)/s
 k=np.exp(-1.5*cdist(z,z,'sqeuclidean')/x.shape[1])
 w=np.linalg.solve(k+.2*np.eye(len(k)),np.clip(y,-.18,.18))
 return u,s,z,w
def load_inputs():
 x=np.column_stack([np.load('X.npy'),np.load('geo.npy')])
 t,a=paired();y=(t-a).mean(1)/(a.mean(1)+10)
 return x,y
def estimate(h,p,km,model,cap=.08):
 a=base(h,km);v=E.variation(a);q=v/2
 if q<=4000:return a,0.,0.
 mu,s,z,w=model;x=np.r_[features(h,km),geo(p)]
 d=(x-mu)/s;dist=np.mean((z-d)**2,1)
 pred=np.exp(-1.5*dist)@w
 delta=np.clip(pred,-cap,cap)*(q+10)
 factor=np.clip((q-4000)/1000,0,1)*np.clip((abs(delta)-75)/125,0,1)
 change=delta*factor;target=np.clip(v+change*2,abs(a[-1]-a[0]),E.variation(h[0,0]))
 return constrained(h[0,0],a,target),pred,(target-v)/2
def cases7(xy):
 p=E.grid(xy,20);scale=np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 t=np.gradient(p,axis=0)*scale;n=np.column_stack([-t[:,1],t[:,0]])/np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-9)/scale
 sc=np.array([np.cos(np.deg2rad(p[:,1].mean())),1])*111195
 w=np.gradient(p,axis=0)*sc;wave=np.column_stack([-w[:,1],w[:,0]])/np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-9)/sc
 return [p]+[E.grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+wave*(3*np.sin(E.dist(p)*2*np.pi/300))[:,None]]+[E.grid(E.grid(xy,i),20) for i in (10,20)]
def audit():
 E.setup9();xy=np.load(W/'清单'/'coords.npz');t,a=paired();f=np.array([r['family'] for r in rows])
 x,y=load_inputs();out=[];res=[];rev=[]
 for family in sorted(set(f[a.mean(1)>3700])):
  mask=f!=family;model=train(x[mask],y[mask])
  for i in np.flatnonzero((f==family)&(a.mean(1)>3700)):
   k=rows[i]['index'];line=xy[k];pts=cases7(line)
   lengths=[E.dist(line)[-1]/1000]*4+[E.dist(p)[-1]/1000 for p in pts[4:7]]+[E.dist(E.grid(line,d))[-1]/1000 for d in [10,20]]
   hs=np.split(terrain(np.vstack(pts)),np.cumsum(list(map(len,pts)))[:-1],axis=2)
   for j,(p,h,km) in enumerate(zip(pts,hs,lengths)):
    z,pred,change=estimate(h,p,km,model)
    b=base(h,km);res.append(np.r_[features(h,km),geo(p)])
    if j==0:
     assert np.max(abs(a[i]-totals(b)))<.01
     ref=totals(z);bb=totals(b)
     rev.append(np.max(abs(z-estimate(h[:,:,::-1],p[::-1],km,model)[0][::-1])))
    out.append(dict(key=k,case=j,change=change,pred=pred,up=totals(z)[0],down=totals(z)[1],old_error=max(abs(t[i]-bb)),error=max(abs(t[i]-totals(z))),drift=max(abs(totals(z)-ref)),base_drift=max(abs(totals(b)-bb))))
  print(family,len(out),flush=True)
 save('mountain.csv',out);np.save('perturb.npy',res);print('rev',max(rev));assert max(rev)<.01
if __name__=='__main__':audit()
~~~~~

## 早期/第二阶段/outside.py

原文 SHA-256 45b892299bcc0f8912bc1e629b7ffb243031fc9eb600c9f47101292d07697517

~~~~~python
from ridge_guard import *
import tiles
def models():
 x,y=load_inputs()
 for name,col,weight in [('surface',list(range(45)),1),('filtered',selected(),.75)]:
  yield name,col,weight,train(x[:,col],y)
def predict(x,q,model):
 name,col,wt,(u,s,z,w)=model
 rate=np.exp(-1.5*cdist((x[:,col]-u)/s,z,'sqeuclidean')/len(u))@w
 if name=='surface':
  corr=correction(q,rate);return corr*np.clip((abs(np.clip(rate,-.08,.08)*(q+10))-75)/125,0,1)
 return correction(q,rate,wt)
def timing():
 meta=read('timed.csv');X=np.load('timed.npy');Q=np.array([float(r['q']) for r in meta])
 t=read(stage(10)/'timing.csv');t=[r for r in t if r['joint']]
 labels=np.array([float(r['reference']) for r in t])
 baseline=np.array([float(r['joint']) for r in t]);out=[]
 for name,delta in [('base',np.zeros(len(meta)))]+[(m[0],predict(X,Q,m)) for m in models()]:
  change={r['key']:a for r,a in zip(meta,delta)}
  p=baseline+np.array([change.get(r['key'],0) for r in t]);d=abs(labels-p)
  for group,ix in [('all',labels>=0),('high',labels>=5000),('low_overlap',np.array([r['screened']=='1' for r in t]))]:
   e=d[ix];out.append(dict(method=name,group=group,n=len(e),hits=sum(e<=np.clip(labels[ix]*.03,10,100)),large=sum(e>=500),mae=e.mean(),p90=np.percentile(e,90)))
 save('timed_check.csv',out)
def more():
 tiles.setup();out=[];params=list(models())
 for label,table in [('utmb',read(stage(2)/'new_index.csv')),('extra',read('appendix.csv'))]:
  for r in table:
   if r.get('series')=='montsaintmichel':continue
   path=ROOT/r['file']
   if not path.exists():path=P('orig')/(r['key']+'.gpx')
   xy,=E.segments(path);km=E.dist(xy)[-1]/1000;h=terrain(E.grid(xy,20));v=totals(base(h,km));q=v.mean()
   ref=np.array([float(r.get('official_'+k,r.get(k))) for k in ['up','down']])
   for name,change in [('base',0)]+[(m[0],predict(features(h,km)[None],np.array([q]),m)[0]) for m in params]:
    e=abs(v+change-ref)
    out.append(dict(key=r.get('id',r.get('key')),group=label,method=name,change=change,worst=e.max(),L=max(e/np.clip(.03*ref,10,100))))
 save('independent_check.csv',out)
def swiss():
 db=np.load('development.npz');co=np.load('surface.npz');x,y=load_inputs()
 f=np.array([r['family'] for r in rows]);out=[]
 for r in read('scale.csv'):
  if r['step']!='10' or r['span']!='80':continue
  k=r['key'];ref=np.array([float(r['up']),float(r['down'])])
  if k.startswith('L'):
   h=db[k];km=float(next(z['km'] for z in read('dev.csv') if z['key']==k));mask=f!=''
  else:
   h=co[k];i=next(i for i,u in enumerate(rows) if u['index']==k);km=float(rows[i]['km']);mask=f!=f[i]
  v=totals(base(h,km));q=v.mean()
  if q<4000:continue
  for name,col,wt,_ in models():
   model=(name,col,wt,train(x[mask][:,col],y[mask]));ch=predict(features(h,km)[None],np.array([q]),model)[0]
   out.append(dict(key=k,method=name,up=v[0],truth=ref[0],change=ch,old=max(abs(v-ref)),new=max(abs(v+ch-ref))))
 save('swiss_check.csv',out)
if __name__=='__main__':
 if 'timing' in sys.argv:timing()
 else:swiss();more()
~~~~~

## 早期/第二阶段/phase.py

原文 SHA-256 03e30651ded84b4abadabd97d0e53533f798485920d1b1b9f8ff0ab544bb7fc6

~~~~~python
from pathlib import Path as P
import os,sys,csv,json,hashlib
HERE=P(__file__).resolve().parent
ROOT=HERE.parents[1] if (HERE.parents[1]/'index.json').exists() else P(os.environ['TRACKS_DIR'])
W=ROOT/'高程研究'
def stage(i):return W/('离线验证-%02d'%i)
sys.path.insert(0,str(stage(10)))
import elevation as E
import numpy as np
def read(p):
 with P(p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(p,items):
 items=list(items)
 with P(p).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in items for k in r)));w.writeheader();w.writerows(items)
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def dump(p,a):P(p).write_text(json.dumps(a,ensure_ascii=False,indent=1),encoding='utf8')
def load(p):return json.loads(P(p).read_text(encoding='utf-8-sig'))
rows=read(stage(1)/'split.csv')
def paired():
 base=read(stage(10)/'replay.csv');assert [r['id'] for r in rows]==[r['id'] for r in base]
 def a(u,d):return np.array([[float(r[u]),float(r[d])] for r in base])
 return a('reference_up','reference_down'),a('up','down')
def get_profiles():
 db=np.load(stage(7)/'aligned.npz')
 for r in rows:
  k=r['index'];yield db[k],np.load(stage(1)/'profiles'/(k+'.npz'))['20'][1]
def diagnose():
 assert all(sha(stage(10)/p)==h for p,h in load(stage(10)/'manifest.json').items())
 t,q=paired();out=[]
 for i,((y,b),r) in enumerate(zip(get_profiles(),rows)):
  a=t[i];p=q[i];err=p-a;net=(err[0]-err[1])/2;tv=err.mean()
  assert abs(abs(net)+abs(tv)-abs(err).max())<1.e-6
  raw=np.array([E.variation(v)/2 for v in (y,b)])
  tol=np.clip(.03*a,10,100)
  out.append(dict(id=r['id'],family=r['family'],km=r['km'],event=r['event'],source=r['platform'],region=r['region'],ref_up=a[0],ref_down=a[1],up=p[0],down=p[1],worst=abs(err).max(),net_component=net,variation_component=tv,J_raw=raw[0],N_raw=raw[1],J_removed=raw[0]-p.mean(),endpoint_impossible=int(abs(net)*2>tol.sum()),raw_short=int(max(raw)<a.mean()-tol.mean()),high=int(a[0]>=5000),sign='low' if tv<0 else 'high'))
 save('attribution.csv',sorted(out,key=lambda r:-r['worst']))
 for subset in [out,[r for r in out if r['worst']>=500],[r for r in out if r['high'] and r['worst']>=500]]:
  print(len(subset),sum(r['sign']=='low' for r in subset),sum(r['endpoint_impossible'] for r in subset),sum(r['raw_short'] for r in subset),sum(abs(r['net_component']) for r in subset)/sum(r['worst'] for r in subset))
if __name__=='__main__':diagnose()
~~~~~

## 早期/第二阶段/recheck.py

原文 SHA-256 0308808a9f772fbb83e3592a511956bb0dbe86a09ad8512236791ddb856e566f

~~~~~python
"""Recompute two frozen prediction sets from source DEM and original tracks in memory."""
from verify_stage import run
from rule import *
from surface import terrain
from final_model import variants
from elevation11 import E as engine
def check_all():
 run();E.manifest.update(engine.manifest)
 frozen=load('surface_model.json');par=load('coefficients.json')['0.2']
 paths={r['key']:ROOT/r['file'] for r in read('appendix.csv')}
 for pts,preds,csvname,method in [
  ('new_sections.npz','sealed.npz','external_predictions.csv',lambda h,k:cases(h,k,par)),
  ('reserved.npz','reserve_predictions.npz','extended_predictions.csv',lambda h,k:variants(h,k,frozen))]:
  db=np.load(pts);expect=np.load(preds);records=read(csvname);err=[]
  for k in db.files:
   p=db[k];h=terrain(p[::2])
   for name,z in method(h,E.dist(p)[-1]/1000).items():
    err.append(abs(expect[k+'_'+name]-z).max())
  for k in sorted({r['key'] for r in records}):
   path=paths[k] if paths[k].is_file() else P('orig')/(k+'.gpx')
   xy,=E.segments(path);h=terrain(E.grid(xy,20))
   expected={r['method']:np.array([float(r['up']),float(r['down'])]) for r in records if r['key']==k}
   for name,z in method(h,E.dist(xy)[-1]/1000).items():
    err.append(abs(totals(z)-expected[name]).max())
  print(pts,len(db.files),len(records)//4,'max delta',max(err),flush=True)
  assert max(err)<1e-5
if __name__=='__main__': check_all()
~~~~~

## 早期/第二阶段/reference.py

原文 SHA-256 fe3f43c3d0e3327ed878e4381379862803e5e744607926722b5c81e760181b44

~~~~~python
from phase import *
for i in (1,2):sys.path.insert(0,str(stage(i)))
import france
os.chdir(HERE)
def fetch():
 db=np.load('new_sections.npz');france.src.mkdir(exist_ok=True);jobs=[]
 for k in db.files:
  p=db[k];jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print(len(jobs),flush=True)
 with france.ThreadPoolExecutor(4) as pool:ans=[t for t in pool.map(france.task,jobs) if t]
 save('ign.csv',ans);print(len(ans));assert len(ans)==len(jobs)
if __name__=='__main__':fetch()
~~~~~

## 早期/第二阶段/replay11.py

原文 SHA-256 974a5669cdabed5b234ed40b05d0097933a0c6ba68e3a4a47e9caac17654620a

~~~~~python
from phase import *
from elevation11 import run_file
def test():
 main=read(W/'清单'/'逐线审计.csv');paths={r['编号']:r['文件'] for r in main}
 out=[];max_err=0
 def check(k,group,file,ref,expected=None):
  nonlocal max_err
  v,pts=run_file(file);assert v['source']=='joint'
  ans=np.array([v['up_m'],v['down_m']])
  z=np.array([r['profile_m'] for r in pts])
  assert len(v['segments'])==1
  assert np.max(abs(ans-E.pair(z,E.variation(z))))<1e-6
  if expected is not None:
   max_err=max(max_err,max(abs(ans-expected)));assert max_err<.01
  gap=v['diagnostics']['historical_official_gap_m'];e=abs(ans-ref)
  out.append(dict(key=k,group=group,km=v['km'],up=ans[0],down=ans[1],reference_up=ref[0],reference_down=ref[1],worst=e.max(),L=max(e/np.clip(.03*ref,10,100)),source_gap=v['diagnostics']['source_gap_m'],historical_gap=gap,covered=int(e.max()<=gap)))
 for i,r in enumerate(read(stage(10)/'replay.csv')):
  k=r['id'];check(k,'main',ROOT/paths[k],np.array([float(r['reference_up']),float(r['reference_down'])]),np.array([float(r['up']),float(r['down'])]))
  if i%100==0:print(i,flush=True)
 for r in read(stage(2)/'new_index.csv'):
  if r['series']!='montsaintmichel':check(r['id'],'utmb',ROOT/r['file'],np.array([float(r['official_up']),float(r['official_down'])]))
 for r in read('appendix.csv'):
  path=ROOT/r['file'];path=path if path.exists() else P('orig')/(r['key']+'.gpx')
  check(r['key'],'duplicate' if r['same_coordinates'] else 'new',path,np.array([float(r['up']),float(r['down'])]))
 assert len(out)==589
 print(max_err)
 for label in ['main','utmb','new','duplicate']:
  q=[r for r in out if r['group']==label];print(label,len(q),sum(r['covered'] for r in q),sum(r['L']<=1 for r in q))
 save('replay11.csv',out)
if __name__=='__main__':test()
~~~~~

## 早期/第二阶段/reserve.py

原文 SHA-256 bb1dcffe1a795f3d6fb15c39c289caaac404bbb91f16697ee1b01ca9d8d997c3

~~~~~python
from phase import *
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
 db0=np.load('new_sections.npz');past.extend(db0[k] for k in db0.files)
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=E.grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<601:continue
   n=min(400,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):
   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=E.dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('reserved.csv',picks);np.savez('reserved.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/第二阶段/reserved_fetch.py

原文 SHA-256 f4cab9865f548b119e21519f45b695eb0f0b93e83a25e05140e97f1f18cd6f9f

~~~~~python
from phase import *
for i in (1,2):sys.path.insert(0,str(stage(i)))
import france
os.chdir(HERE)
def fetch():
 db=np.load('reserved.npz');france.src=P('regional');france.src.mkdir(exist_ok=True);jobs=[]
 for k in db.files:
  p=db[k];jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
 print(len(jobs),flush=True)
 with france.ThreadPoolExecutor(4) as pool:ans=[t for t in pool.map(france.task,jobs) if t]
 save('reserved_ign.csv',ans);print(len(ans));assert len(ans)==len(jobs)
if __name__=='__main__':fetch()
~~~~~

## 早期/第二阶段/ridge_guard.py

原文 SHA-256 c7ded3b7db88b39ee6a42e5f747f9f1582e828d574a4da0e07430c82c79cd7da

~~~~~python
from mountain import *
from fit import score
def selected():
 return [2,3,4,5,6,9,11,12,13,15,16,17,18,19,20,23,26,27,29,30,31,34,36,38,40,42,44]
def correction(q,p,scale=1):
 d=np.clip(p,-.08,.08)*(q+10)
 return scale*d*np.clip((q-4000)/1000,0,1)
def cv():
 t,a=paired();x,y=load_inputs();m=read('mountain.csv');index={r['index']:i for i,r in enumerate(rows)}
 ii=np.array([index[r['key']] for r in m]);x0=np.load('perturb.npy')
 fam=np.array([r['family'] for r in rows]);b=np.array([[float(r['up']),float(r['down'])] for r in m])-np.array([float(r['change']) for r in m])[:,None]
 q=b.mean(1);out=[];details=[]
 s=read(stage(9)/'stress.csv');v=np.array([[float(r['up']),float(r['down'])] for r in s]).reshape(548,9,2)
 n=np.load(stage(6)/'hybrid.npz')['p'][:,:,3]
 h=v[:,:,0]-v[:,:,1];V=np.maximum(abs(h),.9*v.sum(-1)+.1*n.sum(-1))
 all9=np.stack([(V+h)/2,(V-h)/2],axis=2)
 assert np.max(all9[~np.isin(np.arange(548),ii)].mean(2))<4000
 for method,col in [('surface',list(range(45))),('filtered',selected())]:
  pred=np.zeros(len(q))
  for g in set(fam[ii]):
   mask=fam!=g;ix=~mask[ii];mu,std,z,w=train(x[mask][:,col],y[mask])
   pred[ix]=np.exp(-1.5*cdist((x0[ix][:,col]-mu)/std,z,'sqeuclidean')/len(mu))@w
  for wt in [0,.5,.75,1]:
   corr=correction(q,pred,wt);d=(b+corr[:,None]).reshape(-1,9,2)
   cases=all9.copy();cases[ii[::9]]=d
   delta=abs(cases-cases[:,0:1]).max(2);stats={}
   for label,j in [('phase',slice(1,4)),('lateral',slice(4,7)),('density',slice(7,9))]:
    v=delta[:,j].max(1);stats[label]=np.percentile(v,90);stats[label+'_max']=v.max()
    stats[label+'_subset']=np.percentile(v[ii[::9]],90)
   p=cases[:,0]
   assert np.max(abs(p-a))<.01 or wt>0
   for group,ix in [('all',t[:,0]>0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
    out.append(dict(method=method,weight=wt,group=group,**score(p[ix],t[ix],fam[ix]),**stats))
   for i in range(len(t)):details.append(dict(method=method,weight=wt,key=rows[i]['index'],pred_up=p[i,0],pred_down=p[i,1],worst=max(abs(p[i]-t[i]))))
 save('ridge_check.csv',out);save('ridge_rows.csv',details)
if __name__=='__main__':cv()
~~~~~

## 早期/第二阶段/rule.py

原文 SHA-256 eca3119b8260a325a52ebe22979900e5c5ec173d95bd118ae86b9f4513877927

~~~~~python
from spatial import *
def apply_version(h,km,par,mode='adaptive'):
 y,n=h[:,0];initial=base(h,km)
 if mode=='baseline' or len(y)<21:return initial
 if mode=='local':return reconstruct(h,par)
 v=E.variation(initial)
 if mode=='adaptive':
  # Reduce signal attributed to single-source fluctuations. Taper away on very long or mountainous courses.
  ratio=E.variation((tri(y,9)+tri(n,9))/2)/(v+10)
  adjust=np.clip(1.5*(ratio-.975),-.065,0.)
  v*=1+adjust*np.clip((9000-v)/3000,0,1)
 v=max(abs(y[-1]-y[0]),v)
 z=reconstruct(h,par)
 # Smoothly fade away the correction for high cross slopes.
 x1,x2,_=differences(h[0]);g=np.mean(np.hypot(x1,x2))
 z=initial+(z-initial)*np.clip((7-g)/3,0,1)
 return constrained(y,z,v)
def totals(z):
 return np.array(E.pair(z,E.variation(z)))
def cases(h,km,par):
 return {m:apply_version(h,km,par,m) for m in ['baseline','local','constant','adaptive']}
~~~~~

## 早期/第二阶段/scales.py

原文 SHA-256 d6e2794bafb4ac85d2a2ecb4b78e8297eb447e8be4f6f862f0586a8e3902be7a

~~~~~python
from phase import *
from PIL import Image
sys.path.insert(0,str(stage(1)))
import swiss
def main():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 tiles={}
 for p,folder in [(stage(1)/'swiss.csv',stage(1)/'swiss'),(stage(2)/'swiss_extra.csv',stage(2)/'alti2'),(stage(8)/'alps.csv',stage(8)/'alps')]:
  for r in read(p):
   x,y=map(int,r['name'].split('_')[2].split('-'))
   t=folder/r['name'];assert sha(t)==r['sha256']
   with Image.open(t) as im:tiles[x,y]=np.array(im)
 def ref(q):
  u,v=swiss.lv(q).T/2-.5;i,j=np.floor(u).astype(int),np.floor(v).astype(int)
  a=np.zeros(len(q))
  for di in (0,1):
   for dj in (0,1):
    a+=np.array([tiles[x//500,y//500][499-y%500,x%500] for x,y in zip(i+di,j+dj)])*(1-abs(u-i-di))*(1-abs(v-j-dj))
  assert np.isfinite(a).all() and a.min()>-500
  return a
 out=[];log=[]
 for k in ['76']+[r['key'] for r in read(stage(2)/'regions.csv') if r['role'] in ['prior','extension','alpine']]:
  p=mp[k[1:]] if k.startswith('L') else co[k]
  for step in (2,5,10,20):
   try:z=ref(E.grid(p,step))
   except KeyError as e:log.append(dict(key=k,step=step,missing=str(e)));continue
   for span in (0,40,80,120):
    v=E.smooth(z,'tri',1+span//step);u,d=E.pair(v,E.variation(v))
    out.append(dict(key=k,step=step,span=span,up=u,down=d))
 save('scale.csv',out)
 if log:save('scale_missing.csv',log)
 for step in [2,5,10,20]:
  for span in [0,80]:
   print(step,span,len([r for r in out if r['step']==step and r['span']==span]),round(sum(r['up'] for r in out if r['step']==step and r['span']==span)))
if __name__=='__main__':main()
~~~~~

## 早期/第二阶段/spatial.py

原文 SHA-256 82b2948df66b287b511d13caf86c8e0d9849b4cbea4006aca165fa5c595587d2

~~~~~python
from phase import *
from scipy.ndimage import gaussian_filter1d as blur
from scipy.optimize import brentq
def tri(y,n):return E.smooth(y,'tri',n)
def base(h,km):
 y,b=h[:,0];return E.combine10(y,b,km,[3,4.,0.,.5,3.])
def differences(h):
 # Adjacent raster samples estimate the local surface normal.
 x,a,b,c,d=h
 return (a-b)/2,(c-d)/2,(a+b+c+d)/4-x
def matrix(h):
 j,n=h[:,0];x,y,z=differences(h[0]);u,v,w=differences(h[1])
 short=tri(j,5);d=tri(j,9)
 cross=blur(np.hypot(x,y),6)
 slope=blur(abs(np.gradient(d)),6)
 discrepancy=blur(abs((j-n)-tri(j-n,31)),5)
 low=1/(1+(slope/.6)**2);hill=cross/(cross+4);rough=discrepancy/(discrepancy+2)
 # Remove vertical datum mismatch at the two ends of each continuous segment.
 def remove(a):
  return a-np.linspace(a[0],a[-1],len(a))
 # Measured values only. No location, sampling id or event metadata.
 bank=[tri(j,k)-d for k in (3,5,15,31)]+[tri(n-j,k) for k in (5,11,31)]+[tri(r,5) for r in (x,y,z,u,v,w)]
 # Restrict spatial-gradient corrections at region boundaries. No artificial step at the join.
 bank=np.stack([remove(r) for r in bank])
 return d,np.vstack([bank,bank*low,bank*hill,bank*rough]).T
def reconstruct(h,beta):
 a,X=matrix(h);z=a+X@np.asarray(beta)
 return z
def constrained(y,z,v):
 # Preserve net change. Interpolate to the requested variation.
 if abs(E.variation(z)-v)<1e-7:return z
 if E.variation(z)>v:
  q=tri(y,21)
  if E.variation(q)>v:q=np.linspace(y[0],y[-1],len(y))
 else:
  q=tri(y,5)
  if E.variation(q)<v:q=y
 if abs(E.variation(q)-v)<1e-7:return q
 a=brentq(lambda r:E.variation(z+r*(q-z))-v,0.,1.)
 return z+a*(q-z)
def split(z,step=25):
 dz=np.diff(z)
 return np.stack([np.add.reduceat(np.maximum(0,s*dz),np.arange(0,len(dz),step)) for s in (1,-1)],axis=1)
def train(mode,db,meta):
 X=[];Y=[];W=[]
 for r in meta:
  k=r['key'];z=tri(db[k+'_z'],9)[::2];a,x=matrix(db[k])
  for d in [1,5,25]:
   e=z-a;t=(e[d:]-e[:-d])/np.sqrt(d)
   m=np.isfinite(t)
   if not m.any():continue
   X.append(((x[d:]-x[:-d])/np.sqrt(d))[m]);Y.append(t[m]);W.append(np.full(m.sum(),(2 if d==25 else 1)/m.sum()))
 X=np.vstack(X);Y=np.hstack(Y);W=np.hstack(W)
 beta=np.zeros(X.shape[1])
 for _ in range(15):
  g=W/np.hypot(.7,X@beta-Y)
  beta=np.linalg.solve((X.T*g)@X+np.eye(len(beta))*mode,(X.T*g)@Y)
 return beta
def develop():
 db=np.load('development.npz');meta=read('dev.csv');fit=[r for r in meta if r['group'] in ['fit','valid','prior','extension','road']]
 out=[];models={}
 for reg in [.2,2,20,200]:
  b=train(reg,db,fit);models[str(reg)]=b.tolist()
  for r in meta:
   k=r['key'];h=db[k];z=db[k+'_z'];t=split(tri(z,9),50)
   old=base(h,float(r['km']));x=reconstruct(h,b)
   for label,y in [('v1',old),('pure',x),('bounded',constrained(h[0,0],x,E.variation(old)))]:
    err=split(y)-t
    out.append(dict(**r,reg=reg,method=label,mae=np.nanmean(abs(err).max(1)),bias=np.nanmean(err[:,0]),route=abs(np.nansum(err,0)).max()))
 save('spatial.csv',out);dump('coefficients.json',models)
 for g in ['fit','test','four','US','alpine','road']:
  print(g,[[round(np.mean([r['mae'] for r in out if r['group']==g and r['method']==m and r['reg']==reg]).item(),3) for m in ['v1','pure','bounded']] for reg in [.2,2,20,200]])
if __name__=='__main__':develop()
~~~~~

## 早期/第二阶段/surface.py

原文 SHA-256 a1d82305c5f03a109eb34c6096b032b65121e58dd7ff9bc4238624f0dd41ffa6

~~~~~python
from phase import *
def profiles(xy):
 p=E.grid(xy,20);return terrain(p)
def terrain(p):
 group=[]
 for j,c in enumerate([E.moved(p,-3,6),p]):
  pts=[c]+[E.moved(c,x,y) for x,y in [(15,0),(-15,0),(0,15),(0,-15)]]
  z=E.sample(np.vstack(pts),j).reshape(5,-1)
  if not np.isfinite(z[0]).all():raise ValueError('nodata')
  mask=np.isfinite(z[1:]).all(0)
  z[1:,~mask]=z[0,~mask]
  group.append(z)
 return np.stack(group)
def collect():
 E.setup9();co=np.load(W/'清单'/'coords.npz')
 q={};source=np.load(stage(7)/'aligned.npz')
 for i,r in enumerate(rows):
  k=r['index'];h=profiles(co[k])
  assert np.allclose(h[0,0],source[k])
  q[k]=h
  if i%100==0:print(i,flush=True)
 np.savez_compressed('surface.npz',**q)
if __name__=='__main__':collect()
~~~~~

## 早期/第二阶段/tail.py

原文 SHA-256 b4c27ce7c6c4afbdaf01aa02809e8509648a471defd8b7c621841fe1dc60e425

~~~~~python
from fit import *
def run():
 t,a=paired();p=np.array([float(r['delta']) for r in read('risk.csv') if r['name']=='both' and r['gamma']=='1.5'])
 q=a.mean(1);f=np.array([r['family'] for r in rows]);out=[]
 for start in [0,500,1000,2000,3000,4000]:
  for cap in [0,.025,.05,.08]:
   # Only activate where the predicted absolute correction is substantial.
   s=np.clip(p,-cap,cap)*(q+10)
   gate=np.clip((q-start)/1000,0,1)*np.clip((abs(s)-75)/125,0,1)
   v=a+(s*gate)[:,None]
   for label,i in [('all',q>0),('high',t[:,0]>=5000),('others',t[:,0]<5000)]:
    out.append(dict(start=start,cap=cap,group=label,**score(v[i],t[i],f[i])))
 save('tail.csv',out)
if __name__=='__main__':run()
~~~~~

## 早期/第二阶段/test11.py

原文 SHA-256 be370d43c4ab7c468a370bc9516d73271b4b7c1eb8d24b0a0e461f7bdf27cad0

~~~~~python
import json,unittest
from unittest.mock import patch
import numpy as np
import elevation11 as api
E=api.E
class Checks(unittest.TestCase):
    def setUp(self):
        self.line=np.column_stack([np.linspace(0,.1,150),np.zeros(150)])
    def run_lines(self,lines,sample):
        with patch.object(E,'segments',return_value=lines),patch.object(E,'sample',side_effect=sample):
            s,p=api.run_file('unused')
            json.dumps(s,allow_nan=False)
            return s,p
    def test_missing(self):
        for missing,expected in [(0,'NASADEM'),(1,'JAXA')]:
            s,p=self.run_lines([self.line],lambda p,j:np.full(len(p),np.nan) if j==missing else np.linspace(0,40,len(p)))
            self.assertEqual(s['source'],expected)
            self.assertAlmostEqual(s['up_m'],40)
            self.assertIsNone(s['diagnostics']['historical_official_gap_m'])
        with self.assertRaises(ValueError):
            self.run_lines([self.line],lambda p,j:np.full(len(p),np.nan))
    def test_multiple(self):
        s,p=self.run_lines([self.line,self.line[::-1]],lambda p,j:np.linspace(200,250,len(p)))
        self.assertAlmostEqual(s['up_m'],100)
        self.assertAlmostEqual(s['down_m'],0)
        self.assertIsNone(s['diagnostics']['review_500m'])
        for a in s['diagnostics']['span_m'].values():self.assertAlmostEqual(a['up_m'],100)
    def test_short(self):
        s,p=self.run_lines([self.line[:2]],lambda p,j:np.ones(len(p)))
        self.assertIsNone(s['diagnostics']['span_m'])
        self.assertEqual(s['up_m'],0)
    def test_reversal(self):
        def source(p,j):return 10*np.sin(320*p[:,0])+j*np.cos(p[:,0]*415)
        a,p=self.run_lines([self.line],source)
        b,q=self.run_lines([self.line[::-1]],source)
        self.assertAlmostEqual(a['up_m'],b['down_m'],places=5)
        self.assertTrue(np.allclose([u['profile_m'] for u in p],[u['profile_m'] for u in q[::-1]],atol=1e-6,rtol=0))
        for k in ['historical_official_gap_m','source_gap_m']:self.assertAlmostEqual(a['diagnostics'][k],b['diagnostics'][k],places=5)
    def test_gpx(self):
        def sample(p,j):return np.linspace(0,23,len(p))
        def result(h):
            doc=E.ET.fromstring(f'<gpx><trk><trkseg><trkpt lon="0" lat="0"><ele>{h}</ele></trkpt><trkpt lon="0.002" lat="0"><ele>-500</ele></trkpt></trkseg></trk></gpx>')
            with patch.object(E.ET,'parse',return_value=doc),patch.object(E,'sample',side_effect=sample):
                return api.run_file('unused')
        self.assertEqual(result(0),result(8848))
if __name__=='__main__':unittest.main()
~~~~~

## 早期/第二阶段/tiles.py

原文 SHA-256 3eb8744a3c45867afa0b04a678d585158a771ae2aa3fba6caccc44563bfdd95d

~~~~~python
from phase import *
sys.path.insert(0,str(stage(1)))
import aux_fetch as af
af.work=HERE/'tiles';af.out=[af.work/t for t in ['aw3d30-v3.2','nasadem-hgt-v001']]
def setup():
 E.setup9()
 for f in (af.work/'下载记录').glob('*.json'):
  s,_,x,y=f.name.split('.')[0].split('_');s=int(s)
  info=load(f)
  E.manifest[s,int(x),int(y)]=dict(文件=str(af.out[s]/f.name[2:-5]),nodata=info['nodata'],sha256=info['sha256'])
def need():
 setup();keys=set()
 for p in P('orig').glob('*.gpx'):
  try:lines=E.segments(p)
  except ValueError as e:print(p,e);continue
  for line in lines:
   for x,y in np.unique(np.floor(np.vstack([line+.0006,line-.0006])).astype(int),axis=0):
    for s in (0,1):
     if (s,x,y) not in E.manifest:keys.add((s,x,y))
 return sorted(keys)
if __name__=='__main__':
 keys=need();print(keys,flush=True)
 if 'download' in sys.argv:
  af.init()
  with af.cf.ThreadPoolExecutor(6) as ex:list(ex.map(af.task,keys))
~~~~~

## 早期/第二阶段/timed.py

原文 SHA-256 6cd817b432b00a662dd1fb990637c745c44b515f1c35a8b65c2ed0f790c15d0c

~~~~~python
from features import *
from surface import terrain
def collect():
 E.setup9();db=np.load(stage(1)/'timing_points.npz')
 sel={r['key']:r for r in read(stage(10)/'timing.csv')}
 vals=[];meta=[]
 for r in read(stage(1)/'timing_plus.csv'):
  k=r['index'];ref=sel[k]
  if not ref['joint']:continue
  km=float(r['km']);p=db[k]
  a=E.sample(E.moved(p,-3,6),0);b=E.sample(p,1)
  if not np.isfinite([a,b]).all():continue
  z=E.combine10(a,b,km,[3,4.,0.,.5,3.])
  q=E.variation(z)/2;up,down=E.pair(z,2*q)
  assert abs(up-float(ref['joint']))<.01,(k,up,ref)
  if q<=4000:continue
  h=terrain(p);vals.append(features(h,km));meta.append(dict(**ref,km=km,q=q))
  if len(vals)%50==0:print(len(vals),flush=True)
 save('timed.csv',meta);np.save('timed.npy',vals)
if __name__=='__main__':collect()
~~~~~

## 早期/第二阶段/validation.py

原文 SHA-256 28a6e89045877767daffa7a6421f721d6d662e47e11eea9bba7c2d80489e8f8e

~~~~~python
from final_model import *
from fit import score
from grade import ci
def check():
 for file,h in load('reserve_lock.json')['hashes'].items():assert sha(file)==h
def official():
 check();t,q=paired();db=np.load('surface.npz');m=load('surface_model.json');f=np.array([r['family'] for r in rows]);out=[];arr=[]
 for i,r in enumerate(rows):
  h=db[r['index']];km=float(r['km'])
  pred=variants(h,km,m);rev=variants(h[:,:,::-1],km,m)
  for name,z in pred.items():
   assert np.allclose(z,rev[name][::-1],atol=1e-6,rtol=0)
   assert np.allclose(z[[0,-1]],h[0,0,[0,-1]],atol=1e-6,rtol=0)
  arr.append([totals(z) for z in pred.values()])
 a=np.stack(arr);assert np.max(abs(a[:,0]-q))<.01
 np.savez('verified.npz',pred=a,methods=list(pred))
 for j,name in enumerate(pred):
  for label,ix in [('all',t[:,0]>0),('high',t[:,0]>=5000)]+[(k,np.array([r['part']==k for r in rows])) for k in ['常规','挑战']]:
   out.append(dict(group=label,method=name,**score(a[ix,j],t[ix],f[ix])))
 save('final_official.csv',out)
def grade():
 check();d=np.load('reserved.npz');db=np.load('reserve_predictions.npz');meta=read('reserved_ign.csv');out=[];agg=[]
 for k in d.files:
  p=d[k];v=[]
  for r in meta:
   if r['index']!=k:continue
   assert len(v)==int(r['start']) and sha(r['path'])==r['sha256']
   for q in load(r['path'])['elevations']:
    assert np.max(abs(p[len(v)]-[q['lon'],q['lat']]))<1.e-6
    z=q['z'];v.append(z if q['measures'][0]['source_name']=='RGE Alti IGN' and -500<z<7000 else np.nan)
  assert len(v)==len(p)
  for span in [40,80,120]:
   t=split(tri(np.array(v,dtype=float),span//10+1),50);mask=np.isfinite(t).all(1)
   for name in ['baseline','adaptive','spatial','stable']:
    u=split(db[k+'_'+name]);e=abs(u-t).max(1)
    out.append(dict(key=k,span=span,method=name,valid=sum(mask),n=len(mask),points=len(v),eligible=mask.mean()>=.9,mae=np.nanmean(e)))
 save('reserved_blocks.csv',out)
 for span in [40,80,120]:
  def vals(m):return np.array([r['mae'] for r in out if r['eligible'] and r['span']==span and r['method']==m])
  for m in ['adaptive','spatial','stable']:
   a,b=vals('baseline'),vals(m);lo,hi=ci(b-a)
   agg.append(dict(span=span,method=m,n=len(a),base=a.mean(),new=b.mean(),change=100*(b.mean()/a.mean()-1),lo=lo,hi=hi,wins=sum(b<a)))
 save('final_terrain.csv',agg)
if __name__=='__main__':grade() if 'grade' in sys.argv else official()
~~~~~

## 早期/第二阶段/verify_stage.py

原文 SHA-256 4d2b6ce5582171d3912c1e247e9dd2cd9ff08ab9cd88cb740ae53b6a3869985b

~~~~~python
"""Check the sealed files, archived references and originals without changing any data."""
from phase import *
import re
from grade import verify
from validation import check
def run():
 os.chdir(HERE)
 assert __debug__, 'run without -O'
 verify();check()
 manifest=load('manifest.json')
 for base,table in [(HERE,manifest),(stage(10),load(stage(10)/'manifest.json'))]:
  for path,h in table.items():
   p=(base/path).resolve();assert p.is_relative_to(base) and sha(p)==h,path
 for page in ['研究报告.md','定版设计.md']:
  for path in re.findall(r'\]\(([^)]+)\)',P(page).read_text(encoding='utf8')):
   if not path.startswith('https:'):assert P(path).is_file(),path
 for dataset,table,count in [('new_sections.npz','ign.csv',270),('reserved.npz','reserved_ign.csv',173)]:
  records=read(table);assert len(records)==count
  with np.load(dataset) as db:
   for k in db.files:
    p=db[k];i=0
    for r in records:
     if r['index']!=k:continue
     assert i==int(r['start']) and sha(r['path'])==r['sha256']
     a=load(r['path'])['elevations'];assert len(a)==int(r['n'])
     u=np.array([[v['lon'],v['lat']] for v in a])
     assert np.max(abs(p[i:i+len(a)]-u))<1e-6
     i+=len(a)
    assert i==len(p)
 index=read('appendix.csv')
 assert len(index)==33 and len(set(r['sha256'] for r in index))==33
 for r in index:
  f=ROOT/r['file']
  if not f.is_file() and HERE.parent!=W:f=P('orig')/(r['key']+'.gpx')
  assert sha(f)==r['sha256'] and sha(r['evidence'])==r['evidence_sha']
 if HERE.parent==W:
  text=(ROOT/'赛事轨迹索引.md').read_text(encoding='utf-8-sig')
  assert text.count(P('append.txt').read_text(encoding='utf8').strip())==1
 assert len(read('replay11.csv'))==589
 print('OK',len(manifest),'files, 443 reference batches, 33 originals, two prediction locks, engine and previous archive')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-135/assets288.py

同文位置 后期/assets288.py

原文 SHA-256 1f3e0fa3f7dad85d8d85cf79056d76bd6e1be7cc08689839072adfe27d027ad5

~~~~~python
"""Existing, named standard national DEM grids required for boundary-only replay."""
from support287 import *
from geodirect200 import later
from urllib.parse import urlencode,urljoin
import urllib.robotparser as rp
import requests,time
from hashlib import sha256
from io import BytesIO
import re
SUP287='bbd39b15654f40f3a141fcce25b3e9a3a4f47d3ec5f3150723ad7e6fd55f82cf'
SUP126='5381eca0ae47adeb25f9caf7eb5c8b753ee38ee39ef6364942a2d654c82f85bf'
PROD288=dict(JP=('日本','国土地理院','DEM-z14','bin'),US=('美国','USGS','3DEP','tif'),FR=('法国','IGN','RGE-ALTI','bin'),ES=('西班牙','IGN','MDT','tif'))
def request288(src,t):
 i,j=map(int,t.split('_'))
 if src=='JP':
  assert 14200<i<14600 and 6300<j<6600
  return f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{i}/{j}.txt'
 if src=='ES':
  assert i==-416 and j==707
  return '<source-url>
 if src=='FR':
  from rasters214 import url108
  return url108(t)
 assert src=='US' and -2530<=i<=-1650 and 726<=j<=815
 b=','.join(f'{q*512/10800:.11f}'for q in [i,j,i+1,j+1])
 return '<source-url>
def path288(n,fn):
 a=later(n);f=a/fn;assert f.resolve()==f and f.parent==a and re.fullmatch('[-_a-zA-Z0-9]+[.](bin|tif|gpx|json)',fn)
 return f
def queue288():
 assert sha(H/'测绘支持287.csv')==SUP287 and sha(H/'补图126.md')==SUP126
 assert sha(H/'重建判据126.json')=='ba45280b03a5e4687fe296e68fd3d22b6d77794406c15a45157e6903b3688df3'
 r={v['版本ID']:v for v in index87('路线分类',102)}
 names=dict(JP=288,US=289,ES=291,FR=292);alltiles={}
 for row in read(H/'测绘支持287.csv'):
  src=row['src'];role=r[row['version']]['来源类型'];assert role in ['公共步道','赛事原版']
  n=names[src]+int(role=='公共步道');country,org,prod,ext=PROD288[src]
  assert role=='赛事原版' or src in ('US','FR')
  for tag in sorted(set(row['missing'].split(','))-set(row['later'].split(','))):
   prefix={'JP':'DEM-z14_','FR':'rgealti_512_','US':'3DEP_','ES':''}[src]
   u=request288(src,tag);f=path288(n,prefix+tag+'.'+ext)
   assert asset68(dict(路径=f.name,产品=prod,来源=u))==tag
   key=(src,tag)
   if key in alltiles:
    assert alltiles[key]['batch']==n
   else:alltiles[key]=dict(batch=n,src=src,tag=tag,url=u,file=f.name)
 assert len(alltiles)==17
 return list(alltiles.values())
def validate288(r,b):
 t=r['tag'];src=r['src']
 if src in ['US','JP']:return S.parse(S.J if src=='JP'else S.U,t,b)
 if src=='FR':
  from rasters214 import validate108
  validate108(b);return np.frombuffer(b,'<f4').reshape(512,512)
 with S.Image.open(BytesIO(b))as im:
  assert im.format=='TIFF' and im.mode=='F' and 200<min(im.size)<=max(im.size)<1600
  a=np.array(im);assert np.isfinite(a).all()and -200<np.max(a)<4500
  return a
def fetch288(src,name):
 q=[v for v in queue288()if v['src']==src and not path288(v['batch'],v['file']).exists()]
 assert re.fullmatch('[a-z0-9]+',name)
 log=H/f'扩边下载288_{src}_{name}.jsonl';assert log.resolve().parent==H and not log.exists()
 print('tiles',src,len(q),flush=True)
 if not q:return
 url=urljoin(q[0]['url'],'/robots.txt');ses=requests.Session();ses.auth=lambda x:x
 with ses.get(url,allow_redirects=False,timeout=(15,60))as resp:
  print(src,'rules',resp.status_code,flush=True)
  if resp.status_code not in (200,404):return
  bot=rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.status_code==200 and '<html'not in resp.text.lower()else [])
 assert all(bot.can_fetch('*',v['url']) and urljoin(v['url'],'/robots.txt')==url for v in q)
 for v in q:
  time.sleep(max(8.,bot.crawl_delay('*')or 0.))
  dst=path288(v['batch'],v['file']);status=0;rec=dict(v);t=time.monotonic()
  try:
   with ses.get(v['url'],timeout=(15,70),allow_redirects=False,stream=True)as w:
    status=w.status_code
    if status!=200:raise ValueError('status')
    b=w.raw.read(9000001,decode_content=True);assert len(b)<=9000000
   validate288(v,b);dst.parent.mkdir(exist_ok=True);assert not dst.parent.is_junction()and dst.resolve()==dst
   with dst.open('xb')as f:f.write(b)
   assert sha(dst)==sha256(b).hexdigest()
   rec.update(sha=sha(dst),bytes=len(b))
  except Exception as err:rec.update(error=type(err).__name__)
  rec.update(status=status,seconds=round(time.monotonic()-t,2))
  with log.open('a',encoding='utf8')as h:h.write(json.dumps(rec,ensure_ascii=False)+'\n')
  print(src,v['tag'],status,rec.get('bytes',rec.get('error')),flush=True)
  if status in (401,403,429)or rec.get('error')in ('AssertionError','FileExistsError'):break
if __name__=='__main__':
 if len(sys.argv)>1:fetch288(sys.argv[1],sys.argv[2])
 else:print(Counter(v['batch']for v in queue288()))
~~~~~

## 早期/采集接续-135/austria108.py

同文位置 后期/austria108.py

原文 SHA-256 ff92d3254602425b28fb92cdad7a43ffffbf55a4559a1909f71ed40622cf41e1

~~~~~python
"""BEV matched validation. Use only associated, byte-verified parts of the registered public terrain COG."""
from receiptbev108 import *
from geo58 import measures,axes
from common87 import direction,dist3
from grade90 import diagnostic,details90
from contextlib import ExitStack
T108=['base','L4231','A4231','L4321','A4321','L4379','A4379']
def assess108(slot,h):
 valid107();meta=cases107(N107)
 path=H/f'奥地利回查108_{slot}.json';assert sha(path)==h
 r=load(path);assert r['model']==A107 and r['script']==sha(H/'receiptbev108.py')
 f=H/f'奥地利交接107_{slot}.json';assert sha(f)==r['prior']
 plan=sealed247();tables=index247()
 lines={r['key']:r for r in plan['lines']}
 parts={(a['sheet'],a['lo'],a['hi']):a for a in plan['parts']}
 by={d['sheet']:d for d in tables.values()}
 needed={};archive={}
 for name,a in r['docs'].items():
  q=a['header'];assert q['path']==name
  t=by[q['sheet']];g=S.locate(a['path'])
  assert sha(g)==a['sha']==q['sha'] and g.stat().st_size==q['hi']-q['lo']+1
  assert all(q[k]==t[k]for k in ['origin','etag','file_id','size','sheet'])
  if q['lo'] in (0,16384):assert q in t['parts']
  else:
   item=parts[q['sheet'],q['lo'],q['hi']]
   assert len(list(boundaries247(g.read_bytes(),item,t)))==len(item['ids'])
   for z in item['ids']:needed[q['sheet'],z]=item,q
  archive[name]=g
 positions={k:(p,km,xy)for k,v,o,p,km,xy in lines247()}
 def lookup(rec):return archive[rec['path']]
 rows=[];public=[];validation=[];cache={}
 with ExitStack()as st:
  files={lab:st.enter_context(np.load(H/(lab+'奥地利剖面107.npz'),allow_pickle=False))for lab in ('JAXA','NASA')}
  for sel in r['items']:
   k=sel['key'];info=lines[k];note=meta[k]
   p,km,xy=positions[k]
   assert info['sha']==sel['sha']and info['version']==sel['version']==note['version']and not note['reason']
   raw,u,idx=interp107(xy,tables,needed,lookup)
   rev,uu,idx2=interp107(xy[::-1],tables,needed,lookup)
   assert u==uu==set(sel['files'])and idx==idx2==info['parts']
   assert np.isfinite(raw).all()and np.max(abs(raw-rev[::-1]))<1.e-6
   ground=lib.ref(raw,80);assert max(abs(ground-lib.ref(rev,80)[::-1]))<1.e-6
   assert abs(km*1000-(len(p)-1)*10)<=10.0001
   level=lib.classify(km,ground);gt=direction(ground);b=lib.blocks(ground,50)
   seg,=lib.single.segments(S.locate(info['raw']));axis=axes(seg,km);s2,w2,s3,w3=measures(axis,ground)
   assert abs(1000*s3-dist3(ground,km))<1.e-5 and w3>=w2 and s3>=s2
   vals=sel['values'];cache['raw_'+k]=raw;cache['z_'+k]=ground;cache['p_'+k]=p
   note0=dict(key=k,version=sel['version'],group=sel['group'],org=sel['org'],race=sel['race'],year=sel['year'],year_basis=sel['basis'],source_year=sel['association'],url=sel['url'],announcement=' | '.join(sel['press']),level=level,stations=len(p),tiles=len(u),rawmin=min(raw),rawmax=max(raw),up=gt[0],down=gt[1],sphere2=s2,wgs2=w2,sphere3=s3,wgs3=w3,declared_km=vals.get('km',''),declared_up=vals.get('up',''),declared_down=vals.get('down',''))
   validation.append(note0)
   def declare(lab,name,up,down,a,c):
    t=dict(key=k,version=sel['version'],year=sel['year'],source_year=sel['association'],group=sel['group'],dem=lab,method=name,up=up,down=down,sphere2=s2,wgs2=w2,sphere3=a,wgs3=c,km_notice=vals.get('km',''),up_notice=vals.get('up',''),down_notice=vals.get('down',''))
    for tag,x in [('sphere2',s2),('wgs2',w2),('sphere3',a),('wgs3',c)]:
     ref=s3 if tag.startswith('sphere')else w3
     t[tag+'_DTM_m']=(x-ref)*1000.
     t[tag+'_notice_m']=(x-vals['km'])*1000. if 'km'in vals else ''
    for tag,x in [('up',up),('down',down)]:t[tag+'_notice_m']=x-vals[tag]if tag in vals else ''
    public.append(t)
   declare('BEV','ground',*gt,s3,w3)
   for lab,ff in files.items():
    q=dict(r=dict(key=k,group=sel['group'],source='AT',level=level,km=km),km=km,z=ground,truth=b,y=ff['base_'+k])
    for tag in T108:
     z=ff[tag+'_'+k];assert len(z)*2-1==len(ground)
     sc=diagnostic(q,z,tag,'AT',int(note['fold']))
     ast,bst,ds,dw=measures(axis,z);p0=direction(z)
     assert abs(sc['pred3_km']-ds)<1.e-6 and abs(s2-ast)+abs(w2-bst)<1.e-8 and dw>=w2
     assert abs(sc['meter']-max(abs(p0-gt)))<1.e-6
     rows.append(dict(**sc,**details90(z,q),version=sel['version'],dem=lab,wgs2=w2,wgs3=dw,wgs3_ground=w3))
     declare(lab,tag,*p0,ds,dw)
   print(k,level,round(km,3),*[round(v,1)for v in gt],flush=True)
 assert len(validation)*14==len(rows)and len(validation)*15==len(public)
 names=[]
 for stem,vals in [('奥地利逐线',rows),('奥地利公告',public),('奥地利测绘',validation)]:
  name=stem+'108_'+slot+'.csv';save(name,vals);names.append(name)
 name='奥地利地面108_'+slot+'.npz';np.savez(H/name,**cache);names.append(name)
 f=H/f'奥地利评分108_{slot}.json'
 doc=dict(earlier=h,code=sha(H/'austria108.py'),model=A107,available=len(validation),files={k:sha(H/k)for k in names})
 if not f.exists():write(f.name,doc)
 assert load(f)==doc
 print(slot,len(rows),len(public),sha(f))
if __name__=='__main__':assess108(*sys.argv[1:])
~~~~~

## 早期/采集接续-135/austria244.py

同文位置 后期/austria244.py

原文 SHA-256 a79e4e3001919fa8df80b930543baf006adffcb8c74748831a407c531704f747

~~~~~python
"""Full product licensing and fixed GeoTIFF catalogue, no local route information."""
from catalog243 import *
META243=243
def origin244(n,item):
 k=load(H/f'开放图层{n}.json')[item];v=later(n)/item
 assert k['status']==200 and sha(v)==k['sha'] and k['size']==v.stat().st_size
 return etree.fromstring(v.read_bytes(),etree.XMLParser(no_network=True,resolve_entities=False))
def request244(start=1):
 base=load(H/'开放图层243.json')['elev.xml']['url']
 from urllib.parse import parse_qsl
 u,op=csw243('GetRecords');assert base.startswith(u)
 req=dict(parse_qsl(urlsplit(base).query));assert req['constraint']=="AnyText LIKE '%DTM%'"
 req.update(startPosition=start,maxRecords=100,constraint="Title LIKE 'ALS DTM %'")
 return u+urlencode(req)
if __name__=='__main__':
 resp=origin244(243,'elev.xml').find('{*}SearchResults')
 row=next(a for a in resp if a.findtext('{*}title','').startswith('ALS DTM '))
 meta,=[f.text for f in row.findall('{*}URI')if 'request=GetRecordById'in f.text]
 cap,_=csw243('GetRecordById')
 info=cap+urlencode(dict(service='CSW',request='GetRecordById',version='2.0.2',outputSchema='http://www.isotc211.org/2005/gmd',ElementSetName='full',id=row.findtext('{*}identifier')))
 metadata242(244,{'product.xml':meta,'sheet.xml':info,'sheets.xml':request244()})
~~~~~

## 早期/采集接续-135/austria245.py

同文位置 后期/austria245.py

原文 SHA-256 763d2e3a4fecd3fb32bc91e602553ab3567e7b739408def00951db0048bdbb6f

~~~~~python
"""Official CC BY 4.0 Austrian BEV ALS DTM edition and recognized open links."""
from austria244 import *
from urllib.parse import parse_qsl
import re
def permit245():
 for n in ('product.xml','sheet.xml'):
  root=origin244(244,n)
  p=[' '.join(''.join(g.itertext()).split())for g in root.iter()if g.tag.endswith('}otherConstraints')]
  assert 'Für dieses Produkt gilt die Standardlizenz CC-BY-4.0' in p and 'Der öffentliche Zugang zu diesem Produkt unterliegt keinen Einschränkungen.'in p
def url245(start):
 permit245()
 url=request244();a=url.split('?')[0];q=dict(parse_qsl(urlsplit(url).query))
 q.update(startPosition=start,maxRecords=180,constraint="Title LIKE 'ALS DTM %15.09.2025'")
 return a+'?'+urlencode(q)
def tables245():
 permit245();rows={}
 for n in [245,246]:
  if not (H/f'开放图层{n}.json').exists():break
  table=origin244(n,'year.xml').find('{*}SearchResults')
  assert int(table.get('numberOfRecordsReturned'))==len(table)
  for a in table:
   title=a.findtext('{*}title')
   if title.startswith('Serie ')or not title.endswith('15.09.2025'):continue
   m=re.fullmatch('ALS DTM (CRS3035RES50000mN([0-9]{7})E([0-9]{7})) Höhenraster 1m Stichtag 15[.]09[.]2025',title)
   assert m,title
   url,=[v.text for v in a.findall('{*}URI')if v.text and v.text.endswith('.tif')]
   assert url=='https://data.bev.gv.at/download/ALS/DTM/20250915/ALS_DTM_'+m[1]+'.tif'
   tag=(int(m[3]),int(m[2]));assert tag not in rows
   rows[tag]=dict(url=url,title=title,identifier=a.findtext('{*}identifier'),name=m[1])
 return rows
if __name__=='__main__':
 n=245 if len(sys.argv)==1 else int(sys.argv[1]);assert n in (245,246)
 start=1 if n==245 else int(origin244(245,'year.xml').find('{*}SearchResults').get('nextRecord'))
 assert n==245 or start>1
 metadata242(n,{'year.xml':url245(start)})
 print(origin244(n,'year.xml').find('{*}SearchResults').attrib,len(tables245()))
~~~~~

## 早期/采集接续-135/austria247.py

同文位置 后期/austria247.py

原文 SHA-256 150b3b6a07de14e4a2880e5326f1b58917b7f4f5f716cbbd02a97264daae3734

~~~~~python
"""Read-only public COG transport. Preserve exact HTTP byte ranges and provenance, no per-point API."""
from austria245 import *
from hashlib import sha256
import json,os
from common87 import index87,S,lib,np
try:import pyproj
except ImportError:
 base=H.parent/'terrain-china/deps';assert base.is_dir()and base.resolve()==base
 sys.path.insert(0,str(base));import pyproj
assert pyproj.__version__=='3.8.0' and pyproj.proj_version_str=='9.8.1'
pyproj.network.set_network_enabled(False)
PROJ=pyproj.Transformer.from_crs(4326,3035,always_xy=True,allow_ballpark=False)
assert PROJ.accuracy==1.
ROOT=later(247)
def lines247():
 a={v['版本ID']:v for v in index87('路线来源',77)}
 for r in index87('路线分类',77):
  if r['国家或地区']!='奥地利'or r['来源类型']!='赛事原版':continue
  raw=S.locate(r['目标路径']);source=a[r['版本ID']];key=source['来源编号']
  assert sha(raw)==r['SHA256']==source['路线摘要']and r['路线ID']==source['路线ID']
  assert r['运动类型']=='越野跑'and re.fullmatch('[a-z0-9_-]+',key)
  p,km=lib.points(raw);assert np.isfinite(p).all()and len(p)>5 and (p[:,0]>=8.).all()and (p[:,1]>=45).all()
  xy=np.column_stack(PROJ.transform(*p.T,errcheck=True))
  yield key,r,source,p,km,xy
def stock247():
 tiles=tables245();required=set();keys=[]
 for key,r,source,p,km,xy in lines247():
  keys.append(key);required.update(map(tuple,(np.floor(xy/50000)*50000).astype(int).tolist()))
 assert len(required)==9 and len(keys)==16 and required<=set(tiles)
 return {tiles[t]['name']:tiles[t] for t in sorted(required)}
class Client247:
 def __init__(self,tag):
  assert re.fullmatch('[a-z0-9_]+',tag)
  self.log=H/f'奥地利响应247_{tag}.jsonl';assert not self.log.exists()and self.log.resolve().parent==H
  self.docs=stock247()
  self.http=requests.Session();self.http.auth=lambda x:x
  self.http.headers.update({'Accept-Encoding':'identity'})
  with self.http.get('https://data.bev.gv.at/robots.txt',allow_redirects=False,timeout=(15,40))as res:
   assert res.status_code in (200,404)
   bot=rp.RobotFileParser();bot.parse(res.text.splitlines()if res.status_code==200 else [])
  assert all(bot.can_fetch('*',v['url'])for v in self.docs.values())
  self.delay=max(3,bot.crawl_delay('*')or 0)
  self.last=time.monotonic();self.stopped=False
  ROOT.mkdir(exist_ok=True);assert not ROOT.is_junction()
 def fetch(self,name,lo,hi,prior=''):
  assert not self.stopped and 0<=lo<=hi and hi-lo<4096*1024
  dest=file(ROOT,f'{name}_{lo}_{hi}.bin');assert not dest.exists()
  url=self.docs[name]['url']
  row=dict(origin=url,sheet=name,lo=lo,hi=hi,path=dest.name,file_id=self.docs[name]['identifier'])
  time.sleep(max(0,self.delay+self.last-time.monotonic()));self.last=time.monotonic()
  try:
   headers={'Range':f'bytes={lo}-{hi}'}
   if prior:headers['If-Range']=prior
   with self.http.get(url,headers=headers,timeout=(15,60),allow_redirects=False,stream=True)as r:
    row.update(status=r.status_code,etag=r.headers.get('ETag'),modified=r.headers.get('Last-Modified'),content=r.headers.get('Content-Range'))
    if r.status_code in (401,403,429):self.stopped=True
    if r.status_code!=206:raise ValueError('no range '+str(r.status_code))
    assert r.headers.get('Content-Encoding','identity').lower()=='identity'
    mat=re.fullmatch(f'bytes {lo}-{hi}/([0-9]+)',row['content']or '')
    if not mat:raise ValueError('wrong bytes')
    row['size']=int(mat[1]);assert row['size']>hi
    if prior:assert prior in (row['etag'],row['modified'])
    data=r.raw.read(hi-lo+2,decode_content=False)
   assert len(data)==hi-lo+1
   if lo==0:assert data[:4]in (b'II*\x00',b'II+\x00',b'MM\x00*',b'MM\x00+')
   with dest.open('xb')as w:w.write(data)
   row['sha']=sha(dest);assert row['sha']==sha256(data).hexdigest()
  except Exception as e:
   row['error']=type(e).__name__+(' '+str(e)[:25]if type(e)==ValueError else '')
  row['time']=round(time.monotonic()-self.last,2)
  with self.log.open('a',encoding='utf8')as w:w.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(name,lo,hi,row.get('error','ok'),row.get('size',''),row['time'],flush=True)
  return row
if __name__=='__main__':
 c=Client247('header1')
 names=sorted(c.docs,key=lambda k:('N2700000E4500000'not in k,k))
 for i,name in enumerate(names):
  a=c.fetch(name,0,16383)
  if c.stopped or ('error'in a and i==0):break
~~~~~

## 早期/采集接续-135/batch214.py

同文位置 后期/batch214.py

原文 SHA-256 2d3ebcbd850e11878bd9fe2648eaeaa7f3517da7837754530cf27ba63c9a0d91

~~~~~python
"""Public source expansion. Select only from verified, bounded, existing shortline catalogs."""
from fetch40 import *
from geodirect200 import later
from concurrent.futures import ThreadPoolExecutor
from windows68 import exclusion68
from unicodedata import normalize
PREFIX={44:'',75:'AHP',28:'CEV',76:'ECR',38:'PYM',102:'SBU',36:'HSA'}
def doc214(n):
 a=load(H/f'候选{n}.json');g=T/a['folder']
 assert g.resolve()==g and g.parent==T
 for k,v in a['doc'].items():assert sha(file(g,k))==v['sha']
 raw=load(file(g,'index.json'));values=raw['results']
 assert raw['count']==len(values) or (n==44 and len(values)==1000 and raw['count']==1278)
 host=urlsplit(a['doc']['index.json']['url']).hostname
 labels={str(v['id']):v['name']['fr']for v in load(file(g,'practice.json'))['results']}
 assert all(a['sports'][k]==('越野跑' if 'trail'in labels[k].lower() else '徒步') for k in a['sports'])
 return a,{v['id']:v for v in values},host
def verify214(n,r,table,host,meta):
 v=table[r['id']];u=r['link']
 assert v['gpx']==u and v['practice']==r['sport'] and str(v['practice'])in meta['sports']
 assert v['name']['fr'].strip()==r['title'] and v['departure_geom']==r['point']and v['length_2d']==r['length']
 assert r['key']==PREFIX[n]+str(v['id']) and 2030<=r['length']<10000 and not exclusion68(np.asarray([r['point']])).any()
 assert re.fullmatch('https://'+re.escape(host)+'/api/(fr|en)/treks/'+str(v['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
def plan214():
 src=lib.lib.lastindex('路线来源')
 seen={v['来源编号']for v in src};urls={v.get('下载地址')for v in src}
 old=[]
 for f in sorted(H.glob('候选*.json')):
  a=load(f)
  if not isinstance(a,dict):continue
  for v in a.get('routes',[]):
   if not isinstance(v,dict):continue
   seen.add(v.get('key'));urls.add(v.get('link'))
   if v.get('point'):old.append(v['point'])
 waves=defaultdict(list);ready={};origin={}
 for n in PREFIX:
  a,table,host=doc214(n);origin[n]=a
  for r in load(H/f'起点筛查133_{n}.json'):
   if r['key']in seen or r['link']in urls or r['length']>=10000:continue
   verify214(n,r,table,host,a)
   cell=tuple(np.floor(np.asarray(r['point'])*10).astype(int))
   woods=bool(re.search(r'\b(bois|forêt|forêts|forestier|forestière|arboretum|sylve|mélèzes|sapinière|chênes|hêtres|sous.bo[iî]s)\b',r['title'],re.I))
   water=bool(re.search(r'\b(lac|étang|canal|eau|marais|rivière|rives?|plaine|berges?|fluvial|réserve|village|découverte|promenade|parc|lacs|étangs|arbres)\b',r['title'],re.I))
   waves[cell].append((n,dict(r,wood_title=woods,flat_title=water)))
   ready[n]=ready.get(n,0)+1
 picks=defaultdict(list);new=[];titles=set();targets=set();filenames=set()
 for rep in range(5):
  for cell in sorted(waves):
   opts=[]
   for n,r in waves[cell]:
    title=(n,normalize('NFC',r['title']).casefold())
    if r['key']in targets or title in titles or (n,r['link'].split('/')[-1])in filenames:continue
    def gap(xs):return np.linalg.norm((np.asarray(xs)-r['point'])*[80.,111.],axis=1).min() if xs else 99.
    dist=gap(new)
    if dist<.35:continue
    metric=12*r['empty']+min(7,r['distance']/800)+min(9,gap(old))+min(7,dist)+3*(r['length']<5000)+3*r['wood_title']+2*r['flat_title']+4*(origin[n]['sports'][str(r['sport'])]=='越野跑')
    opts.append((metric,r['key'],n,r,title))
   if not opts:continue
   _,key,n,r,title=max(opts);new.append(r['point']);titles.add(title);targets.add(key);filenames.add((n,r['link'].split('/')[-1]))
   picks[n].append(dict(r,wave=rep+1))
 print('pool',ready,'cells',len(waves),'selected',len(new),'empty',sum(v['empty']for q in picks.values()for v in q),'sub5',sum(v['length']<5000 for q in picks.values()for v in q))
 blocks=[];q=214
 for i in range(0,max(map(len,picks.values())),20):
  for n,rows in sorted(picks.items(),key=lambda p:-len(p[1])):
   seg=rows[i:i+20]
   if not seg:continue
   assert not later(q).exists()and not(H/f'候选{q}.json').exists()
   write(f'候选{q}.json',dict(origin[n],routes=seg,provider214=n))
   blocks.append(dict(lot=q,src=n,sha=sha(H/f'候选{q}.json'),qty=len(seg)))
   q+=1
 assert not(H/'锁定补采214.json').exists()
 write('锁定补采214.json',dict(lots=blocks,method=sha(H/'扩样登记214.md'),script=sha(H/'batch214.py'),seen=len(src)))
 print([(v['lot'],v['src'],v['qty'])for v in blocks]);print(sha(H/'锁定补采214.json'))
def meta214(m,key):
 f=H/'锁定补采214.json';assert sha(f)==key
 a=load(f);assert sha(H/'batch214.py')==a['script']and sha(H/'扩样登记214.md')==a['method']
 task,=[v for v in a['lots']if v['lot']==m]
 assert sha(H/f'候选{m}.json')==task['sha']
 return load(H/f'候选{m}.json')
def worker214(args):
 n,nums,lock=args
 a,table,host=doc214(n)
 for m in nums:
  b=meta214(m,lock)
  assert b['provider214']==n and b['doc']==a['doc']and b['sports']==a['sports']and b['agency']==a['agency']
  for v in b['routes']:verify214(n,v,table,host,a)
  pairs={r['link']:r['link'].split('/')[-1] for r in b['routes']}
  assert len(pairs)==len(set(pairs.values()))==len(b['routes'])and len(pairs)<=20
  g=later(m)
  if not receive214(g,pairs,delay=3.):print('halt host',host);return
  print(m,n,'received',len(list(g.glob('*.gpx'))),len(pairs),flush=True)
  time.sleep(3)
def receive214(g,entries,delay=1.6):
 assert 0<len(entries)<=20 and all(urlsplit(u).scheme=='https' for u in entries)
 g.mkdir(exist_ok=True)
 sessions={};stopped=set();last={}
 for u,n in entries.items():
  dest=file(g,n);h=urlsplit(u).netloc
  if h in stopped or dest.exists():continue
  for attempt in range(2):
   try:
    if h not in sessions:
     s=requests.Session();s.auth=lambda x:x
     res=s.get('https://'+h+'/robots.txt',timeout=(8,17),allow_redirects=False)
     if res.status_code not in (200,404):print(h,res.status_code);stopped.add(h);break
     bot=rp.RobotFileParser();bot.parse(res.text.splitlines() if res.ok and '<html' not in res.text.lower() else [])
     sessions[h]=(s,bot);last[h]=time.monotonic()
    s,bot=sessions[h]
    if not bot.can_fetch('*',u):print('robots',h,n);break
    time.sleep(max(0,last[h]+max(delay,bot.crawl_delay('*') or 0)-time.monotonic()))
    with s.get(u,timeout=(10,32),stream=True,allow_redirects=False) as res:
     last[h]=time.monotonic()
     if res.status_code in [401,403,429]:stopped.add(h)
     if res.status_code!=200:print(n,res.status_code,h);break
     b=res.raw.read(12000001,decode_content=True);assert len(b)<=12000000
     if n.endswith('.gpx'):assert b'<gpx' in b[:2000] and b'<!DOCTYPE' not in b.upper()
     if n.endswith('.json'):assert isinstance(json.loads(b),dict)
    with dest.open('xb') as f:f.write(b)
    break
   except Exception as e:
    print(n,type(e).__name__,flush=True)
    if attempt==0:time.sleep(3)
 return not stopped
if __name__=='__main__':
 if sys.argv[1]=='plan':plan214()
 elif sys.argv[1]=='get':
  lock=sys.argv[2];f=H/'锁定补采214.json';assert sha(f)==lock
  groups=defaultdict(list)
  for v in load(f)['lots']:groups[v['src']].append(v['lot'])
  assert len({doc214(n)[2]for n in groups})==len(groups)
  with ThreadPoolExecutor(3)as pool:list(pool.map(worker214,[(n,q,lock)for n,q in groups.items()]))
~~~~~

## 早期/采集接续-135/canada275.py

同文位置 后期/canada275.py

原文 SHA-256 2aee6b140c39e91eb0134307d32d82127701126152ee67ca6cf35389c6624932

~~~~~python
from follow258 import *
if __name__=='__main__':
 follow258(275,{'calendar':(258,'fat','/about/race-weekend.html'),'nrcan':'https://natural-resources.canada.ca/maps-tools-publications/maps/elevation-data','lidar':'https://www2.gov.bc.ca/gov/content/data/geographic-data-services/lidarbc','open':'https://open.canada.ca/data/en/dataset/<id>','hr':'https://geo.ca/imagery/elevation/'})
 follow258(276,{'raceguide':(258,'fat','/about/race-guide.html'),'hrdem':'https://datacube.services.geo.ca/','api':'https://api.weather.gc.ca/'})
~~~~~

## 早期/采集接续-135/canada278.py

同文位置 后期/canada278.py

原文 SHA-256 19c36124f8759cfd8a2ba79b6358643bdd1de981f706a60efcabe5b181848cad

~~~~~python
from follow258 import *
if __name__=='__main__':
 src=web.load(web.H/'供给查询275.json')['open'];file=later(275)/src['file'];assert web.sha(file)==src['sha']
 paths=[urljoin(src['url'],u)for u in web.html.fromstring(file.read_bytes()).xpath('//a/@href')]
 def get(k):
  url,=set(p for p in paths if p.endswith(k));return url
 follow258(278,{'terms':get('/open-government-licence-canada'),'dtm':get('/dtm_mnt/')})
 follow258(279,{'metadata':get('HRDEM_Metadata_Model.html')})
~~~~~

## 早期/采集接续-135/canada281.py

同文位置 后期/canada281.py

原文 SHA-256 9c0ed3c4d61a0c7127d1943fd8bb3ca6178501a75b585b731017b37f32a11e64

~~~~~python
from follow258 import *
if __name__=='__main__':follow258(281,{'dtm1':(278,'dtm','1m/')})
~~~~~

## 早期/采集接续-135/canada282.py

同文位置 后期/canada282.py

原文 SHA-256 73afd9f97e4104a170df998643c70e71e3553f642e1b043da058348a685e3a02

~~~~~python
from follow258 import *
if __name__=='__main__':follow258(282,{'bcdtm':(281,'dtm1','BC/')})
~~~~~

## 早期/采集接续-135/canada283.py

同文位置 后期/canada283.py

原文 SHA-256 f251edfeea932ab337d59b0165904f4fca246ec98d0436b86521d95ed2f64787

~~~~~python
"""Public HRDEM-LiDAR survey metadata for two integer-degree cells. Ground DTM only."""
from follow258 import *
from nz264 import sha256
import json,re
from urllib.parse import urlencode
def rules283():
 x=web.load(web.H/'供给查询275.json')['open'];f=later(275)/x['file'];assert f.resolve()==f and web.sha(f)==x['sha']
 v=web.html.fromstring(f.read_bytes())
 urls=[urljoin(x['url'],s)for s in v.xpath('//a/@href')]
 url,=set(s for s in urls if s.endswith('/stac/api/search?collections=hrdem-lidar'))
 assert url=='<source-url>
 lic=web.load(web.H/'供给查询278.json')['terms'];g=later(278)/lic['file'];assert g.resolve()==g and web.sha(g)==lic['sha']and lic['url']in urls
 text=' '.join(web.html.fromstring(g.read_bytes()).text_content().split())
 assert 'Copy, modify, publish, translate, adapt, distribute or otherwise use the Information'in text
 return url
def search283():
 url=rules283()+'&'+urlencode([('bbox','-122,49,-120,50'),('limit',200)])
 with web.requests.Session()as s:
  s.auth=lambda x:x
  with s.get('https://datacube.services.geo.ca/robots.txt',allow_redirects=False,timeout=(15,50))as f:
   print('rules',f.status_code,flush=True)
   if f.status_code not in [200,404]:return
   bot=web.rp.RobotFileParser();bot.parse(f.text.splitlines()if f.status_code==200 else [])
   if not bot.can_fetch('*',url):print('restricted');return
  web.time.sleep(max(3,bot.crawl_delay('*')or 0))
  with s.get(url,stream=True,timeout=(15,60),allow_redirects=False)as r:
   print('search',r.status_code,r.headers.get('Content-Type'),flush=True)
   if r.status_code!=200:return
   raw=r.raw.read(12000001,decode_content=True);assert 10<len(raw)<=12000000
  x=json.loads(raw);assert x['type']=='FeatureCollection'and all(v['collection']=='hrdem-lidar'for v in x['features'])
  root=later(283);root.mkdir(exist_ok=True);out=web.file(root,'hrdem.json')
  if not out.exists():
   with out.open('xb')as w:w.write(raw)
  assert web.sha(out)==sha256(raw).hexdigest()
  doc=dict(url=url,file=out.name,sha=web.sha(out),count=len(x['features']),more=any(s['rel']=='next'for s in x['links']))
  web.write('加拿大图幅283.json',doc);print(doc)
  print([(v['id'],list(v['assets']))for v in x['features'][:3]])
if __name__=='__main__':search283()
~~~~~

## 早期/采集接续-135/canada285.py

同文位置 后期/canada285.py

原文 SHA-256 bd3c62b24eac8e1df0b96515c297ea226103eb420af11a7f09e56b6ed58815e6

~~~~~python
"""Check the real vector footprint before fetching any Canadian elevation tile."""
from coverage284 import *
from canada283 import rules283
def source285():
 rules283()
 assert sha(H/'加拿大图幅预查284.csv')=='a2db9e40bf483efd006cc4fb42803916eb04ae582cd4c06634d63497bfd71ca3'
 names={r['name'] for r in read(H/'加拿大图幅预查284.csv')if int(r['candidate'])}
 assert names=={'BC-Riverine_Floodplain_UTM10_2019-1m'}
 raw=file(later(283),'hrdem.json');assert sha(raw)==C283
 q,=[r for r in load(raw)['features']if r['id']in names]
 obj=q['assets']['coverage'];url=obj['href'];assert obj['type']=='application/geopackage+sqlite3'
 assert url=='https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-lidar/'+q['id']+'-coverage.gpkg'
 s=web.requests.Session();s.auth=lambda x:x
 with s.get(urljoin(url,'/robots.txt'),allow_redirects=False,timeout=(15,50))as r:
  print('rules',r.status_code,flush=True)
  if r.status_code not in (200,404):return
  bot=web.rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
  if not bot.can_fetch('*',url):print('restricted');return
 web.time.sleep(max(3,bot.crawl_delay('*')or 0))
 with s.get(url,stream=True,timeout=(18,90),allow_redirects=False)as r:
  print('metadata',r.status_code,r.headers.get('Content-Length'),flush=True)
  if r.status_code!=200:return
  b=r.raw.read(25000001,decode_content=True)
  assert len(b)<=25000000 and b.startswith(b'SQLite format 3\x00')
 root=later(285);root.mkdir(exist_ok=True);dst=root/url.split('/')[-1];assert dst.resolve()==dst and dst.parent==root
 if not dst.exists():
  with dst.open('xb')as out:out.write(b)
 assert sha(dst)==sha256(b).hexdigest()
 doc=dict(url=url,slug=q['id'],sha=sha(dst),file=dst.name,n=len(b))
 web.write('加拿大精细范围285.json',doc)
 print(doc['n'],doc['sha'])
if __name__=='__main__':source285()
~~~~~

## 早期/采集接续-135/catalog145.py

同文位置 后期/catalog145.py

原文 SHA-256 73819b290c1a50a013abde8391ec65a34f8489099c16b4cc97496b071c55f27d

~~~~~python
"""Use only the documented list and show actions. No user data leaves the workstation."""
from public125 import *
EP='https://data.gov.hk/en-data/api/3/action/'
def catalog145():
 spec=load(H/'公共开放依据144.json');f=file(input125(144),'gov0.html')
 assert sha(f)==spec[f.name]['sha']=='51952736683e0b117976f7e26f3e2a0ed8d708d303acd266bba5fff9bc10be69'
 assert sha(file(input125(144),'gov1.html'))==spec['gov1.html']['sha']=='c901a8f56c42a4cbcb2502c10d3623309529500e38f5d6c247aab68c6149dde0'
 assert EP+'package_list'in f.read_text('utf8')and 'package_show'in f.read_text('utf8')
 g=input125(145);f=file(g,'packages.json')
 if not f.exists():download(g,{EP+'package_list':f.name},delay=4.)
 if not f.exists():return
 d=load(f);assert d['success']and isinstance(d['result'],list)
 selected=[x for x in d['result'] if re.search('hiking|hike|trail|leisure-path|tree-walk|walking-route',x,re.I)]
 print(len(d['result']),len(selected),selected[:18],flush=True)
 if len(sys.argv)<2:return
 assert len(sys.argv)<=18 and len(set(sys.argv[1:]))==len(sys.argv)-1
 assert all(re.fullmatch('[a-z0-9_-]+',x)and x in d['result']for x in sys.argv[1:])
 pairs={EP+'package_show?id='+x:x+'.json'for x in sys.argv[1:]}
 download(g,pairs,delay=4.);out={}
 for u,name in pairs.items():
  a=file(g,name)
  if not a.exists():continue
  r=load(a);assert r['success']
  v=r['result'];assert v['name']+'.json'==name
  print(v['name'],str(v['title'])[:70],Counter(x.get('format')for x in v['resources']),flush=True)
  out[name]=dict(url=u,sha=sha(a),licenses=[v.get('license_title'),v.get('license_url')],agency=v.get('organization',{}).get('title'))
 write('政府步道许可145.json',dict(guide=sha(H/'公共开放依据144.json'),items=out,index=sha(f)))
if __name__=='__main__':catalog145()
~~~~~

## 早期/采集接续-135/catalog243.py

同文位置 后期/catalog243.py

原文 SHA-256 773ac4e7b165869cf840ea2aa20c06f246cab8eba7b67c0437b69b2a77829814

~~~~~python
"""Public BEV OGC metadata lookup, public DTM dataset only."""
from dem242 import *
from urllib.parse import urlencode
def csw243(kind):
 meta=load(H/'开放图层242.json')['catalog.xml']
 f=later(242)/'catalog.xml';assert sha(f)==meta['sha']
 cap=etree.fromstring(f.read_bytes(),etree.XMLParser(no_network=True,resolve_entities=False))
 op,=[x for x in cap.iter()if x.tag.endswith('}Operation')and x.get('name')==kind]
 endpoint=op.xpath('.//*[local-name()="Get"]/@*')[0]
 assert endpoint=='https://data.bev.gv.at/geonetwork/srv/ger/csw'
 return endpoint+'?',op
if __name__=='__main__':
 url,op=csw243('GetRecords')
 assert 'CQL_TEXT'in op.itertext()
 req=dict(service='CSW',request='GetRecords',version='2.0.2',typeNames='csw:Record',elementSetName='full',resultType='results',maxRecords=60,outputSchema='http://www.opengis.net/cat/csw/2.0.2',constraintLanguage='CQL_TEXT',constraint_language_version='1.1.0',constraint="AnyText LIKE '%DTM%'")
 metadata242(243,{'elev.xml':url+urlencode(req)})
~~~~~

## 早期/采集接续-135/chunks247.py

同文位置 后期/chunks247.py

原文 SHA-256 f22e46efe22dbd59f0fd91833787f5f00387dd062748d580c96fdf9f2eaedd1d

~~~~~python
"""Fetch only registered raw full-resolution COG internal block ranges. No processing in route library."""
from station247 import *
FREE107='654a83f4321b8fddb7c0cd457ca45dacd3c177504a011046b344a9b3e888f860'
def sealed247():
 f=H/'奥地利分块107.json';assert sha(f)==FREE107
 a=load(f)
 for k,v in a['files'].items():assert sha(H/k)==v
 assert a['protocol']==P107 and a['cells']==759 and len(a['parts'])==315
 return a
def boundaries247(data,q,tab):
 assert len(data)==q['size']
 off=0
 for j in q['ids']:
  start=tab['offsets'][j]-4-q['lo'];n=tab['sizes'][j]
  assert 0<=start==off and unpack_from('<I',data,start)[0]==n
  body=data[start+4:start+4+n]
  assert len(body)==n and body[-4:]==data[start+4+n:start+8+n]
  off=start+n+8
  yield j,body
 assert off==len(data)
def chunks247(seq):
 assert seq in ['body1','body2','body3']
 a=sealed247();tab={v['sheet']:v for v in index247().values()};c=Client247(seq)
 done=bad=total=0
 for i,q in enumerate(a['parts']):
  name=q['sheet'];low=q['lo'];high=q['hi'];d=tab[name]
  f=file(ROOT,f'{name}_{low}_{high}.bin')
  if not f.exists():
   info=c.fetch(name,low,high,d['etag'])
   if c.stopped:break
   if 'error'in info:
    bad+=1
    if info.get('status',206)!=206 or info['error'].startswith(('AssertionError','ValueError'))or bad>=8:break
    continue
   assert info['size']==d['size']and sha(f)==info['sha']
  blob=f.read_bytes();assert len(list(boundaries247(blob,q,d)))==len(q['ids'])
  done+=1;total+=len(blob)
  if i%20==0:print('completed',done,total,'errors',bad,flush=True)
 print('finished',done,total,'errors',bad,'stopped',c.stopped)
if __name__=='__main__':chunks247(sys.argv[1])
~~~~~

## 早期/采集接续-135/cog247.py

同文位置 后期/cog247.py

原文 SHA-256 aa5fa2a58d904d849a365b69cdc0ee0f22ae203f68dcb10b3bca3b88e42b2004

~~~~~python
"""Verify tags in the BEV published COG and keep unmodified range responses. BigTIFF & TIFF."""
from austria247 import *
from struct import unpack_from,pack
def manifests247(tokens):
 seen={}
 for tag in tokens:
  f=H/f'奥地利响应247_{tag}.jsonl'
  for line in f.read_text('utf8').splitlines():
   row=json.loads(line)
   if 'error'in row:continue
   name=row['sheet'];a=row['lo'];b=row['hi'];key=(name,a,b)
   loc=file(ROOT,row['path']);assert row['path']==f'{name}_{a}_{b}.bin'
   assert row['status']==206 and row['content']==f'bytes {a}-{b}/'+str(row['size'])
   assert row['etag'] and not row['etag'].startswith('W/') and row['sha']==sha(loc)and loc.stat().st_size==b-a+1
   assert key not in seen;seen[key]=row
 return seen
def tags247(b):
 assert b[:4]in(b'II*\x00',b'II+\x00')
 big=b[2]==43;code='Q'if big else'I';sz=8 if big else 4
 size={1:1,2:1,3:2,4:4,12:8,16:8}
 fmt={1:'B',2:'c',3:'H',4:'I',12:'d',16:'Q'}
 ix=unpack_from('<'+code,b,sz)[0]
 assert b'BLOCK_LEADER=SIZE_AS_UINT4'in b[:ix]and b'BLOCK_TRAILER=LAST_4_BYTES_REPEATED'in b[:ix]
 out=[]
 while ix:
  assert len(out)<15 and ix<8192
  count=unpack_from('<'+('Q'if big else'H'),b,ix)[0]
  p=ix+(8 if big else 2);fields={};values={}
  assert 0<count<100
  for j in range(count):
   field,ty,n,data=unpack_from('<HH'+code*2,b,p)
   assert field not in fields and 0<n<100000
   width=size[ty]*n;offset=p+4+sz if width<=sz else data
   fields[field]=(offset,offset+width)
   if offset+width<=len(b):values[field]=unpack_from('<'+str(n)+fmt[ty],b,offset)
   p+=4+sz*2
  ix=unpack_from('<'+code,b,p)[0];out.append((fields,values))
 return out
def sheet247(name,b):
 info=tags247(b);assert len(info)==9
 x=info[0][1];fields=info[0][0]
 for t,v in [(256,50001),(257,50001),(258,32),(259,5),(262,1),(277,1),(317,3),(322,512),(323,512),(339,3)]:assert x[t]==(v,),(name,t,x[t])
 assert x[33550][:2]==(1.,1.)
 keys=x[34735];geo={k:(loc,count,n)for k,loc,count,n in zip(*[iter(keys[4:])]*4)}
 assert geo[3072]==(0,1,3035)and geo[1025]==(0,1,1)
 a=re.fullmatch('CRS3035RES50000mN([0-9]{7})E([0-9]{7})',name)
 west,south=int(a[2]),int(a[1])
 assert x[33922][:5]==(0.,0.,0.,west-.5,south+50000.5),(name,x[33922])
 invalid=float(b''.join(x[42113]).split(b'\x00')[0])
 assert invalid<0
 edge=info[-1][1][324][0]-4
 assert 65536<edge<200000 and max(max(v for u,v in f.values())for f,_ in info)<=edge
 if len(b)>=edge:
  assert len(x[324])==len(x[325])==98*98
  assert np.all(np.diff(x[324])>0) and np.all(np.asarray(x[325])>=1)
  assert np.max(abs(np.diff(x[324])-np.asarray(x[325][:-1])-8))==0
 return edge,west,south,invalid,x
def heads247():
 ix=manifests247(['header1']);stock=stock247();assert len(ix)==len(stock)==9
 for (name,a,z),r in ix.items():
  assert a==0 and z==16383 and r['origin']==stock[name]['url']and r['file_id']==stock[name]['identifier']
  pos,w,s,bad,meta=sheet247(name,file(ROOT,r['path']).read_bytes())
  yield name,r,pos
if __name__=='__main__':
 heads=list(heads247())
 print([(k[-16:],pos)for k,r,pos in heads],flush=True)
 if len(sys.argv)>1:
  seq=sys.argv[1];assert seq in ('index1','index2')
  c=Client247(seq)
  for name,r,pos in heads:
   if file(ROOT,f'{name}_16384_{pos-1}.bin').exists():continue
   v=c.fetch(name,16384,pos-1,r['etag'])
   if c.stopped:break
   if 'error'in v:continue
   assert v['size']==r['size']
   sheet247(name,file(ROOT,r['path']).read_bytes()+file(ROOT,v['path']).read_bytes())
~~~~~

## 早期/采集接续-135/coverage284.py

同文位置 后期/coverage284.py

原文 SHA-256 3ccc95e70b524c60b1c9036ebe480f357bb75058c92963eec1ab8a037c4cf2dc

~~~~~python
"""Local polygon check only. This never implies actual ground coverage."""
from grid272 import *
from matplotlib.path import Path as Polygon
C283='f327eff4c73af60f68935ab29efc637ce53b9c42a9fa94cd7a21025576d909b8'
def cov284(xy,geo):
 rings=geo['coordinates'];assert geo['type']in ['Polygon','MultiPolygon']
 result=np.zeros(len(xy),bool)
 for poly in ([rings]if geo['type']=='Polygon'else rings):
  mask=Polygon(np.asarray(poly[0])[:,:2]).contains_points(xy)
  for inner in poly[1:]:mask&=~Polygon(np.asarray(inner)[:,:2]).contains_points(xy)
  result|=mask
 return result
def check284():
 doc=load(H/'加拿大图幅283.json');f=file(later(283),doc['file'])
 assert not doc['more'] and sha(f)==doc['sha']==C283 and doc['count']==13
 a=load(f)['features'];assert len(a)==13
 records=[];assert sha(H/'新加提取269.csv')==SOURCE269
 for row in read(H/'新加提取269.csv'):
  if not row['key'].startswith('FD'):continue
  f=file(later(271),row['local']);assert sha(f)==row['sha']
  p,km=lib.points(f);assert not exclusion68(p).any()
  ok=np.zeros(len(p),bool)
  for q in a:
   assert q['collection']=='hrdem-lidar'
   good=cov284(p,q['geometry']);ok|=good
   records.append(dict(key=row['key'],km=km,n=len(p),candidate=int(sum(good)),name=q['id'],crs=q['properties']['proj:epsg'],url=q['assets']['dtm']['href']))
  print(row['key'],len(p),int(sum(ok)),[(r['name'],r['candidate'])for r in records if r['key']==row['key']and r['candidate']])
 assert len(records)==39
 save('加拿大图幅预查284.csv',records);print(sha(H/'加拿大图幅预查284.csv'))
if __name__=='__main__':check284()
~~~~~

## 早期/采集接续-135/decode247.py

同文位置 后期/decode247.py

原文 SHA-256 b169c079e710d42f537ce75ed95c86abc10d0cb8a72b83d448f1ad2e61612dfa

~~~~~python
"""Audit the actual official LAS-derived grid at native resolution. No raster replacements."""
from chunks247 import *
from PIL import Image,features
import io
def little247(body):
 # Adapter for libtiff, in memory only. Loaded COG advertises one float per pixel, 512 by 512, LZW/float predictor.
 # Use the intact compressed 512-row tile as one strip, do not transcode the source.
 n=512
 specs=[(256,4,n),(257,4,n),(258,3,32),(259,3,5),(262,3,1),(273,4,0),(277,3,1),(278,4,n),(279,4,len(body)),(284,3,1),(317,3,3),(339,3,3)]
 size=8+2+len(specs)*12+4
 raw=b'II*\x00'+pack('<IH',8,len(specs))
 for k,t,v in specs:raw+=pack('<HHII',k,t,1,v if k!=273 else size)
 raw+=pack('<I',0)
 assert len(raw)==size and features.check('libtiff')
 with Image.open(io.BytesIO(raw+body))as im:
  assert im.size==(n,n)and im.mode=='F'
  z=np.asarray(im).copy()
  assert z.shape==(n,n)and np.isfinite(z).all()
 return z
def inspect247():
 p=sealed247();tab={t['sheet']:t for t in index247().values()}
 known=manifests247(['body1'])
 for part in p['parts']:
  name=part['sheet'];t=tab[name]
  key=name,part['lo'],part['hi']
  if key not in known:continue
  rec=known[key];assert rec['size']==t['size']and rec['etag']==t['etag']
  for i,body in boundaries247(file(ROOT,rec['path']).read_bytes(),part,t):
   z=little247(body)
   print(name,i,len(body),z.min(),z.max(),t['nodata'])
  break
if __name__=='__main__':inspect247()
~~~~~

## 早期/采集接续-135/dem242.py

同文位置 后期/dem242.py

原文 SHA-256 5480beee3c5f997a50c6aba897d43f4927583b473c13efe84330536e4167a196

~~~~~python
"""Read official Austrian open metadata for 1m DGM. No GPS or point requests."""
from follow241 import *
from fetch40 import file,rp,requests,time,write
from lxml import etree
def metadata242(n,urls):
 g=later(n);g.mkdir(exist_ok=True)
 assert not (H/f'开放图层{n}.json').exists()
 log={};gates={};blocked=set();s=requests.Session();s.auth=lambda r:r
 for k,u in urls.items():
  host=urlsplit(u).hostname;assert u.startswith('https://') and host in ('data.bev.gv.at','www.salzburg.gv.at','www.data.gv.at')
  path=file(g,k);entry=dict(url=u);log[k]=entry
  if host in blocked:entry['error']='prior status';continue
  try:
   if host not in gates:
    r=s.get('https://'+host+'/robots.txt',timeout=(12,30),allow_redirects=False)
    if r.status_code not in (200,404):entry['error']='rules '+str(r.status_code);blocked.add(host);continue
    bot=rp.RobotFileParser();bot.parse(r.text.splitlines() if r.status_code==200 and '<html'not in r.text.lower() else [])
    gates[host]=bot
   bot=gates[host]
   if not bot.can_fetch('*',u):entry['error']='disallowed';continue
   time.sleep(max(4,bot.crawl_delay('*')or 0))
   with s.get(u,stream=True,allow_redirects=False,timeout=(15,40))as reply:
    entry['status']=reply.status_code
    if reply.status_code in (401,403,429):blocked.add(host)
    if reply.status_code!=200:continue
    data=reply.raw.read(5000001,decode_content=True);assert len(data)<=5000000
   if k.endswith('xml'):
    doc=etree.fromstring(data,etree.XMLParser(no_network=True,resolve_entities=False));entry['root']=doc.tag
   elif k.endswith('json'):
    import json
    d=json.loads(data);entry['root']=str(type(d))
   else:
    doc=html.fromstring(data);entry['title']=' '.join(doc.xpath('//title/text()'))[:100]
    assert not any(w in entry['title'].lower() for w in ['challenge','just a moment','captcha','access denied','forbidden'])
   with path.open('xb')as o:o.write(data)
   entry.update(sha=sha(path),size=len(data))
  except Exception as exc:entry['error']=type(exc).__name__
  finally:print(k,entry.get('status'),entry.get('size'),entry.get('error'),entry.get('root',entry.get('title','')),flush=True)
 write(f'开放图层{n}.json',log)
if __name__=='__main__':
 u,={u for u in links241(241,'atdl')if 'alsdownload'in u}
 a,={u for u in links241(241,'atdgm')if 'ALS'in u and 'catalog.search#'in u}
 assert a.startswith('https://data.bev.gv.at/geonetwork/srv/ger/catalog.search')
 metadata242(242,{'als.html':u,'catalog.xml':'<source-url>
~~~~~

## 早期/采集接续-135/extract269.py

同文位置 后期/extract269.py

原文 SHA-256 4b8c11ace984c8dd0ea1a42d20fea2cb6368e65734475285beae749f2808a890

~~~~~python
"""Copy exact verified GPX members to their own route collection batches. Never split or edit a source."""
from inspect268 import *
from fetch40 import file
LOCK268='7fda80c8ecb1f248b07966548a42b6ff90da96cd985b6930da44cfe3cca98319'
def chosen269():
 f=H/'新加原件268.csv';assert sha(f)==LOCK268
 src=read(f)
 priority=sorted([v for v in src if v['key'].startswith('TE') and float(v['max_m'])<=500 and v['key']!='TE21'],key=lambda v:(float(v['km']),v['key']))
 assert len(priority)==34 and not any(r['dup']=='1'for r in priority)
 groups={269:priority[:20],270:priority[20:],271:[v for v in src if v['key'].startswith('FD')]}
 return {v['key']:(n,v)for n,rs in groups.items()for v in rs}
def source269(key,info):
 name='TeAraroa_'+key[2:]+'.gpx' if key.startswith('TE')else info['file']
 assert re.fullmatch('[-A-Za-z0-9_]+[.]gpx',name)
 return name
def extract269(apply):
 table=chosen269();rows=[]
 for key,meta,pp,b in records268():
  if key not in table:continue
  n,info=table[key];folder=later(n)
  assert info['sha']==sha256(b).hexdigest()==meta['sha'] and info['file']==meta['file']
  assert len(pp)==int(info['n']) and float(info['max_m'])<=500
  if not apply:continue
  folder.mkdir(exist_ok=True);f=file(folder,source269(key,info))
  if not f.exists():
   with f.open('xb')as w:w.write(b)
  assert sha(f)==meta['sha'];p,km=lib.points(f)
  assert abs(km-float(info['km']))<.002*km and np.isfinite(p).all()
  rows.append(dict(key=key,task=n,local=f.name,header=info['title'],sha=sha(f),archive=info['archive_sha'],stations=len(p),km=km))
 if not apply:print('checked',len(table));return
 assert len(rows)==len(table)
 save('新加提取269.csv',sorted(rows,key=lambda r:r['key']))
 print('checked',len(rows),round(sum(x['km']for x in rows),1),sha(H/'新加提取269.csv'))
if __name__=='__main__':extract269('--apply'in sys.argv)
~~~~~

## 早期/采集接续-135/fatdog261.py

同文位置 后期/fatdog261.py

原文 SHA-256 4ce29d5f99e72e72d12051735b46aa27fc971d68730a3588fb0ce861643f683a

~~~~~python
"""Inspect official GPX/KML archives, retain exact ZIP bytes in the collection area. No filesystem extraction."""
from follow258 import later,web,urlsplit
from zipfile import ZipFile
from io import BytesIO
import re
def zip261(root,name):
 assert re.fullmatch('[-A-Za-z0-9_]{1,72}[.]zip',name)
 v=root/name
 assert root.resolve()==root and v.resolve()==v and v.parent==root and not v.is_symlink() and not v.is_junction()
 return v
def gather261():
 origin=web.load(web.H/'供给查询258.json')['fat'];src=later(258)/origin['file']
 assert src.resolve()==src and web.sha(src)==origin['sha']
 assert origin['url']=='https://www.fatdog120.ca/about/routes-and-maps.html'
 page=web.html.fromstring(src.read_bytes())
 ziplinks=sorted({web.urljoin(origin['url'],u)for u in page.xpath('//a[@href]/@href')if u.endswith('.zip')})
 assert len(ziplinks)==3 and all(re.fullmatch('https://www[.]fatdog120[.]ca/media/documents/gpx/fatdog-(100k|120m|40m)[.]zip',v)for v in ziplinks)
 known={r.get('下载地址')for r in web.lib.lib.lastindex('路线来源')}
 assert not set(ziplinks)&known
 g=later(261);g.mkdir(exist_ok=True)
 ss=web.requests.Session();ss.auth=lambda r:r
 with ss.get('https://www.fatdog120.ca/robots.txt',allow_redirects=False,timeout=(12,45))as r:
  assert r.status_code in (200,404)
  bot=web.rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
 assert all(bot.can_fetch('*',u)for u in ziplinks)
 results=[]
 for u in ziplinks:
  path=zip261(g,u.split('/')[-1])
  if not path.exists():
   web.time.sleep(max(4,bot.crawl_delay('*')or 0))
   with ss.get(u,allow_redirects=False,timeout=(20,100),stream=True)as r:
    assert r.status_code==200 and 'text/html'not in r.headers.get('Content-Type','')
    raw=r.raw.read(20971521,decode_content=True)
    assert len(raw)<=20971520 and raw[:2]==b'PK'
  else:raw=path.read_bytes()
  with ZipFile(BytesIO(raw))as z:
   assert len(z.infolist())<=50 and sum(x.file_size for x in z.infolist())<128*1024*1024 and z.testzip()is None
   items=[dict(name=x.filename,size=x.file_size)for x in z.infolist()if x.filename.lower().endswith(('.kml','.gpx'))and '__MACOSX/'not in x.filename]
  if not path.exists():
   with path.open('xb')as w:w.write(raw)
  results.append(dict(source=u,origin=origin['url'],file=path.name,sha=web.sha(path),size=len(raw),files=items))
  print(path.name,len(raw),[(q['name'][:90],q['size'])for q in items[:6]],flush=True)
 f=web.H/'加拿大赛事261.json'
 if not f.exists():web.write(f.name,results)
 assert web.load(f)==results
 print('verified',web.sha(f))
if __name__=='__main__':gather261()
~~~~~

## 早期/采集接续-135/follow241.py

同文位置 后期/follow241.py

原文 SHA-256 43f462ff8c6c43e0281a0cddec774e429b1240a04038e63ac0518912d7e2e51b

~~~~~python
"""Follow only displayed links in archived public landing pages."""
from public237 import *
from lxml import html
from urllib.parse import urljoin,urlsplit
from collections import defaultdict
from fetch40 import H,sha,load
def links241(n,k):
 v=load(H/f'供给查询{n}.json')[k];f=later(n)/v['file'];assert f.resolve()==f and v['sha']==sha(f)
 root=html.fromstring(f.read_bytes())
 return [urljoin(v['url'],u)for u in root.xpath('//a/@href')]
def follow241(n,links):
 assert not (web.H/f'供给查询{n}.json').exists()
 sources={}
 for k,(j,t,part)in links.items():
  targets={u for u in links241(j,t)if u.endswith(part)}
  assert len(targets)==1,(k,targets)
  u,=targets
  v=urlsplit(u);assert v.scheme=='https' and not v.query and not v.fragment
  sources[k]=u
 web.input125=later
 from concurrent.futures import ThreadPoolExecutor
 web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.browse134(n,sources)
if __name__=='__main__':
 follow241(241,{'atdgm':(239,'vienna','Unentgeltliche-Produkte/DGM.html'),'atdl':(239,'salz','/sagis-downloadinfos'),'bwdgm':(238,'bw','/3D-Produkte/Digitale-Gelaendemodelle/'),'bwod':(238,'bw','/Produkte/Open-Data/')})
~~~~~

## 早期/采集接续-135/follow258.py

同文位置 后期/follow258.py

原文 SHA-256 5c067de52cf84d38a300dcb7a58491b292b5fae3e13c46882af771bc7e92775d

~~~~~python
"""Read original links from confirmed public landing pages only. Stop on restrictions."""
from public248 import later,web,ThreadPoolExecutor
from urllib.parse import urlsplit,urljoin
import sys
leading={
 258:{'club':(256,'mtn','/trails-routes/'),'fat':(256,'fatdog','/about/routes-and-maps.html'),'nw':(256,'nw','/events/absolution-run/'),'brazos':(256,'tx','/brazos-100'),'cascades':(256,'alpine','/cascades100'),'te':(257,'te','/notes-and-maps/'),'tara':(257,'race','/races/t-14')},
 259:{'aws':'https://registry.opendata.aws/','nz':'https://basemaps.linz.govt.nz/','us':'https://www.usgs.gov/3d-elevation-program','can':'https://natural-resources.canada.ca/','canada':'https://open.canada.ca/','ontario':'https://geohub.lio.gov.on.ca/','bc':'https://lidar.gov.bc.ca/'}
}
def follow258(n,configs):
 d={};domains=set()
 for k,x in configs.items():
  if isinstance(x,tuple):
   j,name,path=x;previous=web.load(web.H/f'供给查询{j}.json')[name]
   f=later(j)/previous['file'];assert f.resolve()==f and web.sha(f)==previous['sha']
   top=previous['url'];u=urljoin(top,path)
   assert u in [urljoin(top,p) for p in web.html.fromstring(f.read_bytes()).xpath('//a/@href')]
   assert urlsplit(top).hostname==urlsplit(u).hostname
  else:u=x
  hostname=urlsplit(u).hostname;assert hostname not in domains;domains.add(hostname)
  d[k]=u
 assert len(d)<=20 and not (web.H/f'供给查询{n}.json').exists()and not later(n).exists()
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.browse134(n,d)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):follow258(n,leading[n])
~~~~~

## 早期/采集接续-135/follow298.py

同文位置 后期/follow298.py

原文 SHA-256 22dd821d000bcc89821c83f63febbda9c01cb71c81be8d5d916fcbf5cffcfc74

~~~~~python
"""Public geodata usage notes and linked course details."""
from public295 import *
from lxml import html
from urllib.parse import urljoin,urlsplit
def follow298(n,landing,paths):
 q=web.load(web.H/f'供给查询{n}.json')[landing]
 src=later(n)/q['file'];assert web.sha(src)==q['sha']
 links={urljoin(q['url'],a)for a in html.fromstring(src.read_bytes()).xpath('//a/@href')}
 group={k:urljoin(q['url'],s)for k,s in paths.items()}
 assert all(u in links and urlsplit(u).hostname==urlsplit(q['url']).hostname for u in group.values())
 return group
if __name__=='__main__':
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 batches={298:follow298(295,'hok',dict(credit='/hokkaido-wilds-attribution-guide',about='/about',hike='/hike',trek='/hiking',sitemap='/site-map')),299:follow298(295,'miya',dict(about='/about/',policy='/privacy_policy/',course='/course/kesennuma/')),300:follow298(296,'swiss',dict(terms='/en/terms-and-conditions',open='/en/terms-of-use-free-geodata-and-geoservices'))}
 for n in map(int,sys.argv[1:]):
  assert not (web.H/f'供给查询{n}.json').exists() and not later(n).exists()
  web.browse134(n,batches[n])
~~~~~

## 早期/采集接续-135/forward93.py

同文位置 后期/forward93.py

原文 SHA-256 9fda4965153e1a51fd3b3ffe618e3f26a21029b0c0525b09fb7a3efc249f6f3e

~~~~~python
"""Disjoint Hong Kong route inference after weight freeze. No terrain reference values or prior China predictions."""
from space93 import *
from forward92 import ready92,params92,solve92,SEEDS,totals66
from transfer72 import models72,representation,evaluate72
from model76 import verified76,load76,adjust76
from model89 import verified89,load89,adjust89
from profile66 import half66
import time
S93='9296e8ed07583a48664cb0b02dd7041a42450ea5d099675eee89af0fd6225ac9'
V76='d629c86eea549e50402c1d943456ea066e07911c705fa439424159aa8eeb7bf7'
V89='55a078d7fe6f5bb9f45ff9304b9cec5ad4a561a34d3efff028a7b3cc0c1b06a2'
def checkspace93():
 assert sha(H/'香港空间冻结93.json')==S93
 data=load(H/'香港空间冻结93.json')
 for k,h in data['files'].items():assert sha(H/k)==h
 assert all(v['isolated']for v in data['groups'])
 return data['rows']
def prepare93(lock):
 tags=load(fixed87(16,'回放设计72.json'))['tags']
 assert len(tags)==22
 m=verified76(V76);z=verified89(V89)
 orig=models72(0,tags)
 prior={s:load76(m,0,s)for s in SEEDS}
 nodes={s:load89(z,0,s)for s in SEEDS}
 sp,doc=ready92(lock)
 contrast=params92(doc,0)
 eng={'all'+tag:m for tag,m in params92(doc,27).items()}
 assets={a['路径']:a for a in index87('资源',48) if a['类别']in ('JAXA','NASA')and a.get('西南角经度')in (113,114)and a.get('西南角纬度')==22}
 assert len(assets)==4
 for k,a in assets.items():assert sha(S.locate(k))==a['SHA256']
 names=tags+['76'+v+'s'+str(s)for s in SEEDS for v in ('C','S')]+['89'+v+'s'+str(s)for s in SEEDS for v in ('K','G')]+list(contrast)+list(eng)
 assert len(names)==len(set(names))==42
 return dict(tags=tags,models=orig,old=prior,nodes=nodes,ce=contrast|eng,names=names),assets
def infer93(p,h,m,km,doc):
 tags=doc['tags']
 out=dict(zip(tags,evaluate72((p,h,m,km),doc['models'],tags),strict=True))
 for s in SEEDS:
  v=out['65s'+str(s)]
  for k,a in doc['old'][s].items():out['76'+k+'s'+str(s)]=adjust76(p,h[:9],v,km,a,k)[0]
  for k,a in doc['nodes'][s].items():out['89'+k+'s'+str(s)]=adjust89(p,h[:9],out['base'],km,a,k)[0]
 out.update(solve92(p,h[:9],out['base'],km,doc['ce']))
 assert set(out)==set(doc['names'])
 return np.stack([out[t]for t in doc['names']])
def forward93(lock):
 rows=checkspace93();source=survey93()
 assert [r['key']for r in rows]==list(source)
 doc,assets=prepare93(lock)
 deps=['forward93.py','forward92.py','transfer72.py','predict71.py','model89.py','terrain89.py','model76.py','engine63.py','profile66.py','profile67.py','profile76.py']
 plan=dict(space=S93,w76=V76,w89=V89,w91=lock,assets=assets,fold=0,tags=doc['names'],scripts={k:sha(H/k)for k in deps})
 path=H/'香港回放方案93.json'
 if not path.exists():write(path.name,plan)
 assert load(path)==plan
 before=time.monotonic();files={}
 for lab in ('JAXA','NASA'):
  stem=lab+'香港原线93';f=H/(stem+'.json')
  if not f.exists():
   d=lib.Reader(assets,lab);arr={};stat=[]
   for j,r in enumerate(rows):
    k=r['key'];item,raw,pts=source[k];km=r['km']
    p=pts[::2];assert np.max(abs(p-lib.single.grid(raw,20)))<1.e-9
    a,h,m,dist=representation(p,km,d)
    normal=infer93(a,h,m,dist,doc)
    rev=infer93(a[::-1],h[:,::-1],m[::-1],dist,doc)[:,::-1]
    assert normal.shape==rev.shape==(len(doc['names']),len(p))
    assert np.isfinite(normal).all()and np.isfinite(rev).all() and not d.gaps
    for name,z,v in zip(doc['names'],normal,rev,strict=True):
     sums=totals66(z,km*1000)
     delta=float(max(np.max(abs(z-v)),np.max(abs(sums-totals66(v,km*1000)))))
     assert np.max(abs(z[[0,-1]]-h[0,[0,-1]]))<1e-6 and half66(z)<=half66(h[0])+1.e-6
     assert abs(sums[0]-sums[1]-z[-1]+z[0])<1.e-6 and sums[2]>=km*1000-1.e-6
     stat.append(dict(key=k,tag=name,source=lab,km=km,up=sums[0],down=sums[1],km3=sums[2]/1000,reverse=delta,passed=int(delta<1.e-5)))
    arr[k]=normal;arr['p_'+k]=p;arr['h_'+k]=h
    if j%25==0:print(lab,j,round(time.monotonic()-before,1),flush=True)
   assert len(stat)==106*42 and not d.gaps
   np.savez(H/(stem+'.npz'),**arr);save(stem+'.csv',stat)
   write(f.name,dict(plan=sha(path),count=len(stat),source=lab,reverse=max(v['reverse']for v in stat),failed=sum(1-v['passed']for v in stat),used=sorted(d.used),files={k:sha(H/k)for k in [stem+'.npz',stem+'.csv']}))
  s=load(f);assert s['source']==lab and s['plan']==sha(path)and s['count']==4452
  for k,h in s['files'].items():assert sha(H/k)==h
  files[f.name]=sha(f)
  print('sealed',lab,s['count'],s['reverse'],s['failed'],flush=True)
 f=H/'香港双源冻结93.json'
 bundle=dict(plan=sha(path),files=files,space=S93,script=sha(H/'forward93.py'))
 if not f.exists():write(f.name,bundle)
 assert load(f)==bundle;print('done',sha(f))
if __name__=='__main__':forward93(sys.argv[1])
~~~~~

## 早期/采集接续-135/forward105.py

同文位置 后期/forward105.py

原文 SHA-256 5b788e2f1c50607aad6c83564c330bd9bbeb4d099766a376d9f6b34c4717e03c

~~~~~python
"""Single-source inference on each receipt using the split and previous weights frozen before collection."""
from receipt105 import *
from engine63 import correction63,model63
from profile66 import totals66
S105=(4231,4321,4379)
def inputs105(last,receipt):
 cases=check105();f=H/f'短线回查105_{last}.json';assert sha(f)==receipt
 doc=load(f)
 assert doc['space']==LOCK105 and doc['exp']==ROOT87 and doc['stage']==last and doc['script']==sha(H/'receipt105.py')
 assert sha(f.with_suffix('.csv'))==doc['index']
 for k,h in doc['coverage'].items():assert sha(H/k)==h
 for code,h in doc['jobs'].items():assert sha(group170(int(code))/'job.json')==h
 found={v['key']:v for v in doc['inputs']}
 assert len(found)==len(doc['inputs'])
 assert set(found)=={k for k,v in cases.items()if v['batch']in doc['jobs']}
 for k,r in found.items():
  assert r['hash']==sha(S.locate(r['raw']))==cases[k]['hash']
  assert int(cases[k]['fold'])==-1 or int(cases[k]['fold'])in [*range(10),14,15]
 return found,cases,doc['assets']
def freeze105(last,key):
 found,cases,assets=inputs105(last,key)
 pool=index87('资源',last)
 models={};weights={};extra=[];files={};summary=[]
 lock='11bfacc3ee4df4a92470c081b315c76c488767bf2f6fb536a2d133842e110b79'
 assert sha(H/'权重冻结102.json')==lock
 weights['权重冻结102.json']=lock
 frozen=load(H/'权重冻结102.json')
 assert frozen['plan']==sha(H/'训练登记102.json')and load(H/'训练登记102.json')['space']==sha(H/'空间冻结65.json')
 assert sha(H/'独立复算103.json')=='743fcfa06fa860b2c7253f1a008447192614d5216db9005d45f466b5e53a4f11'
 weights['独立复算103.json']=sha(H/'独立复算103.json')
 for s in S105:
  ls=load(fixed87(15,f'冻结65s{s}.json'));assert ls['space']==sha(H/'空间冻结65.json')
  for j in sorted({int(cases[k]['fold'])for k in found if int(cases[k]['fold'])>=0}):
   name=f'局部65s{s}_{j}.json';fp=fixed87(15,name);assert ls['models'][name]==sha(fp)
   models[j,s,'L']=model63(load(fp));weights[name]=sha(fp)
   variant=f'去几何102As{s}_{j}.json'
   q=load(H/variant);base=load(H/'空间冻结65.json')['splits'][j]
   assert q['variant']=='A' and q['seed']==s and q['j']==j and q['test']==base['test'] and q['train']==base['train']
   assert sha(H/variant)==frozen['files'][variant] and q['plan']==frozen['plan']
   models[j,s,'A']=model63(q);weights[variant]=sha(H/variant)
 plan=dict(algorithm=sha(H/'forward105.py'),space=LOCK105,receipt=key,stage=last,weights=weights,src={a:sha(H/a)for a in ['engine63.py','profile66.py','receipt105.py','common87.py']})
 base=f'原线冻结105_{last}'
 f=H/(base+'.json')
 if f.exists():
  q=load(f);assert q['plan']==plan
  for k,h in q['files'].items():assert sha(H/k)==h
  print('already',sha(f));return
 for lab in ['JAXA','NASA']:
  result={}
  for k,r in sorted(found.items()):
   xs=cases[k];j=int(xs['fold'])
   pts,km=lib.route_points(r);p=pts[::2]
   assert not exclusion68(pts).any()and abs(km-r['km'])<1.e-6 and len(pts)==2*len(p)-1==r['samples']
   sub={n:assets[n]for n in r['links']if assets[n]['类别']==lab};assert sub
   d=lib.Reader(sub,lab);h,bad=lib.field(p,d)
   if d.gaps:
    for tag in sorted(d.gaps):
     west,south=map(int,tag.split(','))
     v=[a for a in pool if a['类别']==lab and (a.get('西南角经度'),a.get('西南角纬度'))==(west,south)]
     assert len(v)<=1
     if v:
      e=v[0];assert sha(S.locate(e['路径']))==e['SHA256'];sub[e['路径']]=e
      extra.append(dict(key=k,source=lab,tag=tag,sha=e['SHA256'],path=e['路径']))
    d=lib.Reader(sub,lab);h,bad=lib.field(p,d)
   valid=not bad and not d.gaps and np.isfinite(h).all()
   peak=0.;count=0
   if valid:
    y=lib.rc.prior(p,h,km,lib.weights)[0]
    assert np.isfinite(y).all() and abs(y[0]-h[0,0])+abs(y[-1]-h[0,-1])<1e-6
    result['p_'+k]=p;result['h_'+k]=h[:9];result['y_'+k]=y
    if j>=0 and xs['distinct']=='1':
     for s in S105:
      for alt in ['L','A']:
       m=models[j,s,alt];v=correction63(p,h[:9],y,km,m)
       rev=correction63(p[::-1],h[:9,::-1],y[::-1],km,m)[::-1]
       totals=totals66(v,km*1000);other=totals66(rev,km*1000)
       peak=max(peak,float(np.max(abs(v-rev))),float(np.max(abs(totals-other))))
       assert peak<1e-5 and abs(totals[0]-totals[1]-v[-1]+v[0])<1e-6 and totals[2]>=km*1000-1e-6
       result[f'{alt}{s}_'+k]=v;count+=1
   summary.append(dict(key=k,dem=lab,fold=j,models=count,n=len(p),peak=peak,valid=int(valid),bad=int(bad),gaps='/'.join(map(str,sorted(d.gaps)))))
  name=f'{lab}短线105_{last}.npz';np.savez(H/name,**result);files[name]=sha(H/name)
  print(last,lab,len(found),len(result),flush=True)
 save(base+'.csv',summary);files[base+'.csv']=sha(H/(base+'.csv'))
 write(f.name,dict(plan=plan,extra=extra,files=files))
 print('frozen',last,sha(f),Counter((r['dem'],r['valid'],r['models'])for r in summary),'halo',len(extra),'peak',max(r['peak']for r in summary))
if __name__=='__main__':freeze105(int(sys.argv[1]),sys.argv[2])
~~~~~
