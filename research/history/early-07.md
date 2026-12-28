# 早期研究与原料接入 · 8

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/定型验证-01/us_extra.py

原文 SHA-256 e1201e5413a7fd239d08db5b50953e7992e0db131ec34f4189a68668caa167ca

~~~~~python
from common import *
import dem_batch
from dem_batch import fd
import isolate
from concurrent.futures import ThreadPoolExecutor
X=H/'external';fd.work=X/'tiles';fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
def run():
 for d in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(d);d.mkdir(exist_ok=True)
 seen=set();geo=set()
 for f in X.glob('*.gpx'):
  a=load(f.with_suffix('.json'));check(f,a['sha'])
  p,km=points(f)
  for offset in [(0,0),(-.002,-.002),(.002,.002),(-.002,.002),(.002,-.002)]:
   for x,y in set(map(tuple,np.floor(p+offset).astype(int))):
    for s in [0,1]:seen.add((s,int(x),int(y)))
  for x,y,w in coords(*(p*10800-.5).T):
   for i,j in set(zip(x//512,y//512)):geo.add(('US',int(i),int(j)))
 print('DEM',sorted(seen),'3DEP',len(geo),flush=True)
 if '--web' in sys.argv:
  with ThreadPoolExecutor(6) as a,ThreadPoolExecutor(3) as b:
   primary=a.map(fd.task,sorted(seen));survey=b.map(isolate.get,sorted(geo))
   print('3DEP',sum(survey),len(geo),flush=True);list(primary)
  print('missing',[z for z in seen if not (fd.out[z[0]]/fd.tile(*z[1:])).exists()])
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/usa_batch.py

原文 SHA-256 3e565af4e98b563e7d13dddfc5ccc5c714381ee34fd1e9b4c4e59e10a80d256b

~~~~~python
"""Process both complete long-course DEM archives without adapting to official totals."""
from common import *
import subprocess,time
def call(*args):
 subprocess.run([sys.executable,'-B',*args],cwd=H,check=True)
def run():
 start=time.monotonic()
 while True:
  d=H/'external'/'tiles'
  f=list(d.glob('*/aw*.tif'));n=sum(x.stat().st_size for x in d.glob('*/aw*.tif*') if x.suffix in ['.tif','.part'])
  print('tiles',len(f),'bytes',n,flush=True)
  if len(f)==6:break
  if time.monotonic()-start>5400:raise TimeoutError('remaining tiles')
  time.sleep(60)
 call('colorado.py','--predict')
 call('grand_score.py','us','--save')
 call('grand_stats.py','us')
 call('usa_notes.py')
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/usa_notes.py

原文 SHA-256 0386035defebfedd3694e5fad9fd5fc39afb906cc5fefea9b4c106018824d072

~~~~~python
from source_review import *
def run():
 notes=[]
 for r in read(H/'美西来源.csv'):
  k=r['编号'];f=H/r['原件'];check(f,r['sha256']);text=page(f)
  a=next(v for v in read(H/'美西预选.csv') if v['编号']==k)
  if 'hardrock' in k:
   assert '33,441 feet of climb and 33,441 feet of descent' in text and '101.8 miles' in text
   assert b'Sydney Basin detour' in (H/a['原件']).read_bytes()
   up=down=33441*.3048;dist=101.8*1.609344;label='33,441 / 33,441 英尺'
   note='2026 顺时针 GPX 标记 Sydney Basin 绕行。官网概述 101.8 英里可能对应常规赛道，未确认与绕行线同版。'
  else:
   assert "23,300'" in text and "23,500'" in text
   up=down='';dist=100*1.609344;label='23,300 / 23,500 英尺，两处均为爬升'
   note='同页概要与描述相差 200 英尺，均保留。无独立下降，不推测或补全。'
  row=dict(编号=k,官网=r['页面'],官网公里=dist,原件公里=a['公里'],原文口径=label,官方升米=up,官方降米=down,处置=note)
  for q in read(H/'us全线.csv'):
   if q['编号']!=k or q['算法']!='rc4':continue
   for j in '升降':
    row['测绘'+q['参考窗']+j]=q['参考'+j]
    row[q['源']+j]=q[j]
  notes.append(row)
 table('科罗拉多差异.csv',notes)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/wider.py

原文 SHA-256 ac8359b634930af2cde7f36393ffe7e9988884c19f904c3de0792e5358bfc0b1

~~~~~python
from compare import *
def apply(p,km):
 h,miss=gp.m.field(p)
 a,b,c=gp.m.profile(h,km)
 d=gp.m.baseline(h,km)
 return h[0],a,b,c,d,None,localize(p,h)
def run():
 w=gp.prepare()['全量'];out=[]
 for i,r in enumerate(selected()):
  k=r['编号'];xy,=single.segments(W.parent/r['文件相对tracks'])
  with np.load(H/'fields'/(k+'.npz')) as z:orig=z['v']
  x,a,b,c,d,y,cross=orig[:7];s0=pair(b);f0=factors(x,a,b,c,d,cross,w)
  for step in (50,):
   q=single.grid(xy,step);p=single.grid(q,20);km=single.dist(q)[-1]/1000
   x,a,b,c,d,_,cross=apply(p,km);f1=factors(x,a,b,c,d,cross,w);s1=pair(b)
   for name in mods:
    y=s0+correction(f0,name);u=s1+correction(f1,name);v=s1+correction(f1,name,f0[4]);den=max(200,y.mean())
    out.append(dict(编号=k,家族=r['家族'],地区=r['地区'],算法=name,点距=step,波动=max(abs(u-y)),波动率=max(abs(u-y))/den,重选率=max(abs(u-v))/den,固定波动率=max(abs(v-y))/den,长度比=km/float(r['公里'])))
  if i%50==0:print(i,flush=True)
 table('全开发稀疏复核.csv',out)
 for name in mods:
  g=[r for r in out if r['算法']==name]
  print(name,*[round(100*np.percentile([v[k] for v in g],95),4) for k in ('波动率','重选率')])
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/工程四.py

原文 SHA-256 3e1611fde62afbd0339995bd943d75e8a9ac85169112a07eb25db0308438504f

~~~~~python
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'rc4'))
import route
route.setup()
import engineering as e
assert e.core.VERSION=='1.4.0-rc.4'
if __name__=='__main__':
 a=e.test();b=e.bench()
 with (H/'工程四结果.json').open('x',encoding='utf8') as f:json.dump(dict(版本=e.core.VERSION,剖面=a,性能=b),f,ensure_ascii=False,indent=1,default=lambda v:v.item(),allow_nan=False)
 print(b)
~~~~~

## 早期/工具/audit.py

原文 SHA-256 515a67a257dc16c23fa4b2c2c83011abf8f7e251bc300a09b5a541f266f10736

~~~~~python
from fetch_dem import *
from functools import lru_cache
from datetime import datetime
from collections import Counter
import os
def install(f,v):
 tmp=work/'清单'/(f+'.tmp')
 write(tmp,v);tmp.replace(work/'清单'/f)
def main():
 from labels import verify
 rows=idx();evidence=verify()
 install('标签审计.csv',list(evidence.values()))
 geom=json.loads(read('geometry.json'));family=json.loads(read('families.json'))
 assert len(rows)==len(geom)==len(family)
 points=np.load('coords.npz')
 status=[];known={};bad=[]
 for x,y,n in json.loads(read('tiles.json')):
  for s,d0 in enumerate(out):
   p=d0/tile(x,y);safe(p)
   log=work/'下载记录'/f'{s}_{p.name}.json'
   rec=dict(产品=d0.name,经度=x,纬度=y,相关路线数=n,文件=p.relative_to(root).as_posix(),状态='待下载')
   if p.exists():
    try:
     m=json.loads(read(log));h=sha(p)
     assert h==m['sha256']==read(str(p)+'.sha256').strip() and p.stat().st_size==m['bytes']
     assert check(p,s,x,y)=={k:m[k] for k in ['nodata','min','max','void','grid','registration']}
     known[s,x,y]=m
     rec.update(状态='已校验',**m)
    except Exception as ex:rec['状态']='校验失败';bad.append((p.name,type(ex).__name__))
   elif P(str(p)+'.part').exists():rec['状态']='下载中'
   status.append(rec)
 install('瓦片状态.csv',status)
 @lru_cache(maxsize=6)
 def raster(s,x,y):
  with Image.open(out[s]/tile(x,y)) as im:return np.array(im,dtype=np.int16)
 def sample(pts,s):
  u,v=pts.T*3600-(1-s)/2
  i=np.floor(u).astype('int32');j=np.floor(v).astype('int32')
  elev=np.zeros(len(u))
  for a in [0,1]:
   for b in [0,1]:
    w=(1-abs(u-i-a))*(1-abs(v-j-b))
    code=((i+a)//3600+180)*1000+((j+b)//3600+90)
    for c in np.unique(code):
     x,y=int(c//1000-180),int(c%1000-90)
     t=(code==c)&(w>1e-10)
     if (s,x,y) not in known:elev[t]=np.nan;continue
     # Shared east/north edge goes to the adjacent tile for point-registered HGT.
     z=raster(s,x,y)[3599+s-(j[t]+b)%3600,(i[t]+a)%3600]
     elev[t]+=np.where(z==known[s,x,y]['nodata'],np.nan,z*w[t])
  return elev
 review=[];num=Counter();dist=Counter();geo=Counter()
 for i,(r,g,ff) in enumerate(zip(rows,geom,family)):
  assert r['编号']==g['id']==ff['id']
  p=root/r['文件'];assert p.resolve()==p and sha(p)==r['sha256']
  a,d=r['官方累计爬升米'],r['官方累计下降米']
  assert a>0 and d>=0 and r['数据出处'].startswith('https://') and r['下载'].startswith('https://')
  tags=[];pool=[];end=[]
  q=dict(编号=r['编号'],文件=r['文件'],地区=r['国家或地区'],年份=r['年份'],赛事=r['赛事'],组别=r['组别'],官方爬升米=a,官方下降米=d,公布公里=r['公布公里'],水平公里=round(g['km'],3),里程差百分比=round(g['diff'],3),点数=r['点数'],点距中位米=round(g['median'],2),点距P95米=round(g['p95'],2),最大点距米=round(g['max'],1),零距离段=g['zero'],爬升密度=round(a/r['公布公里'],2),家族=ff['family'],分集限制='开发侧' if ff['dev'] else '未冻结',最大短线重合比=ff['maxov'],瓦片=' '.join(tile(*t) for t in g['zone']),证据=r['数据出处'],SHA256=r['sha256'])
  if g['diff']>3:tags.append('里程差>5%' if g['diff']>5 else '里程差3%至5%')
  if g['max']>500:tags.append('点距>500m')
  if g['p95']>100:tags.append('P95>100m')
  if evidence[r['编号']]['复核']:tags.append(evidence[r['编号']]['复核'])
  pts=points[str(i)]
  for s,title in enumerate(('JAXA','NASADEM')):
   miss=[(x,y) for x,y in g['zone'] if (s,x,y) not in known]
   q[title+'待补']=' '.join(tile(*t) for t in miss)
   if miss:pool.append(False);continue
   z=sample(pts,s);ok=np.isfinite(z);pool.append(bool(ok.all()))
   q[title+'采样覆盖率']=round(float(ok.mean()),7)
   if not ok.all():tags.append(title+'无效值');continue
   h=float(z[-1]-z[0]);q[title+'净高差米']=round(h,2)
   limit=sum(min(100,max(10,.03*u)) for u in [a,d])
   if abs(h-(a-d))>limit:end.append(title+'净差提示')
  q['双源覆盖']='完整' if all(pool) else '未完整'
  q['复核']='、'.join(tags);q['端点诊断']='、'.join(end)
  q['范围']=r['范围'];q['状态']='预告' if r['范围']=='预告' else '待复核' if tags else '双源初筛通过' if all(pool) else '待补高程'
  num[q['状态']]+=1;num['both']+=all(pool) and r['范围']=='主表';num['net']+=bool(end)
  if r['范围']=='主表':dist[int(np.searchsorted([5,15,30,50,80,120,180],r['公布公里'],side='right'))]+=1
  if r['范围']=='主表':geo[int(np.searchsorted([5,15,30,50,80],a/r['公布公里'],side='right'))]+=1
  review.append(q)
 install('逐线审计.csv',review)
 stats=dict(总数=len(rows),主表=sum(r['范围']=='主表' for r in rows),主表家族=len(set(r['家族'] for r in review if r['范围']=='主表')),家族=len(set(f['family'] for f in family)),开发侧=sum(f['dev'] for f in family),瓦片总数=len(status),已验证=len(known),校验异常=bad,复用=sum(m['source']=='本地校验缓存' for m in known.values()),字节=sum(m['bytes'] for m in known.values()),已验证JAXA=sum(s==0 for s,x,y in known),已验证NASADEM=sum(s==1 for s,x,y in known),双源完整=num['both'],预审通过=num['双源初筛通过'],待复核=num['待复核'],端点诊断=num['net'],分布公里=[dist[i] for i in range(8)],分布密度=[geo[i] for i in range(6)])
 dump(work/'清单'/'汇总.json',stats)
 print(stats,flush=True)
 lines=['# 累计升降研究进度','',datetime.now().strftime('%Y-%m-%d %H:%M')+' 本机时间 · [赛事索引](../赛事轨迹索引.md) · [逐线审计](清单/逐线审计.csv) · [标签审计](清单/标签审计.csv) · [瓦片状态](清单/瓦片状态.csv) · [线路重合](清单/overlap.csv)','',
 f"本批核查 {len(rows)} 份原版 GPX，其中 8 份仅核实 2027 页面版本，保留文件和瓦片，排除出历史统计。历史主表 {stats['主表']} 份，初分 {stats['主表家族']} 个线路家族。{stats['开发侧']} 条及其所属组只用于开发。未冻结封闭测试集。",'',
 '|项目|已核对|需求|','|---|---:|---:|',f"|JAXA|{stats['已验证JAXA']}|{len(status)//2}|",f"|NASADEM|{stats['已验证NASADEM']}|{len(status)//2}|",f"|沿线双源完整|{num['both']}|{stats['主表']}|",'',
 f"复用本地原件 {stats['复用']} 份。瓦片均为专项本地副本。当前双源初筛通过 {stats['预审通过']} 条，待复核 {stats['待复核']} 条。另有 {stats['端点诊断']} 条出现端点净差提示，只用于诊断。尚未完成全部同版证据人工复核，初筛数量不等于独立有效样本。",'',
 '已逐一核对本地存档内的官方升降对，含苏州和天津两张公告原图中的 7 个组别。页面年份差异和未标年单列，不能据此断言是错版。网页滚动且没有同届辅助证据或 GPX 名称标年的行列入复核。','',
 '[首轮试验记录](首轮试验/离线试验记录.md) · [待核公路赛](待核公路赛/待核.csv) · [公路赛线索](待核公路赛/公路赛线索.csv)','',
 '## 抽样和分组','',
 '连续段按球面水平距离细分至每段不超过 10 m，保留全部拐点。35 m 保护带用于插值、邻接和轻微扰动，瓦片编号按西南角坐标。先核对两套栅格的注册、分辨率、校验值和有效范围，再在细分点检查双线性插值邻域。缺文件不插补，未完成项留空。','',
 '按约 50 m 间距等距重采样，在球面三维坐标计算 30 m 与 50 m 两档近邻覆盖。短线被覆盖 ≥70%，或 ≥40% 且双向最长连续段估计均 ≥10 km，则与同赛事各年各组一同合并。重合估计用于防泄漏初筛，尚需复核相邻道路、折返与大连通组。原 138 条试验文件命中的整个家族限制在开发侧。','',
 '## 分布','', '公里分箱按 <5、5–15、15–30、30–50、50–80、80–120、120–180、≥180 排列，条数为 '+str(stats['分布公里'])+'。','', '每公里官方爬升按 <5、5–15、15–30、30–50、50–80、≥80 m/km 排列，条数为 '+str(stats['分布密度'])+'。分箱左闭右开。','',
 '## 离线复核','', '在本目录的工具子目录下，用装有 NumPy、SciPy、Pillow、lxml、requests 的 Python 依次运行 python -B geo.py、python -B groups.py、python -B audit.py。按脚本相对位置查找 tracks。只运行 audit.py 时复用既有几何和家族快照。补齐缺失瓦片另行运行 python -B fetch_dem.py，需要联网。离线审计不请求外部服务。']
 temp=work/'研究进度.md.tmp';temp.write_text('\n'.join(lines)+'\n',encoding='utf8');temp.replace(work/'研究进度.md')
if __name__=='__main__':main()
~~~~~

## 早期/工具/fetch_dem.py

原文 SHA-256 7dce9fce2777e8af6c43ebc8dc1585132b6d94f25c1dd35b0687c005f6740cf5

~~~~~python
from geo import *
import time,threading,requests,shutil,concurrent.futures as cf,sys
work=root/'高程研究'
out=[work/'aw3d30-v3.2',work/'nasadem-hgt-v001']
def safe(p):
 assert root.resolve()==root and p.absolute()==p.resolve() and p.resolve().is_relative_to(work)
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
  headers={'Range':f'bytes={start}-{start+1048575}'}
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
 init()
 plan=[(s,x,y) for x,y,n in json.loads(read('tiles.json')) for s in [0,1]]
 with cf.ThreadPoolExecutor(8) as pool:list(pool.map(task,plan))
 print('missing',sum(not (out[s]/tile(x,y)).exists() for s,x,y in plan))
~~~~~

## 早期/工具/geo.py

原文 SHA-256 8bfbec561a2bcfc0a9f8495ac61240a191038793a30e8a1ac3e411835cfb891b

~~~~~python
from pathlib import Path as P
from lxml import etree as ET
import numpy as np,json,hashlib,math,csv,re
from collections import Counter,defaultdict
from PIL import Image
tool=P(__file__).resolve().parent
root=tool.parents[1]
dirs=[tool.parent/'aw3d30-v3.2',tool.parent/'nasadem-hgt-v001']
import os
os.chdir(tool.parent/'清单')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return P(p).read_text(encoding='utf-8-sig')
def dump(p,v):P(p).write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def write(p,a):
 with P(p).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,list(dict.fromkeys(k for r in a for k in r)));w.writeheader();w.writerows(a)
def idx():return [r for r in json.loads(read(root/'index.json')) if r['范围']=='主表' or (r['范围']=='预告' and r['编号'].startswith(('utmb_2026_mogan_','utmb_2026_hiroshima_')))]
def tile(x,y):return f'aw_{x}_{y}.tif'
def getxy(r):
 p=root/r['文件'];assert sha(p)==r['sha256']
 doc=ET.parse(str(p),ET.XMLParser(no_network=True,resolve_entities=False))
 segs=doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte')
 assert len(segs)==1
 xy=np.array([(float(z.get('lon')),float(z.get('lat'))) for z in segs[0] if z.tag.endswith(('trkpt','rtept'))])
 assert len(xy)==r['点数'] and np.isfinite(xy).all() and (abs(xy)<=[180,90]).all()
 assert hashlib.sha256(np.rint(xy[:,::-1]*1e5).astype('<i4').tobytes()).hexdigest()==r['坐标摘要']
 lon,lat=np.radians(xy.T)
 step=12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2))
 return step,xy
def dense(xy,step):
 n=np.maximum(1,np.ceil(step/10).astype(int))
 i=np.repeat(np.arange(len(n)),n)
 t=(np.arange(len(i))-np.repeat(np.cumsum(n)-n,n))/n[i]
 return np.vstack([xy[:-1][i]+np.diff(xy,axis=0)[i]*t[:,None],xy[-1]])
def cells(points,pad):
 x,y=points.T
 dx=pad/(110000*np.cos(np.deg2rad(y)));dy=pad/110000
 return sorted({(int(q//1000)-180,int(q%1000)-90) for a in [x-dx,x+dx] for b in [y-dy,y+dy] for q in np.unique((np.floor(a)+180)*1000+np.floor(b)+90)})
def prepare():
 rows=idx();a=[];needs=Counter();tracks={}
 for i,r in enumerate(rows):
  step,xy=getxy(r);d=np.r_[0,step.cumsum()];l=d[-1]
  pts=dense(xy,step);core=cells(pts,0);zone=cells(pts,35)
  needs.update(zone)
  tracks[str(i)]=pts
  t=np.linspace(0,l,max(2,round(l/50)+1))
  tracks['f'+str(i)]=np.array([np.interp(t,d,v) for v in xy.T]).T
  a.append(dict(id=r['编号'],km=l/1000,diff=100*abs(l/1000/r['公布公里']-1),median=float(np.median(step)),p95=float(np.percentile(step,95)),max=float(max(step)),zero=int(sum(step==0)),core=core,zone=zone))
 assert len(set(r['坐标摘要'] for r in rows))==len(rows)
 dump('geometry.json',a);dump('tiles.json',[[x,y,c] for (x,y),c in needs.most_common()]);np.savez('coords.npz',**tracks)
 print(len(rows),len(needs),[sum((p/tile(*k)).exists() for k in needs) for p in dirs],Counter('>5' if r['diff']>5 else '3-5' if r['diff']>3 else 'ok' for r in a))
if __name__=='__main__':prepare()
~~~~~

## 早期/工具/groups.py

原文 SHA-256 1f24852f74a64dd62e56bcd21339b684cc3ab38d265332e385ec4b9b38b9fdfa

~~~~~python
from geo import *
from scipy.spatial import cKDTree
def sphere(xy):
 x,y=np.radians(xy.T)
 return 6371000*np.array([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]).T
def run(rows):
 arr=np.load('coords.npz')
 pts=[sphere(arr['f'+str(i)]) for i in range(len(rows))]
 trees=[cKDTree(a) for a in pts]
 lo=np.array([np.min(p,axis=0) for p in pts]);hi=np.array([np.max(p,axis=0) for p in pts])
 parents=list(range(len(rows)))
 def group(i):
  while parents[i]!=i:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 def merge(i,j):
  i,j=sorted([group(i),group(j)])
  parents[j]=i
 def runlen(b):
  return int(np.diff(np.where(np.r_[True,~b,True])[0]).max()-1)
 families={};pairs=[];maxov=np.zeros(len(rows))
 for i,r in enumerate(rows):
  name=''.join(r['赛事'].casefold().split())
  merge(i,families.setdefault(name,i))
  for j in np.where(np.all((hi[:i]+51>=lo[i])&(hi[i]+51>=lo[:i]),axis=1))[0]:
   j=int(j)
   d1=trees[j].query(pts[i],distance_upper_bound=51)[0]
   if not np.any(d1<=50):continue
   d2=trees[i].query(pts[j],distance_upper_bound=51)[0]
   a,b=[np.mean(x<=50) for x in (d1,d2)]
   overlap=a if len(d1)<len(d2) else b
   cont=min(runlen(d1<=50),runlen(d2<=50))*.05
   high=overlap>=.7 or (overlap>=.4 and cont>=10)
   if high:merge(i,j)
   for k in [i,j]:maxov[k]=max(maxov[k],overlap)
   pairs.append(dict(甲=r['编号'],乙=rows[j]['编号'],甲30m=round(np.mean(d1<=30),4),乙30m=round(np.mean(d2<=30),4),甲50m=round(a,4),乙50m=round(b,4),连续共线估计公里=round(cont,2),需同组=int(high),近重复复核=int(min(a,b)>=.9)))
 ids=[f'F{group(i)+1:04}' for i in range(len(rows))]
 prior=set(np.load(next(root.glob('elevation-fit-grid*.npz')))['files'].tolist())
 dev={j for j,r in zip(ids,rows) if P(r['文件']).name in prior}
 write('overlap.csv',pairs)
 dump('families.json',[dict(id=r['编号'],family=f,dev=f in dev,maxov=round(m,4)) for r,f,m in zip(rows,ids,maxov)])
 print(len(rows),len(families),len(set(ids)),len(dev),sum(i in dev for i in ids),len(pairs),sum(r['近重复复核'] for r in pairs))
if __name__=='__main__':run(idx())
~~~~~

## 早期/工具/labels.py

原文 SHA-256 d698dc2ac408fcc873053501e6fedd107f9bf02c9204d4a7720203b1892aff40

~~~~~python
from geo import *
import zipfile
def verify():
 z=zipfile.ZipFile(root/'来源证据.zip');assert z.testzip() is None
 old,first,extra=[json.loads(z.read(f)) for f in ['evidence.json','official500.json','international85.json']]
 a={}
 for r in idx():
  k=r['编号'];date='';tag='';decision=''
  page=r['数据出处'];url=r['下载'];up,down=r['官方累计爬升米'],r['官方累计下降米'];v=None
  if k in extra:
   t=extra[k];date=t['webDate'];tag='海外与中国增量路线图'
   assert page==t['page'] and url==t['url']
   v=t['track']['gainElevation'],t['track']['lossElevation']
  elif k in first:
   t=first[k]
   if 'lines' in t:
    assert t['page']==page and t['year']==r['年份'] and t['name']==r['组别'] and str(r['年份']) in t['date']
    v=tuple(float(x.split()[0]) for x in t['lines'][1:]);date=t['date'];tag='赛事赛道页'
   else:
    assert t['页面']==page and t['网址']==url
    date=t['页面日期'];v=t['爬升'],t['下降'];tag='官网路线图'
  else:
   f=old[k];assert f['来源']==page and f['轨迹']==url
   t=f['证据']
   if '图片' in t:
    img=hashlib.sha256(z.read('evidence/'+t['图片'])).hexdigest()
    reviewed={'ab16abb4254f866695ce962bbf17cc9f56482f88aa520932b3c71638b1f608dc':{'t-12k-2026':952,'t-23k-2026':1531,'t-40k-2026':2241,'t-70k-2026':3774},'41a8329803699f033c5a0311c55929da7a3599f7b95597b5d547484fc9e69494':{'sz-27k-2026':933,'sz-65k-2026':2979,'sz-100k-2026':4524}}
    val=reviewed[img][k];v=(val,val);date='2026';tag='公告原图人工复核'
   elif '附图' in t:
    v=t['附图']['gainElevation'],t['附图']['lossElevation'];tag='官网路线图'
    date=next((str(x['value']) for x in t['赛事卡'] if x['name']=='startDate'),'')
   elif '表头和末行' in t:
    tab=t['表头和末行'];tag='末站或合计'
    v=next(tuple(float(j.replace(',','')) for j in row[3:5]) for row in reversed(tab[1:]) if row[3] and row[4])
   else:v=t['elevationGain'],t['elevationLoss'];tag='组别页'
  if v and v!=(up,down):decision='标签不符'
  if not decision and ('2027' in date or (k in first and 'lines' not in t and str(r['年份']) not in date)) and not r.get('补充证据'):decision='需核对网页届次'
  if decision=='需核对网页届次':
   doc=ET.parse(str(root/r['文件']),ET.XMLParser(resolve_entities=False,no_network=True))
   names=[x.text or '' for path in ('.//{*}metadata/{*}name','.//{*}trk/{*}name','.//{*}rte/{*}name') for x in doc.findall(path)]
   if any(str(r['年份']) in n for n in names):decision='';tag+='，GPX内名称核年'
  if r['范围']=='预告':decision='2027预告'
  a[k]=dict(编号=k,资料=tag,页面日期=date,爬升米=up,下降米=down,数值复核='存档一致' if v==(up,down) else '待核',届次标记='页面年份差异' if date and str(r['年份']) not in date else '未标年' if not date else '同年',复核=decision)
 return a
if __name__=='__main__':
 a=verify();print(Counter(t['复核'] for t in a.values()),Counter(t['届次标记'] for t in a.values()))
 print([k for k,t in a.items() if t['复核']=='标签不符'])
~~~~~

## 早期/工具/verify.py

原文 SHA-256 121bccf03653b172345d61c4aeef4c4b8b4fd10f8e335d786e586aafdc676f70

~~~~~python
"""Read-only integrity and portability checks. Run after audit.py."""
from geo import *
from labels import verify
import zipfile
work=root/'高程研究'
def verify_all():
 s=json.loads(read('汇总.json'));rows=idx()
 assert s['已验证']==s['瓦片总数'] and not s['校验异常']
 assert s['总数']==len(rows)
 labels=verify()
 assert all(x['数值复核']=='存档一致' for x in labels.values())
 allrows=json.loads(read(root/'index.json'))
 assert len(allrows)==len({r['文件'].casefold() for r in allrows})==len({r['编号'] for r in allrows})
 md=read(root/'赛事轨迹索引.md')
 cs=list(csv.DictReader((root/'index.csv').open(encoding='utf-8-sig')))
 assert len(allrows)==len(cs)
 assert read(root/'SHA256SUMS.txt').splitlines()==[r['sha256']+'  '+r['文件'] for r in allrows]
 for r,c in zip(allrows,cs):
  for k in ['编号','范围','年份','文件','sha256','官方累计爬升米','官方累计下降米']:assert str(r[k])==c[k]
  p=root/r['文件']
  assert p.resolve()==p and p.is_relative_to(root) and sha(p)==r['sha256'],p
  assert '](<'+r['文件']+'>)' in md,r['编号']
 for p in [root/'赛事轨迹索引.md',work/'研究进度.md']:
  for href in re.findall(r'\]\(<?([^)>]+)',read(p)):
   if not href.startswith(('https:','http:','#')):assert (p.parent/href).exists(),href
 tiles=list(csv.DictReader(P('瓦片状态.csv').open(encoding='utf-8-sig')))
 assert len(tiles)==s['瓦片总数']
 edges={};checks=0;unequal=[]
 for t in tiles:
  p=root/t['文件']
  assert p.resolve()==p and p.is_relative_to(work) and t['状态']=='已校验'
  assert sha(p)==t['sha256']==read(str(p)+'.sha256').strip(),p
  if t['产品']=='nasadem-hgt-v001':
   with Image.open(p) as img:
    a=np.array(img)
    edges[int(t['经度']),int(t['纬度'])]=[z.copy() for z in [a[:,0],a[:,-1],a[0,:],a[-1,:]]]
 for (x,y),v in edges.items():
  for other,i,j in [((x+1,y),1,0),((x,y+1),2,3)]:
   if other not in edges:continue
   checks+=1
   if not np.array_equal(v[i],edges[other][j]):unequal.append([x,y,*other,int(sum(v[i]!=edges[other][j]))])
 for p in work.rglob('*'):
  assert p.resolve()==p,p
  if p.suffix=='.py':assert not re.search(r'(?i)[A-Z]:[/\\](?!/)',read(p)),p
 assert not list(work.rglob('*.part'))
 print(dict(files=len(allrows),candidates=len(rows),tiles=len(tiles),nasadem_edges=checks,edge_differences=unequal))
if __name__=='__main__':verify_all()
~~~~~

## 早期/并行诊断-01/new_ground_agent/audit52.py

同文位置 后期/new_ground_agent/audit52.py

原文 SHA-256 b088481a7e5a1dbb31c440eebab90e02ff37e2886fe9f2f9407c9146234bb255

~~~~~python
"""Read-only loader, grouping and hashing audit. No training or old reference arrays."""
from load52 import *
from collections import Counter
from verify import oldpoints
from common87 import index87
from input224 import fetch224
def audit(expected):
 doc=manifest(expected)
 spec=load(H/'空间冻结140.json');base=load(H/'扩域入选340.json')
 ids=[z['test'][:]for z in spec['splits']]
 for dst,src in zip(spec['parts'],base['parts'],strict=True):dst.extend(src)
 spec['rows'].extend(base['extra'])
 _,pts=oldpoints();extra=growth52(spec,pts,expected)
 assert len(spec['rows'])==len(pts)==1859 and len(extra)==52 and [z['test']for z in spec['splits']]==ids
 r=spec['rows'][1807:];assert r==doc['extra'] and not doc['excluded'] and not doc['enabled']
 assert len({x['key']for x in spec['rows']})==1859
 assert all(not set(ids[j])&extra.keys() for j in range(10))
 assert sorted(sum(doc['parts'],[]))==list(range(1807,1859))
 assert len({x['group']for x in r})==11
 assigned={i:k for k,ids0 in enumerate(doc['parts'])for i in ids0}
 assert len({(assigned[v['idx']],v['group'])for v in r})==11
 assert all(v['window_m']>5300 and not v['window_grid'] for v in r)
 assert sum(len(v['segments'])>1 for v in r)==1
 assert all((v['origin']in ('NZ','FR'))==(v['reference_mode']=='native_to_80')for v in r)
 tiles={v['路径']:v for v in index87('资源',150)if v['类别']=='JAXA' and v['产品版本']=='aw3d30-v3.2'}
 rd=lib.Reader(tiles,'JAXA')
 for v in r:
  i=v['idx'];h,z=extra[i]
  assert np.array_equal(h,fetch224(pts[i],rd))
  assert lib.classify(v['km'],z)==v['level']
  m=len(z)-1;ds=v['km']*1000/m;d=np.diff(z)
  assert abs(d.clip(min=0).sum()-(-d).clip(min=0).sum()-z[-1]+z[0])<1e-6
  assert abs(np.hypot(ds,d).sum()-np.hypot(ds,np.diff(z[::-1])).sum())<1e-6
 assert {k:tiles[k]['SHA256']for k in rd.used}==doc['assets']
 for src in ['NZ','US','JP','FR']:
  a=[x for x in r if x['origin']==src]
  print(src,'total',len(a),'families',len({x['group']for x in a}),'short',sum(x['km']<10 for x in a),'levels',dict(Counter(x['level']for x in a)),'gap_over200',sum(x['over200']for x in a),'gap_over200_short',sum(x['km']<10 and x['over200']for x in a))
 print('historical',1807,'new',len(extra),'parts',list(map(len,doc['parts'])),'10m',sum(len(z)for h,z in extra.values()),'20m',sum(h.shape[1]for h,z in extra.values()))
 print('success',expected)
if __name__=='__main__':audit(sys.argv[1])
~~~~~

## 早期/并行诊断-01/new_ground_agent/audit_external.py

同文位置 后期/new_ground_agent/audit_external.py

原文 SHA-256 9f47c33fd492785497ed48bea8cb387e64f71acd9a2464ec3ecd5c2fafcefcea

~~~~~python
"""Independent cardinality, symmetric grouping, weighted quantile and source-lock checks."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
from math import isclose
import hashlib,sys,json,csv
N=Path(__file__).resolve().parent;H=N.parent
def file(base,k,h):
 f=base/k;assert f.resolve()==f and f.parent==base and hashlib.sha256(f.read_bytes()).hexdigest()==h
 return f
def table(name):return list(csv.DictReader((N/(name+'.csv')).open(encoding='utf-8-sig')))
def check(expected):
 r=json.loads(file(N,'外区结果.json',expected).read_bytes())
 assert not r['formal']and r['development_only']
 doc=json.loads(file(N,'外区双源封存.json',r['dual']).read_bytes())
 assert doc['plan']==r['plan'] and len(doc['files'])==2
 plan=json.loads(file(N,'外区预登记.json',r['plan']).read_bytes())
 file(N,'外区对照设计.md',plan['design'])
 for k,h in (r['files']|r['code']).items():file(N,k,h)
 for k,h in doc['files'].items():
  item=json.loads(file(N,k,h).read_bytes());assert item['plan']==r['plan']
  for name,fh in item['prev'].items():file(H,name,fh)
  for name,fh in item['files'].items():file(N,name,fh)
 obs=table('各折各种子');by=defaultdict(list)
 for t in obs:
  by[t['key'],t['model'],t['dem'],t['seed']].append(t)
  assert abs(max(abs(float(t['du'])),abs(float(t['dd'])))-float(t['E']))<1.e-8
  assert float(t['wgs3_km'])>=float(t['wgs2_km'])-1.e-9 and float(t['reverse'])<1.e-5
 assert all(len(m)==10 and len({t['j']for t in m})==10 for m in by.values())
 rows=table('逐线汇总');seed=table('逐种子中位');fold=table('逐折中位')
 assert len(seed)==len(by)==3*len(rows)and len(fold)==len(rows)*10
 for t in seed:
  a=by[t['key'],t['model'],t['dem'],t['seed']]
  assert median(float(v['rate'])for v in a)==float(t['rate'])
 for t in rows:
  a=[v for v in seed if all(v[k]==t[k] for k in ('dem','key','model'))]
  assert median(float(v['E'])for v in a)==float(t['E'])
 summary=table('分层')
 for s in summary:
  if s['layer']!='常规':continue
  source=rows if s['seed']==s['j']=='median'else fold if s['seed']=='median'else seed
  a=[t for t in source if t['level']=='常规'and all(t[k]==s[k]for k in ('dem','model','seed','j'))]
  families=Counter(v['group']for v in a);w=0
  for v in sorted(a,key=lambda v:float(v['pct'])):
   w+=1/(len(families)*families[v['group']])
   if w>=.9-1e-10:break
  assert len(a)==int(s['routes'])and len(families)==int(s['families']) and isclose(float(v['pct']),float(s['pct_p90']),abs_tol=1e-9)
 print('external review pass',len(obs),'profiles',len(rows),'medians',len(summary),'strata and fold summaries',expected)
if __name__=='__main__':check(sys.argv[1])
~~~~~

## 早期/并行诊断-01/new_ground_agent/build52.py

同文位置 后期/new_ground_agent/build52.py

原文 SHA-256 60ee807bd91542debb69953537f7d0f799babd3ff4f60b7a88da75b88c6ba076

~~~~~python
"""Build the independently registered optional supplement from public development references."""
from load52 import *
from verify import LOCK,oldpoints,need,inventory,put
from input224 import fetch224
from common87 import index87,read,registry87,fixed87
from windows68 import mesh68,cart,code68,cKDTree
from collections import Counter,defaultdict
from urllib.parse import urlparse
import unicodedata
DESIGN='88b5880f1f69627f75742787cc1a13506d1dd9d28fb72610e1623beaa83dcdfc'
INVENTORY='ddd17c3a0612e6532b713b7488e7039cbd09710589ac3e99b99093ad4301b368'
PINS={**LOCK,
 '空间登记533.json':'469f3404a16b279080475bb24ce90dc24bec22ad0503778775523e3e584157a2',
 '设计74.md':'9133af41f93981e374779032cc2dacf4e9592ac94b3c1130d291366c08378a32',
 '设计77.md':'2d6985dbb81b0211e78be01297e88af126b27db57482e3198b00144ce119f16d',
 '设计124.md':'8c0e205f0218ec9d55f0c12701e4b74592d51ce4cdb7789af8413561a3fdb056',
 '设计533.md':'70478f91d720b700e934161ec87f17913b62373fe3c9a9a48e2e2ba976f659bb',
 'input224.py':'a3e22efa964dab158a97f9f073ff9197bcdea739b358354f66c3ce5624160194',
 '新西兰步道关联187.json':'0ed37a5dfc73ba1842abf8c21d17ca4e661e4f6e22bfca153b263edd80a549e2',
 '扩区登记282.json':'d41722518643ea1ab11be399b9a914cddc9829b1652db9aa4c8411f7fd4f0024',
 '空间冻结140.json':'e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65',
 '日本空间77.csv':'fb706f4cd82735672c6c57a6c56e4b745aebf85518f0824e38cf0b0c708aae50',
 '美国隔离74.csv':'887084343865bea8532bf89a9f64836fd12de5f94f7e803985f6c210abf3ae5a',
 '新西兰隔离124.csv':'52e9446065dfa0a8ef8dbf0c1b5d21672a9a8285dd7a59cc55a997dc52a11ce4'}
def token(s):
 return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())
def initial():
 assert __debug__
 for k,h in PINS.items():check_file(H,k,h)
 check_file(N,'设计.md',DESIGN);check_file(N,'verify.json',INVENTORY)
 a=load(N/'verify.json');assert a['root']==ROOT87 and a['stage']==150
 selected=[r for r in a['rows']if r['country']in ('NZ','US','JP','FR')]
 assert Counter(r['country']for r in selected)==Counter(NZ=26,US=8,JP=12,FR=6)
 assert len({r['sha']for r in selected})==len({r['version']for r in selected})==52
 rec=load(H/'新西兰步道回查201.json')
 assert rec['stage']==126 and rec['base']==ROOT87 and rec['doc']==PINS['新西兰步道关联187.json']
 assert load(H/'新西兰步道关联187.json')['auth']==PINS['新西兰步道判定187.json']
 assert '第一条 Vertical Ascent，第二条 HIKE OUT 2' in (H/'设计74.md').read_text('utf8')
 ground={'空间登记533.json':PINS['空间登记533.json']}
 for n in ('美国回放结果74.json','日本回放结果77.json','新西兰步道判定187.json'):
  for fn,h in load(H/n)['files'].items():
   if fn.endswith('.npz'):check_file(H,fn,h);ground[fn]=h
 return selected,ground
def windows():
 f=fixed87(15,'窗口68.npz');assert sha(f)=='177e4d4d590f7e20a7a77f79ecb7957594078ed666e13881bff5010060802916'
 with np.load(f,allow_pickle=False)as arc:cc=arc['center']
 assert len(cc)==95942
 codes=set()
 for i in range(0,len(cc),2000):
  seg=cc[i:i+2000]
  for x in [seg,lib.rc.m.moved(seg,-3,6)]:codes.update(np.unique(code68(cart(mesh68(x).reshape(-1,2)))))
 return cKDTree(cart(cc)),codes
def check_old(r):
 g=r['prev'];src=r['origin']
 if src=='NZ':
  a,=[v for v in read(H/'新西兰隔离124.csv') if v['key']==r['key']]
  assert a['source']==r['raw'] and a['independent']=='1' and a['repeat']=='0' and a['group']==g
 if src=='US' or src=='JP':
  field,name,ok=('group','美国隔离74.csv','admit') if src=='US' else ('cluster','日本空间77.csv','allowed')
  a,=[s for s in read(H/name)if s['scope']=='all' and s[field]==g.split('/',1)[1]]
  assert a[ok]=='1'and a['grid']==a['windows']=='0'and float(a['window_m'])>5300.
 if src=='FR':
  a=load(H/'空间登记533.json');assert a['eligibility']['VCO']['future']==list(range(10))
  assert a['rows'][r['key']]['family']=='VCO'
def split(selected):
 rows,by,old,_,_=inventory();org={token(r['赛事或发布机构']) for r in rows if r['SHA256']in old}
 reg={r['版本ID']:r for r in rows}
 docs={r['版本ID']:r for r in index87('运动证据',150)if r['版本ID']=='21202c47662265355954-01'}
 segments=defaultdict(list)
 for v in index87('轨迹分段',150):segments[v['版本ID']].append(v)
 labels,pts=oldpoints();keys={v['key']for v in labels};allxy=np.vstack(pts);xyz=cart(allxy);idx=cKDTree(xyz)
 mesh=set(code68(xyz));ll=lib.cells16(allxy)
 win,win_cells=windows()
 print('verified',len(labels),'historical lines and',win.n,'window centers',flush=True)
 cloud=defaultdict(list);bad=defaultdict(list);records=[];stations={}
 for v in selected:
  sid=v['version'];r=reg[sid];src=v['country'];g=v['group'];k=v['key']
  assert k not in keys and r['SHA256']==v['sha'] and r['赛事或发布机构']==v['org']
  assert r['来源类型']==('赛事原版'if src in ('JP','US')else'公共步道')
  assert v['sha']not in old and token(v['org'])not in org
  rec=dict(key=k,raw=v['sha'],version=sid,origin=src,prev=g,path=r['目标路径'],org=v['org'],source=v.get('file','空间登记533.json'),
           field=v.get('field',k),reference_mode='native_to_80' if src in ('NZ','FR')else'already_80',n=v['station_count'],km=v['km'],route_evidence=r.get('运动证据ID'))
  f=S.locate(rec['path']);seg=lib.single.segments(f)[0];rec['km']=float(lib.single.dist(seg)[-1]/1000.)
  assert abs(v['km']-rec['km'])<1.e-6
  check_old(rec);q,full,summary=geometry(rec)
  assert len(summary)==len(segments[sid]),(k,len(summary),len(segments[sid]))
  for u,t in zip(summary,segments[sid],strict=True):
   assert t['路线摘要']==rec['raw'] and (u['track'],u['segment'],u['points'])==(t['轨迹号'],t['段号'],t['点数'])
  if len(summary)>1:
   ev=docs[sid];assert ev['运动证据ID']==rec['route_evidence'] and ev['SHA256']==rec['raw']
   assert r['下载线索']=='https://www.daybreakracing.com/s/Bachelor_Ascent_2026_5K_alt_course.gpx'
   assert all(s['来源']==r['证据页'] for s in ev['证据'])
   assert all(any(tok in x['摘录']for x in ev['证据'])for tok in ('Alternate 5K Course','point-to-point vertical ascent race'))
   rec['official_page']=r['证据页'];rec['excluded_track']=2
  rec.update(segments=summary,over200=summary[0]['max_gap_m']>200,geometry_sha=digest(q))
  stations[k]=q;cloud[g].append(full);records.append(rec)
  if summary[0]['max_gap_m']>500:bad[g].append('max_gap')
 groups={};close={k:{k}for k in cloud}
 cloud={k:np.vstack(z)for k,z in cloud.items()}
 for g,xy in cloud.items():
  x=cart(xy);a=set(code68(x));b=lib.cells16(xy)
  # Exact global minimum using an upper bound from a probe and the enclosing radius.
  def minimum(tree):
   d,_=tree.query(x[0]);rad=np.linalg.norm(x-x[0],axis=1).max()+1.
   mask=np.linalg.norm(tree.data-x[0],axis=1)<rad+d
   return float(np.min(cKDTree(x).query(tree.data[mask])[0]))
  gap=minimum(idx);w=minimum(win);e=len(a&mesh);c=len(b&ll);wc=len(a&win_cells)
  groups[g]=dict(gap=gap,ecef=e,cell=c,window_m=w,window_grid=wc)
  if gap<=5100 or e or c or w<=5300 or wc:bad[g].append('spatial')
  for other,seq in cloud.items():
   if other>=g:continue
   y=cart(seq)
   if set(code68(y))&a or lib.cells16(seq)&b or np.any(np.isfinite(cKDTree(x).query(y,distance_upper_bound=5100.001)[0])):
    merged=close[g]|close[other]
    for k in merged:close[k]=merged
  print(g,'gap',round(gap),'windows',round(w),'cells',e,c,wc,flush=True)
 for v in records:
  g=v['prev'];v.update(groups[g],group='candidate52/'+min(close[g]))
 return records,stations,groups,close,bad
def evidence(records,stations):
 assets={v['路径']:v for v in index87('资源',150)}
 required={v['version']for v in records};links=defaultdict(dict)
 for v in index87('路线资源',150):
  if v['版本ID']not in required:continue
  k=v['资源路径'];a=assets[k]
  if a['类别']!='独立测绘':continue
  assert a['SHA256']==v['资源摘要'];links[v['版本ID']][k]=v
 checked={};reg=registry87(150)
 nz=load(H/'新西兰步道关联187.json');maps=load(H/'新西兰步道判定187.json')['products']
 look={v['key']:v for v in nz['rows']}
 for v in records:
  src=v['origin'];sid=v['version'];key=v['key'];q=stations[key];linked=links[sid]
  assert linked
  if src=='NZ':
   item=look[key];survey=str(item['survey']);cr=maps[survey]
   assert item['version']==sid and item['sha']==v['raw'] and not item['gaps'] and len(linked)==item['pieces']
   assert cr['credit'] and cr['providers'] and cr['url'].startswith('https://nz-elevation.s3.ap-southeast-2.amazonaws.com/')
   v['survey_id']=survey
  for path,rel in linked.items():
   a=assets[path]
   assert rel['路线摘要']==v['raw'] and a['产品']==dict(FR='RGE-ALTI',NZ='LiDAR-DEM-1m',US='3DEP',JP='DEM-z14')[src]
   if src=='NZ':
    assert a['来源'].startswith(cr['url'].removesuffix('collection.json')) and a['SHA256']==nz['resources'][Path(path).name]
   if path in checked:continue
   f=S.locate(path);assert f.resolve()==f and sha(f)==a['SHA256'] and f.stat().st_size==a['字节数']
   checked[path]=a['SHA256']
  v['resource_count']=len(linked)
  v['resource_set_sha']=hashlib.sha256('\n'.join(path+' '+checked[path]for path in sorted(linked)).encode()).hexdigest()
  z=reference(v,q)
  if src!='NZ':
   tiles={k:reg[src,k]for k in need(q,src)}
   assert all(r['路径']in linked for r in tiles.values())
   native,_=ground68(q,src,tiles);back,_=ground68(q[::-1],src,tiles)
   np.testing.assert_allclose(native,back[::-1],rtol=0,atol=1.e-7)
   assert np.array_equal(z,lib.ref(native,80)),key
  v.update(refhash=digest(z),level=lib.classify(v['km'],z))
 assert len({Path(k).name for k in checked if assets[k]['产品']=='LiDAR-DEM-1m'})==714
 counts=Counter(assets[k]['产品']for k in checked)
 print('verified native blocks',counts,flush=True)
 return dict(unique=dict(counts),total=sum(counts.values()),links=sum(len(x)for x in links.values()))
def build():
 selected,ground=initial()
 records,stations,groups,close,bad=split(selected)
 proof=evidence(records,stations)
 tiles={r['路径']:r for r in index87('资源',150)if r['类别']=='JAXA'and r['产品版本']=='aw3d30-v3.2'}
 rd=lib.Reader(tiles,'JAXA');out={}
 for i,v in enumerate(records):
  g=v['prev'];q=stations[v['key']][::2]
  h=fetch224(q,rd)
  if h is None:bad[g].append('protected');continue
  assert h.shape==(9,len(q)) and np.isfinite(h).all() and not rd.gaps
  assert np.array_equal(h,fetch224(q[::-1],rd)[:,::-1])
  out[v['key']]=h;v.update(input_sha=digest(h),inputs=CHANNELS)
 data={};chosen=[];excluded=[]
 for v in records:
  issues=sorted({s for g in close[v['prev']]for s in bad.get(g,[])})
  if issues:excluded.append(dict(v,issues=issues));continue
  i=1807+len(chosen);chosen.append(dict(v,slot=i,idx=i));data['h'+str(i)]=out[v['key']]
 c=Counter(v['group']for v in chosen);parts=[[] for _ in range(10)]
 for g in sorted(c,key=lambda k:(-c[k],k)):min(parts,key=len).extend(v['idx']for v in chosen if v['group']==g)
 assets={k:tiles[k]['SHA256']for k in sorted(rd.used)}
 for k,h in assets.items():assert sha(S.locate(k))==h
 f=N/CHANNELS
 assert f.resolve()==f
 if not f.exists():
  with f.open('xb')as stream:np.savez(stream,**data)
 with np.load(f,allow_pickle=False)as ar:assert set(ar.files)==set(data)and all(np.array_equal(ar[k],d)for k,d in data.items())
 code={fn:sha(N/fn)for fn in ('screen.py','verify.py','build52.py','load52.py','设计.md','verify.json')}
 pins=PINS|{fn:sha(H/fn)for fn in ('common87.py','survey68.py','windows68.py','space140.py')}
 doc=dict(mode='train_only_prescreen',enabled=False,base=ROOT87,stage=150,prior=1807,space=PINS['空间冻结140.json'],pins=pins,ground=ground,
          code=code,assets=assets,proof=proof,files={CHANNELS:sha(f)},extra=chosen,excluded=excluded,groups=groups,parts=parts)
 put(ROOT_NAME,doc)
 print('ready',len(chosen),'families',len(c),'short',sum(v['km']<10 for v in chosen),'rejected',len(excluded),'assets',len(assets),sha(N/ROOT_NAME))
if __name__=='__main__':build()
~~~~~

## 早期/并行诊断-01/new_ground_agent/external_metrics.py

同文位置 后期/new_ground_agent/external_metrics.py

原文 SHA-256 f3ae69270ab12fc87e59a3f41ed73c7274fe2a287ff3c823ddbbd19f0fb665ae

~~~~~python
"""Post-seal only. Same-profile 20m prediction and 10m reference distance, ascent and station errors."""
from load52 import *
from common87 import read,index87,direction,fixed87,group87,q87
from geo58 import axes,measures
from collections import Counter,defaultdict
from itertools import groupby
import csv,io
def write_table(name,rows):
 f=N/name;assert f.resolve()==f and rows
 buf=io.StringIO(newline='');wr=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
 wr.writeheader();wr.writerows(rows);contents=buf.getvalue().encode('utf-8-sig')
 if not f.exists():
  with f.open('xb')as dest:dest.write(contents)
 assert f.read_bytes()==contents,name
 return sha(f)
def references(doc):
 # Version-specific official announcements are never substituted when absent.
 f=check_file(H,'步道原件529.json','cde0cc59941244a78c49c8ff41ef889e4a10a35c11b78e1c3c4081c2364cfde2')
 via={r['key']:r for r in load(f)['routes']if r['body']}
 usfile=check_file(H,'美国地面74.csv',load(H/'美国回放结果74.json')['files']['美国地面74.csv'])
 jpfile=check_file(H,'日本地面77.csv',load(H/'日本回放结果77.json')['files']['日本地面77.csv'])
 past={r['key']:r for f in (usfile,jpfile)for r in read(f)}
 hard={r['key']for r in read(fixed87(15,'固定困难65.csv'))};assert len(hard)==87
 assert not hard.intersection(r['key']for r in doc['extra'])
 ids={r['version']for r in doc['extra']}
 ann=defaultdict(list)
 for item in index87('公布数据',150):
  if item['版本ID']in ids:ann[item['版本ID']].append(item)
 bank={};summary=[]
 for r in doc['extra']:
  k=r['key'];q,_,_=geometry(r);assert digest(q)==r['geometry_sha']
  z=reference(r,q);assert digest(z)==r['refhash']
  km=r['km'];path=S.locate(r['path']);seg=lib.single.segments(path)[0];axis=axes(seg,km)
  a,b,c,d=measures(axis,z);u,v=direction(z)
  assert abs(a-km)<1e-8 and lib.classify(km,z)==r['level']
  origin=r['origin'];s=r['version'];pub=up=down=None
  status='无可确认的同版本公告'
  if origin=='FR':
   info=via[k];assert info['body']==r['raw']
   pub,up,down=info['length']*.001,info['up'],info['down']
   status='同版步道发布值529'
  elif origin in ('US','JP'):
   old=past[k];assert old['version']==s and old['sha']==r['raw']
   if origin=='US':
    assert old['announcement']=='不配对';status='按74保留异版或缺证，未配对'
   else:
    if int(old['matched_km']):pub=float(old['published_km']);status='同版公告77'
    if old['role']!='100 Mile':
     if old['up_count']=='1':up=float(old['published_up'])
     if old['down_count']=='1':down=float(old['published_down'])
  rec=dict(key=k,version=s,origin=origin,group=r['group'],km=km,length='short'if km<10 else'medium'if km<30 else'long',level=r['level'],
           hard87=int(k in hard),over200=int(r['over200']),maxgap_m=r['segments'][0]['max_gap_m'],points=r['segments'][0]['points'],
           t10=len(z),t20=len(q[::2]),up_gold=u,down_gold=v,sphere2_km=a,wgs2_km=b,sphere3_gold_km=c,wgs3_gold_km=d,
           wgs2_minus_gold3_m=(b-d)*1000,official_km=pub,official_up=up,official_down=down,pairing=status,
           indexed_records=len(ann[s]),wgs2_minus_official_m=None if pub is None else (b-pub)*1000,
           gold3_minus_official_m=None if pub is None else(d-pub)*1000,gold_up_minus_official_m=None if up is None else u-up,
           gold_down_minus_official_m=None if down is None else v-down)
  summary.append(rec)
  bank[k]=(axis,z,rec)
 return bank,summary
def evaluate(profile,base):
 axis,gold,r=base
 z=profile;assert np.isfinite(z).all() and 2*len(z)-1==len(gold)
 u,d=direction(z);du=u-r['up_gold'];dd=d-r['down_gold'];E=max(abs(du),abs(dd))
 mean=.5*(r['up_gold']+r['down_gold']);km=r['km'];a,b,c,w=measures(axis,z)
 assert abs(a-km)<1.e-8 and c>=a-1.e-9 and w>=b-1.e-9 and abs(z[-1]-z[0]-u+d)<1.e-6
 diff=z-gold[::2];med=np.median(diff);true=np.abs(diff-med)
 seg=lib.blocks(z,25)-lib.blocks(gold,50)
 np.testing.assert_allclose(seg.sum(0),[du,dd],atol=1e-6,rtol=0)
 local=np.max(np.abs(seg),axis=1)
 d3=(w-r['wgs3_gold_km'])*1000
 return dict(up=u,down=d,du=du,dd=dd,E=E,pct=100*E/mean if mean>1.e-8 else None,rate=E/km,
             sphere2_km=a,wgs2_km=b,sphere3_km=c,wgs3_km=w,wgs3_minus_gold_m=d3,d3_mkm=abs(d3)/km,
             height_bias_m=med,height_mae_m=float(np.mean(abs(diff))),centered_mae_m=float(np.mean(true)),centered_p90_m=float(np.quantile(true,.9)),
             block_m=float(np.mean(local)),block_p90_m=float(np.quantile(local,.9)),block_peak_m=float(np.max(local)),block_index0=int(np.argmax(local)),
             wgs3_minus_official_m=None if r['official_km']is None else(w-r['official_km'])*1000,
             up_minus_official_m=None if r['official_up']is None else u-r['official_up'],
             down_minus_official_m=None if r['official_down']is None else d-r['official_down'])
def summary_keys(row):
 return {k:row[k]for k in ('dem','key','model','group','origin','km','length','level','hard87','over200')}
def median_rows(rows,col):
 def key(v):return (v['dem'],v['model'],v['key'],v[col] if col else 'both')
 out=[]
 for _,members in groupby(sorted(rows,key=key),key=key):
  a=list(members);q=a[0];r=summary_keys(q)
  r.update(j=q['j'] if col=='j'else 'median',seed=q['seed']if col=='seed'else'median')
  for k in ('up','down','du','dd','E','pct','rate','sphere2_km','wgs2_km','sphere3_km','wgs3_km','wgs3_minus_gold_m','d3_mkm',
            'height_bias_m','height_mae_m','centered_mae_m','centered_p90_m','block_m','block_p90_m','block_peak_m',
            'wgs3_minus_official_m','up_minus_official_m','down_minus_official_m'):
   if q[k]is None:assert all(v[k]is None for v in a);r[k]=None
   else:r[k]=float(np.median([v[k]for v in a]))
  out.append(r)
 return out
def strata(r):
 yield '全部';yield r['level'];yield r['origin'];yield r['group'];yield r['length']
 yield 'gap>200'if r['over200']else'gap<=200'
 if r['level']=='常规':
  yield '常规'+r['length'];yield '常规'+r['origin'];yield '常规gap>200'if r['over200']else'常规gap<=200'
def aggregate(rows):
 groups=defaultdict(list)
 for r in rows:
  for name in strata(r):groups[r['dem'],r['model'],r['seed'],r['j'],name].append(r)
 report=[]
 for (dem,m,s,j,label),a in groups.items():
  w,n=group87(a);w=w/w.sum()
  title=dict(dem=dem,model=m,seed=s,j=j,layer=label,routes=len(a),families=n)
  for field in ('pct','E','rate','centered_mae_m','block_m','d3_mkm','du','dd'):
   values=np.asarray([v[field]for v in a],dtype=float)
   avg=tail=None
   if np.isfinite(values).all():
    avg=float(w@values);tail=q87(values,w)
   title[field+'_mean']=avg;title[field+'_p90']=tail
  report.append(title)
 return report
~~~~~

## 早期/并行诊断-01/new_ground_agent/gap_audit.py

同文位置 后期/new_ground_agent/gap_audit.py

原文 SHA-256 2dd5620b1f793149cf1167099dc59cca30cc40d33a7bf81cca57282827286a14

~~~~~python
"""Exploratory only. Same-line contrast of 500 m blocks touching sparse edges."""
from grade_external import *
def classify(r):
 src=S.locate(r['path']);root=xml.parse(str(src),xml.XMLParser(no_network=True,resolve_entities=False))
 xy=np.array([(float(t.attrib['lon']),float(t.attrib['lat']))for t in root.findall('.//{*}trkseg')[0].findall('{*}trkpt')])
 axis=lib.single.dist(xy);breaks=np.linspace(0,axis[-1],r['n'])
 edges=np.r_[breaks[:-1:50],axis[-1]];miss=np.zeros(len(edges)-1)
 for i in np.flatnonzero(np.diff(axis)>200):
  miss+=np.maximum(0,np.minimum(edges[1:],axis[i+1])-np.maximum(edges[:-1],axis[i]))
 assert bool((miss>0).any())==bool(r['over200'])
 return miss
def main():
 f=check_file(N,'外区结果.json','0857e15855d7abef1df1bd0eeb0f36d60e5aa876a64535c007209435943aecf8');res=load(f)
 proof=locked(res['dual']);h=read(check_file(N,'外区困难.csv',res['files']['外区困难.csv']))
 hard={v['key']for v in h if v['dem']=='JAXA'and v['all_seeds_both_over6']=='1'}
 assert len(hard)==8
 doc=manifest(SOURCE);summary=[];blocks=[];pack=proof['JAXA']
 with ExitStack()as stack:
  src={prior:stack.enter_context(np.load(root/next(iter(pack[k])),allow_pickle=False))for prior,root,k in ((True,H,'prev'),(False,N,'files'))}
  for r in doc['extra']:
   if r['level']!='常规':continue
   key=r['key'];q=geometry(r)[0];gold=lib.blocks(reference(r,q),50);over=classify(r);flag=over>0
   assert len(gold)==len(flag)
   for m in MODELS:
    z=[]
    for seed in S141:
     a=[lib.blocks(src[v['prev']][v['tag']],25)-gold for v in pack['records']if v['key']==key and v['seed']==seed and v['model']==m]
     assert len(a)==10
     z.append([np.median([np.max(abs(x),axis=1)for x in a],axis=0),np.median([x.mean(1)for x in a],axis=0)])
    e,b=np.median(np.array(z),axis=0)
    row=dict(key=key,model=m,origin=r['origin'],group=r['group'],persistent=int(key in hard),blocks=len(e),touch=int(flag.sum()))
    for label,mask in [('touch',flag),('dense',~flag)]:
     row[label+'_mae']=float(e[mask].mean())if mask.any()else None
     row[label+'_bias']=float(b[mask].mean())if mask.any()else None
    summary.append(row)
    if key in hard:
     for i in range(len(e)):
      blocks.append(dict(key=key,model=m,block0=i,sparse_m=float(over[i]),gold_up=float(gold[i,0]),gold_down=float(gold[i,1]),max_abs_error_m=float(e[i]),signed_mean_m=float(b[i])))
 for name,data in [('局部稀疏对照.csv',summary),('持续困难局部.csv',blocks)]:
  print(name,write_table(name,data))
 for m in MODELS:
  for kind in ('all','persistent'):
   a=[r for r in summary if r['model']==m and 0<r['touch']<r['blocks']and(kind=='all'or r['persistent'])]
   print(m,kind,len(a),sum(x['touch_mae']>x['dense_mae']for x in a),np.median([x['touch_mae']-x['dense_mae']for x in a]),np.median([x['touch_bias']-x['dense_bias']for x in a]))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/new_ground_agent/grade_external.py

同文位置 后期/new_ground_agent/grade_external.py

原文 SHA-256 0b17cf5149b455ce779b2998ccb97e0845be07d0c6d60c5660d1edd1f81f2e82

~~~~~python
"""Read-only dual-lock verification and external development summaries."""
from predict_external import *
from external_metrics import *
from contextlib import ExitStack
import json
PLAN='f3d97e57fa85d25fb9cee05850cf2eea3056e61d30d0997de5e7c39d31436ef5'
def locked(pin):
 duo=load(check_file(N,DUAL,pin));assert duo['plan']==PLAN
 plan=load(check_file(N,JS,PLAN))
 assert plan['code']==sha(N/'predict_external.py')and plan['source']==SOURCE and plan['design']==sha(N/'外区对照设计.md')
 assert plan['weights']==[T274,R,B] and plan['seeds']==list(S141)and plan['models']==list(MODELS) and plan['folds']==list(range(10))
 assert set(duo['files'])=={lab+'外区封存.json'for lab in LAB142}
 proof={};known={r['key']for r in plan['rows']}
 for lab in LAB142:
  fn=lab+'外区封存.json';a=load(check_file(N,fn,duo['files'][fn]))
  assert lab==a['source']and a['plan']==PLAN
  for root,k in ((N,'files'),(H,'prev')):
   for name,h in a[k].items():check_file(root,name,h)
  miss={r['key']for r in a['missing']};assert miss<=known
  assert len(a['records'])==len(known-miss)*60
  expect={(k,j,s,m)for k in known-miss for j in range(10)for s in S141 for m in MODELS}
  assert {(r['key'],r['j'],r['seed'],r['model'])for r in a['records']}==expect
  assert max(r['reverse']for r in a['records'])<1.e-5
  proof[lab]=a
 return proof
def compare(summary):
 table={(r['dem'],r['seed'],r['j'],r['layer'],r['model']):r for r in summary};out=[]
 for key,r in table.items():
  lab,s,j,layer,m=key
  if m!='274R':continue
  e=table[lab,s,j,layer,'341E'];assert r['routes']==e['routes']and r['families']==e['families']
  v={k:r[k]for k in ('dem','seed','j','layer','routes','families')}
  for col in ('pct_p90','E_mean','rate_mean','d3_mkm_mean','block_m_mean','centered_mae_m_mean'):
   v['R_'+col]=r[col];v['E_'+col]=e[col]
   v['d_'+col]=None if r[col]is None else e[col]-r[col]
  out.append(v)
 return out
def judge(diff,lab,missing):
 a={(r['seed'],r['j'],r['layer']):r for r in diff if r['dem']==lab}
 result=[]
 for seed in S141:
  def delta(layer,col):return a[seed,'median',layer]['d_'+col]
  x=dict(seed=seed,regular_p90=delta('常规','pct_p90'),regular_rate=delta('常规','rate_mean'),
       regular_short_p90=delta('常规short','pct_p90'),low_rate=delta('低','rate_mean'),challenge_p90=delta('挑战','pct_p90'),
       all_blocks=delta('全部','block_m_mean'),all_d3=delta('全部','d3_mkm_mean'))
  x['support']=not missing and x['regular_p90']<0 and x['regular_rate']<0 and max(x['regular_short_p90'],x['low_rate'],x['challenge_p90'],x['all_blocks'],x['all_d3'])<=0
  result.append(x)
 return result
def diagnostic(final,seed):
 idx={(r['dem'],r['model'],r['seed'],r['key']):r for r in seed+final};rows=[]
 for r in final:
  if r['model']!='274R':continue
  lab=r['dem'];k=r['key'];b=idx[lab,'341E','median',k]
  a=[idx[lab,m,s,k]for m in MODELS for s in S141]
  reg=r['level']=='常规';cross=reg and r['pct']>6 and b['pct']>6
  hard=reg and all(v['pct']>6 for v in a)
  mark='非常规' if not reg else '共同超6'if cross else'修回'if r['pct']>6 else'新增超6'if b['pct']>6 else'均未超6'
  t={x:r[x]for x in ('dem','key','group','origin','length','level','km','hard87','over200')}
  t.update(change=mark,both_over6=int(cross),all_seeds_both_over6=int(hard))
  for col in ('E','rate','pct','block_m','centered_mae_m','d3_mkm'):
   t['R_'+col]=r[col];t['E_'+col]=b[col];t['delta_'+col]=None if r[col]is None else b[col]-r[col]
  rows.append(t)
 return rows
def grade(pin):
 proof=locked(pin)
 doc=manifest(SOURCE)
 bank,refs=references(doc)
 rows=[];missing={lab:q['missing']for lab,q in proof.items()}
 for lab in LAB142:
  a=proof[lab]
  with ExitStack()as stack:
   packs={prior:stack.enter_context(np.load(root/next(iter(a[k])),allow_pickle=False))for prior,root,k in ((True,H,'prev'),(False,N,'files'))}
   for r in a['records']:
    k=r['key'];base=bank[k];info=base[2];z=packs[r['prev']][r['tag']]
    values=evaluate(z,base)
    assert abs(values['up']-r['up'])<1.e-6 and abs(values['down']-r['down'])<1.e-6 and abs(values['sphere3_km']*1000-r['sphere3_m'])<1.e-6
    entry=summary_keys(dict(info,dem=lab,model=r['model']));entry.update(j=r['j'],seed=r['seed'],reverse=r['reverse'],**values)
    rows.append(entry)
  print('scored',lab,len(a['records']),flush=True)
 seed=median_rows(rows,'seed');fold=median_rows(rows,'j');final=median_rows(seed,None);summary=aggregate(seed+fold+final);diff=compare(summary)
 verdict={lab:judge(diff,lab,missing[lab])for lab in LAB142}
 hard=diagnostic(final,seed)
 files={}
 for tag,records in [('参考公告',refs),('各折各种子',rows),('逐种子中位',seed),('逐折中位',fold),('逐线汇总',final),('分层',summary),('分层差异',diff),('外区困难',hard)]:
  filename=tag+'.csv';files[filename]=write_table(filename,records)
 for lab in LAB142:
  print(lab,verdict[lab]);print('changes',Counter(r['change']for r in hard if r['dem']==lab))
 print('scored lock',saveonce('外区结果.json',dict(dual=pin,code={k:sha(N/k)for k in ('external_metrics.py','grade_external.py')},plan=PLAN,
       files=files,missing=missing,verdict=verdict,development_only=True,formal=False,support=all(x['support']for x in verdict['JAXA']))))
if __name__=='__main__':grade(sys.argv[1])
~~~~~

## 早期/并行诊断-01/new_ground_agent/load52.py

同文位置 后期/new_ground_agent/load52.py

原文 SHA-256 950742717068ebae8d0d32c9701ca336e52fa625154dd8cc6c6b43592183da37

~~~~~python
"""Offline, read-only access to provisional additions. No formal/test elevation files."""
from pathlib import Path
import sys,hashlib
import numpy as np
N=Path(__file__).resolve().parent
H=N.parent
if str(H) not in sys.path:sys.path.insert(0,str(H))
from common87 import lib,S,load,sha,ROOT87
from survey68 import ground68
from windows68 import exclusion68
from lxml import etree as xml

ROOT_NAME='增量预审52.json'
CHANNELS='JAXA九列52.npz'
def digest(v):
 return hashlib.sha256(np.asarray(v,dtype='<f8').tobytes()).hexdigest()
def check_file(root,fn,h):
 f=root/fn
 assert f.resolve()==f and f.parent==root and sha(f)==h,fn
 return f
def manifest(expected=None):
 f=N/ROOT_NAME
 assert __debug__ and f.resolve()==f and (expected is None or sha(f)==expected)
 x=load(f)
 assert x['base']==ROOT87 and x['stage']==150 and not x['enabled'] and x['mode']=='train_only_prescreen'
 for k,h in (x['pins']|x['ground']).items():check_file(H,k,h)
 for k,h in (x['code']|x['files']).items():check_file(N,k,h)
 return x
def geometry(rec):
 f=S.locate(rec['path'])
 assert f.resolve()==f and sha(f)==rec['raw'] and b'<!DOCTYPE'not in f.read_bytes().upper()
 segs=lib.single.segments(f)
 root=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
 tracks=root.findall('.//{*}trk');assert not root.findall('.//{*}rte') and len(segs)==len(tracks)
 assert all(len(v.findall('{*}trkseg'))==1 for v in tracks)
 names=[v.findtext('{*}name','')for v in tracks]
 if len(tracks)>1:
  assert rec['key']=='dbr-bachelorascentvertical5kalternate-2026' and names==['Vertical Ascent','HIKE OUT 2']
  assert rec['route_evidence']=='31d79f0b5adfaf391cc699975e1a3ba9d88ca4354f76807d11630696c2c51180'
 arr=[np.array([(float(x.attrib['lon']),float(x.attrib['lat']))for x in t.findall('.//{*}trkpt')])for t in tracks]
 xy=arr[0];seg=segs[0];ds=lib.single.dist(seg);km=float(ds[-1]/1000)
 q=np.stack([np.interp(np.linspace(0,ds[-1],2*round(ds[-1]/20)+1),ds,v)for v in seg.T],axis=1)
 assert abs(km-rec['km'])<1e-7 and len(q)==rec['n'] and np.isfinite(q).all()
 full=np.vstack([xy,seg,q]);assert not exclusion68(full).any()
 return q,full,[dict(track=i+1,segment=1,points=len(v),name=names[i],selected=i==0,max_gap_m=float(np.diff(lib.single.dist(v)).max()))for i,v in enumerate(arr)]
def reference(rec,q):
 src=rec['origin']
 if src=='FR':
  row=load(H/rec['source'])['rows'][rec['key']]
  assert row['raw']==rec['raw'] and row['version']==rec['version']
  a,used=ground68(q,src,row['surface'])
  assert set(used)<=row['surface'].keys() and (a>-20.).all() and (a<5000.).all()
 else:
  with np.load(H/rec['source'],allow_pickle=False)as buf:a=buf[rec['field']]
 if rec['reference_mode']=='native_to_80':
  assert src in ('NZ','FR')
  v=lib.ref(a,80)
  np.testing.assert_allclose(v,lib.ref(a[::-1],80)[::-1],rtol=0,atol=1.e-6)
 else:
  assert src in ('US','JP') and rec['reference_mode']=='already_80'
  v=a
 assert len(v)==len(q) and np.isfinite(v).all()
 return v
def iter52(expected=None):
 doc=manifest(expected)
 with np.load(N/CHANNELS,allow_pickle=False)as archive:
  assert set(archive.files)=={'h'+str(v['slot'])for v in doc['extra']}
  for r in doc['extra']:
   q,_,info=geometry(r);assert info==r['segments'] and digest(q)==r['geometry_sha']
   pts=q[::2];h=archive['h'+str(r['slot'])];z=reference(r,q)
   assert len(z)==2*len(pts)-1==r['n'] and h.shape==(9,len(pts)) and np.isfinite(h).all()
   assert digest(h)==r['input_sha'] and digest(z)==r['refhash']
   yield r,pts,h,z
def growth52(spec,pts,expected):
 """Explicit caller decision required. Modifies only the supplied in-memory 340 lists."""
 assert __debug__ and expected and len(pts)==len(spec['rows'])==1807
 doc=manifest(expected)
 original=load(H/'空间冻结140.json');extra=load(H/'扩域入选340.json')
 assert spec['rows']==original['rows']+extra['extra']
 assert spec['parts']==[a+b for a,b in zip(original['parts'],extra['parts'],strict=True)]
 assert spec['splits']==original['splits']
 add=list(iter52(expected));assert len(add)==len(doc['extra']) and not doc['excluded']
 keep={}
 for r,pt,h,z in add:
  i=r['idx'];assert i==len(pts) and r['gap']>5100 and r['ecef']==r['cell']==0
  pts.append(pt);spec['rows'].append(r);keep[i]=(h,z)
 for old,new in zip(spec['parts'],doc['parts'],strict=True):old.extend(new)
 assert sorted(sum(spec['parts'],[]))==list(range(len(pts)))
 return keep
~~~~~

## 早期/并行诊断-01/new_ground_agent/predict_external.py

同文位置 后期/new_ground_agent/predict_external.py

原文 SHA-256 fb2fe9df6917f256ce2a280f8f2075cfdb0e7330d68bfa5d1a295afe7b78a6f3

~~~~~python
"""No reference loads. Fixed CPU-only out-of-training-group profile predictions."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
from load52 import *
from forward275 import prep275,prep225,T274,S141,LAB142,predict224,totals66,tv224,E
from forward342 import prep342
from input224 import fetch224
from common87 import index87
from time import perf_counter
DES='55062ad0efa3136dca7d1ada2b81beb8de5b40a06d064f11ea444ad5ed8d07ae'
SOURCE='8f1ca86f23ebc7e91f3e164b4c320fe789922baeb016163aa4be789dc1c97bc7'
R='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
B='c554eadfb7c8d5998b2dc8eb477c3ce11885e2398966249daaa9c54f0734e6e3'
PREV='8762a8b46959f373b492175c74f4500d9c53e7f5ed52ed9189f5a6d02384381b'
MODELS=('274R','341E')
JS='外区预登记.json'
DUAL='外区双源封存.json'
def saveonce(fn,doc):
 import json
 f=N/fn;assert f.resolve()==f
 if not f.exists():
  with f.open('x',encoding='utf8')as to:json.dump(doc,to,ensure_ascii=False,allow_nan=False,indent=1)
 assert load(f)==doc,fn
 return sha(f)
def freeze():
 assert __debug__ and os.environ['CUDA_VISIBLE_DEVICES']=='' and 'torch'not in sys.modules
 check_file(N,'外区对照设计.md',DES);check_file(N,ROOT_NAME,SOURCE)
 x=load(N/ROOT_NAME);assert x['enabled']==False and len(x['extra'])==52 and not x['excluded']and x['stage']==150
 for fn in ('load52.py',):check_file(N,fn,x['code'][fn])
 for fn,h in x['files'].items():check_file(N,fn,h)
 for fn in ('扩域入选340.json','空间冻结140.json','input224.py'):check_file(H,fn,x['pins'][fn])
 t,ta=prep225(T274);r,ra=prep275(R);b,ba=prep342(B);assert ta==ra==ba and all(len(q)==10 for q in (t,r,b))
 assert load(H/'训练登记341b.json')['base']==T274==load(H/'训练登记274.json')['base']
 check_file(H,'新线双源534.json',PREV)
 prev=load(H/'新线双源534.json');reg=load(check_file(H,'新线登记534.json',prev['reg']))
 assert reg['weights'][0]==T274 and reg['weights'][-1]==R
 for k in ('forward534.py','engine63.py','forward225.py','forward275.py'):check_file(H,k,reg['code'][k])
 rows=[{k:v[k]for k in ('key','idx','slot','version','origin','raw','n','km','path','route_evidence','geometry_sha','input_sha','group')}for v in x['extra']]
 assert len({r['key']for r in rows})==52 and len({r['group']for r in rows})==11
 assert all(r['gap']>5100 and r['ecef']==r['cell']==r['window_grid']==0 and r['window_m']>5300 for r in x['extra'])
 pins={k:sha(H/k) for k in ('plain224.py','profile66.py','engine63.py','forward225.py','input224.py','forward342.py','forward275.py')}
 plan=dict(design=DES,source=SOURCE,code=sha(N/'predict_external.py'),cpu=True,weights=[T274,R,B],prior=PREV,
           seeds=list(S141),folds=list(range(10)),models=list(MODELS),rows=rows,pins=pins)
 seal=saveonce(JS,plan)
 return plan,seal,t,r,b
def both(p,h,km,y,params,control):
 if len(y)<=51 or min(E.pair(h[0]))==0:return (y,y)
 q=dict(p=p,h=h,y=y,km=km);feats=E.features63(q,True);info=E.describe(h,y,km)
 ans=[]
 for w in params:
  rate=np.concatenate([E.perkm(q,E.forward59(a,*w,'window')[:,0]) for a in feats])
  z=E.predict(q,rate,info)
  if control:np.testing.assert_array_equal(z,E.correction63(p,h,y,km,w))
  ans.append(z)
 return ans
def runlab(lab,setup):
 plan,stamp,t,base,added=setup
 prev=load(H/'新线双源534.json');fname=lab+'新线剖面534.npz'
 history=check_file(H,fname,prev['files'][fname])
 keep={};metrics=[];missing=[];tick=perf_counter()
 if lab=='JAXA':
  src=np.load(N/CHANNELS,allow_pickle=False);seen=load(N/ROOT_NAME)['assets']
 else:
  pool={r['路径']:r for r in index87('资源',150)if r['类别']=='NASA'}
  rd=lib.Reader(pool,lab)
 with np.load(history,allow_pickle=False)as past:
  for v in plan['rows']:
   key=v['key'];km=v['km'];q,_,_=geometry(v);assert digest(q)==v['geometry_sha'];p=q[::2];i=v['idx']
   if lab=='JAXA':
    h=src['h'+str(v['slot'])];assert digest(h)==v['input_sha']
   else:
    try:h=fetch224(p,rd)
    except (ValueError,KeyError,FileNotFoundError)as err:
     missing.append(dict(key=key,reason=type(err).__name__,tiles=sorted(map(str,rd.gaps))));continue
    if h is None or rd.gaps:
     missing.append(dict(key=key,reason='protected_or_missing'));continue
    np.testing.assert_array_equal(h,fetch224(p[::-1],rd)[:,::-1])
   assert h.shape==(9,len(p))and np.isfinite(h).all()
   for j in range(10):
    for seed in S141:
     net=t[j]['T',seed];weights=(base[j][f'274Rs{seed}'],added[j][f'341Es{seed}'])
     def infer(p,h):
      first=predict224(p,h,km,net,'T')
      return both(p,h,km,first,weights,j==0 and seed==S141[0])
     front=infer(p,h);back=infer(p[::-1],h[:,::-1])
     for m,z,b in zip(MODELS,front,back,strict=True):
      a1=totals66(z,km*1000);a2=totals66(b,km*1000)
      gap=float(max(np.max(abs(z-b[::-1])),np.max(abs(a1-a2[[1,0,2]]))))
      assert np.isfinite(z).all()and gap<1.e-5 and np.array_equal(z[[0,-1]],h[0,[0,-1]])and tv224(z)<=tv224(h[0])+1.e-6
      assert abs(a1[0]-a1[1]-z[-1]+z[0])<1.e-6 and a1[2]>=km*1000.-1.e-6
      existing=v['origin']=='FR'and m=='274R'
      tag=f'{key}_R_{j}_{seed}'if existing else f'{i}_{m}_{j}_{seed}'
      if existing:np.testing.assert_array_equal(z,past[tag])
      else:keep[tag]=z
      metrics.append(dict(key=key,tag=tag,model=m,j=j,seed=seed,prev=existing,reverse=gap,up=a1[0],down=a1[1],sphere3_m=a1[2]))
   if (i-1807)%4==0:print(lab,'processed',i-1806,'profiles',len(metrics),'sec',round(perf_counter()-tick,1),flush=True)
 if lab=='NASA':seen={k:pool[k]['SHA256']for k in sorted(rd.used)}
 else:src.close()
 for k,h in seen.items():assert sha(S.locate(k))==h
 assert len(metrics)==(52-len(missing))*60
 out=lab+'外区剖面.npz';f=N/out;assert f.resolve()==f
 if not f.exists():
  with f.open('xb')as dest:np.savez(dest,**keep)
 with np.load(f,allow_pickle=False)as z:assert set(z.files)==set(keep) and all(np.array_equal(z[k],a)for k,a in keep.items())
 pack=dict(plan=stamp,source=lab,prev={fname:prev['files'][fname]},files={out:sha(f)},assets=seen,missing=missing,records=metrics)
 return saveonce(lab+'外区封存.json',pack)
def main():
 setup=freeze();print('plan',setup[1],flush=True)
 files={}
 for lab in ('JAXA','NASA'):
  h=runlab(lab,setup);files[lab+'外区封存.json']=h
  print('sealed',lab,h,flush=True)
 h=saveonce(DUAL,dict(plan=setup[1],files=files));print('sealed both',h)
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/new_ground_agent/screen.py

同文位置 后期/new_ground_agent/screen.py

原文 SHA-256 6340730c50f628a43312d263ebfca18801c3e0681554b55c1ef1d0174931cb85

~~~~~python
"""Public-only route inventory. Geometry and resource keys only, no terrain or scores."""
from pathlib import Path
import os,sys,json,csv,re
from collections import defaultdict,Counter
N=Path(__file__).resolve().parent;p=N.parent
assert p.name=='terrain40' and N.name=='new_ground_agent'
sys.path.insert(0,str(p))
from input224 import layout224
from common87 import fixed87,S,index87,registry87,lib,sha,load,read,ROOT87
from windows68 import exclusion68,cart,cKDTree,code68
from lxml import etree as xml
import numpy as np

def put(name,doc):
 f=N/name
 assert f.resolve()==f
 if f.exists():assert load(f)==doc;return
 with f.open('x',encoding='utf-8')as out:json.dump(doc,out,ensure_ascii=False,indent=1,allow_nan=False)
def inventory():
 rows=index87('路线分类',150);by={v['版本ID']:v['来源编号'] for v in index87('路线来源',150)}
 assert len(rows)==len(by)==4340 and {r['来源类型']for r in rows}=={'公共步道','赛事原版','计时地图转GPX'}
 a=load(p/'空间冻结140.json')['rows']
 b=load(p/'扩域入选340.json')['extra'];c=load(p/'空间冻结183.json')['rows']
 e=load(p/'扩区登记282.json')['extra']
 keys={r['key'] for r in a+b+c+e}
 aliases={r['version']:r['key']for f in ('尺度覆盖70.csv','尺度补查70.csv')for r in read(fixed87(16,f))}
 bysha={r['SHA256']:r for r in rows}
 old={r['SHA256'] for r in rows if by[r['版本ID']]in keys or r['版本ID']in aliases}|{r['sha']for r in c}|{r['raw']for r in b+e}
 assert len(keys)==len(old)==1807 and old<=bysha.keys()
 pending={r['raw']:str(i) for i in (407,430,473,496,505,525,533) for r in load(p/f'空间登记{i}.json')['rows'].values()}
 reg={r['路径']:r['产品'] for r in index87('资源',150) if r['类别']=='独立测绘'}
 links=defaultdict(set)
 for r in index87('路线资源',150):
  if r['资源路径'] in reg:links[r['版本ID']].add(reg[r['资源路径']])
 return rows,by,old,pending,links

def flatten(text):
 import unicodedata
 return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',text).lower())
def geometry(r):
 f=S.locate(r['目标路径'])
 assert f.resolve()==f and sha(f)==r['SHA256'] and b'<!DOCTYPE'not in f.read_bytes().upper()
 tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
 if len(tr.findall('.//{*}trkseg'))!=1 or tr.findall('.//{*}rte'):return 'segments'
 xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat']))for z in tr.findall('.//{*}trkpt')])
 if len(xy)<2 or not np.isfinite(xy).all() or exclusion68(xy).any():return 'guard'
 ds=lib.single.dist(xy)
 if ds[-1]<1999.95 or ds[-1]>10000.05:return 'length'
 if np.max(np.diff(ds))>200.:return 'gap'
 q,km=lib.points(f)
 if not (2<=km<10):return 'length'
 dense,=lib.single.segments(f)
 allp=np.vstack([xy,q,dense])
 if exclusion68(allp).any():return 'guard'
 pp=np.vstack([q[::2]]+[lib.rc.m.moved(q[::2],x,y)for d in (15.,45.)for x,y in [(d,0),(-d,0),(0,d),(0,-d)]])
 for shift in (.5,0):
  ix=np.floor(pp*3600.-shift)
  if any(exclusion68((ix+shift+[a,b])/3600.).any()for a in (0,1)for b in (0,1)):return 'guard'
 return xy,q,allp,km
def need(allp,src):
 keys=set()
 if src in ('FR','US','JP'):
  grid=np.zeros((256,256)if src=='JP'else(512,512))
  def add(i,j):
   keys.add(f'{i}_{j}');return grid
  lib.raster(allp,src,add)
 if src=='ES':keys={f'{i}_{j}'for i,j in np.floor(allp/.04).astype(int)}
 return keys
def sources():
 return {'法国':'FR','日本':'JP','美国':'US','西班牙':'ES','加拿大':'CA','新西兰':'NZ','英国':'GB','德国':'DE','荷兰':'NL','奥地利':'AT','波兰':'PL','拉脱维亚':'LV','瑞典':'SE','斯洛文尼亚':'SI','葡萄牙':'PT','克罗地亚':'HR','澳大利亚':'AU','中国香港':'HK','法国·马提尼克':'MQ','瑞士':'CH','意大利':'IT'}
def main():
 rows,by,old,pending,links=inventory()
 prior={flatten(r['赛事或发布机构'])for r in rows if r['SHA256'] in old}
 aliases={r['version']:r['key']for f in ('尺度覆盖70.csv','尺度补查70.csv')for r in read(fixed87(16,f))}
 spec,pts,skip=layout224()
 for name in ['新增九列282.npz','扩域九列340.npz']:
  with np.load(p/name,allow_pickle=False)as z:
   for r in load(p/'扩域入选340.json')['extra']:
    if r['inputs']==name:pts.append(z['p'+str(r['slot'])])
 assert len(pts)==1807
 ph=np.vstack(pts);xyz=cart(ph);idx=cKDTree(xyz)
 ids=np.repeat(np.arange(len(pts)),list(map(len,pts)))
 mesh=set(code68(xyz));ll=lib.cells16(ph)
 labels=spec['rows']+load(p/'扩域入选340.json')['extra']
 stock=registry87(150);print('historical',len(pts),len(ids),'registered grids',len(stock),flush=True)
 refs={r['SHA256']:r for r in rows}
 todo=[];reasons=Counter();seen=set()
 for i,r in enumerate(rows):
  if r['SHA256']in old:continue
  h=r['SHA256'];sid=r['版本ID'];org=r['赛事或发布机构'];country=r['国家或地区']
  if h in seen:reasons['duplicate']+=1;continue
  seen.add(h)
  if h in pending:reasons['already_registered']+=1;continue
  if country not in sources():reasons['no_target']+=1;continue
  src=sources()[country]
  if src in ('IT','CH'):reasons['independent_diagnostic_only']+=1;continue
  if any(k in flatten(org)for k in ('morvan','pyren','valdaran','pirin','lourd','luchon','cauteret','accolay')):reasons['guard']+=1;continue
  if Path(r['目标路径']).suffix.lower()!='.gpx':reasons['not_gpx']+=1;continue
  v=geometry(r)
  if isinstance(v,str):reasons[v]+=1;continue
  xy,q,allp,km=v
  x=cart(allp);dist,ix=idx.query(x)
  d=float(np.min(dist));near=int(ids[ix[np.argmin(dist)]])
  tiles=need(allp,src)
  reason=[]
  if d<=5100:reason.append('5100m')
  if mesh.intersection(code68(x)):reason.append('ecef')
  if ll.intersection(lib.cells16(allp)):reason.append('ll')
  if flatten(org)in prior:reason.append('publisher')
  gap=sorted(k for k in tiles if(src,k)not in stock)
  todo.append(dict(key=by[sid],version=sid,sha=h,org=org,title=r['组别或线路'],type=r['来源类型'],country=src,km=round(km,5),gap_m=round(d,2),near=labels[near]['key'],issues=reason,tiles=sorted(tiles),missing=gap,links=sorted(links[sid])))
 print('pending',len(pending),'screened',len(todo),'reasons',reasons,'clear',Counter(r['country']for r in todo if not r['issues']),flush=True)
 print('all',Counter(r['country']for r in todo),'only_pub',Counter(r['country']for r in todo if r['issues']==['publisher']),flush=True)
 assert sum(reasons.values())+len(todo)==2533
 put('screen.json',dict(root=ROOT87,stage=150,prior=1807,registered=len(pending),rejected=dict(reasons),rows=todo))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/new_ground_agent/verify.py

同文位置 后期/new_ground_agent/verify.py

原文 SHA-256 7c8fc845d4ffc9f237077a1658445a7291eba3b5fcfa14a294949258b2efc9b6

~~~~~python
"""Read-only supplemental metadata. No model execution and no formal holdout files."""
from screen import *
from survey68 import ground68
from common87 import L
LOCK={
 '美国回放结果74.json':'face3301b79a008b71967c370493d26b56347dad86745b136e266b3c0421bbf9',
 '日本回放结果77.json':'9d5f7dd6b495e13ecb4eceb9e104bb9a729b10ce98befb89fdfc62cbd9af833c',
 '新西兰步道判定187.json':'c1ad9f1e0a84e6b0fe3ba94cae73567776ad5f8cd919ce149690caf9cb64c124',
 '新西兰步道回查201.json':'121cbd8f4f709901dd62bc1e1d305bfd48ad2309bc01ff6facbc7b739b9c27cf',
 '扩域入选340.json':'1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'}
def public_geometry(f,first=False):
 tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
 xy=np.asarray([(float(z.attrib['lon']),float(z.attrib['lat']))for z in tr.findall('.//{*}trkseg')[0].findall('{*}trkpt')])
 seg=lib.single.segments(f)
 if first:assert len(seg)==2
 else:assert len(seg)==1
 a=seg[0];ds=lib.single.dist(a);km=ds[-1]/1000
 q=np.stack([np.interp(np.linspace(0,ds[-1],2*round(ds[-1]/20)+1),ds,v)for v in a.T],axis=1)
 return np.vstack([xy,a,q]),q,km,float(np.diff(lib.single.dist(xy)).max())
def oldpoints():
 spec,pts,skip=layout224()
 extra=load(p/'扩域入选340.json')['extra']
 for name in ['新增九列282.npz','扩域九列340.npz']:
  with np.load(p/name,allow_pickle=False)as z:
   for r in extra:
    if r['inputs']==name:assert len(pts)==r['slot'];pts.append(z['p'+str(r['slot'])])
 assert len(pts)==1807
 return spec['rows']+extra,pts
class Proximity:
 def __init__(self,labels,pts):
  xy=np.vstack(pts);self.mesh=set(code68(cart(xy)));self.ll=lib.cells16(xy)
  self.lab=labels;self.ids=np.repeat(np.arange(len(pts)),list(map(len,pts)))
  self.xyz=cart(xy);self.idx=cKDTree(self.xyz)
 def check(self,a):
  x=cart(a)
  # Triangle inequality bounds the search box around this trajectory.
  d,_=self.idx.query(x[0]);rad=np.linalg.norm(x-x[0],axis=1).max()
  ix=np.where(np.linalg.norm(self.xyz-x[0],axis=1)<d+rad+1.)[0]
  ds,loc=cKDTree(x).query(self.xyz[ix]);m=int(np.argmin(ds))
  near=int(self.ids[ix[m]]);gap=float(ds[m])
  return dict(dist_m=round(gap,2),nearest=self.lab[near]['key'],ecef=len(set(code68(x))&self.mesh),ll=len(lib.cells16(a)&self.ll))
def timing_check(r,f):
 src=L/'工具';sys.path[:0]=[str(src/x)for x in ['基础/1.0.1','路线采集/1.0.1','计时地图转GPX/1.0.0']]
 from timing import convert
 r0,=[v for v in index87('计时转换',150)if v['版本ID']==r['版本ID']]
 body=S.locate(r0['原始响应路径']);assert sha(body)==r0['原始响应SHA256']
 content,_=convert(body.read_bytes())
 def trace(s):
  root=xml.fromstring(s,parser=xml.XMLParser(no_network=True,resolve_entities=False))
  return [[(float(pt.get('lon')),float(pt.get('lat')))for pt in g.findall('{*}trkpt')]for g in root.findall('.//{*}trkseg')]
 assert trace(content)==trace(f.read_bytes())and len(trace(content)[0])==r0['原始点数']
 return dict(js_sha=sha(body),pts=r0['原始点数'])
def main():
 for n,h in LOCK.items():
  assert sha(p/n)==h,n
  if n.endswith(('74.json','77.json','187.json')):
   for nf,fh in load(p/n)['files'].items():
    if nf.endswith('.npz')or '地面'in nf or '准入'in nf:assert sha(p/nf)==fh,nf
 rows,by,old,pending,links=inventory();R={x['版本ID']:x for x in rows}
 prior=oldpoints()
 proximity=Proximity(*prior);old140=Proximity(prior[0][:1672],prior[1][:1672])
 oldorg={r['赛事或发布机构']for r in rows if r['SHA256']in old}
 linked=defaultdict(dict)
 for r in index87('路线资源',150):linked[r['版本ID']][r['资源路径']]=r['资源摘要']
 assets={r['路径']:r for r in index87('资源',150)}
 stock=registry87(150)
 jobs=[];clouds=defaultdict(list);tally=Counter()
 nz={r['version']:r for r in load(p/'新西兰步道回查201.json')['rows']}
 assert len(nz)==26
 jaxa={(x['西南角经度'],x['西南角纬度']) for x in assets.values() if x['类别']=='JAXA' and x['产品版本']=='aw3d30-v3.2'}
 for src,file,name in [('NZ','新西兰步道地面187','新西兰步道核验187'),('US','美国地面74','美国地面74'),('JP','日本地面77','日本地面77'),('ES',None,None),('FR',None,None)]:
  if file:
   a=read(p/(file+'.csv'));z=np.load(p/(name+'.npz'),allow_pickle=False)
  elif src=='ES':
   s,=[r for r in load(N/'screen.json')['rows']if r['key']=='penyagolosa_2018_campB'];a=[dict(s,group='ES/Penyagolosa')]
  else:
   a=[dict(q,sha=q['raw'],group='FR/VCO') for q in load(p/'空间登记533.json')['rows'].values()]
  for v in a:
   key=v['key'];sid=v['version'];r=R[sid];h=v['sha']
   if src=='JP'and v['cohort']!='独立':continue
   assert r['SHA256']==h and h not in old and r['赛事或发布机构']not in oldorg,(key,r['赛事或发布机构'])
   f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==h
   first=key=='dbr-bachelorascentvertical5kalternate-2026'
   full,q,km,gap=public_geometry(f,first)
   assert abs(km-float(v['km']))<1e-5 and not exclusion68(full).any()
   pp=np.vstack([q[::2]]+[lib.rc.m.moved(q[::2],x,y)for d in (15.,45.)for x,y in [(d,0),(-d,0),(0,d),(0,-d)]])
   ix=np.floor(pp*3600.-.5)
   for a0,b0 in ((0,0),(0,1),(1,0),(1,1)):
    q4=(ix+.5+[a0,b0])/3600
    assert not exclusion68(q4).any() and set(map(tuple,np.floor(q4).astype(int)))<=jaxa
   g=v['group'];clouds[g].append(full)
   known={k:assets[k]for k,s in linked[sid].items()if assets[k]['类别']=='独立测绘'}
   for k,u in known.items():assert linked[sid][k]==u['SHA256']
   rec=dict(key=key,version=sid,sha=h,org=r['赛事或发布机构'],country=src,group=g,km=round(float(km),6),max_gap_m=round(gap,2),segment=1,station_count=len(q),resources=len(known),tags=sorted(links[sid]))
   if file:
    field=('raw_'if src=='NZ'else '')+key
    series=z[field];assert series.shape==(len(q),)and np.isfinite(series).all()
    ref=lib.ref(series,80)if src=='NZ'else series
    assert abs(np.diff(ref).clip(min=0).sum()-float(v['ground_up'if src=='NZ'else'up']))<1e-6
    assert lib.classify(km,ref)==v['level']
    rec.update(file=name+'.npz',field=field,raw=(src=='NZ'),level=v['level'])
    if src=='NZ':
     assert nz[sid]['segments']==len(known) and nz[sid]['key']==key
     assert links[sid]=={'LiDAR-DEM-1m'}
     rec['survey_id']=v['survey']
    elif src=='JP' or src=='US':
     tiles=need(q,src);tmap={k:stock[src,k]for k in tiles}
     rec['station_link_gaps']=len({v['路径']for v in tmap.values()}-known.keys())
     a1,used=ground68(q,src,tmap)
     rec['invalid_stations']=int(np.sum(~np.isfinite(a1)))
     if not rec['invalid_stations']:
      rec['profile_delta_m']=float(np.abs(lib.ref(a1,80)-ref).max())
   elif src=='ES':
    rec.update(timing_check(r,f));tiles=need(full,src)
    tmap={k:stock[src,k]for k in tiles}
    a1,used=ground68(full,src,tmap)
    rec['tiles']={k:v['SHA256']for k,v in tmap.items()};rec['invalid']=int(np.sum(~np.isfinite(a1)))
   jobs.append(rec)
  if file:z.close()
  print('source',src,'accepted metadata',len(jobs),flush=True)
 cloud={g:np.vstack(seq)for g,seq in clouds.items()};groups={}
 for g,x in cloud.items():
  r=proximity.check(x)
  r['prior140']=old140.check(x);r['n']=len(clouds[g]);groups[g]=r
  print(g,r,flush=True)
 for i,g in enumerate(cloud):
  x=cloud[g];groups[g]['related']=[]
  for b,y in cloud.items():
   if b==g:continue
   if set(code68(cart(x)))&set(code68(cart(y)))or lib.cells16(x)&lib.cells16(y)or (np.min(cKDTree(cart(x)).query(cart(y),distance_upper_bound=5100.01)[0])<=5100):groups[g]['related'].append(b)
 put('verify.json',dict(root=ROOT87,stage=150,locks=LOCK,groups=groups,rows=jobs))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/parallel353.py

同文位置 后期/parallel353.py

原文 SHA-256 fff803543237d0b8cf6ab57a902f15567e0e75745aaeac42e686aa98ba6e9bd2

~~~~~python
"""Bounded evidence only. Recheck all signatures, no libraries, third-party material or executables."""
from pathlib import Path
import json,sys,hashlib,shutil
W=Path(__file__).resolve().parent
D=Path('<local-path>')
def sha(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as g:return hashlib.file_digest(g,'sha256').hexdigest()
def main():
 assert __debug__ and D.resolve()==D and D.parent.is_dir()and not D.exists()
 locked={'new_ground_agent/外区结果.json':'0857e15855d7abef1df1bd0eeb0f36d60e5aa876a64535c007209435943aecf8','new_ground_agent/外区双源封存.json':'08ea0c69a911ffbf528e36c7180dbd7fe249d421849a1bdf09e1e1db3cb9d0b1','new_ground_agent/增量预审52.json':'8f1ca86f23ebc7e91f3e164b4c320fe789922baeb016163aa4be789dc1c97bc7'}
 for k,h in locked.items():assert sha(W/k)==h
 files={}
 for folder in ['terrain_net_agent','short_bias_agent','short_bias_agent/review350','new_ground_agent']:
  root=W/folder
  assert root.resolve()==root and not root.is_junction()
  for f in root.iterdir():
   if f.is_dir()or '551'in f.name or f.name.startswith(('QC','加拿大','canada','qc_')):continue
   assert f.suffix in ('.csv','.md','.py','.json','.npz')and f.is_file()
   if f.suffix=='.npz':assert f.name in ['JAXA九列52.npz','NASA外区剖面.npz','JAXA外区剖面.npz']
   if f.suffix=='.py':compile(f.read_bytes(),f.name,'exec')
   files[f.relative_to(W).as_posix()]=sha(f)
 for name in ['parallel353.py','并行诊断说明.md']:files[name]=sha(W/name)
 for item in ['new_ground_agent/外区结果.json','new_ground_agent/外区双源封存.json','short_bias_agent/review350/derivative.json']:
  for k,h in json.loads((W/item).read_bytes()).get('files',{}).items():
   file=W/Path(item).parent/k
   if file.is_file():assert sha(file)==h
 assert all(k in files for k in locked)
 b=json.dumps(files,sort_keys=True,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(b).hexdigest()
 print(len(files),sum((W/k).stat().st_size for k in files),h)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[h]
 D.mkdir()
 for k,v in sorted(files.items()):
  f=D/k;assert f.resolve()==f and f.is_relative_to(D)
  f.parent.mkdir(exist_ok=True,parents=True)
  with (W/k).open('rb')as src,f.open('xb')as dst:shutil.copyfileobj(src,dst)
  assert sha(f)==v
 a=D/'并行清单.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/aux_grade.py

同文位置 后期/short_bias_agent/aux_grade.py

原文 SHA-256 547630a7e684c5db3d1a19e6eb0f3a7b39c0a0a348b4176105a399870927a854

~~~~~python
"""Family-level descriptive pairing. No correction weights or fitted predictions."""
import sys
from probe import OUT,P,SETS,SEEDS,sha,save,np,json
from grade import read
from collections import defaultdict

def corr(m):
    s=1/np.sqrt(np.diagonal(m,axis1=-2,axis2=-1))
    return m*s[...,None,:]*s[...,None]

def partial(a):
    x=a[...,:-3,:-3]
    k=a[...,:-3,-3:]
    m=a[...,-3:,-3:]-k.swapaxes(-1,-2)@np.linalg.solve(x,k)
    return corr(m)[...,0,1:]

def study(data,groups,with_ci):
    norm=data[:,1:]
    z=np.column_stack((data[:,0],(norm-norm.mean(axis=0))/norm.std(axis=0)))
    assert np.isfinite(z).all()
    unique,index,n=np.unique(groups,return_inverse=True,return_counts=True)
    f=len(n)
    g=np.zeros((f,z.shape[1],z.shape[1]))
    np.add.at(g,index,z[:,:,None]*z[:,None,:]/n[index,None,None])
    overall=g.mean(axis=0)
    val=partial(overall)
    tmp=z/np.sqrt(n[index,None])
    x,y=tmp[:,:-3],tmp[:,-3:]
    r=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
    assert max(abs(corr(r.T@r)[0,1:]-val))<1e-6
    raw=corr(overall[-3:,-3:]-np.outer(overall[0,-3:],overall[0,-3:]))[0,1:]
    out=dict(n=len(data),families=f,raw_gain=raw[0],raw_d3=raw[1],r_gain=val[0],r_d3=val[1],lo='',hi='',d3_lo='',d3_hi='')
    if with_ci:
        weights=np.random.default_rng(90146).multinomial(f,np.ones(f)/f,size=4096)
        samples=(weights@g.reshape(f,-1)).reshape(4096,*overall.shape)/f
        rr=partial(samples)
        assert np.isfinite(rr).all()
        limits=np.quantile(rr,[.025,.975],axis=0)
        out.update(lo=limits[0,0],hi=limits[1,0],d3_lo=limits[0,1],d3_hi=limits[1,1])
    return out

def main(lock):
    assert sha(OUT/'aux_locked.json')==lock
    files=json.loads((OUT/'aux_locked.json').read_bytes())
    assert sha(OUT/'aux_inputs.csv')==files['aux_inputs.csv']
    source=('JAXA扩域偏差348.csv','JAXA级联逐线276.csv')
    known={int(x['i']):x for x in read(P/source[0])}
    truth={int(x['i']):x for x in read(P/source[1])if x['method']=='274Rs4231'}
    assert len(known)==1284 and known.keys()==truth.keys()
    panels=defaultdict(list)
    for x in read(OUT/'aux_inputs.csv'):
        i=int(x['i'])
        ref=truth[i]
        k=known[i]
        t={name:float(v) for name,v in x.items()if name!='model'}
        km=t['km']
        assert abs(km-float(ref['km']))<1e-8
        g=(float(ref['gold_up'])+float(ref['gold_down']))/2
        d=1000*float(ref['gold3_km'])
        row=[1.,np.log(km),t['V']/km,(t['D']-1000*km)/km,(t['V']-t['V0'])/km,
            (t['D']-t['D0'])/km,t['q']/km,t['raw']/km,t['remainD'],(t['V']-g)/km,(t['D']-d)/km]
        strata=[]
        if k['level']=='常规':
            strata=['常规']
            if km<10:strata+=['常规短']
            if not int(k['large']):strata+=[a+'其他'for a in strata]
        if int(k['hard']):
            strata.append('困难')
            if km<10:strata.append('困难短')
        for label in strata:
            panels[x['model'],x['seed'],label].append((k['family'],row))
    results=[]
    for (name,seed,label),q in panels.items():
        fam,a=zip(*q)
        row=study(np.asarray(a),fam,label in ['常规','常规短'])
        if label in ['常规','常规短']:
            print(name,seed,label,row['n'],*[round(row[t],4) for t in ('raw_gain','r_gain','lo','hi','raw_d3','r_d3','d3_lo','d3_hi')])
        results.append(dict(model=name,seed=seed,stratum=label,**row))
    checks={f:sha(P/f)for f in source}
    checks.update(code=sha(OUT/'aux_grade.py'),inputs=lock,table=save(OUT/'aux_summary.csv',results))
    print(save(OUT/'aux_checked.json',checks))

if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/并行诊断-01/short_bias_agent/aux_probe.py

同文位置 后期/short_bias_agent/aux_probe.py

原文 SHA-256 571a51db4bca89c23473e580583c3c683ed64b6646c7c8fd85092096cf6bdff9

~~~~~python
"""Inference-only, existing CPU engine, both heads. Never import training modules."""
import sys
from probe import OUT,P,SETS,SEEDS,sha,save,csv,np,json,ExitStack,ARCH,ARCHIVES,archive_idx,stats
sys.path.insert(0,str(P))
import engine63 as E
assert E.__file__==str(P/'engine63.py')

def main():
    def config(name):
        return json.loads((P/name).read_bytes())
    spec=config('空间冻结140.json')
    skip=set(config('原位取样224.json')['missing'])
    assert len(skip)==13
    with (P/'JAXA衰减原量277.csv').open(encoding='utf-8-sig')as f:
        req={(int(x['i']),x['name']):x for x in csv.DictReader(f)if x['name'].startswith('274R')}
    assert len(req)==1284*3
    with (OUT/'totals.csv').open(encoding='utf-8-sig')as f:
        info={(int(x['i']),x['model'],int(x['seed'])):x for x in csv.DictReader(f)}
    assert sha(OUT/'totals.csv')==json.loads((OUT/'locked.json').read_bytes())['files']['totals.csv']
    files={p.name:sha(p)for p in [OUT/'aux_probe.py',OUT/'aux_plan.md',OUT/'locked.json',
                      P/'engine63.py',P/'fit62.py',P/'JAXA衰减原量277.csv',P/'权重冻结274.json',P/'权重冻结341.json']}
    frames=[]
    weightfiles = [config(f'权重冻结{n}.json')['files'] for n in (274,341)]
    for p in ['训练登记274.json','训练登记341b.json']:
        x=config(p)
        assert x['seeds']==SEEDS and x['code']['engine63.py']==files['engine63.py']
    with ExitStack() as stack:
        def loader(path):return stack.enter_context(np.load(path,allow_pickle=False))
        raw=loader(P/'原位九列224.npz')
        geo=[loader(ARCH/n) for n in ARCHIVES]
        for j,split in enumerate(spec['splits'][:10]):
            assert split['minimum_m']>5100
            img=f'JAXA原位剖面225_{j}.npz'
            files[img]=sha(P/img)
            t=loader(P/img)
            models={}
            for k,((model,_),prefix) in enumerate(zip(SETS,('级联','增域组'),strict=True)):
                for seed in SEEDS:
                    f=f'{prefix}{model}s{seed}_{j}.json'
                    assert sha(P/f)==weightfiles[k][f]
                    registered=config(f)
                    assert registered['test']==split['test'] and registered['seed']==seed
                    models[model,seed]=E.model63(registered)
            for i in split['test']:
                if i in skip:continue
                k,pos=archive_idx(i)
                p=geo[k]['p'+str(pos)]
                h=raw[str(i)]
                km=spec['rows'][i]['km']
                l=np.diff(np.r_[np.arange(0,len(p)-1,5),len(p)-1])*km/(len(p)-1)
                y0=t[str(i)]
                for seed,y in zip(SEEDS,y0[1::2],strict=True):
                    f=E.features63(dict(p=p,h=h,y=y,km=km))
                    v0,net,d0=stats(y,1000*km/(len(y)-1))
                    for model,_ in SETS:
                        rates=np.array([l@E.forward59(x,*models[model,seed],'window') for x in f])
                        q,s=rates.mean(axis=0)*np.array([1.,.3])
                        r=info[i,model,seed]
                        v=float(r['base_half'])
                        dist=float(r['base_d3'])
                        assert abs(float(r['net'])-net)<1e-6
                        if model=='274R':
                            previous=req[i,'274Rs'+str(seed)]
                            assert abs(v0-float(previous['base']))<1e-6
                            assert abs(v-float(previous['actual']))<1e-6
                            assert abs(q-float(previous['request']))<1e-6
                        frames.append(dict(i=i,model=model,seed=seed,km=km,raw=E.tv(h[0]),V0=v0,D0=d0,V=v,D=dist,
                                           q=q,l=s,remainV=(v-v0+q)/km,remainD=(dist-d0+s)/km))
            print(j,len(frames),flush=True)
    assert len(frames)==1284*6
    files['aux_inputs.csv']=save(OUT/'aux_inputs.csv',frames)
    print(save(OUT/'aux_locked.json',files))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/bridge.py

同文位置 后期/short_bias_agent/bridge.py

原文 SHA-256 6e9e2032be71207623f774a5bd6dfb305f9fe9195104ba1caa212c45506c8e06

~~~~~python
"""Profile transport diagnostic on already defined oracle counterexamples."""
from probe import OUT,P,SETS,SEEDS,sha,save,np,json,ARCH,ARCHIVES,ExitStack,archive_idx
from grade import read,family
from shape import ideal
from collections import defaultdict

def components(z,g,check=False):
    n=len(z)
    assert len(g)==2*n-1
    d=np.diff(z,axis=0)
    r=np.diff(g).reshape(n-1,2)
    t=np.linspace(0,1,n)[:,None]
    curves=[]
    for factor in (1.,-1.):
        pair=np.maximum(d*factor,0)-np.maximum(factor*r,0).sum(1)[:,None]
        e=np.pad(np.cumsum(pair,axis=0),((1,0),(0,0)))
        u=e-t*e[-1:]
        u-=u.mean(0)
        curves.append(u)
        if check:
            delta=e[None,:,:]-e[:,None,:]-(t[None,:,:]-t[:,None,:])*e[-1:]
            assert np.max(abs(.5*np.mean(delta**2,axis=(0,1))-np.mean(u**2,axis=0)))<1e-6
    plus,minus=curves
    v,h=(plus+minus)/2,(plus-minus)/2
    residual=z-g[::2,None]
    residual-=t*(residual[-1]-residual[0])
    assert np.max(abs(2*h-(residual-residual.mean(0))))<1e-6
    avg=((plus**2+minus**2)/2).mean(0)
    ev=(v**2).mean(0)
    eh=(h**2).mean(0)
    assert np.max(abs(avg-ev-eh))<1e-7
    return np.sqrt(np.column_stack((avg,ev,eh)))

def main():
    assert sha(OUT/'shape_checked.json')=='9308d894f50b7ff5d314e79abc2c6eb945176c8a221527313aaca896b8e5d269'
    checks=json.loads((OUT/'shape_checked.json').read_bytes())['files']
    assert sha(OUT/'shape.py')==checks['shape.py']
    rng=np.random.default_rng(90149)
    for n in [5,9,31]:
        z=rng.normal(size=(n,3))
        g=rng.normal(size=2*n-1)
        assert np.max(abs(components(z,g,True)-components(z[::-1],g[::-1],True)))<1e-8
    known={int(r['i']):r for r in read(P/'JAXA扩域偏差348.csv')}
    reference={int(r['i']):r for r in read(P/'JAXA级联逐线276.csv')if r['method']=='274Rs4231'}
    denom={(x['model'],x['seed'],x['stratum']):int(x['n'])for x in read(OUT/'shape.csv')}
    spec=json.loads((P/'空间冻结140.json').read_bytes())
    panels=defaultdict(list)
    worst=0.
    with ExitStack() as stack:
        def load(path):return stack.enter_context(np.load(path,allow_pickle=False))
        raw=load(P/'原位九列224.npz')
        geo=[load(ARCH/n) for n in ARCHIVES]
        for j,split in enumerate(spec['splits'][:10]):
            models=[load(P/f'JAXA{stem}_{j}.npz')for _,stem in SETS]
            for i in split['test']:
                if i not in known:continue
                meta=known[i]
                regular=meta['level']=='常规'
                if not regular and not int(meta['hard']):continue
                short=float(meta['km'])<10
                a,b=archive_idx(i)
                g=geo[a]['z'+str(b)]
                center=raw[str(i)][0]
                cap=abs(np.diff(center)).sum()/2
                goal=abs(np.diff(g)).sum()/2
                assert abs(goal-.5*(float(reference[i]['gold_up'])+float(reference[i]['gold_down'])))<1e-6
                for (model,_),loader in zip(SETS,models,strict=True):
                    for seed,h in zip(SEEDS,loader[str(i)],strict=True):
                        err=100*(abs(abs(np.diff(h)).sum()/2-goal)+abs(float(meta['endpoint_m']))/2)/max(goal,1e-9)
                        tags=[]
                        if regular and err>6:tags+=['超限常规']+(['超限常规短']if short else [])
                        if int(meta['hard']):tags+=['困难']+(['困难短']if short else [])
                        if not tags:continue
                        z=ideal(h,center,goal,cap)
                        metric=components(z,g)
                        worst=max(worst,float(np.max(abs(metric-components(z[::-1],g[::-1])))))
                        for name in tags:panels[model,str(seed),name].append((meta['family'],metric))
    assert worst<1.e-6
    outputs=[]
    for key,values in panels.items():
        model,seed,name=key
        assert len(values)==denom[key]
        fam,q=zip(*values)
        f,k,w=family(fam)
        x=np.zeros((f,3,3))
        np.add.at(x,k,(f*w)[:,None,None]*np.array(q))
        boot=np.random.default_rng(90149).multinomial(f,np.ones(f)/f,size=4096)/f
        for ix,arm in enumerate(('Y','Z'),1):
            base=x[:,0,:].mean(0)
            after=x[:,ix,:].mean(0)
            lo,hi=np.quantile(boot@(x[:,ix,:]-x[:,0,:]),[.025,.975],axis=0)
            record=dict(model=model,seed=seed,stratum=name,arm=arm,n=len(q),families=f)
            for j,d in enumerate(('joint','variation','height')):
                for label,v in zip(('before','after','lo','hi'),(base,after,lo,hi),strict=True):
                    record[d+'_'+label]=v[j]
            outputs.append(record)
            if name=='超限常规短':
                print(model,seed,name,arm,*[round(v,4)for v in np.stack((base,after,lo,hi)).T.ravel()])
    assert len(outputs)==48
    files={f.name:sha(f)for f in [OUT/'bridge_plan.md',OUT/'bridge.py',OUT/'shape_checked.json']}
    files['bridge.csv']=save(OUT/'bridge.csv',outputs)
    print(save(OUT/'bridge_checked.json',dict(max_reverse_m=worst,files=files)))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/grade.py

同文位置 后期/short_bias_agent/grade.py

原文 SHA-256 e7ca448e446569f53a25cfc6914190d8426d979a61e0c64303fac4844aa2d126

~~~~~python
"""Evaluate only frozen diagnostics against already measured development records."""
from probe import OUT,P,SETS,SEEDS,TRIALS,sha,save,csv,np,json
from collections import defaultdict
LOCK='4ac8ce2af0322ec60156b8bb034f2e51fc7513622200e33ef4a95c0300dee1ff'

def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:
        yield from csv.DictReader(f)

def family(group):
    keys,k,n=np.unique(group,return_inverse=True,return_counts=True)
    return len(keys),k,1./n[k]/len(keys)

def quantile(x,w):
    idx=np.argsort(x)
    return x[idx[np.searchsorted(np.cumsum(w[idx]),.9-1e-12)]]

def compare(model,tag,ix,scores,meta,groups,rows):
    ids=[i for i in ix if i in scores]
    assert len(ids)
    original=[meta[i]['group']for i in ids]
    full=[meta[i]['group']for i in ix]
    f,k,w=family([groups[i]for i in ids])
    ow=family(original)[2]
    fw=family(full)[2]
    data=np.array([scores[i]for i in ids])
    assert data.shape==(len(ids),3,4,3)
    low=tag=='低'
    den=1 if not low else 1000
    # One sign and magnitude per model and route, regardless of seed.
    mse=w@np.square(data[:,:,:,0].mean(1))
    for col,seed in enumerate(SEEDS):
        d=data[:,col]
        for j,trial in enumerate(TRIALS[1:],1):
            x,y=d[:,0,1],d[:,j,1]
            delta=y-x
            byfamily=np.bincount(k,weights=w*delta)*f
            assert abs(byfamily.mean()-w@delta)<1e-7
            ci=np.quantile(np.random.default_rng(90145).choice(byfamily,size=(4096,f)).mean(1),[.025,.975])
            note=dict(model=model,stratum=tag,seed=seed,trial=trial,n=len(ids),total=len(ix),
                      families=f,units='m'if low else 'pct',before=w@x,after=w@y,
                      diff=w@delta,lo=ci[0],hi=ci[1],P90=quantile(x,ow),newP90=quantile(y,ow),
                      fixed_min=quantile(np.r_[y,np.zeros(len(ix)-len(ids))],fw),
                      fixed_max=quantile(np.r_[y,np.full(len(ix)-len(ids),np.inf)],fw),
                      signed=w@d[:,0,0],new_signed=w@d[:,j,0],
                      common_mse=mse[0],new_common_mse=mse[j],
                      d3_mae_m=w@d[:,0,2],new_d3_mae_m=w@d[:,j,2],
                      fixed=int(((x>6)&(y<=6)).sum())if not low else '',
                      broken=int(((x<=6)&(y>6)).sum())if not low else '')
            if tag in ('常规','常规短') and j==1:
                print(model,tag,seed,*[round(note[t],4)for t in
                     ('P90','newP90','diff','lo','hi','common_mse','new_common_mse','d3_mae_m','new_d3_mae_m','fixed','broken')])
            rows.append(note)

def main():
    assert sha(OUT/'locked.json')==LOCK
    lock=json.loads((OUT/'locked.json').read_bytes())['files']
    for f in [OUT/'probe.py',OUT/'plan.md',OUT/'totals.csv',P/'空间冻结140.json']:
        assert sha(f)==lock[f.name]
    spec=json.loads((P/'空间冻结140.json').read_bytes())
    hard=set(spec['splits'][16]['test'])
    assert len(hard)==87
    groups=[x['group']for x in spec['rows']]
    large=set(groups)-{groups[i]for s in spec['splits'][:10]for i in s['train']}
    assert len(large)==2
    inputs=['JAXA新旧逐线142.csv','JAXA扩域偏差348.csv','JAXA级联逐线276.csv','JAXA增域组逐线343.csv']
    meta={int(x['i']):x for x in read(P/inputs[0])if x['region']=='full'and x['method']=='base'}
    assert len(meta)==1297
    known={int(x['i']):x for x in read(P/inputs[1])}
    assert len(known)==1284
    panels=defaultdict(list)
    for i in range(1297):
        r=meta[i]
        assert r['key']==spec['rows'][i]['key']
        short=float(r['km'])<10
        panels[r['level']].append(i)
        if r['level']=='常规':
            panels['常规'+('短' if short else '中'if float(r['km'])<30 else '长')].append(i)
            if short:
                panels['常规短'+('大族'if groups[i]in large else '其他')].append(i)
        if i in hard:
            panels['困难'].append(i)
            if short:panels['困难短'].append(i)
    assert [len(panels[x])for x in ['常规','常规短','困难','困难短']]==[787,311,87,59]
    rows=[]
    for (name,_),reference,suf in zip(SETS,inputs[2:],['before','after'],strict=True):
        truth={(int(x['i']),int(x['method'][-4:])):x for x in read(P/reference)}
        scores=defaultdict(list)
        assert len(truth)==1284*3
        for row in read(OUT/'totals.csv'):
            if row['model']!=name:continue
            i=int(row['i'])
            seed=int(row['seed'])
            assert seed==SEEDS[len(scores[i])]
            r=truth[i,seed]
            assert r['key']==meta[i]['key'] and r['group']==meta[i]['group']
            assert groups[i]==known[i]['family']
            net=float(row['net'])
            assert abs(net-(float(r['up'])-float(r['down'])))<1e-6
            assert abs(float(row['base_half'])-(float(r['up'])+float(r['down']))/2)<1e-6
            assert abs(float(row['base_d3'])-1000*float(r['pred3_km']))<1e-5
            u,d=float(r['gold_up']),float(r['gold_down'])
            norm=(u+d)/200 if r['level']!='低' else 1
            data=[]
            for trial in TRIALS:
                v=float(row[trial+'_half'])
                signed=(v-(u+d)/2)/norm
                error=max(abs(v+net/2-u),abs(v-net/2-d))/norm
                assert abs(error-abs(signed)-abs(net-u+d)/2/norm)<1e-6
                if trial=='base':
                    if r['level']!='低':
                        assert abs(error-float(r['pct']))<1e-6
                        assert abs(signed-float(known[i]['e'+str(seed)+'_'+suf]))<1e-6
                data.append([signed,error,abs(float(row[trial+'_d3'])-1000*float(r['gold3_km']))])
            scores[i].append(data)
        assert scores.keys()==known.keys()
        for tag,panel in panels.items():
            compare(name,tag,[i for i in panel if i in scores]+[i for i in panel if i not in scores],
                    scores,meta,groups,rows)
    files={n:sha(P/n)for n in inputs}
    files['summary.csv']=save(OUT/'summary.csv',rows)
    files['grade.py']=sha(OUT/'grade.py')
    print(save(OUT/'checked.json',dict(inputs=LOCK,files=files)))

if __name__=='__main__': main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/probe.py

同文位置 后期/short_bias_agent/probe.py

原文 SHA-256 c379c6216acd8429154fa7ee12cb5581347e2435250c857ffed4cb4d75ca80cf

~~~~~python
"""Directional line integrals on the unshifted JAXA sample. No survey input."""
from pathlib import Path
from contextlib import ExitStack
import csv, json, hashlib
import numpy as np
from scipy.linalg import solve_banded

OUT = Path(__file__).resolve().parent
P = OUT.parent
ARCH = Path('<local-path>')
ARCHIVES = ['development40.npz', 'extra44.npz', 'extra51.npz']
SETS = [('274R', '级联剖面275'), ('341E', '增域组剖面342')]
SEEDS = [4231, 4321, 4379]
TRIALS = ['base','T-I','T','I']

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def save(p, data):
    if p.suffix == '.csv':
        with p.open('x', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    else:
        with p.open('x', encoding='utf8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    return sha(p)

def archive_idx(i):
    assert 0 <= i < 1297
    return (0,i) if i < 1223 else (1,i-1223) if i < 1258 else (2,i-1258)

def correction(displacement, h, step):
    center = h[0]
    grad = np.column_stack((h[5]-h[6], h[7]-h[8]))/90
    t = np.sum((grad[1:]+grad[:-1])*displacement, axis=1)/2
    iso = np.diff((center+2*h[5:9].mean(axis=0))/3)
    raw = np.diff(center)
    err = np.column_stack((t-iso,t-raw,iso-raw))
    filt = np.array([1,2,3,2,1])/9
    smooth = np.stack([np.convolve(np.pad(b,2,mode='symmetric'),filt,'valid')
                       for b in err.T], axis=1)
    # Normal equations at all interior stations. Both endpoints fixed to zero.
    band = np.full((3,len(center)-2),-1.)
    band[1,:] = 2+(step/45)**2
    u = solve_banded((1,1),band,-np.diff(smooth,axis=0))
    u = np.pad(u,((1,1),(0,0)))
    assert np.max(abs(u[:,0]-u[:,1]+u[:,2]))<1e-8
    assert np.max(abs(-np.diff(np.diff(u,axis=0)-smooth,axis=0)+(step/45)**2*u[1:-1]))<1e-8
    return u

def solve(xy, h, step):
    lon, lat = np.deg2rad(xy).T
    disp = np.column_stack((np.diff(np.unwrap(lon))*np.cos((lat[:-1]+lat[1:])/2),
                            np.diff(lat)))*6371000.
    assert np.max(np.linalg.norm(disp, axis=1)) < step*1.02
    return correction(disp,h,step)

def stats(profile,step):
    dif = np.diff(profile,axis=0)
    return np.stack((np.abs(dif).sum(axis=0)/2,(profile[-1]-profile[0]),
                     np.hypot(dif,step).sum(axis=0)),axis=-1)

def project(y,u,raw):
    change = np.zeros((len(y),4))
    dr = np.diff(raw)
    dy = np.diff(y)
    active = np.flatnonzero(dy)
    if len(y)<53 or (dr>=0).all() or (dr<=0).all() or len(active)<2:
        return y[:,None]+change
    turns = np.flatnonzero(np.diff(np.sign(dy[active])))
    if not len(turns):
        return y[:,None]+change
    # A plateau between two active edges has one correction, anchored at its mean.
    l, r = active[turns]+1,active[turns+1]
    cu = np.vstack((np.zeros(3),np.cumsum(u,axis=0)))
    shift = (cu[r+1]-cu[l])/((r-l+1)[:,None]*4)
    v = np.r_[y[0],y[l],y[-1]]
    amps = np.abs(np.diff(v))
    cap = np.minimum(amps[:-1],amps[1:])[:,None]/2
    tips = np.pad(np.clip(shift,-cap,cap),((1,1),(0,0)))
    # Interpolate in height separately inside each monotone run.
    j = np.searchsorted(l, np.arange(len(y)),side='right')
    phase = (y-v[j])/(v[j+1]-v[j])
    assert np.all((-1e-9<=phase)&(phase<=1+1e-9))
    change[:,1:] = tips[j]+(tips[j+1]-tips[j])*phase[:,None]
    change[[0,-1]] = 0
    rate = np.sum(np.sign(dy)[:,None]*np.diff(change,axis=0),axis=0)
    slack = abs(dr).sum()-abs(dy).sum()
    assert slack > -2e-6
    limited = rate>max(slack,0)
    change[:,limited] *= max(slack,0)/rate[limited]
    z = y[:,None]+change
    assert np.min(np.diff(z,axis=0)*np.sign(dy)[:,None])>=-1e-8
    assert np.max(np.abs(np.diff(z,axis=0)[dy==0]),initial=0)<1e-8
    assert np.max(np.abs(np.diff(z,axis=0)).sum(axis=0))<=abs(dr).sum()+2e-6
    assert np.array_equal(z[[0,-1]],np.broadcast_to(raw[[0,-1],None],(2,4)))
    return z

def check():
    rng = np.random.default_rng(126)
    hxy = np.cumsum(rng.normal(size=(64,2))*7,axis=0)
    for k in (0.,.003):
        def field(xy):
            x,y=xy.T
            return 75+0.4*x-.8*y+k*(x*x+3*x*y-.5*y*y)
        h = np.stack([field(hxy+[dx,dy])for dx,dy in
            [(0,0)]*5+[(45,0),(-45,0),(0,45),(0,-45)]])
        assert abs(correction(np.diff(hxy,axis=0),h,20)).max()<1e-10
    y=np.repeat([0.,1.,0.,0.,-2.,3.,-1.,0.],10)
    u=rng.normal(size=(len(y),3))*10
    z=project(y,u,y)
    assert abs(z-project(y[::-1],u[::-1],y[::-1])[::-1]).max()<1e-10

def main():
    check()
    spec = json.loads((P/'空间冻结140.json').read_bytes())
    skip=set(json.loads((P/'原位取样224.json').read_bytes())['missing'])
    assert len(skip)==13
    assert all(x['minimum_m']>5100 and x['area']=='full'for x in spec['splits'][:10])
    manifest = [OUT/'plan.md',OUT/'probe.py',P/'空间冻结140.json',P/'原位取样224.json',
                P/'原位九列224.npz']+[ARCH/n for n in ARCHIVES]
    data=[]
    seen=set()
    worst=0.
    with ExitStack()as stack:
        def loadnpz(path): return stack.enter_context(np.load(path,allow_pickle=False))
        geo=[loadnpz(ARCH/n) for n in ARCHIVES]
        J=loadnpz(P/'原位九列224.npz')
        for fold,sp in enumerate(spec['splits'][:10]):
            assert not ({spec['rows'][i]['group'] for i in sp['train']} &
                        {spec['rows'][i]['group'] for i in sp['test']})
            files=[P/f'JAXA{stem}_{fold}.npz' for tag,stem in SETS]
            manifest.extend(files)
            models=[loadnpz(f) for f in files]
            for i in sp['test']:
                assert i not in seen and i<1297
                seen.add(i)
                if i in skip:continue
                a,b=archive_idx(i)
                xy=geo[a]['p'+str(b)]
                raw=J[str(i)]
                row=spec['rows'][i]
                step=float(row['km'])*1000/(len(xy)-1)
                assert raw.shape==(9,len(xy))
                u=solve(xy,raw,step)
                rev=solve(xy[::-1],raw[:,::-1],step)
                assert np.max(abs(u-rev[::-1]))<1e-7
                for (model,_),loader in zip(SETS,models,strict=True):
                    for seed,y in zip(SEEDS,loader[str(i)],strict=True):
                        z=project(y,u,raw[0])
                        zrev=project(y[::-1],rev,raw[0,::-1])[::-1]
                        results=stats(z,step)
                        assert np.min(results[:,2])>=row['km']*1000-1e-6
                        worst=max(worst,abs(z-zrev).max(),abs(results-stats(zrev,step)).max())
                        assert worst<1e-5
                        record=dict(i=i,fold=fold,model=model,seed=seed,net=float(results[0,1]))
                        for trial,(v,_,dist) in zip(TRIALS,results,strict=True):
                            record[trial+'_half']=float(v)
                            record[trial+'_d3']=float(dist)
                        data.append(record)
            print(fold,len(data),flush=True)
    assert seen==set(range(1297)) and len(data)==1284*6
    files={f.name:sha(f) for f in manifest}
    assert files['原位九列224.npz']==json.loads((P/'原位取样224.json').read_bytes())['files']['原位九列224.npz']
    files['totals.csv']=save(OUT/'totals.csv',data)
    print(save(OUT/'locked.json',dict(worst_m=worst,files=files)))

if __name__=='__main__': main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/review350/check.py

同文位置 后期/short_bias_agent/review350/check.py

原文 SHA-256 1889e6a2ae40fa921966bda17f5f7b1da0001d8e4d80d98cefc5438e8d0745aa

~~~~~python
"""Read only source + synthetic values. No train/test records, results, torch or GPU."""
import sys, ast, hashlib, json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
SRC=HERE.parent.parent
sys.path.insert(0,str(SRC))
import edge350 as E

def sha(name):
    return hashlib.sha256((SRC/name).read_bytes()).hexdigest()

class Tensor(np.ndarray):
    def abs(self):
        return np.abs(self)
    def clamp_min(self,lo):
        return np.maximum(self,lo)
    def clamp(self,lo,hi):
        return self.clip(lo,hi)
    def index_select(self,axis,index):
        return self.take(index,axis=axis)

def arr(a):
    return np.asarray(a).view(Tensor)

class Tools:
    tanh=np.tanh
    roll=np.roll
    @staticmethod
    def where(c,x,y):
        return arr(np.where(c,x,y))
    @staticmethod
    def clamp(x,min,max):
        return np.clip(x,min,max)

def sumseg(x,n):
    assert np.sum(n)==len(x)
    return arr(np.add.reduceat(x,np.cumsum(n)-n))

def extract(name,fn):
    tree=ast.parse((SRC/name).read_text(encoding='utf-8-sig'))
    node,=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==fn]
    env=dict(t=Tools,sumseg=sumseg)
    exec(compile(ast.Module(body=[node],type_ignores=[]),name,'exec'),env)
    return env[fn]

op=extract('net350.py','op350')
project=extract('network66.py','projection66')

def prep(samples,dtype):
    rows=[]; info=[]; blocks=[]; spans=[]; active=[]; tracks=[]; all_s=[]
    for j,(x,s) in enumerate(samples):
        y=E.prior224(x,'T')
        assert y.dtype==float
        fade,lo,hi,line=E.limits66(x,y)
        n=len(x)
        flags=np.arange(n)>0
        mat=np.zeros((11,n),dtype)
        mat[:3]=[fade,lo,hi]
        mat[3,1:]=np.diff(y)
        mat[4]=line-y
        mat[5,1:]=np.diff(line)
        rows.append(mat)
        info.append([(n-1)*.02,0,abs(x[-1]-x[0])/2,np.abs(np.diff(x)).sum()/2])
        # Group incoming edges by station, assigning the dummy edge to block 0.
        sizes=np.bincount(np.maximum(0,np.arange(n)-1)//25)
        blocks.extend(sizes);spans.append(len(sizes));active.extend(flags);tracks.extend([j]*n)
        all_s.extend(s)
    b=dict(u=arr(np.hstack(rows)),v=arr(np.array(info,dtype).T),long=(arr(blocks),arr(spans)),first=arr(active),ii=arr(tracks))
    return b,arr(np.asarray(all_s,dtype))

def predict(samples,dtype=float):
    b,s=prep(samples,dtype)
    edge=op(s,b['u'][3])
    delta,g,frac=project(b,edge)
    out=[]
    for i,(x,s) in enumerate(samples):
        y=E.prior224(x,'T')
        subset=b['ii']==i
        out.append((np.asarray(y+delta[subset]),float(frac[i]),np.asarray(edge[subset])))
    return out

def hand(s,x,v):
    # Independent JVP for edge flux, smooth clipping and common TV projection.
    y=E.prior224(x,'T')
    fade,lo,hi,line=E.limits66(x,y)
    t=np.tanh(.5*(s[1:]+s[:-1]))
    dF=(1-t*t)*(v[1:]+v[:-1])*np.diff(y)/8
    J=np.zeros(len(y)); J[:-1]+=dF/2; J[1:]-=dF/2
    t=np.tanh(E.edge350(s,y)/4)
    proposal=8*fade*t
    dd=2*fade*(1.-t*t)*J*((lo<proposal)&(proposal<hi))
    candidate=y+np.clip(proposal,lo,hi)
    cap=E.half66(x)
    now=E.half66(candidate)
    if now<=cap+1.e-6:return J,dd
    mini=abs(x[-1]-x[0])/2
    dm=np.sign(np.diff(candidate))@np.diff(dd)/2
    f=(cap-mini)/(now-mini)
    return J,f*(dd-(candidate-line)*dm/(now-mini))

def main():
    signatures={n:sha(n)for n in ['设计350.md','edge350.py','net350.py','profile66.py','plain224.py','network66.py']}
    rng=np.random.default_rng(110350)
    i=np.arange(130)
    fallback=.02*np.minimum(i,24)+6*(i>=12)+6*(i>=18)-.1*np.maximum(0,i-82)
    folded=.02*i+6*(i>=12)+6*(i>=18)-.12*np.maximum(0,i-33)-.15*np.maximum(0,i-40)
    samples=[(fallback,np.full(130,-.2)),(folded,np.full(130,-.2))]
    samples+=[(np.full(80,2.),rng.normal(size=80)),(np.arange(79,dtype=float),rng.normal(size=79))]
    for n in [2,3,5,24,25,26,27,50,51,52,53,54,77,500,501,502]:
        samples.append((np.sin(np.arange(n)*.24)*6,rng.normal(size=n)*.5))
    # A physically attainable zero-weight PyTorch network with constant output -0.2.
    w={}
    for name,ni,no in [('stem',16,20),*[(f'convs.{j}',60,20) for j in range(5)],('out',20,1)]:
        w[name+'.weight']=np.zeros((no,ni))
        w[name+'.bias']=np.full(no,-.2 if name=='out'else 0.)
    p=np.column_stack((.00018*i,np.zeros(len(i))))
    h=np.tile(fallback,(9,1))
    sched,fb=E.predict350(p,h,.02*(len(i)-1),w)
    assert fb and np.array_equal(sched,E.prior224(fallback,'T'))
    output=predict(samples)
    f32=predict(samples,np.float32)
    report=[]
    reverse=0.;evalue=0.;isolation=0.;fd=0.;fdall=0.;endpoints=0.
    for j,((x,s),(z,f,edge))in enumerate(zip(samples,output)):
        y=E.prior224(x,'T')
        cpu,fb=E.finish350(x,y,s)
        z0,chain=E.finish66(x,y,E.edge350(s,y))
        assert np.max(abs(z0-z))<1.e-8
        if not fb:assert np.max(abs(cpu-z))<1.e-8
        reverse_cpu,flags=E.finish350(x[::-1],E.prior224(x[::-1],'T'),s[::-1])
        assert flags==fb
        reverse=max(reverse,float(np.max(abs(cpu-reverse_cpu[::-1]))))
        endpoints=max(endpoints,float(max(abs(cpu[[0,-1]]-x[[0,-1]]))))
        assert E.half66(cpu)<=E.half66(x)+1e-6
        fade,lo,hi,line=E.limits66(x,y)
        assert np.all(cpu-y>=lo-1.0001e-7)and np.all(cpu-y<=hi+1.0001e-7)
        alone=predict([(x,s)])[0][0]
        isolation=max(isolation,float(max(abs(alone-z))))
        evalue=max(evalue,float(max(abs(edge-E.edge350(s,y)))))
        for _ in range(4):
            v=rng.normal(size=len(s))
            je,jz=hand(s,x,v)
            eps=2e-6
            op1=predict([(x,s+eps*v)])[0]
            op2=predict([(x,s-eps*v)])[0]
            fd=max(fd,float(max(abs(je-(op1[2]-op2[2])/(2*eps)))))
            fdall=max(fdall,float(max(abs(jz-(op1[0]-op2[0])/(2*eps)))))
        report.append(dict(n=len(x),project=bool(chain),factor=f,fallback=fb,
          cpu_training_max=float(max(abs(z-cpu))),cpu_training_max32=float(max(abs(f32[j][0]-cpu))),
          cpu_change=float(max(abs(cpu-y))),training_station45=float(z[45]-y[45])if j==0 else None))
    assert report[0]['fallback']and report[0]['cpu_training_max32']>.16
    assert report[1]['project']and not report[1]['fallback']
    assert isolation<1e-9 and reverse<1e-9 and evalue<1e-10 and endpoints==0.
    assert fd<1e-6 and fdall<1e-6
    metrics=dict(reverse=reverse,isolation=isolation,analytic_edge=fd,analytic_train_projection=fdall,edge_match=evalue,endpoints=endpoints)
    print(metrics)
    print(*[x for x in report if x['n']in (51,52,53,130)],sep='\n')
    with (HERE/'synthetic.json').open('x')as f:json.dump(dict(inputs=signatures,cases=report,metrics=metrics),f,indent=2)

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/review350/derivative.py

同文位置 后期/short_bias_agent/review350/derivative.py

原文 SHA-256 3de91444b010e9e8bc4681d8a861c5f431b40dc7cbc665f2a4e21519688c83c4

~~~~~python
"""Frozen physical objective's one-sided derivative. No test truth, GPU, training or fitting."""
from terminal import *
from check import Tensor,Tools,sumseg,extract
import ast

FROZEN='03beee05091eeac4b35b8f08fce3d396eeb58e0b54b5baba7eac1e12907fc1e8'
PRE='92fcfe3aa13159f9bdd9d1bedcedcdf1c9a629c3def5746aa5b003c96fd867a8'
ITEMS=['route_gain','block_gain','edge_grade','grade_100m','level','curvature','route_3d','block_3d']
Tensor.square=lambda x:np.square(x)
Tools.sqrt=np.sqrt
Tools.long=np.int64
Tools.stack=lambda seq,dim:arr(np.stack(seq,dim))
def toarr(x,dtype=float):return arr(np.asarray(x,dtype=dtype))
def paired(q,mode):
    # No station network inputs required to evaluate a constant physical coefficient.
    x=np.empty((len(q['y']),0))
    return x,x,q['y']
env=dict(t=Tools,np=np,arr=toarr,sumseg=sumseg,Counter=Counter,DILATIONS=E.DILATIONS,
         paired66=paired,half66=E.half66,limits66=E.limits66,projection66=project)
for source,select in [('fit41.py',['robust']),('network66.py',['training66','pack66','components66']),('scale239.py',['ref'])]:
    tree=ast.parse((SRC/source).read_bytes())
    active=[q for q in tree.body if isinstance(q,ast.FunctionDef)and q.name in select]
    assert len(active)==len(select)
    exec(compile(ast.Module(body=active,type_ignores=[]),source,'exec'),env)
    if source=='network66.py':
        assignment,=[n for n in tree.body if isinstance(n,ast.Assign)and ast.unparse(n.targets[0])=='W66']
        weights=np.array(ast.literal_eval(assignment.value))

def jac(batch,signal):
    # Derivative for increasing phi at the upper endpoint, evaluated from below.
    delta,rise,f=project(batch,signal)
    assert np.all(f==1.),'active physical projection requires separate check'
    fade,lo,hi,dy,_,_,offset,reference,variation,arc,step=batch['u']
    km,gain,_,_=batch['v']
    q=np.tanh(signal/4.)
    free=8*fade*q
    hdot=2*fade*(1-q*q)*signal*((lo<=free)&(free<=hi))
    dd=(hdot-np.roll(hdot,1))*batch['first']
    # derivative of abs(d) from the left if d is zero
    tvdot=.5*np.where(abs(rise)<1.e-12,-abs(dd),np.sign(rise)*dd)
    arc_dot=dd*rise/np.hypot(step,rise)
    b25,n25=batch['long']
    b5,n5=batch['short']
    counts=batch['counts']
    ids=batch['ii']
    def route(x):return sumseg(x,counts)
    def dloss(err,slope,units):
        return (err/np.hypot(err,units))*(slope/units)
    upr=0.;block=0.
    for side in (1,-1):
        edge_error=.5*abs(rise)-variation+.5*side*(rise-reference)
        change=tvdot+.5*side*dd
        upr+=.5*dloss(route(edge_error),route(change),.025*gain+.38*km)
        block+=.5*sumseg(dloss(sumseg(edge_error,b25),sumseg(change,b25),1.7),n25)/n25
    e=rise-reference
    slope=route(dloss(e,dd,.85))/(counts-1)
    hundred=sumseg(dloss(sumseg(e,b5),sumseg(dd,b5),2.4),n5)/n5
    def center(x):return x-(route(x)/counts)[ids]
    level=route(dloss(center(offset+delta),center(hdot),4.))/counts
    curv=route(dloss(e-np.roll(e,1),dd-np.roll(dd,1),.85)*batch['inner'])/(counts-2)
    error=np.hypot(step,rise)-step-arc
    slant=dloss(route(error),route(arc_dot),.011*gain+.17*km)
    small=sumseg(dloss(sumseg(error,b25),sumseg(arc_dot,b25),.5),n25)/n25
    return np.column_stack((upr,block,slope,hundred,level,curv,slant,small))

def check_frozen(plan,reg):
    assert sha('权重冻结350.json')==FROZEN and checksum(HERE/'derivative_plan.md')==PRE
    freeze=read('权重冻结350.json')
    assert len(freeze['files'])==60 and freeze['plan']==reg
    assert sha('训练记录350.csv')==freeze['log']
    assert all(sha(name)==h for name,h in freeze['files'].items())
    assert len(plan['seeds'])==3 and plan['epochs']==36
    assert json.loads((HERE/'terminal_summary.json').read_bytes())['lock']==FROZEN

def dataset(spec,split,train,grid,archives):
    assert set(train).isdisjoint(split['test']) and split['minimum_m']>5100
    assert {spec['rows'][i]['group']for i in train}.isdisjoint({spec['rows'][i]['group']for i in split['test']})
    vals={}
    for i in train:
        pos=max(j for j,k in enumerate(ORIGIN) if i>=k)
        # Only this fold's declared training targets are opened, one npz member per id.
        z=archives[pos]['z'+str(i-ORIGIN[pos])]
        if i>=1297:
            assert len(z)>=9
            z=env['ref'](z,80)
        h=grid[str(i)]
        y=E.prior224(h[0],'T')
        row=spec['rows'][i]
        assert len(z)==len(y)*2-1 and np.isfinite(z).all()
        vals[i]=env['training66'](dict(h=h,y=y,z=z,km=float(row['km']),r=row),'residual')
    assert set(vals)==set(train)
    out=env['pack66'](vals,train,spec['parts'])
    expected=sum(bool(set(part)&set(train)) for part in spec['parts'])
    assert len(spec['parts'])==10 and len(out)==expected and sum(len(b['ids'])for b in out)==len(train)
    assert abs(sum(float(b['wt'].sum()) for b in out)-10)<1e-8
    return out

def study(j,batches,spec):
    records={}
    totals=np.zeros(8)
    for b in batches:
        signal=op(arr(np.full(len(b['first']),100.)),b['u'][3])
        assert np.tanh(100.)==1.
        at=env['components66'](b,signal)
        deriv=jac(b,signal)
        estimates=[(at-env['components66'](b,(1.-eps)*signal))/eps for eps in (1e-5,5e-6)]
        assert all(np.all(np.isfinite(a))for a in [at,deriv,*estimates])
        totals+=(b['wt']@deriv)*weights/10
        for k,idx in enumerate(b['ids']):
            assert idx not in records
            records[idx]=[at[k],deriv[k],estimates[0][k],estimates[1][k]]
    fam=np.asarray([spec['rows'][i]['group']for i in records])
    _,inv,count=np.unique(fam,return_inverse=True,return_counts=True)
    w=1./(count[inv]*len(count))
    values=np.asarray(list(records.values()))
    averages=np.tensordot(w,values,axes=(0,0))
    base,analytic,fd1,fd2=averages
    weighted=analytic*weights
    assert np.max(abs(totals-weighted))<1e-9
    ind=values[:,1,:]@weights
    grouped=np.bincount(inv,weights=ind)/count
    assert abs(np.mean(grouped)-weighted.sum())<1.e-8
    d1=fd1@weights;d2=fd2@weights
    out=dict(fold=j,n=len(records),families=len(count),batches=len(batches),loss=float(base@weights),
             gradient=float(weighted.sum()),fd1=float(d1),fd2=float(d2),
             fd_gap=float(abs(d2-weighted.sum())),fd_item_max_abs=float(max(abs(fd2-analytic))),
             pos_routes=int((ind>0).sum()),neg_routes=int((ind<0).sum()),
             pos_fam=int((grouped>0).sum()),neg_fam=int((grouped<0).sum()),
             weighted_route_positive=float(w@(ind>0)),positive_mass=float(w@np.maximum(ind,0)),
             negative_mass=float(w@np.minimum(ind,0)),by_item=[])
    for k,item in enumerate(ITEMS):
        out['by_item'].append(dict(name=item,weight=weights[k],loss=base[k],d=analytic[k],wd=weighted[k],fd1=fd1[k],fd2=fd2[k]))
    print(j,len(records),len(count),round(weighted.sum(),7),'gap',round(out['fd_gap'],9),
          out['pos_fam'],out['neg_fam'],np.round(weighted,5),flush=True)
    return out

def main():
    plan,spec,reg=register()
    check_frozen(plan,reg)
    tick=perf_counter()
    records=[]
    with ExitStack()as stack:
        def load(f):return stack.enter_context(np.load(f,allow_pickle=False))
        grid=load(SRC/'原位九列224.npz')
        archives=[load(p)for p in ARCHIVES]
        for j,r in enumerate(spec['splits'][:10]):
            train=[i for i in r['train']if i not in plan['skip']]
            for seed in plan['seeds']:
                doc=read(f'边通量350Fs{seed}_{j}.json')
                assert doc['plan']==reg and doc['train']==train and doc['test']==r['test']
            batches=dataset(spec,r,train,grid,archives)
            records.append(study(j,batches,spec))
            del batches
    sign=np.array([q['gradient']for q in records])
    threshold=np.maximum([10*q['fd_gap']for q in records],1e-6)
    direction='negative' if (sign < -threshold).all() else 'positive' if (sign>threshold).all() else 'unresolved'
    checks={k:checksum(HERE/k)for k in ['check.py','terminal.py','derivative.py','derivative_plan.md']}
    save('derivative.json',dict(frozen=FROZEN,scale=sha('scale239.py'),files=checks,decision=direction,rows=records))
    print(direction,round(perf_counter()-tick,2))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/review350/gate.py

同文位置 后期/short_bias_agent/review350/gate.py

原文 SHA-256 52e84217ddb7ef0afa689bce0764dcd3283e19766ed0b7ea7ee80e7497e3c55c

~~~~~python
"""Gate logic only. Read source expressions, no score files."""
from pathlib import Path
import ast,hashlib,itertools,json
here=Path(__file__).resolve().parent
src=here.parent.parent

def find(file):
    tree=ast.parse((src/file).read_bytes())
    for n in ast.walk(tree):
        if file=='grade352.py' and isinstance(n,ast.keyword)and n.arg=='screen'and isinstance(n.value,ast.BoolOp):
            return compile(ast.Expression(n.value),file,'eval')
        if file=='audit352.py' and isinstance(n,ast.Compare) and ast.unparse(n.comparators[-1])=="report['screen']":
            return compile(ast.Expression(n.left),file,'eval')
    raise ValueError(file)

grade=find('grade352.py')
audit=find('audit352.py')
n=0
for screens in itertools.product([0,1],repeat=6):
    for fb in itertools.product([12,13],repeat=6):
        verdict=[dict(dem='JAXA'if j<3 else 'NASA',fallback=fb[j],screen=screens[j]) for j in range(6)]
        expected=all(screens[:3])and all(x<=12 for x in fb)
        assert eval(grade,dict(verdict=verdict))==expected
        assert eval(audit,dict(passes=screens[:3],fbcounts=fb))==expected
        n+=1
print(n)
with (here/'gate_checked.json').open('x',encoding='utf8')as f:
    json.dump(dict(combinations=n,sha={p:hashlib.sha256((src/p).read_bytes()).hexdigest()
                    for p in ('grade352.py','audit352.py')}),f,indent=2)
~~~~~

## 早期/并行诊断-01/short_bias_agent/review350/saturation.py

同文位置 后期/short_bias_agent/review350/saturation.py

原文 SHA-256 06039734b7018d2bbdcf33b29723ec5ba80949a311c66b1b6dcfe349ce65e634

~~~~~python
"""Secondary frozen comparison on shortest, median and longest training line per model."""
from terminal import *

def main():
    plan,spec,reg=register()
    frozen=read('权重冻结350.json')
    assert len(frozen['files'])==60 and frozen['plan']==reg
    results=[]
    with ExitStack()as stack:
        def load(f):return stack.enter_context(np.load(f,allow_pickle=False))
        geo=[load(f)for f in ARCHIVES]
        raw=load(SRC/'原位九列224.npz')
        for j,r in enumerate(spec['splits'][:10]):
            train=[i for i in r['train']if i not in plan['skip']]
            by_km=sorted(train,key=lambda i:(spec['rows'][i]['km'],i))
            sample=[by_km[0],by_km[len(by_km)//2],by_km[-1]]
            for seed in plan['seeds']:
                w,files=getweights(j,seed,reg,r,train)
                assert all(frozen['files'][name]==value for name,value in files.items())
                for i in sample:
                    a=max(m for m,low in enumerate(ORIGIN) if i>=low)
                    p=geo[a]['p'+str(i-ORIGIN[a])]
                    h=raw[str(i)]
                    km=float(spec['rows'][i]['km'])
                    y,s=network(p,h,km,w)
                    z,fb=E.finish350(h[0],y,s)
                    fixed,fbfixed=E.finish350(h[0],y,np.full(len(s),100.))
                    assert fb==fbfixed==False
                    mean=(s[1:]+s[:-1])/2
                    q=np.tanh(mean)
                    q32=np.tanh(mean.astype('f4'))
                    m=E.totals66(z,1000*km)
                    n=E.totals66(fixed,1000*km)
                    results.append(dict(fold=j,seed=seed,i=i,km=km,edges=len(q),
                        minimum=float(min(mean)),maximum=float(max(mean)),qmin=float(q.min()),
                        jacobian_max=float((1.-q*q).max()),exact32=int((q32==1.).sum()),exact64=int((q==1.).sum()),
                        max_abs_h=float(max(abs(z-fixed))),max_abs_stats=float(max(abs(m-n)))))
    assert len(results)==90
    print(sum(r['edges']for r in results),sum(r['exact32']for r in results),sum(r['exact64']for r in results))
    print({k:[min(r[k]for r in results),max(r[k]for r in results)]for k in ['minimum','maximum','qmin','jacobian_max','max_abs_h','max_abs_stats']})
    save('sample.json',dict(frozen=sha('权重冻结350.json'),terminal=checksum(HERE/'terminal.py'),script=checksum(HERE/'saturation.py'),data=results))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/review350/terminal.py

同文位置 后期/short_bias_agent/review350/terminal.py

原文 SHA-256 dc0bed23a8494256db380cdc56b18f9f23486ed0a924e31649617c0035de6f81

~~~~~python
"""CPU-only terminal states on own training routes, without labels or score tables."""
import sys,json,hashlib,csv,types
from pathlib import Path
from contextlib import ExitStack
from time import perf_counter
from check import E,sha,op,project,prep,arr,HERE,SRC,np
from collections import Counter

ARCH=Path('<local-path>')
ARCHIVES=[ARCH/'development40.npz',ARCH/'extra44.npz',ARCH/'extra51.npz',
          SRC/'新增监督124.npz',SRC/'增补监督100.npz']
ORIGIN=[0,1223,1258,1297,1517]

def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(name):
    return json.loads((SRC/name).read_bytes())

def save(file,node):
    with (HERE/file).open('x',encoding='utf-8')as f:json.dump(node,f,ensure_ascii=False,indent=2)

def register():
    doc='训练登记350.json'
    plan=read(doc)
    for name,h in plan['code'].items():assert sha(name)==h,name
    assert plan['arms']==['F'] and plan['epochs']==36 and plan['seeds']==[4231,4321,4379]
    spec=read('空间冻结140.json')
    assert plan['space']==sha('空间冻结140.json')
    assert plan['source']==sha('原位取样224.json')
    inp=read('原位取样224.json')
    assert set(inp['missing'])==set(plan['skip']) and len(plan['skip'])==13
    assert checksum(SRC/'原位九列224.npz')==inp['files']['原位九列224.npz']
    return plan,spec,sha(doc)

def getweights(j,seed,reg,split,train):
    base=f'边通量350Fs{seed}_{j}'
    name=base+'.json'
    if not (SRC/name).is_file():return None
    info=read(name)
    assert info['train']==train and info['test']==split['test']
    assert info['j']==j and info['seed']==seed and info['arm']=='F'
    assert info['plan']==reg and len(info['loss'])==36
    weightfile=base+'.npz'
    assert sha(weightfile)==info['model']
    with np.load(SRC/weightfile,allow_pickle=False)as bundle:
        weights={name:bundle[name].astype(float)for name in bundle.files}
    assert sum(v.size for v in weights.values())==6461
    return weights,{name:sha(name),weightfile:info['model']}

# Existing inference path, intercept the network scalar and restore control to the caller.
network=types.FunctionType(E.predict350.__code__,dict(E.predict350.__globals__,finish350=lambda x,y,z:(y,z)))

def diagnostics(route,y,s):
    h=route[1];x=h[0]
    cpu,fb=E.finish350(x,y,s)
    z,proj=E.finish66(x,y,E.edge350(s,y))
    if fb:assert proj and np.array_equal(cpu,y)
    else:assert np.array_equal(cpu,z)
    assert np.array_equal(cpu[[0,-1]],x[[0,-1]])and E.half66(cpu)<=E.half66(x)+1e-6
    # Replay exact projection66 and op350 source through NumPy as independent controls.
    b,sig=prep([(x,s)],float)
    raw=op(sig,b['u'][3])
    delta,grad,frac=project(b,raw)
    unguarded=y+np.asarray(delta)
    err=float(np.max(abs(unguarded-cpu)))
    assert np.max(abs(unguarded-z))<1e-6
    assert np.max(abs(np.diff(unguarded)-grad[1:]))<1e-7
    a=b['u']
    fade,lo,hi,dy=map(np.asarray,a[:4])
    eligible=(fade>0)&(hi>lo)
    nonflat=dy[1:]!=0
    active=nonflat & (eligible[1:]|eligible[:-1])
    effect=active & (abs(dy[1:])>1.e-8)
    u=np.tanh((s[:-1]+s[1:])/2)
    assert len(u)==len(y)-1
    hi_sat=(u>=.99)
    lo_sat=(u<=-.99)
    # Single precision terminal operator check only. No assertion of GPU execution.
    b32=dict(b,u=b['u'].astype(np.float32),v=b['v'].astype(np.float32))
    d32,_,f32=project(b32,op(sig.astype(np.float32),b32['u'][3]))
    d32=np.asarray(d32)
    box32=bool(np.any(d32<lo-1.e-7)or np.any(d32>hi+1.e-7))
    box32tol=bool(np.any(d32<lo-1.e-4)or np.any(d32>hi+1.e-4))
    vals=dict(n=len(u),short52=int(len(y)==52),projection=int(proj),fallback=int(fb),train_projection=int(frac[0]<1.),
       train_fail=int(err>1e-6),f32_projection=int(f32[0]<1.),f32_box_1e7=int(box32),f32_box_1e4=int(box32tol),
       f32_diff1e4=int(np.max(abs(y+d32-cpu))>1.e-4),near99=int(np.sum(abs(abs(u)-.99)<1e-6)),maxdiff=err,
       maxdiff32=float(np.max(abs(y+d32-cpu))),maxdiff_pre=float(np.max(abs(y+d32-unguarded))))
    for label,mask in [('all',np.ones_like(active)),('nonflat',nonflat),('active',active),('effect',effect)]:
        vals[label]=int(mask.sum())
        vals[label+'_pos']=int((hi_sat&mask).sum())
        vals[label+'_neg']=int((lo_sat&mask).sum())
    return vals

def combine(rows):
    out={}
    for field in rows[0]:
        out[field]=(max if field.startswith('max')else sum)(r[field]for r in rows)
    return out

def main():
    plan,spec,reg=register()
    script=checksum(HERE/'terminal.py')
    checks=checksum(HERE/'check.py')
    tick=perf_counter()
    merged=[]
    records={}
    names=[]
    with ExitStack()as stack:
        def reader(f):return stack.enter_context(np.load(f,allow_pickle=False))
        grid=reader(SRC/'原位九列224.npz')
        geo=[reader(f)for f in ARCHIVES]
        for j,r in enumerate(spec['splits'][:10]):
            assert r['area']=='full'and r['minimum_m']>5100
            train=[i for i in r['train']if i not in plan['skip']]
            assert set(train).isdisjoint(r['test'])
            assert {spec['rows'][i]['group']for i in train}.isdisjoint({spec['rows'][i]['group']for i in r['test']})
            todo={}
            for seed in plan['seeds']:
                net=getweights(j,seed,reg,r,train)
                if net is None:continue
                w,files=net
                names.append(files)
                target=HERE/f'terminal_{j}_{seed}.json'
                note=dict(fold=j,seed=seed,reg=reg,files=files,script=script,check=checks,ntrain=len(train))
                if target.is_file():
                    saved=json.loads(target.read_bytes())
                    assert all(saved[k]==v for k,v in note.items())
                    merged.append(saved)
                    records[target.name]=checksum(target)
                else:todo[seed]=(target,note,w,[])
            if not todo:continue
            for i in train:
                a=max(k for k,v in enumerate(ORIGIN)if v<=i)
                p=geo[a]['p'+str(i-ORIGIN[a])]
                h=grid[str(i)]
                assert h.shape==(9,len(p))and np.isfinite(h).all()
                route=(p,h,float(spec['rows'][i]['km']))
                for seed,(_,_,w,rows)in todo.items():
                    y,s=network(*route,w)
                    info=diagnostics(route,y,s)
                    rows.append(info)
            for seed,(target,note,w,rows)in todo.items():
                totals=combine(rows)
                flags=[i for i,x in zip(train,rows,strict=True)if x['fallback']or x['projection']or x['train_projection']or x['train_fail']]
                data=dict(**note,totals=totals,affected=flags)
                save(target.name,data)
                records[target.name]=checksum(target)
                merged.append(data)
                print(j,seed,len(train),totals['projection'],totals['fallback'],totals['train_fail'],
                  round(100*totals['active_pos']/max(1,totals['active']),3),round(100*totals['active_neg']/max(1,totals['active']),3),round(perf_counter()-tick,1),flush=True)
    if len(merged)<30 or not (SRC/'权重冻结350.json').exists():
        print('intermediate',len(merged),flush=True)
        return
    frozen=read('权重冻结350.json')
    manifest={k:v for files in names for k,v in files.items()}
    assert len(merged)==30 and frozen['plan']==reg and len(manifest)==60 and manifest==frozen['files']
    assert frozen['log']==sha('训练记录350.csv')
    groups={}
    for sd in [*plan['seeds'],'all']:
        rows=[r for r in merged if sd=='all'or r['seed']==sd]
        total=combine([r['totals'] for r in rows])
        total['lines']=sum(r['ntrain']for r in rows)
        groups[sd]=total
    save('terminal_summary.json',dict(groups=groups,checks=records,lock=sha('权重冻结350.json')))
    print('final',groups['all'],flush=True)

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/shape.py

同文位置 后期/short_bias_agent/shape.py

原文 SHA-256 37f6875bdc3cce2976d504d9761c3296fd04c80e5d29ad2ed4f6a03b0110eb51

~~~~~python
"""Oracle-only test of global slope factors. Never export adjusted profiles."""
from probe import OUT,P,SETS,SEEDS,sha,save,np,json,ARCH,ARCHIVES,ExitStack,archive_idx
from grade import read,family
from scipy.ndimage import maximum_filter1d,minimum_filter1d
from collections import defaultdict

def integrate(h,km,m):
    # Piecewise-linear height, arc and variation, integrated across blocks.
    diff=np.diff(h,axis=0)
    n=len(diff)
    edge=np.abs(diff)/2
    d3=np.hypot(diff,1000*km/n)
    x=np.linspace(0,n,m+1)
    def pieces(length):
        cum=np.pad(length.cumsum(0),((1,0),(0,0)))
        i=np.minimum(np.floor(x).astype(int),n-1)
        return np.diff(cum[i]+(x-i)[:,None]*length[i],axis=0)
    return pieces(edge),pieces(d3)

def ideal(h,raw,target,cap):
    dy=np.diff(h)
    up=np.maximum(dy,0).sum()
    down=-np.minimum(dy,0).sum()
    if min(up,down)<1e-7 or len(h)<53 or (np.diff(raw)>=0).all() or (np.diff(raw)<=0).all():
        return np.column_stack((h,h,h))
    b=np.clip(target,abs(up-down)/2,cap)-(up+down)/2
    gain=np.where(dy>=0,b/up,b/down)
    u=np.r_[0.,np.cumsum(gain*dy)]
    assert abs(u[-1])<1e-6
    u[-1]=0.
    z=np.column_stack((h,h+u,h+u*8/max(8,np.max(abs(u)))))
    assert np.max(abs(z[[0,-1]]-raw[[0,-1],None]))<1e-7
    d=np.diff(z,axis=0)
    assert np.max(np.abs(d).sum(0)/2)<=cap+2e-6
    assert np.min(np.sign(dy)[:,None]*d)>-1e-7
    assert np.max(np.abs(d[dy==0]),initial=0)<1e-7
    assert abs(np.abs(d[:,1]).sum()/2-(up+down)/2-b)<1e-6
    return z

def series():
    spec=json.loads((P/'空间冻结140.json').read_bytes())
    hard=set(spec['splits'][16]['test'])
    known={int(r['i']):r for r in read(P/'JAXA扩域偏差348.csv')}
    truth={int(r['i']):r for r in read(P/'JAXA级联逐线276.csv')if r['method']=='274Rs4231'}
    assert known.keys()==truth.keys() and len(truth)==1284
    with ExitStack() as stack:
        def load(path):return stack.enter_context(np.load(path,allow_pickle=False))
        raw=load(P/'原位九列224.npz')
        geo=[load(ARCH/n) for n in ARCHIVES]
        for j,split in enumerate(spec['splits'][:10]):
            models=[load(P/f'JAXA{stem}_{j}.npz')for _,stem in SETS]
            for i in split['test']:
                if i not in known:continue
                meta=known[i]
                regular=meta['level']=='常规'
                if not regular and i not in hard:continue
                km=float(meta['km'])
                n=max(1,round(km*2))
                short=km<10
                a,b=archive_idx(i)
                ref=geo[a]['z'+str(b)]
                assert ref.ndim==1
                ground=ref[::2]
                vt,dt=integrate(ref[:,None],km,n)
                g=vt.sum()
                halfdist=integrate(ground[:,None],km,n)[1].sum()
                assert abs(g-.5*(float(truth[i]['gold_up'])+float(truth[i]['gold_down'])))<1e-6
                assert abs(dt.sum()-1000*float(truth[i]['gold3_km']))<1e-5
                center=raw[str(i)][0]
                cap=abs(np.diff(center)).sum()/2
                low=minimum_filter1d(center,7,mode='nearest')
                high=maximum_filter1d(center,7,mode='nearest')
                for (model,_),loader in zip(SETS,models,strict=True):
                    for seed,h in zip(SEEDS,loader[str(i)],strict=True):
                        z=ideal(h,center,g,cap)
                        rev=ideal(h[::-1],center[::-1],g,cap)[::-1]
                        reverse=np.max(abs(z-rev))
                        assert reverse<1e-5
                        assert len(h)==len(ground)
                        v,d=integrate(z,km,n)
                        vb,db=integrate(rev,km,n)
                        assert np.max(np.abs(v-vb))+np.max(np.abs(d-db))<1e-5
                        error=100*(abs(v.sum(0)-g)+abs(float(meta['endpoint_m']))/2)/max(g,1e-9)
                        diff=z-ground[:,None]
                        shape=np.mean(abs(diff-diff.mean(0)),axis=0)
                        outside=((z>np.maximum(high,h)[:,None]+1e-6)|(z<np.minimum(low,h)[:,None]-1e-6))
                        tags=[]
                        if regular:
                            tags=['常规']+(['常规短']if short else [])
                            if error[0]>6:tags+=['超限'+t for t in tags]
                        if i in hard: tags+=['困难']+(['困难短']if short else [])
                        metrics=np.stack([abs(d.sum(0)-dt.sum()),abs(d.sum(0)-halfdist),
                            abs(v-vt).mean(0),abs(d-dt).mean(0),shape,error<=6,~outside.any(0),
                            outside.mean(0),np.max(abs(z-h[:,None]),axis=0)],axis=1)
                        yield model,seed,tags,meta['family'],metrics,reverse

def main():
    checks=json.loads((OUT/'locked.json').read_bytes())['files']
    for p in [P/'空间冻结140.json',P/'原位九列224.npz',*[ARCH/n for n in ARCHIVES],
                 *[P/f'JAXA{stem}_{j}.npz'for _,stem in SETS for j in range(10)]]:
        assert sha(p)==checks[p.name]
    panels=defaultdict(list)
    worst=0.
    for model,seed,labels,group,metrics,rev in series():
        for tag in labels:panels[model,seed,tag].append((group,metrics))
        worst=max(worst,float(rev))
    results=[]
    for (model,seed,tag),items in panels.items():
        fam,m=zip(*items)
        f,k,w=family(fam)
        if tag.startswith('超限'):assert f>=10
        values=np.asarray(m)
        per=np.zeros((f,3,values.shape[2]))
        np.add.at(per,k,(f*w)[:,None,None]*values)
        base,y,z=per.mean(0)
        wboot=np.random.default_rng(90148).multinomial(f,np.ones(f)/f,size=4096)/f
        bs=((wboot@per.reshape(f,-1)).reshape(4096,3,-1))
        ratio=1-bs[:,1,:5]/bs[:,0,:5]
        lo,hi=np.quantile(ratio,[.025,.975],axis=0)
        res=dict(model=model,seed=seed,stratum=tag,n=len(items),families=f)
        for j,name in enumerate(['d3','d3_half','block_half','block_d3','shape','pass6','all_inside','outside','max_dz']):
            for label,mean in zip(('base','Y','Z'),(base,y,z),strict=True):res[name+'_'+label]=mean[j]
            if j<5:res.update({name+'_drop':1-y[j]/base[j],name+'_lo':lo[j],name+'_hi':hi[j]})
        if tag.startswith('超限'):
            print(model,seed,tag,len(items),*[round(res[k],4)for k in
                ['d3_drop','d3_lo','d3_hi','d3_half_drop','block_half_drop','block_d3_drop','shape_drop',
                'pass6_Z','all_inside_Z','outside_Z','max_dz_Y']])
        results.append(res)
    assert len(results)==6*6
    files={f.name:sha(f)for f in [OUT/'shape_plan.md',OUT/'shape.py',P/'JAXA级联逐线276.csv',P/'JAXA扩域偏差348.csv',OUT/'locked.json']}
    files['shape.csv']=save(OUT/'shape.csv',results)
    print(save(OUT/'shape_checked.json',dict(max_reverse_m=worst,files=files)))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/short_bias_agent/spread.py

同文位置 后期/short_bias_agent/spread.py

原文 SHA-256 c300d2ff2e7e61003f59bcf447c7481e79ac9b243389a71e5ea007fac5f6466b

~~~~~python
"""Disjoint algebraic contributions to 3D error. No new profile generated."""
from grade import read,family
from probe import OUT,P,sha,save,np
from collections import defaultdict

def main():
    path=OUT/'totals.csv'
    a=P/'JAXA扩域偏差348.csv'
    b=P/'JAXA级联逐线276.csv'
    known={int(r['i']):r for r in read(a)}
    ref={int(r['i']):r for r in read(b)if r['method']=='274Rs4231'}
    assert len(known)==1284 and known.keys()==ref.keys()
    groups=defaultdict(list)
    checks=0.
    for r in read(path):
        i=int(r['i'])
        k=known[i]
        z=ref[i]
        v=float(r['base_half'])
        d=float(r['base_d3'])
        g=.5*(float(z['gold_up'])+float(z['gold_down']))
        dg=float(z['gold3_km'])*1000
        km=float(k['km'])
        x=km*1000
        error=100*(abs(v-g)+.5*abs(float(k['endpoint_m'])))/max(g,1e-12)
        j=d-np.hypot(x,2*v)
        jg=dg-np.hypot(x,2*g)
        assert min(j,jg)>-1e-6
        A=(np.hypot(x,2*v)-np.hypot(x,2*g))/km
        B=(j-jg)/km
        assert A*(v-g)>=-1e-9
        checks=max(checks,abs(d-dg-(A+B)*km))
        assert checks < 1.e-6
        cancel=min(1.,max(0.,-B/A)) if A!=0 else 0.
        nums=np.array([cancel,float(A*(A+B)<0),float(A*B<0),A,B,abs(A),abs(B),abs(A+B),j/km,jg/km])
        masks=[k['level']]
        if k['level']=='常规':
            masks.append('常规'+('短'if km<10 else '中'if km<30 else '长'))
            if error>6:
                more=['超限常规']+(['超限常规短']if km<10 else [])
                masks+=more+[m+('高'if v>g else '低')for m in more]
        if int(k['hard']):
            masks.append('困难')
            if km<10:masks.append('困难短')
        for tag in masks:groups[r['model'],r['seed'],tag].append((k['family'],nums))
    result=[]
    for (name,seed,label),values in groups.items():
        fam,s=zip(*values)
        f,k,w=family(fam)
        s=np.array(s)
        average=w@s
        metrics=dict(zip(['canceled','opposite','offset','A','B','absA','absB','absD','J','Jg'],average))
        bygroup=np.bincount(k,weights=w*s[:,0])*f
        lo,hi=np.quantile(np.random.default_rng(90147).choice(bygroup,size=(4096,f)).mean(axis=1),[.025,.975])
        result.append(dict(model=name,seed=seed,stratum=label,n=len(s),families=f,lo=lo,hi=hi,**metrics))
        if label in ['超限常规','超限常规短']:
            print(name,seed,label,len(s),f,*[round(y,4)for y in [average[0],lo,hi,*average[1:]]])
    assert len(result)==6*14
    files={f.name:sha(f)for f in [OUT/'spread_plan.md',OUT/'spread.py',path,a,b]}
    files['spread.csv']=save(OUT/'spread.csv',result)
    print(save(OUT/'spread_checked.json',dict(max_error=checks,files=files)))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-01/terrain_net_agent/audit.py

同文位置 后期/terrain_net_agent/audit.py

原文 SHA-256 740e7c27d58aab7e8c61fa26052202fcc162dfbaddf6b2848b7ab79479ae6290

~~~~~python
"""Recompute primary sets without probe.partial or probe.derivatives."""
import numpy as np
import json
from collections import defaultdict
from pathlib import Path
from probe import OUT, INPUTS, SEEDS, checked, locked, digest, save, prep


def read_refs():
    meta = locked(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    spec = locked(39,"空间冻结140.json","e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65")
    nine = locked(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")
    rows = locked(15,"扩样折52.json",meta["扩样折52.json"])["rows"]
    manifest = locked(72,"研究清单276.json","e1b88ca935d947cbc1bc35ef52e7f8d3c8f4cb9c695b942cf5e80747ee2126b0")
    name = "JAXA级联冻结275.json"
    variants = locked(72,name,manifest[name])
    assert variants["tags"]==["274Rs"+str(seed) for seed in SEEDS]
    assert len(rows)==1297 and len(nine["missing"])==13
    for i,row in enumerate(rows):
        assert row["key"]==spec["rows"][i]["key"]
    return meta,spec,nine,rows,variants


def fold_stats(spec,skip):
    counts = []
    covered = set()
    for k,split in enumerate(spec["splits"][:10]):
        assert split["fold"]==k and split["minimum_m"]>5100.
        tr,te = set(split["train"]),set(split["test"])
        t,v = [{spec["rows"][i]["group"] for i in indexes} for indexes in (tr,te)]
        assert not t&v and not covered&te
        assert len(t)==split["training_groups"] and len(v)==split["eval_groups"]
        covered |= te
        counts.append(dict(fold=k,train=len(tr-skip),eval=len(te-skip),excluded=len(te&skip),
                           overlap=len(t&v),gap_m=split["minimum_m"]))
    assert covered==set(range(1297))
    return counts


def route_data(refs):
    meta,spec,nine,rows,variants = refs
    skip = set(nine["missing"])
    paths = [(checked(15,f,meta[f]),count) for f,count in INPUTS]
    bank = {}
    for fold,split in enumerate(spec["splits"][:10]):
        name = f"JAXA级联剖面275_{fold}.npz"
        with np.load(checked(72,name,variants["files"][name]),allow_pickle=False) as y:
            assert set(map(int,y.files))==set(split["test"])-skip
            for key in y.files:
                bank[int(key)] = y[key].astype(float)
    assert len(bank)==1284
    i = 0
    f = "原位九列224.npz"
    with np.load(checked(60,f,nine["files"][f]), allow_pickle=False) as h:
        for path,count in paths:
            with np.load(path,allow_pickle=False) as arc:
                for k in range(count):
                    if i in bank:
                        p,z = [arc[a+str(k)].astype(float) for a in "pz"]
                        y = bank.pop(i)
                        obs = h[str(i)].astype(float)
                        assert p.shape==(len(y[0]),2) and len(z)==2*len(p)-1
                        assert np.max(abs(y[:,[0,-1]]-obs[0,[0,-1]]))<1e-6
                        yield i,p,obs,z,y
                    i+=1
    assert not bank and i==1297


def direct(y,z,delta,km,raw):
    def diff(seq):
        return seq[5:] - seq[:-5]
    targets = np.column_stack((diff(z[::2])-diff(y),diff(delta[:,0])))
    x = np.column_stack((np.ones(len(targets)),diff(delta[:,1])))
    r = targets-x@np.linalg.lstsq(x,targets,rcond=None)[0]
    denom = np.linalg.norm(r,axis=0)
    rho = np.corrcoef(r.T)[0,1] if min(denom)>=1e-9 else 0.
    def tv(a):
        return np.sum(np.abs(np.diff(a)))/2
    def d3(a):
        return np.linalg.norm(np.stack((np.full(len(a)-1,1000*km/(len(a)-1)), np.diff(a))),axis=0).sum()
    def score(a):
        return np.array([tv(a),d3(a)])
    results = []
    for v in delta.T:
        t = np.diff(y)
        s = np.diff(v)
        nz = (t*s)<0
        dt = min(1e-5, np.min(-.1*t[nz]/s[nz],initial=1e-5))
        a = t+dt*s
        deriv = (np.abs(a)-np.abs(t)).sum()/(2*dt)
        # For near-zero slopes, accumulate changes by exact affine branches.
        if dt<1e-7:
            deriv = np.where(t<0,-s,np.where(t>0,s,np.abs(s))).sum()/2
        d3dir = (d3(y+1e-5*v)-d3(y-1e-5*v))/(2e-5)
        slope = np.array([deriv,d3dir])
        err = score(y)-score(z)
        slope = np.where(err==0,np.abs(slope),slope*np.sign(err))/km
        if tv(y)>=tv(raw)-1e-8 and deriv>0:
            slope[:] = 0
        results.append(slope)
    (a,d),(c,e) = results
    return np.array([rho,a,c,a-c,d,e])


def main():
    assert digest(OUT/"计量.json")=="08dae7c9407e2ae35eed6ae0231eb8295968d5943a163d08c89003854e9eacf5"
    refs = read_refs()
    _,spec,nine,rows,_ = refs
    split = fold_stats(spec,set(nine["missing"]))
    lock,_,_,delta,_,_ = prep()
    old = json.loads((OUT/"计量.json").read_text("utf8"))
    assert old["lock"]==lock
    groups = defaultdict(lambda:defaultdict(list))
    for i,p,h,z,bank in route_data(refs):
        if rows[i]["level"]!="常规":
            continue
        km = float(rows[i]["km"])
        for seed,y in zip(SEEDS,bank,strict=True):
            v = direct(y,z,delta[i],km,h[0])
            for t in (["常规","常规短"] if km<10 else ["常规"]):
                groups[t,seed][spec["rows"][i]["group"]].append(v)
    out = []
    for (panel,seed),families in sorted(groups.items()):
        n = len(families)
        stats = np.stack([np.mean(families[k],axis=0) for k in sorted(families)])
        actual = stats.mean(axis=0)
        prior, = [r for r in old["summary"] if r["panel"]==panel and r["seed"]==seed]
        assert n==prior["groups"] and sum(map(len,families.values()))==prior["n"]
        freq = np.random.default_rng(150040).multinomial(n,np.full(n,1/n),4096)
        bound = np.percentile(freq@stats/n,[2.5,97.5],axis=0)
        previous = np.array([prior[k] for k in ("partial","A_tv","C_tv","A_minus_C","A_d3","C_d3")])
        peak = abs(previous-np.column_stack((actual,bound.T))).max()
        assert peak<1e-6,peak
        # Independent recheck by drawing the indices rather than family counts.
        sample = np.random.default_rng(150042).integers(n,size=(8192,n))
        low,high = np.percentile(stats[sample].mean(axis=1),[2.5,97.5],axis=0)
        assert high[0]<0 and low[1]<=0<=high[1] and low[3]<=0<=high[3]
        out.append(dict(panel=panel,seed=seed,peak=peak,recheck_lo=low.tolist(),recheck_hi=high.tolist()))
    assert len(out)==6
    print(save("复核.json",dict(folds=split,results=out,code=digest(Path(__file__).resolve()))))


if __name__=="__main__":
    main()
~~~~~

## 早期/并行诊断-01/terrain_net_agent/inventory_es.py

同文位置 后期/terrain_net_agent/inventory_es.py

原文 SHA-256 9a90ce5abfc2fd084bbefd411efedd1ae5df44977053dddedc7560e8d02ff01e

~~~~~python
"""Frozen read-only resource index audit. No coordinates or source files exported."""
from pathlib import Path
from collections import Counter
from hashlib import file_digest
import json
from urllib.parse import urlsplit,parse_qs
from PIL import Image

HERE=Path(__file__).resolve().parent
LIB=Path("<local-path>")
BATCH="e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1"
INDEX=LIB/"待导入"/"暂存"/BATCH
PIN={
    "000149/变更/目录与索引/来源记录/路线来源.jsonl":"3db41b231d814315fe1cc9ea95a0d2192d4b3eb767059448d397bd2001b382a0",
    "000152/变更/目录与索引/关联关系/路线资源.jsonl":"1b6b442943c37b22a05df0dbacf295c641ffa0637fc14ec2416f3c2cc57ebc10",
    "000152/变更/目录与索引/资源索引/资源.jsonl":"2809ef10d174b981cd1307481bdbc869d7da4b713f6aaa8442dbde1d851068c3"}


def sha(path):
    assert path.resolve()==path and path.is_file()
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def rows(k):
    p=INDEX/k
    assert sha(p)==PIN[k]
    with p.open(encoding="utf-8-sig") as reader:
        for line in reader:
            yield json.loads(line)


def main():
    assert sha(LIB/"数据/SHA256SUMS.txt")==BATCH
    source=HERE.parent/"西班牙库存103.json"
    assert sha(source)=="8081f84d98b8210de7d37fd779f859b1a78022df796774105645a13220f80a01"
    spec=json.loads(source.read_bytes())
    wanted={v["version"]:v for v in spec["lines"]}
    slots={k for v in wanted.values() for k in v["grids"]}
    assert len(wanted)==42 and len(slots)==87 and slots==set(spec["missing"])
    ids,relations,assets=PIN
    joined={r["版本ID"]:r for r in rows(ids) if r["版本ID"] in wanted}
    assert set(joined)==set(wanted)
    for key,v in wanted.items():
        assert v["hash"]==joined[key]["路线摘要"] and v["key"]==joined[key]["来源编号"]
    linked=[r for r in rows(relations) if r["版本ID"] in wanted]
    names={r["资源路径"] for r in linked}
    catalog={r["路径"]:r for r in rows(assets) if r["路径"] in names or (r["类别"]=="独立测绘" and "/西班牙/" in r["路径"])}
    links=Counter()
    for r in linked:
        a=catalog[r["资源路径"]]
        assert a["SHA256"]==r["资源摘要"] and r["路线摘要"]==wanted[r["版本ID"]]["hash"]
        links[a["类别"]]+=1
    assert links=={"JAXA":43,"NASA":43}
    grids=set()
    sizes=Counter()
    xml={}
    for k,v in catalog.items():
        if "/独立测绘/西班牙/" not in k:
            continue
        p=LIB/"数据"/k
        assert p.is_relative_to(LIB/"数据/其他数据源/独立测绘/西班牙") and sha(p)==v["SHA256"]
        if p.suffix==".xml":
            xml[p.name]=v["SHA256"]
            continue
        assert p.suffix==".tif" and v["产品"]=="MDT"
        url=urlsplit(v["来源"])
        assert url.scheme=="https" and url.hostname=="servicios.idee.es" and url.path=="/wcs-inspire/mdt"
        q=parse_qs(url.query)
        assert q["coverageId"]==["Elevacion4258_5"] and q["format"]==["image/tiff"]
        grids.add(p.stem)
        with Image.open(p) as img:
            assert img.format=="TIFF"
            tags=img.tag_v2
            key=tags[34735][4:]
            codes={key[i]:key[i+3] for i in range(0,len(key),4)}
            sizes[str((img.size,img.mode,codes.get(2048),codes.get(1025),tuple(round(x,10) for x in tags[33550][:2]),str(tags.get(42113))))]+=1
    assert len(grids)==109 and len(xml)==2 and not grids&slots
    print(json.dumps(dict(manifest=BATCH,indexes=PIN,inventory=sha(source),lines=len(wanted),
                          short=sum(v["km"]<10 for v in wanted.values()),links=links,tiffs=len(grids),
                          raster=sizes,metadata=xml,requested=len(slots),missing=len(slots-grids)),indent=1,ensure_ascii=False))


if __name__=="__main__":
    main()
~~~~~

## 早期/并行诊断-01/terrain_net_agent/probe.py

同文位置 后期/terrain_net_agent/probe.py

原文 SHA-256 252b5e291c8d45656c22a75d79e7e371aba0a1bb76b81b0b63bad078ce374998

~~~~~python
"""One CPU-only directional probe. All outputs are derivatives, never product metrics."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import file_digest, sha256
import csv
import json
import sys

import numpy as np
from scipy.linalg import solveh_banded

OUT = Path(__file__).resolve().parent
ROOT = Path("<local-path>")
PLAN = "9fed4e175dbcb1ec42871e8fe2dca3b57590bb50ba4563ef70a1721e754bbfd8"
SEEDS = (4231, 4321, 4379)
INPUTS = (("development40.npz",1223), ("extra44.npz",35), ("extra51.npz",39))


def digest(p):
    assert p.resolve() == p and p.is_file()
    with p.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def checked(k, name, h):
    p = ROOT / f"1.5.0研究-{k}" / name
    assert digest(p) == h, name
    return p


def locked(k, name, h):
    return json.loads(checked(k, name, h).read_bytes())


def projections(g, b):
    mag = np.sum(g*g, axis=1, keepdims=True)
    contrast = 2*g*np.sum(g*b, axis=1, keepdims=True) - mag*b
    return np.stack([contrast, mag*b], axis=1)/(mag[:,None] + .05**2)


def poisson(u, lam):
    n = len(u)-1
    band = np.empty((2,n))
    band[0] = 1+2*lam
    band[1] = -lam
    interior = solveh_banded(band, -lam*np.diff(u, axis=0), lower=True)
    return np.pad(interior, ((1,1),(0,0)))


def direction(h, p, km):
    assert h.shape == (9,len(p)) and p.shape == (len(p),2)
    f = (h[[1,3]]-h[[2,4]]).T/30
    g = (h[[5,7]]-h[[6,8]]).T/90
    proj = projections(g, f-g)
    amp2 = (proj*proj).sum(2)
    assert np.allclose(amp2[:,0], amp2[:,1], atol=1e-13, rtol=1e-13)
    chord = np.diff(p, axis=0)*111195
    chord[:,0] *= np.cos(np.radians((p[1:,1]+p[:-1,1])/2))
    assert np.max(np.linalg.norm(chord,axis=1)) < 21
    edge = ((proj[1:]+proj[:-1])*chord[:,None,:]).sum(2)/4
    pad = np.pad(edge, ((2,2),(0,0)), mode="symmetric")
    u = (pad[:-4]+2*pad[1:-3]+3*pad[2:-2]+2*pad[3:-1]+pad[4:])/9
    step = km*1000/len(edge)
    return poisson(u, (40/step)**2)


def metrics(y, km):
    d = np.diff(y)
    return np.array([.5*abs(d).sum(), np.hypot(d, km*1000/len(d)).sum()])


def derivatives(y, delta, km, gold, cap):
    d, v = np.diff(y), np.diff(delta,axis=0)
    score = metrics(y,km)
    assert score[0] <= cap + 1e-6 and np.all(delta[[0,-1]]==0)
    dtv = .5*np.where(d[:,None]==0., abs(v), np.sign(d[:,None])*v).sum(0)
    d3 = d/np.hypot(d, km*1000/len(d)) @ v
    stop = (score[0] >= cap-1e-8) & (dtv>0)
    a = np.stack([dtv,d3])
    a[:,stop] = 0
    e = score-gold
    return np.where(e[:,None]==0.,abs(a),np.sign(e[:,None])*a)/km


def partial(y, z, delta):
    a = np.column_stack([z[::2]-y, delta])
    d = a[5:]-a[:-5]
    d -= d.mean(0)
    c = d[:,2]
    v = d[:,:2]
    if c@c>1e-20:
        v = v-np.outer(c,c@v)/(c@c)
    mag = np.linalg.norm(v,axis=0)
    if min(mag)<1e-9:
        return 0.
    return (v[:,0] @ v[:,1])/mag.prod()


def tests():
    rng = np.random.default_rng(150040)
    g, b = rng.normal(size=(2,53,2))
    q = np.linalg.qr(rng.normal(size=(2,2)))[0]
    for rot in [q, q[:,::-1]]:
        np.testing.assert_allclose(projections(g@rot,b@rot), projections(g,b)@rot, atol=2e-14)
    p = np.column_stack([np.arange(53)*20/111195,np.zeros(53)])
    p[2] = p[1]
    p[3:,0] -= 20/111195
    h = np.broadcast_to(np.arange(53.),(9,53)).copy()
    for j,r in ((1,15),(5,45)):
        h[j:j+4] += r*np.array([.3,-.3,.2,-.2])[:,None]
    assert abs(direction(h,p,1.04)).max() < 1e-12
    h += rng.normal(size=h.shape)
    h[:,2] = h[:,1]
    d = direction(h,p,1.04)
    np.testing.assert_allclose(d, direction(h[:,::-1]+1500,p[::-1],1.04)[::-1], atol=2e-12)
    u = rng.normal(size=(52,2))
    D = np.diff(np.eye(53),axis=0)[:,1:-1]
    direct = np.linalg.solve(np.eye(51)+4*D.T@D,4*D.T@u)
    np.testing.assert_allclose(poisson(u,4.)[1:-1],direct,atol=1e-13)
    y = rng.integers(-7,9,53).astype(float)
    y[8:11] = y[6]
    for gold in [metrics(y,1.04), np.array([45,1040.])]:
        deriv = derivatives(y,d,1.04,gold,np.inf)
        for j in range(2):
            eps = 1e-6
            actual = abs(metrics(y+eps*d[:,j],1.04)-gold)-abs(metrics(y,1.04)-gold)
            np.testing.assert_allclose(actual/eps/1.04,deriv[:,j],rtol=0,atol=3e-6)
    print("rotation, reflection, affine, vertical, zero chord, reversal, dense solve and derivative checks OK",flush=True)


def save(name,obj):
    file = OUT/name
    content = json.dumps(obj,ensure_ascii=False,indent=1,allow_nan=False)
    assert file.resolve()==file and OUT.name=="terrain_net_agent"
    if file.exists():
        assert file.read_text("utf8")==content
    else:
        with file.open("x",encoding="utf8") as f:
            f.write(content)
    return digest(file)


def prep():
    assert __debug__ and digest(OUT/"设计.md")==PLAN
    meta = locked(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    space = locked(39,"空间冻结140.json","e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65")
    nine = locked(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")
    skip = set(nine["missing"])
    assert len(skip)==13 and max(skip)<1297 and len(space["rows"])==1672
    assert sorted(i for split in space["splits"][:10] for i in split["test"])==list(range(1297))
    for split in space["splits"][:10]:
        assert split["minimum_m"]>5100.
        assert not {space["rows"][i]["group"] for i in split["test"]} & {space["rows"][i]["group"] for i in split["train"]}
    name = "原位九列224.npz"
    files = [(checked(15,f,meta[f]),count) for f,count in INPUTS]
    changes = {}
    caps = {}
    hsh = sha256()
    i = 0
    with np.load(checked(60,name,nine["files"][name]),allow_pickle=False) as a:
        assert set(map(int,a.files))==set(range(1672))-skip
        for f,count in files:
            with np.load(f,allow_pickle=False) as pts:
                for j in range(count):
                    if i not in skip:
                        km = float(space["rows"][i]["km"])
                        h = a[str(i)].astype(float)
                        p = pts["p"+str(j)].astype(float)
                        d = direction(h,p,km)
                        assert np.isfinite(d).all()
                        assert abs(direction(h[:,::-1],p[::-1],km)[::-1]-d).max()<1e-9
                        changes[i] = d
                        caps[i] = metrics(h[0],km)[0]
                        hsh.update(i.to_bytes(4,"little")+d.astype("<f8").tobytes())
                    i+=1
    assert i==1297 and len(changes)==1284
    lock = save("方向冻结.json",dict(version="1.0.0",design=PLAN,code=digest(Path(__file__).resolve()),count=len(changes),missing=sorted(skip),direction=hsh.hexdigest()))
    print("directions sealed",lock,flush=True)
    return lock,files,space,changes,caps,meta


def panels(row,hard):
    km = float(row["km"])
    names = [row["level"]]
    if row["level"]=="常规":
        names.append("常规"+("短" if km<10 else "中" if km<30 else "长"))
    if hard:
        names.append("困难")
        if km<10:
            names.append("困难短")
    return names


def evaluate(lock,files,space,changes,caps,meta):
    hard = set(space["splits"][16]["test"])
    rows = locked(15,"扩样折52.json",meta["扩样折52.json"])["rows"]
    manifest = locked(72,"研究清单276.json","e1b88ca935d947cbc1bc35ef52e7f8d3c8f4cb9c695b942cf5e80747ee2126b0")
    def path(name):
        return checked(72,name,manifest[name])
    tags = json.loads(path("JAXA级联冻结275.json").read_bytes())["tags"]
    assert tags==["274Rs"+str(seed) for seed in SEEDS]
    with path("JAXA级联逐线276.csv").open(encoding="utf-8-sig") as stream:
        reference = {(int(x["i"]),x["method"]):x for x in csv.DictReader(stream) if x["method"] in tags}
    sets = [panels(row,i in hard) for i,row in enumerate(rows)]
    totals = Counter(t for a in sets for t in a)
    assert len(rows)==1297 and [totals[k] for k in ("常规","常规短","困难","困难短")]==[787,311,87,59]
    z = {}
    i = 0
    for f,count in files:
        with np.load(f,allow_pickle=False) as a:
            for j in range(count):
                if i in changes:
                    z[i] = a["z"+str(j)].astype(float)
                i+=1
    stats = defaultdict(lambda:defaultdict(list))
    seen = set()
    for fold,split in enumerate(space["splits"][:10]):
        with np.load(path(f"JAXA级联剖面275_{fold}.npz"),allow_pickle=False) as bank:
            assert set(map(int,bank.files))==set(split["test"])&changes.keys()
            for i in sorted(map(int,bank.files)):
                assert i not in seen
                seen.add(i)
                y = bank[str(i)].astype(float)
                family = space["rows"][i]["group"]
                assert rows[i]["key"]==space["rows"][i]["key"]
                km = float(rows[i]["km"])
                assert y.shape==(3,len(changes[i])) and len(z[i])==2*y.shape[1]-1
                gold = metrics(z[i],km)
                for k,tag in enumerate(tags):
                    r = reference[i,tag]
                    assert r["key"]==rows[i]["key"]
                    for key,actual in [("",metrics(y[k],km)),("gold_",gold)]:
                        col = "gold3_km" if key else "pred3_km"
                        assert abs(actual[1]-1000*float(r[col]))<1e-5
                        assert abs(actual[0]-.5*(float(r[key+"up"])+float(r[key+"down"])))<1e-5
                    rho = partial(y[k],z[i],changes[i])
                    (a,c),(a3,c3) = derivatives(y[k],changes[i],km,gold,caps[i])
                    for t in sets[i]:
                        stats[t,SEEDS[k]][family].append([rho,a,c,a-c,a3,c3])
    assert seen==changes.keys()
    result = []
    passed = []
    for (t,seed),families in sorted(stats.items()):
        mat = np.array([np.mean(families[k],axis=0) for k in sorted(families)])
        n = len(mat)
        assert np.isfinite(mat).all()
        boot = np.random.default_rng(150040).multinomial(n,np.full(n,1./n),4096) @ mat / n
        lo,hi = np.quantile(boot,[.025,.975],axis=0)
        m = mat.mean(0)
        row = dict(panel=t,seed=seed,total=totals[t],n=sum(map(len,families.values())),groups=n)
        for j,name in enumerate(("partial","A_tv","C_tv","A_minus_C","A_d3","C_d3")):
            row[name] = [m[j],lo[j],hi[j]]
        if t in ("常规","常规短"):
            row["pass"] = bool(n>=10 and m[0]>=.05 and lo[0]>0 and hi[1]<0 and hi[3]<0 and m[4]<=0)
            passed.append(row["pass"])
            print(t,seed,n,np.round(m,5),row["pass"],flush=True)
        result.append(row)
    assert len(passed)==6
    mark = save("计量.json",dict(lock=lock,summary=result,passed=all(passed)))
    print("evaluation",mark,all(passed))


if __name__=="__main__":
    tests()
    if sys.argv[1:]==["--development"]:
        evaluate(*prep())
~~~~~

## 早期/并行诊断-01/terrain_net_agent/public_es.py

原文 SHA-256 6a0eacde54962ec88c02eb4ac3aab1a380545ac6e55701cd353218ac43223cbd

~~~~~python
"""Read only public agency documentation, never send route information or persist pages."""
import hashlib
import html
import json
import re
import sys
import time
from urllib.parse import urljoin,urlsplit
from urllib.robotparser import RobotFileParser

import requests
from lxml import html as htm
from lxml import etree

SITES = {
    "ide": ["https://www.idee.es/web/idee/datos-de-alto-valor","https://www.idee.es/web/idee/servicios"],
    "pnoa": ["https://pnoa.ign.es/web/portal/pnoa-lidar/especificaciones-tecnicas"],
    "lidar": ["https://pnoa.ign.es/web/portal/pnoa-lidar/visualizadores-y-servicios-web",
              "https://pnoa.ign.es/web/portal/pnoa-lidar/segunda-cobertura"],
    "eu": ["<source-url>"],
    "icv": ["https://data.europa.eu/api/hub/search/datasets/spaicv030201_2009cval0500",
            "<source-url>"],
    "val": ["<source-url>"],
    "icv_list": ["<source-url>"],
    "icv_info": ["<source-url>"],
    "national": ["https://data.europa.eu/api/hub/search/datasets/spaignmdt05~~3",
                 "https://data.europa.eu/api/hub/search/datasets/spaignmdt05"],
    "processes": ["<source-url>"],
    "coverages": ["<source-url>",
                  "<source-url>"],
    "detail": ["<source-url>",
               "https://api-coverages.idee.es/openapi",
               "<source-url>"],
    "html_docs": ["<source-url>",
                  "<source-url>",
                  "<source-url>"],
    "xyz_docs": ["https://xyz-mdt.idee.es/"],
    "eu_xyz": ["<source-url>"],
    "elev": ["<source-url>",
             "<source-url>"],
    "datos": ["https://datos.gob.es/apidata/catalog/dataset/title/MDT05.json"],
    "legal": ["https://pnoa.ign.es/aviso-legal","https://pnoa.ign.es/web/portal/pnoa-lidar/primera-cobertura"],
    "wcs": ["<source-url>",
            "<source-url>"]
}


def get(url,limit):
    # No redirects, netrc or dispatch of credentials. Only fixed, reviewed public URLs.
    with requests.get(url,auth=lambda req:req,stream=True,timeout=(8,14),allow_redirects=False,
                      headers={"User-Agent":"terrain-data-research/1.0"}) as response:
        print(response.status_code,url,flush=True)
        if response.status_code!=200:
            target=response.headers.get("location","")
            if target and not urlsplit(target).query and not urlsplit(target).username:
                print("redirect",target[:180],flush=True)
            return response.status_code,b""
        b=response.raw.read(limit+1,decode_content=True)
        if len(b)>limit:
            raise ValueError("size limit")
        return 200,b


def read(group):
    entries = SITES[group]
    base = urlsplit(entries[0])
    assert base.scheme=="https" and all(urlsplit(u).netloc==base.netloc for u in entries)
    status,raw=get(urljoin(entries[0],"/robots.txt"),200000)
    if status not in (200,404) or (status==200 and b"<html" in raw.lower()):
        print("rules unavailable",flush=True)
        return
    rules=RobotFileParser()
    rules.parse(raw.decode("utf8","replace").splitlines())
    for url in entries:
        if not rules.can_fetch("*",url) or not rules.can_fetch("terrain-data-research",url):
            print("disallowed",flush=True)
            continue
        time.sleep(max(3.,rules.crawl_delay("*") or 0,rules.crawl_delay("terrain-data-research") or 0))
        code,body=get(url,3500000)
        if code!=200:
            break
        print("sha256",hashlib.sha256(body).hexdigest(),flush=True)
        if group=="detail" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            if "paths" in obj:
                print("API",str(obj.get("info"))[:660])
                for k,v in obj["paths"].items():
                    if "coverage" in k.lower() and ("4258_5_PB" in k or "{" in k) and k.lower().endswith("coverage"):
                        view=v["get"]
                        print("URL",k,view.get("description"),view.get("summary"))
                        params=obj.get("components",{}).get("parameters",{})
                        for param in view.get("parameters",[]):
                            if "$ref" in param:
                                param=params.get(param["$ref"].split("/")[-1],param)
                            print("PARAM",str(param)[:440])
                        print("OUTPUT",str(view.get("responses"))[:460])
                        break
            else:
                print("metadata",json.dumps({k:v for k,v in obj.items() if k!="links"},ensure_ascii=False)[:1350])
                for link in obj.get("links",[]):
                    print(link.get("type"),link.get("href"))
            continue
        if group=="coverages" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            for entry in obj.get("collections",[]):
                print("coverage",entry.get("id"),str(entry.get("title"))[:160])
                if re.search(r"(\b5\s*m|_5\b|MDT0?5|MDT0?2|\b2\s*m)",str(entry.get("id"))+str(entry.get("title")),re.I):
                    print("selected",json.dumps(entry,ensure_ascii=False)[:1750])
            if not obj.get("collections"):
                for key in ("title","description","links"):
                    print(key,json.dumps(obj.get(key),ensure_ascii=False)[:1800])
            continue
        if group=="elev" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            for k in ("id","title","description","inputs","outputs","links","version","jobControlOptions","outputTransmission","licence"):
                if k in obj:
                    print(k,json.dumps(obj[k],ensure_ascii=False)[:2600])
            continue
        if group=="processes" and body.lstrip().startswith(b"{"):
            for entry in json.loads(body).get("processes",[]):
                print("process",entry.get("id"),str(entry.get("title"))[:130],str(entry.get("description"))[:170])
            continue
        if group in ("eu","datos","icv","val","national","eu_xyz") and body.lstrip().startswith(b"{"):
            data=json.loads(body)
            res=data.get("result",{})
            items=res.get("items",res.get("results",[]))
            if isinstance(res,dict) and "title" in res:
                items=[res]
            print("items",len(items),list(res.keys())[:10])
            for item in items[:20]:
                local=lambda o:o.get("es",o.get("en","")) if isinstance(o,dict) else str(o)
                title = local(item.get("title",""))
                if not re.search("terreno|MDT|VALENCI|Valencia|DTM|xyz|raster.dem",title,re.I):
                    continue
                print(title[:155],str(item.get("id",""))[:170])
                print(local(item.get("description",""))[:1250])
                for d in item.get("distribution",item.get("distributions",[]))[:6]:
                    print("lic",str(d.get("licence",d.get("license","")))[:180])
                    for field in ["accessURL","downloadURL","access_url","download_url"]:
                        if field in d:
                            val=str(d[field])
                            if not re.search("token|password|api.?key",val,re.I):
                                print(field,val[:970])
            continue
        if group in ("wcs","icv_info"):
            t=etree.fromstring(body,etree.XMLParser(no_network=True,resolve_entities=False))
            print("root",t.tag)
            for node in t.iter():
                if not isinstance(node.tag,str):
                    continue
                key=etree.QName(node).localname
                if key in ("CoverageId","nativeFormat","formatSupported","pos","high","low","offsetVector","ExceptionText","Title","Name","axisLabels","lowerCorner","upperCorner","nilValue","AccessConstraints","Fees","Abstract") and node.text:
                    print(key,node.text.strip()[:320])
                if key=="Envelope":
                    print(dict(node.attrib))
            if "Capabilities" not in t.tag or b"Elevacion4258_5" not in body:
                break
            continue
        tree=htm.fromstring(body.decode("utf8","replace"))
        if group in ("html_docs","xyz_docs"):
            if body.lstrip().startswith(b"{"):
                print("schema",json.dumps(json.loads(body),ensure_ascii=False)[:1150])
                continue
            for line in body.decode("utf8","replace").splitlines():
                if re.search(r"bbox|\?f=COG|coverage[?]|GeoTIFF|descarga|solicitud|ejemplo|\.pdf|altura|ejecuci|raster-dem|terrain.rgb|formatos|limit|api-coverages|tilesize|zoom",line,re.I):
                    if not re.search("token|apikey|password",line,re.I):
                        print("doc",line.strip()[:430])
            continue
        if group=="icv_list":
            print("title",tree.xpath("//title/text()")[:2])
            print("forms",[(x.get("action","").split("?")[0],x.get("method")) for x in tree.xpath("//form")][:3])
            print("links",len(tree.xpath("//a[@href]")))
            print("fields",[(x.tag,x.get("name")) for x in tree.xpath("//select|//input")][:12])
            print("options",[x.text_content()[:50] for x in tree.xpath("//option")][:8])
            links = [urljoin(url,x.get("href")) for x in tree.xpath("//a[@href]")]
            print("sheet links",[v for v in links if re.search(r"tif|hoja|.zip",v,re.I) and not re.search(r"token|password|api.?key",v,re.I)][:5])
        for el in tree.xpath("//p|//tr|//li[not(ancestor::nav)]"):
            label = " ".join(el.text_content().split())
            if 15<len(label)<1200 and re.search("wcs|cobertura de|servicios? (web|de descargas)|ortométrica|[0-9] puntos|licencia|reutilizaci|Valencia|WMS|ATOM|MDT|PNOA-LiDAR|ETRS89|STAC|modelo digital del terreno",label,re.I):
                print(label)
        rows=set()
        for elem in tree.xpath("//a[@href]"):
            link=urljoin(url,elem.get("href"))
            label=" ".join(elem.text_content().split())
            bits=urlsplit(link)
            if bits.scheme!="https" or bits.username or bits.query or bits.fragment or len(link)>300:
                continue
            if group=="lidar" and (bits.hostname=="pnoa.ign.es" and "/web/portal/" in link):
                continue
            if group=="lidar" or re.search(r"mdt|modelos.digital|terreno|elevaci|coberturas|datos.abiertos|lidar|licencia|api[. -]|wcs|stac|ortomet|acceso.a|geoserveis|atom|documentaci|.xlsx|.csv",label+link,re.I):
                rows.add((link,label[:90]))
        for link,label in sorted(rows):
            print(link,html.unescape(label))
        print("done",flush=True)


if __name__=="__main__":
    try:
        read(sys.argv[1])
    except requests.RequestException as exc:
        print(type(exc).__name__,type(exc.__context__).__name__,type(getattr(exc.__context__,"reason",None)).__name__,flush=True)
        sys.exit(3)
~~~~~

## 早期/并行诊断-01/terrain_net_agent/registration.py

同文位置 后期/terrain_net_agent/registration.py

原文 SHA-256 0190995d9af64eae32c689ab870e175896adf80ec1493c1bdd2e681cce52c167

~~~~~python
"""Spatial leave-one-cell-out identification only. No predictions or offset exports."""
from collections import defaultdict, Counter
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
from audit import read_refs, fold_stats, route_data
from probe import OUT, SEEDS, panels, save, digest

PLAN = "a5a6884e5107a8c1d4704a17c9f7f40956188fa54c6eea24d244a3d9d39d8c49"
TOOLS = {"probe.py":"252b5e291c8d45656c22a75d79e7e371aba0a1bb76b81b0b63bad078ce374998",
         "audit.py":"740e7c27d58aab7e8c61fa26052202fcc162dfbaddf6b2848b7ab79479ae6290"}


def ecef(p):
    lon,lat = np.radians(p.T)
    return 6371000*np.column_stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)))


def blocks(p):
    xyz = ecef(p)
    _,labels = np.unique(np.floor(xyz/1000),axis=0,return_inverse=True)
    labels = labels.reshape(-1)
    neighbours = cKDTree(xyz).query_ball_point(xyz,200.,return_sorted=False)
    marker = np.full(len(p),-1,dtype=int)
    splits = []
    for label in range(labels.max()+1):
        test = np.flatnonzero(labels==label)
        keep = np.ones(len(p),dtype=bool)
        keep[np.concatenate([neighbours[i] for i in test])] = False
        train = np.flatnonzero(keep)
        if len(train)<30:
            continue
        assert not keep[test].any()
        # Explicit second check against all fitting stations only for this held-out cube.
        gap = cKDTree(xyz[test]).query(xyz[train],distance_upper_bound=200.00000001)[0]
        assert np.all(gap>200.)
        marker[test] = len(splits)
        splits.append((train,test))
    mask = (marker[:-5]>=0)
    for j in range(1,6):
        mask &= marker[:-5]==marker[j:len(marker)-5+j]
    return splits,marker>=0,mask


def smooth(h):
    g = (h[[1,3]]-h[[2,4]]).T/30.
    a = np.pad(g, ((2,2),(0,0)), mode="symmetric")
    return (a[:-4]+2*a[1:-3]+3*a[2:-2]+2*a[3:-1]+a[4:])/9


def fit(g,errors,splits):
    # Intercepts are unpenalized, one constrained two-dimensional fit for each seed.
    nb,ns = len(splits),errors.shape[1]
    center = np.zeros((nb,2))
    const = np.zeros((nb,ns))
    lhs = np.zeros((nb,2,2))
    rhs = np.zeros((nb,2,ns))
    for j,(train,_) in enumerate(splits):
        x = g[train]
        y = errors[train]
        center[j] = x.mean(0)
        const[j] = y.mean(0)
        x -= center[j]
        lhs[j] = x.T @ x
        rhs[j] = x.T @ (y-const[j])
    w,u = np.linalg.eigh(lhs)
    active = w>np.maximum(1e-16, 1e-12*w[:,-1:])
    rot = np.swapaxes(u,1,2) @ rhs
    rot = np.where(active[:,:,None],rot,0.)
    w = np.where(active,w,1.)[:,:,None]
    free = rot/w
    large = np.linalg.norm(free,axis=1)>10.
    if large.any():
        lo = np.zeros((nb,1,ns))
        hi = np.linalg.norm(rot,axis=1,keepdims=True)/10.
        for _ in range(55):
            mid = (hi+lo)/2
            too_far = (np.sum((rot/(w+mid))**2,axis=1,keepdims=True)>100)
            lo,hi = np.where(too_far,mid,lo),np.where(too_far,hi,mid)
        free = np.where(large[:,None,:],rot/(w+hi),free)
    offset = u @ free
    assert np.max(np.linalg.norm(offset,axis=1)) < 10.0000001
    return center,const,offset


def response(g,errors,splits):
    mu,c,d = fit(g,errors,splits)
    v = np.full_like(errors,np.nan)
    h = np.full_like(errors,np.nan)
    fixed = np.full_like(errors,np.nan)
    for j,(_,test) in enumerate(splits):
        v[test] = c[j]
        h[test] = c[j]+(g[test]-mu[j])@d[j]
        fixed[test] = c[j]+g[test]@d[j]
    return v,h,fixed


def tests():
    rng = np.random.default_rng(150041)
    a = np.linspace(0,5500/111195,276)
    p = np.column_stack((np.r_[a,a[::-1]],np.zeros(552)))
    splits,ok,windows = blocks(p)
    assert len(splits)>=5 and ok.all() and windows.mean()>.8
    xyz = ecef(p)
    for tr,te in splits:
        d = np.linalg.norm(xyz[:,None,:]-xyz[te][None,:,:],axis=2)
        assert np.array_equal(np.flatnonzero(d.min(1)>200.),tr)
    g = rng.normal(size=(len(p),2))
    known = np.array([[0.,4.,14.],[0.,-5.,-12.]])
    errors = g@known+np.array([3.,8.,-2.])
    _,_,offset = fit(g,errors,splits)
    assert np.max(abs(offset[:,:,:2]-known[:,:2]))<1e-12
    assert np.max(abs(np.linalg.norm(offset[:,:,2],axis=1)-10.))<1e-10
    # Optimality at a boundary against a dense circle.
    t = np.arange(4096)*(np.pi/2048)
    alt = 10*np.stack((np.sin(t),np.cos(t)))
    for j,(tr,te) in enumerate(splits):
        x = g[tr]-g[tr].mean(0)
        a = x.T@x
        v = offset[j,:,2]-known[:,2]
        other = alt-known[:,2,None]
        assert v@a@v <= ((a@other)*other).sum(0).min()+1e-8
    r = response(g,errors,splits)
    e = errors.copy()
    test = splits[0][1]
    e[test] += 999
    alt = response(g,e,splits)
    assert all(np.array_equal(l[test],q[test]) for l,q in zip(r,alt))
    rev = response(g[::-1],errors[::-1],blocks(p[::-1])[0])
    assert all(np.max(abs(l-q[::-1]))<1e-10 for l,q in zip(r,rev))
    assert np.max(abs(fit(np.full_like(g,.1),errors,splits)[2]))==0
    print("vertical, rigid, cap, singular, spatial gap, reversal, no self influence OK",flush=True)


def tv100(a):
    parts = abs(np.diff(a,axis=0))
    return .5*np.lib.stride_tricks.sliding_window_view(parts,5,axis=0).sum(-1)


def measure(y,z,g,splits,ok,keep):
    errors = z[::2,None]-y.T
    v,h,fixed = response(g,errors,splits)
    assert np.array_equal(np.isfinite(h[:,0]),ok)
    point = [np.mean((errors[ok]-x[ok])**2,0) for x in [v,h,fixed]]
    def step(a):
        return (a[5:]-a[:-5])[keep]
    delta = [np.mean(step(errors-x)**2,0) for x in [v,h]]
    moved = np.mean(step(h-v)**2,0)
    assert np.max(abs(step(h)-step(fixed)))<1e-8 and np.max(abs(step(v)))==0
    raw = abs(np.diff(z)).reshape(-1,2).sum(1)
    ref = np.lib.stride_tricks.sliding_window_view(raw,5).sum(-1)[keep,None]/2
    tv = [np.mean(abs(tv100(y.T+x)[keep]-ref),axis=0) for x in [v,h]]
    assert np.max(abs(tv100(y.T+v)[keep]-tv100(y.T)[keep]))<1e-7
    mat = np.column_stack(point+delta+[moved]+tv)
    assert np.isfinite(mat).all() and mat.shape==(3,8)
    return mat


def group_summary(sets,eligible,counts,available):
    records,profile,tv = [],[],[]
    for name,families in sorted(sets.items()):
        mat = np.stack([np.mean(families[k],axis=0) for k in sorted(families)])
        n = len(mat)
        boot = np.random.default_rng(150041).multinomial(n,np.full(n,1/n),4096)
        draws = (boot@mat.reshape(n,-1)/n).reshape(4096,3,8)
        gain = lambda a: 1.-a[...,[1,4,7]]/a[...,[0,3,6]]
        mid = gain(mat.mean(0))
        lo,hi = np.quantile(gain(draws),[.025,.975],axis=0)
        row = dict(panel=name,total=counts[name],covered=available[name],eligible=eligible[name],groups=n,seeds=[])
        for i,seed in enumerate(SEEDS):
            detail = dict(seed=seed,means=mat.mean(0)[i].tolist())
            for j,label in enumerate(("point_mse","net100_mse","tv100_mae")):
                detail[label] = [mid[i,j],lo[i,j],hi[i,j]]
            row["seeds"].append(detail)
        if name in ("常规短","困难短"):
            coverage = (n>=10 and eligible[name]>=.9*counts[name])
            profile.append(coverage and bool(np.all(mid[:,:2]>=.05) and np.all(lo[:,:2]>0)))
            tv.append(coverage and bool(np.all(lo[:,2]>0)))
            print(name,eligible[name],n,"fractional gains",np.round(mid,4),"lower bounds",np.round(lo,4),flush=True)
        records.append(row)
    assert len(profile)==len(tv)==2
    return records,all(profile),all(profile+tv)


def main():
    assert __debug__ and digest(OUT/"配准诊断设计.md")==PLAN
    assert all(digest(OUT/k)==v for k,v in TOOLS.items())
    refs = read_refs()
    _,spec,nine,rows,_ = refs
    folds = fold_stats(spec,set(nine["missing"]))
    hard = set(spec["splits"][16]["test"])
    tags = [panels(r,i in hard) for i,r in enumerate(rows)]
    counts = Counter(t for a in tags for t in a)
    assert [counts[t] for t in ("常规","常规短","困难","困难短")]==[787,311,87,59]
    available,eligible = Counter(),Counter()
    totals = Counter()
    sets = defaultdict(lambda:defaultdict(list))
    for i,p,h,z,y in route_data(refs):
        available.update(tags[i])
        splits,ok,keep = blocks(p)
        totals.update(dict(blocks=len(splits),stations=len(ok),windows=len(keep),scored_stations=int(ok.sum()),scored_windows=int(keep.sum())))
        if ok.mean()<.5 or keep.mean()<.5:
            continue
        eligible.update(tags[i])
        scores = measure(y,z,smooth(h),splits,ok,keep)
        for tag in tags[i]:
            sets[tag][spec["rows"][i]["group"]].append(scores)
    groups,profile,tv = group_summary(sets,eligible,counts,available)
    print(save("配准诊断.json",dict(code=digest(Path(__file__).resolve()),dependencies=TOOLS,plan=PLAN,
          columns=["point_mse_V","point_mse_H","point_mse_fixed","net100_mse_V","net100_mse_H",
                   "net100_change_ms","tv100_mae_V","tv100_mae_H"],
          folds=folds,totals=totals,groups=groups,profile=profile,variation=tv)))


if __name__=="__main__":
    tests()
    if sys.argv[1:]==["--development"]:
        main()
~~~~~

## 早期/并行诊断-01/terrain_net_agent/registration_audit.py

同文位置 后期/terrain_net_agent/registration_audit.py

原文 SHA-256 e6f5b8376dbcf01c63e2ea987cb7b380759674d1741a974d01d6f23faa8203a4

~~~~~python
"""Cross-check the two primary groups using explicit distances and a secular root solver."""
from collections import defaultdict
import json
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.optimize import brentq
from audit import read_refs,route_data
from probe import OUT,digest,save


def recompute(p,h,z,y):
    a,b = np.deg2rad(p).T
    xyz = np.column_stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)])*6371000
    dist = cdist(xyz,xyz)
    buckets = defaultdict(list)
    for j,cell in enumerate(np.floor(xyz/1000).astype(int)):
        buckets[tuple(cell)].append(j)
    def grad(k):
        x = np.pad((h[k]-h[k+1])/30.,2,mode="symmetric")
        return np.convolve(x,[1,2,3,2,1],"valid")/9
    x = np.column_stack([grad(1),grad(3)])
    residual = z[::2,None]-y.T
    v = np.full_like(residual,np.nan)
    u = np.full_like(residual,np.nan)
    fixed = np.full_like(residual,np.nan)
    starts = []
    for ids in buckets.values():
        fit = np.min(dist[ids],axis=0)>200.
        if fit.sum()<30:
            continue
        assert not fit[ids].any()
        mu = x[fit].mean(0)
        xx = x[fit]-mu
        avg = residual[fit].mean(0)
        yy = residual[fit]-avg
        w = np.linalg.lstsq(xx,yy,rcond=1e-6)[0]
        for k in np.where(np.linalg.norm(w,axis=0)>10.)[0]:
            mat = xx.T@xx
            rhs = xx.T@yy[:,k]
            def solve(t):
                return np.linalg.solve(mat+t*np.eye(2),rhs)
            lam = brentq(lambda t: np.linalg.norm(solve(t))-10.,0.,np.linalg.norm(rhs)+1,xtol=1e-15)
            w[:,k] = solve(lam)
        v[ids] = avg
        u[ids] = avg+(x[ids]-mu)@w
        fixed[ids] = avg+x[ids]@w
        # Sorted adjacent indices, hence five edges inside a single cube.
        starts.extend(j for j,k in zip(ids,ids[5:]) if k==j+5)
    ok = np.isfinite(v[:,0])
    if ok.sum()*2<len(p) or len(starts)*2<len(p)-5:
        return None
    idx = np.asarray(starts)
    g = z[2*idx[:,None]+np.arange(11)]
    ground = np.abs(np.diff(g,axis=1)).sum(axis=1)/2
    error = lambda a: np.mean((residual[ok]-a[ok])**2,axis=0)
    def windows(q):
        a = (y.T+q)[idx[:,None]+np.arange(6)]
        s = a[:,-1]-a[:,0]
        total = np.abs(np.diff(a,axis=1)).sum(axis=1)/2
        return s, np.mean((s-(g[:,-1]-g[:,0])[:,None])**2,axis=0),np.mean(np.abs(total-ground[:,None]),axis=0)
    sv,mv,av = windows(v)
    su,mu,au = windows(u)
    return np.column_stack((error(v),error(u),error(fixed),mv,mu,np.mean((sv-su)**2,axis=0),av,au))


def main():
    prior = OUT/"配准诊断.json"
    lock = digest(prior)
    assert lock=="8a6f0b8dc6feca685c38119ee29ac9ca1ce3522d1e1c4e42382b5e84367bde79"
    summary = json.loads(prior.read_text("utf8"))
    assert digest(OUT/"registration.py")==summary["code"]
    assert all(digest(OUT/k)==v for k,v in summary["dependencies"].items())
    refs = read_refs()
    _,spec,_,rows,_ = refs
    hard = set(spec["splits"][16]["test"])
    groups = defaultdict(lambda:defaultdict(list))
    for i,p,h,z,y in route_data(refs):
        if rows[i]["km"]>=10 or (rows[i]["level"]!="常规" and i not in hard):
            continue
        values = recompute(p,h,z,y)
        if values is None:
            continue
        family = spec["rows"][i]["group"]
        if rows[i]["level"]=="常规":
            groups["常规短"][family].append(values)
        if i in hard:
            groups["困难短"][family].append(values)
    result = []
    assert set(groups)=={"常规短","困难短"}
    for name,byfamily in sorted(groups.items()):
        saved, = [g for g in summary["groups"] if g["panel"]==name]
        n = len(byfamily)
        assert n==saved["groups"] and sum(map(len,byfamily.values()))==saved["eligible"]
        mat = np.stack([np.mean(byfamily[g],axis=0) for g in sorted(byfamily)])
        error = abs(mat.mean(axis=0)-np.array([s["means"] for s in saved["seeds"]])).max()
        assert error<1e-7,error
        # Draw family indices directly. Keep paired metrics within each draw.
        idx = np.random.default_rng(150043).integers(n,size=(8192,n))
        counts = np.stack([np.bincount(r,minlength=n) for r in idx])
        samples = (counts@mat.reshape(n,24)).reshape(8192,3,8)
        gain = 1-samples[:,:,[1,4,7]]/samples[:,:,[0,3,6]]
        lo,hi = np.percentile(gain,[2.5,97.5],axis=0)
        assert np.all(lo[:,0]>0) and np.all(lo[:,1]<=0) and np.all(hi[:,1]>=0)
        assert np.all(lo[:,2]<=0)
        result.append(dict(panel=name,metric_diff=error,lo=lo.tolist(),hi=hi.tolist()))
        print(name,error)
    print(save("配准诊断复核.json",dict(registration=lock,code=digest(Path(__file__).resolve()),results=result)))


if __name__=="__main__":
    main()
~~~~~

## 早期/并行诊断-02/parallel359.py

同文位置 后期/parallel359.py

原文 SHA-256 ed611203f5464025267c1dd8662bb193752435f5623b00081ab613d53847c550

~~~~~python
"""Bounded evidence only. Recheck all signatures, no libraries, third-party material or executables."""
from pathlib import Path
import json,sys,hashlib,shutil
W=Path(__file__).resolve().parent
D=Path('<local-path>')
def sha(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as g:return hashlib.file_digest(g,'sha256').hexdigest()
def main():
 assert __debug__ and D.resolve()==D and D.parent.is_dir()and not D.exists()
 locked={"terrain_net_agent/registration_signal/复核.json":"45e441150dac23b4a27cd42531ec2a6ce7afa9a2b5fd3797cc0034e6d6974a8d","short_bias_agent/conservation357/audit.json":"ab178ec5bf7c24e9c3f1c0cd0556c22d6e682154d39d139a514c89d9a8bcba50","short_bias_agent/spatial_shared/counts357.json":"c64f1d8c731c48b1682d738611e551e251620f48b6141856f2b009e1d12d339e","short_bias_agent/spatial_shared/audit.json":"897601b99212c9363ec966cca3d7c59048ecf87037e62f2da70912edbee8b14d","short_bias_agent/oblique/audit.json":"56b123c6e0128469b8085368cec68a14f8b3680a89ae84c9b9fa4b3e2e4f185c","short_bias_agent/review354/frozen.json":"d6cc78f039cc1e3e4662df8e2836276365883974eed2541b0f87fa32b995131e"}
 for k,h in locked.items():assert sha(W/k)==h
 files={}
 for folder in sorted({str(Path(i).parent)for i in locked}):
  root=W/folder
  assert root.resolve()==root and not root.is_junction()
  for f in root.iterdir():
   if f.is_dir()or '551'in f.name or f.name.startswith(('QC','加拿大','canada','qc_')):continue
   assert f.suffix in ('.csv','.md','.py','.json','.npz')and f.is_file()
   if f.suffix=='.npz':assert f.name=='scores357.npz'
   if f.suffix=='.py':compile(f.read_bytes(),f.name,'exec')
   files[f.relative_to(W).as_posix()]=sha(f)
 for name in ['parallel359.py','并行诊断说明02.md']:files[name]=sha(W/name)
 for name in ['probe.py','audit.py','registration.py']:
  assert sha(W/'terrain_net_agent'/name)==sha(D.parent/'并行诊断-01/terrain_net_agent'/name)
  assert all(k in files for k in locked)
 b=json.dumps(files,sort_keys=True,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(b).hexdigest()
 print(len(files),sum((W/k).stat().st_size for k in files),h)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[h]
 D.mkdir()
 for k,v in sorted(files.items()):
  f=D/k;assert f.resolve()==f and f.is_relative_to(D)
  f.parent.mkdir(exist_ok=True,parents=True)
  with (W/k).open('rb')as src,f.open('xb')as dst:shutil.copyfileobj(src,dst)
  assert sha(f)==v
 a=D/'并行清单.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/conservation357/audit.py

同文位置 后期/short_bias_agent/conservation357/audit.py

原文 SHA-256 696b38e965263ef9e72e3a6fb432fa5e06908eea15122f533e460115fb9f1f99

~~~~~python
"""357 independent coefficient audit, using training geometry and counts only."""
import ast,sys,csv,io,json,hashlib,math
from contextlib import ExitStack
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
OUT=Path(__file__).resolve().parent
S=OUT.parent/'spatial_shared'
P=OUT.parent.parent
sys.path.insert(0,str(S))
from match import ARCH,archive,sha,load
FILES={
  'fit54.py':'0e5dc95ac375a91c14c7d82eb855a9c9550d0df17a64fd22f82701bbd21c1407',
  'fit59.py':'9b1c6fb7a5defeb69a7a3ac13f3bd84bf20c21ba2ccbba7e8f5ed21a23140ebe',
  'fit42.py':'da484c3ca22dca87385f78cc8253f89b80f44d9cb052e60603fc45c9fe05e6d1',
  'fit62.py':'a3ad16c865c0d94571dbcd1128b29c9911d2ed43403ce4b5efb9e2df25a1a543',
  'fit41.py':'58fe3e981b375ad3d3f88a5a7595e8f862d43b66d554acfd9ef06adedf6c2e81',
  'fit357.py':'2de0b5fa86613bd7e35be87f048e1529fec3b467c41670cf726e7975b33c2649',
  'fit274.py':'2ef2561a9bd615e9d1d7ed61a357591c8d8c58027a898ae3365896161cd8da2c',
  '设计357.md':'59e7122b40ac431cf167e57d541b3e669fcffe98e7a8f182fb1a52c6c4f9ea6d'}
PIN='c64f1d8c731c48b1682d738611e551e251620f48b6141856f2b009e1d12d339e'
CHECK='fb9cc16ff47d744eba512eb167ce4119767b3b3affcbdee61f8409f46c3bfaec'
RAD=(10,30,60)
class Tensor(np.ndarray):
    def cpu(self):return self
    def numpy(self):return np.asarray(self)
    def float(self):return self.astype(np.float32)
    def index_select(self,axis,ix):return self.take(ix,axis=axis)
    def contiguous(self):return self
def arr(a,dtype=np.float32):return np.asarray(a,dtype=dtype).view(Tensor)
class Numeric:
    long=np.int64
    float64=np.float64
    float32=np.float32
    zeros_like=np.zeros_like
    def stack(seq,dim):return np.stack(seq,axis=dim).view(Tensor)
    def cat(seq,dim):return np.concatenate(seq,axis=dim).view(Tensor)
    def sum(x,dim):return np.sum(x,axis=dim).view(Tensor)
def segment(x,n):
    return np.add.reduceat(x,np.r_[0,np.asarray(n).cumsum()[:-1]],axis=0).view(Tensor)
def source():
    for f,h in FILES.items():assert sha(P/f)==h,f
    env=dict(np=np,t=Numeric,H=P,FOLDER=S,PIN=PIN,arr=arr,sha=sha,load=load,Counter=Counter,
             sumseg=segment,robust=lambda x:np.ones_like(x,dtype=np.float64).view(Tensor),
             apply62=lambda net,x,w:arr(np.zeros((len(x),2))))
    # Reuse the actual static grouping, mask and loss expressions, without initializing torch.
    names={'fit42':['trainset'],'fit54':['win','make_win'],'fit59':['cum59','make59'],
        'fit62':['gradindex','make62','loss62'],
        'fit357':['counts357','norm357','unit357','weights357','objective']}
    for key,select in names.items():
        tree=ast.parse((P/(key+'.py')).read_bytes())
        xs=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in select]
        assert len(xs)==len(select)
        exec(compile(ast.Module(body=xs,type_ignores=[]),key+'.py','exec'),env)
    env['range62']=lambda x,info:env['cum59'](x,*info[:2])
    base=env['unit357']
    def capture(*args):
        env['raw']=base(*args)
        return env['raw']
    env['unit357']=capture
    return env
def store(name,content):
    path=OUT/name
    if path.exists():assert path.read_bytes()==content,name
    else:
        with path.open('xb') as h:h.write(content)
    return sha(path)
def register(env):
    assert sha(S/'counts357.json')==PIN and sha(S/'check357.json')==CHECK
    pre=load(S/'check357.json')
    assert pre['lock']==PIN and pre['script']==sha(S/'check357.py') and pre['verified_edges']==8301
    base=load(S/'counts357.json')
    assert base['space']==sha(P/'空间冻结140.json')
    spec=load(P/'空间冻结140.json');skip=set(load(P/'原位取样224.json')['missing'])
    assert len(skip)==13 and set(base['skip'])==skip
    used=set()
    for j,fold in enumerate(spec['splits'][:10]):
        tr=[i for i in fold['train']if i not in skip]
        assert fold['minimum_m']>5100 and fold['area']=='full'
        assert tr==base['folds'][j]['train'] and set(tr).isdisjoint(fold['test'])
        assert not {spec['rows'][i]['group']for i in tr}&{spec['rows'][i]['group']for i in fold['test']}
        used.update(tr)
    assert len(used)==685 and used==set(map(int,base['geometry_sha256']))
    counts=env['counts357'](spec,skip)
    nedge={}
    with ExitStack()as pool:
        paths=[*ARCH,P/'新增监督124.npz',P/'增补监督100.npz']
        arc=[pool.enter_context(np.load(f,allow_pickle=False))for f in paths]
        for i in sorted(used):
            a,b=archive(i)if i<1297 else (3,i-1297)if i<1517 else (4,i-1517)
            p=arc[a]['p'+str(b)]
            assert hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()==base['geometry_sha256'][str(i)]
            nedge[i]=len(p)-1
    for fold in base['folds']:
        j=fold['j'];tr=fold['train']
        freq=Counter(spec['rows'][i]['group']for i in tr)
        edge=shared=0
        for i in tr:
            m=counts[f'{j}_{i}']
            assert m.dtype==np.uint16 and m.shape==(nedge[i],)
            assert 1<=m.min()<=m.max()<=freq[spec['rows'][i]['group']]
            assert np.all(m[:5]==1)and np.all(m[-5:]==1)
            edge+=len(m);shared+=int((m>=2).sum())
        assert edge==fold['edges'] and shared==fold['shared']
    return spec,base,counts,nedge
def oracle(m):
    # Independent real-edge reference. No absolute station offset, no cumulative sums.
    v=np.reciprocal(m.astype(float))
    def pool(width):
        q=np.arange(0,len(v),width)
        return np.add.reduceat(v,q),np.minimum(width,len(v)-q)
    def relative(x):return x/x.mean()
    local,e=pool(5);block,d=pool(25)
    scales=[]
    for r in RAD:
        kernel=np.ones(2*r+1)
        def convolve(x):return np.convolve(np.pad(x,r),kernel,'valid')
        scales.append(relative(convolve(local)/convolve(e)))
    return [relative(local/e),relative(block/d),*scales]
def mass(vals,masked):
    return np.array([1.,.48,.36*vals[0],.65*vals[1],.30*vals[1],.85*sum(masked),(.85*.45)*sum(masked)])
def onefold(env,spec,fold,counts,nedge):
    j=fold['j'];tr=fold['train'];meta=spec['rows']
    group=lambda i:meta[i]['group']
    members=Counter(group(i)for i in tr)
    sizes=np.zeros(len(meta),dtype=np.int64)
    for i in tr:sizes[i]=math.ceil(nedge[i]/5)
    ids=np.repeat(np.arange(len(meta)),sizes)
    zero=np.zeros(len(ids),np.float32)
    # The sentinel in the first label column identifies row order. No actual labels are opened.
    batch,_,_=env['trainset']([dict(r=r)for r in meta],zero[:,None],
        (sizes,ids,ids,zero,zero,np.ones_like(zero),spec['parts']),tr)
    parts=[sorted(set(part)&set(tr))for part in spec['parts']if set(part)&set(tr)]
    records=[];family=defaultdict(list)
    loss0=loss1=0.
    for k,(b,part) in enumerate(zip(batch,parts,strict=True)):
        wins=env['make62'](b,b[1])
        ms=[counts[f'{j}_{i}']for i in part]
        actual=tuple(map(np.asarray,env['weights357'](b,wins,ms)))
        raw=env['raw']
        inds,coeff,_,_=wins[1]
        start,end,coeff=[np.asarray(x).reshape(3,-1)for x in [*inds[:2],coeff]]
        loss0+=float(env['loss62'](None,b,wins,'check'))
        loss1+=float(env['objective'](None,b,(wins,actual)))
        ntot=int(sizes[part].sum())
        assert ntot==start.shape[1]==len(actual[0]) and len(actual[2])==3*ntot
        u=t=0
        for idx,(i,m) in enumerate(zip(part,ms,strict=True)):
            n=int(sizes[i]);nb=math.ceil(len(m)/25)
            assert b[4][idx]==n and b[6][idx]==nb
            assert np.all(b[1][u:u+n,0]==i)
            assert np.array_equal(b[5][t:t+nb],np.minimum(5,n-np.arange(0,n,5)))
            w=10/len(members)/members[group(i)]
            assert np.float32(w)==b[-1][idx]
            wt=float(b[-1][idx])
            expected=oracle(m)
            def slices(v):
                return [v[0][u:u+n],v[1][t:t+nb],*v[2].reshape(3,-1)[:,u:u+n]]
            tiny=slices(raw);mapped=slices(actual)
            maxerr=max(float(np.max(abs(a-z)))for a,z in zip(tiny,expected,strict=True))
            assert maxerr<1.e-8
            assert all(np.array_equal(a.astype('f4'),z)for a,z in zip(tiny,mapped,strict=True))
            # Window endpoints and activation are computed without calling win or make59.
            nactive=sum(n>r for r in RAD)
            enabled=[];measured=[];before=[]
            for ri,r in enumerate(RAD):
                pos=u+np.arange(n)
                assert np.array_equal(start[ri,u:u+n],np.clip(pos-r,u,u+n))
                assert np.array_equal(end[ri,u:u+n],np.clip(pos+r+1,u,u+n))
                share=1/nactive if n>r else 0.
                c=coeff[ri,u:u+n]
                assert np.all(c==np.float32(share))
                enabled.append(share);before.append(float(c.mean(dtype=float)))
                measured.append(float(np.multiply(c,mapped[ri+2],dtype=np.float32).mean(dtype=float)))
            means=[float(x.mean(dtype=float))for x in mapped]
            err_mean=max(abs(d-1.)for d in means)
            err_active=max(abs(d-e)for d,e in zip(measured,before))
            old=mass([1,1],before);new=mass(means,measured);target=mass([1,1],enabled)
            err_total=float(max(abs(new.sum()-target.sum()),abs(new.sum()-old.sum())))
            assert max(err_total,err_mean,err_active)<3.e-6
            family[group(i)].append([wt,wt*old.sum(),wt*new.sum()])
            rec=dict(j=j,batch=k,i=i,group=group(i),edges=len(m),local=n,block=nb,
                     tail5=(len(m)-1)%5+1,tail25=(len(m)-1)%25+1,active=nactive,
                     outer=wt,prior=float(old.sum()),current=float(new.sum()),
                     oracle_delta=maxerr,mean_delta=err_mean,active_delta=err_active,mass_delta=err_total)
            for ti,tag in enumerate(['local','block','r10','r30','r60']):
                rec[tag+'_mean']=means[ti]
                rec[tag+'_tv']=float(abs(mapped[ti].astype(float)-1).mean()*.5)
            for r,orig,mod in zip(RAD,before,measured):
                rec[f'before{r}']=orig;rec[f'after{r}']=mod
            records.append(rec)
            u+=n;t+=nb
        assert u==ntot and t==len(actual[1])
    assert len(records)==len(tr)and set(tr)=={r['i']for r in records}
    fam=np.array([np.array(x).sum(0)for x in family.values()])
    assert np.max(abs(fam[:,0]-10/len(members)))<3.e-6 and np.max(abs(fam[:,1]-fam[:,2]))<3.e-6
    outer,m0,m1=fam.sum(0)
    assert abs(outer-10)<3.e-6
    assert np.allclose([loss0,loss1,m1],[m0,m1,m0],rtol=3.e-6,atol=0)
    summary=dict(j=j,n=len(tr),groups=len(fam),batches=len(batch),outer=outer,
               prior=m0,actual=m1,control_code=loss0,reweighted_code=loss1,
               max_family_delta=float(abs(fam[:,1]-fam[:,2]).max()),
               enabled={str(r):sum(int(v['local']>r)for v in records)for r in RAD})
    return records,summary
def main():
    assert __debug__
    env=source()
    spec,base,counts,nedge=register(env)
    evidence=[];by=[]
    for fold in base['folds']:
        records,summary=onefold(env,spec,fold,counts,nedge)
        evidence.extend(records);by.append(summary)
        print(summary['j'],summary['n'],summary['prior'],summary['actual'],flush=True)
    assert len(evidence)==4154 and sum(x['edges']for x in evidence)==5901220
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(evidence[0]));w.writeheader();w.writerows(evidence)
    csv_sha=store('rows.csv',f.getvalue().encode('utf-8-sig'))
    counts={k:sum(x[k]for x in evidence)for k in ['edges','local','block']}
    counts.update(tail5=sum(x['tail5']<5 for x in evidence),tail25=sum(x['tail25']<25 for x in evidence))
    enabled={str(r):sum(x['local']>r for x in evidence)for r in RAD}
    boundary={str(r):sum(x['local']==r for x in evidence)for r in RAD}
    maxima={k:max(x[k]for x in evidence)for k in ['oracle_delta','mean_delta','active_delta','mass_delta']}
    maxima.update(family=max(x['max_family_delta']for x in by),fold=max(abs(x['prior']-x['actual'])for x in by),
                  source_objective=max(abs(x['control_code']-x['reweighted_code'])for x in by))
    tv={}
    for tag in ['local','block','r10','r30','r60']:
        def avg(j):
            data=[x for x in evidence if x['j']==j]
            def wt(x):return x['outer']*(x['before'+tag[1:]]if tag.startswith('r')else 1.)
            return sum(wt(x)*x[tag+'_tv']for x in data)/sum(wt(x)for x in data)
        v=[avg(j)for j in range(10)]
        tv[tag]=[min(v),max(v)]
    root=dict(plan=sha(OUT/'plan.md'),checker=sha(OUT/'audit.py'),source=FILES,
        count_manifest=PIN,verified_sample=CHECK,geometry=len(nedge),rows=len(evidence),rows_sha=csv_sha,
        counts=counts,enabled=enabled,boundary=boundary,max_errors=maxima,weight_tv=tv,folds=by)
    for k in ['counts','enabled','boundary','max_errors','weight_tv']:print(k,root[k])
    print('verified',store('audit.json',json.dumps(root,indent=2,ensure_ascii=False).encode('utf8')))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/oblique/audit.py

同文位置 后期/short_bias_agent/oblique/audit.py

原文 SHA-256 e79684e380f68743ab89b9669b6b933f14c4b9ca3af1a9c8225db1b232ee55ce

~~~~~python
"""Independent event-centered arithmetic and reaggregation on matched training pairs."""
from register import *
import csv,math
from collections import defaultdict
from statistics import mean
VER='2cac9ea3eb39a841f46776c937ea0bbd753f24b4d94534a1abc6775b487a6793'
def audit():
    assert sha(OUT/'verdict.json')==VER
    v=load(OUT/'verdict.json')
    assert sha(OUT/'grade.py')==v['grade'] and sha(OUT/'probe.json')==v['lock']
    q=load(OUT/'probe.json')
    for f,x in q['files'].items():assert sha(OUT/f)==x
    assert q['mask']==sha(OUT/'mask.json')
    specs=locked()
    spec=load(P/'空间冻结140.json')
    allowed={r['i']:r for r in specs['selected']}
    hfile='原位九列224.npz'
    assert sha(P/hfile)==load(P/'原位取样224.json')['files'][hfile]
    with (OUT/'pairs.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
    paired=defaultdict(list)
    for r in rows:paired[int(r['i'])].append(r)
    tally=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    side_err=0.;min_spacing=float('inf');gap=0.;tot=0
    with ExitStack()as pool:
        stack=[pool.enter_context(np.load(p,allow_pickle=False))for p in PATHS]
        nine=pool.enter_context(np.load(P/hfile,allow_pickle=False))
        for i,lines in paired.items():
            a,b=slot(i);meta=allowed[i]
            tr=spec['splits'][meta['j']]
            assert i in tr['train']and i not in tr['test']and all(spec['rows'][k]['group']!=meta['group']for k in tr['test'])
            p=stack[a]['p'+str(b)];h=nine[str(i)]
            z=stack[a]['z'+str(b)]
            assert hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest()==v['surveys'][str(i)]
            chosen=defaultdict(set)
            for r in lines:
                assert int(r['j'])==meta['j']
                seed=int(r['seed']);sign=int(r['sign'])
                pts=[]
                for tag in ['pos','neg']:
                    def val(k):return float(r[tag+'_'+k])
                    idx=int(val('idx'));P0=val('p')
                    assert 9<=idx<len(p)-9 and idx not in chosen[seed]
                    chosen[seed].add(idx)
                    east,north=p[idx+4]-p[idx-4]
                    east*=math.cos(math.radians(p[idx][1]))
                    side=5 if abs(east)<=abs(north) else 7
                    def strength(k,delta):
                        u=idx+delta
                        def t(m):return float(h[k,m-2:m+3]@[1,2,3,2,1])*sign/9
                        return t(u)-max(t(u-4),t(u+4))
                    l=[strength(side,u)for u in range(-3,4)]
                    right=[strength(side+1,u)for u in range(-3,4)]
                    A=max(min(x,y)for x,y in zip(l,reversed(right)))
                    B=max(min(x,y)for x,y in zip(l,right))
                    T=math.asinh(max(A,0))-math.asinh(max(B,0))
                    checks=dict(a=A,b=B,t=T,c=min(l[3],right[3]),c0=strength(0,0))
                    side_err=max(side_err,max(abs(vv-val(k))for k,vv in checks.items()))
                    def survey(m):
                        if i<1297:return sign*float(z[m])
                        return sign*float(z[m-4:m+5]@[1,2,3,4,5,4,3,2,1])/25
                    center=2*idx
                    def over(u):return min(survey(u)-survey(center-8),survey(u)-survey(center+8))
                    G=max(over(u)for u in range(center-2,center+3));g=over(center)
                    pts.append(np.array([G-P0,G>=.5,G<=0,g-P0,g>=.5,T],float))
                    tot+=1
                for case in ['all','peak'if sign>0 else 'valley']+(['short']if meta['km']<10 else []):
                    tally[seed,case][meta['group']][i].append(pts[0]-pts[1])
            for idx in chosen.values():
                if len(idx)>1:min_spacing=min(min_spacing,min(np.diff(sorted(idx)))*1000*meta['km']/(len(p)-1))
    assert min_spacing>=180 and side_err<1.e-8
    for a in v['summary']:
        raw=tally[a['seed'],a['case']]
        assert len(raw)==a['families'] and sum(map(len,raw.values()))==a['routes']
        eq=np.mean([np.mean([np.mean(xs,axis=0)for xs in by.values()],axis=0)for by in raw.values()],axis=0)
        for j,k in enumerate(['gap','yes','no','fixed_gap','fixed_yes','T']):
            gap=max(gap,abs(a['stats'][k]['diff']-eq[j]))
    assert gap<1.e-9 and tot==2*q['pairs'] and len(paired)==len(v['surveys'])
    evidence=dict(prior=VER,program=sha(OUT/'audit.py'),items=tot,lines=len(paired),min_spacing=min_spacing,
                  side_error=side_err,summary_error=gap,rows=len(tally))
    print(evidence)
    write(OUT/'audit.json',evidence)
if __name__=='__main__':audit()
~~~~~

## 早期/并行诊断-02/short_bias_agent/oblique/grade.py

同文位置 后期/short_bias_agent/oblique/grade.py

原文 SHA-256 7b5d1115444691b375b90b4f13bff07c933adf1bbfab4022ba9b3e6cf3305be5

~~~~~python
"""Compare lock-fixed pairs to the same fold's training survey. No optimization."""
from register import *
import ast,csv,itertools
PIN='6a5f6f9fd0712b72689a772f153125cd03d26d20e6007169690b68b61612d82f'
def reference(y):
    tree=ast.parse((P/'scale239.py').read_bytes())
    node,=[q for q in tree.body if isinstance(q,ast.FunctionDef)and q.name=='ref']
    env={'np':np}
    exec(compile(ast.Module(body=[node],type_ignores=[]),'scale239.py','exec'),env)
    return env['ref'](y,80)
def read(name):
    with (OUT/name).open(encoding='utf-8-sig')as h:return list(csv.DictReader(h))
def signed(z,k,s):
    u=s*z[2*k]
    a=s*z[2*k-8];b=s*z[2*k+8]
    center=s*z[2*k-2:2*k+3]
    return float(center.max()-max(a,b)),float(u-max(a,b))
def stats(row,z,tag):
    i=int(row[tag+'_idx']);s=int(row[tag+'_s'])
    assert s==int(row['sign']) and s in [-1,1]
    G,g=signed(z,i,s)
    p,m,c0,c,a,b,t=[float(row[tag+'_'+k])for k in ('p','m','c0','c','a','b','t')]
    assert p>=.5 and m>=p and c<=min(a,b)
    assert abs(t-np.arcsinh(max(a,0))+np.arcsinh(max(b,0)))<1.e-12
    return dict(gap=G-p,yes=float(G>=.5),no=float(G<=0),weak=float(0<G<.5),raw=G,p=p,
       fixed_gap=g-p,fixed_yes=float(g>=.5),fixed_no=float(g<=0),T=t,
       x1=np.arcsinh(p)/.35,x2=np.arcsinh(m)/.65,x3=np.arcsinh(c0)/.75,
       x4=np.arcsinh(max(c,0))/.70,x5=np.arcsinh(max(a,b,0))/.65)
def summarize(group,allowed,seed,case):
    pick=[x for x in group if x['seed']==seed and allowed(x)]
    if not pick:return dict(seed=seed,case=case,routes=0,families=0,pairs=0,passed=False)
    keys=list(pick[0]['pos'])
    fam=defaultdict(lambda:defaultdict(list))
    for x in pick:
        fam[x['group']][x['i']].append(np.array([[x[t][k]for k in keys]for t in ['pos','neg']]))
    arr=np.array([np.mean([np.mean(q,axis=0)for q in by.values()],axis=0)for _,by in sorted(fam.items())])
    n=len(arr)
    pos,neg=arr.mean(axis=0)
    delta=arr[:,0]-arr[:,1]
    mean=delta.mean(axis=0)
    rng=np.random.default_rng(60371)
    index=rng.integers(n,size=(4096,n))
    boot=delta[index].mean(axis=1)
    lo,hi=np.quantile(boot,[.025,.975],axis=0)
    tab={k:dict(pos=a,neg=b,diff=x,lo=l,hi=h)for k,a,b,x,l,h in zip(keys,pos,neg,mean,lo,hi,strict=True)}
    nline=len(set(x['i']for x in pick))
    result=dict(seed=seed,case=case,routes=nline,families=n,pairs=len(pick),stats=tab)
    if case=='all':
        result['conditions']=dict(families=n>=15,pairs=len(pick)>=100,
                  gap=bool(tab['gap']['diff']>=.2 and tab['gap']['lo']>0),
                  yes=bool(tab['yes']['diff']>=.05 and tab['yes']['lo']>0),
                  no=bool(tab['no']['diff']<=0),
                  aligned=bool(min(tab[k]['diff']for k in ['fixed_gap','fixed_yes'])>0),
                  balanced=bool(max(abs(tab['x'+str(q)]['diff'])for q in range(1,6))<=.25))
    if case=='short':
        result['conditions']=dict(families=n>=10,pairs=len(pick)>=35,
                  gap=bool(tab['gap']['diff']>0),yes=bool(tab['yes']['diff']>0))
    if 'conditions'in result:result['passed']=all(result['conditions'].values())
    return result
def main():
    assert sha(OUT/'probe.json')==PIN
    reg=load(OUT/'probe.json');assert reg['mask']==sha(OUT/'mask.json')
    for k,v in reg['files'].items():assert sha(OUT/k)==v,k
    d=locked();m={r['i']:r for r in d['selected']}
    coverage={(int(r['i']),int(r['seed'])):r for r in read('coverage.csv')}
    assert set(coverage)==set(itertools.product(m.keys(),SEEDS))
    data=defaultdict(list)
    for r in read('pairs.csv'):
        i=int(r['i']);s=int(r['seed'])
        assert int(r['j'])==m[i]['j'] and s in SEEDS
        data[i].append(r)
    summary=[];seen=defaultdict(list);touch={}
    with ExitStack()as pool:
        archives=[pool.enter_context(np.load(f,allow_pickle=False))for f in PATHS]
        for i,records in sorted(data.items()):
            a,b=slot(i)
            z=archives[a]['z'+str(b)]
            touch[str(i)]=hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest()
            if i>=1297:z=reference(z)
            for r in records:
                s=int(r['seed'])
                row=coverage[i,s]
                assert 2*int(row['n'])-1==len(z)and np.isfinite(z).all()
                v={k:stats(r,z,k)for k in ['pos','neg']}
                for k in v:seen[i,s].append(int(r[k+'_idx']))
                assert v['pos']['T']>0>=v['neg']['T'] and v['pos']['T']-v['neg']['T']>=.15
                assert all(abs(v['pos'][f'x{k}']-v['neg'][f'x{k}'])<=1+1e-10 for k in range(1,6))
                summary.append(dict(**v,**m[i],seed=s,sign=int(r['sign'])))
    for key,row in coverage.items():
        used=np.sort(seen[key])
        assert len(used)==2*int(row['pairs']) and (np.diff(used)*float(row['cell'])>=180).all()
    results=[]
    for s in SEEDS:
        for case,f in [('all',lambda r:True),('short',lambda r:r['km']<10),('peak',lambda r:r['sign']>0),('valley',lambda r:r['sign']<0)]:
            q=summarize(summary,f,s,case)
            selected=[r for (i,t),r in coverage.items()if t==s and f(dict(**m[i],sign=1 if case!='valley'else -1))]
            if case in ['all','short']:
                q['eligible']=len(selected)
                q['events']=sum(int(r['events'])for r in selected)
                q['positive']=sum(int(r['positive'])for r in selected)
            results.append(q)
            print(s,case,q['families'],q['routes'],q['pairs'],q.get('events',''),q.get('conditions',{}))
            for k in ['gap','yes','no','fixed_gap','fixed_yes']:
                if 'stats' in q:
                    cell=q['stats'][k];print(' ',k,' '.join('%+.4f'%cell[x]for x in ['diff','lo','hi']))
    claim=dict(lock=PIN,grade=sha(OUT/'grade.py'),passed=all(q['passed']for q in results if q['case']in ['all','short']),
             surveys=touch,summary=results)
    print('result',claim['passed'],write(OUT/'verdict.json',claim))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/oblique/probe.py

同文位置 后期/short_bias_agent/oblique/probe.py

原文 SHA-256 e00beff43c738c5fe2965eb7a71bdb5000d7f4a5f66434bcbe32adfe0f7d820f

~~~~~python
"""Single-line JAXA-only event selection, matching, no survey, no fitting."""
from register import *
import plain224 as N,engine63 as E
import itertools,time
LOCK='df056cbc0e3c28beb4228c75563b17976100b56485930f5f93e8d38e1a2375de'
CAL=np.array([.35,.65,.75,.70,.65])
def event(p,h,y,km):
    n=len(p)
    assert h.shape==(9,n) and y.shape==(n,) and n>1 and km>0
    ii=np.arange(9,n-9)
    s=np.sign(y[ii]-y[ii-1])
    d=s* (y[ii]-y[ii+1])
    a=s*(y[ii]-y[ii-4]);b=s*(y[ii]-y[ii+4])
    cell=km*1000/(n-1)
    v=np.deg2rad(p[ii+4]-p[ii-4])*6371000
    v[:,0]*=np.cos(np.deg2rad(p[ii,1]))
    chord=np.linalg.norm(v,axis=1)/(8*cell)
    valid=(d>0)&(np.minimum(a,b)>=.5)&(chord>=.75)
    ii=ii[valid];s=s[valid].astype(int);v=v[valid]
    P=np.minimum(a,b)[valid];M=np.maximum(a,b)[valid]
    side=np.where(abs(v[:,0])<=abs(v[:,1]),1,3)
    z=np.vstack([np.convolve(x,[1/9,2/9,3/9,2/9,1/9],'same')for x in h[[0,5,6,7,8]]])
    def strength(k,m):
        u=k[:,None];j=ii[:,None]+m[None,:]
        return np.minimum((z[u,j]-z[u,j-4])*s[:,None],(z[u,j]-z[u,j+4])*s[:,None])
    c0=strength(np.zeros(len(ii),int),np.array([0]))[:,0]
    m=np.arange(-3,4)
    l=strength(side,m);r=strength(side+1,m)
    A=np.minimum(l,r[:,::-1]).max(axis=1)
    B=np.minimum(l,r).max(axis=1)
    C=np.minimum(l[:,3],r[:,3])
    assert np.all(A>=C)and np.all(B>=C)
    T=np.arcsinh(np.maximum(0,A))-np.arcsinh(np.maximum(0,B))
    raw=np.column_stack((ii,s,P,M,c0,A,B,C,T))
    assert np.all(np.isfinite(raw))
    return raw
def pair(ev,cell):
    ix,s,p,m,c0,a,b,c,t=ev.T
    cov=np.arcsinh(np.column_stack((p,m,c0,np.maximum(c,0),np.maximum.reduce([a,b,np.zeros_like(a)]))))
    cand=[]
    for pk in [1,-1]:
        lo=np.where((s==pk)&(t<=0))[0]
        for f in np.where((s==pk)&(t>0))[0]:
            l=lo[((t[f]-t[lo])>=.15)&(abs(ix[f]-ix[lo])*cell>=180)]
            delta=(cov[f]-cov[l])/CAL
            for u,k in zip(l,delta,strict=True):
                if np.all(abs(k)<=1):cand.append((float(k@k),int(f),int(u)))
    banned=np.zeros(len(ix),bool)
    used=[]
    for d,f,u in sorted(cand):
        if banned[f]or banned[u]:continue
        banned|=(np.minimum(abs(ix-ix[f]),abs(ix-ix[u]))*cell<180)
        used.append((f,u))
    return used
def selftest():
    xx=np.arange(-30,31,dtype=float)
    p=np.column_stack((xx*0,xx*20/6371000*180/np.pi))
    y=10-np.abs(xx)*2
    h=np.tile(y,(9,1))
    h[5]=np.roll(y,2)
    h[6]=np.roll(y,-2)
    def trial(x,h,z=y):
        q=event(x,h,z,1.2)
        assert q.shape==(1,9)
        return q[0]
    a=trial(p,h)
    assert a[-1]>.15 and a[5]>a[6]
    np.testing.assert_allclose(trial(p[::-1],h[:,::-1],y[::-1]),a)
    np.testing.assert_allclose(trial(p,h+450,y+450),a,atol=1e-10)
    np.testing.assert_allclose(trial(p,-h,-y)[2:],a[2:])
    np.testing.assert_allclose(trial(p,h[[0,1,2,3,4,6,5,7,8]]),a)
    assert abs(trial(p,np.zeros_like(h))[-1])<1e-12
    h[6]=h[5]
    b=trial(p,h)
    assert b[-1]<-.15 and b[5]<b[6]
    assert not len(event(p,np.zeros_like(h),np.zeros_like(y),1.2))
    toy=np.vstack([a,b,b]);toy[:,0]=[11,21,23]
    assert pair(toy,20)==[(0,1)]
    print('constant, mirror, phase sign, direction, single-use pairing verified',flush=True)
def main():
    assert sha(OUT/'mask.json')==LOCK
    d=locked();selftest()
    hfn='原位九列224.npz'
    assert sha(P/hfn)==load(P/'原位取样224.json')['files'][hfn]
    fp=load(S/'counts357.json')['geometry_sha256']
    tick=time.time();rows=[];pairs=[]
    with ExitStack()as pool:
        nine=pool.enter_context(np.load(P/hfn,allow_pickle=False))
        geo=[pool.enter_context(np.load(f,allow_pickle=False))for f in PATHS]
        for j,sub in itertools.groupby(d['selected'],key=lambda x:x['j']):
            nets={};regs={}
            for seed in SEEDS:
                with np.load(P/f'原位224Ts{seed}_{j}.npz',allow_pickle=False)as z:
                    nets[seed]={k:z[k].astype(float)for k in z.files}
                regs[seed]=E.model63(load(P/f'级联274Rs{seed}_{j}.json'))
            for r in sub:
                i=r['i'];km=r['km'];a,b=slot(i)
                p=geo[a]['p'+str(b)]
                assert hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()==fp[str(i)]
                h=nine[str(i)]
                for seed in SEEDS:
                    v=N.predict224(p,h,km,nets[seed],'T')
                    y=E.correction63(p,h,v,km,regs[seed]);cell=km*1000/(len(y)-1)
                    ev=event(p,h,y,km)
                    picks=pair(ev,cell)
                    rs=event(p[::-1],h[:,::-1],y[::-1],km)[::-1]
                    assert rs.shape==ev.shape
                    rs[:,0]=len(y)-1-rs[:,0]
                    np.testing.assert_allclose(rs,ev,atol=1.e-8,rtol=1.e-9)
                    rows.append(dict(**r,seed=seed,cell=cell,n=len(y),events=len(ev),positive=int((ev[:,-1]>0).sum()),pairs=len(picks)))
                    for f,u in picks:
                        rec=dict(i=i,j=j,seed=seed,sign=int(ev[f,1]))
                        for name,t in zip(['pos','neg'],[f,u]):
                            for k,z in zip(['idx','s','p','m','c0','a','b','c','t'],ev[t],strict=True):
                                rec[name+'_'+k]=int(z)if k in ['idx','s']else float(z)
                        pairs.append(rec)
            print(j,len(rows),len(pairs),round(time.time()-tick,1),flush=True)
    assert len(rows)==3*d['chosen']
    files={'pairs.csv':write(OUT/'pairs.csv',pairs),'coverage.csv':write(OUT/'coverage.csv',rows),'probe.py':sha(OUT/'probe.py')}
    print('frozen',write(OUT/'probe.json',dict(mask=LOCK,files=files,rows=len(rows),pairs=len(pairs))))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/oblique/register.py

同文位置 后期/short_bias_agent/oblique/register.py

原文 SHA-256 6a3716d3aa29c69b4c3e82609ec0398e75f5653fa907bd2adf9517859c51f8a9

~~~~~python
"""Define the training-only, one-fold-per-family mask before taking any samples."""
from pathlib import Path
import sys, hashlib, json
from collections import defaultdict, Counter
from contextlib import ExitStack
import numpy as np
OUT=Path(__file__).resolve().parent
P=OUT.parent.parent
S=OUT.parent/'spatial_shared'
sys.path.insert(0,str(S))
from match import sha,load,write,ARCH,archive,SEEDS
sys.path.insert(0,str(P))
PATHS=[*ARCH,P/'新增监督124.npz',P/'增补监督100.npz']
def slot(i):
    assert 0<=i<1672
    return archive(i) if i<1297 else (3,i-1297) if i<1517 else (4,i-1517)
def mask():
    old=S/'counts357.json'
    assert sha(old)=='c64f1d8c731c48b1682d738611e551e251620f48b6141856f2b009e1d12d339e'
    prior=load(old)
    assert prior['space']==sha(P/'空间冻结140.json')
    residual='权重冻结274.json'
    assert sha(P/residual)=='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
    primary='权重冻结224.json'
    assert sha(P/primary)=='f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2'
    init=load(P/primary);corr=load(P/residual)
    for key,doc in [(224,init),(274,corr)]:
        name=P/f'训练登记{key}.json'
        assert sha(name)==doc['plan']
        plan=load(name)
        assert plan['space']==prior['space'] and plan['skip']==prior['skip'] and plan['seeds']==SEEDS
        assert plan['source']==sha(P/'原位取样224.json')
        for k,v in plan['code'].items():assert sha(P/k)==v,k
    spec=load(P/'空间冻结140.json')
    skip=set(prior['skip'])
    assert len(skip)==13 and skip==set(load(P/'原位取样224.json')['missing'])
    meta=spec['rows']
    families=defaultdict(lambda:defaultdict(list))
    union=set()
    for j,split in enumerate(spec['splits'][:10]):
        tr=[i for i in split['train']if i not in skip]
        te=split['test']
        assert split['area']=='full' and split['minimum_m']>5100
        assert prior['folds'][j]['train']==tr and set(te).isdisjoint(tr)
        assert set(meta[i]['group'] for i in te).isdisjoint(meta[i]['group']for i in tr)
        for s in SEEDS:
            stem=f'原位224Ts{s}_{j}'
            for node,f in [(init,stem+'.json'),(corr,f'级联274Rs{s}_{j}.json')]:
                assert sha(P/f)==node['files'][f]
                obj=load(P/f)
                assert obj['plan']==node['plan'] and obj['j']==j and obj['train']==tr
                assert obj['test']==te and obj['seed']==s
                if node is init:
                    fn=stem+'.npz'
                    assert obj['arm']=='T' and obj['model']==sha(P/fn)==node['files'][fn]
        union.update(tr)
        for i in tr:families[meta[i]['group']][j].append(i)
    chosen=[]
    for g,per_fold in sorted(families.items()):
        j=min(per_fold,key=lambda k:(-len(per_fold[k]),k))
        for i in sorted(per_fold[j]):
            chosen.append(dict(i=i,j=j,group=g,km=float(meta[i]['km'])))
    idx={v['i']for v in chosen}
    assert len(idx)==len(chosen) and idx<=union and not idx&skip
    assert len(union)==685 and union==set(map(int,prior['geometry_sha256']))
    files={f:sha(P/f)for f in ['空间冻结140.json','原位取样224.json',primary,residual,'plain224.py','profile66.py','engine63.py','scale239.py','fit224.py','input224.py']}
    return dict(version='1.0.0',plan=sha(OUT/'plan.md'),registration=sha(OUT/'register.py'),
              geometry_pin=sha(old),files=files,legal_routes=len(union),chosen=len(idx),
              families=len(families),short=sum(v['km']<10 for v in chosen),missing=sorted(union-idx),
              selected=sorted(chosen,key=lambda x:(x['j'],x['i'])))
def locked():
    d=load(OUT/'mask.json')
    assert d==mask()
    return d
if __name__=='__main__':
    d=mask()
    print({k:v for k,v in d.items()if k not in ['selected','files','missing']})
    print('mask',write(OUT/'mask.json',d))
~~~~~
