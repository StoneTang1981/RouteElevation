# 早期研究与原料接入 · 18

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-583/new_ground_agent/complete583.py

同文位置 后期/new_ground_agent/complete583.py

原文 SHA-256 7c0720eefe458d1be2ed1cf99f580baeb78bad04079a29cd16121ee93d57a1b4

~~~~~python
"""Reconcile the per-request log with products after a same-source bounded retry."""
from audit583 import *
def complete():
 d,allpts,rd=route();n=d['stations'];records=rows(583);log=where(583)[1]
 pin=N/'583_retry.json';old=hashlib.sha256(b''.join(log.read_bytes().splitlines(keepends=True)[:3])).hexdigest()
 state=json.loads(pin.read_bytes());assert state['previous']==old and state['code']==sha(N/'recover583.py')
 assert len(records) in (3,4)
 if '--seal'in sys.argv:assert len(records)==4 and records[-1]['plan']==sha(pin)
 products=list(calls583());ras={};confirmed=[];needed=set()
 for k,url,_,_ in products:
  for r in records:
   if r.get('product',r['key'])!=k:continue
   assert r['url']==url and r['plan']in (sha(pin),sha(N/'583_ahn.json'))
   if 'file'not in r:continue
   assert tiles[k]not in ras
   f=source(r['key'],583)
   assert f.name=='583_'+k+'.tif'
   if 'product'in r:
    assert state['key']==r['key']and state['url']==url and state['size']==r['size']
   ras[tiles[k]]=image(k,f.read_bytes(),r)
   confirmed.append(dict(grid=tiles[k],file=f.name,sha=r['sha'],record=r['key']))
  if tiles[k]not in ras:needed.add(k)
 hits=np.zeros(len(rd),dtype=int);lost=np.zeros(len(rd),dtype=int)
 for x,y in neighbors(rd):
  for i,j in tiles.values():
   use=(x//1000==i)&(y//1000==j)
   if (i,j)not in ras:lost[use]+=1;continue
   hits[use]+=np.isfinite(ras[i,j][999-y[use]%1000,x[use]%1000])
 out=dict(check=sha(N/'complete583.py'),stations=n,sites=len(rd),read=len(ras),need=len(products),station_full=int((hits[:n]==4).sum()),full=int((hits==4).sum()),station_wait=int((lost[:n]>0).sum()),station_void=int(((lost[:n]==0)&(hits[:n]!=4)).sum()),receipts=sha(log),metadata=sha(N/'荷兰步道资格583.json'),verified=json.loads(json.dumps(confirmed)),absent=sorted(needed))
 print(out['read'],out['full'],out['sites'],out['station_full'],out['station_wait'],out['station_void'],flush=True)
 gaps=(hits[:n]<4)&(lost[:n]==0);ix=np.flatnonzero(gaps)
 s=d['length_m']/(n-1);voids=[]
 for group in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1)if len(ix)else []:
  i,j=int(group[0]),int(group[-1]);q=rd[group]
  eps=np.minimum(q%2000,2000-q%2000).min()
  voids.append(dict(from_index=i,to_index=j,count=len(group),from_m=round(i*s,3),to_m=round(j*s,3),first_to_last_m=round((j-i)*s,3),between_valid_neighbors_m=round((j-i+2)*s,3)if i>0 and j+1<n and hits[i-1]==hits[j+1]==4 else None,minimum_edge_distance_m=round(float(eps),3),valid_corners=hits[group].tolist()))
 assert out['station_wait']+out['station_void']+out['station_full']==n==323
 assert any(a['from_index']==214 and a['to_index']==223 for a in voids)
 invalid=dict(method=sha(N/'complete583.py'),grid='AHN4 WCS DTM 2m, RD New',receipts=sha(log),station_hash=d['station_hash'],total=n,full=out['station_full'],missing_tile=out['station_wait'],voids=voids,eligible=False)
 print(voids,flush=True)
 if '--seal'in sys.argv:
  lock('荷兰地面核验583.json',out);lock('荷兰缺口583.json',invalid)
if __name__=='__main__':complete()
~~~~~

## 早期/采集接续-583/new_ground_agent/fr582.py

同文位置 后期/new_ground_agent/fr582.py

原文 SHA-256 4e92feb44a477e894140ad24019c557069c60106bea42d88654f70989e655643

~~~~~python
from nl580 import *
sys.path.insert(0,str(P))
from common87 import index87
from zipfile import ZipFile
manifest={'annemasse':'5f45fc49522e4efc45a1772f','chlo':'55561c46c751df7ecf190c78','hermine':'549038cdc751df227c6accbb'}
def public():
 q=T/'terrain-20261226-195/catalogue0.json'
 assert q.resolve()==q and sha(q)=='1c1c8bece7480e72f747bce9c75dd9f0aa47f5b65c6321149dd8a21f0b59dc5d'
 items={}
 for k,n in manifest.items():
  r,=[v for v in json.loads(q.read_bytes())['data']if v['id']==n]
  assert r['access_type']=='open' and r['organization']['name']and r['license']in ('lov2','fr-lo') and not r['archived']
  x,=[v for v in r['resources']if v['format']=='gpx']
  assert x['url'].startswith('https://static.data.gouv.fr/resources/')and x['url'].endswith('.gpx')and x['checksum']['type']=='sha1'
  items[k]=(r,x)
 return items
def check(key,b,row):
 r,x=public()[key]
 assert len(b)==x['filesize']and hashlib.sha1(b).hexdigest()==x['checksum']['value']
 assert row['sha']not in existing
 row.update(agency=r['organization']['name'],page=r['page'],license=r['license'],resource=x['id'],catalog=manifest[key],provider_checksum=x['checksum'])
if __name__=='__main__':
 pairs=public()
 existing={r.get('SHA256')for r in index87('资源',157)}
 routes=index87('路线来源',157)
 existing.update(r.get('路线摘要')for r in routes)
 assert not {r.get('下载地址')for r in routes}&{x['url']for r,x in pairs.values()}
 sizes={x['filesize']:x['checksum']['value']for r,x in pairs.values()}
 for path in T.glob('terrain-*/**/*.gpx'):
  n=path.stat().st_size
  if n in sizes:
   assert path.resolve()==path and hashlib.sha1(path.read_bytes()).hexdigest()!=sizes[n]
 run(582,'fr',[(k,x['url'],'gpx',x['filesize'])for k,(r,x)in pairs.items()],{'static.data.gouv.fr'},'--get'in sys.argv,check)
~~~~~

## 早期/采集接续-583/new_ground_agent/kml582.py

同文位置 后期/new_ground_agent/kml582.py

原文 SHA-256 171fb47548d2c3e153c7ce279094da79dfe54973ed431d926f922b98c637ba33

~~~~~python
"""Only public WFS resource IDs. Preserve single-line KML, original bytes and orientation."""
from layers581 import *
import traceback,collections
sys.path.insert(0,str(P))
from common87 import index87
from geo58 import Geod
from pyproj import Transformer
import numpy as np
PUB='geoportaal.fryslan.nl'
def lines():
 doc=source('frwalks',581)
 assert sha(doc)=='36e2ced86725ac6d56549f1a09532ca96a0e6cee65393cb6c1e1477d89bfbe95'
 data=json.loads(doc.read_bytes())
 assert data['crs']['properties']['name']=='EPSG:28992'
 v=data['features']
 x={f['properties']['OBJECTID']:f for f in v};assert len(x)==len(v)==362
 return x
def selected(add=False):
 v=lines()
 c=collections.Counter(f['properties']['ROUTENUMME']for f in v.values())
 for i,x in sorted(v.items()):
  y=x['properties']
  if x['geometry']['type']!='MultiLineString'or len(x['geometry']['coordinates'])!=1:continue
  a=np.array(x['geometry']['coordinates'][0])
  d=np.linalg.norm(np.diff(a,axis=0),axis=1)
  if not (2000<=d.sum()<=10000):continue
  z=c[y['ROUTENUMME']]
  if (add and (z==1 or d.max()>200))or (not add and z!=1):continue
  assert abs(float(d.sum())-y['SHAPE.LEN'])<1.
  assert y['GmlID']=='Historische_Wandelpaden.'+str(i)
  key='fries_'+str(i)
  u,t=basefr()
  url=u+urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',resourceID=y['GmlID'],outputFormat='KML',typeNames=t))
  yield dict(key=key,url=url,route=y['ROUTENUMME'],part=y['TRAJECTNUM'],id=i,src=y['GLOBALID'],nparts=z,metric_length_m=float(d.sum()),metric_max_step_m=float(d.max()),points=len(a))
def coordinates(b):
 x=validxml(b)
 assert x.tag=='{http://www.opengis.net/kml/2.2}kml'
 g,=x.findall('.//{*}LineString')
 assert len(x.findall('.//{*}Placemark'))==1
 ll=np.array([list(map(float,q.split(',')[:2]))for q in g.findtext('{*}coordinates').strip().split()])
 assert np.all((ll[:,0]>5.7)&(ll[:,0]<6.3)&(ll[:,1]>53.)&(ll[:,1]<53.5))
 return ll
def align(r,ll):
 v=lines()[r['id']];a=np.array(v['geometry']['coordinates'][0])
 assert len(a)==len(ll)and r['src']==v['properties']['GLOBALID'] and r['route']==v['properties']['ROUTENUMME']
 crs=Transformer.from_crs(4326,28992,always_xy=True,allow_ballpark=False)
 xy=np.stack(crs.transform(*ll.T,errcheck=True),1)
 delta,sign=min((float(np.linalg.norm(xy-a[::k],axis=1).max()),k)for k in (1,-1))
 return dict(order=sign,alignment_m=delta,proj=crs.get_last_used_operation().description)
def getkml(extra,want):
 f,log=where(582)
 plans=list(selected(extra));assert len(plans)==(7 if extra else 2)
 assert not f.exists()or rows(582)
 past=[t for i in (580,581,582,583)for t in rows(i)]
 existing=index87('路线来源',157)
 urls={t.get('下载地址')for t in existing}|{v['url']for v in past}
 digests={t.get('路线摘要')for t in existing}|{v.get('sha')for v in past}
 assert not {v['url']for v in plans}&urls
 assert not {v['key']for v in plans}&{v['key']for v in past}
 track=N/('路径分段计划582.json' if extra else '完整步道计划582.json')
 setting=dict(code=sha(N/'kml582.py'),walks=sha(source('frwalks',581)),catalog=sha(source('nlwandelroutes',581)),wfs=sha(source('friescap',581)),folder=f.name,items=plans)
 assert track.resolve()==track
 if not track.exists():
  assert not want
  with track.open('x',encoding='utf8')as g:json.dump(setting,g,indent=1,ensure_ascii=False)
 assert json.loads(track.read_bytes())==setting;print('registered',sha(track),len(plans),flush=True)
 if not want:return
 read=Reader({PUB})
 for plan in plans:
  u=plan['url'];row=dict(plan,plan=sha(track),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
  try:
   d=read.rules(u,row);b=read.get(u,row,2000000,d)
   assert b and row['sha']not in digests
   ll=coordinates(b);row.update(align(plan,ll));assert row['alignment_m']<1.
   if not f.exists():f.mkdir(exist_ok=False)
   q=f/('582_'+row['key']+'.kml')
   assert q.resolve()==q and q.parent==f and not q.exists()and not any(T.glob('terrain-*/'+q.name))
   with q.open('xb')as out:out.write(b)
   assert sha(q)==row['sha'];row['file']=q.name;digests.add(row['sha'])
  except (requests.RequestException,AssertionError,etree.Error,ValueError,RuntimeError,OSError)as e:
   row['stop']=type(e).__name__;row['line']=traceback.extract_tb(e.__traceback__)[-1].lineno
  with log.open('a',encoding='utf8')as out:out.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(row['key'],row.get('http'),row.get('size'),row.get('alignment_m'),row.get('stop','ok'),flush=True)
  if 'stop'in row and row.get('http')not in (404,410):break
if __name__=='__main__':getkml('--segments'in sys.argv,'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/layers581.py

同文位置 后期/new_ground_agent/layers581.py

原文 SHA-256 bc5d6920778c31859b3c989de9ab72e46bea93e1f8ca21ca4c138c1c83c53988

~~~~~python
from wfs581 import *
def basefr():
 c=validxml(source('friescap',581).read_bytes())
 u=next(plan())[1].split('?')[0]
 assert c.get('version')=='2.0.0'and u+'?'in set(x.get('{http://www.w3.org/1999/xlink}href').replace(':443/','/')for x in c.findall('.//{*}Get'))
 assert {'KML','GEOJSON'}<={v.text for v in c.findall('.//{*}Value')}
 layer='PGR:Historische_Wandelpaden'
 y,=[t for t in c.findall('.//{*}FeatureType')if t.findtext('{*}Name')==layer]
 assert y.findtext('{*}DefaultCRS')=='urn:ogc:def:crs:EPSG::28992'
 assert any('TRUE'==''.join(t.itertext()).strip()and t.get('name')=='ImplementsResourceId'for t in c.findall('.//{*}Constraint'))
 return u+'?',layer
def calls():
 u,v=basefr()
 yield 'frwalks',u+urlencode(dict(service='WFS',request='GetFeature',version='2.0.0',typeNames=v,outputFormat='GEOJSON',srsName='EPSG:28992')),'json',12000000
 a=json.loads(source('lcsd',581).read_bytes())['result']['resources'][0]['url']
 for k,link in [('lcsdcap',a),('amocap',list(plan())[-1][1])]:
  assert link.startswith('<source-url>
  tail=link.split('=')[-1];assert tail in ('lcsd_rcd_1670392735866_3241','devb_wb_rcd_1732687928039_22095')
  yield k,'<source-url>
def verify(k,b,row):
 if k=='frwalks':
  d=json.loads(b);assert d['type']=='FeatureCollection'and d['features'];row['count']=len(d['features'])
 else:assert validxml(b).tag.endswith('WFS_Capabilities')
if __name__=='__main__':run(581,'layers',list(calls()),{'geoportaal.fryslan.nl','portal.csdi.gov.hk'},'--get'in sys.argv,verify)
~~~~~

## 早期/采集接续-583/new_ground_agent/line581.py

同文位置 后期/new_ground_agent/line581.py

原文 SHA-256 c5f698a3f6f4311ca557028893287fd93f9cb7f8d33c6fa4fa41c78fe0aee05c

~~~~~python
from layers581 import *
def hk():
 for key,layer,epsg in [('amocap','csdi:HT_Polyline_20250121_161219','2326'),('lcsdcap','csdi:geotagging','4326')]:
  x=validxml(source(key,581).read_bytes())
  t,=[v for v in x.findall('.//{*}FeatureType')if v.findtext('{*}Name')==layer]
  assert t.findtext('{*}DefaultCRS')=='urn:ogc:def:crs:EPSG::'+epsg
  assert x.get('version')=='2.0.0'and {'KML','GEOJSON'}<={v.text for v in x.findall('.//{*}Value')}
  u,=[v[1].split('?')[0]+'?'for v in calls()if v[0]==key]
  assert u in set(t.get('{http://www.w3.org/1999/xlink}href')for t in x.findall('.//{*}Get'))
  yield key+'walk',u+urlencode(dict(service='WFS',request='GetFeature',version='2.0.0',typeNames=layer,outputFormat='GEOJSON',srsName='EPSG:'+epsg)),'json',5000000
def check(k,b,row):
 d=json.loads(b);assert d['type']=='FeatureCollection'and d['features'];row['count']=len(d['features'])
if __name__=='__main__':run(581,'hk',list(hk()),{'portal.csdi.gov.hk'},'--get'in sys.argv,check)
~~~~~

## 早期/采集接续-583/new_ground_agent/lu582.py

同文位置 后期/new_ground_agent/lu582.py

原文 SHA-256 d32d2bbea2ce7440831e5596c802f04824f18bfb00df9159a5eb8f67a62cf50b

~~~~~python
from nl580 import *
from zipfile import ZipFile
def item():
 f=T/'terrain-20261226-193/liste2.json'
 assert f.resolve()==f and sha(f)=='b51d6b9c1c02fcf147b9b6215c591b12630fcc476c10b36df4518326aca4a559'
 a,=[r for r in json.loads(f.read_bytes())['data']if r['slug']=='sentiers-de-randonnee-circuits-permanents-ivv']
 assert a['license']=='cc-zero'and a['organization']['name']=="Ministère de l'Economie - Direction générale du tourisme"
 z,=[x for x in a['resources']if x['id']=='<id>']
 assert z['url']=='<source-url> z['format']=='zip'
 return z['url']
def check(key,b,row):
 assert b[:2]==b'PK'
 with ZipFile(io.BytesIO(b))as z:
  files=z.infolist();assert 0<len(files)<=1000 and sum(x.file_size for x in files)<150000000
  gpx=[x for x in files if x.filename.lower().endswith('.gpx')]
  assert 0<len(gpx)<=350
  for x in gpx:
   assert x.file_size<=4000000
   xml=validxml(z.read(x));assert xml.tag.endswith('gpx')
  row['gpx_members']=len(gpx)
if __name__=='__main__':
 run(582,'lu',[('luivv',item(),'zip',25000000)],{'data.geoportail.lu'},'--get'in sys.argv,check)
~~~~~

## 早期/采集接续-583/new_ground_agent/native582.py

同文位置 后期/new_ground_agent/native582.py

原文 SHA-256 988b4aac48eadd3df94363ea0d8181f73a52d2bc390102142a93da342204243a

~~~~~python
from kml582 import *
def request(read,u,row):
 d=read.rules(u,row);time.sleep(max(0.,read.last+d-time.monotonic()));read.last=time.monotonic()
 assert u.startswith('<source-url>
 with requests.Session()as s:
  s.auth=lambda r:r;s.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
  with s.get(u,stream=True,allow_redirects=False,timeout=(15,45))as r:
   row['http']=r.status_code
   for k in ('Content-Type','Content-Length','ETag','Last-Modified'):
    if k in r.headers:row[k]=r.headers[k]
   if r.status_code in (400,500)and 'xml'in row.get('Content-Type',''):
    b=r.raw.read(8193,decode_content=True)
    if len(b)<=8192:
     x=validxml(b)
     row['errortag']=x.tag
     row['code']=[z.get('exceptionCode')for z in x.findall('.//{*}Exception')][:3]
     text=' '.join(' '.join(x.itertext()).split())
     if re.fullmatch('[a-z0-9 .:?!_,=;()%-]{1,320}',text,re.I):row['reason']=text
   assert r.status_code==200 and r.headers.get('Content-Encoding','identity')=='identity'
   b=r.raw.read(2000001,decode_content=False);assert 100<len(b)<=2000000 and ('Content-Length'not in row or int(row['Content-Length'])==len(b))
   row['sha']=hashlib.sha256(b).hexdigest();row['size']=len(b)
   return b
def sample(mode):
 parts='seg'in mode
 objs=list(selected(parts));assert len(objs)==(7 if parts else 2)
 for p in sorted(objs,key=lambda t:t['metric_max_step_m']):
  if mode.startswith('pilot')and p['id']!=914:continue
  if mode.startswith('diag')and p['id']!=722:continue
  if mode.endswith('4326'):p['url']+='&srsName=EPSG%3A4326'
  if mode.endswith('only'):p['url']=p['url'].split('&typeNames=')[0]
  if mode.endswith('rd'):p['url']+='&srsName=EPSG%3A28992'
  p['key']=p['key']+'_'+mode
  yield p
def get(mode,want):
 assert re.fullmatch('(pilot|diag|seg)(only|rd|4326)?',mode)
 plans=list(sample(mode));f,log=where(582)
 past=[t for i in (580,581,582,583)for t in rows(i)]
 known=index87('路线来源',157)
 urls={t.get('下载地址')for t in known}|{v['url']for v in past}
 digests={t.get('路线摘要')for t in known}|{v.get('sha')for v in past}
 assert not {v['url']for v in plans}&urls
 assert not {v['key']for v in plans}&{v['key']for v in past}
 assert not {v['id']for v in plans}&{v.get('id')for v in past if v.get('file')}
 pin=N/('582_native_'+mode+'.json')
 setting=dict(code=sha(N/'native582.py'),links=sha(N/'kml582.py'),walks=sha(source('frwalks',581)),catalog=sha(source('nlwandelroutes',581)),wfs=sha(source('friescap',581)),folder=f.name,items=plans)
 assert pin.resolve()==pin
 if not pin.exists():
  assert not want
  with pin.open('x',encoding='utf8')as w:json.dump(setting,w,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==setting
 print('registered',sha(pin),len(plans),flush=True)
 if not want:return
 read=Reader({PUB})
 for plan in plans:
  u=plan['url'];row=dict(plan,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
  try:
   b=request(read,u,row);assert row['sha']not in digests
   ll=coordinates(b);row.update(align(plan,ll));assert row['alignment_m']<1.
   if not f.exists():f.mkdir(exist_ok=False)
   q=f/('582_fries_'+str(row['id'])+'.kml')
   assert q.resolve()==q and q.parent==f and not q.exists()and not any(T.glob('terrain-*/'+q.name))
   with q.open('xb')as out:out.write(b)
   assert sha(q)==row['sha'];row['file']=q.name;digests.add(row['sha'])
  except (requests.RequestException,AssertionError,etree.Error,ValueError,RuntimeError,OSError)as e:
   row['stop']=type(e).__name__;row['line']=traceback.extract_tb(e.__traceback__)[-1].lineno
  with log.open('a',encoding='utf8')as out:out.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(row['key'],row.get('http'),row.get('size'),row.get('alignment_m'),row.get('stop','ok'),row.get('code'),row.get('reason'),flush=True)
  if 'stop'in row and row.get('http')not in (404,410):break
if __name__=='__main__':get(sys.argv[1],'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/neighbors582.py

同文位置 后期/new_ground_agent/neighbors582.py

原文 SHA-256 3fb9e821fc419890bbc3dcaab83a1d765f4b69f613d43a94d2e25fc58aba5425

~~~~~python
"""Report actual spatial contacts, preserving the previous split decision."""
from audit582 import *
from windows68 import cKDTree
def analyze():
 cfg,f,allpts,q,meta=kml();ll=cart(allpts);tree=cKDTree(ll);ten=cart(q);tq=cKDTree(ten);cells=lib.cells16(allpts);cube=set(code68(ll));labels,pts=oldpoints()
 touches=[];dmin=np.full(len(q),np.inf)
 for label,line in zip(labels,pts):
  b=cart(line)
  if np.min(np.linalg.norm(b-ll[0],axis=1))>45000:continue
  near=tq.query(b)[0];nearest=tree.query(b)[0];other=cKDTree(b).query(ten)[0]
  de=len(set(code68(b))&cube);dl=len(lib.cells16(line)&cells)
  dmin=np.minimum(dmin,other)
  if de or dl or nearest.min()<5100.:
   row=dict(key=label['key'],group=label.get('group',''),d_m=float(nearest.min()),mesh=de,ll=dl,frac_new_30=float(np.mean(other<30)),frac_old_30=float(np.mean(near<30)))
   touches.append(row)
 out=dict(station_sha=meta['station_sha'],origin=meta['raw_sha'],method=sha(N/'neighbors582.py'),near_30=int((dmin<30).sum()),near_100=int((dmin<100).sum()),total=len(q),conflicts=sorted(touches,key=lambda v:v['d_m']))
 print(len(touches),out['near_30'],out['near_100'],out['total'],out['conflicts'][:1],flush=True)
 write('香港空间交叉582.json',out)
if __name__=='__main__':analyze()
~~~~~

## 早期/采集接续-583/new_ground_agent/nl580.py

同文位置 早期/采集接续-589/new_ground_agent/nl580.py、后期/new_ground_agent/nl580.py

原文 SHA-256 07e39bdd73aded8d40a3eee1a98570a676a275dadf441f8953a6ea08c93b6493

~~~~~python
"""Public, explicit provider links only. Every item registered offline; no GPX coordinates sent."""
from pathlib import Path
import requests,hashlib,time,sys,io,json,re,datetime
from urllib import robotparser
from urllib.parse import urljoin,urlsplit
from lxml import html,etree
N=Path(__file__).resolve().parent
P=N.parent
T=Path('<local-path>')
NL='https://www.natuurmonumenten.nl/'
PD='<source-url>
def sha(f):
 h=hashlib.sha256()
 with f.open('rb')as s:
  for b in iter(lambda:s.read(65536),b''):h.update(b)
 return h.hexdigest()
def where(i):
 assert 580<=i<=583 and T.is_dir()and T.resolve()==T
 folder=T/f'terrain-20261227-{i}'
 log=N/f'citations{i}.jsonl'
 assert folder.resolve()==folder and log.resolve()==log and not folder.is_junction()
 return folder,log
def rows(i):
 f,log=where(i)
 return [json.loads(b)for b in log.read_bytes().splitlines()]if log.exists()else []
def source(key,i=580):
 f,_=where(i)
 r,=[v for v in rows(i)if v['key']==key]
 q=f/r['file']
 assert q.resolve()==q and q.parent==f and sha(q)==r['sha']
 return q
def previous(i,key):
 j=json.loads((P/f'供给查询{i}.json').read_bytes())[key]
 q=T/f'terrain-20261226-{i}'/j['file']
 assert q.resolve()==q and sha(q)==j['sha']
 return q.read_text('utf8')
def validxml(data):
 assert b'<!DOCTYPE'not in data.upper() and b'<!ENTITY'not in data.upper()
 return etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
class Reader:
 def __init__(self,hosts):self.hosts=hosts;self.last=0;self.bots={}
 def get(self,url,store,limit,delay):
  assert urlsplit(url).scheme=='https'and urlsplit(url).netloc in self.hosts and not urlsplit(url).fragment
  time.sleep(max(0,self.last+delay-time.monotonic()));self.last=time.monotonic()
  with requests.Session()as s:
   s.auth=lambda r:r;s.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with s.get(url,stream=True,allow_redirects=False,timeout=(15,45))as r:
    store['http']=r.status_code
    for q in ('Content-Length','Content-Type','ETag','Last-Modified','Content-Range','Accept-Ranges','Content-Encoding'):
     if q in r.headers:store[q]=r.headers[q]
    if r.status_code!=200:
     if r.is_redirect:
      u=urljoin(url,r.headers['Location']);w=urlsplit(u)
      if w.scheme=='https' and not w.query and not w.fragment and not w.username:store['redirect']=u
     return b''
    assert store.get('Content-Encoding','identity')=='identity'
    if 'Content-Length'in store:assert 0<int(store['Content-Length'])<=limit
    buf=bytearray()
    for b in r.raw.stream(min(limit,32768),decode_content=False):
     buf.extend(b);assert len(buf)<=limit and time.monotonic()-self.last<240
    assert buf and ('Content-Length'not in store or len(buf)==int(store['Content-Length']))
    store.update(size=len(buf),sha=hashlib.sha256(buf).hexdigest())
    return bytes(buf)
 def rules(self,url,item):
  host=urlsplit(url).netloc
  if host not in self.bots:
   state={};item['robots']=state
   data=self.get('https://'+host+'/robots.txt',state,512000,4.)
   assert state['http']in (200,404)and b'<html'not in data.lower()
   bot=robotparser.RobotFileParser();bot.parse(data.decode('utf8',errors='replace').splitlines())
   rate=bot.request_rate('PublicTerrainResearch')
   state['maps']=[u for u in bot.site_maps()or [] if u.startswith('https://')and '?'not in u]
   self.bots[host]=(bot,max(4.,bot.crawl_delay('PublicTerrainResearch')or 0.,rate.seconds/rate.requests if rate else 0.))
  bot,delay=self.bots[host];item['allowed']=bool(bot.can_fetch('PublicTerrainResearch',url));assert item['allowed']
  return delay
def run(i,stage,calls,hosts,want=False,validator=None):
 f,log=where(i)
 existing=rows(i)
 assert not f.exists()or existing
 allrows=[v for k in range(580,584)for v in rows(k)]
 assert not set(x[0]for x in calls)&set(v['key']for v in allrows)
 assert not set(x[1]for x in calls)&set(v['url']for v in allrows)
 assert len(set(x[1]for x in calls))==len(calls)and len(set(x[0]for x in calls))==len(calls)
 assert all(re.fullmatch('[a-z0-9_-]+',v[0])and v[2]in ('xml','html','json','gpx','tif','zip','pdf')and urlsplit(v[1]).netloc in hosts and 0<v[3]<=150000000 for v in calls)
 rec={'folder':f.name,'stage':stage,'reader':sha(N/'nl580.py'),'entry':sha(Path(sys.argv[0]).resolve()),'calls':calls}
 pin=N/f'{i}_{stage}.json'
 assert pin.parent==N and pin.resolve()==pin
 if not pin.exists():
  assert not want
  with pin.open('x',encoding='utf8')as w:json.dump(rec,w,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==json.loads(json.dumps(rec))
 print('registered',i,stage,len(calls),sha(pin),flush=True)
 if not want:return
 r=Reader(hosts);stops=set()
 for key,u,ext,limit in calls:
  h=urlsplit(u).netloc
  if h in stops:continue
  row=dict(key=key,url=u,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
  try:
   d=r.rules(u,row)
   b=r.get(u,row,limit,d)
   assert b
   if ext=='xml':row['root']=validxml(b).tag;assert not row['root'].lower().endswith('html')
   if ext=='html':
    doc=html.fromstring(b.decode('utf8'));title=' '.join(doc.xpath('//title/text()')).strip()
    assert title and not re.search('just a moment|captcha|access denied|forbidden|robot check|please wait|not found|verify you are',title,re.I)
    row['title']=title[:200]
   if ext=='gpx':
    x=validxml(b);assert x.tag.endswith('gpx')and len(x.xpath('//*[local-name()="trkpt" or local-name()="rtept"]'))>10
   if ext=='json':assert isinstance(json.loads(b), (list,dict))
   if ext in ('tif','zip','pdf'):assert validator
   if validator:validator(key,b,row)
   other=[v for v in allrows if v.get('sha')==row['sha']and 'file'in v]
   if other:row['duplicate']=other[0]['key']
   else:
    if not f.exists():f.mkdir(exist_ok=False)
    name=f'{i}_{key}.{ext}';q=f/name
    assert q.resolve()==q and q.parent==f and not q.exists()and not any(T.glob('terrain-*/'+name))
    with q.open('xb')as w:w.write(b)
    assert sha(q)==row['sha'];row['file']=name
  except (requests.exceptions.RequestException,OSError,AssertionError,ValueError,etree.Error,RuntimeError)as e:
   row['stop']=type(e).__name__;row['line']=__import__('traceback').extract_tb(e.__traceback__)[-1].lineno
   if row.get('http')not in (301,302,307,308,404,410)and row.get('allowed')is not False:stops.add(h)
  with log.open('a',encoding='utf8')as w:w.write(json.dumps(row,ensure_ascii=False)+'\n')
  allrows.append(row)
  print(key,row.get('http'),row.get('size'),row.get('stop',row.get('duplicate','ok')),flush=True)
if __name__=='__main__':
 assert '<source-url> previous(192,'natuur1')
 assert 'href="/winterwandelingen"'in previous(189,'natuur')
 run(580,'nl',[
 ('nlsyndicate',NL+'api/routes?_format=rss','xml',7500000),
 ('nltop',NL+'winterwandelingen','html',5000000),
 ('pdcap',PD+'request=GetCapabilities&service=WCS&version=2.0.1','xml',5000000)],{'www.natuurmonumenten.nl','service.pdok.nl'},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/ogc582.py

同文位置 后期/new_ground_agent/ogc582.py

原文 SHA-256 7b78de57c2cfe0dfe296dc3ffdb1f4a1e4bf5f48d335d8e7d87445947a3b2084

~~~~~python
"""Final WFS request template: native QName punctuation and documented layer, no WGS conversion override."""
import native582 as n
from urllib.parse import urlencode
import sys
orig=n.sample
def explicit(mode):
 for r in orig(mode):
  u,t=n.basefr()
  assert t=='PGR:Historische_Wandelpaden'
  rid='Historische_Wandelpaden.'+str(r['id'])
  r['url']=u+urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',typeNames=t,outputFormat='KML',resourceID=rid),safe=':')
  r['key']='fries_'+str(r['id'])+'_ogc';r['template']=n.sha(n.N/'ogc582.py')
  yield r
if __name__=='__main__':
 assert sys.argv[1]in ('pilotrd','diagrd','segrd')
 n.sample=explicit
 n.get(sys.argv[1],'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/open581.py

同文位置 后期/new_ground_agent/open581.py

原文 SHA-256 e7b5159e0d0c5fdbbfeef149fa74ab2e6fa54b0078c545085452c2ec0d5d1f34

~~~~~python
from nl580 import *
origins={'nlgov':'https://data.overheid.nl/','chgov':'https://opendata.swiss/','begov':'https://data.gov.be/','nzgov':'https://catalogue.data.govt.nz/'}
if __name__=='__main__':
 y={urlsplit(t.get('source')or'').netloc for z in P.glob('供给查询*.json')for t in json.loads(z.read_bytes()).values()if isinstance(t,dict)}
 todo=[(k,u,'html',4000000)for k,u in origins.items()if urlsplit(u).netloc not in y]
 run(581,'portals',todo,{urlsplit(u).netloc for u in origins.values()},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/pages580.py

同文位置 后期/new_ground_agent/pages580.py

原文 SHA-256 6e913d86649fa464acfb315f36ece68ff2226e196477164d5ae8e43524b7e29e

~~~~~python
from nl580 import *
sample='51835 51596 50090 50165 48467 48462 51913 50083'.split()
rss={a.findtext('id'):a for a in validxml(source('nlsyndicate').read_bytes()).iter('item')}
def pages():
 for k in sample:
  a=rss[k]
  assert 2<=float(a.findtext('lengthInKm'))<=10 and 'Wandelen'in a.xpath('tags/tag/label/text()')
  yield ('nm'+k,a.findtext('link'),'html',4000000)
if __name__=='__main__':
 assert 'dtm_05m'in source('pdcap').read_text('utf8')
 run(580,'pages',[('pddes',PD+'request=DescribeCoverage&service=WCS&version=2.0.1&coverageid=dtm_05m','xml',1000000),*pages()],{'www.natuurmonumenten.nl','service.pdok.nl'},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/paired582.py

同文位置 后期/new_ground_agent/paired582.py

原文 SHA-256 247630e6c8d8170c68c93b91b3607a136710aba563f36dfe8538f2ffd059d5a9

~~~~~python
"""A second authority can describe the same path. Geometry-only, no training or held-out labels."""
from neighbors582 import *
def compare():
 cfg,f,cloud,q,meta=kml()
 raw=source('hkamo95',582);assert sha(raw)==meta['raw_sha']
 a,=[r for r in index87('路线来源',159)if r.get('来源编号')=='HKAFCD-HK_1']
 z,=[r for r in index87('路线分类',159)if r['版本ID']==a['版本ID']]
 assert z['来源类型']=='公共步道'and z['国家或地区']=='中国香港'
 fp=S.locate(z['目标路径']);assert fp.resolve()==fp and sha(fp)==a['路线摘要']
 def line(p):
  root=validxml(p.read_bytes());g,=root.findall('.//{*}LineString')
  return np.asarray([list(map(float,s.split(',')[:2]))for s in g.findtext('{*}coordinates').split()])
 x=xy149(line(fp));y=xy149(line(raw))
 dx=x[1:]-x[:-1];dd=(dx*dx).sum(1)
 assert np.all(dd>0)
 def nearest(b):
  out=[]
  for pt in b:
   s=np.clip(np.sum((pt-x[:-1])*dx,1)/dd,0.,1.)
   d=np.linalg.norm(x[:-1]+s[:,None]*dx-pt,axis=1)
   i=np.argmin(d);out.append((float(i+s[i]),float(d[i])))
  return np.asarray(out).T
 pos,err=nearest(y);step,dist=nearest(xy149(q))
 labs,pts=oldpoints();prior,=[p for r,p in zip(labs,pts,strict=True)if r['key']=='HKAFCD-HK_1']
 gaps,ix=cKDTree(cart(prior)).query(cart(q));assert np.all(np.diff(ix)>=0)and int(ix[0])==0 and int(ix[-1])==116 and gaps.max()<30.
 doc=dict(method=sha(N/'paired582.py'),new_raw=meta['raw_sha'],old_raw=sha(fp),old_version=a['版本ID'],old_key='HKAFCD-HK_1',new_key=cfg['id'],prior_stations=len(prior),matched_stations=len(q),first=int(ix[0]),last=int(ix[-1]),reversals=int(np.sum(np.diff(ix)<0)),gaps_m=list(map(float,np.percentile(gaps,[0,50,95,100]))),nearest_segment_m=list(map(float,np.percentile(dist,[0,50,95,100]))),native_vertices=len(y),native_max_deviation_m=float(err.max()),prior_vertices=len(x),start=float(pos[0]),end=float(pos[-1]))
 print(doc,flush=True);write('香港同段确认582.json',doc)
if __name__=='__main__':compare()
~~~~~

## 早期/采集接续-583/new_ground_agent/recordfailure583.py

同文位置 后期/new_ground_agent/recordfailure583.py

原文 SHA-256 34ada4db5bebe6d7d63bc88650c7611f87a79f2375eb7d80d621e390cf7531be

~~~~~python
"""Capture externally observed launcher timeout. No network, no reconstructed or incomplete file."""
from nl580 import *
folder,log=where(583)
pin=N/'583_retry.json'
assert sha(pin)=='c131e613e00d6e2d802053b6f86c9a1c165bcfbe4d49693413fbe7efffbb6dc4'
p=json.loads(pin.read_bytes())
assert sha(N/'recover583.py')==p['code'] and not (folder/'583_ahn_102_289.tif').exists()
assert sha(log)==p['previous'] and len(rows(583))==3
r=dict(key=p['key'],product='ahn_102_289',url=p['url'],plan=sha(pin),time=None,observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),evidence='外部受保护启动器退出码 1。观察到传输进度 2048000 字节，312 秒。随后底层 urllib3.exceptions.ReadTimeoutError 被启动器报告。未进入成功写入或脚本回执分支。',bytes_lower_bound=2048000,stop='urllib3.exceptions.ReadTimeoutError',reason='重试读取超时，未写入原件。外部实测记录，非程序成功回执。')
with log.open('a',encoding='utf8')as w:w.write(json.dumps(r,ensure_ascii=False)+'\n')
print(sha(log))
~~~~~

## 早期/采集接续-583/new_ground_agent/recover583.py

同文位置 后期/new_ground_agent/recover583.py

原文 SHA-256 4c32532d673f27e4921fac127eb771df1d10f77a6f68ee2f8580f852ec8c016f

~~~~~python
"""One retry of the exact failed fixed public product. Keep first response metadata, no partial output."""
from ahn583 import *
import traceback
size=2909671
def retry():
 info=list(calls583());folder,log=where(583)
 old=rows(583);assert len(old)==3 and sum('file'in r for r in old)==2
 first=old[-1];k,u,fmt,limit=info[-1]
 assert first['key']==k=='ahn_102_289'and first['url']==u and first['plan']==sha(N/'583_ahn.json')
 assert first['http']==200 and int(first['Content-Length'])==size and first['line']==60 and first['stop']=='AssertionError'
 assert sha(N/'583_ahn.json')=='575bc10cfe240e3c87dbcc489164b1fb51e1e208f50d0f01d26a6e5a65f8063c'
 key=k+'_retry';path=folder/('583_'+k+'.tif');pin=N/'583_retry.json'
 assert path.resolve()==path and path.parent==folder and not path.exists()and not any(T.glob('terrain-*/'+path.name))
 plan=dict(key=key,previous=sha(log),origin=first['plan'],code=sha(N/'recover583.py'),url=u,size=size,soft_deadline=600,attempts=1)
 assert pin.resolve()==pin
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as w:json.dump(plan,w,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==plan;print('registered',sha(pin),flush=True)
 if '--get'not in sys.argv:return
 row=dict(key=key,product=k,url=u,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),plan=sha(pin))
 task=Reader({'service.pdok.nl'})
 try:
  d=task.rules(u,row);time.sleep(max(0.,task.last+d-time.monotonic()));start=time.monotonic()
  with requests.Session()as s:
   s.auth=lambda r:r;s.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with s.get(u,stream=True,timeout=(15,55),allow_redirects=False)as r:
    row['http']=r.status_code;row['Content-Type']=r.headers.get('Content-Type');row['Content-Length']=r.headers.get('Content-Length')
    assert row['http']==200 and row['Content-Type']=='image/tiff'and row['Content-Length']==str(size)and r.headers.get('Content-Encoding','identity')=='identity'
    buf=bytearray();next_step=512000
    for b in r.raw.stream(16384,decode_content=False):
     buf.extend(b);row['read']=len(buf);assert len(buf)<=size and time.monotonic()-start<600
     if len(buf)>=next_step:
      print(len(buf),round(time.monotonic()-start),flush=True);next_step+=512000
    assert len(buf)==size
    row['sha']=hashlib.sha256(buf).hexdigest();row['size']=len(buf)
    assert row['sha']not in {v['sha']for v in old if 'file'in v}
    image(k,bytes(buf),row)
    with path.open('xb')as out:out.write(buf)
    assert sha(path)==row['sha'];row['file']=path.name
 except (requests.RequestException,AssertionError,etree.Error,RuntimeError,OSError,ValueError)as e:
  row['stop']=type(e).__name__;row['line']=traceback.extract_tb(e.__traceback__)[-1].lineno
 with log.open('a',encoding='utf8')as out:out.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(k,row.get('http'),row.get('size'),row.get('stop','ok'),flush=True)
if __name__=='__main__':retry()
~~~~~

## 早期/采集接续-583/new_ground_agent/sport581.py

同文位置 后期/new_ground_agent/sport581.py

原文 SHA-256 3984acbb169a70b85f5f459c30df6b5d9a4f559784072c8825b2f817b5320044

~~~~~python
from ckan581 import *
if __name__=='__main__':
 assert base in html.fromstring(source('nlapi',581).read_text('utf8')).xpath('//a/@href')
 old={v['url']for v in rows(581)}
 calls=[('nl_sport_'+k,base+'action/package_search?q='+k+'&rows=60','json',6500000)for k in ('hardlooproutes','wandelpaden','wandelen','wandelingen')]
 assert all(v[1]not in old for v in calls)
 run(581,'sport',calls,{'data.overheid.nl'},'--get'in sys.argv,validate)
~~~~~

## 早期/采集接续-583/new_ground_agent/terms580.py

同文位置 后期/new_ground_agent/terms580.py

原文 SHA-256 0137d025ea50f3044d7312f36eaf703e8ff1320b4a4a82dad89863043b8fa5d7

~~~~~python
from nl580 import *
s=source("nm51835").read_text("utf8")
links=set(urljoin(NL,u)for u in html.fromstring(s).xpath('//a/@href'))
assert {NL+'disclaimer',NL+'algemene-voorwaarden'}<=links
if __name__=='__main__':
 run(580,'terms',[('disclaimer',NL+'disclaimer','html',4000000),('conditions',NL+'algemene-voorwaarden','html',4000000)],{'www.natuurmonumenten.nl'},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/usgrid583.py

同文位置 后期/new_ground_agent/usgrid583.py

原文 SHA-256 3851b316e2efbf8440dfbc3e38034e0ca53cb59e5d27336fe35a2fd5727a94ae

~~~~~python
"""Only a geographic screen. A partly free map cell never counts as an additional route."""
from audit582 import *
from windows68 import cKDTree
from collections import Counter
def check():
 src=N/'美国空闲格网155.json';assert sha(src)=='0ff618c748ac942de84e1f7e85c177199687a47e23009225377a2c1b362150ef'
 items=json.loads(src.read_bytes())['partial_prior_screen']
 labels,pts=oldpoints();allxy=np.vstack(pts);xyz=cart(allxy);tree=cKDTree(xyz)
 assert len(labels)==1807
 oldcells=lib.cells16(allxy);ecef=set(code68(xyz));win,wc=windows()
 n=16;xy=np.column_stack([a.reshape(-1)for a in np.meshgrid(np.arange(n)+.5,np.arange(n)+.5)])/n
 radius=6371000.*np.pi/180.*512./10800./n*np.sqrt(.5)
 rows=[]
 for v in items:
  a,b=map(int,v['tag'].split('_'));ll=(xy+[a,b])*512./10800.
  assert not exclusion68(ll).any()
  z=cart(ll);do=tree.query(z)[0];dw=win.query(z)[0]
  impossible=(do+radius<5100.)|(dw+radius<5300.)
  distance=(do-radius>5100.)&(dw-radius>5300.)
  test=[i for i in np.flatnonzero(distance)if int(code68(z[i:i+1])[0])not in ecef|wc and not (lib.cells16(ll[i:i+1])&oldcells)]
  rows.append(dict(grid=v['tag'],area=v['group'],impossible=int(impossible.sum()),distance=int(distance.sum()),witnesses=len(test)))
 print(len(rows),Counter(v['area']for v in rows if v['witnesses']),flush=True)
 result=dict(study=sha(N/'usgrid583.py'),prior=sha(src),route_count=len(labels),window_count=win.n,subcells=n*n,radius_m=radius,domain='geometry only, no GT or model results',rows=rows)
 write('美国空闲复核583.json',result)
if __name__=='__main__':check()
~~~~~

## 早期/采集接续-583/new_ground_agent/void583.py

同文位置 后期/new_ground_agent/void583.py

原文 SHA-256 b28e66ffcec9e64817ee1a4ecd9d80a3102b27eb393a8c867457d6477d5b1aaa

~~~~~python
from audit583 import *
def diagnostics():
 d,allpts,rd=route();n=d['stations'];xy=rd[:n]
 keys=list(calls583());ras={}
 for k,_,_,_ in keys:
  r=[a for a in rows(583)if a['key']==k and 'file'in a]
  if not r:continue
  r,=r;ras[tiles[k]]=image(k,source(k,583).read_bytes(),r)
 hits=np.zeros(n,dtype=int);lost=np.zeros(n,dtype=int)
 for x,y in neighbors(xy):
  for i,j in tiles.values():
   use=(x//1000==i)&(y//1000==j)
   if (i,j)not in ras:lost[use]+=1;continue
   hits[use]+=np.isfinite(ras[i,j][999-y[use]%1000,x[use]%1000])
 gaps=(hits<4)&(lost==0);ix=np.flatnonzero(gaps)
 def runs(a):
  if not len(a):return []
  return np.split(a,np.flatnonzero(np.diff(a)>1)+1)
 s=d['length_m']/(n-1);voids=[]
 for group in runs(ix):
  i,j=int(group[0]),int(group[-1])
  q=xy[group];eps=np.minimum(q%2000,2000-q%2000).min()
  voids.append(dict(from_index=i,to_index=j,count=len(group),from_m=round(i*s,3),to_m=round(j*s,3),first_to_last_m=round((j-i)*s,3),between_valid_neighbors_m=round((j-i+2)*s,3)if i>0 and j+1<n and hits[i-1]==hits[j+1]==4 else None,minimum_edge_distance_m=round(float(eps),3),valid_corners=hits[group].tolist()))
 result=dict(method=sha(N/'void583.py'),grid='AHN4 WCS DTM 2m, RD New',receipts=sha(where(583)[1]),station_hash=d['station_hash'],total=n,full=int((hits==4).sum()),missing_tile=int((lost>0).sum()),voids=voids,eligible=False)
 print(result,flush=True)
 if '--seal'in sys.argv:lock('荷兰缺口583.json',result)
if __name__=='__main__':diagnostics()
~~~~~

## 早期/采集接续-583/new_ground_agent/wfs581.py

同文位置 后期/new_ground_agent/wfs581.py

原文 SHA-256 2123f08315914f4016e206c42eec7d739ff1db4c0987d071099c4792179cf160

~~~~~python
from nl580 import *
from urllib.parse import urlencode
def plan():
 walks=json.loads(source('nlwandelroutes',581).read_bytes())['result']['results']
 for k,n in [('fries','57072'),('utr','83722')]:
  d,=[v for v in walks if v['name'].startswith(n+'-')]
  assert d['license_id']=='http://creativecommons.org/publicdomain/mark/1.0/deed.nl'
  u,=[v['url']for v in d['resources']if v['format'].endswith('WFS_SRVC')]
  yield k+'cap',u+'?service=WFS&request=GetCapabilities&version=2.0.0','xml',10000000
 q=T/'terrain-20261226-145/packages.json'
 assert sha(q)=='de14f9405f26a12a2d3aa727d469c93799dee3a3a298762d72c44252ec81f27c'
 id='hk-lcsd-csdi-fitness-walking-tracks'
 assert id in json.loads(q.read_bytes())['result']and not q.with_name(id+'.json').exists()
 yield 'lcsd','<source-url>
 a=json.loads((P/'政府步道许可145.json').read_bytes())['items']
 n='hk-devb-htrails-heritage-trails-established-by-amo.json';x=q.with_name(n)
 assert sha(x)==a[n]['sha']
 u,=[v['url']for v in json.loads(x.read_bytes())['result']['resources']if v['format']=='API']
 assert u=='<source-url>
 yield 'amo',u,'html',3000000
if __name__=='__main__':
 run(581,'wfs',list(plan()),{'geoportaal.fryslan.nl','services.geodata-utrecht.nl','data.gov.hk','portal.csdi.gov.hk'},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/receipt582.py

同文位置 后期/receipt582.py

原文 SHA-256 87f8b0f51b224fa2b6b3f2fdccad5245f8ffea3f57eafeebffb480d41032b27b

~~~~~python
"""Verify every prior row and all KML and elevation links of stage 159."""
from common87 import *
import sys,hashlib,json
from collections import Counter
def main(end=159):
 assert __debug__ and end==159
 job=L/'待导入/采集任务/terrain-20261227-582/job.json'
 assert job.resolve()==job and sha(job)=='07a6bb1487bfc19a05d67ec027ca56f14ee99d6f070382233e2cdd4662a3f2c7'
 spec=load(job)['items']
 def verify(key,cols):
  sig=lambda x:tuple(x[k]for k in cols)
  curr=index87(key,end)
  before=index87(key,end-1)
  d={sig(x):x for x in curr};assert len(d)==len(curr)
  for x in before:assert d.pop(sig(x))==x
  print(key,len(before),len(d),flush=True)
  return d,curr
 cls,allc=verify('路线分类',['版本ID'])
 links,alls=verify('路线来源',['版本ID','来源编号'])
 raw,stock=verify('资源',['路径'])
 ref,_=verify('路线资源',['版本ID','资源路径'])
 assert len(cls)==len(links)==1
 assert len(raw)==1 and len(ref)==6,(list(raw),list(ref))
 index={r['路径']:r for r in stock}
 assets={};rows=[]
 for task in spec:
  k=task['来源编号'];s,=[r for r in alls if r['来源编号']==k]
  vid=s['版本ID'];r,=[q for q in allc if q['版本ID']==vid]
  assert (vid,)in cls and r['年份']==task['年份'] and r['来源类型']==task['来源类型']
  assert s['下载地址']==task['下载地址'] and s['来源页']==task['来源页']
  path=r['目标路径'];fp=S.locate(path);assert fp.resolve()==fp
  assert r['SHA256']==sha(fp)==task['SHA256']==s['路线摘要']==index[path]['SHA256']
  assert raw.pop((path,))==index[path] and path.endswith('.kml')
  known={}
  for a in task['独立测绘']:
   name=a.get('资源路径')
   if not name:
    name='/'.join(['其他数据源','独立测绘',a['地区'],a['发布机构'],a['产品'],a['批次'],'原件',Path(a['文件']).name])
    assert a['SHA256']==index[name]['SHA256']and a['来源']==index[name]['来源']and raw.pop((name,))==index[name]
   assert index[name]['类别']=='独立测绘' and name not in known
   known[name]=a['关联依据']
  count=Counter()
  for v,n in list(ref):
   if v!=vid:continue
   desc=ref.pop((v,n));src=index[n];count[src['类别']]+=1
   assert desc['路线摘要']==r['SHA256']and desc['资源摘要']==src['SHA256']==sha(S.locate(n))
   if src['类别']=='独立测绘':assert desc['依据']==known.pop(n)
   assets[n]=src['SHA256']
  assert not known and count['独立测绘']==len(task['独立测绘'])
  assert count['NASA']==count['JAXA']==1
  rows.append(dict(key=k,id=vid,file=path,sha=sha(fp),links=dict(count)))
 assert not raw and not ref and len(assets)==6
 result=dict(job=sha(job),end=end,prior=end-1,rows=rows,assets=assets,code=sha(H/'receipt582.py'))
 name='路线核验582.json'
 if not (H/name).exists():write(name,result)
 assert load(H/name)==result
 print(sha(H/name))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-589/bundle589.py

同文位置 后期/bundle589.py

原文 SHA-256 6a2293ca6bd7a5b5a3f893979e6c869a78a5035ec049c64e988c1bcaff6e67f7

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
 assert __debug__ and D.resolve()==D and D.parent.is_dir()and (W==D if sys.argv[1:]==['--verify']else not D.exists())
 files={}
 def include(k,h=None):
  f=W/k
  assert f.resolve()==f and f.is_relative_to(W)and '..'not in Path(k).parts
  v=sha(f)
  if h is not None:assert v==h
  files[k]=v
  return json.loads(f.read_bytes())if f.suffix=='.json'else None
 for k in '采集接续589.md bundle589.py bw587.py sl588.py sl589.py 设计587.md 设计588.md 设计589.md'.split():include(k)
 base=D.parent.parent/'路线原料库'
 def ref(loc,h,size=None):
  assert loc.resolve()==loc and loc.is_relative_to(base)and sha(loc)==h
  if size is not None:assert loc.stat().st_size==size
 loc='new_ground_agent/'
 doc=include(loc+'科罗拉多增量留档584-586.json','16cacdea6282752a7f0ef560afe17c581f4e0b88e375862d4dfad0ba1885ad76')
 include(loc+'科罗拉多采集说明584-586.md','a6a176fd6eec4e3f95733ae8794397f8dc2927127c229fc584f1272b5e659165')
 include(loc+'archive586.py',doc['method'])
 include(loc+'科罗拉多底图584.json',doc['existing_ground']['inventory'])
 for k,v in doc['receipt_sha'].items():include(loc+k,v)
 for k,v in doc['plans'].items():
  include(loc+k,v['sha'])
  for h,name in v['methods'].items():include(loc+name,h)
 count=0
 for row in doc['rows']:
  if row.get('source_path'):
   ref(base/row['source_path'],row['sha256'],row['size']);count+=1
 assert count==48 and len(doc['rows'])==63
 de=include('测绘元数据587.json','a34c081e345617fe9f4aa700bd1ad8ef02d80848a864399b53b3833abdc8aa80')
 for k,h in zip(('bwdgm.html','bwod.html'),de['catalog'],strict=True):ref(base/'待导入/采集任务/terrain-20261226-241'/k,h)
 for j,pin,h in [(588,'d8397240f5a06a7a9aeccaf04b5ca51f28b9266fd9658bec7d99829a2340d215','e403190b4c7faab59c38fb66928f3d4bec835ae7b32b565fa1bd3eeaaf0749f7'),(589,'9f7109abc2ad3c31ef4cd6c0ed6d144b6131de5d3ece5ca04ab6d0e7f0a878b5','bf3cae9e5d45a77c664c64c621d3f5aadc06f5492db43333b9129121a6d16179')]:
  a=include('资料请求'+str(j)+'.json',pin)
  assert sha(W/f'sl{j}.py')==a['script']
  name=loc+'公开目录回执'+str(j)+'.jsonl';include(name,h)
  for row in map(json.loads,(W/name).read_text(encoding='utf8').splitlines()):
   assert row['plan']==pin and sha(D.parent/'采集接续-579'/loc/'catalog569.py')==row['script']
   if row.get('file'):
    ref(base/f'待导入/采集任务/terrain-20261227-{j}'/row['file'],row['sha'],row['bytes']);count+=1
 assert count==52
 for k in files:
  if k.endswith('.py'):compile((W/k).read_bytes(),k,'exec')
 b=json.dumps(files,sort_keys=True,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(b).hexdigest()
 print(len(files),sum((W/k).stat().st_size for k in files),h)
 if sys.argv[1:]==['--verify']:
  assert sha(D/'接续清单589.json')==h;return
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[h]
 D.mkdir()
 for k,v in sorted(files.items()):
  f=D/k;assert f.resolve()==f and f.is_relative_to(D)
  f.parent.mkdir(exist_ok=True,parents=True)
  with (W/k).open('rb')as src,f.open('xb')as dst:shutil.copyfileobj(src,dst)
  assert sha(f)==v
 a=D/'接续清单589.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-589/bw587.py

同文位置 后期/bw587.py

原文 SHA-256 5a5babe2bca9bca1e9e383410203a66600282557d6cbb4b5f61a63b75d442613

~~~~~python
from pathlib import Path
import json,hashlib,sys,requests,urllib.robotparser as bot,xml.etree.ElementTree as et,time
from urllib.parse import urlsplit
P=Path(__file__).resolve().parent
LIB=Path('<local-path>')
ROOT=LIB/'待导入/采集任务'
TARGET=ROOT/'terrain-20261227-587'
OLD=ROOT/'terrain-20261226-241'
CODE='<id>'
HOST='https://metadaten.geoportal-bw.de'
URL=HOST+'/geonetwork/srv/api/records/'+CODE+'/formatters/xml'
KEY='35f3fac49fe5e1432b3fa3a3e54cfed905ec204922b77aa1fe815ce1f88b64b1'
def sha(p):
 assert p.resolve()==p
 return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert __debug__ and sha(P/'设计587.md')==KEY
 assert LIB.resolve()==LIB and TARGET.resolve()==TARGET and TARGET.parent.is_dir()and not TARGET.exists()
 lock=P/'测绘元数据587.json';assert lock.resolve()==lock and not lock.exists()
 x=OLD/'bwdgm.html';y=OLD/'bwod.html'
 assert sha(x)=='6baae56d4584c0c501df850902a464ab627183daef2a0ba5de94ae96b7e6a6e6'and sha(y)=='5a6b953ab6d1405274d87d6fad6bde0f16aa5a3fcf867e0b1e7a3f9d123fe23d'
 assert (HOST+'/geonetwork/srv/ger/catalog.search#/metadata/'+CODE).encode()in x.read_bytes()+y.read_bytes()
 base=json.loads((LIB/'数据/VERSION.json').read_bytes())
 spec=json.loads((LIB/'文档/采集规范/当前版本.json').read_bytes())
 assert base['路线数']==2954 and spec['spec']==spec['原料库工具']=='1.0.1'
 assert not (LIB/'待导入/写入.lock').exists()
 if len(sys.argv)==1:print('checked',sha(P/'bw587.py'));return
 assert sys.argv[1:]==[KEY]
 a=dict(plan=KEY,code=sha(P/'bw587.py'),host=HOST,url=URL,catalog=[sha(x),sha(y)],time=time.time())
 def get(url,tag):
  with requests.Session()as s:
   s.auth=lambda req:req
   s.headers.update({'User-Agent':'PublicTerrainResearch/1.0','Accept-Encoding':'identity'})
   with s.get(url,allow_redirects=False,stream=True,timeout=(12,45))as r:
    a[tag]=r.status_code
    if r.status_code!=200:return b''
    assert r.headers.get('Content-Encoding','identity')=='identity'
    data=r.raw.read(3000000,decode_content=False)
    assert 0<len(data)<3000000 and int(r.headers.get('Content-Length',len(data)))==len(data)
    return data
 try:
  robots=get(HOST+'/robots.txt','rules')
  assert a['rules']in (200,404)and b'<html'not in robots.lower()
  rp=bot.RobotFileParser();rp.parse(robots.decode('utf8',errors='replace').splitlines())
  assert rp.can_fetch('PublicTerrainResearch',URL)
  rate=rp.request_rate('PublicTerrainResearch')
  time.sleep(max(3,rp.crawl_delay('PublicTerrainResearch')or 0,rate.seconds/rate.requests if rate else 0))
  data=get(URL,'http')
  if not data:a['stop']='http'
  else:
   assert b'<!DOCTYPE'not in data.upper()and b'<!ENTITY'not in data.upper()and CODE.encode()in data
   root=et.fromstring(data);assert 'metadata'in root.tag.lower()and b'DGM1'in data
   a['sha']=hashlib.sha256(data).hexdigest()
   a['links']=sorted(set(n.text.strip()for n in root.iter()if n.text and n.tag.endswith('}URL')and n.text.strip().startswith('https:')and not urlsplit(n.text.strip()).query))
   TARGET.mkdir(exist_ok=False);f=TARGET/'bw_dgm1.xml';assert f.resolve()==f and f.parent==TARGET
   with f.open('xb')as out:out.write(data)
   assert sha(f)==a['sha'];a['raw']=str(f.relative_to(LIB));a['size']=len(data)
 except (AssertionError,requests.RequestException,ValueError,et.ParseError)as e:a['stop']=type(e).__name__
 with lock.open('x',encoding='utf8')as out:json.dump(a,out,indent=1,ensure_ascii=False)
 print(a.get('rules'),a.get('http'),a.get('stop','verified'),a.get('size'),sha(lock))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-589/new_ground_agent/arav585.py

同文位置 后期/new_ground_agent/arav585.py

原文 SHA-256 78ddeb707f6a5e492957726a641d46899cfe2019dcd0a116be424958a858e220

~~~~~python
from co584 import *
def race():
 urls=links('arcol',585)
 for name in ('kendall','silverton-alpine'):
  u='https://aravaiparunning.com/'+name+'/'
  assert u in urls
  yield name,u,'html',2500000
if __name__=='__main__':order(585,'aravaipa',list(race()))
~~~~~

## 早期/采集接续-589/new_ground_agent/aravcanon585.py

同文位置 后期/new_ground_agent/aravcanon585.py

原文 SHA-256 165b926032d1a48b6d0d15a1a0e560dfd663a7e69982f2dd29e692470b6f89ff

~~~~~python
from arav585 import *
def primary():
 r,=[v for v in entries(585)if v['key']=='kendall'];z=next(v for v in entries(585)if v['key']=='arcol')
 assert r['robots']['http']==301 and r['robots']['redirect']=='https://www.aravaiparunning.com/robots.txt'and urlsplit(z['url']).netloc=='www.aravaiparunning.com'
 for k,u,t,limit in race():
  v=urljoin(r['robots']['redirect'],urlsplit(u).path)
  assert v==u.replace('https://aravaiparunning.com/','https://www.aravaiparunning.com/')
  yield k+'_canon',v,t,limit
if __name__=='__main__':order(585,'aravcanon',list(primary()))
~~~~~

## 早期/采集接续-589/new_ground_agent/archive586.py

同文位置 后期/new_ground_agent/archive586.py

原文 SHA-256 4fe7392be15bee83f4d25d5875e0244d8164ec65fb61b4e00be7bda06e8cd8b1

~~~~~python
"""Reconcile Colorado receipts, discovery-only evidence, and the fixed source inventory."""
from ready584 import *
from collections import Counter
def evidence():
 assert sha(N/'公开增量留档580-583.json')==PRIOR
 assert not paths(586)[0].exists()and not paths(586)[1].exists()
 raw=N/'科罗拉多底图584.json';assert sha(raw)=='78eecbd0d1051f4a62ca45aab424a285b8a0216cfff213332469a89c03dcc7ab'
 src=json.loads(raw.read_bytes());assert src['stage']==159 and src['method']==sha(N/'ready584.py')
 geo=N/'美国空闲复核583.json';assert sha(geo)==src['screen']and json.loads(geo.read_bytes())['study']==sha(N/'usgrid583.py')
 xs=list(src['sources'].values());assert len(xs)==55 and sum(x['ok']for x in xs)==14417920 and not any(x['void']or x['used']for x in xs)
 assert len(src['maps'])==6 and not src['missing_envelope']
 usgs=next(v for v in index87('资源',159) if v.get('产品')=='3DEP' and v['路径'].endswith('/usgs.txt'));f=S.locate(usgs['路径'])
 assert f.resolve()==f and sha(f)==usgs['SHA256']=='618ca2745083037fa4dd35403fe8c85e7b77f8f991d8de338bba15b5640a8ed5'
 meta=json.loads(f.read_bytes());assert 'Bare Earth DEM Dynamic' in meta['serviceDescription']
 prior=dict(stage=159,screen=sha(geo),inventory=sha(raw),provider_document=usgs['路径'],provider_document_sha=sha(f),provider=meta['copyrightText'],service='USGS 3DEP Bare Earth DEM Dynamic, multi-resolution source, 1/3 arcsec grid',area=Counter(x['area']for x in xs),n_images=len(xs),size=sum(x['size']for x in xs),pixels=sum(x['ok']for x in xs),maps=list(src['maps']),new_routes=0)
 files={sha(f):f.name for f in N.glob('*.py')};manifest={};found=[];skips=[];totals={};logs={}
 for i in (584,585):
  g,log=paths(i);logs[log.name]=sha(log);calls=entries(i)
  planned={};seen=set()
  for f in sorted(N.glob(f'co{i}_*.json')):
   o=json.loads(f.read_bytes());codes={v:files[v]for k,v in o.items()if k in ('helper','method','program','code')}
   assert codes
   manifest[f.name]=dict(sha=sha(f),methods=codes)
   tasks=o.get('items')or{'cogisfeed':o['url']}
   if isinstance(tasks,list):tasks={v[0]:v[1]for v in tasks}
   for name,url in tasks.items():
    slot=(name,sha(f));assert slot not in planned;planned[slot]=(url,f.name,sha(f))
  assert {v.name for v in g.iterdir()}=={r['file']for r in calls if 'file'in r}
  for r in calls:
   key=r['key'];slot=(key,r['plan']);u,plan,ph=planned[slot];assert u==r['url'] and ph==r['plan']and slot not in seen
   seen.add(slot);host=urlsplit(u).hostname
   assert safe(u)or(host=='catalog.data.gov'and key.startswith('federal_'))or(key in ('cpwseg','blmtrail') and urlsplit(u).query=='f=pjson')
   v=dict(batch=i,key=key,plan=plan,source=u,publisher_host=host,time=r['time'],http=r.get('http'),robots_http=r.get('robots',{}).get('http'),original_route=False,eligible_for_ingest=False)
   if 'file'in r:
    f=material(key,i);assert f.stat().st_size==r['size'] and r['http']==200 and r['allowed']
    assert f.suffix in ('.xml','.json','.html')
    if f.suffix!='.json':assert not re.search(r'(?i)\.(?:gpx|kml)',f.read_text('utf8'))
    if key=='blmtrail':rights='BLM 声明 Colorado Roads and Trails 数据为公有领域，文件为服务说明，不属于路线原件。'
    elif key=='cogisfeed':rights='州政府公开目录，许可按数据集各自判断。'
    elif key=='coterms':rights='COTREX 条款，发布者与第三方保留各自权利。'
    elif key.startswith('federal_')or host=='geodata.colorado.gov':rights='政府公开目录或元数据，不据此授予下游使用权。'
    else:rights='发布方页面取证，未核实对外再分发或转制授权。'
    v.update(source_path=f.relative_to(T.parent.parent).as_posix(),size=r['size'],sha256=r['sha'],rights=rights)
   else:
    if v['robots_http']in(301,403):why='robots_'+str(v['robots_http'])
    elif v['http']==403:why='http_403'
    elif key=='ourayhike':why='content_length_limit'
    elif key=='ouraymaps':why='size_or_duration_limit'
    else:why=r['stop']
    v.update(reason=why,rights='未取得原件及许可，不采纳。')
   found.append(v)
  for k in sorted(set(planned)-seen):
   skips.append(dict(key=k[0],plan=planned[k][1],reason='same_host_stopped',later_requested=any(k[0]==v['key']for v in calls)))
  totals[str(i)]=dict(planned=len(planned),logged=len(calls),stored=sum('file'in z for z in calls),bytes=sum(z['size']for z in calls if 'file'in z))
 assert {z['key']for z in skips}=={'cpwtrail','silverton-alpine','ouraymaps'}
 assert len({v['source'] for v in found})==len(found)
 assert len({z['sha256']for z in found if 'sha256'in z})==48
 tests={k:N/k for k in ['folder_check585.json','folder_result585.json']};v=json.loads(tests['folder_result585.json'].read_bytes());o=json.loads(tests['folder_check585.json'].read_bytes())
 assert o['method']==sha(N/'folder585.py') and v['method']==sha(tests['folder_check585.json'])and v['stop']=='ConnectTimeout'
 assert set(o['source'])=={sha(material(k,585))for k in ('orace50','orace100')}
 folder=dict(checks={k:sha(f)for k,f in tests.items()},host=v['host'],result='robots_connect_timeout',stored=0,query_params_used=False)
 ds=json.loads(material('cogisfeed').read_bytes())['dataset'];assert len(ds)==505
 reviewed={}
 for name in ('CPW Trail Segments','COTREX Trails','BLM Colorado Roads and Trails'):
  k,=[r for r in ds if r['title']==name];assert k['accessLevel']=='public'
  isblm=name.startswith('BLM')
  dist=[z['format']for z in k['distribution']];assert ('KML'in dist)==(not isblm)
  assert ('public domain'in k['license'])==isblm
  reviewed[name]=dict(provider=k['publisher']['name'],version=k['modified'],formats=dist,rights='明示公有领域'if isblm else'CPW 声明权属，未核实完整线路与再用范围')
 blm=json.loads(material('blmtrail').read_bytes());assert blm['supportedQueryFormats']=='JSON, geoJSON, PBF'
 discovery=dict(datasets=len(ds),reviewed=reviewed,blm_formats=blm['supportedQueryFormats'],route_eligible=0,folder=folder)
 summary=dict(schema='CO-discovery-1.0.0',method=sha(N/'archive586.py'),previous=PRIOR,existing_ground=prior,totals=totals,domains=len({x['publisher_host']for x in found}),directory=discovery,status586='reserved_unused',receipt_sha=logs,plans=manifest,not_requested=skips,rows=found)
 print(totals,summary['domains'],prior['area'],flush=True);pin('科罗拉多增量留档584-586.json',summary)
if __name__=='__main__':evidence()
~~~~~

## 早期/采集接续-589/new_ground_agent/co584.py

同文位置 后期/new_ground_agent/co584.py

原文 SHA-256 cbb17a99aa82bbd5a1d4fafcd2150c3979ae3070da4bb38774117995c41ea215

~~~~~python
"""Colorado public official discovery. No route coordinates, logins, endpoint probing or challenge retries."""
from nl580 import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import urllib3,traceback
PRIOR='cee11f2a72e72cc0502e8ab88370a5cac5fb3c12fb3d4eb10234b71b8851d6eb'
def paths(i):
 assert 584<=i<=586 and T.is_dir() and T.resolve()==T and N.resolve()==N
 g=T/f'terrain-20261227-{i}';log=N/f'catalog{i}.jsonl'
 assert g.resolve()==g and not g.is_junction()and log.resolve()==log
 return g,log
def entries(i):
 g,f=paths(i)
 return [json.loads(v)for v in f.read_bytes().splitlines()]if f.exists()else []
def material(k,i=584):
 z,=[v for v in entries(i)if v['key']==k]
 f=paths(i)[0]/z['file'];assert f.resolve()==f and f.parent==paths(i)[0]and sha(f)==z['sha']
 return f
def links(k,i=581):
 if i==581:
  f=source(k,i);rec,=[v for v in rows(i)if v['key']==k]
 else:
  f=material(k,i);rec,=[v for v in entries(i)if v['key']==k]
 a=html.fromstring(f.read_text('utf8'));base=rec['url']
 return sorted(set(urljoin(base,x).split('#')[0]for x in a.xpath('//a/@href')if x and not x.startswith(('#','mailto:','javascript:'))))
def safe(u):
 p=urlsplit(u)
 return p.scheme=='https' and p.hostname==p.netloc and not p.username and not p.query and not p.fragment and '..'not in p.path and not re.search('login|download-token|sign-in|oauth|profile|account|session|personal',u,re.I)
def remember(i,stage,items):
 assert sha(N/'公开增量留档580-583.json')==PRIOR
 assert sha(N/'美国空闲复核583.json')=='2b34931eaa584aa784b52d275ac0868709d24cea404f348528496115861832b1'
 g,log=paths(i);assert not g.exists()or entries(i)
 existing=[v for k in range(580,584)for v in rows(k)]+[v for k in range(584,587)for v in entries(k)]
 assert not {x[0]for x in items}&{v['key']for v in existing}
 seen={v['url']for v in existing}|{v.get('source')for f in P.glob('供给查询*.json')for v in json.loads(f.read_bytes()).values()if isinstance(v,dict)}
 assert not seen&{z[1]for z in items}
 assert 1<=len(items)<=12 and len({x[0]for x in items})==len({x[1]for x in items})==len(items)
 assert all(re.fullmatch('[a-z0-9_-]{1,52}',k)and safe(u)and ext in ('html','xml','json','pdf','gpx','kml')and 0<size<=8000000 for k,u,ext,size in items)
 for x in existing:
  if x.get('http')in (401,403,429)or x.get('robots',{}).get('http')in (401,403,429):
   assert urlsplit(x['url']).netloc not in {urlsplit(z[1]).netloc for z in items}
 info=dict(prior=PRIOR,helper=sha(N/'co584.py'),program=sha(Path(sys.argv[0]).resolve()),scope='公共科罗拉多标记步道，仅官方链接，先查下载与许可，公开固定编号，不含用户参数',inbox=g.name,items=items)
 pin=N/f'co{i}_{stage}.json';assert pin.resolve()==pin and pin.parent==N
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as w:json.dump(info,w,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==json.loads(json.dumps(info))
 print('registered',sha(pin),len(items),flush=True)
 return g,log,pin,existing
def order(i,stage,items,validate=None):
 g,log,pin,history=remember(i,stage,items)
 if '--get'not in sys.argv:return
 groups=defaultdict(list)
 for item in items:groups[urlsplit(item[1]).netloc].append(item)
 def group(p):
  host,tasks=p;r=Reader({host});out=[]
  for k,u,ext,limit in tasks:
   state=dict(key=k,url=u,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
   try:
    delay=r.rules(u,state)
    b=r.get(u,state,limit,delay);assert b
    if ext=='html':
     x=html.fromstring(b.decode('utf8'));title=' '.join(x.xpath('//title/text()')).strip()
     assert title and not re.search('verify you|robot check|captcha|challenge|access denied|please wait|forbidden|not found|just a moment|web security|verification required|sign in',title,re.I)
     state['title']=title[:160]
     state['routes']=len(set(a for a in x.xpath('//a/@href')if re.search(r'[.](gpx|kml)$',a,re.I)))
    if ext=='json':assert isinstance(json.loads(b),(dict,list))
    if ext=='xml':assert not validxml(b).tag.lower().endswith('html')
    if ext in ('kml','gpx','pdf'):assert validate
    if validate:validate(k,b,state)
    out.append((state,b,ext))
    print('read',k,state['size'],flush=True)
   except (requests.RequestException,urllib3.exceptions.HTTPError,ValueError,RuntimeError,AssertionError,OSError,etree.Error)as exc:
    state['stop']=type(exc).__name__;state['line']=traceback.extract_tb(exc.__traceback__)[-1].lineno
    out.append((state,None,ext));print('stopped',k,state.get('http'),state['stop'],flush=True)
    if state.get('http')not in (404,410):break
  return out
 with ThreadPoolExecutor(max_workers=2)as pool:
  for received in pool.map(group,groups.items()):
   for state,b,ext in received:
    assert g.resolve()==g and g.parent==T and log.resolve()==log
    if b:
     duplicate=next((v['key']for v in history if v.get('sha')==state['sha']and 'file'in v),None)
     if duplicate:state['duplicate']=duplicate
     else:
      if not g.exists():g.mkdir(exist_ok=False)
      f=g/(str(i)+'_'+state['key']+'.'+ext)
      assert f.resolve()==f and f.parent==g and not f.exists()and not any(T.glob('terrain-*/'+f.name))
      with f.open('xb')as stream:stream.write(b)
      assert sha(f)==state['sha'];state['file']=f.name
    history.append(state)
    with log.open('a',encoding='utf8')as fp:fp.write(json.dumps(state,ensure_ascii=False)+'\n')
 print('completed',sha(log),flush=True)
def first():
 assert all(not paths(i)[0].exists()and not paths(i)[1].exists()for i in (584,585,586))
 for origin,key,path in [('cotrex','coterms','/terms'),('ouray','ourayhike','/hiking'),('ouray','ouraymaps','/ouray-city-map'),('silverton','silvertonactivities','/things-to-do-in-silverton')]:
  url,=[s for s in links(origin)if urlsplit(s).path==path];yield key,url,'html',2500000
if __name__=='__main__':order(584,'initial',list(first()))
~~~~~

## 早期/采集接续-589/new_ground_agent/course585.py

同文位置 后期/new_ground_agent/course585.py

原文 SHA-256 9d6c85e35d27ddd63cb471efe7fa67020be26e08e53128860f942b024c25711a

~~~~~python
from co584 import *
def race():
 for key,path in [('mt_course','/course/media'),('mt_info','/race-info')]:
  u,=[v for v in links('sneffels_race',585)if urlsplit(v).path==path]
  yield key,u,'html',2000000
if __name__=='__main__':order(585,'mtcourse',list(race()))
~~~~~

## 早期/采集接续-589/new_ground_agent/detail585.py

同文位置 后期/new_ground_agent/detail585.py

原文 SHA-256 93901df5cb31b7b61da3bc315c37968f8a525350f6ad08ab3a0d0c9bf2d53795

~~~~~python
from co584 import *
def planned():
 for i,site,k,path in ((584,'otg_canonical','otgwalks','/hiking-trails'),(584,'sstracks','sslist','/trails'),(585,'tellsummer','telllist','/things-to-do/summer-fall-activities/hiking/'),(585,'telltour','tellrights','/privacy/'),(584,'smtp_canonical','salidamaps','/mobile-maps/')):
  u,=[q for q in links(site,i)if urlsplit(q).path==path]
  yield k,u,'html',1900000
if __name__=='__main__':order(585,'routes',list(planned()))
~~~~~

## 早期/采集接续-589/new_ground_agent/event585.py

同文位置 后期/new_ground_agent/event585.py

原文 SHA-256 c0e1dba2f4d2734bda303d82689ce1767dc272c8d5566e25c5a51b063832bcf2

~~~~~python
from co584 import *
def shortlist():
 x='https://www.telluride.com/festivals-events/events/'
 assert x in links('telltour',585)
 yield 'tellevents',x,'html',2200000
 for k,host in [('tmrun','www.telluridemountainrun.com'),('orace','www.ouray100.com'),('sneffels','www.mtsneffels.org'),('cdt','continentaldividetrail.org')]:
  yield k,'https://'+host+'/','html',2200000
if __name__=='__main__':order(585,'events',list(shortlist()))
~~~~~

## 早期/采集接续-589/new_ground_agent/federal584.py

同文位置 后期/new_ground_agent/federal584.py

原文 SHA-256 635f72c09af2372f27fa9358c0c98b60354fbf957034e551e13945662ee291ab

~~~~~python
"""Only the four plain-text queries from catalog.data.gov's public GET form. No coordinates."""
from co584 import *
from urllib.parse import urlencode
def planned():
 y=json.loads((P/'供给查询173.json').read_bytes())['gov']
 path,=T.glob('terrain-*-173/'+y['file']);assert path.resolve()==path and sha(path)==y['sha']=='00fc92871c1ca67460bcdccd697567565a1cb17882a49c7f6bf53596bced9c57'
 assert y['url']=='https://catalog.data.gov/'
 x=html.fromstring(path.read_bytes())
 assert any(f.get('action')=='/'and f.get('method').lower()=='get'and 'q'in f.xpath('.//input/@name')for f in x.xpath('//form'))
 for k,s in [('cotrx','Colorado Trail Explorer'),('cotrek','Colorado hiking trails'),('sanjuan','San Juan National Forest trails'),('gpx','trail GPX')]:
  yield 'federal_'+k,y['url']+'?'+urlencode({'q':s})
def launch():
 g,log=paths(584);assert g.is_dir()
 plan=list(planned());assert len(plan)==4
 h=entries(584);assert not {v['url']for v in h}&{u for k,u in plan}
 f=N/'co584_federal.json';conf=dict(code=sha(N/'federal584.py'),helper=sha(N/'nl580.py'),initial=sha(log),required=sha(N/'科罗拉多底图584.json'),items=dict(plan))
 if not f.exists():
  assert '--get'not in sys.argv
  with f.open('x',encoding='utf8')as fp:json.dump(conf,fp,ensure_ascii=False,indent=1)
 assert json.loads(f.read_bytes())==conf;print('registered',sha(f),flush=True)
 if '--get'not in sys.argv:return
 client=Reader({'catalog.data.gov'})
 for k,u in plan:
  rec=dict(key=k,url=u,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),plan=sha(f))
  try:
   d=client.rules(u,rec);b=client.get(u,rec,2500000,max(6,d));assert b
   x=html.fromstring(b.decode('utf8'));title=' '.join(x.xpath('//title/text()')).strip()
   assert re.search('data[.]gov|data catalog',title,re.I)and not re.search('check|challenge|captcha|forbidden|denied|robot|verify|captcha',title,re.I)
   rec['title']=title
   dupe=next((v['key']for v in h if v.get('sha')==rec['sha']and v.get('file')),None)
   if dupe:rec['duplicate']=dupe
   else:
    dest=g/('584_'+k+'.html');assert dest.resolve()==dest and dest.parent==g and not dest.exists()
    with dest.open('xb')as out:out.write(b)
    assert sha(dest)==rec['sha'];rec['file']=dest.name
  except (requests.RequestException,urllib3.exceptions.HTTPError,ValueError,AssertionError,RuntimeError,etree.Error,OSError)as exc:
   rec['stop']=type(exc).__name__;rec['line']=traceback.extract_tb(exc.__traceback__)[-1].lineno
  with log.open('a',encoding='utf8')as out:out.write(json.dumps(rec,ensure_ascii=False)+'\n')
  h.append(rec);print(k,rec.get('http'),rec.get('size'),rec.get('stop','ok'),flush=True)
  if 'stop'in rec:break
if __name__=='__main__':launch()
~~~~~

## 早期/采集接续-589/new_ground_agent/feed584.py

同文位置 后期/new_ground_agent/feed584.py

原文 SHA-256 ab8c27ff59dfccd161750a6bea36f2e594cbaf6a590f3fe280f5507e769a5729

~~~~~python
"""Public ArcGIS Hub DCAT-US 1.1 catalog advertised by the public Colorado GIS hub."""
from co584 import *
from urllib.parse import unquote
def discover():
 gov=material('cogis',584);home=material('cogeo',584)
 for q in [gov,home]:
  h=unquote(q.read_text('utf8'))
  assert 'geodata.colorado.gov'in h and '"feeds":{"dcatUS1X"'in h
 u='https://geodata.colorado.gov/api/feed/dcat-us/1.1.json'
 g,log=paths(584);pin=N/'co584_feed.json';assert pin.resolve()==pin and g.is_dir()
 x=dict(method=sha(N/'feed584.py'),carry=sha(log),portal=sha(home),page=sha(gov),scope='ArcGIS Hub DCAT-US 1.1，科罗拉多州公开目录。仅查公开目录，无点位、私人参数或地图范围。',url=u)
 assert u not in {r['url']for r in entries(584)}
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as fp:json.dump(x,fp,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==x;print('registered',sha(pin),flush=True)
 if '--get' not in sys.argv:return
 read=Reader({'geodata.colorado.gov'});row=dict(key='cogisfeed',url=u,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  d=read.rules(u,row);time.sleep(max(0.,read.last+d-time.monotonic()));start=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda r:r;h.headers.update({'Accept-Encoding':'gzip, identity','Accept':'application/json','User-Agent':'PublicTerrainResearch/1.0'})
   with h.get(u,stream=True,allow_redirects=False,timeout=(15,45))as r:
    row['http']=r.status_code
    for k in ('Content-Type','Content-Length','Content-Encoding','ETag','Last-Modified'):
     if k in r.headers:row[k]=r.headers[k]
    assert row['http']==200 and 'json'in row.get('Content-Type','').lower()
    assert row.get('Content-Encoding','identity')in ('identity','gzip')
    if 'Content-Length'in row:assert 0<int(row['Content-Length'])<12000000
    buf=bytearray()
    for b in r.iter_content(chunk_size=16384):
     buf.extend(b);assert len(buf)<12000000 and time.monotonic()-start<540.
    if 'Content-Length'in row:assert r.raw.tell()==int(row['Content-Length'])
    q=json.loads(buf);assert isinstance(q.get('dataset'),list)and len(q['dataset'])>=1
    row.update(size=len(buf),sha=hashlib.sha256(buf).hexdigest(),datasets=len(q['dataset']))
    assert row['sha']not in {x.get('sha')for x in entries(584)if x.get('file')}
    p=g/'584_cogisfeed.json';assert p.resolve()==p and p.parent==g and not p.exists()
    with p.open('xb')as out:out.write(buf)
    assert sha(p)==row['sha'];row['file']=p.name
 except (requests.RequestException,urllib3.exceptions.HTTPError,ValueError,AssertionError,OSError,RuntimeError)as exc:
  row.update(stop=type(exc).__name__,line=traceback.extract_tb(exc.__traceback__)[-1].lineno)
 with log.open('a',encoding='utf8')as fp:fp.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(row.get('http'),row.get('size'),row.get('datasets'),row.get('stop','ok'),flush=True)
if __name__=='__main__':discover()
~~~~~

## 早期/采集接续-589/new_ground_agent/mapped585.py

同文位置 后期/new_ground_agent/mapped585.py

原文 SHA-256 9acb66ba53f99fc6fc02e183cd5b90750a0d7ee9bc28b541d7007666f2410638

~~~~~python
from co584 import *
def plan():
 targets={'otgwalks':('uncompahgre-river-walk-loop','48-portland-the-portland-trail','44-the-oak-creek-twin-peaks-silvershield-lower-loop'),'telllist':('jud-wiebe-trail','bear-creek-falls-trail','idarado-legacy-trail')}
 for host,names in targets.items():
  for j,name in enumerate(names):
   u,=[s for s in links(host,585)if s.rstrip('/').endswith('/'+name)]
   yield host+'_walk'+str(j),u,'html',1800000
if __name__=='__main__':order(585,'mapped',list(plan()))
~~~~~

## 早期/采集接续-589/new_ground_agent/mt585.py

同文位置 后期/new_ground_agent/mt585.py

原文 SHA-256 74ca49baef22984cc4c3811d4b1b7bc7c41f6ceb59597a23e203e952534398fa

~~~~~python
from co584 import *
def landing():
 old='http://www.mtsneffelshalfmarathon.com/'
 assert old in links('mt10',585)
 return [('sneffels_race',old.replace('http://','https://',1),'html',2200000)]
if __name__=='__main__':order(585,'mt',landing())
~~~~~

## 早期/采集接续-589/new_ground_agent/portals584.py

同文位置 后期/new_ground_agent/portals584.py

原文 SHA-256 3881b41e7964765ec5dca64fa53847f0c987c22bd53411557cb0f1d6f3d11d3b

~~~~~python
from co584 import *
def public():
 for code,site,p in [('ouraymaps','ouray','/ouray-city-map'),('summer','silverton','/summer-adventures'),('cpw','cotrex','/CTS/Pages/default.aspx')]:
  u,=[x for x in links(site)if urlsplit(x).path==p];yield code,u,'html',2200000
 for code,site in [('codata','data.colorado.gov'),('cogeo','geodata.colorado.gov'),('otg','www.ouraytrails.org'),('smtp','www.salidamountaintrails.org'),('sst','www.silvertonsingletrack.org')]:
  yield code,'https://'+site+'/','html',2200000
if __name__=='__main__':order(584,'public',list(public()))
~~~~~

## 早期/采集接续-589/new_ground_agent/races585.py

同文位置 后期/new_ground_agent/races585.py

原文 SHA-256 9fa9a7e4dd7657689ddbea7de4934c60c53de578802943a8e981ac5b65f296ef

~~~~~python
from co584 import *
def verified(n,k):
 j=P/f'供给查询{n}.json'
 assert sha(j)=={134:'1d3906d57078307dcb4aa9b1228f7f25f730fcd0c00114c993c208da71043561',476:'02db325fb78f631b9f7c8f4a1b45de538f10b83ee165bbbe5d688445b6211fd9'}[n]
 z=json.loads(j.read_bytes())[k];q,=T.glob(f'terrain-*-{n}/'+z['file'])
 assert q.resolve()==q and sha(q)==z['sha']
 return set(urljoin(z['url'],v)for v in html.fromstring(q.read_bytes()).xpath('//a/@href'))
def races():
 opts=[('tseries','https://www.telluridemountainclub.org/telluride-squad-run-townie-run-series/',links('tellclub',585)),
 ('arcol','https://www.aravaiparunning.com/colorado/',verified(134,'runaz')),
 ('silverevents','https://www.silvertoncolorado.com/events',links('silverton')),
 ('hardroutes','https://www.hardrock100.com/hardrock-trails.php',verified(476,'e11'))]
 for k,u,alllinks in opts:
  assert u in alllinks
  yield k,u,'html',2500000
if __name__=='__main__':order(585,'races',list(races()))
~~~~~

## 早期/采集接续-589/new_ground_agent/service584.py

同文位置 后期/new_ground_agent/service584.py

原文 SHA-256 614de6d8fb0e5756bf71faacf0734b7831293e7bbfdcb656624eba980643b0fa

~~~~~python
"""Direct agency metadata from the Colorado DCAT-US catalog. Only f=pjson, no feature query."""
from co584 import *
def services():
 file=material('cogisfeed');src=json.loads(file.read_bytes())['dataset'];assert len(src)==505
 items={}
 for k,title,host,end in [('cpwseg','CPW Trail Segments','services5.arcgis.com','/FeatureServer/2'),('cpwtrail','COTREX Trails','services5.arcgis.com','/FeatureServer/15'),('blmtrail','BLM Colorado Roads and Trails','gis.blm.gov','/MapServer')]:
  a,=[v for v in src if v['title']==title and v['accessLevel']=='public']
  path,=[x['accessURL']for x in a['distribution']if x['format']=='ArcGIS GeoServices REST API']
  assert safe(path)and urlsplit(path).hostname==host and path.endswith(end)
  items[k]=path+'?f=pjson'
 g,log=paths(584);pin=N/'co584_service.json';assert pin.resolve()==pin and g.is_dir()
 oldrows=[v for i in range(580,586)for v in (rows(i)if i<584 else entries(i))]
 assert not set(items.values())&{v['url']for v in oldrows}
 assert not {urlsplit(v['url']).hostname for v in oldrows if v.get('http')in (401,403,429)or v.get('robots',{}).get('http')in(401,403,429)}&{urlsplit(u).hostname for u in items.values()}
 x=dict(method=sha(N/'service584.py'),helper=sha(N/'nl580.py'),carry=sha(log),catalog=sha(file),scope='科罗拉多州 DCAT-US 的官方图层元数据，仅限公开的图层说明、字段与许可，不请求坐标和要素。',items=items)
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as fp:json.dump(x,fp,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==x;print('registered',sha(pin),flush=True)
 if '--get'not in sys.argv:return
 r=Reader({urlsplit(u).hostname for u in items.values()});stop=set()
 for k,u in items.items():
  host=urlsplit(u).hostname
  if host in stop:continue
  z=dict(key=k,url=u,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
  try:
   d=r.rules(u,z);b=r.get(u,z,1500000,d);assert b
   q=json.loads(b);assert isinstance(q,dict)and not q.get('error') and 'features'not in q and not q.get('token')
   if k=='blmtrail':assert q['layers']
   else:assert q['fields']and q['id']==int(u.split('?')[0].split('/')[-1])
   p=g/('584_'+k+'.json');assert p.resolve()==p and p.parent==g and not p.exists()
   assert z['sha']not in {v.get('sha')for v in oldrows if 'file'in v}
   with p.open('xb')as fp:fp.write(b)
   assert sha(p)==z['sha'];z['file']=p.name
  except (requests.RequestException,urllib3.exceptions.HTTPError,ValueError,AssertionError,KeyError,OSError,RuntimeError)as exc:
   z.update(stop=type(exc).__name__,line=traceback.extract_tb(exc.__traceback__)[-1].lineno);stop.add(host)
  with log.open('a',encoding='utf8')as fp:fp.write(json.dumps(z,ensure_ascii=False)+'\n')
  oldrows.append(z);print(k,z.get('http'),z.get('size'),z.get('stop','ok'),flush=True)
if __name__=='__main__':services()
~~~~~

## 早期/采集接续-589/new_ground_agent/sitemaps584.py

同文位置 后期/new_ground_agent/sitemaps584.py

原文 SHA-256 b8b9dc819ddd1f8abb7a3bdc292c529dddd60ba2d0f1f1e6d8b3b48223ec9906

~~~~~python
from co584 import *
def portals():
 for k in ('cogeo','ouraymaps'):
  r,=[x for x in entries(584)if x['key']==k]
  u,=r['robots']['maps'];assert u=='https://'+urlsplit(r['url']).netloc+'/sitemap.xml'
  yield k+'_site',u,'xml',3500000
def check(k,b,r):
 x=validxml(b);assert x.tag.endswith(('sitemapindex','urlset'))
 r['items']=len(x.findall('.//{*}loc'))
if __name__=='__main__':order(584,'sites',list(portals()),check)
~~~~~

## 早期/采集接续-589/new_ground_agent/starts585.py

同文位置 后期/new_ground_agent/starts585.py

原文 SHA-256 8e4621d20533341e4382052ecee29fb5d8713c3aa2f0d78d5060e78271711573

~~~~~python
from co584 import *
def plan():
 for key,origin,path in [('mt10','sneffels','/half-marathon10k'),('orace50','orace','/ouray-50/'),('orace100','orace','/ouray-100/')]:
  u,=[s for s in links(origin,585)if urlsplit(s).path==path]
  yield key,u,'html',1800000
 r,=[x for x in entries(585)if x['key']=='cdt'];assert r['robots']['http']==301 and r['robots']['redirect']=='https://cdtcoalition.org/robots.txt'
 yield 'cdtcan',r['robots']['redirect'].removesuffix('robots.txt'),'html',2500000
if __name__=='__main__':order(585,'start',list(plan()))
~~~~~

## 早期/采集接续-589/new_ground_agent/state584.py

同文位置 后期/new_ground_agent/state584.py

原文 SHA-256 d709e05775bca8777f5a720b115320b45742ab63d9f474f1ba91e149eddeaa12

~~~~~python
from co584 import *
def items():
 x=validxml(material('cogeo_site').read_bytes())
 paths={p.text for p in x.findall('{*}url/{*}loc')}
 for k,path in [('cogis','datasets'),('cogisportal','pages/cooit::spatial-data-portal'),('cogishelp','pages/cooit::help')]:
  t='https://geodata.colorado.gov/'+path;assert t in paths
  yield k,t,'html',2000000
if __name__=='__main__':order(584,'state',list(items()))
~~~~~

## 早期/采集接续-589/new_ground_agent/tell585.py

同文位置 后期/new_ground_agent/tell585.py

原文 SHA-256 682ad1ec9df64a1350fdb43aba21d84112496fa8a67b13d2b6d16d97642b99b6

~~~~~python
"""Seek legal walking/running routes around Telluride in the existing public ground extent."""
from co584 import *
def plan585():
 f=N/'科罗拉多底图584.json';assert sha(f)=='78eecbd0d1051f4a62ca45aab424a285b8a0216cfff213332469a89c03dcc7ab'
 g=json.loads(f.read_bytes());assert not g['missing_envelope']
 assert {'-2275_800','-2274_800','-2274_801','-2275_799','-2274_799'}<=set(g['sources'])
 assert not paths(585)[0].exists()and not paths(585)[1].exists()
 domains={'tellclub':'www.telluridemountainclub.org','tellgov':'www.telluride-co.gov','sanmiguel':'www.sanmiguelcountyco.gov','mountainvillage':'townofmountainvillage.com','telltour':'www.telluride.com'}
 return [(k,'https://'+d+'/','html',3000000)for k,d in domains.items()]
if __name__=='__main__':order(585,'telluride',plan585())
~~~~~

## 早期/采集接续-589/new_ground_agent/walk585.py

同文位置 后期/new_ground_agent/walk585.py

原文 SHA-256 6660071ebb0085a2c9ffc60b0fbe69c2dc06b43a70997a7689f86ef115c4551e

~~~~~python
from co584 import *
def choose():
 for source,k,path in [('tellclub','tellmap','/telluride-hiking-trails-map/'),('telltour','tellsummer','/things-to-do/summer-fall-activities/')]:
  u,=[v for v in links(source,585)if urlsplit(v).path==path]
  yield k,u,'html',2200000
if __name__=='__main__':order(585,'trails',list(choose()))
~~~~~

## 早期/采集接续-589/new_ground_agent/walking584.py

同文位置 后期/new_ground_agent/walking584.py

原文 SHA-256 dfa6e907ef52a961abae7c00cee9c5b38a936b08fafb92d27c79f0dddc494982

~~~~~python
from co584 import *
def landing():
 for k in ('otg','smtp'):
  r,=[s for s in entries(584)if s['key']==k]
  assert r['robots']['http']==301
  u=r['robots']['redirect']
  assert u==r['url'].replace('https://www.','https://')+'robots.txt'
  yield k+'_canonical',u.removesuffix('robots.txt'),'html',1800000
 u='https://www.silvertonsingletracksociety.org/'
 assert u in links('summer',584)
 yield 'sstracks',u,'html',1800000
if __name__=='__main__':order(584,'canonical',list(landing()))
~~~~~

## 早期/采集接续-589/sl588.py

同文位置 后期/sl588.py

原文 SHA-256 1ff47ad0d239c69b670253acb8144b1cd854c38f51f90014ca84937a5704cf7b

~~~~~python
from pathlib import Path
import sys,hashlib,json
from urllib.parse import urlsplit
P=Path(__file__).resolve().parent
L=Path('<local-path>')
REF=L.parent/'高程研究/采集接续-579/new_ground_agent'
TASK=L/'待导入/采集任务/terrain-20261227-588'
R='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
PIN='57abfad364559971c48d937257992abc289e24cfd609f41a1e9e8ed5977caa4b'
def sha(f):
 assert f.resolve()==f
 return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(REF/'catalog569.py')=='1732e50072704cbe20d4dbe388d5196c03f3db096c8f4d086cb46574edbc9799'
sys.path.insert(0,str(REF))
import catalog569 as public
def main():
 assert __debug__ and sha(P/'设计588.md')==PIN
 assert public.ROOT==L and not (L/'待导入/写入.lock').exists()
 assert not TASK.exists()and TASK.resolve()==TASK and TASK.parent.is_dir()
 assert json.loads((L/'文档/采集规范/当前版本.json').read_bytes())['spec']=='1.0.1'
 loc=L/'待导入/暂存'/R/'000159/变更/目录与索引'
 files=[loc/'路线索引/路线分类.jsonl',loc/'关联关系/路线资源.jsonl']
 ids={r['版本ID']for r in map(json.loads,files[0].open(encoding='utf8'))if r['国家或地区']=='斯洛文尼亚'and r['来源类型']=='赛事原版'}
 wanted={i:set()for i in ids}
 for r in map(json.loads,files[1].open(encoding='utf8')):
  if r['版本ID']in ids:wanted[r['版本ID']].add(r['资源路径'].split('/')[1])
 assert len(wanted)==5 and all(s=={'JAXA','NASA','官方参考'}for s in wanted.values())
 entries=[dict(id='sl_evode',url='https://www.evode.gov.si/podatki/lidar/'),dict(id='sl_prostor',url='https://www.e-prostor.gov.si/podrocja/drzavni-topografski-sistem/digitalni-modeli-visin/'),dict(id='sl_gov',url='https://podatki.gov.si/')]
 public.ALLOWED={urlsplit(a['url']).hostname for a in entries}
 assert public.ALLOWED=={'www.evode.gov.si','www.e-prostor.gov.si','podatki.gov.si'}
 public.TARGET=TASK;public.N=P/'new_ground_agent';public.LOG=public.N/'公开目录回执588.jsonl'
 assert public.LOG.resolve()==public.LOG and not public.LOG.exists()
 doc=dict(plan=PIN,script=sha(P/'sl588.py'),base=R,scope=sorted(ids),sources=[sha(f)for f in files],requests=entries)
 q=P/'资料请求588.json'
 if not q.exists():
  with q.open('x',encoding='utf8')as f:json.dump(doc,f,ensure_ascii=False,indent=1)
 assert json.loads(q.read_bytes())==doc
 public.PIN=sha(q);print(public.PIN,flush=True)
 if len(sys.argv)>1:
  assert sys.argv[1:]==[public.PIN]
  # The locked reader takes the local path of its own module for provenance.
  assert sha(public.N/'catalog569.py')==sha(REF/'catalog569.py')
  public.collect(entries)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-589/sl589.py

同文位置 后期/sl589.py

原文 SHA-256 bbba977bcdb68a73f04a8de0898cbae62788d70f8a85d1b653c1dbdd2c928694

~~~~~python
from pathlib import Path
import sys,hashlib,json
from urllib.parse import urlsplit
P=Path(__file__).resolve().parent
L=Path('<local-path>')
REF=L.parent/'高程研究/采集接续-579/new_ground_agent'
TASK=L/'待导入/采集任务/terrain-20261227-589'
R='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
PIN='a46d8d8c2e3789f1520ac1031324e06c4bd022682b8243a9b21fa18f11a400c8'
def sha(f):
 assert f.resolve()==f
 return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(REF/'catalog569.py')=='1732e50072704cbe20d4dbe388d5196c03f3db096c8f4d086cb46574edbc9799'
sys.path.insert(0,str(REF))
import catalog569 as public
def main():
 assert __debug__ and sha(P/'设计589.md')==PIN
 assert public.ROOT==L and not (L/'待导入/写入.lock').exists()
 assert not TASK.exists()and TASK.resolve()==TASK and TASK.parent.is_dir()
 assert json.loads((L/'文档/采集规范/当前版本.json').read_bytes())['spec']=='1.0.1'
 loc=L/'待导入/暂存'/R/'000159/变更/目录与索引'
 files=[loc/'路线索引/路线分类.jsonl',loc/'关联关系/路线资源.jsonl']
 ids={r['版本ID']for r in map(json.loads,files[0].open(encoding='utf8'))if r['国家或地区']=='斯洛文尼亚'and r['来源类型']=='赛事原版'}
 wanted={i:set()for i in ids}
 for r in map(json.loads,files[1].open(encoding='utf8')):
  if r['版本ID']in ids:wanted[r['版本ID']].add(r['资源路径'].split('/')[1])
 assert len(wanted)==5 and all(s=={'JAXA','NASA','官方参考'}for s in wanted.values())
 origin=L/'待导入/采集任务/terrain-20261227-588/meta569_sl_prostor.html'
 assert sha(origin)=='3c10c57289f1c40dc911877ddd948305b5d09ee8c57d6887db3fdbe55330c3f7'
 href={'sl_terms':'/pogoji-uporabe/','sl_inspire':'/inspire/seznam-omreznih-storitev/storitve-prenos/','sl_clss':'https://clss.si/','sl_jgp':'https://ipi.eprostor.gov.si/jgp/'}
 entries=[]
 for name,u in href.items():
  assert ('href="'+u+'"')in origin.read_text(encoding='utf8')
  entries.append(dict(id=name,url=u if u.startswith('https:')else 'https://www.e-prostor.gov.si'+u))
 public.ALLOWED={urlsplit(a['url']).hostname for a in entries}
 assert public.ALLOWED=={'clss.si','www.e-prostor.gov.si','ipi.eprostor.gov.si'}
 public.TARGET=TASK;public.N=P/'new_ground_agent';public.LOG=public.N/'公开目录回执589.jsonl'
 assert public.LOG.resolve()==public.LOG and not public.LOG.exists()
 doc=dict(plan=PIN,script=sha(P/'sl589.py'),base=R,scope=sorted(ids),sources=[sha(f)for f in files+[origin]],requests=entries)
 q=P/'资料请求589.json'
 if not q.exists():
  with q.open('x',encoding='utf8')as f:json.dump(doc,f,ensure_ascii=False,indent=1)
 assert json.loads(q.read_bytes())==doc
 public.PIN=sha(q);print(public.PIN,flush=True)
 if len(sys.argv)>1:
  assert sys.argv[1:]==[public.PIN]
  # The locked reader takes the local path of its own module for provenance.
  assert sha(public.N/'catalog569.py')==sha(REF/'catalog569.py')
  public.collect(entries)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-593/bundle593.py

同文位置 后期/bundle593.py

原文 SHA-256 fa8d6f4ef71dd2cc64d12079ddb538cbfc20aade6fe2e17699e31b84ea7fc697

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
 assert __debug__ and D.resolve()==D and D.parent.is_dir()and (W==D if sys.argv[1:]==['--verify']else not D.exists())
 files={}
 def include(k,h=None):
  f=W/k
  assert f.resolve()==f and f.is_relative_to(W)and '..'not in Path(k).parts
  v=sha(f)
  if h is not None:assert v==h
  files[k]=v
  return json.loads(f.read_bytes())if f.suffix=='.json'else None
 for k in '采集接续593.md bundle593.py job593.py receipt593.py'.split():include(k)
 base=D.parent.parent/'路线原料库'
 def ref(loc,h,size=None):
  assert loc.resolve()==loc and loc.is_relative_to(base)and sha(loc)==h
  if size is not None:assert loc.stat().st_size==size
 loc='new_ground_agent/'
 doc=include(loc+'公开原料留档590-592.json','1f2ccf831f6157e5d22549c5c469c9c32d8e8db0b70bbe108433acdfb50e8df0')
 for k,h in doc['files'].items():
  assert Path(k).name==k
  include(loc+k,h)
 include(loc+'公开原料复核590-592.md','3057ff2c9225a60c4b2d405d012d1b1d8c7ef9e1648d8132eb51f6adfeebba3f')
 physical=[a for a in doc['sources']['material']if 'path'in a]
 assert len(physical)==14 and sum(t['bytes']for t in physical)==3757466
 for a in physical:ref(base/a['path'],a['sha256'],a['bytes'])
 root=base/'待导入/暂存'/doc['inventory_root']
 for k,h in doc['existing_stage_indexes'].values():ref(root/k,h)
 def view(key):
  k,_=doc['existing_stage_indexes'][key]
  return list(map(json.loads,(root/k).open(encoding='utf-8-sig')))
 def index(key,cols):
  seq=view(key);m={tuple(t[f]for f in cols):t for t in seq};assert len(m)==len(seq);return m
 r=include('路线核验593.json','69d6162219c58d00eda8da4a2d4534a45f7bdb0210ef1edea487024e1f151bc2')
 assert r['code']==files['receipt593.py'] and r['end']==160
 ref(base/'terrain-20261227-593.collect.json',r['job'])
 keys=['版本ID','资源路径'];a=index('路线资源',keys);x=index('new_link',keys)
 assert len(a)==34990 and len(x)==35006 and len(r['assets'])==11
 for k,v in a.items():assert v==x.pop(k)
 table=index('路线分类',['版本ID']);stock=index('资源',['路径'])
 assert len(table)==4353 and len(stock)==30401
 for v in r['rows']:
  assert table[v['id'],]['SHA256']==v['sha'];ref(base/'数据'/v['file'],v['sha'])
  n=0
  for t,u in list(x):
   if t==v['id']:
    a=x.pop((t,u));assert a['路线摘要']==v['sha']and a['资源摘要']==stock[u,]['SHA256']==r['assets'][u];n+=1
    ref(base/'数据'/u,r['assets'][u])
  assert n==v['links']['独立测绘']
 assert not x
 task=include(loc+'IGN594_回执.json','3026f5a4a4a7414c5b0d270754aadd6c0d338f0fbfeddc0419f7018ddc19917f')
 include(loc+'ign594.py','27cc7f57d46a485fecc69c33e2e38d8dff6947daa82b3d7336a187463f2d1b49')
 include(loc+'ign594_check.py',task['method'])
 include(loc+'IGN594_固定请求.json',task['plan'])
 include(loc+'IGN594_核验说明.md','ab8dc273e39e5eeb3227e80d65418e02d225e25beeced5134b59d1c1539125b0')
 include(loc+'IGN594_设计.md','7c22f8819d435bb2577327c9231041caf4d4b9ca679ccd28a8765dd2e8a917b8')
 include(loc+'Martigues原生格网预审.json','cd023a0307b80181604171ad4a251b3ecf8a7008664958c69d4755b921ea92ef')
 ref(base/task['raw'],task['sha'],task['size'])
 assert task['hits']==len(set(task['names']))==21 and task['complete']
 for k in files:
  if k.endswith('.py'):compile((W/k).read_bytes(),k,'exec')
 b=json.dumps(files,sort_keys=True,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(b).hexdigest()
 print(len(files),sum((W/k).stat().st_size for k in files),h)
 if sys.argv[1:]==['--verify']:
  assert sha(D/'接续清单593.json')==h;return
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[h]
 D.mkdir()
 for k,v in sorted(files.items()):
  f=D/k;assert f.resolve()==f and f.is_relative_to(D)
  f.parent.mkdir(exist_ok=True,parents=True)
  with (W/k).open('rb')as src,f.open('xb')as dst:shutil.copyfileobj(src,dst)
  assert sha(f)==v
 a=D/'接续清单593.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-593/job593.py

同文位置 后期/job593.py

原文 SHA-256 05989ab3be6167e0c8b965c42b4bfe596ccb635b233ebee9d0fdb89aa9284388

~~~~~python
"""Existing 159 geometry and existing CEDD originals only. Stage using RouteKit afterward."""
from common87 import *
import sys
PIN='fe9d350df69ef585e9127d69440fe468052533b57182d1610244fc94256680ef'
PROOF='8297d2975301f12daf3eb4a1a9dc60e7cef1d858177ed29661688dacefc1d730'
def main():
 f=H/'new_ground_agent/香港两线关联590.collect.json';r=H/'new_ground_agent/香港两线复核590.json'
 assert __debug__ and sha(f)==PIN and sha(r)==PROOF
 job=L/'terrain-20261227-593.collect.json'
 assert L.resolve()==L and job.resolve()==job and not job.exists()and not (L/'待导入/写入.lock').exists()
 a=load(r)
 assert a['stage']==159 and a['root']==ROOT87 and a['hash']==PIN and sha(H/'new_ground_agent/hk590.py')==a['method']
 assert sha(L/a['rights']['source'])==a['rights']['sha']
 root=L/'待导入/暂存'/ROOT87
 assert root.resolve()==root and max(int(f.name)for f in root.iterdir()if f.name.isdecimal())==159
 links={(v['版本ID'],v['资源路径'])for v in index87('路线资源',159)}
 stock={v['路径']:v for v in index87('资源',159)}
 src=index87('路线来源',159);classes={q['版本ID']:q for q in index87('路线分类',159)}
 assert len(classes)==4353
 parts=set()
 for item,b in zip(load(f)['items'],a['proof'],strict=True):
  q,=[v for v in src if v['来源编号']==item['来源编号']]
  assert q['来源编号']==b['key']and b['version']==q['版本ID'] and item['已核对'] and item['来源类型']=='赛事原版'
  assert all(q[k]==item[k]for k in ('来源页','下载地址'))
  row=classes[b['version']];path=row['目标路径']
  assert item['路线ID']==row['路线ID']and item['文件']=='数据/'+path and sha(L/item['文件'])==item['SHA256']==q['路线摘要']==b['raw']
  assert not b['invalid']and not b['external']and b['pair']['dist']<1.
  for source in ['JAXA','NASA']:
   for n,h in b['sources'][source].items():
    assert (b['version'],n)in links and h==stock[n]['SHA256']==sha(S.locate(n))
  local=set()
  for ref in item['独立测绘']:
   n=ref['资源路径'];tile=Path(n).stem
   assert stock[n]['类别']=='独立测绘'and 'LiDAR-DTM-2020'in n and sha(S.locate(n))==stock[n]['SHA256']
   assert (b['version'],n)not in links and tile in b['hits']and sum(b['hits'][tile].values())>0 and ref['关联依据']
   assert n not in local
   local.add(n);parts.add(n)
  assert len(local)==len(b['hits'])
 assert len(parts)==len(a['materials'])==11 and sum(len(b['hits'])for b in a['proof'])==a['links']==16
 if len(sys.argv)>1:
  assert sys.argv[1:]==[PIN,'--prepare']
  with job.open('xb')as w:w.write(f.read_bytes())
  assert sha(job)==PIN
 print(len(parts),a['links'],PIN)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-593/new_ground_agent/agency590.py

同文位置 后期/new_ground_agent/agency590.py

原文 SHA-256 9ab8f8aa1f20f7d7eb393b4c158c2b1dce454f698625fad85962fd01b3441468

~~~~~python
"""Fixed public agency metadata. No per-route or per-point communication."""
from co584 import *
from urllib.parse import quote
SCOPE='cdb92b591889f1f4ebff59b94984b2e6a54f1b18c9a7b9dffc5346bd761ff426'
def folder(i):
 assert 590<=i<=592 and T.is_dir()and T.resolve()==T and not(T.parent/'写入.lock').exists()
 assert json.loads((T.parent.parent/'文档/采集规范/当前版本.json').read_bytes())['spec']=='1.0.1'
 root=T/f'terrain-20261227-{i}';receipt=N/f'agency{i}.jsonl'
 assert root.resolve()==root and not root.is_junction() and receipt.resolve()==receipt
 return root,receipt
def logged(i):
 f=folder(i)[1]
 return [json.loads(z)for z in f.read_bytes().splitlines()]if f.exists()else[]
def body(name,i=590):
 r,=[v for v in logged(i)if v['key']==name]
 f=folder(i)[0]/r['file'];assert f.resolve()==f and f.parent==folder(i)[0]and sha(f)==r['sha']
 return f
def previous_requests():
 old=[row for k in range(580,584)for row in rows(k)]+[row for k in range(584,586)for row in entries(k)]
 old.extend(row for i in range(590,593)for row in logged(i))
 for f in P.glob('供给查询*.json'):
  o=json.loads(f.read_bytes())
  if isinstance(o,dict):old.extend(v for v in o.values()if isinstance(v,dict))
 for f in N.glob('*回执*.jsonl'):old.extend(json.loads(v)for v in f.read_bytes().splitlines())
 return old
def plan(i,stage,items,basis):
 assert sha(N/'原版地理复核590.json')==SCOPE
 root,log=folder(i);assert not root.exists()or any('file'in z for z in logged(i))
 prior=previous_requests();urls={v.get(k)for v in prior for k in ('url','source')if isinstance(v.get(k),str)}
 blocked={urlsplit(v[k]).hostname for v in prior for k in ('url','source')if isinstance(v.get(k),str)and(v.get('http')in(401,403,429)or(v.get('robots')or{}).get('http')in(401,403,429))}
 assert 1<=len(items)<=10 and len({u for _,u,_ in items})==len(items)
 assert not urls&{u for _,u,_ in items}and not blocked&{urlsplit(u).hostname for _,u,_ in items}
 for k,u,ext in items:
  assert re.fullmatch('[a-z0-9_-]+',k) and ext in ('html','xml','json','pdf')
  assert safe(u.split('?')[0])and not re.search('(?:auth|token|credentials|session|account|resourcekey|geometry|password|signup|signin|address|bbox|coordinates|upload)',u,re.I)
  assert not any(v.get('key')==k for v in prior)
 pin=N/f'agency{i}_{stage}.json';assert pin.resolve()==pin and pin.parent==N
 params=dict(scope=SCOPE,helper=sha(N/'nl580.py'),program=sha(N/'agency590.py'),caller=sha(Path(sys.argv[0]).resolve()),purpose=basis,inbox=root.name,items=items)
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as fp:json.dump(params,fp,ensure_ascii=False,indent=1)
 assert json.loads(pin.read_bytes())==json.loads(json.dumps(params));print('registered',sha(pin),flush=True)
 return root,log,pin,prior
def execute(i,stage,items,basis):
 root,log,pin,prior=plan(i,stage,items,basis)
 if '--get'not in sys.argv:return
 grouped=defaultdict(list)
 for row in items:grouped[urlsplit(row[1]).hostname].append(row)
 def site(seq):
  server,requests0=seq;r=Reader({server});out=[]
  for key,url,ext in requests0:
   row=dict(key=key,url=url,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
   try:
    d=r.rules(url,row);b=r.get(url,row,4800000,d);assert b
    if ext=='json':
     o=json.loads(b);assert isinstance(o,dict) and 'error'not in o and o.get('success')is not False
    if ext=='html':
     x=html.fromstring(b,parser=html.HTMLParser(no_network=True));title=' '.join(x.xpath('//title/text()')).strip()
     assert title and not re.search('verify you|robot check|captcha|challenge|access denied|please wait|forbidden|not found|just a moment|web security|verification required|sign in',title,re.I)
     row['title']=title[:140]
    if ext=='xml':assert not validxml(b).tag.lower().endswith('html')
    if ext=='pdf':assert b.startswith(b'%PDF-')and b'%%EOF'in b[-300:]
    out.append((row,b,ext));print('received',key,len(b),flush=True)
   except(requests.RequestException,urllib3.exceptions.HTTPError,ValueError,RuntimeError,AssertionError,OSError,etree.Error)as exc:
    row.update(stop=type(exc).__name__,line=traceback.extract_tb(exc.__traceback__)[-1].lineno);out.append((row,None,ext));print('stopped',key,row.get('robots',{}).get('http'),row.get('http'),row['stop'],flush=True)
    if row.get('http')not in (404,410):break
  return out
 with ThreadPoolExecutor(max_workers=2)as pool:
  for received in pool.map(site,grouped.items()):
   for row,b,ext in received:
    assert (root,log)==folder(i)
    if b:
     duplicate=next((v.get('file')for v in prior if v.get('sha')==row['sha']and v.get('file')),None)
     if duplicate:row['duplicate']=duplicate
     else:
      if not root.exists():root.mkdir(exist_ok=False)
      f=root/(str(i)+'_'+row['key']+'.'+ext);assert f.parent==root and f.resolve()==f and not f.exists()and not any(T.glob('terrain-*/'+f.name))
      with f.open('xb')as w:w.write(b)
      assert sha(f)==row['sha'];row['file']=f.name
    with log.open('a',encoding='utf8')as fp:fp.write(json.dumps(row,ensure_ascii=False)+'\n')
    prior.append(row)
 print('complete',sha(log),flush=True)
def early():
 assert all(not any(x.exists()for x in folder(i))for i in range(590,593))
 records=json.loads((N/'原版地理复核590.json').read_bytes())['rows']
 assert all(records[k]['clear']for k in ('andorrabyutmb_2026_10K','271c2e','5b34fb','292db7','utmb_2025_torrencial_teja6k'))
 assert sha(P/'terrain_net_agent/public_es.py')=='4a7243a91b504b9f96158442525a076818719f7e9b3299a709940772d7b11488'
 return [('ad_cart','<source-url> model terenu')+'&limit=25','json'),('cl_ide','https://www.ide.cl/','html'),('cl_geo','https://www.geoportal.cl/','html'),('ad_gov','https://www.govern.ad/','html')]
if __name__=='__main__':execute(590,'gov',early(),'核实安道尔、智利政府地理目录和欧盟数据门户上波兰数字地形产品。仅查独立新目录，不重发既有产品或地点查询。')
~~~~~

## 早期/采集接续-593/new_ground_agent/archive592.py

同文位置 后期/new_ground_agent/archive592.py

原文 SHA-256 623bab4c1c9e406e21403e8c94c797158a9c100b506244843a3329d1a44180fa

~~~~~python
"""Validate the frozen handoff from public metadata receipts, pinned geometry and HK associations."""
from agency590 import *
from collections import Counter
sys.path.insert(0,str(P/'pdf-lib'))
import pypdf
def locked(f):
 assert f.resolve()==f and f.is_file()
 return sha(f)
def agency():
 methods={locked(f):f.name for f in N.glob('*.py')}
 raw=[];plans={};loggers={}
 assert locked(folder(590)[1])=='bb8acd4b54af8e4f10bcc96c26e3daa61d1d77ff234a41868d8830398c311cd9'
 assert locked(folder(591)[1])=='26f24cd26f762fe9f39afe29677a69544432e4557259d773de27c2a4c0d0ea14'
 for i in (590,591):
  root,log=folder(i);loggers[log.name]=locked(log)
  bykey={}
  for f in sorted(N.glob('agency'+str(i)+'_*.json')):
   spec=json.loads(f.read_bytes());assert spec['scope']==SCOPE
   plans[f.name]=dict(sha=locked(f),code={methods[spec[k]]:spec[k]for k in ('caller','program','helper')},purpose=spec['purpose'])
   for k,u,ext in spec['items']:
    assert k not in bykey;bykey[k]=(u,f.name,ext)
  assert {x.name for x in root.iterdir()}=={r['file']for r in logged(i)if 'file'in r}
  for r in logged(i):
   u,plan,ext=bykey.pop(r['key']);assert u==r['url']and plans[plan]['sha']==r['plan']
   rec=dict(batch=i,code=r['key'],plan=plan,source=u,publisher_host=urlsplit(u).hostname,time=r['time'],http=r.get('http'),robot_http=r.get('robots',{}).get('http'),ingest=False)
   if 'file'in r:
    f=body(r['key'],i);assert f.stat().st_size==r['size']and f.suffix=='.'+ext
    rec.update(path=f.relative_to(T.parent.parent).as_posix(),bytes=r['size'],sha256=locked(f),rights='公开目录资料只用于核查，许可随来源和具体产品，不转授下载或再分发权。')
    if r['key']=='pl_eu':rec['rights']='欧盟目录中的 PL.PZGiK.205/ISOK 指明 WFS 分发为 noConditionsApply，接口未取得数据。不能扩展到目录中其他数据。'
    if r['key']=='br_describe':rec['rights']='IBGE RJ25 产品元数据，地表不作裸地。未取用受限或公开图幅。'
   else:
    rec.update(stop=r.get('stop','incomplete'),rights='未取得材料，不启用。')
   raw.append(rec)
  assert not bykey
 assert len(raw)==26 and len({v['source']for v in raw})==26
 assert len({v['sha256']for v in raw if 'path'in v})==14
 assert not any(q.exists()for q in folder(592))
 pl=json.loads(body('pl_eu').read_bytes())['result']['results']
 d,=[v for v in pl if 'PL.PZGiK.205/ISOK'in v.get('identifier',[])]
 wfs,=[t for t in d['distributions']if t.get('format',{}).get('id')=='WFS_SRVC']
 assert wfs['license']['id'].endswith('noConditionsApply')
 assert wfs['access_url']==[v['source']for v in raw if v['code']=='pl_wfs']
 assert pypdf.__version__=='7.4.2'
 pdf=pypdf.PdfReader(body('br_describe',591));assert len(pdf.pages)==2
 note=' '.join(' '.join(v.extract_text().split())for v in pdf.pages)
 assert all(a in note for a in ('processamento fotogramétrico','difere do Modelo Digital de Terreno','± 5 metros','elevação de elementos com altura significativa'))
 return dict(receipts=loggers,preflight=plans,material=raw,rows=len(raw),ok=14,bytes=sum(x.get('bytes',0)for x in raw))
def work():
 doc=agency()
 current={v.name:locked(v)for v in sorted(N.iterdir())if re.search('59[0-2]',v.name)and v.is_file()and v.name!='公开原料留档590-592.json'}
 prior={k:locked(N/k)for k in ['nl580.py','co584.py','screen.py','verify.py','build52.py','load52.py','增量预审52.json','香港同段确认582.json','香港文物径复核582.json']}
 parent={f:locked(P/f)for f in ['路线核验593.json','香港空间冻结93.json','香港监督94_133准入.csv','香港监督94_65准入.csv','common87.py','input224.py','windows68.py','hkplan149.py','hksupply149.py','pdf-lib/pypdf/__init__.py']}
 a,b,h,c,d=[json.loads((N/n).read_bytes())for n in ('原版短线反查590.json','原版地理复核590.json','香港两线复核590.json','已挂测绘反查592.json','短线与新族空间复核592.json')]
 assert a['code']==current['inverse590.py']and a['stage']==159 and b['code']==current['space590.py'] and b['plan']==current['原版短线反查590.json']and SCOPE==current['原版地理复核590.json']
 assert h['stage']==159 and h['method']==current['hk590.py']and h['hash']==current['香港两线关联590.collect.json']
 receipt=json.loads((P/'路线核验593.json').read_bytes());assert receipt['job']==h['hash']and receipt['prior']==159 and receipt['end']==160
 assert len(h['materials'])==11 and h['links']==16 and all(not v['invalid']for v in h['proof'])
 assert c['code']==current['stock592.py']and c['stage']==160 and d['method']==current['near592.py']and d['stock']==current['已挂测绘反查592.json']
 assert all(locked(P/f)==z for f,z in c['refs'].items())
 assert all(locked(P/f)==z for f,z in d['references'].items())
 assert all(locked(T.parent/'暂存'/c['base']/path)==z for path,z in c['catalog'].values())
 hk={v['key']:v for v in json.loads((P/'香港空间冻结93.json').read_bytes())['rows']}
 new={v['key']:v for v in c['rows']}
 missing={}
 for fn in ('香港监督94_133准入.csv','香港监督94_65准入.csv'):
  import csv
  for r in csv.DictReader((P/fn).open(encoding='utf-8-sig')):
   k=r['key']
   if k in new and k.startswith('HKAFCD-'):
    assert hk[k]['sha']==new[k]['raw'];missing[k]=dict(source=fn,status=r['status'],gaps=int(r['gaps']),duplicate=r['duplicate'])
 assert len(missing)==5 and missing['HKAFCD-LT_12']['gaps']==2 and missing['HKAFCD-OTH_58']['duplicate']=='HKAFCD-LT_2'
 wms=[d['rows'][k] for k,v in new.items()if v['short']and v['product']=='WMS_3']
 assert len(wms)==547 and not d['clear_unseen']and not any(v['spatial']for v in wms)
 unknown=[r for r in wms if not r['history']]
 assert len(unknown)==35 and all(r['old']['ll']and r['old']['grid'] and r['old']['distance_m']<2886.05 for r in unknown)
 detail=dict(rows=len(wms),geometric_prior=len(wms)-len(unknown),cell=sum(r['old']['ll']for r in wms),ecef=sum(r['old']['grid']for r in wms),proximity=sum(r['old']['distance_m']<=5100. for r in wms),grid98=sum(bool(r['exposed98'])for r in wms),no_record=len(unknown),unknown_near_max=max(v['old']['distance_m']for v in unknown),clear=0)
 out=dict(scope='590–592 public-only, read-only archival audit',location='temp/terrain40/new_ground_agent',files=current,reuse=prior,inputs_terrain40=parent,existing_research={**c['refs'],**d['references']},inventory_root=c['base'],existing_stage_indexes=c['catalog'],sources=doc,public159=a['stats'],precheck=len(b['rows']),space_pass=sum(v['clear']for v in b['rows'].values()),linked160=c['summary'],hk=missing,wms=detail,stage_effect={'593':dict(routes=0,new_links=16,assets=0)},new_independent_families=0)
 target=N/'公开原料留档590-592.json';assert target.resolve()==target and target.parent==N
 if not target.exists():
  with target.open('x',encoding='utf8')as fp:json.dump(out,fp,ensure_ascii=False,indent=1)
 assert json.loads(target.read_bytes())==out
 print(sha(target),len(current),doc['ok'],detail,flush=True)
if __name__=='__main__':work()
~~~~~

## 早期/采集接续-593/new_ground_agent/catalog591.py

同文位置 后期/new_ground_agent/catalog591.py

原文 SHA-256 07cdabaf4ef66e73f0d5a96336e6768aa00ace4284834dd15f9d5bfcef8a17e6

~~~~~python
from agency590 import *
def folder_mde():
 assert sha(folder(590)[1])=='bb8acd4b54af8e4f10bcc96c26e3daa61d1d77ff234a41868d8830398c311cd9'
 row,=[r for r in logged(590)if r['key']=='br_models']
 child='modelo_digital_de_elevacao_mde/'
 assert child in html.fromstring(body('br_models').read_bytes()).xpath('//a/@href')
 assert not folder(591)[0].exists()and not folder(591)[1].exists()
 return [('br_mde',urljoin(row['url'],child),'html')]
if __name__=='__main__':execute(591,'mde',folder_mde(),'巴西 IBGE 正式 MDE 清单，核查说明、地面类型、分辨率与区域。仅取目录。')
~~~~~

## 早期/采集接续-593/new_ground_agent/follow590.py

同文位置 后期/new_ground_agent/follow590.py

原文 SHA-256 a5a036ad245b7c074c07fbe4bfea5a0fd6b3a3c103868c1338138a6cce221831

~~~~~python
from agency590 import *
def refs():
 assert sha(folder(590)[1])=='912e3bb3eb55dbf0ad11ccd28a362a56a1ec701e9cc9e3b64c09aa7c1e50be86'
 rows=json.loads(body('pl_eu').read_bytes())['result']['results']
 nmt,=[v for v in rows if 'PL.PZGiK.205/ISOK'in v.get('identifier',[])]
 assert nmt['catalog']['id']=='geoportal-pl'and nmt['title']['pl']=='Numeryczny model terenu'
 wfs,=[v for v in nmt['distributions']if v.get('format',{}).get('id')=='WFS_SRVC']
 assert wfs['license']['id'].endswith('noConditionsApply')and 'PL-EVRF2007-NH'in wfs['description']['en']
 u,=wfs['access_url'];assert u=='<source-url>
 loc,=[v['redirect']for v in logged(590)if v['key']=='ad_gov'];assert loc=='https://www.govern.ad/ca/'
 refs={urljoin('https://www.ide.cl/',z)for z in html.fromstring(body('cl_ide').read_bytes()).xpath('//a/@href')}
 linked='https://www.ide.cl/productos-y-servicios/herramientas/geoportal/'
 page='https://geoportal.cl/geoportal/map/4';assert{linked,page}<=refs
 assert json.loads((N/'原版地理复核590.json').read_bytes())['rows']['ef0bfe']['clear']
 return [('pl_wfs',u,'xml'),('ad_gov_ca',loc,'html'),('cl_help',linked,'html'),('clmap',page,'html'),('gr_eu','<source-url> Μοντέλο Εδάφους')+'&limit=15','json')]
if __name__=='__main__':execute(590,'follow',refs(),'欧盟新增证据指向波兰 ISOK NMT 1 米官方目录，仅核实 WFS 服务能力。另查智利目录明示页、安道尔政府转址和希腊国家数字地面产品的欧盟目录。')
~~~~~

## 早期/采集接续-593/new_ground_agent/follow590b.py

同文位置 后期/new_ground_agent/follow590b.py

原文 SHA-256 eaacf0206592a389a14900d4f3d3da2dede7068f431bb5685879bb6141791267

~~~~~python
from agency590 import *
def nextlinks():
 assert sha(folder(590)[1])=='633cd30aeb4334fee4418ed8c12a0eef3424f7659a0f1f7e82d251a8ecc748d8'
 u,=[r['redirect']for r in logged(590)if r['key']=='ad_gov_ca'];assert u=='https://www.govern.ad/ca'
 facets=json.loads(body('gr_eu').read_bytes())['result']['facets']
 assert any(v['id']=='gr'and v['count']==842 for z in facets if z['id']=='country' for v in z['items'])
 q='<source-url> Terrain Model')+'&facets='+quote('{"country":["gr"]}')+'&limit=15'
 assert json.loads((N/'原版地理复核590.json').read_bytes())['rows']['utmb_2026_quito_6k-rana']['clear']
 return [('ad_portal',u,'html'),('gr_target',q,'json'),('ec_quito','https://geoportal.quito.gob.ec/','html'),('ec_data','https://datosabiertos.quito.gob.ec/','html')]
if __name__=='__main__':execute(590,'new',nextlinks(),'接续政府给出的安道尔规范地址和希腊 842 项国家筛选依据，并核实此前未查的厄瓜多尔基多市地理与公开目录。仅查授权、产品和正式分幅方式。')
~~~~~

## 早期/采集接续-593/new_ground_agent/follow590c.py

同文位置 后期/new_ground_agent/follow590c.py

原文 SHA-256 c71afb4208a4c6ccba30cf78e0899bd97c71e04ca0cc60aeca6b3fbd983325ec

~~~~~python
from agency590 import *
def published():
 assert sha(folder(590)[1])=='87ba4339582c6e3d48d16baa841a38fd40e4603fb3ce341986c04932240bf1cb'
 u,=[r['redirect']for r in logged(590)if r['key']=='ad_portal'];assert u=='https://www.govern.ad/ca/inici'
 assert json.loads((N/'原版地理复核590.json').read_bytes())['rows']['utmb_2025_paraty_run7']['clear']
 return [('ad_home',u,'html'),('br_inea','https://www.inea.rj.gov.br/','html'),('br_ibge','https://geoftp.ibge.gov.br/','html'),('br_data','https://dados.gov.br/','html')]
if __name__=='__main__':execute(590,'agency',published(),'安道尔政府明确主页及巴西里约州政府环境署、国家地理测绘局和国家开放目录的产品依据。仅查公开网页，不传递位置。')
~~~~~

## 早期/采集接续-593/new_ground_agent/follow590d.py

同文位置 后期/new_ground_agent/follow590d.py

原文 SHA-256 a18ee66ea14472f04a90904161fe2e60aada0177569eaad3ceb618f682e903d6

~~~~~python
from agency590 import *
def next_step():
 assert sha(folder(590)[1])=='c07ae3a3d1763564311713f5a496ccfa7d9c272a104fc1df5bf233ca0451359f'
 urls=[]
 for k,source,part in [('ad_geo','ad_home','/ca/tematiques/medi-ambient-i-sostenibilitat/caca/geoportal'),('br_models','br_ibge','modelos_digitais_de_superficie/'),('br_maps','br_ibge','cartas_e_mapas/')]:
  row,=[v for v in logged(590)if v['key']==source]
  assert part in {a.strip()for a in html.fromstring(body(source).read_bytes()).xpath('//a/@href')}
  urls.append((k,urljoin(row['url'],part),'html'))
 return urls
if __name__=='__main__':execute(590,'services',next_step(),'政府页公布的安道尔地图入口及 IBGE 数字模型、地图目录，仅辨明是否存在独立裸地地形模型。')
~~~~~

## 早期/采集接续-593/new_ground_agent/guide591.py

同文位置 后期/new_ground_agent/guide591.py

原文 SHA-256 b56c7067194cedc0ed93e932c403ab69512e5cced0470e26d9d705ef29681980

~~~~~python
from agency590 import *
def guides():
 assert sha(folder(591)[1])=='b47e32ecd49c9f46a4222b58553a93856094f51730a0c5eb0209a441b5d4be94'
 v,=[r for r in logged(591)if r['key']=='br_rj']
 links=html.fromstring(body('br_rj',591).read_bytes()).xpath('//a/@href')
 assert {'informacoes_tecnicas/','tif/'}<=set(links)
 return [('br_rjmeta',urljoin(v['url'],'informacoes_tecnicas/'),'html'),('br_rjindex',urljoin(v['url'],'tif/'),'html')]
if __name__=='__main__':execute(591,'rjguide',guides(),'巴西官方 IBGE MDE RJ25 目录已列的技术资料目录及图号索引。仅查目录，不下载压缩包或栅格。')
~~~~~

## 早期/采集接续-593/new_ground_agent/hk590.py

同文位置 后期/new_ground_agent/hk590.py

原文 SHA-256 c60b3bb45537d05790c220ec6b6390aa88ff5f134637b184574d2b3489243dac

~~~~~python
"""Confirm two Action Asia Events public original GPX against stock. No raw writes or collection."""
from space590 import public_dense,geometry590
from screen import *
from hkplan149 import needs149,stock149
from hksupply149 import coverage149,tile149
from common87 import L
from input224 import fetch224
def checks():
 f=N/'原版地理复核590.json';assert sha(f)=='cdb92b591889f1f4ebff59b94984b2e6a54f1b18c9a7b9dffc5346bd761ff426'
 data=load(f)['rows'];k0={'hk50-6k-2026':'a425a243aa62abc58cf3-01','aahy-6k-2026':'5a0d37e287f4b0db5a08-01'}
 cats={q['版本ID']:q for q in index87('路线分类',159)if q['版本ID']in k0.values()}
 src={q['版本ID']:q for q in index87('路线来源',159)if q['版本ID']in k0.values()}
 before=defaultdict(set)
 for v in index87('路线资源',159):
  if v['版本ID']in k0.values():before[v['版本ID']].add(v['资源路径'])
 regs=stock149()[1];pool=index87('资源',159)
 catalog={v['来源']:v for v in pool if v.get('产品')=='LiDAR-DTM-2020'and v['路径'].endswith('.zip')}
 gov=L/'待导入/采集任务/terrain-20261226-144/gov1.html';assert gov.resolve()==gov and sha(gov)=='c901a8f56c42a4cbcb2502c10d3623309529500e38f5d6c247aab68c6149dde0'
 assert 'download, distribute, reproduce'in gov.read_text('utf8')
 out=[];proof=[];parts={}
 for key,sid in k0.items():
  item=cats[sid];s=src[sid];obs=data[key];tiles=obs['hk']['required'];raw=S.locate(item['目标路径'])
  assert raw.resolve()==raw==L/'数据'/item['目标路径']and raw.is_relative_to(L/'数据/线路/赛事原版/越野跑/2026/中国')
  assert key==s['来源编号']and item['来源类型']=='赛事原版'and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}',key)
  assert item['路线ID']==s['路线ID']==sid.split('-')[0] and key in k0
  assert s['下载地址'].startswith('https://actionasiaevents.com/wp-content/uploads/2026/06/')and s['下载地址'].endswith('.gpx')
  assert s['来源页']==item['证据页'] and s['来源页'].startswith('https://actionasiaevents.com/2026-')
  assert item['SHA256']==s['路线摘要']==obs['raw']==sha(raw)
  assert not obs['clear'] and obs['prior']['dist']<1. and not obs['hk']['missing']
  assert not any('/独立测绘/'in v for v in before[sid])
  info,vertices=geometry590(item);dense,=lib.single.segments(raw);q,km=lib.points(raw);a=public_dense(item)
  ds=lib.single.dist(vertices);y=np.linspace(0.,ds[-1],int(np.ceil(ds[-1]/10.))+1)
  strict=np.column_stack([np.interp(y,ds,c)for c in vertices.T])
  groups=dict(vertices=vertices,dense=dense,stations=q,strict=strict)
  assert len(a)==len(vertices)+len(q)+len(dense)==obs['hk']['total']==obs['hk']['valid']
  assert max(np.diff(y))<10. and max(np.diff(ds))<200. and 2<=km<10
  assert set(needs149(np.vstack([a,strict])))==set(tiles) and not exclusion68(np.vstack([a,strict])).any()
  refs=[];zs={};assets={}
  for t in tiles:
   v=catalog[regs[t]['url']];path=v['路径'];dest=S.locate(path);assert dest.resolve()==dest and sha(dest)==v['SHA256']
   assert v['类别']=='独立测绘'and v['产品版本']=='20261225-001' and v['发布机构']=='土木工程拓展署'and path not in before[sid]
   parts[path]=dict(key=t,sha=v['SHA256'],source=v['来源'],bytes=dest.stat().st_size)
   assets[t]=(dest,v['SHA256']);zs[t]=tile149(t,*assets[t])
  checks={k:{} for k in tiles}
  for name,x in groups.items():
   used=needs149(x);assert set(used)<=set(tiles)
   ok=coverage149(x,{t:assets[t]for t in used})
   assert ok.all()
   for t in tiles:
    count=0
    for take,r,c,w in used.get(t,[]):
     assert np.isfinite(zs[t][r,c]).all()
     count+=len(take)
    checks[t][name]=count
   assert sum(m[name]for m in checks.values())==4*len(x)
  for t in tiles:
   count=checks[t];v=catalog[regs[t]['url']];assert sum(count.values())>0
   reason=f"香港特别行政区政府土木工程拓展署 LiDAR-DTM-2020 图幅 {t}，HK1980 平面，0.5 米。按赛事原版 {key} 的原顶点 {len(vertices)}、加密位置 {len(dense)}、约 10 米站 {len(q)} 和不超过 10 米重采样点 {len(strict)} 复核四邻均有效，本幅分别贡献 {count['vertices']}、{count['dense']}、{count['stations']}、{count['strict']} 次有效像元核验。"
   refs.append(dict(资源路径=v['路径'],关联依据=reason))
  sources={}
  for typ in ('JAXA','NASA'):
   stock={v['路径']:v for v in pool if v['类别']==typ and v['路径']in before[sid]}
   assert len(stock)==1
   rd=lib.Reader(stock,typ);arr=fetch224(q[::2],rd)
   assert arr is not None and np.isfinite(arr).all()and not rd.gaps and np.array_equal(arr,fetch224(q[::2][::-1],rd)[:,::-1])
   sources[typ]={k:sha(S.locate(k))for k in sorted(rd.used)}
   assert all(d==stock[k]['SHA256']for k,d in sources[typ].items())
  fields=['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']
  row={k:item[k]for k in fields};row.update(已核对=True,来源编号=key,文件=raw.relative_to(L).as_posix(),来源页=s['来源页'],下载地址=s['下载地址'],独立测绘=refs)
  out.append(row);proof.append(dict(key=key,version=sid,raw=item['SHA256'],pair=obs['prior'],geometry=info,count={k:len(q)for k,q in groups.items()},hits=checks,invalid=0,sources=sources,external=False))
  print(key,km,len(refs),len(q),flush=True)
 assert sum(len(x['独立测绘'])for x in out)==16 and len(parts)==11
 job='香港两线关联590.collect.json';put(job,dict(items=out))
 report=dict(root=ROOT87,stage=159,method=sha(N/'hk590.py'),plan=sha(f),proof=proof,materials=parts,links=16,draft=job,hash=sha(N/job),rights=dict(license='https://data.gov.hk/en/terms-and-conditions',source=gov.relative_to(L).as_posix(),sha=sha(gov),credit='香港特别行政区政府土木工程拓展署及有关机构保留资料的知识产权。仅为已在库原件补充关联，赛事页沿用既有来源索引，未另取页面。'))
 name='香港两线复核590.json';put(name,report);print(sha(N/job),sha(N/name),flush=True)
if __name__=='__main__':checks()
~~~~~

## 早期/采集接续-593/new_ground_agent/ign594.py

同文位置 后期/new_ground_agent/ign594.py

原文 SHA-256 27cc7f57d46a485fecc69c33e2e38d8dff6947daa82b3d7336a187463f2d1b49

~~~~~python
"""Single official catalogue request for a frozen list of complete 1 km tiles, no WMS call."""
from mart_setup import *
from native561 import plan as plan561,LAY
from mnt561 import parse,robot,H,safeurl
import requests,datetime,time,traceback,urllib3
from urllib.parse import parse_qs,urlsplit
from collections import Counter
FOOT=N/'Martigues原生格网预审.json'
OUT=T/'terrain-20261227-594'
PIN=N/'IGN594_固定请求.json';LOG=N/'IGN594_回执.json'
RAW=OUT/'IGN_Martigues_LHD_MNT_21.json'
def safe594():
 assert OUT.resolve()==OUT and OUT.parent==T and T.resolve()==T and not OUT.is_junction()
 assert RAW.resolve()==RAW and RAW.parent==OUT and RAW.name=='IGN_Martigues_LHD_MNT_21.json'
 assert not(T.parent/'写入.lock').exists()and load(T.parent.parent/'文档/采集规范/当前版本.json')['spec']=='1.0.1'
 for p0 in (PIN,LOG):assert p0.resolve()==p0 and p0.parent==N
def preview594():
 safe594()
 assert sha(FOOT)=='cd023a0307b80181604171ad4a251b3ecf8a7008664958c69d4755b921ea92ef'
 q=load(FOOT);assert q['inventory']==160 and sha(N/'mart_setup.py')==q['method']
 assert all(sha(D561/n)==h for n,h in q['evidence'].items())
 tags,sources=plan561();assert len(sources)==134
 assert len(q['needed'])==len(set(q['needed']))==21 and not set(q['needed'])&set(sources)
 u,=q['queries'];assert u==wfs(150,q['needed'])and len(u)<1600
 assert not OUT.exists() and not LOG.exists()and not any(T.glob('terrain-*/'+RAW.name))
 spec=dict(script=sha(N/'ign594.py'),design=sha(N/'IGN594_设计.md'),forecast=sha(FOOT),task=OUT.name,scope='WFS metadata only, no imagery',expected=q['needed'],url=u,license=LCSHA,old=PLANSHA)
 if not PIN.exists():
  assert '--get'not in sys.argv
  with PIN.open('x',encoding='utf8')as out:json.dump(spec,out,ensure_ascii=False,indent=1)
 assert load(PIN)==spec;print('registered',sha(PIN),flush=True)
 return spec
def verify594(info):
 x0,y0=map(int,info['coordonnees_nw'].split('-'));url=info['url_mnt']
 assert url.startswith(H+'wms-r')and safeurl(url)
 z=urlsplit(url);q=parse_qs(z.query,keep_blank_values=True)
 name,=q['FILENAME']
 assert re.fullmatch(f'LHD_FXX_{x0:04d}_{y0:04d}_MNT_(?:O_)?0M50_LAMB93_IGN69[.]tif',name)
 assert z.path in ('/wms-r','/wms-r/'+name)
 template=dict(SERVICE='WMS',VERSION='1.3.0',EXCEPTIONS='text/xml',REQUEST='GetMap',LAYERS=LAY,FORMAT='image/geotiff',STYLES='',CRS='EPSG:2154',WIDTH='2000',HEIGHT='2000',FILENAME=name)
 assert set(q)==set(template)|{'BBOX'} and all(q[k]==[val]for k,val in template.items())
 assert list(map(float,q['BBOX'][0].split(',')))==[x0*1000-.25,y0*1000-999.75,x0*1000+999.75,y0*1000+.25]
 assert info['systeme_altimetrique']=='IGN69'and info['systeme_planimetrique']=='LAMB93'
 assert all(info[k] for k in ('date_edition','code_mission','date_debut_acquisition','date_fin_acquisition'))
 return name
def query594(spec):
 row=dict(plan=sha(PIN),time=datetime.datetime.now(datetime.timezone.utc).isoformat());u=spec['url']
 try:
  with requests.Session()as sess:
   sess.headers.update({'User-Agent':'PublicTerrainResearch/1.0','Accept-Encoding':'identity'});sess.auth=lambda r:r
   bot,policy=robot(sess,H,[u]);row['policy']=policy
   assert bot and bot.can_fetch('*',u)and bot.can_fetch('PublicTerrainResearch',u)
   rate=bot.request_rate('PublicTerrainResearch')
   time.sleep(max(5.,policy['delay'],bot.crawl_delay('PublicTerrainResearch')or 0.,rate.seconds/rate.requests if rate else 0.))
   t=time.monotonic()
   with sess.get(u,stream=True,allow_redirects=False,timeout=(15,50))as r:
    row['status']=r.status_code;row['type']=r.headers.get('Content-Type','')
    assert r.status_code==200 and r.headers.get('Content-Encoding','identity')=='identity'
    b=r.raw.read(1200001,decode_content=False);assert 0<len(b)<=1200000 and time.monotonic()-t<240.
    if r.headers.get('Content-Length'):assert len(b)==int(r.headers['Content-Length'])
    meta=parse('grid',b);records=meta['items'];assert all(a['coordonnees_nw']in spec['expected']for a in records)
    assert b.lstrip().startswith(b'{') and len(records)==len(json.loads(b)['features'])
    safe594();assert not OUT.exists()and not RAW.exists();OUT.mkdir(exist_ok=False)
    with RAW.open('xb')as fp:fp.write(b)
    assert sha(RAW)==hashlib.sha256(b).hexdigest()
    row.update(raw=RAW.relative_to(T.parent.parent).as_posix(),sha=sha(RAW),size=len(b),hits=len(records))
    names=[verify594(a)for a in records];counts=Counter(a['coordonnees_nw']for a in records)
    row.update(names=names,missions=dict(Counter(a['code_mission']for a in records)),editions=sorted(set(a['date_edition']for a in records)),dates=sorted({a[k]for a in records for k in ('date_debut_acquisition','date_fin_acquisition')}),missing=sorted(set(spec['expected'])-set(counts)),repeated=sorted(k for k,c in counts.items()if c!=1),complete=bool(len(counts)==len(records)==21))
 except (ValueError,KeyError,AssertionError,TypeError,requests.RequestException,urllib3.exceptions.HTTPError,OSError)as exc:
  row.update(stop=type(exc).__name__,line=traceback.extract_tb(exc.__traceback__)[-1].lineno,complete=False)
 assert LOG.resolve()==LOG and not LOG.exists()
 with LOG.open('x',encoding='utf8')as fp:json.dump(row,fp,ensure_ascii=False,indent=1)
 print('receipt',sha(LOG),row.get('status'),row.get('stop'),row.get('line'),row.get('hits'),row.get('complete'),flush=True)
if __name__=='__main__':
 spec=preview594()
 if sys.argv[1:]==['--get']:query594(spec)
~~~~~

## 早期/采集接续-593/new_ground_agent/ign594_check.py

同文位置 后期/new_ground_agent/ign594_check.py

原文 SHA-256 3001d7de13002f2b95dc60e0fa326363a9cf349b635442dda57a5290e2b10dfa

~~~~~python
"""Offline-only recovery and second check of the completed WFS response. Never repeats the request."""
from ign594 import *
import hashlib
def replay():
 assert PIN.resolve()==PIN and sha(PIN)=='f4a63a0d8d08c6e821c2c555c1c0565817612246dd7e124eeb1b836220469cb2'
 q=load(PIN);assert q['script']==sha(N/'ign594.py') and sha(N/'IGN594_设计.md')==q['design']
 assert q['forecast']==sha(FOOT) and q['license']==sha(CATA)==LCSHA and q['old']==sha(GRIDLOG)==PLANSHA
 tags,src=plan561();assert set(q['expected']).isdisjoint(src)
 assert q['url']==wfs(150,q['expected'])and q['expected']==load(FOOT)['needed']
 assert RAW.resolve()==RAW and RAW.parent==OUT and list(OUT.iterdir())==[RAW]
 b=RAW.read_bytes();assert len(b)==14343 and sha(RAW)==hashlib.sha256(b).hexdigest()=='cf0f890f63289af42787cdad40e21fca07fdc28b00365632de785461a818144e'
 obj=json.loads(b);assert obj['type']=='FeatureCollection'and obj['numberMatched']==obj['numberReturned']==obj['totalFeatures']==21
 meta=parse('grid',b);records=meta['items']
 assert len(records)==len(q['expected'])==len(obj['features'])==21
 assert {r['coordonnees_nw'] for r in records}==set(q['expected'])
 assert len({z['url_mnt']for z in records})==21
 names=sorted(verify594(r)for r in records);assert len(set(names))==21
 row=dict(plan=sha(PIN),method=sha(N/'ign594_check.py'),raw=RAW.relative_to(T.parent.parent).as_posix(),sha=sha(RAW),size=len(b),service_timestamp=obj['timeStamp'],hits=len(records),names=names,missions=dict(Counter(a['code_mission']for a in records)),editions=sorted(set(a['date_edition']for a in records)),dates=sorted({a[k]for a in records for k in ('date_debut_acquisition','date_fin_acquisition')}),missing=[],repeated=[],complete=True,used_images=0,first_failure='首次 HTTP 请求响应经公开访问规则、200、长度及 JSON 验证并完整写入后，原程序第64行未导入 hashlib，现场摘要比较时退出 1，未生成在线回执。未更改原程序，不重发请求。',recovery='据已落地 14343 字节原响应离线复核，按 561 契约逐幅验证全部属性与链接。首次网络响应头及内存摘要未另存，时间取自原响应字段。')
 assert LOG.resolve()==LOG and LOG.parent==N
 if not LOG.exists():
  with LOG.open('x',encoding='utf8')as fp:json.dump(row,fp,ensure_ascii=False,indent=1)
 assert load(LOG)==row
 print(sha(LOG),len(names),row['missions'],row['editions'],row['dates'],flush=True)
if __name__=='__main__':replay()
~~~~~

## 早期/采集接续-593/new_ground_agent/inverse590.py

同文位置 后期/new_ground_agent/inverse590.py

原文 SHA-256 08ba7b1a69820bdf3285098f808984aa722232b55ce37f7597d54e81a9ab00d3

~~~~~python
"""Inventory only of public originals at layer 159. Ignore timing conversions and protected inputs."""
from screen import *
from nl580 import T
from pathlib import Path
from lxml import etree
DESIGN='04a0cb2c4e7264ebd3dd95fb383af65a418f27238c47ce4c2a8d5318b0aa1dc3'
STAGE=159
def stage():
 assert sha(N/'盘点设计590.md')==DESIGN
 assert load(T.parent.parent/'文档/采集规范/当前版本.json')['spec']=='1.0.1'
 assert T.resolve()==T and T.is_dir()
 for i in (590,591,592):assert not list(T.glob('*-'+str(i)))and not list(p.glob('*'+str(i)+'.py'))
 out={}
 for key in ('路线分类','路线来源','资源','路线资源'):
  loc=next(y for folder in reversed(staged())for y in folder.glob('目录与索引/*/'+key+'.jsonl'))
  out[key]=[loc.relative_to(S.ST).as_posix(),sha(loc)]
 return out
def staged():
 from common87 import staged87
 return staged87(STAGE)
def nonpublic(r):
 f=flatten(r['赛事或发布机构'])
 if r['国家或地区']in ('瑞士','意大利'):return 'diagnostic'
 if r['国家或地区']=='斯洛文尼亚'or 'blackforest'in f:return 'in_progress'
 if any(x in f for x in ('morvan','pyren','valdaran','pirin','lourd','luchon','cauteret','accolay')):return 'reserved'
 return ''
def geometry590(r):
 f=S.locate(r['目标路径'])
 assert f.resolve()==f and sha(f)==r['SHA256'] and b'<!DOCTYPE'not in f.read_bytes().upper()
 doc=etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True))
 if f.suffix.lower()=='.gpx':
  tr=doc.findall('.//{*}trkseg');rt=doc.findall('.//{*}rte')
  if tr and rt:return 'mixed',None
  child='{*}trkpt'if tr else'{*}rtept';kind='trk'if tr else'rte'
  segs=[np.array([(float(z.get('lon')),float(z.get('lat')))for z in group.findall(child)])for group in (tr or rt)]
 elif f.suffix.lower()=='.kml':
  kind='kml';segs=[np.array([[float(value)for value in t.split(',')[:2]]for t in group.text.split()])for group in doc.findall('.//{*}LineString/{*}coordinates')if group.text]
 else:return 'unsupported',None
 if not segs or min(map(len,segs))<2:return 'empty',None
 full=np.vstack(segs);assert np.isfinite(full).all()
 if exclusion68(full).any():return 'reserved',None
 ds=[lib.single.dist(x)for x in segs];km=float(sum(x[-1]for x in ds)/1000)
 gap=float(max(np.diff(x).max()for x in ds))
 return dict(km=km,points=len(full),segments=len(segs),format=kind,gap=gap,over200=gap>200.),full
def known(public,keys):
 series=[load(p/'空间冻结140.json')['rows'],load(p/'扩域入选340.json')['extra'],load(p/'空间冻结183.json')['rows'],load(p/'扩区登记282.json')['extra']]
 ids={v['key']for group in series for v in group}
 aliases={r['version']:r['key']for f in ('尺度覆盖70.csv','尺度补查70.csv')for r in read(fixed87(16,f))}
 old={r['SHA256']for r in public if keys[r['版本ID']]in ids or r['版本ID']in aliases}|{r['sha']for r in series[2]}|{r['raw']for group in (series[1],series[3])for r in group}
 assert len(old)==1807
 later={v['raw']:str(i) for i in (407,430,473,496,505,525,533,576)for v in load(p/(('space'if i==576 else'空间登记')+str(i)+'.json'))['rows'].values()}
 other={r['raw']:'52'for r in load(N/'增量预审52.json')['extra']}
 return {**other,**later,**{k:'340'for k in old}}
def build():
 locks=stage()
 public=[r for r in index87('路线分类',STAGE)if r['来源类型']in ('赛事原版','公共步道','计时地图转GPX')]
 assert len(public)==4353
 ids={v['版本ID']for v in public}
 keys={r['版本ID']:r['来源编号']for r in index87('路线来源',STAGE)if r['版本ID']in ids}
 prior=known(public,keys);used={flatten(r['赛事或发布机构'])for r in public if r['SHA256']in prior}
 targets=[v for v in public if v['来源类型']!='计时地图转GPX']
 catalog={r['路径']:(r['产品'],r['SHA256'])for r in index87('资源',STAGE)if r['类别']=='独立测绘'}
 links=defaultdict(Counter)
 for v in index87('路线资源',STAGE):
  ref=v['资源路径']
  if v['版本ID']not in ids or ref not in catalog:continue
  prod,h=catalog[ref];assert v['资源摘要']==h
  links[v['版本ID']][prod]+=1
 stages=Counter();records=[];at=[];excluded=Counter()
 for r in targets:
  sid=r['版本ID'];hash_=r['SHA256'];geo=links[sid];country=r['国家或地区'];org=r['赛事或发布机构']
  if geo and country!='奥地利':stages['linked']+=1;continue
  guard=nonpublic(r)
  if guard:stages[guard]+=1;continue
  if hash_ in prior and country!='奥地利':stages['history']+=1;continue
  v,xy=geometry590(r)
  if isinstance(v,str):stages[v]+=1;continue
  v.update(sid=sid,key=keys[sid],raw=hash_,origin=r['来源类型'],country=country,org=org,group=r['组别或线路'],links=dict(geo),history=prior.get(hash_,''),old_family=flatten(org)in used)
  if country=='奥地利':at.append(v)
  if geo:stages['linked']+=1;continue
  if not (2<=v['km']<=10):stages['outside_2_10']+=1;continue
  stages['short']+=1;records.append(v)
 print('all',len(targets),stages,'short families',Counter(v['country']for v in records),'austria',len(at),flush=True)
 assert sum(stages.values())==len(targets)==3202 and len(at)==19 and all('ALS-DTM-1m'in v['links']for v in at)
 print([(v['country'],v['org'],v['key'],round(v['km'],2),v['segments'],v['old_family'],round(v['gap']))for v in records if v['country']!='西班牙'],flush=True)
 out=dict(design=DESIGN,code=sha(N/'inverse590.py'),root=ROOT87,stage=STAGE,files=locks,kinds=Counter(v['来源类型']for v in targets),stats=stages,AT=at,rows=records)
 put('原版短线反查590.json',out);print(sha(N/'原版短线反查590.json'),flush=True)
if __name__=='__main__':build()
~~~~~

## 早期/采集接续-593/new_ground_agent/metadata591.py

同文位置 后期/new_ground_agent/metadata591.py

原文 SHA-256 65cb14fc8efc7dbca90ff6f989009b69b5657d59196a496ea61f792eb9adc128

~~~~~python
from agency590 import *
def metadata():
 assert sha(folder(591)[1])=='4dc04c99f6273cb20989ca50af90895815c957c66aa9994db9bc9504afb02010'
 v,=[r for r in logged(591)if r['key']=='br_rjmeta']
 name='Metadados_MDE_RJ25.pdf';assert name in html.fromstring(body('br_rjmeta',591).read_bytes()).xpath('//a/@href')
 return [('br_describe',urljoin(v['url'],name),'pdf')]
if __name__=='__main__':execute(591,'info',metadata(),'巴西官方 IBGE 产品元数据 PDF，仅识别基准、取样分辨率和生成方法，不触及受限图幅或编号。')
~~~~~

## 早期/采集接续-593/new_ground_agent/near592.py

同文位置 后期/new_ground_agent/near592.py

原文 SHA-256 5e7b2a29bc6e6448bde8b35bac9a1b24633f35712a38a78827ee6a1d1a103d8f

~~~~~python
"""Pure offline provenance and conservative clearance. No scores, no formal test points."""
from stock592 import *
from space590 import public_dense,oldpoints,windows,Cloud
from hksupply149 import coverage149
from input224 import fetch224
PRE='228e64ae48a7710b9a3f5d13364613a059adb9a265e46bd09a0dc96bbbdbee82'
DES='58ee9ea1a600797be1ae05d74a7d64050afa3be08a098a4d878254f7964cbb0f'
def history592():
 prev={};events=defaultdict(set);refs={}
 def add(k,name):
  if k not in prev:prev[k]=name
  events[k].add(name)
 for name,k in [('增量分组44.json','inputs'),('增量分组51.json','inputs'),('增量分组53.json','inputs'),('分组冻结71.json','eligible'),('格网配对登记98.json','samples'),('短线汇总冻结106.json','entries'),('扩样空间冻结108.json','legal')]:
  refs[name]=sha(p/name)
  for x in load(p/name)[k]:add(x if isinstance(x,str)else x['key'],name)
 for name in ['历史相交99.csv','增补监督100排除.csv','历史相交105.csv','短线监督106排除.csv','历史相交108.csv','扩样清单108.csv','增量隔离71.csv','逐点覆盖102.csv','逐点覆盖111.csv','逐点覆盖96.csv']:
  refs[name]=sha(p/name)
  for z in read(p/name):add(z['key'],name)
 return refs,events
def closest(tree,x,cut=5300.):
 d,i=tree.query(x,k=1,distance_upper_bound=cut+0.01)
 j=int(d.argmin())
 if np.isfinite(d[j]):return float(d[j]),int(i[j])
 # Restrict exact nearest calculation to the positions that can improve on x[0].
 d0,i0=tree.query(x[0]);r=np.linalg.norm(x-x[0],axis=1).max()
 if d0-r>cut+50000:return None,None
 ii=tree.query_ball_point(x[0],float(d0+r+0.01))
 assert ii
 dd,jj=cKDTree(x).query(tree.data[ii])
 z=int(dd.argmin());return float(dd[z]),ii[z]
def clearance(group,pq):
 xyz=cart(pq);d,ix=closest(group.xyz,xyz)
 same=bool(group.grid.intersection(code68(xyz)));ll=bool(group.ll.intersection(lib.cells16(pq)))
 return dict(distance_m=d,nearest=group.names[group.idx[ix]]if ix is not None else '',grid=same,ll=ll,clear=(d is None or d>5100.)and not same and not ll)
def point_series(v,refs,reg):
 responses=sorted([a for a in refs if '/高程响应/'in a],key=lambda a:int(Path(a).stem))
 assert len(responses)in(15,8)
 probes=[];names=Counter();bad=0;parts={}
 for path in responses:
  f=S.locate(path);assert f.resolve()==f and sha(f)==reg[path]['SHA256']
  parts[path]=reg[path]['SHA256']
  data=load(f);assert list(data)==['elevations']
  for row in data['elevations']:
   probes.append((float(row['lon']),float(row['lat'])))
   names.update(q['source_name']for q in row['measures'])
   bad+=not(-500.<float(row['z'])<9000.)
 e=np.array(probes);q,km=lib.points(S.locate(v['目标路径']))
 assert len(q)==len(e) and names==Counter({'RGE Alti IGN':len(q)})and not bad
 margin=float(np.linalg.norm(cart(e)-cart(q),axis=1).max())
 assert margin<.01
 models={}
 for typ in ('JAXA','NASA'):
  tiles={k:reg[k]for k in refs if reg[k]['类别']==typ}
  assert tiles and all(sha(S.locate(k))==r['SHA256']for k,r in tiles.items())
  rd=lib.Reader(tiles,typ);h=fetch224(q[::2],rd)
  assert h is not None and np.isfinite(h).all()and not rd.gaps and np.array_equal(h,fetch224(q[::2][::-1],rd)[:,::-1])
  models[typ]={k:reg[k]['SHA256']for k in sorted(rd.used)}
 return dict(refs=parts,models=models,n=len(q),invalid=bad,offset_m=margin,native_resolution_proven=False)
def run():
 f=N/'已挂测绘反查592.json';assert sha(f)==PRE and sha(N/'空间历史复核592.md')==DES
 data=load(f);assert data['code']==sha(N/'stock592.py')and data['plan']==PIN592
 for path,h in data['refs'].items():assert sha(p/path)==h
 for path,h in data['catalog'].values():assert sha(S.ST/path)==h
 public=[v for v in index87('路线分类',160) if v['来源类型']in ('赛事原版','公共步道','计时地图转GPX')]
 ids={r['版本ID']for r in public};keys={v['版本ID']:v['来源编号']for v in index87('路线来源',160)if v['版本ID']in ids}
 prior=known(public,keys)
 for r in load(p/'扩训登记415.json')['extra']:prior.setdefault(r['raw'],'415')
 for r in load(p/'space563.json')['rows'].values():prior.setdefault(r['raw'],'563')
 assets={v['路径']:v for v in index87('资源',160)}
 links=defaultdict(set)
 for row in index87('路线资源',160):
  if row['版本ID']in ids:links[row['版本ID']].add(row['资源路径'])
 regs={v['版本ID']:v for v in public}
 r98=load(p/'格网配对登记98.json')['samples'];assert len(r98)==20
 tags98={r['coarse'] for r in r98}
 assert all(assets[r['coarse']]['SHA256']==r['coarse_hash']for r in r98)
 # Geometry-only exposures and inventory records are deliberately separated.
 refs,events=history592();wanted={v['key']:v for v in data['rows']if (v['product']=='WMS_3'and v['short'])or not v['used_family']}
 z={k:v for k,v in wanted.items()if v['product']=='WMS_3'and v['short']};assert len(z)==547
 print('wms',len(z),'without listed geometry',len(set(z)-set(events)),flush=True)
 labels,pts=oldpoints();assert len(pts)==1807
 base=Cloud({str(i)+'/'+r['key']:xy for i,(r,xy)in enumerate(zip(labels,pts,strict=True))});del pts
 wtree,mesh=windows();extra={};registered=defaultdict(list)
 for v in public:
  seen=prior.get(v['SHA256'])
  if not seen:continue
  registered[alias(v['赛事或发布机构'])].append(v['版本ID'])
  if seen=='340'or nonpublic(v):continue
  extra[seen+'/'+keys[v['版本ID']]]=public_dense(v)
 growth=Cloud(extra);print('growth',len(extra),flush=True)
 results={};profiles={};clear_unseen={};rejected={}
 for i,(k,v)in enumerate(sorted(wanted.items(),key=lambda z:(z[1]['used_family'],bool(events.get(z[0])),z[0]))):
  row=regs[v['sid']];assert row['SHA256']==v['raw']and not nonpublic(row)
  if v['geometry']['gap']>500.:
   rejected[k]='raw_gap_over_500';continue
  x=public_dense(row)
  if v['product']=='高程服务':profiles[k]=point_series(row,links[v['sid']],assets)
  old=clearance(base,x);later=clearance(growth,x)
  pos=cart(x);dw,_=closest(wtree,pos);wc=bool(mesh.intersection(code68(pos)))
  ok=old['clear']and later['clear']and (dw is None or dw>5300.)and not wc
  aliases=registered[v['alias']]
  links98=sorted(links[v['sid']]&tags98);hist=sorted(events.get(k,set()))
  if k in z and ok and not hist:clear_unseen[k]=x
  results[k]=dict(version=v['sid'],raw=v['raw'],old=old,increment=later,window_m=dw,window_grid=wc,spatial=ok,history=hist,aliases=len(aliases),family_witness=aliases[0]if aliases else '',exposed98=links98,prior=v['old_reference'])
  if not v['used_family']:print(k,ok,old['distance_m'],later['distance_m'],dw,hist,flush=True)
  if i%100==99:print('done',i+1,flush=True)
 pairs=[]
 for k,x in clear_unseen.items():
  g=Cloud({k:x})
  for key,y in clear_unseen.items():
   if key>k and not clearance(g,y)['clear']:pairs.append([k,key])
 stat=Counter((bool(q['history']),q['spatial'],bool(q['aliases']))for k,q in results.items()if k in z)
 print('wms history spatial publisher',stat,'unseen groups',len(clear_unseen),'links98',sum(bool(r['exposed98'])for k,r in results.items()if k in z),flush=True)
 out=dict(plan=DES,stock=PRE,method=sha(N/'near592.py'),references=refs,windows=wtree.n,base=len(base.names),extra=list(extra),distance_null='certified lower bound >55300 m',rows=results,rejected=rejected,clear_unseen=list(clear_unseen),edges=pairs,point_evidence=profiles)
 file='短线与新族空间复核592.json';put(file,out);print(sha(N/file),flush=True)
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-593/new_ground_agent/rj591.py

同文位置 后期/new_ground_agent/rj591.py

原文 SHA-256 63aa237981460dacda8e50b617cbefc3ceda8b8a608cee835896a7ea9209c63b

~~~~~python
from agency590 import *
def state():
 assert sha(folder(591)[1])=='d756a60e0b21f367112d8392d718e19d6ee4f5c2a3e0992ea66b74b39e1579cd'
 v,=logged(591)
 assert 'rj25/'in html.fromstring(body('br_mde',591).read_bytes()).xpath('//a/@href')
 return [('br_rj',urljoin(v['url'],'rj25/'),'html')]
if __name__=='__main__':execute(591,'rj',state(),'巴西官方 IBGE MDE RJ25 目录。按发布的州级产品查询数字模型说明，不读取图幅。')
~~~~~

## 早期/采集接续-593/new_ground_agent/space590.py

同文位置 后期/new_ground_agent/space590.py

原文 SHA-256 77739fe24973845205223be333ca66be9c7b50343cc70338c6d8ebb4d4552fdd

~~~~~python
"""Cartographic separation screen only. Public mainland Hong Kong labels are checked against stock by its grid."""
from inverse590 import *
from verify import oldpoints
from build52 import windows
from hkplan149 import needs149,stock149
from hksupply149 import coverage149
def public_dense(row):
 v,full=geometry590(row)
 assert isinstance(v,dict)and not exclusion68(full).any()
 f=S.locate(row['目标路径'])
 if v['format']=='trk':
  aug=lib.single.segments(f);blocks=[full,*aug]
  if len(aug)==1:blocks.append(lib.points(f)[0])
  full=np.vstack(blocks)
 assert not exclusion68(full).any()
 return full
class Cloud:
 def __init__(self,items):
  self.names=list(items);self.idx=np.repeat(np.arange(len(items)),list(map(len,items.values())))
  pos=np.vstack(list(items.values()));xyz=cart(pos)
  self.xyz=cKDTree(xyz);self.grid=set(code68(xyz));self.ll=lib.cells16(pos)
 def query(self,xy):
  x=cart(xy);ds,idx=self.xyz.query(x);ix=ds.argmin();d=float(ds[ix])
  ecef=bool(set(code68(x))&self.grid);ll=bool(lib.cells16(xy)&self.ll)
  return dict(near=self.names[self.idx[idx[ix]]],dist=d,ecef=ecef,ll=ll,clear=bool(d>5100. and not(ecef or ll)))
def check():
 f=N/'原版短线反查590.json';assert sha(f)=='1ff647ded11f12dabda8c0732d042a1da8001389487342d1441b344b325bbeef'
 cfg=load(f);assert cfg['design']==DESIGN and cfg['code']==sha(N/'inverse590.py')and cfg['files']==stage()
 entities=[r for r in index87('路线分类',159)if r['来源类型']in ('公共步道','赛事原版','计时地图转GPX')]
 keys={r['版本ID']:r['来源编号']for r in index87('路线来源',159)}
 history=known(entities,keys)
 rows={r['版本ID']:r for r in entities}
 wanted={r['key']:r for r in cfg['rows']if not r['old_family']};assert len(wanted)==47
 print('candidates',len(wanted),flush=True)
 labels,pts=oldpoints();assert len(pts)==1807
 old=Cloud({str(i)+'/'+r['key']:xy for i,(r,xy)in enumerate(zip(labels,pts,strict=True))})
 del pts
 print('used',len(old.names),flush=True)
 tree,mesh=windows()
 other={}
 for r in entities:
  prior=history.get(r['SHA256'])
  if not prior or prior=='340'or nonpublic(r):continue
  other[prior+'/'+keys[r['版本ID']]]=public_dense(r)
 extras=Cloud(other);print('supplement',len(other),flush=True)
 pool=[v for v in index87('资源',159)if v.get('产品')=='LiDAR-DTM-2020'and v['路径'].endswith('.zip')]
 reg=stock149()[1];dtm={v['来源']:v for v in pool}
 records={};single={}
 for k,v in wanted.items():
  r=rows[v['sid']];assert r['SHA256']==v['raw'] and not nonpublic(r)
  x=public_dense(r);single[k]=Cloud({k:x});a=old.query(x);b=extras.query(x);z=cart(x);win=float(tree.query(z)[0].min());ec=bool(set(code68(z))&mesh)
  pp=np.vstack([x]+[lib.rc.m.moved(x,dx,dy)for d in (15.,45.)for dx,dy in ((d,0.),(-d,0.),(0.,d),(0.,-d))])
  for shift in (.5,0):
   ix=np.floor(pp*3600.-shift)
   assert not any(exclusion68((ix+shift+[aa,bb])/3600.).any()for aa in (0,1)for bb in (0,1))
  rec=dict(raw=v['raw'],prior=a,later=b,window_m=win,window_grid=ec,clear=a['clear']and b['clear']and win>5300. and not ec,conflicts=[])
  if v['country']=='中国':
   tiles=sorted(needs149(x));present={t:dtm[reg[t]['url']] for t in tiles if reg[t]['url']in dtm}
   rec['hk']=dict(required=tiles,linked=sorted(present),missing=sorted(set(tiles)-set(present)),valid=None)
   if len(present)==len(tiles):
    mats={t:(S.locate(meta['路径']),meta['SHA256']) for t,meta in present.items()}
    valid=coverage149(x,mats);rec['hk'].update(total=len(x),valid=int(valid.sum()))
  for key,y in single.items():
   if key==k:continue
   q=y.query(x)
   if not q['clear']:rec['conflicts'].append(key);records[key]['conflicts'].append(k)
  records[k]=rec
  if v['country']!='西班牙'or not rec['clear']:print(k,'clear',rec['clear'],a['near'],round(a['dist']),round(b['dist']),rec.get('hk',{}).get('missing'),flush=True)
 print('retained',Counter(wanted[k]['country']for k,q in records.items()if q['clear']),'pairs',sum(len(q['conflicts'])for q in records.values())//2,flush=True)
 out=dict(plan=sha(f),code=sha(N/'space590.py'),old=len(labels),later=len(other),windows=tree.n,rows=records)
 put('原版地理复核590.json',out);print(sha(N/'原版地理复核590.json'),flush=True)
if __name__=='__main__':check()
~~~~~

## 早期/采集接续-593/new_ground_agent/stock592.py

同文位置 后期/new_ground_agent/stock592.py

原文 SHA-256 231b0e247d3e228df79295b20a09a35d8de24909fb70c2d823cb377ae7bbb881

~~~~~python
"""Existing survey stock adjudication from source metadata, geometry only, no held-back data."""
from inverse590 import *
from urllib.parse import parse_qs,urlsplit
PIN592='0df81db15fe844eb0adb54388629369622a3e8e4249f914b380fd47c2520c361'
ROOT159='1ff647ded11f12dabda8c0732d042a1da8001389487342d1441b344b325bbeef'
def alias(s):
 x=flatten(s)
 if 'aubrac'in x or x=='geotrekpnrgca':return 'geotrekpnrgca'
 if 'ultratraildangkor'in x:return 'angkor'
 if x in ('vhtrcwomenshalfmarathon','bullrunrun','virginiahappytrailsrunningclub','massanuttenmountaintrails'):return 'vhtrc'
 return x
def ledger():
 assert sha(N/'地面资格盘点592.md')==PIN592
 assert sha(N/'原版短线反查590.json')==ROOT159
 pins=load(N/'原版短线反查590.json')['files']
 for k,(path,h)in pins.items():assert sha(S.ST/path)==h
 from common87 import staged87
 z=staged87(160)[-1];loc,=z.glob('目录与索引/*/路线资源.jsonl')
 assert all(not list(z.glob('目录与索引/*/'+name+'.jsonl'))for name in ('路线分类','资源','路线来源'))
 links={(r['版本ID'],r['资源路径']):r for r in index87('路线资源',159)}
 live=index87('路线资源',160);extra=[v for v in live if (v['版本ID'],v['资源路径'])not in links]
 assert len(live)==len(links)+16 and len(extra)==16
 assert all(links.get((r['版本ID'],r['资源路径']),r)==r for r in live)
 hk=load(N/'香港两线复核590.json')
 assert sha(N/'香港两线复核590.json')=='8297d2975301f12daf3eb4a1a9dc60e7cef1d858177ed29661688dacefc1d730'
 assert {u['版本ID']for u in extra}=={v['version']for v in hk['proof']} and {u['资源路径']for u in extra}==set(hk['materials'])
 names=['分组冻结71.json','美国分组冻结74.json','日本分组冻结77.json','逐点覆盖83.csv','美国空间352.csv','空间冻结140.json','扩域入选340.json','精细增量366.json','扩训登记415.json','space563.json','space576.json','设计366b.md','设计415.md']
 names.extend('空间登记'+str(i)+'.json'for i in (407,430,473,496,505,525,533))
 pins['new_link']=[loc.relative_to(S.ST).as_posix(),sha(loc)]
 history={k:sha(p/k)for k in names}
 history['new_ground_agent/增量预审52.json']=sha(N/'增量预审52.json')
 exposed=defaultdict(set)
 for tag,k,field in [('71',names[0],'eligible'),('74',names[1],'items'),('77',names[2],'records')]:
  for r in load(p/k)[field]:exposed[r['key']].add(tag)
 for tag,k in [('83',names[3]),('352',names[4])]:
  for r in read(p/k):exposed[r['key']].add(tag)
 for k in ('space563.json','space576.json'):
  for v in load(p/k)['rows'].values():exposed[v['key']].add(k[5:8])
 public=[v for v in index87('路线分类',160) if v['来源类型']in ('赛事原版','公共步道','计时地图转GPX')];assert len(public)==4353
 ids={r['版本ID']for r in public};keys={v['版本ID']:v['来源编号']for v in index87('路线来源',160)if v['版本ID']in ids}
 refs=defaultdict(dict)
 assets={v['路径']:v for v in index87('资源',160)if v['类别']=='独立测绘'}
 for row in live:
  if row['版本ID']not in ids or row['资源路径']not in assets:continue
  q=assets[row['资源路径']];assert row['资源摘要']==q['SHA256']
  refs[row['版本ID']][q['路径']]=q
 assert len(refs)==2752
 prior=known(public,keys)
 t366={v['raw']for v in load(p/'精细增量366.json')['traces']};t415={v['raw']for v in load(p/'扩训登记415.json')['extra']}
 assert len(t366)==146 and len(t415)==7 and t366<=prior.keys() and len(t415-prior.keys())==2
 used=prior.keys()|t366|t415
 names={alias(v['赛事或发布机构'])for v in public if v['SHA256']in used}
 summary=Counter();grades=Counter();candidates=[];scales=Counter();prev=Counter()
 for v in public:
  sid=v['版本ID'];h=v['SHA256']
  if sid not in refs:continue
  rkey=keys[sid]
  if h in used:
   summary['used_or_registered']+=1
   prev[prior.get(h,'415')]+=1
   if h in t366:prev['includes366']+=1
   if h in t415:prev['includes415']+=1
   continue
  assert v['来源类型']in ('赛事原版','公共步道')
  hold=nonpublic(v)
  if hold:summary[hold]+=1;continue
  agency=v['赛事或发布机构'];country=v['国家或地区'];linked=list(refs[sid].values())
  products=sorted(set(q['产品']for q in linked))
  grade=','.join(products)
  if products==['RGE-ALTI']:
   values=set()
   for q in linked:
    spec=parse_qs(urlsplit(q['来源']).query)
    assert spec['CRS']==['CRS:84']
    b=list(map(float,spec['BBOX'][0].split(',')));w=float(spec['WIDTH'][0]);hgt=float(spec['HEIGHT'][0])
    dx=3600*(b[2]-b[0])/w;dy=3600*(b[3]-b[1])/hgt
    assert abs(dx-dy)<1e-5
    scale=min([3,9],key=lambda x:abs(1./x-dx));assert abs(1./scale-dx)<.00001
    values.add(scale)
   grade='WMS_'+','.join(map(str,sorted(values)));scales[grade]+=1
  note=sorted(exposed[rkey])
  g,geo=geometry590(v)
  if isinstance(g,str):summary[g]+=1;continue
  other=alias(agency)in names
  short=2.<=g['km']<=10.
  summary['short'if short else 'other_length']+=1;grades[grade]+=1
  if not(short or not other or 'LiDAR-DTM-2020'in products or'DEM5A-z15'in products):continue
  rec=dict(key=rkey,sid=sid,raw=h,org=agency,alias=alias(agency),country=country,product=grade,original=v['来源类型'],group=v['组别或线路'],used_family=other,short=short,geometry=g,old_reference=note,links=len(linked))
  candidates.append(rec)
 assert sum(summary.values())==2752
 print('records',summary,'prior',prev,'products',grades,flush=True)
 print('short',Counter((q['product'],q['used_family'])for q in candidates if q['short']),flush=True)
 print('fresh',[(v['key'],v['product'],v['old_reference'],round(v['geometry']['km'],3))for v in candidates if not v['used_family']],flush=True)
 print('hk',[(v['key'],round(v['geometry']['km'],2),v['geometry']['segments'],round(v['geometry']['gap']))for v in candidates if v['country']=='中国香港'],flush=True)
 data=dict(stage=160,base=ROOT87,plan=PIN592,code=sha(N/'stock592.py'),catalog=pins,refs=history,summary=summary,prior=prev,products=grades,rows=candidates)
 file='已挂测绘反查592.json';put(file,data);print(sha(N/file),flush=True)
if __name__=='__main__':ledger()
~~~~~

## 早期/采集接续-593/receipt593.py

同文位置 后期/receipt593.py

原文 SHA-256 6b86bef18a3b203caf3e72825ddc44a6881eebc6fe8995f9735fd090f50073d0

~~~~~python
"""Require strictly additive links, identical resources and identical identities."""
from common87 import *
import sys,hashlib,json
from collections import Counter
def main(end):
 assert __debug__ and end==160
 new=False;number=593
 job=L/'terrain-20261227-593.collect.json'
 assert job.resolve()==job and sha(job)=='fe9d350df69ef585e9127d69440fe468052533b57182d1610244fc94256680ef'
 spec=load(job)['items']
 def verify(key,cols):
  sig=lambda x:tuple(x[k]for k in cols)
  curr=index87(key,end)
  before=index87(key,end-1)
  d={sig(x):x for x in curr};assert len(d)==len(curr)
  for x in before:assert d.pop(sig(x))==x
  print(key,len(before),len(d),flush=True)
  return d,curr
 cls,allc=verify('路线分类',['版本ID'])
 links,alls=verify('路线来源',['版本ID','来源编号'])
 raw,stock=verify('资源',['路径'])
 ref,_=verify('路线资源',['版本ID','资源路径'])
 assert len(cls)==len(links)==(3 if new else 0)
 assert len(raw)==0 and len(ref)==16
 index={r['路径']:r for r in stock}
 assets={};rows=[]
 for task in spec:
  k=task['来源编号'];s,=[r for r in alls if r['来源编号']==k]
  vid=s['版本ID'];r,=[q for q in allc if q['版本ID']==vid]
  assert (not new or (vid,)in cls)and r['年份']==task['年份'] and r['来源类型']==task['来源类型']
  assert s['下载地址']==task['下载地址'] and s['来源页']==task['来源页']
  path=r['目标路径'];fp=S.locate(path);assert fp.resolve()==fp
  assert r['SHA256']==sha(fp)==task['SHA256']==s['路线摘要']==index[path]['SHA256']
  if new:assert raw.pop((path,))==index[path]
  else:assert task['路线ID']==r['路线ID']
  known={}
  for a in task['独立测绘']:
   name=a.get('资源路径')
   if not name:
    name='/'.join(['其他数据源','独立测绘',a['地区'],a['发布机构'],a['产品'],a['批次'],'原件',Path(a['文件']).name])
    assert a['SHA256']==index[name]['SHA256']and a['来源']==index[name]['来源']and raw.pop((name,))==index[name]
   assert index[name]['类别']=='独立测绘' and name not in known
   known[name]=a['关联依据']
  count=Counter()
  for v,n in list(ref):
   if v!=vid:continue
   desc=ref.pop((v,n));src=index[n];count[src['类别']]+=1
   assert desc['路线摘要']==r['SHA256']and desc['资源摘要']==src['SHA256']==sha(S.locate(n))
   if src['类别']=='独立测绘':assert desc['依据']==known.pop(n)
   assets[n]=src['SHA256']
  assert not known and count['独立测绘']==len(task['独立测绘'])
  assert count['NASA']==count['JAXA']==int(new)
  rows.append(dict(key=k,id=vid,file=path,sha=sha(fp),links=dict(count)))
 assert not raw and not ref and len(assets)==11
 result=dict(job=sha(job),end=end,prior=end-1,rows=rows,assets=assets,code=sha(H/'receipt593.py'))
 name=f'路线核验{number}.json'
 if not (H/name).exists():write(name,result)
 assert load(H/name)==result
 print(sha(H/name))
if __name__=='__main__':main(int(sys.argv[1]))
~~~~~

## 早期/采集核查-20261225-02/overlap02.py

原文 SHA-256 e7e08dd313e56044c97b0a37de7234125addda4cdb4ac6b8d0c26b924568020c

~~~~~python
"""Collection QA only. Public intake and released routes, no labels or fitting."""
import hashlib,json,csv,io
from pathlib import Path
import numpy as np
from lxml import etree as ET
from scipy.spatial import cKDTree
base=Path(__file__).resolve().parent
root=base.parents[1] if base.parent.name=='高程研究' else Path('<local-path>')
lib=root/'路线原料库';data=lib/'数据';idx=data/'目录与索引'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_bytes())
def index(name):return list(map(json.loads,(idx/(name+'.jsonl')).read_text('utf8').splitlines()))
def geom(p):
 tree=ET.parse(str(p),ET.XMLParser(resolve_entities=False,no_network=True))
 rays=[]
 for seg in tree.findall('.//{*}trkseg')+tree.findall('.//{*}rte'):
  a=seg.findall('{*}trkpt')+seg.findall('{*}rtept')
  if len(a)>1:rays.append(np.array([(float(t.get('lon')),float(t.get('lat'))) for t in a]))
 assert rays,p.name
 segs=[]
 for v in rays:
  xy=np.radians(v);a,b=np.diff(xy,axis=0).T
  d=12742000*np.arcsin(np.sqrt(np.sin(b/2)**2+np.cos(xy[1:,1])*np.cos(xy[:-1,1])*np.sin(a/2)**2))
  for w in np.split(xy,np.flatnonzero(d>500)+1):
   if len(w)<2:continue
   a,b=np.diff(w,axis=0).T
   dist=np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(b/2)**2+np.cos(w[1:,1])*np.cos(w[:-1,1])*np.sin(a/2)**2)))]
   if dist[-1]<=0:continue
   t=np.linspace(0,dist[-1],1+max(1,round(dist[-1]/50)))
   x,y=[np.interp(t,dist,k) for k in w.T]
   segs.append((6371000*np.column_stack([np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]),t[1]))
 assert segs,p.name
 a=np.concatenate(rays)
 return segs,cKDTree(np.concatenate([v for v,_ in segs])),[*a.min(0),*a.max(0)]
def near(a,b):return a[0]<=b[2]+.002 and b[0]<=a[2]+.002 and a[1]<=b[3]+.002 and b[1]<=a[3]+.002
def measure(a,b):
 n=t=0;long=0.
 for seg,step in a[0]:
  ok=b[1].query(seg,distance_upper_bound=50.000001)[0]<=50.
  t+=ok.size;n+=int(ok.sum())
  runs=np.diff(np.flatnonzero(np.r_[True,~ok,True]))-1
  long=max(long,(runs.max()-1)*step)
 return n/t,long/1000
def main():
 assert sha(data/'SHA256SUMS.txt')=='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
 ids={x['原件摘要']:x['版本ID'] for f in ('交接02.json','交接03.json') for x in load(base/f)['路线']}
 fresh={};old={};tags={}
 for j,digest in enumerate(['d58ff4b6fb2cf38b5601889af49d7866a811014f181aa5efc1dce6ca59d746fa','cdc1ecdae74b3c285e46f9270d75514a04f7d49b1af7c67e5e78d2fdd6219f2e','cb1008f8b71555162f6a3625c9d992d662ea83a407cde2b390011e1440e4ab0d'],1):
  folder=lib/'待导入/采集任务'/f'terrain-20261225-{j:02d}';job=folder/'job.json';assert sha(job)==digest
  for r in load(job)['items']:
   p=folder/r['文件'];h=r['SHA256'];assert p.resolve()==p and p.parent==folder and sha(p)==h
   k=ids.get(h,r['来源编号'])
   tags[k]=r['来源编号']
   (old if j==1 else fresh)[k]=geom(p)
 assert len(fresh)==24
 box={r['版本ID']:r['包围盒'] for r in index('路线索引/几何信息')}
 for r in index('路线索引/路线分类'):
  k=r['版本ID']
  if r['来源类型'] not in ('赛事原版','公共步道','计时地图转GPX') or not any(near(a[2],box[k]) for a in fresh.values()):continue
  p=data/r['目标路径'];assert p.suffix.lower()=='.gpx' and sha(p)==r['SHA256']
  old[k]=geom(p);tags[k]=r['赛事或发布机构']+' '+r['组别或线路']
 logs=[]
 for k,a in fresh.items():
  for j,b in {**old,**fresh}.items():
   if k==j or (j in fresh and k>=j) or not near(a[2],b[2]):continue
   x,p=measure(a,b);y,q=measure(b,a)
   if max(x,y)<.01:continue
   state='双向近重复' if min(x,y)>=.9 else '同组' if max(x,y)>=.7 or (x>=.4 and p>=10) or (y>=.4 and q>=10) else '部分'
   logs.append(dict(本次=k,编号=tags[k],比对=j,来源=tags[j],范围='本次' if j in fresh else '既有',覆盖率=x,反向覆盖率=y,连续公里=p,反向连续公里=q,几何关系=state))
   if state!='部分':print(tags[k],tags[j],state,round(x,2),round(y,2))
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,list(logs[0]));w.writeheader();w.writerows(logs)
 out=base/'空间核查.csv';content=buf.getvalue().encode('utf-8-sig')
 if out.exists():assert out.read_bytes()==content
 else:
  with out.open('xb') as f:f.write(content)
 print('processed',len(fresh),len(old),len(logs))
if __name__=='__main__':main()
~~~~~

## 早期/采集核查-20261225-04/groups04.py

原文 SHA-256 bf57350138680b598635e4f2c80d7c5dbb874128ba444cfd9c80012508c326c9

~~~~~python
"""Conservative quarantine groups for ingestion QA. No elevation labels and no split assignment."""
from pathlib import Path
import csv,io,json,hashlib
W=Path(__file__).resolve().parent
T=W.parents[1] if W.parent.name=='高程研究' else Path('<local-path>')
P=T/'路线原料库/待导入/采集任务'
def build():
 jobs=[P/f'terrain-20261225-{i:02d}/job.json' for i in range(1,6)]
 s={a['来源编号']:a for f in jobs for a in json.loads(f.read_bytes())['items']}
 assert len(s)==37
 cells={i:{i} for i in s};old=set();direct=set()
 def together(i,j):
  if j not in cells:cells[j]={j}
  z=cells[i]|cells[j]
  for k in z:cells[k]=z
 events={}
 for i,r in s.items():
  if r['来源类型']=='赛事原版':together(i,events.setdefault(r['赛事或发布机构'],i))
 with (W/'空间核查04.csv').open(encoding='utf-8-sig') as f:
  for r in csv.DictReader(f):
   if r['几何关系']=='部分':continue
   a,b=r['本次'],r['比对']
   if r['范围']=='既有':old.add(b);direct.add(a)
   together(a,b)
 lines=[]
 for k in sorted(s):
  g=cells[k]
  lines.append(dict(来源编号=k,原件摘要=s[k]['SHA256'],临时组=min(g&s.keys()),组内原件=len(g&s.keys()),直接重合=int(k in direct),既有版本数=len(g&old),已有联系='|'.join(sorted(g&old)),状态='关联既有' if g&old else '待核独立性'))
 out=io.StringIO(newline='');writer=csv.DictWriter(out,lines[0].keys());writer.writeheader();writer.writerows(lines)
 f=W/'暂存分组04.csv';raw=out.getvalue().encode('utf-8-sig')
 if f.exists():assert raw==f.read_bytes()
 else:
  with f.open('xb') as o:o.write(raw)
 for status in ['关联既有','待核独立性']:
  part=[r for r in lines if r['状态']==status]
  print(status,len(part),sum(r['直接重合'] for r in part),len({r['临时组'] for r in part}))
 print('existing',len(old))
if __name__=='__main__':build()
~~~~~

## 早期/采集核查-20261225-04/overlap04.py

原文 SHA-256 98204e5f2c91ad5dbe95ac0fc4011df442266ac638da4d9baa967d01794e849c

~~~~~python
"""Collection QA only. Public intake and released routes, no labels or fitting."""
import hashlib,json,csv,io
from pathlib import Path
import numpy as np
from lxml import etree as ET
from scipy.spatial import cKDTree
base=Path(__file__).resolve().parent
root=base.parents[1] if base.parent.name=='高程研究' else Path('<local-path>')
lib=root/'路线原料库';data=lib/'数据';idx=data/'目录与索引'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_bytes())
def index(name):return list(map(json.loads,(idx/(name+'.jsonl')).read_text('utf8').splitlines()))
def geom(p):
 tree=ET.parse(str(p),ET.XMLParser(resolve_entities=False,no_network=True))
 rays=[]
 for seg in tree.findall('.//{*}trkseg')+tree.findall('.//{*}rte'):
  a=seg.findall('{*}trkpt')+seg.findall('{*}rtept')
  if len(a)>1:rays.append(np.array([(float(t.get('lon')),float(t.get('lat'))) for t in a]))
 assert rays,p.name
 segs=[]
 for v in rays:
  xy=np.radians(v);a,b=np.diff(xy,axis=0).T
  d=12742000*np.arcsin(np.sqrt(np.sin(b/2)**2+np.cos(xy[1:,1])*np.cos(xy[:-1,1])*np.sin(a/2)**2))
  for w in np.split(xy,np.flatnonzero(d>500)+1):
   if len(w)<2:continue
   a,b=np.diff(w,axis=0).T
   dist=np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(b/2)**2+np.cos(w[1:,1])*np.cos(w[:-1,1])*np.sin(a/2)**2)))]
   if dist[-1]<=0:continue
   t=np.linspace(0,dist[-1],1+max(1,round(dist[-1]/50)))
   x,y=[np.interp(t,dist,k) for k in w.T]
   segs.append((6371000*np.column_stack([np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]),t[1]))
 assert segs,p.name
 a=np.concatenate(rays)
 return segs,cKDTree(np.concatenate([v for v,_ in segs])),[*a.min(0),*a.max(0)]
def near(a,b):return a[0]<=b[2]+.002 and b[0]<=a[2]+.002 and a[1]<=b[3]+.002 and b[1]<=a[3]+.002
def measure(a,b):
 n=t=0;long=0.
 for seg,step in a[0]:
  ok=b[1].query(seg,distance_upper_bound=50.000001)[0]<=50.
  t+=ok.size;n+=int(ok.sum())
  runs=np.diff(np.flatnonzero(np.r_[True,~ok,True]))-1
  long=max(long,(runs.max()-1)*step)
 return n/t,long/1000
def main():
 assert sha(data/'SHA256SUMS.txt')=='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
 ids={}
 fresh={};old={};tags={}
 for j,digest in enumerate(['d58ff4b6fb2cf38b5601889af49d7866a811014f181aa5efc1dce6ca59d746fa','cdc1ecdae74b3c285e46f9270d75514a04f7d49b1af7c67e5e78d2fdd6219f2e','cb1008f8b71555162f6a3625c9d992d662ea83a407cde2b390011e1440e4ab0d','5ee8302b8fa49f690e93a61e21eaa6a1c58ac4ae0d52b0b03720d2fa03ea546e','6076fa2c19d1eac598f98bad3a4ccf8b1a3d487b6d0d7dbd0857dd1ec2d8cc90'],1):
  folder=lib/'待导入/采集任务'/f'terrain-20261225-{j:02d}';job=folder/'job.json';assert sha(job)==digest
  for r in load(job)['items']:
   p=folder/r['文件'];h=r['SHA256'];assert p.resolve()==p and p.parent==folder and sha(p)==h
   k=ids.get(h,r['来源编号'])
   tags[k]=r['来源编号']
   (fresh)[k]=geom(p)
 assert len(fresh)==37
 box={r['版本ID']:r['包围盒'] for r in index('路线索引/几何信息')}
 for r in index('路线索引/路线分类'):
  k=r['版本ID']
  if r['来源类型'] not in ('赛事原版','公共步道','计时地图转GPX') or not any(near(a[2],box[k]) for a in fresh.values()):continue
  p=data/r['目标路径'];assert p.suffix.lower()=='.gpx' and sha(p)==r['SHA256']
  old[k]=geom(p);tags[k]=r['赛事或发布机构']+' '+r['组别或线路']
 logs=[]
 for k,a in fresh.items():
  for j,b in {**old,**fresh}.items():
   if k==j or (j in fresh and k>=j) or not near(a[2],b[2]):continue
   x,p=measure(a,b);y,q=measure(b,a)
   if max(x,y)<.01:continue
   state='双向近重复' if min(x,y)>=.9 else '同组' if max(x,y)>=.7 or (x>=.4 and p>=10) or (y>=.4 and q>=10) else '部分'
   logs.append(dict(本次=k,编号=tags[k],比对=j,来源=tags[j],范围='本次' if j in fresh else '既有',覆盖率=x,反向覆盖率=y,连续公里=p,反向连续公里=q,几何关系=state))
   if state!='部分':print(tags[k],tags[j],state,round(x,2),round(y,2))
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,list(logs[0]));w.writeheader();w.writerows(logs)
 out=base/'空间核查04.csv';content=buf.getvalue().encode('utf-8-sig')
 if out.exists():assert out.read_bytes()==content
 else:
  with out.open('xb') as f:f.write(content)
 print('processed',len(fresh),len(old),len(logs))
if __name__=='__main__':main()
~~~~~

## 早期/采集核查-20261225-04/readback04.py

原文 SHA-256 7dd62a9d02c1933045edf75c3f02205bfb4e17e8768276798dbb274955c2c4cf

~~~~~python
from pathlib import Path
import hashlib,json,csv,collections
W=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(s):return json.loads((W/s).read_bytes())
def verify():
 if not __debug__:raise RuntimeError('保留断言')
 receipt=read('逐线关联与覆盖.json')
 routes=receipt['路线'];res=receipt['资源']
 assert len(routes)==len({r['版本ID'] for r in routes})==len({r['原件摘要'] for r in routes})==37
 assert all(r['测绘有效']==r['采样点']==r['NASA']==r['JAXA'] for r in routes)
 assert sum(r['采样点'] for r in routes)==133633 and sum(r['测绘关联'] for r in routes)==541
 assert collections.Counter(r['类别'] for r in res)==dict(独立测绘=295,JAXA=13,NASA=13)
 new=read('新增测绘收据04.json')
 byhash={x['SHA256']:x for x in res if x['类别']=='独立测绘'}
 assert len(new)==246 and all((byhash[x['摘要']]['来源'],byhash[x['摘要']]['字节数'])==(x['来源'],x['字节数']) for x in new)
 assert {r['原件摘要'] for r in routes if r['任务']>=4}=={r['原件摘要'] for r in read('新增原件及声明04.json')}
 with (W/'暂存分组04.csv').open(encoding='utf-8-sig') as f:groups=list(csv.DictReader(f))
 assert {r['原件摘要'] for r in routes}=={r['原件摘要'] for r in groups}
 assert len(set(r['临时组'] for r in groups))==22 and len(set(r['临时组'] for r in groups if r['状态']=='待核独立性'))==19
 for k,h in read('核查清单04.json').items():
  p=W/k;assert p.parent==W and p.resolve()==p and sha(p)==h,k
 print('PASS',len(routes),len(res),len(new))
if __name__=='__main__':verify()
~~~~~

## 早期/采集核查-20261225-04/verify04.py

原文 SHA-256 55ed43f60d2614d8d8397c52422027ce9076ed8be3ab0b620ffb2ea020fc67f1

~~~~~python
from pathlib import Path
import json,hashlib,csv,collections,os,stat
R=Path(__file__).resolve().parents[2] if Path(__file__).resolve().parent.parent.name=='高程研究' else Path('<local-path>')
D=R/'路线原料库/数据';I=D/'目录与索引'
B=R/'高程研究/1.5.0研究-01'
W=Path(__file__).resolve().parent
digest='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def jl(name):
 with (I/(name+'.jsonl')).open(encoding='utf8') as f:return list(map(json.loads,f))
def safe(p,root):
 if not p.is_relative_to(root) or p.resolve()!=p or p.is_symlink() or p.is_junction():raise ValueError(p)
def manifest():
 safe(D,R)
 if sha(D/'SHA256SUMS.txt')!=digest:raise ValueError('not the reviewed baseline')
 return {l[66:]:l[:64] for l in (D/'SHA256SUMS.txt').read_text('utf8').splitlines()}
def get(p):return json.loads(p.read_bytes())
def save(p,a):
 v=json.dumps(a,ensure_ascii=False,indent=1).encode()
 if p.exists():assert p.read_bytes()==v,p
 else:
  with p.open('xb') as f:f.write(v)
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

import sys,io,numpy as np
from PIL import Image
P=W/'survey04';J='DEM-z14';U='3DEP'
ST=D.parent/'待导入/暂存'/digest
def lastindex(key):
 seq=sorted(ST.glob('*/变更/目录与索引/*/'+key+'.jsonl'))
 f=seq[-1] if seq else next(I.glob('*/'+key+'.jsonl'))
 return list(map(json.loads,f.read_text('utf8').splitlines()))
def records():
 for i in range(1,6):
  no=f'{i:02d}'
  folder=D.parent/'待导入/采集任务'/('terrain-20261225-'+no)
  doc=get(folder/'job.json')['items']

  for r in doc:
   assert r['来源类型'] in ('公共步道','赛事原版') and r['已核对'] and r['SHA256']==sha(folder/r['文件'])
   prod=J if r['国家或地区']=='日本' else U

   yield i,folder,r,prod,None
def parse(prod,key,b):
 i,j=map(int,key.split('_'))
 if prod==J:
  import re
  assert 100000<len(b)<2200000 and re.fullmatch(rb'[0-9e.,\r\n\-]+',b)
  rows=b.splitlines();assert len(rows)==256 and all(row.count(b',')==255 for row in rows)
  a=np.fromstring(b','.join(rows).replace(b'e',b'nan'),dtype=float,sep=',').reshape(256,256)
 else:
  with Image.open(io.BytesIO(b)) as im:
   tag=im.tag_v2
   assert im.size==(512,512) and im.format=='TIFF' and im.mode=='F'
   assert np.allclose(tag[33550][:2],1/10800,atol=1e-10,rtol=0) and np.allclose(tag[33922][:6],[0,0,0,i*512/10800,(j+1)*512/10800,0],atol=1e-8,rtol=0)
   geo={k:v for k,o,n,v in zip(*[iter(tag[34735][4:])]*4) if o==0 and n==1}
   assert geo[2048]==4326 and geo.get(1025,1)==1,geo
   a=np.array(im,dtype=float)
   a[a<=-1e30]=np.nan
 assert np.isfinite(a).any() and np.nanmin(a)>-500 and np.nanmax(a)<6000
 return a
from lxml import etree as ET
from functools import lru_cache
def gridset(file,prod):
 tree=ET.parse(str(file),ET.XMLParser(no_network=True,resolve_entities=False))
 seg,=tree.findall('.//{*}trkseg')
 a=np.array([[float(t.get('lon')),float(t.get('lat'))] for t in seg.findall('{*}trkpt')])
 assert np.isfinite(a).all() and len(a)>2
 q=np.radians(a)
 lon,lat=np.diff(q,axis=0).T
 d=np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(lat/2)**2+np.cos(q[1:,1])*np.cos(q[:-1,1])*np.sin(lon/2)**2)))]
 assert np.diff(d).max()<=500
 t=np.linspace(0,d[-1],2*round(d[-1]/20)+1)
 x,y=[np.interp(t,d,k) for k in q.T]
 if prod==J:
  x=(x/np.pi+1)*.5*(256<<14)-.5;y=(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5;n=256
 else:
  x=np.degrees(x)*10800-.5;y=np.degrees(y)*10800-.5;n=512
 blocks={}
 for dx,dy in [(0,0),(0,1),(1,0),(1,1)]:
  i=np.floor(x).astype(int)+dx;j=np.floor(y).astype(int)+dy
  for ix,iy in sorted(set(zip(i//n,j//n))):
   z=(i//n==ix)&(j//n==iy)
   blocks.setdefault(f'{ix}_{iy}',[]).append((np.flatnonzero(z),j[z]%n if prod==J else n-1-j[z]%n,i[z]%n))
 return blocks,t,d[-1]/1000,a
def known():
 stock={}
 for r in lastindex('资源'):
  prod=r.get('产品')
  if prod not in (U,J) or r['类别']!='独立测绘':continue
  p=Path(r['路径'])
  if p.suffix.lower() not in ('.txt','.csv','.tif'):continue
  key=p.stem.removeprefix(prod+'_')
  import re
  if not re.fullmatch(r'-?\d+_\d+',key):continue
  if prod==U and 'size=512%2C512' not in r['来源']:continue
  if prod==J and '/xyz/dem/14/' not in r['来源']:continue
  if (prod,key) in stock:assert stock[prod,key]['SHA256']==r['SHA256']
  stock[prod,key]=r
 return stock
def locate(s):
 for sub in reversed(sorted(ST.glob('*/变更'))):
  f=sub/s
  if f.is_file():safe(f,sub);return f
 f=D/s;safe(f,D);assert f.is_file();return f
@lru_cache(160)
def decoded(prod,k,f,h):
 assert sha(f)==h
 return parse(prod,k,f.read_bytes())
def calc(file,prod,stock,local):
 blocks,t,km,a=gridset(file,prod);valid=np.ones(len(t),bool);files=[];miss=[]
 for k,z in blocks.items():
  r=stock.get((prod,k))
  if r:
   src=locate(r['路径']);h=r['SHA256'];address=r['来源'];saved=r['路径']
  else:
   miss.append(k)
   for mask,_,_ in z:valid[mask]=False
   continue
  arr=decoded(prod,k,src,h)
  for mask,iy,ix in z:valid[mask]&=np.isfinite(arr[iy,ix])
  files.append(dict(key=k,sha=h,url=address,path=saved))
 return dict(samples=len(t),valid=int(valid.sum()),km=km,missing=miss,required=len(blocks),files=files,cells=sorted(set(map(tuple,np.floor(a).astype(int).tolist()))))
@lru_cache(6)
def raster(path,h,p,x,y,nd):
 f=locate(path);assert h==sha(f);s=int(p=='NASA')
 with Image.open(f) as im:
  assert im.format=='TIFF' and im.size==(3600+s,)*2
  t=im.tag_v2;dx,dy=t[33550][:2];i,j,_,a,c,_=t[33922]
  geo={k:v for k,o,n,v in zip(*[iter(t[34735][4:])]*4) if o==0 and n==1}
  assert geo[2048]==4326 and geo[1025]==1+s and t[258]==(16,) and t[339]==(2,)
  assert abs(dx-1/3600)<1e-10 and abs(dy-1/3600)<1e-10 and abs(a-i*dx-x)<1e-8 and abs(c+j*dy-y-1)<1e-8
  assert int(float(t.get(42113,-32768)))==nd
  return np.asarray(im,dtype=np.int16)
def dem_valid(f,curves,tiles):
 _,t,km,a=gridset(f,J)
 q=np.radians(a);lon,lat=np.diff(q,axis=0).T
 d=np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(lat/2)**2+np.cos(q[1:,1])*np.cos(q[:-1,1])*np.sin(lon/2)**2)))]
 x,y=[np.interp(t,d,v) for v in a.T]
 counts={}
 for prod in ['JAXA','NASA']:
  ok=np.ones(len(x),bool);s=int(prod=='NASA')
  assert set(map(tuple,np.floor(a).astype(int)))=={c[1:] for c in curves if c[0]==prod}
  for dx,dy in [(0,0),(0,1),(1,0),(1,1)]:
   col=np.floor(x*3600-(1-s)*.5).astype(int)+dx
   row=np.floor(y*3600-(1-s)*.5).astype(int)+dy
   for i,j in sorted(set(zip(col//3600,row//3600))):
    m=(col//3600==i)&(row//3600==j)
    k=prod,int(i),int(j)
    if k not in tiles:ok[m]=False;continue
    r=tiles[k];nd=r['无效值']
    assert r['像元配准']==('PixelIsPoint' if s else 'PixelIsArea') and r['坐标参考']=='EPSG:4326'
    z=raster(r['路径'],r['SHA256'],*k,nd)
    v=z[3599+s-row[m]%3600,col[m]%3600]
    ok[m]&=(v!=nd)&(v>=-1000)&(v<=10000)
  counts[prod]=int(ok.sum())
 return counts
def audit():
 if not __debug__:raise SystemExit('需保留断言')
 manifest()
 revs={r['版本ID']:r for r in lastindex('路线分类')}
 byid=collections.defaultdict(list)
 for r in lastindex('路线来源'):byid[r['来源编号']].append(r)
 links=collections.defaultdict(list)
 for r in lastindex('路线资源'):links[r['版本ID']].append(r)
 evidence={r['版本ID']:r for r in lastindex('运动证据')}
 segs=collections.defaultdict(list)
 for r in lastindex('轨迹分段'):segs[r['版本ID']].append(r)
 resources={r['路径']:r for r in lastindex('资源')}
 tiles={(r['类别'],r['西南角经度'],r['西南角纬度']):r for r in resources.values() if r['类别'] in ('NASA','JAXA')}
 stock=known();old={r['来源编号']:r['版本ID'] for r in map(json.loads,(ST/'000003/变更/目录与索引/来源记录/路线来源.jsonl').read_text('utf8').splitlines())}
 routes=[];allres=set()
 for n,d,r,p,_ in records():
  code=r['来源编号']
  if not byid[code] and 'test' in sys.argv:continue
  src,=byid[code];vid=src['版本ID'];v=revs[vid];f=locate(v['目标路径'])
  if n<4:assert old[code]==vid
  assert sha(f)==r['SHA256']==v['SHA256']==resources[v['目标路径']]['SHA256']==src['路线摘要']
  assert all(src[k]==r[k] for k in ['来源页','下载地址']) and v['来源类型']==r['来源类型'] and (v['运动类型'] or '')==(r['运动类型'] or '') and v['年份']==r['年份']
  assert r['证据']==evidence[vid]['证据']
  part,=segs[vid]
  assert part['点数']==len(gridset(f,p)[-1])
  used=links[vid];paths={a['资源路径'] for a in used}
  assert all(a['资源摘要']==resources[a['资源路径']]['SHA256'] and a['路线摘要']==r['SHA256'] for a in used)
  curves={k for k,z in tiles.items() if z['路径'] in paths}
  cov=dem_valid(f,curves,tiles)
  q=calc(f,p,stock,False)
  needed={x['path'] for x in q['files']}
  refs={u for u in paths if resources[u]['类别']=='独立测绘'}
  if 'test' not in sys.argv:assert q['samples']==q['valid'] and refs==needed and len(used)==len(paths) and not q['missing'],(code,len(refs),len(needed))
  allres.update(paths)
  routes.append(dict(任务=n,来源编号=code,版本ID=vid,来源类型=r['来源类型'],国家或地区=r['国家或地区'],原件摘要=r['SHA256'],距离公里=q['km'],原始点数=part['点数'],采样点=q['samples'],测绘有效=q['valid'],测绘关联=len(refs),整度关联=len(curves),**cov,资源路径=sorted(paths)))
  if len(refs)!=len(needed) or any(k!=q['samples'] for k in cov.values()):print(code,len(refs),len(needed),cov,q['samples'])
 ids={r['版本ID'] for r in routes}
 assert not any(r['版本ID'] in ids for r in lastindex('图幅缺项'))
 print('routes',len(routes),'km',round(sum(a['距离公里'] for a in routes),2),'resources',collections.Counter(resources[v]['类别'] for v in allres))
 print({k:sum(a[k] for a in routes) for k in ['采样点','测绘有效','测绘关联','整度关联','JAXA','NASA']})
 if 'test' in sys.argv:return
 assert len(routes)==len(ids)==37
 jobs={f'{n:02d}':sha(D.parent/f'待导入/采集任务/terrain-20261225-{n:02d}/job.json') for n in range(1,9)}
 receipt=dict(正式基线=digest,任务摘要=jobs,路线=routes,资源=[{k:resources[u][k] for k in ['类别','来源','路径','SHA256','字节数']} for u in sorted(allres)])
 save(W/'逐线关联与覆盖.json',receipt)
if __name__=='__main__':audit()
~~~~~

## 早期/首轮试验/adaptive.py

原文 SHA-256 55e9f0b7e9abcf4b6519fc95d269b0af2c6932e7c7e4ccdb1d282ddf318f2ad2

~~~~~python
from study import *
from scipy.ndimage import gaussian_filter1d
def features(y):
 # relative multiscale variation at ~20 m per sample, no labels
 v=lambda z:np.abs(np.diff(z)).sum()
 wig=[v(y)]+[v(gaussian_filter1d(y,sigma,mode='nearest')) for sigma in (1.,3.,9.)]
 return np.log([max(wig[2],1)/(20*(len(y)-1)),*[max(x,1)/max(z,1) for x,z in zip(wig,wig[1:])]])
def folds(pred,metrics,mask,keys):
 all_scores=np.log1p(np.max(abs(pred[0]-ref[:,None])/tol[:,None],axis=2))
 groups=np.unique(events)
 out=[]
 for i in range(len(rows)):
  train=mask[i];classes=np.unique(events[train]);assert not train[i] and len(classes)>4
  prior=np.mean([all_scores[train&(events==e)].mean(0) for e in classes],axis=0)
  fixed=prior.argmin()
  std=metrics[0,train].std(axis=0).clip(min=.03)
  estimates=[]
  for phase in range(2):
   dist=np.linalg.norm((metrics[0]-metrics[phase,i])/std,axis=1)
   nearest=[min(np.where(train&(events==e))[0],key=lambda j:dist[j]) for e in classes]
   nearest=sorted(nearest,key=lambda j:dist[j])[:4]
   assert train[nearest].all() and len(set(events[nearest]))==4
   estimates.append((.75*all_scores[nearest].mean(0)+.25*prior).argmin())
  for method,k,k1 in [('固定',fixed,fixed),('相似地形',*estimates)]:
   pred0,pred1=pred[0,i,k],pred[1,i,k1]
   err=abs(pred0-ref[i]);delta=abs(pred0-pred1).max()
   out.append([method,i,events[i],rows[i]['编号'],'/'.join(keys[k]),'/'.join(keys[k1]),*ref[i],*pred0,float((err/tol[i]).max()),float((100*err/ref[i]).max()),float(err.max()),float(delta)])
 return out
allrows=[];profiles=np.load('profiles.npz')
for s,name in enumerate(names):
 m=np.load(name+'.npz');pred=m['pred'];keys=m['keys']
 assert len(keys)==45
 mask=events[:,None]!=events[None,:]
 metrics=np.array([[features(profiles[f'p{i}_{s}_{p}']) for i in range(len(rows))] for p in [0,1]])
 for mode in ['赛事','香港合并']:
  if mode=='香港合并':
   h=np.array(['香港' in e for e in events])
   mask=mask&~(h[:,None]&h[None,:])
  out=folds(pred,metrics,mask,keys)
  allrows.extend([[name,mode]+r for r in out])
  for method in ['固定','相似地形']:
   a=[r for r in out if r[0]==method]
   ratio,pc,ab,delta=np.array([r[-4:] for r in a]).T
   print(name,mode,method,sum(ratio<=1),np.round([np.median(pc),np.percentile(pc,90),np.median(ab),np.percentile(ab,90),np.percentile(delta,90),max(delta)],1),sum(r[4]!=r[5] for r in a),collections.Counter(r[4] for r in a).most_common(3))
   if mode=='赛事':print('worst',[(r[3],round(r[-2]),r[4]) for r in sorted(a,key=lambda r:-r[-2])[:3]])
with open('adaptive.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('DEM 分组 选择 序号 赛事 赛道 原相位参数 变相位参数 官方上 官方下 预测上 预测下 容差倍数 最大相对误差百分比 最大绝对误差米 相位变化米'.split());w.writerows(allrows)
~~~~~

## 早期/首轮试验/blend.py

原文 SHA-256 312ebeeb13c79c8923fea3ecdd2cef81d0eee33f6aba18d396954b2d94105f46

~~~~~python
from study import *
import adaptive as ad
def weights(v):
 a=np.exp(v-np.max(v))
 return a/a.sum()
allrows=[]
for s,name in enumerate(names):
 m=np.load(name+'.npz');pred=m['pred'];keys=m['keys']
 profiles=np.load('profiles.npz')
 features=np.array([[ad.features(profiles[f'p{i}_{s}_{p}']) for i in range(len(rows))] for p in [0,1]])
 losses=np.log1p(np.max(abs(pred[0]-ref[:,None])/tol[:,None],axis=2))
 for mode in ['赛事','香港合并']:
  events2=np.array(['香港' if '香港' in e and mode=='香港合并' else e for e in events])
  for typ in ['固定软组合','地形软组合']:
   result=[]
   for i,r in enumerate(rows):
    mask=events2!=events2[i]
    train=losses[mask]
    group=events[mask];count=collections.Counter(group)
    logbase=-np.log([count[x] for x in group])
    std=features[0,mask].std(axis=0).clip(min=.03)
    pair=[]
    for p in [0,1]:
     dist2=np.sum(((features[0,mask]-features[p,i])/std)**2,axis=1)
     prior=weights(logbase)
     routew=prior if typ=='固定软组合' else .25*prior+.75*weights(logbase-dist2/2)
     w=weights(-(routew@train)/.1)
     val=w@pred[p,i]
     assert abs(val[0]-val[1]-pred[p,i,0,0]+pred[p,i,0,1])<1e-6
     pair.append(val)
    a,b=pair;err=abs(a-ref[i]);delta=abs(a-b).max()
    record=[name,mode,typ,i,events[i],r['编号'],*ref[i],*a,*b,float((err/tol[i]).max()),float((100*err/ref[i]).max()),float(err.max()),float(delta)]
    result.append(record);allrows.append(record)
   ratio,pc,ab,delta=np.array([r[-4:] for r in result]).T
   print('blend',name,mode,typ,sum(ratio<=1),np.round([np.median(pc),np.percentile(pc,90),np.median(ab),np.percentile(ab,90),np.percentile(delta,90),max(delta)],1))
   if name=='NASADEM' and mode=='赛事':print([r[8:12] for r in result if r[5]=='mount-yun_100k-2026'])
with open('blend.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('DEM 分组 选择 序号 赛事 赛道 官方上 官方下 预测上 预测下 改相位上 改相位下 容差倍数 最大相对误差百分比 最大绝对误差米 相位变化米'.split());w.writerows(allrows)
~~~~~

## 早期/首轮试验/prepare.py

原文 SHA-256 ac314c781dd70a5544447194e0d3d838fa92ee3a75043b565ac8fdd52eca4ad6

~~~~~python
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,functools
from lxml import etree
base=Path(__file__).resolve().parent.parent
d=base.parent
grid=d/'elevation-fit-grid-20261224-084526.npz'
index=base/'清单'/'首批511快照'/'index.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dataset():
 g=np.load(grid)
 db={Path(x['文件']).name:x for x in json.loads(index.read_text(encoding='utf8')) if x['范围']=='主表'}
 sel=[i for i,k in enumerate(g['files']) if k in db and np.isfinite(g['pred'][:,i,1:]).all()]
 rows=[db[k] for k in g['files'][sel]]
 assert len(rows)==41 and list(g['sources'])==['GPX','JAXA','NASA']
 return rows,sel,g
dirs=[base/'aw3d30-v3.2',base/'nasadem-hgt-v001']
proof={}
@functools.lru_cache(maxsize=6)
def tile(s,x,y):
 p=dirs[s]/f'aw_{x}_{y}.tif'
 h=sha(p)
 assert h==Path(str(p)+'.sha256').read_text().strip().split()[0]
 proof[p.relative_to(d).as_posix()]=h
 with Image.open(p) as im:
  t=im.tag_v2
  assert im.size==(3600+s,3600+s) and t[33922][3:5]==(x,y+1)
  assert np.allclose(t[33550][:2],1/3600) and (1025,0,1,1+s) in list(zip(*[iter(t[34735][4:])]*4))
  assert int(t[42113]) in (-9999,-32768)
  return np.array(im,dtype=np.int16)
def points(s,i,j):
 a,b=i//3600,j//3600
 out=np.empty(len(i))
 for x,y in np.unique(np.stack((a,b),axis=1),axis=0):
  z=(a==x)&(b==y)
  out[z]=tile(s,int(x),int(y))[3599+s-j[z]%3600,i[z]%3600]
 assert out.min()>-1000 and out.max()<9000
 return out
def sample(s,x,y):
 u,v=x*3600-(1-s)*.5,y*3600-(1-s)*.5
 i,j=np.floor(u).astype(int),np.floor(v).astype(int)
 out=np.zeros(len(i))
 for a in [0,1]:
  for b in [0,1]:
   out+=points(s,i+a,j+b)*(1-np.abs(u-i-a))*(1-np.abs(v-j-b))
 return out
def line(r):
 p=d/r['文件'];assert sha(p)==r['sha256']
 doc=etree.parse(str(p)); segs=doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte')
 assert len(segs)==1
 xy=np.array([(float(z.get('lon')),float(z.get('lat'))) for z in segs[0] if z.tag.endswith(('trkpt','rtept'))])
 assert len(xy)==r['点数']
 lon,lat=np.radians(xy.T)
 step=12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2))
 z=np.r_[True,step>0];return np.r_[0,step.cumsum()][z],xy[z]
if __name__=='__main__':
 rows,_,_=dataset();data={}
 for i,r in enumerate(rows):
  dist,xy=line(r);length=dist[-1]
  n=round(length/20)
  for phase,f in enumerate([0,.5]):
   t=np.r_[0,np.arange(1-f,n,1)*length/n,length]
   x,y=[np.interp(t,dist,v) for v in xy.T]
   for s in (0,1):
    data[f'p{i}_{s}_{phase}']=sample(s,x,y)
 np.savez_compressed('profiles.npz',**data)
 Path('input.json').write_text(json.dumps(dict(grid=sha(grid),index=sha(index),profiles=sha(Path('profiles.npz')),tiles=proof,rows=rows),ensure_ascii=False,indent=2),encoding='utf8')
 print(len(rows),len(proof))
~~~~~

## 早期/首轮试验/study.py

原文 SHA-256 5422fad5bd68f4eef55a31ba7096c5aa9b09b9c2be477b4fdac574b59049c335

~~~~~python
from prepare import *
import csv,collections
from scipy.signal import savgol_coeffs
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
def calc(y):
 net=y[-1]-y[0];out={}
 def add(f,n,v):
  assert v>=abs(net)-1.e-7
  out[f,n]=[(v+net)/2,(v-net)/2]
 def smooth(w):
  k=len(w)//2
  a=np.convolve(np.pad(y,k,mode='reflect',reflect_type='odd'),w,'valid')
  a[0]=y[0];a[-1]=y[-1]
  return a
 add('raw','none',abs(np.diff(y)).sum())
 for n in [3,5,7,9,11,15,21,31,41]:
  w=np.bartlett(n+2)[1:-1];a=smooth(w/w.sum())
  add('triangle',str(n),abs(np.diff(a)).sum())
  if n>=5:add('SG',str(n),abs(np.diff(smooth(savgol_coeffs(n,2)))).sum())
  if n not in (3,7,15):continue
  for h in [2,5,10]:
   add('combo',f'{n}pt+{h}m',tube(a.tolist(),h/2))
 l=y.tolist()
 for h in [1,2,3,4,5,7,10,15,20]:
  add('tube',str(h/2),tube(l,h/2))
  add('turns',str(h),(turns(l,h)+turns(l[::-1],h))/2)
 return out
def test():
 for y in [np.ones(120),np.linspace(-12,18,111),np.linspace(70,-4,200)]:
  for v in calc(y).values():assert np.allclose(v,np.maximum([y[-1]-y[0],y[0]-y[-1]],0),atol=1e-6)
 a=np.random.default_rng(41).normal(size=500)*5
 for k,v in calc(a).items():assert np.allclose(v,calc(a[::-1])[k][::-1])
 assert tube([0,8,0,8,0],2)==20 and turns([0,8,0,8,0],3)==32
rows,sel,g=dataset()
meta=json.loads(Path('input.json').read_text(encoding='utf8'))
assert meta['rows']==rows and meta['grid']==sha(grid) and meta['profiles']==sha(Path('profiles.npz'))
ref=np.array([[r['官方累计爬升米'],r['官方累计下降米']] for r in rows])
tol=np.clip(ref*.03,10,100)
events=np.array([r['赛事'] for r in rows])
names=['JAXA','NASADEM']
def evaluate(src,pred,keys,phase=None):
 loss=np.max(abs(pred-ref[:,None,:])/tol[:,None,:],axis=2)
 groups=np.unique(events)
 # Equal event weights, optimize mean log(1+normalized worst error)
 scores=np.array([np.log1p(loss[events==e]).mean(0) for e in groups])
 result=[]
 for family in dict.fromkeys(k[0] for k in keys):
  ids=np.where(np.array([k[0] for k in keys])==family)[0]
  best=np.array([ids[np.argmin(scores[groups!=e][:,ids].mean(0))] for e in events])
  val=pred[np.arange(len(rows)),best]
  delta=val-ref
  worst=abs(delta).max(1)
  perc=100*(abs(delta)/ref).max(1)
  ratio=np.max(abs(delta)/tol,axis=1)
  drift=np.max(abs(phase[np.arange(len(rows)),best]-val),axis=1) if phase is not None else np.full(len(rows),np.nan)
  print(family,int(sum(ratio<=1)),round(np.median(perc),2),round(np.percentile(perc,90),2),round(np.median(worst),1),round(np.percentile(worst,90),1),round(np.percentile(drift,90),1),int(sum(loss[:,ids].min(1)<=1)))
  for i,r in enumerate(rows):
   result.append([src,family,r['编号'],events[i],keys[best[i]][1],*ref[i],*val[i],ratio[i],perc[i],worst[i],drift[i]])
 return result
if __name__=='__main__':
 test()
 allrows=[]
 for s,src in enumerate(names):
  print(src,'pass med% p90% medM p90M drift90 oracle',flush=True)
  methods=g['methods']
  keys=[('old-'+str(m),str(step)+'m/'+str(v)) for step,m,v in zip(g['steps'],methods,g['parameters'])]
  prior=g['pred'][:,sel,s+1,:].transpose(1,0,2)
  allrows+=evaluate(src,prior,keys)
  allrows+=evaluate(src,prior,[('all518','/'.join(k)) for k in keys])
  data=np.load('profiles.npz');results=[]
  for phase in [0,1]:
   b=[calc(data[f'p{i}_{s}_{phase}']) for i in range(len(rows))]
   keys=list(b[0]);results.append(np.array([list(z.values()) for z in b]))
  np.savez_compressed(src+'.npz',pred=results,keys=keys)
  allrows+=evaluate(src,results[0],keys,results[1])
 with open('scores.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow('DEM 方法 赛道 赛事 留一参数 官方上 官方下 预测上 预测下 容差倍数 最大相对误差百分比 最大绝对误差米 相位变化米'.split());w.writerows(allrows)
~~~~~
