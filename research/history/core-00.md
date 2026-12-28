# 通用实验和研究脚本 · 1

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 后期/细格登记174.md

原文 SHA-256 1a31ad82c71992c4f11d624826aa94c852f8e86dbd5f756a77a5c9f2a5a62070

~~~~~text
# PNRGCA 第 174 批单一地面异常的处理

IGN 第 56、944 格有 60 个非正常像元，复查返回完整 512² Float32 BIL 数据，但非有限、超出地面范围或无效值混合中有不能按产品约定解释的负值。整幅不入库，不用于测绘监督。仅 50819 Les landes de Mayrinhac 使用该格。其原始几何及四邻所需像元在局部横坐标 183 至 313、纵坐标 321 至 467 之内。

改用发布方同一 WMS 图层、同一像元边界与分辨率内覆盖该线的标准 256² 半幅响应，西南角对应原格相对东 128 格、北 256 格。按事先固定的最小 128 像元对齐规则取窗，不依据海拔、误差或模型。检查全幅无不明值、路线所有四邻均在内部且每个采样值有效。另复查原大格响应摘要并比较线上所用像元。线上全部位置必须有效且逐像元差不超过 0.001 米。若不满足，保留路线为待补证。只保存通过的原始响应，独立命名，禁止伪装成 512 格。不得由裁剪或填补得到替代原件。
~~~~~

## 后期/at570.py

原文 SHA-256 47661e04a462b4b5f807137a7db2160b315162bbe4c383612bc29d3050365378

~~~~~python
from us541 import *
from concurrent.futures import ThreadPoolExecutor
def pages():
 selected={'a0':['/rennen/alle-bewerbe/','/rennen/trail-hunt/'],'a2':['/de/distanzen/kitzsteinhorn-vertical-trail','/de/distanzen/kaprun-scenic-trail','/de/distanzen/mini-ggut'],'a10':['/de/vertical-race.html','/de/hk-sprint.html','/de/raiffeisen-team-trail.html'],'a11':['/s%C3%B6ller-zehner','/hohesalve-gipfelmarsch']}
 out={}
 for k,paths in selected.items():
  r=load(H/'供给查询568.json')[k];f=target397(568)/r['file'];assert f.resolve()==f and web.sha(f)==r['sha']
  links=[urljoin(r['url'],u)for u in html.fromstring(f.read_text('utf8')).xpath('//a/@href')]
  for i,path in enumerate(paths):
   u=urljoin(r['url'],path)
   assert u in links and u.startswith('https://')and urlsplit(u).hostname==urlsplit(r['url']).hostname
   out[k+'p'+str(i)]=u
 return out
if __name__=='__main__':
 docs=pages();print(len(docs),flush=True)
 if '--get'in sys.argv:
  assert not target397(570).exists() and not(H/'供给查询570.json').exists()
  web.input125=target397
  web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
  web.browse134(570,docs)
~~~~~

## 后期/bike179.py

原文 SHA-256 ced0d849d431524288ee0d893a6a170a5bf35c5ebce20572437a2f02ad97a6a0

~~~~~python
"""Geotrek cycling expansion from published official fields. No height, race metric or private data in selection."""
from index170 import group170
from frontier133 import *
from fetch40 import download
from concurrent.futures import ThreadPoolExecutor
PROVIDERS={179:(74,'IDF'),180:(28,'CEV'),181:(76,'ECR'),182:(102,'SBU'),183:(75,'AHP'),184:(38,'PYM'),185:(44,''),186:(170,'')}
ALLOWED={'VTT','Cyclo','Vélo de route','VTC','Randonnée VTT','Randonnée cyclo','VTTAE','Gravel','VTT / VTTAE'}
def docs179(n):
 src,prefix=PROVIDERS[n];root=44 if src==170 else src
 a=load(H/f'候选{root}.json');dir0=T/a['folder'];assert dir0.resolve().parent==T
 if src==170:
  meta=load(H/'目录续页170.json');a['doc']['index.json']=dict(sha=meta['second'],url=meta['link'])
 if root==44:a['agency']='Geotrek PNRGCA';a['source']='PNRGCA'
 data={}
 for name,doc in a['doc'].items():
  f=file((group170(170)if src==170 and name=='index.json'else dir0),name)
  assert sha(f)==doc['sha']
  if name in ['index.json','practice.json']:data[name]=load(f)['results']
 sport={str(r['id']):r['name']['fr']for r in data['practice.json']if r['name']['fr']in ALLOWED}
 a['sports']={k:'骑行'for k in sport}
 return a,data['index.json'],prefix,sport
def plan179():
 pos=old133()
 stock=registry87(61)
 pending=[v for n in [174,175]for v in load(H/f'候选{n}.json')['routes']]
 seen=[cart(np.array([v['point']]))[0]for v in pending]
 for n in PROVIDERS:
  a,entries,prefix,sport=docs179(n)
  items=list(fields133(pos,a,entries,prefix))
  for x in items:
   p,q=x['point'];tile=str(int(np.floor(p*10800/512)))+'_'+str(int(np.floor(q*10800/512)))
   x['stock']=('FR',tile)in stock
  ordered=sorted(items,key=lambda v:(not v['empty'],v['length']>10000,not v['stock'],-v['distance'],v['length']))
  selected=[];filenames=set();titles=set()
  for x in ordered:
   name=x['link'].split('/')[-1];p=cart(np.array([x['point']]))[0]
   if x['length']>19500 and not x['empty']:continue
   if not x['empty']and x['length']>13000 and x['distance']<500:continue
   if titles and (name in filenames or x['title']in titles):continue
   if seen and min(np.linalg.norm(p-v)for v in seen)<900:continue
   if n==184 and x['point'][0]<2.55:continue
   if n==181 and x['point'][0]>6.93:continue
   filenames.add(name);titles.add(x['title']);seen.append(p)
   selected.append(x)
   if len(selected)==20:break
  print(n,len(items),len(selected),sum(v['empty']for v in selected),sum(v['length']<10000 for v in selected),sum(v['stock']for v in selected),sport,flush=True)
  if selected:
   dest=H/f'候选{n}.json';assert not dest.exists()
   write(dest.name,dict(a,routes=selected,practice=sport,origin=PROVIDERS[n][0],script=sha(H/'bike179.py')))
def get179(n):
 a,entries,prefix,sp=docs179(n);info=load(H/f'候选{n}.json')
 assert info['script']==sha(H/'bike179.py')and info['doc']==a['doc']and info['practice']==sp
 table={r['id']:r for r in entries};pairs={}
 host=urlsplit(info['doc']['index.json']['url']).hostname
 for v in info['routes']:
  x=table[v['id']];u=v['link']
  assert x['practice']==v['sport']and sp[str(x['practice'])]in ALLOWED and x['name']['fr'].strip()==v['title']and x['gpx']==u
  assert v['key']==prefix+str(v['id'])and re.fullmatch('https://'+re.escape(host)+'/api/(fr|en)/treks/'+str(v['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
  pairs[u]=u.split('/')[-1]
 assert 0<len(pairs)==len(set(pairs.values()))==len(info['routes'])<=20
 download(group170(n),pairs,delay=3.2)
 print('received',n,len(list(group170(n).glob('*.gpx'))),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='plan':plan179()
 elif sys.argv[1]=='get':
  tasks=list(map(int,sys.argv[2:]))
  assert len(set(urlsplit(docs179(n)[0]['doc']['index.json']['url']).hostname for n in tasks))==len(tasks)
  with ThreadPoolExecutor(3)as pool:list(pool.map(get179,tasks))
~~~~~

## 后期/browse176.py

原文 SHA-256 22243c4b73a293b68a8a31e673b915e2e927b8d7a0f11f59f3e34a722c0d3cf8

~~~~~python
"""Official published walking route pages. No dynamic or authenticated content."""
from public171 import *
from urllib.parse import urlsplit,urljoin
def pages176():
 docs={'dmap':'https://datamap.gov.wales/','wales':'https://eryri.gov.wales/','bannau':'https://beacons-npa.gov.uk/','new':'https://www.gov.wales/','ea':'https://www.data.gov.uk/'}
 for name,n,src,suffix in [
 ('shin',172,'shin','/model-course/'),('michi',172,'michi','/sitemap/'),
 ('kodo',172,'kodo','/en/kumano-kodo/maps/'),('fuji',172,'fuji','/comparison-of-routes'),
 ('trail',171,'nt','/en_GB/trails/cleveland-way/route/'),
 ('pemb',171,'pemb','/things-to-do/walking-in-the-park/web-walks/')]:
  rec=web.load(web.H/f'供给查询{n}.json')[src];f=group170(n)/rec['file']
  assert web.sha(f)==rec['sha']
  dest=urljoin(rec['url'],suffix)
  assert dest in {urljoin(rec['url'],x)for x in web.html.fromstring(f.read_bytes()).xpath('//a/@href')}
  docs[name]=dest
 assert len(docs)==len({urlsplit(v).hostname for v in docs.values()})
 web.input125=group170
 web.browse134(176,docs)
if __name__=='__main__':pages176()
~~~~~

## 后期/bundle47.py

原文 SHA-256 70bc5c0ef22bd2c76e0d490785ddb5e0c9af693807531254f2634fff6c643621

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names='add44 audit47 base40 boot43 distance40 edge47 features41 features42 fetch40 fit41 fit42 fit43 fit45 official40 ridge45 scale46 summary40 surface45 survey40 usa40 usgs40'.split()
keep=[n+'.py' for n in names]+['设计'+str(i)+'.md' for i in range(40,48) if i!=44]
keep+='研究记录47.md 增量设计44.md 地表来源45.json 样本40.json 新增样本44.json 增量分组44.json 增量复核44.csv 扩样折45.json 家族复核43.csv 里程渠道复核43.csv 开发门槛47.csv NASA增量44.npz JAXA增量44.npz NASA锁44.json JAXA锁44.json 采集核对28.json 采集核对31.json 候选28.json 美国线索31.json 美国候选31.json'.split()
for tag in ['40','41','42','43','45','45扩样','46','47']:
 for s in ['对照','距离','升降','公告汇总','公告对照']:keep.append(s+tag+'.csv')
 keep.append('公告缺项'+tag+'.json')
 if tag!='40':keep.append('折参数'+tag+'.json')
for tag in ['45扩样原线','45扩样新增','46原线','47原线']:
 for s in ['距离','升降']:keep.append(s+tag+'.csv')
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单47.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单47.json'))
~~~~~

## 后期/bundle59.py

原文 SHA-256 728a01e951fe61e0a33739cb0f4c9cfa07296f84b241e0c5f0ab15c3d468bceb

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names='base40 distance40 features41 features42 fit41 fit42 fit43 fit45 ridge45 scale46 edge47 official40 fetch40 survey40 catalog40 directory44 portal45 tilt48 bend49 fit49 moment50 add51 pool52 fit52 aubrac51 aubrac53 add53 cap53 score53 fit54 native55 raster55 fit55 strip56 fit56 hold57 zone57 add58 geo58 conflict58 fit59 metric59 audit59'.split()
keep=[v+'.py'for v in names]+['设计'+str(k)+'.md'for k in (48,49,50,52,54,55,56,59)]
keep+='研究记录59.md 增量设计51.md 诊断53.md 扩样预留57.md 增量设计58.md 开发门槛59.csv 样本40.json 新增样本44.json 增量分组44.json 扩样折45.json 几何来源49.json 扩样折52.json 原生邻域55.json 断面56.json 首查断面56.json 物理边界53.csv 预留空间57.json 官方材料58.json 公告差异58.csv 日美距离58.csv Hardrock逐站58.csv 测距逐线59.csv 测距汇总59.csv 测距区间59.csv 采集核对44复核.json'.split()
for n in (51,53,58):
 keep+=[v+str(n)+'.json' for v in ['JAXA锁','NASA锁','增量分组','新增样本' if n!=58 else '回放样本']]
 keep+=['JAXA增量'+str(n)+'.npz','NASA增量'+str(n)+'.npz','增量复核'+str(n)+'.csv']
for n in (36,38,44):
 keep+=['候选'+str(n)+'.json','采集核对'+str(n)+'.json','逐点覆盖'+str(n)+'.csv']
for n in (62,63,64):keep+=['预选几何'+str(n)+'.json','候选'+str(n)+'.json']
for tag in ['48','49','50','52','54','55','56','59']:
 for s in ['对照','距离','升降','公告汇总','公告对照']:keep.append(s+tag+'.csv')
 keep.append('公告缺项'+tag+'.json')
 if tag!='48':
  keep.append('折参数'+tag+'.json')
  for s in ['距离','升降']:keep.append(s+tag+'原线.csv')
 if int(tag)>=52:
  for s in ['距离','升降']:keep.append(s+tag+'新增.csv')
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单59.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单59.json'))
~~~~~

## 后期/bundle64.py

原文 SHA-256 638324a8a18aa83c7836fd9df15e14633688876029fe22074085338aee17d56f

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names='base40 distance40 features41 features42 fit41 fit42 fit43 fit45 ridge45 scale46 edge47 official40 fetch40 survey40 catalog40 directory44 portal45 pool52 fit52 fit54 fit59 fit60 boot60 tails61 fit62 freeze63 engine63 parity63 cases63 stress63 speed63 shapes64 fit64 audit64 directory60 blob60 treks61 mdt61 original61 verified65 back64'.split()
keep=[n+'.py' for n in names]+['设计'+str(i)+'.md' for i in range(60,65)]
keep+='研究记录64.md 样本40.json 新增样本44.json 增量分组44.json 扩样折45.json 扩样折52.json 新增样本51.json 研究记录64.md 家族复核60.csv 成对复核60.csv 长尾交集60.csv 峰谷分解61.csv 工程倒序63.csv 工程复算63.json 工程权重63.json 工程样本63.json 工程扰动63.csv 工程汇总63.csv 投影复核63.csv 热缓存63.csv 坡形索引64.json 回查65至69.csv 折参数60折外.json 对照60折外.csv 开发门槛64.csv'.replace('51.json 研究记录64.md','51.json').split()
for n in range(65,70):
 keep.append('采集核对'+str(n)+'.json')
 if n<69:keep.append('候选'+str(n)+'.json')
keep.append('逐点覆盖69.csv')
for tag in ['60','62','63','64']:
 for s in ['对照','距离','升降','公告汇总','公告对照']:keep.append(s+tag+'.csv')
 keep.append('公告缺项'+tag+'.json')
 if tag!='63':
  keep.append('折参数'+tag+'.json')
  for s in ['距离','升降']:
   for e in ['原线','新增']:keep.append(s+tag+e+'.csv')
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单64.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单64.json'))
~~~~~

## 后期/bundle69.py

原文 SHA-256 6126af7edcf403793495d8e8a14807f1a8049f9e6cefc5797b75549d1bb4e6a1

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names='base40 baseline65 cases63 check66 check67 check68 compare66 distance40 engine63 engineering69 eval66 eval67 eval68 features41 features42 fit41 fit42 fit43 fit45 fit54 fit59 fit60 fit62 fit64 fit66 fit67 fit68 gates69 geo58 hard69 legacy66 metric69 network66 network67 network68 official40 paired68 parity63 pool52 profile66 profile67 replay69 ridge45 space65 split65 stress63 stress69 survey68 tiles67 windows68 compact69 repeat65 repeat69 audit69 inspect69 forward69 shapes64 freeze63 native55'.split()
keep=[n+'.py'for n in names]+'剖面网络对照设计65.md 设计66.md 设计67.md 设计68.md 设计69.md 研究记录69.md 复算69.md 空间冻结65.json 固定困难65.csv 样本40.json development40.npz 新增样本44.json extra44.npz 新增样本51.json extra51.npz 扩样折52.json 长尾交集60.csv 对照60折外.csv 工程样本63.json 工程权重63.json 设计63.md 折参数59.json 工程扰动63.csv 工程汇总63.csv 工程倒序63.csv 基线复核66.csv 既有剖面66.npz 基线冻结66.json 二维索引67.json surface67.npy 原生邻域55.json native55.npy fraction55.npy 地面窗口来源68.json 窗口68.npz 窗口冻结68.json 窗口隔离68.csv 窗口逐线68.csv 测距逐线59.csv 复训一致69.csv 逐点复算69.txt 里程逐线69.csv 里程汇总69.csv 官方证据69.csv 困难逐线69.csv 困难分块69.csv 困难汇总69.csv 开发预检69.csv 网络总表69.csv 区域对比69.csv 分层明细69.csv 配对差异69.csv 工程倒序69.csv 工程扰动69.csv 工程汇总69.csv 扰动全表69.csv 工程冻结69.json 工程复算69.json'.split()
for name in ['66end','66residual','67end','67residual','68end','68residual']:
 for ext in ['.npz','.json']:keep.append('工程网络'+name+ext)
for tag in ['66legacy']+[n+'s'+str(seed)for seed in (4231,4321,4379)for n in ('65','66end','66residual','67end','67residual','68end','68residual')]:
 for s in ['对照','距离','升降','公告汇总','公告对照']:keep.append(s+tag+'.csv')
 keep.append('公告缺项'+tag+'.json')
 if tag=='66legacy':continue
 keep+=['剖面'+tag+'.npz','同折比较'+tag+'.csv']
 if tag.startswith('65'):
  keep.append('冻结'+tag+'.json')
  for j in range(17):keep.append(f'局部{tag}_{j}.json')
 else:
  keep+=['网络冻结'+tag+'.json','预测冻结'+tag+'.json','核验'+tag+'.csv']
  for j in range(17):keep+=[f'参数{tag}_{j}.npz',f'参数{tag}_{j}.json']
  if tag[:2]in ['67','68']:keep.append('同折比较'+tag+'对'+str(int(tag[:2])-1)+tag[2:]+'.csv')
if '--check' in sys.argv:
 import ast
 missing=[f for f in keep if not(p/f).is_file()];print('missing',missing)
 for name in names:
  if not(p/(name+'.py')).is_file():continue
  tree=ast.parse((p/(name+'.py')).read_bytes())
  for n in ast.walk(tree):
   if isinstance(n,ast.ImportFrom) and n.module not in names and (p/(n.module+'.py')).exists():print('module',name,n.module)
 sys.exit(bool(missing))
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单69.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单69.json'))
~~~~~

## 后期/bundle72.py

原文 SHA-256 c837b1a263646772af5b83fafc1b90e9cb2d9552789a5bfecaa14a5112db047e

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
past=dest.parent/'1.5.0研究-15'
assert sha(past/'研究清单69.json')=='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'
before=load_old=json.loads((past/'研究清单69.json').read_bytes())
names='ref70 more70 sensitivity70 knees70 shape70 phase70 view70 checkview70 isolate71 predict71 grade71 origin71 cliffs71 compare72 transfer72 audit72 receipt71 receipt74 parts71 checksea72 fetch40 survey40 catalog40 usa40 usgs40 usa77 ref77 uswalk75 america74 west54 dirs74 short74 portal45 back64'.split()
keep=[n+'.py'for n in names]+'设计70.md 设计71.md 隔离细则71.md 设计72.md 研究记录72.md 复算72.md view70.html 困难路线剖面70.html 界面检查70.json 地面原线70.npz 地面偏移70.npz 地面原线索引70.json 补充原线70.npz 补充偏移70.npz 补充索引70.json 尺度覆盖70.csv 尺度补查70.csv 尺度汇总70.csv 尺度逐线70.csv 峰谷反例70.csv 峰谷汇总70.csv 峰谷逐线70.csv 稳定分解70.csv 稳定归因70.csv 等量逐线70.csv 等量汇总70.csv 等量缺失70.json 分组冻结71.json 增量地面71.npz 增量来源71.csv 增量汇总71.csv 增量空间71.csv 增量评分71.json 增量逐线71.csv 增量隔离71.csv 栅格参照71.npz 测绘分歧71.csv 测绘分歧剖面71.csv 测绘分歧块71.csv 同源分块71.csv 同源汇总71.csv 同源逐线71.csv 岸线缺值72.json 路径核对71.json 单源对照72.csv 单源总冻结72.json 单源评分72.json 单源逐线72.csv 回放设计72.json NASA公告汇总72.csv NASA公告逐线72.csv 美国候选77.json'.split()
for i in range(17):keep+=[f'单源预测72_{i}.'+e for e in ['npz','csv','json']]
for n in ['回查69至70','回查71至73','回查74至77']:keep+=[n+'.csv',n+'.json']
for label in ['JAXA','NASA']:keep+=[label+x for x in ['回放71.npz','回放冻结71.json','正反71.csv']]
for n in range(69,78):keep+=[f'采集核对{n}.json',f'逐点覆盖{n}.csv']
for n in range(74,77):keep+=[f'候选{n}.json',f'目录{n}.json']
if '--check' in sys.argv:
 import ast
 missing=[f for f in keep if not(p/f).is_file()];print('missing',missing)
 for name in names:
  if not(p/(name+'.py')).is_file():continue
  tree=ast.parse((p/(name+'.py')).read_bytes())
  for n in ast.walk(tree):
   imports=[n.module] if isinstance(n,ast.ImportFrom) else [a.name for a in n.names] if isinstance(n,ast.Import) else []
   for mod in imports:
    if mod and mod not in names and mod+'.py' not in before and (p/(mod+'.py')).exists():print('module',name,mod)
 sys.exit(bool(missing))
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单72.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单72.json'))
~~~~~

## 后期/bundle77.py

原文 SHA-256 81f61c391ecd304ced7a1da11590c734a9abc63317db82feb63a33ceab6380de

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
past=dest.parent/'1.5.0研究-15'
assert sha(past/'研究清单69.json')=='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'
before=json.loads((past/'研究清单69.json').read_bytes())
d16=dest.parent/'1.5.0研究-16'
assert sha(d16/'研究清单72.json')=='45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'
before.update(json.loads((d16/'研究清单72.json').read_bytes()))
names='class73 wood73 grade74 isolate74 predict74 bend75 grade77 predict77 split77 public78 course79 day80 gpx80 ref80 forest80 cover80 world81 partial81 pixels81 blocks81 verify81 pages83 short83 ref83 plans83 attach84 scan84 support77 audit77 raw77'.split()
keep=[n+'.py'for n in names]+'设计73.md 分段方法73.md 设计74.md 预测设计74.md 设计75.md 设计77.md 规划线检验83.md 研究记录77.md 复算77.md 图块选择73.json 地表来源73.json 完整图幅复核73.json 树木比例73.npz 树木覆盖73.csv 覆盖记录73.json 美国分组74.csv 美国隔离74.csv 一致位置75.npz 一致判定75.json 一致汇总75.csv 弯曲配对75.csv 日本来源77.json 日本测绘对应77.csv 日本空间77.csv 日本纳入77.csv 日本逐点覆盖77.csv 日本重合77.csv 日本补图候选84.json 新增一致逐线77.csv 新增一致汇总77.csv 新增一致位置77.npz 新增一致复核77.json 公源目录78b.json 公源目录79b.json 公源目录80.json 公源目录80L.json 异版公告80.csv 规划版公告83.csv 规划线对照83.csv 规划线地面83.npz 规划线结果83.json'.split()
for n in ['80','83']:keep+=[a+n+s for a,s in [('采集核对','.json'),('逐点覆盖','.csv'),('原版候选','.json'),('回查'+n+'至','.csv'),('回查'+n+'至','.json')]]
for n in ['73','74']:keep+=['原始局部分块'+n+'.npz']+[s+n+'.csv'for s in ['覆盖分块','覆盖汇总','覆盖近邻','覆盖逐线','覆盖配对','配对归因']]
for label,n in [('美国','74'),('日本','77'),('规划','83')]:
 keep+=[label+tag+n+'.json'for tag in ['回放方案','两源冻结']]
 if n!='83':
  keep+=[label+tag+n+'.json'for tag in ['分组冻结','回放结果']]+[label+'地面'+n+'.npz']+[label+tag+n+'.csv'for tag in ['地面','逐线','汇总']]
 for dem in ('JAXA','NASA'):keep+=[dem+label+n+'.'+s for s in ['json','npz','csv']]
if '--check' in sys.argv:
 import ast
 missing=[f for f in keep if not(p/f).is_file()];print('missing',missing)
 for name in names:
  if not(p/(name+'.py')).is_file():continue
  tree=ast.parse((p/(name+'.py')).read_bytes())
  for n in ast.walk(tree):
   imports=[n.module] if isinstance(n,ast.ImportFrom) else [a.name for a in n.names] if isinstance(n,ast.Import) else []
   for mod in imports:
    if mod and mod not in names and mod+'.py' not in before and (p/(mod+'.py')).exists():print('module',name,mod)
 sys.exit(bool(missing))
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单77.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单77.json'))
~~~~~

## 后期/bundle78.py

原文 SHA-256 a646a82fdbb30fb5a5a438cd76b864e3751f834006504e59f30579d6d501ef3c

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
keep='部署试验78.md 分折移植78.md 离线验证78.md build78.ps1 native78.cpp verify78.cpp cnn78.hpp context78.hpp local78.hpp math78.hpp prior78.hpp weights78.hpp legacy78.hpp CMakeLists.txt export78.py truth78.py parity78.py bench78.py smoke78.py nativecheck78.py audit78.py 离线样本78.json 工程期望78.npz 嵌入历史78.json 嵌入全链78.json 边界结果78.json 实现逐条78.csv 反向逐条78.csv 核对结果78.json 全程计时78.csv 全程基准78.csv 全程验收78.json JAXA移植复核78.csv JAXA移植复核78.json NASA移植复核78.csv NASA移植复核78.json'.split()
def source(k):return p/'cpu78'/k if k=='CMakeLists.txt'else p/k
assert len(set(keep))==len(keep)
for k in keep:
 f=source(k);assert f.resolve()==f and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(source(k)) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum(source(k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with source(k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'离线清单78.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'离线清单78.json'))
~~~~~

## 后期/bundle80.py

原文 SHA-256 94aec2008de8186ac9e5bb9f7493c2f43f0d16b4056ba4fe70adaa575263e261

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
past=dest.parent/'1.5.0研究-15'
assert sha(past/'研究清单69.json')=='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'
before=json.loads((past/'研究清单69.json').read_bytes())
d16=dest.parent/'1.5.0研究-16'
assert sha(d16/'研究清单72.json')=='45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'
before.update(json.loads((d16/'研究清单72.json').read_bytes()))
d17=dest.parent/'1.5.0研究-17'
assert sha(d17/'研究清单77.json')=='35fcd89f2b6a4be1fc78f6415d14a96d6de82832e081c06fef366f3f1d1f9413'
before.update(json.loads((d17/'研究清单77.json').read_bytes()))
names='split76 inner76 profile76 network76 check76 model76 fit76 probe76 forward76 stress76 grade76 repeat76 external79 compare79 bounds80 audit76 audit80 view80 checkview80 sites85 directory85 open89 gpx89 link91 evidence92 short93 split96 lake96 short81 station82 factor83 nominal84 audit84 inspect84 checkinspect84 assemble84 sites98 directory98 short102 isolate102 predict102'.split()
keep=[n+'.py'for n in names]+'设计76.md 外部复核79.md 可达误差80.md 短线复核96.md 研究记录80.md 复算80.md 内层划分76.json 内层总冻结76.json 空间复核76.csv 合成验证76.json 基线兼容76.json 训练冻结76.json 卷积权重冻结76.json 回放方案76.json 两源总冻结76.json 确定复现76.json 新旧逐线76.csv 评分起点76.json 开发验收76.csv 新增总览76.csv 开发分层76.csv 同组对照76.csv 评分结果76.json 工程倒序76.csv 工程扰动76.csv 工程汇总76.csv 扰动全表76.csv 工程复算76.json 外部输入79.json 外部两源冻结79.json 新增网络逐线79.csv 新增网络汇总79.csv 新增网络比较79.csv 新增网络结果79.json 可达逐线80.csv 可达汇总80.csv 困难分块80.csv 困难贡献80.csv 可达结果80.json view80.html 困难路线归因80.html 界面检查80.json 公开步道入口85.json 目录86.json 目录87.json 目录88.json 开放目录89.json 公开原件清单90.json 公开原件清单91.json 服务核对92.json 候选96.json 采集核对96.json 逐点覆盖96.csv 回查96至96.json 回查96至96.csv 短线分组96.json 短线方案96.json 短线两源冻结96.json 短线明细96.csv 短线假设96.csv 短线参考96.npz 短线复核结果96.json'.split()
keep+='短线迁移81.md 采样归因82.md 布站因素83.md 局部步长84.md 布站分解82.csv 布站汇总82.csv 半步相位82.csv 布站核对82.json 布站各态83.csv 布站次序83.csv 布站三因83.csv 布站分项83.csv 布站判定83.json 名义步距84.csv 步距逐线84.csv 步距对比84.csv 步距核对84.json 公开步道入口98.json 目录99.json 目录100.json 目录101.json 候选102.json 采集核对102.json 逐点覆盖102.csv 回查102至102.json 回查102至102.csv 增量复核102.md 新增隔离102.csv 新增成员102.csv 增量分折102.json 短线参考102.npz'.split()
for n in (81,102):
 keep+=[f'短线方案{n}.json',f'短线两源冻结{n}.json',f'短线明细{n}.csv',f'短线假设{n}.csv',f'短线复核结果{n}.json']
for j in range(115):keep+=[f'内层先验76_{j}.'+x for x in ['npz','json']]
for seed in [4231,4321,4379]:
 for arm in 'CS':
  tag='76'+arm+'s'+str(seed)
  for j in range(18 if seed==4231 else 17):
   keep+=[('工程'if j==17 else'')+'卷积'+tag+'_'+str(j)+'.'+x for x in ['npz','json']]
  keep+=[v+tag+'.csv'for v in ['对照','同折比较']]
for lab in ('JAXA','NASA'):
 keep+=[lab+e for e in ['整线冻结76.json','对照公告76.csv','公告汇总76.csv']]
 for s in [f'整线76_{j}' for j in range(17)]+['外部79','短线96','短线81','短线102']:
  keep+=[lab+s+'.'+x for x in ['npz','csv','json']]
if '--check' in sys.argv:
 import ast
 missing=[f for f in keep if not(p/f).is_file()];print('missing',missing)
 for name in names:
  if not(p/(name+'.py')).is_file():continue
  tree=ast.parse((p/(name+'.py')).read_bytes())
  for n in ast.walk(tree):
   imports=[n.module] if isinstance(n,ast.ImportFrom) else [a.name for a in n.names] if isinstance(n,ast.Import) else []
   for mod in imports:
    if mod and mod not in names and mod+'.py' not in before and (p/(mod+'.py')).exists():print('module',name,mod)
 sys.exit(bool(missing))
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单80.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单80.json'))
~~~~~

## 后期/bundle86.py

原文 SHA-256 661af6f661d34891cb7f72287bade4c8caf83f870aeff37341f1d87b576d7ea1

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
past=dest.parent/'1.5.0研究-15'
assert sha(past/'研究清单69.json')=='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'
before=json.loads((past/'研究清单69.json').read_bytes())
d16=dest.parent/'1.5.0研究-16'
assert sha(d16/'研究清单72.json')=='45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'
before.update(json.loads((d16/'研究清单72.json').read_bytes()))
d17=dest.parent/'1.5.0研究-17'
assert sha(d17/'研究清单77.json')=='35fcd89f2b6a4be1fc78f6415d14a96d6de82832e081c06fef366f3f1d1f9413'
before.update(json.loads((d17/'研究清单77.json').read_bytes()))
d18=dest.parent/'1.5.0研究-18'
assert sha(d18/'研究清单80.json')=='d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b'
assert not dest.exists() and __debug__
keep="""转折分解85.md 积分更正85.md 幅度核验86.md 研究记录86.md 复算86.md
flow85.py testflow85.py reader85.py judge85.py heights86.py mean86.py audit86.py recheck85.py evidence86.py reproduce86.py
积分方案85.json 积分明细冻结85.json 误差贡献85.csv 困难位置85.csv 转折汇总85.csv 转折判定85.json 首次中断85.json 空目录复算85.json
幅度方案86.json 幅度明细冻结86.json 幅度逐线86.csv 幅度困难86.csv 幅度汇总86.csv 幅度判定86.json
mdtretry103.py catalog104.py catalog105.py catalog106.py product107.py
西班牙库存103.json 西班牙入口104.json 西班牙接续105.json 西班牙产品106.json 西班牙产品入口107.json""".split()
fixed={"积分方案85.json":"310bc5e28fd9a0c88149d50cbea815d71481c7604514b82e35b49154e555af3c","积分明细冻结85.json":"8d4f4e35bd56fa0647142beb85ce0d924f2f13e0256f0686ed88afcf6db12365","转折判定85.json":"707c5bf750916b6895e34d65dd7b3c2c5c2d6a698c7896457b1794b297ccaaad","幅度方案86.json":"5f0c9a76096c2846f03d1df8b70e7348d9a0e5a0e0a19728ba1e6afcef66c69b","幅度明细冻结86.json":"6c05da9ff7f94550f31291137ee97f0561dc225a709f653c802ddd6e9ec2b60e","幅度判定86.json":"7b3a3d5fff6225a49bfecd9da781da073c3a8e4eff55b3226bb3b513b572f2d8"}
for name,h in fixed.items():
 assert sha(p/name)==h
 for member,code in json.loads((p/name).read_bytes())['files'].items():
  assert member in keep and sha(p/member)==code,member
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve()==f and f.parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'研究清单86.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'研究清单86.json'))
~~~~~

## 后期/bundle90.py

原文 SHA-256 f350dcbb3bc95326cc8bf453e6c3139dc1328f5aa89d7e227d8ef8f73e0e8024

~~~~~python
"""Assemble only the finite 87-90 experiment. No route sources, production or global index changes."""
from reproduce90 import *
import re
def preflight():
 names="""common87.py grid87.py score87.py 设计87.md 空间保护87.json 来源87.json 覆盖87.csv 曲线87.npz 逐线87.csv 分组87.csv 配对87.csv
 scale88.py judge88.py 设计88.md 逐尺度88.csv 位置88.csv 尺度分组88.csv 尺度判据88.csv 判定88.json
 设计89.md terrain89.py net89.py fit89.py check89.py model89.py 单测89.json 训练冻结89.json 权重冻结89.json 训练记录89.csv
 forward90.py stress90.py grade90.py audit90.py reproduce90.py""".split()
 for pat in ['形状89[KG]s*_*.*','*90.csv','*90.json','JAXA整线90_*.*','NASA整线90_*.*','对照89*.csv','同折比较89*.csv']:
  names.extend(f.name for f in HERE.glob(pat)if not f.name.startswith(('内层先验','公开原件')))
 assert len(set(names))==len(names)and sum(n.startswith('形状89')for n in names)==208 and sum('整线90_'in n for n in names)==102
 return names
def bundle(folder,tag,names,key=None):
 dest=STUDY/f'1.5.0研究-{folder}'
 assert __debug__ and dest.resolve()==dest and not dest.exists()and dest.parent.is_dir()
 names=sorted(names);assert len(names)==len(set(names))
 for k in names:
  src=HERE/k;assert src.resolve()==src and src.parent==HERE and src.is_file(),k
  if k.endswith('.py'):compile(src.read_bytes(),k,'exec')
  if k.endswith('.md'):
   for ref in re.findall(r'\]\(([^)]+)\)',src.read_text('utf8')):assert ref in names or (dest/ref).resolve().is_relative_to(STUDY)and (dest/ref).resolve().is_file(),(k,ref)
 m={k:digest(HERE/k)for k in names}
 body=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(body).hexdigest()
 print(len(m),sum((HERE/k).stat().st_size for k in m),h)
 if key is not None:
  assert key==h
  dest.mkdir()
  prepare({k:(HERE/k,v)for k,v in m.items()},dest,lambda k:True)
  with (dest/f'研究清单{tag}.json').open('xb')as f:f.write(body)
  assert digest(dest/f'研究清单{tag}.json')==h
  print('saved',len(m)+1,h)
if __name__=='__main__':
 names=preflight()
 previous=source_files(PREVIOUS)
 assert not set(previous)&set(names)
 if '--test'in sys.argv:
  execute(previous|{k:(HERE/k,digest(HERE/k))for k in names},sys.argv[2],'full',set(names))
  sys.exit()
 assert digest(HERE/'复核结果90.json')=='8d1354b1611460938bfab4d59f305437101bd8aa7b421cba91a0a8a6e1d54769'
 bundle(20,90,names+['研究记录90.md','复算90.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle92.py

原文 SHA-256 a1aced86e2e7247bb3d84f601d032bb0fc0e95d99c58dfe8dc391ff26c3e8fa2

~~~~~python
"""Freeze the enlargement and comparison. Excludes public originals and diagnostic terrain layers."""
from reproduce92 import *
from bundle90 import bundle
def members92():
 names="""扩样登记108.md 补边登记124.md 设计91.md batch108.py survey108.py rasters108.py cohort108.py receipt108.py admit108.py score108.py halo124.py score124.py
 扩样清单108.csv 历史相交108.csv 新线相交108.csv 空间检查108.csv 扩样空间冻结108.json 回查108至113.csv 回查108至113.json 回查108至124.csv 回查108至124.json 格网取回112.jsonl 格网取回118.jsonl 跨图幅复核124.json
 space91.py verify91.py fit91.py forward92.py stress92.py grade92.py audit92.py reproduce92.py
 空间冻结91.json 空间检查91.csv 首折复算91.json 训练登记91.json 训练记录91.csv 权重冻结91.json
 两源总冻结92.json 回放方案92.json 评分起点92.json 评分结果92.json 工程复算92.json 独立复算92.json""".split()
 for n in (108,109,110,111,112,113,115,116,117,118,122,123,124):
  names += [f'候选{n}.json',f'采集核对{n}.json',f'逐点覆盖{n}.csv']
 for pat in ['新增单源*113.*','新增双源*113.*','新增监督113*','新增单源*124*','新增双源*124*','新增监督124*','广度91[CE]*.json','对照91*.csv','同折比较91*.csv','JAXA广度92_*.*','NASA广度92_*.*','*92.csv']:
  names.extend(q.name for q in HOME.glob(pat))
 assert len(set(names))==len(names)
 assert sum('广度92'in k for k in names)==162 and sum(k.startswith('广度91')for k in names)==164
 assert digest(HOME/'独立复算92.json')=='d965814b7345936c7e1c9ac8ed7a4d19e0d6bcaafb9b9f42a42185216e93f5c8'
 return names
if __name__=='__main__':
 names=members92()
 old=source_files(PRE92)
 assert not set(names)&set(old),set(names)&set(old)
 if '--test'in sys.argv:
  execute92(old|{k:(HOME/k,digest(HOME/k))for k in names},sys.argv[2],'raw',set(names))
 else:bundle(21,92,names+['研究记录92.md','复算92.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle97.py

原文 SHA-256 4ce0ecf4aba12752fa335384f31abc1941eb52b98fee6dcba012a766f0eb8ce2

~~~~~python
from reproduce97 import *
from bundle90 import bundle
def members():
 names="""设计95.md 设计96.md 设计97.md stock95.py sample95.py diagnose95.py signal96.py judge96.py reference97.py judge97.py reproduce97.py
 法国测绘库存95.csv 定位逐线95.csv 定位扰动95.csv 定位保护95.csv 定位冻结95.json 定位判别95.csv 定位失误95.csv 定位相关95.csv 定位判据95.json
 坡向分数96.csv 坡向冻结96.json 坡向逐线96.csv 坡向判别96.csv 坡向判据96.json
 测绘配对97.csv 测绘翻转97.csv 测绘冻结97.json 测绘差异97.csv 测绘对照97.csv 测绘判据97.json""".split()
 assert len(names)==len(set(names))
 return names
if __name__=='__main__':
 names=members();old=source_files(PRE97)
 assert not set(old)&set(names)
 if '--test'in sys.argv:
  run97(old|{k:(H23/k,digest(H23/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(23,97,names+['研究记录97.md','复算97.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle98.py

原文 SHA-256 be09982dbec23231ca0c466586b5e0aec90a080a771c43efc2eb11205361fae6

~~~~~python
from reproduce98 import *
from bundle90 import bundle
def members():
 return """设计98.md plan98.py compare98.py json98.py index170.py frontier133.py public125.py reproduce98.py 法国高程图层187.json 格网配对登记98.json 细图回查98.json 同图五组98.npz 同图坐标98.csv 同图分辨率98.csv 同图汇总98.csv 同图细化判据98.json""".split()
if __name__=='__main__':
 names=members();old=source_files(PRE98)
 assert len(names)==len(set(names))and not set(old)&set(names)
 if '--test'in sys.argv:
  run98(old|{k:(H24/k,digest(H24/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(24,98,names+['研究记录98.md','复算98.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle100.py

原文 SHA-256 119487f394f92efbbd087fbdc3330ac5c5b7d8356d6c038bc20ec96a7c762c6d

~~~~~python
from reproduce100 import *
from bundle90 import bundle
from json import loads
def members100(old):
 names="""csdi146.py forward99.py frontier133.py hk148.py hkget149.py hkincrement150.py hklines147.py hkplan149.py hkreceipt150.py hksupply149.py hktile149.py index170.py public125.py receipt99.py score100.py space93.py space99.py
 设计93.md 香港线源147.json 官方单线148.json 政府步道许可145.json 香港目录146.json 公共开放依据144.json 香港勘查149.json 空间冻结99.json 两类汇总冻结100.json 增补监督100.json reproduce100.py""".split()
 names.extend(f'政府原线核对{n}.json'for n in range(148,155))
 names.extend(loads((H25/'空间冻结99.json').read_bytes())['scripts'])
 names.extend(loads((H25/'增补监督100.json').read_bytes())['files'])
 for n,nums in LIST100.items():
  names.extend(f'逐点覆盖{x}.csv'for x in nums)
  names.extend([f'{k}99_{n}.{v}'for k in ['原线冻结','两类回查']for v in ['csv','json']])
  names.extend(f'{lab}两类99_{n}.npz'for lab in ['JAXA','NASA'])
 for k in set(old)&set(names):assert digest(H25/k)==old[k][1]
 return sorted(set(names)-set(old))
if __name__=='__main__':
 old=source_files(PRE104);names=members100(old)
 if '--test'in sys.argv:
  run100(old|{k:(H25/k,digest(H25/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(25,100,names+['研究记录100.md','复算100.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle104.py

原文 SHA-256 8aaa919949fb3105d49e44bf403b6ac66a1fb07a7efbbcd3b3581318c7974f00

~~~~~python
from reproduce104 import *
from bundle90 import bundle
from json import loads
def members():
 names="""设计101.md 设计102.md 设计104.md mechanism101.py judge101.py control102.py fit102.py forward103.py grade103.py stress103.py audit103.py bearing104.py estimate104.py reproduce104.py
 采样复核101.json 采样判据101.json 采样结论101.csv 采样组合101.csv 采样成分101.csv
 训练登记102.json 权重冻结102.json 首折证明102.json 训练记录102.csv
 回放方案103.json 两源总冻结103.json JAXA原线冻结103.json NASA原线冻结103.json
 工程倒序103.csv 工程扰动103.csv 工程汇总103.csv 扰动全表103.csv 工程复算103.json
 评分结果103.json 独立复算103.json 几何判定104.json""".split()
 for k in ['权重冻结102.json','评分结果103.json','评分起点103.json','几何判定104.json']:
  names.extend(loads((H26/k).read_bytes())['files'])
 for lab in ['JAXA','NASA']:
  for j in range(17):
   for ext in ['npz','json','csv']:names.append(lab+f'原线103_{j}.'+ext)
 assert len(names)==len(set(names))
 return names
if __name__=='__main__':
 names=members();old=source_files(PRE104)
 assert not set(old)&set(names),set(old)&set(names)
 if '--test'in sys.argv:
  run104(old|{k:(H26/k,digest(H26/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(26,104,names+['研究记录104.md','复算104.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle111.py

原文 SHA-256 c01c811aae4dd7c719daf8ade11d15395718b2bc4f928f408997ff8fd252ee55

~~~~~python
from reproduce111 import *
from bundle90 import bundle
def members111():
 names="""设计109.md 插点初检109.md insert109.py pilot109.py recheck109.py judge109.py trace109.py 内部插点109.csv 插点几何109.csv 插点回放109.json 插点稳定109.csv 插点位置109.csv 插点例外109.csv 插点判定109.json
 设计110.md density110.py correct110.py forward110.py grade110.py 原件点距110.csv 读取前点距110.csv 回放清单110.json 插点双源110.json 插点测绘110.json 插点测绘分组110.csv 插点测绘逐线110.csv 插点等价检查110.csv
 设计111.md numeric111.py replay111.py 单调复核111.json 数值插点111.csv 数值反向111.csv 数值全表111.csv 数值对照111.csv 数值分支111.csv 数值改变111.csv reproduce111.py""".split()
 for lab in ['JAXA','NASA']:
  names.extend(lab+k for k in ['冻结插点110.json','插点计算110.csv','插点剖面110.npz'])
 return names
if __name__=='__main__':
 names=members111();old=source_files(PRE111)
 assert not set(old)&set(names),set(old)&set(names)
 if '--test'in sys.argv:
  run111(old|{k:(H27/k,digest(H27/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(27,111,names+['研究记录111.md','复算111.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle114.py

原文 SHA-256 7dae71a6d7ccae07b2799d456a6288f160b018f5b40c059d1e7b61513a547209

~~~~~python
from reproduce114 import *
from bundle90 import bundle
import json
def members114():
 names="""设计112.md 设计113.md 设计114.md match112.py forward112.py grade112.py length113.py grade113.py terrain114.py judge114.py reproduce114.py 因子封存112.json 里程双源113.json""".split()
 for doc in ['因子判定112.json','里程判定113.json','测绘对照114.json','地面判定114.json']+[v+k for k in ['锁定因子112.json','里程封存113.json']for v in ['JAXA','NASA']]:
  names.append(doc)
  for k,w in json.loads((H29/doc).read_bytes())['files'].items():
   assert digest(H29/k)==w
   names.append(k)
 return names
if __name__=='__main__':
 old=source_files(PRE114);names=members114()
 assert not set(names)&set(old) and len(names)==len(set(names))
 if '--test'in sys.argv:
  run114(old|{k:(H29/k,digest(H29/k))for k in names},sys.argv[2],'full',set(names))
 else:bundle(29,114,names+['研究记录114.md','复算114.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle119.py

原文 SHA-256 494a1779495faa5fbe17eb0869fa49a7bf8351f91e551b0bbbcd93f960c0680d

~~~~~python
from reproduce119 import *
from bundle90 import bundle
def members119():
 names=[]
 for n in (115,116,117,118,119):
  a=[f.name for f in H30.glob('*'+str(n)+'*')if f.is_file() and f.suffix in ('.npz','.json','.csv','.py','.md') and not f.name.startswith(('候选','采集核对','逐点覆盖','bundle','研究记录','复算'))]
  assert len(a)=={115:5,116:20,117:69,118:134,119:11}[n],(n,len(a),a[-9:])
  names.extend(a)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE119);names=members119()
 assert len(names)==len(set(names))and not set(names)&set(old)
 if '--test'in sys.argv:
  run119(old|{k:(H30/k,digest(H30/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(30,119,names+['研究记录119.md','复算119.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle121.py

原文 SHA-256 9351d5fb0b15275e6e696c4915016d11d1f32206ee8d1dc4fe988ab339dfa84a

~~~~~python
from reproduce121 import *
from bundle90 import bundle
def members32():
 names=[]
 for n,l in [(120,12),(121,87)]:
  a=[f.name for f in H32.glob('*'+str(n)+'*')if f.is_file()and f.suffix in ('.npy','.npz','.json','.csv','.py','.md')and not f.name.startswith(('候选','采集核对','逐点覆盖','bundle','研究记录','复算'))]
  assert len(a)==l,(n,len(a),a[-10:])
  names.extend(a)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE121);names=members32()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:
  run32(old|{k:(H32/k,digest(H32/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(32,121,names+['研究记录121.md','复算121.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle123.py

原文 SHA-256 adbb69d81c03de0614cb6561b20a576831ce2ff5a2c08a2169518f06fd859ec5

~~~~~python
from reproduce123 import *
from bundle90 import bundle
def members33():
 names=[]
 for n,expected in [(122,8),(123,10)]:
  a=[f.name for f in H33.glob('*'+str(n)+'*')if f.is_file()and f.suffix in ('.npz','.json','.csv','.py','.md')and not f.name.startswith(('候选','采集核对','逐点覆盖','bundle','研究记录','复算'))]
  assert len(a)==expected,(n,len(a),a)
  names.extend(a)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE123);names=members33()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:run33(old|{k:(H33/k,digest(H33/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(33,123,names+['研究记录123.md','复算123.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle127.py

原文 SHA-256 33ec4bd45394884298db2e012ba64d6b50d222c005a4d46f027bd6244f577080

~~~~~python
from reproduce127 import *
from bundle90 import bundle
def members34():
 names=[]
 for n,expected in [(125,13),(126,13),(127,13)]:
  a=[f.name for f in H34.glob('*'+str(n)+'*')if f.is_file()and f.suffix in ('.npz','.json','.csv','.py','.md')and not f.name.startswith(('美国','public','补图','course','bundle','研究记录','复算','index'))]
  assert len(a)==expected,(n,len(a),a)
  names.extend(a)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE127);names=members34()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:run34(old|{k:(H34/k,digest(H34/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(34,127,names+['研究记录127.md','复算127.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle131.py

原文 SHA-256 c5ee6b7d1205d035284b2ed32e145a3b56d97751d83dcc38a13f7defb89f7c98

~~~~~python
from reproduce131 import *
from bundle90 import bundle
def members35():
 names=[]
 for n,expected in [(128,8),(129,24),(130,9),(131,10)]:
  a=[f.name for f in H35.glob('*'+str(n)+'*')if f.is_file()and f.suffix in ('.npz','.json','.csv','.py','.md')and not f.name.startswith(('美国','公开','采集','目录','extra','us','portals','bundle','研究记录','复算','index'))]
  assert len(a)==expected,(n,len(a),a)
  names.extend(a)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE131);names=members35()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:run35(old|{k:(H35/k,digest(H35/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(35,131,names+['研究记录131.md','复算131.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle133.py

原文 SHA-256 c4b860fd7e5f68807c8dd4d409b4e436622fb21c444d203fec31432e779d6b17

~~~~~python
from reproduce133 import *
from bundle90 import bundle
def members36():
 return sorted("""assess133.py capacity132.py place133.py range132.py tube132.cpp tube132.py verify132.py 位置冻结133.json 位置分组133.csv 位置判据133.json 位置强度133.npz 位置逐线133.csv 垂直冻结132.json 垂直分组132.csv 垂直判据132.json 垂直范围132.csv 垂直边界132.npz 垂直逐线132.csv 已知区间诊断132.npz 设计132.md 设计133.md reproduce133.py""".split())
if __name__=='__main__':
 old=source_files(PRE133);names=members36()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:run36(old|{k:(H36/k,digest(H36/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(36,133,names+['研究记录133.md','复算133.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/bundle135.py

原文 SHA-256 3f051158dc2272ffc54774877f5d96bc64881ce891d1ab4905c83c69cadb9e42

~~~~~python
from reproduce135 import *
from bundle90 import bundle
import json
def members37():
 names=set("""check134.py control134.py fit134.py forward135.py grade135.py judge135.py model134.py profile134.py stress135.py audit135.py 设计134.md reproduce135.py 权重冻结134.json 回放方案135.json""".split())
 def js(name):return json.loads((H37/name).read_bytes())
 def add(name):
  names.add(name);doc=js(name)
  for k,h in doc['files'].items():
   assert digest(H37/k)==h,k
   names.add(k)
  return doc['files'].keys()
 for k,r in js('权重冻结134.json')['states'].items():
  assert digest(H37/k)==r['weights']and digest(H37/(k+'.json'))==r['record']
  names.update([k,k+'.json'])
 for label in add('两源总冻结135.json'):
  for j in add(label):add(j)
 for k in ['工程复算135.json','空间计量135.json','空间判据135.json','复核结果135.json']:add(k)
 assert len(names)==367,len(names)
 return sorted(names)
if __name__=='__main__':
 old=source_files(PRE135);names=members37()
 assert len(names)==len(set(names)) and not set(names)&set(old)
 if '--test'in sys.argv:run37(old|{k:(H37/k,digest(H37/k))for k in names},sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'full',set(names))
 else:bundle(37,135,names+['研究记录135.md','复算135.md'],sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 后期/ch363.py

原文 SHA-256 c6d23b573bd2a51750419b30f5d9e928b44ad47d992f679c1c17748c9c5e3ec9

~~~~~python
"""Public Swiss event publisher landing pages only. Reuse existing discovery helper and host policies."""
from east345 import run345
if __name__=='__main__':
 run345(363,{
 'sz':'https://www.sierre-zinal.com/',
 'jt':'https://www.jungfrau-marathon.ch/',
 'peaks':'https://swisspeaks.ch/',
 'trail':'https://www.swissalpine.ch/',
 'scenic':'https://www.scenictrail.ch/',
 'aletsch':'https://www.aletsch-halbmarathon.ch/',
 'glacier':'https://www.glacier3000run.ch/',
 'aigle':'https://www.aigle-leysin.ch/',
 'lugano':'https://www.lugano.run/',
 'mara':'https://www.zermattmarathon.ch/',
 'utgs':'https://www.ultratrail.ch/',
 'thun':'https://www.thuner-stadtlauf.ch/',
 'davos':'https://www.davos-xtrails.ch/',
 'ultraks':'https://matterhorn.ultraks.ch/',
 'chur':'https://www.churerstadtlauf.ch/',
 'pilatus':'https://www.pilatuskulm.ch/',
 'torr':'https://www.traildentsdumidi.ch/',
 'niesen':'https://www.niesen.ch/',
 'sarnen':'https://www.switzerland-marathon-light.ch/',
 'trek':'https://www.surselva.info/'})
~~~~~

## 后期/ch364.py

原文 SHA-256 f39f4da952e7d1f288d017caeaa8a75f13b3a107f5e406f586a9e68f87613af7

~~~~~python
"""Follow publisher links for official courses, one document per host."""
from east346 import detail
if __name__=='__main__':
 detail(364,{k:(363,k,s)for k,s in {
  'peaks':'https://swisspeaks.ch/lescourses/discovery/',
  'davos':'https://www.davos-xtrails.ch/bronze-10-km',
  'mara':'https://www.zermattmarathon.ch/de/unsere-strecken/top20run',
  'aletsch':'https://www.aletsch-halbmarathon.ch/de/fuer-laeufer/aletsch-samstagsrennen/strecke',
  'scenic':'https://www.scenictrail.ch/percorsi',
  'sz':'https://www.sierre-zinal.com/fr/presentation-parcours-70.html',
  'jt':'https://www.jungfrau-marathon.ch/de/de/harderrunrace.html'}.items()})
~~~~~

## 后期/ch365.py

原文 SHA-256 d9c7490b3601b5186985d20b1d594a6d425e659e0d0b0a89c2a8d3638610849d

~~~~~python
"""Original GPX from official Davos X-Trails Bronze, year to be checked from file."""
from ch358 import *
from lxml import html
from urllib.parse import urljoin
ROOT365=path345(365)
URL365='https://www.davos-xtrails.ch/fileadmin/user_upload/Dokumente/Informationen/StreckeBronze2026.gpx'
def page365():
 f=H/'供给查询364.json';assert sha(f)=='af135cce0039193fb2cf767eeb42945847e6e5616ef0a9dff4f7679626752c35'
 a=load(f)['davos'];p=path345(364)/a['file'];assert p.resolve()==p and sha(p)==a['sha']
 page=html.fromstring(p.read_bytes())
 for b in page.xpath('//script|//style|//noscript'):b.drop_tree()
 text=' '.join(page.text_content().split())
 assert '9.27 km | +/- 236.90 m'in text and 'Samstag, 24. Juli 2027'in text
 assert URL365 in [urljoin(a['url'],u)for u in page.xpath('//a/@href')]
 return a
def download():
 a=page365()
 assert all(r['下载地址']!=URL365 for r in index87('路线来源',136))
 c=requests.Session();c.auth=lambda r:r;host='https://www.davos-xtrails.ch'
 with c.get(host+'/robots.txt',timeout=(15,45),allow_redirects=False,stream=True)as v:
  assert v.status_code in (200,404)
  data=v.raw.read(500001,decode_content=True);assert len(data)<=500000
  bot=RobotFileParser(host+'/robots.txt');bot.parse(data.decode('utf-8-sig').splitlines()if v.status_code==200 else [])
 assert bot.can_fetch('*',URL365)
 dst=ROOT365/Path(URL365).name
 if not dst.exists():
  time.sleep(max(4,bot.crawl_delay('*')or 0))
  with c.get(URL365,timeout=(15,60),stream=True,allow_redirects=False)as r:
   assert r.status_code==200,r.status_code
   b=r.raw.read(25000001,decode_content=True)
   assert len(b)<=25000000 and etree.QName(etree.fromstring(b,parser=etree.XMLParser(resolve_entities=False,no_network=True))).localname=='gpx'
  ROOT365.mkdir(exist_ok=True);assert dst.resolve()==dst
  with dst.open('xb')as out:out.write(b)
 assert dst.resolve()==dst
 raw=etree.parse(str(dst),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 print('name',[(str(etree.QName(x).localname),str(x.text)[:95])for x in raw.findall('.//{*}name')[:6]],flush=True)
 print('time',[(x.text or '')[:10]for x in raw.findall('.//{*}time')[:2]])
 digest=sha(dst);existing=[v['版本ID']for v in index87('路线分类',136)if v['SHA256']==digest]
 seg=lib.single.segments(dst);assert len(seg)==1
 xy=seg[0];s=lib.single.dist(xy);p,km=lib.points(dst)
 assert not exclusion68(xy).any()and not exclusion68(p).any()
 assert 8<km<11 and max(np.diff(s))<500 and np.all((xy>[9.65,46.62])&(xy<[10.,46.95]))
 proj=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 e,n=proj.transform(*np.vstack([p,xy]).T,errcheck=True)
 tiles=sorted({f'{a}-{b}'for de in (-10.,10.)for dn in (-10.,10.)for a,b in zip(np.floor((e+de)/1000).astype(int),np.floor((n+dn)/1000).astype(int))})
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in index87('资源',136)if v.get('产品')=='swissALTI3D' and v['路径'].endswith('_2_2056_5728.tif')}
 missing=sorted(set(tiles)-set(stock))
 doc=dict(stage=136,root=ROOT87,existing=existing,code=sha(H/'ch365.py'),url=URL365,sha=digest,source=a['url'],page=a['sha'],page_date='2027-07-24',km_official=9.27,up=236.9,down=236.9,n=len(xy),km=km,jump=max(np.diff(s)),tiles=tiles,missing=missing)
 f='达沃斯盘点365.json'
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(len(xy),km,max(np.diff(s)),tiles,missing,existing,sha(H/f))
if __name__=='__main__':download()
~~~~~

## 后期/ch366.py

原文 SHA-256 02dc4b462890ab0092dac154219484da5de431397f7b4bcbd8571245c1955810

~~~~~python
from east346 import detail
if __name__=='__main__':
 detail(366,{'dav':(364,'davos','https://www.davos-xtrails.ch/unsere-laeufe/1k-vertical'),'sce':(364,'scenic','https://www.scenictrail.ch/k4vertical')})
~~~~~

## 后期/ch367.py

原文 SHA-256 7ffcabadc93569a33b4e3401e1ca5486fa9b877b974a6f96ed7cb95fdd4dd8d3

~~~~~python
from east346 import detail
if __name__=='__main__':
 detail(367,{'sce':(364,'scenic','https://www.scenictrail.ch/k6charityrun')})
~~~~~

## 后期/check177.py

原文 SHA-256 a2bbb133f77988c15ba951abfd0eae1b6e94e74c07ac3e2068bcd693e9ad5ca6

~~~~~python
"""UK source checks, one linked public walk and OGC service metadata. No private geometry or new labels."""
from public171 import *
from fetch40 import download,file,load,sha,write,H,T
from urllib.parse import urljoin,urlsplit
from lxml import etree
def pages177():
 n=177;src=load(H/'供给查询176.json')['pemb'];g=group170(176)
 f=file(g,src['file']);assert sha(f)==src['sha']
 urls=list(dict.fromkeys(urljoin(src['url'],x)for x in web.html.fromstring(f.read_bytes()).xpath('//a/@href')))
 walks=[u for u in urls if u.startswith(src['url'])and u!=src['url']and u.endswith('/')]
 assert len(walks)>100
 docs={'walk':walks[0],'dmap':'https://datamap.gov.wales/info/terms-conditions','shik':'https://shikokutrail.com/','kumano':'https://www.tb-kumano.jp/en/kumano-kodo/suggested-walks/','tohoku':'https://tohoku.env.go.jp/mct/route/'}
 web.input125=group170;web.browse134(n,docs)
def cap178():
 g=group170(178)
 u='<source-url>
 download(g,{u:'caps.xml'},delay=3.)
 f=g/'caps.xml';q={'url':u}
 if f.exists():
  q['sha']=sha(f);raw=f.read_bytes()
  if b'<!DOCTYPE'not in raw.upper() and raw.lstrip().startswith(b'<'):
   x=etree.fromstring(raw,etree.XMLParser(no_network=True,resolve_entities=False))
   names=[v.text for v in x.findall('.//{*}CoverageId') if v.text]
   q.update(kind=x.tag,count=len(names),terrain=[k for k in names if web.re.search('elevation|terrain|dtm|lidar',k,web.re.I)])
 write('威尔士测绘发布178.json',q)
 print('coverage',q.get('count'),str(q.get('terrain'))[:160])
if __name__=='__main__':pages177();cap178()
~~~~~

## 后期/checkpoint135.py

原文 SHA-256 04d194808c6e45be2529e449646c772d5dbafa464e34cb1597902b8e44810578

~~~~~python
"""Append-only checkpoint of incomplete public-record research. Existing research and source files are read-only."""
import json,sys,hashlib,shutil
from pathlib import Path
d=Path('<local-path>')
p=Path(__file__).resolve().parent
assert __debug__ and d.resolve()==d and p==Path('temp/terrain40').resolve()
out=d/'采集接续-135'
assert out.resolve()==out and not out.exists()
import ast,re,sys;sys.path.insert(0,str(p.resolve()))
from reproduce133 import PRE133,source_files;old=source_files(PRE133|{36:(133,'bc2171f920315ad12ac6705359e1a692b860bc88f269356c08fd672010b8a584')})
names=set()
for f in p.iterdir():
 if not f.is_file()or f.name in old or f.suffix not in ('.md','.py','.json','.npz','.csv','.jsonl'):continue
 r=re.search(r'(?:^|[^0-9])(\d{2,3})(?:$|[^0-9])',f.stem)
 if not r:continue
 i=int(r.group(1))
 if i in (93,94,105,106,107,108,124,136)or 142<=i<=155 or 214<=i<=309:names.add(f.name)
names.update(['香港网格hk1.jsonl','香港网格hk2.jsonl','补图126.md'])
extra=[]
def traverse(k):
 if not (p/k).is_file() or k in old or k in names or k.endswith(('134.py','135.py'))and k!='search134.py':return
 names.add(k);extra.append(k)
 if k.endswith('.py'):refs135(k)
def refs135(k):
 for v in ast.walk(ast.parse((p/k).read_bytes())):
  if isinstance(v,ast.ImportFrom)and v.module:traverse(v.module+'.py')
  if isinstance(v,ast.Import):
   for ref in v.names:traverse(ref.name+'.py')
  if isinstance(v,ast.Constant)and isinstance(v.value,str)and v.value.endswith(('.json','.csv','.md','.npz','.jsonl'))and len(v.value)<80 and Path(v.value).name==v.value:traverse(v.value)
for k in sorted(names):
 if k.endswith('.py'):refs135(k)
import hashlib
def hash135(f):return hashlib.sha256(f.read_bytes()).hexdigest()
same={};clash=[];pool={}
for path in sorted(d.glob('1.5.0研究-*/研究清单*.json')):
 for k,h in json.loads(path.read_bytes()).items():
  if k not in names:continue
  if hash135(p/k)==h and hash135(path.parent/k)==h:same[k]=path.parent.name
  else:clash.append(k)
for k in sorted(names-set(same)):
 a=p/k
 assert a.is_file() and a.resolve()==a.absolute() and a.parent==p
 if k.endswith('.jsonl'):list(map(json.loads,a.read_text('utf8').splitlines()))
 if k.endswith('.json'):json.loads(a.read_bytes())
 if k.endswith('.py'):compile(a.read_bytes(),k,'exec')
 pool[k]=hash135(a)

assert len(pool)==426 and len(same)==28 and not clash
for n,file,h in [["152","job_4.json","c7cd3aa3ef0773739fa99935c47deb181844bdfe8add7802b316a82c9c470e6d"],["153","job_0.json","c6eea02cb4c9e9818a92447618d3f0ed638de8309885eed4f2afb4206458a63d"],["247","job_12_14.json","1f7dbb6a2f5e0f27bc965f2e8b7d3dd4a83b41f4fd37301f8f114158c0685212"],["288","job.json","b6e3b69d7f85645902287e34eb6d74cda77ad325faa569d719adb9ec1bae9746"],["292","job.json","bce85c15ec5aa086a0c7f0e181fc01feb74370e6032d4ec8093264d5dde331b6"],["293","job.json","a957db3ddfed87b4135753eb3d4ba25a3c9b590ebaf69ffdd9c7819fc4c22f9a"],["305","job.json","f2db3a985559bfb96acf1f6add226de7ac30c4ed356a2e5a3314c658a4a4ff3b"],["269","job.json","69a905237da2fd5834e69fec5aa0be561b3d0a9564e95d1a474248744939dc7c"],["270","job.json","908cac541d9facc896c92b02aa2adef75f500160979a3738eb5f2ecf5d323a78"],["271","job.json","2ac016fe8a52f2f7d5e861a6c7d8b9b454d483c49cb9d9b3298d6635706398d6"]]:
 v=d.parent/'路线原料库/待导入/采集任务'/('terrain-20261226-'+n)/file
 assert v.resolve()==v and hash135(v)==h,(n,v.name)
pool['采集接续135.md']=hash135(p/'采集接续135.md')
record=dict(schema='1.0.0',active=False,preliminary=True,old=same,files=pool)
body=json.dumps(record,ensure_ascii=False,indent=1,sort_keys=True).encode('utf8')
locked=hashlib.sha256(body).hexdigest()
print(locked,len(pool),len(same),sum((p/k).stat().st_size for k in pool))
if len(sys.argv)>1:
 assert len(sys.argv)==2 and sys.argv[1]==locked
 out.mkdir()
 for k,h in pool.items():
  dst=out/k
  assert dst.resolve()==dst and dst.parent==out and not dst.exists()
  with (p/k).open('rb')as src,dst.open('xb')as v:shutil.copyfileobj(src,v)
  assert hash135(dst)==h
 with (out/'接续清单135.json').open('xb')as v:v.write(body)
 assert hash135(out/'接续清单135.json')==locked
 print('verified',len(pool))
~~~~~

## 后期/course127.py

原文 SHA-256 17212d22721eeed12696a63f4fbf7033ceeaeb6c517fabf0ae4e61e0d81335b4

~~~~~python
from public125 import *
def detailed():
 g=input125(127)
 pages=load(H/'美国公开目录126.json')['items']
 pairs={}
 for row in pages:
  f=file(input125(126),row['name']);assert sha(f)==row['sha']
  page=html.fromstring(f.read_bytes());links={urljoin(row['source'],v)for v in page.xpath('//a/@href')}
  for u in row['more']:
   assert u in links and re.fullmatch('https://gobeyondracing[.]com/races/[a-z0-9-]+/[a-z0-9-]+/',u)
   pairs[u]='course'+str(len(pairs))+'.html'
 download(g,pairs,delay=3.)
 out=[]
 for u,name in pairs.items():
  f=file(g,name)
  if not f.is_file():continue
  page=html.fromstring(f.read_bytes());links=[]
  for a in page.xpath('//a[@href]'):
   url=urljoin(u,a.get('href'));title=' '.join(a.text_content().split())[:100];h=urlsplit(url)
   if h.scheme!='https' or h.query or h.fragment or h.username or h.port:continue
   if re.search(r'gpx|gps|kml|map|track',title,re.I)or re.search(r'[.](gpx|kml|zip)$',url,re.I):
    links.append(dict(url=url,title=title))
  print(name,[(v['title'][:30],urlsplit(v['url']).hostname)for v in links][:7],flush=True)
  out.append(dict(page=u,sha=sha(f),name=name,links=links))
 write('美国公开组别127.json',dict(items=out))
if __name__=='__main__':detailed()
~~~~~

## 后期/deploypack69.py

原文 SHA-256 ccc84d65a3dbcb7f44f82fbec2f3034f430fbf5613b53ceb9c51cbe46cbc32b6

~~~~~python
from pathlib import Path
import hashlib,json,sys,re,shutil
p=Path(__file__).resolve().parent
dest=Path('<local-path>')
assert dest.resolve()==dest and dest.parent.is_dir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
keep="""base40.py parity63.py distance40.py engine63.py split65.py tiles67.py profile66.py profile67.py
export66.py export67.py testnative66.py testnative67.py nodata66.py benchort66.py smoke69.py auditdeploy69.py rebuild69.py CMakeLists.txt build69.ps1
native66.cpp native67.cpp native66.hpp native67.hpp weights66.hpp weights67.hpp signal66_double.onnx signal66_float.onnx 运行时66.json 运行时计时66.csv 运行时数值66.csv
离线试验69.md 部署试验66.md 部署试验67.md 重建69.json 重建69.csv 样例69.csv 缺值检查66.csv 工程样本63.json""".split()
for n in ('66','67'):
 for k in ['原生热缓存','原生数值','原生样例']:keep.append(k+n+'.csv')
 keep.extend(['原生验证'+n+'.json','网络冻结'+n+'ends4231.json','参数'+n+'ends4231_0.json','参数'+n+'ends4231_0.npz'])
assert len(set(keep))==len(keep)
for k in keep:
 f=p/k;assert f.resolve().parent==p and f.is_file(),k
 if k.endswith('.py'):compile(f.read_bytes(),k,'exec')
 if k.endswith('.md'):
  for link in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):assert link in keep,link
m={k:sha(p/k) for k in sorted(keep)}
mb=json.dumps(m,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(mb).hexdigest()
print(len(m),sum((p/k).stat().st_size for k in keep),h)
if len(sys.argv)>1:
 assert h==sys.argv[1] and not dest.exists()
 dest.mkdir()
 for k in m:
  with (p/k).open('rb') as src,(dest/k).open('xb') as target:shutil.copyfileobj(src,target)
  assert sha(dest/k)==m[k]
 with (dest/'离线清单69.json').open('xb') as f:f.write(mb)
 print('saved',len(m)+1,sha(dest/'离线清单69.json'))
~~~~~

## 后期/erratum400.py

原文 SHA-256 f40e7e1d4ff9fd18b3c3dc2b3c8eda573cd071ffa4463689cbd006fae5d1c042

~~~~~python
"""Only the two challenge quantile labels, with their article and index digests. Preserve numerical assets."""
import hashlib,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
D=Path('<local-path>')
F=D/'1.5.0研究-104'
a=F/'研究记录400.md';b=F/'研究清单400.json';c=D/'独立使用说明.md'
def sha(raw):return hashlib.sha256(raw).hexdigest()
orig='b3045c40f2b317196845c918c992de7514452517072a2f609aaf1fdde2b65a47'
assert __debug__ and all(p.resolve()==p and p.stat().st_nlink==1 for p in [a,b,c,H/a.name])
before=[f.read_bytes()for f in [a,b,c]]
assert sha(before[1])==orig and sha(before[2])=='61afeb570ccdbbd4f440b789f746a73e32f59c50db11e866b2fbebefdbc84f7c'
ref=json.loads(before[1])
for k,h in ref.items():assert sha((F/k).read_bytes())==h
rows=[r for r in json.loads((F/'长线对照400.json').read_bytes())['rows'] if r['mask']=='挑战' and r['contact']==-1 and r['dem']=='JAXA']
assert len(rows)==3 and all(r['n']==256 for r in rows)
new=(H/a.name).read_bytes()
for col,name in [('p50','中位'),('p90',' P90')]:
 vals=[r['scores']['367Ds'+str(r['seed'])][col]for r in rows]
 want=f"|挑战{name}|256 / 263|{rows[0]['base'][col]:.2f}%|{min(vals):.2f}%–{max(vals):.2f}%|"
 assert new.decode('utf8').count(want)==1;print(want)
assert new.split(b'##')[1:]==before[0].split(b'##')[1:]
ref[a.name]=sha(new);body=json.dumps(ref,ensure_ascii=False,indent=1).encode('utf8')
assert before[2].count(orig.encode())==1
idx=before[2].replace(orig.encode(),sha(body).encode())
print(sha(idx),sha(body))
if len(sys.argv)>1:
 assert sys.argv[1:]==[sha(body)]
 for f,x,y in zip([a,b,c],before,[new,body,idx],strict=True):
  assert f.read_bytes()==x
  with f.open('r+b') as g:
   assert g.read()==x;g.seek(0);g.write(y);g.truncate()
  assert f.read_bytes()==y
~~~~~

## 后期/es382.py

原文 SHA-256 edfa78d2c3ed55d23c50010ac380175dbad37f67741f6295074000bb8afea3bf

~~~~~python
"""Inspect public Spanish and Valencian terrain catalogues for FEMECV coverage."""
from catalog40 import *
from fetch40 import T
def inspect382():
 assert sha(H/'西欧盘点381.json')=='790a6bcfb18a49f803a329f4bee3933d7b07466f1d6e1ef29b5a5b09fdffb46e'and len([v for v in load(H/'西欧盘点381.json')['rows']if v['area']=='ES'])==42
 chosen={'icv.html':'https://icv.gva.es/es/','idev.html':'https://idev.gva.es/es/','open.html':'https://dadesobertes.gva.es/es/dataset/','ign.html':'https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign','cnig.html':'https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura','idee.html':'https://www.idee.es/web/idee/directorio-de-servicios'}
 hosts={urlsplit(u).hostname for u in chosen.values()}|{'www.ign.es','www.cnig.es','pnoa.ign.es'}
 g=T/'terrain-20261227-382';assert g.resolve()==g and not g.exists();g.mkdir()
 def one(arg):
  name,u=arg;path=g/name;assert path.resolve()==path;record=dict(steps=[])
  sess=requests.Session();sess.auth=lambda r:r
  opened={}
  try:
   for i in range(4):
    p=urlsplit(u);h=p.hostname
    if h not in hosts or p.scheme!='https'or p.username or p.password or p.port or p.fragment:return record
    if p.query and p.query!='lang=spa':return record
    if h not in opened:
     with sess.get('https://'+h+'/robots.txt',allow_redirects=False,timeout=(10,24)) as r:
      record['steps'].append([h,'robots',r.status_code])
      if r.status_code not in (200,404)or (r.ok and '<html'in r.text.lower()):return record
      bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.ok and '<html'not in r.text.lower()else [])
      opened[h]=bot
    bot=opened[h]
    if not bot.can_fetch('*',u):record['stop']='robots';return record
    time.sleep(max(2,bot.crawl_delay('*')or 0))
    with sess.get(u,stream=True,allow_redirects=False,timeout=(10,28))as r:
     record['steps'].append([u,'page',r.status_code])
     if r.is_redirect:u=urljoin(u,r.headers['Location']);continue
     if r.status_code!=200:return record
     b=r.raw.read(3000001,decode_content=True)
     if len(b)>3000000:return record
     d=html.fromstring(b.decode('utf8','ignore'))
     links=sorted({urljoin(u,q.get('href'))for q in d.xpath('//a[@href]')if re.search('mdt|wcs|terrain|lidar|descarga|terreno|elevac|modelos-digitales',q.text_content()+q.get('href'),re.I)})
     with path.open('xb')as f:f.write(b)
     record.update(sha=sha(path),links=[s for s in links if s.startswith('https://')and not urlsplit(s).query])
     return record
  except requests.RequestException as e:record['error']=type(e).__name__
  return record
 with ThreadPoolExecutor(3)as pool:
  data=dict(zip(chosen,pool.map(one,chosen.items())))
 for key,item in data.items():print(key,item['steps'],item.get('error',''),item.get('links',[])[:5])
 write('西班牙渠道382.json',data)
if __name__=='__main__':inspect382()
~~~~~

## 后期/es383.py

原文 SHA-256 9ab7ec7085538c5a2e48d9d26b66e8bfec63c56ef0f05bc9395abd52a202ba68

~~~~~python
"""Read the public WCS table linked by IDEE, not a point, account or private API."""
from catalog40 import *
from fetch40 import T
import json,re
def main():
 src=T/'terrain-20261227-382/idee.html'
 assert src.resolve()==src and sha(src)==load(H/'西班牙渠道382.json')['idee.html']['sha']
 text=src.read_text('utf8')
 suffix,=[m.groups()for m in re.finditer(r'jQuery\.getJSON\(url\+"([^"]+)"\+id\+"([^"]+)"',text)]
 base=re.findall('var url="([^"]+)"',text[:text.index('jQuery.getJSON')])[-1]
 assert 'sup-des-wcs'in text and base.startswith('<source-url> suffix[1].endswith('actionName=cargaTablaSrv')
 target=base+suffix[0]+'sup-des-wcs'+suffix[1]
 c=requests.Session();c.auth=lambda r:r;bot=rp.RobotFileParser()
 with c.get('https://www.idee.es/robots.txt',timeout=(16,28),allow_redirects=False)as r:
  assert r.status_code==200 and '<html'not in r.text.lower()
  bot.parse(r.text.splitlines())
 assert bot.can_fetch('*',target)
 time.sleep(max(3,bot.crawl_delay('*')or 0))
 with c.get(target,timeout=(16,45),stream=True,allow_redirects=False)as a:
  print(a.status_code,flush=True);assert a.status_code==200
  buf=a.raw.read(1500001,decode_content=True);assert len(buf)<1500001
  q=json.loads(buf);print(type(q).__name__,len(q),flush=True)
 f=src.parent/'WCS-383.json';assert f.resolve()==f
 with f.open('xb')as fp:fp.write(buf)
 write('服务目录383.json',dict(prior=sha(src),url=target,sha=sha(f),code=sha(H/'es383.py')))
 print(sha(H/'服务目录383.json'))
if __name__=='__main__':main()
~~~~~

## 后期/es384.py

原文 SHA-256 aebb10dc3d3b053a3a4860a0451d8cd8ee537b631563e0a762f2493cf762c43f

~~~~~python
"""Revisit the one fixed public 0.04-degree WCS coverage, after the earlier connectivity failure."""
from fetch40 import T
from mdtretry103 import *
def trial384():
 doc=load(H/'西班牙库存103.json')
 assert doc==load(H/'西班牙库存103.json')and len(doc['missing'])==87
 pre=load(H/'西班牙复核137.json')
 assert pre['verified']==False and pre['stop']in ['ConnectionError','ConnectTimeout','ReadTimeout']
 tag=doc['missing'][0];assert tag==pre['key'] and url(tag)==pre['url']
 g=T/'terrain-20261227-382';assert g.resolve()==g and sha(H/'服务目录383.json')=='145a0f2390577e78939248ce3a4fb7b5f84cff2ac920ca72717c30b72f526990'
 assert sha(g/'WCS-383.json')==load(H/'服务目录383.json')['sha']
 item,=[v for r in load(g/'WCS-383.json')['datos']['est']for b in r['listorg']for v in b['listserv']if 'Terreno de España'in v['name']]
 assert pre['url'].startswith(item['url']+'?')and '5 m'in item['name']
 dest=g/(tag+'.tif');f=H/'西班牙接续384.json';assert dest.resolve()==dest and dest.parent==g and not dest.exists() and not f.exists()
 u=pre['url'];row=dict(key=tag,url=u,prior=sha(H/'西班牙复核137.json'),stage='rules',verified=False)
 s=requests.Session();s.auth=lambda q:q
 try:
  with s.get('https://servicios.idee.es/robots.txt',timeout=(25,45),allow_redirects=False)as z:
   row['rules']=z.status_code
   if z.status_code not in [200,404]:raise ValueError('no rules')
   if z.status_code==200 and '<html'in z.text.lower():raise ValueError('nontext rules')
   bot=rp.RobotFileParser();bot.parse(z.text.splitlines()if z.status_code==200 else[])
  if not bot.can_fetch('*',u):raise ValueError('disallowed')
  row['stage']='image';time.sleep(max(3.,bot.crawl_delay('*')or 0.))
  with s.get(u,timeout=(25,125),allow_redirects=False,stream=True)as z:
   row['status']=z.status_code
   if z.status_code!=200:raise ValueError('no coverage')
   data=z.raw.read(6500001,decode_content=True);assert len(data)<6500001
   x,y,dx,dy,m=raster(tag,data)
   assert np.any(np.isfinite(m)&(m>-20)&(m<5000))
  with dest.open('xb')as w:w.write(data)
  row.update(verified=True,sha=sha(dest))
 except Exception as ex:
  row['stop']=type(ex).__name__+(' '+str(ex)[:31]if type(ex)==ValueError else '')
 write(f.name,row);print(row)
if __name__=='__main__':trial384()
~~~~~

## 后期/event46.py

原文 SHA-256 136732176273fd0117fece6ac8f12f8ef6c8d732fa9aae22fe608e187d9bfb86

~~~~~python
from fetch40 import *
from lxml import html
def index():
 cases=read(R/'扩样-01/赛历线索.csv')
 used=lib.lib.lastindex('路线来源');seen={x['来源页'] for x in used};seenids={x['来源编号'].rsplit('_',1)[-1] for x in used if x['来源编号'].startswith('tdt_')}
 groups=defaultdict(list)
 for r in cases:
  u=r['赛事页面'];code=r['赛道ID']
  if not re.fullmatch('https://tracedetrail[.]fr/fr/event/[a-zA-Z0-9-]+',u) or not code.isdigit() or code in seenids or u in seen:continue
  if r['国家'] in ['US','JP','FR'] and r['日期'].endswith('2026') and r['赛道页面'].endswith('/'+code):groups[u].append(r)
 return groups
def select():
 groups=index();picks={}
 for country in ['US','JP','FR']:
  opts=[u for u,v in groups.items() if v[0]['国家']==country]
  opts.sort(key=lambda u:hashlib.sha256(u.encode()).hexdigest())
  for u in opts[:3]:picks[u]='event'+groups[u][0]['赛道ID']+'.html'
 print('events',len(groups),len(picks),flush=True)
 write('赛事线索46.json',dict(files=picks,entries={u:groups[u] for u in picks}))
 download(folder(57),picks)
def details():
 a=load(H/'赛事线索46.json')
 for u,n in a['files'].items():
  f=file(folder(57),n)
  if not f.exists():continue
  doc=html.fromstring(f.read_bytes().decode('utf8','replace'));codes=set(doc.xpath('//*[contains(@class,"toolGpx")]/@data-id'))
  q=a['entries'][u]
  print(q[0]['国家'],q[0]['赛事'],len(q),len(codes),len(set(z['赛道ID'] for z in q)&codes),flush=True)
if __name__=='__main__':
 if 'select' in sys.argv:select()
 details()
~~~~~

## 后期/event55.py

原文 SHA-256 64aaa1595850bea8ad8074f124702df65532902e66116cac38becab0b1972d44

~~~~~python
from gaps54 import *
def look():
 rows=read(H/'赛事补图线索54.csv');stock=S.known()
 rev={r['版本ID']:r for r in S.lastindex('路线来源')};sub={r['版本ID']:r for r in S.lastindex('路线分类')}
 known=load(H/'扩样折52.json')['rows']
 with np.load(H/'development40.npz') as a,np.load(H/'extra44.npz') as b,np.load(H/'extra51.npz') as c:
  points=[(a[f'p{i}'] if i<1223 else b[f'p{i-1223}'] if i<1258 else c[f'p{i-1258}']) for i in range(len(known))]
 groups={};flat={}
 for i,v in enumerate(known):flat.setdefault(len(points[i]),[]).append((v,points[i]))
 for country,prod in [('美国',S.U),('日本',S.J),('法国',None)]:
  out=[];missing=set()
  for r in rows:
   if r['country']!=country or int(r['survey']):continue
   f=S.locate(r['raw']);assert sha(f)==r['hash']
   try:
    tags,steps,km,a=S.gridset(f,prod or S.U)
    p,k=lib.points(f);assert abs(k-km)<1e-6
   except (ValueError,AssertionError):out.append(dict(r,failed=True));continue
   group=[v['key'] for v,xy in flat.get(len(p[::2]),[]) if np.max(abs(xy-p[::2]))<1e-6]
   miss=[x for x in tags if (prod,x) not in stock]
   missing.update(miss);out.append(dict(r,failed=False,match=group,grids=sorted(tags),miss=miss,km=km,n=len(a),samples=len(steps),link=rev[r['version']].get('下载地址',''),page=rev[r['version']].get('来源页',''),yearBasis=sub[r['version']].get('年份依据','')))
  print(country,len(out),sum(1 for r in out if r['failed']),len(missing),sum(bool(r.get('match')) for r in out),flush=True)
  if country!='法国':
   for v in out:print(v['name'][:11],v['event'][:8],v['year'],'seg/gap' if v['failed'] else (round(v['km'],1),len(v['grids']),len(v['miss']),v['match'],bool(v['page'])))
  groups[country]=out
 write('赛事待核55.json',groups)
if __name__=='__main__':look()
~~~~~

## 后期/extra130.py

原文 SHA-256 c5b8cb367da1132cb64b418a282624238426da1c2549f38b1e07c0d673f84e6b

~~~~~python
from public125 import *
def browse130(n):
 k,h,prefix={130:(49,'geotrek-cd39-aggregator.makina-corpus.net','JUR'),131:(71,'randoadmin.parc-haut-jura.fr','HJR')}[n]
 doc=next(v for v in load(H/'公开步道入口129.json')['found']if v['source']==k)
 api='https://'+h+'/api/v2'
 assert doc['api']==[api] and sha(file(input125(129),'geo'+str(k)+'.html'))==doc['sha']
 pairs={api+'/trek_practice/?format=json':'practice.json',api+'/trek/?format=json&page_size=1000&fields=id,name,practice,departure_geom,length_2d,gpx,updated_at':'index.json'}
 g=input125(n);download(g,pairs,delay=3.)
 out={}
 for u,f in pairs.items():
  a=file(g,f)
  if not a.exists():continue
  r=load(a)
  assert 'count'in r and 'results'in r
  out[f]=dict(url=u,sha=sha(a))
  print(n,f,r['count'],str(r['results'][:1])[:250],flush=True)
 write(f'目录{n}.json',dict(portal=prefix,agency=doc['name'],host=api,doc=out,folder=g.name,home=doc))
def dates132():
 g=input125(132);v=load(H/'美国赛事128.json')['items'];urls={}
 for x in v:
  a='pbj'if 'PBJ'in x['key']else'bf'
  pg=html.fromstring(file(input125(128),a+'.html').read_bytes())
  for year in ([2024,2026] if a=='pbj'else[2015]):
   u='https://new.vhtrc.org/events/'+a+'/'+str(year)
   assert u in pg.xpath('//a/@href');urls[u]=a+str(year)+'.html'
 download(g,urls,delay=3.)
 records=[]
 for u,f in urls.items():
  a=file(g,f)
  if not a.exists():continue
  v=html.fromstring(a.read_bytes().decode('utf8'))
  txt=' '.join(v.xpath('//main')[0].text_content().split())
  q=[x for x in v.xpath('//main//a/@href')if x.endswith('.gpx')]
  records.append(dict(url=u,file=f,sha=sha(a),gpx=q))
  print(f,txt[:140],len(q),flush=True)
 write('美国届次132.json',records)
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(lambda i:dates132()if i==132 else browse130(i),[130,132,131]))
~~~~~

## 后期/extra174.py

原文 SHA-256 788b9e29ac6c8e02e13b8b7e72c31dc05a65afaec100450f848a99b6c12fbe6f

~~~~~python
"""Next official GPX, priority geographies distant from earlier development. Non-overlap only after full audit."""
from index170 import group170
from frontier133 import *
from fetch40 import download
from pathlib import Path
def available174():
 q=load(H/'候选44.json');g=T/q['folder'];nextpage=load(H/'目录续页170.json')
 assert sha(H/'目录续页170.json')=='dbb0cd6ee653269021a5c71d1fa3c2b340a172c789297b112ed6657733cb375c'
 alt=load(H/'供给查询135.json')['causses']
 assert alt['sha']==sha(T/'terrain-20261226-135/causses.html')and 'admin-pnrgca.openig.org' in (T/'terrain-20261226-135/causses.html').read_text('utf8')
 assert q['host']=='https://admin-pnrgca.openig.org/api/v2'
 assert sha(g/'practice.json')==q['doc']['practice.json']['sha']
 assert sha(g/'index.json')==nextpage['first']==q['doc']['index.json']['sha'] and sha(group170(170)/'index.json')==nextpage['second']
 maps={}
 for n in (174,175):
  src=load((g if n==174 else group170(170))/'index.json')
  doc=dict(q['doc'])
  if n==175:doc['index.json']=dict(url=nextpage['link'],sha=nextpage['second'])
  maps[n]=(src['results'],doc)
 return q,maps,alt
def plan174():
 q,maps,alt=available174();pos=old133();allseen=set();seen=set();points=[]
 for n,(table,doc)in maps.items():
  items=list(fields133(pos,q,table,''))
  out=[]
  for x in sorted(items,key=lambda r:(not r['empty'],r['length']>=10000,-r['distance'],r['key'])):
   if not x['empty']and (x['length']>=10000 or x['distance']<1200):continue
   if x['title'] in allseen or x['link'].split('/')[-1]in seen:continue
   p=cart(np.array([x['point']]))[0]
   if points and min(np.linalg.norm(p-v)for v in points)<1600 and not x['empty']:continue
   allseen.add(x['title']);seen.add(x['link'].split('/')[-1]);points.append(p)
   out.append(x)
   if len(out)==20:break
  assert out
  result=dict(q,agency='Geotrek PNRGCA',source='PNRGCA',routes=out,doc=doc,second=n==175,proof=alt,script=sha(H/'extra174.py'))
  name=f'候选{n}.json';assert not (H/name).exists()
  write(name,result)
  print(n,len(out),sum(r['empty']for r in out),sum(r['length']<10000 for r in out),sha(H/name),flush=True)
def get174(n):
 q,maps,alt=available174()
 a=load(H/f'候选{n}.json');table,doc=maps[n]
 assert a['script']==sha(H/'extra174.py')and a['doc']==doc
 lookup={r['id']:r for r in table};urls={}
 for row in a['routes']:
  num=row['id'];v=lookup[num];u=row['link']
  assert row['key']==str(num)and u==v['gpx']and v['practice']==row['sport']and v['name']['fr'].strip()==row['title']
  assert re.fullmatch('https://admin-pnrgca[.]openig[.]org/api/(fr|en)/treks/'+str(num)+'/[a-z0-9_-]{1,63}[.]gpx',u)
  urls[u]=u.split('/')[-1]
 assert len(urls)==len(set(urls.values()))==len(a['routes'])<=20
 download(group170(n),urls,delay=3.)
 print('fetched',n,len(list(group170(n).glob('*.gpx'))),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='plan':plan174()
 elif sys.argv[1]=='get':
  for n in map(int,sys.argv[2:]):get174(n)
~~~~~

## 后期/fine188.py

原文 SHA-256 77b77da6d53b844d2fbcc45ff84d90163c4456e4eb06ab81973f7c8abcab9509

~~~~~python
"""Read twenty missing public RGE ALTI grid products, fixed tile boundaries only. Serialized with other IGN surveys."""
from plan98 import *
from fetch40 import requests,rp,time,file
import sys
LOCK98='c59c217d6c12b3d47203d27362941b5efe9c84cdd2f6c8132f4e60c662530643'
N=1536
def checked98():
 assert sha(H/'格网配对登记98.json')==LOCK98
 rec=load(H/'格网配对登记98.json')
 assert rec==design98()
 return rec['samples']
def verify98(b):
 if len(b)!=N*N*4:raise ValueError('size '+str(len(b)))
 a=np.frombuffer(b,'<f4').reshape(N,N)
 m=np.isfinite(a)&(a>-500)&(a<5000)
 if not np.all(m|(~np.isfinite(a))|(a<=-9999)) or not m.any()or np.ptp(a[m])<.01:raise ValueError('invalid')
 return np.where(m,a.astype(float),np.nan)
def dest98(tag):return file(group170(188),'rgealti_1536_'+tag+'.bin')
def get98(seq):
 assert seq in ['a','b','c'];items=checked98();g=group170(188);g.mkdir(exist_ok=True)
 assert g.resolve()==g and not g.is_junction()
 known={v['来源']for v in lib.lib.lastindex('资源')if v.get('产品')=='RGE-ALTI'}
 tasks=[]
 for r in items:
  f=dest98(r['tag'])
  if f.is_file():verify98(f.read_bytes());continue
  assert r['url']not in known
  tasks.append(r)
 print('missing',len(tasks),flush=True)
 if not tasks:return
 log=H/('细图下载188'+seq+'.jsonl');assert log.resolve()==log and not log.exists()
 s=requests.Session();s.auth=lambda r:r
 with s.get('https://data.geopf.fr/robots.txt',allow_redirects=False,timeout=(12,40))as z:
  assert z.status_code in (200,404)
  bot=rp.RobotFileParser();bot.parse(z.text.splitlines()if z.status_code==200 else [])
 assert all(bot.can_fetch('*',r['url'])for r in tasks)
 for j,r in enumerate(tasks):
  tag=r['tag'];u=r['url'];f=dest98(tag);rec=dict(key=r['key'],url=u,tag=tag,seq=seq,lock=LOCK98)
  time.sleep(max(4,bot.crawl_delay('*')or 0));start=time.monotonic()
  try:
   with s.get(u,stream=True,allow_redirects=False,timeout=(18,110))as resp:
    rec['status']=resp.status_code
    if resp.status_code!=200:raise ValueError('HTTP '+str(resp.status_code))
    b=resp.raw.read(N*N*4+1,decode_content=True)
   rec['body']=sha256(b).hexdigest()
   a=verify98(b)
   with f.open('xb')as w:w.write(b)
   assert sha(f)==rec['body']
   rec.update(sha=sha(f),bad=int(np.isnan(a).sum()))
  except Exception as exc:
   rec['error']=type(exc).__name__+(' '+str(exc)[:22]if isinstance(exc,ValueError)else '')
  rec['seconds']=round(time.monotonic()-start,2)
  with log.open('a',encoding='utf8')as t:t.write(json.dumps(rec)+'\n')
  print(j,tag,rec.get('error','ok'),rec['seconds'],flush=True)
  if rec.get('status')in [401,403,429]or rec.get('error','').startswith('ValueError size ')or f.exists()and 'sha'not in rec:break
if __name__=='__main__':get98(sys.argv[1])
~~~~~

## 后期/fr317.py

原文 SHA-256 49aa2cf9ad774b72fd6e2e26f53c5761a1dd3d78ed496211265d8d2bd16e8ae6

~~~~~python
"""Open licences. Fixed official GPX links from the archived catalogue, HTTPS transport only."""
from fetch40 import download,T,load,H,sha,file,write,urlsplit
from common87 import index87,lib,exclusion68
from lxml import etree
import sys
def prepare():
 f=T/'terrain-20261226-195/catalogue0.json'
 assert f==f.resolve()and sha(f)=='1c1c8bece7480e72f747bce9c75dd9f0aa47f5b65c6321149dd8a21f0b59dc5d'
 docs=load(f)['data'];links={(x.get('下载地址')or'').replace('http:','https:')for x in index87('路线来源',125)}
 g=T/'terrain-20261227-317';assert g.resolve()==g and g.parent==T and not g.is_junction()
 known=[];rows=[]
 for i in [24,26,27,25]:
  v=docs[i];nice=i==25;org=v['organization']['name']
  assert org==("Métropole Nice Côte d'Azur"if nice else 'Ville de Saint-Malo')and v['license']==('lov2'if nice else'fr-lo')and v['access_type']=='open' and not v['archived']
  urls=[a for a in v['resources']if a['format']=='gpx']
  assert len(urls)==(30 if nice else 1)
  for q in urls[:1]:
   u=q['url'].replace('http://','https://',1);z=urlsplit(u)
   assert z.scheme=='https'and z.netloc==('opendata.nicecotedazur.org'if nice else 'static.data.gouv.fr')and not z.query and z.path.lower().endswith('.gpx')
   if u in links:known.append(u);continue
   rows.append(dict(id=q['id'],title=v['title'],name=q['title'],page=v['page'],url=u,published=q['url'],issuer=org,license=v['license'],key='FR'+q['id'].replace('-','')[:14],file=q['id']+'.gpx'))
 print('eligible',len(rows),'existing',len(known),flush=True)
 return g,rows
if __name__=='__main__':
 g,rows=prepare()
 if '--go'in sys.argv and rows:
  download(g,{r['url']:r['file']for r in rows},5.)
  for r in rows:
   f=file(g,r['file'])
   if not f.exists():r['state']='not available';continue
   r['sha']=sha(f)
   try:
    root=etree.fromstring(f.read_bytes(),etree.XMLParser(resolve_entities=False,no_network=True))
    r['count']=len(root.findall('.//{*}trkseg'))
    if r['count']!=1:r['state']='segments';continue
    p,km=lib.points(f)
    r['state']='protected'if exclusion68(p).any()else 'checked';r['km']=km
   except (ValueError,etree.XMLSyntaxError,AssertionError) as e:r['state']=type(e).__name__
  write('公开步道317.json',dict(code=sha(H/'fr317.py'),records=rows))
  print([(v['key'],v['state'],v.get('km'))for v in rows])
~~~~~

## 后期/gaps54.py

原文 SHA-256 396855ac76238ff5faa81f455b0bfc665944cafdb4b5a03fa171ac2348387327

~~~~~python
from base40 import *
S=lib.lib
def inventory():
 r=S.lastindex('路线分类');src={s['版本ID']:s for s in S.lastindex('路线来源')};geos=defaultdict(Counter)
 for v in S.lastindex('路线资源'):geos[v['版本ID']][v['资源路径'].split('/')[1]]+=1
 keys={x['key'] for x in load(H/'扩样折52.json')['rows']}
 print('records',len(r),Counter(x['来源类型'] for x in r))
 rows=[]
 for v in r:
  if v['来源类型']!='赛事原版':continue
  k=v['版本ID'];s=src[k];g=geos[k]
  rows.append(dict(version=k,key=s['来源编号'],hash=v['SHA256'],name=v['赛事或发布机构'],year=v.get('年份',''),event=v['组别或线路'],country=v['国家或地区'],raw=v['目标路径'],sport=v['运动类型'],survey=g['独立测绘'],official=g['官方参考'],jaxa=g['JAXA'],nasa=g['NASA'],dev=s['来源编号'] in keys))
 save('赛事补图线索54.csv',rows)
 print(Counter(q['country'] for q in rows if not q['survey']).most_common(18))
 print(Counter(q['country'] for q in rows if q['survey'] and not q['dev']).most_common(12))
 print([(q['name'],q['survey'],q['official'],q['dev']) for q in rows if 'hardrock' in q['name'].lower()])
if __name__=='__main__':inventory()
~~~~~

## 后期/gard196.py

原文 SHA-256 1b931d127cd2a6c92c31197c6daea6f70abefb06fd949661b8ae346e00e2d8ab

~~~~~python
"""Only download France Étalab or LO 2.0 department-supplied originals, using the published HTTPS links."""
from index170 import group170
from fetch40 import download,H,sha,write,load
from urllib.parse import urlsplit
from lxml import etree
import sys,re
def list196(i):
 f=group170(195)/'catalogue0.json';assert f.resolve()==f and sha(f)=='1c1c8bece7480e72f747bce9c75dd9f0aa47f5b65c6321149dd8a21f0b59dc5d'
 v=load(f)['data'][i]
 assert v['license']=='lov2' and v['organization']['name']=={13:'Département du Gard',5:'Avignon',6:'Avignon',15:"Communauté d'Agglomération Annemasse - les Voirons Agglomération"}[i]
 rows=[]
 for a in v['resources']:
  if a['format']!='gpx':continue
  d=urlsplit(a['url']);assert d.scheme=='https' and d.netloc=={13:'ckan.openig.org',5:'www.datasud.fr',6:'www.datasud.fr',15:'static.data.gouv.fr'}[i]and not d.query and not d.fragment
  rows.append(dict(doc=i,slug=v['slug'],title=v['title'],issuer=v['organization']['name'],license=v['license'],page=v['page'],id=a['id'],url=a['url'],name=a['title'],note=a['description'],date=a['last_modified']))
 return rows
def fetch196(n):
 g=group170(n)
 gard=list196(13);assert len(gard)==26
 rows={196:[gard[0],*list196(5),*list196(6),*list196(15)],197:gard[1:14],198:gard[14:]}[n]
 if n!=196:assert load(H/'政府来源196.json')[0].get('trk')==1
 urls={r['url']:r['id']+'.gpx'for r in rows}
 download(g,urls,delay=4.)
 for r in rows:
  f=g/urls[r['url']]
  if not f.exists():continue
  assert f.resolve()==f
  root=etree.fromstring(f.read_bytes(),etree.XMLParser(resolve_entities=False,no_network=True))
  r.update(file=f.name,sha=sha(f),trk=len(root.findall('.//{*}trk')),segments=len(root.findall('.//{*}trkseg')),count=len(root.findall('.//{*}trkpt')),title_raw=root.findtext('.//{*}trk/{*}name','')[:100])
  print(r['doc'],r['trk'],r['segments'],r['count'],r['title_raw'],flush=True)
 write(f'政府来源{n}.json',rows)
if __name__=='__main__':fetch196(int(sys.argv[1]))
~~~~~

## 后期/grade498.py

原文 SHA-256 d027ebff78a50fb505fac12d3e21f17722ae516afb1c2d38c25e2b7b9fc0c124

~~~~~python
"""Post-prediction terrain diagnostics only. No published figures used for scoring or eligibility."""
from forward497 import *
from grade362 import survey
from geo58 import axes,measures
from PIL import Image
from common87 import ground68,score87,direction
def main(lock):
 f=H/'新线双源497.json';assert sha(f)==lock
 res=load(f);f=H/'新线登记497.json';assert sha(f)==res['reg']
 plan=load(f);f=H/'空间登记496.json';assert sha(f)==plan['space']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f)
 data=[];ref=[];obs=[];baselines={};peaks={};summ=[]
 for key,r in spec['rows'].items():
  pts,km,seg=profiles496(r);axis=axes(seg,km)
  if r['family']=='STOCK':
   tiles={}
   for k,v in r['surface'].items():
    file=S.locate(v['路径']);assert sha(file)==v['SHA256']
    with Image.open(file)as im:tiles[tuple(map(int,k.split('-')))]=np.asarray(im)
   z=survey(pts,tiles,0.,0.);year=sorted({Path(v['路径']).name.split('_')[1]for v in r['surface'].values()});credit='©swisstopo '+'+'.join(year)
  else:
   z,used=ground68(pts,'FR',r['surface']);assert used<=r['surface'].keys()
   credit='IGN RGE-ALTI'
  assert len(z)==len(pts)and np.isfinite(z).all()and z.min()>-500 and z.max()<5000
  assert key=='stockhorn-halbmarathon';pub,up,down=21.1,1724.,371.
  end_discrepancy=abs(float(z[-1])-2139.1)<10 and abs(float(z[-1])-2190)>30
  print('endpoints and test',float(z[0]),float(z[-1]),end_discrepancy,flush=True)
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,pub_down=down,begin=z[0],end=z[-1],gpx_end=2139.1,pub_end=2190.,endpoint_flag=int(end_discrepancy),asc_delta=u-up,desc_delta=d-down,credit=credit))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'新线冻结497.csv'))}
  with np.load(H/(lab+'新线剖面497.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_plus=data1['up']-1724,vs_minus=data1['down']-371,vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'STLRCFA':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4981='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3','vs_plus','vs_minus','vs_pub2','vs_pub3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m!='S':
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    print(lab,m,len(vals),np.round([a['pct'],a['up'],a['down'],a['km2'],a['km3']],3),flush=True)
    summ.append(a)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ)]:
  k='外部'+name+'498.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'外部计量498.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade498.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='C'for r in summ),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 后期/grade546.py

原文 SHA-256 0229c9e6b7ba33f8ae02bfaec5444ec5630973aa7ea93a0359b408911df5082a

~~~~~python
"""Post-seal independent 10 m source and published data, with missing quantities left empty."""
from forward545 import *
from add536 import data536,project536,attribution
from geo58 import axes,measures
from common87 import score87,direction
def main(family,lock):
 suffix='_'+family
 f=H/('意赛双源545'+suffix+'.json');assert sha(f)==lock
 res=load(f);f=H/('意赛登记545'+suffix+'.json');assert sha(f)==res['reg']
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
 val=dict(files=files,lock=lock,code=sha(H/'grade546.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='E'for r in summ),support=all(x['support']for x in decisions if x['lab']=='JAXA'),input=sha(H/'add536.py'),formal=False)
 if not f.exists():write(f.name,val)
 assert load(f)==val
 print(sha(f))
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 后期/guide318.py

原文 SHA-256 e9ba5e6739a0e0380944323b1f4b398a1485a856a081c3c5246e8856c0ebd688

~~~~~python
"""Read the public publisher sitemap listed by its robots file only, plus Nice's public redirect headers."""
from hok305 import *
from fetch40 import T
from urllib.parse import urlsplit,urljoin
def root318(n):
 assert 318<=n<=338
 g=T/f'terrain-20261227-{n}'
 assert g.resolve()==g and g.parent==T and not g.is_junction()
 return g
def web318():
 ses=requests.Session();ses.auth=lambda x:x
 return ses
def once318(ses,url):
 m=urlsplit(url);assert m.scheme=='https' and m.netloc in ['hokkaidowilds.org','opendata.nicecotedazur.org']
 with ses.get('https://'+m.netloc+'/robots.txt',timeout=(10,24),allow_redirects=False)as resp:
  lines=resp.text.splitlines()if resp.status_code==200 else []
  again=resp.headers.get('location','')
  if resp.status_code not in (200,404):
   print('stop',m.netloc,resp.status_code,urlsplit(again).netloc,urlsplit(again).path[:45],flush=True)
   return None,[]
  bot=rp.RobotFileParser();bot.parse(lines)
  docs=[u.split(':',1)[1].strip() for u in lines if u.lower().startswith('sitemap:')]
  return bot,docs
def read318(ses,bot,g,u,f):
 assert u.startswith(HOME305)and urlsplit(u).path.endswith('.xml')and not urlsplit(u).query and bot.can_fetch('*',u)
 dest=g/f;assert dest.resolve()==dest and dest.parent==g and not dest.exists()
 time.sleep(max(4.,bot.crawl_delay('*')or 0.))
 with ses.get(u,stream=True,timeout=(10,28),allow_redirects=False)as a:
  print(a.status_code,u,flush=True)
  if a.status_code!=200:return [],None
  b=a.raw.read(6000001,decode_content=True);assert 80<len(b)<6000000 and b'<!DOCTYPE' not in b.upper() and b'<!ENTITY' not in b.upper()
  root=ET.fromstring(b)
  assert root.tag.split('}')[-1]in ('urlset','sitemapindex')
  with dest.open('xb')as stream:stream.write(b)
  return [v.text for v in root.findall('./*/{*}loc')],dict(url=u,sha=sha(dest),file=f)
if __name__=='__main__':
 g=root318(318);g.mkdir(exist_ok=True)
 origin=load(H/'公开步道317.json')['records'][-1]
 assert origin['issuer']=="Métropole Nice Côte d'Azur"
 try:once318(web318(),origin['url'])
 except requests.RequestException as e:print('Nice',type(e).__name__,flush=True)
 s=web318();bot,docs=once318(s,HOME305);print(docs[:5],flush=True)
 meta={};selected=[]
 for i,v in enumerate(docs[:2]):
  if not v.startswith(HOME305)or not v.endswith('.xml')or not bot.can_fetch('*',v):continue
  urls,r=read318(s,bot,g,v,f'listing{i}.xml')
  if r is not None:meta[v]=r
  selected.extend(x for x in urls if re.fullmatch(r'https://hokkaidowilds[.]org/[a-z0-9_-]*hik[a-z0-9_-]*[.]xml',x))
  print('hiking',len(selected),len(urls),[x for x in urls if 'hik'in x][:4],flush=True)
 for i,u in enumerate(sorted(set(selected))[:2]):
  if not bot.can_fetch('*',u):continue
  urls,r=read318(s,bot,g,u,f'hike{i}.xml')
  if r is not None:meta[u]=r
  print('pages',len(urls),flush=True)
 write('北海道公开索引318.json',dict(code=sha(H/'guide318.py'),docs=meta))
~~~~~

## 后期/guides324.py

原文 SHA-256 8863971953c8a01e83cfc778fa4f9de2e4302c96f49a25dc1d31411b2cbe7bf9

~~~~~python
"""Publisher-provided documentation link and public hiking catalogue only."""
from hok320 import *
def listing():
 meta,h,_=evidence320(319,'walk0')
 ep,=[s for s in h.xpath('//link/@href')if s==HOME305+'wp-json/']
 s=web318();bot,docs=once318(s,ep)
 if bot is None:return
 folder=root318(324)
 def take(u,name):
  if not bot.can_fetch('*',u):print('robots',name);return
  assert u.startswith(ep) and not (folder/name).exists()
  time.sleep(max(5,bot.crawl_delay('*')or 0))
  with s.get(u,timeout=(10,35),allow_redirects=False,stream=True)as res:
   print(name,res.status_code,res.headers.get('Content-Type','')[:60],flush=True)
   if res.status_code!=200 or 'application/json'not in res.headers.get('Content-Type',''):return
   b=res.raw.read(4000001,decode_content=True);assert len(b)<4000000
   obj=json.loads(b)
   if name=='catalog.json':
    if not folder.exists():folder.mkdir()
    with (folder/name).open('xb')as f:f.write(b)
    write('北海道目录324.json',dict(source=u,sha=sha(folder/name),file=name,code=sha(H/'guides324.py')))
   return obj
 idx=take(ep,'documentation')
 if not idx:return
 routes=[v for v in idx['routes'] if re.fullmatch('/wp/v2/[a-z-]*hik[a-z-]*',v)]
 print('public hiking catalogue',routes,flush=True)
 if '/wp/v2/hiking'not in routes:return
 a=take(ep+'wp/v2/hiking?per_page=100&_fields=link,title','catalog.json')
 if a:print(len(a),a[0]['link'])
if __name__=='__main__':listing()
~~~~~

## 后期/hr58.py

原文 SHA-256 66145cfc1979090605982e69f67a6097a47f83e6c752e93dce3d079622f2f1b8

~~~~~python
from issuer55 import *
def supplement():
 f=folder(59)
 u=pages54['hardrock']
 doc=html.fromstring(file(f,'hardrock.html').read_bytes())
 catalog={urljoin(u,a.get('href')) for a in doc.xpath('//a[@href]')}
 todo={'https://hardrock100.com/hardrock-aidstations-table.php':'HR-stations.html','https://hardrock100.com/files/course/HR100-2026-CW-Course-Description.pdf':'HR-2026-route.pdf','https://hardrock100.com/files/course/HR100-2026-Course-Aid-Stations.pdf':'HR-2026-table.pdf'}
 assert set(todo)<=catalog,set(todo)-catalog
 download(f,{list(todo)[0]:list(todo.values())[0]})
 bot=rp.RobotFileParser()
 with requests.get('https://hardrock100.com/robots.txt',auth=lambda a:a,allow_redirects=False,timeout=15) as res:
  assert res.status_code in (200,404);bot.parse(res.text.splitlines() if res.ok else [])
 for k,v in todo.items():
  if not v.endswith('.pdf'):continue
  assert bot.can_fetch('*',k)
  out=f/v;assert out.resolve()==out
  if out.exists():continue
  time.sleep(max(1.7,bot.crawl_delay('*') or 0))
  with requests.get(k,auth=lambda a:a,allow_redirects=False,timeout=35,stream=True) as r:
   if r.status_code in (403,401,429):break
   if r.status_code!=200:print(k,r.status_code);continue
   b=r.raw.read(15000001,decode_content=True);assert b.startswith(b'%PDF-') and len(b)<=15000000
   with out.open('xb') as p:p.write(b)
 write('官方材料58.json',{v:dict(url=k,sha=sha(f/v),size=(f/v).stat().st_size) for k,v in todo.items() if (f/v).is_file()})
 if (f/'HR-stations.html').is_file():
  s=html.fromstring((f/'HR-stations.html').read_bytes())
  print([' '.join(x.text_content().split())[:110] for x in s.xpath('//tr')][-4:])
if __name__=='__main__':supplement()
~~~~~

## 后期/ign187.py

原文 SHA-256 93d15d8746dba8bbbb684e6f8157c956327203efc4ec38be04a51bc1dc707e82

~~~~~python
"""Read official IGN elevation metadata and public capabilities. No coordinates supplied."""
from public171 import *
from fetch40 import download,file,load,sha,write,H
from lxml import etree
def read187():
 g=group170(187)
 url='<source-url>
 download(g,{url:'caps.xml'},delay=4.)
 f=file(g,'caps.xml');info=dict(url=url)
 if f.is_file():
  info.update(hash=sha(f))
  data=f.read_bytes()
  assert b'<!DOCTYPE'not in data.upper()
  doc=etree.fromstring(data,etree.XMLParser(no_network=True,resolve_entities=False))
  names={}
  for node in doc.findall('.//{*}Layer'):
   k=node.findtext('{*}Name','')
   if k.startswith('ELEVATION.ELEVATIONGRIDCOVERAGE'):
    names[k]=dict(label=node.findtext('{*}Title'),desc=node.findtext('{*}Abstract'),links=[list(x.attrib.values())for x in node.findall('{*}MetadataURL/{*}OnlineResource')])
  print('caps',len(names),list(names)[:5],flush=True);info.update(layers=names)
 write('法国高程图层187.json',info)
if __name__=='__main__':
 web.input125=group170
 web.browse134(187,{'ign':'https://geoservices.ign.fr/rgealti','carte':'https://cartes.gouv.fr/documentation/'})
 read187()
~~~~~

## 后期/index77.py

原文 SHA-256 ce556c8414a16b46ac43528e9b876f56ca9014a36eabb62e126f3c5b7962a4b2

~~~~~python
from pathlib import Path
import hashlib,re,json,sys
D=Path('<local-path>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(key,base,text):
 f=D/key;assert f.resolve()==f
 prev=f.read_bytes()
 add=('\n\n'+text.strip()+'\n').encode('utf8')
 if prev.endswith(add):return
 assert sha(f)==base==hashlib.sha256(prev).hexdigest()
 for name in re.findall(r'\]\(([^)]+)\)',text):
  q=D/name;assert q.resolve()==q and q.is_file()and q.is_relative_to(D),name
 print(key,len(prev),len(add),hashlib.sha256(prev+add).hexdigest())
 if '--apply'in sys.argv:
  with f.open('a+b')as g:
   g.seek(0);assert g.read()==prev;g.write(add)
  assert f.read_bytes()==prev+add
def run():
 records=[]
 for n,k in enumerate([39,47,59,64,69,72,77],11):
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  h=sha(f)
  assert sha(f.with_name(f'研究记录{k}.md'))==json.loads(f.read_bytes())[f'研究记录{k}.md']
  records.append(f'|[研究 {n}](1.5.0研究-{n}/研究记录{k}.md)|{h}|')
 assert sha(D/'1.5.0研究-17/研究清单77.json')=='35fcd89f2b6a4be1fc78f6415d14a96d6de82832e081c06fef366f3f1d1f9413'
 extend('研究进度.md','2b0ef46f367343907938ab2341fce6d36e89a9bbe8a5eafd9f9fd5fe49e199fa',"""## 2026-12-26　恢复后新增研究 11 至 17

按新的研究要求恢复。保留 1.4.0 及历史候选。1.5.0 尚未达标，工程复现不能代替精度验收。除分折和几何外特征只来自 JAXA。NASA 单源在权重冻结后独立对照，官方公告不参与拟合。正式预留仍封存，未改 PCS 或手表。

- 第 37 至 47 轮延续 1,223 线开发基准，扩至 1,258 条，并增加水平、同剖面 3D、独立测绘和公告的并列核对。第 48 至 64 轮扩至 1,297 条，354 家族。此前不同分割的 P90 不直接与更严格的空间留出比较。
- [直接剖面网络设计](1.5.0剖面网络对照设计65.md)保留低起伏 247、常规 787、挑战 263 条，按家族、网格、空间距离和区域隔离。三个种子的局部修正常规 P90 为 8.089%、8.518%、8.331%，六种直接网络共 18 组均未超过同种子局部修正，未达 6%。[Windows 离线复核](1.5.0离线验证-01/离线试验69.md)单列推理、权重和性能。
- [困难路线离线剖面](1.5.0研究-16/困难路线剖面70.html)保留原 87 条，含 59 条短线。固定 80 米参考，40、120 米仅作对照。持续偏差 37 条中有 32 条短线。NASA 对照与同版 264 条公告结果见研究 16。
- 研究 17 补充 ESA WorldCover 诊断及美国 8 条、日本 12 条独立新增，均不加入主分母。新美国小组显示旧残差网络有局部优势，日本未复现。周边弯曲一致度在原开发及两地的方向性证据支持一次预注册的多尺度残差对照。第 76 轮训练、外部验证与全链 CPU 结果另册。

|结果入口|对应研究清单 SHA-256|
|---|---|
"""+'\n'.join(records))
 extend('官方数据异常台账.md','7fd3d0c21418b0578732346f954e58503c22eef322fd28a78535cd9d39135c47',"""## 2026-12-26　公告口径与版本核对

[同版逐线结果](1.5.0研究-15/里程逐线69.csv)、[NASA 单源复核](1.5.0研究-16/NASA公告逐线72.csv)均为 264 条、45 家族。在同一 WGS84 几何上，三维距离比水平距离更接近公告的有测绘 249 条、局部修正 4231 的 JAXA 248 条和 NASA 252 条。由此不能反推官方使用三维测量，也不能据公告选择 DEM。

- [美国异版台账](1.5.0研究-17/异版公告80.csv)保留九份原件与页面。年份相异、天气改道及离场步道不互相套用。日本 ROUND GIRLS 100 的 100 Mile 组仅给出约 20.767 公里的一次原件，未根据组名倍乘，详见[日本逐线依据](1.5.0研究-17/日本地面77.csv)。
- [美国规划版公告](1.5.0研究-17/规划版公告83.csv)及[逐条核对](1.5.0研究-17/规划线对照83.csv)记录两个预告版和一个当日未采用的登顶方案。三条原线水平里程均已比公告长。Wy'east 8K、Cape Mountain 10K、Bachelor 登顶方案的测绘 3D 分别比公告长 41.29、183.97、126.44 米。Cape Mountain 测绘上升和下降约比公告多 56.28 和 56.32 米。版本、四舍五入、基准尺度、真实使用路径未全部确定，仅记录差异。
- 新三条是规划版本，不能合并到 264 条历史对照。详见[归因与证据边界](1.5.0研究-17/研究记录77.md)。""")
if __name__=='__main__':run()
~~~~~

## 后期/index84.py

原文 SHA-256 10b3e08bb2d990a3bfbe24b53ec4ce65eb522280e7aed3fa734541e669db46a9

~~~~~python
from pathlib import Path
import hashlib,re,json,sys
D=Path('<local-path>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(key,base,text):
 f=D/key;assert f.resolve()==f
 prev=f.read_bytes()
 add=('\n\n'+text.strip()+'\n').encode('utf8')
 if prev.endswith(add):return
 assert sha(f)==base==hashlib.sha256(prev).hexdigest()
 for name in re.findall(r'\]\(([^)]+)\)',text):
  q=D/name;assert q.resolve()==q and q.is_file()and q.is_relative_to(D),name
 print(key,len(prev),len(add),hashlib.sha256(prev+add).hexdigest())
 if '--apply'in sys.argv:
  with f.open('a+b')as g:
   g.seek(0);assert g.read()==prev;g.write(add)
  assert f.read_bytes()==prev+add
def run():
 for key,val,md in [('1.5.0研究-18/研究清单80.json','d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b','研究记录80.md'),('1.5.0离线验证-02/离线清单78.json','5d12fa66b6b6a3e3b1b0960ae460ef92d7d7f013b51f67bdc3f9928d4c457246','离线验证78.md')]:
  f=D/key
  assert f.resolve()==f and sha(f)==val and sha(f.with_name(md))==json.loads(f.read_bytes())[md]
 extend('研究进度.md','457ff0f29aba302f6c678b4910e0023ce41ca732838f16b043824bf99964bfea',"""## 2026-12-26　研究 18 和离线验证 02

**判定不通过。** 第 76 轮在三种子和 17 个原分割下，用 115 个内外层交集生成无本折标签的 L 先验，再训练等容量的 C 与 S。受控邻域信息让局部弯曲更接近测绘，但 S 的 JAXA 常规 P90 为 8.139%、8.802%、8.404%，高于局部基线 8.089%、8.518%、8.331%，也高于 6% 的门槛。美国和法兰西岛整区的米误差下降，大考斯和上萨瓦上升。S 有 4 项采样稳定性失败。1.4.0 和各轮基线保留，正式预留仍封存，未修改 PCS 或手表。

- [研究 18 的假设、反例和结论](1.5.0研究-18/研究记录80.md)　[主预检](1.5.0研究-18/开发验收76.csv)　[整区及种子](1.5.0研究-18/同组对照76.csv)　[复算与逐点导出](1.5.0研究-18/复算80.md)。
- [87 条困难路线的离线归因](1.5.0研究-18/困难路线归因80.html)　[方向误差贡献](1.5.0研究-18/困难贡献80.csv)　[采样归因](1.5.0研究-18/步距对比84.csv)。主种子困难短线 59 条，S 的 P90 为 22.84%。仅固定局部名义步长没有使任何一条 50 米超限线路恢复合格。
- [美日增量](1.5.0研究-18/新增网络比较79.csv)　[36 条历史增量](1.5.0研究-18/短线假设81.csv)　[上萨瓦两条](1.5.0研究-18/短线假设96.csv)　[锡斯特龙和比埃什 15 条](1.5.0研究-18/短线假设102.csv)。RouteKit 1.0.1 两批新增公共步道 17 份和 23 份 IGN，暂存 000048，库内 2,954 版，含暂存 3,318 版。新线路不混入旧开发分母。
- [离线验证 02](1.5.0离线验证-02/离线验证78.md)　在 Windows x64 从 GPX 和 JAXA 到剖面、升降和 3D 的 C++ 实验。处理 100 公里截段的热运行中位数 143 至 218 毫秒。macOS 未实测，未接入产品。

|归档清单|SHA-256|
|---|---|
|[研究 18](1.5.0研究-18/研究清单80.json)|d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b|
|[离线验证 02](1.5.0离线验证-02/离线清单78.json)|5d12fa66b6b6a3e3b1b0960ae460ef92d7d7f013b51f67bdc3f9928d4c457246|""")
 extend('官方数据异常台账.md','4a44c227ffd5886504c649c354419307b33ab1de4e2fa16dceb5abbda8f0e666',"""## 2026-12-26　冻结剖面模型的同版复核

本次复用既有 264 条、45 家族。公告爬升均有记录，snowbasin_2026_28k 缺下降，保留空白。以下为同一份几何、80 米参考和 JAXA 的 76Ss4231，单位为米。差值来自对应表的带符号误差。只记录口径差异，不据此推定公告错误或修改模型。

|原件|公告升 / 降|独立参考升 / 降|S 升 / 降|
|---|---:|---:|---:|
|official_2026_eiger_e250|18543 / 18538|15599.6 / 15603.6|15779.2 / 15783.5|
|official_2026_nice_nice-100m|8611 / 10191|9594.8 / 11179.8|9513.4 / 11096.5|
|official_nicebyutmb_2026_100k|4864 / 6195|5840.6 / 7170.3|5786.5 / 7122.3|

在 WGS84 几何上，S 的三维距离有 250 条比水平距离更接近公告，L 有 248 条，测绘剖面有 249 条。仍有 14 条未因 S 的三维化而更接近公告。tdt_2024_241850 公告 25.34 公里，水平 24.6438、S 三维 24.8315、测绘三维 24.8833 公里。对测绘三维的家族等权平均绝对误差由 L 的 0.387 增至 S 的 0.403 米每公里。水平位置本身不由沿线测绘校验。参见 [JAXA 逐线](1.5.0研究-18/JAXA对照公告76.csv)、[NASA 逐线](1.5.0研究-18/NASA对照公告76.csv)和[同版汇总](1.5.0研究-18/JAXA公告汇总76.csv)。新入的 17 条公共步道没有对应赛事公告，不计入上述分母。""")
if __name__=='__main__':run()
~~~~~

## 后期/index86.py

原文 SHA-256 0c1dd54035d29eca020206a439a1358d12315f0fb292eb55832e5b8267277447

~~~~~python
from pathlib import Path
import hashlib,re,json,sys
D=Path('<local-path>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(key,base,text):
 f=D/key;assert f.resolve()==f
 prev=f.read_bytes()
 add=('\n\n'+text.strip()+'\n').encode('utf8')
 if prev.endswith(add):return
 assert sha(f)==base==hashlib.sha256(prev).hexdigest()
 for name in re.findall(r'\]\(([^)]+)\)',text):
  q=D/name;assert q.resolve()==q and q.is_file()and q.is_relative_to(D),name
 print(key,len(prev),len(add),hashlib.sha256(prev+add).hexdigest())
 if '--apply'in sys.argv:
  with f.open('a+b')as g:
   g.seek(0);assert g.read()==prev;g.write(add)
  assert f.read_bytes()==prev+add
def run():
 assert __debug__
 for key,val,md in [('1.5.0研究-18/研究清单80.json','d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b','研究记录80.md'),('1.5.0离线验证-02/离线清单78.json','5d12fa66b6b6a3e3b1b0960ae460ef92d7d7f013b51f67bdc3f9928d4c457246','离线验证78.md'),('1.5.0研究-19/研究清单86.json','b4b1aa044cd9f6d7998f7edfeb8c0cc9a37435045a14cec2e07f7a768d16e805','研究记录86.md')]:
  f=D/key
  assert f.resolve()==f and sha(f)==val and sha(f.with_name(md))==json.loads(f.read_bytes())[md]
  if md=='研究记录86.md':
   for k,v in json.loads(f.read_bytes()).items():assert sha(f.with_name(k))==v,k
 extend('研究进度.md','0aa00fa9af3105621bac9baceb8f23d65ead7a80c4eb345cf1e051091e10bd08',"""## 2026-12-26　研究 19　局部峰谷与整线累计升降

**两项解释性假设均未通过，当前网络试验按计划结束。** 继续保留 1.4.0 和 1.5.0 各轮基线。研究 18 的 JAXA 常规 P90 仍为 8.139%、8.802%、8.404%，目标 ≤6%。本次只核对已冻结的预测与测绘，未重训，未动正式预留、PCS 和手表。

- [研究 19 的判定与短线反例](1.5.0研究-19/研究记录86.md)　[转折位置对整线误差的贡献](1.5.0研究-19/转折汇总85.csv)　[固定测绘位置的高差](1.5.0研究-19/幅度汇总86.csv)。常规 784 条、24,179 个测绘峰谷可比较高差，另 3 条只保留整线验收。困难短线中 58 条的峰谷高差平均绝对误差在三个种子上均降低，全部 59 条的整线 P90 均上升。
- [复算入口](1.5.0研究-19/复算86.md)　[首次中止与修正](1.5.0研究-19/积分更正85.md)　[研究 18 的空目录复算记录](1.5.0研究-19/空目录复算85.json)。重跑原权重的推理和评分，200 份中 192 份字节一致。其余 8 份仅有图幅字典顺序与关联摘要变化。所有实际剖面及评分表一致。研究 19 的两项诊断在另一新目录完整复算，12 份输出均逐字节一致。
- [西班牙原料缺口](1.5.0研究-19/西班牙库存103.json)　42 份公共步道已有 JAXA 和 NASA，尚缺 87 个独立测绘网格。未计入监督与验收。
- 回查[模型和分区验收](1.5.0研究-18/研究记录80.md)、[固定困难组逐段复核](1.5.0研究-18/困难路线归因80.html)和[离线原型](1.5.0离线验证-02/离线验证78.md)。

[研究清单 86](1.5.0研究-19/研究清单86.json) 的 SHA-256 为 b4b1aa044cd9f6d7998f7edfeb8c0cc9a37435045a14cec2e07f7a768d16e805。""")
if __name__=='__main__':run()
~~~~~

## 后期/index90.py

原文 SHA-256 25ecb32780444340366ed8c783d3ccd1db697cbddb6d249fbe98a4fbd6ec6bc8

~~~~~python
from pathlib import Path
import hashlib,re,json,sys
D=Path('<local-path>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(key,base,text):
 f=D/key;assert f.resolve()==f
 prev=f.read_bytes()
 add=('\n\n'+text.strip()+'\n').encode('utf8')
 if prev.endswith(add):return
 assert sha(f)==base==hashlib.sha256(prev).hexdigest()
 for name in re.findall(r'\]\(([^)]+)\)',text):
  q=D/name;assert q.resolve()==q and q.is_file()and q.is_relative_to(D),name
 print(key,len(prev),len(add),hashlib.sha256(prev+add).hexdigest())
 if '--apply'in sys.argv:
  with f.open('a+b')as g:
   g.seek(0);assert g.read()==prev;g.write(add)
  assert f.read_bytes()==prev+add
def publish90():
 assert __debug__
 idx='1.5.0研究-20/研究清单90.json'
 digest='31fea56c27c2ab6a3fcded08d198ae479ba139db32b622b17f6e16292ad674fa'
 assert sha(D/idx)==digest
 for k,v in json.loads((D/idx).read_bytes()).items():assert sha((D/idx).parent/k)==v,k
 extend('研究进度.md','e392c265478f3d614c8046a7d25b6ad6b187d825897f0a573b52e225f01bed37',"""
## 2026-12-26　1.5.0 研究 20　格网、坡段尺度和峰谷修正

[研究记录](1.5.0研究-20/研究记录90.md)　[开发验收](1.5.0研究-20/开发验收90.csv)　[工程扰动](1.5.0研究-20/工程汇总90.csv)　[复算](1.5.0研究-20/复算90.md)

第 87 至 90 轮未通过。129 条常规线理想一角秒地面格网 P90 为 5.86%，常规短线 52 条仍为 7.22%，不能按理想结果推定所有路线可达。在固定 787 条开发常规线上，JAXA 峰谷卷积 G 的三个种子为 10.37%、10.20%、9.72%，同折局部 L 为 8.09%、8.52%、8.33%。G 在 30 项扰动里失败 5 项，停止同构型调参。主指标门槛仍为 6%。保留 1.4.0，未启用正式预留，未改产品。

从空工作目录以冻结权重重算的 148 件产物与原件逐字节一致。正式存档 380 件另已离线复核。[研究清单](1.5.0研究-20/研究清单90.json) 的 SHA-256 为 31fea56c27c2ab6a3fcded08d198ae479ba139db32b622b17f6e16292ad674fa。
""")
 extend('独立使用说明.md','5ddf477e4f1b34b4c95a4cfdb9c81e1f735fcd0e89ce40c2916a2e7951fe3eca',"""
## 第 87 至 90 轮复算

保留路线原料库 1.0.0 快照和对应暂存层、既有高程研究各包。见[复算入口](1.5.0研究-20/复算90.md)及[研究进度](研究进度.md)中的外部清单摘要。离线重放可直接用权重，不依赖原开发工作树或再次联网采集。开发结果尚未通过 1.5.0 门槛。
""")
 extend('官方数据异常台账.md','c3d8494bc123de68b5b4224f55b9bd7dd7ecfb21e5e5b0ac033156c86074f0ea',"""
## 2026-12-26　PB&J 的文件名、届次与累计升降范围

美国 Virginia Happy Trails Running Club 的 https://new.vhtrc.org/events/pbj 提供一圈 25 公里轨迹。原文件名 vhtrc-pbj-20k.gpx，轨迹标题和网页为 25 公里，沿原线约 25.504 公里。原件 SHA-256 为 31c8be3fb5db901fd74d8a36405bf6f3e193546adccb4f069fa5030aa4bd96f5。原始时间为 2024-10-19，不能据以指定 2024 或 2026 届。页面同时说明 25 公里一圈和 50 公里两圈，Total ascent/descent 2,500 feet 没有足够依据拆成两方向或分别归给每组。保留原件与未定年份，升降留空。分歧登记不构成赛事数值错误的证明。

[第 90 轮同版公告对照](1.5.0研究-20/JAXA公告汇总90.csv)的 264 条另行统计。相对 WGS84 水平距离，局部 L 的 3D 里程在 248 条上更接近公告。公告不用于选择模型或回填高程。
""")
if __name__=='__main__':publish90()
~~~~~

## 后期/index92.py

原文 SHA-256 db5fcd4c2f5d95ca416a798567debb49876e9c8e74eae02cb24270e31d23c8e0

~~~~~python
from index90 import *
def publish92():
 f=D/'1.5.0研究-21/研究清单92.json'
 h='a26691a615365ac8d084b92dda34459b147649891890e8b700ea2f3ad2122caa'
 assert __debug__ and sha(f)==h
 mem=json.loads(f.read_bytes());assert len(mem)==460
 for name,v in mem.items():assert sha(f.parent/name)==v
 extend('研究进度.md','4e621490b940f3acf8939cd3159599ccbf00e0cb5b7983e6519f6a217ac08eb1',"""
## 2026-12-26　1.5.0 研究 21　增加短线监督的同折对照

[研究记录](1.5.0研究-21/研究记录92.md)　[新增监督](1.5.0研究-21/新增监督124入选.csv)　[空间隔离](1.5.0研究-21/空间检查91.csv)　[同组比较](1.5.0研究-21/同组对照92.csv)　[工程测试](1.5.0研究-21/工程汇总92.csv)　[复算](1.5.0研究-21/复算92.md)

从第 108 至 124 批纳入 220 条有效独立地面监督线，其中 201 条不足 10 公里。独立测绘与区域独立分开计数。只有 CEV98866 满足与全部旧地理资料的隔离，其他路线按重分后的家族和 10 公里格网清退。开发样本达到 1,517 条。旧常规 787 条原样保留，未启用正式预留。

第 91、92 轮未通过。相同折上只加新监督，JAXA 三种子常规 P90 由 8.86%、8.46%、8.66% 变为 8.38%、8.85%、8.93%，差异区间均跨零。NASA 同权重另算，结果也未达标。两组各失败 5 项工程条件。264 条同版公告中 249 条的 3D 距离更接近公布值，距离改善不抵消高程失败。保持 1.4.0，未改产品。

从空目录重算 215 份输出，全部逐字节一致。归档后复核 460 件。另一路径重算双源 25,944 条次。[研究清单 92](1.5.0研究-21/研究清单92.json) 的 SHA-256 为 a26691a615365ac8d084b92dda34459b147649891890e8b700ea2f3ad2122caa。
""")
 extend('独立使用说明.md','4c99d0ca58853df03817dbe42f9df0f1a843b5ba51f409a659d4e7a434760d81',"""
## 新增 220 条监督与配对扩样

[研究 21 的命令、环境和依赖](1.5.0研究-21/复算92.md)　[实验结论](1.5.0研究-21/研究记录92.md)。离线入口 reproduce92.py，使用第 15 至 20 包和原料库暂存前 61 层。研究清单摘要见[进度](研究进度.md)。在全新工作目录按 raw 模式重建监督、空间隔离、固定权重的双源推理与独立复算。门槛未过。
""")
if __name__=='__main__':publish92()
~~~~~

## 后期/index97.py

原文 SHA-256 00bd4fec8f0868eb1484b1c660925a1b7fe3523d39502146ff2ca4c86ca98edc

~~~~~python
from index90 import *
if __name__=='__main__':
 f=D/'1.5.0研究-23/研究清单97.json'
 assert __debug__ and sha(f)=='1ac5d695ee71a42df22a0a8fbdc7b3d169998f4db558274c5b791de69a5648f3'
 for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','0c49ae06ca03080b856577c6e0f03f2b23e3ad05855e3374ecdb32579e8b1cd8',"""
## 2026-12-26　1.5.0 研究 23　点位误差和两种地面参考

[研究记录](1.5.0研究-23/研究记录97.md)　[测绘对照](1.5.0研究-23/测绘对照97.csv)　[复算命令](1.5.0研究-23/复算97.md)

第 95 至 97 轮。5 米扰动可提示风险。它没能稳定指示累计升降应当增加还是减少。受支持的 13 条持续失误困难短线中，5 米四个方向里没有一条能在两个方向恢复达标。81 条常规短线按相同原线、站位与 80 米平滑配对，法国 IGN 格网的升降均值较同系列点服务多 0.93 米每公里。双向较大差异的 P90 为 6.07%。没有切换测绘来源、替换验收分母或重训。第 22 包保留给并行开展的香港整区验证。

新目录重算 20 件逐字节相同。归档后核验 33 件。[研究清单](1.5.0研究-23/研究清单97.json) 的 SHA-256 为 1ac5d695ee71a42df22a0a8fbdc7b3d169998f4db558274c5b791de69a5648f3。
""")
 extend('独立使用说明.md','370c7aacbe0209ff4e6479f9a247269479215f7407bce0ae6b8a68ca9a575fcb',"""
## 定位和测绘取样敏感性复核

[研究 23 的复算](1.5.0研究-23/复算97.md)使用研究 21 及更早的离线材料，无需香港增量和 GPU。位置平移与同源测绘只解释结果，不改变原有验收。摘要见[研究进度](研究进度.md)。
""")
~~~~~

## 后期/index104.py

原文 SHA-256 bb5cce080331c03f1170c4a03a62591088eb7d80f743818178dc3b9e97764e41

~~~~~python
from index90 import *
if __name__=='__main__':
 f=D/'1.5.0研究-26/研究清单104.json'
 assert __debug__ and sha(f)=='c7af64dfc2749d30bbeef54bb1b2bfa5c35baf49492c7895b3c757e8e628a298'
 for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','ccc000329085e002796895159d97f909e8aeec18cc2ad0726f84077505dc303a',"""
## 2026-12-26　1.5.0 研究 26　弦长与方向对采样的影响

[研究记录](1.5.0研究-26/研究记录104.md)　[分组与区间](1.5.0研究-26/同组对照103.csv)　[复算说明](1.5.0研究-26/复算104.md)

第 101 至 104 轮。固定 JAXA 和原线训练，双源单独回放。原件先放宽至 50 米点距，再按原布站计算，弦长和方向输入足以解释历史 12 个失败中的 8 个和低起伏 14 个中的全部。去掉 15 列输入重训后低起伏 P95 由 11.60%–12.44% 降至 4.75%–5.20%，但旧的 787 条常规路线 P90 从 8.09%–8.52% 变为 9.21%–9.26%。A 三种子均未通过。大尺度手工方向更新也没有通过预先规定的弦长稳定判据，停止该构型训练。保持原始轨迹不变，后续在算法内部另查插点。

已独立复算 23,304 份剖面。新目录由冻结权重逐字节重建 138 件，归档后 215 件复核通过。[研究清单](1.5.0研究-26/研究清单104.json) 的 SHA-256 为 c7af64dfc2749d30bbeef54bb1b2bfa5c35baf49492c7895b3c757e8e628a298。研究 22、24、25 的编号已分别预留给并行的香港、法国精细格网及新增几何验证。正式预留未打开。
""")
 extend('独立使用说明.md','af3897247123c397e1cd9f6df4604e43684d9912fbe4845084da3992cb1f374a',"""
## 点距对照的离线验证

[研究 26 复算入口](1.5.0研究-26/复算104.md)只依赖研究 15 至 21 及原料库。全量复算在新目录重建单因素删除后的双源剖面与工程扰动，不需网络。调查设计、对照组和阈值均在同一归档。
""")
 extend('官方数据异常台账.md','b9f64c5d6a8b01692eb9fa5219f22920853a8f23bbf3eb388acf305dede80520',"""
### 第 103 轮同版距离的反例

[264 条 JAXA 同版对照](1.5.0研究-26/JAXA对照公告103.csv)及[NASA 对照](1.5.0研究-26/NASA对照公告103.csv)。JAXA 主种子去掉几何信息后，WGS84 斜距比平距更接近公告的条数从 248 升至 250，常规十折升降 P90 却从 8.09% 退至 9.24%。两组统计分母不同，只说明按里程接近度选择算法的风险。未据此判定赛事公告有错，未将同一批次重新计作新增样本。
""")
~~~~~

## 后期/index111.py

原文 SHA-256 f357c9d2263b5f27339324a2ec0b43440243d8e8126c993cfddfc9506765a501

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,j,w in [(25,100,'6982ad938e3cc0a481f323259f08eaf921b786b0437a134c607c5a4aeec08379'),(27,111,'6f65e68732bb4f606dfe3d4218409c65a8d0fd043d8a387a726f13346815bb1f')]:
  f=D/f'1.5.0研究-{n}/研究清单{j}.json'
  assert __debug__ and f.resolve()==f and sha(f)==w
  for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','1b396458e3c2e8c904bad7fd7ce94162cd8630b5dda33a690d66790f9eb4ad17',"""
## 2026-12-26　研究 25 与 27　跨运动几何和内部插点

[研究 25](1.5.0研究-25/研究记录100.md) · [逐线](1.5.0研究-25/增补监督100逐线.csv) · [复算](1.5.0研究-25/复算100.md)

法国 175 条增补 GPX 可用 155 条，含 111 条短线。仅 3 条可视为全新独立家族，98 条要用排除相邻地区后的已有折，54 条待联合重分折。旧有权重对步行与骑行的表现分化。JAXA 主种子的步行常规组累计 P90 为 6.42%，骑行为 19.30%。骑行最大三个误差均低估，未达到精度目标。独立复算重建 37 份，归档后 94 项核对通过。[清单](1.5.0研究-25/研究清单100.json) 摘要 6982ad938e3cc0a481f323259f08eaf921b786b0437a134c607c5a4aeec08379。

[研究 27](1.5.0研究-27/研究记录111.md) · [原始密度](1.5.0研究-27/读取前点距110.csv) · [复算](1.5.0研究-27/复算111.md)

高程计算负责内部布点。原始文件不改，不设导入点距下限。原线先细分到 10 米再布约 20 米站位。130 条真实密点原线的独立测绘对照不支持改成曲线插点。研究进程内只修正单调判断的浮点容差，2,212 对等里程线性插点的最大升降差由 0.529 米降至 1.86×10⁻⁷ 米。该修正没有解决抽稀导致的真弯道和里程变化。六组模型仍各有工程项未通过。全量空目录重建 28 份，归档后 46 项逐一复核相同。[清单](1.5.0研究-27/研究清单111.json) 摘要 6f65e68732bb4f606dfe3d4218409c65a8d0fd043d8a387a726f13346815bb1f。

两包均为开发研究。正式算法基线仍为 1.4.0，正式预留未使用，未改动 PCS、手表及原料库正式索引。
""")
 extend('独立使用说明.md','ce6bc908a390030ef87b683fc75191a85ca06f5201765d4ca0a709d9bd886fe2',"""
## 扩样与高程内部预处理

[研究 25](1.5.0研究-25/复算100.md)依赖第 15 至 21 包和截至第 77 批的原料库视图。保留法国、香港的原始任务及空间核查材料。[研究 27](1.5.0研究-27/复算111.md)依赖第 15 至 21 和 26 包。二者不依赖彼此，都提供完整重放、复算评分和只读材料审计三种入口。使用新目录避免覆盖既有证据。不要用研究 27 的原件点距110.csv 判断原始密度，需用读取前点距110.csv。
""")
~~~~~

## 后期/index119.py

原文 SHA-256 ca6b8dd846f994faf3944028b49e16f08de3765510c55cc57a8889bbeb85e7f4

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,j,w in [(29,114,'83949ed9900fd76f9668c0cd29a7e4b8c020fc9deddd72aa0e38d435cefbc614'),(30,119,'ad93363d208d9aae6e9746a741a796f482c8450a37895f9345c33202406a0302')]:
  f=D/f'1.5.0研究-{n}/研究清单{j}.json'
  assert __debug__ and f.resolve()==f and sha(f)==w
  for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','aa0fd0909f070f0ced73e55b769cb164904331325d48940127ea680ab61cd251',"""
## 2026-12-26　研究 29 与 30　轨迹点距、真实测绘响应和短线误差

[研究 29](1.5.0研究-29/研究记录114.md) · [输入分解](1.5.0研究-29/因子分解112.csv) · [复算](1.5.0研究-29/复算114.md)

50 米抽稀时，显式几何输入贡献约两至三成，弦长的影响最大。745 条原线用同一批地面格网复核，常规组真实升降变化 P95 为 4.58%，原困难组的 35 条子集为 10.26%。CEV43306 虽缩短约 317 米，地面爬升却增加约 30 米。内部布点保留，不能要求缺失弯道前后的折线拥有相同标签。独立全重放再生 31 项，42 项相同，归档 44 项已核。[清单](1.5.0研究-29/研究清单114.json) 摘要 83949ed9900fd76f9668c0cd29a7e4b8c020fc9deddd72aa0e38d435cefbc614。

[研究 30](1.5.0研究-30/研究记录119.md) · [开发判定](1.5.0研究-30/开发验收118.csv) · [工程结果](1.5.0研究-30/工程汇总118.csv) · [复算](1.5.0研究-30/复算119.md)

训练时仅在有配对地面监督的路线交替使用真实稀疏路径。对路径变化的响应改善，JAXA 常规 P90 却升至 8.46%、8.75%、8.56%，50 米工程两组仍未过。三个种子均未达到 6%。311 条常规短路线中远距段误差同号率只有 50.7% 至 50.9%，不支持一个全线补偿因子。独立全重放再生 163 项，239 项相同，归档 241 项已核。[清单](1.5.0研究-30/研究清单119.json) 摘要 ad93363d208d9aae6e9746a741a796f482c8450a37895f9345c33202406a0302。

保留 1.4.0，正式预留未开启。算法自行插点，导入端无额外密度约束。
""")
 extend('独立使用说明.md','1ae9bb61b1018b4d68299f407aa78c3cc4d9c470ffc9a0f7f3cf302fb7730a43',"""
## 轨迹点距与真实地面变化

[研究 29](1.5.0研究-29/复算114.md) 复算 112 至 114 轮。[研究 30](1.5.0研究-30/复算119.md) 在上一包基础上复算 115 至 119 轮。full 使用已冻结权重，在本地新目录内重建前向和统计，不访问网络。研究 30 仅提取必要历史文件，复算本身不改变原料。备份时保留先前的研究包和相应原料库快照。
""")
 extend('官方数据异常台账.md','80250adfbc0c3ee6607e61689f1b1e47c08685767cdc236971e6ade1979eedfc',"""
## 2026-12-26　相同版本 264 条的距离对照

[逐条证据](1.5.0研究-30/JAXA对照公告118.csv) · [家族等权结果](1.5.0研究-30/JAXA公告汇总118.csv) · [复算](1.5.0研究-30/复算119.md)

原始 GPX 的 WGS84 水平距离与同版公告平均绝对百分差为 0.969%。研究 30 的三个 B 剖面分别生成 3D 距离，差异为 0.241%、0.240%、0.241%，249、250、249 条更接近公告。对同一几何的独立地面斜距，3D 平均绝对差为 0.386、0.388、0.384 米/公里。保留全部相反个案。该组数据没有证明主办方都采用斜距，不能据此判定某条公告错误或按公告调节坡度。
""")
~~~~~

## 后期/index123.py

原文 SHA-256 ca0c9410885b9a3ede1c881bc150c8ce2a98d6b694fc9bf8d217e23c56121f86

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,j,w in [(32,121,'6bdbf183022824ea6ab74d11ec4cfb587fafccb3f1370eed95d0e5fcfe857a93'),(33,123,'e294c5111bdf51db14eec11868b38d6affc42dcf84373b0035bc2492dd46e22a')]:
  f=D/f'1.5.0研究-{n}/研究清单{j}.json'
  assert __debug__ and f.resolve()==f and sha(f)==w
  for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','0150c5c0e9f019a560f405332dedb2b681c977b061e32ae46edd1d82455efa51',"""
## 2026-12-26　研究 32、33　真实地面邻域、二维偏差场和方向信息

[研究 32](1.5.0研究-32/研究记录121.md) · [15 米邻域信息](1.5.0研究-32/横向比较120.csv) · [偏差场判据](1.5.0研究-32/场判据121.json) · [复算](1.5.0研究-32/复算121.md)

130 条常规路线已知四个邻点的真实地面偏差时升降 P90 可达 5.42%，这个诊断使用了测绘答案。随后只从 JAXA 估计偏差场，三个种子的开发常规 P90 为 10.52% 至 10.70%，弱于同折 L 的 8.09% 至 8.52%。500 米分段误差改善不足 1%，没有达到预定 5%。停止此偏差场的联合训练。独立全重放再生 32 项，99 项相同，归档 101 项已核。[清单](1.5.0研究-32/研究清单121.json) 摘要 6bdbf183022824ea6ab74d11ec4cfb587fafccb3f1370eed95d0e5fcfe857a93。

[研究 33](1.5.0研究-33/研究记录123.md) · [远处纹理](1.5.0研究-33/外圈比较122.csv) · [方向信号](1.5.0研究-33/横断分层123.csv) · [复算](1.5.0研究-33/复算123.md)

第 122 轮和 123 轮先检验地形信号。外圈纹理在 309 条常规短线上的条件相关只有 0.023 至 0.056。法向起伏在 782 条常规路线的百米局部方向与预期相反，累计相关区间也都跨零。按设计停止，两轮都未追加训练。全重放再生 11 项，18 项相同，归档 20 项已核。[清单](1.5.0研究-33/研究清单123.json) 摘要 e294c5111bdf51db14eec11868b38d6affc42dcf84373b0035bc2492dd46e22a。

继续保留 1.4.0，正式预留封闭。需要插点时由算法内部按原始折线完成，导入程序和原始文件保持不变。
""")
 extend('独立使用说明.md','f0b0cc13e9ff6035910db6553fb846c02251064cf4d4039064852fc45975b755',"""
## 地面偏差场和纹理诊断

[研究 32](1.5.0研究-32/复算121.md) 已从锁定权重复建 120 至 121 轮结果。[研究 33](1.5.0研究-33/复算123.md) 继续读取相同冻结 L，复建 122 和 123 轮信号及家族统计。两包均支持 full 本地运行。前者的地面邻域诊断只能在测绘齐备的样本上重现，不能作为单源推理入口。
""")
 extend('官方数据异常台账.md','9571dd816d8a0cd4a468522c98157744477b7fd8937ce05153bb32ae0bdedc61',"""
## 2026-12-26　公告距离接近但升降误差变大的例子

[公告依据](1.5.0研究-32/场公告来源121.csv) · [同版 264 条逐线](1.5.0研究-32/JAXA场公告逐线121.csv) · [同版汇总](1.5.0研究-32/JAXA场公告汇总121.csv) · [独立地面对照](1.5.0研究-32/研究记录121.md)

三个偏差场种子的 WGS84 三维里程相对公告平均绝对百分差均约 0.239%，约 94% 路线比水平里程更近。对测绘斜距却有 0.508 至 0.511 米/公里的平均绝对差，高于研究 30 的 0.384 至 0.388 米/公里。常规升降 P90 也更差。公告里程保留作对照，不参与模型选择。
""")
~~~~~

## 后期/index127.py

原文 SHA-256 1414ed2a96dd3269b4a1b961e931f758720c3065c0c90ee912c109ac3841ebb0

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,j,w in [(24,98,'5691267c917a05ee57aa6a2b7b5afa4c16dfc58ac8a096990ae00eae1514205e'),(34,127,'12e43b5a216b5c102d20b5975fff55bde87ce41301833449e45824c878b2ab5a')]:
  f=D/f'1.5.0研究-{n}/研究清单{j}.json'
  assert __debug__ and f.resolve()==f and sha(f)==w
  for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','ae605ac12bf937b8367bb37b8f0bfe462e771ba716db1fa116b24300aee1c8f1',"""
## 2026-12-26　研究 24、34　地面格网规格、路线点距及训练标签

[研究 24](1.5.0研究-24/研究记录98.md) · [同图分辨率](1.5.0研究-24/同图分辨率98.csv) · [复算](1.5.0研究-24/复算98.md)

20 个独立选取的法国短线家族，13,398 个站位，在同样范围从 IGN 512 改用 1536，升降与既有 IGN 点服务的平均较大差从 0.956 降为 0.071 米/公里。未证明差异仅由一个采样机制引起，不替换既有参考。重放再生 7 项，16 项相同，全部 18 项已核。[清单](1.5.0研究-24/研究清单98.json) 摘要 5691267c917a05ee57aa6a2b7b5afa4c16dfc58ac8a096990ae00eae1514205e。

[研究 34](1.5.0研究-34/研究记录127.md) · [原线与稀疏线](1.5.0研究-34/分段分层125.csv) · [格网反演](1.5.0研究-34/重建分层126.csv) · [评分上限](1.5.0研究-34/粗图上限127.csv) · [复算](1.5.0研究-34/复算127.md)

191 条配对线的分段数效应不足以解释 50 米点距误差。二阶格网修正在理想采样下有用，应用于真实 JAXA 使 114 条常规三种子的 P90 和分块误差都增加。104 条旧格网线中常规 69 条，假设误差清零仍有 7.29% 至 7.68% 的常规 P90。也未能将第 91 轮失利归因于测绘规格。全部保留原分母。重放再生 28 项，39 项相同，全部 41 项已核。[清单](1.5.0研究-34/研究清单127.json) 摘要 12e43b5a216b5c102d20b5975fff55bde87ce41301833449e45824c878b2ab5a。

产品保持 1.4.0。插点由高程算法在内存中沿原始线段完成，原件及导入程序不变。正式预留未启用。
""")
 extend('独立使用说明.md','3146b7143334c13f21bd19c2c5acb6da55cc6f0e252b383d06f3eef64a97ae86',"""
## 采样密度与参考测绘的差异

先按 [研究 24](1.5.0研究-24/复算98.md) 核实同图三倍细分和原有点响应，再按 [研究 34](1.5.0研究-34/复算127.md) 重放分段、二阶差和来源敏感性。两项均在新目录运行，无须网络或 GPU。原件、路线和参考按版本及摘要从原料库定位，统计保留旧层，不用后来的补图替换初始未覆盖项。
""")
 extend('官方数据异常台账.md','266a7c0f1b3c08303272a39802c08c600035f6d4abd2d27e8351a7e31d773f1e',"""
## 2026-12-26　研究 24、34　排除测绘规格对公告复核的干扰

[同图面积对照](1.5.0研究-24/研究记录98.md) 中细图比粗图接近原有点响应。[参考变更时 6% 判定的翻转](1.5.0研究-34/参照翻转127.csv) 显示固定 L 的 162 条常规配对路线，三个种子各有 25 至 29 条从通过变为超限，反向 2 至 4 条。区别来自换用地面格网参照，不能证明赛事方误报。没有因此改动任何官方数值、原始轨迹或训练标签。线路版本、参考产品、取样、平滑方式与公告证据必须分别保留。
""")
~~~~~

## 后期/index133.py

原文 SHA-256 586f1953491f8df5dce01038f80cd9ed7ce6bebae86665adb76cdc4020d9f3bb

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,j,w in [(35,131,'1549665dd5950941bd74ca45e3d4fb6cfec22d82a7639bda5bab30be08ce23df'),(36,133,'bc2171f920315ad12ac6705359e1a692b860bc88f269356c08fd672010b8a584')]:
  f=D/f'1.5.0研究-{n}/研究清单{j}.json'
  assert __debug__ and f.resolve()==f and sha(f)==w
  for name,h in json.loads(f.read_bytes()).items():assert sha(f.parent/name)==h
 extend('研究进度.md','8b9b7840711a8f5081a3cfe0599258ef6901c6f1a905d120a098542924cb81d2',"""
## 2026-12-26　研究 35、36　共同失误与空间分配

[研究 35](1.5.0研究-35/研究记录131.md) · [全部门槛](1.5.0研究-35/合成门槛129.csv) · [中间站分析](1.5.0研究-35/中站逐线130.csv) · [复算](1.5.0研究-35/复算131.md)

方向不确定性的改善未跨过半数有效地区。按固定权重合成七条模型剖面，三个种子常规 P90 为 9.26% 至 9.37%，均未达标。三种子和七模型一致超 6% 的常规路线有 57 条，37 条偏低、20 条偏高、40 条不足 10 公里。只多取 JAXA 中间站不足以消除共同偏差。已知总量时等强水平扩散也只让 20 条高估中的 15 条达标。[清单](1.5.0研究-35/研究清单131.json) 共 53 项，复算 51 项相同，其中 37 项再生。摘要 1549665dd5950941bd74ca45e3d4fb6cfec22d82a7639bda5bab30be08ce23df。

[研究 36](1.5.0研究-36/研究记录133.md) · [高度范围](1.5.0研究-36/垂直分组132.csv) · [错位对照](1.5.0研究-36/位置分组133.csv) · [复算](1.5.0研究-36/复算133.md)

给定地面总量时统一调整每站可移动的垂直范围，常规 786/787 条、共同高估 20/20 条可达 6%。统一半径方案的分块退化仍超过诊断限制。修正强度按地形沿线分配，常规分块米差相对全线统一减少 4.38%，相对位置错开减少 6.79%。有训练价值，尚无实际推理优势结论。[清单](1.5.0研究-36/研究清单133.json) 共 24 项，复算 22 项相同，其中 12 项再生。摘要 bc2171f920315ad12ac6705359e1a692b860bc88f269356c08fd672010b8a584。

两包均只用于研究。保留 1.4.0，不改导入、手表或产品，不动正式预留。
""")
 extend('独立使用说明.md','5f869a4ea8a3e7cd1299a89334beddcc0ef194b37d5ff4ea24c10b68844af260',"""
## 多模型误差与垂直约束

依次使用 [研究 35](1.5.0研究-35/复算131.md) 和 [研究 36](1.5.0研究-36/复算133.md) 的离线复算命令。后者在用户指定的新目录临时编译 C++17 源码。两者都不训练新参数，须保留已有研究包和原料库索引。请区分真实合成剖面与读取地面后得到的可达性诊断。后者禁止用作推理输入和上线成绩。
""")
 extend('官方数据异常台账.md','9a40b9a892e7f6f3b9e5bda9ea967c9141121aa1f5fa9e08289d2321f789787f',"""
## 2026-12-26　研究 35、36　斜距、公告和累计值分别校验

[264 份同版公告与原件摘要](1.5.0研究-35/合成证据129.csv) · [逐条公告差](1.5.0研究-35/合成公告129.csv) · [家族等权统计](1.5.0研究-35/合成里程129.csv)

第 129 轮 F 三种子各有 250/264 条的 WGS84 斜距比平距更接近公告，其余 14 条不能按这一规律处理。相对同原线地面斜距，264 条都改善。公告距离误差 P90 从 1.96% 降至约 0.58%。同一剖面的常规累计升降 P90 仍然高于 9%。没有用公告调训练权重或补全缺失下降值。第 132、133 轮输入了地面总量，只能检查形状和表达范围，不能据此判断赛事方公布值对错。
""")
~~~~~

## 后期/index135.py

原文 SHA-256 259f3466575e94a1ad5ce05631353bd5c8dfed10af7c1bad669b358e452e7bea

~~~~~python
from index90 import *
if __name__=='__main__':
 f=D/'1.5.0研究-37/研究清单135.json'
 assert __debug__ and f.resolve()==f and sha(f)=='72f24a99fac5797b6b46b558404901367baf9add35dd319634eea88a42688e10'
 manifest=json.loads(f.read_bytes());assert len(manifest)==369
 for name,h in manifest.items():assert sha(f.parent/name)==h
 extend('研究进度.md','1f62dbbe51d6cb0ec9102b9dc08ab87e7a13f24b0502c9fe28793bb04c23200d',"""
## 2026-12-26　研究 37　沿线可变的高程容许范围
[研究记录](1.5.0研究-37/研究记录135.md) · [开发验收](1.5.0研究-37/开发验收135.csv) · [工程扰动](1.5.0研究-37/工程汇总135.csv) · [独立算术复核](1.5.0研究-37/独立复核135.csv)

第 134–135 轮在原 1,297 线比较两个 6,313 参数模型。常规 P90 分别为 11.52%–11.84% 和 11.37%–11.72%，均未达到 6%，局部容许范围未解决全线偏差。两臂均停止，保留 1.4.0 和历轮比较基线。无预留集启用。另见[原料进展与交接](采集接续-135/采集接续135.md)。
""")
 extend('独立使用说明.md','1beb39e203fde358721f68ca6ae7bbf150ae3d81a282c0953ec39036296e2e98',"""
## 研究 37　容许范围模型
[复算条件](1.5.0研究-37/复算135.md) · [研究清单](1.5.0研究-37/研究清单135.json) · [接续清单](采集接续-135/接续清单135.json)。先校验输入摘要。只读检查直接使用现存原件，输出单独定向到研究临时目录。归档中复算时使用的工程子集与开发集不能充当最终测试集。
""")
 extend('官方数据异常台账.md','0945b6c6273c293a3424c3ea9eb7f5c529b1fc5993d43c3ca26b8e78f93db2a9',"""
## 研究 37　里程改善与升降偏差分开核对
[同版公告依据](1.5.0研究-37/公告凭据135.csv) · [JAXA 逐条](1.5.0研究-37/JAXA对照公告135.csv) · [NASA 逐条](1.5.0研究-37/NASA对照公告135.csv)

264 条同版赛事中 A 各种子有 250 条三维距离更接近公告，里程绝对误差 P90 从水平的 1.96% 降到 0.56%–0.58%，但常规累计升降退化。Snowbasin 2026 28K 下降仍缺少唯一证据，保留空白。距离偏差不能单独证明公告爬升有误。
""")
~~~~~

## 后期/index138.py

原文 SHA-256 886c3a811315762a502d6a90b1fc019da5effcd398f8b3631e70ed5c07c52291

~~~~~python
from index90 import *
if __name__=='__main__':
 f=D/'1.5.0研究-38/研究清单138.json'
 assert __debug__ and f.resolve()==f and sha(f)=='002d24dabda8f6b96987a3751b3dedfb00c003cd5b034f40ab0c6984c087ab03'
 manifest=json.loads(f.read_bytes());assert len(manifest)==380
 for name,h in manifest.items():assert sha(f.parent/name)==h
 extend('研究进度.md','dd4865955f75a7d38a4905ac8d0cbfd1dba5d6950e3c40c77dded765ce8688c8',"""
## 2026-12-27　研究 38　指定局部坡折修正方向
[结论](1.5.0研究-38/研究记录138.md) · [开发对照](1.5.0研究-38/新增总览138.csv) · [工程扰动](1.5.0研究-38/工程汇总138.csv) · [幅度上界](1.5.0研究-38/幅度上界144.csv)

137–138 轮两种模型常规 P90 为 10.43%–11.02%，分别有一个种子通过全部工程项，没有种子通过精度要求。停止这两个结构。143–144 轮表明修正方向和幅度都存在问题，单纯放大无望。另起的 140–142 轮考察独立家族和训练权重，分开归档。
""")
 extend('独立使用说明.md','b6851adbbec3925bc831c8179324affe7099529ec711335f72acbe06139ed07f',"""
## 研究 38　两源只读重放
[复核入口](1.5.0研究-38/复算138.md) · [研究清单](1.5.0研究-38/研究清单138.json)。清单 SHA-256 为 `002d24dabda8f6b96987a3751b3dedfb00c003cd5b034f40ab0c6984c087ab03`。从历史原件、旧同源先验和 108 份冻结权重核对 23,304 条剖面，实际重放站高、升降、三维总长最大差均为零。只读入口无需生成数据副本。
""")
 extend('官方数据异常台账.md','b19d3dbcc16eb9939d0f469c42157582aa837b35329ed2369a3858483e64cdcd',"""
## 研究 38　公告里程与地面斜距排序不同
[证据](1.5.0研究-38/公告凭据138.csv) · [JAXA 汇总](1.5.0研究-38/JAXA公告汇总138.csv) · [NASA 汇总](1.5.0研究-38/NASA公告汇总138.csv)

264 条同版本路线中，NASA 单源三维里程对公告的误差 P90 为 0.54%–0.55%，JAXA 为 0.56%–0.59%。对同路线地面斜距，NASA 平均偏差绝对值为 0.654–0.699 米/公里，JAXA 为 0.423–0.443 米/公里。两种依据给出不同排序，暂不判定赛事公告错误，未将公告用于模型调整。
""")
~~~~~

## 后期/index149.py

原文 SHA-256 fa91bbcbc6c063c4165828a2ad5d6697e15ca2bfc649fd16d0adfaee49835b75

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(39,142,'030d0483532e1a85d765e42badd828cfd4aed76bcefe80ccfb0372fd3a27af10',425),(40,149,'3c4d9f367eac6e37730937c02b6dd5667dc4b91e0611d2cd523d1bff985e1337',303)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','2fcf2d519310abab0c50ec00baa62f232b80beeb8b57cebe7108f2b62579f96d',"""
## 2026-12-27　研究 39、40　增加训练区域与减少超限

- [研究 39](1.5.0研究-39/研究记录142.md) 合并 1,672 条后为 115 个相连家族。训练内改变权重能改善短线，但不能稳定改善全体。常规 P90 为 8.35%–9.05%，六种组合均未达到 6%，工程每组失败 3–7 项。[美国补测](1.5.0研究-39/美国既有邻近147.csv)四条中三条与旧路线接近。
- [研究 40](1.5.0研究-40/研究记录149.md) 局部模型加罚全程超限后，常规 P90 为 8.64%–8.81%。三个种子均未同时降低 P90 和家族加权超限率。[同源粗网诊断](1.5.0研究-40/粗网分层150.csv)不支持直接恢复短坡。保留旧 L65 和 1.4.0，不启用正式预留。
""")
 extend('独立使用说明.md','c69cfd832ecdecd892fdfba931ae476f162e130022410c6cbff138077e5fa524',"""
## 研究 39、40　合并空间家族后的 CPU 逐点回放

[39 入口](1.5.0研究-39/复算142.md)与 [40 入口](1.5.0研究-40/复算149.md)只读复用归档原件。分别重放 27,804、13,902 条，逐站与派生量最大差均为零。清单分别为 [142](1.5.0研究-39/研究清单142.json) 和 [149](1.5.0研究-40/研究清单149.json)，SHA-256 依次为 030d0483532e1a85d765e42badd828cfd4aed76bcefe80ccfb0372fd3a27af10 和 3c4d9f367eac6e37730937c02b6dd5667dc4b91e0611d2cd523d1bff985e1337。
""")
 extend('官方数据异常台账.md','a2138c4b820b1d753c283e03f35fe3c6958f64f15fc7c88dcb483dee261dca48',"""
## 研究 39、40　同版公告与测绘分别核对

[39 公告凭据](1.5.0研究-39/公告凭据142.csv) · [39 JAXA](1.5.0研究-39/JAXA对照公告142.csv) · [39 NASA](1.5.0研究-39/NASA对照公告142.csv) · [40 JAXA](1.5.0研究-40/JAXA对照公告149.csv) · [40 NASA](1.5.0研究-40/NASA对照公告149.csv)

同一批 264 条，未增加独立公告数量。WGS84 由平面距离改为同剖面三维距离后，研究 39 的 JAXA 各组合有 248–250 条更接近公告，研究 40 为 248–249 条。研究 40 相对公告的平均绝对百分差约 0.244%，相对独立地面三维距离的误差为 0.378–0.390 米/公里，累计升降常规 P90 依然超过 8%。公告近似一致不能验证高程正确。[美国版本核对](1.5.0研究-39/美国复核空间147.csv)中的三条计时转换原料重新转换后 GPX 摘要变了，逐段经纬度及顺序均相同。按原版复用，不将转换器差异判断为赛道改版。
""")
~~~~~

## 后期/index153.py

原文 SHA-256 be22052bcf34742f4d5846c9514bb7d86a544caa1e0a4aff2bd1c92768d4a2a5

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(41,153,'dd47d45359d1466be5403b217721fa6cfbac144ab255f99fbb18fba930258844',316)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','2478d09a69e6f22a0078d1197a5a7708fcd7f477fc9789ed02567c1dcb38c70c',"""
## 2026-12-27　研究 41　连续坡段的边界

[段界分配](1.5.0研究-41/研究记录153.md)降低了连续坡段监督误差的均方根值，三种子常规 P90 仍有 8.61%–8.90%，均未胜过同折 141C，工程未通过 4、3、3 项。更换五个分段起点求平均也未通过。两条路线均停止。保留 1.4.0 和 L65，无正式预留启用。

[原料回执 106–111](采集接续-155/采集接续155.md)新增 7 条香港短线和 2 条奥地利常规线可监督。另对[新西兰 Tarawera](1.5.0研究-41/新西兰赛事复核156.md)三条已冻结原线完成独立地面复核。T21 仍超限，T50 三个种子均通过单线 6% 检查。三条属同一家族。
""")
 extend('独立使用说明.md','1dcc1647e13f46f043a5c686e2a4e1b8c4684f4c5efe9f3231247651d9239444',"""
## 研究 41　段界修正复算

[只读命令](1.5.0研究-41/复算153.md)使用已有原件，CPU 验证 13,902 条与冻结记录逐点一致。[研究清单 153](1.5.0研究-41/研究清单153.json)有 316 项，SHA-256 为 dd47d45359d1466be5403b217721fa6cfbac144ab255f99fbb18fba930258844。另见[采集交接](采集接续-155/采集接续155.md)。
""")
 extend('官方数据异常台账.md','fc20ad1401bfe953bced64aeb85ea715ba35936dc69d64e91ed6dd31931140d5',"""
## 研究 41　补充奥地利与新西兰公告对照

- [原有 264 条](1.5.0研究-41/JAXA对照公告153.csv)不重复计数。WGS84 三维距离在三个种子上分别有 249、248、249 条更接近公告。另见 [NASA](1.5.0研究-41/NASA对照公告153.csv)。
- [奥地利](采集接续-155/奥地利公告108_12_14.csv) 的 KAT100 75 公告 74.746 公里、升降 4,118 / 4,101 米，测绘三维 73.407 公里、升降 4,066 / 4,059 米。Fanningbergtrail 公告爬升 2,300 米，测绘 2,214 米。保留届次待核，不补写公告下降。
- [新西兰](1.5.0研究-41/新西兰赛事复核156.md) 2025 T21 公告比地面多 78 / 83 米，T50 少 85 / 92 米。2026 T14 少 50 / 62 米。改用地面三维后距离仍分别短约 426、468、80 米。[对应原件和公告来源](1.5.0研究-41/新西兰赛事公告156.csv)。数据年代、网页版本、通行面及平滑尺度均可能造成差异，不据此断定主办方有误，不作为训练标签。
""")
~~~~~

## 后期/index164.py

原文 SHA-256 5432ae991d041d708e3f1d4bf769c071a9cd7d81e6e809e27258e999568832e7

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(42,161,'b818e85a130dacf172260aefec95563361ef80ba3afa23837d057113524261a7',34),(43,164,'3e79d24878c0c4c13838f56c29c30e2befc7dddf904b3fa5b319ab3e6fbc0315',120)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','792ccd02fc73b26ae9bf001337d4f5320ec026bbc720d1860668b67aff106518',"""
## 2026-12-27　研究 42、43　配对训练与二维测绘窗口

- [研究 42](1.5.0研究-42/研究记录161.md) 用 193 份疏线各自实际地面的相对变化做监督。历史 50 米点距 P95 降至 3.02%–3.61%。低起伏 50 米仍有 5.20%–6.07%，半站移相 1.10%–1.21%，三个种子均失败两项。一次三点平均使先验稳定，接入后仍失败两项。两实验均未启动额外精度训练。
- [研究 43](1.5.0研究-43/研究记录164.md) 用 95,942 个二维窗口学习短坡折返。相比只看中心线，两侧地形降低低起伏组 12%–13% 的分块误差，却让常规增加 10%–12%，四个可判整区仅一个获益。按预注册终止。折返幅度只作信息诊断，不能当作准确累计升降。
- 上述实验没有满足推进条件的候选。未修改 1.4.0，保持 6% 常规门槛与正式预留关闭。
""")
 extend('独立使用说明.md','15df4bd6f83d4a5354acac03abe215af3a4a3d4a821b5e68814be777f784e48c',"""
## 研究 42、43　工程门槛与二维实路复算

[42 独立计量](1.5.0研究-42/复算161.md)复算 14,220 行和 360 项门槛。[清单 161](1.5.0研究-42/研究清单161.json) SHA-256 为 b818e85a130dacf172260aefec95563361ef80ba3afa23837d057113524261a7。

[43 独立实现](1.5.0研究-43/复算164.md)重新计算 1,324,186 站的 13,594 份局部预测序列。[清单 164](1.5.0研究-43/研究清单164.json) SHA-256 为 3e79d24878c0c4c13838f56c29c30e2befc7dddf904b3fa5b319ab3e6fbc0315。未增加新的公告同版原件，沿用既有差异台账。
""")
~~~~~

## 后期/index169.py

原文 SHA-256 d64c0a0fba3b49e6becf714689f267adafaafa4893e9ae17f45583a31d438493

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(44,166,'f2df4c258ce49db6bdc60702a5c3e3984bc6853f721f4dbab17ccce66f547a01',33),(45,169,'218f2416136bd9f26a12a2f6a6822e967bc472a3b804727b826a53c10857a999',20)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','f379fe41eba5fe269433cdea58114fb69d08ccf4f9f61eb472e6f4c468d5fc7e',"""
## 2026-12-27　研究 44、45　短线误差和点距变化

- [研究 44](1.5.0研究-44/研究记录166.md) 按峰谷显著程度分解地形后，常规 P90 从 9.14% 变为 9.21%。另在 834 条长线的中央截取 5 千米，计中间 3 千米。误差增幅未达到 5% 的登记条件。完整保留一次局部裁剪导致的先验约束异常和受影响范围。
- [研究 45](1.5.0研究-45/研究记录169.md) 745 条原线与 50 米点距折线有同来源地面配对，新核 552 条。保持原绝对地面监督。3 种子 50 米 P95 在历史组为 3.34%–3.73%，低起伏组为 3.50%–4.02%。3 个工程模型都只通过 29/30，低起伏半站变化仍为 1.15%–1.31%，未进入地理精度验证。
- 原料库截至暂存 113 的增量中，香港增加 3 条均不足 10 千米，2 条常规、1 条挑战。有效原线增至 85 条。北海道已获得的前 7 条仅封存双源，等待同一组其余 5 条。加拿大项目边界与所查线路实际不相交，不算有效新增。以上增量不参与本两包的拟合。原 6% 门槛与预留条件不变。
""")
 extend('独立使用说明.md','31b9ae06b250849477e900338860f6f25d76b28f6f27735967d2e6d33d1c233b',"""
## 研究 44、45　地形分解与同幅监督

[44 复算](1.5.0研究-44/复算166.md)与[清单 166](1.5.0研究-44/研究清单166.json)，SHA-256 为 f2df4c258ce49db6bdc60702a5c3e3984bc6853f721f4dbab17ccce66f547a01。

[45 复算](1.5.0研究-45/复算169.md)与[清单 169](1.5.0研究-45/研究清单169.json)，SHA-256 为 218f2416136bd9f26a12a2f6a6822e967bc472a3b804727b826a53c10857a999。基于逐线结果核算 7,110 行扰动、474 行反向和 180 项门槛。本两包没有新增公告同版原件，公告台账保持原记录。
""")
~~~~~

## 后期/index176.py

原文 SHA-256 6ff37409031882efe63bb105527b2b9a93c5718f07b6ab2691404cb8ba80039d

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(46,173,'8a027d65191b85fb2e71b98e5f9540116196f59ed4cca7b60a904e8686b165e5',26)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 root=D/'采集接续-176';base=root/'接续清单176.json'
 assert root.resolve()==root and sha(base)=='901ed15cdd94ba074e51c6fc54cd62fb850b8de765eeaa11a1c22da46b439c7a'
 record=json.loads(base.read_bytes())
 for k,v in record['files'].items():assert sha(root/k)==v
 for k,(d,v) in record['old'].items():assert sha(D/d/k)==v
 extend('研究进度.md','14ee290688b723538b40a0ffbfaeb063a5a1c9f031a1b1823874e60b873b6249',"""
## 2026-12-27　研究 46 与奥地利全组

- [同一路径两个站列](1.5.0研究-46/研究记录173.md)增加 1,659 组 JAXA 同物理路径约束。低起伏半站 P95 为 0.941%、1.105%、0.921%，第二个种子仍未通过全部门槛。该损失试验结束，未挑种子。27 折 37,586 个附加视图使用记录无空间冲突，未开启正式预留。
- [采集接续至 114](采集接续-176/采集接续176.md)含奥地利 16 条全部对照、香港 3 条短线及北海道首批单源预测。奥地利常规 10 条分属 3 个家族，移除方向输入的 A 相比 L 的变化与原开发趋势相反。只作外部描述，不能当作正式达标。
""")
 extend('独立使用说明.md','4c76e8af8876236033d6dfa7f5f7222a0ba7b183a0d0add00433cfeefe66e1fd',"""
## 研究 46 与采集接续 176

- [46 复算](1.5.0研究-46/复算173.md)核算 7,110 行扰动、474 行反向、180 项判定和 27 份隔离名单。[清单 173](1.5.0研究-46/研究清单173.json) SHA-256 为 8a027d65191b85fb2e71b98e5f9540116196f59ed4cca7b60a904e8686b165e5。
- [采集核算](采集接续-176/采集接续176.md)按家族等权重算奥地利 16 条。使用同级采集接续 135、155。[清单 176](采集接续-176/接续清单176.json) SHA-256 为 901ed15cdd94ba074e51c6fc54cd62fb850b8de765eeaa11a1c22da46b439c7a。
""")
 extend('官方数据异常台账.md','9695b995a7534e60cff7eae85b47a3c304d85ae34fd3ecd6bb67e190e61bf9d0',"""
## 2026-12-27　奥地利两条长距离原版

[原件、版本与公告来源](采集接续-176/奥地利测绘108_14_16.csv) · [双源与地面对照](采集接续-176/奥地利公告108_14_16.csv)。BEV 地面模型统一 80 米平滑，水平和三维均按 WGS84。括号中为地面结果减公告。两条均按 2026 归档，保留在线页面所指届次和赛道具体版本可能变化的风险。

| 线路 | 公告公里 | 水平公里 | 地面三维公里 | 公告升 / 降米 | 地面升 / 降米 |
|---|---:|---:|---:|---|---|
| mozart 100 | 118.120 | 116.105 | 117.075（−1.045） | 6,002 / 5,997 | 5,584 / 5,584（−418 / −413） |
| KAT100 100 Miles | 168.152 | 163.395 | 164.981（−3.171） | 8,940 / 8,941 | 9,274 / 9,274（+334 / +333） |

两条升降差异方向相反。统一地面 3D 相对 2D 分别补回约 0.970 和 1.585 公里，仍不能解释全部公告里程差。含前四批在内的 16 条只有 8 条可以核对公告距离和下降，12 条可核对公告爬升。地面和官网采用的路径版本、通行面、量测日期和平滑尺度可能不同。记录差异，不推断责任或更改训练真值。
""")
~~~~~

## 后期/index182.py

原文 SHA-256 5e0fcd1ff3f61933538fa7170d2b7bbb90b65658571f39cf50fb2622ecab342b

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(47,177,'8d6476deb6d6ae88fef63ed89ae6bab6ccc816a7878b277caf77208643ea0219',28),(48,182,'27c4fc930b7c80e0319d106a341d15393af2122d255df2c22c97a098873588a0',124)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','699527f822a3dfc12fc04a036261bc4beaa2fb076e797fc81a5fad58127048ea',"""
## 2026-12-27　研究 47、48

- [中心差分与坡度一致性](1.5.0研究-47/研究记录177.md)。M 的低起伏半站移相三组都变差。余弦加权 R 一组工程通过，另外两组失败。旧 C 加权后常规整体改善，短线两组退化。两项均停止。
- [局部折返与错误定位](1.5.0研究-48/研究记录182.md)。178V 的 JAXA 常规 P90 为 8.97%、9.06%、9.01%，三组都差于配对 C。已从 7,782 条实算剖面核验结果。59 条困难短线中即使能事后选择最佳的单段实测，也仅修好 15–17 条。远段总体相关的 95% 区间两组跨零。未继续单段强化和远段注意力训练。
- 继续沿用 1.4.0 正式算法。未更新产品、启用正式预留或以公告作监督。第 48 包的同版公告对照沿用原 264 条，不重复计新增。
""")
 extend('独立使用说明.md','f0b48b6881577495b06e3415b10afb7d93dcd853a3499c94665e582e19e19624',"""
## 研究 47 和 48

- [47 复算](1.5.0研究-47/复算177.md)依赖同级第 45 包。[清单 177](1.5.0研究-47/研究清单177.json) SHA-256 为 8d6476deb6d6ae88fef63ed89ae6bab6ccc816a7878b277caf77208643ea0219。
- [48 复算](1.5.0研究-48/复算182.md)依赖第 39 包和 NumPy。实测核对 140 个分组，复算最大差 1.17×10⁻¹⁰ 以内。[清单 182](1.5.0研究-48/研究清单182.json) SHA-256 为 27c4fc930b7c80e0319d106a341d15393af2122d255df2c22c97a098873588a0。
""")
~~~~~

## 后期/index188.py

原文 SHA-256 53a55da55c98eca25c886993d698a65920a8ec3eb761bfe64a845cc5cd2d7c6b

~~~~~python
from index90 import *
if __name__=='__main__':
 for n,k,h,count in [(49,188,'63e4acd18560e274c48d0c2ce191425d482deb0e78d9d6445836e14406a16c28',133)]:
  f=D/f'1.5.0研究-{n}/研究清单{k}.json'
  assert __debug__ and f.resolve()==f and sha(f)==h
  manifest=json.loads(f.read_bytes());assert len(manifest)==count
  for name,digest in manifest.items():assert sha(f.parent/name)==digest
 extend('研究进度.md','11042ae8b3a4e1c9b37ddbc9a173ddaa5bf1ad77317587f0a0a89dec031ac33e',"""
## 2026-12-27　研究 49

- [扩样、工程稳定性与梯度诊断](1.5.0研究-49/研究记录188.md)。截至暂存 118，空间核验后增加 117 条、8 个家族，其中 92 条短线。184D 仅在训练侧使用，原 1,297 条分母未变。常规 P90 为 8.70%、8.78%、8.51%，未稳定改善。按批次重平衡的诊断未到预设条件，189、190 不启动。
- 独立的 186 使用 168 的 P 权重，沿原线主站之间再读取同一份 JAXA，合并两组速率后求解同一剖面。低起伏半站 P95 为 0.797%、0.733%、0.713%，三组分别通过 30/30 项工程稳定性检查。不能与 184D 的精度合并使用。按 191 单独进行全部空间划分的重训与精度验证。1.4.0 正式算法未改动，正式预留关闭。
""")
 extend('独立使用说明.md','0f37c2052fdd76f3f2131f464b41df1bd44edbc7ff8d21db9ec265a1074f8b7c',"""
## 研究 49

- [第 49 包复算](1.5.0研究-49/复算188.md)与同级第 39、45 包一起使用。已在归档目录重算 7,782 条剖面、7,110 条扰动、474 条倒序和 60 对固定状态梯度统计。[清单 188](1.5.0研究-49/研究清单188.json) SHA-256 为 63e4acd18560e274c48d0c2ce191425d482deb0e78d9d6445836e14406a16c28。
""")
~~~~~

## 后期/index193.py

原文 SHA-256 1157f918b016a82bc2ccf13f51e089d195f134d8a1529634026426ea32b51d7e

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-50','研究清单193.json','0716eb19b30fa7fc05e8a8b5d2103d0c5e244e0efcf393633a2aa643ddf1f849'),('1.5.0离线验证-03','离线清单196.json','dcb0f393d3ca58a97c75329cb99e165b454635b8550a8ab4e089c91587e59bfd'),('采集接续-194','接续清单194.json','6f8b5ca7fc343a3b1502b36b0797fb9be49e4523ed51337178f8bd6972968804')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h
 extend('研究进度.md','a407765461fff027d2b57c99259be5d57f4c5e8154e55d4ff22b4e0ec9285b19',"""
## 2026-12-27　研究 50、CPU 工程验证与采集进度

- [空间留出与双列取高](1.5.0研究-50/研究记录193.md)。三种子分别通过 22/23 项，常规 P90 为 9.37%、9.76%、9.45%，未过 6%。和相同训练隔离的 C 相比，增加配对损失后的 P 已出现退化。13 条保护区开发线只能用原单列。NASA 作为独立对照。未进入正式预留。原位与邻近起伏的差异、原生格心孤立值两项预检不足以支持进一步训练。
- [Windows x64 本机实测](1.5.0离线验证-03/离线验证196.md)只用已冻结的工程模型 168 首种子，328 组核对最大偏差低于 3×10⁻⁸ 米。100 公里双列热中位约 252–323 毫秒，额外工作集 23–29 MiB。未测 macOS 或集成 PCS。
- [采集接续至 120](采集接续-194/采集接续194.md)含北海道复核、香港新增 3 条和新西兰资料的首批冻结，后续增量另记。
""")
 extend('独立使用说明.md','5efb848ad606decaf160f46da5aca7981fd9ba7dfc5fdd4c19ad7e920afcd687',"""
## 研究 50 与离线验证 03

[复核 193](1.5.0研究-50/复算193.md)可在原目录复算 27,804 个实际剖面与 2,748 项分组，[清单](1.5.0研究-50/研究清单193.json)摘要为 0716eb19b30fa7fc05e8a8b5d2103d0c5e244e0efcf393633a2aa643ddf1f849。[离线 196](1.5.0离线验证-03/离线验证196.md)另有标准库核验入口，读取同级早期归档，不含正式软件或工具链副本。
""")
 extend('官方数据异常台账.md','0746ef1038c21cb93c3b8e7504712ae47b4ef2705ca4502e3ba0482320f968b7',"""
## 2026-12-27　研究 50 同一批公告复核

[同版 JAXA](1.5.0研究-50/JAXA站列公告193.csv)和 [NASA](1.5.0研究-50/NASA站列公告193.csv)沿用 264 条、45 家族。每表六次推理，不能重复计算为新增赛事。按 WGS84，各种子交错取高 JAXA 均有 249 条三维比二维接近公告。差异可能含道路版本、测距方法、路线简化或公告精度等多种因素。没有据此更改任何公示值、补写缺失下降或作出新的官方错报判定。
""")
~~~~~

## 后期/index204.py

原文 SHA-256 02e1c265fc88c7a61f6ff8c8ad149c2e456a97ba914bbd1882e462f69ee0c347

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-51','研究清单200.json','700d29b837cb7ec48c82daf244d023b0fec9a7eaf1c3756c02a22f0df724b014'),('1.5.0研究-52','研究清单204.json','f8a4dc31b389fd68b70b9fe180eeb887e78efa04f14033e758a1383a6de2402a'),('采集接续-201','接续清单201.json','5e220491468b71450cf0369e4bf7bfa23d4bf47d4aefdadad3eadb9f8bf29f78')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h
 extend('研究进度.md','9f5b818f6a883ab7fe79d0851340438820fb03138cc0083f77c5527127bb5b2d',"""
## 2026-12-27　研究 51 至 52 和采集批次 125

- [研究 51](1.5.0研究-51/研究记录200.md)发现 377 条新增短线中 359 条集中在两大片相连区域。原有十折分别仅能新增 9–18 条，不满足事前约定的独立扩样要求。三次固定教师训练未降低与原线的差异，50 米重采样两次超限。另附研究 50 双列子集和新西兰分组的显示精度勘误，完整常规结果不变。
- [研究 52](1.5.0研究-52/研究记录204.md)训练并冻结 30 个小型双向网络。控制恢复幅度后，常规 P90 从中心曲线的 12.45%–12.71% 降至 9.28%–9.58%，仍高于相同训练掩码的 C 和 6% 目标。低起伏改善只有 6.46%–7.66%。没有开启正式预留。
- [采集接续 201](采集接续-201/采集接续201.md)记录法国、新西兰等增量与有效样本审计。新西兰困难步道仍须单列分析。
""")
 extend('独立使用说明.md','0e44289c3cdc1bc3edb6bded21f4a73500b14bb4857e5ecad8aec4e757e038ed',"""
## 研究 51、52 的复核

[研究 51 复核](1.5.0研究-51/研究记录200.md)依赖[采集 201](采集接续-201/接续清单201.json)和相邻历史归档。[研究 52 复核](1.5.0研究-52/研究记录204.md)重算两源 15,564 个剖面及主要分层。[清单 200](1.5.0研究-51/研究清单200.json)和[清单 204](1.5.0研究-52/研究清单204.json)分别记录两批固定输入和产物的摘要。
""")
 extend('官方数据异常台账.md','25d66b6b50282376e136787a1c6cd4a68be47659a617140b49c3c3afb276788c',"""
## 2026-12-27　研究 52 同版公告与实际剖面

[两种恢复方式的 JAXA 明细](1.5.0研究-52/JAXA分布公告204.csv)和 [NASA 明细](1.5.0研究-52/NASA分布公告204.csv)仍为同批 264 条。限制起伏恢复后，JAXA 三个种子下各 247 条 WGS84 三维比二维接近公示，264 条更接近测绘沿线斜距。该项只比较里程，无法判断其余 17 条存在公告错误。未增补公示缺项，未将公告用于监督。
""")
~~~~~

## 后期/index212.py

原文 SHA-256 ceac2840cb3abe743aa0acfe95f9eef860363eaaa9681de322965c64d9077a5b

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-53','研究清单209.json','92dc1a3d078c4b8b923afe2206b086cad0f45ca94c31c1492a132dcc764a655d'),('1.5.0研究-54','研究清单212.json','5d07220497372796fac2eca48fde2b134d44585ec16523596ebb80e7c7eef086')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h
 extend('研究进度.md','2cc36d93ef2c3f70cd1115aa3a498a3c6ba86271c84602159d3c196c128c74ac',"""
## 2026-12-27　方向合并及短距起伏监督

- [研究 53](1.5.0研究-53/研究记录209.md)核对了跨地区邻居和方向合并。仅将正反方向合并移到最后的 B，三种子常规 P90 为 9.54%、9.41%、9.80%，未能稳定胜过逐层合并对照。按既定规则停止。新增的约 160 米短距误差分解使用了地面答案，仅属诊断。
- [研究 54](1.5.0研究-54/研究记录212.md)直接监督同剖面的短距抵消量，P90 为 9.37%、10.00%、9.46%，未过 6%，低起伏改善只有 4.14%–5.29%。两个包共训练并冻结 90 份权重，独立复算两源 23,346 条输出剖面，仍为同一批开发路线，未动正式预留和产品。
""")
 extend('独立使用说明.md','4de5f99cab679648bfa42caec85e00e6a2b6a7c53fc6f5b764a0a9c3052f34b9',"""
## 研究 53、54 的复核

[方向对照](1.5.0研究-53/研究记录209.md)含 205、208、209 三个独立核验入口。[短距项](1.5.0研究-54/研究记录212.md)沿用研究 53 中的早合并基线，按同级研究 39 与 53 的锁定清单重算。详见[清单 209](1.5.0研究-53/研究清单209.json)和[清单 212](1.5.0研究-54/研究清单212.json)。
""")
 extend('官方数据异常台账.md','5bf71393b60fd032ed32ee0a03c7dc48b51bc682fe6e0ca6713412d0abf550c3',"""
## 2026-12-27　方向和短距实验的同版里程

[研究 53 后合并 B](1.5.0研究-53/JAXA有序公告208.csv)与[研究 54 短距监督 S](1.5.0研究-54/JAXA短距公告212.csv)在原 264 条上，每种子 WGS84 三维距离都有 248 条比二维更接近公告，对测绘斜距则为 264 条。无新增公告，公告不参与训练。这一统计不能说明其余 16 条公告错误。
""")
~~~~~

## 后期/index219.py

原文 SHA-256 978ab18b767fdd4cee2a0c8358aa8a422ad8499f83d881dbf0f66fd81f1a6ac0

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-55','研究清单215.json','ecb3e17b707ecf143155925d718c3e7a62efa0fc13ca329f132fa12ec712e783'),('1.5.0研究-56','研究清单216.json','b4e3c43d9974a7fec6a35b5173e50d099cb25021fa823c15bd112a08173929cc'),('1.5.0研究-57','研究清单219.json','5aa2bba7b46d66dff19883db8039245954ac3bb34f735bbdfd47b67222d6a69a')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h
 extend('研究进度.md','c9510caeabf5ddae45fdc3603d774e53c1b0730d4d395ab7a51e75b881e83100',"""
## 2026-12-27　短距离地表信息与局部极值

- [研究 55](1.5.0研究-55/研究记录215.md)在 1,659 条线上检查同源格网的短程不规则性。原短线与新增短线的累计升降偏差相关区间均包含零。未训练。
- [研究 56](1.5.0研究-56/研究记录216.md)在三幅 JAXA AW3D30 掩码上有 148 条短线，其中仅 7 条沿线代码有变化，未达到启动条件。掩码没有进入模型。记录产品条款与商用前通知事项。
- [研究 57](1.5.0研究-57/研究记录219.md)保持宽度和损失不变，改用局部极差后，常规 P90 为 9.44%、9.17%、9.38%，相对早合并对照改善，仍高于同折 141C 和验收要求。短线两种子退化。低起伏只改善 4.67%–5.83%。终止此分支，保留 1.4.0 和全部门槛。正式预留未开。
""")
 extend('独立使用说明.md','fcb05324b6bfc76a9b07289f8a4927c20a3597120ef08b1728e8d5b440103480',"""
## 研究 55 至 57

从[格网不规则性](1.5.0研究-55/研究记录215.md)、[同源掩码](1.5.0研究-56/研究记录216.md)和[极差对照](1.5.0研究-57/研究记录219.md)分别进入复核方法。保持同级历史目录原名。极差训练包含 30 套权重、两个单源的 7,782 条折外输出，原始测绘和卫星数据仍在原料库，研究清单只登记各自的研究文件与必要关联。
""")
 extend('官方数据异常台账.md','2ddcc6ff60ce9e0ffafc6066055011f2d23a0125b03605b53c0207b638a4614e',"""
## 2026-12-27　局部极差模型的同版里程核对

[研究 57 逐线](1.5.0研究-57/JAXA极值公告219.csv)复用 264 条已核实线路，三个种子均为 248 条 WGS84 三维比二维更接近公告，264 条更接近测绘斜距。未增加独立公告数。模型累计升降仍超限，不能根据里程接近认定高程可靠。
""")
~~~~~

## 后期/index232.py

原文 SHA-256 436fe3deea4a2d04555caca7708d462507cfd40ee018f3d75b6c5745f7382789

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-58','研究清单222.json','e23875076396bb6985f70da83fa796b0a22c70b67d5cfa56e35516afc9691ff2'),('1.5.0研究-59','研究清单223.json','45283f32b2006a9ae9a4ba7938d18e144e48107bcafcdda0fd811c1bb85ad5dd'),('采集接续-214','接续清单214.json','9836c56f66008cd83ff43e8f49ca4ee3061c51926369c072084348d7ccb76d93'),('1.5.0研究-60','研究清单226.json','6683c1384640be46a238931d9b0ac51e85e20a0c217e3b6912fefad6cc4a1f3b'),('1.5.0研究-61','研究清单230.json','fa750c0dc0f8ee979d058b0a9bf6fcf2f33dba9a7f67f092ec83d19916b1a359'),('1.5.0研究-62','研究清单232.json','9dbbc423fd6e76233b02123987df66a0712d24295fdab51353847ba7cb7dd1a8')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

 extend('研究进度.md','f7be884ebcf06c79f8d2c84001df574a51db42912c920e1c129798e1d7afd706',"""
## 2026-12-27　研究 58–62 与 JAXA 的可达精度

[采集接续 214](采集接续-214/采集接续214.md)记录 126–131 批及新西兰、日本、中国香港、美国、加拿大的原件和测绘资格。采集条数、测绘合格数、独立家族数分别记录，不相加。

- [研究 58](1.5.0研究-58/研究记录222.md)按训练家族分半。恢复全量后常规 P90 平均降 0.51 个百分点，短线未显示稳定收益。继续有针对性补采。
- [研究 59](1.5.0研究-59/研究记录223.md)查明 1.4.0 有 186 条历史拟合段。原 787 条常规中，214 条有邻近或共格，计入同家族后为 595 条。既有对照仍有效，旧先验结果不能据此宣称全链空间独立。
- [研究 60](1.5.0研究-60/研究记录226.md)为实验 224–226。原位九列不带旧位置校准或旧先验。直接模型 P90 10.63%–12.15%，三角窗起点 10.52%–10.97%，均未通过。这里的 60 是归档编号，各次训练 36 个周期。
- [研究 61](1.5.0研究-61/研究记录230.md)用同一原位输入改为百米局部修正，48 个周期，三种子十折。常规 P90 9.60%–9.69%，中线有改善，长线约 10%，分块误差增加。未通过。
- [研究 62 的 JAXA 极限分析](1.5.0研究-62/研究记录232.md)显示，取原家族等权，三候选即使逐条按答案取优且五条缺测按零误差，常规仍有 6.25%–6.59%。782 条可评常规中 65 条持续同向超差，34 条换测高产品后仍持续同向。现有证据不能把模型能力边界当成数据源极限。正式预留仍未启用，1.4.0 保持。
""")
 extend('独立使用说明.md','9a3e68085f156a8b07963adbadb887415e24ecb2baad93ce35e84eb9d5176521',"""
## 采集接续 214 及研究 58–62

从[接续说明](采集接续-214/采集接续214.md)、[训练分半](1.5.0研究-58/研究记录222.md)、[历史位置](1.5.0研究-59/研究记录223.md)、[原位剖面](1.5.0研究-60/研究记录226.md)、[同输入对照](1.5.0研究-61/研究记录230.md)和[极限分解](1.5.0研究-62/研究记录232.md)进入各自校验脚本。各研究目录按同级原名保存。优先运行文内 audit 入口，使用已封存文件即可复核数值，不需要重训、在线下载或接触正式预留。
""")
 extend('官方数据异常台账.md','48e51c6a059f8ec6911dc7becc6952ebdba2afcfaadaf912c86e8d32b12ab39c',"""
## 2026-12-27　对照范围与资料性质

- [美国 Cascade Crest 与日本两条指南的来源和逐线核查](采集接续-214/采集接续214.md)。美国 2026 替代赛道页面公布往返 23,000+ 英尺爬升，GPX 约 79.98 公里只到折返点，含隧道。暂不据此判断公告准确度。VHTRC 女子半马页面下载仍指向旧文件，保留版本年份差异。
- Hokkaido Wilds 两条公共路线指南不属于赛事验收公告。富良野岳指南 820 米、同线地面 1,008.5 米，十胜岳与美瑛岳 1,590 米、地面 1,528.3 米。均未明确公告下降，不以爬升推算。路线版本、资料口径、测绘时间与尺度都可能造成差异。
- 原 264 条同版公告在[原位 T](1.5.0研究-60/JAXA原位里程226.csv)和[原位 L](1.5.0研究-61/JAXA原位里程230.csv)中共同可评 255 条，其中 WGS84 三维比二维接近公告分别为 242、243、243 和 239、238、237，三种子均有 255 条更接近地面斜距。未增加公告总数或用于选模。
""")
~~~~~

## 后期/index234.py

原文 SHA-256 0768c5a0188c05d593902ad955c4af95399909e6e6c17b46f60828da0cacbd5c

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-63','研究清单234.json','b88da48ce8665c2909a6cc103abb71b4ba68d3452667709cc34d648554d56c3e'),('采集接续-353','接续清单353.json','ecbf1adb7ac578c6430821a882e4e4d518f7018a934c60cc13895c0de35616de')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

 extend('研究进度.md','52128940794baddf9976a8ea5a01e1a2e08d79d7e2c023478e2755add5b6f43b',"""
## 2026-12-27　长线逐步替换与测绘版本核查

[研究 63](1.5.0研究-63/研究记录234.md)同线更换采样位置，长线 P90 改善 0.08–0.47 个百分点。再换回旧起始剖面而保留新权重，误差增加。只有修正权重与起点重新匹配时旧 C 才恢复。不能独立推断起点、配准或模型结构的贡献。研究 61 文字表中种子 4321 的 L 长线值按原始 10.0347807% 保留两位应写 10.03%，以第 63 包和两包共同的原始计分值为准。

[美国测绘回查](采集接续-353/采集接续353.md)在第 132 次暂存关联 43 份资料，其中 38 份新增。银州半马与 147 同版，另两条在 58 已有同版本地面结果。与新一批开发区域空间无交集仍不等于从未使用。本批新增独立路线计零。
""")
 extend('独立使用说明.md','db82f0370eaf1513d7e63f84c04974ec1e007b5cc8a7a94c82cc582a7ef3327e',"""
## 研究 63 与美国第 132 次接续

[长线复核](1.5.0研究-63/研究记录234.md)与[美国原生格网校验](采集接续-353/采集接续353.md)附各自命令。从交付目录只读运行 audit234.py、audit353.py，保留同级既有研究包。复核无需运行采集任务。
""")
 extend('官方数据异常台账.md','ae0b0f23d15bc9012f64b8901442525bbe0ed744176a9323758e77899878ca41',"""
## 2026-12-27　美国同版本地面参考与长线诊断

[美国核查](采集接续-353/采集接续353.md)同版本两条原版距此前地面爬升分别为 −4.52、+3.09 米，未取得新的同届公告对。Silver State 页面使用合并升降概数，High Lonesome 100 的组别名不代替公告距离。[研究 63](1.5.0研究-63/JAXA桥接里程234.csv)同一可评 255 条，按 WGS84 对比公告，X 与 P 三种子分别均为 238、241 条三维更接近。两者是替换输入的诊断，不能据此选型。
""")
~~~~~

## 后期/index241.py

原文 SHA-256 2e216127f995a0c6646555db014f66ef532a02355ebad27e42756e34c5d18fde

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-64','研究清单237.json','c51f26a5aa823b82f4607a59d95b10908157b6d6d36c2b7ad4cc1b29aabcbe7b'),('1.5.0研究-65','研究清单241.json','4f9bc65e8876a1860848a64e43406f91eecb9658ab91d8913a012ee4a7b14e8e'),('采集接续-354','接续清单354.json','3b695a8ee6299400eae578ffeb061d320876d856585bcb3607369b5ede38c714')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

 src=Path(__file__).resolve().parent/'recheck241.py'
 dst=D/src.name
 assert sha(src)=='fc75160a2aedc17aa7ec5648b4a52af2aa05052a546908c307774c22e3d7dd81'and dst.resolve()==dst
 if dst.exists():assert sha(dst)==sha(src)
 if '--apply'in sys.argv and not dst.exists():
  with dst.open('xb')as g:g.write(src.read_bytes())
  assert sha(dst)==sha(src)
 extend('研究进度.md','e448f14f0821a0da8d199200a00dabeb2b0458bde49e7a04741ac17cbdb67931',"""
## 2026-12-27　坡段误差定位

- [研究 64](1.5.0研究-64/研究记录237.md)共享两种起点的训练使结果更接近，常规 T 的 P90 升至 11.17%–11.57%。停止该分支。首次配对缺少键时使用锁定的预测重新计分，复核通过。
- [研究 65](1.5.0研究-65/研究记录241.md)在固定 65 条持续同向超差线上，约 160 米同段重合率 66%–67%。用 40、80、120 米三种地面参考尺度复核，原共同偏差中约 74%–75% 在三个尺度都保留。原位 JAXA 加入周边信息后，选择四分之一坡段且判断方向正确时，只覆盖常规稳定偏差量的 30.64%。距事后选段上限的差距中，27.14 个百分点来自坡段排名，7.63 个百分点来自选中后的方向。下一步优先验证误差幅度排序。该定位结果不能直接换算为累计升降精度。第 239 项复核请按独立使用说明使用 recheck241.py。
- [采集接续 354](采集接续-354/采集接续354.md)第 133 次暂存新增香港公共路线 8 条，5 条具有完整参考，来自同一合并家族。后续暂存另计。保留 1.4.0，不开启正式预留。
""")
 extend('独立使用说明.md','682c35557aa2955cbe55fcdfc0e067d863bebdf3f4399c6aa428fb3456c1780f',"""
## 研究 64、65 与第 133 次接续

[研究 64](1.5.0研究-64/研究记录237.md)按文内命令复算。[研究 65](1.5.0研究-65/研究记录241.md)的第 239 项首次归档复算发现，理想格网缺项的 441 个 Python 空值在 CSV 中为空白，原比较误把它们当作文字 None。保持原始封存不动，第二条命令改用根目录 recheck241.py。此入口按原始 CSV 序列化在内存重建，两表字节摘要全部一致。请在高程研究根目录运行以下三条。

    python -B 1.5.0研究-65/align238.py
    python -B recheck241.py
    python -B 1.5.0研究-65/loss241.py

[香港资格与资源](采集接续-354/采集接续354.md)记录数据准入和前一批摘要。
""")
 extend('官方数据异常台账.md','6aa587294fd017ed4c0cdfdcbb8e73a987b0d494d3ffda0493241ecb442b2b9b',"""
## 2026-12-27　共享训练的里程与公告

[研究 64 同版对照](1.5.0研究-64/JAXA原位里程237.csv)的 255 条可评公告，三个种子的 T 各有 242 条 WGS84 三维更接近公告，255 条更接近地面斜距。常规升降误差同时退化，保留此反例。研究 65 仅诊断坡段，不增加新公告或整体里程成绩。
""")
~~~~~

## 后期/index252.py

原文 SHA-256 4e6eb0d5eaacb364f6e5793c817c756252a4fb6106f99b862fb470c0b170d4a7

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-66','研究清单252.json','e6ba6265b1f1b0e2aefbfb70103d0a5f04d4564873da25b3f4a89a86089db53d'),('采集接续-355','接续清单355.json','d19cf32a90a59a2d78dd9accb47fb5184ca51e6e91349dbbb77c24d202ad985e')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','eba615e035f6605aab96636ed7b5a010ac6a2358b278f5fe4068d2a1477bdae4',"""
## 2026-12-27　研究 66　坡段定位与整线方向

- [242–252 研究记录](1.5.0研究-66/研究记录252.md)以 25% 坡段为预算，JAXA 新模型 M 的常规方向正确命中量由 30.64% 提高到 35.11%–35.37%，常规短线为 32.67%–33.13%，未达 35%。加入段界高差信息仍未通过。各有 30 套权重，双源各自回放，只作诊断。
- [整线方向](1.5.0研究-66/原偏分层251.csv)计入原位连续剖面相对起点的变化，常规短线方向平衡准确率为 68.09%–72.42%。两个种子对原方向判断的配对增益下界为负。[同家族同折替换](1.5.0研究-66/错配分层252.csv)亦未稳定通过。停止单独优化方向分数。后续以同一连续剖面产生的升降和斜距评估新假设。没有新的累计精度结论。保留 1.4.0，不启用正式预留。
- [采集接续 355](采集接续-355/采集接续355.md)香港公共步道新增 5 条有效常规路线，均为已有家族，未混入冻结研究。
""")
 extend('独立使用说明.md','7171c2436dcafd9d3f5229578f5e4a52bd0a1a1dd9d3c4d02cd11cdd41891a2f',"""
## 研究 66 与采集接续 355

在高程研究下保留同级第 15、16、39、60、62、65 包。[研究记录 66](1.5.0研究-66/研究记录252.md)末尾列有五个只读复核命令及固定摘要。五项均已在归档目录逐项跑通，含 244、249 两次冻结预测的主判据重算，247 的归因比例与抵消区间，251 的整线方向和 252 的同折同家族对照。结果中 False 表示实验未达晋级条件。归档没有重训，也没有重建原料。研究清单 252 的 SHA-256 为 e6ba6265b1f1b0e2aefbfb70103d0a5f04d4564873da25b3f4a89a86089db53d。

[接续 355](采集接续-355/采集接续355.md)覆盖第 134、135 次暂存，按前批摘要衔接。接续清单 SHA-256 为 d19cf32a90a59a2d78dd9accb47fb5184ca51e6e91349dbbb77c24d202ad985e。
""")
~~~~~

## 后期/index258.py

原文 SHA-256 8a54376b9281fb7072aca8544065615e7925039d9d041de9a5923a858441ef28

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [('1.5.0研究-67','研究清单255.json','890315667124496a0d7e40a3d44f1d825512caed5b7687b587f914de4514b599'),('1.5.0研究-68','研究清单258.json','d32f79c2a7ec765e347df468596befd3f5ade514c77a05ca3780f32cfd123518'),('采集接续-356','接续清单356.json','1199e185e4dd8dc89469d0a1ef513a9541dc92704d6aeacb243ca967ee07254c')]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','c640e41efd04357f64154f2af09f5827232b378c2c9b4c7931d462652e843ad9',"""
## 2026-12-27　研究 67、68　分带修正和位置校准

- [分带剖面 253L](1.5.0研究-67/研究记录255.md)三个种子低起伏改善 20.45%–23.98%，常规 P90 10.54%–11.46%，短线 12.64%–13.52%。短线均退化，停止此方案。
- [位置校准 257U](1.5.0研究-68/研究记录258.md)折内独立学习位置系数，校准起点的常规去常数高度误差 2.96 → 2.73 米。重训后常规 P90 10.74%–11.01%，短线 12.92%–13.36%。停止一阶校准。两项均未达标，1.4.0 不变，正式预留未启用。
- [采集接续 356](采集接续-356/采集接续356.md)为原有瑞士短线新增 5 张测绘图幅，形成 1 条新有效配对。新单例 JAXA 的 U 优于 T，NASA 未复现。未用于训练或更改原开发分母。地面来源 ©swisstopo。
""")
 extend('独立使用说明.md','da8b4478b7a263e98d8cfbbe2fb6dc6d35df9309f802558c2364bab2febfe2f3',"""
## 研究 67、68 与采集接续 356

[研究 67](1.5.0研究-67/研究记录255.md)、[研究 68](1.5.0研究-68/研究记录258.md)及[接续 356](采集接续-356/采集接续356.md)末尾均列出只读复算方法。归档复算分别通过 7704、10272、202 条剖面算术核验。复算通过仅指存档可重现。三份清单 SHA-256 依次为 890315667124496a0d7e40a3d44f1d825512caed5b7687b587f914de4514b599、d32f79c2a7ec765e347df468596befd3f5ade514c77a05ca3780f32cfd123518、1199e185e4dd8dc89469d0a1ef513a9541dc92704d6aeacb243ca967ee07254c。
""")
 extend('官方数据异常台账.md','bfa8418d4704793b691b99e8888161a4b8b17f359e30c99ca24eff2cc2ac0d61',"""
## 2026-12-27　分带、校准和瑞士版本线索

- 相同 255 条公告距离，对比 WGS84 平面与按同一高程剖面积分的三维距离。JAXA 的 253L、257U 分别有 241、240 条三维更接近公告。两者各 255 条三维更接近独立测绘同线斜距。不同公告与 GPX 可能有版本或里程口径差异，不能据此判定高程准确或公告错误。[分带明细](1.5.0研究-67/JAXA分带公告255.csv) · [校准明细](1.5.0研究-68/JAXA校准公告258.csv)
- Davos X-Trails BRONZE，https://www.davos-xtrails.ch/bronze-10-km ，2027 页面 9.27 公里、升降各 236.90 米，链接文件名含 StreckeBronze2026.gpx。下载地址的自动访问受限，未获取、未入库，年份差异待核实。原页证据在采集任务 terrain-20261227-364。
""")
~~~~~

## 后期/index263.py

原文 SHA-256 0cc3bb3aa4a71acefa40942d08e804bc54f453b670dff7e6ce6aa1137977825f

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-69","研究清单263.json","536da3a1cd79adfac9a9284a2b0593205c9aee3071af422372ae100e6bb05275"],["采集接续-373","接续清单373.json","7b99759081715c57f801a7f8fa5537621d20162d3f21f5f9ea10367168ee7e30"],["采集接续-380","接续清单380.json","83c2f5c6f6cdc25ba127c5869cbc9e4e4d031ea71ee38c4fa3499747c0e13c4e"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','4eb886614e94b276f6eb61d342e0befc4c14e2965c064f864f3f425bd6404d82',"""
## 2026-12-27　研究 69 与原料补充

- [研究 259–263](1.5.0研究-69/研究记录263.md)没有证据说明小幅起伏主导超差。260V 的常规 P90 为 10.55%–10.70%，短线 13.04%–13.46%。停止沿线高差状态输入。两段各约 320 米仅覆盖常规超差短线同向偏差的 29%–30%，停止仅修少数段的设想。仍保留 1.4.0，不动预留。
- [暂存 137](采集接续-373/采集接续373.md)新收瑞士 Scenic Trail 两条赛道，共一新家族，地面参考 ©swisstopo。K6 的 V 模型 JAXA 单源误差中位 20.8%，NASA 单源 3.66%。Bernina 原件 693 点，内部加密后 1071 点。第 136 次暂存原线点数说明以此次勘误为准。
- [暂存 138–139](采集接续-380/采集接续380.md)日本 21 个既有版本补 365 条测绘索引，已在 77 使用，不增加训练数。
""")
 extend('独立使用说明.md','12a2567287264c25b474962c1f052c579207df56fab90ff06efba1d612fdec07',"""
## 研究 69 与暂存 137–139

[研究 69](1.5.0研究-69/研究记录263.md)文末四个只读复核入口已在归档位置验证。依次涵盖 11556 条高差分解、7704 条双源剖面、244 条新赛事剖面和 927 条短线及 240 条新赛事地段定位。复算通过，四项假设均不通过。研究清单摘要 536da3a1cd79adfac9a9284a2b0593205c9aee3071af422372ae100e6bb05275。

[瑞士补采](采集接续-373/采集接续373.md)和[日本补链](采集接续-380/采集接续380.md)的接续清单摘要依次为 7b99759081715c57f801a7f8fa5537621d20162d3f21f5f9ea10367168ee7e30、83c2f5c6f6cdc25ba127c5869cbc9e4e4d031ea71ee38c4fa3499747c0e13c4e。已登记资料只保存一份，其他清单按摘要引用。
""")
 extend('官方数据异常台账.md','3c39f9409a9074e7d70f74c12874324f47ed89a8a70665bddb068afecdcfcd56',"""
## 2026-12-27　对照 260V、Scenic Trail、ROUND GIRLS 100

- [260V 里程](1.5.0研究-69/JAXA高差状态里程262.csv)中每个种子 WGS84 三维比二维更近公告 241/255，更近独立地面斜距 255/255。不能用公告接近度选择高程模型。
- [Scenic Trail](采集接续-373/采集接续373.md) K4 页面 4.5 公里，890 米 dislivello，原件 WGS84 二维约 4.670 公里，80 米尺度测绘三维 4.810 公里，升降 873.2 / 5.5 米。K6 页面 6.4 公里、190 米，原件二维 6.366 公里，测绘三维 6.380 公里，升降 163.5 / 163.5 米。均无独立下降公告，未判断为错误。[地面参考](1.5.0研究-69/林地敏感375.csv) ©swisstopo。
- [ROUND GIRLS 100](采集接续-380/采集接续380.md) 全程约 160 公里、累積標高 3760 米，单圈 GPX 约 20.77 公里。官方明确 8 圈，单圈差异不能算全程错误。
""")
~~~~~

## 后期/index269.py

原文 SHA-256 cd60e3e0bf6b81b3d1f19babe90d979b35847c9a3f77d7dcb752f692a06fcf12

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-70","研究清单269.json","37955dbc131641c499993a15a0c8858d5c2583e449b1fbce490ac33522120353"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','3e0b9ff1b2882f8c303854d64d2ce5cde9e5c27705519f23de8215727febf46c',"""
## 2026-12-27　研究 70　原生格网形态和滑动监督

[264–269](1.5.0研究-70/研究记录269.md)开运算强于闭运算的倾向在十个训练折一致，在验证坡段上相对对称版本的增益不稳定。224T 加对称修正的方向导数不支持继续。267W 在同样训练名单将固定分块升降损失改成多种长度的连续区间。常规 P90 10.25%–10.78%，相比 T 三种子降低 0.13–0.27 个百分点，配对区间上限仍为正。常规中位 3.29%–3.48%，低起伏改善 2.79%–6.98%，固定困难短线 P90 26.99%–27.80%。未晋级，维持原规则与保护区。
""")
 extend('独立使用说明.md','3fab0a3b9e2118dea581ce36d165c60161f0334a53fb465ee3cd15959765e511',"""
## 研究 70

[研究记录](1.5.0研究-70/研究记录269.md)末尾两个只读复核入口已在归档位置通过。269 的首个复核故障为脚本重抽种子误写，恢复既定值后用原结果核验，没有重训或修改门槛。清单 SHA-256 为 37955dbc131641c499993a15a0c8858d5c2583e449b1fbce490ac33522120353。
""")
 extend('官方数据异常台账.md','4dd53776a7f1eb2a50547f3688ab0cc4e4166c969d044b2397a39879bb88d8ac',"""
## 2026-12-27　267W 公告对照

[同一批 255 条](1.5.0研究-70/JAXA跨段里程269.csv)的 WGS84 三维距离相对二维更近公告分别为 241、243、242 条。三种子相对同一几何的地面三维距离均为 255 条。保留逐条差异，不用来选择种子。
""")
~~~~~

## 后期/index273.py

原文 SHA-256 a637badc62ce789202034ee62a2d88e1ad289a7a224859a3a699d5f5c4a3936b

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-71","研究清单273.json","4451f8402d6fcca05dccc168c7c9c5b03a2e068d785e26853bed6e1122b09097"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','e576c9ce4968121f59a8590c49ba7cb7a2d725dbebd29ae6925c3dd823479548',"""
## 2026-12-27　研究 71　原十折中闲置的监督

[同折对照](1.5.0研究-71/研究记录273.md)按整家族四折进行，去除受保护缺项后，训练并集从 685 增至 1659。原来不能训练的 974 条实际只有两个合并家族。常规 P90 三个种子下降 0.0040、0、0.0066 个百分点，短线一次变差两次不变。未通过，不改变既有十折与正式验收。后续优先补充新区域而非同族数量。
""")
 extend('独立使用说明.md','a7ab0c07e3ee8ce0b2daa3fc128e0977459cd1991fabe3168aeac77d3d008fae',"""
## 研究 71

[整族实验](1.5.0研究-71/研究记录273.md)末尾列有独立复核命令。已从归档路径读取 18 组权重摘要和 11982 份不重复剖面复核。清单 SHA-256 为 4451f8402d6fcca05dccc168c7c9c5b03a2e068d785e26853bed6e1122b09097。
""")
 extend('官方数据异常台账.md','628db479b645c87f55c5f42d5902c118b00ca83b2ea56081100832948f8a9c62',"""
## 2026-12-27　271B 同一批公告

[255 条公告](1.5.0研究-71/JAXA整族里程273.csv)相对 WGS84 二维的三维改善数分别为 241、242、241。对同几何地面三维均为 255。不将重复复算计为新增公告或独立样本。
""")
~~~~~

## 后期/index281.py

原文 SHA-256 a51710d9cb3655aa4c47194c012a4fbb8180e2d752ba78aae3aa744ac1a19fb1

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-72","研究清单276.json","e1b88ca935d947cbc1bc35ef52e7f8d3c8f4cb9c695b942cf5e80747ee2126b0"],["1.5.0研究-73","研究清单278.json","e0de3c79df4c200c884cdf0d359916863715793e448891be95057af9dba6f952"],["1.5.0研究-74","研究清单281.json","2b2c2859e075a876c1bb028c70f3f5e8b04eae84e883420fb6d0e36cc30321eb"],["采集接续-409","接续清单409.json","ea29a28a38a6dd3713aa5d7ab7f81889bbca028c200b25d86463d5a7ba736d77"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','61a37e9134f9e1cf07108b9b75fb4b48930acf754bf8403d3195c747de58be84',"""
## 2026-12-27　研究 72–74 与第 140、141 批原料

- [研究 72](1.5.0研究-72/研究记录276.md)首次把无旧版拟合历史的 224T 连续剖面作为第二级局部修正的训练起点。三个种子常规 P90 8.81%、8.82%、8.38%，常规中位 2.73%、2.69%、2.64%。长线稳定好于单独的 228L，短线两个种子变差，困难短线 P90 仍在 22% 以上，不晋级。
- [新地区](采集接续-409/采集接续409.md)暂存新增法国 14 条公共步道、瑞士两份赛事原件。全部可对照地面。按同目录整组保守隔离，法国 14 条无完全合格的冻结折。瑞士两条算一个独立开发家族，相距旧组最近约 41 公里。JAXA 低起伏短线 R 未占优，26 公里组 R 同时胜过 T 和 L 共 26/30 次，仍未过 6%。
- [研究 73](1.5.0研究-73/研究记录278.md)用已锁定的请求逐级分解实际剖面尾部误差。全长衰减仅解释 R 常规长线超差均值约 2.4%。不试调系数。
- [研究 74](1.5.0研究-74/研究记录281.md)检验 32×32 原生格窗二维频谱，主源常规和短线诊断误差分别增加 4.00% 和 4.49%，停止该输入。以上均未启用正式预留。
""")
 extend('独立使用说明.md','8ae0994f18ce0f1b2b5f4359da77e2189bdefd01dfcb26ca986c59d24a6d985b',"""
## 研究 72–74　两级预测、误差分解与跨区取样

以下记录末尾均有从对应归档目录直接运行的复核命令，已经回读验证。[研究 72](1.5.0研究-72/研究记录276.md)首个启动错误为训练循环缩进，在登记前修正。核验 7704 份输出剖面。[研究 73](1.5.0研究-73/研究记录278.md)独立复算 15408 行分解。[研究 74](1.5.0研究-74/研究记录281.md)复核 2568 条信号。[外部复测](采集接续-409/采集接续409.md)锁定两源后生成汇总首次因缺列失败，按原冻结重放并校验旧表，最终 392 行复算通过。

|归档|清单 SHA-256|
|---|---|
|72|e1b88ca935d947cbc1bc35ef52e7f8d3c8f4cb9c695b942cf5e80747ee2126b0|
|73|e0de3c79df4c200c884cdf0d359916863715793e448891be95057af9dba6f952|
|74|2b2c2859e075a876c1bb028c70f3f5e8b04eae84e883420fb6d0e36cc30321eb|
|409|ea29a28a38a6dd3713aa5d7ab7f81889bbca028c200b25d86463d5a7ba736d77|
""")
 extend('官方数据异常台账.md','45dbbf6ef3ea8379cbb21ba700fbe33707a455abbeb5c17bd907e23996939832',"""
## 2026-12-27　Morat–Fribourg 与研究 72

- Courtepin–Fribourg <https://www.morat-fribourg.ch/courses/courtepin-fribourg-9-65-km/>官网列 9.65 公里、Dénivellation Totale +47 米。WGS84 二维 9.647、地面三维 9.664 公里。©swisstopo 2021 年裸地在 40 / 80 / 120 米三种尺度的累计爬升 210.38 / 202.90 / 196.09 米，80 米下降 160.65 米，端点净升 42.25 米。公告更接近净升，口径待确认。未公布下降，不按高度差补写。
- Trail moitié-moitié <https://www.morat-fribourg.ch/courses/trail-moitie-moitie/>同一发布机构列 26 公里、+630 米。WGS84 二维 26.055、地面三维 26.100 公里。同一来源和主尺度得升 603.06、降 447.40 米，净升 155.65 米，公告更接近累计爬升。两条均为 2027 年官网关联，原件本身无日期。地面未考虑桥面或道路变化。[明细](采集接续-409/外部测绘409.csv)。
- [274R 历史 255 条](1.5.0研究-72/JAXA级联里程276.csv)三种子 WGS84 三维更近公告 240、239、240 条，更近同几何地面三维均 255 条。重复的对照不增加独立样本。
""")
~~~~~

## 后期/index288.py

原文 SHA-256 02a47c5c99d8ffa50f6e1c2d124aec29d65768c468797c76a0979058156021a4

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-75","研究清单285.json","564acc1c9fb46a1497c84108b035351bb7af7da9dbb5cf1178e7566ceb5ca9b9"],["1.5.0研究-76","研究清单288.json","a5d8c7f0e24de7f136f8db412132b62e5823f911e926b65a69f2c971da2cfc18"],["采集接续-419","接续清单419.json","a5788f7af965e48809607c8e08e237a1429b649af1923095b40748fad62f2d2e"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','2203213d94e2e3b178d5ffb24e3b521602dfb5d72da31d40626feb007d088a95',"""
## 2026-12-27　研究 75、76 及暂存第 142 批

[75 扩区](1.5.0研究-75/研究记录285.md) 香港、北海道加入 115 条监督，其中短线 97，新增空间合并家族 4，十折训练并集 685→800。常规短线 P90 三种子全部变差。不继续用同样的扩样方式。这两个地区今后不再作为新模型未见区域。

[76 分布和换算](1.5.0研究-76/研究记录288.md) 未达到嵌套重训的幅度条件。组合剖面 287C 的常规超差数比 274R 少 18、9、3 条，常规 P90 却从 8.38%–8.82% 升到 8.87%–9.09%。短线 10.44%–10.85%。两轮都未通过，未启用预留或修改产品。

[第 142 批](采集接续-419/采集接续419.md) 瑞士官网新增 1 份 GPX 与 5 幅地面图，复用 18 幅，缺图 0。原件存在 598.51 米点距，保留官网对照，不作训练样本。
""")
 extend('独立使用说明.md','3300c343ea6b8dd004aef06e0bcdf29b811df8141b0b1b4370a552c2b51cc513',"""
## 研究 75、76 与第 142 批

同级既有材料按摘要复用。[75](1.5.0研究-75/研究记录285.md)首次登记回读元组类型差异，改用 register282.py 在原清单上规范化并重新核对 115 条的全部九列。只读复核 audit285.py 通过。[76](1.5.0研究-76/研究记录288.md)先用 audit286.py 重算同线分布，再以 audit288.py 重算两源连续剖面。均已从归档直接复核。另见[第 142 批原件核验](采集接续-419/采集接续419.md)。清单 SHA-256 如下。

|编号|摘要|
|---|---|
|75|564acc1c9fb46a1497c84108b035351bb7af7da9dbb5cf1178e7566ceb5ca9b9|
|76|a5d8c7f0e24de7f136f8db412132b62e5823f911e926b65a69f2c971da2cfc18|
|419|a5788f7af965e48809607c8e08e237a1429b649af1923095b40748fad62f2d2e|
""")
 extend('官方数据异常台账.md','a0d04876c287cedff3fdcd7f095e38506b162e63c7e879a7e067319c55c983a7',"""
## 2026-12-27　Morat–Fribourg 同一 GPX 对应的两项公告

[第 142 批原文与链接](采集接续-419/采集接续419.md)。官网关联 2027。17.17 公里跑步组 +388，健走组页首 +162。健走页正文同时列 +388 / −176 / total +162。起终点 453→615 的净升确为 162，公布累计数之差为 212，两者相差 50 米。Courtepin 568→615 的净升也恰为 47，补强第 141 批净升解释。保留冲突，不凭净升推下降。实物原件超过点距上限，无验收成绩。

同版 255 条历史公告，JAXA WGS84 三维比二维更近公告，[研究 75](1.5.0研究-75/JAXA跨区里程285.csv)为 241、241、241 条，[研究 76](1.5.0研究-76/JAXA组合里程288.csv)为 239、240、239 条。对独立地面的同线三维均为 255 条。系同一批路线的重复研究对照。
""")
~~~~~

## 后期/index293.py

原文 SHA-256 3bb0ddd2fb26a9f13ebc746ed678664fe968d23270f1d7cd906ee1a9e438acad

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-77","研究清单293.json","5831fdacf21fc499fc33a06523b90db4d006ca5dec3af8d1bc9ba4ebe0112afd"],["采集接续-435","接续清单435.json","3fb37b2cfa8e1b300fa7dc9b0afc8bef63397d30b7a5c93da268e7b2f0f23245"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','c0d351cd51931c23e92e5ae2dafe65bee911c91fd4070f45a53554c52fcbb8df',"""
## 2026-12-27　研究 77 与第 143 批

[整线条件与边界](1.5.0研究-77/研究记录293.md)。289G 新增本路线隐层均值输入，常规 P90 三种子均较 274R 差，8.72%–8.97%。原生窗口台阶响应与局部误差的偏相关未达标。停止两项，不动正式预留。

[Swiss Women’s Trail](采集接续-435/采集接续435.md) 暂存新增两条赛事 GPX、29 幅独立 2 米测绘。合计 1 个外部开发家族。287C 主源误差中位 4.86%、8.55%，长组专有地段贡献了较多升降误差。12 条瑞士历史原线用存量测绘复查，9 条复现到 0.1 米以内，最大差 0.951 米以内。另 6 条往届近重复原件在当前十折没有可用折，不作独立增量。

第 143 批后 RouteKit 1.0.1 复查正式 2954 版本，含暂存 4302，赛事原版 904、计时地图 1151、公共步道 2247，工具报告缺图 0。此数未扣历史版本、同源重合及研究不可用项，不能当独立训练规模。
""")
 extend('独立使用说明.md','e6ef4c59b8d03c49fe071d376a1c1e050c397b84aef8611369f14cad5b119495',"""
## 研究 77 与接续 435

- [研究 77 复核入口](1.5.0研究-77/研究记录293.md)。清单 SHA-256 5831fdacf21fc499fc33a06523b90db4d006ca5dec3af8d1bc9ba4ebe0112afd。audit291.py 与 audit293.py 分别对 7704 份剖面、36 项分组相关检验重新计算。
- [接续 435 复核入口](采集接续-435/采集接续435.md)。清单 SHA-256 3fb37b2cfa8e1b300fa7dc9b0afc8bef63397d30b7a5c93da268e7b2f0f23245。独立复算第 143 批两源 484 份剖面及误差分解。audit434.py 只读引用同级研究 15 的历史监督，核验 18 份匹配记录。完整测绘复算使用原料库索引和原先的投影依赖。
""")
 extend('官方数据异常台账.md','7357913e67abdf99a83560289af33e6be6e77845f11d4f998d24725ed4e489ec',"""
## 2026-12-27　Swiss Women’s Trail

[官网、规程及核查](采集接续-435/采集接续435.md) · [40、80、120 米三尺度](采集接续-435/外部测绘432.csv)。官网关联 2027，规程标题 2026、正文 2027。19K 链接 21K 内部名称，规程实距 22 公里，WGS84 二维 22.025 公里，三维地面 22.144 公里，80 米测绘升 902.04、降 901.81 米，官网升 750 米。38K 规程 37.7 公里，WGS84 二维 37.720 公里，三维地面 37.911 公里，测绘升 1511.07、降 1510.85 米，官网升 1400、规程 1450 米。两条都出现二维比三维更接近公告的情况。中间年份、口径与路面存在不确定性，保留各项原值，公告不作地面监督。

[研究 77](1.5.0研究-77/JAXA全线里程291.csv) 固定同版公告可比 255 条，WGS84 三维更接近公告每个种子 240 条，更接近地面同线三维均为 255 条。
""")
~~~~~

## 后期/index300.py

原文 SHA-256 ddf9e24610ab9933860694c5e2902293e641a1569c89e508ef357c4b364feecd

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-78","研究清单296.json","5840dcc17b0bba1eaf82cb45579fc99fe4ebfe96a259b1344f21246f1fcf86b7"],["1.5.0研究-79","研究清单300.json","2761321a8e64e8048a8816fdb6a1fab268b771fef2b813f93c229c75b7d6c471"],["采集接续-475","接续清单475.json","ba85a1d731519938a21a584dfa34b6080cd28b9037ac57f8e26b250ccc2a0da1"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','d04e28bac4b5520d2c613ea99b057a087d682cec863ac63e16c4de2832f40f57',"""
## 2026-12-27　研究 78、79 与第 144 批

[家族尾部风险](1.5.0研究-78/研究记录296.md)。294F 的常规 P90 全部改善至 8.27%–8.58%，离 6% 仍有差距。最差 20% 短线家族平均误差在三种子上均升高，低起伏、挑战和常规中位通过不能抵消退化。停止该方向，1.4.0 与历史候选均保留。

[实际折线点距对照](1.5.0研究-79/研究记录300.md)。525 条外推路线比较原件和 50 米抽点后内部插点。331 条常规线的同幅测绘升降变化 P95 为 4.35%。扣除实际地面变化后，224T 的 JAXA 响应误差 P95 为 4.02%–4.29%，274R 达 5.27%–5.48%。剖面反事实干预显示 9 个直接几何输入有影响，修回的超限路线不足一半。不推导用户点密度限制。

[新料覆盖](采集接续-475/采集接续475.md)。暂存第 144 批新增 9 条短线、复用 19 幅独立地面图，合计 64.975 公里。其中 23.284 公里距已有两组开发采样站及批内其他线路超过 100 米，四个关联组均接触已知家族。原料库正式 2954，含暂存 4311，赛事原版 904、计时地图 1151、公共步道 2256。独立家族数不随文件数同步增加。
""")
 extend('独立使用说明.md','d3785f87bed84ac78d63628a06120a0c95bed39c47d1b803274a192a9f78eb19',"""
## 研究 78、79 与接续 475

以下入口均已从归档目录直接复核。各链接末段有运行方式与依赖。

- [研究 78](1.5.0研究-78/研究记录296.md) 清单 SHA-256 5840dcc17b0bba1eaf82cb45579fc99fe4ebfe96a259b1344f21246f1fcf86b7。核对 7704 条剖面、640 组分层和训练、外推尾部判断。
- [研究 79](1.5.0研究-79/研究记录300.md) 清单 SHA-256 2761321a8e64e8048a8816fdb6a1fab268b771fef2b813f93c229c75b7d6c471。重算 12600 条剖面及点距误差分解。
- [接续 475](采集接续-475/采集接续475.md) 清单 SHA-256 ba85a1d731519938a21a584dfa34b6080cd28b9037ac57f8e26b250ccc2a0da1。复核第 144 批逐线测绘、资源种类和里程分解。原始 GPX、测绘和卫星瓦片按原料库索引引用。
""")
 extend('官方数据异常台账.md','eae43416d8e437a01cfe913bc5fa3dde715247af1bfd530946b4cc054683db5c',"""
## 2026-12-27　原件里程与改变点距的适用范围

[研究 78](1.5.0研究-78/JAXA家族风险里程296.csv) 在 255 份对齐公告上，三个种子的 WGS84 三维距离更近公告 239、240、240 条，更近测绘三维均 255 条。[研究 79](1.5.0研究-79/研究记录300.md) 抽点会引起走线和真实升降同时改变，比较时重新沿新路径查测绘，不将改变后的轨迹作为原始公告的反例。

伊豆官网 <https://www.izutrailjourney.com/> 2026 ITJ70k 和 AA28k 的官网课程页分别列出 69.1 公里、升 3242 降 3162 米和 28.9 公里、升 1139 降 1803 米。[采集证据](采集接续-475/供给查询437.json)已留存，文件主机许可查询失败，未获得原件，不能据此计算差异或计入完成量。
""")
~~~~~

## 后期/index309.py

原文 SHA-256 7fb16ca964d3c8b975cdc03a4bdc0c9e8bb04a2157dcb77de67d726d059e0f98

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-80","研究清单305.json","ec86102f300499c92c5292e4ff29acfd88e5dc151c37c8bebb403af92137d848"],["1.5.0研究-81","研究清单309.json","46bd3dbd73ba329460da37cbba8360add01d25a8d7a3d69ce3dbb88349552182"],["采集接续-498","接续清单498.json","76ea4cc0b5b99d5ff01ecf8b2b9a6f82ac760dc8c9f513e37f36dcee447888a9"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','1933ee52dfe780e13fbc60a9b56e46a72919df92573a39b37145b624f647c2b3',"""
## 2026-12-27　研究 80、81 和原料第 145 批

[参数扰动与环线](1.5.0研究-80/研究记录305.md)。301A 对参数变化更稳定，常规 P90 8.33%–9.09%，短线 11.32%–12.23%。训练中心损失和最差五分之一短线家族均值都上升。另检验 397 条严格闭合原线，274R 改变起点最多只能修回 5 条常规短线，不继续此方向。

[整线混合与局部峰谷](1.5.0研究-81/研究记录309.md)。即便逐线知道测绘答案，七模型整线凸组合的常规短线最低 P90 仍有 7.34%–7.88%。允许分别收放已有峰谷，短线最低仍为 6.82%–6.94%，原先明确失败的常规仅约四分之一转为可达。仅为构造的可达性诊断，不能用于上线。两项均未通过，不开正式预留。

[Stockhorn 外部复测](采集接续-498/采集接续498.md)。原版 1 条、新增 17 幅 2 米地面图，与现有开发原线站最近约 22.17 公里。十折都能独立于该线回放。一条路线不能替代跨区重复。正式 2954，含暂存 4312，赛事原版 905、计时地图 1151、公共步道 2256。
""")
 extend('独立使用说明.md','f54d09fc6810347dcbb3a0334143caa47dfb43bcf6dbea0e4e420430e09ac77f',"""
## 研究 80、81 与接续 498

以下各链接末段列有复核命令。均已经从归档直接执行，不要求复制输入。

- [研究 80](1.5.0研究-80/研究记录305.md) 清单 SHA-256 ec86102f300499c92c5292e4ff29acfd88e5dc151c37c8bebb403af92137d848。验证训练损失变化、两源 7704 份剖面和 4764 份环线移位剖面。
- [研究 81](1.5.0研究-81/研究记录309.md) 清单 SHA-256 46bd3dbd73ba329460da37cbba8360add01d25a8d7a3d69ce3dbb88349552182。验证 7704 组整线混合界限、15408 条峰谷剖面及主要分位数。
- [接续 498](采集接续-498/采集接续498.md) 清单 SHA-256 76ea4cc0b5b99d5ff01ecf8b2b9a6f82ac760dc8c9f513e37f36dcee447888a9。复核单一外部路线 362 条剖面和终点差异。
""")
 extend('官方数据异常台账.md','fd1b2274b7c138b916357f02fafa5b4aab9a57e8beb5f1cf82a1606033455ad0',"""
## 2026-12-27　Stockhorn 山地半马终点口径

[原件与测绘](采集接续-498/采集接续498.md) 记录官网 <https://www.stockhorn-halbmarathon.ch/index.php/halbmarathon> 列 21.1 公里、升 1724 米降 371 米、起终海拔 837/2190 米。链接 GPX 终点 2139.1 米，swissALTI3D 对应 2138.32 米，比公告低 51.68 米。主尺度升 1714.59 米降 413.28 米。WGS84 二维 21.161 公里、测绘三维 21.309 公里。页面对应 2027 年，GPX 元数据为 2024 年，保留版本和终点定义不同的可能。不能直接认定主办方计算错误。

[301A 里程对照](1.5.0研究-80/JAXA参数扰动里程303.csv) 对齐公告 255 条，三维更近公告 239、240、240 条，更近测绘三维均 255 条。306–309 的事后界限不用于选择公告距离。
""")
~~~~~

## 后期/index317.py

原文 SHA-256 43f2e6799eed073a8a657e5d9e09a0377f54d23df6fe8a48f2e80c7e7cd8b528

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-82","研究清单313.json","ebdb41fcf56bcf1f8855831c5028062f545c405e9feeeec078c88ddf13a2d8fa"],["1.5.0研究-83","研究清单317.json","cb96bb99b9ee364c5d52935ada6e9e8750848d164cfffb41afa204e44bda0b21"],["采集接续-510","接续清单510.json","f422abedd92e93b4d8959b61d4d6158ba9a16dca8313aa6419602b10f68efc39"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','96216b14683bdbb78c22a15e70840db468c3185c13293bc650fd1e5555c9d119',"""
## 2026-12-27　研究 82、83 与原料 146、147

[坡折位置及坡段高差](1.5.0研究-82/研究记录313.md)。允许 40 米匹配时，短线 274R 超差中的约 73%–74% 对应已配对的坡段高差。311M 在训练侧连续坡监督改善，但常规 P90 8.36%–9.12%，短线 10.40%–11.04%，未跨地区稳定重现。

[格网及反转](1.5.0研究-83/研究记录317.md)。314–315 的格网噪声增益在两源各 0/16 通过。316R 同线四种坐标正向平均剖面，常规 8.53%–8.57%，短线 9.85%–10.59%。第三种子常规退步，家族配对不足，不再搜索方向。两轮均不晋级，正式预留封存。

[法国新增和同线复测](采集接续-510/采集接续510.md)。19 条公共原件，17 条短线，全部考虑隔离后仅 2 条可在部分折考虑训练。另在贝桑松同 33 份 GPX 补充 27 幅地面图，22 条常规短线换参考后 45 次超差中仍有 37 次同向高估。旧参考不变。正式 2954，含暂存 4331，赛事原版 905、计时地图 1151、公共步道 2275。
""")
 extend('独立使用说明.md','b53549601e53cc2a231fe94a5d7713efc83fa2eece7436e2e7d084cd25714c40',"""
## 研究 82、83 和接续 510

以下各记录末段列有已在归档运行的复核命令。按原目录层级只读使用历史资料。

- [研究 82](1.5.0研究-82/研究记录313.md) 清单 SHA-256 ebdb41fcf56bcf1f8855831c5028062f545c405e9feeeec078c88ddf13a2d8fa。重算连续坡及 311M 推理计量。
- [研究 83](1.5.0研究-83/研究记录317.md) 清单 SHA-256 cb96bb99b9ee364c5d52935ada6e9e8750848d164cfffb41afa204e44bda0b21。核对 20544 组矩、15408 份剖面和 736 组分层。
- [接续 510](采集接续-510/采集接续510.md) 清单 SHA-256 f422abedd92e93b4d8959b61d4d6158ba9a16dca8313aa6419602b10f68efc39。核对 19 条新增、161 份旧点服务、27 幅新格网和 198 组同线对照，需相邻的路线原料库及其暂存 147。
""")
 extend('官方数据异常台账.md','a9dc31dfa444f83484ce5469a926b1b5c995bfeb2fe45b65dd28f7abf544c08e',"""
## 2026-12-27　固定公告对照与公共步道同源差异

[311M](1.5.0研究-82/JAXA连续坡里程313.csv) 与 [316R](1.5.0研究-83/JAXA坐标里程317.csv) 均可比较 255 条公告，另 9 条缺测。WGS84 三维比二维更近公告分别为 239、240、240 和 239、239、240 条，距同线独立测绘三维均更近 255 条。公告全量差异详见 [311M](1.5.0研究-82/JAXA连续坡公告313.csv) 和 [316R](1.5.0研究-83/JAXA坐标公告317.csv)。

[贝桑松](采集接续-510/贝桑松来源508.csv) 的两种 IGN 地面结果都来自公共步道，登记为参考口径敏感性，不能作赛事公告错误或新增独立赛事计数。
""")
~~~~~

## 后期/index323.py

原文 SHA-256 8395ec14a4ac2c68ece500227835dd1f47e05bf88a144f65778cff7af410b9d6

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-84","研究清单321.json","76925b76a15bc00404b0ed5bd182356a6b862f05853319dbb23c90f63b948a9e"],["1.5.0研究-85","研究清单323.json","398747fea3720a480832c993e61313dd53412619da1f8689c1f9e04a1fe9a289"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','8bc6265905e103d5ffc86495f308ef3ee741bdc0e4c289133238fb8b9ca2341b',"""
## 2026-12-27　研究 84、85

[相邻变化与坐标抵消](1.5.0研究-84/研究记录321.md)。方向合成后剖面误差变大。319H 额外学习相邻百米段特征变化，JAXA 常规 P90 8.49%、8.76%、8.45%，短线 10.88%、11.22%、10.84%，NASA 常规 9.79%、9.83%、10.00%。三个种子未稳定改善，未晋级。

[双参考与重访](1.5.0研究-85/研究记录323.md)。558 条同线双参考。即使给固定剖面选择两份地面间最有利的参考，156 条配对常规短线 P90 仍有 10.09%–12.22%。假设把有 50 米内非相邻站对的全部路线修到无误，274R 的 311 条常规短线仍有 6.71%–6.96%。两项下界均针对给定假设，尚不能断言 JAXA 已到上限。无正式预留计分，保留 1.4.0 和已有基线。
""")
 extend('独立使用说明.md','01a9114999856511f43b090384b7c5b9f0b7f58c8f1ac1c6376845b3c941e908',"""
## 研究 84、85 复核

保留高程研究下各轮的相对目录与原文件。从本目录用 Python -B 运行下列脚本，末尾参数是对应结论的 SHA-256。脚本只读归档，检查资料和算术，不会重新训练。

- [研究 84](1.5.0研究-84/研究记录321.md) 清单 76925b76a15bc00404b0ed5bd182356a6b862f05853319dbb23c90f63b948a9e。
- [研究 85](1.5.0研究-85/研究记录323.md) 清单 398747fea3720a480832c993e61313dd53412619da1f8689c1f9e04a1fe9a289。

```text
python -B 1.5.0研究-85/audit322.py ec9387ea45c9dbe4c50586485b1108805d8c30b639a9a802db2a76812c5cfee3
python -B 1.5.0研究-85/audit323.py a7ef806f0343466e00b44b092aacd71bc2b78d6a30aa1f7777d3b1598f41253e
```
""")
 extend('官方数据异常台账.md','b60075540527eaa142c9a9a90badfff846e7fb7149c5fee81fc228eb290ee19a',"""
## 2026-12-27　319H 公告里程与参考冲突分列

319H 的 [JAXA 公告逐次差异](1.5.0研究-84/JAXA相邻公告321.csv) 和 [里程汇总](1.5.0研究-84/JAXA相邻里程321.csv) 保留 264 条原分母，实评 255，缺测 9。三个种子同剖面 WGS84 三维比二维更接近公告的有 239、240、240 条。与同线地面三维对照均有 255 条更近。公告未进入监督。

[参考冲突](1.5.0研究-85/研究记录323.md) 中的 958602 和 AHP328266 是两份地面数据的同线差异，按最有利共同预测计算仍分别需要 7.94% 和 6.98% 容差。没有证据把差异归给赛事发布方。
""")
~~~~~

## 后期/index332.py

原文 SHA-256 404c1c92265c0cf701e1a2444b37f6581c13eb22427dda8bcaaa121c2e4c0fbc

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-86","研究清单327.json","2c11bd1765dec43917de76048c59f259d1a1983324976bf69379e09012ddc2a7"],["1.5.0研究-87","研究清单332.json","ac32cec75459ea021ca1630b8501912ebfdde92a189a912d8ed3f50f546c7212"],["采集接续-527","接续清单527.json","9970724487f1967766eb9ae3ef4d3c996346cc6e877a99542bae0cfa59a2477f"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 assert sha(D/'verify_pack86.py')=='50a4d4202a9b5dc818f5fba48baf378f95549a48bc91bafd3474c74fab72653a'
 extend('研究进度.md','eddf02a63ede8fcddf35d8638a58fd428da7e4926ddfa0bc2ef740798d867193',"""
## 2026-12-27　研究 86、87 和意大利短线

[研究 86](1.5.0研究-86/研究记录327.md) 将长路线分段加入本折监督，324P 的 JAXA 常规 P90 为 8.35%、8.53%、8.57%，短线为 9.68%、10.43%、10.31%。短线最差五分之一合并家族均值三次变差。距离监督对主梯度的终态抵消约 0.163%，未达到为此改动训练方法的条件。

[研究 87](1.5.0研究-87/研究记录332.md) 在原地表周围增加多方向开阔度。329O 的 JAXA 常规 P90 为 8.55%、8.61%、8.56%，短线为 11.37%、10.76%、10.53%。NASA 常规 P90 为 10.11%、10.01%、10.23%。在 309 条可测常规短线里，两个合并家族占 196 条。294F 和 324P 的短线改善都未通过删除一个完整家族的稳健性检验。暂不晋级，未改动正式预留。

[接续 511–527](采集接续-527/采集接续527.md) 第 148 个暂存批次增加意大利 Torgnon 三条公开短线和 INGV 10 米地面资料，共一个独立家族。距旧开发站至少约 36 公里。274R 的 JAXA 在三条线上分别取得 2.14%、0.68%、13.89% 的升降误差中位数，319H 未稳定获益。旧分母保持。
""")
 extend('独立使用说明.md','09f20d38e0b5d2233ca8e798cd548a69cfecdb1580556b8d5b21d0e65b755702',"""
## 研究 86、87 与接续 527

在高程研究目录中按下列命令只读复核，保持各归档目录相对位置。研究 86 初次直接运行 audit326 时未找到研究 20 的 common87.py，audit327 遇到同摘要的重复历史依赖。保留原始封存记录，使用 [补充校验脚本](verify_pack86.py) 核对 84 项和历史依赖的摘要后复核。脚本 SHA-256 为 50a4d4202a9b5dc818f5fba48baf378f95549a48bc91bafd3474c74fab72653a。

- [研究 86](1.5.0研究-86/研究清单327.json) 2c11bd1765dec43917de76048c59f259d1a1983324976bf69379e09012ddc2a7
- [研究 87](1.5.0研究-87/研究清单332.json) ac32cec75459ea021ca1630b8501912ebfdde92a189a912d8ed3f50f546c7212
- [接续 527](采集接续-527/接续清单527.json) 9970724487f1967766eb9ae3ef4d3c996346cc6e877a99542bae0cfa59a2477f

```text
python -B verify_pack86.py
python -B 1.5.0研究-87/audit331.py 4fe8bc473a55363709f32d73c374f5336aa3d98b96c3e598ca88f06570167941
python -B 1.5.0研究-87/audit332.py 5b43f5d0ca81fc9c32c796a5c6710108df258d7ba710d49329a93c82f158e293
python -B 采集接续-527/audit527.py bd51d2b05785d6e192d93529a8bcfce7feb15aa1d67c4cd9ce565f667d020785
```
""")
 extend('官方数据异常台账.md','ce259b07cff062ebbdbcccdb78524dca2ed92a36e8736bc0e44421e02e6d1e90',"""
## 2026-12-27　分段、开阔度与意大利步道

[324P](1.5.0研究-86/JAXA分程公告326.csv) 与 [329O](1.5.0研究-87/JAXA开阔公告331.csv) 同为原分母 264 条，评估 255，保护缺口 9。JAXA 三种子从同一剖面重算 WGS84 三维距离，比二维更接近公告的分别有 240、240、240 和 240、239、240 条。对同线地面三维则各 255 条更近。仅记录差异，未据此改变高程目标。

[Torgnon 原件与测绘](采集接续-527/采集接续527.md) 的 TOR23 标作往返，原件首尾直距约 4.11 公里，发布升降 213/75 米，10 米 INGV 经 80 米口径重算为 264.58/120.76 米。净高差约 138 与 144 米。疑有行程定义差异，待发布方资料进一步核实，未补画返程或判定官方有误。
""")
~~~~~
