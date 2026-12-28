# 早期研究与原料接入 · 16

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-540/job530.py

同文位置 后期/job530.py

原文 SHA-256 f23e9499e5e9e8c6e35e1e64cec02be150c966343895886c96632f2f6439d36b

~~~~~python
"""Verify all original + evaluation stations with four IGN cells before preparing the public-route task."""
from survey529 import *
from common87 import S
LOCK529='dac96a8f09e0da6ad70885c3cf60526cf61e23c1ec47ef6c5fa80efb680b04a7'
def task():
 f=H/'法国核验529.json';assert sha(f)==LOCK529
 receipt=load(f);assert receipt['code']==sha(H/'survey529.py')
 assets=registry87(147);items=[];notes=[];seen=set();refs_total=set()
 pages={v['key']:v for v in select529()}
 receipts=[json.loads(t)for t in (H/'格网取回529b.jsonl').read_text('utf8').splitlines()]
 assert len(receipts)==6 and len({q['tile']for q in receipts})==6
 for r in receipt['accepted']:
  k=r['key'];path=file(G,k+'.gpx')
  assert all(v==r[f]for f,v in pages[k].items())and sha(path)==r['raw']
  meta=target513(528)/r['source'];assert sha(meta)==r['sha']
  g=html.fromstring(meta.read_text('utf8'))
  z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
  text=re.search(r'[\d,]+km Longueur \+\d+m Dénivelé positif -\d+m Dénivelé négatif',z).group()
  assert r['title']in z and 'Pédestre'in z
  tree=xml.parse(str(path),xml.XMLParser(no_network=True,resolve_entities=False))
  xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat'])) for z in tree.findall('.//{*}trkpt')])
  q,km=lib.points(path);assert abs(r['km']-km)<1e-8 and len(q)==r['samples']and len(xy)==r['points']
  refs=[];tiles={};missing=[]
  for tag in r['tiles']:
   u=url108(tag)
   why='法国 IGN Géoplateforme WMS，RGE ALTI 高分辨率。CRS:84，512×512，Float32 小端 BIL 原响应。首行北，格网 '+tag+'，1/10800 度，按原始点与约 10 米采样站检查四邻。批次为采集标识。'
   prev=next((v for v in receipts if v['tile']==tag),None)
   if prev and prev.get('verified'):
    assert prev['route_missing']==0 and prev['script']==sha(H/'coast529.py') and prev['key']==k
    why+=f"原幅包含 {262144-prev['valid']} 个异常或无效像元。仅对本线路复核有效，不用于未核站位。"
   if tag in receipt['prior']:
    z=assets['FR',tag];src=S.locate(z['路径']);assert sha(src)==receipt['prior'][tag]==z['SHA256']and z['来源']==u
    refs.append(dict(资源路径=z['路径'],关联依据=why))
   else:
    src=file(G,'rgealti_512_'+tag+'.bin')
    if not src.exists():missing.append(tag);continue
    assert ('FR',tag)not in assets
    assert any(row['tile']==tag and row.get('sha')==sha(src) and row['origin']==u for log in H.glob('格网取回529*.jsonl') for row in map(json.loads,log.read_text('utf8').splitlines()))
    refs.append(dict(文件=src.name,SHA256=sha(src),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261227-529',关联依据=why))
   raw=src.read_bytes()
   if prev:assert prev.get('verified') and sha(src)==prev['sha']
   else:validate108(raw)
   z0=np.frombuffer(raw,'<f4').reshape(512,512).astype(float)
   bad=~(np.isfinite(z0)&(z0>-500)&(z0<5000))
   if prev:assert (~bad).sum()==prev['valid'] and np.all(z0[bad]<=-500)
   z0[bad|(z0 < -20.)]=np.nan;tiles[tag]=z0
  hit=0
  if not missing:
   touched=set()
   def tile(i,j):
    tag=f'{i}_{j}';touched.add(tag);return tiles[tag]
   out=lib.raster(np.vstack((xy,q)),'FR',tile)
   assert set(r['tiles'])==touched
   hit=int((~np.isfinite(out)).sum())
  if hit or missing:
   refs=[]
   print(k,'DTM unavailable',hit,missing,flush=True)
  else:refs_total|=touched
  ev=dict(来源=r['page'],页面摘要=r['sha'],摘录='Pédestre / 03. 590 France (1/3) / '+r['title']+' / '+text)
  items.append(dict(来源类型='公共步道',来源编号=k,赛事或发布机构='Via Columbani',组别或线路=r['title'],国家或地区='法国',运动类型='徒步',运动依据='官网路线活动类别 Pédestre',年份=None,年份依据='公共步道无赛事届次',来源页=r['page'],下载地址=r['link'],文件=path.name,SHA256=r['raw'],已核对=True,证据=[ev],补充证据='法国段公开分段 '+text+('。海岸格网未完整核实，暂不关联测绘。'if not refs else ''),独立测绘=refs))
  notes.append(dict(key=k,km=km,raw=len(xy),samples=len(q),tiles=len(refs),missing='|'.join(missing),invalid=hit,hash=r['raw']))
 assert len(items)==6 and sum(bool(t['独立测绘'])for t in items)>=4
 j=G/'job.json';assert j.resolve()==j
 data=dict(items=items)
 payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert digest==sys.argv[1]and not j.exists()
  with j.open('xb')as stream:stream.write(payload)
  assert sha(j)==digest and load(j)==data
  save('法国逐点530.csv',notes)
 print(len(notes),len(refs_total),sum(r['raw']for r in notes),sum(r['samples']for r in notes),digest,flush=True)
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-540/job537.py

同文位置 后期/job537.py

原文 SHA-256 99ce7f20faaa93256b519e895d70ab5835b89fa06d670bef2f7bd2b4e0a895b7

~~~~~python
"""Use the supported explicit --input location to reference existing GPX files in place."""
from ahp537 import *
PIN='d1d952a27d6bafe199e71c783548fcc293c6c61bb60724f39e30e23ccc17d5a4'
HOME=T.parent.parent
JOB=HOME/'terrain-20261227-537.collect.json'
def local(f):
 assert f.resolve()==f and f.is_file() and (f.is_relative_to(HOME/'数据/线路/公共步道')or f.is_relative_to(G))
 return f.relative_to(HOME).as_posix()
def make():
 assert sha(H/'困难补测537.json')==PIN
 m=load(H/'困难补测537.json')
 assert sha(H/'设计537.md')==m['design']and sha(H/'ahp537.py')==m['script']and sha(H/'rasters214.py')==m['engine']
 assert len(m['reused'])==12 and HOME==S.D.parent and G.resolve()==G and JOB.resolve()==JOB and JOB.parent==HOME
 log=[json.loads(a)for f in H.glob('格网取回537*.jsonl')for a in f.read_text('utf8').splitlines()]
 used={v['来源']for v in index87('资源',148)if v.get('产品')=='RGE-ALTI'}
 pool=registry87(148);oldrel={(r['版本ID'],r['资源路径'])for r in index87('路线资源',148)}
 refs={};grids={};new=set();seen=set();kept=[]
 for k,u in m['urls'].items():
  assert u==url108(k)
  if k in m['reused']:
   x=pool['FR',k];f=S.locate(x['路径'])
   assert f.resolve()==f and u==x['来源']and sha(f)==x['SHA256']==m['reused'][k]
  else:
   f=file(G,'rgealti_512_'+k+'.bin');assert f.resolve()==f and u not in used
   new.add(k)
  b=f.read_bytes();validate108(b);z=np.frombuffer(b,'<f4').reshape(512,512).astype(float)
  z[~np.isfinite(z)|(z<=-500)|(z>=5000)]=np.nan;grids[k]=z
  if k in new:assert any(v['tile']==k and v['origin']==u and not v['error']and v['sha']==sha(f)for v in log)
  why='同一原件补充法国 IGN RGE ALTI 地面 WMS 整幅 BIL，固定分区 '+k+'，CRS:84，512×512，步长 1/10800 度，北行在前，小端 Float32。原始 GPX 和加密站四邻均有效。保留历史点服务关联。'
  if k in m['reused']:refs[k]=dict(资源路径=x['路径'],关联依据=why);continue
  refs[k]=dict(文件=local(f),SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261227-537',关联依据=why)
 items=[];hits=0;active=set()
 for (v,r,s,xy,q),old in zip(sources(),m['rows'],strict=True):
  assert v==old
  tiles=set()
  def grid(i,j):
   k=f'{i}_{j}';tiles.add(k);return grids[k]
  site=np.vstack((xy,q));z=lib.raster(site,'FR',grid)
  assert tiles==set(v['tiles'])and np.isfinite(z).all()and -50<z.min()<=z.max()<4000
  hits+=len(site);active.update(tiles)
  raw=S.locate(r['目标路径']);assert raw.is_relative_to(HOME/'数据/线路/公共步道') and sha(raw)==v['sha']
  item={k:r[k]for k in ['来源类型','路线ID','年份','年份依据','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
  now=[]
  for t in sorted(tiles):
   ref=refs[t]
   if '资源路径'in ref and (v['sid'],ref['资源路径'])in oldrel:
    kept.append([v['key'],t]);continue
   now.append(ref);seen.add(t)
  if not now:continue
  assert s['下载地址']and not s['来源页']and r['运动依据']
  item.update(已核对=True,来源编号=v['key'],文件=local(raw),来源页=s['下载地址'],下载地址=s['下载地址'],独立测绘=now)
  items.append(item)
 assert active==set(grids)and len(items)==9 and not kept and len(grids)==17 and hits==10013 and len(new)==5 and new<=seen,(len(items),hits,len(new),kept)
 print('existing',kept,flush=True)
 body=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode()
 pin=hashlib.sha256(body).hexdigest()
 print(len(items),len(grids),hits,sum(len(v['独立测绘'])for v in items),pin,flush=True)
 if '--prepare'in sys.argv:
  assert sys.argv[1]==pin and not JOB.exists()
  with JOB.open('xb')as dst:dst.write(body)
  assert sha(JOB)==pin
if __name__=='__main__':make()
~~~~~

## 早期/采集接续-540/receipt533.py

同文位置 后期/receipt533.py

原文 SHA-256 08369dcde9cf3818cbaeba99ad2245c97a76cc4a364fb82c34adff7d340b0ee3

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from us513 import target513
def source533(stage,number,h):
 f=target513(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={529:6}[number]
 old={r['SHA256'] for r in index87('路线分类',stage-1)}
 assert not old&entries.keys()
 current={r['SHA256']:r for r in index87('路线分类',stage)if r['SHA256']in entries}
 assert current.keys()==entries.keys()
 src={z['版本ID']:z for z in index87('路线来源',stage)}
 assets={v['路径']:v for v in index87('资源',stage)}
 table=index87('路线资源',stage);rows={}
 for key,q in entries.items():
  r=current[key];sid=r['版本ID'];v=src[sid];path=S.locate(r['目标路径'])
  assert path.resolve()==path and sha(path)==v['路线摘要']==key==sha(f.parent/q['文件'])
  assert all(q[k]==v[k]for k in ('来源页','下载地址','来源编号'))
  for k in ['来源类型','国家或地区','赛事或发布机构','组别或线路','运动类型','年份']:assert str(q[k]or '')==str(r[k]or ''),(k,r[k],q[k])
  raw=etree.parse(str(path),etree.XMLParser(no_network=True,resolve_entities=False));original=np.array([(float(x.attrib['lon']),float(x.attrib['lat']))for x in raw.findall('.//{*}trkpt')])
  p,km=lib.points(path);assert not exclusion68(np.vstack([original,p])).any()
  dem={};sur={}
  for b in table:
   if b['版本ID']!=sid:continue
   name=b['资源路径'];a=assets[name];file0=S.locate(name)
   assert key==b['路线摘要']and sha(file0)==a['SHA256']==b['资源摘要']
   if a['类别']in ('NASA','JAXA'):dem[name]=a
   if a['类别']=='独立测绘':
    assert a['产品']==('RGE-ALTI'if number==529 else 'swissALTI3D')
    label=asset68(a)if number==529 else Path(name).name.split('_')[2]
    assert label not in sur
    sur[label]=a
  need={z['SHA256'] if 'SHA256'in z else assets[z['资源路径']]['SHA256']for z in q['独立测绘']}
  assert need=={v['SHA256'] for v in sur.values()}and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
  k=q['来源编号'];group='VCO'
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt533.py'))
 dest=H/f'新增核查533_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source533(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-540/receipt540.py

同文位置 后期/receipt540.py

原文 SHA-256 4cf0b20e4c684de8ff1156f7a07b87347d6232b53bd1fccbb8c334bf4670e649

~~~~~python
"""Receipt-only reconciliation. Preserve old links, including point API and the higher-resolution map."""
from job537 import *
def main():
 f=H/'困难对照538.json';assert sha(f)=='373973e216326a93416895a57c204f32b77520d2fe3e1db1e5d3edef98309e24'
 m=load(f);assert sha(JOB)==m['task']and sha(H/'困难补测537.json')==m['source']
 for k in ['路线分类','路线来源']:
  assert index87(k,149)==index87(k,150)and len(index87(k,149))>=4340
 a,b=[{r['路径']:r for r in index87('资源',i)}for i in (149,150)]
 assert len(b)==len(a)+5 and all(b[k]==v for k,v in a.items())
 old=index87('路线资源',149);new=index87('路线资源',150)
 def identity(v):return (v['版本ID'],v['资源路径'])
 x={identity(r):r for r in new};assert len(x)==len(new)==len(old)+17
 for r in old:assert x.pop(identity(r))==r
 assets={v['sha']:k for k,v in m['assets'].items()}
 targets={(r['version'],v)for r in m['proof'].values()for v in r['tiles'].values()};assert len(targets)==17
 links={}
 for (sid,path),row in x.items():
  h=row['资源摘要'];targets.remove((sid,h))
  v=b[path];t=assets[h];assert v['类别']=='独立测绘'and v['产品']=='RGE-ALTI'and v['来源']==url108(t)
  assert v['SHA256']==h==sha(S.locate(path))
  links[path]=h
 assert len(links)==17 and not targets
 f=H/'困难补链540.json';write(f.name,dict(step=150,old=149,job=sha(JOB),source=sha(H/'困难对照538.json'),added=len(x),assets=links,code=sha(H/'receipt540.py')))
 print(len(x),len(set(b)-set(a)),sha(f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-540/recover529.py

同文位置 后期/recover529.py

原文 SHA-256 a3483a9d9aeddc3a5689806e6679664ff7e74034287e883e1e6a8a30c5d546d5

~~~~~python
"""Check data quality of each coastal French IGN raster without replacing voids."""
from survey529 import *
import time, requests,urllib.robotparser as rp
def diagnostic():
 assert sha(H/'法国核验529.json')=='dac96a8f09e0da6ad70885c3cf60526cf61e23c1ec47ef6c5fa80efb680b04a7'
 todo=plan529()
 assert len(todo)==6 and not (H/'格网取回529b.jsonl').exists()
 s=requests.Session();s.auth=lambda r:r
 r=s.get('https://data.geopf.fr/robots.txt',timeout=(12,30),allow_redirects=False)
 assert r.status_code in (200,404)
 robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 else [])
 for tag,n,u,g in todo:
  assert tag in ('-36_1025','-37_1025','-38_1025','-41_1027','-42_1026','-43_1026')and not g.exists() and u==url108(tag)
  verify=[json.loads(r)for r in (H/'格网取回529a.jsonl').read_text('utf8').splitlines() if json.loads(r)['tile']==tag]
  assert len(verify)==2 and all(r['origin']==u and r['error']=='AssertionError'for r in verify)
  assert robot.can_fetch('*',u)
  time.sleep(max(5,robot.crawl_delay('*')or 0))
  out=dict(tile=tag,origin=u,script=sha(H/'recover529.py'))
  try:
   with s.get(u,timeout=(20,130),stream=True,allow_redirects=False)as resp:
    body=resp.raw.read(1048577,decode_content=True)
    out.update(status=resp.status_code,mime=resp.headers.get('Content-Type'),count=len(body),sha=hashlib.sha256(body).hexdigest())
    if resp.status_code==200 and len(body)==1048576:
     z=np.frombuffer(body,'<f4')
     mn=np.isfinite(z)&(z>-500)&(z<5000)
     out.update(valid=int(mn.sum()),peak=float(z[mn].max())if mn.any()else None,other=repr(np.unique(z[~mn])[:8]))
     v,=[r for r in load(H/'法国核验529.json')['accepted']if tag in r['tiles']]
     f=file(G,v['key']+'.gpx');assert sha(f)==v['raw']
     a,km=lib.points(f);tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
     raw=[(float(q.attrib['lon']),float(q.attrib['lat']))for q in tr.findall('.//{*}trkpt')]
     def mask(i,j):
      if f'{i}_{j}'!=tag:return np.zeros((512,512))
      return np.where(mn.reshape(512,512),0.,np.nan)
     errs=lib.raster(np.vstack((raw,a)),'FR',mask)
     out['key']=v['key'];out['route_missing']=int((~np.isfinite(errs)).sum())
     if out['route_missing']==0 and mn.any() and np.all(z[~mn]<=-500) and out['mime']=='image/x-bil;bits=32':
      with g.open('xb')as dest:dest.write(body)
      assert sha(g)==out['sha'];out['verified']=True
  except requests.exceptions.RequestException as e:out.update(error=type(e).__name__)
  with (H/'格网取回529b.jsonl').open('a',encoding='utf8')as w:w.write(json.dumps(out)+'\n')
  print({k:v for k,v in out.items()if k not in ['origin','script','sha']},flush=True)
  if out.get('status')in [401,403,429]:break
if __name__=='__main__':diagnostic()
~~~~~

## 早期/采集接续-540/space533.py

同文位置 后期/space533.py

原文 SHA-256 02bd935e2e2def40cd590d5cef996107f4e1eec361cdfd3d6272027c9b635b62

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt533 import *
from windows68 import cart,code68,cKDTree
def profiles533(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(529,left)]:
  f=H/f'新增核查533_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt533.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==6
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles533(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 source={'VCO':{'Via Columbani'}}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if old[i]['source']in source[k]or allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or any(u in old[i]['key'].lower()for u in ['viacolumbani','vco125','vco175','vco203','vco204'])}
  blocked[k]=group
  extra[k]={kk for kk,pp in cloud.items()if mesh&set(code68(cart(pp)))or ll&set(lib.cells16(pp))or ind.query(cart(pp))[0].min()<=5100}
 assert all(np.isfinite(x)for x in nearest.values())
 changed=True
 while changed:
  changed=False
  for a in cloud:
   for b in cloud:
    if b in extra[a]or extra[a]&extra[b]or blocked[a]&blocked[b]:
     if extra[b]-extra[a]or blocked[b]-blocked[a]:changed=True
     extra[a]|=extra[b];blocked[a]|=blocked[b]
 allowed={}
 for label in cloud:
  ids=[];future=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if not blocked[label]&{old[i]['group']for i in z['test']}:future.append(j)
   if blocked[label]&{old[i]['group']for i in tr}:continue
   ids.append(j)
  allowed[label]=dict(eligible=ids,future=future,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计533.md'),code=sha(H/'space533.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记533.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-540/survey529.py

同文位置 后期/survey529.py

原文 SHA-256 12f80629bebb2d6fa74bb195838e53c19eab30361f242ac62d646f711ee42e50

~~~~~python
"""Read only candidate geometries. Public index files are the sole origin of the routes."""
from via529 import *
from input224 import *
from common87 import registry87,index87
import rasters214 as engine
from rasters214 import validate108,url108
from lxml import etree as xml
KEY529='cde0cc59941244a78c49c8ff41ef889e4a10a35c11b78e1c3c4081c2364cfde2'
G=target513(529)
def plan529():
 f=H/'步道原件529.json';assert sha(f)==KEY529 and sha(H/'via529.py')==load(f)['script']
 pool=registry87(147);seen={r['SHA256']for r in index87('路线分类',147)}
 ok=[];bad=[];alltiles=set()
 for r in load(f)['routes']:
  k=r['key'];v=r
  f0=file(G,k+'.gpx')
  if not f0.is_file()or sha(f0)in seen:bad.append([k,'absent/duplicate']);continue
  assert not b'<!DOCTYPE'in f0.read_bytes().upper() and sha(f0)==r['body']
  tree=xml.parse(str(f0),xml.XMLParser(no_network=True,resolve_entities=False))
  name=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not name or name!=r['title'] or {x.tag.split('}')[-1]for x in tree.iter() if isinstance(x.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'name/type']);continue
  if len(tree.findall('.//{*}trk'))!=1 or len(tree.findall('.//{*}trkseg'))!=1:bad.append([k,'multi']);continue
  xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat'])) for z in tree.findall('.//{*}trkpt')])
  try:
   tags,pts,km,_=lib.lib.gridset(f0,lib.lib.U);pp,m=lib.points(f0)
   assert not exclusion68(np.vstack((xy,pp))).any() and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(pp)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  keys=set()
  def trace(i,j):
   keys.add(f'{i}_{j}');return np.zeros((512,512))
  lib.raster(np.vstack((xy,pp)),'FR',trace)
  assert keys.issuperset(tags)
  ok.append(dict(r,raw=sha(f0),km=km,points=len(xy),samples=len(pp),tiles=sorted(keys)))
  alltiles.update(keys);seen.add(sha(f0))
 todo=[];reused={}
 for key in sorted(alltiles):
  url=url108(key)
  if ('FR',key)in pool:
   v=pool['FR',key];assert v['来源']==url
   path=lib.lib.locate(v['路径']);assert sha(path)==v['SHA256']
   validate108(path.read_bytes())
   reused[key]=v['SHA256'];continue
  dest=file(G,'rgealti_512_'+key+'.bin')
  if dest.exists():validate108(dest.read_bytes());continue
  prior=[x for x in T.glob('terrain-*/'+dest.name)if x.parent!=G];assert not prior,(key,len(prior))
  todo.append((key,529,url,dest))
 print('original',len(ok),'excluded',bad,'short',sum(x['km']<10 for x in ok),'registered',len(reused),'tiles',len(alltiles),'missing',len(todo),flush=True)
 assert ok and len(ok)<=20
 rec=dict(accepted=ok,excluded=bad,prior=reused,source=KEY529,code=sha(H/'survey529.py'),engine=sha(H/'rasters214.py'))
 dst=H/'法国核验529.json'
 if '--plan'in sys.argv and not dst.exists():write(dst.name,rec)
 if dst.exists():assert load(dst)==rec;print(sha(dst),flush=True)
 return todo
if __name__=='__main__':
 todo=plan529()
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(H/'法国核验529.json')
  engine.plan108=lambda nums:todo
  engine.run108([529],'529a')
~~~~~

## 早期/采集接续-540/via528.py

同文位置 后期/via528.py

原文 SHA-256 93fbcb43718e0f1b78adb46d08fd0a2cbf98bd05b06ff0c8563ffc2628156a00

~~~~~python
from us513 import *
from fetch40 import file,download,sha,write
import re
def main():
 a=load(H/'供给查询519.json')['g43s23598'];f=target513(519)/a['file']
 assert a['sha']==sha(f)and f.resolve()==f
 pg=html.fromstring(f.read_text('utf8'));links={}
 for i in ['12552','12574','12595','17516','20305','20421']:
  path,=set(x for x in pg.xpath('//a/@href')if x.startswith('/trek/'+i+'-')and x.endswith('?parentId=23598'))
  assert re.fullmatch(r'/trek/[-A-Za-z0-9%.,_()]+\?parentId=23598',path)
  u=urljoin(a['url'],path);assert u.startswith('https://viacolumbani.com/trek/')
  links[u]='v'+i+'.html'
 dest=target513(528);name='分段查询528.json';assert not dest.exists()and not(H/name).exists()
 if '--get'not in sys.argv:return
 download(dest,links,delay=5.0)
 refs={}
 for u,k in links.items():
  f=file(dest,k);d=dict(url=u)
  if f.is_file():
   root=html.fromstring(f.read_bytes());d.update(sha=sha(f),links=list(set(x for x in root.xpath('//a/@href')if '.gpx'in x)))
   print(k,d['links'][:1])
  refs[k]=d
 write(name,dict(parent=a['sha'],script=sha(H/'via528.py'),refs=refs))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-540/via529.py

同文位置 后期/via529.py

原文 SHA-256 c732e133eabc556ef52d518e9bc7a5d106f4dfd22befdd743c858c14cdb3639c

~~~~~python
from via528 import *
from common87 import index87
def select529():
 f=H/'分段查询528.json';assert sha(f)=='5cb46fabdd2cac22a2ae4243eba283ff68f1d9d92d07e34133226433e1675454'
 m=load(f);assert m['script']==sha(H/'via528.py')
 known=index87('路线来源',147);ids={t['来源编号']for t in known};seen={t['下载地址']for t in known}
 docs=[]
 for k,v in m['refs'].items():
  r=file(target513(528),k);assert sha(r)==v['sha']
  page=html.fromstring(r.read_text('utf8'));txt=' '.join(' '.join(page.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
  num=r.stem[1:];key='VCO'+num
  url,=v['links'];assert re.fullmatch('https://admin[.]viacolumbani[.]com/api/fr/treks/'+num+'/[a-z0-9-]+[.]gpx',url)and url in page.xpath('//a/@href')
  assert key not in ids and url not in seen and v['url'].startswith('https://viacolumbani.com/trek/'+num+'-')
  title=txt.split('Accueil > Pédestre > 03. 590 France (1/3) > ')[1].split(' 03. 590 France (1/3)')[0]
  assert 3<len(title)<80
  km,up,dn=re.search(r'([\d,]+)km Longueur \+(\d+)m Dénivelé positif -(\d+)m Dénivelé négatif',txt).groups()
  docs.append(dict(key=key,title=title,link=url,page=v['url'],source=k,sha=v['sha'],length=float(km.replace(',','.'))*1000,up=int(up),down=int(dn)))
 assert len(docs)==6
 return docs
if __name__=='__main__':
 z=select529();g=target513(529);n='步道原件529.json'
 assert not g.exists()and not (H/n).exists()
 if '--get'in sys.argv:
  download(g,{a['link']:a['key']+'.gpx'for a in z},delay=5.)
  for a in z:
   f=file(g,a['key']+'.gpx');a['body']=sha(f)if f.exists()else None
  write(n,dict(routes=z,script=sha(H/'via529.py')));print(sha(H/n))
~~~~~

## 早期/采集接续-548/add536.py

同文位置 后期/add536.py

原文 SHA-256 6ee80a3680a0892e3e2228298057bf3cb8370607a8f47663280d07eeffee99ba

~~~~~python
"""Bind independent terrain to existing race originals, without replacing the source or its year evidence."""
from get532 import *
from job524 import attribution,Image,BytesIO
HOME=T.parent.parent
def absolute536(f):
 assert f.resolve()==f and f.is_file() and (f.is_relative_to(HOME/'数据/线路/赛事原版')or f.is_relative_to(G532))
 return f.relative_to(HOME).as_posix()
def data536(path,tag,sha_expected):
 assert path.resolve()==path and sha(path)==sha_expected
 with zipfile.ZipFile(path)as arc:
  with Image.open(BytesIO(arc.read(tag+'/'+tag+'.tif')))as im:
   assert max(im.size)<=5500 and im.mode=='F' and im.tag_v2[33550]==(10.,10.,0.) and im.tag_v2.get(34264)is None
   t=im.tag_v2[34735]
   keys={t[k]:t[k+1:k+4]for k in range(4,len(t),4)}
   assert keys[3072]==(0,1,32632)and keys[1025]==(0,1,1)and keys[3076]==(0,1,9001)
   anchor=im.tag_v2[33922];assert len(anchor)==6 and anchor[:3]==(0.,0.,0.)
   x,y=anchor[3:5];no=im.tag_v2.get(42113)
   assert no is not None and float(no)<=-9999
   assert abs(x-int(tag[4:6])*10000)<10000 and abs(y-(int(tag[1:4])+5)*10000)<10000
   return np.array(im),x,y
def project536(data,xy):
 grid,x0,y0=data
 tr=pyproj.Transformer.from_crs(4326,32632,always_xy=True)
 x,y=tr.transform(*xy.T,errcheck=True);c=(x-x0)/10-.5;r=(y0-y)/10-.5
 j=np.floor(c).astype(int);i=np.floor(r).astype(int)
 if i.min()<0 or j.min()<0 or i.max()+1>=grid.shape[0] or j.max()+1>=grid.shape[1]:return None,'outside'
 v=grid[i[:,None]+[0,1,0,1],j[:,None]+[0,0,1,1]]
 if not (np.isfinite(v).all() and v.min()>0 and v.max()<5000):return None,'void'
 a,b=r-i,c-j
 w=np.column_stack(((1-a)*(1-b),a*(1-b),(1-a)*b,a*b))
 np.testing.assert_allclose(w.sum(1),1.,atol=1.e-12,rtol=0)
 return (v*w).sum(1),''
def run(tags):
 assert sha(H/'意大利赛事531.json')==PIN and len(tags)==len(set(tags))and tags==sorted(tags)
 m=load(H/'意大利赛事531.json');assert sha(H/'inventory531.py')==m['code']
 base={r['版本ID']:r for r in index87('路线分类',147)}
 by={v['版本ID']:v for v in index87('路线来源',147)}
 pending=[];rows=[];sources={};missing=[]
 for tag in tags:
  assert re.fullmatch('w[0-9]{5}_s10',tag)and m['urls'][tag]==links531()[tag]
  receipt=H/('意图532_'+tag+'.json');doc=load(receipt)
  assert doc['url']==m['urls'][tag]and doc['code']==sha(H/'get532.py')and doc['origin']==PIN and doc['log']==sha(H/('图幅532_'+tag+'.jsonl'))
  surface=G532/(tag+'.zip');grid=data536(surface,tag,doc['sha'])
  sources[tag]=dict(pin=sha(receipt),shape=grid[0].shape,left=grid[1],top=grid[2],file=absolute536(surface),sha=doc['sha'],url=doc['url'])
  name='其他数据源/独立测绘/意大利/INGV/TINITALY/1.1-10m/原件/'+surface.name
  assert not any(v['路径']==name or v['SHA256']==doc['sha']for v in index87('资源',147))
  used=False
  for q in m['rows']:
   if q['reason']or q.get('tiles')!=[tag]:continue
   r=base[q['sid']];src=by[q['sid']];raw=S.locate(r['目标路径'])
   assert r['SHA256']==src['路线摘要']==q['sha']==sha(raw) and q['key']==src['来源编号']and r['路线ID']==src['路线ID']
   assert r['赛事或发布机构']==q['event']and r['组别或线路']==q['label'] and re.fullmatch('[A-Za-z0-9_-]{1,64}',q['key'])
   data,err=original531(r);assert not err
   a,p,km=data;assert len(a)==q['vertices']and len(p)==q['dense'] and abs(km-q['km'])<1.e-7
   val,err=project536(grid,np.vstack([a,p]))
   if err:
    missing.append(dict(key=q['key'],tag=tag,reason=err))
    print(q['key'],err,flush=True);continue
   why=attribution+f'。INGV 原始格网 {tag}，EPSG:32632，10 米，未修改。已核原件 {len(a)} 点和加密 {len(p)} 站四邻有效。地区来源不一，仅供外部对照。'
   if used:ref=dict(资源路径=name,关联依据=why)
   else:ref=dict(文件=absolute536(surface),SHA256=doc['sha'],来源=doc['url'],发布机构='INGV',产品='TINITALY',地区='意大利',批次='1.1-10m',关联依据=why)
   item={k:r[k]for k in ['来源类型','路线ID','年份','年份依据','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
   item.update(已核对=True,来源编号=q['key'],文件=absolute536(raw),来源页=src['来源页'],下载地址=src['下载地址'],独立测绘=[ref])
   rows.append(dict(q,link=name));pending.append(item);used=True
   print(tag,q['key'],km,len(val),flush=True)
  del grid
 assert len(rows)==len({r['sha']for r in rows})==len(pending)
 key='_'.join(t[1:6]for t in tags)
 j=HOME/('terrain-20261227-536-'+key+'.collect.json')
 assert j.resolve()==j and j.parent==HOME
 payload=(json.dumps(dict(items=pending),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert pending and digest==sys.argv[1]and not j.exists()
  with j.open('xb')as dst:dst.write(payload)
  assert sha(j)==digest
  write('意大利补链536_'+key+'.json',dict(code=sha(H/'add536.py'),inventory=PIN,items=rows,sources=sources,missing=missing,job={j.name:digest}))
 print(len(rows),len(missing),digest)
if __name__=='__main__':run(sys.argv[3:]if '--prepare'in sys.argv else sys.argv[1:])
~~~~~

## 早期/采集接续-548/audit547.py

同文位置 后期/audit547.py

原文 SHA-256 e9daa67579d018cf9e4cdc16724a5a8fa8ecbff278e0bc9e30fc12734cf8210f

~~~~~python
"""Standalone arithmetic and membership audit against staged receipts and profile arrays."""
from pathlib import Path
import numpy as np,json,hashlib,csv,sys,math
P=Path(__file__).resolve().parent
def check(k,h):
 f=P/k
 assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,k
 return f
def unpack(k,h):
 m=json.loads(check(k,h).read_bytes())
 for s,v in m.get('files',{}).items():check(s,v)
 return m
def read(k):return list(csv.DictReader((P/k).open(encoding='utf-8-sig')))
def main(family,key):
 suffix='_'+family
 m=unpack('意赛计量546'+suffix+'.json',key);check('grade546b.py',m['code'])
 src=unpack('意赛双源545'+suffix+'.json',m['lock']);reg=unpack('意赛登记545b'+suffix+'.json',src['reg'])
 loc=unpack('赛事核查544b'+suffix+'.json',reg['inputs']);space=unpack('赛事空间544.json',reg['space'])
 check('设计544.md',loc['design']);check('space544.py',space['code']);check('receipt544b.py',loc['code']);check('forward545b.py',reg['code']['forward545b.py'])
 assert loc['design']==space['design'] and loc['code']==space['receipt']
 n=m['count'];assert len(loc['rows'])==m['comparison']==n and n=={'48565':4,'50540':3,'51570':2}[family]and not m['formal']
 assert len({v['raw'] for v in loc['rows'].values()})==n
 for k,v in loc['rows'].items():assert v['surface']['产品']=='TINITALY'and {d['类别']for d in v['dem'].values()}=={'JAXA','NASA'}
 entry=space['eligible'][family];folds=entry['eligible']
 assert len(set(folds))==len(folds)and set(folds)<=set(range(10)) and folds==reg['folds']
 assert entry['gap']>5100 and len(entry['between'])==2 and min(entry['between'].values())>5100
 count=n*9*len(folds)
 refs={(v['key'],v['scale']):v for v in read('意赛测绘546'+suffix+'.csv')};assert len(refs)==n*3
 obs=read('意赛逐次546'+suffix+'.csv');assert len(obs)==2*count and len({(r['key'],r['lab'],r['tag'])for r in obs})==len(obs)
 pubs=read('意赛发布546'+suffix+'.csv')
 steps={};err=0.;calls=0
 with np.load(P/('意赛地面546'+suffix+'.npz'),allow_pickle=False)as truths:
  for (k,scale),v in refs.items():
   z=truths[scale+'_'+k];dx=truths['x_'+k];steps[k]=dx.reshape(-1,2).sum(1)
   assert len(dx)+1==len(z)==loc['rows'][k]['samples']and np.all(dx>0)
   dz=np.diff(z);err=max(err,abs(np.maximum(dz,0).sum()-float(v['up'])),abs(np.maximum(-dz,0).sum()-float(v['down'])),abs(np.hypot(dz,dx).sum()/1000-float(v['km3'])),abs(dx.sum()/1000-float(v['km2'])))
   for field,labels in [('plus',['up','官方累计爬升米','公布升']),('pub_down',['down','官方累计下降米','公布降']),('pub',['公布公里','官方公里'])]:
    a={float(r['value'])for r in pubs if r['key']==k and r['metric']in labels}
    assert a==({float(v[field])}if v[field]else set())
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'意赛剖面545'+suffix+'.npz'),allow_pickle=False)as a:
   assert len(a.files)==count
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    assert q['family']==family
    if tag:
     arm,index,seed=tag.split('_');assert arm in ('T','R','E')and int(index)in folds and int(seed)in (4231,4321,4379)
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    err=max(err,abs(np.hypot(d,steps[k]).sum()/1000-float(r['km3'])),abs(float(r['km2'])-float(ref['km2'])))
    for j,pub in [('vs_pub2','km2'),('vs_pub3','km3')]:
     if ref['pub']:err=max(err,abs(float(r[j])+float(ref['pub'])-float(r[pub])))
     else:assert not r[j]
    if tag.startswith('E'):calls+=1
 for r in read('意赛汇总546'+suffix+'.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']!='S':
   assert all(abs(float(r['med'+s])-np.median([float(t['pct'])for t in a if t['tag'].endswith(s)]))<1e-8 for s in ['4231','4321','4379'])
 for r in refs.values():
  err=max(err,abs(float(r['end'])-float(r['begin'])-float(r['up'])+float(r['down'])))
 assert err<1.e-6 and calls==6*n*len(folds)
 check('add536.py',m['input'])
 dec=read('意赛判定546'+suffix+'.csv');assert len(dec)==6
 assert m['support']==all(int(v['support'])for v in dec if v['lab']=='JAXA')
 for rec in dec:
  old={(r['key'],r['tag']):r for r in obs if r['lab']==rec['lab']}
  diffs=[];wins=0;travel=[];short=[]
  for k in loc['rows']:
   diff=[]
   for j in folds:
    h,r=[old[k,t+'_'+str(j)+'_'+rec['seed']]for t in ['E','R']]
    ref=refs[k,'80']
    def dual(v):return max(abs(float(v[q])-float(ref[q]))for q in ('up','down'))
    diff.append(dual(h)-dual(r))
    def disp(v):return abs(float(v['km3'])/float(ref['km3'])-1)
    travel.append(disp(h)-disp(r))
   wins+=int(bool(diff)and np.median(diff)<0)
   if float(ref["km"])<10:short.append(np.median(diff))
   diffs.extend(t/float(refs[k,"80"]["km"])for t in diff)
  assert int(rec['wins'])==wins
  if diffs:
   assert abs(float(rec['delta'])-np.mean(diffs))<1.e-7 and abs(float(rec['dist'])-np.mean(travel))<1.e-10
  assert int(rec['support'])==int(len(folds)>=2 and short and max(short)<=0 and 2*wins>n and np.mean(diffs)<0 and np.mean(travel)<=0)
 print(547,len(obs),calls,err)
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 早期/采集接续-548/check548.py

同文位置 后期/check548.py

原文 SHA-256 6c40a57a5838e93b4b39c63efa07634b52db046d051e881b7fc1bf75297868d1

~~~~~python
"""Audit historical timing map identity. Never generate a second GPX in the library."""
from common87 import *
import sys
from lxml import etree
sys.path[:0]=[str(L/'工具'/x)for x in ['基础/1.0.1','路线采集/1.0.1','计时地图转GPX/1.0.0']]
import timing
from timing import convert
def trace(body):
 root=etree.fromstring(body,parser=etree.XMLParser(no_network=True,resolve_entities=False))
 return [[(float(pt.get('lon')),float(pt.get('lat')))for pt in g.findall('{*}trkpt')]for g in root.findall('.//{*}trkseg')]
def main():
 rows=[r for r in index87('计时转换',150)if 'penyagolosa'in r['平台路线标识'].lower()]
 assert len(rows)==12
 checks=[]
 for r in rows:
  path=S.locate(r['原始响应路径']);src=S.locate(r['转换GPX路径'])
  assert sha(path)==r['原始响应SHA256']and sha(src)==r['路线摘要']
  content,_=convert(path.read_bytes());same=trace(content)==trace(src.read_bytes())
  checks.append(dict(version=r['版本ID'],source=sha(path),old=sha(src),recalc=hashlib.sha256(content).hexdigest(),same_points=same,segments=len(trace(content)),n=sum(map(len,trace(content)))))
  if r['版本ID']=='833116fa5f3da29e2ddb-01':
   assert same and checks[-1]['n']==692 and len(trace(content))==1
   a=np.array(trace(content)[0]);q,km=lib.points(src)
   x=np.vstack([a,q]);assert len(q)==983 and not exclusion68(x).any()
   stock=registry87(150);tiles=sorted({f'{i}_{j}'for i,j in np.floor(x/.04).astype(int)})
   m={k:stock['ES',k]for k in tiles};z,used=ground68(x,'ES',m)
   assert len(tiles)==3 and np.isfinite(z).all()and all(sha(S.locate(v['路径']))==v['SHA256']for v in m.values())
   checks[-1].update(km=km,stations=len(q),tiles={k:v['SHA256']for k,v in m.items()})
 print(len(rows),sum(v['same_points']for v in checks),sum(v['old']==v['recalc']for v in checks))
 f=H/'计时原件核查548.json'
 val=dict(code=sha(H/'check548.py'),conversion=sha(Path(timing.__file__)),collector=sha(L/'工具/路线采集/1.0.1/collect.py'),rows=checks)
 if not f.exists():write(f.name,val)
 assert load(f)==val
 print(sha(f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-548/checkpoint548.py

同文位置 后期/checkpoint548.py

原文 SHA-256 49453627d14330cd10d5e982c04a890951900ab71223c9027c06a52ab7950b48

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-540'
dest=d/'采集接续-548'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单540.json'
 assert h(prior)=='07bbfe170c8fb50ea979557590f82eaed02885fb93eb1e3545ac9ef5eb8d02e4'
 meta=read(prior);items={};existing={}
 def add(k,pin=None):
  digest=h(p/k)
  if pin is not None:assert digest==pin,k
  deps=list(d.glob('*/'+k))
  dep=deps[0].parent if deps else None
  if dep:
   assert h(dep/k)==digest
   existing[k]=[dep.name,digest]
  else:items[k]=digest
 for k in """采集接续548.md checkpoint548.py inventory531.py get532.py add536.py 意大利赛事531.json 设计544.md receipt544.py receipt544b.py space544.py forward545.py forward545b.py grade546b.py audit547.py check548.py 赛事核查544_48565.json 意赛登记545_48565.json us541.py us542.py us543.py 供给查询541.json 供给查询542.json 供给查询543.json""".split():add(k)
 add('赛事空间544.json','9f53d0ec6dbc24a1eb1c44fb15dc4b17b33dd21a894c5b40867b4704ad591f89')
 add('计时原件核查548.json','5c733a0da3cc0d33fd89a3ba53eefc51f1e14780a09eea58c4bd01c8f4ec6148')
 job={}
 for tag,receipt,seal,final in [('48565','d568c43412790ff0cf11653ec4980b45a574fe7485604b90de77c4102a6c30bd','58f11e046d9db85fffc7dbb11ddfe2ed076d40a02d648736ae8d9c948ed189a8','5fa08d7e00dde2652507c96993959914ccbd09cdc4d822aef48567beeab13d49'),('50540','ccabfeb3e99805942af7d2c9f1cfd8b5e3f8cad062a26d83c3c903c5fd27650f','59d628f765530f4057d96b65cae2fc329e8777d1fbbe2bb612253d0462c3995f','7d46c92aba56117b7a4e394c2554cec7818e94865b6f753229505ce2ce7d8480')]:
  t='w'+tag+'_s10';add('意图532_'+t+'.json');add('图幅532_'+t+'.jsonl')
  meta='赛事核查544b_'+tag+'.json';add(meta,receipt)
  source='意大利补链536_'+tag+'.json';add(source,read(p/meta)['origin']);job.update(read(p/source)['job'])
  k='意赛双源545_'+tag+'.json';add(k,seal)
  reg='意赛登记545b_'+tag+'.json';add(reg,read(p/k)['reg'])
  for g,b in read(p/reg)['code'].items():add(g,b)
  f='意赛计量546_'+tag+'.json';add(f,final);assert read(p/f)['lock']==seal
  for u in [f,k]:
   for a,digest in read(p/u)['files'].items():add(a,digest)
 for k,v in job.items():assert h(d.parent/'路线原料库'/k)==v
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续548.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=152,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单548.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单548.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-548/forward545.py

同文位置 后期/forward545.py

原文 SHA-256 200be7046f830b6833b911ebcfffc38180b167db8be9f74cff38921d095ba816

~~~~~python
"""Single source predictions, tagged by immutable event id."""
from space544 import *
from forward225 import prep225,predict224
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
from forward342 import prep342
W545='c554eadfb7c8d5998b2dc8eb477c3ce11885e2398966249daaa9c54f0734e6e3'
R545='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
K545='9f53d0ec6dbc24a1eb1c44fb15dc4b17b33dd21a894c5b40867b4704ad591f89'
def main(tag,h):
 f=H/'赛事空间544.json';assert sha(f)==K545
 a=load(f);assert a['design']==DES==sha(H/'设计544.md')and a['code']==sha(H/'space544.py')
 src=H/f'赛事核查544b_{tag}.json';assert sha(src)==h
 rec=load(src);assert rec['code']==a['receipt']==sha(H/'receipt544b.py')and rec['design']==DES
 folds=a['eligible'][tag]['eligible']
 assert set(rec['rows'])==set(a['eligible'][tag]['keys'])and folds
 t,s=prep225(T274);r,c=prep275(R545);e,b=prep342(W545)
 assert b==s==c and a['space']==SPACE140 and a['extension']==A544
 reg=dict(family=tag,inputs=h,space=K545,weights=[T274,R545,W545],folds=folds,code={k:sha(H/k) for k in ['space533.py','space544.py','receipt544b.py','forward545.py','forward225.py','forward275.py','forward342.py','engine63.py','input224.py']})
 f=H/f'意赛登记545_{tag}.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in rec['rows'].items():
   pt,km,sg=profiles533(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   def infer(x,h):
    seen={}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for name,line in [('T',first),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}'])),('E',E.correction63(x,h,first,km,e[j][f'341Es{seed}']))]:
       seen[f'{name}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'意赛剖面545_'+tag+'.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'意赛冻结545_'+tag+'.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'意赛双源545_'+tag+'.json';val=dict(reg=sha(f),files=allfiles)
 if not f2.exists():write(f2.name,val)
 assert load(f2)==val
 print(sha(f2))
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 早期/采集接续-548/forward545b.py

同文位置 后期/forward545b.py

原文 SHA-256 80a319dea2e6592d3159fecb0f721d3233e17b18323032bb8094d1ec45af8453

~~~~~python
"""Single source predictions, tagged by immutable event id."""
from space544 import *
from forward225 import prep225,predict224
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
from forward342 import prep342
W545='c554eadfb7c8d5998b2dc8eb477c3ce11885e2398966249daaa9c54f0734e6e3'
R545='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
K545='9f53d0ec6dbc24a1eb1c44fb15dc4b17b33dd21a894c5b40867b4704ad591f89'
def main(tag,h):
 f=H/'赛事空间544.json';assert sha(f)==K545
 a=load(f);assert a['design']==DES==sha(H/'设计544.md')and a['code']==sha(H/'space544.py')
 src=H/f'赛事核查544b_{tag}.json';assert sha(src)==h
 rec=load(src);assert rec['code']==a['receipt']==sha(H/'receipt544b.py')and rec['design']==DES
 folds=a['eligible'][tag]['eligible']
 assert set(rec['rows'])==set(a['eligible'][tag]['keys'])and folds
 t,s=prep225(T274);r,c=prep275(R545);e,b=prep342(W545)
 assert b==s==c and a['space']==SPACE140 and a['extension']==A544
 reg=dict(family=tag,inputs=h,space=K545,weights=[T274,R545,W545],folds=folds,code={k:sha(H/k) for k in ['space533.py','space544.py','receipt544b.py','forward545.py','forward545b.py','forward225.py','forward275.py','forward342.py','engine63.py','input224.py']})
 f=H/f'意赛登记545b_{tag}.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in rec['rows'].items():
   pt,km,sg=profiles533(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   def infer(x,h):
    seen={}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for name,line in [('T',first),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}'])),('E',E.correction63(x,h,first,km,e[j][f'341Es{seed}']))]:
       seen[f'{name}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'意赛剖面545_'+tag+'.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'意赛冻结545_'+tag+'.csv'
  if not (H/k).exists():save(k,summary)
  else:
   old=read(H/k);assert len(old)==len(summary)
   for row,v in zip(old,summary,strict=True):
    assert row['key']==v['key']and row['tag']==v['tag']and all(float(row[c])==v[c]for c in ('up','down','sphere3','reverse'))
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/('意赛双源545_'+tag+'.json');val=dict(reg=sha(f),files=allfiles)
 if not f2.exists():write(f2.name,val)
 assert load(f2)==val
 print(sha(f2))
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 早期/采集接续-548/get532.py

同文位置 后期/get532.py

原文 SHA-256 182a616be7c89b8aefc19853782d7e823bf91d393db0f32a37e8403a87d70d27

~~~~~python
"""Sequential HTTP range reader for registered public INGV tiles. Start with three short-race families."""
from inventory531 import *
import os
from common87 import index87
PIN='e5697b3014a130bc83d1f905dbacac3e06ff6cdc984f31cc2960268e480e7c4f'
G532=target513(532)
def need():
 f=H/'意大利赛事531.json';assert sha(f)==PIN
 s=load(f);assert sha(H/'inventory531.py')==s['code']
 existing={r['来源']for r in index87('资源',147)}
 todo={}
 for tag,u in s['urls'].items():
  cases=[r for r in s['rows']if r.get('tiles')==[tag]and not r['reason']]
  if not any(r['km']<10 for r in cases):continue
  assert re.fullmatch('w[0-9]{5}_s10',tag)and links531()[tag]==u and u not in existing and u.startswith('https://tinitaly.pi.ingv.it/data_1.1/')
  assert not any(f.parent!=G532 for ext in ['.part','.zip']for f in T.glob('terrain-*/'+tag+ext))
  todo[tag]=u
 assert sorted(todo)==['w48565_s10','w50540_s10','w51570_s10']
 return todo
def one(tag,u,s,bot):
 q=G532/(tag+'.part');z=G532/(tag+'.zip');log=H/('图幅532_'+tag+'.jsonl')
 assert all(f.resolve()==f for f in (q,z,log)) and not q.is_symlink()
 receipt=H/('意图532_'+tag+'.json')
 if receipt.exists():
  assert sha(z)==load(receipt)['sha']and sha(log)==load(receipt)['log']
  return
 assert not z.exists()
 def add(note):
  with log.open('a',encoding='utf8')as out:out.write(json.dumps(note)+'\n')
 start=0;size=None;etag=None
 if log.exists():
  for line in log.read_text('utf8').splitlines():
   v=json.loads(line);assert v['url']==u and v['begin']==start
   if v.get('progress'):
    start=v['next'];etag=v['etag'];size=v['size'];pin=v['sha']
 if start:assert q.stat().st_size==start and sha(q)==pin
 else:assert not q.exists()
 # Fixed byte ranges, no new URL on errors. No access-control or endpoint fallbacks.
 while size is None or start<size:
  back=min(start,65536);lo=start-back;hi=min(start+4194304,size or 4194304)-1
  time.sleep(max(5,bot.crawl_delay('*')or 0))
  req={'Range':f'bytes={lo}-{hi}','Accept-Encoding':'identity'}
  if etag:req['If-Range']=etag
  state=dict(url=u,begin=start,low=lo,high=hi)
  try:
   with s.get(u,headers=req,stream=True,allow_redirects=False,timeout=(18,95))as r:
    state.update(status=r.status_code,content=r.headers.get('Content-Range'),etag=r.headers.get('ETag'))
    if r.status_code in (401,403,429):add(state);return False
    assert r.status_code==206 and state['etag']and not state['etag'].startswith('W/')
    size=size or int(state['content'].split('/')[-1])
    etag=etag or state['etag']
    state.update(size=size)
    assert hi<size<130000000 and state['content']==f'bytes {lo}-{hi}/{size}'and state['etag']==etag and int(r.headers['Content-Length'])==hi-lo+1
    chunks=r.iter_content(65536)
    if back:
     with q.open('rb')as f:f.seek(lo);prefix=f.read()
     assert next(chunks)==prefix and len(prefix)==back
    for b in chunks:
     assert len(b)==min(65536,hi+1-start)
     if start:assert q.stat().st_size==start
     with q.open('ab'if start else 'xb')as out:out.write(b);out.flush();os.fsync(out.fileno())
     start+=len(b)
    assert start==hi+1
  except (ValueError,AssertionError,requests.RequestException,StopIteration)as e:state['error']=type(e).__name__
  if start>state['begin']:
   assert q.stat().st_size==start
   state.update(progress=True,next=start,sha=sha(q))
  add(state);print(tag,start,size,state.get('error','OK'),flush=True)
  if not state.get('progress')or state.get('error')in ['AssertionError','ValueError']:return
 assert size==q.stat().st_size
 with zipfile.ZipFile(q)as arc:
  members={v.filename:v.file_size for v in arc.infolist()}
  assert len(members)<100 and sum(members.values())<300000000 and tag+'/'+tag+'.tif'in members and arc.testzip()is None
 assert not z.exists();q.rename(z)
 write(receipt.name,dict(log=sha(log),code=sha(H/'get532.py'),origin=PIN,tag=tag,url=u,sha=sha(z),entries=members))
 print(tag,'complete',flush=True)
def main():
 todo=need();print(list(todo),flush=True)
 if '--get'not in sys.argv:return
 s=requests.Session();s.auth=lambda r:r
 with s.get('https://tinitaly.pi.ingv.it/robots.txt',allow_redirects=False,timeout=(15,45))as r:
  assert r.status_code in [200,404]
  bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.ok else [])
  assert all(bot.can_fetch('*',u)for u in todo.values())
 G532.mkdir(exist_ok=True)
 for t,u in todo.items():
  if one(t,u,s,bot)is False:break
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-548/grade546b.py

同文位置 后期/grade546b.py

原文 SHA-256 2ec7a9cf22d265e8fb784d4c0335c263c1dfbee7f4214c60963266aada289f64

~~~~~python
"""Post-seal independent 10 m source and published data, with missing quantities left empty."""
from forward545b import *
from add536 import data536,project536,attribution
from geo58 import axes,measures
from common87 import score87,direction
def main(family,lock):
 suffix='_'+family
 f=H/('意赛双源545'+suffix+'.json');assert sha(f)==lock
 res=load(f);f=H/('意赛登记545b'+suffix+'.json');assert sha(f)==res['reg']
 plan=load(f);f=H/('赛事核查544b'+suffix+'.json');assert sha(f)==plan['inputs']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f);assert spec['design']==DES==sha(H/'设计544.md')and plan['space']==sha(H/'赛事空间544.json')
 ref=[];obs=[];baselines={};summ=[];pubvals={};proof=[];deriv={}
 sid={v['version']:k for k,v in spec['rows'].items()}
 fields={'pub':('公布公里','官方公里'),'up':('官方累计爬升米','公布升','up'),'down':('官方累计下降米','公布降','down')}
 for rec in index87('公布数据',spec['stage']):
  if rec['版本ID']not in sid:continue
  k=sid[rec['版本ID']];assert rec['路线摘要']==spec['rows'][k]['raw']
  proof.append(dict(key=k,metric=rec['字段'],value=rec['原值'],unit=rec['单位'],source=rec['来源'],kind=rec['记录类型']))
 for k in spec['rows']:
  pubvals[k]={}
  for lab,names in fields.items():
   rows=[v for v in proof if v['key']==k and v['metric']in names]
   assert all(v['unit']==('km'if lab=='pub'else 'm')for v in rows)
   values=set(float(v['value'])for v in rows);assert len(values)<=1
   pubvals[k][lab]=next(iter(values),None)
 def diff(x,y):return x-y if y is not None else None
 rc=next(iter(spec['rows'].values()))['surface']
 grid=data536(S.locate(rc['路径']),'w'+family+'_s10',rc['SHA256'])
 for key,r in spec['rows'].items():
  pts,km,seg=profiles533(r);axis=axes(seg,km)
  assert rc==r['surface']
  z,bad=project536(grid,pts);assert not bad and np.isfinite(z).all()and len(z)==len(pts)
  deriv['x_'+key]=np.diff(np.interp(np.linspace(0,axis[0][-1],len(pts)),*axis))
  v=pubvals[key];pub,up,down=v['pub'],v['up'],v['down']
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   deriv[str(scale)+'_'+key]=y
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,pub_down=down,begin=z[0],end=z[-1],asc_delta=diff(u,up),desc_delta=diff(d,down),credit=attribution+' Bilinear sampling and moving smoothing.'))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'意赛冻结545'+suffix+'.csv'))}
  with np.load(H/(lab+'意赛剖面545'+suffix+'.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_plus=diff(data1['up'],pubvals[k]['up']),vs_minus=diff(data1['down'],pubvals[k]['down']),vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'TRE':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4321='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3','vs_plus','vs_minus','vs_pub2','vs_pub3']:
     a[key]=float(np.median([r[key]for r in vals]))if vals[0][key]is not None else None
    if m!='S':
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    if m in 'ER':print(lab,k,m,len(vals),np.round([a['pct'],a['up'],a['down'],a['km2'],a['km3']],3),flush=True)
    summ.append(a)
 decisions=[]
 for lab in LAB142:
  for seed in S141:
   vals=[]
   for k in baselines:
    section=[r for r in obs if r['lab']==lab and r['key']==k and r['method']=='E'and r['tag'].endswith(str(seed))]
    if not section:continue
    ctrl=[table[lab,k,'R'+v['tag'][1:]]for v in section]
    diff=[v['E']-c['E']for v,c in zip(section,ctrl)]
    d3=[(abs(v['vs_ref3'])-abs(c['vs_ref3']))/baselines[k][2] for v,c in zip(section,ctrl)]
    vals.append([np.median(diff),np.mean(diff)/section[0]['km'],np.mean(d3),section[0]['km']])
   n=len(vals);assert n==len(baselines)
   wins=sum(float(x[0])<0 for x in vals)
   short=[x[0]for x in vals if x[3]<10];delta,err3=np.mean(vals,0)[1:3]if n else (None,None)
   decisions.append(dict(lab=lab,seed=seed,total=n,wins=wins,delta=delta,dist=err3,nshort=len(short),badshort=sum(int(x>0)for x in short),support=int(len(plan["folds"])>=2 and len(short)>0 and max(short)<=0 and wins*2>n and delta<0 and err3<=0)))
   print(lab,seed,wins,delta,err3)
 files={}
 q=H/('意赛地面546'+suffix+'.npz')
 if not q.exists():
  with q.open('xb')as dst:np.savez(dst,**deriv)
 with np.load(q,allow_pickle=False)as zz:assert len(zz.files)==len(deriv) and all(np.array_equal(zz[k],v)for k,v in deriv.items())
 files[q.name]=sha(q)
 for name,rows in [('发布',proof),('测绘',ref),('逐次',obs),('汇总',summ),('判定',decisions)]:
  k='意赛'+name+'546'+suffix+'.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/('意赛计量546'+suffix+'.json')
 val=dict(files=files,lock=lock,code=sha(H/'grade546b.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='E'for r in summ),support=all(x['support']for x in decisions if x['lab']=='JAXA'),input=sha(H/'add536.py'),formal=False)
 if not f.exists():write(f.name,val)
 assert load(f)==val
 print(sha(f))
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 早期/采集接续-548/inventory531.py

同文位置 后期/inventory531.py

原文 SHA-256 04eeb1568bbcc4311c45e0ab47b2434ed2d87484fa3a219a8239bfc1d1e0022f

~~~~~python
"""Only known event originals, in-place geometry, no GPX altitudes and no reserved data."""
from tin523 import *
from common87 import S
def links531():
 a=load(H/'供给查询522.json')['t1'];doc=target513(522)/a['file'];assert sha(doc)==a['sha']=='d1f18728f9ba8788b6f6cca3dd45a64060d8f1490133781067b110667dbac4ae'
 items={}
 for path in html.fromstring(doc.read_bytes()).xpath('//area/@href'):
  m=re.fullmatch(r'data_1.1/(w\d{5}_s10)/\1.zip',path)
  if m:items[m.group(1)]=urljoin(a['url'],path)
 return items
def original531(rec):
 assert rec['来源类型']=='赛事原版' and rec['国家或地区']=='意大利'
 p=S.locate(rec['目标路径']);assert sha(p)==rec['SHA256']and p.suffix.lower()=='.gpx'
 assert b'<!DOCTYPE'not in p.read_bytes().upper()
 doc=xml.parse(str(p),xml.XMLParser(no_network=True,resolve_entities=False))
 if len(doc.findall('.//{*}trkseg'))!=1:return None,'segments'
 xy=np.array([(float(v.attrib['lon']),float(v.attrib['lat']))for v in doc.findall('.//{*}trkpt')])
 if len(xy)<2 or not np.isfinite(xy).all()or exclusion68(xy).any():return None,'protection'
 if np.max(np.diff(lib.single.dist(xy)))>200:return None,'gap'
 try:q,km=lib.points(p)
 except (ValueError,AssertionError):return None,'geometry'
 if exclusion68(q).any()or km<2:return None,'scope'
 return (xy,q,km),''
def main():
 urls=links531()
 tr=pyproj.Transformer.from_crs(4326,32632,always_xy=True)
 rows=index87('路线分类',147);by={v['版本ID']:v for v in index87('路线来源',147)}
 r0={v['路径']for v in index87('资源',147)if v['类别']=='独立测绘'}
 old={v['版本ID']for v in index87('路线资源',147)if v['资源路径']in r0}
 records=[];stats=defaultdict(list)
 for r in rows:
  if r['来源类型']!='赛事原版'or r['国家或地区']!='意大利':continue
  sid=r['版本ID'];s=by[sid]
  assert sid not in old and r['SHA256']==s['路线摘要']
  case,reason=original531(r)
  item=dict(sid=sid,key=s['来源编号'],sha=r['SHA256'],event=r['赛事或发布机构'],label=r['组别或线路'],reason=reason)
  records.append(item)
  if case is None:continue
  xy,q,km=case
  x,y=tr.transform(*np.vstack([xy,q]).T,errcheck=True)
  a,b=(x/50000.).astype(int)*5,(y/50000.).astype(int)*5
  tiles=sorted({f'w{i:03d}{j:02d}_s10' for i,j in set(zip(b,a))})
  # TINITALY files may not span the full nominal tile. Check actual geotransform before admitting coverage.
  item.update(km=km,vertices=len(xy),dense=len(q),tiles=tiles)
  if not set(tiles)<=urls.keys():item.update(reason='not in catalogue');continue
  if len(tiles)==1:stats[tiles[0]].append((item['event'],round(km,1)))
 assert len(records)==57
 print('total',len(records),len(urls),len(stats),flush=True)
 for k,v in sorted(stats.items(),key=lambda s:-len(s[1])):print(k,len(v),v[0][0],[n for a,n in v])
 print([v['reason']for v in records if v['reason']])
 f=H/'意大利赛事531.json';doc=dict(code=sha(H/'inventory531.py'),stage=147,rows=records,urls={k:urls[k]for k in sorted(stats)})
 if not f.exists():write(f.name,doc)
 assert load(f)==doc;print(sha(f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-548/receipt544.py

同文位置 后期/receipt544.py

原文 SHA-256 873ea49a871ef0dce8caeed2f693ba5fee8da5f0fb2ce56b5ce0a6c8d8ad93c8

~~~~~python
"""Verify the incremental relationship set before screening any new event."""
from add536 import *
from common87 import staged87,ROOT87
DES='b0fdbb4b28125c1f997ecbc469e140dca08884e4c097eea9c8e8dae311b7ac82'
def run(stage,tag,digest):
 assert __debug__ and sha(H/'设计544.md')==DES
 old=stage-1
 f=H/('意大利补链536_'+tag+'.json');meta=load(f)
 assert meta['code']==sha(H/'add536.py')and meta['inventory']==PIN==sha(H/'意大利赛事531.json')
 j=HOME/('terrain-20261227-536-'+tag+'.collect.json')
 assert j.resolve()==j and sha(j)==digest and meta['job']=={j.name:digest}
 (tile,proof),=meta['sources'].items();assert tile=='w'+tag+'_s10'
 assert proof['pin']==sha(H/('意图532_'+tile+'.json'))and proof['url']==links531()[tile]
 for k in ('路线分类','路线来源','公布数据'):
  assert index87(k,stage)==index87(k,old)
 base={v['版本ID']:v for v in index87('路线分类',stage)}
 src={v['版本ID']:v for v in index87('路线来源',stage)}
 a,b=[{r['路径']:r for r in index87('资源',i)}for i in (old,stage)]
 assert len(b)==len(a)+1 and all(b[k]==v for k,v in a.items())
 path,=set(b)-set(a);rc=b[path]
 assert rc['SHA256']==proof['sha']==sha(S.locate(path)) and rc['来源']==proof['url']
 assert rc['类别']=='独立测绘' and rc['产品']=='TINITALY' and rc['产品版本']=='1.1-10m' and rc['发布机构']=='INGV'
 prev=index87('路线资源',old);cur=index87('路线资源',stage)
 def identity(r):return r['版本ID'],r['资源路径']
 inc={identity(r):r for r in cur};assert len(inc)==len(cur)==len(prev)+len(meta['items'])
 for r in prev:assert inc.pop(identity(r))==r
 rows={};used=set()
 for rec,task in zip(meta['items'],load(j)['items'],strict=True):
  sid=rec['sid'];raw=rec['sha'];key=rec['key'];v=base[sid];q=src[sid]
  assert task['SHA256']==v['SHA256']==q['路线摘要']==raw and task['来源编号']==q['来源编号']==key
  assert rec['link']==path and rec['tiles']==[tile] and rec['event']==v['赛事或发布机构']
  row=inc.pop((sid,path));assert row['路线摘要']==raw and row['资源摘要']==proof['sha']
  data,err=original531(v);assert not err
  xy,p,km=data;assert len(xy)==rec['vertices']and len(p)==rec['dense']and abs(km-rec['km'])<1.e-7
  dem={};refs=[]
  for link in cur:
   if link['版本ID']!=sid:continue
   name=link['资源路径'];info=b[name]
   assert link['路线摘要']==raw and link['资源摘要']==info['SHA256']
   if name not in used:
    assert sha(S.locate(name))==info['SHA256'];used.add(name)
   if info['类别']in ('JAXA','NASA'):dem[name]=info
   if info['类别']=='官方参考':refs.append(name)
   if info['类别']=='独立测绘':assert name==path
  assert {r['类别']for r in dem.values()}=={'JAXA','NASA'}and key not in rows
  rows[key]=dict(family=tag,event=rec['event'],km=km,key=key,version=sid,raw=raw,count=len(xy),samples=len(p),path=v['目标路径'],surface=rc,refs=refs,dem=dem)
 assert not inc and len(rows)>0
 folder=staged87(stage)[-1];db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ('资源','路线资源')}
 result=dict(stage=stage,task=digest,library=ROOT87,origin=sha(f),design=DES,code=sha(H/'receipt544.py'),database=db,rows=rows)
 dest=H/('赛事核查544_'+tag+'.json')
 if not dest.exists():write(dest.name,result)
 assert load(dest)==result
 print(stage,len(rows),sum(v['count']for v in rows.values()),sum(v['samples']for v in rows.values()),[len(v['refs'])for v in rows.values()],sha(dest))
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
~~~~~

## 早期/采集接续-548/receipt544b.py

同文位置 后期/receipt544b.py

原文 SHA-256 50cf5b1061b87cc8ed96a395b703ef3e8f352192fa29df5437af6aff9c05fe85

~~~~~python
"""Verify the incremental relationship set before screening any new event."""
from add536 import *
from common87 import staged87,ROOT87
DES='b0fdbb4b28125c1f997ecbc469e140dca08884e4c097eea9c8e8dae311b7ac82'
def run(stage,tag,digest):
 assert __debug__ and sha(H/'设计544.md')==DES
 old=stage-1
 f=H/('意大利补链536_'+tag+'.json');meta=load(f)
 assert meta['code']==sha(H/'add536.py')and meta['inventory']==PIN==sha(H/'意大利赛事531.json')
 j=HOME/('terrain-20261227-536-'+tag+'.collect.json')
 assert j.resolve()==j and sha(j)==digest and meta['job']=={j.name:digest}
 (tile,proof),=meta['sources'].items();assert tile=='w'+tag+'_s10'
 assert proof['pin']==sha(H/('意图532_'+tile+'.json'))and proof['url']==links531()[tile]
 for k in ('路线分类','路线来源','公布数据'):
  assert index87(k,stage)==index87(k,old)
 base={v['版本ID']:v for v in index87('路线分类',stage)}
 src={v['版本ID']:v for v in index87('路线来源',stage)}
 a,b=[{r['路径']:r for r in index87('资源',i)}for i in (old,stage)]
 assert len(b)==len(a)+1 and all(b[k]==v for k,v in a.items())
 path,=set(b)-set(a);rc=b[path]
 assert rc['SHA256']==proof['sha']==sha(S.locate(path)) and rc['来源']==proof['url']
 assert rc['类别']=='独立测绘' and rc['产品']=='TINITALY' and rc['产品版本']=='1.1-10m' and rc['发布机构']=='INGV'
 prev=index87('路线资源',old);cur=index87('路线资源',stage)
 def identity(r):return r['版本ID'],r['资源路径']
 inc={identity(r):r for r in cur};assert len(inc)==len(cur)==len(prev)+len(meta['items'])
 for r in prev:assert inc.pop(identity(r))==r
 rows={};used=set()
 for rec,task in zip(meta['items'],load(j)['items'],strict=True):
  sid=rec['sid'];raw=rec['sha'];key=rec['key'];v=base[sid];q=src[sid]
  assert task['SHA256']==v['SHA256']==q['路线摘要']==raw and task['来源编号']==q['来源编号']==key
  assert rec['link']==path and rec['tiles']==[tile] and rec['event']==v['赛事或发布机构']
  row=inc.pop((sid,path));assert row['路线摘要']==raw and row['资源摘要']==proof['sha']
  data,err=original531(v);assert not err
  xy,p,km=data;assert len(xy)==rec['vertices']and len(p)==rec['dense']and abs(km-rec['km'])<1.e-7
  dem={};refs=[]
  for link in cur:
   if link['版本ID']!=sid:continue
   name=link['资源路径'];info=b[name]
   assert link['路线摘要']==raw and link['资源摘要']==info['SHA256']
   if name not in used:
    assert sha(S.locate(name))==info['SHA256'];used.add(name)
   if info['类别']in ('JAXA','NASA'):dem[name]=info
   if name.startswith('其他数据源/官方参考/'):refs.append(name)
   if info['类别']=='独立测绘':assert name==path
  assert {r['类别']for r in dem.values()}=={'JAXA','NASA'}and key not in rows
  rows[key]=dict(family=tag,event=rec['event'],km=km,key=key,version=sid,raw=raw,count=len(xy),samples=len(p),path=v['目标路径'],surface=rc,refs=refs,dem=dem)
 assert not inc and len(rows)>0
 folder=staged87(stage)[-1];db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ('资源','路线资源')}
 result=dict(stage=stage,task=digest,library=ROOT87,origin=sha(f),design=DES,code=sha(H/'receipt544b.py'),database=db,rows=rows)
 dest=H/('赛事核查544b_'+tag+'.json')
 if not dest.exists():write(dest.name,result)
 assert load(dest)==result
 print(stage,len(rows),sum(v['count']for v in rows.values()),sum(v['samples']for v in rows.values()),[len(v['refs'])for v in rows.values()],sha(dest))
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
~~~~~

## 早期/采集接续-548/space544.py

同文位置 后期/space544.py

原文 SHA-256 14b6a9910fe7cf26bfcf4bda7e02a1d2eaa6df4c78000335be829fc4f7aee899

~~~~~python
"""Freeze the three event footprints before any score. Check all original lines even if a DEM has not arrived."""
from space533 import *
from receipt544b import DES,original531,PIN
A544='1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'
def main():
 assert sha(H/'设计544.md')==DES and sha(H/'意大利赛事531.json')==PIN and sha(H/'扩域入选340.json')==A544
 a=load(H/'扩域入选340.json');assert a['gate'] and len(a['extra'])==135
 m=load(H/'意大利赛事531.json');base={r['版本ID']:r for r in index87('路线分类',147)}
 groups={'48565':('covigliaio','monte_beni','skytrail3'),'50540':('mrww','walserwaeg'),'51570':('lavaredo',)}
 pools=defaultdict(list);names=defaultdict(list)
 for q in m['rows']:
  if q['reason'] or len(q['tiles'])!=1:continue
  k=q['tiles'][0][1:6]
  if k not in groups:continue
  r=base[q['sid']];assert r['SHA256']==q['sha']
  data,err=original531(r);assert not err
  xy,p,km=data;pools[k].extend((xy,p));names[k].append(q['key'])
  assert any(w in q['event'].lower() for w in groups[k])
 assert {k:len(v)for k,v in names.items()}=={'48565':4,'50540':3,'51570':2}
 spec,pt,skip=layout224()
 old=spec['rows'];assert len(old)==len(pt)==1672
 for v in a['extra']:
  f=H/v['inputs'];assert v['idx']==len(pt)
  with np.load(f,allow_pickle=False)as data:points=data['p'+str(v['slot'])]
  assert 2*len(points)-1==v['n']and np.isfinite(points).all()
  old.append(v);pt.append(points)
 for k in {r['inputs']for r in a['extra']}:assert sha(H/k)==(a['prior']|a['files'])[k]
 xyz=[cart(q)for q in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 cloud={k:np.vstack(z)for k,z in pools.items()}
 allowed={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  gap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  group={old[i]['group']for i in range(len(old)) if gap[i]<=5100. or g1[i]&mesh or g2[i]&ll or old[i]['key']in names[k]or any(u in old[i]['key'].lower()for u in groups[k])}
  near={}
  for kk,pp in cloud.items():
   if kk==k:continue
   near[kk]=float(ind.query(cart(pp))[0].min())
   assert not(mesh&set(code68(cart(pp)))or ll&set(lib.cells16(pp)))and near[kk]>5100.
  eligible=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]+list(range(1672,1807))
   if not group&{old[i]['group']for i in tr}:eligible.append(j)
  allowed[k]=dict(eligible=eligible,blocked=sorted(group),gap=min(min(gap),500000.),added_gap=min(min(gap[1672:]),500000.),between=near,keys=names[k])
  print(k,allowed[k],flush=True)
 assert all(not(set(a['blocked'])&set(b['blocked']))for k,a in allowed.items()for j,b in allowed.items()if k!=j)
 f=H/'赛事空间544.json'
 out=dict(code=sha(H/'space544.py'),receipt=sha(H/'receipt544b.py'),eligible=allowed,space=SPACE140,extension=A544,inventory=PIN,design=DES)
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-548/us541.py

同文位置 后期/us541.py

原文 SHA-256 81d095c11d3fb02535672b651e6b4edb6860d3cc676c1e2174a579c1d81a7883

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
def target397(n):
 assert 541<=n<=570
 dst=T/f'terrain-20261227-{n}';assert dst.resolve()==dst and dst.parent==T and not dst.is_junction()
 return dst
def start397(n,docs):
 assert not (H/f'供给查询{n}.json').exists()and not target397(n).exists()
 prior={urlsplit(t.get('source')or'').hostname for a in H.glob('供给查询*.json')for t in load(a).values()if isinstance(t,dict)}
 todo={k:u for k,u in docs.items()if urlsplit(u).hostname not in prior}
 assert all(u.startswith('https://')for u in todo.values()) and len({urlsplit(u).hostname for u in todo.values()})==len(todo)<=20
 print(list(todo),flush=True)
 if '--get'in sys.argv:
  web.input125=target397
  web.browse134(n,todo)
if __name__=='__main__':
 sites=['www.desertratsfestival.com','www.madmooseevents.com','www.runtherut.com','www.runthewhites.com','www.runrevel.com','www.breckcrest.com','www.leadvilleraceseries.com','www.runrocknroll.com','www.brycecanyonultras.com','www.vacationraces.com','www.runrabbitrunsteamboat.com','runrabbitrunsteamboat.com','www.wser.org','www.sawtoothrelay.com','www.trailracing.com','pikespeakmarathon.org','www.runfluent.com','www.runningupforair.com','www.boulderthon.org','www.sagemountaintrailruns.com']
 start397(541,{f'n{i}':'https://'+s+'/' for i,s in enumerate(sites)})
~~~~~

## 早期/采集接续-548/us542.py

同文位置 后期/us542.py

原文 SHA-256 607c33546e4fe43376af1e9d3e721d3c00b63ec8d0a3b3cb1105048ac4dd7e68

~~~~~python
from us541 import *
from lxml import html
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
def links(n,k):
 doc=load(H/f'供给查询{n}.json')[k]
 f=target397(n)/doc['file'];assert f.resolve()==f and web.sha(f)==doc['sha']
 return list(dict.fromkeys(urljoin(doc['url'],x)for x in html.fromstring(f.read_bytes()).xpath('//a/@href')))
def execute(n,tasks):
 assert not target397(n).exists()and not (H/f'供给查询{n}.json').exists()
 assert 1<=len(tasks)<=15 and len(set(tasks.values()))==len(tasks)
 print(list(tasks),flush=True)
 if '--get'in sys.argv:
  web.input125=target397
  web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(2)
  web.browse134(n,tasks)
if __name__=='__main__':
 tasks={}
 for id,pages in [('n11',['the-course/','race-information/']),('n9',['moab-trailfest','grand-circle','antelope-canyon','zion-ultra','bryce-canyon','black-hills','grand-teton','glacier']),('n7',['events/arizona','events/san-diego','events/washington-dc'])]:
  home=load(H/'供给查询541.json')[id]['url']
  for j,q in enumerate(pages):
   u=home+q
   assert u in links(541,id)
   tasks[id+'a'+str(j)]=u
 execute(542,tasks)
~~~~~

## 早期/采集接续-548/us543.py

同文位置 后期/us543.py

原文 SHA-256 8bbebd948e27b526540a40b20e40760719580c5ac7c81159ed30f1f630023b58

~~~~~python
from us542 import *
import re
if __name__=='__main__':
 tasks={}
 for k in ('n11a0','n9a2','n9a3'):
  for i,u in enumerate(dict.fromkeys(x.split('?')[0] for x in links(542,k)if x.startswith('https://caltopo.com/m/'))):
   assert re.fullmatch('https://caltopo[.]com/m/[a-zA-Z0-9]{4,16}',u)
   tasks[k+'p'+str(i)]=u
 assert 0<len(tasks)<=15
 web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.input125=target397
 assert not target397(543).exists()and not (H/'供给查询543.json').exists()
 if '--get'in sys.argv:web.browse134(543,tasks)
~~~~~

## 早期/采集接续-560/audit560.py

同文位置 后期/audit560.py

原文 SHA-256 704d7899563b640e7cdc0ca755e3720e468a98d7cbb3e79070a276ccffdce49f

~~~~~python
"""Portable recheck of all 560 materialized profiles, sphere lengths and pairwise decisions."""
import csv,sys,json,hashlib,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
B=P/'short_bias_agent/external560'
def check(root,key,h):
 f=root/key
 assert f.resolve()==f and f.is_relative_to(root) and hashlib.sha256(f.read_bytes()).hexdigest()==h,key
def load(k):return json.loads((B/k).read_bytes())
def read(k):return list(csv.DictReader((B/k).open(encoding='utf-8-sig')))
def stats(y,km,n):
 d=np.diff(y)
 bins=np.arange(0,len(d),n)
 a=np.column_stack([np.add.reduceat(np.clip(v,0,None),bins) for v in (d,-d)])
 return a,np.hypot(d,km*1000/len(d)).sum()
def main(h):
 assert __debug__
 check(B,'manifest560.json',h)
 for k,v in load('manifest560.json').items():check(B,k,v)
 for k,v in load('truth560.json')['sources'].items():check(P if(P/k).exists()else P.parent/'并行诊断-01',k,v)
 assert load('audit560.json')
 reports=read('metrics560.csv');assert len(reports)==1080
 ref={(x['key'],x['span']):x for x in read('truth560.csv')}
 tab={};errors=[]
 for lab in ('JAXA','NASA'):
  with np.load(B/'smooth560.npz',allow_pickle=False)as t,np.load(B/(lab+'559.npz'),allow_pickle=False)as a:
   assert len(a.files)==180
   for q in reports:
    if q['lab']!=lab:continue
    k,m,j,s,span=[q[c]for c in ('key','model','j','seed','span')]
    km=float(q['km']);z=t[k+'_'+span];y=a['_'.join((k,m,j,s))]
    assert len(z)==2*len(y)-1 and np.isfinite(z).all()and np.isfinite(y).all()
    g,d=stats(z,km,50);p,r=stats(y,km,25);u,v=p.sum(0);du,dd=(p-g).sum(0)
    a1=max(abs(du),abs(dd));pr=y-z[::2]
    obs=dict(up=u,down=v,du=du,dd=dd,E=a1,pct=200*a1/g.sum(),rate=a1/km,bias=(du+dd)*.5,block=np.max(abs(p-g),axis=1).mean(),d3=r,d3e=r-d,profile=np.mean(abs(pr-pr.mean())))
    errors.extend(abs(x-float(q[n]))for n,x in obs.items())
    assert abs(float(q['wgs3'])-float(ref[k,span]['wgs3'])-float(q['vs_ref3']))<1.e-8
    tab[lab,k,m,j,s,span]=a1,abs(float(q['vs_ref3'])),km
 assert len(tab)==1080
 gates=read('gate560.csv');assert len(gates)==72
 for g in gates:
  lab,k,seed,span=[g[c]for c in ('lab','key','seed','span')];vals=[]
  for j in range(10):
   a,b=[tab[lab,k,name,str(j),seed,span]for name in 'ER']
   vals.append([a[0]-b[0],(a[0]-b[0])/a[2],(a[1]-b[1])*1000])
  v,r,d=np.array(vals).T
  assert int(g['wins'])==sum(v<0)and int(g['n'])==10
  errors.extend([abs(np.median(v)-float(g['median_m'])),abs(r.mean()-float(g['mean_m_km'])),abs(d.mean()-float(g['mean_abs_3d_m']))])
  assert bool(np.median(v)<0 and r.mean()<0 and d.mean()<=0)==(g['support']=='True')
 assert np.isfinite(errors).all()and max(errors)<1.e-6
 print('560',len(tab),len(gates),max(errors))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-560/bundle560.py

同文位置 后期/bundle560.py

原文 SHA-256 8b416293d60c698a408b941885c7e1be3ad7ea8e568920f8489006f3b305c1e6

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
 locked={'short_bias_agent/external560/manifest560.json':'8c2389e7a41e132172dd4566e436178c046faf62851fc783260a939e36b9055a','加拿大关联556.json':'15b5b7df6a4f24aeb81e5f9bbe16fecf9557f9dce5b624c73914a084d105a51c','卢森堡关联555.json':'e349f1b5ab8e4dc0728e01200f12e02a3dfde18bb9c332a2519874f4e459c183'}
 for k,h in locked.items():assert sha(W/k)==h
 B=W/'short_bias_agent/external560'
 for k,v in json.loads((B/'manifest560.json').read_bytes()).items():assert sha(B/k)==v,k
 for k,v in json.loads((B/'truth560.json').read_bytes())['sources'].items():assert sha(W/k)==v
 names=set("采集接续560.md bundle560.py audit560.py canada549.py 加拿大目录549.json job555.py job556.py receipt555.py receipt556.py 加拿大关联556.json 卢森堡关联555.json".split())
 for a in [550,552,553,554]:names.update([f'es{a}.py',f'西班牙格网{a}.jsonl'])
 for k in ['verify551.py','hrdem551.py','range551.py','canada551.py','assoc551.py','加拿大5K原位复核551.md','加拿大既有5K关联551.json','加拿大候选551.json','加拿大分块551.json','加拿大区间计划551.json','加拿大下载登记551.json']:names.add('new_ground_agent/'+k)
 for f in list(B.iterdir())+list((W/'terrain_net_agent').glob('*555*')):
  if f.is_file():names.add(f.relative_to(W).as_posix())
 files={}
 for k in names:
  f=W/k;assert f.suffix in ('.md','.py','.csv','.npz','.json','.jsonl')and f.is_relative_to(W)
  if f.suffix=='.py':compile(f.read_bytes(),k,'exec')
  files[k]=sha(f)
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
 a=D/'接续清单560.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/canada549.py

同文位置 后期/canada549.py

原文 SHA-256 43475a74181839b5579eda2ca99b0a68fda8c969c0e43a855dbae8c826ca9bf3

~~~~~python
"""Public HRDEM-LiDAR survey metadata for one public integer-degree cell in Quebec. Ground DTM only."""
from follow258 import *
from us541 import target397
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
def search549():
 root=target397(549)
 assert not root.exists() and not (web.H/'加拿大目录549.json').exists()
 url=rules283()+'&'+urlencode([('bbox','-75,46,-74,47'),('limit',200)])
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
  root.mkdir(exist_ok=False);out=web.file(root,'hrdem.json')
  if not out.exists():
   with out.open('xb')as w:w.write(raw)
  assert web.sha(out)==sha256(raw).hexdigest()
  doc=dict(url=url,file=out.name,sha=web.sha(out),count=len(x['features']),more=any(s['rel']=='next'for s in x['links']))
  web.write('加拿大目录549.json',doc);print(doc)
  print([(v['id'],list(v['assets']))for v in x['features'][:3]])
if __name__=='__main__':search549()
~~~~~

## 早期/采集接续-560/es550.py

同文位置 后期/es550.py

原文 SHA-256 be97408d3e89bbb38e50fc4a0c45cc65f9b572b496d2bd648a3d20070628c9c6

~~~~~python
"""Only official MDT05 public raster cells, one existing 0.04-degree cell plus 0.0002-degree borders."""
from us541 import target397
from common87 import H,L,load,index87,sha
from pathlib import Path
from urllib import robotparser
import requests,json,time,sys,hashlib
from PIL import Image
from io import BytesIO
import numpy as np
PIN='8081f84d98b8210de7d37fd779f859b1a78022df796774105645a13220f80a01'
PRODUCT='EL.ElevationGridCoverage_4258_5_PB'
ROOT='https://api-coverages.idee.es/'
BOX=target397(550)
def request550(key,fmt='COG'):
 i,j=map(int,key.split('_'));pad=.0002
 assert -110<=i<=50 and 850<j<1100
 box=','.join(f'{x:.4f}'for x in [i*.04-pad,j*.04-pad,(i+1)*.04+pad,(j+1)*.04+pad])
 return ROOT+'collections/'+PRODUCT+'/coverage?f='+fmt+'&bbox='+box
def show550(body):
 with Image.open(BytesIO(body))as im:
  assert 800<=im.width<=1000 and 800<=im.height<=1000
  z=np.array(im);assert z.ndim==2
  metadata={k:im.tag_v2.get(k)for k in (33550,33922,34735,34737,42113)}
  print(im.mode,im.size,metadata,np.nanmin(z),np.nanmax(z),flush=True)
  return dict(tags=metadata,size=im.size,mode=im.mode)
def collect550(keys,fmt='COG',number=550):
 assert __debug__ and sha(H/'西班牙库存103.json')==PIN
 stock=load(H/'西班牙库存103.json')
 todo={g for row in stock['lines']for g in row['grids']};assert len(todo)==87 and set(keys)<=todo
 assert BOX.resolve()==BOX and BOX.parent==L/'待导入/采集任务'
 old=index87('资源',152);prev={v['来源']for v in old if v['类别']=='独立测绘'}
 assert all(request550(k,fmt)not in prev for k in keys)
 log=H/f'西班牙格网{number}.jsonl';assert log.resolve()==log and not log.exists()
 with requests.Session()as s:
  s.auth=lambda r:r
  with s.get(ROOT+'robots.txt',allow_redirects=False,timeout=(15,50))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   rules=robotparser.RobotFileParser();rules.parse(r.text.splitlines()if r.ok else [])
  assert all(rules.can_fetch('*',request550(k,fmt))for k in keys)
  for k in keys:
   time.sleep(max(3,rules.crawl_delay('*')or 0))
   path=BOX/('MDT05_'+k+'.tif');assert path.resolve()==path and not path.exists()
   url=request550(k,fmt);rec=dict(cell=k,url=url,code=sha(H/'es550.py'),inventory=PIN)
   try:
    with s.get(url,timeout=(15,65),stream=True,allow_redirects=False)as r:
     rec.update(status=r.status_code,mime=r.headers.get('Content-Type'))
     print(k,r.status_code,rec['mime'],flush=True)
     if r.status_code!=200:
      print(r.raw.read(230,decode_content=True)[:230]);return
     body=r.raw.read(9500001,decode_content=True);assert len(body)<9500001
    if not body.startswith((b'II*',b'MM\x00*',b'II+',b'MM\x00+')):
     print(body[:185]);return
    meta=show550(body)
    BOX.mkdir(exist_ok=True)
    assert BOX.resolve()==BOX
    with path.open('xb')as g:g.write(body)
    assert sha(path)==hashlib.sha256(body).hexdigest()
    rec.update(**meta,file=path.name,sha=sha(path),size_bytes=len(body))
   finally:
    with log.open('a',encoding='utf8')as g:g.write(json.dumps(rec,ensure_ascii=False)+'\n')
if __name__=='__main__':collect550(['-4_1011'])
~~~~~

## 早期/采集接续-560/es552.py

同文位置 后期/es552.py

原文 SHA-256 7f0e4be201ae40da03126bee2eaa24c884744d96e1b5f19d1d40c5f664e3c383

~~~~~python
"""Only official MDT05 public raster cells, one existing 0.02-degree cell plus 0.0002-degree borders."""
from us541 import target397
from common87 import H,L,load,index87,sha
from pathlib import Path
from urllib import robotparser
import requests,json,time,sys,hashlib
from PIL import Image
from io import BytesIO
import numpy as np
PIN='8081f84d98b8210de7d37fd779f859b1a78022df796774105645a13220f80a01'
PRODUCT='EL.ElevationGridCoverage_4258_5_PB'
ROOT='https://api-coverages.idee.es/'
BOX=target397(552)
def request552(key,fmt='COG'):
 i,j=map(int,key.split('_'));pad=.0002
 assert -220<=i<=100 and 1700<j<2200
 box=','.join(f'{x:.4f}'for x in [i*.02-pad,j*.02-pad,(i+1)*.02+pad,(j+1)*.02+pad])
 return ROOT+'collections/'+PRODUCT+'/coverage?f='+fmt+'&bbox='+box
def show552(body):
 with Image.open(BytesIO(body))as im:
  assert 400<=im.width<=510 and 400<=im.height<=510
  z=np.array(im);assert z.ndim==2
  metadata={k:im.tag_v2.get(k)for k in (33550,33922,34735,34737,42113)}
  print(im.mode,im.size,metadata,np.nanmin(z),np.nanmax(z),flush=True)
  return dict(tags=metadata,size=im.size,mode=im.mode)
def collect552(keys,fmt='COG',number=552):
 assert __debug__ and sha(H/'西班牙库存103.json')==PIN
 stock=load(H/'西班牙库存103.json')
 todo={g for row in stock['lines']for g in row['grids']};assert len(todo)==87 and {str(int(k.split('_')[0])//2)+'_'+str(int(k.split('_')[1])//2)for k in keys}<=todo
 assert BOX.resolve()==BOX and BOX.parent==L/'待导入/采集任务'
 old=index87('资源',152);prev={v['来源']for v in old if v['类别']=='独立测绘'}
 assert all(request552(k,fmt)not in prev for k in keys)
 log=H/f'西班牙格网{number}.jsonl';assert log.resolve()==log and not log.exists()
 with requests.Session()as s:
  s.auth=lambda r:r
  with s.get(ROOT+'robots.txt',allow_redirects=False,timeout=(15,50))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   rules=robotparser.RobotFileParser();rules.parse(r.text.splitlines()if r.ok else [])
  assert all(rules.can_fetch('*',request552(k,fmt))for k in keys)
  for k in keys:
   time.sleep(max(3,rules.crawl_delay('*')or 0))
   path=BOX/('MDT05_'+k+'.tif');assert path.resolve()==path and not path.exists()
   url=request552(k,fmt);rec=dict(cell=k,url=url,code=sha(H/'es552.py'),inventory=PIN)
   try:
    with s.get(url,timeout=(15,65),stream=True,allow_redirects=False)as r:
     rec.update(status=r.status_code,mime=r.headers.get('Content-Type'))
     print(k,r.status_code,rec['mime'],flush=True)
     if r.status_code!=200:
      print(r.raw.read(230,decode_content=True)[:230]);return
     body=r.raw.read(9500001,decode_content=True);assert len(body)<9500001
    if not body.startswith((b'II*',b'MM\x00*',b'II+',b'MM\x00+')):
     print(body[:185]);return
    meta=show552(body)
    BOX.mkdir(exist_ok=True)
    assert BOX.resolve()==BOX
    with path.open('xb')as g:g.write(body)
    assert sha(path)==hashlib.sha256(body).hexdigest()
    rec.update(**meta,file=path.name,sha=sha(path),size_bytes=len(body))
   finally:
    with log.open('a',encoding='utf8')as g:g.write(json.dumps(rec,ensure_ascii=False)+'\n')
if __name__=='__main__':collect552(['-8_2022'])
~~~~~

## 早期/采集接续-560/es553.py

同文位置 后期/es553.py

原文 SHA-256 74dbb7de0cc182dd379f22d17569a89cb29f070b5824f12a17cc98407ec2bdeb

~~~~~python
"""Only official MDT05 public raster cells, one existing 0.02 by 1/75 degree cell plus 0.0002-degree borders."""
from us541 import target397
from common87 import H,L,load,index87,sha
from pathlib import Path
from urllib import robotparser
import requests,json,time,sys,hashlib
from PIL import Image
from io import BytesIO
import numpy as np
PIN='8081f84d98b8210de7d37fd779f859b1a78022df796774105645a13220f80a01'
PRODUCT='EL.ElevationGridCoverage_4258_5_PB'
ROOT='https://api-coverages.idee.es/'
BOX=target397(553)
def request553(key,fmt='COG'):
 i,j=map(int,key.split('_'));pad=.0002
 assert -220<=i<=100 and 2500<j<3300
 box=','.join(f'{x:.9f}'for x in [i*.02-pad,j/75.-pad,(i+1)*.02+pad,(j+1)/75.+pad])
 return ROOT+'collections/'+PRODUCT+'/coverage?f='+fmt+'&bbox='+box
def show553(body):
 with Image.open(BytesIO(body))as im:
  assert 400<=im.width<=510 and 275<=im.height<=360
  z=np.array(im);assert z.ndim==2
  metadata={k:im.tag_v2.get(k)for k in (33550,33922,34735,34737,42113)}
  print(im.mode,im.size,metadata,np.nanmin(z),np.nanmax(z),flush=True)
  return dict(tags=metadata,size=im.size,mode=im.mode)
def collect553(keys,fmt='COG',number=553):
 assert __debug__ and sha(H/'西班牙库存103.json')==PIN
 stock=load(H/'西班牙库存103.json')
 todo={g for row in stock['lines']for g in row['grids']};assert len(todo)==87 and {str(int(k.split('_')[0])//2)+'_'+str(int(k.split('_')[1])//3)for k in keys}<=todo
 assert BOX.resolve()==BOX and BOX.parent==L/'待导入/采集任务'
 old=index87('资源',152);prev={v['来源']for v in old if v['类别']=='独立测绘'}
 assert all(request553(k,fmt)not in prev for k in keys)
 log=H/f'西班牙格网{number}.jsonl';assert log.resolve()==log and not log.exists()
 with requests.Session()as s:
  s.auth=lambda r:r
  with s.get(ROOT+'robots.txt',allow_redirects=False,timeout=(15,50))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   rules=robotparser.RobotFileParser();rules.parse(r.text.splitlines()if r.ok else [])
  assert all(rules.can_fetch('*',request553(k,fmt))for k in keys)
  for k in keys:
   time.sleep(max(3,rules.crawl_delay('*')or 0))
   path=BOX/('MDT05_'+k+'.tif');assert path.resolve()==path and not path.exists()
   url=request553(k,fmt);rec=dict(cell=k,url=url,code=sha(H/'es553.py'),inventory=PIN)
   try:
    with s.get(url,timeout=(15,65),stream=True,allow_redirects=False)as r:
     rec.update(status=r.status_code,mime=r.headers.get('Content-Type'))
     print(k,r.status_code,rec['mime'],flush=True)
     if r.status_code!=200:
      print(r.raw.read(230,decode_content=True)[:230]);return
     body=r.raw.read(9500001,decode_content=True);assert len(body)<9500001
    if not body.startswith((b'II*',b'MM\x00*',b'II+',b'MM\x00+')):
     print(body[:185]);return
    meta=show553(body)
    BOX.mkdir(exist_ok=True)
    assert BOX.resolve()==BOX
    with path.open('xb')as g:g.write(body)
    assert sha(path)==hashlib.sha256(body).hexdigest()
    rec.update(**meta,file=path.name,sha=sha(path),size_bytes=len(body))
   finally:
    with log.open('a',encoding='utf8')as g:g.write(json.dumps(rec,ensure_ascii=False)+'\n')
if __name__=='__main__':collect553(['-7_3034'])
~~~~~

## 早期/采集接续-560/es554.py

同文位置 后期/es554.py

原文 SHA-256 3de505d20bda6b1ea506879acd51888cf1370d2d3574fb388c0399857744fcf4

~~~~~python
"""Only official MDT05 public raster cells, one existing 0.02 by 1/75 degree cell plus 0.0002-degree borders."""
from us541 import target397
from common87 import H,L,load,index87,sha
from pathlib import Path
from urllib import robotparser
import requests,json,time,sys,hashlib
from PIL import Image
from io import BytesIO
import numpy as np
PIN='8081f84d98b8210de7d37fd779f859b1a78022df796774105645a13220f80a01'
PRODUCT='EL.ElevationGridCoverage_25830_5_PB'
ROOT='https://api-coverages.idee.es/'
BOX=target397(554)
def request554(key,fmt='COG'):
 i,j=map(int,key.split('_'));pad=.0002
 assert -220<=i<=100 and 2500<j<3300
 box=','.join(f'{x:.9f}'for x in [i*.02-pad,j/75.-pad,(i+1)*.02+pad,(j+1)/75.+pad])
 return ROOT+'collections/'+PRODUCT+'/coverage?f='+fmt+'&bbox='+box
def show554(body):
 with Image.open(BytesIO(body))as im:
  assert 100<=im.width<=640 and 100<=im.height<=640
  z=np.array(im);assert z.ndim==2
  metadata={k:im.tag_v2.get(k)for k in (33550,33922,34735,34737,42113)}
  print(im.mode,im.size,metadata,np.nanmin(z),np.nanmax(z),flush=True)
  return dict(tags=metadata,size=im.size,mode=im.mode)
def collect554(keys,fmt='COG',number=554):
 assert __debug__ and sha(H/'西班牙库存103.json')==PIN
 stock=load(H/'西班牙库存103.json')
 todo={g for row in stock['lines']for g in row['grids']};assert len(todo)==87 and {str(int(k.split('_')[0])//2)+'_'+str(int(k.split('_')[1])//3)for k in keys}<=todo
 assert BOX.resolve()==BOX and BOX.parent==L/'待导入/采集任务'
 old=index87('资源',152);prev={v['来源']for v in old if v['类别']=='独立测绘'}
 assert all(request554(k,fmt)not in prev for k in keys)
 log=H/f'西班牙格网{number}.jsonl';assert log.resolve()==log and not log.exists()
 with requests.Session()as s:
  s.auth=lambda r:r
  with s.get(ROOT+'robots.txt',allow_redirects=False,timeout=(15,50))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   rules=robotparser.RobotFileParser();rules.parse(r.text.splitlines()if r.ok else [])
  assert all(rules.can_fetch('*',request554(k,fmt))for k in keys)
  for k in keys:
   time.sleep(max(3,rules.crawl_delay('*')or 0))
   path=BOX/('MDT05_UTM30_'+k+'.tif');assert path.resolve()==path and not path.exists()
   url=request554(k,fmt);rec=dict(cell=k,url=url,code=sha(H/'es554.py'),inventory=PIN)
   try:
    with s.get(url,timeout=(15,65),stream=True,allow_redirects=False)as r:
     rec.update(status=r.status_code,mime=r.headers.get('Content-Type'))
     print(k,r.status_code,rec['mime'],flush=True)
     if r.status_code!=200:
      print(r.raw.read(230,decode_content=True)[:230]);return
     body=r.raw.read(9500001,decode_content=True);assert len(body)<9500001
    if not body.startswith((b'II*',b'MM\x00*',b'II+',b'MM\x00+')):
     print(body[:185]);return
    meta=show554(body)
    BOX.mkdir(exist_ok=True)
    assert BOX.resolve()==BOX
    with path.open('xb')as g:g.write(body)
    assert sha(path)==hashlib.sha256(body).hexdigest()
    rec.update(**meta,file=path.name,sha=sha(path),size_bytes=len(body))
   finally:
    with log.open('a',encoding='utf8')as g:g.write(json.dumps(rec,ensure_ascii=False)+'\n')
if __name__=='__main__':collect554(['-7_3034'])
~~~~~

## 早期/采集接续-560/job555.py

同文位置 后期/job555.py

原文 SHA-256 2dfa46fcb849c0ead2030bfbfee528608715abe2de4b113c30b6e3352f3500e0

~~~~~python
from common87 import *
import sys
TASK=L/'待导入/采集任务/terrain-20261227-555'
JOB=TASK/'job.json'
PIN='2485090b951736c06345663bf26fc866811c4916a8a840670bf661612765a317'
def main():
 f=H/'terrain_net_agent/卢森堡交接草案555.json'
 assert sha(f)==PIN and sha(H/'terrain_net_agent/卢森堡核验555.json')=='e1606ef16781e62a60dc7ba0f43ff5dfd59b2e034bcaedf79ee04e9eafd31a47'
 assert TASK.resolve()==TASK and JOB.resolve()==JOB and not JOB.exists()
 v,=load(f)['items'];refs=v['独立测绘']
 assert len(refs)==20 and v['来源类型']=='公共步道'and v['已核对']and v['运动类型']=='徒步'
 assert all(r['来源编号']!=v['来源编号'] and r['路线摘要']!=v['SHA256'] for r in index87('路线来源',153))
 assert {r['文件']for r in [v]+refs}=={r.name for r in TASK.iterdir()}
 for r in [v]+refs:
  q=TASK/r['文件'];assert q.parent==TASK and q.resolve()==q and sha(q)==r['SHA256']
 for r in refs:
  assert r['来源'].startswith('https://download.data.public.lu/')and 'CC0'in r['关联依据']
 q,km=lib.points(TASK/v['文件']);assert len(q)==301 and not exclusion68(q).any()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[PIN,'--prepare'] and not (L/'待导入/写入.lock').exists()
  with JOB.open('xb')as fp:fp.write(f.read_bytes())
  assert sha(JOB)==PIN
 print(km,len(q),PIN)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/job556.py

同文位置 后期/job556.py

原文 SHA-256 01375ff62ac7697263ed9a3b1fcb37d50f7a333de0339698df4ccad2bfbfbb42

~~~~~python
from common87 import *
import json,hashlib,sys
PIN='e6025d1f66a64b97e562171027a7f950d33edcd98620c2cb035836caa5cbcda8'
JOB=L/'terrain-20261227-556.collect.json'
def job():
 f=H/'new_ground_agent/加拿大既有5K关联551.json';assert sha(f)==PIN
 m=load(f);ev,=m['evidence'];v=ev['version']
 r,=[r for r in index87('路线分类',152)if r['版本ID']==v]
 s,=[r for r in index87('路线来源',152)if r['版本ID']==v]
 raw=S.locate(r['目标路径']);assert raw.resolve()==raw and raw.is_relative_to(L/'数据/线路/赛事原版')
 assert ev['raw']==sha(raw)==r['SHA256']==s['路线摘要'] and ev['key']==s['来源编号'] and v=='c10f2b182c9121fe7d93-01'
 q,km=lib.points(raw);assert len(q)==ev['stations']==573 and not exclusion68(q).any()and 5.7<km<5.8
 old={a['资源路径']for a in index87('路线资源',152)if a['版本ID']==v}
 stock={r['路径']:r for r in index87('资源',152)}
 assert not any(stock[k]['类别']=='独立测绘'for k in old)
 refs=ev['evidence'];assert len(refs)==len({b['资源路径']for b in refs})==14 and len(ev['tiles'])==10
 for x in refs:
  a=stock[x['资源路径']];f=S.locate(a['路径'])
  assert f.resolve()==f and f.is_relative_to(L/'数据/其他数据源/独立测绘/加拿大/NRCan') and sha(f)==a['SHA256']
  assert a['产品']=='HRDEM' and a['类别']=='独立测绘' and 'CGVD2013'in x['关联依据']
 item={k:r[k]for k in ['来源类型','路线ID','年份','年份依据','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
 assert s['来源页']and s['下载地址']
 item.update(已核对=True,来源编号=ev['key'],文件=raw.relative_to(L).as_posix(),来源页=s['来源页'],下载地址=s['下载地址'],独立测绘=refs)
 b=(json.dumps(dict(items=[item]),ensure_ascii=False,indent=1)+'\n').encode()
 d=hashlib.sha256(b).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[d,'--prepare']and JOB.resolve()==JOB and not JOB.exists() and JOB.parent==L
  with JOB.open('xb')as dst:dst.write(b)
  assert sha(JOB)==d
 print(len(refs),len(q),km,d)
if __name__=='__main__':job()
~~~~~

## 早期/采集接续-560/new_ground_agent/assoc551.py

同文位置 后期/new_ground_agent/assoc551.py

原文 SHA-256 dd4d1529dc0961bb736e96ec5f5908a66acb11551259fe2299887b9d84f5b621

~~~~~python
"""Read-only public RouteKit attachment evidence. Does not submit collect or write in the inbox."""
from verify551 import *
def assemble(tremblante=False):
 plan,files=check_prior();t=catalog()[KEY]
 known={r['路径']:r for r in index87('资源',150)if r.get('类别')=='独立测绘'and r.get('产品')=='HRDEM'}
 spec,=[v for v in known.values()if v['路径'].endswith('/ca.json')]
 ca=S.locate(spec['路径']);assert sha(ca)==spec['SHA256']
 src=load(ca);assert src['id']=='hrdem-lidar'and src['license']=='OGL-Canada-2.0'and 'CGVD2013'in src['description']
 old=plan['existing'];proof=load(N/'加拿大核验551.json')if (N/'加拿大核验551.json').exists()else None
 f=check_file(N,PLAN,BLOCK);series=load(f)
 if tremblante:
  partial=load(N/'加拿大Tremblante核验551.json')
  assert partial['method']==sha(N/'verify551.py')and partial['old']==LOCK and partial['blocks']==BLOCK
  reports=[partial['report']];got=partial['receipts']
  for k,r in got.items():check_file(DEST,k,r['sha'])
 elif proof:
  assert proof['receipts']==sha(N/LOG) and proof['blocks']==BLOCK
  reports=proof['reports'];got=entries()
 else:
  r,q,full=next((r,q,full)for r,q,full in get_lines() if r['title']=="P'tite 5K")
  corners,geo=pixels(t,full);ids=required(corners)
  blocks={i:native(files[str(i)+'.tile'].read_bytes())for i in ids}
  y,ok,read=recheck(corners,blocks)
  assert len(ids)==10 and read.all()and ok.all() and len(y)==r['all_points']
  reports=[dict(r,eligible=True,resources=sorted(old))]
  got={}
 info=[]
 for v in reports:
  if not v['eligible']:continue
  sid=v['sid'];origin,=[r for r in index87('路线来源',150)if r['版本ID']==sid]
  assert origin['路线摘要']==v['raw']
  metadata=next(r for r in plan['rows']if r['sid']==sid)
  common=f"NRCan HRDEM LiDAR {KEY}，原生 1 米 DTM，EPSG 3979，CGVD2013。{NOTICE} 原文件 ETag {ETAG}。"
  links=[]
  for k in v['resources']:
   if k in old:
    item=old[k]
    assert known[item['路径']]['SHA256']==item['SHA256']
    if k=='qc1.tag':why='历史 ETag，供同一项目版本核验。'
    elif k=='qc1.16k':why='历史 BigTIFF 首 16384 字节及主图幅 IFD。'
    elif k.endswith('.tile'):
     assert item['块号']in metadata['need']
     why=f"全分辨率原生压缩块 {item['块号']}。"
    else:why='历史主图幅偏移或长度表区间。'
    if '字节起点'in item:why+=f"字节 {item['字节起点']} 至 {item['字节起点']+item['字节长度']-1}，含首尾。"
    links.append(dict(资源路径=item['路径'],关联依据=common+why))
   else:
    r=got[k];rows=[x for x in series['parts']if x['lo']==r['lo']]
    if rows:
     active=sorted(set(rows[0]['ids'])&set(metadata['need']));assert active
     why='含原生块 '+','.join(map(str,active))+'，按 COG 压缩区间连续保存。'
    else:why='全分辨率图幅块偏移/长度表补充区间。'
    why+=f"原件总长 {r['size']}，字节 {r['lo']} 至 {r['hi']}，含首尾。已核验约 10 米站及原顶点和原边加密点所需 1 米图幅四邻。"
    links.append(dict(文件=DEST.name+'/'+k,SHA256=r['sha'],发布机构='NRCan',产品='HRDEM',批次=KEY,地区='加拿大',来源=URL,关联依据=common+why))
  info.append(dict(version=sid,key=origin['来源编号'],raw=v['raw'],stations=v['stations'],all_points=v['all_points'],tiles=metadata['need'],evidence=links))
 out='加拿大Tremblante关联551.json'if tremblante else '加拿大关联复核551.json'if proof else'加拿大既有5K关联551.json'
 print('eligible',[(q['key'],len(q['evidence']))for q in info])
 print(store(out,dict(notes='仅供采集方核对，不是 collect 任务。新文件相对 待导入/采集任务。',source=SHA,version=ETAG,prior=LOCK,terms=spec['SHA256'],evidence=info)))
if __name__=='__main__':assemble('--tremblante'in sys.argv)
~~~~~

## 早期/采集接续-560/new_ground_agent/canada551.py

同文位置 后期/new_ground_agent/canada551.py

原文 SHA-256 5d95a60bde3d21047646e8170ab0f78176d31c98fe3214a42e86d90f6b06908d

~~~~~python
"""Only three public Boréalys tracks. Local-only inventory, no network and no elevation labels."""
from load52 import *
from common87 import index87,L
from urllib.parse import urlparse
from lxml import html
import re,json
T=L/'待导入/采集任务'
DEST=T/'terrain-20261227-551'
SHA='19ee0e54dc1f090e9fb594ced70d53555c031c4593a658f3c9ed31f1ee7a2cc3'
BASE='https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-lidar/'
IDS={'accb53614995f7ca1baa-01','c10f2b182c9121fe7d93-01','cfa7a40fd6208e79fc8a-01'}
def store(fn,doc):
 f=N/fn;assert f.resolve()==f and f.parent==N
 if not f.exists():
  with f.open('x',encoding='utf8')as w:json.dump(doc,w,ensure_ascii=False,indent=1)
 assert load(f)==doc
 return sha(f)
def catalog():
 assert T.resolve()==T and DEST.resolve()==DEST
 d=load(H/'加拿大目录549.json');assert d['count']==13 and d['sha']==SHA and not d['more']
 f=check_file(T/'terrain-20261227-549','hrdem.json',SHA);x=load(f)
 assert x['type']=='FeatureCollection'and len(x['features'])==13
 terms=load(H/'供给查询278.json')['terms']
 f=check_file(T/'terrain-20261226-278',terms['file'],terms['sha'])
 assert terms['url']=='https://open.canada.ca/en/open-government-licence-canada'
 assert 'Copy, modify, publish, translate, adapt, distribute or otherwise use the Information'in ' '.join(html.fromstring(f.read_bytes()).text_content().split())
 out={}
 for t in x['features']:
  key=t['id'];assert re.fullmatch(r'[0-9a-zA-Z_-]+-1m',key)and t['collection']=='hrdem-lidar'
  assert t['properties']['proj:epsg']==3979 and t['assets']['dtm']['nodata']==-32767.
  for k,s in [('coverage','-coverage.gpkg'),('dtm-vrt','-dtm.vrt'),('dtm','-dtm.tif')]:assert t['assets'][k]['href']==BASE+key+s
  out[key]=t
 return out
def get_lines():
 by={r['版本ID']:r for r in index87('路线分类',150)if r['版本ID']in IDS}
 assert len(by)==3
 for sid,r in by.items():
  assert r['国家或地区']=='加拿大'and r['赛事或发布机构']=='Boréalys Mont-Tremblant by UTMB'and r['来源类型']=='赛事原版'
  f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256'] and b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  segs=tree.findall('.//{*}trkseg');assert len(segs)==1 and not tree.findall('.//{*}rte')
  xy=np.array([(float(t.get('lon')),float(t.get('lat')))for t in segs[0].findall('{*}trkpt')])
  ds=lib.single.dist(xy);dense,=lib.single.segments(f);q,km=lib.points(f)
  full=np.vstack([xy,q,dense]);assert (np.floor(full)==[-75,46]).all()and not exclusion68(full).any()
  yield dict(sid=sid,raw=sha(f),title=r['组别或线路'],km=km,vertices=len(xy),maxgap=float(np.diff(ds).max()),stations=len(q),all_points=len(full)),q,full
def inside(xy,geo):
 def ring(x):
  r=np.array(x)[:,:2];assert np.array_equal(r[0],r[-1])
  box=np.all((xy>=r.min(0))&(xy<=r.max(0)),axis=1);ok=np.zeros(len(xy),bool)
  if not box.any():return ok
  x,y=xy[box].T;status=np.zeros(len(x),bool)
  for (a,b),(c,d)in zip(r[:-1],r[1:],strict=True):
   if b==d:continue
   status^=((b>y)!=(d>y))&(x<a+(c-a)*(y-b)/(d-b))
  ok[box]=status
  return ok
 assert geo['type']in ('MultiPolygon','Polygon')
 polys=geo['coordinates'];result=np.zeros(len(xy),bool)
 for poly in polys if geo['type']=='MultiPolygon' else [polys]:
  good=ring(poly[0])
  for u in poly[1:]:good&=~ring(u)
  result|=good
 return result
def main():
 a=catalog();selected={};rows=[]
 regs=index87('资源',150)
 used={x['来源']for x in regs if x['类别']=='独立测绘'}
 links={r['路径']:r for r in regs}
 linked=[v for v in index87('路线资源',150)if v['版本ID']in IDS]
 for r,q,full in get_lines():
  r['existing']=sorted(set(links[x['资源路径']]['类别']for x in linked if x['版本ID']==r['sid']))
  r['nominal']={}
  for k,m in a.items():
   ok=inside(full,m['geometry'])
   if not ok.any():continue
   r['nominal'][k]=int(ok.sum())
   selected[k]={tag:m['assets'][tag]['href'] for tag in ('coverage','dtm-vrt','dtm')}
  rows.append(r);print(r,flush=True)
 assert not DEST.exists()
 for k,v in selected.items():
  for url in v.values():
   if url in used:
    assert url.endswith('-dtm.tif')
    print('prior COG ranges',k,sum(x.get('来源')==url for x in regs))
   assert not list(T.glob('terrain-*/'+url.split('/')[-1]))
 print('selected',list(selected),flush=True)
 print(store('加拿大候选551.json',dict(script=sha(N/'canada551.py'),source=SHA,rows=rows,assets=selected)))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/new_ground_agent/hrdem551.py

同文位置 后期/new_ground_agent/hrdem551.py

原文 SHA-256 32fa16afd23568e6e6851ef9a614df44e8824f2cd805322e0083ed2d3f820b6e

~~~~~python
"""Plan Canadian native DTM COG reuse and missing blocks. Never send line data to an endpoint."""
from canada551 import *
from geo58 import Geod
import pyproj,struct,io
from PIL import Image
from functools import lru_cache
KEY='QC-600018-23_DIF_Grand_Mtl_2018-1m'
URL=BASE+KEY+'-dtm.tif'
STAMP='bfc689be0afbc20844c218bcf0dcc48b46c0933ba871caec5947e87b5bacab1e'
ETAG='"297a47f5e61eeafea80046ddca921a54-87"'
def native(body):
 # Standard TIFF LZW decoder with a temporary in-memory single-block TIFF header.
 # Body is always the original, complete 512x512 little-endian Float32 native block.
 w=512;tags=[(256,4,w),(257,4,w),(258,3,32),(259,3,5),(262,3,1),(273,4,0),(277,3,1),(278,4,w),(279,4,len(body)),(284,3,1),(317,3,1),(339,3,3)]
 offset=8+2+12*len(tags)+4
 header=b'II*\0'+struct.pack('<IH',8,len(tags))+b''.join(struct.pack('<HHII',k,t,1,offset if k==273 else value)for k,t,value in tags)+bytes(4)
 with Image.open(io.BytesIO(header+body))as im:
  assert im.mode=='F' and im.size==(w,w)
  return np.array(im)
def prior():
 x=load(check_file(N,'加拿大候选551.json',STAMP))
 assert x['script']==sha(N/'canada551.py')and x['source']==SHA
 t=catalog()[KEY];v=t['properties'];assert t['assets']['dtm']['href']==URL
 old={};files={}
 for a in index87('资源',150):
  if a['来源']!=URL:continue
  f=S.locate(a['路径']);assert f.resolve()==f and sha(f)==a['SHA256']and f.stat().st_size==a['字节数']
  assert f.name not in old;old[f.name]=a;files[f.name]=f
 assert len(old)==14 and files['qc1.tag'].read_text('utf8')==ETAG
 buf=files['qc1.16k'].read_bytes();assert buf[:8]==b'II+\x00\x08\x00\x00\x00'
 off=struct.unpack_from('<Q',buf,8)[0];tags={}
 for i in range(struct.unpack_from('<Q',buf,off)[0]):
  key,kind,count,entry=struct.unpack_from('<HHQQ',buf,off+8+i*20);tags[key]=(kind,count,entry)
 assert all(tags[k][2]==val for k,val in ((258,32),(259,5),(262,1),(277,1),(284,1),(317,1),(322,512),(323,512),(339,3)))
 assert struct.pack('<Q',tags[42113][-1]).split(b'\0')[0]==b'-32767'
 assert struct.unpack_from('<dd',buf,tags[33550][-1])==(1.,1.)
 geo=struct.unpack_from('<32H',buf,tags[34735][-1])
 grid={k:(where,n,m)for k,where,n,m in zip(*[iter(geo[4:])]*4)}
 assert grid[3072]==(0,1,3979)and grid[1025]==(0,1,1)
 assert [tags[i][2]for i in (257,256)]==v['proj:shape']
 dx,_,left,_,dy,top,*_=v['proj:transform'];assert dx==1 and dy==-1 and struct.unpack_from('<dd',buf,tags[33922][-1]+24)==(left,top)
 assert tags[324]==(16,55620,3328)and tags[325]==(4,55620,448288)
 return t,files,old
def pixels(t,xy):
 tr=pyproj.Transformer.from_crs(4326,3979,always_xy=True,allow_ballpark=False)
 x,y=tr.transform(*xy.T,errcheck=True)
 a,b,left,c,d,top,*_=t['properties']['proj:transform']
 u=x-left-.5;v=top-y-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int)
 h,w=t['properties']['proj:shape'];assert min(i)>=0 and min(j)>=0 and max(i)+1<w and max(j)+1<h
 op=tr.get_last_used_operation()
 result=[]
 for dx in (0,1):
  for dy in (0,1):
   s=i+dx;z=j+dy;ids=(z//512)*((w+511)//512)+(s//512)
   result.append((ids,z%512,s%512,(1-abs(u-s))*(1-abs(v-z))))
 return result,dict(projection=op.description,accuracy_m=op.accuracy)
def required(corners):return sorted(set(int(k)for ids,*_ in corners for k in np.unique(ids)))
def read_ranges(files):
 return {(int(lo),int(hi)):v for name,v in files.items() if name.startswith('qc1.')and '-'in name for lo,hi in [name[4:].split('-')]}
def plans(indices,seen):
 out=[]
 for off,size in [(3328,8),(448288,4)]:
  lo=off+size*min(indices);hi=off+size*(max(indices)+1)-1
  for a,b in sorted(seen):
   if a>hi or b<lo:continue
   if a>lo:out.append([lo,a-1])
   lo=b+1
  if lo<=hi:out.append([lo,hi])
 return out
def map_ids(ids,fragments):
 out={}
 for i in ids:
  vals=[]
  for off,size,code in [(3328,8,'<Q'),(448288,4,'<I')]:
   ix=off+i*size
   avail=[(a,buf) for (a,b),buf in fragments.items()if a<=ix<=b-size+1]
   if not avail:break
   (a,buf),=avail;vals.append(struct.unpack_from(code,buf,ix-a)[0])
  if len(vals)==2:out[i]=vals
 return out
def interpolate(corners,blocks):
 y=np.zeros(len(corners[0][0]),float);valid=np.ones(len(y),bool);weight=y.copy()
 for ids,b,a,w in corners:
  weight+=w
  for i in np.unique(ids):
   ok=ids==i;f=blocks[int(i)];z=native(f.read_bytes())[b[ok],a[ok]]
   valid[ok]&=np.isfinite(z)&(z!=-32767.)&(z>-500.)&(z<9000.)
   y[ok]+=w[ok]*z
 assert np.max(abs(weight-1.))<1.e-8
 y[~valid]=np.nan
 return y
def main():
 t,files,old=prior();ranges=read_ranges(files);data={k:f.read_bytes()for k,f in ranges.items()}
 ids=set();rows=[]
 for rec,q,full in get_lines():
  a,proj=pixels(t,full);o,p=pixels(t,q);assert p==proj
  need=required(a);station=required(o);assert set(station)<=set(need)
  rec.update(need=need,stations_need=station);rows.append(rec);ids.update(need)
  print(rec['title'],len(station),len(need),min(need),max(need),proj)
  if rec['title']=="P'tite 5K":
   table=map_ids(station,data);assert set(table)==set(station)
   existing={i:files[f'{i}.tile']for i in station}
   for i,row in table.items():
    v=old[f'{i}.tile'];assert [v['字节起点'],v['字节长度']]==row
   y=interpolate(o,existing);assert np.isfinite(y).all()
   src=check_file(L.parent/'高程研究'/'增补测绘-01','参考采样.npz','ce8bff230dd6d8324814cffd35dd61f489c01ec96a03e666d904db790e6731bd')
   with np.load(src,allow_pickle=False)as ref:
    z=ref['qc1__utmb_2026_borealys_ptite-5k'];np.testing.assert_allclose(y,z,rtol=0,atol=1e-7)
   print('5K check',len(y),'max difference',np.max(abs(z-y)),'tiles',len(station))
 plan=plans(ids,ranges)
 print('missing index',plan,'required blocks',len(ids),'already local',sum(f'{i}.tile'in files for i in ids))
 print(store('加拿大区间计划551.json',dict(code=sha(N/'hrdem551.py'),entry=STAMP,source=URL,etag=ETAG,ranges=plan,rows=rows,requested=sorted(ids),existing=old,projection=proj)))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/new_ground_agent/range551.py

同文位置 后期/new_ground_agent/range551.py

原文 SHA-256 5579a8f4520ee8c82b05a2e600b1f41fc3ba32b60d2303607b450d6b26e3381e

~~~~~python
"""Anonymous, bounded NRCan public source COG ranges. Raw data only in approved RouteKit inbox."""
from hrdem551 import *
import requests,time,urllib.robotparser as rp
LOCK='9099e49ebf94c927d9f48452d03d7d76916843779c8c67db579a7678241ca702'
START='加拿大下载登记551.json';LOG='加拿大区间回执551.jsonl';PLAN='加拿大分块551.json'
def check_prior():
 x=load(check_file(N,'加拿大区间计划551.json',LOCK))
 assert x['code']==sha(N/'hrdem551.py')and x['source']==URL and x['etag']==ETAG
 assert URL=='https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-lidar/QC-600018-23_DIF_Grand_Mtl_2018-1m-dtm.tif'
 assert x['ranges']==[[188920,200423],[205384,215319],[541084,546835],[549316,554283]]
 t,files,old=prior();assert old==x['existing']
 return x,files
def names(lo,hi):return f'qc1_{lo}_{hi}.bin'
def receipt():
 f=N/LOG;assert f.resolve()==f
 if not f.exists():return {}
 u={}
 for s in f.read_bytes().splitlines():
  r=json.loads(s);lo,hi=r['lo'],r['hi']
  assert r['url']==URL and r['etag']==ETAG and r['status']==206 and r['length']==hi-lo+1
  assert r['file']==names(lo,hi) and r['file']not in u
  check_file(DEST,r['file'],r['sha']);u[r['file']]=r
 assert len({(r['size'],r['modified'])for r in u.values()})<=1
 return u
def entries():
 doc=load(N/START);assert doc['inbox']==DEST.name and doc['lock']==LOCK and doc['url']==URL
 assert DEST.resolve()==DEST and DEST.is_dir() and not DEST.is_junction()
 got=receipt();assert {f.name for f in DEST.iterdir()}==set(got)
 return got
def fetch_index():
 plan,files=check_prior()
 assert DEST.parent==T and DEST.resolve()==DEST and T.resolve()==T and not DEST.is_junction()
 if not (N/START).exists():
  assert not DEST.exists() and not (N/LOG).exists()
  DEST.mkdir(exist_ok=False)
  store(START,dict(inbox=DEST.name,lock=LOCK,url=URL,source=SHA,terms='https://open.canada.ca/en/open-government-licence-canada'))
 got=entries();total=sum(r['length']for r in got.values());last=time.monotonic()
 with requests.Session()as http:
  http.auth=lambda x:x;http.headers['Accept-Encoding']='identity'
  with http.get('https://canelevation-dem.s3.ca-central-1.amazonaws.com/robots.txt',stream=True,allow_redirects=False,timeout=(15,45))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   s=r.raw.read(512001,decode_content=True);assert len(s)<=512000
   bot=rp.RobotFileParser();bot.parse(s.decode('utf8').splitlines()if r.status_code==200 else[])
   assert bot.can_fetch('*',URL);delay=max(3.,bot.crawl_delay('*')or 0.)
   rate=bot.request_rate('*')
   if rate:delay=max(delay,rate.seconds/max(1,rate.requests))
  def fetch(lo,hi):
   nonlocal total,last
   fn=names(lo,hi)
   if fn in got:return
   assert 0<=lo<=hi and hi-lo<8_000_000 and total+hi-lo+1<950_000_000
   assert not [f for f in T.glob('terrain-*/'+fn)]
   dest=DEST/fn;assert not dest.exists() and dest.resolve()==dest and dest.parent==DEST and DEST.resolve()==DEST
   headers={'Range':f'bytes={lo}-{hi}','If-Match':ETAG}
   time.sleep(max(0.,last+delay-time.monotonic()));last=time.monotonic()
   with http.get(URL,headers=headers,stream=True,timeout=(20,120),allow_redirects=False)as res:
    assert res.status_code==206,(res.status_code,lo,hi)
    hd=res.headers;content=hd.get('Content-Range','')
    assert content.startswith(f'bytes {lo}-{hi}/') and hd.get('ETag')==ETAG
    size=int(content.split('/')[-1]);assert size>hi and hd.get('Content-Encoding','identity')=='identity'
    assert int(hd.get('Content-Length'))==hi-lo+1 and hd.get('Last-Modified')
    assert all(r['size']==size and r['modified']==hd['Last-Modified']for r in got.values())
    b=res.raw.read(hi-lo+2,decode_content=False);assert len(b)==hi-lo+1
   with dest.open('xb')as w:w.write(b)
   h=sha(dest);assert h==hashlib.sha256(b).hexdigest()
   rec=dict(url=URL,lo=lo,hi=hi,size=size,modified=hd['Last-Modified'],etag=ETAG,status=206,file=fn,sha=h,length=len(b))
   with (N/LOG).open('a',encoding='utf8')as w:w.write(json.dumps(rec)+'\n')
   got[fn]=rec;total+=len(b)
   print('received',len(got),total,flush=True)
  for lo,hi in plan['ranges']:fetch(lo,hi)
  table,parts=blockplan(plan,files);assert sum(r[1]for r in table.values())<300_000_000
  stamp=store(PLAN,dict(lock=LOCK,source=URL,etag=ETAG,table={str(i):v for i,v in table.items()},parts=parts))
  print('block plan',len(table),len(parts),sum(v['hi']-v['lo']+1 for v in parts),stamp,flush=True)
  for rec in parts:
   fetch(rec['lo'],rec['hi'])
   for i,body in payload(rec,table):assert native(body).shape==(512,512)
  assert len(entries())==len(parts)+4
  print('complete',total,sha(N/LOG))
def blockplan(plan,files):
 frags={k:v.read_bytes()for k,v in read_ranges(files).items()}
 for lo,hi in plan['ranges']:frags[lo,hi]=(DEST/names(lo,hi)).read_bytes()
 ids=plan['requested'];table=map_ids(ids,frags)
 assert set(table)==set(ids)and len(ids)==119
 parts=[];end=0
 for i in ids:
  a,n=table[i];assert n>0 and n<=2100000 and a>end
  end=a+n+3
  if f'{i}.tile'in files:
   r=plan['existing'][f'{i}.tile'];assert [a,n]==[r['字节起点'],r['字节长度']]
   continue
  lo=a-4;hi=end
  if parts and parts[-1]['hi']==lo-1 and hi-parts[-1]['lo']<8_000_000:
   q=parts[-1];q['hi']=hi;q['ids'].append(i)
  else:parts.append(dict(lo=lo,hi=hi,ids=[i]))
 assert sum(len(r['ids'])for r in parts)==109
 return table,parts
def payload(rec,table):
 f=DEST/names(rec['lo'],rec['hi']);assert f.resolve()==f
 b=f.read_bytes();assert len(b)==rec['hi']-rec['lo']+1
 pos=0
 for i in rec['ids']:
  a,n=table[i]
  assert pos==a-4-rec['lo'] and struct.unpack_from('<I',b,pos)[0]==n
  body=b[pos+4:pos+4+n];assert body[-4:]==b[pos+4+n:pos+8+n]
  pos+=8+n
  yield i,body
 assert pos==len(b)
if __name__=='__main__':fetch_index()
~~~~~

## 早期/采集接续-560/new_ground_agent/verify551.py

同文位置 后期/new_ground_agent/verify551.py

原文 SHA-256 031f65fd8e068b589ae159e4efda73061277e97177122fb6d2d62a19f0963750

~~~~~python
"""NRCan HRDEM local eligibility audit only. Does not run RouteKit or write source materials."""
from range551 import *
BLOCK='18cc39bccb8d1bcf5903e510bd5bcde203ab696bfc1f5137f442a315720d38a9'
NOTICE='Contains information licensed under the Open Government Licence – Canada.'
def recheck(q,blocks):
 values=np.zeros(len(q[0][0]));good=np.ones(len(values),bool);have=good.copy()
 for ids,y,x,w in q:
  for i in np.unique(ids):
   m=ids==i
   if i not in blocks:have[m]=False;continue
   vals=blocks[i][y[m],x[m]]
   good[m]&=np.isfinite(vals)&(vals!=-32767.)&(vals>-500.)&(vals<9000.)
   values[m]+=vals*w[m]
 return values,good&have,have
def main():
 plan,files=check_prior();t=catalog()[KEY]
 if (N/'加拿大区间辅回执551.jsonl').exists():
  from parallel551 import sides
  primary=receipt();side=sides()
  assert all(primary.get(k,v)==v for k,v in side.items())
  got=primary|side
  assert len({(q['size'],q['modified'])for q in got.values()})==1
  assert DEST.resolve()==DEST and {f.name for f in DEST.iterdir()}==set(got)
 else:got=entries()
 assert len(got)>=4
 table,parts=blockplan(plan,files)
 lock=load(check_file(N,PLAN,BLOCK));assert lock['parts']==parts and lock['table']=={str(k):v for k,v in table.items()}
 cache={};owner={};new=set()
 for i in plan['requested']:
  fn=f'{i}.tile'
  if fn in files:cache[i]=native(files[fn].read_bytes());owner[i]=fn
 for part in parts:
  fn=names(part['lo'],part['hi'])
  if fn not in got:continue
  for i,b in payload(part,table):
   assert i not in cache;cache[i]=native(b);owner[i]=fn;new.add(i)
 reports=[];draw=set()
 for r,q,full in get_lines():
  row,=[x for x in plan['rows']if x['sid']==r['sid']]
  assert all(row[k]==v for k,v in r.items())
  fullcoords,proj=pixels(t,full);primary,proj2=pixels(t,q)
  assert proj==proj2==plan['projection'] and row['need']==required(fullcoords) and row['stations_need']==required(primary)
  y,ok,read=recheck(primary,cache);v,total,valid=recheck(fullcoords,cache)
  assert np.array_equal(ok,total[r['vertices']:r['vertices']+len(q)])
  source={'qc1.tag','qc1.16k'}
  for i in row['need']:
   if i in owner:source.add(owner[i])
   for off,sz in [(3328,8),(448288,4)]:
    at=off+i*sz
    side={k:f.name for k,f in read_ranges(files).items()}
    for a,b in plan['ranges']:side[a,b]=names(a,b)
    name,=[s for (a,b),s in side.items() if a<=at and at+sz-1<=b]
    source.add(name)
  if r['title']=="P'tite 5K":
   src=check_file(L.parent/'高程研究'/'增补测绘-01','参考采样.npz','ce8bff230dd6d8324814cffd35dd61f489c01ec96a03e666d904db790e6731bd')
   with np.load(src,allow_pickle=False)as ref:np.testing.assert_array_equal(y,ref['qc1__utmb_2026_borealys_ptite-5k'])
  item=dict(r,resources=sorted(source),links=len(source),reuse=sum(k in files for k in source),required_tiles=len(row['need']),tiles_found=sum(k in cache for k in row['need']),station_valid=int(ok.sum()),unavailable=int((~read).sum()),nodata=int((read&~ok).sum()),all_valid=int(total.sum()),full_missing=int((~valid).sum()),full_nodata=int((valid&~total).sum()),eligible=bool(total.all()))
  if total.all():draw.update(source)
  reports.append(item)
  print(item['title'],item['eligible'],item['tiles_found'],item['required_tiles'],item['station_valid'],item['stations'],item['unavailable'],item['nodata'],item['all_valid'],item['all_points'],item['links'],item['reuse'])
 print('existing',len(files),'verified new',len(got),'bytes',sum(x['length']for x in got.values()),'blocks',len(cache),'new native',len(new))
 if any(r['title']=='Tremblante' and r['eligible'] for r in reports):
  tr,=[r for r in reports if r['title']=='Tremblante']
  proof=dict(old=LOCK,blocks=BLOCK,report=tr,method=sha(N/'verify551.py'),receipts={k:got[k]for k in tr['resources'] if k in got})
  print('Tremblante',store('加拿大Tremblante核验551.json',proof))
 if len(cache)==119 and len(receipt())==len(got):
  assert len(got)==36 and len(new)==109 and len(files)==14
  flags=dict(url=URL,product=KEY,epsg=3979,datum='CGVD2013',resolution_m=1,old=LOCK,blocks=BLOCK,notice=NOTICE,
             terms='https://open.canada.ca/en/open-government-licence-canada',stage=150,collect=False,reports=reports,
             receipts=sha(N/LOG),new_bytes=sum(x['length']for x in got.values()),active=sorted(draw),used_only_for_diagnosis=True,
             scripts={q:sha(N/q)for q in ('canada551.py','hrdem551.py','range551.py','parallel551.py','verify551.py')})
  print('check',store('加拿大核验551.json',flags))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/receipt555.py

同文位置 后期/receipt555.py

原文 SHA-256 c7af8bf2c9ce6d5d0098213b62d9052c1012b9fef83e04479098080df8fd4871

~~~~~python
"""Stage 154 only. All raw files remain at their original storage locations."""
from job555 import *
def main():
 sid='acf594d489c72834a60a-01'
 assert sha(JOB)==PIN and sha(H/'terrain_net_agent/卢森堡核验555.json')=='e1606ef16781e62a60dc7ba0f43ff5dfd59b2e034bcaedf79ee04e9eafd31a47'
 v,=load(JOB)['items'];assets={r['SHA256']:r for r in v['独立测绘']}
 def diff(n,key,expected):
  a,b=(index87(n,j)for j in [153,154]);ref={key(r):r for r in b}
  assert len(b)==len(ref)==len(a)+expected,(n,len(a),len(b))
  for r in a:assert ref.pop(key(r))==r
  return list(ref.values())
 row,=diff('路线分类',lambda x:x['版本ID'],1);src,=diff('路线来源',lambda x:x['版本ID'],1)
 assert row['版本ID']==sid==src['版本ID']and row['SHA256']==v['SHA256']==src['路线摘要']==sha(S.locate(row['目标路径']))
 assert src['来源编号']==v['来源编号'] and src['下载地址']==v['下载地址']and row['来源类型']=='公共步道'
 stock={x['路径']:x for x in diff('资源',lambda x:x['路径'],23)}
 gp=stock.pop(row['目标路径']);assert gp['类别']=='公共步道'and gp['SHA256']==v['SHA256']
 refs=diff('路线资源',lambda x:(x['版本ID'],x['资源路径']),22)
 raw={};dem={}
 for x in refs:
  k=x['资源路径'];q=stock.pop(k);h=sha(S.locate(k))
  assert h==x['资源摘要']==q['SHA256']and x['版本ID']==sid and x['路线摘要']==v['SHA256']
  if q['类别']=='独立测绘':
   claim=assets.pop(h)
   assert q['产品']==claim['产品'] and q['来源']==claim['来源'] and x['依据']==claim['关联依据']
   raw[claim['文件']]=dict(path=k,sha=h)
  else:
   assert q['类别']in ('JAXA','NASA')and 'aw_6_49.tif'in k
   dem[k]=q
 assert not assets and not stock and len(raw)==20 and len(dem)==2
 q,km=lib.points(S.locate(row['目标路径']));assert len(q)==301 and not exclusion68(q).any()
 for lab in ('JAXA','NASA'):
  rd=lib.Reader({k:x for k,x in dem.items()if x['类别']==lab},lab)
  from input224 import fetch224
  h=fetch224(q,rd);assert h.shape==(9,len(q))and np.isfinite(h).all() and not rd.gaps
 f='卢森堡关联555.json'
 report=dict(job=PIN,step=154,code=sha(H/'receipt555.py'),sid=sid,key=src['来源编号'],km=km,route=row['目标路径'],sha=v['SHA256'],raw=raw,dem=dem)
 if not(H/f).exists():write(f,report)
 assert load(H/f)==report
 print(km,len(raw),len(dem),sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/receipt556.py

同文位置 后期/receipt556.py

原文 SHA-256 ffceeb925879a7fceb3d74d0b36ae10f4513045c77e8317e2bee35718ab94274

~~~~~python
"""Account for every before/after index row. The official route file is unchanged."""
from job556 import *
def main():
 assert sha(JOB)=='b048baa9bed9ba28afeaca0bbc760a2120f7d7310f827a32883365d6f5547ef8' and sha(H/'new_ground_agent/加拿大既有5K关联551.json')==PIN
 for k in ['路线分类','路线来源','资源']:assert index87(k,152)==index87(k,153)
 ev,=load(H/'new_ground_agent/加拿大既有5K关联551.json')['evidence']
 before=index87('路线资源',152);after=index87('路线资源',153)
 def key(r):return (r['版本ID'],r['资源路径'])
 links={key(r):r for r in after};assert len(links)==len(after)==len(before)+14
 for r in before:assert links.pop(key(r))==r
 stock={r['路径']:r for r in index87('资源',153)}
 proof={x['资源路径']:x for x in ev['evidence']}
 assets={}
 for (v,path),r in links.items():
  assert v==ev['version'] and r['资源摘要']==stock[path]['SHA256']==sha(S.locate(path))
  assert r['依据']==proof.pop(path)['关联依据']
  assets[path]=r['资源摘要']
 assert not proof
 f=H/'加拿大关联556.json';write(f.name,dict(step=153,old=152,job=sha(JOB),source=PIN,added=len(links),assets=assets,code=sha(H/'receipt556.py')))
 print(len(links),sha(f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/short_bias_agent/external560/audit560.py

同文位置 后期/short_bias_agent/external560/audit560.py

原文 SHA-256 99b51f7da931533a343063f3ed5cd4a80a6ff4736150ec45174ad470340ad412

~~~~~python
"""Independent full census: geometric support, slope sums, WGS distances, and paired gates."""
from grade560 import *
import math,itertools
from statistics import median,fmean
from pyproj import Geod
GRADE='2c64540eefb027fa8a90e1b35ff811e10c1465d91059722ed014a2fdd0f680a1'
def ecef(p):
    lon,lat=np.radians(p.T);c=6371000*np.cos(lat)
    return np.stack((c*np.cos(lon),c*np.sin(lon),6371000*np.sin(lat)),axis=1)
def cell(p):
    return np.floor(p*np.array([8.6,11.1])).astype('i8')
def grid(p):
    return np.floor(ecef(p)/10000).astype('i8')
def no_cross(p,q):
    return set(map(tuple,np.unique(p,axis=0))).isdisjoint(map(tuple,np.unique(q,axis=0)))
def scan(d):
    spec,pts,skip=layout224()
    growth=load(H/'扩域入选340.json')['extra']
    assert len(pts)==1672 and len(growth)==135 and sorted(skip)==d['skip']
    with ExitStack()as stack:
        packs={k:stack.enter_context(np.load(H/k,allow_pickle=False))for k in {x['inputs']for x in growth}}
        for b in growth:pts.append(packs[b['inputs']]['p'+str(b['slot'])])
    allmeta=spec['rows']+growth
    family={(t,j):[x['group']for x in allmeta]for t in [] for j in []}
    for j,fold in enumerate(spec['splits'][:10]):
        base=[i for i in fold['train']if i not in skip]
        for seed in S141:
            for model,name in [('T',f'原位224Ts{seed}_{j}.json'),('R',f'级联274Rs{seed}_{j}.json'),('E',f'增域组341Es{seed}_{j}.json')]:
                f=load(H/name);idx=f['train']
                assert idx==(base+list(range(1672,1807)) if model=='E'else base)
                assert set(idx).isdisjoint(skip) and set(idx).isdisjoint(fold['test'])
    results={}
    remote=[]
    for tag,row in d['rows'].items():
        original,dense,q,km=geometry(row)
        cloud=np.vstack([original,dense,q]);remote.append(cloud)
        assert not exclusion68(cloud).any()
        assert not any(key(x['key'])in row['family_keys']or x.get('raw')==row['raw']for x in allmeta)
        for i,b in enumerate(allmeta):
            ident=key(b['key']+' '+b['group'])
            assert not any(v in ident for v in (['borealys']if tag=='CA'else['lumc','unescovdl','ministeredelaculture']))
        nearest=[]
        for group in [pts[:1672],pts[1672:]]:
            # Reverse source/query direction. Use both grids independently of the lookup in space558.
            collection=np.vstack(group)
            assert no_cross(grid(collection),grid(cloud))
            assert no_cross(cell(collection),cell(cloud))
            dist=float(cKDTree(ecef(collection)).query(ecef(cloud))[0].min())
            assert dist>5100
            nearest.append(dist)
        verified=d['allowed'][tag]
        assert verified['legal']==list(range(10))and not verified['blocked']
        assert abs(min(nearest)-verified['gap'])<1e-6 and abs(min(500000.,nearest[1])-verified['extra_gap'])<1e-6
        results[tag]=nearest
    assert no_cross(grid(remote[0]),grid(remote[1]))and no_cross(cell(remote[0]),cell(remote[1]))
    assert abs(cKDTree(ecef(remote[0])).query(ecef(remote[1]))[0].min()-d['between'])<1e-6
    return results
def slope(y):
    # Pair from total variation and net ascent, independent of clipping.
    t=math.fsum(map(abs,np.diff(y)));a=y[-1]-y[0]
    return np.array([(t+a)/2,(t-a)/2])
def axis_ref(g):
    p,dense,q,km=geometry(g)
    ell=Geod(ellps='WGS84')
    lon,lat=dense.T
    back=np.array([ell.inv(lon[i],lat[i],lon[i-1],lat[i-1])[2]for i in range(1,len(lat))])
    v=ecef(dense)
    sphere=12742000*np.arcsin(np.linalg.norm(np.diff(v,axis=0),axis=1)/12742000)
    a=np.r_[0.,np.cumsum(sphere)]
    b=np.r_[0.,np.cumsum(back)]
    assert abs(a[-1]-km*1000)<1.e-5
    along=np.interp(np.linspace(0,a[-1],len(q)),a,b)
    return np.diff(along),np.diff(along[::2])
def long3(y,dx):
    return math.fsum(math.sqrt(u*u+v*v)for u,v in zip(dx,np.diff(y),strict=True))/1000
def blocks(z,w):
    return np.array([slope(z[i:i+w+1])for i in range(0,len(z)-1,w)])
def main():
    assert sha(OUT/'grade560.json')==GRADE
    d,o=inputs();g=load(OUT/'grade560.json')
    assert g['script']==sha(OUT/'grade560.py') and g['truth']==TRUTH
    for k,h in g['files'].items():assert sha(OUT/k)==h
    gaps=scan(d);errors=defaultdict(float)
    def equal(actual,expected,kind):
        err=abs(float(actual)-float(expected));errors[kind]=max(errors[kind],err)
        assert math.isfinite(err)and err<1.e-7,(kind,err)
    met=rows('metrics560.csv');assert len(met)==1080
    idx={(z['key'],z['lab'],int(z['span']),z['model'],int(z['j']),int(z['seed'])):z for z in met}
    assert len(idx)==len(met)
    pair={};labels=rows('truth560.csv')
    with ExitStack()as stack:
        arcs={lab:stack.enter_context(np.load(OUT/(lab+'559.npz'),allow_pickle=False))for lab in LAB142}
        truth=stack.enter_context(np.load(OUT/'smooth560.npz',allow_pickle=False))
        for tag in IDS:
            public=o[tag]['announcement']
            if tag=='LU':assert all(v is None for v in public.values())
            else:assert public==dict(km=5.856,up=379.,down=377.)
            dx,d20=axis_ref(d['rows'][tag]);km=d['rows'][tag]['km']
            for span in [40,80,120]:
                z=truth[tag+'_'+str(span)];gold=slope(z);gd=long3(z,dx)
                ref,=[q for q in labels if q['key']==tag and int(q['span'])==span]
                for k,a in [('up',gold[0]),('down',gold[1]),('wgs2',dx.sum()/1000),('wgs3',gd)]:equal(ref[k],a,'reference')
                for lab,seed,j in itertools.product(LAB142,S141,range(10)):
                    b={}
                    for model in 'TRE':
                        row=idx[tag,lab,span,model,j,seed]
                        y=arcs[lab][f'{tag}_{model}_{j}_{seed}']
                        v=slope(y);dif=v-gold;err=float(max(abs(dif)));km3=long3(y,d20)
                        centered=y-z[::2]
                        fields=dict(up=v[0],down=v[1],du=dif[0],dd=dif[1],E=err,pct=err*200/gold.sum(),rate=err/km,
                                   profile=fmean(abs(centered-fmean(centered))),block=fmean(abs(blocks(y,25)-blocks(z,50)).max(1)))
                        for k,a in fields.items():equal(row[k],a,'metric')
                        for k,a in dict(wgs2=d20.sum()/1000,wgs3=km3,vs_ref3=km3-gd,vs_ref2=d20.sum()/1000-gd).items():equal(row[k],a,'distance')
                        for k,field,x in [('vs_pub_up','up',v[0]),('vs_pub_down','down',v[1]),('vs_pub2','km',dx.sum()/1000),('vs_pub3','km',km3)]:
                            if public[field]is None:assert row[k]==''
                            else:equal(row[k],x-public[field],'announcement')
                        b[model]=(err,abs(km3-gd))
                    pair[tag,lab,span,seed,j]=(b['E'][0]-b['R'][0],b['E'][1]-b['R'][1],gd)
    per=rows('paired560.csv');assert len(per)==len(pair)==360
    for r in per:
        x,y,_=pair[r['key'],r['lab'],int(r['span']),int(r['seed']),int(r['j'])]
        equal(r['delta'],x,'paired');equal(r['delta3_m'],y*1000,'paired')
    agg=rows('summary560.csv');assert len(agg)==144
    for r in agg:
        keep=[v for v in met if all(v[k]==r[k]for k in ['key','lab','model','span'])and r['seed']in [v['seed'],'all']]
        assert len(keep)==int(r['n'])and len(keep)in [10,30]
        for k in ['up','down','E','pct','rate','profile','wgs3','vs_ref2','vs_ref3']:
            equal(r[k],median(float(v[k])for v in keep),'summary')
    gates=rows('gate560.csv');assert len(gates)==72
    flags=defaultdict(list)
    for r in gates:
        tag=r['key'];lab=r['lab'];span=int(r['span'])
        xs,ys,gd=zip(*(pair[tag,lab,span,int(r['seed']),j]for j in range(10)))
        support=median(xs)<0 and sum(xs)<0 and sum(ys)<=0
        assert str(support)==r['support']and int(r['wins'])==sum(x<0 for x in xs)
        equal(r['median_m'],median(xs),'gate')
        equal(r['mean_m_km'],fmean(xs)/d['rows'][tag]['km'],'gate')
        equal(r['mean_abs_3d_pct'],fmean(ys)*100/gd[0],'gate')
        if span==80:flags[tag,lab].append(support)
    for lab in LAB142:
        assert all(g['gates'][lab]['per_line'][key]==all(flags[key,lab]) for key in IDS)
        assert g['gates'][lab]['consistent']==all(all(flags[k,lab])for k in IDS)
    info=dict(grade=GRADE,code=sha(OUT/'audit560.py'),space_nearest_m=gaps,max_abs_error=dict(errors),
             sealed_profiles=360,ground_rows=len(labels),rows=len(idx),paired=len(pair),summary=len(agg),gates=len(gates),
             decision=g['gates'])
    print(info);print(seal('audit560.json',info))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/short_bias_agent/external560/forward559.py

同文位置 后期/short_bias_agent/external560/forward559.py

原文 SHA-256 366b95cc7f412bd9b9fc14a810b3ca2bbd310575d3238354bce0c1365cd46e10

~~~~~python
"""Single-source CPU replay, IDs and seeds fixed. No ground samples or announced values."""
from space558 import *
from input224 import fetch224
from forward225 import prep225,predict224
from forward275 import prep275,E,LAB142,S141,totals66,tv224,T274
from forward342 import prep342
from geo58 import axes,measures
import pyproj
pyproj.network.set_network_enabled(False)
assert 'torch'not in sys.modules
LOCK='976354f7b77cfc1855fd5a3d0884aff32aff1488ba0a6e42e1d5e40cfcc562a5'
R545='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
E545='c554eadfb7c8d5998b2dc8eb477c3ce11885e2398966249daaa9c54f0734e6e3'
def space():
    assert sha(OUT/'space558.json')==LOCK
    d=load(OUT/'space558.json')
    assert d['design']==sha(OUT/'设计558.md')==DES and sha(OUT/'space558.py')==d['code']
    assert d['space']==sha(H/'空间冻结140.json')==SPACE140 and d['extra']==sha(H/'扩域入选340.json')==EXT
    for f,h in (d['sources']|d['receipts']).items():assert sha(H/f)==h,f
    assert d['common']==sorted(set.intersection(*(set(v['legal'])for v in d['allowed'].values())))
    return d
def register():
    d=space()
    assert T274=='f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2'
    assert list(LAB142)==['JAXA','NASA']and list(S141)==[4231,4321,4379]
    src=['forward225.py','forward275.py','forward342.py','engine63.py','input224.py','plain224.py','profile66.py','geo58.py','distance40.py','forward545.py']
    reg=dict(space=LOCK,design=DES,seeds=S141,weights=[T274,R545,E545],sources={k:sha(H/k)for k in src},
             script=sha(OUT/'forward559.py'),proj=pyproj.proj_version_str,
             eligible={k:v['legal']for k,v in d['allowed'].items()},methods=['T','R','E'],training=False)
    return d,seal('register559.json',reg)
def branch(lab):
    assert lab in LAB142
    d,hreg=register()
    t,s=prep225(T274);r,c=prep275(R545);e,b=prep342(E545)
    assert s==c==b and set(d['skip'])==set(load(H/'原位取样224.json')['missing'])
    prof={};metrics=[];nine={}
    for key,row in d['rows'].items():
        folds=d['allowed'][key]['legal']
        if not folds:continue
        _,dense,pts,km=geometry(row)
        axis=axes(dense,km);back_axis=axes(dense[::-1],km)
        p=pts[::2]
        src={k:v for k,v in row['dem'].items()if v['类别']==lab}
        assert src
        for k,val in src.items():file(k,val['SHA256'])
        read=lib.Reader(src,lab)
        z=fetch224(p,read)
        assert z is not None and z.shape==(9,len(p)) and np.isfinite(z).all()and not read.gaps and set(read.used)==set(src)
        assert np.array_equal(fetch224(p[::-1],read)[:,::-1],z) and not read.gaps
        nine[key]=hashlib.sha256(z.tobytes()).hexdigest()
        def infer(x,h,j,seed):
            first=predict224(x,h,km,t[j]['T',seed],'T')
            return dict(T=first,R=E.correction63(x,h,first,km,r[j][f'274Rs{seed}']),
                        E=E.correction63(x,h,first,km,e[j][f'341Es{seed}']))
        for j in folds:
            for seed in S141:
                front=infer(p,z,j,seed);back=infer(p[::-1],z[:,::-1],j,seed)
                for model,line in front.items():
                    rev=back[model];a1=totals66(line,km*1000);a2=totals66(rev,km*1000)
                    vals=measures(axis,line);bvals=measures(back_axis,rev)
                    err=float(max(abs(line-rev[::-1]).max(),abs(a1-a2[[1,0,2]]).max(),1000*abs(vals-bvals).max()))
                    assert np.isfinite(line).all()and err<1.e-5
                    assert np.array_equal(line[[0,-1]],z[0,[0,-1]])and tv224(line)<=tv224(z[0])+1.e-6
                    assert abs(a1[0]-a1[1]-line[-1]+line[0])<1.e-6 and abs(a1[2]-1000*vals[2])<1.e-6
                    assert vals[3]>=vals[1]-1.e-9 and vals[2]>=vals[0]-1.e-9
                    name=f'{key}_{model}_{j}_{seed}'
                    prof[name]=line
                    metrics.append(dict(key=key,source=lab,model=model,fold=j,seed=seed,name=name,
                        up=a1[0],down=a1[1],sphere2=vals[0],wgs2=vals[1],sphere3=vals[2],wgs3=vals[3],max_reverse_m=err))
    a=lab+'559.npz';b=lab+'559.csv'
    files={a:npz(a,prof),b:table(b,metrics)}
    rec=dict(reg=hreg,lab=lab,n=len(prof),files=files,inputs=nine,peak=max((x['max_reverse_m']for x in metrics),default=None))
    print(lab,len(prof),rec['peak'],seal(lab+'559.json',rec))
def join(left,right):
    d,hreg=register();joint={}
    for lab,pin in zip(LAB142,[left,right],strict=True):
        f=OUT/(lab+'559.json');assert sha(f)==pin
        a=load(f);assert a['lab']==lab and a['reg']==hreg
        for k,v in a['files'].items():assert sha(OUT/k)==v
        with np.load(OUT/(lab+'559.npz'),allow_pickle=False)as f:
            keys={f'{tag}_{m}_{j}_{s}'for tag,z in d['allowed'].items()for j in z['legal']for s in S141 for m in 'TRE'}
            assert set(f.files)==keys and len(keys)==a['n']
        joint[lab]=pin
    print('joint',seal('joint559.json',dict(reg=hreg,space=LOCK,parts=joint)))
if __name__=='__main__':
    if sys.argv[1]=='join':join(*sys.argv[2:])
    else:branch(sys.argv[1])
~~~~~

## 早期/采集接续-560/short_bias_agent/external560/grade560.py

同文位置 后期/short_bias_agent/external560/grade560.py

原文 SHA-256 d05c84ef07d2fa45db8705d5f11d7526af54162e4762cb5832fd4d6a04385c1a

~~~~~python
"""Post-seal metrics and paired checks. All seeds and all eligible folds are retained."""
from ground560 import *
TRUTH='b2f13e04763c5c64e1a917b505cc5ae8c57a0f4287bd3c28806443343cb4cfec'
def rows(name):
    with (OUT/name).open(encoding='utf-8-sig')as h:return list(csv.DictReader(h))
def inputs():
    d=locked()
    assert sha(OUT/'truth560.json')==TRUTH
    q=load(OUT/'truth560.json')
    assert q['joint']==JOINT and q['code']==sha(OUT/'ground560.py')
    for k,h in q['files'].items():assert sha(OUT/k)==h,k
    for k,h in q['sources'].items():assert sha(H/k)==h,k
    return d,q['origins']
def med(v):return float(np.median(v))
def avg(v):return float(np.mean(v))
def compare(v,sel,seed,ref,km):
    x=[v['E',j,seed]for j in sel];y=[v['R',j,seed]for j in sel]
    e=[a['E']-b['E']for a,b in zip(x,y,strict=True)]
    d=[(abs(a['vs_ref3'])-abs(b['vs_ref3']))/ref for a,b in zip(x,y,strict=True)]
    delta=med(e);rate=avg(e)/km;slope=avg(d)
    return dict(n=len(e),wins=sum(int(k<0)for k in e),median_m=delta,mean_m_km=rate,
                mean_abs_3d_pct=100*slope,mean_abs_3d_m=1000*slope*ref,
                support=bool(len(sel)>=2 and delta<0 and rate<0 and slope<=0))
def main():
    d,origins=inputs()
    values=[];summary=[];paired=[];detail=[]
    refdata={(k['key'],int(k['span'])):k for k in rows('truth560.csv')}
    with np.load(OUT/'smooth560.npz',allow_pickle=False)as truth:
        for lab in LAB142:
            log={k['name']:k for k in rows(lab+'559.csv')}
            with np.load(OUT/(lab+'559.npz'),allow_pickle=False)as z:
                assert set(log)==set(z.files)
                for tag,record in d['rows'].items():
                    folds=d['allowed'][tag]['legal']
                    if not folds:continue
                    p,dense,x,km=geometry(record)
                    axis=axes(dense,km)
                    pub=origins[tag]['announcement']
                    for span in [40,80,120]:
                        ref=truth[f'{tag}_{span}']
                        a=measures(axis,ref)
                        rule=refdata[tag,span]
                        assert rule['level']==lib.classify(km,ref)and abs(a[3]-float(rule['wgs3']))<1e-8
                        pool={}
                        for j in folds:
                            for seed in S141:
                                for model in 'TRE':
                                    name=f'{tag}_{model}_{j}_{seed}'
                                    y=z[name];vals=measures(axis,y);score=score87(y,ref,km)
                                    target=ref[::2];res=y-target
                                    assert len(y)==len(target)and abs(score['up']-float(log[name]['up']))<1e-7
                                    assert abs(score['down']-float(log[name]['down']))<1e-7
                                    assert abs(vals[3]-float(log[name]['wgs3']))<1e-9
                                    row=dict(key=tag,lab=lab,model=model,j=j,seed=seed,span=span,
                                              level=rule['level'],km=km,**score,
                                              profile=float(np.mean(abs(res-res.mean()))),wgs2=vals[1],wgs3=vals[3],
                                              vs_ref2=vals[1]-a[3],vs_ref3=vals[3]-a[3],
                                              vs_pub2=diff(vals[1],pub['km']),vs_pub3=diff(vals[3],pub['km']),
                                              vs_pub_up=diff(score['up'],pub['up']),vs_pub_down=diff(score['down'],pub['down']))
                                    values.append(row);pool[model,j,seed]=row
                        for model in 'TRE':
                            for seed in (*S141,0):
                                q=[x for (m,j,s),x in pool.items()if m==model and (not seed or s==seed)]
                                stat=dict(key=tag,lab=lab,model=model,span=span,level=rule['level'],seed=seed or 'all',n=len(q))
                                for field in ('up','down','du','dd','E','pct','rate','profile','block','wgs2','wgs3','vs_ref2','vs_ref3',
                                              'vs_pub2','vs_pub3','vs_pub_up','vs_pub_down'):
                                    stat[field]=med([x[field]for x in q])if q[0][field]is not None else None
                                stat['min_E']=min(x['E']for x in q);stat['max_E']=max(x['E']for x in q)
                                summary.append(stat)
                                if not seed and span==80:
                                    print(tag,lab,model,*(round(stat[k],5)for k in ['up','down','E','pct','wgs3','profile']),flush=True)
                        for seed in S141:
                            for j in folds:
                                e=pool['E',j,seed];r=pool['R',j,seed]
                                detail.append(dict(key=tag,lab=lab,span=span,seed=seed,j=j,
                                         delta=e['E']-r['E'],delta3_m=1000*(abs(e['vs_ref3'])-abs(r['vs_ref3']))))
                            for scope,sel in [('legal',folds),('common',d['common'])]:
                                if not sel:continue
                                result=compare(pool,sel,seed,a[3],km)
                                paired.append(dict(key=tag,lab=lab,span=span,seed=seed,scope=scope,**result))
                                if span==80 and scope=='legal':
                                    print(tag,lab,seed,result['wins'],*(round(result[k],5)for k in ['median_m','mean_m_km','mean_abs_3d_m']),result['support'])
    gates={}
    for lab in LAB142:
        bytag={}
        for tag in d['rows']:
            g=[q['support']for q in paired if q['span']==80 and q['key']==tag and q['lab']==lab and q['scope']=='legal']
            bytag[tag]=len(g)==3 and all(g)
        same=[q['support']for q in paired if q['span']==80 and q['lab']==lab and q['scope']=='common']
        gates[lab]=dict(per_line=bytag,consistent=all(bytag.values())and len(same)==6 and all(same)and len(d['common'])>=2)
    artifacts={k:table(k,out)for k,out in [('metrics560.csv',values),('summary560.csv',summary),('paired560.csv',detail),('gate560.csv',paired)]}
    result=dict(design=DES,truth=TRUTH,joint=JOINT,script=sha(OUT/'grade560.py'),measure=sha(H/'common87.py'),files=artifacts,
             gates=gates,primary='JAXA',reference=80,external_diagnostic=True,formal=False,rows=len(values))
    print('grade',seal('grade560.json',result),gates)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/short_bias_agent/external560/ground560.py

同文位置 后期/short_bias_agent/external560/ground560.py

原文 SHA-256 3bc84d850ca0c1263d1a6a743bc049babfa6a786f953d980f8f9f1fbd4877e1c

~~~~~python
"""Post-lock ground and official data only. Reuse ACT 555 and NRCan 551 in place."""
from forward559 import *
from common87 import direction,score87
JOINT='c334c20915b31eddf2dbc4a9c706e90b6be157f0a26053a9f344c3f158a1d4e9'
CA_REF='ce8bff230dd6d8324814cffd35dd61f489c01ec96a03e666d904db790e6731bd'
def locked():
    d=space()
    assert sha(OUT/'joint559.json')==JOINT
    q=load(OUT/'joint559.json')
    assert q['space']==LOCK and q['reg']==sha(OUT/'register559.json')and set(q['parts'])==set(LAB142)
    register=load(OUT/'register559.json')
    assert register['script']==sha(OUT/'forward559.py')and register['space']==LOCK
    for k,h in register['sources'].items():assert sha(H/k)==h
    for lab in LAB142:
        f=OUT/(lab+'559.json')
        assert sha(f)==q['parts'][lab]
        doc=load(f);assert doc['lab']==lab and doc['reg']==q['reg']
        for k,h in doc['files'].items():assert sha(OUT/k)==h
    return d
def ca551(row):
    n=H/'new_ground_agent'
    sys.path.insert(0,str(n))
    import verify551 as ca
    assert sha(n/'verify551.py')=='031f65fd8e068b589ae159e4efda73061277e97177122fb6d2d62a19f0963750'
    assert sha(n/'hrdem551.py')=='32fa16afd23568e6e6851ef9a614df44e8824f2cd805322e0083ed2d3f820b6e'
    meta,files=ca.check_prior();assert set(files)=={Path(k).name for k in row['ground']}
    record,=[z for z in meta['rows']if z['sid']==row['version']]
    src=ca.catalog()[ca.KEY]
    pts,dense,q,km=geometry(row)
    assert record['raw']==row['raw'] and record['vertices']==len(pts)
    station,op=ca.pixels(src,q);whole,op2=ca.pixels(src,np.vstack([pts,q,dense]))
    assert op==op2==meta['projection'] and ca.required(station)==record['stations_need']
    assert ca.required(whole)==record['need'] and len(record['need'])==10
    assert all(f'{k}.tile'in files for k in record['need'])
    # 551 compared these exact stations to the cached derived vector. Reuse without extracting a second set.
    assert row['key']=='utmb_2026_borealys_ptite-5k'
    archive=ca.check_file(ca.L.parent/'高程研究'/'增补测绘-01','参考采样.npz',CA_REF)
    with np.load(archive,allow_pickle=False)as a:y=a['qc1__'+row['key']]
    assert y.shape==(len(q),) and np.isfinite(y).all() and ((y>-500)&(y<9000)).all()
    return y,dict(source=ca.URL,title=ca.KEY,credit=ca.NOTICE,terms='https://open.canada.ca/en/open-government-licence-canada',
            blocks=10,historical_derived=True,sample=CA_REF,project=op,plan=ca.LOCK,prior=sha(n/'加拿大5K原位复核551.md'),
            max_gap=float(np.diff(lib.single.dist(pts)).max()))
def lu555(row):
    n=H/'terrain_net_agent'
    sys.path.insert(0,str(n))
    import lu555_audit as lu,lu555_grid as grid
    fn=n/'卢森堡核验555.json'
    assert sha(fn)=='e1606ef16781e62a60dc7ba0f43ff5dfd59b2e034bcaedf79ee04e9eafd31a47'
    receipt=load(fn)
    for name,k in [('lu555_audit.py','script'),('lu555_grid.py','grid'),('卢森堡区间555_body.json','body'),('卢森堡区间555_index.json','index'),('卢森堡地面555.jsonl','journal')]:
        assert receipt[k]==sha(n/name)
    # The original collection preflight required stage 152. Use the sealed 154 route instead.
    # Only read the native ranges previously verified in that preflight.
    body=load(n/'卢森堡区间555_body.json')
    assert body['route']==receipt['route']==row['raw'] and body['etag']==receipt['etag']
    assert body['script']==receipt['grid'] and receipt['ground']['license']=='cc-zero'
    saved={(v['lo'],v['hi']):v for v in grid.journal()if 'error'not in v}
    assert {v['sha']for v in saved.values()}==set(row['ground'].values()) and len(saved)==20
    assert all(x['etag']==body['etag'] for x in saved.values())
    grid.parse_head(grid.item(saved[0,65535]))
    pts,dense,q,km=geometry(row)
    both=np.vstack([pts,q]);px,py=grid.pixel(both)
    assert len(pts)==receipt['vertices'] and len(both)==body['points'] and abs(body['km']-km)<1e-8
    needed=grid.ids(px,py)
    assert needed==body['native'] and len(needed)==47
    records,chunks=grid.tiles(needed,[tuple(v)for v in body['index']],saved)
    assert {str(k):v for k,v in records.items()}==body['records'] and json.loads(json.dumps(chunks))==body['chunks']
    decoded=lu.native(records,chunks,saved)
    out,usage=lu.sample(px,py,decoded)
    assert {str(k):v for k,v in usage.items()}==receipt['usage']
    assert abs(out.min()-receipt['min_m'])<1e-6 and abs(out.max()-receipt['max_m'])<1e-6
    return out[len(pts):],dict(source=receipt['ground']['source'],credit='ACT Luxembourg MNT LiDAR 2024 CC0',
                blocks=len(needed),historical_derived=False,prior=sha(fn),max_gap=float(np.diff(lib.single.dist(pts)).max()))
def declarations(row):
    entries=[]
    for x in index87('公布数据',row['stage']):
        if x['版本ID']!=row['version']:continue
        assert x['路线摘要']==row['raw']and x['来源']
        entries.append(dict(key=row['key'],metric=x['字段'],value=x['原值'],unit=x['单位'],url=x['来源'],kind=x['记录类型']))
    result={}
    for k,fields in [('km',['公布公里','官方公里']),('up',['官方累计爬升米','公布升','up']),('down',['官方累计下降米','公布降','down'])]:
        selection=[x for x in entries if x['metric']in fields]
        assert all(x['unit']==('km'if k=='km'else'm')for x in selection)
        value={float(x['value'])for x in selection}
        assert len(value)<=1
        result[k]=next(iter(value),None)
    return entries,result
def diff(x,y):
    return float(x-y)if y is not None else None
def main():
    d=locked()
    assets={};profiles={};refs=[];pub=[];src={}
    for tag in ['CA','LU']:
        row=d['rows'][tag]
        if not d['allowed'][tag]['legal']:continue
        for k,h in (row['ground']|row['pub']).items():file(k,h)
        z,source=(ca551 if tag=='CA'else lu555)(row)
        _,dense,q,km=geometry(row)
        assert z.shape==(len(q),)and np.isfinite(z).all()
        a=axes(dense,km)
        notes,off=declarations(row);pub.extend(notes)
        src[tag]=dict(**source,version=row['version'],announcement=off)
        for span in [40,80,120]:
            y=lib.ref(z,span);np.testing.assert_allclose(y,lib.ref(z[::-1],span)[::-1],atol=1e-8,rtol=0)
            up,down=direction(y)
            assert abs(up-down-y[-1]+y[0])<1e-6
            dist=measures(a,y);profiles[tag+'_'+str(span)]=y
            entry=dict(key=tag,span=span,level=lib.classify(km,y),up=up,down=down,net=up-down,wgs2=dist[1],wgs3=dist[3],
                       pub_up=off['up'],pub_down=off['down'],pub_km=off['km'],du=diff(up,off['up']),dd=diff(down,off['down']),
                       d2=diff(dist[1],off['km']),d3=diff(dist[3],off['km']))
            refs.append(entry)
            print(tag,span,entry['level'],round(up,2),round(down,2),round(dist[1],4),round(dist[3],4),flush=True)
    for k,vals in [('truth560.csv',refs),('announced560.csv',pub)]:assets[k]=table(k,vals)
    assets['smooth560.npz']=npz('smooth560.npz',profiles)
    sources=[*(f'terrain_net_agent/{k}'for k in ['lu555_audit.py','lu555_grid.py','lu555_range.py','lu555.py']),
        *(f'new_ground_agent/{k}'for k in ['verify551.py','range551.py','hrdem551.py','canada551.py','load52.py'])]
    print('ground',seal('truth560.json',dict(joint=JOINT,code=sha(OUT/'ground560.py'),files=assets,origins=src,
                        sources={k:sha(H/k)for k in sources})))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/short_bias_agent/external560/space558.py

同文位置 后期/short_bias_agent/external560/space558.py

原文 SHA-256 989968a662c7da0411ed18fb696c4fe13dc4c68d00ffe1e239a8eb521502551a

~~~~~python
"""Read only frozen receipts, development geometry, metadata. No labels or public values."""
import sys,json,hashlib,unicodedata,csv,io
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from lxml import etree
import numpy as np
OUT=Path(__file__).resolve().parent
P=OUT.parent.parent
assert OUT.resolve()==OUT and OUT.parent.name=='short_bias_agent' and P.name=='terrain40'
sys.path.insert(0,str(P))
from input224 import layout224,lib,S,H,load,sha,index87,SPACE140,exclusion68
from windows68 import cart,code68,cKDTree
assert P==H and __debug__ and 'torch'not in sys.modules
DES='b3409a4daf05bdc5db79bfe6ff09ae4498679b2c332816ce0577b4e2868d28d4'
EXT='1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'
PIN={'卢森堡关联555.json':'e349f1b5ab8e4dc0728e01200f12e02a3dfde18bb9c332a2519874f4e459c183',
     '加拿大关联556.json':'15b5b7df6a4f24aeb81e5f9bbe16fecf9557f9dce5b624c73914a084d105a51c'}
DOC='new_ground_agent/加拿大既有5K关联551.json'
IDS={'LU':'acf594d489c72834a60a-01','CA':'c10f2b182c9121fe7d93-01'}
STAGE={'LU':154,'CA':153}
def stable(name,b):
    f=OUT/name
    assert f.resolve()==f and f.parent==OUT
    if f.exists():assert f.read_bytes()==b,name
    else:
        with f.open('xb')as h:h.write(b)
    return sha(f)
def seal(name,d):
    return stable(name,json.dumps(d,indent=1,ensure_ascii=False,allow_nan=False).encode('utf8'))
def table(name,rows):
    a=io.StringIO(newline='')
    if rows:
        w=csv.DictWriter(a,list(rows[0]));w.writeheader();w.writerows(rows)
    return stable(name,a.getvalue().encode('utf-8-sig'))
def npz(name,d):
    f=OUT/name
    assert f.resolve()==f and f.parent==OUT
    if not f.exists():
        with f.open('xb')as h:np.savez_compressed(h,**d)
    with np.load(f,allow_pickle=False)as z:
        assert set(d)==set(z.files) and all(np.array_equal(v,z[k])for k,v in d.items())
    return sha(f)
def file(k,h):
    f=S.locate(k);assert f.resolve()==f and sha(f)==h,k
    return f
def geometry(row):
    f=file(row['path'],row['raw'])
    g=etree.parse(str(f),etree.XMLParser(no_network=True,resolve_entities=False))
    pts=np.array([(float(e.get('lon')),float(e.get('lat')))for e in g.iter()if etree.QName(e).localname=='trkpt'])
    dense,=lib.single.segments(f)
    q,km=lib.points(f)
    assert q.shape==(row['n'],2)and 2<=km<10 and not exclusion68(np.vstack([pts,dense,q])).any()
    assert np.max(cKDTree(dense).query(pts)[0])<1.e-8 and len(pts)>1
    assert len(q)%2==1 and np.isfinite(dense).all() and np.isfinite(q).all()
    if 'km'in row:assert abs(km-row['km'])<1.e-8
    return pts,dense,q,float(km)
def key(s):
    return ''.join(t for t in unicodedata.normalize('NFKD',s).lower()if t.isalnum())
def get_sources():
    assert sha(OUT/'设计558.md')==DES
    for name,h in PIN.items():assert sha(H/name)==h
    lu,ca=(load(H/f)for f in PIN)
    assert sha(H/'receipt555.py')==lu['code'] and sha(H/'receipt556.py')==ca['code']
    assert sha(H/DOC)==ca['source'] and ca['added']==14
    ev,=load(H/DOC)['evidence']
    assert ev['version']==IDS['CA'] and lu['sid']==IDS['LU'] and lu['step']==154 and ca['step']==153
    out={}
    for tag,sid in IDS.items():
        stage=STAGE[tag]
        rr={x['版本ID']:x for x in index87('路线分类',stage)}
        r=rr[sid]
        names={x['版本ID']:x for x in index87('路线来源',stage)}
        rec=names[sid]
        h=r['SHA256'];gid=rec['来源编号'];path=r['目标路径']
        assert h==rec['路线摘要']==(lu['sha'] if tag=='LU'else ev['raw'])
        assert gid==(lu['key']if tag=='LU'else ev['key'])
        if tag=='LU':assert path==lu['route']
        stock={x['路径']:x for x in index87('资源',stage)}
        links=[x for x in index87('路线资源',stage)if x['版本ID']==sid]
        dem={};ground={};pub={}
        for x in links:
            k=x['资源路径'];asset=stock[k];kind=asset['类别']
            assert x['路线摘要']==h and x['资源摘要']==asset['SHA256']
            file(k,x['资源摘要'])
            if kind in ['JAXA','NASA']:dem[k]=asset
            elif kind=='独立测绘':ground[k]=asset['SHA256']
            else:pub[k]=asset['SHA256']
        assert set(x['类别']for x in dem.values())=={'JAXA','NASA'} and len(dem)==2
        if tag=='LU':
            assert dem==lu['dem'] and ground=={v['path']:v['sha']for v in lu['raw'].values()} and len(ground)==20
        else:assert ground==ca['assets'] and len(ground)==len(ev['evidence'])==14
        agencies={key(names[k]['来源编号'])for k,u in rr.items()if k in names and
              (u['赛事或发布机构']==r['赛事或发布机构']or u['SHA256']==h or u['路线ID']==r['路线ID'])}
        row=dict(version=sid,stage=stage,key=gid,path=path,raw=h,sport=r['运动类型'],source=r['来源类型'],
            agency=r['赛事或发布机构'],title=r['组别或线路'],n=301 if tag=='LU'else ev['stations'],
            family_keys=sorted(agencies),dem=dem,ground=ground,pub=pub)
        pts,dense,q,km=geometry(row)
        row.update(km=km,original=len(pts),dense=len(dense))
        out[tag]=row
    return out
def spatial(rows):
    assert sha(H/'扩域入选340.json')==EXT
    a=load(H/'扩域入选340.json');assert a['gate']and len(a['extra'])==135
    spec,pt,skip=layout224()
    old=list(spec['rows'])
    assert len(old)==len(pt)==1672 and len(skip)==13
    with ExitStack()as pool:
        pack={}
        for name in {r['inputs']for r in a['extra']}:
            assert sha(H/name)==(a['prior']|a['files'])[name]
            pack[name]=pool.enter_context(np.load(H/name,allow_pickle=False))
        for rec in a['extra']:
            assert rec['idx']==len(pt)
            loc=pack[rec['inputs']]['p'+str(rec['slot'])]
            assert len(loc)*2-1==rec['n']and np.isfinite(loc).all()
            old.append(rec);pt.append(loc)
    assert len(old)==len(pt)==1807
    cloud={tag:np.vstack(geometry(row)[:3])for tag,row in rows.items()}
    xv={k:cart(p) for k,p in cloud.items()}
    tree={k:cKDTree(x) for k,x in xv.items()}
    mesh={k:set(code68(x))for k,x in xv.items()};ll={k:set(lib.cells16(p))for k,p in cloud.items()}
    between=float(tree['CA'].query(xv['LU'])[0].min())
    assert between>5100 and mesh['CA'].isdisjoint(mesh['LU']) and ll['CA'].isdisjoint(ll['LU'])
    out={}
    prefix={'LU':('lumc','unescovdl','ministeredelaculture'),'CA':('borealys',)}
    for tag,row in rows.items():
        blocked=[];gap=[];tokens=prefix[tag]
        for i,(r,points)in enumerate(zip(old,pt,strict=True)):
            xyz=cart(points)
            dist=float(tree[tag].query(xyz,distance_upper_bound=500000.)[0].min())
            gap.append(min(dist,500000.))
            reasons=[]
            if dist<=5100:reasons.append('gap')
            if not mesh[tag].isdisjoint(code68(xyz)):reasons.append('ecef')
            if not ll[tag].isdisjoint(lib.cells16(points)):reasons.append('cells')
            if key(r['key']) in row['family_keys']or any(t in key(r['key']+' '+r['group'])for t in tokens)or r.get('raw')==row['raw']:reasons.append('family')
            if reasons:blocked.append(dict(i=i,key=r['key'],group=r['group'],reason=reasons,gap=gap[-1]))
        families={x['group']for x in blocked}
        legal=[];details=[]
        for j,split in enumerate(spec['splits'][:10]):
            tr=[i for i in split['train']if i not in skip]
            assert split['area']=='full' and split['minimum_m']>5100
            assert not {old[i]['group']for i in tr}&{old[i]['group']for i in split['test']}
            ids=tr+list(range(1672,1807));assert set(ids).isdisjoint(skip)
            hit=sorted(families&{old[i]['group']for i in ids})
            if not hit:legal.append(j)
            details.append(dict(j=j,train=len(tr),extra=135,conflict=hit,min_gap=min(gap[i]for i in ids)))
        out[tag]=dict(legal=legal,gap=min(gap),extra_gap=min(gap[1672:]),blocked=blocked,
                      groups=sorted(families),folds=details)
        print(tag,row['km'],len(blocked),len(families),legal,min(gap),min(gap[1672:]),flush=True)
    assert set(out['LU']['groups']).isdisjoint(out['CA']['groups'])
    common=sorted(set(out['LU']['legal'])&set(out['CA']['legal']))
    return dict(rows=rows,allowed=out,common=common,between=between,gap_cap=500000,skip=sorted(skip))
def main():
    rows=get_sources()
    result=spatial(rows)
    code=['space544.py','input224.py','common87.py','space140.py','windows68.py','space65.py','receipt555.py','receipt556.py',DOC]
    result.update(design=DES,receipts=PIN,code=sha(OUT/'space558.py'),sources={f:sha(H/f)for f in code},
                  space=SPACE140,extra=EXT)
    print('space',seal('space558.json',result),result['common'])
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-560/terrain_net_agent/lu555.py

同文位置 后期/terrain_net_agent/lu555.py

原文 SHA-256 168766fc7ff485054973b8fb3aaac66681ec1abf2717f7ee7bbd9b4ac41adc28

~~~~~python
"""Readonly published catalogues. Store exact public responses only in the dedicated 555 intake."""
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlsplit
from hashlib import sha256
import json
import sys
import time
import requests
import numpy as np
from lxml import etree
from inventory_es import BATCH,LIB,INDEX,PIN,rows,sha,HERE

BASE=LIB/"待导入/采集任务"
DEST=BASE/"terrain-20261227-555"
GPX="2018-unesco-vdl-sentier.gpx"
GROUND="MNT_Lidar2024.tif"
CAT=BASE/"terrain-20261226-193"
URL="https://download.data.public.lu/"
LIMIT=500_000_000


def source(n,dataset,resource,agency,file,size,expected):
    p=CAT/f"liste{n}.json"
    assert sha(p)==expected
    obj,=[r for r in json.loads(p.read_bytes())["data"] if r["slug"]==dataset]
    assert obj["license"]=="cc-zero" and obj["organization"]["name"]==agency
    a,=[x for x in obj["resources"] if x["id"]==resource]
    u=a["url"]
    assert a["filesize"]==size and u.startswith(URL+"resources/") and u.endswith("/"+file)
    assert not urlsplit(u).query and not urlsplit(u).username
    return dict(file=file,source=u,portal=obj["page"],id=resource,license=obj["license"],agency=agency,size=size,catalog=expected)


def verify():
    assert __debug__ and DEST.parent==BASE and BASE.resolve()==BASE and DEST.resolve()==DEST
    assert HERE.name=="terrain_net_agent" and HERE.resolve()==HERE
    assert sha(LIB/"数据/SHA256SUMS.txt")==BATCH
    assert json.loads((LIB/"文档/采集规范/当前版本.json").read_bytes())["spec"]=="1.0.1"
    assert not any(p.is_symlink() or p.is_junction() for p in [BASE,DEST,HERE])
    assert not any(k.is_relative_to(DEST) for k in [HERE,CAT])
    assert sorted(p.name for p in INDEX.iterdir() if p.name.isdigit())[-1]=="000152"
    g=source(5,"unesco-walking-trail-luxembourg-old-town-and-fortifications",
             "<id>","Ministère de la Culture",GPX,137668,
             "b837d9785163eea9b510aa38d05e3fe97a97134ed45d1492604ce9c7cd2a0052")
    d=source(0,"lidar-2024-releve-3d-du-territoire-luxembourgeois",
             "<id>","Administration du cadastre et de la topographie",GROUND,40131787860,
             "84e77176b9eb9810e6dbd2a8fc5096434216bdac3e1aa653bd000e0fbf141956")
    existing=set()
    route,_,assets=PIN
    for r in rows(route):
        assert r.get("下载地址")!=g["source"]
        existing.add(r["路线摘要"])
    for r in rows(assets):
        assert d["source"] not in str(r.get("来源",""))
        existing.add(r["SHA256"])
    return g,d,existing


def record(name,data):
    name=HERE/name
    assert name.resolve()==name and name.parent==HERE and name.suffix==".jsonl"
    with name.open("a",encoding="utf8") as f:
        f.write(json.dumps(data,ensure_ascii=False)+"\n")


def save_blob(name,b):
    assert DEST.is_dir() and DEST.resolve()==DEST
    files=list(DEST.iterdir())
    assert all(x.is_file() and x.resolve()==x for x in files)
    assert sum(p.stat().st_size for p in files)+len(b)<=LIMIT
    path=DEST/name
    assert path.resolve()==path and path.parent==DEST and not path.exists()
    with path.open("xb") as out:
        out.write(b)
    digest=sha(path)
    assert digest==sha256(b).hexdigest()
    return digest


def client(s,docs):
    s.auth=lambda r:r
    with s.get(URL+"robots.txt",allow_redirects=False,timeout=(15,30)) as r:
        print("rules",r.status_code,flush=True)
        assert r.status_code in [200,404] and (r.status_code==404 or b"<html" not in r.content.lower())
        rules=robotparser.RobotFileParser()
        rules.parse(r.content.decode("utf8","replace").splitlines() if r.status_code==200 else [])
    assert all(rules.can_fetch("*",a["source"]) and rules.can_fetch("terrain-data-research",a["source"]) for a in docs)
    return max(3.,rules.crawl_delay("*") or 0,rules.crawl_delay("terrain-data-research") or 0)


def parse(b):
    assert b"<!DOCTYPE" not in b.upper() and b"<!ENTITY" not in b.upper()
    t=etree.fromstring(b,etree.XMLParser(no_network=True,resolve_entities=False))
    assert etree.QName(t).localname=="gpx"
    pieces=t.findall(".//{*}trkseg")
    segments=[]
    for seg in pieces:
        xy=np.array([(float(v.get("lon")),float(v.get("lat"))) for v in seg.findall("{*}trkpt")])
        assert len(xy)>1 and np.isfinite(xy).all() and ((xy>[5.6,49.4])&(xy<[6.6,50.2])).all()
        lon,lat=np.radians(xy.T)
        edge=12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2))
        segments.append((xy,edge))
    report=dict(segments=len(pieces),points=sum(len(p) for p,d in segments),routes=len(t.findall(".//{*}rte")),
                km=sum(float(d.sum()) for p,d in segments)/1000,maxgap=max((float(d.max()) for p,d in segments),default=None))
    report["eligible"]=bool(len(segments)==1 and 2<=report["km"]<10 and report["maxgap"]<=500.)
    return report,segments


def acquire():
    g,d,existing=verify()
    assert not DEST.exists()
    assert not any(BASE.rglob(GPX)) and not any(BASE.rglob("*MNT_Lidar2024*"))
    report=dict(source=g,ground=d,batch=BATCH,script=sha(Path(__file__).resolve()),phase="robots")
    try:
        with requests.Session() as s:
            time.sleep(client(s,[g,d]))
            report["phase"]="GPX"
            with s.get(g["source"],allow_redirects=False,stream=True,timeout=(15,50)) as r:
                report.update(status=r.status_code,mime=r.headers.get("Content-Type"))
                print("GPX",r.status_code,report["mime"],flush=True)
                if r.is_redirect:
                    h=urlsplit(r.headers["Location"])
                    report["redirect_host"]=h.hostname
                assert r.status_code==200
                b=r.raw.read(g["size"]+1,decode_content=True)
                assert len(b)==g["size"]
            report["phase"]="validate"
            assert sha256(b).hexdigest() not in existing
            info,_=parse(b)
            report.update(info)
            assert info["segments"]>=1
            DEST.mkdir(exist_ok=False)
            report["gpx_sha256"]=save_blob(GPX,b)
            report["phase"]="saved"
            print(info,report["gpx_sha256"],flush=True)
    except Exception as exc:
        report["error"]=type(exc).__name__
        print(report["phase"],report["error"],flush=True)
        raise SystemExit(3)
    finally:
        record("卢森堡原件555.jsonl",report)


if __name__=="__main__":
    if sys.argv[1:]==["--check"]:
        a,b,stock=verify()
        print(a["id"],b["id"],len(stock),DEST.exists())
    elif sys.argv[1:]==["--official-gpx"]:
        acquire()
~~~~~

## 早期/采集接续-560/terrain_net_agent/lu555_audit.py

同文位置 后期/terrain_net_agent/lu555_audit.py

原文 SHA-256 770caca4fb53d9d65c8d488a97cde71a485773a2bb838e0b4a8138d71f4c34c1

~~~~~python
"""Independent TIFF LZW and libtiff comparison for the ACT 2024 native ground layer."""
from lu555_grid import (prep,tiles,journal,sha,item,HERE,DEST,GPXSHA,writeplan,check,stations,pixel)
from pathlib import Path
from struct import pack,unpack_from
from PIL import Image,features
import json
import io
import sys
import numpy as np


def uncompress(data):
    # Independent MSB-first TIFF LZW, early-width change (TIFF 6.0).
    written=bytearray()
    table=[bytes([i]) for i in range(256)]+[b"",b""]
    previous=None
    width=9
    bit=0
    while bit+width<=len(data)*8:
        i=bit//8
        count=bit%8+width
        raw=data[i:i+(count+7)//8]
        code=(int.from_bytes(raw,"big")>>(len(raw)*8-count))&((1<<width)-1)
        bit+=width
        if code==256:
            del table[258:]
            width=9
            previous=None
            continue
        if code==257:
            assert len(written)==128*128*8 and len(data)*8-bit<8
            return bytes(written)
        assert code<=len(table)
        value=table[code] if code<len(table) else previous+previous[:1]
        if previous is not None and len(table)<4096:
            table.append(previous+value[:1])
            if len(table)==(1<<width)-1 and width<12:
                width+=1
        previous=value
        written.extend(value)
        assert len(written)<=128*128*8
    raise ValueError("Missing LZW end marker")


def libtiff(data):
    # As in decode247, keep the strip bytes intact. Predictor 1 permits byte reinterpretation.
    assert features.check("libtiff")
    tags=[(256,4,1024),(257,4,128),(258,3,8),(259,3,5),(262,3,1),(273,4,0),
          (277,3,1),(278,4,128),(279,4,len(data)),(284,3,1),(317,3,1),(339,3,1)]
    size=8+2+12*len(tags)+4
    b=b"II*\0"+pack("<IH",8,len(tags))
    for k,t,n in tags:
        b+=pack("<HHII",k,t,1,n if k!=273 else size)
    b+=pack("<I",0)
    assert len(b)==size
    with Image.open(io.BytesIO(b+data)) as f:
        assert f.mode=="L" and f.size==(1024,128)
        return f.tobytes()


def native(records,chunks,saved,partial=False):
    decoded={}
    sizes={}
    for a,b,ids in chunks:
        if partial and (a,b) not in saved:
            continue
        raw=item(saved[a,b])
        next_at=a
        for tile in ids:
            lo,end=records[tile]
            assert lo==next_at+4 and end+3<=b
            assert unpack_from("<I",raw,lo-a-4)[0]==end-lo
            assert raw[end-a:end-a+4]==raw[end-a-4:end-a]
            block=raw[lo-a:end-a]
            by_libtiff=libtiff(block)
            own=uncompress(block)
            assert own==by_libtiff
            z=np.frombuffer(own,dtype="<f8").reshape(128,128)
            assert tile not in decoded
            decoded[tile]=z
            sizes[tile]=end-lo
            next_at=end+4
        assert next_at==b+1
    print("both decoders agree",len(decoded),sum(sizes.values()),flush=True)
    return decoded


def sample(px,py,decoded):
    ix,iy=np.floor(px).astype(int),np.floor(py).astype(int)
    used={}
    out=np.zeros(len(px))
    lo=np.full(len(px),np.inf)
    hi=np.full(len(px),-np.inf)
    for i,j in [(0,0),(0,1),(1,0),(1,1)]:
        x=ix+i
        y=iy+j
        blocks=y//128*896+x//128
        z=np.full(len(px),np.nan)
        for k in np.unique(blocks):
            mask=blocks==k
            z[mask]=decoded[int(k)][y[mask]%128,x[mask]%128]
            used[int(k)]=used.get(int(k),0)+int(mask.sum())
        assert np.isfinite(z).all() and (z!=-9999).all() and ((z>0)&(z<650)).all()
        out+=z*(1.-abs(px-x))*(1.-abs(py-y))
        lo=np.minimum(lo,z)
        hi=np.maximum(hi,z)
    assert np.all((out>=lo-1e-8)&(out<=hi+1e-8))
    assert set(used)==decoded.keys() and sum(used.values())==4*len(px)
    return out,used


def main():
    d,etag,tags,px,py,km,needed,parts,saved=prep()
    records,chunks=tiles(needed,parts,saved)
    partial=sys.argv[1:]==["--partial"]
    decoded=native(records,chunks,saved,partial)
    if partial:
        return
    assert len(needed)==47 and len(chunks)==17 and len(saved)==20
    assert sorted(saved)==sorted([(0,65535)]+parts+[(a,b) for a,b,_ in chunks])
    assert {r["path"] for r in saved.values()}|{"2018-unesco-vdl-sentier.gpx"}=={f.name for f in DEST.iterdir()}
    output,used=sample(px,py,decoded)
    _,(xy,edges)=check()
    backwards,_=stations(xy[::-1],edges[::-1])
    rev,unused=sample(*pixel(backwards),decoded)
    err=max(abs(rev[:len(xy)][::-1]-output[:len(xy)]).max(),
            abs(rev[len(xy):][::-1]-output[len(xy):]).max())
    assert err<1e-6
    totals=sum(f.stat().st_size for f in DEST.iterdir())
    assert totals==137668+65536+107544+1887604
    meta=dict(ground=d,route=GPXSHA,etag=etag,journal=sha(HERE/"卢森堡地面555.jsonl"),
              input=sha(HERE/"卢森堡原件555.jsonl"),script=sha(Path(__file__).resolve()),
              grid=sha(HERE/"lu555_grid.py"),index=sha(HERE/"卢森堡区间555_index.json"),
              body=sha(HERE/"卢森堡区间555_body.json"),bytes=totals,
              type="BigTIFF LE LZW Float64",crs=2169,origin=[48880.5,138809.],cell=0.5,
              raster_type="PixelIsArea",nodata=-9999,width=114617,height=163687,
              blocks=len(decoded),payloads=len(saved),route_km=km,vertices=len(xy),stations=len(px)-len(xy),
              reverse_m=err,min_m=float(output.min()),max_m=float(output.max()),
              valid=len(px)*4,usage={str(i):used[i] for i in sorted(used)})
    print(writeplan("卢森堡核验555.json",meta),meta["bytes"],meta["min_m"],meta["max_m"],err)


if __name__=="__main__":
    main()
~~~~~

## 早期/采集接续-560/terrain_net_agent/lu555_grid.py

同文位置 后期/terrain_net_agent/lu555_grid.py

原文 SHA-256 cb0c398e575a2263ac69be0752357d571ec47ca684f178916429ffbaeac95615

~~~~~python
"""Native ACT COG indexing without resampling, with one local plan for all requests."""
from lu555_range import check,journal,download,sha,client,HERE,DEST,GPXSHA
from pathlib import Path
from collections import defaultdict
from struct import unpack_from
import json
import sys
import numpy as np
import requests

DEPS=HERE.parents[1]/"terrain-china/deps"
assert DEPS.is_dir() and DEPS.resolve()==DEPS
sys.path.insert(0,str(DEPS))
import pyproj
assert pyproj.__version__=="3.8.0" and pyproj.proj_version_str=="9.8.1"
pyproj.network.set_network_enabled(False)
HEAD="f9a7f45d420d006b897f93cb0206cbea653d58f8b64d8add5e88c2177c4b392e"
TRANSPORT="0d20f9de2836c51339c39372958a752f5ec8291d78344c7a141497e819aa5e9a"


def item(row):
    assert row["script"]==TRANSPORT==sha(HERE/"lu555_range.py")
    assert row["status"]==206 and row["gpx"]==GPXSHA and row["size"]==40131787860
    assert row["content"]==f'bytes {row["lo"]}-{row["hi"]}/{row["size"]}'
    f=DEST/row["path"]
    assert f.resolve()==f and f.parent==DEST and f.stat().st_size==row["hi"]-row["lo"]+1
    assert sha(f)==row["sha"]
    return f.read_bytes()


def parse_head(b):
    assert b[:8]==b"II+\0\x08\0\0\0" and b"BLOCK_ORDER=ROW_MAJOR" in b[:200]
    assert b"BLOCK_LEADER=SIZE_AS_UINT4" in b[:200] and b"BLOCK_TRAILER=LAST_4_BYTES_REPEATED" in b[:200]
    start=unpack_from("<Q",b,8)[0]
    n=unpack_from("<Q",b,start)[0]
    assert start==200 and n==21
    values={}
    for i in range(n):
        at=start+8+20*i
        tag,kind,count,value=unpack_from("<HHQQ",b,at)
        if tag in [324,325]:
            assert count==1145984 and kind==(16 if tag==324 else 4)
            values[tag]=(value,count)
            continue
        width={2:1,3:2,4:4,12:8}[kind]*count
        pos=at+12 if width<=8 else value
        assert pos+width<=len(b)
        values[tag]=unpack_from("<"+str(count)+{2:"s",3:"H",4:"I",12:"d"}[kind],b,pos)
    for t,v in [(254,0),(256,114617),(257,163687),(258,64),(259,5),(262,1),(274,1),(277,1),(284,1),
                (317,1),(322,128),(323,128),(339,3),(42113,b"-9999\0")]:
        assert values[t]==(v,)
    assert values[33550]==(.5,.5,0.) and values[33922]==(0.,0.,0.,48880.5,138809.,0.)
    keys={k:(loc,n,num) for k,loc,n,num in zip(*[iter(values[34735][4:])]*4)}
    assert keys[3072]==(0,1,2169) and keys[1025]==(0,1,1) and keys[3076]==(0,1,9001)
    assert values[324][0]==4484 and values[325][0]==9172356
    assert (114617+127)//128==896 and 896*((163687+127)//128)==values[324][1]
    return values


def stations(xy,v):
    # geometry307 protocol. Original vertices remain separately checkable.
    n=np.maximum(1,np.ceil(v/10).astype(int))
    idx=np.repeat(np.arange(len(n)),n)
    t=(np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n))/n[idx]
    ext=np.vstack([xy[:-1][idx]+np.diff(xy,axis=0)[idx]*t[:,None],xy[-1]])
    x,y=np.radians(ext.T)
    d=np.r_[0,(12742000*np.arcsin(np.sqrt(np.sin(np.diff(y)/2)**2+
                  np.cos(y[:-1])*np.cos(y[1:])*np.sin(np.diff(x)/2)**2))).cumsum()]
    line=np.stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,w) for w in ext.T],axis=1)
    return np.vstack([xy,line]),float(d[-1]/1000)


def pixel(p):
    assert ((p>[5.6,49.4])&(p<[6.6,50.2])).all()
    tr=pyproj.Transformer.from_crs(4326,2169,always_xy=True,allow_ballpark=False)
    east,north=tr.transform(*p.T,errcheck=True)
    op=tr.get_last_used_operation()
    assert op.accuracy==1. and "LUREF" in op.description
    inv=np.stack(tr.transform(east,north,direction="INVERSE",errcheck=True),axis=1)
    assert abs(inv-p).max()<1e-7
    px=(east-48880.5)/.5-.5
    py=(138809.-north)/.5-.5
    assert np.all((px>=0)&(px<114616)&(py>=0)&(py<163686))
    return px,py


def ids(px,py):
    return sorted({int(t) for i in [0,1] for j in [0,1]
                       for t in 896*((py.astype(int)+j)//128)+(px.astype(int)+i)//128})


def prep():
    d,(xy,edges)=check()
    rows=[r for r in journal() if "error" not in r]
    first=rows[0]
    assert first["sha"]==HEAD and first["lo"]==0 and first["hi"]==65535
    assert all(r["etag"]==first["etag"] and r["origin"]==d["source"] and r["resource"]==d["id"] for r in rows)
    tags=parse_head(item(first))
    p,km=stations(xy,edges)
    assert len(p)==len(xy)+301
    px,py=pixel(p)
    needed=ids(px,py)
    parts=[(tags[t][0]+needed[0]*width,tags[t][0]+(needed[-1]+1)*width-1) for t,width in [(324,8),(325,4)]]
    assert all(65536<=a<=b<14_000_000 and b-a<100000 for a,b in parts)
    saved={(r["lo"],r["hi"]):r for r in rows}
    assert len(saved)==len(rows)
    return d,first["etag"],tags,px,py,km,needed,parts,saved


def tiles(needed,parts,saved):
    offsets,counts=[np.frombuffer(item(saved[p]),dtype=dtype) for p,dtype in zip(parts,["<u8","<u4"])]
    assert len(offsets)==len(counts)==needed[-1]-needed[0]+1
    records={}
    chunks=[]
    for i in needed:
        j=i-needed[0]
        a=int(offsets[j])
        b=a+int(counts[j])
        assert 14000000<=a<b<40131787860 and 0<b-a<250000
        records[i]=[a,b]
        if chunks and chunks[-1][1]+1==a-4 and chunks[-1][2][-1]+1==i:
            chunks[-1][1]=b+3
            chunks[-1][2].append(i)
        else:
            chunks.append([a-4,b+3,[i]])
    assert sum(b-a+1 for a,b,_ in chunks)<15_000_000
    return records,chunks


def writeplan(name,obj):
    p=HERE/name
    assert p.resolve()==p and p.parent==HERE
    if p.exists():
        assert json.loads(p.read_bytes())==obj
    else:
        with p.open("x",encoding="utf8") as f:
            json.dump(obj,f,ensure_ascii=False,indent=1)
    return sha(p)


def plan(phase):
    d,etag,tags,px,py,km,needed,parts,saved=prep()
    info=dict(resource=d["id"],etag=etag,head=HEAD,route=GPXSHA,km=km,points=len(px),native=needed,
              index=[list(u) for u in parts],phase=phase,script=sha(Path(__file__).resolve()))
    if phase=="index":
        spans=parts
    else:
        assert phase=="body"
        records,chunks=tiles(needed,parts,saved)
        spans=[(a,b) for a,b,_ in chunks]
        info.update(chunks=chunks,records={str(k):v for k,v in records.items()})
    pin=writeplan("卢森堡区间555_"+phase+".json",info)
    print(phase,pin,len(needed),len(spans),sum(b-a+1 for a,b in spans),flush=True)
    return pin,d,etag,spans,saved


def fetch(phase,expected):
    pin,d,etag,spans,saved=plan(phase)
    assert pin==expected and all("error" not in row for row in journal())
    with requests.Session() as s:
        wait=client(s,[d])
        for a,b in spans:
            if (a,b) in saved:
                item(saved[a,b])
                continue
            download(s,d,a,b,wait,etag)


if __name__=="__main__":
    if len(sys.argv)==2:
        plan(sys.argv[1])
    elif len(sys.argv)==3:
        fetch(*sys.argv[1:])
~~~~~

## 早期/采集接续-560/terrain_net_agent/lu555_handoff.py

同文位置 后期/terrain_net_agent/lu555_handoff.py

原文 SHA-256 d4cd507d0a162cf5dd24ae138a692eef285fb7b69bf2eebb7c29763db07267c8

~~~~~python
"""Offline evidence and review-only proposed fields for the lead collector. Does not call routekit."""
from pathlib import Path
from collections import Counter
import json
import numpy as np
from scipy.spatial import cKDTree
from lu555_grid import writeplan,stations,sha,HERE,DEST
from lu555 import CAT,GPX,LIB,parse,PIN,rows
from lu555_range import GPXSHA,journal
from probe import INPUTS,locked,checked


def xyz(p):
    u,v=np.radians(p.T)
    return 6371000*np.column_stack((np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)))


def check_space(points):
    # As in 140, read only p matrices. No development answers or protected geometries.
    spec=locked(39,"空间冻结140.json","e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65")
    skip=set(locked(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")["missing"])
    meta=locked(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    files=[(checked(15,k,meta[k]),count) for k,count in INPUTS]
    for filename,num in (("新增监督124",220),("增补监督100",155)):
        m=HERE.parent/(filename+".json")
        assert sha(m)==spec["pins"][m.name]
        path=HERE.parent/(filename+".npz")
        assert sha(path)==json.loads(m.read_bytes())["files"][path.name]
        files.append((path,num))
    feet=xyz(points)
    cells=set(map(tuple,np.floor(feet/10000)))
    tree=cKDTree(feet)
    nearest=np.inf
    conflict=0
    count=0
    i=0
    for f,num in files:
        with np.load(f,allow_pickle=False) as data:
            for j in range(num):
                if i not in skip:
                    p=xyz(data["p"+str(j)])
                    # A smaller distance in any ECEF axis bounds the potential conflict.
                    floor=np.linalg.norm(np.maximum(0,np.maximum(p.min(0)-feet.max(0),feet.min(0)-p.max(0))))
                    if floor<=max(nearest,18000.):
                        nearest=min(nearest,float(tree.query(p)[0].min()))
                        conflict+=bool(cells.intersection(map(tuple,np.floor(p/10000))))
                    count+=1
                i+=1
    assert count==1659 and len(skip)==13 and i==1672
    return dict(checked=count,skipped=len(skip),joint_grid_routes=conflict,minimum_ecef_m=nearest)


def main():
    a=HERE/"卢森堡核验555.json"
    assert sha(a)=="e1606ef16781e62a60dc7ba0f43ff5dfd59b2e034bcaedf79ee04e9eafd31a47"
    proof=json.loads(a.read_bytes())
    assert sha(HERE/"卢森堡地面555.jsonl")==proof["journal"]
    assert sha(HERE/"卢森堡原件555.jsonl")==proof["input"]
    row=json.loads((HERE/"卢森堡原件555.jsonl").read_text("utf8").splitlines()[-1])
    assert sha(DEST/GPX)==row["gpx_sha256"]==GPXSHA
    _,pieces=parse((DEST/GPX).read_bytes())
    pts,_=stations(*pieces[0])
    assert np.array_equal(np.unique(np.floor(pts),axis=0),np.array([[6.,49.]]))
    assert sha(CAT/"liste5.json")==row["source"]["catalog"]
    assert sha(CAT/"liste0.json")==row["ground"]["catalog"]
    obj,=json.loads((CAT/"liste5.json").read_bytes())["data"]
    assert obj["title"]=="UNESCO Walking trail - Luxembourg, old town and fortifications"
    assert obj["page"]==row["source"]["portal"] and obj["license"]=="cc-zero"
    covered=check_space(pts)
    assert covered["joint_grid_routes"]==0 and covered["minimum_ecef_m"]>5100
    grouping="LU-MC-"+obj["id"]
    route,_,assets=PIN
    for q in rows(route):
        assert q["来源编号"]!=grouping and q["路线摘要"]!=GPXSHA
    hits=Counter()
    for q in rows(assets):
        if q["类别"] in ("JAXA","NASA") and q["路径"].endswith("/aw_6_49.tif"):
            hits[q["类别"]]+=1
    assert not hits
    refs=[]
    for part in journal():
        assert sha(DEST/part["path"])==part["sha"] and part["etag"]==proof["etag"]
        kind="COG 原始头" if part["lo"]==0 else ("原生分块索引" if part["lo"]<14000000 else "128 × 128 原生压缩块及边界")
        why=(f'ACT 2024 地面模型 MNT，CC0，EPSG 2169，0.5 米，PixelIsArea。{kind}，'
             f'原字节 {part["lo"]} 至 {part["hi"]}（含），原文件 {part["size"]} 字节，ETag {part["etag"]}。'
             '按原位置对照全部 435 个轨迹顶点及 301 个约 10 米站位，四邻有效。城市桥梁和高架处须区分地面与通行面。')
        refs.append(dict(文件=part["path"],SHA256=part["sha"],来源=part["origin"],发布机构="ACT",
                         产品="BD-L-Lidar2024-MNT-0.5m",地区="卢森堡",批次="20241223",关联依据=why))
    assert len(refs)==20
    pub=row["source"]
    item=dict(来源类型="公共步道",来源编号=grouping,赛事或发布机构=pub["agency"],组别或线路=obj["title"],
              国家或地区="卢森堡",运动类型="徒步",运动依据="Ministère de la Culture 数据集明确标为 Walking trail，原 GPX 轨迹名为 2018 Unesco VdL Sentier Pied。",
              年份=None,年份依据="公共步道无赛事届次，保留原件文件名与轨迹名中的 2018。",来源页=pub["portal"],下载地址=pub["source"],
              文件=pub["file"],SHA256=GPXSHA,已核对=True,证据=[dict(来源="<source-url>",
              页面摘要=pub["catalog"],摘录=obj["title"])],补充证据="文化部公开 CC0 原始 GPX，1 个轨迹段，11 个独立航点，不拼接。ACT 地面模型亦为 CC0。",
              独立测绘=refs)
    draft=writeplan("卢森堡交接草案555.json",dict(items=[item]))
    summary=writeplan("卢森堡空间555.json",dict(**covered,stage=152,route=GPXSHA,source=grouping,
                      needed=["JAXA N49E006","NASA N49E006"],proposal=draft,audit=sha(a),
                      script=sha(Path(__file__).resolve())))
    print(covered,grouping,draft,summary)


if __name__=="__main__":
    main()
~~~~~

## 早期/采集接续-560/terrain_net_agent/lu555_range.py

同文位置 后期/terrain_net_agent/lu555_range.py

原文 SHA-256 0d20f9de2836c51339c39372958a752f5ec8291d78344c7a141497e819aa5e9a

~~~~~python
"""Only exact native responses from the CC0 ACT ground COG identified by catalogue 193."""
from lu555 import verify,GPX,GROUND,HERE,DEST,LIMIT,parse,client,record,save_blob,sha
from pathlib import Path
import hashlib
import json
import sys
import time
import requests

GPXSHA="ef153730c3a02fc493333f6e65dc562411bf2f4d56ef96a50fa341a212b43dc0"
LOG="卢森堡地面555.jsonl"


def check():
    g,d,_=verify()
    log=json.loads((HERE/"卢森堡原件555.jsonl").read_text("utf8").splitlines()[-1])
    assert log["source"]==g and log["ground"]==d and log["eligible"]
    assert log["script"]==sha(HERE/"lu555.py")
    assert GPXSHA==log["gpx_sha256"]==sha(DEST/GPX)
    r,seg=parse((DEST/GPX).read_bytes())
    assert r["eligible"] and 3<r["km"]<3.01
    return d,seg[0]


def journal():
    if not (HERE/LOG).is_file():
        return []
    return list(map(json.loads,(HERE/LOG).read_text("utf8").splitlines()))


def download(s,d,lo,hi,wait,etag):
    assert d["file"]==GROUND and d["source"].endswith("/MNT_Lidar2024.tif")
    assert 0<=lo<=hi<d["size"] and hi-lo<16_000_000
    filename=f"ACT2024_MNT_{lo}_{hi}.bin"
    dst=DEST/filename
    assert dst.resolve()==dst and not dst.exists() and dst.parent==DEST
    assert sum(k.stat().st_size for k in DEST.iterdir())+(hi-lo+1)<=LIMIT
    rec=dict(origin=d["source"],resource=d["id"],size=d["size"],lo=lo,hi=hi,
             path=filename,script=sha(Path(__file__).resolve()),gpx=GPXSHA)
    headers={"Range":f"bytes={lo}-{hi}","Accept-Encoding":"identity"}
    if etag:
        headers["If-Range"]=etag
    try:
        time.sleep(wait)
        with s.get(d["source"],headers=headers,stream=True,allow_redirects=False,timeout=(15,75)) as r:
            rec.update(status=r.status_code,mime=r.headers.get("Content-Type"),etag=r.headers.get("ETag"),
                       content=r.headers.get("Content-Range"),modified=r.headers.get("Last-Modified"))
            print(lo,hi,rec["status"],rec["content"],rec["mime"],flush=True)
            if r.is_redirect:
                rec["redirect_host"]=requests.utils.urlparse(r.headers["Location"]).hostname
            assert r.status_code==206 and rec["content"]==f'bytes {lo}-{hi}/{d["size"]}'
            assert rec["etag"] and not rec["etag"].startswith("W/") and (not etag or rec["etag"]==etag)
            assert r.headers.get("Content-Encoding","identity")=="identity"
            if "Content-Length" in r.headers:
                assert int(r.headers["Content-Length"])==hi-lo+1
            b=r.raw.read(hi-lo+2,decode_content=False)
            assert len(b)==hi-lo+1
            if lo==0:
                assert b[:4] in (b"II+\x00",b"II*\x00")
        rec["sha"]=save_blob(filename,b)
        print(rec["sha"],flush=True)
    except Exception as ex:
        rec["error"]=type(ex).__name__
        print("aborted",type(ex).__name__,flush=True)
        raise SystemExit(3)
    finally:
        record(LOG,rec)
    return rec


def header():
    d,_=check()
    assert not journal() and set(DEST.iterdir())=={DEST/GPX}
    with requests.Session() as s:
        download(s,d,0,65535,client(s,[d]),None)


if __name__=="__main__":
    if sys.argv[1:]==["--header"]:
        header()
    elif sys.argv[1:]==["--check"]:
        d,_=check()
        print(d["id"],d["size"],len(journal()))
~~~~~

## 早期/采集接续-565/audit565.py

同文位置 后期/audit565.py

原文 SHA-256 9b9c0ac229a4098ff650ba1c181ca67e41e22b943ba5b4ed69a9a4026ab2f88c

~~~~~python
"""Portable recheck of all 565 materialized profiles, sphere lengths and pairwise decisions."""
import csv,sys,json,hashlib,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
B=P
def check(root,key,h):
 f=root/key
 assert f.resolve()==f and f.is_relative_to(root) and hashlib.sha256(f.read_bytes()).hexdigest()==h,key
def load(k):return json.loads((B/k).read_bytes())
def read(k):return list(csv.DictReader((B/k).open(encoding='utf-8-sig')))
def stats(y,km,n):
 d=np.diff(y)
 bins=np.arange(0,len(d),n)
 a=np.column_stack([np.add.reduceat(np.clip(v,0,None),bins) for v in (d,-d)])
 return a,np.hypot(d,km*1000/len(d)).sum()
def main(h):
 assert __debug__
 check(B,'北海道判定565.json',h)
 rep=load('北海道判定565.json');check(B,'grade565.py',rep['code'])
 check(B,'terrain_net_agent/collection557/原线557.jsonl',rep['public'])
 check(B,'joint564.json',rep['lock']);pair=load('joint564.json')
 check(B,'register564.json',pair['reg']);check(B,'space563.json',pair['space'])
 reg=load('register564.json');check(B,'forward564.py',reg['script'])
 spec=load('space563.json');check(B,'space563.py',spec['code']);check(B,'设计563.md',spec['design'])
 assert spec['common']==list(range(10))and not spec['blocked']and len(spec['off_training'])==14
 assert spec['receipts']['北海道关联557.json']=='4cc90e05d370d36782798da0a6079d917972f8f3416a3d0d0964720202c0f8ac'
 check(B,'北海道关联557.json',spec['receipts']['北海道关联557.json'])
 assert pair['space']==reg['space']and reg['weights']==['f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2','7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc','c49ea3b43c56f4412d04aad47b0efebf9b3fb1304556cb4e4b74488530ab89e2']
 for k,v in rep['files'].items():check(B,k,v)
 for lab,k in pair['parts'].items():
  check(B,lab+'564.json',k)
  branch=load(lab+'564.json')
  assert branch['reg']==pair['reg']and branch['peak']<1.e-5
  for key,v in branch['files'].items():check(B,key,v)
 reports=read('北海道明细565.csv');assert len(reports)==1080
 ref={(x['key'],x['span']):x for x in read('北海道测绘565.csv')}
 tab={};errors=[]
 for lab in ('JAXA','NASA'):
  with np.load(B/'北海道参考565.npz',allow_pickle=False)as t,np.load(B/(lab+'564.npz'),allow_pickle=False)as a:
   assert len(a.files)==180
   for q in reports:
    if q['lab']!=lab:continue
    k,m,j,s,span=[q[c]for c in ('key','model','j','seed','span')]
    km=float(ref[k,span]['km']);z=t[k+'_'+span];y=a['_'.join((k,m,j,s))]
    assert len(z)==2*len(y)-1 and np.isfinite(z).all()and np.isfinite(y).all()
    g,d=stats(z,km,50);p,r=stats(y,km,25);u,v=p.sum(0);du,dd=(p-g).sum(0)
    a1=max(abs(du),abs(dd));pr=y-z[::2]
    obs=dict(up=u,down=v,du=du,dd=dd,E=a1,pct=200*a1/g.sum(),rate=a1/km,bias=(du+dd)*.5,block=np.max(abs(p-g),axis=1).mean(),d3=r,d3e=r-d,profile=np.mean(abs(pr-np.median(pr))))
    errors.extend(abs(x-float(q[n]))for n,x in obs.items())
    dist=1000*abs(float(q['wgs3'])-float(ref[k,span]['wgs3']))
    assert abs(dist-float(q['distance']))<1.e-8
    assert abs(float(q['diff_up'])-u+float(ref[k,span]['pub_up']))<1e-6 and not ref[k,span]['pub_down']
    tab[lab,k,m,j,s,span]=np.array([a1,obs['block'],obs['profile'],dist])
 assert len(tab)==1080
 gates=read('北海道对照565.csv');assert len(gates)==36
 checks=[]
 for q in gates:
  lab,k,s,span=[q[n]for n in ('lab','key','seed','span')]
  diff=np.stack([tab[lab,k,'D',str(j),s,span]-tab[lab,k,'R',str(j),s,span]for j in range(10)])
  av=diff.mean(0)
  for k,v in zip(('E','block','profile','distance'),av,strict=True):errors.append(abs(v-float(q[k])))
  wins=np.count_nonzero(diff[:,0]<-1.e-9)
  # Distinct folds can be exact ties. Use direct profile totals with reference summation order for true near ties.
  if np.any(abs(diff[:,0])<1.e-9):
   key=q['key']
   with np.load(B/'北海道参考565.npz',allow_pickle=False)as g,np.load(B/(lab+'564.npz'),allow_pickle=False)as f:
    def ud(y):
     u=np.diff(y);return np.array([np.maximum(u,0).sum(),np.maximum(-u,0).sum()])
    gold=ud(g[key+'_'+span])
    exact=np.array([[max(abs(ud(f[f'{key}_{model}_{j}_{s}'])-gold))for model in 'DR']for j in range(10)])
    wins=int((exact[:,0]<exact[:,1]).sum())
    assert np.max(abs(exact[:,0]-exact[:,1]-diff[:,0]))<1.e-8
  assert wins==int(q['wins']),(lab,q,wins,diff[:,0])
  gate=wins>5 and (span!='80' or max(av[1:])<=0)
  assert gate==(q['passed']=='True')
  if lab=='JAXA':checks.append(gate)
 assert np.isfinite(errors).all()and max(errors)<1.e-6 and len(checks)==18 and all(checks)==rep['support'] and not rep['complete']
 print('565',len(tab),len(gates),max(errors),rep['support'])
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-565/bundle565.py

同文位置 后期/bundle565.py

原文 SHA-256 03c04b768ada989f3dd78cfcaa4b110d55ecc76609281ac57a8724adeeaef9a9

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
 locked={"北海道关联557.json":"4cc90e05d370d36782798da0a6079d917972f8f3416a3d0d0964720202c0f8ac","设计563.md":"5adef25b9890d3c1b63a98e8b9bb1a7997b027b362d06f2b3359f70205f087eb","space563.json":"f32cab5d1e1d5df63fed9b54284e43e37b7f68a21e5ed72a76a8f382b5f210c0","joint564.json":"ccbf360cf2858af1c54173840fa183352b377ef2aad4d26fa8a19aa25077ef97","北海道判定565.json":"8bc85d0d5f0cc0987b07435177b031edbb34f38ddf5e161d14df8ee22c6a0b30","terrain_net_agent/collection557/历史测绘557.json":"25977c20556c6e447ebd1f55225bece0020de6dadd7e59e92961668c9b038b25","terrain_net_agent/collection557/交接核验557.json":"18968007c49181d0c02fb66c063f3376f70c1c8a23d1589648d29bbb4052f511"}
 for k,h in locked.items():assert sha(W/k)==h
 B=W/'terrain_net_agent/collection557'
 names=set("""采集接续565.md bundle565.py job557.py receipt557.py 北海道关联557.json 设计563.md space563.py space563.json forward564.py register564.json joint564.json grade565.py audit565.py 北海道判定565.json""".split())
 for m in ('JAXA564.json','NASA564.json','北海道判定565.json'):
  names.add(m)
  for k,v in json.loads((W/m).read_bytes())['files'].items():
   assert sha(W/k)==v
   names.add(k)
 for f in B.iterdir():
  if f.is_file():names.add(f.relative_to(W).as_posix())
 files={}
 for k in names:
  f=W/k;assert f.suffix in ('.md','.py','.csv','.npz','.json','.jsonl','.partial')and f.is_relative_to(W)
  if f.suffix=='.py':compile(f.read_bytes(),k,'exec')
  files[k]=sha(f)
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
 a=D/'接续清单565.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-565/forward564.py

同文位置 后期/forward564.py

原文 SHA-256 f1d2b679b127b0fee7d2091b42ce5fb81d86d8a818e6fcc3fa9a57756d09b6f1

~~~~~python
"""Single-source CPU replay, IDs and seeds fixed. No ground samples or announced values."""
from space563 import *
from input224 import fetch224
from forward225 import prep225,predict224
from forward275 import prep275,E,LAB142,S141,totals66,tv224,T274
from forward368 import prep368
from geo58 import axes,measures
import pyproj
pyproj.network.set_network_enabled(False)
assert 'torch'not in sys.modules
LOCK='f32cab5d1e1d5df63fed9b54284e43e37b7f68a21e5ed72a76a8f382b5f210c0'
R545='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
D563='c49ea3b43c56f4412d04aad47b0efebf9b3fb1304556cb4e4b74488530ab89e2'
def space():
    assert sha(OUT/'space563.json')==LOCK
    d=load(OUT/'space563.json')
    assert d['design']==sha(OUT/'设计563.md')==DES and sha(OUT/'space563.py')==d['code']
    assert d['space']==sha(H/'空间冻结140.json')==SPACE140 and d['extra']==sha(H/'扩域入选340.json')==EXT
    for f,h in (d['sources']|d['receipts']).items():assert sha(H/f)==h,f
    assert d['common']==sorted(set.intersection(*(set(v['legal'])for v in d['allowed'].values())))
    return d
def register():
    d=space()
    assert T274=='f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2'
    assert list(LAB142)==['JAXA','NASA']and list(S141)==[4231,4321,4379]
    src=['forward225.py','forward275.py','forward368.py','engine63.py','input224.py','plain224.py','profile66.py','geo58.py','distance40.py','forward545.py']
    reg=dict(space=LOCK,design=DES,seeds=S141,weights=[T274,R545,D563],sources={k:sha(H/k)for k in src},
             script=sha(OUT/'forward564.py'),proj=pyproj.proj_version_str,
             eligible={k:v['legal']for k,v in d['allowed'].items()},methods=['T','R','D'],training=False)
    return d,seal('register564.json',reg)
def branch(lab):
    assert lab in LAB142
    d,hreg=register()
    t,s=prep225(T274);r,c=prep275(R545);e,b=prep368(D563)
    assert s==c==b and set(d['skip'])==set(load(H/'原位取样224.json')['missing'])
    prof={};metrics=[];nine={}
    for key,row in d['rows'].items():
        folds=d['allowed'][key]['legal']
        if not folds:continue
        _,dense,pts,km=geometry(row)
        axis=axes(dense,km);back_axis=axes(dense[::-1],km)
        p=pts[::2]
        src={k:v for k,v in row['dem'].items()if v['类别']==lab}
        assert src
        for k,val in src.items():file(k,val['SHA256'])
        read=lib.Reader(src,lab)
        z=fetch224(p,read)
        assert z is not None and z.shape==(9,len(p)) and np.isfinite(z).all()and not read.gaps and set(read.used)==set(src)
        assert np.array_equal(fetch224(p[::-1],read)[:,::-1],z) and not read.gaps
        nine[key]=hashlib.sha256(z.tobytes()).hexdigest()
        def infer(x,h,j,seed):
            first=predict224(x,h,km,t[j]['T',seed],'T')
            return dict(T=first,R=E.correction63(x,h,first,km,r[j][f'274Rs{seed}']),
                        D=E.correction63(x,h,first,km,e[j][f'367Ds{seed}']))
        for j in folds:
            for seed in S141:
                front=infer(p,z,j,seed);back=infer(p[::-1],z[:,::-1],j,seed)
                for model,line in front.items():
                    rev=back[model];a1=totals66(line,km*1000);a2=totals66(rev,km*1000)
                    vals=measures(axis,line);bvals=measures(back_axis,rev)
                    err=float(max(abs(line-rev[::-1]).max(),abs(a1-a2[[1,0,2]]).max(),1000*abs(vals-bvals).max()))
                    assert np.isfinite(line).all()and err<1.e-5
                    assert np.array_equal(line[[0,-1]],z[0,[0,-1]])and tv224(line)<=tv224(z[0])+1.e-6
                    assert abs(a1[0]-a1[1]-line[-1]+line[0])<1.e-6 and abs(a1[2]-1000*vals[2])<1.e-6
                    assert vals[3]>=vals[1]-1.e-9 and vals[2]>=vals[0]-1.e-9
                    name=f'{key}_{model}_{j}_{seed}'
                    prof[name]=line
                    metrics.append(dict(key=key,source=lab,model=model,fold=j,seed=seed,name=name,
                        up=a1[0],down=a1[1],sphere2=vals[0],wgs2=vals[1],sphere3=vals[2],wgs3=vals[3],max_reverse_m=err))
    a=lab+'564.npz';b=lab+'564.csv'
    files={a:npz(a,prof),b:table(b,metrics)}
    rec=dict(reg=hreg,lab=lab,n=len(prof),files=files,inputs=nine,peak=max((x['max_reverse_m']for x in metrics),default=None))
    print(lab,len(prof),rec['peak'],seal(lab+'564.json',rec))
def join(left,right):
    d,hreg=register();joint={}
    for lab,pin in zip(LAB142,[left,right],strict=True):
        f=OUT/(lab+'564.json');assert sha(f)==pin
        a=load(f);assert a['lab']==lab and a['reg']==hreg
        for k,v in a['files'].items():assert sha(OUT/k)==v
        with np.load(OUT/(lab+'564.npz'),allow_pickle=False)as f:
            keys={f'{tag}_{m}_{j}_{s}'for tag,z in d['allowed'].items()for j in z['legal']for s in S141 for m in 'TRD'}
            assert set(f.files)==keys and len(keys)==a['n']
        joint[lab]=pin
    print('joint',seal('joint564.json',dict(reg=hreg,space=LOCK,parts=joint)))
if __name__=='__main__':
    if sys.argv[1]=='join':join(*sys.argv[2:])
    else:branch(sys.argv[1])
~~~~~

## 早期/采集接续-565/grade565.py

同文位置 后期/grade565.py

原文 SHA-256 26bd69640da76a926f522ded6c92d78c38bdb82fb4c8ccd287a04681f4894a78

~~~~~python
"""GSI DEM5A Web Mercator pixel centres, RGB signed centimetres. No DEM10B substitution."""
from forward564 import *
from common87 import score87,direction,read
from PIL import Image
from pyproj import Transformer
PUB='63ef4b883e2aeb8bdcca0183791b0dd59244bc1c2038f9386a7f5bde850048c4'
def dem(points,files):
    rasters={}
    for path,h in files.items():
        v=file(path,h)
        product,x,y=v.stem.split('_')
        assert product=='DEM5A-z15'
        with Image.open(v)as im:
            assert im.format=='PNG' and im.size==(256,256)and im.mode=='RGB'
            a=np.array(im,dtype='i4')
            b=65536*a[:,:,0]+256*a[:,:,1]+a[:,:,2]
            z=(np.mod(b+8388608,16777216)-8388608)*.01
            z[b==8388608]=np.nan
            rasters[int(x),int(y)]=z
    # Different coordinate implementations for the same pixel convention.
    a=np.column_stack(Transformer.from_crs(4326,3857,always_xy=True).transform(*points.T))
    grid=(1.+a*[1,-1]/(6378137*np.pi))*2**22-.5
    lat=np.radians(points[:,1])
    g=np.column_stack([(points[:,0]+180)/360,(1.-np.log(np.tan(np.pi/4+lat/2))/np.pi)*.5])*2**23-.5
    np.testing.assert_allclose(grid,g,rtol=0,atol=1.e-8)
    out=[];used=set()
    for u,v in grid:
        x,y=int(u),int(v);tx=u-x;ty=v-y
        def cell(i,j):
            key=(i//256,j//256);used.add(key)
            return rasters[key][j%256,i%256]
        out.append((1-ty)*((1-tx)*cell(x,y)+tx*cell(x+1,y))+ty*((1-tx)*cell(x,y+1)+tx*cell(x+1,y+1)))
    assert used<=rasters.keys()and np.isfinite(out).all()
    return np.array(out)
def assess(joint):
    d,hreg=register()
    assert joint==sha(H/'joint564.json')
    lock=load(H/'joint564.json')
    assert lock['reg']==hreg and lock['space']==LOCK
    for lab in LAB142:
        k=lab+'564.json';assert sha(H/k)==lock['parts'][lab]
        r=load(H/k);assert r['reg']==hreg and r['n']==180 and r['peak']<1.e-5
        for path,h in r['files'].items():assert sha(H/path)==h
    f=H/'terrain_net_agent/collection557/原线557.jsonl'
    assert sha(f)==PUB
    public={x['sid']:x for x in map(json.loads,f.read_text('utf8').splitlines())}
    truth={};details=[];observed=[];decisions=[];evidence={}
    for tag,row in d['rows'].items():
        pub=public[row['key']];assert pub['sha']==row['raw']
        orig,dense,p,km=geometry(row)
        assert len(orig)==pub['vertices']
        ground=dem(np.vstack([p,orig]),row['ground'])[:len(p)]
        axis=axes(dense,km)
        evidence[tag]=dict(sid=row['sid'],raw=row['raw'],article=pub['article'],article_sha=pub['article_sha'],data=row['ground'],maxgap=pub['maxgap'])
        for span in (40,80,120):
            y=lib.ref(ground,span);truth[f'{tag}_{span}']=y
            np.testing.assert_allclose(y,lib.ref(ground[::-1],span)[::-1],rtol=0,atol=1.e-7)
            up,dn=direction(y);v=measures(axis,y)
            ref=dict(key=tag,span=span,level=lib.classify(km,y),n=len(y),up=up,down=dn,km=km,wgs2=v[1],wgs3=v[3],pub_km=pub['km'],pub_up=pub['gain'],pub_down=None)
            observed.append(ref)
            if span==80:print(tag,ref,flush=True)
            for lab in LAB142:
                log={q['name']:q for q in read(H/(lab+'564.csv'))};assert len(log)==180
                with np.load(H/(lab+'564.npz'),allow_pickle=False)as z:
                    assert set(z.files)==set(log)
                    for seed in S141:
                        pool={}
                        for j in d['common']:
                            for m in 'TRD':
                                k=f'{tag}_{m}_{j}_{seed}';line=z[k];r=log[k]
                                s=score87(line,y,km);u=measures(axis,line);e=line-y[::2]
                                for field,val in zip(('up','down','sphere2','wgs2','sphere3','wgs3'),[s['up'],s['down'],*u],strict=True):
                                    assert abs(float(r[field])-val)<1e-7
                                b=dict(**s,lab=lab,key=tag,name=k,span=span,seed=seed,j=j,model=m,profile=np.mean(abs(e-np.median(e))),wgs2=u[1],wgs3=u[3],distance=abs(u[3]-v[3])*1000,
                                       diff_up=s['up']-pub['gain'],diff_2=u[1]-pub['km'],diff_3=u[3]-pub['km'])
                                details.append(b);pool[m,j]=b
                        a=d['common']
                        wins=sum(int(pool['D',j]['E']<pool['R',j]['E'])for j in a)
                        delta={k:float(np.mean([pool['D',j][k]-pool['R',j][k]for j in a]))for k in ('E','block','profile','distance')}
                        gate=wins*2>len(a)and (span!=80 or max(delta[k]for k in ('block','profile','distance'))<=0)
                        decisions.append(dict(lab=lab,key=tag,span=span,seed=seed,wins=wins,n=len(a),passed=gate,**delta))
                        if span==80:print(lab,seed,wins,' '.join(str(round(r,4))for r in delta.values()),gate)
    assert len(observed)==6 and len(details)==1080 and len(decisions)==36
    files={k:table(k,x)for k,x in [('北海道测绘565.csv',observed),('北海道明细565.csv',details),('北海道对照565.csv',decisions)]}
    files['北海道参考565.npz']=npz('北海道参考565.npz',truth)
    support=all(x['passed']for x in decisions if x['lab']=='JAXA')
    print(support,seal('北海道判定565.json',dict(lock=joint,code=sha(H/'grade565.py'),public=PUB,assets=evidence,files=files,support=support,complete=False)))
if __name__=='__main__':assess(sys.argv[1])
~~~~~

## 早期/采集接续-565/job557.py

同文位置 后期/job557.py

原文 SHA-256 eecfe6f9d8c259b8c0f11a645dc6ffa37df7662e18c47f17195326559dea008e

~~~~~python
from common87 import *
import sys
TASK=L/'待导入/采集任务/terrain-20261227-557'
JOB=TASK/'job.json'
PIN='2f0101a62a8c58f2bf31f02b90749db2b493ea7ac755fe4125556646e8344e7e'
FOLDER=H/'terrain_net_agent/collection557'
def main():
 f=FOLDER/'交接草案557.json';assert sha(f)==PIN and sha(FOLDER/'交接核验557.json')=='18968007c49181d0c02fb66c063f3376f70c1c8a23d1589648d29bbb4052f511'
 assert TASK.resolve()==TASK and JOB.resolve()==JOB and not JOB.exists()and len(list(TASK.iterdir()))==44
 items=load(f)['items'];assert len(items)==8 and len({v['SHA256'] for v in items})==8
 used={s['来源编号'] for s in index87('路线来源',154)}
 files={s['路线摘要'] for s in index87('路线来源',154)}
 old={s['路径']:s for s in index87('资源',154)}
 names=set();prior=set();km=[]
 for v in items:
  assert v['来源类型']=='公共步道'and v['已核对'] and v['运动类型'] in ('雪鞋徒步','山地滑雪巡游')and v['来源编号']not in used and v['SHA256']not in files
  for r in [v]+v['独立测绘']:
   if '资源路径'in r:
    path=r['资源路径'];a=old[path]
    assert a['类别']=='独立测绘'and a['产品']=='DEM-z14' and 'DEM10B'in r['关联依据']and sha(S.locate(path))==a['SHA256'];prior.add(path);continue
   q=TASK/r['文件'];assert q.parent==TASK and q.resolve()==q and sha(q)==r['SHA256'];names.add(q.name)
   if r!=v:assert r['来源'].startswith('https://cyberjapandata.gsi.go.jp/xyz/')and r['产品']in ('DEM5A-z15','DEM-z14')
  points,length=lib.points(TASK/v['文件']);km.append(length)
  assert not exclusion68(points).any()
 assert len(names)==42 and len(prior)==2 and sum(2<=x<=10 for x in km)==6
 if len(sys.argv)>1:
  assert sys.argv[1:]==[PIN,'--prepare']and not (L/'待导入/写入.lock').exists()
  with JOB.open('xb')as fp:fp.write(f.read_bytes())
  assert sha(JOB)==PIN
 print([round(x,3)for x in km],len(names),len(prior),PIN)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-565/receipt557.py

同文位置 后期/receipt557.py

原文 SHA-256 07a2e5d81e72f4450da3ee380f79152ed8ce70ddd571e85bfae524f37d995d1a

~~~~~python
from job557 import *
from input224 import fetch224
def receipt():
 assert sha(JOB)==PIN
 items=load(JOB)['items'];expected={v['来源编号']:v for v in items}
 def diff(n,key):
  a,b=(index87(n,j)for j in [154,155]);ref={key(r):r for r in b}
  assert len(a)<len(b)==len(ref)
  for r in a:assert ref.pop(key(r))==r
  return ref
 source=diff('路线来源',lambda q:q['版本ID']);routes=diff('路线分类',lambda q:q['版本ID'])
 changes=diff('资源',lambda q:q['路径']);links=diff('路线资源',lambda q:(q['版本ID'],q['资源路径']))
 assert set(source)==set(routes)and len(routes)==8
 stock={q['路径']:q for q in index87('资源',155)}
 out=[];names=set();before=set();count=len(links)
 for sid,row in routes.items():
  sr=source[sid];item=expected.pop(sr['来源编号']);path=row['目标路径'];names.add(path)
  assert row['运动类型']==item['运动类型']and row['SHA256']==sr['路线摘要']==item['SHA256']==sha(S.locate(path))==changes[path]['SHA256']
  assert sr['来源页']==item['来源页']and sr['下载地址']==item['下载地址']
  points,km=lib.points(S.locate(path));assert not exclusion68(points).any()
  need={v.get('SHA256')or stock[v['资源路径']]['SHA256']:v for v in item['独立测绘']}
  assert len(need)==len(item['独立测绘'])
  active={};dem={}
  for ver,p in [x for x in links if x[0]==sid]:
   claim=links.pop((ver,p));r=stock[p];h=r['SHA256'];assert sha(S.locate(p))==claim['资源摘要']==h and claim['路线摘要']==item['SHA256']
   if p in changes:names.add(p)
   if r['类别']=='独立测绘':
    v=need.pop(h);assert claim['依据']==v['关联依据']and r['产品']in ('DEM-z14','DEM5A-z15')
    if '资源路径'in v:
     assert p==v['资源路径']and p not in changes;before.add(p)
    else:assert p in changes and v['来源']==r['来源']
    active[p]=h
   else:
    assert r['类别']in ('JAXA','NASA')
    dem[p]=r
  assert not need
  for lab in ('JAXA','NASA'):
   refs={k:q for k,q in dem.items()if q['类别']==lab};assert refs
   rd=lib.Reader(refs,lab);a=fetch224(points,rd)
   assert a is not None and a.shape==(9,len(points))and np.isfinite(a).all()and not rd.gaps
  out.append(dict(key=item['来源编号'],sid=sid,km=km,n=len(points),source=row['目标路径'],raw=row['SHA256'],ground=active,dem=dem))
 assert not links and not expected and names==set(changes)and len(before)==2
 assert sum(2<=w['km']<=10 for w in out)==6
 f='北海道关联557.json';report=dict(step=155,job=PIN,code=sha(H/'receipt557.py'),links=count,new=len(changes),reused=len(before),rows=out)
 if not(H/f).exists():write(f,report)
 assert load(H/f)==report
 print(len(out),count,len(changes),sha(H/f))
if __name__=='__main__':receipt()
~~~~~

## 早期/采集接续-565/space563.py

同文位置 后期/space563.py

原文 SHA-256 96455cc08ff1b930890bc430163a037dc0d08c6c85ef80fb7668833d9544a29c

~~~~~python
"""Read only frozen receipts, development geometry, metadata. No labels or public values."""
import sys,json,hashlib,unicodedata,csv,io
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from lxml import etree
import numpy as np
OUT=Path(__file__).resolve().parent
P=OUT
from input224 import layout224,lib,S,H,load,sha,index87,SPACE140,exclusion68
from windows68 import cart,code68,cKDTree
assert P==H and __debug__ and 'torch'not in sys.modules
from new_ground_agent import load52 as add
DES='5adef25b9890d3c1b63a98e8b9bb1a7997b027b362d06f2b3359f70205f087eb'
EXT='1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'
PIN={'北海道关联557.json':'4cc90e05d370d36782798da0a6079d917972f8f3416a3d0d0964720202c0f8ac','精细增量366.json':'15972e39cb9a7356d65391d64e1edf6411e1a64084b776168f9a41ffef9f4b5a','new_ground_agent/增量预审52.json':'8f1ca86f23ebc7e91f3e164b4c320fe789922baeb016163aa4be789dc1c97bc7'}
def stable(name,b):
    f=OUT/name
    assert f.resolve()==f and f.parent==OUT
    if f.exists():assert f.read_bytes()==b,name
    else:
        with f.open('xb')as h:h.write(b)
    return sha(f)
def seal(name,d):
    return stable(name,json.dumps(d,indent=1,ensure_ascii=False,allow_nan=False).encode('utf8'))
def table(name,rows):
    a=io.StringIO(newline='')
    if rows:
        w=csv.DictWriter(a,list(rows[0]));w.writeheader();w.writerows(rows)
    return stable(name,a.getvalue().encode('utf-8-sig'))
def npz(name,d):
    f=OUT/name
    assert f.resolve()==f and f.parent==OUT
    if not f.exists():
        with f.open('xb')as h:np.savez_compressed(h,**d)
    with np.load(f,allow_pickle=False)as z:
        assert set(d)==set(z.files) and all(np.array_equal(v,z[k])for k,v in d.items())
    return sha(f)
def file(k,h):
    f=S.locate(k);assert f.resolve()==f and sha(f)==h,k
    return f
def geometry(row):
    f=file(row['path'],row['raw'])
    g=etree.parse(str(f),etree.XMLParser(no_network=True,resolve_entities=False))
    pts=np.array([(float(e.get('lon')),float(e.get('lat')))for e in g.iter()if etree.QName(e).localname=='trkpt'])
    dense,=lib.single.segments(f)
    q,km=lib.points(f)
    assert q.shape==(row['n'],2)and 2<=km<10 and not exclusion68(np.vstack([pts,dense,q])).any()
    assert np.max(cKDTree(dense).query(pts)[0])<1.e-8 and len(pts)>1
    assert len(q)%2==1 and np.isfinite(dense).all() and np.isfinite(q).all()
    if 'km'in row:assert abs(km-row['km'])<1.e-8
    return pts,dense,q,float(km)
def key(s):
    return ''.join(t for t in unicodedata.normalize('NFKD',s).lower()if t.isalnum())
def get_sources():
    assert sha(H/'设计563.md')==DES
    for k,v in PIN.items():assert sha(H/k)==v
    routes={};stock={x['路径']:x for x in index87('资源',155)}
    for row in load(H/'北海道关联557.json')['rows']:
        if not all(stock[q]['产品']=='DEM5A-z15'for q in row['ground']):continue
        tag=row['key'].split('-')[1]
        assert tag not in routes and row['ground']
        routes[tag]=dict(row,path=row['source'],family_keys=[key(row['key'])])
    assert set(routes)=={'takenoko','sandan'}
    return routes
def spatial(rows):
    assert sha(H/'扩域入选340.json')==EXT
    a=load(H/'扩域入选340.json');assert a['gate']and len(a['extra'])==135
    spec,pt,skip=layout224()
    old=list(spec['rows'])
    assert len(old)==len(pt)==1672 and len(skip)==13
    with ExitStack()as pool:
        pack={}
        for name in {r['inputs']for r in a['extra']}:
            assert sha(H/name)==(a['prior']|a['files'])[name]
            pack[name]=pool.enter_context(np.load(H/name,allow_pickle=False))
        for rec in a['extra']:
            assert rec['idx']==len(pt)
            loc=pack[rec['inputs']]['p'+str(rec['slot'])]
            assert len(loc)*2-1==rec['n']and np.isfinite(loc).all()
            old.append(rec);pt.append(loc)
    assert len(old)==len(pt)==1807
    eligible=load(H/'精细增量366.json')['selected']
    for r in load(H/'new_ground_agent/增量预审52.json')['extra']:
        if r['idx']not in eligible:continue
        q,_,segs=add.geometry(r)
        assert len(pt)==r['idx'] and segs==r['segments']and add.digest(q)==r['geometry_sha']
        pt.append(q[::2]);old.append(r)
    assert len(old)==len(pt)==1833 and len(eligible)==146
    assert all(old[i]['origin']!='JP' for i in eligible)
    cloud={tag:np.vstack(geometry(row)[:3])for tag,row in rows.items()}
    xv={k:cart(p) for k,p in cloud.items()}
    tree={k:cKDTree(x) for k,x in xv.items()}
    mesh={k:set(code68(x))for k,x in xv.items()};ll={k:set(lib.cells16(p))for k,p in cloud.items()}
    hit=[];gaps=[];other=[]
    for i,(r,points)in enumerate(zip(old,pt,strict=True)):
        xyz=cart(points)
        gap=min(float(t.query(xyz,distance_upper_bound=500000.)[0].min()) for t in tree.values())
        gaps.append(min(gap,500000.))
        reasons=[]
        if gap<=5100:reasons.append('gap')
        if any(not u.isdisjoint(code68(xyz))for u in mesh.values()):reasons.append('ecef')
        if any(not u.isdisjoint(lib.cells16(points))for u in ll.values()):reasons.append('cells')
        if r['key'].lower().startswith('hw-')or 'hokkaido' in key(r['key']+' '+r['group'])or any(r.get('raw')==v['raw']or key(r['key'])in v['family_keys']for v in rows.values()):reasons.append('family')
        if reasons:
            (hit if i<1672 or i in eligible else other).append(dict(i=i,key=r['key'],group=r['group'],why=reasons,metres=gaps[-1]))
    assert sum(r['group']=='growth340/JP'for r in other)==14
    legal=[];details=[]
    for j,s in enumerate(spec['splits'][:10]):
        assert s['area']=='full' and s['minimum_m']>5100
        tr=[i for i in s['train'] if i not in skip];ids=tr+eligible
        assert not {old[i]['group']for i in ids}&{old[i]['group']for i in s['test']}
        conflict=sorted({old[i]['group']for i in ids}&{r['group'] for r in hit})
        if not conflict:legal.append(j)
        details.append(dict(fold=j,count=len(ids),nearest=min(gaps[i] for i in ids),blocked=conflict))
    print(legal,len(hit),len(other),min(v['nearest']for v in details),flush=True)
    out=dict(rows=rows,allowed={tag:dict(legal=legal)for tag in rows},common=legal,folds=details,blocked=hit,off_training=other,skip=sorted(skip),space=SPACE140,extra=EXT,receipts=PIN,design=DES,code=sha(H/'space563.py'),sources={k:sha(H/k)for k in ('input224.py','new_ground_agent/load52.py','windows68.py','common87.py','space65.py','receipt557.py')})
    print(seal('space563.json',out))
if __name__=='__main__':spatial(get_sources())
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/catalog557.py

同文位置 后期/terrain_net_agent/collection557/catalog557.py

原文 SHA-256 6999b71930f00aa6cdcfb9b1d6706e1f6ad39cfd7eabb167492536592d172d27

~~~~~python
"""Hokkaido Wilds published category links only. Never save HTML copies."""
import json, re, time, sys
from urllib import robotparser
from urllib.parse import urlsplit
import requests
from lxml import html
from hashlib import sha256
from pathlib import Path
from inventory557 import HERE,SRC,LIB,BATCH,INDEX,DEST,PAPER,sha,save,PIN
HW="https://hokkaidowilds.org/"
ATTR="All content on the Hokkaido Wilds, unless stated otherwise, is now licensed under a Creative Commons Attribution-ShareAlike 4.0 license."
BYSA="https://creativecommons.org/licenses/by-sa/4.0/"
SRCROOT=HERE.parents[1]


def stock():
    assert __debug__ and HERE.name=="collection557"
    for p in (LIB,SRC,HERE,DEST):
        assert p.resolve()==p and not p.is_symlink() and not p.is_junction()
    assert json.loads((PAPER/"当前版本.json").read_bytes())["spec"]=="1.0.1"
    assert sha(LIB/"数据/SHA256SUMS.txt")==BATCH
    assert json.loads((LIB/"数据/VERSION.json").read_bytes())["状态"]=="已发布"
    stages=sorted(p for p in INDEX.iterdir() if p.is_dir() and p.name.isdigit())
    paths=[]
    pins={}
    for key in (list(PIN)[0],list(PIN)[2]):
        file=next(f for f in (q/Path(*Path(key).parts[1:]) for q in reversed(stages)) if f.exists())
        pins[file.name]=sha(file)
        paths.append(file)
    assert int(stages[-1].name)>=154
    return dict(stage=stages[-1].name,batch=BATCH,pins=pins),paths


def public_rows(p):
    with p.open(encoding="utf-8-sig") as f:
        for v in f:
            yield json.loads(v)


def clean(b):
    g=html.fromstring(b.decode("utf8"))
    for node in g.xpath("//script|//style|//noscript"):
        node.drop_tree()
    return g," ".join(g.text_content().split())


def published():
    root=SRC/"terrain-20261226-298"
    known=root/"credit.html"
    assert sha(known)=="e5646b0dc536bca8c0326cb40e594458c7b5eda84b586f8ee9cd9ee290563ad3"
    _,text=clean(known.read_bytes())
    assert ATTR in text and "credit the author of the content and hokkaidowilds.org" in text
    docs=SRCROOT/"供给查询302.json"
    assert sha(docs)=="27d8fbcffe59b544d69c14e266145d9f04b5054cf3b6c52a294e8f14f9c34c5c"
    records=json.loads(docs.read_bytes())
    paths={}
    site=SRC/"terrain-20261226-302"
    records["hike"]=dict(file="hike.html",url=HW+"hike",sha="d24a3d1ccc6cf2dc600af3be08eb3700c4c33c62b1d2559d341836859c16eda6")
    for label,r in records.items():
        page=(root if label=="hike" else site)/r["file"]
        assert sha(page)==r["sha"] and r["url"].startswith(HW)
        g,_=clean(page.read_bytes())
        for u in g.xpath("//a/@href"):
            if re.fullmatch(re.escape(HW)+r"(ski-touring/[a-z0-9-]+|hiking/dokuya-mine-snowshoeing)",u):
                paths[u.split("/")[-1]]=dict(url=u,ref=r["url"],ref_sha=r["sha"])
    assert len(paths)==24
    return paths


def permit(s,origin,urls):
    assert origin in [HW,"https://cyberjapandata.gsi.go.jp/","https://maps.gsi.go.jp/","https://www.gsi.go.jp/","https://www.digital.go.jp/"]
    assert all(u.startswith(origin) for u in urls)
    s.auth=lambda x:x
    with s.get(origin+"robots.txt",allow_redirects=False,timeout=(15,30)) as r:
        assert r.status_code in (200,404) and (r.status_code==404 or b"<html" not in r.content.lower())
        rules=robotparser.RobotFileParser()
        rules.parse(r.text.splitlines() if r.status_code==200 else [])
        assert all(rules.can_fetch("*",u) for u in urls)
    return max(5 if origin==HW else 2.5,rules.crawl_delay("*") or 0.)


def record(file,row):
    p=HERE/file
    assert p.resolve()==p and p.parent==HERE and p.suffix==".jsonl"
    with p.open("a",encoding="utf8") as f:
        f.write(json.dumps(row,ensure_ascii=False)+"\n")


def route(b):
    g,v=clean(b)
    links=g.xpath("//a/@href")
    title=[" ".join(h.text_content().split()) for h in g.xpath("//h1")]
    authors=sorted(set(" ".join(a.text_content().split()) for a in g.xpath("//a[@href]") if "/author/" in a.get("href") and a.text_content().strip()))
    gp=sorted(set(a.get("href")for a in g.xpath("//a[@href]")if " ".join(a.text_content().split())=="GPX"))
    allgp=sorted(set(u for u in links if re.fullmatch(re.escape(HW)+r"wp-content/uploads/20[0-9]{2}/[0-9]{2}/[-a-zA-Z0-9_.]+[.]gpx",u)))
    matching=sorted(set(a.get("href")for a in g.xpath("//a[@href]")if "route file download" in a.text_content()))
    ix=v.find("Distance")
    flags=re.findall("(?i).{0,60}(?:excluded from the|different license|not covered by|not licensed|not available for|all rights reserved).{0,60}",v)
    return dict(title=title,authors=authors,gpx=[u for u in gp if u in allgp],listed=allgp,
              link_match=bool(len(gp)==1 and gp[0] in matching),by_sa="CC BY-SA" in v and BYSA in links,
              author_intext=bool(len(authors)==1 and "by "+authors[0] in v),
              snippet=v[max(0,ix-175):ix+160] if ix>=0 else "",exceptions=flags)


def getpages(slugs):
    report,(sources,_)=stock()
    selected=published()
    prior={r["来源页"] for r in public_rows(sources)}
    known=set()
    journal=HERE/"页面557.jsonl"
    if journal.exists():
        known={json.loads(r)["url"]for r in journal.read_text("utf8").splitlines()}
    rows=[dict(selected[k],slug=k) for k in slugs]
    assert len({r["url"] for r in rows})==len(rows)<=12
    assert all(r["url"]not in prior|known for r in rows)
    with requests.Session() as s:
        gap=permit(s,HW,[x["url"] for x in rows])
        for row in rows:
            time.sleep(gap)
            try:
                with s.get(row["url"],stream=True,allow_redirects=False,timeout=(15,45)) as resp:
                    row["status"]=resp.status_code
                    if resp.status_code==200:
                        b=resp.raw.read(3500001,decode_content=True)
                        assert 500<=len(b)<=3500000
                        row.update(sha=sha256(b).hexdigest(),**route(b))
            except requests.RequestException as exc:
                row["error"]=type(exc).__name__
            record(journal.name,row)
            print(row["slug"],row.get("status",row.get("error")),len(row.get("gpx",[])),row.get("by_sa"),row.get("snippet","")[-190:],flush=True)
            if row.get("status") in (403,429,503):
                break


if __name__=="__main__":
    print(stock()[0])
    print(len(published()),flush=True)
    if sys.argv[1:2]==["--pages"]:
        getpages(sys.argv[2:])
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/coverage557.py

同文位置 后期/terrain_net_agent/collection557/coverage557.py

原文 SHA-256 029a115c044bba002fddfe9bd0e02279c7016692c0f3778230766fe2ae539484

~~~~~python
"""Check all GPX vertices and 10m support using only published GSI product coordinates."""
import terrain557 as t
from terrain557 import *

GRID.update({"5B":("dem5b_png",15),"5C":("dem5c_png",15)})
ORDER=("5A","5B","5C","10B")


def classify(points,kind,journal):
    tiles=products(points,kind)
    loaded={}
    for tag,r in tiles.items():
        a=journal.get(tag)
        if not a or "sha" not in a:
            continue
        assert all(a[k]==v for k,v in r.items())
        p=DEST/r["file"]
        assert sha(p)==a["sha"] and a["mime"]=="image/png"
        x,y=map(int,tag.split("_")[1:])
        loaded[x,y]=matrix(p.read_bytes())
    values=np.zeros(len(points))
    bad=np.zeros(len(points),dtype=bool)
    support={}
    for ix,w in corners(points,GRID[kind][1]):
        for x,y in set(map(tuple,ix//256)):
            mask=((ix[:,0]//256)==x)&((ix[:,1]//256)==y)
            if (x,y)not in loaded:
                bad[mask]=True
                continue
            zz=loaded[x,y][ix[mask,1]%256,ix[mask,0]%256]
            valid=np.isfinite(zz)
            bad[mask]|=~valid
            values[mask]+=zz*w[mask]
            key=f"DEM{kind}-z{GRID[kind][1]}_{x}_{y}"
            support[key]=support.get(key,0)+int(valid.sum())
    values[bad]=np.nan
    return values,support


def describe(r,xy,kind,journal):
    val,links=classify(xy,kind,journal)
    keep=np.isfinite(val)
    cap=r["vertices"]
    samples=r["stations"]
    tags=sorted(products(xy,kind))
    return dict(kind=kind,request=len(tags),saved=len(links),vertices=int(keep[:cap].sum()),
               dense=int(keep[cap:-samples].sum()),stations=int(keep[-samples:].sum()),full=bool(keep.all()),
               gains=links,unfilled=[k for k in tags if k not in links],
               failure=[(k,journal[k].get("status"),journal[k].get("error")) for k in tags if k in journal and "sha" not in journal[k]])


def coverage(quiet=False):
    j=archive()
    out={}
    for r,xy in routes():
        d={}
        for kind in ORDER:
            if not any(k in j for k in products(xy,kind)):
                continue
            entry=describe(r,xy,kind,j)
            if not quiet:
                print(r["slug"],kind,r["stations"],entry["stations"],entry["vertices"],entry["full"],entry["failure"][:1])
            d[kind]=entry
        out[r["slug"]]=d
    return out


if __name__=="__main__":
    gsi()
    c=coverage()
    if len(sys.argv)==3 and sys.argv[1]=="--supplement":
        kind=sys.argv[2]
        assert kind in ("5B","5C","10B")
        pending=[a for a,products0 in c.items() if not any(v["full"] for v in products0.values()) and kind not in products0]
        assert pending
        sys.argv[1]="--public"
        t.acquire(kind,pending)
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/fetch557.py

同文位置 后期/terrain_net_agent/collection557/fetch557.py

原文 SHA-256 0efb90603c0b4b0dfa20b6fa169519bacfb95299fac2645fd9a7716f38f7ec11

~~~~~python
"""New short Hokkaido public mountain GPX. No resampling of the stored original."""
from catalog557 import *
from inventory557 import SCOPE
import numpy as np
from lxml import etree
JOURNAL=HERE/"原线557.jsonl"
EVIDENCE=HERE/"页面557.jsonl"


def save_raw(name,b):
    assert 0<len(b)<8000001
    assert re.fullmatch("[a-zA-Z0-9_-]+[.](gpx|bin)",name) and not name.startswith(".")
    assert DEST.parent==SRC and DEST.resolve()==DEST and not DEST.is_junction() and not DEST.is_symlink()
    if not DEST.exists():
        DEST.mkdir(exist_ok=False)
    files=list(DEST.iterdir())
    assert all(p.is_file() and p.resolve()==p and not p.is_symlink() for p in files)
    assert sum(f.stat().st_size for f in files)+len(b)<=SCOPE
    f=DEST/name
    assert not f.exists() and f.resolve()==f and f.parent==DEST
    with f.open("xb") as s:
        s.write(b)
    h=sha(f)
    assert h==sha256(b).hexdigest()
    return h


def evidence():
    assert sha(EVIDENCE)=="a5e3473275a6f8e05c8a56e222b4db9419eeefe387a6526adb368cac203efa80"
    links=published()
    out=[]
    for line in EVIDENCE.read_text("utf8").splitlines():
        r=json.loads(line)
        assert all(r[k]==v for k,v in links[r["slug"]].items())
        assert r["status"]==200 and r["link_match"] and r["gpx"]==r["listed"]
        assert r["by_sa"] and r["author_intext"] and not r["exceptions"] and r["authors"]==["Rob Thomson"]
        u,=r["gpx"]
        title,=r["title"]
        assert re.fullmatch(re.escape(HW)+r"wp-content/uploads/20[0-9]{2}/[0-9]{2}/[-a-zA-Z0-9_]+[.]gpx",u)
        text=r["snippet"]
        m=re.search(r"([0-9]+(?:[.][0-9]+)?)kmDistance [0-9.]+ ?(?:hrs?|hours?)Time (\d+)mAscent",text)
        assert m,(r["slug"],text)
        if not 2<=float(m[1])<10:
            continue
        winter="Snowshoeing" in title
        assert ("Hokkaido Hiking" in text) if winter else ("Ski Touring" in text)
        out.append(dict(slug=r["slug"],sid="hw-"+r["slug"],file=u.split("/")[-1],origin=u,license=BYSA,author=r["authors"][0],
                 title=title,article=r["url"],article_sha=r["sha"],snippet=text,km=float(m[1]),gain=int(m[2]),
                 sport="雪鞋徒步" if winter else "山地滑雪巡游"))
    assert len(out)==8
    return out


def track(b):
    assert 500<len(b)<=8000000 and b"<!ENTITY" not in b.upper() and b"<!DOCTYPE" not in b.upper()
    t=etree.fromstring(b,etree.XMLParser(no_network=True,resolve_entities=False))
    assert etree.QName(t).localname=="gpx"
    names=t.findall(".//{*}trk/{*}name")
    segs=t.findall(".//{*}trkseg")
    assert len(segs)>0
    arrays=[]
    for seg in segs:
        p=np.array([(float(v.get("lon")),float(v.get("lat")))for v in seg.findall("{*}trkpt")])
        assert len(p)>1 and np.isfinite(p).all() and np.all((p>[139,41])&(p<[146,46]))
        arrays.append(p)
    edges=np.concatenate([dist(q) for q in arrays])
    return dict(internal=[a.text for a in names],segments=len(segs),vertices=sum(map(len,arrays)),
                km_actual=float(edges.sum())/1000,maxgap=float(edges.max())),arrays


def dist(p):
    lon,lat=np.radians(p.T)
    return 12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2))


def selected():
    snapshot,(ids,assets)=stock()
    plan=evidence()
    names={a["file"] for a in plan}
    assert len(names)==len(plan)
    links={r["origin"] for r in plan}
    keys={r["sid"] for r in plan}
    known=set()
    for r in public_rows(ids):
        assert r["下载地址"] not in links and r["来源编号"] not in keys
        known.add(r["路线摘要"])
    for r in public_rows(assets):
        assert r["来源"] not in links
        known.add(r["SHA256"])
    assert all(not next(SRC.glob("terrain-*/"+name),None) for name in names)
    assert not DEST.exists() and not JOURNAL.exists()
    return snapshot,known,plan


def fetch():
    snapshot,known,plan=selected()
    print(snapshot,len(plan),flush=True)
    if sys.argv[1:]!=["--official-gpx"]:
        return
    with requests.Session()as s:
        gap=permit(s,HW,[r["origin"] for r in plan])
        for row in plan:
            time.sleep(gap)
            try:
                with s.get(row["origin"],stream=True,allow_redirects=False,timeout=(15,45)) as resp:
                    row.update(status=resp.status_code,mime=resp.headers.get("Content-Type"))
                    if resp.status_code==200:
                        b=resp.raw.read(8000001,decode_content=True)
                        summary,_=track(b)
                        row.update(summary)
                        h=sha256(b).hexdigest()
                        if h in known:
                            row.update(skip="duplicate")
                        else:
                            row.update(sha=save_raw(row["file"],b),size=len(b))
                            known.add(h)
            except (requests.RequestException,etree.XMLSyntaxError,AssertionError,ValueError)as e:
                row.update(error=type(e).__name__)
            record(JOURNAL.name,row)
            print(row["slug"],row.get("status"),row.get("error"),row.get("segments"),row.get("km_actual"),row.get("maxgap"),flush=True)
            if row.get("status") in (403,429,503):
                break


if __name__=="__main__":
    fetch()
~~~~~
