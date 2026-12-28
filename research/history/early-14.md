# 早期研究与原料接入 · 15

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-435/space430.py

同文位置 后期/space430.py

原文 SHA-256 03b94d43e8be3828efc011466734acccd0f7baed46a91842de150e7a6c6206dd

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt430 import *
from windows68 import cart,code68,cKDTree
def profiles430(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(424,left)]:
  f=H/f'新增核查430_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt430.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==2
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles430(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 source={'SWT':{'Swiss Canyon Trail Val-de-Travers','Swiss Canyon Trail','Swiss Women’s Trail'}}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if old[i]['source']in source[k]or allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or any(u in old[i]['key'].lower()for u in ['swisscanyon','swiss-canyon','swiss_canyon','swiss-women','swisswomen','val-de-travers'])}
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
  ids=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if blocked[label]&{old[i]['group']for i in tr}:continue
   ids.append(j)
  allowed[label]=dict(eligible=ids,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计430.md'),code=sha(H/'space430.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记430.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-435/swiss433.py

同文位置 后期/swiss433.py

原文 SHA-256 147e3ba781cda1b7cf2e503b7cf9308295cc861d0dc59fe2eda0dae8eaa5cf55

~~~~~python
"""Inventory by class for existing Swiss public races on a locked catalog. Never emit withheld identifiers."""
from ch356 import *
def eligible433(stage=142):
 study,station,skip=layout224()
 known={x['key'] for x in study['rows']}
 g=defaultdict(set);catalog={v['路径']:v for v in index87('资源',stage)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in catalog.values()if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 for v in index87('路线资源',stage):g[v['版本ID']].add(catalog[v['资源路径']]['类别'])
 src={r['版本ID']:r for r in index87('路线来源',stage)}
 stats=defaultdict(int)
 for v in index87('路线分类',stage):
  if v['国家或地区']!='瑞士'or v['来源类型']not in ('计时地图转GPX','赛事原版'):continue
  typ=v['来源类型'];sid=v['版本ID'];key=src[sid]['来源编号'];a=g[sid]
  def flag(k):stats[(typ,k)]+=1
  if '独立测绘'in a or not {'JAXA','NASA'}<=a:flag('assets');continue
  f=S.locate(v['目标路径'])
  if f.suffix.lower()!='.gpx':flag('format');continue
  assert f.resolve()==f and sha(f)==v['SHA256']==src[sid]['路线摘要']
  try:
   seg,=lib.single.segments(f);dm=lib.single.dist(seg)
   if dm[-1]>50000 or dm[-1]<2000:flag('length');continue
   if exclusion68(seg).any():flag('not eligible');continue
   pts,km=lib.points(f)
  except (ValueError,AssertionError):flag('geometry');continue
  if exclusion68(pts).any():flag('not eligible');continue
  flag('known'if key in known else 'remaining')
  yield typ,key,km,key in known,v['赛事或发布机构'],sid
 print(dict(stats))
if __name__=='__main__':
 from input224 import layout224
 rows=list(eligible433())
 for r in rows:print(r[0],r[1][:28],round(r[2],2),r[3],r[4][:13])
~~~~~

## 早期/采集接续-435/swt425.py

同文位置 后期/swt425.py

原文 SHA-256 6ea8812049d69ed5578306731a4814143a98902d94fbf8abfc962535dfdf97b0

~~~~~python
from gva424 import *
def rules():
 a=load(H/'供给查询422.json')['canyon'];f=root421(422)/a['file'];assert sha(f)==a['sha'] and a['url']==find421(422)['canyon']
 g=html.fromstring(f.read_text('utf8'))
 u,=set(s for s in g.xpath('//a/@href')if 'Reglement_Competition_Swiss_Womens_Trail_2027'in s)
 assert u.startswith('https://cdn.shopify.com/s/files/1/0728/0240/2521/files/')and '.pdf?'in u
 return u
def sections():
 a=load(H/'供给查询422.json')['canyon'];f=root421(422)/a['file'];assert sha(f)==a['sha']
 g=html.fromstring(f.read_text('utf8'))
 for x in g.xpath('//a[contains(@href,".gpx")]'):
  z=x.getparent().getparent()
  assert rules() in z.xpath('.//a/@href')
  yield x.get('href'),' '.join(z.text_content().split())
if __name__=='__main__':
 assert len(list(sections()))==3
 if not (G/'rules.bin').exists():download(G,{rules():'rules.bin'},5.)
 if (G/'rules.bin').exists():
  assert (G/'rules.bin').read_bytes().startswith(b'%PDF-');print(sha(G/'rules.bin'))
~~~~~

## 早期/采集接续-435/swt426.py

同文位置 后期/swt426.py

原文 SHA-256 48b5bcd41de384e229e0e5768a6092be135e7b37154677d664f68787577f8253

~~~~~python
"""Identify a minimal set of missing public Swiss grid cells. No external access."""
from ch358 import *
from swt425 import G,evidence424,sections
from sce372 import original
ROOT=G
def cases():
 hashes={q['SHA256']for q in index87('路线分类',142)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in index87('资源',142)if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 for code,n,u,x,text in evidence424():
  if code.startswith('GVA'):continue
  k='SWT21'if code=='SWT19'else code
  name=code+'.gpx'
  labels=[t.split("SWISS")[0]for link,t in sections()if link==u]
  assert len(labels)==(1 if k=='SWT38'else 2)
  f=ROOT/name;assert f.resolve()==f and sha(f)not in hashes
  raw,title=original(f);assert title.strip()==('Women Trail 21K final'if k=='SWT21'else 'Women Trail 38K Final')
  r=dict(url=u,page=x['url'],page_sha=x['sha'],key=k,name=name,n=n)
  xy,=lib.single.segments(f);dm=lib.single.dist(xy)
  p,km=lib.points(f);assert 2<km<45 and np.max(np.diff(dm))<200
  t=np.linspace(0,dm[-1],math.ceil(dm[-1]/10)+1);dense=np.column_stack([np.interp(t,dm,q)for q in xy.T]);pts=np.vstack([xy,p,dense,raw])
  assert not exclusion68(pts).any()
  x,y=tr.transform(*pts.T,errcheck=True)
  keys=sorted({f'{a}-{b}'for di in [0,1]for dj in [0,1]for a,b in zip((np.floor(x/2-.5).astype(int)+di)//500,(np.floor(y/2-.5).astype(int)+dj)//500)})
  assert all(2480<int(v.split('-')[0])<2850 and 1070<int(v.split('-')[1])<1305 for v in keys)
  yield dict(k=k,km=km,sha=sha(f),points=len(raw),details=r,dense=len(dense),stepmax=float(max(np.diff(dm))),tiles=keys,missing=sorted(set(keys)-set(stock)),stage=142,title=title,headings=labels),pts,f,r
def main():
 a=[q for q,*_ in cases()];print([(v['k'],round(v['km'],3),len(v['missing']),v['headings'])for v in a])
 f='赛道缺口426.json';doc=dict(proof=sha(H/'gva424.py'),code=sha(H/'swt426.py'),items=a)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-435/swt427.py

同文位置 后期/swt427.py

原文 SHA-256 b795c92d77370e997fc626434d847e26ec1c87afa68b3227eb1288dafb8604f6

~~~~~python
"""Missing Swiss grid cells on two public race routes. ©swisstopo."""
from swt426 import *
def query():
 fixed356()
 a=H/'赛道缺口426.json';assert sha(a)=='5c2acd28979f7b7ed038cbfdbb9a026de34c0a0b28bea3206969453a46698875'and sha(H/'swt426.py')==load(a)['code']
 r=dict(missing=sorted(set().union(*(set(x['missing'])for x in load(a)['items']))))
 assert len(r['missing'])==29
 tiles0={};refs={};c,bot=web356(API)
 for j in range(3):
  relevant=[k for k in r['missing']if (int(k.split('-')[1])-1192)//3==j]
  ij=np.array([[int(x)for x in k.split('-')]for k in relevant])
  xyz=pyproj.Transformer.from_crs(2056,4326,always_xy=True,allow_ballpark=False)
  x,y=xyz.transform(*(ij.T*1000+500),errcheck=True)
  bbox=','.join(str(v)for v in [np.floor(min(x)*1000)/1000,np.floor(min(y)*1000)/1000,np.ceil(max(x)*1000)/1000,np.ceil(max(y)*1000)/1000])
  uri=API+'/items?'+urlencode(dict(bbox=bbox,limit=100),safe=',')
  dst=ROOT/f'grid-427-{j}.json'
  assert dst.resolve()==dst
  if not dst.exists():
   status,data=get356(c,uri,4500000,bot)
   assert status==200 and json.loads(data)['type']=='FeatureCollection'
   with dst.open('xb')as g:g.write(data)
  d=load(dst);assert not any(v['rel']=='next'for v in d['links'])
  refs[dst.name]=dict(url=uri,sha=sha(dst))
  for v in d['features']:
   if v['id'].split('_')[-1]in relevant:tiles0[v['id']]=v
 tiles=defaultdict(list)
 for row in tiles0.values():
  assert row['collection']=='ch.swisstopo.swissalti3d'
  for k,item in row['assets'].items():
   if not k.endswith('_2_2056_5728.tif'):continue
   a,year,num,*_=k.split('_')
   if num not in r['missing']:continue
   assert a=='swissalti3d'and year.isdigit()and 2019<=int(year)<=2026 and row['id']==k[:-len('_2_2056_5728.tif')]
   href=item['href'];assert href=='https://data.geo.admin.ch/ch.swisstopo.swissalti3d/'+row['id']+'/'+k
   tiles[num].append(dict(year=int(year),name=k,url=href,meta=item))
 print(len(tiles),sorted(set(v['year']for a in tiles.values()for v in a)),flush=True)
 assert set(tiles)==set(r['missing'])
 picked={k:max(a,key=lambda t:t['year'])for k,a in tiles.items()}
 f='瑞士产品427.json';doc=dict(catalogs=refs,prior=sha(H/'赛道缺口426.json'),script=sha(H/'swt427.py'),items=picked)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':query()
~~~~~

## 早期/采集接续-435/swt428.py

同文位置 后期/swt428.py

原文 SHA-256 feb827b5aed19bf205e22df4162626236dd39f7da5a0160bbe2534ce3c5ae450

~~~~~python
"""Download 29 official swisstopo rasters and validate each before saving any original."""
from swt427 import *
PLAN404='56242a74140611b6a2978108422606b5313bca9208485ecbeef0fbfd65ace290'
def verify404(data,item,k):
 meta=item['meta'];a,b=map(int,k.split('-'))
 assert meta['proj:epsg']==2056 and meta['eo:gsd']==2. and item['year'] in (2019,2021)
 digest=hashlib.sha256(data).hexdigest()
 assert '1220'+digest==meta['checksum:multihash'].lower()
 with Image.open(BytesIO(data))as im:
  assert im.mode=='F' and im.size==(500,500)and im.tag_v2[33550][:2]==(2.,2.)and 2056 in im.tag_v2[34735]and im.tag_v2[33922][3:5]==(1000*a,1000*(b+1))
  z=np.asarray(im);assert np.any(np.isfinite(z)&(z>0)&(z<5000))
 return digest
def main():
 fixed356()
 assert sha(H/'瑞士产品427.json')==PLAN404
 q=load(H/'瑞士产品427.json');assert all(sha(ROOT/k)==v['sha']for k,v in q['catalogs'].items()) and len(q['items'])==29
 c,bot=web356(API);rows={}
 for k,item in sorted(q['items'].items()):
  dst=ROOT/item['name'];assert dst.resolve()==dst and dst.parent==ROOT
  if dst.exists():data=dst.read_bytes()
  else:
   status,data=get356(c,item['url'],4000000,bot);assert status==200
  digest=verify404(data,item,k)
  if not dst.exists():
   with dst.open('xb')as out:out.write(data)
  assert sha(dst)==digest
  rows[k]=dict(year=item["year"],name=dst.name,sha=digest,bytes=len(data),url=item['url'])
 f='瑞士补采428.json';doc=dict(plan=PLAN404,script=sha(H/'swt428.py'),items=rows,attribution='©swisstopo',terms=INFO)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-435/swt429.py

同文位置 后期/swt429.py

原文 SHA-256 1bf58a8c801b1910d3f6fa282836acba7cab6dd6a55ccacacc4c0eef0c4e1f70

~~~~~python
"""Verify original vertices and ten metre stations, prepare RouteKit input for issuer GPX."""
from swt428 import *
from lxml import etree
RECEIPT=sha(H/'瑞士补采428.json')
def gather406(points,keys):
 assert sha(H/'瑞士补采428.json')==RECEIPT
 prev=load(H/'瑞士补采428.json')
 assert prev['plan']==PLAN404 and prev['script']==sha(H/'swt428.py')
 tiles={}
 for key,item in prev['items'].items():
  if key not in keys:continue
  x,y=map(int,key.split('-'));f=ROOT/item['name'];assert f.resolve()==f and sha(f)==item['sha']
  with Image.open(f)as im:tiles[x,y]=np.asarray(im)
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 x,y=tr.transform(*points.T,errcheck=True);px=x/2-.5;py=y/2-.5
 a=np.floor(px).astype(int);b=np.floor(py).astype(int);xw=px-a;yw=py-b
 out=np.zeros(len(a));used=set()
 for dx,wx in ((0,1-xw),(1,xw)):
  for dy,wy in ((0,1-yw),(1,yw)):
   i=a+dx;j=b+dy
   vals=np.full(len(a),np.nan)
   for k,v in tiles.items():
    take=(i//500==k[0])&(j//500==k[1])
    if not take.any():continue
    used.add(k)
    vals[take]=v[499-(j[take]%500),i[take]%500]
   assert np.all(np.isfinite(vals)&(vals>0)&(vals<5000))
   out+=wx*wy*vals
 assert used==set(tiles)
 return out,tr.get_last_used_operation().accuracy
def original(f):
 doc=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 return np.array([(float(x.get("lon")),float(x.get("lat")))for x in doc.findall('.//{*}trkpt')]),doc.findtext('.//{*}name')
from swt425 import rules,sections
from swtread425 import proof
from lxml import html
def prep():
 pages=proof();ref=rules();rhash=sha(ROOT/'rules.bin')
 sport='Courses à pied en pleine nature, empruntant en grande majorité les itinéraires de randonnées pédestres.'
 assert sport in pages[0]and 'Règlement de compétition 2026'in pages[0]and '11.09.2027'in pages[3]
 lines=list(sections())
 for v,pts,f,src in cases():
  k=v['k'];one=k=='SWT21';xy,name=original(f)
  tr=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
  assert name==v['title']and not tr.findall('.//{*}time')and len(tr.findall('.//{*}trkseg'))==1
  assert v in load(H/'赛道缺口426.json')['items']and sha(H/'赛道缺口426.json')==load(H/'瑞士产品427.json')['prior']
  title=name.strip()
  quote=('19K | 750 m D+' if one else '38K | 1400 m D+')+" SWISS WOMEN'S TRAIL Samedi 11 septembre 2027, Centre sportif à Couvet."
  rule='Swiss Women’s Trail '+('19K 22 km et 750m d+ / départ à 9h15' if one else '38K 37,7 km et 1’450m d+ / départ à 8h15')
  assert rule in pages[0] and sum(u==src['url']and text.startswith(quote)for u,text in lines)==1
  assert abs(v['km']/(22 if one else 37.7)-1)<.01
  elev,acc=gather406(pts,v['tiles']);assert 0<acc<=2
  print(k,len(xy),v['dense'],len(v['tiles']),acc,flush=True)
  refs=[]
  for key in v['tiles']:
   z=load(H/'瑞士补采428.json')['items'][key];year=z['year']
   desc=f"©swisstopo，swissALTI3D 2 m，LV95 / LN02，{year} 图幅 {key}，官方摘要一致。原始 GPX {len(xy)} 点及 {v['dense']} 个十米内加密站四邻有效。投影操作名义精度 {acc} 米。历史裸地可能与比赛道路不同。"
   refs.append(dict(文件=z['name'],来源=z['url'],SHA256=z['sha'],发布机构='swisstopo',产品='swissALTI3D',地区='瑞士',批次=f'{year}-2m-2056',关联依据=desc))
  info=('原件名 21K。19K 单项链接及 20K 接力链接均指向同一 GPX，仅存一份。规程 19K 实距 22 公里，升 750 米。接力分段公告不混入单项。'if one else '38K 规程实距 37.7 公里，升 1450 米，组别页为 1400 米，两者相差 50 米。')
  yield dict(来源类型='赛事原版',来源编号='swiss-womens-trail-'+k,年份='2027',年份依据='官网关联',年份说明='GPX 无日期。赛事下载页列 2027-09-11。官网链接的规程文件名含 2027，第 4 页也列 11.09.2027，首页标题仍为 2026。仅标示官网关联，不据此确定制作年份或实跑版本。',赛事或发布机构='Swiss Canyon Trail Val-de-Travers',组别或线路=title,国家或地区='瑞士',运动类型='越野跑',运动依据='Swiss Women’s Trail 规程第 2 条为主要走徒步径的自然环境跑步，两单项各有明确起跑时间。',文件=f.name,来源页=src['page'],下载地址=src['url'],已核对=True,SHA256=v['sha'],补充证据=info+'两单项未查到累计下降。',证据=[dict(来源=src['page'],页面摘要=src['page_sha'],摘录=quote),dict(来源=ref,页面摘要=rhash,摘录=sport),dict(来源=ref,页面摘要=rhash,摘录=rule)],独立测绘=refs)
def main():
 assert RECEIPT==sys.argv[1] and sha(H/'swt427.py')==load(H/'瑞士产品427.json')['script']
 items=list(prep());assert len(items)==2
 body=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 digest=hashlib.sha256(body).hexdigest()
 if len(sys.argv)>2:
  assert sys.argv[2:]==[digest]
  job=ROOT/'job.json';assert job.resolve()==job and not (ROOT.parent.parent/'写入.lock').exists()
  if not job.exists():
   with job.open('xb')as dst:dst.write(body)
  assert sha(job)==digest
 print(digest)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-435/swtread425.py

同文位置 后期/swtread425.py

原文 SHA-256 ce654125b1e490536ac43ea0173ed2eae7b2001c2b94b16defc6f673271693ef

~~~~~python
from pathlib import Path
import sys,hashlib,re
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'pdf-lib'))
import pypdf
def proof():
 f=Path('<local-path>')
 assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()=='bec4eaa2ac81345df0d400cd98bff5ff64bd2bd4dfc6f98c766133af652c11ea'
 assert pypdf.__version__=='7.4.2'
 return [' '.join(a.extract_text().split())for a in pypdf.PdfReader(str(f)).pages]
if __name__=='__main__':
 for i,a in enumerate(proof()):
  hits=list(re.finditer(r'(?:19|20|21|38) *[kK]|750|1400|1 400|11 septembre|Couvet',a))
  if hits:print(i+1,' '.join(a[max(0,m.start()-25):m.end()+63]for m in hits[:3]))
~~~~~

## 早期/采集接续-475/act441.py

同文位置 后期/act441.py

原文 SHA-256 01ebaf2892c4382c87b8ff50c988d10fbe8b9c14f60dbce340bbeff52816d281

~~~~~python
from jp437 import *
from common87 import index87
from fetch40 import download
from urllib.parse import unquote,urlsplit
G=root421(441)
def sources441():
 for n in [439,438,437,440]:
  a=load(H/f'供给查询{n}.json')['shinshu'];f=root421(n)/a['file'];assert f.resolve()==f and sha(f)==a['sha'] and a['url']==find421(n)['shinshu']
  g=html.fromstring(f.read_text('utf8'));v=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
  assert 'トレイルラン'in v and '累積標高'in v
  for ref in dict.fromkeys(g.xpath('//a/@href')):
   if '.gpx'not in ref.lower():continue
   u=urljoin(a['url'],ref);path=urlsplit(u).path
   assert u.startswith('https://www.actrep-sports.com/app/download/')and path.endswith('.gpx')
   sid=path.split('/')[-2];assert sid.isdigit()
   yield int(sid),n,u,a,unquote(path.split('/')[-1]),v
if __name__=='__main__':
 rows=list(sources441());assert len(rows)==9 and not G.exists()
 old={v.get('下载地址')for v in index87('路线来源',143)}
 entries={u:str(sid)+'.gpx'for sid,n,u,a,title,v in rows if u not in old}
 print(len(entries),flush=True)
 download(G,entries,4.)
~~~~~

## 早期/采集接续-475/audit474.py

同文位置 后期/audit474.py

原文 SHA-256 1365127974f76080c6e8da3487aa5e1d23840f2a76851220a52cdffe25a6ad44

~~~~~python
"""Check the nine public source records without the fitting stack."""
import sys,json,hashlib,csv
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
def check(n,h):
 f=p/n;assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,n
 return f
def doc(n,h):
 d=json.loads(check(n,h).read_bytes())
 for k,v in d.get('files',{}).items():check(k,v)
 return d
def tab(n):return list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
def main(key):
 assert __debug__
 g=doc('短线供给474.json',key);check('设计474.md',g['design']);check('geometry474.py',g['code'])
 s=doc('空间登记473.json',g['source']);check('设计473.md',s['design']);check('space473.py',s['code'])
 info=doc('新增核查473_472.json',s['inputs']['新增核查473_472.json']);check('receipt473.py',info['code'])
 assert s['space']==g['base']
 assert info['stage']==144 and info['rows']==s['rows']and len(s['rows'])==9
 assert len({v['raw']for v in s['rows'].values()})==9
 assert len({a['SHA256'] for v in s['rows'].values() for a in v['surface'].values()})==19
 assert all({a['类别']for a in v['dem'].values()}=={'NASA','JAXA'}for v in s['rows'].values())
 descriptors={r['key']:r for r in tab('短线参照474.csv')};dist=tab('短线覆盖474.csv')
 assert len(dist)==27 and len(descriptors)==9
 peak=0.;free=[]
 with np.load(p/'短线地面474.npz',allow_pickle=False)as a:
  assert set(a.files)==set(descriptors)==set(s['eligibility'])
  for k,v in s['rows'].items():
   m=v['km'];r=descriptors[k];z=a[k];d=np.diff(z)
   assert len(z)==int(r['stations'])==v['samples'] and 2<=m<10 and np.isfinite(z).all()
   assert int(r['JAXA'])>0 and int(r['NASA'])>0 and len(s['eligibility'][k]['blocked'])==1
   measure=[d[d>0].sum(),-d[d<0].sum(),np.hypot(m*1000/len(d),d).sum()/1000]
   peak=max(peak,max(abs(np.array(measure)-[float(r[n])for n in ['up','down','km3']])))
   tests=[w for w in dist if w['key']==k]
   assert len(tests)==3 and [x['comparison']for x in tests]==['140','140+106','140+106+peers']
   gap=m
   for w in tests:
    peak=max(peak,abs(sum(float(w[n])for n in ('within30','between','over100'))-m))
    assert int(w['folds'])==len(s['eligibility'][k]['conservative'])and gap+1e-7>=float(w['over100'])
    gap=float(w['over100'])
   free.append(gap)
 assert peak<1e-6 and 23.28<sum(free)<23.29 and sum(v==0 for v in free)==3
 print(474,len(free),sum(free),peak)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-475/checkpoint475.py

同文位置 后期/checkpoint475.py

原文 SHA-256 00a52200b878456198f5f034db80ff4ae8afe4076bd9ca47f35f23080205c164

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-435'
dest=d/'采集接续-475'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单435.json'
 assert h(prior)=='3fb37b2cfa8e1b300fa7dc9b0afc8bef63397d30b7a5c93da268e7b2f0f23245'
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
 for k in ['采集接续475.md','checkpoint475.py']:add(k)
 for k in """japan436.py jp437.py act441.py mct442.py us444.py wales445.py fr447.py fr448.py fr457.py us458.py us459.py us466.py more472.py survey472.py job472.py 法国逐点472.csv 设计473.md receipt473.py space473.py 设计474.md geometry474.py audit474.py izu475.py""".split():add(k)
 for n in range(436,472):
  if n not in (441,457):add(f'供给查询{n}.json')
 for key,pin in [('新区域边缘472.json','519fd44c7c21429874f31f7114731c4953cde9936d74464ce1c1960a95f3df1d'),('法国核验472.json','f6ad5392f6fb9dd9fefc504a711074c99bb8561e8dc2298dbd7a5cd5cc44c02a'),('新增核查473_472.json','37528af634f1e20f87720d0283fd024031b259db54ce4dd88409895bf4063468'),('空间登记473.json','d9c602a1f3ded90de2b6a35141eb053ae068a1ea49638e82acb4ff1eb12f62cb'),('短线供给474.json','cfee051af5f28046f195719b58c795bb82efa321d45e5f2021697ce6cb2b970c')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续475.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=144,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单475.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单475.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-475/fr447.py

同文位置 后期/fr447.py

原文 SHA-256 fcdc9665d5d013f609eb97c05bd30d26ed01e5260d22b0859f92d0ec55162f82

~~~~~python
"""Select new publishers from the existing public Geotrek directory, excluding our previous cohorts."""
from ch421 import *
import re
def target385(n):
 assert 447<=n<=465
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def main():
 f=T/'terrain-20261226-129/portals.json';assert f.resolve()==f and web.sha(f)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 prior={urlsplit(t.get('source')or'').hostname for a in H.glob('供给查询*.json')for t in load(a).values()if isinstance(t,dict)}
 pages={}
 for i in (2,7,15,18,25,30,49,71):
  u=load(f)['features'][i]['properties']['website'].split()[0].replace('http://','https://').rstrip('/')+'/'
  if urlsplit(u).hostname in prior:continue
  assert re.fullmatch(r'<source-url>
  pages['g'+str(i)]=u
 print(len(pages),flush=True)
 if '--get'in sys.argv:
  assert not target385(447).exists()and not (H/'供给查询447.json').exists()
  web.input125=target385
  web.browse134(447,pages)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-475/fr448.py

同文位置 后期/fr448.py

原文 SHA-256 68c37da3ffb83050dddad8f49aa4b9ccf1d7d9d2a506e74d95dbb658f7dcf7b0

~~~~~python
"""Inspect public issuer route pages for exact download links before acquiring GPX."""
from fr447 import *
from lxml import html
from urllib.parse import urljoin
def selected(n):
 opts=[dict(zip(('g2','g30','g71'),v)) for v in zip((56222,62874,133974,133909,52460,132155,63851,123055,95169),(62345,62348,67623,66999,66953,67194,58785,70152,None),(180407,202708,242909,None,None,None,None,None,None))]
 pages={}
 for name,num in opts[n-448].items():
  if not num:continue
  q=load(H/'供给查询447.json')[name];f=target385(447)/q['file'];assert f.resolve()==f and web.sha(f)==q['sha']
  g=html.fromstring(f.read_bytes())
  key='/information/'if name=='g55'else '/trek/'
  path,=set(x for x in g.xpath('//a/@href')if x.startswith(key+str(num)+'-'))
  pages[name]=urljoin(q['url'],path)
 return pages
def main():
 web.input125=target385
 for n in range(448,457):
  pages=selected(n);print(n,len(pages),flush=True)
  assert all(re.fullmatch(r'<source-url> for u in pages.values()),pages
  if '--get'in sys.argv:
   assert not target385(n).exists()and not (H/f'供给查询{n}.json').exists()
   web.browse134(n,pages)
   import time;time.sleep(4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-475/fr457.py

同文位置 后期/fr457.py

原文 SHA-256 dea197f416097dffb6f8b0c2f1d81ee6e199ec4560dca10b028e2a7e2deff859

~~~~~python
"""Public walking and trail routes with signed official totals. No other sports."""
from fr448 import *
from fetch40 import download,file,sha
from common87 import index87
def candidates457():
 known=index87('路线来源',143)
 links={x.get('下载地址')for x in known}
 keys={x['来源编号']for x in known}
 out=[]
 for n in range(448,457):
  for k,x in load(H/f'供给查询{n}.json').items():
   if (k=='g30'and n<=449)or(k=='g71'and n==450):continue
   f=target385(n)/x['file'];assert f.resolve()==f and sha(f)==x['sha'] and x['url']==selected(n)[k]
   g=html.fromstring(f.read_text('utf8'))
   z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
   assert re.search('> (À pied|A pied|Trail|Randonnée|Sentiers interprétés) >',z)
   u,=set(a for a in g.xpath('//a/@href')if '.gpx'in a)
   i,=re.fullmatch(r'<source-url>
   assert '/trek/'+i+'-'in x['url'] and urlsplit(u).hostname in {'admin.cheminsdesparcs.fr','adminrando.vanoise.com','randoadmin.parc-haut-jura.fr'}
   km,up,down=re.search(r'([0-9,]+)km Longueur \+(\d+)m Dénivelé positif -(\d+)m Dénivelé négatif',z).groups()
   name=z.split('GPX KML Télécharger ')[1].split(' Voir la carte')[0].strip()
   key={'g2':'CDP','g30':'RVM','g71':'HJR'}[k]+i
   if key in keys or u in links:continue
   out.append(dict(key=key,sport=z.split('Accueil > ')[1].split(' >')[0],url=u,title=name,page=x['url'],evidence=str(f.relative_to(T)),sha=x['sha'],km=float(km.replace(',','.')),up=int(up),down=int(down)))
 assert len({r['key']for r in out})==len(out)
 return out
if __name__=='__main__':
 a=candidates457()
 print([(x['key'],x['km'],x['up'],x['down'])for x in a],flush=True)
 if '--get'in sys.argv:
  dest=target385(457);assert not dest.exists()
  download(dest,{x['url']:x['key']+'.gpx'for x in a},4.0)
~~~~~

## 早期/采集接续-475/geometry474.py

同文位置 后期/geometry474.py

原文 SHA-256 8a50168aeb69c681698f29361b57116e721d3d65573b59a89d35ce55100dda01

~~~~~python
from space473 import *
from space198 import extra198
from plain224 import totals66
def main(pin):
 f=H/'空间登记473.json';assert sha(f)==pin
 doc=load(f);assert doc['space']==SPACE140 and doc['code']==sha(H/'space473.py')
 more,ps=extra198();assert len(more)==len(ps)==377
 spec,pts,skip=layout224()
 q=load(H/'新增核查473_472.json')
 assert q['rows']==doc['rows'] and sha(H/'新增核查473_472.json')==doc['inputs']['新增核查473_472.json']
 places={k:profiles473(v)[0]for k,v in q['rows'].items()}
 raw={v['raw']for v in q['rows'].values()};assert not raw&{v['sha']for v in more}
 trees=[cKDTree(np.vstack([cart(v)for v in group]))for group in [pts,ps]]
 xyz={k:cart(v)for k,v in places.items()};rows=[];ground={};screen=[]
 for k,r in q['rows'].items():
  p=places[k];km=r['km'];nn=xyz[k];edge=.5*(nn[:-1]+nn[1:])
  gap=np.full(len(edge),np.inf)
  for title,t in zip(['140','140+106','140+106+peers'],trees+[cKDTree(np.vstack([v for key,v in xyz.items()if key!=k]))]):
   gap=np.minimum(gap,t.query(edge)[0]);shares=np.bincount(np.searchsorted([30.,100.],gap),minlength=3)/len(gap)
   assert abs(shares.sum()-1)<1e-10
   rows.append(dict(key=k,comparison=title,km=km,within30=shares[0]*km,between=shares[1]*km,over100=shares[2]*km,share=shares[2],median_gap=np.median(gap),folds=len(doc['eligibility'][k]['conservative'])))
  z,tiles=ground68(p,'FR',r['surface']);assert np.isfinite(z).all()and set(tiles)<=set(r['surface'])
  y=lib.ref(z,80);back=lib.ref(z[::-1],80)
  a=totals66(y,km*1000);u=totals66(back,km*1000)
  assert max(max(abs(y-back[::-1])),max(abs(a-u[[1,0,2]])))<1e-6
  assert a[2]>=km*1000 and abs(a[0]-a[1]-y[-1]+y[0])<1.e-6
  item=dict(key=k,km=km,stations=len(y),up=a[0],down=a[1],km3=a[2]/1000)
  for lab in ('JAXA','NASA'):
   assets={u:v for u,v in r['dem'].items()if v['类别']==lab};rd=lib.Reader(assets,lab)
   xx=fetch224(p[::2],rd);assert xx is not None and np.array_equal(xx,fetch224(p[::-2],rd)[:,::-1])and not rd.gaps
   assert rd.used and all(sha(S.locate(name))==assets[name]['SHA256']for name in rd.used)
   item[lab]=len(rd.used)
  ground[k]=y;screen.append(item)
 assert len(ground)==9;files=['短线覆盖474.csv','短线参照474.csv','短线地面474.npz']
 save(files[0],rows);save(files[1],screen);f=H/files[2]
 if not f.exists():
  with f.open('xb')as dst:np.savez(dst,**ground)
 else:
  with np.load(f,allow_pickle=False)as a:assert set(a.files)==set(ground)and all(np.array_equal(a[k],v)for k,v in ground.items())
 n='短线供给474.json';write(n,dict(source=pin,code=sha(H/'geometry474.py'),design=sha(H/'设计474.md'),files={k:sha(H/k)for k in files},base=SPACE140,extra=sha(H/'短线监督106.json')))
 for step in ('140','140+106','140+106+peers'):
  print(step,[round(sum(r[k]for r in rows if r['comparison']==step),3)for k in ('km','within30','between','over100')])
 print(sha(H/n))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-475/izu475.py

同文位置 后期/izu475.py

原文 SHA-256 dd818bd7391917d76a7056b5392b36616ffc0bbe8ea0a2379c3cac0f3f198c2c

~~~~~python
"""Only the two course files linked independently on IZU Trail Journey's course page and downloads page."""
from us466 import target466
from jp437 import root421,find421,html
from fetch40 import *
from common87 import index87
G=target466(475)
def official():
 refs=[];evidence={}
 for n in [437,438,439]:
  r=load(H/f'供给查询{n}.json')['m'];u=find421(n)['m'];f=root421(n)/r['file']
  assert f.resolve()==f and sha(f)==r['sha']and r['url']==u
  tree=html.fromstring(f.read_text('utf8'));text=' '.join(' '.join(tree.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
  evidence[n]=r,text
  if n!=439:refs.append(sorted(set(x for x in tree.xpath('//a/@href')if '.gpx'in x.lower())))
 assert refs[0]==refs[1]and len(refs[0])==2
 assert 'IZU TRAIL Journey 2026'in evidence[439][1] and '2026年12月12日'in evidence[439][1]
 assert all(t in evidence[437][1]for t in ['69.1km／累積標高差 (＋)3,242m、(－)3,162m','28.9km／累積標高差 (＋)1,139m、(－)1,803m'])
 need={}
 for u in refs[0]:
  name,=re.fullmatch(r'<source-url>
  need[u]=name
 assert len(set(need.values()))==2
 return need,evidence
if __name__=='__main__':
 need,evidence=official();assert not G.exists();assert not need.keys()&{s.get('下载地址')for s in index87('路线来源',144)}
 print(list(need.values()),flush=True)
 if '--get'in sys.argv:download(G,need,5.)
~~~~~

## 早期/采集接续-475/japan436.py

同文位置 后期/japan436.py

原文 SHA-256 2b4190582c82b429e52dfff022f115a3e90a7fe45d2e7736e3653893cd9655ec

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
from ch421 import root421 as target397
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
 start397(436,dict(fj='https://www.fujimountainrace.jp/',alps='https://www.fields-co.jp/',kaga='https://www.trailrunning.jp/',p='https://www.powersports.co.jp/',trail='https://www.trail.co.jp/',tottori='https://www.daisenwonder.com/',shinshu='https://www.actrep-sports.com/',sapporo='https://www.sapporo-daisetsu.jp/',m='https://www.izutrailjourney.com/',fairy='https://www.fairytrail.com/',kyoto='https://www.kyoto-trail.net/',osaka='https://www.japantrail.jp/',ftr='https://www.fun-trails.com/',hakone='https://www.hakone-trail.com/',o='https://www.ommjapan.jp/',nagano='https://www.shinetsu-trail.com/',akita='https://www.michinokutrail.com/',ks='https://www.koumi100.com/'))
~~~~~

## 早期/采集接续-475/job472.py

同文位置 后期/job472.py

原文 SHA-256 780023e853d479dc023c99f5a8f599b758a12cac70d0b77fbc9bbf81bf0b1fe2

~~~~~python
"""Verify all original + evaluation stations with four IGN cells before preparing the public-route task."""
from survey472 import *
from common87 import S
LOCK472='f6ad5392f6fb9dd9fefc504a711074c99bb8561e8dc2298dbd7a5cd5cc44c02a'
def task():
 f=H/'法国核验472.json';assert sha(f)==LOCK472
 receipt=load(f);assert receipt['code']==sha(H/'survey472.py')
 assets=registry87(143);items=[];notes=[];seen=set();refs_total=set()
 for r in receipt['accepted']:
  a,t,h=doc214(r['source472']);v=t[r['id']]
  k=r['key'];path=file(G,k+'.gpx')
  assert path.resolve()==path and sha(path)==r['raw']and v['gpx']==r['link']
  sports={q['id']:q for q in load(T/a['folder']/'practice.json')['results']}
  tree=xml.parse(str(path),xml.XMLParser(no_network=True,resolve_entities=False))
  xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat'])) for z in tree.findall('.//{*}trkpt')])
  q,km=lib.points(path);assert abs(r['km']-km)<1e-8 and len(q)==r['samples']and len(xy)==r['points']
  refs=[];tiles={};missing=[]
  for tag in r['tiles']:
   u=url108(tag)
   why='法国 IGN Géoplateforme WMS，RGE ALTI 高分辨率。CRS:84，512×512，Float32 小端 BIL 原响应。首行北，格网 '+tag+'，1/10800 度，按原始点与约 10 米采样站检查四邻。批次为采集标识。'
   assert tag in receipt['prior']
   z=assets['FR',tag];src=S.locate(z['路径']);assert sha(src)==receipt['prior'][tag]==z['SHA256']and z['来源']==u
   refs.append(dict(资源路径=z['路径'],关联依据=why))
   raw=src.read_bytes();validate108(raw)
   z=np.frombuffer(raw,'<f4').reshape(512,512).astype(float)
   bad=~(np.isfinite(z)&(z>-500)&(z<5000))
   z[bad]=np.nan;tiles[tag]=z
  if missing:
   print(k,'incomplete',missing);continue
  touched=set()
  def tile(i,j):
   tag=f'{i}_{j}';touched.add(tag);return tiles[tag]
  z=lib.raster(np.vstack((xy,q)),'FR',tile)
  assert set(r['tiles'])==touched
  if not ((np.isfinite(z))&(z>-500)&(z<5000)).all():
   print(k,'no data');continue
  refs_total|=touched
  def ev(k,s):
   meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
  s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=k,赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=path.name,SHA256=r['raw'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+k+' 目录长度 '+str(r['length'])+' 米，已查公开路线目录及运动类型，未列累计升降。',独立测绘=refs))
  notes.append(dict(key=k,km=km,raw=len(xy),samples=len(q),tiles=len(touched),hash=r['raw']))
 assert len(items)==len(receipt['accepted'])
 j=G/'job.json';assert j.resolve()==j
 data=dict(items=items)
 payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert digest==sys.argv[1]and not j.exists()
  with j.open('xb')as stream:stream.write(payload)
  assert sha(j)==digest and load(j)==data
  save('法国逐点472.csv',notes)
 print(len(notes),len(refs_total),sum(r['raw']for r in notes),sum(r['samples']for r in notes),digest,flush=True)
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-475/jp437.py

同文位置 后期/jp437.py

原文 SHA-256 db99740bfadcef957054bbbd207576f9e3027791776577855f0b443887f9c292

~~~~~python
from ch410 import *
opts421={437:{'m':'/コース','akita':'/map','shinshu':'/ikoma-fuyuyama/'},438:{'m':'/各種ダウンロード','shinshu':'/rokko-trailrun/'},439:{'m':'/大会概要','shinshu':'/kakamigahara-trailrun/'},440:{'shinshu':'/kyoto-higasiyama-trailrun/'}}
def root421(n):
 assert 421<=n<=450
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def find421(n):
 links={}
 for key,fragment in opts421[n].items():
  a=load(H/'供给查询436.json')[key];f=root421(436)/a['file'];assert f.resolve()==f and sha(f)==a['sha']
  u=urljoin(a['url'],fragment);g=html.fromstring(f.read_text('utf8'))
  assert u in {urljoin(a['url'],v)for v in g.xpath('//a/@href')}
  links[key]=u
 return links
if __name__=='__main__':
 web.input125=root421
 for n in opts421:
  assert not root421(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,find421(n))
  if n<440:time.sleep(5)
~~~~~

## 早期/采集接续-475/mct442.py

同文位置 后期/mct442.py

原文 SHA-256 e3259278f84bcb30286004ce52b3977a57c284e0141fa5ed5f0340ed9d8d4df3

~~~~~python
from jp437 import *
from urllib.parse import urlsplit
def linked():
 a=load(H/'供给查询437.json')['akita'];f=root421(437)/a['file'];assert sha(f)==a['sha']
 doc=html.fromstring(f.read_text('utf8'))
 for u in ['https://mct-a.org/en/hike/route/','https://mct-a.org/en/hike/route/web/']:
  assert u in doc.xpath('//a/@href')
  yield u
if __name__=='__main__':
 web.input125=root421
 for n,u in enumerate(linked(),442):
  assert not root421(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,{'mct':u})
  if n==442:time.sleep(5)
~~~~~

## 早期/采集接续-475/more472.py

同文位置 后期/more472.py

原文 SHA-256 fe7c2ae6836eeb14b2ad58b11cb68c8e7b61e73f74d5409a043107e262a6144c

~~~~~python
"""Short / fringe trails chosen by coverage alone. Reuse indexed French source catalogs."""
from batch214 import *
from us466 import target466 as target397
from input224 import layout224
from windows68 import cart,code68,cKDTree
from common87 import index87,registry87
def select():
 src=index87('路线来源',143)
 keys={r['来源编号']for r in src};urls={r.get('下载地址')for r in src}
 for f in H.glob('候选*.json'):
  data=load(f)
  if isinstance(data,dict):
   for r in data.get('routes',[]):
    if isinstance(r,dict):keys.add(r.get('key'));urls.add(r.get('link'))
 pool=[]
 for n in [28,44,102,75,76,38,36]:
  a,t,h=doc214(n)
  for r in load(H/f'起点筛查133_{n}.json'):
   if r['key']in keys or r['link']in urls or not (r['length']<10000 or r['length']<=23000 and r['distance']>5050):continue
   z=t[r['id']];u=r['link']
   assert r['key']==PREFIX[n]+str(z['id'])and r['sport']==z['practice']and str(r['sport'])in a['sports']and z['name']['fr'].strip()==r['title']
   assert z['gpx']==u and z['departure_geom']==r['point']and z['length_2d']==r['length']and not exclusion68(np.asarray([r['point']])).any()
   assert re.fullmatch('https://'+re.escape(h)+'/api/(fr|en)/treks/'+str(r['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
   pool.append(dict(r,source472=n))
 spec,pts,skip=layout224();rows=spec['rows']
 xs=[cart(p)for p in pts];X=np.vstack(xs);idx=np.repeat(np.arange(len(pts)),[len(z)for z in xs])
 tree=cKDTree(X);cells=defaultdict(set);grid=defaultdict(set)
 for i,p in enumerate(pts):
  for h in lib.cells16(p):cells[h].add(i)
  for h in code68(xs[i]):grid[h].add(i)
 groups=[{rows[i]['group']for i in q['test']}for q in spec['splits'][:10]]
 for r in pool:
  p=np.array([r['point']]);a=cart(p);near=set(idx[tree.query_ball_point(a[0],5100.)])
  for h in lib.cells16(p):near|=cells[h]
  for h in code68(a):near|=grid[h]
  gr={rows[i]['group']for i in near}
  r['eligible']=sum(not (g&gr)for g in groups)
  r['nearest']=float(tree.query(a)[0][0])
 print('catalog',Counter((r['source472'],r['eligible']>0)for r in pool),flush=True)
 out=[]
 for r in sorted(pool,key=lambda t:(-t['eligible'],t['length']>=10000,-t['nearest'],t['key'])):
  if r['eligible']==0 or any(np.linalg.norm((np.array(v['point'])-r['point'])*[79,111])<4 for v in out):continue
  out.append(r)
  if len(out)==20:break
 return out
def main():
 a=select();f=H/'新区域边缘472.json'
 print([(x['key'],round(x['length']),x['eligible'])for x in a],flush=True)
 if '--check'in sys.argv:return
 rec=dict(script=sha(H/'more472.py'),routes=a)
 if not f.exists():write(f.name,rec)
 assert load(f)==rec;print(sha(f),flush=True)
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(f)
  g=target397(472);assert not g.exists()
  download(g,{r['link']:r['key']+'.gpx'for r in a},4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-475/receipt473.py

同文位置 后期/receipt473.py

原文 SHA-256 afc3cf112036b5755008fc8603fe05e6e80a5a87ce845f9121430d44ba9e6046

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from us466 import target466 as target397
def source473(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={472:9}[number]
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
  for k in ['来源类型','国家或地区','赛事或发布机构','组别或线路','运动类型','年份']:assert str(q[k])==str(r[k]),(k,r[k],q[k])
  raw=etree.parse(str(path),etree.XMLParser(no_network=True,resolve_entities=False));original=np.array([(float(x.attrib['lon']),float(x.attrib['lat']))for x in raw.findall('.//{*}trkpt')])
  p,km=lib.points(path);assert not exclusion68(np.vstack([original,p])).any()
  dem={};sur={}
  for b in table:
   if b['版本ID']!=sid:continue
   name=b['资源路径'];a=assets[name];file0=S.locate(name)
   assert key==b['路线摘要']and sha(file0)==a['SHA256']==b['资源摘要']
   if a['类别']in ('NASA','JAXA'):dem[name]=a
   if a['类别']=='独立测绘':
    assert a['产品']==('RGE-ALTI'if number==472 else 'swissALTI3D')
    label=asset68(a)if number==472 else Path(name).name.split('_')[2]
    assert label not in sur
    sur[label]=a
  need={z['SHA256'] if 'SHA256'in z else assets[z['资源路径']]['SHA256']for z in q['独立测绘']}
  assert need=={v['SHA256'] for v in sur.values()}and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
  k=q['来源编号'];group=k
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt473.py'))
 dest=H/f'新增核查473_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source473(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-475/space473.py

同文位置 后期/space473.py

原文 SHA-256 010aece20a76fcef62953541baa7a34fa9f2316e25c1990db33f302d8688810f

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt473 import *
from windows68 import cart,code68,cKDTree
def profiles473(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(472,left)]:
  f=H/f'新增核查473_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt473.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==9
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles473(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or old[i]['key'].lower()==k.lower()}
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
  ids=[];known=[];compatible=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if not blocked[label]&{old[i]['group']for i in tr}:known.append(j)
   if blocked[label]&{old[i]['group']for i in z['test']}:continue
   ids.append(j)
   if len(blocked[label])<=1:compatible.append(j)
  allowed[label]=dict(eligible=ids,conservative=compatible,unseen=known,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计473.md'),code=sha(H/'space473.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记473.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-475/survey472.py

同文位置 后期/survey472.py

原文 SHA-256 b5989236a3db7b37d16b06a164c521d3a59fd1f86ea5ce47e65d75045832cb22

~~~~~python
"""Read only candidate geometries. Public index files are the sole origin of the routes."""
from more472 import *
import rasters214 as engine
from rasters214 import validate108,url108
from lxml import etree as xml
KEY472='519fd44c7c21429874f31f7114731c4953cde9936d74464ce1c1960a95f3df1d'
G=target397(472)
def plan472():
 f=H/'新区域边缘472.json';assert sha(f)==KEY472 and sha(H/'more472.py')==load(f)['script']
 pool=registry87(143);seen={r['SHA256']for r in index87('路线分类',143)}
 ok=[];bad=[];alltiles=set()
 for r in load(f)['routes']:
  k=r['key'];a,t,h=doc214(r['source472']);v=t[r['id']]
  f0=file(G,k+'.gpx')
  if not f0.is_file()or sha(f0)in seen:bad.append([k,'absent/duplicate']);continue
  assert not b'<!DOCTYPE'in f0.read_bytes().upper() and v['gpx']==r['link']and v['name']['fr'].strip()==r['title']
  tree=xml.parse(str(f0),xml.XMLParser(no_network=True,resolve_entities=False))
  name=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not name or name not in {s.strip()for s in v['name'].values()if s} or {x.tag.split('}')[-1]for x in tree.iter() if isinstance(x.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'name/type']);continue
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
   path=lib.lib.locate(v['路径']);assert sha(path)==v['SHA256'];validate108(path.read_bytes());reused[key]=v['SHA256'];continue
  dest=file(G,'rgealti_512_'+key+'.bin')
  if dest.exists():validate108(dest.read_bytes());continue
  prior=[x for x in T.glob('terrain-*/'+dest.name)if x.parent!=G];assert not prior,(key,len(prior))
  todo.append((key,472,url,dest))
 print('original',len(ok),'excluded',bad,'short',sum(x['km']<10 for x in ok),'registered',len(reused),'tiles',len(alltiles),'missing',len(todo),flush=True)
 assert ok and len(ok)<=9
 rec=dict(accepted=ok,excluded=bad,prior=reused,source=KEY472,code=sha(H/'survey472.py'),engine=sha(H/'rasters214.py'))
 dst=H/'法国核验472.json'
 if '--plan'in sys.argv and not dst.exists():write(dst.name,rec)
 if dst.exists():assert load(dst)==rec;print(sha(dst),flush=True)
 return todo
if __name__=='__main__':
 todo=plan472()
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(H/'法国核验472.json')
  engine.plan108=lambda nums:todo
  engine.run108([472],'472a')
~~~~~

## 早期/采集接续-475/us444.py

同文位置 后期/us444.py

原文 SHA-256 6000554e0975c5584be615309d8713be492e79ff796d8492f4de3d33fe3e12f6

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
from ch421 import root421 as target397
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
 start397(444,dict(inside='https://insidetrail.com/',nw='https://nwtrailruns.com/',ever='https://www.evergreentrailruns.com/',rain='https://www.rainshadowrunning.com/',coastal='https://www.coastaltrailruns.com/',desert='https://www.aravaiparunning.com/',day='https://www.daybreakracing.com/',go='https://gobeyondracing.com/',brazil='https://brazenracing.com/',big='https://www.bigfoottrailrun.com/',saw='https://www.sawtoothrelay.com/',oak='https://www.baytrailrunners.com/',btr='https://www.badgertrailraces.com/',w='https://www.wser.org/',ct='https://www.connecticutforest.org/',tr='https://www.trailracers.com/',rapid='https://www.runpacers.com/',e='https://www.endurancechallenge.com/'))
~~~~~

## 早期/采集接续-475/us458.py

同文位置 后期/us458.py

原文 SHA-256 e5336be56ab34542d534dca8851f0acd0fcc2bca44f513ac69a2b926e98de77a

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
from fr447 import target385 as target397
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
 start397(458,{"h0":"https://www.pa-trailheads.com/","h1":"https://www.patraildogs.com/","h2":"https://www.pinecreekchallenge.com/","h3":"https://www.greenmonster-trailchallenge.com/","h4":"https://www.runwildwashington.com/","h5":"https://www.trailrunningfestival.com/","h6":"https://www.trailsisters.net/","h7":"https://www.foothillstrail.org/","h8":"https://www.patc.net/","h9":"https://superiorhiking.org/","h10":"https://www.fingerlakestrail.org/","h11":"https://www.greenmountainclub.org/","h12":"https://www.trailheads.org/","h13":"https://www.northcountrytrail.org/","h14":"https://www.iceagetrail.org/"})
~~~~~

## 早期/采集接续-475/us459.py

同文位置 后期/us459.py

原文 SHA-256 e9383b197dfbbd275e9dbd080dde7c89fbb2a10fc9c18644885ba1109ec8ee4b

~~~~~python
from fr447 import *
from lxml import html
from urllib.parse import urljoin
import time
def main():
 pages=load(H/'供给查询458.json');web.input125=target385
 pa=['/fire-on-the-rocks-10k','/sproul10k','/little-pine-5','/hyner','/hyner-half','/slaterun25k','/the-view-25k']
 mn=['guidebooks-and-maps','day-hiking','trail-sections']
 for i,path in enumerate(pa):
  n=459+i;todo={}
  for k,u in [('h1',path)]+([('h9','https://superiorhiking.org/'+mn[i]+'/')] if i<len(mn)else []):
   q=pages[k];f=target385(458)/q['file'];assert f.resolve()==f and web.sha(f)==q['sha']
   assert u in html.fromstring(f.read_text('utf8')).xpath('//a/@href')
   todo[k]=urljoin(q['url'],u)
  assert not target385(n).exists()and not (H/f'供给查询{n}.json').exists()
  print(n,len(todo),flush=True)
  if '--get'in sys.argv:web.browse134(n,todo);time.sleep(4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-475/us466.py

同文位置 后期/us466.py

原文 SHA-256 76f2b7150cb01257ddf543f1d5c372ac522b7be3699e6342f39c52dfc111866e

~~~~~python
from fr447 import *
from lxml import html
from urllib.parse import urljoin
import time
def target466(n):
 assert 466<=n<=486
 dst=T/f'terrain-20261227-{n}';assert dst.resolve()==dst and not dst.is_junction()and dst.parent==T
 return dst
def main():
 web.input125=target466
 for n,(previous,path) in enumerate([(460,'/sproul-maps'),(462,'/hyner-25k-maps-2022'),(462,'/hyner-50k-maps-2022'),(463,'/hyner-half-map'),(464,'/slate-run-25k-maps'),(465,'/the-view-map')],466):
  q=load(H/f'供给查询{previous}.json')['h1'];f=target385(previous)/q['file']
  assert f.resolve()==f and web.sha(f)==q['sha'] and path in html.fromstring(f.read_text('utf8')).xpath('//a/@href')
  u=urljoin(q['url'],path)
  assert u=='https://www.patraildogs.com'+path and not target466(n).exists()and not (H/f'供给查询{n}.json').exists()
  if '--get'in sys.argv:web.browse134(n,{'pm':u});time.sleep(4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-475/wales445.py

同文位置 后期/wales445.py

原文 SHA-256 5b8438c456251aa83324634ca96a98b6e716f2b881ed18d4fbc1f5adb14fcf2f

~~~~~python
from ch421 import *
def check445():
 root=load(H/'供给查询176.json')['dmap']
 src=T/'terrain-20261226-176/dmap.html';assert src.resolve()==src and sha(src)==root['sha']
 assert '/search/'in html.fromstring(src.read_bytes()).xpath('//a/@href')
 docs={445:dict(w='<source-url>
 web.input125=root421
 for n,v in docs.items():
  assert not root421(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,v)
  if n==445:time.sleep(6)
if __name__=='__main__':check445()
~~~~~

## 早期/采集接续-498/audit498.py

同文位置 后期/audit498.py

原文 SHA-256 d91b32bc2cdc142ce9480bf7c52f001ef579f1a2a1acad19b89f3ca6aa01e3e4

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
def main(key):
 m=unpack('外部计量498.json',key);check('grade498b.py',m['code'])
 src=unpack('新线双源497.json',m['lock']);reg=unpack('新线登记497.json',src['reg'])
 loc=unpack('空间登记496.json',reg['space'])
 check('设计496.md',loc['design']);check('space496.py',loc['code'])
 assert len(loc['rows'])==1 and m['comparison']==1 and not m['formal']
 seen=set()
 for k,v in loc['inputs'].items():
  info=unpack(k,v);assert info['stage'] ==145;check('receipt496.py',info['code'])
  for lab,x in info['rows'].items():
   assert loc['rows'][lab]==x and x['raw']not in seen
   seen.add(x['raw'])
   assert len(x['surface'])>0 and {z['类别']for z in x['dem'].values()}=={'JAXA','NASA'}
 assert len(seen)==1
 entry=loc['eligibility']['STOCK'];folds=entry['eligible']
 assert len(set(folds))==len(folds) and set(folds)<=set(range(10)) and len(folds)>=3
 assert entry['gap']>0 and all(i>=0 for i in folds)
 count=1+18*len(folds)
 refs={(v['key'],v['scale']):v for v in read('外部测绘498.csv')};assert len(refs)==3
 obs=read('外部逐次498.csv');assert len(obs)==2*count
 err=0.;calls=0
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'新线剖面497.npz'),allow_pickle=False)as a:
   assert len(a.files)==count
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    assert q['family']=='STOCK'
    if tag!='S':
     arm,index,seed=tag.split('_');assert arm in ('C','T','R','L','F','A')and int(index)in folds and int(seed)in (4231,4321,4379)
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    if tag.startswith('C'):calls+=1
 for r in read('外部汇总498b.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']!='S':
   assert all(abs(float(r['med'+s])-np.median([float(t['pct'])for t in a if t['tag'].endswith(s)]))<1e-8 for s in ['4231','4321','4379'])
 for r in refs.values():
  assert abs(float(r['end'])-2139.1)<10 and abs(float(r['end'])-2190)>30 and int(r['endpoint_flag'])==1
  err=max(err,abs(float(r['end'])-float(r['begin'])-float(r['up'])+float(r['down'])))
 assert err<1.e-6 and calls==6*len(folds)
 print(498,len(obs),calls,err)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-498/checkpoint498.py

同文位置 后期/checkpoint498.py

原文 SHA-256 16f9acac6664b85269c77724a9c96b493269be0512435d9197c8191100ca92f2

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-475'
dest=d/'采集接续-498'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单475.json'
 assert h(prior)=='ba85a1d731519938a21a584dfa34b6080cd28b9037ac57f8e26b250ccc2a0da1'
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
 for k in ['采集接续498.md','checkpoint498.py']:add(k)
 for k in """us476.py us477.py sw487.py sw488.py sh491.py sh492.py sh493.py sh494.py sh495.py 设计496.md receipt496.py space496.py forward497.py grade498b.py audit498.py 新线登记497.json""".split():add(k)
 for n in [*range(476,482),*range(487,491)]:add(f'供给查询{n}.json')
 for key,pin in [('赛道缺口492.json','72b5e60cce0404e36a73f1b85158cee83075c0adfc5f780e13158e0c4061fa01'),('瑞士产品493.json','073023ef6d803c1670617866d76d1268a62538c65482c0df70f68f1e9d42e4ef'),('瑞士补采494.json','8aabc2e36ff10e91921ee2c742f6e6967a965c363eb4499feec54d1779948ed1'),('新增核查496_491.json','17bcecee3d59507286bbc133beeaa24ac982149e7502ee9462629dede3d92e2d'),('空间登记496.json','79d612cba2d2ecfb53a87cd61f4184276693d56f33192de0ef350ccaa6f53e62'),('新线双源497.json','a1e646dd1fc8b816c757815f984a9cb6bbb0e76741ffc378ed5fce1c91db523d'),('外部计量498.json','451f3714e65cae4960435e140e2ab3f06f40f52588925d3190e179f889ed1c6e')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 for k,v in read(p/'新线登记497.json')['code'].items():add(k,v)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续498.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=145,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单498.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单498.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-498/forward497.py

同文位置 后期/forward497.py

原文 SHA-256 8c9d6ff63ac615f8b88245688f3f7b69236969b9171aaebabaf9b1156de4ebc6

~~~~~python
"""Freeze new public validation profiles with separate DEMs and the exact same eligible folds."""
from space496 import *
from forward295 import prep295
from forward302 import prep302
from forward287 import curve287,prep287
from forward225 import prep225,predict224
from forward229 import prep229
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
L497='44bd2f138c5c88b595134a796e2847791968fcf0d228fb538e6633d2472f880f'
R497='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
def main(h):
 f=H/'空间登记496.json';assert sha(f)==h
 a=load(f);assert a['design']==sha(H/'设计496.md') and a['code']==sha(H/'space496.py')
 t,s=prep225(T274);l,b=prep229(L497);r,c=prep275(R497);assert s==b==c and a['space']==SPACE140
 pin='e2d552e8090d1de8df983c097ea60614c28fbd274f6086841994483835a6f38c'
 prep287(pin)
 f294='9f6492c7eb57837d1fef556fe200b6da576d367e5c74f0851b6b866e2a59ce62';f301='83d66726756d72ff31e7b00516ec4fdd2accf48afe0eb614a45a0ad2ba26d654'
 ff,sf=prep295(f294);sa,ss=prep302(f301);assert s==sf==ss
 reg=dict(risk=f294,sam=f301,combo=pin,space=h,weights=[T274,L497,R497],code={k:sha(H/k)for k in ['forward497.py','forward295.py','forward302.py','forward287.py','组合登记287.json','forward225.py','forward229.py','forward275.py','engine63.py','input224.py','receipt496.py']})
 f=H/'新线登记497.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in a['rows'].items():
   pt,km,sg=profiles496(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   folds=a['eligibility'][v['family']]['eligible']
   def infer(x,h):
    y=prior224(h[0],'T');seen={'S':y}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for tag,line in [('F',E.correction63(x,h,first,km,ff[j][f'294Fs{seed}'])),('A',E.correction63(x,h,first,km,sa[j][f'301As{seed}'])),('C',curve287(x,h,first,km,l[j][f'228Ls{seed}'])),('T',first),('L',E.correction63(x,h,y,km,l[j][f'228Ls{seed}'])),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}']))]:
       seen[f'{tag}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'新线剖面497.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'新线冻结497.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'新线双源497.json';write(f2.name,dict(reg=sha(f),files=allfiles))
 print(sha(f2))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-498/grade498b.py

同文位置 后期/grade498b.py

原文 SHA-256 c59548ecd6db0617d32693ab366dfc82bc85ddb0280ed56b2aabf8285b47987f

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
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4321='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3','vs_plus','vs_minus','vs_pub2','vs_pub3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m!='S':
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    print(lab,m,len(vals),np.round([a['pct'],a['up'],a['down'],a['km2'],a['km3']],3),flush=True)
    summ.append(a)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ)]:
  k='外部汇总498b.csv'if name=='汇总'else '外部'+name+'498.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'外部计量498.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade498b.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='C'for r in summ),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-498/receipt496.py

同文位置 后期/receipt496.py

原文 SHA-256 14585ab16727846e1b101b58404b164e13e08889c1853db2f4accb1ee8758c1b

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from sw487 import target397
def source496(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={491:1}[number]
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
  for k in ['来源类型','国家或地区','赛事或发布机构','组别或线路','运动类型','年份']:assert str(q[k])==str(r[k]),(k,r[k],q[k])
  raw=etree.parse(str(path),etree.XMLParser(no_network=True,resolve_entities=False));original=np.array([(float(x.attrib['lon']),float(x.attrib['lat']))for x in raw.findall('.//{*}trkpt')])
  p,km=lib.points(path);assert not exclusion68(np.vstack([original,p])).any()
  dem={};sur={}
  for b in table:
   if b['版本ID']!=sid:continue
   name=b['资源路径'];a=assets[name];file0=S.locate(name)
   assert key==b['路线摘要']and sha(file0)==a['SHA256']==b['资源摘要']
   if a['类别']in ('NASA','JAXA'):dem[name]=a
   if a['类别']=='独立测绘':
    assert a['产品']==('RGE-ALTI'if number==398 else 'swissALTI3D')
    label=asset68(a)if number==398 else Path(name).name.split('_')[2]
    assert label not in sur
    sur[label]=a
  need={z['SHA256'] if 'SHA256'in z else assets[z['资源路径']]['SHA256']for z in q['独立测绘']}
  assert need=={v['SHA256'] for v in sur.values()}and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
  k=q['来源编号'];group='STOCK'
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt496.py'))
 dest=H/f'新增核查496_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source496(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-498/sh491.py

同文位置 后期/sh491.py

原文 SHA-256 05c3ab28141b549cebce3f96026e406853df1256e8ecd11ae66aa6b65d6e8ed7

~~~~~python
from sw488 import *
from fetch40 import *
from common87 import index87
G=target397(491)
def evidence491():
 evidence=[]
 for n in (488,489):
  v=load(H/f'供给查询{n}.json')['stock'];f=target397(n)/v['file'];assert f.resolve()==f and sha(f)==v['sha']
  t=html.fromstring(f.read_text('utf8'));s=' '.join(' '.join(t.xpath('//body//text()[not(ancestor::style or ancestor::script)]')).split())
  if n==488:
   href,=set(z for z in t.xpath('//a/@href')if '.gpx'in z.lower())
   url=urljoin(v['url'],href);assert url=='https://www.stockhorn-halbmarathon.ch/dokumente/Stockhorn-Halbmarathon.gpx'
   assert '21,1 Kilometer'in s and 'GPX für Sportuhren'in s
  else:assert all(x in s for x in ['24. Juli 2027','21,1 Kilometer','Höhenunterschied: 1353 m (+ 1724 m / - 371 m)','837 m.ü.M.','2190 m.ü.M.'])
  evidence.append((v,s))
 return url,evidence
if __name__=='__main__':
 u,ev=evidence491();assert not G.exists()and u not in {v['下载地址']for v in index87('路线来源',144)if '下载地址'in v}
 if '--get'in sys.argv:download(G,{u:'Stockhorn-Halbmarathon.gpx'},4.)
~~~~~

## 早期/采集接续-498/sh492.py

同文位置 后期/sh492.py

原文 SHA-256 49c93ca286c80238a6ea455bd98a1d1ac7290285dd4f1aa68878d4b5b3f4c39f

~~~~~python
"""Identify a minimal set of missing public Swiss grid cells. No external access."""
from ch358 import *
from sh491 import G,evidence491
from sce372 import original
ROOT=G
def cases():
 hashes={q['SHA256']for q in index87('路线分类',144)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in index87('资源',144)if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 u,ev=evidence491()
 for n in [488]:
  name='Stockhorn-Halbmarathon.gpx';k='STOCK21';labels=['Stockhorn-Halbmarathon']
  f=ROOT/name;assert f.resolve()==f and sha(f)not in hashes and sha(f)=='272ab57004cf61631594d6120749d954d5346e669306dcf96e69beb4b95e116f'
  raw,title=original(f);x=ev[0][0];r=dict(url=u,page=x['url'],page_sha=x['sha'],key=k,name=name,n=n)
  xy,=lib.single.segments(f);dm=lib.single.dist(xy)
  p,km=lib.points(f);assert 2<km<45 and np.max(np.diff(dm))<200
  t=np.linspace(0,dm[-1],math.ceil(dm[-1]/10)+1);dense=np.column_stack([np.interp(t,dm,q)for q in xy.T]);pts=np.vstack([xy,p,dense,raw])
  assert not exclusion68(pts).any()
  x,y=tr.transform(*pts.T,errcheck=True)
  keys=sorted({f'{a}-{b}'for di in [0,1]for dj in [0,1]for a,b in zip((np.floor(x/2-.5).astype(int)+di)//500,(np.floor(y/2-.5).astype(int)+dj)//500)})
  assert all(2480<int(v.split('-')[0])<2850 and 1070<int(v.split('-')[1])<1305 for v in keys)
  yield dict(k=k,km=km,sha=sha(f),points=len(raw),details=r,dense=len(dense),stepmax=float(max(np.diff(dm))),tiles=keys,missing=sorted(set(keys)-set(stock)),stage=144,title=title,headings=labels),pts,f,r
def main():
 a=[q for q,*_ in cases()];print([(v['k'],round(v['km'],3),len(v['missing']),v['headings'])for v in a])
 f='赛道缺口492.json';doc=dict(proof=sha(H/'sh491.py'),code=sha(H/'sh492.py'),items=a)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-498/sh493.py

同文位置 后期/sh493.py

原文 SHA-256 b92afba22c54feb5441ae82458b70fdd6b3dfddd4aac32b38c1b08511652da96

~~~~~python
"""Missing Swiss grid cells along the public Stockhorn course. ©swisstopo."""
from sh492 import *
def query():
 fixed356()
 a=H/'赛道缺口492.json';assert sha(a)=='72b5e60cce0404e36a73f1b85158cee83075c0adfc5f780e13158e0c4061fa01'and sha(H/'sh492.py')==load(a)['code']
 r=dict(missing=sorted(set().union(*(set(x['missing'])for x in load(a)['items']))))
 assert len(r['missing'])==17
 tiles0={};refs={};c,bot=web356(API)
 for j in range(2):
  relevant=[k for k in r['missing']if (int(k.split('-')[1])-1167)//3==j]
  ij=np.array([[int(x)for x in k.split('-')]for k in relevant])
  xyz=pyproj.Transformer.from_crs(2056,4326,always_xy=True,allow_ballpark=False)
  x,y=xyz.transform(*(ij.T*1000+500),errcheck=True)
  bbox=','.join(str(v)for v in [np.floor(min(x)*1000)/1000,np.floor(min(y)*1000)/1000,np.ceil(max(x)*1000)/1000,np.ceil(max(y)*1000)/1000])
  uri=API+'/items?'+urlencode(dict(bbox=bbox,limit=100),safe=',')
  dst=ROOT/f'grid-493-{j}.json'
  assert dst.resolve()==dst
  if not dst.exists():
   status,data=get356(c,uri,4500000,bot)
   assert status==200 and json.loads(data)['type']=='FeatureCollection'
   with dst.open('xb')as g:g.write(data)
  d=load(dst);assert not any(v['rel']=='next'for v in d['links'])
  refs[dst.name]=dict(url=uri,sha=sha(dst))
  for v in d['features']:
   if v['id'].split('_')[-1]in relevant:tiles0[v['id']]=v
 tiles=defaultdict(list)
 for row in tiles0.values():
  assert row['collection']=='ch.swisstopo.swissalti3d'
  for k,item in row['assets'].items():
   if not k.endswith('_2_2056_5728.tif'):continue
   a,year,num,*_=k.split('_')
   if num not in r['missing']:continue
   assert a=='swissalti3d'and year.isdigit()and 2019<=int(year)<=2026 and row['id']==k[:-len('_2_2056_5728.tif')]
   href=item['href'];assert href=='https://data.geo.admin.ch/ch.swisstopo.swissalti3d/'+row['id']+'/'+k
   tiles[num].append(dict(year=int(year),name=k,url=href,meta=item))
 print(len(tiles),sorted(set(v['year']for a in tiles.values()for v in a)),flush=True)
 assert set(tiles)==set(r['missing'])
 picked={k:max(a,key=lambda t:t['year'])for k,a in tiles.items()}
 f='瑞士产品493.json';doc=dict(catalogs=refs,prior=sha(H/'赛道缺口492.json'),script=sha(H/'sh493.py'),items=picked)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':query()
~~~~~

## 早期/采集接续-498/sh494.py

同文位置 后期/sh494.py

原文 SHA-256 fa0b96b6217573a081d6508cdf850ba6dfbd1686cb8b21ac29fc510d6afc4e4b

~~~~~python
"""Download 17 official swisstopo rasters and validate each before saving any original."""
from sh493 import *
PLAN404='073023ef6d803c1670617866d76d1268a62538c65482c0df70f68f1e9d42e4ef'
def verify404(data,item,k):
 meta=item['meta'];a,b=map(int,k.split('-'))
 assert meta['proj:epsg']==2056 and meta['eo:gsd']==2. and item['year'] ==2025
 digest=hashlib.sha256(data).hexdigest()
 assert '1220'+digest==meta['checksum:multihash'].lower()
 with Image.open(BytesIO(data))as im:
  assert im.mode=='F' and im.size==(500,500)and im.tag_v2[33550][:2]==(2.,2.)and 2056 in im.tag_v2[34735]and im.tag_v2[33922][3:5]==(1000*a,1000*(b+1))
  z=np.asarray(im);assert np.any(np.isfinite(z)&(z>0)&(z<5000))
 return digest
def main():
 fixed356()
 assert sha(H/'瑞士产品493.json')==PLAN404
 q=load(H/'瑞士产品493.json');assert all(sha(ROOT/k)==v['sha']for k,v in q['catalogs'].items()) and len(q['items'])==17
 c,bot=web356(API);rows={}
 for k,item in sorted(q['items'].items()):
  dst=ROOT/item['name'];assert dst.resolve()==dst and dst.parent==ROOT
  if dst.exists():data=dst.read_bytes()
  else:
   status,data=get356(c,item['url'],4000000,bot);assert status==200
  digest=verify404(data,item,k)
  if not dst.exists():
   with dst.open('xb')as out:out.write(data)
  assert sha(dst)==digest
  rows[k]=dict(year=item["year"],name=dst.name,sha=digest,bytes=len(data),url=item['url'])
 f='瑞士补采494.json';doc=dict(plan=PLAN404,script=sha(H/'sh494.py'),items=rows,attribution='©swisstopo',terms=INFO)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-498/sh495.py

同文位置 后期/sh495.py

原文 SHA-256 620d546df72888e384db23723b8afe495cef75934947378baa493ea25e55f8ac

~~~~~python
"""Verify original vertices and ten metre stations, prepare RouteKit input for issuer GPX."""
from sh494 import *
from lxml import etree
RECEIPT=sha(H/'瑞士补采494.json')
def gather406(points,keys):
 assert sha(H/'瑞士补采494.json')==RECEIPT
 prev=load(H/'瑞士补采494.json')
 assert prev['plan']==PLAN404 and prev['script']==sha(H/'sh494.py')
 tiles={}
 for key,item in prev['items'].items():
  if key not in keys:continue
  x,y=map(int,key.split('-'));f=ROOT/item['name'];assert f.resolve()==f and sha(f)==item['sha']
  with Image.open(f)as im:tiles[x,y]=np.asarray(im)
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 x,y=tr.transform(*points.T,errcheck=True);px=x/2-.5;py=y/2-.5
 a=np.floor(px).astype(int);b=np.floor(py).astype(int);xw=px-a;yw=py-b
 out=np.zeros(len(a));used=set()
 for dx,wx in ((0,1-xw),(1,xw)):
  for dy,wy in ((0,1-yw),(1,yw)):
   i=a+dx;j=b+dy
   vals=np.full(len(a),np.nan)
   for k,v in tiles.items():
    take=(i//500==k[0])&(j//500==k[1])
    if not take.any():continue
    used.add(k)
    vals[take]=v[499-(j[take]%500),i[take]%500]
   assert np.all(np.isfinite(vals)&(vals>0)&(vals<5000))
   out+=wx*wy*vals
 assert used==set(tiles)
 return out,tr.get_last_used_operation().accuracy
def original(f):
 doc=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 return np.array([(float(x.get("lon")),float(x.get("lat")))for x in doc.findall('.//{*}trkpt')]),doc.findtext('.//{*}name')
def prep():
  v,pts,f,src=next(cases())
  url,ev=evidence491();assert url==src['url'];xy,name=original(f)
  tr=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
  assert name==v['title']=='Stockhorn-Halbmarathon' and len(tr.findall('.//{*}trkseg'))==1
  assert {e.text for e in tr.findall('.//{*}trkpt/{*}time')}=={'1970-01-01T01:00:00+01:00'}
  assert tr.findtext('.//{*}metadata/{*}time')=='2024-07-19T09:50:06+02:00'
  assert v in load(H/'赛道缺口492.json')['items']and sha(H/'赛道缺口492.json')==load(H/'瑞士产品493.json')['prior']
  assert abs(v['km']/21.1-1)<.01
  assert len(xy)==2130 and np.max(np.diff(lib.single.dist(xy)))<200 and not exclusion68(xy).any()
  quote='21,1 Kilometer pures Laufvergnügen! Streckenplan GPX für Sportuhren oder ähnliches'
  rule='Strecke: 21,1 Kilometer Höhenunterschied: 1353 m (+ 1724 m / - 371 m)'
  date='Samstag, 24. Juli 2027 Start: 09:45 Uhr Bahnhofplatz, Oberwil im Simmental BE, 837 m.ü.M. Ziel: Stockhorn, Erlenbach im Simmental BE, 2190 m.ü.M.'
  assert quote in ev[0][1]and rule in ev[1][1]and date in ev[1][1]
  elev,acc=gather406(pts,v['tiles']);assert 0<acc<=2
  print(v['k'],len(xy),v['dense'],len(v['tiles']),acc,flush=True)
  refs=[]
  for key in v['tiles']:
   z=load(H/'瑞士补采494.json')['items'][key];year=z['year']
   desc=f"©swisstopo，swissALTI3D 2 m，LV95 / LN02，{year} 图幅 {key}，官方摘要一致。原始 GPX {len(xy)} 点及 {v['dense']} 个十米内加密站四邻有效。投影操作名义精度 {acc} 米。历史裸地可能与比赛道路不同。"
   refs.append(dict(文件=z['name'],来源=z['url'],SHA256=z['sha'],发布机构='swisstopo',产品='swissALTI3D',地区='瑞士',批次=f'{year}-2m-2056',关联依据=desc))
  def evidence(j,text):
   a=ev[j][0]
   return dict(来源=a['url'],页面摘要=a['sha'],摘录=text)
  yield dict(来源类型='赛事原版',来源编号='stockhorn-halbmarathon',年份='2027',年份依据='官网关联',年份说明='同组官网为 2027 年 7 月 24 日。GPX 路点均为 1970 占位时间，元数据时间 2024-07-19 不作比赛日期。仅标示当前官网关联，不保证当届最终执行路线。',赛事或发布机构='Stockhorn-Halbmarathon',组别或线路='Stockhorn-Halbmarathon',国家或地区='瑞士',运动类型='公路跑',运动依据='发布方组别 Halbmarathon，官网列出 21,1 Kilometer。按规范半程马拉松归公路跑，此为山地半马，分类不代表全程铺装。',文件=f.name,来源页=src['page'],下载地址=src['url'],已核对=True,SHA256=v['sha'],补充证据='半马官网 21.1 公里，升 1724 米，降 371 米，净高差 1353 米。公告终点 2190 米，官网链接 GPX 最后一点 2139.1 米。组别与日期关联，不推定当届终点实测。未把接力或短组另存。',证据=[evidence(0,quote),evidence(1,date),evidence(1,rule)],独立测绘=refs)
def main():
 assert RECEIPT==sys.argv[1] and sha(H/'sh493.py')==load(H/'瑞士产品493.json')['script']
 items=list(prep());assert len(items)==1
 body=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 digest=hashlib.sha256(body).hexdigest()
 if len(sys.argv)>2:
  assert sys.argv[2:]==[digest]
  job=ROOT/'job.json';assert job.resolve()==job and not (ROOT.parent.parent/'写入.lock').exists()
  if not job.exists():
   with job.open('xb')as dst:dst.write(body)
  assert sha(job)==digest
 print(digest)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-498/space496.py

同文位置 后期/space496.py

原文 SHA-256 a09e874cdf101d39f1b9ba9ae2d8b02ae1e37c859c8bf4eb8c5bff20b6ecadf7

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt496 import *
from windows68 import cart,code68,cKDTree
def profiles496(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(491,left)]:
  f=H/f'新增核查496_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt496.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==1
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles496(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 source={'STOCK':{'Stockhorn-Halbmarathon'}}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if old[i]['source']in source[k]or allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or any(u in old[i]['key'].lower()for u in ['stockhorn','stock-horn'])}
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
  ids=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if blocked[label]&{old[i]['group']for i in tr}:continue
   ids.append(j)
  allowed[label]=dict(eligible=ids,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计496.md'),code=sha(H/'space496.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记496.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-498/sw487.py

同文位置 后期/sw487.py

原文 SHA-256 32e00699a22ace050d3a7162dba21055ba7abc78764b7596b707683bfe6bf719

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
def target397(n):
 assert 487<=n<=512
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
 start397(487,{"r0":"https://www.swissalpine.com/","r1":"https://www.sertigclassic.ch/","r2":"https://www.engadinultraks.ch/","r3":"https://www.engadiner-sommerlauf.ch/","r4":"https://www.swissirontrail.ch/","r5":"https://www.swissalpine.ch/","r6":"https://www.aigle-leysin.ch/","r7":"https://www.ultratrail-monte-rosa.com/","r8":"https://www.sierre-zinal.com/","r9":"https://www.trailduvelan.ch/","r10":"https://www.trailrun.ch/","r11":"https://www.madrisa-trail.ch/","r12":"https://www.bern100.ch/","r13":"https://www.trailrunning-uri.ch/","r14":"https://www.gantrischtrail.ch/","r15":"https://www.mountainman.ch/","r16":"https://www.stockhorn-halbmarathon.ch/","r17":"https://www.brumtrail.ch/","r18":"https://www.trailduvignoble.ch/","r19":"https://www.tds.ch/"})
~~~~~

## 早期/采集接续-498/sw488.py

同文位置 后期/sw488.py

原文 SHA-256 1e4eb14a363709920de9b2520d2a9a4bee824c724bfc5467cbcf5e8a37a4027f

~~~~~python
from sw487 import *
from urllib.parse import urljoin
from lxml import html
import time
if __name__=='__main__':
 web.input125=target397
 q=load(H/'供给查询487.json')['r16'];f=target397(487)/q['file']
 assert f.resolve()==f and web.sha(f)==q['sha']
 for n,label in enumerate(['strecke','halbmarathon','stockhorn-rush'],488):
  link='/index.php/'+label
  assert link in html.fromstring(f.read_text('utf8')).xpath('//a/@href')
  u=urljoin(q['url'],link)
  assert u=='https://www.stockhorn-halbmarathon.ch'+link and not target397(n).exists()and not (H/f'供给查询{n}.json').exists()
  if '--get'in sys.argv:web.browse134(n,{'stock':u});time.sleep(5.)
~~~~~

## 早期/采集接续-498/us476.py

同文位置 后期/us476.py

原文 SHA-256 e40f19b10caf2cb6b5c9a6305bf3729c3022151829282d61c80635b9594c87af

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
from us466 import target466 as target397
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
 start397(476,{"e0":"https://mountainjunkies.net/","e1":"https://www.extremeultrarunning.com/","e2":"https://easternstates100.com/","e3":"https://www.oilcreek100.org/","e4":"https://www.wser.org/","e5":"https://www.blueridgemarathon.com/","e6":"https://yetitrailrunners.com/","e7":"https://www.runbumtours.com/","e8":"https://www.rockcreekrace.com/","e9":"https://www.holidaylake50k.com/","e10":"https://www.oldominionrun.org/","e11":"https://www.hardrock100.com/","e12":"https://www.leadvilleraceseries.com/","e13":"https://www.highlonesome100.com/","e14":"https://www.bighorntrailrun.com/","e15":"https://www.wasatch100.com/"})
~~~~~

## 早期/采集接续-498/us477.py

同文位置 后期/us477.py

原文 SHA-256 1921f64b8062f25115391e6f22e584f3279fd212e03b2efe10a6ce37f28c5b41

~~~~~python
from us466 import *
pages={'e0':['/frozen-toe-10k/','/forever-5-10-milers/','/montvale-5-10-mile-trail-races/','/mineshaft-10k/','/conquer-the-cove-25k-marathon/'],'e6':['/races/lost-lake-25k-washington/','/races/troublesome-hollow-50k-25k/','/races/dam-yeti-50-miler-55k/','/races/yeti-ultra-trail-washington/'],'e7':['/assault-on-yonah-mountain','/virginia-trail-running-festival','/skytosummit','/wildfloridatrailrun','/cloudlandcanyon'],'e3':['/home/course','/home/maps-directions'],'e11':['/hardrock-course.php'],'e13':['/course','/runners-guide']}
def select477(n):
 todo={};o=load(H/'供给查询476.json')
 for k,paths in pages.items():
  if n-477>=len(paths):continue
  info=o[k];f=target466(476)/info['file']
  assert f.resolve()==f and web.sha(f)==info['sha']
  u=urljoin(info['url'],paths[n-477])
  assert u in {urljoin(info['url'],s)for s in html.fromstring(f.read_text('utf8')).xpath('//a/@href')}
  todo[k]=u
 return todo
if __name__=='__main__':
 web.input125=target466
 for n in range(477,482):
  assert not target466(n).exists()and not (H/f'供给查询{n}.json').exists()
  todo=select477(n)
  if '--get'in sys.argv:web.browse134(n,todo);time.sleep(4.)
  else:print(n,len(todo))
~~~~~

## 早期/采集接续-510/audit506.py

同文位置 后期/audit506.py

原文 SHA-256 1ce91dc523870241631f04ba8efdcc76ce49fef2bfd4d3c4df8e74ac9695e688

~~~~~python
"""Check the nineteen public source records without the fitting stack."""
import sys,json,hashlib,csv
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
def check(n,h):
 f=p/n;assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,n
 return f
def doc(n,h):
 d=json.loads(check(n,h).read_bytes())
 for k,v in d.get('files',{}).items():check(k,v)
 return d
def tab(n):return list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
def main(key):
 assert __debug__
 g=doc('短线供给506.json',key);check('设计505.md',g['design']);check('geometry506.py',g['code'])
 s=doc('空间登记505.json',g['source']);check('设计505.md',s['design']);check('space505.py',s['code'])
 info=doc('新增核查505_504.json',s['inputs']['新增核查505_504.json']);check('receipt505.py',info['code'])
 assert s['space']==g['base']
 assert info['stage']==146 and info['rows']==s['rows']and len(s['rows'])==19
 assert len({v['raw']for v in s['rows'].values()})==19
 assert len({a['SHA256'] for v in s['rows'].values() for a in v['surface'].values()})==34
 assert all({a['类别']for a in v['dem'].values()}=={'NASA','JAXA'}for v in s['rows'].values())
 descriptors={r['key']:r for r in tab('短线参照506.csv')};dist=tab('短线覆盖506.csv')
 assert len(dist)==57 and len(descriptors)==19
 peak=0.;free=[]
 with np.load(p/'短线地面506.npz',allow_pickle=False)as a:
  assert set(a.files)==set(descriptors)==set(s['rows'])<=set(s['eligibility'])and len(s['eligibility'])==28
  for k,v in s['rows'].items():
   m=v['km'];r=descriptors[k];z=a[k];d=np.diff(z)
   assert len(z)==int(r['stations'])==v['samples'] and 2<=m<18 and np.isfinite(z).all()
   assert int(r['JAXA'])>0 and int(r['NASA'])>0 and set(s['eligibility'][k]['conservative'])<=set(s['eligibility'][k]['eligible'])
   measure=[d[d>0].sum(),-d[d<0].sum(),np.hypot(m*1000/len(d),d).sum()/1000]
   peak=max(peak,max(abs(np.array(measure)-[float(r[n])for n in ['up','down','km3']])))
   tests=[w for w in dist if w['key']==k]
   assert len(tests)==3 and [x['comparison']for x in tests]==['140','140+106+144','140+106+144+peers']
   gap=m
   for w in tests:
    peak=max(peak,abs(sum(float(w[n])for n in ('within30','between','over100'))-m))
    assert int(w['folds'])==len(s['eligibility'][k]['conservative'])and gap+1e-7>=float(w['over100'])
    gap=float(w['over100'])
   free.append(gap)
 assert peak<1e-6 and sum(float(r['km'])<10 for r in descriptors.values())==17 and sum(free)>=0
 print(506,len(free),sum(free),peak)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-510/audit509.py

同文位置 后期/audit509.py

原文 SHA-256 e75f88a7a07adb663767615746d2c53191e7f28c5441e22258cecbffb3dff536

~~~~~python
"""Rebuild the paired ground references and check the predictions without the training package."""
from pathlib import Path
import sys,json,hashlib,csv,xml.etree.ElementTree as xml
import numpy as np
p=Path(__file__).resolve().parent
root=Path('<local-path>') if p.name=='terrain40' else p.parents[1]
l=root/'路线原料库';r=root/'高程研究'/'1.5.0研究-72'
def check(f,h):
 assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,f
 return f
def doc(f,h):return json.loads(check(f,h).read_bytes())
def tab(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def dist(xy):
 x,y=np.radians(xy.T);a=np.sin(np.diff(y)/2)**2+np.cos(y[1:])*np.cos(y[:-1])*np.sin(np.diff(x)/2)**2
 return np.r_[0,(12742000*np.arcsin(np.sqrt(a))).cumsum()]
def interp(f):
 seg,=xml.parse(f).findall('.//{*}trkseg')
 xy=np.array([[float(x.get(k)) for k in ['lon','lat']]for x in seg.findall('{*}trkpt')])
 n=np.maximum(np.ceil(np.diff(dist(xy))/10),1).astype(int)
 pts=np.vstack([a+(b-a)*(np.arange(m)/m)[:,None]for a,b,m in zip(xy[:-1],xy[1:],n)]+[xy[-1]])
 d=dist(pts);q=np.linspace(0,d[-1],1+2*round(d[-1]/20))
 return xy,np.column_stack([np.interp(q,d,x)for x in pts.T]),d[-1]
def surface(grid,xy):
 t=xy*10800-.5;pos=np.floor(t).astype(int);z=np.zeros(len(xy))
 for dx in [0,1]:
  for dy in [0,1]:
   u=pos+[dx,dy];w=np.prod(1.-abs(t-u),axis=1)
   for j in np.flatnonzero(w>1e-10):
    x,y=u[j];v=grid[f'{x//512}_{y//512}'][511-y%512,x%512]
    assert -500<v<5000
    z[j]+=w[j]*v
 return z
def smooth(z):
 return np.convolve(np.pad(z,4,'reflect',reflect_type='odd'),np.array([1,2,3,4,5,4,3,2,1])/25,'valid')
def evalz(y,m):
 d=np.diff(y);return np.array([d.clip(min=0).sum(),(-d).clip(min=0).sum(),np.hypot(m/len(d),d).sum()])
def main(h):
 assert __debug__
 g=doc(p/'贝桑松判据509.json',h);a=doc(p/'贝桑松对照508.json',g['source']);b=doc(p/'贝桑松补测507.json',a['source'])
 for k,v in (a['files']|g['files']).items():check(p/k,v)
 for k,v in [('grade509.py',g['code']),('compare508.py',a['code']),('job507.py',a['prep']),('bes507.py',b['script']),('设计507.md',b['design'])]:check(p/k,v)
 base=doc(r/'两源级联275.json',g['lock'])
 q=doc(l/'terrain-20261227-507.collect.json',a['task']);files={x['来源编号']:x for x in q['items']}
 step=l/'待导入/暂存/e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1/000147/变更'
 assets={x['SHA256']:x for x in tab(step/'目录与索引/资源索引/资源.csv')if '/20261227-507/'in x['路径']}
 rel={(x['版本ID'],x['资源摘要'])for x in tab(step/'目录与索引/关联关系/路线资源.csv')if x['资源摘要']in assets}
 assert len(assets)==27 and len(rel)==68
 old=tab(p/'贝桑松来源508.csv');gt={};peak=0.;count=0
 with np.load(p/'贝桑松剖面508.npz',allow_pickle=False)as refs:
  for x,y in zip(b['rows'],old,strict=True):
   k=x['key'];assert k==y['key']and y['version']==x['sid']and y['level']==x['level']
   f=check(l/files[k]['文件'],x['sha']);xy,stations,m=interp(f)
   assert len(xy)==x['raw']and len(stations)==x['n']and abs(m-1000*x['km'])<1e-6
   arr=[]
   for path,v in sorted(x['points'].items(),key=lambda z:int(Path(z[0]).stem)):
    arr.extend(doc(l/'数据'/path,v)['elevations']);count+=1
   assert len(arr)==len(stations)and np.max(abs(np.array([[a['lon'],a['lat']]for a in arr])-stations))<1e-6
   grid={}
   for tile,v in a['proof'][k]['tiles'].items():
    rel.remove((x['sid'],v));assert b['urls'][tile]==assets[v]['来源']
    grid[tile]=np.fromfile(check(step/assets[v]['路径'],v),'<f4').reshape(512,512)
   z=surface(grid,np.vstack((xy,stations)))[len(xy):]
   gold=np.stack([smooth(np.array([u['z']for u in arr])),smooth(z)])
   peak=max(peak,np.max(abs(refs[k]-gold)))
   gt[k]={}
   for name,vec in zip(['point','grid'],gold):
    target=evalz(vec,m);gt[k][name]=target
    peak=max(peak,np.max(abs(target-[float(y[name+'_'+t])for t in ('up','down','d3')])))
 assert count==161 and not rel and len(gt)==33
 records=tab(p/'贝桑松复测509.csv');assert len(records)==len({(x['lab'],x['i'],x['seed'])for x in records})==198
 for lab in ['JAXA','NASA']:
  f=lab+'级联冻结275.json';m=doc(r/f,base['files'][f]);lines=[x for x in records if x['lab']==lab]
  for fold in {x['fold']for x in lines}:
   n=lab+'级联剖面275_'+fold+'.npz'
   with np.load(check(r/n,m['files'][n]),allow_pickle=False)as pred:
    for x in lines:
     if x['fold']!=fold:continue
     distance=float(x['km'])*1000;y=pred[x['i']][base['tags'].index('274Rs'+x['seed'])]
     result=evalz(y,distance);peak=max(peak,np.max(abs(result-[float(x[t])for t in ['up','down','d3']])))
     for tag,target in gt[x['key']].items():
      err=result-target;e=max(abs(err[:2]));v=[200*e/sum(target[:2]),e*1000/distance,sum(err[:2])/2,target[2]-distance,err[2]]
      peak=max(peak,np.max(abs(np.array(v)-[float(x[tag+'_'+t])for t in ['pct','rate','bias','dist2','dist3']])))
  votes=[]
  for v in tab(p/'贝桑松翻转509.csv'):
   if v['lab']!=lab:continue
   j=v['group'];subset=[t for t in lines if t['seed']==v['seed']and(j=='全部'or j==t['level']or j=='常规短'and t['level']=='常规'and float(t['km'])<10 or j=='困难'and int(t['hard']))]
   orig,new=[{t['i']for t in subset if float(t[col])>6}for col in ['point_pct','grid_pct']]
   high=sum(t['i']in orig&new and min(float(t['point_bias']),float(t['grid_bias']))>0 for t in subset)
   assert [len(subset),len(orig),len(new),len(orig-new),len(new-orig),high]==[int(v[t])for t in ['n','before','after','fixed','added','highBoth']]
   if j=='常规短':votes.append(int(len(orig-new)>=len(orig)/2 and len(orig-new)>len(new-orig)))
  assert len(votes)==3 and votes==g['criterion'][lab]
 assert peak<1e-6,peak
 print(509,len(gt),count,len(records),peak,h)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-510/bes507.py

同文位置 后期/bes507.py

原文 SHA-256 3220827c37701570f4554eaf1a8389395cb7b3044b5196d656d57fc823931588

~~~~~python
"""Preflight for public Grand Besançon routes. Only indexed public data and official grid identifiers."""
from input224 import *
from sw487 import target397
from common87 import S,index87,registry87,ROOT87
from lxml import etree
from rasters214 import validate108,url108
import rasters214 as engine
from fetch40 import T,file
G=target397(507)
def sources():
 k='法国测绘库存95.csv';n='尺度覆盖70.csv'
 assert sha(H/k)=='7982f124d8357ae4461503c8dd37d44af2536e8a4d192e1a3d17275e86a9cdb4'
 assert sha(H/n)=='a98279c7b1b46fb17ab42f00011e180e960f54e3c66f955e9c74e32ea8a552ed'
 candidates={r['key']:r for r in read(H/k)if r['source']=='BES'}
 info={r['key']:r for r in read(H/n)if r['key']in candidates}
 assert len(info)==len(candidates)==33
 routes={r['版本ID']:r for r in index87('路线分类',145)}
 indexes={r['版本ID']:r for r in index87('路线来源',145)}
 links=defaultdict(list);a={r['路径']:r for r in index87('资源',145)}
 for r in index87('路线资源',145):links[r['版本ID']].append(r)
 spec,pts,skip=layout224()
 for key,v in sorted(candidates.items()):
  i=int(v['i']);sid=v['version'];r=routes[sid];s=indexes[sid];old=info[key]
  assert i not in skip and spec['rows'][i]['key']==key==s['来源编号'] and r['来源类型']=='公共步道'and r['国家或地区']=='法国'
  assert r['赛事或发布机构']=='Grand Besançon Métropole'and v['version']==old['version']and old['evidence']=='points'and old['result']=='matched'
  assert s['来源页']=='https://www.data.gouv.fr/datasets/circuits-de-randonnees-4'and s['下载地址']=='https://datasets.grandbesancon.fr/fichiers/randogbm/Fichiers_GPX_randonnees_Besancon_2024.zip'
  f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']==s['路线摘要']
  kinds=set();back={}
  for rel in links[sid]:
   p=rel['资源路径'];z=a[p];kinds.add(z['类别'])
   assert rel['资源摘要']==z['SHA256']and rel['路线摘要']==r['SHA256']
   if z['类别']=='独立测绘':
    assert z['产品']=='高程服务'and sha(S.locate(p))==z['SHA256']
    back[p]=z['SHA256']
  assert {'独立测绘','JAXA','NASA','公共线路原始集合'}<=kinds
  xy=np.array([(float(u.attrib['lon']),float(u.attrib['lat'])) for u in etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).findall('.//{*}trkpt')])
  q,km=lib.points(f)
  assert abs(km-float(v['km']))<1e-6 and q[::2].shape==pts[i].shape and np.max(abs(q[::2]-pts[i]))<1e-8,(key,km,v['km'],q.shape,pts[i].shape)
  assert not exclusion68(np.vstack([xy,q])).any()
  tiles=set()
  def lookup(x,y):
   tiles.add(f'{x}_{y}');return np.zeros((512,512))
  lib.raster(np.vstack([xy,q]),'FR',lookup)
  assert set(v['need'].split('/'))<=tiles,(key,tiles,v['need'])
  yield dict(key=key,i=i,sid=sid,sha=r['SHA256'],route=r['路线ID'],km=km,raw=len(xy),n=len(q),level=v['level'],hard=v['hard'],tiles=sorted(tiles),points=back),r,s,xy,q
def plan():
 pool=registry87(145);rows=[r for r,*_ in sources()];urls={};todo=[];reused={}
 assert len([r for r in rows if r['level']=='常规' and r['km']<10])==22
 for k in sorted(set.union(*(set(r['tiles'])for r in rows))):
  url=url108(k);urls[k]=url
  if ('FR',k)in pool:
   q=pool['FR',k];assert q['来源']==url and sha(S.locate(q['路径']))==q['SHA256'];reused[k]=q['SHA256'];continue
  dest=G/('rgealti_512_'+k+'.bin')
  assert dest.resolve()==dest and not any(f.parent!=G for f in T.glob('terrain-*/'+dest.name))
  if dest.exists():validate108(dest.read_bytes());continue
  todo.append((k,507,url,dest))
 rec=dict(version=ROOT87,rows=rows,urls=urls,reused=reused,design=sha(H/'设计507.md'),script=sha(H/'bes507.py'),engine=sha(H/'rasters214.py'),space=SPACE140)
 path=H/'贝桑松补测507.json'
 if not path.exists():write(path.name,rec)
 assert load(path)==rec
 print(len(rows),len(urls),len(reused),len(todo),sum(r['raw']for r in rows),sum(r['n']for r in rows),sha(path),flush=True)
 if '--get'in sys.argv:
  assert sha(path)==sys.argv[1]
  if not G.exists():G.mkdir()
  assert G.resolve()==G and G.parent==T
  engine.plan108=lambda nums:todo
  engine.run108([507],'507a')
if __name__=='__main__':plan()
~~~~~

## 早期/采集接续-510/checkpoint510.py

同文位置 后期/checkpoint510.py

原文 SHA-256 eb34342379b1003d39daa185b51c68429a86009ed42320bf4d74838ea0387961

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-498'
dest=d/'采集接续-510'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单498.json'
 assert h(prior)=='76ea4cc0b5b99d5ff01ecf8b2b9a6f82ac760dc8c9f513e37f36dcee447888a9'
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
 for k in ['采集接续510.md','checkpoint510.py']:add(k)
 for k in """us499.py us500.py us502.py us503.py more504.py pull504.py survey504.py recover504.py job504.py 设计505.md receipt505.py space505.py geometry506.py audit506.py 设计507.md bes507.py job507.py compare508.py grade509.py audit509.py 格网取回504a.jsonl 法国逐点504.csv 格网取回507a.jsonl 细图核查510.jsonl fine510.py""".split():add(k)
 for n in range(499,504):add(f'供给查询{n}.json')
 for key,pin in [('新区域边缘504.json','aaae9cddb6931b6c51b4425a3c9589209251dc1d799234acc38f6c957e0364fd'),('法国核验504.json','419f7e65b71488b081a988ad9f0a5cd1b11508ee2dc33a9cb96822c09784fcc4'),('单格核对504.json','6198e2d67b3b6b974c42d3d1e8d6ac26efe952583424e079a4d73d8bccc8cd15'),('新增核查505_504.json','bd2229282f541cfa7eb1090d34d373908e96a45526c5976286219dbf6592a5aa'),('空间登记505.json','df718636f67d67373297db269b7e2138695b79018599598b789134b178f94f08'),('短线供给506.json','fd480d0ddad54a0ba02af710d736b720f20fd2b9efcf1e594b638ba9865a64a1'),('贝桑松补测507.json','3039a3004641828af78cbf138168bf0ad933b5b1f15a2fc703ea6e7171e40676'),('贝桑松对照508.json','5faabf6ac1e5e8d1c20f0bb4f58e4e003de6279b215609e8e15b2d6993ed7874'),('贝桑松判据509.json','79dfc1cba92de932d46b2661e71d603d8c3ba814d256b2a7e8dec52f3f429feb')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 job={'待导入/采集任务/terrain-20261227-504/job.json':'cf8581d013b0d440e97776e9d23f6663d3346d4dd46b8acc0a764d7c1d1b7808','terrain-20261227-507.collect.json':'e498b7f9c2cc3a2012144b157defad75386c4db5aea5889f911f24770f59d194'}
 for k,v in job.items():assert h(d.parent/'路线原料库'/k)==v
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续510.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=147,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单510.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单510.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-510/compare508.py

同文位置 后期/compare508.py

原文 SHA-256 77cb2b72f8ca2c2d95227a64b8a941a5f49c3a34b932c6bab2671a956b132da8

~~~~~python
from job507 import *
from common87 import ground68,asset68,staged87
from ref70 import api70,scale68
from plain224 import totals66
CHECK='e498b7f9c2cc3a2012144b157defad75386c4db5aea5889f911f24770f59d194'
BASE='a9b1abcf4c1cb6bb5d0c2c3d35d38a16fcfb593fcd75efa92d8d882065fc0fb6'
def pair():
 assert __debug__ and sha(H/'贝桑松补测507.json')==PIN and sha(JOB)==CHECK
 m=load(H/'贝桑松补测507.json');assert sha(H/'设计507.md')==m['design']and sha(H/'bes507.py')==m['script']
 source={v['来源编号']:v for v in load(JOB)['items']};assert len(source)==33
 for k in ['路线来源','路线分类']:
  assert index87(k,147)==index87(k,146)and len(index87(k,147))>=4331
 old=index87('路线资源',146);new=index87('路线资源',147)
 def rel(z):return z['版本ID'],z['资源路径']
 news={rel(z):z for z in new};assert len(news)==len(new)==len(old)+68 and all(news[rel(z)]==z for z in old)
 assets={r['路径']:r for r in index87('资源',147)}
 assert len(assets)==len(index87('资源',146))+27
 before={r['路径']for r in index87('资源',146)}
 tags=defaultdict(dict)
 for z in new:
  path=z['资源路径']
  if path not in before:
   v=assets[path];label=asset68(v);assert v['类别']=='独立测绘'and v.get('产品')=='RGE-ALTI' and label in m['urls']
   assert v['SHA256']==z['资源摘要']==sha(S.locate(path))and v['来源']==m['urls'][label]
   tags[z['版本ID']][label]=v
 assert sum(map(len,tags.values()))==68 and len(tags)==33
 inp=load(fixed87(16,'地面原线索引70.json'))['inputs'];rows=[];profiles={};proof={}
 for (v,r,s,xy,q),old in zip(sources(),m['rows'],strict=True):
  assert v==old
  k=v['key'];sid=v['sid'];km=v['km'];item=source[k]
  assert inp[k]==v['points']and v['sha']==item['SHA256']and v['route']==item['路线ID']
  tiles=tags[sid];assert set(tiles)==set(v['tiles'])and {t['SHA256']for t in tiles.values()}=={t['SHA256']for t in item['独立测绘']}
  z,coord,used,svc=api70(inp[k],assets);assert used==inp[k]and set(svc)=={'RGE Alti IGN'}
  err=np.max(np.linalg.norm((coord-q)*scale68(q),axis=1));assert err<.1
  stations,touched=ground68(np.vstack((xy,q)),'FR',tiles);assert touched==set(tiles)and np.isfinite(stations).all()
  raw=stations[len(xy):];u,w=lib.ref(z,80),lib.ref(raw,80)
  assert len(u)==len(w)==len(q)
  assert np.max(abs(w-lib.ref(raw[::-1],80)[::-1]))<1e-6
  profiles[k]=np.stack([u,w])
  a,b=totals66(u,1000*km),totals66(w,1000*km)
  assert min(a[2],b[2])>=km*1000
  rows.append(dict(i=v['i'],key=k,km=km,level=v['level'],hard=v['hard'],version=sid,stations=len(q),vertices=len(xy),point_up=a[0],point_down=a[1],point_d3=a[2],grid_up=b[0],grid_down=b[1],grid_d3=b[2],delta=.5*(b[0]+b[1]-a[0]-a[1]),max_xy=err))
  proof[k]=dict(tiles={t:a['SHA256']for t,a in tiles.items()},sha=v['sha'],version=sid)
 files={};f=H/'贝桑松剖面508.npz'
 if not f.exists():
  with f.open('xb')as hand:np.savez(hand,**profiles)
 else:
  with np.load(f,allow_pickle=False)as bank:assert set(bank.files)==set(profiles)and all(np.array_equal(bank[k],z)for k,z in profiles.items())
 files[f.name]=sha(f);f=H/'贝桑松来源508.csv';save(f.name,rows);files[f.name]=sha(f)
 out=H/'贝桑松对照508.json';write(out.name,dict(stage=147,source=PIN,task=CHECK,design=m['design'],code=sha(H/'compare508.py'),prep=sha(H/'job507.py'),proof=proof,files=files))
 print(len(rows),sum(v['stations']for v in rows),max(v['max_xy']for v in rows),sha(out))
if __name__=='__main__':pair()
~~~~~

## 早期/采集接续-510/fine510.py

同文位置 后期/fine510.py

原文 SHA-256 03e29afafd45eccabf17b62d87baeca5d3b6e4e645b17747f201e5e5c8bafc51

~~~~~python
"""Full fixed footprints, native 3x samples. No stitching across releases or data sources."""
from survey504 import *
from urllib.parse import parse_qs
N=1536
def load510():
 assert sha(H/'单格核对504.json')=='6198e2d67b3b6b974c42d3d1e8d6ac26efe952583424e079a4d73d8bccc8cd15'
 assert sha(H/'法国核验504.json')=='419f7e65b71488b081a988ad9f0a5cd1b11508ee2dc33a9cb96822c09784fcc4'
 r,=[v for v in load(H/'法国核验504.json')['accepted']if v['key']=='50220']
 f=file(G,'50220.gpx');assert sha(f)==r['raw']
 p,km=lib.points(f);tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
 xy=np.array([(float(q.attrib['lon']),float(q.attrib['lat']))for q in tr.findall('.//{*}trkpt')])
 assert len(xy)==r['points']and len(p)==r['samples']and not exclusion68(np.vstack((xy,p))).any()
 return r,xy,p
def cells510(q):
 x,y=(q*32400-.5).T;i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 for dx,a in ((0,1-x+i),(1,x-i)):
  for dy,b in ((0,1-y+j),(1,y-j)):
   u=i+dx;v=j+dy
   for s,t in set(zip(u//N,v//N)):
    sel=np.where((u//N==s)&(v//N==t))[0]
    yield f'{s}_{t}',sel,N-1-v[sel]%N,u[sel]%N,(a*b)[sel]
def get():
 r,xy,p=load510();q=np.vstack((xy,p))
 tags=sorted(set(a[0]for a in cells510(q)));assert tags==r['tiles']==['64_929','65_929']
 known={v['来源']for v in index87('资源',145)if v.get('产品')=='RGE-ALTI'}
 session=requests.Session();session.auth=lambda x:x
 robot=rp.RobotFileParser()
 receipt=H/'细图核查510.jsonl';assert not receipt.exists()and receipt.resolve()==receipt
 with session.get('https://data.geopf.fr/robots.txt',allow_redirects=False,timeout=(15,45))as res:
  assert res.status_code in (200,404)
  robot.parse(res.text.splitlines()if res.status_code==200 else [])
 for tag in tags:
  u=url108(tag).replace('WIDTH=512&HEIGHT=512','WIDTH=1536&HEIGHT=1536')
  f=file(G,'rgealti_1536_'+tag+'.bin')
  assert u not in known and not next(T.glob('terrain-*/'+f.name),None) and 'WIDTH=1536&HEIGHT=1536'in u and robot.can_fetch('*',u)
  time.sleep(max(6.,robot.crawl_delay('*')or 0.))
  note=dict(tag=tag,source=u,name=f.name,code=sha(H/'fine510.py'))
  try:
   with session.get(u,stream=True,allow_redirects=False,timeout=(20,145))as rr:
    note['status']=rr.status_code;note['mime']=rr.headers.get('Content-Type')
    assert note['status']==200 and note['mime']=='image/x-bil;bits=32'
    b=rr.raw.read(N*N*4+1,decode_content=True);assert len(b)==N*N*4
   z=np.frombuffer(b,'<f4').reshape(N,N)
   ok=np.isfinite(z)&(z>-500)&(z<5000);assert ok.any()
   hit=np.zeros(len(q),bool);use=np.zeros(len(q),bool)
   for k,sel,line,col,w in cells510(q):
    if k==tag:hit[sel]|=~ok[line,col];use[sel]=1
   note.update(sha=hashlib.sha256(b).hexdigest(),invalid=int((~ok).sum()),missing=int(hit.sum()),vertices=int(hit[:len(xy)].sum()),stations=int(hit[len(xy):].sum()),used=int(use.sum()))
   if not hit.any():
    with f.open('xb')as dest:dest.write(b)
    assert sha(f)==note['sha']
  except Exception as exc:note['error']=type(exc).__name__
  with receipt.open('a',encoding='utf8')as log:log.write(json.dumps(note)+'\n')
  print(tag,{k:v for k,v in note.items()if k not in ('source','code')},flush=True)
  if note.get('error')or note.get('missing'):break
if __name__=='__main__':get()
~~~~~

## 早期/采集接续-510/geometry506.py

同文位置 后期/geometry506.py

原文 SHA-256 b548d53efcb85449ede4411af2f3f92c45edf8c20e81dcfd65389f0f7ff832f3

~~~~~python
from space505 import *
from space198 import extra198
from plain224 import totals66
def main(pin):
 f=H/'空间登记505.json';assert sha(f)==pin
 doc=load(f);assert doc['space']==SPACE140 and doc['code']==sha(H/'space505.py')
 more,ps=extra198();assert len(more)==len(ps)==377
 spec,pts,skip=layout224()
 q=load(H/'新增核查505_504.json')
 assert q['rows']==doc['rows'] and sha(H/'新增核查505_504.json')==doc['inputs']['新增核查505_504.json']
 places={k:profiles505(v)[0]for k,v in q['rows'].items()}
 f=H/'空间登记473.json';assert sha(f)==doc['inputs'][f.name]
 prev=load(f)['rows'];assert len(prev)==9
 ps=ps+[profiles505(v)[0]for v in prev.values()]
 raw={v['raw']for v in q['rows'].values()};assert not raw&{v['sha']for v in more}
 trees=[cKDTree(np.vstack([cart(v)for v in group]))for group in [pts,ps]]
 xyz={k:cart(v)for k,v in places.items()};rows=[];ground={};screen=[]
 for k,r in q['rows'].items():
  p=places[k];km=r['km'];nn=xyz[k];edge=.5*(nn[:-1]+nn[1:])
  gap=np.full(len(edge),np.inf)
  for title,t in zip(['140','140+106+144','140+106+144+peers'],trees+[cKDTree(np.vstack([v for key,v in xyz.items()if key!=k]))]):
   gap=np.minimum(gap,t.query(edge)[0]);shares=np.bincount(np.searchsorted([30.,100.],gap),minlength=3)/len(gap)
   assert abs(shares.sum()-1)<1e-10
   rows.append(dict(key=k,comparison=title,km=km,within30=shares[0]*km,between=shares[1]*km,over100=shares[2]*km,share=shares[2],median_gap=np.median(gap),folds=len(doc['eligibility'][k]['conservative'])))
  z,tiles=ground68(p,'FR',r['surface']);assert np.isfinite(z).all()and set(tiles)<=set(r['surface'])
  y=lib.ref(z,80);back=lib.ref(z[::-1],80)
  a=totals66(y,km*1000);u=totals66(back,km*1000)
  assert max(max(abs(y-back[::-1])),max(abs(a-u[[1,0,2]])))<1e-6
  assert a[2]>=km*1000 and abs(a[0]-a[1]-y[-1]+y[0])<1.e-6
  item=dict(key=k,km=km,stations=len(y),up=a[0],down=a[1],km3=a[2]/1000)
  for lab in ('JAXA','NASA'):
   assets={u:v for u,v in r['dem'].items()if v['类别']==lab};rd=lib.Reader(assets,lab)
   xx=fetch224(p[::2],rd);assert xx is not None and np.array_equal(xx,fetch224(p[::-2],rd)[:,::-1])and not rd.gaps
   assert rd.used and all(sha(S.locate(name))==assets[name]['SHA256']for name in rd.used)
   item[lab]=len(rd.used)
  ground[k]=y;screen.append(item)
 assert len(ground)==19;files=['短线覆盖506.csv','短线参照506.csv','短线地面506.npz']
 save(files[0],rows);save(files[1],screen);f=H/files[2]
 if not f.exists():
  with f.open('xb')as dst:np.savez(dst,**ground)
 else:
  with np.load(f,allow_pickle=False)as a:assert set(a.files)==set(ground)and all(np.array_equal(a[k],v)for k,v in ground.items())
 n='短线供给506.json';write(n,dict(source=pin,code=sha(H/'geometry506.py'),design=sha(H/'设计505.md'),files={k:sha(H/k)for k in files},base=SPACE140,extra=sha(H/'短线监督106.json')))
 for step in ('140','140+106+144','140+106+144+peers'):
  print(step,[round(sum(r[k]for r in rows if r['comparison']==step),3)for k in ('km','within30','between','over100')])
 print(sha(H/n))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-510/grade509.py

同文位置 后期/grade509.py

原文 SHA-256 8b63f9315326d0c94378838d9184463a45ce5ed397d9237713eabdce24be3a36

~~~~~python
"""Score the frozen 274R pair twice. Keep legacy reference, never use the grid to refit."""
from compare508 import *
LOCK='1122788920651a3faab0cfe25634707651f2a077ff7a9808a61f441c01d4dc43'
def grade(pin):
 assert sha(H/'贝桑松对照508.json')==pin and sha(H/'级联结论276.json')==BASE and sha(H/'两源级联275.json')==LOCK
 meta=load(H/'贝桑松对照508.json');assert meta['code']==sha(H/'compare508.py') and meta['stage']==147
 for f,v in meta['files'].items():assert sha(H/f)==v
 ref={int(r['i']):r for r in read(H/'贝桑松来源508.csv')};assert len(ref)==33
 spec=load(H/'空间冻结140.json');assert sha(H/'空间冻结140.json')==SPACE140 and len({spec['rows'][i]['group']for i in ref})==1
 data=load(H/'两源级联275.json');allrows=[];stats=[];flags={};files={}
 for lab in ['JAXA','NASA']:
  f=lab+'级联冻结275.json';assert sha(H/f)==data['files'][f];cfg=load(H/f)
  k=lab+'级联逐线276.csv';assert sha(H/k)==load(H/'级联结论276.json')['files'][k]
  hist={(int(r['i']),r['method']):r for r in read(H/k)if int(r['i'])in ref};assert len(hist)==99
  lines=[]
  for j,split in enumerate(spec['splits'][:10]):
   selected=sorted(set(split['test'])&set(ref))
   if not selected:continue
   assert not {spec['rows'][i]['group']for i in split['train']}&{spec['rows'][i]['group']for i in selected}
   name=lab+f'级联剖面275_{j}.npz';assert sha(H/name)==cfg['files'][name]
   with np.load(H/name,allow_pickle=False)as a:
    for i in selected:
     r=ref[i];km=float(r['km'])
     for tag,y in zip(data['tags'],a[str(i)],strict=True):
      w=hist.pop((i,tag));assert w['key']==r['key']and w['level']==r['level']and abs(km-float(w['km']))<1e-7
      up,down,d3=totals66(y,km*1000)
      assert max(abs(up-float(w['up'])),abs(down-float(w['down'])),abs(d3-1000*float(w['pred3_km'])))<1e-5
      line=dict(lab=lab,seed=tag[-4:],i=i,key=r['key'],fold=j,level=r['level'],km=km,hard=r['hard'],up=up,down=down,d3=d3)
      for source in ['point','grid']:
       u,v,dist=[float(r[source+'_'+k])for k in ('up','down','d3')]
       error=max(abs(up-u),abs(down-v));bias=.5*(up+down-u-v)
       line.update({source+'_'+k:t for k,t in dict(pct=200*error/(u+v),rate=error/km,bias=bias,dist2=dist-km*1000,dist3=d3-dist).items()})
       if source=='point':
        assert max(abs(u-float(w['gold_up'])),abs(v-float(w['gold_down'])),abs(200*error/(u+v)-float(w['pct'])))<1e-5
      lines.append(line)
  assert not hist
  allrows.extend(lines);votes=[]
  for seed in ('4231','4321','4379'):
   for group in ['全部','常规','常规短','困难','低','挑战']:
    got=[r for r in lines if r['seed']==seed and (group=='全部'or r['level']==group or (group=='常规短'and r['level']=='常规'and r['km']<10)or(group=='困难'and int(r['hard'])))]
    if not got:continue
    old={r['key']for r in got if r['point_pct']>6};new={r['key']for r in got if r['grid_pct']>6}
    over=sum(r['point_bias']>0 and r['grid_bias']>0 and r['key']in old&new for r in got)
    stat=dict(lab=lab,seed=seed,group=group,n=len(got),before=len(old),after=len(new),fixed=len(old-new),added=len(new-old),highBoth=over)
    for k in ['point_pct','grid_pct','point_rate','grid_rate','point_dist2','point_dist3','grid_dist2','grid_dist3']:
     stat[k]=np.mean([abs(r[k])for r in got])
    stats.append(stat)
    if group=='常规短':
     assert len(got)==22
     votes.append(int(len(old)>0 and 2*len(old-new)>=len(old)and len(new-old)<len(old-new)))
     print(lab,seed,len(old),len(new),len(old-new),len(new-old),over,round(stat['point_pct'],2),round(stat['grid_pct'],2))
  flags[lab]=votes
 assert len(allrows)==198
 for n,z in [('贝桑松复测509.csv',allrows),('贝桑松翻转509.csv',stats)]:save(n,z);files[n]=sha(H/n)
 f='贝桑松判据509.json';write(f,dict(source=pin,historical=BASE,lock=LOCK,code=sha(H/'grade509.py'),files=files,criterion=flags))
 print(flags,sha(H/f))
if __name__=='__main__':grade(sys.argv[1])
~~~~~

## 早期/采集接续-510/job504.py

同文位置 后期/job504.py

原文 SHA-256 9745891ed8b6ebced7d0d43cbe9e1586792ef5e3ba12b75e3bc93c8a28b8878c

~~~~~python
"""Verify all original + evaluation stations with four IGN cells before preparing the public-route task."""
from survey504 import *
from common87 import S
LOCK504='419f7e65b71488b081a988ad9f0a5cd1b11508ee2dc33a9cb96822c09784fcc4'
def task():
 f=H/'法国核验504.json';assert sha(f)==LOCK504
 receipt=load(f);assert receipt['code']==sha(H/'survey504.py')
 assets=registry87(145);items=[];notes=[];seen=set();refs_total=set()
 for r in receipt['accepted']:
  if r['key']=='50220':
   failed=load(H/'单格核对504.json');assert failed['tile']=='64_929'and failed['route_missing']==3 and failed['script']==sha(H/'recover504.py')
   continue
  a,t,h=table504();v=t[r['id']]
  k=r['key'];path=file(G,k+'.gpx')
  assert path.resolve()==path and sha(path)==r['raw']and v['gpx']==r['link']
  sports={q['id']:q for q in load(T/a['folder']/'practice.json')['results']}
  tree=xml.parse(str(path),xml.XMLParser(no_network=True,resolve_entities=False))
  xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat'])) for z in tree.findall('.//{*}trkpt')])
  q,km=lib.points(path);assert abs(r['km']-km)<1e-8 and len(q)==r['samples']and len(xy)==r['points']
  refs=[];tiles={};missing=[]
  for tag in r['tiles']:
   u=url108(tag)
   why='法国 IGN Géoplateforme WMS，RGE ALTI 高分辨率。CRS:84，512×512，Float32 小端 BIL 原响应。首行北，格网 '+tag+'，1/10800 度，按原始点与约 10 米采样站检查四邻。批次为采集标识。'
   if tag=='63_937':why+='该原幅 134 个栅格值不在有效高程范围，逐站检查原点及加密点四邻，屏蔽无效栅格，不用于无关区域。'
   if tag in receipt['prior']:
    z=assets['FR',tag];src=S.locate(z['路径']);assert sha(src)==receipt['prior'][tag]==z['SHA256']and z['来源']==u
    refs.append(dict(资源路径=z['路径'],关联依据=why))
   else:
    src=file(G,'rgealti_512_'+tag+'.bin')
    if not src.exists():missing.append(tag);continue
    assert ('FR',tag)not in assets
    assert any(row['tile']==tag and row['sha']==sha(src) and row['origin']==u for log in H.glob('格网取回504*.jsonl') for row in map(json.loads,log.read_text('utf8').splitlines()))
    refs.append(dict(文件=src.name,SHA256=sha(src),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261227-504',关联依据=why))
   raw=src.read_bytes()
   if tag!='63_937':validate108(raw)
   else:
    d=load(H/'单格核对398.json');assert sha(src)==d['sha']and d['route_missing']==0 and d['valid']==262010
   z=np.frombuffer(raw,'<f4').reshape(512,512).astype(float)
   bad=~(np.isfinite(z)&(z>-500)&(z<5000))
   if tag=='63_937':assert bad.sum()==134 and np.all(z[bad]<=-500)
   z[bad]=np.nan;tiles[tag]=z
  if missing:
   print(k,'incomplete',missing);continue
  touched=set()
  def tile(i,j):
   tag=f'{i}_{j}';touched.add(tag);return tiles[tag]
  z=lib.raster(np.vstack((xy,q)),'FR',tile)
  assert set(r['tiles'])==touched
  if not ((np.isfinite(z))&(z>-500)&(z<5000)).all():
   print(k,'no data');continue
  refs_total|=touched
  def ev(k,s):
   meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
  s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=k,赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=path.name,SHA256=r['raw'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+k+' 目录长度 '+str(r['length'])+' 米，已查公开路线目录及运动类型，未列累计升降。',独立测绘=refs))
  notes.append(dict(key=k,km=km,raw=len(xy),samples=len(q),tiles=len(touched),hash=r['raw']))
 assert len(items)==19==len(receipt['accepted'])-1
 j=G/'job.json';assert j.resolve()==j
 data=dict(items=items)
 payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert digest==sys.argv[1]and not j.exists()
  with j.open('xb')as stream:stream.write(payload)
  assert sha(j)==digest and load(j)==data
  save('法国逐点504.csv',notes)
 print(len(notes),len(refs_total),sum(r['raw']for r in notes),sum(r['samples']for r in notes),digest,flush=True)
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-510/job507.py

同文位置 后期/job507.py

原文 SHA-256 32da6bd417ee949120264ef052d0014ec172551cc36793a1d57cad120babe8d3

~~~~~python
"""Use the supported explicit --input location to reference existing GPX files in place."""
from bes507 import *
PIN='3039a3004641828af78cbf138168bf0ad933b5b1f15a2fc703ea6e7171e40676'
HOME=T.parent.parent
JOB=HOME/'terrain-20261227-507.collect.json'
def local(f):
 assert f.resolve()==f and f.is_file() and (f.is_relative_to(HOME/'数据/线路/公共步道')or f.is_relative_to(G))
 return f.relative_to(HOME).as_posix()
def make():
 assert sha(H/'贝桑松补测507.json')==PIN
 m=load(H/'贝桑松补测507.json')
 assert sha(H/'设计507.md')==m['design']and sha(H/'bes507.py')==m['script']and sha(H/'rasters214.py')==m['engine']
 assert not m['reused'] and HOME==S.D.parent and G.resolve()==G and JOB.resolve()==JOB and JOB.parent==HOME
 log=[json.loads(a)for f in H.glob('格网取回507*.jsonl')for a in f.read_text('utf8').splitlines()]
 used={v['来源']for v in index87('资源',146)if v.get('产品')=='RGE-ALTI'}
 refs={};grids={}
 for k,u in m['urls'].items():
  f=file(G,'rgealti_512_'+k+'.bin');assert f.resolve()==f and u==url108(k)and u not in used
  b=f.read_bytes();validate108(b);z=np.frombuffer(b,'<f4').reshape(512,512).astype(float)
  z[~np.isfinite(z)|(z<=-500)|(z>=5000)]=np.nan;grids[k]=z
  assert any(v['tile']==k and v['origin']==u and not v['error']and v['sha']==sha(f)for v in log)
  why='同一原件补充法国 IGN RGE ALTI 地面 WMS 整幅 BIL，固定分区 '+k+'，CRS:84，512×512，步长 1/10800 度，北行在前，小端 Float32。原始 GPX 和加密站四邻均有效。保留历史点服务关联。'
  refs[k]=dict(文件=local(f),SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261227-507',关联依据=why)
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
  item.update(已核对=True,来源编号=v['key'],文件=local(raw),来源页=s['来源页'],下载地址=s['下载地址'],独立测绘=[refs[t]for t in sorted(tiles)])
  items.append(item)
 assert active==set(grids)and len(items)==33 and len(grids)==27 and hits==39544
 body=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode()
 pin=hashlib.sha256(body).hexdigest()
 print(len(items),len(grids),hits,sum(len(v['独立测绘'])for v in items),pin,flush=True)
 if '--prepare'in sys.argv:
  assert sys.argv[1]==pin and not JOB.exists()
  with JOB.open('xb')as dst:dst.write(body)
  assert sha(JOB)==pin
if __name__=='__main__':make()
~~~~~

## 早期/采集接续-510/more504.py

同文位置 后期/more504.py

原文 SHA-256 a57983bf07191f51f51051fbb649f1c2d32857056f110ee1a16567c88666a88e

~~~~~python
"""Short / fringe trails chosen by coverage alone. Reuse indexed French source catalogs."""
from batch214 import *
from sw487 import target397
from extra174 import available174
from input224 import layout224
from windows68 import cart,code68,cKDTree
from common87 import index87,registry87
def table504():
 a,maps,_=available174()
 table,docs=maps[175]
 a=dict(a,doc=docs,agency='Geotrek PNRGCA',source='PNRGCA')
 assert len(table)==278 and a['sports']=={'12':'徒步','18':'越野跑'}
 return a,{r['id']:r for r in table},'admin-pnrgca.openig.org'
def select():
 src=index87('路线来源',145)
 keys={r['来源编号']for r in src};urls={r.get('下载地址')for r in src}
 for f in [*H.glob('候选*.json'),*H.glob('新区域边缘*.json')]:
  data=load(f)
  if isinstance(data,dict):
   for r in data.get('routes',[]):
    if isinstance(r,dict):keys.add(r.get('key'));urls.add(r.get('link'))
 pool=[]
 for n in [175]:
  a,t,h=table504()
  for r in load(H/"目录续页170.json")["candidates"]:
   if r['key']in keys or r['link']in urls or not (r['length']<10000 or r['length']<=18000 and r['distance']>1000):continue
   z=t[r['id']];u=r['link']
   assert r['key']==str(z['id'])and r['sport']==z['practice']and str(r['sport'])in a['sports']and z['name']['fr'].strip()==r['title']
   assert z['gpx']==u and z['departure_geom']==r['point']and z['length_2d']==r['length']and not exclusion68(np.asarray([r['point']])).any()
   assert re.fullmatch('https://'+re.escape(h)+'/api/(fr|en)/treks/'+str(r['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
   pool.append(dict(r,source504=n))
 spec,pts,skip=layout224();rows=spec['rows']
 xs=[cart(p)for p in pts];X=np.vstack(xs);idx=np.repeat(np.arange(len(pts)),[len(z)for z in xs])
 tree=cKDTree(X);cells=defaultdict(set);grid=defaultdict(set)
 for i,p in enumerate(pts):
  for h in lib.cells16(p):cells[h].add(i)
  for h in code68(xs[i]):grid[h].add(i)
 groups=[{rows[i]['group']for i in q['test']}for q in spec['splits'][:10]]
 for r in pool:
  p=np.array([r['point']]);a=cart(p);near=set(idx[tree.query_ball_point(a[0],5100.)])
  for h in lib.cells16(p):near|=cells[h]
  for h in code68(a):near|=grid[h]
  gr={rows[i]['group']for i in near}
  r['eligible']=sum(not (g&gr)for g in groups)
  r['nearest']=float(tree.query(a)[0][0])
 print('catalog',Counter((r['source504'],r['eligible']>0)for r in pool),flush=True)
 out=[]
 for r in sorted(pool,key=lambda t:(-t['eligible'],t['length']>=10000,-t['nearest'],t['key'])):
  if any(np.linalg.norm((np.array(v['point'])-r['point'])*[79,111])<2.5 for v in out):continue
  out.append(r)
  if len(out)==20:break
 return out
def main():
 a=select();f=H/'新区域边缘504.json'
 print([(x['key'],round(x['length']),x['eligible'])for x in a],flush=True)
 if '--check'in sys.argv:return
 rec=dict(script=sha(H/'more504.py'),routes=a)
 if not f.exists():write(f.name,rec)
 assert load(f)==rec;print(sha(f),flush=True)
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(f)
  g=target397(504);assert not g.exists()
  download(g,{r['link']:r['key']+'.gpx'for r in a},4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-510/pull504.py

同文位置 后期/pull504.py

原文 SHA-256 ef21c1e27141646394730c0f206a62b135d2c5cc88467615eeaf72f4e8c05078

~~~~~python
"""Verify the frozen batch independently. Do not treat the batch itself as a prior receipt."""
from more504 import *
def main():
 f=H/'新区域边缘504.json';assert sha(f)=='aaae9cddb6931b6c51b4425a3c9589209251dc1d799234acc38f6c957e0364fd' and sha(H/'more504.py')==load(f)['script']
 rows=load(f)['routes'];url={};a,t,h=table504()
 existing=index87('路线来源',145);seen={v.get('下载地址')for v in existing};used={v['来源编号']for v in existing}
 for path in [*H.glob('候选*.json'),*H.glob('新区域边缘*.json')]:
  if path==f:continue
  doc=load(path)
  if isinstance(doc,dict):
   for v in doc.get('routes',[]):
    if isinstance(v,dict):seen.add(v.get('link'));used.add(v.get('key'))
 for r in rows:
  z=t[r['id']];u=r['link']
  assert u not in seen and r['key']not in used and r['source504']==175 and r['key']==str(z['id'])
  assert z['gpx']==u and z['departure_geom']==r['point']and z['length_2d']==r['length']and not exclusion68(np.asarray([r['point']])).any()
  assert re.fullmatch('https://'+re.escape(h)+'/api/(fr|en)/treks/'+str(r['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
  url[u]=r['key']+'.gpx'
 g=target397(504);assert not g.exists() and len(url)==len(rows)==20
 if '--get'in sys.argv:download(g,url,4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-510/receipt505.py

同文位置 后期/receipt505.py

原文 SHA-256 659a839863c1f21aa6bc27f95b0605bbe9bafebb912a2179b5a38e9368df43fd

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from sw487 import target397
def source505(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={504:19}[number]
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
  for k in ['来源类型','国家或地区','赛事或发布机构','组别或线路','运动类型','年份']:assert str(q[k])==str(r[k]),(k,r[k],q[k])
  raw=etree.parse(str(path),etree.XMLParser(no_network=True,resolve_entities=False));original=np.array([(float(x.attrib['lon']),float(x.attrib['lat']))for x in raw.findall('.//{*}trkpt')])
  p,km=lib.points(path);assert not exclusion68(np.vstack([original,p])).any()
  dem={};sur={}
  for b in table:
   if b['版本ID']!=sid:continue
   name=b['资源路径'];a=assets[name];file0=S.locate(name)
   assert key==b['路线摘要']and sha(file0)==a['SHA256']==b['资源摘要']
   if a['类别']in ('NASA','JAXA'):dem[name]=a
   if a['类别']=='独立测绘':
    assert a['产品']==('RGE-ALTI'if number==504 else 'swissALTI3D')
    label=asset68(a)if number==504 else Path(name).name.split('_')[2]
    assert label not in sur
    sur[label]=a
  need={z['SHA256'] if 'SHA256'in z else assets[z['资源路径']]['SHA256']for z in q['独立测绘']}
  assert need=={v['SHA256'] for v in sur.values()}and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
  k=q['来源编号'];group=k
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt505.py'))
 dest=H/f'新增核查505_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source505(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-510/recover504.py

同文位置 后期/recover504.py

原文 SHA-256 c8aee12734658f32d047ea0b1cb304c370e8d10ab43bd2223f68acb7001ad17b

~~~~~python
"""Only re-check the unresolved IGN response, preserve status and raster diagnostics without treating invalid pixels as measurements."""
from survey504 import *
def diagnostic():
 (tag,n,u,g),=plan504()
 assert tag=='64_929'and n==504 and u==url108(tag)and not g.exists()
 verify=[json.loads(r)for r in (H/'格网取回504a.jsonl').read_text('utf8').splitlines() if json.loads(r)['tile']==tag]
 assert len(verify)==2 and all(r['origin']==u and r['error']=='AssertionError'for r in verify)
 s=requests.Session();s.auth=lambda r:r
 r=s.get('https://data.geopf.fr/robots.txt',timeout=(12,30),allow_redirects=False)
 assert r.status_code in (200,404)
 robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 else [])
 assert robot.can_fetch('*',u)
 time.sleep(max(5,robot.crawl_delay('*')or 0))
 out=dict(tile=tag,origin=u,script=sha(H/'recover504.py'))
 with s.get(u,timeout=(20,130),stream=True,allow_redirects=False)as resp:
  body=resp.raw.read(1048577,decode_content=True)
  out.update(status=resp.status_code,mime=resp.headers.get('Content-Type'),count=len(body),sha=hashlib.sha256(body).hexdigest())
  if resp.status_code==200 and len(body)==1048576:
   z=np.frombuffer(body,'<f4')
   mn=(z>-500)&(z<5000)
   out.update(valid=int(mn.sum()),peak=float(z[mn].max())if mn.any()else None,other=repr(np.unique(z[~mn])[:8]))
   try:validate108(body)
   except AssertionError:
    out['invalid']=True
    z=z.reshape(512,512)
    v,=[r for r in load(H/'法国核验504.json')['accepted']if tag in r['tiles']]
    assert v['key']=='50220'
    f=file(G,'50220.gpx');assert sha(f)==v['raw']
    a,km=lib.points(f);tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
    raw=[(float(q.attrib['lon']),float(q.attrib['lat']))for q in tr.findall('.//{*}trkpt')]
    def mask(i,j):
     if f'{i}_{j}'!=tag:return np.zeros((512,512))
     return np.where(mn.reshape(512,512),0.,np.nan)
    errs=lib.raster(np.vstack((raw,a)),'FR',mask)
    out['route_missing']=int((~np.isfinite(errs)).sum())
    if out['route_missing']==0 and mn.any() and np.all(z.reshape(-1)[~mn]<=-500) and out['mime']=='image/x-bil;bits=32':
     with g.open('xb')as dst:dst.write(body)
     assert sha(g)==out['sha'];out['verified']=True
   else:
    with g.open('xb')as stream:stream.write(body)
    assert sha(g)==out['sha'];out['verified']=True
  elif resp.status_code==200 and len(body)<4000 and b'Exception'in body:
   out.update(serviceException=True)
 write('单格核对504.json',out)
 if out.get('verified'):
  with (H/'格网取回504b.jsonl').open('x',encoding='utf8')as w:w.write(json.dumps(dict(origin=u,tile=tag,sha=sha(g),source=sha(H/'单格核对504.json'),code=sha(H/'recover504.py'),offroute=262144-out['valid']))+'\n')
 print({k:v for k,v in out.items()if k not in ['origin','script','sha']})
if __name__=='__main__':diagnostic()
~~~~~

## 早期/采集接续-510/space505.py

同文位置 后期/space505.py

原文 SHA-256 e48fe21f4c880e95ea789215e5e4a44b22f6a6819c07f4bbc8ac135e8ae6e12b

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt505 import *
from windows68 import cart,code68,cKDTree
def profiles505(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(504,left)]:
  f=H/f'新增核查505_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt505.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==19
 prior=H/'短线供给474.json';assert sha(prior)=='cfee051af5f28046f195719b58c795bb82efa321d45e5f2021697ce6cb2b970c'
 f=H/'空间登记473.json';assert sha(f)==load(prior)['source']
 prev=load(f)['rows'];assert len(prev)==9 and not set(rows)&set(prev)
 inputs[f.name]=sha(f)
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in (rows|prev).items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles505(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or old[i]['key'].lower()==k.lower()}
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
  ids=[];known=[];compatible=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if not blocked[label]&{old[i]['group']for i in tr}:known.append(j)
   if blocked[label]&{old[i]['group']for i in z['test']}:continue
   ids.append(j)
   if len(blocked[label])<=1:compatible.append(j)
  allowed[label]=dict(eligible=ids,conservative=compatible,unseen=known,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计505.md'),code=sha(H/'space505.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记505.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-510/survey504.py

同文位置 后期/survey504.py

原文 SHA-256 2242e11e6c1c02ae92d10537cd55c75637a4906b146015db2c294cce37c019b1

~~~~~python
"""Read only candidate geometries. Public index files are the sole origin of the routes."""
from more504 import *
import rasters214 as engine
from rasters214 import validate108,url108
from lxml import etree as xml
KEY504='aaae9cddb6931b6c51b4425a3c9589209251dc1d799234acc38f6c957e0364fd'
G=target397(504)
def plan504():
 f=H/'新区域边缘504.json';assert sha(f)==KEY504 and sha(H/'more504.py')==load(f)['script']
 pool=registry87(145);seen={r['SHA256']for r in index87('路线分类',145)}
 ok=[];bad=[];alltiles=set()
 for r in load(f)['routes']:
  k=r['key'];a,t,h=table504();v=t[r['id']]
  f0=file(G,k+'.gpx')
  if not f0.is_file()or sha(f0)in seen:bad.append([k,'absent/duplicate']);continue
  assert not b'<!DOCTYPE'in f0.read_bytes().upper() and v['gpx']==r['link']and v['name']['fr'].strip()==r['title']
  tree=xml.parse(str(f0),xml.XMLParser(no_network=True,resolve_entities=False))
  name=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not name or name not in {s.strip()for s in v['name'].values()if s} or {x.tag.split('}')[-1]for x in tree.iter() if isinstance(x.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'name/type']);continue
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
   if key=='63_937':
    f=H/'单格核对398.json';assert sha(f)=='5027147f9439986cb0505fde43733f3ffeff1a772777af52b4eb55ce27b583c4' and sha(path)==load(f)['sha']
    z=np.frombuffer(path.read_bytes(),'<f4');assert len(z)==512**2 and np.count_nonzero(np.isfinite(z)&(z>-500)&(z<5000))==262010
    print('63_937 pre-existing partial grid. Check every neighbour before use.',flush=True)
   else:validate108(path.read_bytes())
   reused[key]=v['SHA256'];continue
  dest=file(G,'rgealti_512_'+key+'.bin')
  if dest.exists():validate108(dest.read_bytes());continue
  prior=[x for x in T.glob('terrain-*/'+dest.name)if x.parent!=G];assert not prior,(key,len(prior))
  todo.append((key,504,url,dest))
 print('original',len(ok),'excluded',bad,'short',sum(x['km']<10 for x in ok),'registered',len(reused),'tiles',len(alltiles),'missing',len(todo),flush=True)
 assert ok and len(ok)<=20
 rec=dict(accepted=ok,excluded=bad,prior=reused,source=KEY504,code=sha(H/'survey504.py'),engine=sha(H/'rasters214.py'))
 dst=H/'法国核验504.json'
 if '--plan'in sys.argv and not dst.exists():write(dst.name,rec)
 if dst.exists():assert load(dst)==rec;print(sha(dst),flush=True)
 return todo
if __name__=='__main__':
 todo=plan504()
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(H/'法国核验504.json')
  engine.plan108=lambda nums:todo
  engine.run108([504],'504a')
~~~~~

## 早期/采集接续-510/us499.py

同文位置 后期/us499.py

原文 SHA-256 93ef62cd0c34cbaa36fea3cbc6c023f5fbf32523db39546d9faa1e2772de0a8f

~~~~~python
from sw487 import *
if __name__=='__main__':
 start397(499,{"n0":"https://www.trailmonstersrunning.org/","n1":"https://www.vt100.com/","n2":"https://vermont100.com/","n3":"https://www.vermont50.com/","n4":"https://www.catamountrail.org/","n5":"https://catamounttrail.org/","n6":"https://www.trailfinder.info/","n7":"https://www.gmcburlington.org/","n8":"https://www.runthewhites.com/","n9":"https://www.runthehill.com/","n10":"https://www.vhtrc.org/","n11":"https://new.vhtrc.org/","n12":"https://www.wser.org/","n13":"https://www.tejastrails.com/","n14":"https://www.whitewater.org/","n15":"https://www.rainshadowrunning.com/"})
~~~~~

## 早期/采集接续-510/us500.py

同文位置 后期/us500.py

原文 SHA-256 1ce6daf7f7a5e938b27532f591c5e48390ae392570b258fd7697629f36d89666

~~~~~python
from sw488 import *
if __name__=='__main__':
 web.input125=target397
 q=load(H/'供给查询499.json')['n6'];f=target397(499)/q['file']
 assert f.resolve()==f and web.sha(f)==q['sha']
 for n,link in enumerate(['/terms','/trails/trail/mount-monadnock-hiking-trails'],500):
  assert link in html.fromstring(f.read_bytes()).xpath('//a/@href')
  u=urljoin(q['url'],link)
  assert u=='https://www.trailfinder.info'+link and not target397(n).exists()and not (H/f'供给查询{n}.json').exists()
  if '--get'in sys.argv:web.browse134(n,{'trail':u});time.sleep(5.)
~~~~~

## 早期/采集接续-510/us502.py

同文位置 后期/us502.py

原文 SHA-256 0d2cf5d636e5d3b0a980ca11dc66eef54b562de3ecff587f80f6c3b4605576dc

~~~~~python
from sw487 import *
if __name__=='__main__':
 start397(502,{"m0":"https://www.aravaiparunning.com/","m1":"https://www.desertsolstice.com/","m2":"https://www.brazosbend100.com/","m3":"https://www.ultraexpeditions.com/","m4":"https://www.trailracingovertexas.com/","m5":"https://www.dirtytrailseries.com/","m6":"https://www.westernreserve100.com/","m7":"https://www.burningriver100.org/","m8":"https://www.westernstates100.com/","m9":"https://www.cuyahogavalleytrails.org/","m10":"https://www.hellbender100.com/","m11":"https://www.mountainrunningraces.com/","m12":"https://www.wyomingraces.com/","m13":"https://www.gnar-runners.com/","m14":"https://gnar-runners.com/","m15":"https://www.madmooseevents.com/","m16":"https://www.dirty30.org/","m17":"https://www.lakecity50.com/","m18":"https://www.silverrush50.com/","m19":"https://www.mountainultratrail.com/"})
~~~~~

## 早期/采集接续-510/us503.py

同文位置 后期/us503.py

原文 SHA-256 0827c253c4db8081c779e133dc1797e656901b38007a495f9614547505d68a84

~~~~~python
from sw488 import *
if __name__=='__main__':
 web.input125=target397
 targets={}
 for key,link in [('m2','/Race/BrazosBend1002/Page/course'),('m10','https://www.hellbender100.com/course')]:
  q=load(H/'供给查询502.json')[key];f=target397(502)/q['file']
  assert f.resolve()==f and web.sha(f)==q['sha']and link in html.fromstring(f.read_bytes()).xpath('//a/@href')
  u=urljoin(q['url'],link);assert u.startswith(q['url'])
  targets[key]=u
 assert not target397(503).exists()and not (H/'供给查询503.json').exists()
 if '--get'in sys.argv:web.browse134(503,targets)
~~~~~

## 早期/采集接续-527/audit527.py

同文位置 后期/audit527.py

原文 SHA-256 d51acebe9ae76e587b9ebf1471b0f57cdcd9f7865756f79016dc6c2746cc33be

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
def main(key):
 m=unpack('外部计量527.json',key);check('grade527.py',m['code'])
 src=unpack('新线双源526.json',m['lock']);reg=unpack('新线登记526.json',src['reg'])
 loc=unpack('空间登记525.json',reg['space'])
 check('设计524.md',loc['design']);check('space525.py',loc['code'])
 assert len(loc['rows'])==m['count']==3 and m['comparison']in (0,3) and not m['formal']
 seen=set()
 for k,v in loc['inputs'].items():
  info=unpack(k,v);assert info['stage'] ==148;check('receipt525.py',info['code'])
  for lab,x in info['rows'].items():
   assert loc['rows'][lab]==x and x['raw']not in seen
   seen.add(x['raw'])
   assert len(x['surface'])>0 and {z['类别']for z in x['dem'].values()}=={'JAXA','NASA'}
 assert len(seen)==3
 entry=loc['eligibility']['TORGNON'];folds=entry['eligible']
 assert len(set(folds))==len(folds) and set(folds)<=set(range(10))
 assert entry['gap']>0 and all(i>=0 for i in folds)
 count=3*(1+21*len(folds))
 refs={(v['key'],v['scale']):v for v in read('外部测绘527.csv')};assert len(refs)==9
 obs=read('外部逐次527.csv');assert len(obs)==2*count
 err=0.;calls=0
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'新线剖面526.npz'),allow_pickle=False)as a:
   assert len(a.files)==count
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    assert q['family']=='TORGNON'
    if tag!='S':
     arm,index,seed=tag.split('_');assert arm in ('C','T','R','L','F','A','H')and int(index)in folds and int(seed)in (4231,4321,4379)
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    if tag.startswith('C'):calls+=1
 for r in read('外部汇总527.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']!='S':
   assert all(abs(float(r['med'+s])-np.median([float(t['pct'])for t in a if t['tag'].endswith(s)]))<1e-8 for s in ['4231','4321','4379'])
 for r in refs.values():
  err=max(err,abs(float(r['end'])-float(r['begin'])-float(r['up'])+float(r['down'])))
 assert err<1.e-6 and calls==18*len(folds)
 check('job524.py',m['input'])
 dec=read('外部判定527.csv');assert len(dec)==6
 assert m['support']==all(int(v['support'])for v in dec if v['lab']=='JAXA')
 for rec in dec:
  old={(r['key'],r['tag']):r for r in obs if r['lab']==rec['lab']}
  diffs=[];wins=0;travel=[]
  for k in loc['rows']:
   diff=[]
   for j in folds:
    h,r=[old[k,t+'_'+str(j)+'_'+rec['seed']]for t in ['H','R']]
    ref=refs[k,'80']
    def dual(v):return max(abs(float(v[q])-float(ref[q]))for q in ('up','down'))
    diff.append(dual(h)-dual(r))
    def disp(v):return abs(float(v['km3'])/float(ref['km3'])-1)
    travel.append(disp(h)-disp(r))
   wins+=int(bool(diff)and np.median(diff)<0)
   diffs+=diff
  assert int(rec['wins'])==wins
  if diffs:
   assert abs(float(rec['delta'])-np.mean(diffs))<1.e-7 and abs(float(rec['dist'])-np.mean(travel))<1.e-10
  assert int(rec['support'])==int(wins>=2 and np.mean(diffs)<0 and np.mean(travel)<=0)
 print(527,len(obs),calls,err)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-527/checkpoint527.py

同文位置 后期/checkpoint527.py

原文 SHA-256 c7c29844de6a42622def717e573329bbc3b40d8e11f2aaaffe84146d501b6a58

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-510'
dest=d/'采集接续-527'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单510.json'
 assert h(prior)=='f422abedd92e93b4d8959b61d4d6158ba9a16dca8313aa6419602b10f68efc39'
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
 for k in """采集接续527.md checkpoint527.py us511.py us512.py us513.py us514.py public515.py fr516.py fr518.py fr519.py gis520.py it521.py it522.py tin523.py range523.py range524.py inspect524.py job524.py 设计524.md receipt525.py space525.py forward526.py grade527.py audit527.py 供给查询511.json 供给查询512.json 供给查询513.json 供给查询514.json 供给查询515.json 供给查询518.json 供给查询519.json 供给查询521.json 供给查询522.json 原件访问516.json 原件访问517.json 步道原件520.json 意大利图幅523.json 意大利整包523.json 意大利续取523.jsonl 新线登记526.json""".split():add(k)
 for key,pin in [('新增核查525_520.json','ad977b5b16ea1484242d7979724e841ac5c0bb0b71aaaa85d90b7f5e58472f2c'),('空间登记525.json','61e52bfee2b1c91ef008dbc17c47da3568b3651e4bfb8e477609d067e2e30e74'),('新线双源526.json','cedbf5d01458b5a96b6bff98c65f8cac382ece7bbe70019090dabd279edbb4d7'),('外部计量527.json','bd51d2b05785d6e192d93529a8bcfce7feb15aa1d67c4cd9ce565f667d020785')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 for f,k in read(p/'新线登记526.json')['code'].items():add(f,k)
 job={'待导入/采集任务/terrain-20261227-520/job.json':'2b2a64633a47cd0628d8b9a3cea4f6cb0a9b2714b35bfe5ac31998f8aa5d105c'}
 for k,v in job.items():assert h(d.parent/'路线原料库'/k)==v
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续527.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=148,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单527.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单527.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-527/forward526.py

同文位置 后期/forward526.py

原文 SHA-256 6958caf14d0f4b7d4aead408b029a63bbf6977e693187ed057cf04ddc8d1e248

~~~~~python
"""Freeze new public validation profiles with separate DEMs and the exact same eligible folds."""
from space525 import *
from forward320 import prep320
import engine319
from forward295 import prep295
from forward302 import prep302
from forward287 import curve287,prep287
from forward225 import prep225,predict224
from forward229 import prep229
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
L526='44bd2f138c5c88b595134a796e2847791968fcf0d228fb538e6633d2472f880f'
R526='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
def main(h):
 f=H/'空间登记525.json';assert sha(f)==h
 a=load(f);assert a['design']==sha(H/'设计524.md') and a['code']==sha(H/'space525.py')
 t,s=prep225(T274);l,b=prep229(L526);r,c=prep275(R526);assert s==b==c and a['space']==SPACE140
 pin='e2d552e8090d1de8df983c097ea60614c28fbd274f6086841994483835a6f38c'
 prep287(pin)
 f294='9f6492c7eb57837d1fef556fe200b6da576d367e5c74f0851b6b866e2a59ce62';f301='83d66726756d72ff31e7b00516ec4fdd2accf48afe0eb614a45a0ad2ba26d654'
 ff,sf=prep295(f294);sa,ss=prep302(f301);assert s==sf==ss
 h319='ef2d2ad06c78db94120e072e93d2ab14f88c2d4c0779ca39b3a8a67697ed12e1';adj,hsp=prep320(h319);assert hsp==s
 reg=dict(adj=h319,risk=f294,sam=f301,combo=pin,space=h,weights=[T274,L526,R526],code={k:sha(H/k)for k in ['forward526.py','forward320.py','engine319.py','space525.py','forward295.py','forward302.py','forward287.py','组合登记287.json','forward225.py','forward229.py','forward275.py','engine63.py','input224.py','receipt525.py']})
 f=H/'新线登记526.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in a['rows'].items():
   pt,km,sg=profiles525(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   folds=a['eligibility'][v['family']]['eligible']
   def infer(x,h):
    y=prior224(h[0],'T');seen={'S':y}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for tag,line in [('H',engine319.correction319(x,h,first,km,adj[j][f'319Hs{seed}'])),('F',E.correction63(x,h,first,km,ff[j][f'294Fs{seed}'])),('A',E.correction63(x,h,first,km,sa[j][f'301As{seed}'])),('C',curve287(x,h,first,km,l[j][f'228Ls{seed}'])),('T',first),('L',E.correction63(x,h,y,km,l[j][f'228Ls{seed}'])),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}']))]:
       seen[f'{tag}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'新线剖面526.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'新线冻结526.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'新线双源526.json';write(f2.name,dict(reg=sha(f),files=allfiles))
 print(sha(f2))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-527/fr516.py

同文位置 后期/fr516.py

原文 SHA-256 179d9a2c03f824d7529d24ed4c6ab52ac263379e2f658a04fb55486fe7e7e560

~~~~~python
"""Public GPX in official data.gouv.fr listings. No conversion or derived tracks."""
from us513 import target513
from fetch40 import *
from common87 import index87
ids={'6110db6af270f0303f2f94c2':'LUN','5abca45f88ee3868626482d4':'DOU','69e2cb2eb6c8f312caa21d46':'CLM','5978147da3a72957e0f83664':'GAR'}
def sources():
 assert __debug__ and sha(H/'法国扩展目录159.json')=='57017ee73c1d471f59596e138adfbde4beaf69ddbee16d3ffab5bfeacbf4292c'
 seen={r['来源']for r in index87('资源',147)}|{r['下载地址']for r in index87('路线来源',147)}
 pages={}
 for k,r in load(H/'法国扩展目录159.json').items():
  q=file(T/'terrain-20261226-159',k);assert sha(q)==r['sha']
  for rec in load(q)['data']:
   if rec['id']not in ids:continue
   label=ids[rec['id']]
   assert rec['license']in ['lov2','fr-lo']
   if label in pages:continue
   opts=[v for v in rec['resources'] if 'gpx'in (str(v['format'])+str(v['title'])).lower()]
   docs=[]
   for i,v in enumerate(opts):
    u=v['url'];host=urlsplit(u)
    assert u not in seen and host.scheme=='https'and host.netloc in ['static.data.gouv.fr','opendata.clermontmetropole.eu','data.haute-garonne.fr']and not host.query and not host.fragment
    n=label+str(i)+('.bin' if v['format']=='zip'else '.gpx')
    docs.append(dict(url=u,file=n,ref=rec['page'],name=rec['organization']['name'],license=rec['license'],title=v['title'],catalog=k,sha=r['sha'],id=v['id'],size=v.get('filesize'),checksum=v.get('checksum')))
   pages[label]=docs
 assert {k:len(v)for k,v in pages.items()}==dict(LUN=1,DOU=1,CLM=20,GAR=1)
 return pages
def get(n):
 pages=sources();assert n in (516,517)
 dest=target513(n);f=H/f'原件访问{n}.json';assert not f.exists()and not dest.exists()
 docs=sum([pages[k]for k in (['CLM'] if n==517 else ['LUN','DOU','GAR'])],[])
 print(n,len(docs),[v['file'] for v in docs][:3],flush=True)
 if '--get'not in sys.argv:return
 download(dest,{v['url']:v['file']for v in docs},delay=4.)
 for a in docs:
  raw=file(dest,a['file']);a['body']=None
  if not raw.exists():continue
  if a['checksum']:
   cs=a['checksum'];assert cs['type']=='sha1'and hashlib.sha1(raw.read_bytes()).hexdigest()==cs['value']and raw.stat().st_size==a['size']
  a['body']=sha(raw)
 write(f.name,dict(ref=sha(H/'fr516.py'),docs=docs));print(n,sum(v['body']is not None for v in docs),sha(f),flush=True)
if __name__=='__main__':get(int(sys.argv[1]))
~~~~~

## 早期/采集接续-527/fr518.py

同文位置 后期/fr518.py

原文 SHA-256 3b8894d116d6742f93208ad535bf6e649aa72e41b65645bfd4ef23dc9f22e1e3

~~~~~python
"""Select new publishers from the existing public Geotrek directory, excluding our previous cohorts."""
from us513 import *
import re
def main():
 f=T/'terrain-20261226-129/portals.json';assert f.resolve()==f and web.sha(f)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 prior={urlsplit(t.get('source')or'').hostname for a in H.glob('供给查询*.json')for t in load(a).values()if isinstance(t,dict)}
 pages={}
 for i in (8,20,34,43):
  u=load(f)['features'][i]['properties']['website'].split()[0].replace('http://','https://').rstrip('/')+'/'
  if urlsplit(u).hostname in prior:continue
  assert re.fullmatch(r'<source-url>
  pages['g'+str(i)]=u
 print(len(pages),flush=True)
 if '--get'in sys.argv:
  assert not target513(518).exists()and not (H/'供给查询518.json').exists()
  web.input125=target513
  web.browse134(518,pages)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-527/fr519.py

同文位置 后期/fr519.py

原文 SHA-256 9e4fb6c683a1bbf4b524ea910c6654f08506715dd830e81ff4ba4f9cdb382920

~~~~~python
from us513 import *
import re
def selected():
 pages=load(H/'供给查询518.json');out={}
 for k,nos in [('g8',(306056,254789,310546,8176)),('g20',(3,5,17,23)),('g43',(23598,))]:
  a=pages[k];f=target513(518)/a['file']
  assert f.resolve()==f and web.sha(f)==a['sha']
  g=html.fromstring(f.read_bytes())
  for n in nos:
   path,=set(v for v in g.xpath('//a/@href')if v.startswith('/trek/'+str(n)+'-'))
   assert re.fullmatch('/trek/[-.%a-zA-Z0-9_()]+',path)
   out[k+'s'+str(n)]=urljoin(a['url'],path)
 return out
if __name__=='__main__':
 targets=selected();assert not target513(519).exists()and not(H/'供给查询519.json').exists()
 if '--get'in sys.argv:
  web.input125=target513
  web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
  web.browse134(519,targets)
~~~~~

## 早期/采集接续-527/gis520.py

同文位置 后期/gis520.py

原文 SHA-256 bb43bf93078634e1e04af6f5142143bd165600241981044d438449e0ce15b344

~~~~~python
"""Named public hiking routes. Exclude multi-day compilation and ambiguous sport."""
from fr519 import *
from fetch40 import download,file,sha
from common87 import index87
def select520():
 assert sha(H/'供给查询519.json')=='8bc130515b32924ec16f5523e0a8e8340bee2d427370b8ebae5968a1a5f956a2'
 known=index87('路线来源',147);ids={r['来源编号']for r in known};links={r['下载地址']for r in known}
 out=[];pages=selected()
 for k,v in load(H/'供给查询519.json').items():
  if k in ('g20s17','g43s23598'):continue
  assert v['file']and v['url']==pages[k]
  f=target513(519)/v['file'];assert f.resolve()==f and sha(f)==v['sha']
  g=html.fromstring(f.read_text('utf8'));z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
  u,=set(x for x in g.xpath('//a/@href')if '.gpx'in x)
  ident=k.split('s')[1];fr=k.startswith('g8')
  home='https://admin-pyrenees-orientales.fr/api/fr/treks/'if fr else 'https://gta.torgnon.org/api/it/treks/'
  assert re.fullmatch(re.escape(home+ident+'/')+'[a-z0-9-]{1,80}[.]gpx',u)
  assert '/trek/'+ident+'-'in v['url'] and (re.search('> Rando (pédestre|itinérante) >',z)if fr else 'passeggiata'in z.lower())
  t='Longueur'if fr else 'Distanza';pos='Dénivelé positif'if fr else 'Pendenza positiva';neg='Dénivelé négatif'if fr else 'Pendenza negativa'
  km,up,down=re.search('([0-9,]+)km '+t+r' \+(\d+)m '+pos+r' -(\d+)m '+neg,z).groups()
  name=v['title'].rsplit(' - ',1)[0].strip();assert name in z
  key=('PO66'if fr else 'TOR')+ident
  assert key not in ids and u not in links
  out.append(dict(key=key,title=name,k=k,page=v['url'],sha=v['sha'],link=u,region='FR'if fr else 'IT',length=float(km.replace(',','.'))*1000,up=int(up),down=int(down)))
 assert len(out)==7
 return out
if __name__=='__main__':
 z=select520();print([v['key']for v in z],flush=True)
 if '--get'in sys.argv:
  d=target513(520);assert not d.exists()and not(H/'步道原件520.json').exists()
  download(d,{v['link']:v['key']+'.gpx' for v in z},delay=5.)
  for a in z:
   f=file(d,a['key']+'.gpx');a['body']=sha(f)if f.exists()else None
  write='步道原件520.json';web.write(write,dict(routes=z,script=sha(H/'gis520.py')));print(sha(H/write))
~~~~~

## 早期/采集接续-527/grade527.py

同文位置 后期/grade527.py

原文 SHA-256 6c7514b67f3e92dcc84608d22025b17a638287632db49c23ea8a4e26831efeda

~~~~~python
"""Post-prediction terrain diagnostics only. No published figures used for scoring or eligibility."""
from forward526 import *
from job524 import reader524,lookup524,attribution
from geo58 import axes,measures
from pathlib import Path
from common87 import ground68,score87,direction
def main(lock):
 f=H/'新线双源526.json';assert sha(f)==lock
 res=load(f);f=H/'新线登记526.json';assert sha(f)==res['reg']
 plan=load(f);f=H/'空间登记525.json';assert sha(f)==plan['space']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f)
 data=[];ref=[];obs=[];baselines={};peaks={};summ=[]
 meta=load(H/'步道原件520.json');assert sha(H/'步道原件520.json')=='ec127c27492b3d42b9a8b036fa642119f30e1ce015ec238e71d42b9a1630f83b'
 pubvals={v['key']:v for v in meta['routes']if v['body']};assert set(pubvals)==set(spec['rows'])
 surfaces=set(v['路径']for r in spec['rows'].values()for v in r['surface'].values());assert len(surfaces)==1
 src=S.locate(next(iter(surfaces)));grid=reader524(src)
 for key,r in spec['rows'].items():
  pts,km,seg=profiles525(r);axis=axes(seg,km)
  z=lookup524(grid,pts);credit=attribution
  assert len(z)==len(pts)and np.isfinite(z).all()and z.min()>0 and z.max()<5000
  v=pubvals[key];pub,up,down=v['length']*.001,v['up'],v['down']
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,pub_down=down,begin=z[0],end=z[-1],asc_delta=u-up,desc_delta=d-down,credit=credit))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'新线冻结526.csv'))}
  with np.load(H/(lab+'新线剖面526.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_plus=data1['up']-pubvals[k]['up'],vs_minus=data1['down']-pubvals[k]['down'],vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'STLRCFAH':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4321='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3','vs_plus','vs_minus','vs_pub2','vs_pub3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m!='S':
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    if m in 'HR':print(lab,k,m,len(vals),np.round([a['pct'],a['up'],a['down'],a['km2'],a['km3']],3),flush=True)
    summ.append(a)
 decisions=[]
 for lab in LAB142:
  for seed in S141:
   vals=[]
   for k in baselines:
    section=[r for r in obs if r['lab']==lab and r['key']==k and r['method']=='H'and r['tag'].endswith(str(seed))]
    if not section:continue
    ctrl=[table[lab,k,'R'+v['tag'][1:]]for v in section]
    diff=[v['E']-c['E']for v,c in zip(section,ctrl)]
    d3=[(abs(v['vs_ref3'])-abs(c['vs_ref3']))/baselines[k][2] for v,c in zip(section,ctrl)]
    vals.append([np.median(diff),np.mean(diff),np.mean(d3)])
   n=len(vals);assert n in (0,3)
   wins=sum(float(x[0])<0 for x in vals)
   delta,err3=np.mean(vals,0)[1:]if n else (None,None)
   decisions.append(dict(lab=lab,seed=seed,total=n,wins=wins,delta=delta,dist=err3,support=int(wins>=2 and delta<0 and err3<=0)))
   print(lab,seed,wins,delta,err3)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ),('判定',decisions)]:
  k='外部汇总527.csv'if name=='汇总'else '外部'+name+'527.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'外部计量527.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade527.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='H'for r in summ),support=all(x['support']for x in decisions if x['lab']=='JAXA'),input=sha(H/'job524.py'),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-527/inspect524.py

同文位置 后期/inspect524.py

原文 SHA-256 5b5c242d14e029eabd5ce857fe082ec1b77263f047a3013ec68942bfc421cc93

~~~~~python
"""Inspect the licensor's files in memory without creating any duplicate archive or unpack tree."""
from tin523 import *
from io import BytesIO
from PIL import Image
sys.path.append(str(H/'pdf-lib'))
from pypdf import PdfReader
def inspect():
 doc=load(H/'意大利整包523.json');assert doc['body']==sha(B)and sha(H/'range524.py')==doc['script'] and sha(H/'意大利图幅523.json')==doc['receipt']
 with zipfile.ZipFile(B,'r')as z:
  print(doc['entries'])
  for info in z.infolist():
   if info.filename.lower().endswith('.tif'):
    with Image.open(BytesIO(z.read(info))) as im:
     print(im.size,im.mode,[(k,im.tag_v2.get(k))for k in [33550,33922,34735,42113,34264]])
   if info.filename.lower().endswith('.pdf'):
    pdf=PdfReader(BytesIO(z.read(info)))
    lines=[' '.join(x.extract_text().split())for x in pdf.pages]
    print(len(lines),lines[0][:590])
    for n,t in enumerate(lines):
     hits=re.findall(r'.{0,90}(?:Aosta|ASTER|ALOS|SRTM|AW3D|JAXA|NASA|elevation void|remote sensing|Copernicus).{0,100}',t,re.I)
     if hits:print(n,hits[:5])
if __name__=='__main__':inspect()
~~~~~

## 早期/采集接续-527/it521.py

同文位置 后期/it521.py

原文 SHA-256 79ec5c5b4b7909369503baf7303d1a6355f9c5d107e37af454405049b116ff77

~~~~~python
from us513 import *
if __name__=='__main__':
 pages={'r':'https://geoportale.regione.vda.it/','t':'https://tinitaly.pi.ingv.it/','s':'https://www.regione.vda.it/territorio/','o':'https://dati.regione.vda.it/'}
 assert not target513(521).exists()and not (H/'供给查询521.json').exists()
 web.input125=target513
 if '--get'in sys.argv:web.browse134(521,pages)
~~~~~

## 早期/采集接续-527/it522.py

同文位置 后期/it522.py

原文 SHA-256 5fa3b941e42a09614fb8b756a22d51fd7be4a089367a3353bac543024fde9271

~~~~~python
from us513 import *
def sites():
 doc=load(H/'供给查询521.json');out={}
 for k,links in [('r',['download/','dati-nuovi/']),('t',['wcs_service.html','Download_Area1_1.html'])]:
  v=doc[k];p=target513(521)/v['file'];assert v['sha']==web.sha(p) and p.resolve()==p
  urls={urljoin(v['url'],a)for a in html.fromstring(p.read_bytes()).xpath('//a/@href')}
  for i,r in enumerate(links):
   link=v['url']+r;assert link in urls;out[k+str(i)]=link
 return out
if __name__=='__main__':
 assert not target513(522).exists()and not (H/'供给查询522.json').exists()
 web.input125=target513;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 if '--get'in sys.argv:web.browse134(522,sites())
~~~~~

## 早期/采集接续-527/job524.py

同文位置 后期/job524.py

原文 SHA-256 40fb62ddd35772881cc5079f672094e86ddc090aced7d5f73b84fa5c0d6e2740

~~~~~python
from tin523 import *
from PIL import Image
from io import BytesIO
attribution='Tarquini S., Isola I., Favalli M., Battistini A., Dotta G. (2023). TINITALY, a digital elevation model of Italy with a 10 meters cell size (Version 1.1). Istituto Nazionale di Geofisica e Vulcanologia (INGV). https://doi.org/10.13127/tinitaly/1.1 CC BY 4.0 https://creativecommons.org/licenses/by/4.0/'
def reader524(path):
 meta=load(H/'意大利整包523.json')
 assert sha(H/'意大利整包523.json')=='7ccc2860121b74c39be62464e9835b8e0d3802ec6278032d3a6b60947471664e' and path.resolve()==path and sha(path)==meta['body']
 with zipfile.ZipFile(path)as arc:
  assert {v.filename:v.file_size for v in arc.infolist()}==meta['entries']
  with Image.open(BytesIO(arc.read('w50535_s10/w50535_s10.tif')))as im:
   assert im.size==(5010,4505)and im.mode=='F'and im.tag_v2[33550]==(10.,10.,0.) and im.tag_v2[33922]==(0.,0.,0.,349950.,5095000.,0.)and im.tag_v2[42113]=='-9999'and im.tag_v2.get(34264)is None
   t=im.tag_v2[34735]
   keys={t[k]:t[k+1:k+4]for k in range(4,len(t),4)}
   assert keys[3072]==(0,1,32632)and keys[1025]==(0,1,1)and keys[3076]==(0,1,9001)
   return np.array(im)
def lookup524(grid,xy):
 tr=pyproj.Transformer.from_crs(4326,32632,always_xy=True)
 x,y=tr.transform(*xy.T);c=(x-349950)/10-.5;r=(5095000-y)/10-.5
 j=np.floor(c).astype(int);i=np.floor(r).astype(int)
 assert i.min()>=0 and j.min()>=0 and i.max()+1<grid.shape[0]and j.max()+1<grid.shape[1]
 v=grid[i[:,None]+[0,1,0,1],j[:,None]+[0,0,1,1]]
 assert np.isfinite(v).all() and v.min()>0 and v.max()<5000
 a,b=r-i,c-j
 w=np.column_stack(((1-a)*(1-b),a*(1-b),(1-a)*b,a*b))
 np.testing.assert_allclose(w.sum(1),1.,atol=1.e-12,rtol=0)
 return (v*w).sum(1)
def task():
 items=[];grid=reader524(B)
 docs=load(H/'供给查询519.json');index={a['key']:a for a in select520()}
 for a,f,xy,q,km,pt,u in routes():
  k=a['key'];assert index[k]=={m:v for m,v in a.items()if m!='body'}
  src=target513(519)/docs[a['k']]['file'];assert sha(src)==a['sha']
  g=html.fromstring(src.read_text('utf8'));z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
  text=re.search(r'[\d,]+km Distanza \+\d+m Pendenza positiva -\d+m Pendenza negativa',z).group()
  sport=re.search(r'.{0,25}passeggiata.{0,35}',z,re.I).group()
  form=re.search(r'Pendenza negativa (Andata e ritorno|Anello) Tipo de gara',z).group(1)
  assert a['title']in z and form==('Anello'if k=='TOR5'else 'Andata e ritorno')
  vals=lookup524(grid,np.vstack((xy,q)))
  assert len(vals)==len(xy)+len(q) and np.isfinite(vals).all()
  note='Geotrek 官方徒步线路 / '+form+' / '+text
  if k=='TOR23':note+='。原件首尾直距约 4110 米，与往返说明不符。按原件保留，不补画返程。'
  refs=[dict(文件=B.name,SHA256=sha(B),来源=u,发布机构='INGV',产品='TINITALY',地区='意大利',批次='1.1-10m',关联依据=attribution+'。原始压缩包，w50535_s10，EPSG:32632，格距 10 米。无变更。已核原点和加密点四邻，区域汇编资料，仅供外部对照。')]
  ev=dict(来源=a['page'],页面摘要=a['sha'],摘录=' / '.join([a['title'],sport,form,text]))
  items.append(dict(来源类型='公共步道',来源编号=k,年份=None,年份依据='公共步道无赛事届次',赛事或发布机构='Commune de Torgnon',组别或线路=a['title'],国家或地区='意大利',运动类型='徒步',运动依据=sport,来源页=a['page'],下载地址=a['link'],文件=f.name,SHA256=sha(f),已核对=True,证据=[ev],补充证据=note,独立测绘=refs))
  print(k,len(vals),text,flush=True)
 assert len(items)==3
 j=G/'job.json';assert j.resolve()==j
 data=dict(items=items)
 payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert digest==sys.argv[1]and not j.exists()
  with j.open('xb')as stream:stream.write(payload)
  assert sha(j)==digest and load(j)==data
 print(digest)
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-527/public515.py

同文位置 后期/public515.py

原文 SHA-256 42cb60e8fc073dac0692bf7db485313c0d48b096289dd730d12839f6adc664bf

~~~~~python
from us513 import *
import requests,urllib.robotparser as rp,time,re
def readfile():
 a=load(H/'供给查询513.json')['t0'];g=target513(513)/a['file']
 assert g.resolve()==g and web.sha(g)==a['sha']
 pg=html.fromstring(g.read_bytes())
 u,=[x.get('href')for x in pg.xpath('//a[@href]')if 'Course Map (GPX)'in x.text_content()]
 assert re.fullmatch('<source-url>
 assert not target513(515).exists()and not (H/'供给查询515.json').exists()
 note=dict(source=u,ref=a['sha'],script=web.sha(H/'public515.py'))
 try:
  with requests.Session()as s:
   s.auth=lambda r:r
   with s.get('https://drive.google.com/robots.txt',allow_redirects=False,timeout=(10,25))as r:
    note['rules']=r.status_code
    if r.status_code not in [200,404]:note['stop']='rules';return
    bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
   if not bot.can_fetch('*',u):note['stop']='disallowed';return
   time.sleep(max(3.,bot.crawl_delay('*')or 0.))
   with s.get(u,stream=True,allow_redirects=False,timeout=(10,35))as r:
    note['status']=r.status_code
    if r.status_code!=200 or 'html'not in r.headers.get('Content-Type',''):note['stop']='http';return
    b=r.raw.read(2000001,decode_content=True);assert len(b)<2000001
    h=html.fromstring(b);title=' '.join(h.xpath('//title/text()'))
    if not re.search(r'[.]gpx',title,re.I):note['stop']='not published GPX';return
    note['title']=title[:110];note['public_direct']=len([x for x in h.xpath('//a/@href')if 'download'in x and x.startswith('https://')])
 finally:
  web.write('供给查询515.json',dict(t0=note));print({k:v for k,v in note.items()if k not in ('source','ref','script')})
if __name__=='__main__':readfile()
~~~~~

## 早期/采集接续-527/range523.py

同文位置 后期/range523.py

原文 SHA-256 c36b003ebd552c3e22c3c9d22c0f913541db264047a41a863603d4d7ad3e3e8a

~~~~~python
from tin523 import *
def complete():
 assert __debug__ and sha(H/'意大利图幅523.json')=='70c105068e2d2125778284d69daf74f87956f14fd15c526ae8010d63cb1de7be'
 meta=load(H/'意大利图幅523.json');u=meta['source'];size=int(meta['size']);assert u==next(routes())[-1]and size==63336821
 q=B.with_suffix('.part');assert q.resolve()==q and q.is_file()and not B.exists()
 log=H/'意大利续取523.jsonl';assert log.resolve()==log
 start=meta['partial']
 if log.exists():
  for line in log.read_text('utf8').splitlines():
   v=json.loads(line)
   if v.get('ok'):assert v['offset']==start;start=v['end']+1
 assert start==q.stat().st_size
 s=requests.Session();s.auth=lambda r:r
 with s.get('https://tinitaly.pi.ingv.it/robots.txt',timeout=(12,45),allow_redirects=False)as r:
  assert r.status_code in [200,404];bot=rp.RobotFileParser()
  bot.parse(r.text.splitlines()if r.status_code==200 else []);assert bot.can_fetch('*',u)
 while start<size:
  low=start-65536;high=min(size,start+4194304)-1
  with q.open('rb')as f:f.seek(low);prefix=f.read()
  assert len(prefix)==65536
  note=dict(offset=start,end=high,old=sha(q),script=sha(H/'range523.py'))
  time.sleep(max(4.,bot.crawl_delay('*')or 0.))
  try:
   with s.get(u,headers={'Range':f'bytes={low}-{high}','Accept-Encoding':'identity'},allow_redirects=False,stream=True,timeout=(20,100))as r:
    note.update(status=r.status_code,content=r.headers.get('Content-Range'),etag=r.headers.get('ETag'))
    assert r.status_code==206 and note['content']==f'bytes {low}-{high}/{size}'
    data=r.raw.read(high-low+2,decode_content=False)
    assert len(data)==high-low+1 and data.startswith(prefix)
   assert sha(q)==note['old']
   with q.open('ab')as f:f.write(data[len(prefix):])
   start=high+1;assert q.stat().st_size==start
   note.update(ok=True,new=sha(q))
  except Exception as e:note['error']=type(e).__name__
  with log.open('a',encoding='utf8')as dest:dest.write(json.dumps(note)+'\n')
  print(note.get('status'),note.get('content'),note.get('error','passed'),flush=True)
  if not note.get('ok'):return
 with zipfile.ZipFile(q)as z:
  assert len(z.namelist())<100 and sum(v.file_size for v in z.infolist())<=300000000 and z.testzip()is None
  entries={v.filename:v.file_size for v in z.infolist()}
 assert not B.exists();q.rename(B)
 f='意大利整包523.json';write(f,dict(receipt=sha(H/'意大利图幅523.json'),script=sha(H/'range523.py'),log=sha(log),body=sha(B),entries=entries,source=u))
 print(entries,sha(H/f))
if __name__=='__main__':complete()
~~~~~

## 早期/采集接续-527/range524.py

同文位置 后期/range524.py

原文 SHA-256 7b73e068166aec92a774cf4068edc06fbb8f2b35127087ced50b0d440c6611cd

~~~~~python
from tin523 import *
import os
def complete():
 assert __debug__ and sha(H/'意大利图幅523.json')=='70c105068e2d2125778284d69daf74f87956f14fd15c526ae8010d63cb1de7be'
 meta=load(H/'意大利图幅523.json');u=meta['source'];size=int(meta['size']);assert u==next(routes())[-1]and size==63336821
 q=B.with_suffix('.part');assert q.resolve()==q and q.is_file()and not B.exists()
 log=H/'意大利续取523.jsonl';assert log.resolve()==log
 start=meta['partial']
 if log.exists():
  for line in log.read_text('utf8').splitlines():
   v=json.loads(line)
   if v.get('ok'):assert v['offset']==start;start=v['end']+1
 etag='"12ee106-3c67175-60aab6676a1c0"'
 assert start==q.stat().st_size and sha(q)==v.get('new',v['old'])
 s=requests.Session();s.auth=lambda r:r
 with s.get('https://tinitaly.pi.ingv.it/robots.txt',timeout=(12,45),allow_redirects=False)as r:
  assert r.status_code in [200,404];bot=rp.RobotFileParser()
  bot.parse(r.text.splitlines()if r.status_code==200 else []);assert bot.can_fetch('*',u)
 while start<size:
  low=start-65536;high=min(size,start+2097152)-1
  with q.open('rb')as f:f.seek(low);prefix=f.read()
  assert len(prefix)==65536
  initial=start
  note=dict(offset=start,end=high,old=sha(q),script=sha(H/'range524.py'))
  time.sleep(max(4.,bot.crawl_delay('*')or 0.))
  try:
   with s.get(u,headers={'Range':f'bytes={low}-{high}','Accept-Encoding':'identity','If-Range':etag},allow_redirects=False,stream=True,timeout=(20,100))as r:
    note.update(status=r.status_code,content=r.headers.get('Content-Range'),etag=r.headers.get('ETag'))
    assert r.status_code==206 and note['content']==f'bytes {low}-{high}/{size}'
    assert note['etag']==etag and int(r.headers['Content-Length'])==high-low+1
    it=r.iter_content(65536)
    p=next(it)
    note.update(prefix_bytes=len(p),matched=p==prefix)
    assert p==prefix
    for chunk in it:
     assert len(chunk)==min(65536,high+1-start)and q.stat().st_size==start
     with q.open('ab')as f:f.write(chunk);f.flush();os.fsync(f.fileno())
     start+=len(chunk)
    assert start==high+1
  except Exception as e:note['error']=type(e).__name__
  assert q.stat().st_size==start
  note.update(ok=start>initial,end=start-1,new=sha(q))
  with log.open('a',encoding='utf8')as dest:dest.write(json.dumps(note)+'\n')
  print(note.get('status'),note.get('content'),note.get('error','passed'),start,flush=True)
  if not note['ok']or(note.get('error')and note['error']not in ['ConnectionError','ReadTimeout','ChunkedEncodingError']):return
 with zipfile.ZipFile(q)as z:
  assert len(z.namelist())<100 and sum(v.file_size for v in z.infolist())<=300000000 and z.testzip()is None
  entries={v.filename:v.file_size for v in z.infolist()}
 assert not B.exists();q.rename(B)
 f='意大利整包523.json';write(f,dict(receipt=sha(H/'意大利图幅523.json'),script=sha(H/'range524.py'),log=sha(log),body=sha(B),entries=entries,source=u))
 print(entries,sha(H/f))
if __name__=='__main__':complete()
~~~~~

## 早期/采集接续-527/receipt525.py

同文位置 后期/receipt525.py

原文 SHA-256 be189c2ef6693f56f55ea738162172f723446f2d13fd31b2b5fc1760ae3b51aa

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from us513 import target513
def source525(stage,number,h):
 f=target513(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={520:3}[number]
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
    assert a['产品']=='TINITALY' and a['发布机构']=='INGV'
    label='w50535'
    assert label not in sur
    sur[label]=a
  need={z['SHA256'] if 'SHA256'in z else assets[z['资源路径']]['SHA256']for z in q['独立测绘']}
  assert need=={v['SHA256'] for v in sur.values()}and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
  k=q['来源编号'];group='TORGNON'
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt525.py'))
 dest=H/f'新增核查525_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source525(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-527/space525.py

同文位置 后期/space525.py

原文 SHA-256 36451f85c80356c428b01a06c739de8822879cbb3672f2307721b360088d2658

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt525 import *
from windows68 import cart,code68,cKDTree
def profiles525(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left):
 inputs={};rows={}
 for n,key in [(520,left)]:
  f=H/f'新增核查525_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt525.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==3
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles525(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 source={'TORGNON':{'Commune de Torgnon','Torgnon'}}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if old[i]['source']in source[k]or allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or any(u in old[i]['key'].lower()for u in ['torgnon'])}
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
  ids=[]
  for j,z in enumerate(spec['splits'][:10]):
   tr=[i for i in z['train']if i not in skip]
   if blocked[label]&{old[i]['group']for i in tr}:continue
   ids.append(j)
  allowed[label]=dict(eligible=ids,cluster=sorted(extra[label]),blocked=sorted(blocked[label]),gap=nearest[label])
  print(label,ids,round(nearest[label]),len(blocked[label]),sorted(extra[label]),flush=True)
 out=dict(rows=rows,design=sha(H/'设计524.md'),code=sha(H/'space525.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记525.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-527/tin523.py

同文位置 后期/tin523.py

原文 SHA-256 85c0c01c8a91ba66d11820c4e14ce2ef39345278b5e25132e0aa6230ebbc60b5

~~~~~python
"""Fetch only a public INGV catalogue tile, no subsetting service and no coordinate upload."""
from gis520 import *
from input224 import *
from lxml import etree as xml
import time,requests,urllib.robotparser as rp,zipfile
sys.path.append(str(H.parent/'terrain-china/deps'))
import pyproj
pyproj.network.set_network_enabled(False)
G=target513(520)
B=G/'w50535_s10.zip'
def routes():
 assert sha(H/'步道原件520.json')=='ec127c27492b3d42b9a8b036fa642119f30e1ce015ec238e71d42b9a1630f83b'
 info=load(H/'步道原件520.json')
 assert info['script']==sha(H/'gis520.py')
 src=load(H/'供给查询522.json')['t1'];c=target513(522)/src['file']
 assert c.resolve()==c and src['sha']==web.sha(c)=='d1f18728f9ba8788b6f6cca3dd45a64060d8f1490133781067b110667dbac4ae'
 assert src['url']=='https://tinitaly.pi.ingv.it/Download_Area1_1.html'and 'CC BY 4.0'in c.read_text('utf8')
 urls={urljoin(src['url'],v)for v in html.fromstring(c.read_bytes()).xpath('//area/@href')}
 u='https://tinitaly.pi.ingv.it/data_1.1/w50535_s10/w50535_s10.zip'
 assert u in urls and B.resolve()==B
 tr=pyproj.Transformer.from_crs(4326,32632,always_xy=True)
 for a in info['routes']:
  if not a['body']:continue
  assert a['region']=='IT'
  f=file(G,a['key']+'.gpx');assert sha(f)==a['body']
  doc=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False));name,=doc.findall('.//{*}trk/{*}name')
  assert name.text=='[Trek] '+a['title']and len(doc.findall('.//{*}trkseg'))==1
  xy=np.array([[float(v.get(k))for k in ['lon','lat']]for v in doc.findall('.//{*}trkpt')])
  q,km=lib.points(f);full=np.vstack((xy,q))
  assert not exclusion68(full).any()
  pt=np.column_stack(tr.transform(*full.T));assert ((pt>[350010,5050010])&(pt<[399990,5099990])).all()
  yield a,f,xy,q,km,pt,u
def get():
 cases=list(routes());assert len(cases)==3
 u=cases[0][-1]
 for a,f,xy,q,km,pt,_ in cases:print(a['key'],len(xy),len(q),km,a['length']*.001,np.linalg.norm(pt[0]-pt[len(xy)-1]),flush=True)
 assert not (H/'意大利图幅523.json').exists()
 assert u not in {r['来源']for r in index87('资源',147)}and not next(T.glob('terrain-*/'+B.name),None)
 if '--get'not in sys.argv:return
 rec=dict(source=u,script=sha(H/'tin523.py'),catalog=sha(H/'供给查询522.json'))
 tmp=B.with_suffix('.part')
 assert not tmp.exists()and tmp.resolve()==tmp and not B.exists()
 try:
  s=requests.Session();s.auth=lambda x:x
  with s.get('https://tinitaly.pi.ingv.it/robots.txt',timeout=(10,35),allow_redirects=False)as r:
   rec['rules']=r.status_code;assert r.status_code in (200,404)
   bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
   assert bot.can_fetch('*',u)
  time.sleep(max(5.,bot.crawl_delay('*')or 0.))
  with s.get(u,stream=True,allow_redirects=False,timeout=(15,120))as r:
   rec.update(status=r.status_code,size=r.headers.get('Content-Length'),mime=r.headers.get('Content-Type'))
   print(rec['status'],rec['size'],rec['mime'],flush=True);assert r.status_code==200
   assert int(rec['size']or 0)<170000000
   with tmp.open('xb')as out:
    for i,b in enumerate(r.iter_content(256*1024)):
     if i==0:assert b[:4]==b'PK\x03\x04'
     out.write(b);assert out.tell()<170000000
     if i%32==0:print('read',out.tell(),flush=True)
  with zipfile.ZipFile(tmp,'r')as z:
   assert len(z.namelist())<100 and sum(r.file_size for r in z.infolist())<=300000000 and z.testzip()is None
   rec['entries']={x.filename:x.file_size for x in z.infolist()}
  assert not B.exists();tmp.rename(B);rec['body']=sha(B)
 except Exception as exc:rec.update(error=type(exc).__name__,partial=tmp.stat().st_size if tmp.exists()else 0)
 n='意大利图幅523.json';write(n,rec);print(rec,sha(H/n))
if __name__=='__main__':get()
~~~~~

## 早期/采集接续-527/us511.py

同文位置 后期/us511.py

原文 SHA-256 5b72a40b3276c45f9362a14ea9ca4adec79d772d9ab2d474a3038961a4089616

~~~~~python
from sw487 import *
if __name__=='__main__':
 sites=['www.dcrr.net','www.badtothebone.biz','www.extremetrail.com','www.vhtrc.net','www.fingerlakesrunners.org','www.patrun.org','www.pretzelcitysports.com','www.broadstreetrun.com','www.massultra.com','www.tarc.org','www.trailanimals.com','www.wapacktrailrace.com','www.wapack.org','www.rocketracers.org','www.empireonerunningclub.org','www.wny-ultra.com','www.virginiaultrarunning.com','www.southmountainrunners.org','www.njtrailseries.com','www.pctrailruns.com']
 start397(511,{f'n{i}':'https://'+s+'/'for i,s in enumerate(sites)})
~~~~~

## 早期/采集接续-527/us512.py

同文位置 后期/us512.py

原文 SHA-256 dc14d32dae9ee3284e6e221d29edb6f69523845223762a8fa042da81e453a0a8

~~~~~python
from sw488 import *
if __name__=='__main__':
 web.input125=target397
 targets={}
 for key,link in [('n10','https://www.trailanimals.com/events')]:
  q=load(H/'供给查询511.json')[key];f=target397(511)/q['file']
  assert f.resolve()==f and web.sha(f)==q['sha']and link in html.fromstring(f.read_bytes()).xpath('//a/@href')
  u=urljoin(q['url'],link);assert u.startswith(q['url'])
  targets[key]=u
 assert not target397(512).exists()and not (H/'供给查询512.json').exists()
 if '--get'in sys.argv:web.browse134(512,targets)
~~~~~

## 早期/采集接续-527/us513.py

同文位置 后期/us513.py

原文 SHA-256 52bae270ce0eb42425095d53b719f9ec9939502e153a81bfa4d805557a3521dd

~~~~~python
from sw488 import *
from concurrent.futures import ThreadPoolExecutor
def target513(n):
 assert 513<=n<=540
 dst=T/f'terrain-20261227-{n}';assert dst.resolve()==dst and dst.parent==T and not dst.is_junction()
 return dst
if __name__=='__main__':
 a=load(H/'供给查询512.json')['n10'];f=target397(512)/a['file']
 assert f.resolve()==f and web.sha(f)==a['sha']and a['url']=='https://www.trailanimals.com/events'
 links=list(dict.fromkeys(x for x in html.fromstring(f.read_bytes()).xpath('//a/@href') if x.startswith('https://www.trailanimals.com/tarc')))
 assert len(links)==11 and not target513(513).exists()and not (H/'供给查询513.json').exists()
 if '--get'in sys.argv:
  web.input125=target513
  web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
  web.browse134(513,{f't{i}':x for i,x in enumerate(links)})
~~~~~

## 早期/采集接续-527/us514.py

同文位置 后期/us514.py

原文 SHA-256 fa0feb47edef7f88a1dfeed89cfa1c3bb84230b2ac0790b3bc36c0c2b09b0ab0

~~~~~python
from us513 import *
if __name__=='__main__':
 docs=load(H/'供给查询513.json');targets={}
 for k,domain in [('t6','www.viewgpx.com'),('t8','ridewithgps.com'),('t5','www.plotaroute.com')]:
  m=docs[k];f=target513(513)/m['file']
  assert f.resolve()==f and web.sha(f)==m['sha']
  links=html.fromstring(f.read_bytes()).xpath('//a/@href')
  for i,u in enumerate(dict.fromkeys(x for x in links if x.startswith('https://'+domain+'/'))):targets[k+'x'+str(i)]=u
 assert len(targets)==4 and not target513(514).exists()and not (H/'供给查询514.json').exists()
 if '--get'in sys.argv:
  web.input125=target513
  web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
  web.browse134(514,targets)
~~~~~

## 早期/采集接续-540/ahp537.py

同文位置 后期/ahp537.py

原文 SHA-256 c617e1cd9afb567da94fb837e93e114af4fb40b1c7509e2b898b06f49e6188ce

~~~~~python
"""Preflight for public Alpes-de-Haute-Provence routes. Only indexed public data and official grid identifiers."""
from input224 import *
from us513 import target513
from common87 import S,index87,registry87,ROOT87
from lxml import etree
from rasters214 import validate108,url108
import rasters214 as engine
from fetch40 import T,file
G=target513(537)
def sources():
 k='法国测绘库存95.csv';n='尺度覆盖70.csv'
 assert sha(H/k)=='7982f124d8357ae4461503c8dd37d44af2536e8a4d192e1a3d17275e86a9cdb4'
 assert sha(H/n)=='a98279c7b1b46fb17ab42f00011e180e960f54e3c66f955e9c74e32ea8a552ed'
 candidates={r['key']:r for r in read(H/k)if r['source']=='AHP'and r['hard']=='1'and r['level']=='常规'and float(r['km'])<10}
 info={r['key']:r for r in read(H/n)if r['key']in candidates}
 assert len(info)==len(candidates)==9
 routes={r['版本ID']:r for r in index87('路线分类',148)}
 indexes={r['版本ID']:r for r in index87('路线来源',148)}
 links=defaultdict(list);a={r['路径']:r for r in index87('资源',148)}
 for r in index87('路线资源',148):links[r['版本ID']].append(r)
 spec,pts,skip=layout224()
 for key,v in sorted(candidates.items()):
  i=int(v['i']);sid=v['version'];r=routes[sid];s=indexes[sid];old=info[key]
  assert i not in skip and spec['rows'][i]['key']==key==s['来源编号'] and r['来源类型']=='公共步道'and r['国家或地区']=='法国'
  assert r['赛事或发布机构']=='Alpes-de-Haute-Provence'and v['version']==old['version']and old['evidence']=='points'and old['result']=='matched'
  assert not s['来源页'] and s['下载地址'].startswith('https://admin.rando-alpes-haute-provence.fr/api/fr/treks/'+key[3:]+'/') and s['下载地址'].endswith('.gpx')
  f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']==s['路线摘要']
  kinds=set();back={}
  for rel in links[sid]:
   p=rel['资源路径'];z=a[p];kinds.add(z['类别'])
   assert rel['资源摘要']==z['SHA256']and rel['路线摘要']==r['SHA256']
   if z['类别']=='独立测绘'and z['产品']!='RGE-ALTI':
    assert z['产品']=='高程服务'and sha(S.locate(p))==z['SHA256']
    back[p]=z['SHA256']
  assert {'独立测绘','JAXA','NASA'}<=kinds
  xy=np.array([(float(u.attrib['lon']),float(u.attrib['lat'])) for u in etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).findall('.//{*}trkpt')])
  q,km=lib.points(f)
  assert abs(km-float(v['km']))<1e-6 and q[::2].shape==pts[i].shape and np.max(abs(q[::2]-pts[i]))<1e-8,(key,km,v['km'],q.shape,pts[i].shape)
  assert not exclusion68(np.vstack([xy,q])).any()
  tiles=set()
  def lookup(x,y):
   tiles.add(f'{x}_{y}');return np.zeros((512,512))
  lib.raster(np.vstack([xy,q]),'FR',lookup)
  assert set(v['need'].split('/') if v['need']else [])<=tiles,(key,tiles,v['need'])
  yield dict(key=key,i=i,sid=sid,sha=r['SHA256'],route=r['路线ID'],km=km,raw=len(xy),n=len(q),level=v['level'],hard=v['hard'],tiles=sorted(tiles),points=back),r,s,xy,q
def plan():
 pool=registry87(148);rows=[r for r,*_ in sources()];urls={};todo=[];reused={}
 assert len([r for r in rows if r['level']=='常规' and r['km']<10])==9
 for k in sorted(set.union(*(set(r['tiles'])for r in rows))):
  url=url108(k);urls[k]=url
  if ('FR',k)in pool:
   q=pool['FR',k];assert q['来源']==url and sha(S.locate(q['路径']))==q['SHA256'];reused[k]=q['SHA256'];continue
  dest=G/('rgealti_512_'+k+'.bin')
  assert dest.resolve()==dest and not any(f.parent!=G for f in T.glob('terrain-*/'+dest.name))
  if dest.exists():validate108(dest.read_bytes());continue
  todo.append((k,537,url,dest))
 rec=dict(version=ROOT87,rows=rows,urls=urls,reused=reused,design=sha(H/'设计537.md'),script=sha(H/'ahp537.py'),engine=sha(H/'rasters214.py'),space=SPACE140)
 path=H/'困难补测537.json'
 if not path.exists():write(path.name,rec)
 assert load(path)==rec
 print(len(rows),len(urls),len(reused),len(todo),sum(r['raw']for r in rows),sum(r['n']for r in rows),sha(path),flush=True)
 if '--get'in sys.argv:
  assert sha(path)==sys.argv[1]
  if not G.exists():G.mkdir()
  assert G.resolve()==G and G.parent==T
  engine.plan108=lambda nums:todo
  engine.run108([537],'537a')
if __name__=='__main__':plan()
~~~~~

## 早期/采集接续-540/audit535.py

同文位置 后期/audit535.py

原文 SHA-256 7aaa910dce7512575970a032c90162c35a4e8eefb72b07f029ea641495535f32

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
def main(key):
 m=unpack('西北计量535.json',key);check('grade535.py',m['code'])
 src=unpack('新线双源534.json',m['lock']);reg=unpack('新线登记534.json',src['reg'])
 loc=unpack('空间登记533.json',reg['space'])
 check('设计533.md',loc['design']);check('space533.py',loc['code'])
 assert len(loc['rows'])==m['count']==6 and m['comparison']in (0,6) and not m['formal']
 seen=set()
 for k,v in loc['inputs'].items():
  info=unpack(k,v);assert info['stage'] ==149;check('receipt533.py',info['code'])
  for lab,x in info['rows'].items():
   assert loc['rows'][lab]==x and x['raw']not in seen
   seen.add(x['raw'])
   assert len(x['surface'])>0 and {z['类别']for z in x['dem'].values()}=={'JAXA','NASA'}
 assert len(seen)==6
 entry=loc['eligibility']['VCO'];folds=entry['eligible']
 assert len(set(folds))==len(folds) and set(folds)<=set(range(10))
 assert entry['gap']>0 and all(i>=0 for i in folds)
 count=6*(1+24*len(folds))
 refs={(v['key'],v['scale']):v for v in read('西北测绘535.csv')};assert len(refs)==18
 obs=read('西北逐次535.csv');assert len(obs)==2*count
 err=0.;calls=0
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'新线剖面534.npz'),allow_pickle=False)as a:
   assert len(a.files)==count
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    assert q['family']=='VCO'
    if tag!='S':
     arm,index,seed=tag.split('_');assert arm in ('C','T','R','L','F','A','H','P')and int(index)in folds and int(seed)in (4231,4321,4379)
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    if tag.startswith('C'):calls+=1
 for r in read('西北汇总535.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']!='S':
   assert all(abs(float(r['med'+s])-np.median([float(t['pct'])for t in a if t['tag'].endswith(s)]))<1e-8 for s in ['4231','4321','4379'])
 for r in refs.values():
  err=max(err,abs(float(r['end'])-float(r['begin'])-float(r['up'])+float(r['down'])))
 assert err<1.e-6 and calls==36*len(folds)
 check('job530.py',m['input'])
 dec=read('西北判定535.csv');assert len(dec)==6
 assert m['support']==all(int(v['support'])for v in dec if v['lab']=='JAXA')
 for rec in dec:
  old={(r['key'],r['tag']):r for r in obs if r['lab']==rec['lab']}
  diffs=[];wins=0;travel=[]
  for k in loc['rows']:
   diff=[]
   for j in folds:
    h,r=[old[k,t+'_'+str(j)+'_'+rec['seed']]for t in ['P','R']]
    ref=refs[k,'80']
    def dual(v):return max(abs(float(v[q])-float(ref[q]))for q in ('up','down'))
    diff.append(dual(h)-dual(r))
    def disp(v):return abs(float(v['km3'])/float(ref['km3'])-1)
    travel.append(disp(h)-disp(r))
   wins+=int(bool(diff)and np.median(diff)<0)
   diffs.extend(t/float(refs[k,"80"]["km"])for t in diff)
  assert int(rec['wins'])==wins
  if diffs:
   assert abs(float(rec['delta'])-np.mean(diffs))<1.e-7 and abs(float(rec['dist'])-np.mean(travel))<1.e-10
  assert int(rec['support'])==int(wins>=4 and np.mean(diffs)<0 and np.mean(travel)<=0)
 print(535,len(obs),calls,err)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-540/audit539.py

同文位置 后期/audit539.py

原文 SHA-256 b484df6df282de485798556a6a3df4db4082ae66dc6f1664d724c90090dcf6fd

~~~~~python
"""Rebuild the paired ground references and check the predictions without the training package."""
from pathlib import Path
import sys,json,hashlib,csv,xml.etree.ElementTree as xml
import numpy as np
p=Path(__file__).resolve().parent
root=Path('<local-path>') if p.name=='terrain40' else p.parents[1]
l=root/'路线原料库';r=root/'高程研究'/'1.5.0研究-72'
def check(f,h):
 assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,f
 return f
def doc(f,h):return json.loads(check(f,h).read_bytes())
def tab(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def dist(xy):
 x,y=np.radians(xy.T);a=np.sin(np.diff(y)/2)**2+np.cos(y[1:])*np.cos(y[:-1])*np.sin(np.diff(x)/2)**2
 return np.r_[0,(12742000*np.arcsin(np.sqrt(a))).cumsum()]
def interp(f):
 seg,=xml.parse(f).findall('.//{*}trkseg')
 xy=np.array([[float(x.get(k)) for k in ['lon','lat']]for x in seg.findall('{*}trkpt')])
 n=np.maximum(np.ceil(np.diff(dist(xy))/10),1).astype(int)
 pts=np.vstack([a+(b-a)*(np.arange(m)/m)[:,None]for a,b,m in zip(xy[:-1],xy[1:],n)]+[xy[-1]])
 d=dist(pts);q=np.linspace(0,d[-1],1+2*round(d[-1]/20))
 return xy,np.column_stack([np.interp(q,d,x)for x in pts.T]),d[-1]
def surface(grid,xy):
 t=xy*10800-.5;pos=np.floor(t).astype(int);z=np.zeros(len(xy))
 for dx in [0,1]:
  for dy in [0,1]:
   u=pos+[dx,dy];w=np.prod(1.-abs(t-u),axis=1)
   for j in np.flatnonzero(w>1e-10):
    x,y=u[j];v=grid[f'{x//512}_{y//512}'][511-y%512,x%512]
    assert -500<v<5000
    z[j]+=w[j]*v
 return z
def smooth(z):
 return np.convolve(np.pad(z,4,'reflect',reflect_type='odd'),np.array([1,2,3,4,5,4,3,2,1])/25,'valid')
def evalz(y,m):
 d=np.diff(y);return np.array([d.clip(min=0).sum(),(-d).clip(min=0).sum(),np.hypot(m/len(d),d).sum()])
def main(h):
 assert __debug__
 g=doc(p/'困难判据539.json',h);a=doc(p/'困难对照538.json',g['source']);b=doc(p/'困难补测537.json',a['source'])
 for k,v in (a['files']|g['files']).items():check(p/k,v)
 for k,v in [('grade539.py',g['code']),('compare538.py',a['code']),('job537.py',a['prep']),('ahp537.py',b['script']),('设计537.md',b['design'])]:check(p/k,v)
 q=doc(l/'terrain-20261227-537.collect.json',a['task']);files={x['来源编号']:x for x in q['items']}
 assert set(a['assets'])==set(b['urls']) and len(b['reused'])==12
 grid={};gt={};peak=0.;count=0
 for tile,v in a['assets'].items():
  f=l/v['path']
  if not f.exists():
   dest='rgealti_512_'+tile+'.bin'
   pool=[k for k in l.glob('待导入/暂存/*/*/变更/其他数据源/独立测绘/法国/IGN/RGE-ALTI/*/原件/'+dest)if hashlib.sha256(k.read_bytes()).hexdigest()==v['sha']]
   pool.extend(k for k in l.glob('数据/其他数据源/独立测绘/法国/IGN/RGE-ALTI/*/原件/'+dest)if hashlib.sha256(k.read_bytes()).hexdigest()==v['sha'])
   f=pool[0]
  grid[tile]=np.fromfile(check(f,v['sha']),'<f4').reshape(512,512)
 with np.load(p/'困难剖面538.npz',allow_pickle=False)as refs:
  for x,y in zip(b['rows'],tab(p/'困难来源538.csv'),strict=True):
   k=x['key'];assert k==y['key']and y['version']==x['sid']and y['level']==x['level']
   f=check(l/files[k]['文件'],x['sha']);xy,stations,m=interp(f)
   assert len(xy)==x['raw']and len(stations)==x['n']and abs(m-1000*x['km'])<1e-6
   arr=[]
   for path,v in sorted(x['points'].items(),key=lambda z:int(Path(z[0]).stem)):
    arr.extend(doc(l/'数据'/path,v)['elevations']);count+=1
   assert len(arr)==len(stations)and np.max(abs(np.array([[a['lon'],a['lat']]for a in arr])-stations))<1e-6
   surface(grid,xy);base=[smooth(np.array([u['z']for u in arr]))]
   for dx,dy in [(0,0),(5,0),(-5,0),(0,5),(0,-5)]:
    q=stations.copy();q[:,0]+=dx/111195/np.cos(np.radians(q[:,1]));q[:,1]+=dy/111195
    base.append(smooth(surface(grid,q)))
   gold=np.stack(base);gt[k]=gold
   peak=max(peak,np.max(abs(refs[k]-gold)))
   for name,vec in zip(['point','grid'],gold):
    target=evalz(vec,m)
    peak=max(peak,np.max(abs(target-[float(y[name+'_'+t])for t in ('up','down','d3')])))
 records=tab(p/'困难复测539.csv');assert len(records)==len({(x['model'],x['lab'],x['i'],x['seed'])for x in records})==108
 def pr(x):return (x['model'],x['lab'],x['i'],x['seed'])
 pieces={}
 for t in tab(p/'困难分段539.csv'):pieces.setdefault(pr(t),[]).append(t)
 assert len(pieces)==108
 for model,(name,num,lock,_)in g['existing'].items():
  folder=r if model=='274R'else r.parent/'1.5.0研究-86'
  base=doc(folder/f'两源{name}{num}.json',lock)
  for lab in ['JAXA','NASA']:
   f=lab+f'{name}冻结{num}.json';data=doc(folder/f,base['files'][f]);lines=[x for x in records if x['lab']==lab and x['model']==model]
   for fold in {x['fold']for x in lines}:
    n=lab+name+'剖面'+str(num)+'_'+fold+'.npz'
    with np.load(check(folder/n,data['files'][n]),allow_pickle=False)as pred:
     for x in lines:
      if x['fold']!=fold:continue
      distance=float(x['km'])*1000;y=pred[x['i']][base['tags'].index(model+'s'+x['seed'])]
      result=evalz(y,distance);peak=max(peak,np.max(abs(result-[float(x[t])for t in ['up','down','d3']])))
      for tag,ref in zip(['point','grid'],gt[x['key']]):
       target=evalz(ref,distance);err=result-target;e=max(abs(err[:2]));v=[200*e/sum(target[:2]),e*1000/distance,sum(err[:2])/2,target[2]-distance,err[2],abs(err[0]-err[1])/2]
       peak=max(peak,np.max(abs(np.array(v)-[float(x[tag+'_'+t])for t in ['pct','rate','bias','dist2','dist3','net_half']])))
      blocks=pieces.pop(pr(x));numblocks=round(distance/500);assert len(blocks)==numblocks
      values=[]
      for j,line in enumerate(blocks):
       u,v=[round(i*(len(y)-1)/numblocks)for i in [j,j+1]]
       assert int(line['first'])==u and int(line['last'])==v
       s0=.5*np.abs(np.diff(y[u:v+1])).sum()
       other=.5*np.abs(np.diff(gt[x['key']][:,2*u:2*v+1])).sum(1)
       effect=max(abs(other[2:]-other[1]));values.append((abs(s0-other[0]),effect,other[0]))
       peak=max(peak,max(abs(np.r_[s0,other,effect]-[float(line[t])for t in ['pred','point','grid','E','W','N','S','effect']])))
      top=max(range(numblocks),key=lambda j:values[j][0]);delta,effect,den=values[top];ratio=effect/den if den>0 else -1
      assert int(x['peak'])==top and int(x['high'])==int(ratio>.1)
      peak=max(peak,abs(ratio-float(x['ratio'])))
   a1=[];a2=[]
   for v in tab(p/'困难翻转539.csv'):
    if v['lab']!=lab or v['model']!=model:continue
    subset=[t for t in lines if t['seed']==v['seed']]
    orig,new=[{t['i']for t in subset if float(t[col])>6}for col in ['point_pct','grid_pct']]
    assert [len(subset),len(orig),len(new),len(orig-new),len(new-orig)]==[int(v[t])for t in ['n','old','new','fixed','added']]
    a1.append(int(len(orig-new)>=len(orig)/2 and len(orig-new)>len(new-orig)))
    a2.append(next(int(t['high'])for t in subset if t['key']=='AHP189044'))
   assert g['criterion'][model+lab]==dict(grid=a1,offset=a2)
 assert peak<1e-6 and not pieces,peak
 print(539,len(gt),count,len(records),peak,h)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-540/checkpoint540.py

同文位置 后期/checkpoint540.py

原文 SHA-256 6c6468b3086a9daf95d569a9a255d4e6f5f63add35d30cb087761bcfd497b650

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-527'
dest=d/'采集接续-540'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单527.json'
 assert h(prior)=='9970724487f1967766eb9ae3ef4d3c996346cc6e877a99542bae0cfa59a2477f'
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
 for k in """采集接续540.md checkpoint540.py via528.py via529.py survey529.py coast529.py recover529.py job530.py 设计533.md receipt533.py space533.py forward534.py grade535.py audit535.py 设计537.md ahp537.py job537.py compare538.py grade539.py audit539.py receipt540.py 分段查询528.json 格网取回529a.jsonl 格网取回529b.jsonl 步道原件529.json 法国核验529.json 法国逐点530.csv 新线登记534.json 格网取回537a.jsonl""".split():add(k)
 for key,pin in [('新增核查533_529.json','c09c3e66af3230291d56a7c3b608fd750ae42c388645b07d4a6ebf2c49593ae5'),('空间登记533.json','469f3404a16b279080475bb24ce90dc24bec22ad0503778775523e3e584157a2'),('新线双源534.json','8762a8b46959f373b492175c74f4500d9c53e7f5ed52ed9189f5a6d02384381b'),('西北计量535.json','2c5e9ba5630d6137b0c13973116d47146c892453fb761adf9cc9cd6dfdab4422'),('困难补测537.json','d1d952a27d6bafe199e71c783548fcc293c6c61bb60724f39e30e23ccc17d5a4'),('困难对照538.json','373973e216326a93416895a57c204f32b77520d2fe3e1db1e5d3edef98309e24'),('困难判据539.json','757f7493ed41fb26726e29aec4f9bbe3b1564a4ef2c01c8b263db4f8fd9fe3f2'),('困难补链540.json','497d109ce7909c1d791167d71d1b86ba197a4d78b77df573e6f6136a0e3c0e30')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 for f,k in read(p/'新线登记534.json')['code'].items():add(f,k)
 job={'待导入/采集任务/terrain-20261227-529/job.json':'0d1347f0c4460f0c4c369992711052644bd9abaa031b0d47bebbfb8f98ea0f4d','terrain-20261227-537.collect.json':'32781f6bc8fbdf8dca1e4740b6abefa64fff724bdf9626f47e62d0a9c5baa12f'}
 for k,v in job.items():assert h(d.parent/'路线原料库'/k)==v
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续540.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=150,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单540.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单540.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-540/coast529.py

同文位置 后期/coast529.py

原文 SHA-256 142f0a3d4fc24f01fcc4fdb139cf0eed061871e4523e46e1b73c084eb39dfc03

~~~~~python
"""Check data quality of each coastal French IGN raster without replacing voids."""
from survey529 import *
import urllib3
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
  out=dict(tile=tag,origin=u,script=sha(H/'coast529.py'))
  try:
   with s.get(u,timeout=(18,65),stream=True,allow_redirects=False)as resp:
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
  except (requests.exceptions.RequestException,urllib3.exceptions.HTTPError) as e:out.update(error=type(e).__name__)
  with (H/'格网取回529b.jsonl').open('a',encoding='utf8')as w:w.write(json.dumps(out)+'\n')
  print({k:v for k,v in out.items()if k not in ['origin','script','sha']},flush=True)
  if out.get('status')in [401,403,429]:break
if __name__=='__main__':diagnostic()
~~~~~

## 早期/采集接续-540/compare538.py

同文位置 后期/compare538.py

原文 SHA-256 e87283b7b511ccc5ac9e1343f1621aae3f874b03c14d5c7e7cd4a718ed49cf7d

~~~~~python
from job537 import *
from common87 import ground68,asset68,staged87
from ref70 import api70,scale68
from plain224 import totals66
CHECK='32781f6bc8fbdf8dca1e4740b6abefa64fff724bdf9626f47e62d0a9c5baa12f'
BASE='a9b1abcf4c1cb6bb5d0c2c3d35d38a16fcfb593fcd75efa92d8d882065fc0fb6'
def pair():
 assert __debug__ and sha(H/'困难补测537.json')==PIN and sha(JOB)==CHECK
 m=load(H/'困难补测537.json');assert sha(H/'设计537.md')==m['design']and sha(H/'ahp537.py')==m['script']
 source={v['来源编号']:v for v in load(JOB)['items']};assert len(source)==9
 assets={r['路径']:r for r in index87('资源',148)}
 pool=registry87(148);tileset={};info={}
 for k,url in m['urls'].items():
  if k in m['reused']:
   x=pool['FR',k];f=S.locate(x['路径']);assert x['SHA256']==m['reused'][k] and x['来源']==url
  else:f=G/('rgealti_512_'+k+'.bin')
  assert f.resolve()==f and url==url108(k) and f.is_relative_to(HOME)
  info[k]=dict(path=local(f)if f.is_relative_to(G)else f.relative_to(HOME).as_posix(),sha=sha(f))
  assert not any(z['sha']==info[k]['sha']for t,z in info.items()if t!=k)
  a=np.fromfile(f,'<f4').reshape(512,512).astype(float);a[(a<=-500)|(a>=5000)]=np.nan;tileset[k]=a
 def sample(xy,touched):
  def use(i,j):
   tag=f'{i}_{j}';touched.add(tag)
   return tileset.get(tag,np.full((512,512),np.nan))
  return lib.raster(xy,'FR',use)
 inp=load(fixed87(16,'地面原线索引70.json'))['inputs'];rows=[];profiles={};proof={}
 for (v,r,s,xy,q),old in zip(sources(),m['rows'],strict=True):
  assert v==old
  k=v['key'];sid=v['sid'];km=v['km'];item=source[k]
  assert inp[k]==v['points']and v['sha']==item['SHA256']and v['route']==item['路线ID']
  tiles=set(v['tiles'])
  assert {info[t]['sha']for t in tiles}=={t['SHA256'] if '文件'in t else assets[t['资源路径']]['SHA256'] for t in item['独立测绘']}
  z,coord,used,svc=api70(inp[k],assets);assert used==inp[k]and set(svc)=={'RGE Alti IGN'}
  err=np.max(np.linalg.norm((coord-q)*scale68(q),axis=1));assert err<.1
  touched=set();stations=sample(np.vstack((xy,q)),touched);assert touched==set(tiles)and np.isfinite(stations).all()
  raw=stations[len(xy):];u,w=lib.ref(z,80),lib.ref(raw,80)
  assert len(u)==len(w)==len(q)
  assert np.max(abs(w-lib.ref(raw[::-1],80)[::-1]))<1e-6
  shifted=[];missing={}
  for letter,delta in zip("EWNS",[[5,0],[-5,0],[0,5],[0,-5]]):
   loc=q+delta/scale68(q)
   assert not exclusion68(loc).any()
   used2=set();a=sample(loc,used2);missing[letter]=int(np.sum(~np.isfinite(a)))
   shifted.append(lib.ref(a,80))
  profiles[k]=np.stack([u,w,*shifted])
  print(k,dict(missing),round(.5*(sum(abs(np.diff(w)))-sum(abs(np.diff(u)))),2),flush=True)
  a,b=totals66(u,1000*km),totals66(w,1000*km)
  assert min(a[2],b[2])>=km*1000
  rows.append(dict(i=v['i'],key=k,km=km,level=v['level'],hard=v['hard'],version=sid,stations=len(q),vertices=len(xy),point_up=a[0],point_down=a[1],point_d3=a[2],grid_up=b[0],grid_down=b[1],grid_d3=b[2],delta=.5*(b[0]+b[1]-a[0]-a[1]),max_xy=err))
  proof[k]=dict(tiles={t:info[t]['sha']for t in sorted(tiles)},missing=missing,sha=v['sha'],version=sid)
 files={};f=H/'困难剖面538.npz'
 if not f.exists():
  with f.open('xb')as hand:np.savez(hand,**profiles)
 else:
  with np.load(f,allow_pickle=False)as bank:assert set(bank.files)==set(profiles)and all(np.array_equal(bank[k],z,equal_nan=True)for k,z in profiles.items())
 files[f.name]=sha(f);f=H/'困难来源538.csv';save(f.name,rows);files[f.name]=sha(f)
 out=H/'困难对照538.json';write(out.name,dict(stage='preflight',assets=info,source=PIN,task=CHECK,design=m['design'],code=sha(H/'compare538.py'),prep=sha(H/'job537.py'),proof=proof,files=files))
 print(len(rows),sum(v['stations']for v in rows),max(v['max_xy']for v in rows),sha(out))
if __name__=='__main__':pair()
~~~~~

## 早期/采集接续-540/forward534.py

同文位置 后期/forward534.py

原文 SHA-256 362b4062d937198b3ce85ae7b4761ab45d7ec6384631bcbaada6d63140a1b2ff

~~~~~python
"""Freeze new public validation profiles with separate DEMs and the exact same eligible folds."""
from space533 import *
from forward320 import prep320
from forward325 import prep325
import engine319
from forward295 import prep295
from forward302 import prep302
from forward287 import curve287,prep287
from forward225 import prep225,predict224
from forward229 import prep229
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
L534='44bd2f138c5c88b595134a796e2847791968fcf0d228fb538e6633d2472f880f'
R534='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
def main(h,pin324):
 f=H/'空间登记533.json';assert sha(f)==h
 a=load(f);assert a['design']==sha(H/'设计533.md') and a['code']==sha(H/'space533.py')
 t,s=prep225(T274);l,b=prep229(L534);r,c=prep275(R534);assert s==b==c and a['space']==SPACE140
 pin='e2d552e8090d1de8df983c097ea60614c28fbd274f6086841994483835a6f38c'
 prep287(pin)
 f294='9f6492c7eb57837d1fef556fe200b6da576d367e5c74f0851b6b866e2a59ce62';f301='83d66726756d72ff31e7b00516ec4fdd2accf48afe0eb614a45a0ad2ba26d654'
 ff,sf=prep295(f294);sa,ss=prep302(f301);assert s==sf==ss
 h319='ef2d2ad06c78db94120e072e93d2ab14f88c2d4c0779ca39b3a8a67697ed12e1';adj,hsp=prep320(h319);assert hsp==s
 pp,ps=prep325(pin324);assert ps==s
 reg=dict(crop=pin324,adj=h319,risk=f294,sam=f301,combo=pin,space=h,weights=[T274,L534,R534],code={k:sha(H/k)for k in ['forward325.py','forward534.py','forward320.py','engine319.py','space533.py','forward295.py','forward302.py','forward287.py','组合登记287.json','forward225.py','forward229.py','forward275.py','engine63.py','input224.py','receipt533.py']})
 f=H/'新线登记534.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in a['rows'].items():
   pt,km,sg=profiles533(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   folds=a['eligibility'][v['family']]['eligible']
   def infer(x,h):
    y=prior224(h[0],'T');seen={'S':y}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for tag,line in [('P',E.correction63(x,h,first,km,pp[j][f'324Ps{seed}'])),('H',engine319.correction319(x,h,first,km,adj[j][f'319Hs{seed}'])),('F',E.correction63(x,h,first,km,ff[j][f'294Fs{seed}'])),('A',E.correction63(x,h,first,km,sa[j][f'301As{seed}'])),('C',curve287(x,h,first,km,l[j][f'228Ls{seed}'])),('T',first),('L',E.correction63(x,h,y,km,l[j][f'228Ls{seed}'])),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}']))]:
       seen[f'{tag}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'新线剖面534.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'新线冻结534.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'新线双源534.json';write(f2.name,dict(reg=sha(f),files=allfiles))
 print(sha(f2))
if __name__=='__main__':main(*sys.argv[1:])
~~~~~

## 早期/采集接续-540/grade535.py

同文位置 后期/grade535.py

原文 SHA-256 50a078fe6f912a83dd42abec3cdc9e04c3428007b4165d0805fdc968b81e6f92

~~~~~python
"""Post-prediction terrain diagnostics only. No published figures used for scoring or eligibility."""
from forward534 import *
from survey529 import KEY529
from geo58 import axes,measures
from pathlib import Path
from common87 import ground68,score87,direction
def main(lock):
 f=H/'新线双源534.json';assert sha(f)==lock
 res=load(f);f=H/'新线登记534.json';assert sha(f)==res['reg']
 plan=load(f);f=H/'空间登记533.json';assert sha(f)==plan['space']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f)
 data=[];ref=[];obs=[];baselines={};peaks={};summ=[]
 meta=load(H/'步道原件529.json');assert sha(H/'步道原件529.json')==KEY529
 pubvals={v['key']:v for v in meta['routes']if v['body']};assert set(pubvals)==set(spec['rows'])

 for key,r in spec['rows'].items():
  pts,km,seg=profiles533(r);axis=axes(seg,km)
  z,tiles=ground68(pts,'FR',r['surface']);assert set(tiles)<=set(r['surface']);credit='IGN France RGE ALTI / Géoplateforme WMS, Licence Ouverte Etalab 2.0'
  assert len(z)==len(pts)and np.isfinite(z).all()and z.min()>-20 and z.max()<5000
  v=pubvals[key];pub,up,down=v['length']*.001,v['up'],v['down']
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,pub_down=down,begin=z[0],end=z[-1],asc_delta=u-up,desc_delta=d-down,credit=credit))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'新线冻结534.csv'))}
  with np.load(H/(lab+'新线剖面534.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_plus=data1['up']-pubvals[k]['up'],vs_minus=data1['down']-pubvals[k]['down'],vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'STLRCFAHP':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4321='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3','vs_plus','vs_minus','vs_pub2','vs_pub3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m!='S':
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    if m in 'PR':print(lab,k,m,len(vals),np.round([a['pct'],a['up'],a['down'],a['km2'],a['km3']],3),flush=True)
    summ.append(a)
 decisions=[]
 for lab in LAB142:
  for seed in S141:
   vals=[]
   for k in baselines:
    section=[r for r in obs if r['lab']==lab and r['key']==k and r['method']=='P'and r['tag'].endswith(str(seed))]
    if not section:continue
    ctrl=[table[lab,k,'R'+v['tag'][1:]]for v in section]
    diff=[v['E']-c['E']for v,c in zip(section,ctrl)]
    d3=[(abs(v['vs_ref3'])-abs(c['vs_ref3']))/baselines[k][2] for v,c in zip(section,ctrl)]
    vals.append([np.median(diff),np.mean(diff)/section[0]['km'],np.mean(d3)])
   n=len(vals);assert n in (0,6)
   wins=sum(float(x[0])<0 for x in vals)
   delta,err3=np.mean(vals,0)[1:]if n else (None,None)
   decisions.append(dict(lab=lab,seed=seed,total=n,wins=wins,delta=delta,dist=err3,support=int(wins>=4 and delta<0 and err3<=0)))
   print(lab,seed,wins,delta,err3)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ),('判定',decisions)]:
  k='西北汇总535.csv'if name=='汇总'else '西北'+name+'535.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'西北计量535.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade535.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='P'for r in summ),support=all(x['support']for x in decisions if x['lab']=='JAXA'),input=sha(H/'job530.py'),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-540/grade539.py

同文位置 后期/grade539.py

原文 SHA-256 498bd3fb711bc09f10941c8a6602aaf03ac5ed48d41fa2a11ec5e36809db0117

~~~~~python
"""Compare already-locked predictions and paired ground data. No training input."""
from compare538 import *
cases={'274R':('级联',275,'1122788920651a3faab0cfe25634707651f2a077ff7a9808a61f441c01d4dc43',BASE),'324P':('分程',325,'3a8f593a3b711cfc8a46d850356c85decbc2271a6a79cff6c07585b958500448','922baf692c36e73a1877f1b9890c48a679f6ff50611cf2c54cbd63aed78686d8')}
def split(y,b):
 return .5*np.add.reduceat(abs(np.diff(y)),b[:-1])
def grade(pin):
 assert sha(H/'困难对照538.json')==pin
 meta=load(H/'困难对照538.json');assert meta['code']==sha(H/'compare538.py') and meta['stage']=='preflight'
 for f,v in meta['files'].items():assert sha(H/f)==v
 ref={int(r['i']):r for r in read(H/'困难来源538.csv')};assert len(ref)==9
 spec=load(H/'空间冻结140.json');assert sha(H/'空间冻结140.json')==SPACE140
 with np.load(H/'困难剖面538.npz',allow_pickle=False)as a:gold={k:a[k]for k in a.files}
 lines=[];blocks=[];stats=[];files={};flags={}
 for model,(name,fid,lock,key0)in cases.items():
  src=H/f'两源{name}{fid}.json';assert sha(src)==lock
  data=load(src);meta_f=H/f'{name}结论{fid+1}.json';assert sha(meta_f)==key0
  for lab in ['JAXA','NASA']:
   f=lab+f'{name}冻结{fid}.json';assert sha(H/f)==data['files'][f];cfg=load(H/f)
   k=lab+f'{name}逐线{fid+1}.csv';assert sha(H/k)==load(meta_f)['files'][k]
   hist={(int(r['i']),r['method']):r for r in read(H/k)if int(r['i'])in ref and r['method'].startswith(model)};assert len(hist)==27
   for j,sp in enumerate(spec['splits'][:10]):
    selected=sorted(set(sp['test'])&set(ref))
    if not selected:continue
    assert not {spec['rows'][i]['group']for i in sp['train']}&{spec['rows'][i]['group']for i in selected}
    fname=lab+f'{name}剖面{fid}_{j}.npz';assert sha(H/fname)==cfg['files'][fname]
    with np.load(H/fname,allow_pickle=False)as a:
     for i in selected:
      r=ref[i];km=float(r['km']);k0=r['key'];z=gold[k0];assert np.all(np.isfinite(z))
      for tag,y in zip(data['tags'],a[str(i)],strict=True):
       w=hist.pop((i,tag));assert w['key']==k0 and w['level']==r['level']=='常规'and abs(km-float(w['km']))<1e-7
       up,down,d3=totals66(y,km*1000)
       assert max(abs(up-float(w['up'])),abs(down-float(w['down'])),abs(d3-1000*float(w['pred3_km'])))<1e-5
       pk=dict(model=model,lab=lab,seed=tag[-4:],i=i,key=k0,fold=j)
       line=dict(**pk,km=km,up=up,down=down,d3=d3)
       for source in ['point','grid']:
        u,v,dist=[float(r[source+'_'+k])for k in ('up','down','d3')]
        error=max(abs(up-u),abs(down-v));bias=.5*(up+down-u-v)
        line.update({source+'_'+k:t for k,t in dict(pct=200*error/(u+v),rate=error/km,bias=bias,dist2=dist-km*1000,dist3=d3-dist,net_half=abs(up-down-u+v)*.5).items()})
        if source=='point':assert max(abs(u-float(w['gold_up'])),abs(v-float(w['gold_down'])),abs(200*error/(u+v)-float(w['pct'])))<1e-5
       assert z.shape==(6,2*len(y)-1)
       b=np.rint(np.linspace(0,len(y)-1,round(2*km)+1)).astype(int)
       pred=split(y,b);p,g,*other=[split(t,b*2)for t in z]
       effect=abs(np.stack(other)-g).max(axis=0)
       peak=int(np.argmax(abs(pred-p)));ratio=effect[peak]/p[peak] if p[peak]>0 else -1.
       assert abs((pred-p).sum()-line['point_bias'])<1.e-6 and abs((pred-g).sum()-line['grid_bias'])<1.e-6
       line.update(peak=peak,begin=km*b[peak]/(len(y)-1),end=km*b[peak+1]/(len(y)-1),abs_point=abs(pred-p).sum(),abs_grid=abs(pred-g).sum(),peak_delta=pred[peak]-p[peak],peak_ground=p[peak],peak_grid=g[peak],effect=effect[peak],ratio=ratio,high=int(ratio>.10))
       for t,u in zip('EWNS',other):line[t]=u.sum()-g.sum()
       for t in range(len(p)):
        blocks.append(dict(**pk,part=t,first=b[t],last=b[t+1],point=p[t],grid=g[t],pred=pred[t],E=other[0][t],W=other[1][t],N=other[2][t],S=other[3][t],delta=pred[t]-p[t],effect=effect[t],peak=int(t==peak)))
       lines.append(line)
   assert not hist
   ok=[];sensitive=[]
   for seed in ['4231','4321','4379']:
    rows=[r for r in lines if r['model']==model and r['seed']==seed and r['lab']==lab];assert len(rows)==9
    old={r['key']for r in rows if r['point_pct']>6};new={r['key']for r in rows if r['grid_pct']>6}
    passed=bool(old and 2*len(old-new)>=len(old) and len(old-new)>len(new-old))
    x,=[r for r in rows if r['key']=='AHP189044'];ok.append(int(passed));sensitive.append(x['high'])
    stats.append(dict(model=model,lab=lab,seed=seed,n=len(rows),old=len(old),new=len(new),fixed=len(old-new),added=len(new-old),passed=int(passed),sensitive=x['high']))
    print(model,lab,seed,len(old),len(new),len(old-new),len(new-old),round(x['point_pct'],2),round(x['grid_pct'],2),round(x['ratio'],3),flush=True)
   flags[model+lab]=dict(grid=ok,offset=sensitive)
 assert len(lines)==108
 for n,z in [('困难复测539.csv',lines),('困难翻转539.csv',stats),('困难分段539.csv',blocks)]:save(n,z);files[n]=sha(H/n)
 f='困难判据539.json';write(f,dict(source=pin,existing=cases,code=sha(H/'grade539.py'),files=files,criterion=flags))
 print(len(blocks),sha(H/f))
if __name__=='__main__':grade(sys.argv[1])
~~~~~
