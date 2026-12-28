# 早期研究与原料接入 · 13

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-135/forward107.py

同文位置 后期/forward107.py

原文 SHA-256 4931c3b37c325478f2159771d4ce73ac108a5b8a59f50936551955fe2a567de2

~~~~~python
"""Pre-register both source-only outputs before any new BEV supervision is scored."""
from space107 import *
from control102 import params102,S102,ready102
from engine63 import correction63
from profile66 import totals66,half66
L102='11bfacc3ee4df4a92470c081b315c76c488767bf2f6fb536a2d133842e110b79'
def cases107(lock):
 assert __debug__ and sha(H/'奥地利空间107.json')==lock
 x=load(H/'奥地利空间107.json')
 assert x['protocol']==P107 and x['parts']==FREE107 and x['route_count']==16 and x['history']==2329 and x['windows']==95942
 for k,h in x['files'].items():assert sha(H/k)==h,k
 pk={r['key']:r for r in read(H/'奥地利隔离107.csv')}
 assert len(pk)==16
 for k,r in pk.items():
  j=int(r['fold']);assert j==-1 or j in x['groups'][r['group']] and 0<=j<10
 return pk
def forecast107(lock):
 cases=cases107(lock);ready102(L102)
 _,entries,pool,links=state150(77)
 weights={'权重冻结102.json':L102}
 models={}
 for j in sorted({int(r['fold'])for r in cases.values()if int(r['fold'])>=0}):
  models[j]={}
  for s in S102:
   f=load(fixed87(15,f'冻结65s{s}.json'));assert f['space']==sha(H/'空间冻结65.json')
   name=f'局部65s{s}_{j}.json';h=sha(fixed87(15,name))
   assert f['models'][name]==h;weights[name]=h
   for tag in ['L','A']:models[j][tag+str(s)]=params102(j,s,tag)
 plan=dict(space=lock,stage=77,weights=weights,code={k:sha(H/k)for k in ['forward107.py','common87.py','engine63.py','control102.py','profile66.py']})
 reports={}
 for lab in ['JAXA','NASA']:
  data={};log=[];used={};extra=[]
  for k,r,src,pp,km,xy in lines247():
   case=cases[k];p=pp[::2];sid=r['版本ID'];j=int(case['fold'])
   assert r==entries[sid] and sid==case['version'] and r['SHA256']==case['sha']
   assert abs(km-float(case['km']))<1.e-6 and not exclusion68(pp).any()
   sel={}
   for v in links[sid]:
    item=pool[v['资源路径']]
    if item['类别']!=lab:continue
    assert v['资源摘要']==item['SHA256'] and v['路线摘要']==case['sha']
    sel[item['路径']]=item
   assert sel
   d=lib.Reader(sel,lab);h,bad=lib.field(p,d)
   if d.gaps:
    for key in sorted(d.gaps):
     sw=tuple(map(int,key.split(',')))
     t=[x for x in pool.values()if x['类别']==lab and (x.get('西南角经度'),x.get('西南角纬度'))==sw]
     assert len(t)<=1
     if t:sel[t[0]['路径']]=t[0];extra.append(dict(source=lab,key=k,path=t[0]['路径'],tile=key))
    d=lib.Reader(sel,lab);h,bad=lib.field(p,d)
   for name in d.used:
    u=sel[name];assert u['类别']==lab and u['SHA256']==sha(S.locate(name));used[name]=u['SHA256']
   ok=not bad and not d.gaps and np.isfinite(h).all()
   reverse=0.;total=0
   if ok and j>=0 and not case['reason']:
    def pred(p,h):
     y=lib.rc.prior(p,h,km,lib.weights)[0]
     return dict(base=y,**{tag:correction63(p,h[:9],y,km,params)for tag,params in models[j].items()})
    normal=pred(p,h);drev=lib.Reader(sel,lab);z,m=lib.field(p[::-1],drev)
    assert m==0 and not drev.gaps and np.allclose(h,z[:,::-1],rtol=0,atol=1.e-7)
    back=pred(p[::-1],z)
    for tag,y in normal.items():
     t=back[tag][::-1];u=totals66(y,km*1000);v=totals66(t,km*1000)
     reverse=max(reverse,max(abs(t-y)),max(abs(u-v)))
     assert reverse<1.e-5 and np.isfinite(y).all() and max(abs(y[[0,-1]]-h[0,[0,-1]]))<1.e-6 and half66(y)<=half66(h[0])+1.e-6
     assert u[2]>=km*1000-1.e-6 and abs(u[0]-u[1]-y[-1]+y[0])<1.e-6
     data[tag+'_'+k]=y;total+=1
   log.append(dict(key=k,version=sid,dem=lab,fold=j,n=len(p),km=km,predictions=total,peak=reverse,valid=int(ok),bad=int(bad),gaps='/'.join(sorted(d.gaps))))
  assert len(log)==16
  names=[lab+'奥地利剖面107.npz',lab+'奥地利核对107.csv']
  np.savez(H/names[0],**data);save(names[1],log)
  f=H/(lab+'奥地利冻结107.json');report=dict(plan=plan,dem=lab,files={n:sha(H/n)for n in names},assets=used,extra=extra,n=len(data))
  if not f.exists():write(f.name,report)
  assert load(f)==report
  reports[lab]=sha(f)
  print(lab,len(log),len(data),max(r['peak']for r in log),len(extra),[r['key']for r in log if not r['valid']],reports[lab],flush=True)
 f=H/'奥地利双源107.json';doc=dict(plan=plan,reports=reports)
 if not f.exists():write(f.name,doc)
 assert load(f)==doc
 print('frozen',sha(f))
if __name__=='__main__':forecast107(sys.argv[1])
~~~~~

## 早期/采集接续-135/geo307.py

同文位置 后期/geo307.py

原文 SHA-256 0985662ca4042f5844fd8d171b63a80d3d30214ebde3d25374ba58e11f3d0a29

~~~~~python
"""Local inventory check on original hiking files, retaining KML."""
from common87 import *
from hok305 import guides305,raw305,validate305,ET,evidence305,later
def verify307():
 rec={r['key']:r for r in map(json.loads,(H/'北海道下载305_a.jsonl').read_text('utf8').splitlines())}
 labels=guides305();assert len(rec)==len(labels)==12
 for row in labels:
  k=row['key'];f=raw305(row);h=validate305(row,f.read_bytes())
  assert rec[k]['code']==200 and h==rec[k]['sha']==sha(f)
  assert all(rec[k][key]==v for key,v in row.items())
  xml=ET.fromstring(f.read_bytes())
  if f.suffix=='.gpx':
   trk,=xml.findall('.//{*}trkseg');pts=trk.findall('{*}trkpt')
   xy=np.array([(v.get('lon'),v.get('lat'))for v in pts],float)
   title=xml.findtext('.//{*}trk/{*}name')
  else:
   assert f.suffix=='.kml' and k=='hw-rakko-dake'and not xml.findall('.//{*}Track')
   line,=xml.findall('.//{*}LineString')
   xy=np.array([v.split(',')[:2]for v in line.findtext('{*}coordinates').split()],float)
   title,=[t.findtext('{*}name')for t in xml.findall('.//{*}Placemark') if t.findall('.//{*}LineString')]
  assert 'Hokkaido' in title and len(xy)>4 and np.isfinite(xy).all()
  assert (xy>[139,41]).all() and (xy<[146,46]).all() and not exclusion68(xy).any()
  yield dict(row,sha=h,title_raw=title),xy
def geometry307(xy):
 dist=lib.single.dist(xy);v=np.diff(dist)
 if v.max()>500 or dist[-1]<=0:raise ValueError('gap')
 n=np.maximum(1,np.ceil(v/10).astype(int));idx=np.repeat(np.arange(len(n)),n)
 dt=(np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n))/n[idx]
 ext=np.vstack([xy[:-1][idx]+np.diff(xy,axis=0)[idx]*dt[:,None],xy[-1]])
 d=lib.single.dist(ext);L=d[-1]
 points=np.stack([np.interp(np.linspace(0,L,2*round(L/20)+1),d,t)for t in ext.T],axis=1)
 return points,L/1000.
def keys307(p):
 u=set()
 def tile(a,b):
  u.add(f'{a}_{b}');return np.zeros((256,256))
 lib.raster(p,'JP',tile)
 return sorted(u)
def plan307():
 seen={r['SHA256']for r in index87('路线分类',104)}
 ids={r['来源编号']for r in index87('路线来源',104)}
 available={a:t for (s,a),t in registry87(104).items()if s=='JP'}
 sat={(r['类别'],int(r['西南角经度']),int(r['西南角纬度'])) for r in index87('资源',104)if r['类别']in ('JAXA','NASA')}
 inputs=[];required=defaultdict(list);missing=set()
 for r,xy in verify307():
  assert r['key']not in ids and r['sha'] not in seen
  seen.add(r['sha']);ids.add(r['key'])
  maxstep=max(np.diff(lib.single.dist(xy)));tiles=[];km=lib.single.dist(xy)[-1]/1000
  cells=sorted({(int(a),int(b))for a,b in np.floor(xy)})
  for lab in ['JAXA','NASA']:
   missing.update((lab,*pair)for pair in cells if(lab,*pair)not in sat)
  if maxstep<=500:
   pts,km=geometry307(xy);tiles=keys307(pts)
   if r['file'].endswith('.gpx'):
    q,x=lib.points(raw305(r));assert np.array_equal(q,pts)and x==km
   for j in tiles:required[j].append(r['key'])
  inputs.append(dict(**r,km=km,vertices=len(xy),maxgap=maxstep,gsi=tiles,cells=cells))
  print(r['key'][3:19],len(xy),round(km,2),round(maxstep),len(tiles),cells)
 plan=dict(version='1.0.0',code={k:sha(H/k)for k in ['hok305.py','geo307.py','北海道下载305_a.jsonl','common87.py']},items=inputs,required=dict(sorted(required.items())),inventory={t:available[t]for t in sorted(required) if t in available},pairs=sorted(missing))
 print('GSI',len(required),'reuse',len(plan['inventory']),'missing satellite',len(missing))
 write('北海道补图307.json',plan);print(sha(H/'北海道补图307.json'))
if __name__=='__main__':plan307()
~~~~~

## 早期/采集接续-135/geodirect200.py

同文位置 后期/geodirect200.py

原文 SHA-256 baa8d227817432c548ea7462689e90062f222cd884204c127e351260365f4628

~~~~~python
"""Revisit missing catalogues using the official home links. No private APIs or requests past robots/disallow."""
from fetch40 import *
from index170 import group170
from urllib.parse import urlsplit,urljoin
from concurrent.futures import ThreadPoolExecutor
def later(n):
 assert type(n)==int and 200<=n<400
 g=T/('terrain-20261226-'+str(n));assert g.resolve()==g and g.parent==T and not g.is_junction()
 return g
def sites200():
 reg=load(H/'供给查询199.json');lookup={}
 for i,s in enumerate([10,16,31,35,4,58,61,63,64,68,69,75]):
  doc=reg[f'g{s}'];path=group170(199)/doc['file'];assert path.resolve()==path and sha(path)==doc['sha']
  a=path.read_text('utf8',errors='replace').replace('\\/','/')
  opts=set(re.findall(r'https://[a-zA-Z0-9.-]+/api/v2',a))
  if s==69:opts={u for u in opts if 'parc-monts-ardeche' in u}
  assert len(opts)==1,(s,opts)
  api,=opts
  assert not any(api==load(f).get('host')and 'index.json'in load(f).get('doc',{})for f in H.glob('目录*.json'))
  lookup[200+i]=dict(home=doc['url'],slot=s,page=doc['sha'],host=api)
 return lookup
def inspect200(n,entry):
 host=entry['host'];g=later(n)
 urls={host+'/trek_practice/?format=json':'practice.json',host+'/trek/?format=json&page_size=1000&fields=id,name,practice,departure_geom,length_2d,gpx,updated_at':'index.json'}
 rec=dict(entry,folder=g.name,doc={},stages=[])
 try:
  s=requests.Session();s.auth=lambda x:x
  robot='https://'+urlsplit(host).hostname+'/robots.txt'
  z=s.get(robot,allow_redirects=False,timeout=(16,38))
  rec['stages'].append(['robots',z.status_code])
  if z.status_code in (200,404):
   bot=rp.RobotFileParser();bot.parse(z.text.splitlines()if z.status_code==200 else [])
   for u,name in urls.items():
    if not bot.can_fetch('*',u):rec['stages'].append([name,'disallowed']);break
    time.sleep(max(5,bot.crawl_delay('*')or 0))
    with s.get(u,allow_redirects=False,stream=True,timeout=(16,60))as q:
     rec['stages'].append([name,q.status_code])
     if q.status_code!=200:break
     b=q.raw.read(9000001,decode_content=True)
     assert len(b)<9000001
     a=json.loads(b);assert type(a.get('results'))==list and type(a.get('count'))==int
    g.mkdir(exist_ok=True)
    f=file(g,name)
    if not f.exists():
     with f.open('xb')as w:w.write(b)
    assert f.read_bytes()==b
    rec['doc'][name]=dict(url=u,sha=sha(f),count=a['count'],n=len(a['results']))
 except Exception as x:rec['stop']=type(x).__name__
 print(n,entry['slot'],rec['stages'],rec.get('stop',''),rec['doc'].get('index.json',{}).get('n',0),flush=True)
 write(f'独立区目录{n}.json',rec)
if __name__=='__main__':
 sites=sites200();assert len(set(v['host']for v in sites.values()))==len(sites)
 with ThreadPoolExecutor(3)as pool:list(pool.map(lambda n:inspect200(n,sites[n]),sites))
~~~~~

## 早期/采集接续-135/grade94.py

同文位置 后期/grade94.py

原文 SHA-256 3612bdbcb72604235a228d1eec4384d75ecb1721c9f4cd7560a4781ffbb8ddac

~~~~~python
"""Read verified published raster cells only after both inference files are sealed. No official height or signal fitting."""
from forward93 import *
from grade90 import diagnostic,details90
from contextlib import ExitStack
LOCK93='4b46490e164534a83aa4aee9bbd790ca9553756fa8ea430088397691e617a11a'
def frozen94():
 f=H/'香港双源冻结93.json';assert sha(f)==LOCK93
 doc=load(f);assert doc['space']==S93 and doc['script']==sha(H/'forward93.py')
 g=H/'香港回放方案93.json';assert sha(g)==doc['plan']
 plan=load(g)
 for k,h in plan['scripts'].items():assert sha(H/k)==h
 for k,h in doc['files'].items():
  assert sha(H/k)==h
  x=load(H/k);assert x['plan']==sha(g)
  for v,y in x['files'].items():assert sha(H/v)==y
 return plan['tags']
def check94(last,lock,groups):
 f=H/f'香港回查{last}.json';assert sha(f)==lock
 doc=load(f)
 assert doc['last']==last and doc['central']==ROOT87 and doc['script']==sha(H/'hkreceipt150.py')and doc['summary']==sha(f.with_suffix('.csv'))
 assert set(v['key']for v in doc['inputs'])<=set(groups)
 return doc
def report94(last,lock):
 tags=frozen94()
 groups={r['key']:r for r in checkspace93()}
 doc=check94(last,lock,groups)
 feat=planned149()[3]
 samples=[];scores=[];rawdata={};extra=[]
 def render(key,lab,p,km,h,obs,v,table):
  r=groups[key];z=lib.ref(obs,80)
  level=lib.classify(km,z)
  meta=dict(key=key,group=r['group'],source='香港',level=level,km=km)
  tr=lib.blocks(z,50)
  q=dict(r=meta,km=km,z=z,truth=tr,y=v[0])
  assert len(z)==2*len(p)-1 and np.isfinite(z).all()
  for name,pred in zip(tags,v,strict=True):
   s=diagnostic(q,pred,name,'香港',0 if not name.startswith('all')and name!='base'else -1)
   t=table[key,name];assert max(abs(s[k]-float(t[k]))for k in ['up','down','km'])<1.e-6
   assert abs(s['pred3_km']-float(t['km3']))<1.e-6 and s['pred3_km']>=km-1.e-7
   scores.append(dict(**s,**details90(pred,q),dem=lab,hist=int(r['linked']),legacyfamily=int(r['legacy_family']),reverse=float(t['reverse'])))
  if lab=='JAXA':
   rawdata['z_'+key]=obs;rawdata['p_'+key]=p;rawdata['h_'+key]=h
   rawdata['y_'+key]=v[0]
 def offset94(pts,km,refs,key,main):
  center=xy149(pts);t=direction(lib.ref(main,80));dev=[]
  for u,v in [(1,0),(-1,0),(0,1),(0,-1)]:
   xy=wgs149(center+np.array([u,v]))
   tiles=needs149(xy);miss=set(tiles)-set(refs)
   delta=a=b=None;bad=0
   if not miss:
    alt=coverage149(xy,{k:refs[k]for k in tiles},True)
    bad=int((~np.isfinite(alt)).sum())
    if not bad:
     a,b=direction(lib.ref(alt,80))
     delta=float(np.abs(t-[a,b]).max());dev.append(delta)
   extra.append(dict(key=key,east=u,north=v,missing=len(miss),nodata=bad,up=a,down=b,change=delta))
  return len(dev),max(dev)if len(dev)==4 else None
 with ExitStack()as stack:
  labs=['JAXA','NASA'];pred={};tables={}
  for lab in labs:
   stem=lab+'香港原线93'
   pred[lab]=stack.enter_context(np.load(H/(stem+'.npz'),allow_pickle=False))
   tables[lab]={(v['key'],v['tag']):v for v in read(H/(stem+'.csv'))}
  for row in doc['inputs']:
   k=row['key'];r=groups[k]
   assert sha(S.locate(row['raw']))==row['hash']==r['sha']
   f=feat[row['official']];xy,err,sign=kml149(S.locate(row['raw']),f);pts,km=pts149(xy)
   assert len(pts)==row['samples']and abs(r['km']-km)<1e-7
   refs={t:(S.locate(path),doc['assets'][path]['SHA256'])for t,path in row['tiles'].items()}
   raw=coverage149(pts,refs,True)
   gaps=int((~np.isfinite(raw)).sum())
   assert gaps==row['gaps']and not row['missing']
   status=('no_ground'if gaps else 'duplicate'if not r['keep']else 'eligible')
   level='';count=0;change=None
   if status=='eligible':
    level=lib.classify(km,lib.ref(raw,80))
    count,change=offset94(pts,km,refs,k,raw)
    for lab in labs:
     arc=pred[lab];p=arc['p_'+k]
     np.testing.assert_array_equal(p,pts[::2])
     render(k,lab,p,km,arc['h_'+k],raw,arc[k],tables[lab])
   samples.append(dict(key=k,group=r['group'],km=km,points=len(raw),gaps=gaps,duplicate=r['duplicate'],status=status,level=level,linked=int(r['linked']),legacyfamily=int(r['legacy_family']),offsets=count,offset_m=change,declared_raw=f['properties']['MEASURE_LEN']))
 assert len(scores)==84*sum(v['status']=='eligible'for v in samples)
 stem=f'香港监督94_{last}';keys=[]
 for a,b in [('准入',samples),('定位',extra),('评分',scores)]:
  if not b:continue
  name=stem+a+'.csv';save(name,b);keys.append(name)
 np.savez(H/(stem+'.npz'),**rawdata);keys.append(stem+'.npz')
 out=dict(script=sha(H/'grade94.py'),source=lock,plan=LOCK93,last=last,files={k:sha(H/k)for k in keys})
 write(stem+'.json',out)
 print(last,len(samples),Counter(r['status']for r in samples),Counter(r['level']for r in samples),len(scores),sha(H/(stem+'.json')))
if __name__=='__main__':report94(int(sys.argv[1]),sys.argv[2])
~~~~~

## 早期/采集接续-135/grid272.py

同文位置 后期/grid272.py

原文 SHA-256 c07b85f5cbb332fe99b398515ec1d17f3f92c8b4f62be1df795fd36afab10721

~~~~~python
"""Map local walking lines to LINZ published ground sheet IDs, never transmit the route."""
from extract269 import *
from austria247 import pyproj
from common87 import exclusion68
SOURCE269='1cdbb1da3ad6a144e95e964acf61ed1eb3434af95d24bbf98bc41ab7dcba8da8'
NZTM=pyproj.Transformer.from_crs(4326,2193,always_xy=True,allow_ballpark=False)
ALPH='ABCDEFGHJKLMNPQRSTUVWXYZ'
def num272(r):return ALPH.index(r[0])*len(ALPH)+ALPH.index(r[1])
def dims272(key):
 m=re.fullmatch(r'([A-Z]{2})([0-9]{2})_10000_0([1-5])0([1-5])',key);assert m,key
 band,ix,y,x=m.groups()
 w=988000+int(ix)*24000+(int(x)-1)*4800
 n=5874000-(num272(band)-num272('BC'))*36000-(int(y)-1)*7200
 return w,n
def code272(w,n):
 col,x=divmod(int(w)-988000,24000);row,y=divmod(5874000-int(n),36000)
 a,b=divmod(num272('BC')+row,len(ALPH))
 name=f'{ALPH[a]}{ALPH[b]}{col:02d}_10000_0{y//7200+1}0{x//4800+1}'
 assert dims272(name)==(w,n)
 return name
def check272(name,v):
 xy=np.asarray(v['geometry']['coordinates'][0]);assert xy.ndim==2 and xy.shape[1]==2 and len(xy)>=5
 pts=np.column_stack(NZTM.transform(*xy.T,errcheck=True))
 w,n=dims272(name);delta=max(np.abs(np.r_[pts.min(0),pts.max(0)]-[w,n-7200,w+4800,n]))
 assert delta<.1,(name,delta,pts.min(0),w,n)
 return delta
def lines272():
 assert sha(H/'新加提取269.csv')==SOURCE269
 for row in read(H/'新加提取269.csv'):
  if not row['key'].startswith('TE'):continue
  path=later(int(row['task']))/row['local']
  assert path.resolve()==path and sha(path)==row['sha']
  p,km=lib.points(path)
  assert abs(km-float(row['km']))<1.e-7 and not exclusion68(p).any()
  yield row['key'],p,km,path
 sources={r['版本ID']:r for r in index87('路线来源',101)}
 for row in index87('路线分类',101):
  u=sources[row['版本ID']]
  if '/tarawera/Races/'not in (u.get('下载地址')or ''):continue
  assert row['来源类型']=='赛事原版'and row['国家或地区']=='新西兰'
  path=S.locate(row['目标路径']);assert sha(path)==row['SHA256']==u['路线摘要']
  try:p,km=lib.points(path)
  except ValueError as err:
   assert '最大点距超过 500' in str(err) and u['来源编号']in ('utmb_2026_tarawera_t-102','utmb_2026_tarawera_t-miler')
   continue
  assert not exclusion68(p).any()
  yield 'TAR_'+u['来源编号'],p,km,path
def cells272(p):
 x,y=NZTM.transform(*p.T,errcheck=True)
 assert np.min(x)>900000 and np.max(x)<2400000 and np.min(y)>4700000 and np.max(y)<6400000
 i=np.floor(x-.5).astype('int64');j=np.floor(y-.5).astype('int64')
 west=988000;top=5874000
 for dx in [0,1]:
  for dy in [0,1]:
   u=i+dx;v=j+dy;w=west+((u-west)//4800)*4800;n=top-((top-1-v)//7200)*7200
   yield w,n,u-w,n-1-v,x-i-.5,y-j-.5,dx,dy
def sheets272(p):
 grid=set()
 for w,n,*_ in cells272(p):grid.update(zip(w.tolist(),n.tolist()))
 return sorted(code272(w,n)for w,n in grid)
def plan272():
 for f in later(267).glob('sheet_*.json'):check272(f.stem[6:],load(f))
 surveys={}
 for f in later(266).glob('collection_*.json'):
  n=int(f.stem.split('_')[-1]);d,items=collections267(n)
  assert any('licensor'in q['roles'] for q in d.get('providers',[])),n
  surveys[n]=items
 lines=[]
 for key,p,km,path in lines272():
  names=sheets272(p)
  possible={j:sum(q in items for q in names)for j,items in surveys.items()}
  full=sorted(k for k,v in possible.items()if v==len(names))
  best=max(possible,key=possible.get)
  lines.append(dict(key=key,km=km,sha=sha(path),n=len(p),sheets=','.join(names),size=len(names),full=','.join(map(str,full)),best=best if possible[best]else'',possible=possible[best]))
 assert len(lines)==37,len(lines)
 for x in sorted(lines,key=lambda x:x['km']):
  if x['km']<16.5 or x['key'].startswith('TAR_'):print(x['key'],round(x['km'],1),x['size'],x['full'] or '-',x['best'],x['possible'],flush=True)
 print('coverage',len(lines),sum(bool(r['full'])for r in lines),NZTM.accuracy,flush=True)
 save('新西兰图幅272.csv',lines)
if __name__=='__main__':plan272()
~~~~~

## 早期/采集接续-135/gsi307.py

同文位置 后期/gsi307.py

原文 SHA-256 6034b33085f1d646757e55d136c94ec0e2521dd0ee16ef4ce886cc456ef3ae1f

~~~~~python
"""GSI Japan ground tiles, published at z14. Only named tiles, byte-preserving text."""
from assets288 import *
from geo307 import verify307
GP307='a267e3b0fb26f71f9ea74e08f9d7bc75c0590a6428805dced9259c3f75b0a503'
def items307():
 f=H/'北海道补图307.json';assert sha(f)==GP307
 q=load(f)
 assert all(sha(H/k)==v for k,v in q['code'].items()) and len(q['required'])==53 and not q['inventory']
 owners={r['key']:r['task']for r,xy in verify307()}
 out=[]
 for t,ids in q['required'].items():
  a,b=map(int,t.split('_'));assert 14550<a<14850 and 5900<b<6130
  u=f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{a}/{b}.txt'
  name='DEM-z14_'+t+'.bin';n=min(owners[k]for k in ids)
  assert asset68(dict(路径=name,产品='DEM-z14',来源=u))==t
  out.append(dict(batch=n,src='JP',tag=t,url=u,file=name))
 return sorted(out,key=lambda u:(u['batch'],u['tag']))
def fetch307(src,name):
 q=[v for v in items307()if v['src']==src and not path288(v['batch'],v['file']).exists()]
 assert re.fullmatch('[a-z0-9]+',name)
 log=H/f'北海道测绘307_{src}_{name}.jsonl';assert log.resolve().parent==H and not log.exists()
 print('tiles',src,len(q),flush=True)
 if not q:return
 url=urljoin(q[0]['url'],'/robots.txt');ses=requests.Session();ses.auth=lambda x:x
 with ses.get(url,allow_redirects=False,timeout=(15,60))as resp:
  print(src,'rules',resp.status_code,flush=True)
  if resp.status_code not in (200,404):return
  bot=rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.status_code==200 and '<html'not in resp.text.lower()else [])
 assert all(bot.can_fetch('*',v['url']) and urljoin(v['url'],'/robots.txt')==url for v in q)
 for v in q:
  time.sleep(max(9.,bot.crawl_delay('*')or 0.))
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
 if len(sys.argv)>1:fetch307('JP',sys.argv[1])
 else:print(Counter(v['batch']for v in items307()))
~~~~~

## 早期/采集接续-135/hforward136.py

同文位置 后期/hforward136.py

原文 SHA-256 6d78ee2ed1e471f37475e2599f6a2b6f5d040d36bfe389d7b5c4b9d4396d6a79

~~~~~python
"""Isolated Japan-holdout, no labels, first freeze both sources for all 12."""
from hspace136 import *
from forward135 import locked134,models135,tags135,profile134
SP136='50a0d213a5ae4fae247f580080a343f6abc3d654e591c16663a01287f992e936'
F136=10
TAGS136=TAGS124+tags135()
def checked136():
 assert __debug__ and sha(H/'北海道空间136.json')==SP136
 doc=load(H/'北海道空间136.json');assert doc['independent']and doc['fold']==F136
 for k,h in doc['files'].items():assert sha(H/k)==h
 assert load(fixed87(15,'空间冻结65.json'))['splits'][F136]['area']=='日本'
 checked124()
 inp=read(H/'北海道隔离136.csv');assert len(inp)==12 and not any(v['repeat']for v in inp)
 return {v['key']:v for v in inp}
def model136():
 weights={};checks={}
 for s in S102:
  u=f'局部65s{s}_{F136}.json';r=load(fixed87(15,f'冻结65s{s}.json'))
  assert r['space']==sha(H/'空间冻结65.json')and r['models'][u]==sha(fixed87(15,u))
  checks[u]=r['models'][u];weights[f'65s{s}']=params102(F136,s,'L')
 for t in TAGS124[4:]:
  weights[t]=direct124(F136,t)
  for name in (f'网络冻结{t}.json',f'参数{t}_{F136}.json',f'参数{t}_{F136}.npz'):checks[name]=sha(fixed87(15,name))
 assert set(weights)==set(TAGS124[1:]) and len(TAGS124)==22
 return weights,checks
def infer136(p,km,d,model):
 weights,spatial=model
 base=infer124(p,km,d,weights)
 h,gaps=lib.field(p,d);assert not gaps and not d.gaps
 pred=[profile134(p,h[:9],km,w,arm)for arm,w in spatial.values()]
 return np.vstack((base,*pred))
def main136(stage,cohort,lock):
 cases=checked136();params=locked134(lock);old,proof=model136();model=old,models135(F136)
 assert len(TAGS136)==28 and list(model[1])==tags135()
 sources,records,pool,links=state150(stage)
 lines={k:(p,km,h)for k,h,p,km,xy,n in lines136() if str(n)==cohort}
 desired=sorted(lines);assert len(desired)=={'305':7,'306':5}[cohort]
 plan=dict(lock=SP136,stage=stage,cohort=cohort,tags=TAGS136,fold=F136,weights=proof,new=lock,code={k:sha(H/k)for k in ['hforward136.py','predict71.py','control102.py','engine63.py','profile66.py','profile67.py','windows68.py','hspace136.py','nzforward124.py','profile134.py','tube132.cpp','forward135.py']})
 reports={}
 for lab in ['JAXA','NASA']:
  arrays={};log=[];used={}
  for k in desired:
   pp,km,f=lines[k];r=cases[k];p=pp[::2]
   sid=sources[k]['版本ID'];entry=records[sid]
   assert r['source']==f==entry['SHA256']==sha(S.locate(entry['目标路径']))
   assert entry['国家或地区']=='日本' and not exclusion68(pp).any()
   allsup={x['路径']:x for x in pool.values()if x['类别']==lab}
   registered=set()
   for ref in links[sid]:
    name=ref['资源路径']
    if name not in allsup:continue
    assert ref['资源摘要']==allsup[name]['SHA256']and ref['路线摘要']==r['source']
    registered.add(name)
   d=lib.Reader(allsup,lab);peak=0.;valid=0;reason=''
   try:
    z=infer136(p,km,d,model)
   except ArithmeticError as err:
    if str(err)not in ['incomplete underlying DEM','incomplete local surface']:raise
    reason=str(err)
   else:
    assert registered and not d.gaps
    rev=infer136(p[::-1],km,d,model)
    assert z.shape==rev.shape==(28,len(p))
    for pos,tag in enumerate(TAGS136):
     x=z[pos];y=rev[pos,::-1]
     u,v=totals66(x,km*1000),totals66(y,km*1000)
     peak=max(peak,float(max(abs(x-y))),float(max(abs(u-v))))
     assert u[2]>=km*1000-1.e-6 and abs(u[0]-u[1]-x[-1]+x[0])<1.e-6 and peak<1.e-5,(k,tag,peak)
    arrays[k]=z;valid=1
   for name in d.used:
    h=allsup[name]['SHA256'];assert sha(S.locate(name))==h
    used[name]=h
   log.append(dict(key=k,version=sid,source=r['source'],km=km,n=len(p),valid=valid,reverse=peak,reason=reason,gaps='/'.join(sorted(d.gaps)),extra=';'.join(sorted(set(d.used)-registered))))
   if valid:print(lab,k,len(p),peak,flush=True)
   else:print(lab,k,reason,log[-1]['gaps'],flush=True)
  files=[f'{lab}北海道剖面136_{cohort}.npz',f'{lab}北海道覆盖136_{cohort}.csv']
  np.savez(H/files[0],**arrays);save(files[1],log)
  reports[lab]=dict(files={k:sha(H/k)for k in files},assets=used,n=len(arrays)*len(TAGS136))
 doc=dict(plan=plan,reports=reports)
 f=H/f'北海道两源136_{cohort}.json';write(f.name,doc)
 print('frozen',cohort,sha(f))
if __name__=='__main__':main136(int(sys.argv[1]),sys.argv[2],sys.argv[3])
~~~~~

## 早期/采集接续-135/hkfast150.py

同文位置 后期/hkfast150.py

原文 SHA-256 b3fa84b0a176831cccc6227964fadc2c1e4d3c8fb46b08b317f1c8691a3dab0c

~~~~~python
"""Previous CEDD public acquisition used eight passive downloads. 5 s global launch spacing and site rules, progress in study only."""
from hktile149 import *
def gettiles150(at,label,lim=0):
 pending,reg=open149(at)
 if lim:pending=pending[:lim]
 print('need',len(pending),Counter(x[0]for x in pending),flush=True)
 if not pending:return
 log=H/f'香港网格{label}.jsonl'
 assert not log.exists()and re.fullmatch('[a-z0-9_-]+',label)
 for n in at:input146(n).mkdir(exist_ok=True)
 s=requests.Session();s.auth=lambda r:r
 resp=s.get('https://bulkdata.csdi.gov.hk/robots.txt',allow_redirects=False,timeout=(12,30))
 if resp.status_code not in (200,404):print('rules',resp.status_code,flush=True);return
 bot=rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.status_code==200 and '<html'not in resp.text.lower()else [])
 assert all(bot.can_fetch('*',u)for _,_,u,_ in pending)
 stop=threading.Event();local=threading.local();mx=threading.Lock();gate=threading.Lock();last=time.monotonic();delay=max(5.0,bot.crawl_delay('*')or 0.)
 def one(x):
  nonlocal last
  n,k,u,dest=x
  if not hasattr(local,'ses'):
   local.ses=requests.Session();local.ses.auth=lambda r:r
  for attempt in range(2):
   with gate:
    if stop.is_set():return 'halt'
    time.sleep(max(0.,delay+last-time.monotonic()))
    last=time.monotonic()
   before=time.monotonic();err='';h='';size=0
   try:
    with local.ses.get(u,allow_redirects=False,stream=True,timeout=(12,65))as r:
     if r.status_code in [401,403,429]:stop.set()
     if r.status_code!=200:raise ValueError('HTTP '+str(r.status_code))
     body=io.BytesIO();milestone=1048576
     for chunk in r.iter_content(chunk_size=65536):
      if stop.is_set():return 'halt'
      body.write(chunk)
      if body.tell()>=25000000:raise ValueError('large file')
      if body.tell()>=milestone:
       with mx:
        with (H/f'香港传输{label}.jsonl').open('a',encoding='utf8')as prog:prog.write(json.dumps(dict(n=n,tile=k,bytes=body.tell(),seconds=round(time.monotonic()-before,2)))+'\n')
       milestone+=1048576
     raw=body.getvalue()
    arr=raster149(raw,reg[k]);size=len(raw)
    assert dest.resolve()==dest
    with dest.open('xb')as f:f.write(raw)
    h=sha(dest);assert h==hashlib.sha256(raw).hexdigest()
   except Exception as exc:
    err=type(exc).__name__+(' '+str(exc)[:34]if isinstance(exc,ValueError)else'')
   with mx:
    with log.open('a',encoding='utf8')as fp:fp.write(json.dumps(dict(batch=n,tile=k,url=u,sha=h,bytes=size,attempt=attempt+1,error=err,seconds=round(time.monotonic()-before,2)))+'\n')
   if not err:return 'ok'
   if stop.is_set()or err.startswith(('Assertion','FileExists','ValueError HTTP 404')):break
   if not attempt:time.sleep(4.)
  print(k,err,flush=True)
  return err
 c=Counter()
 with ThreadPoolExecutor(max_workers=8)as pool:
  for i,(q,r) in enumerate(zip(pending,pool.map(one,pending),strict=True)):
   c[r]+=1
   if (i+1)%20==0:print(q[0],i+1,dict(c),flush=True)
 print('done',dict(c))
if __name__=='__main__':gettiles150([int(v)for v in sys.argv[2:]],sys.argv[1])
~~~~~

## 早期/采集接续-135/hkpolicy149.py

同文位置 后期/hkpolicy149.py

原文 SHA-256 0973152dfcfdffe4cb128a13d00166f5c194421e3ecda85157d3761bfe81bc84

~~~~~python
"""Check published crawl timing and access for the fixed government product only."""
from public125 import *
u='https://bulkdata.csdi.gov.hk'
s=requests.Session();s.auth=lambda a:a
with s.get(u+'/robots.txt',timeout=(10,25),allow_redirects=False) as res:
 p=rp.RobotFileParser();p.parse(res.text.splitlines() if res.status_code==200 and '<html' not in res.text.lower() else [])
 print(res.status_code,p.crawl_delay('*'),p.request_rate('*'),p.can_fetch('*',u+'/cedd/lidar/2020dtm/'),len(res.content))
~~~~~

## 早期/采集接续-135/hok301.py

同文位置 后期/hok301.py

原文 SHA-256 d7ef81c4bfd2e3293d8544ea3a2062ef3bc6dfd997a62f320dd1607d9fc32419

~~~~~python
"""Check selected public hiking guides linked from Hokkaido Wilds."""
from follow298 import *
import re
def hk301(n,k):
 meta=web.load(web.H/f'供给查询{n}.json')[k]
 p=later(n)/meta['file'];assert web.sha(p)==meta['sha']
 base=meta['url'];assert urlsplit(base).hostname=='hokkaidowilds.org'
 doc=html.fromstring(p.read_bytes())
 return sorted(set(urljoin(base,v)for v in doc.xpath('//a/@href')))
def choices301():
 links=hk301(298,'hike')
 hike=[v for v in links if re.fullmatch('https://hokkaidowilds[.]org/hiking/[a-z0-9-]+',v)and not any(k in v for k in ('snowshoeing','backpacking','grand-traverse'))]
 area=[v for v in links if re.fullmatch('https://hokkaidowilds[.]org/region/[a-z0-9-]+',v)]
 assert len(hike)==9 and len(area)==7
 return {301:hike[0:2]+hike[4:5],302:area,303:hike[2:4]+hike[5:]}
def send301(num,urls):
 assert len(set(urls))==len(urls)and 0<len(urls)<=25
 batch={'item%02d'%i:u for i,u in enumerate(urls)}
 assert not (web.H/f'供给查询{num}.json').exists() and not later(num).exists()
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.browse134(num,batch)
if __name__=='__main__':
 choices=choices301()
 for n in map(int,sys.argv[1:]):send301(n,choices[n])
~~~~~

## 早期/采集接续-135/hok305.py

同文位置 后期/hok305.py

原文 SHA-256 0574ae14f7fff1f27273a93fe3ecc3c069dff2141bd98f784b268a5fb062f94a

~~~~~python
"""Original public Hokkaido Wilds files linked from individual hiking guides. No format conversion."""
from hok301 import *
import requests,time,urllib.robotparser as rp,hashlib,json
from xml.etree import ElementTree as ET
from common87 import H,load,sha,save,write
PAGES305={298:'849e559567f3b4336738e1c83a6126b5255f3e7f578aa2f2069a7bbf9afeef9f',301:'4d09d851341c52fa3a7a7e4bdbb449af0441ed65744d1870fc697d8473d85248',303:'5f582be3053a22412b7e54b40fe226af75b2171ade7d54342244eb681c63c6b2',304:'7e39902121d80281fc05f1963470b3b8946594a0d11a657e8296ba24b90bd6f0'}
HOME305='https://hokkaidowilds.org/'
def evidence305(n,k):
 f=H/f'供给查询{n}.json';assert sha(f)==PAGES305[n]
 meta=load(f)[k];q=later(n)/meta['file'];assert q.resolve()==q and q.is_file()and sha(q)==meta['sha']
 h=html.fromstring(q.read_bytes())
 for node in h.xpath('//script|//style|//noscript'):node.drop_tree()
 return meta,h,' '.join(h.text_content().split())
def guides305():
 credit,_,s=evidence305(298,'credit')
 assert credit['url']==HOME305+'hokkaido-wilds-attribution-guide' and 'Creative Commons Attribution-ShareAlike 4.0' in s
 rows=[]
 for n in (301,303,304):
  for k in load(H/f'供给查询{n}.json'):
   r,h,v=evidence305(n,k);page=r['url'];slug=page.split('/')[-1]
   assert page==HOME305+'hiking/'+slug and re.fullmatch('[a-z0-9-]+',slug)
   title,=[' '.join(a.text_content().split())for a in h.xpath('//h1')];assert title
   pub,={a.get('href')for a in h.xpath('//a[@href]')if ' '.join(a.text_content().split())=='GPX'}
   standard,={a.get('href')for a in h.xpath('//a[@href]')if ' '.join(a.text_content().split())=='KML'}
   author,={' '.join(a.text_content().split()) for a in h.xpath('//a[@href]') if '/author/'in a.get('href')and a.text_content().strip()}
   assert 'CC BY-SA'in v and 'Hokkaido Hiking'in v and 'https://creativecommons.org/licenses/by-sa/4.0/'in h.xpath('//a/@href')
   assert author in v and 'by '+author in v
   match=re.search(r'([0-9.]+)kmDistance [0-9.]+hrs?Time ([0-9.]+)mAscent',v);assert match,(slug,v[v.find('Distance')-19:v.find('Distance')+85])
   is_kml=pub.endswith('.kml');assert is_kml==(slug=='rakko-dake')
   u=standard if is_kml else pub
   assert re.fullmatch(r'https://hokkaidowilds[.]org/wp-content/uploads/20[0-9]{2}/[0-9]{2}/[-a-zA-Z0-9_]+[.](gpx|kml)',u),u
   assert u in {a.get('href')for a in h.xpath('//a[@href]')if 'route file download'in a.text_content()}
   task=305 if float(match[1])<=10 else 306
   rows.append(dict(task=task,key='hw-'+slug,n=n,k=k,page=page,sha_page=r['sha'],title=title,credit=author,license=credit['url'],src=u,declared=match[0],km_pub=float(match[1]),up_pub=float(match[2]),file=u.split('/')[-1]))
 assert len(rows)==len({r['src']for r in rows})==12
 return sorted(rows,key=lambda r:(r['km_pub'],r['key']))
def raw305(r):
 root=later(r['task']);f=root/r['file'];assert f.resolve()==f and f.parent==root
 return f
def validate305(r,b):
 assert 500<len(b)<=8000000 and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
 xml=ET.fromstring(b);ext=r['file'].split('.')[-1]
 assert xml.tag.split('}')[-1].lower()==ext and ext in ('kml','gpx')
 if ext=='gpx':
  assert len(xml.findall('.//{*}trkpt'))+len(xml.findall('.//{*}rtept'))>=4
 else:assert xml.findall('.//{*}LineString')or xml.findall('.//{*}Track')
 return hashlib.sha256(b).hexdigest()
def fetch305(label):
 plan=guides305()
 assert re.fullmatch('[a-z]+',label)
 log=H/f'北海道下载305_{label}.jsonl';assert not log.exists()
 ses=requests.Session();ses.auth=lambda x:x
 with ses.get(HOME305+'robots.txt',timeout=(12,30),allow_redirects=False)as r:
  if r.status_code not in (200,404):print(r.status_code);return
  bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
 for rec in plan:
  dst=raw305(rec);u=rec['src'];code=0;info=dict(rec)
  if dst.exists():assert validate305(rec,dst.read_bytes())==sha(dst);continue
  if not bot.can_fetch('*',u):print('restricted',rec['key']);break
  time.sleep(max(6.,bot.crawl_delay('*')or 0))
  try:
   with ses.get(u,stream=True,timeout=(15,75),allow_redirects=False)as w:
    code=w.status_code
    if code!=200:raise ValueError('http')
    b=w.raw.read(8000001,decode_content=True)
   h=validate305(rec,b);dst.parent.mkdir(exist_ok=True);assert not dst.parent.is_junction() and dst.resolve()==dst
   with dst.open('xb')as out:out.write(b)
   assert sha(dst)==h;info.update(sha=h,size=len(b))
  except Exception as exc:info.update(error=type(exc).__name__)
  info['code']=code
  with log.open('a',encoding='utf8')as f:f.write(json.dumps(info,ensure_ascii=False)+'\n')
  print(rec['key'],code,info.get('size',info.get('error')),flush=True)
  if code in (401,403,429)or info.get('error')=='FileExistsError':break
if __name__=='__main__':
 if len(sys.argv)>1:fetch305(sys.argv[1])
 else:print([(r['task'],r['key'],r['credit'])for r in guides305()])
~~~~~

## 早期/采集接续-135/hspace136.py

同文位置 后期/hspace136.py

原文 SHA-256 3a2066d38cd1a4f37feb1fb5db817387df2f9896fa446ae1e6e570564aea8adf

~~~~~python
"""Only horizontal geometry and documentary provenance. No DEM values used."""
from nzforward124 import *
from geo307 import verify307,geometry307
P136='b07dece33bf0f0ea09730b29abdb7146d84a0ccfc02e89725d4225a11d648f76'
GP136='a267e3b0fb26f71f9ea74e08f9d7bc75c0590a6428805dced9259c3f75b0a503'
CHK136='046dfd90df3d2e5cbd5caefedb2a1ca41913d853ecf3501ea1e3a28e966fe517'
def geom136(xy):
 d=lib.single.dist(xy);t=np.linspace(0,d[-1],1+max(1,round(d[-1]/50)))
 x,y=[np.interp(t,d,np.radians(v))for v in xy.T]
 z=6371000*np.column_stack([np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)])
 return [(z,t[1])],cKDTree(z),[*xy.min(0),*xy.max(0)]
def lines136():
 assert sha(H/'设计136.md')==P136 and sha(H/'北海道补图307.json')==GP136 and sha(H/'北海道交接308.csv')==CHK136
 manifest=load(H/'北海道补图307.json')
 for name,h in manifest['code'].items():assert sha(H/name)==h
 rows=read(H/'北海道交接308.csv')
 assert len(rows)==len(manifest['items'])==12
 for a,v,(r,xy)in zip(rows,manifest['items'],verify307(),strict=True):
  k=r['key'];assert k==v['key']==a['key'] and r['sha']==a['sha']==v['sha']
  p,km=geometry307(xy);assert len(p)==int(a['samples']) and km==float(a['km'])
  assert len(xy)==int(a['vertices']) and float(a['maxgap'])<=500.
  yield k,r['sha'],p,km,xy,r['task']
def layout136():
 assert __debug__
 nz=checked124();prior,mask,cells,win,wcodes,inv=prior124()
 pts=[];hashes=set()
 for k,p,km,path in lines272():
  assert nz[k]['source']==sha(path)
  hashes.add(nz[k]['source']);v,=lib.single.segments(path)
  pp=np.vstack((v,p,lib.rc.m.moved(p,-3,6)))
  pts.append(cart(pp));mask.update(code68(pts[-1]));cells.update(lib.cells16(pp))
 assert len(pts)==37;ext=cKDTree(np.vstack(pts));del pts
 hashes.update(u['SHA256']for u in index87('路线分类',105))
 rows=[];geom={};shared=[];seen=set()
 for key,h,p,km,xy,batch in lines136():
  assert h not in hashes and h not in seen
  seen.add(h);support=np.vstack((xy,p,lib.rc.m.moved(p,-3,6)))
  assert not exclusion68(support).any()
  q=cart(support);codes=set(code68(q))
  d0=float(min(prior.query(q)[0]));d1=float(min(ext.query(q)[0]));d2=float(min(win.query(q)[0]))
  contact=np.isin(wcodes,np.array(sorted(codes)),assume_unique=True,kind='sort')[inv].any(1)
  n=int(contact.sum());a=len(codes&mask);b=len(lib.cells16(support)&cells)
  ok=n==a==b==0 and d2>5300 and min(d0,d1)>5100
  x=geom136(xy);dup=''
  for alt,y in geom.items():
   u,v=lib.measure(x,y);s,t=lib.measure(y,x)
   if min(u,s)>=.90 and not dup:dup=alt
   shared.append(dict(key=key,peer=alt,left=u,right=s,max_left_km=v,max_right_km=t,repeat=int(min(u,s)>=.90)))
  geom[key]=x
  rows.append(dict(key=key,source=h,batch=batch,km=km,stations=len(p),group='JP/HokkaidoWilds',fold=10,repeat=dup,old=d0,nz=d1,window=d2,contact=n,grid=a,geo=b,route_clean=int(ok)))
 assert len(rows)==12 and len(shared)==66 and sum(r['km']<10 for r in rows)==7
 independent=all(r['route_clean']for r in rows)
 for r in rows:r['family_clean']=int(independent)
 names=['北海道隔离136.csv','北海道重合136.csv'];save(names[0],rows);save(names[1],shared)
 proof=dict(protocol=P136,past=NS124,variants=V116,source=GP136,check=CHK136,old=2345,modified=193,nz=37,windows=win.n,members=len(rows),groups=1,fold=10,independent=independent,files={n:sha(H/n)for n in names+['hspace136.py','geo307.py','nzisolation124.py','nzforward124.py','空间冻结65.json','窗口冻结68.json','北海道测绘307_JP_a.jsonl']})
 write('北海道空间136.json',proof)
 print('count',len(rows),'duplicates',sum(bool(r['repeat'])for r in rows),'independent',independent,'minima',*[round(min(r[k]for r in rows),1)for k in ['old','nz','window']])
 print('links',[(r['key'],r['contact'],r['grid'],r['geo'])for r in rows if not r['route_clean']],sha(H/'北海道空间136.json'))
if __name__=='__main__':layout136()
~~~~~

## 早期/采集接续-135/inspect268.py

同文位置 后期/inspect268.py

原文 SHA-256 c9dc881bb16a1f460778796939c49732a6c46a055650abf07ed71c4ddccfca8e

~~~~~python
"""Public source ledger, before any collection. Do not export identifying metadata."""
from nz267 import *
from common87 import H,save,read,load,sha,write,lib,S,index87,np
from zipfile import ZipFile
import collections
TE='58ce9d991de5c4d99498a2f9e6fb367e3142edae83119018eeb18431f962931a'
FD='434c6e1a10cf775e93c9925ca58522151480fbdaaa87fe8e6d15ab56d52f72b2'
def records268():
 f=H/'新西兰步道263.json';assert sha(f)==TE
 a=load(f)[1];assert a['attribution']=='teararoa.org.nz' and len(a['names'])==94
 for q in [a]+load(H/'加拿大赛事261.json'):
  nz='names'in q;src=later(263 if nz else 261)/q['file']
  assert src.resolve()==src and sha(src)==q['sha']
  if not nz:assert sha(H/'加拿大赛事261.json')==FD
  with ZipFile(src)as z:
   members=q['names'] if nz else [v['name']for v in q['files']if v['name'].lower().endswith('.gpx')]
   assert nz or len(members)==1
   for name in members:
    assert name in z.namelist()and name.endswith('.gpx')and '..'not in name and not name.startswith('/')and z.getinfo(name).file_size<12000000
    b=z.read(name);assert b'<!DOCTYPE'not in b and b'<!ENTITY'not in b
    node=ET.fromstring(b);assert node.tag.endswith('gpx')
    kind='trk'if nz else'rte'
    line,=node.findall('{*}'+kind)
    title=line.findtext('{*}name').strip();assert title
    if nz:
     assert len(line.findall('{*}trkseg'))==1
     assert node.findtext('{*}metadata/{*}author/{*}name')=='Te Araroa Trust'
     assert node.find('{*}metadata/{*}author/{*}email').attrib==dict(id='info',domain='teararoa.org.nz')
     assert node.findtext('{*}metadata/{*}keywords')=='Te Araroa, trail, walking, tramping, New Zealand'
     key='TE'+str(int(re.match(r'Routes/([0-9]+)_',name)[1])).zfill(2)
    else:
     assert node.find('.//{*}email')is None and node.find('.//{*}author')is None
     key='FD'+src.stem.split('-')[-1].upper()
    pts=line.findall('.//{*}'+kind+'pt')
    pp=np.array([[float(x.attrib[k])for k in ('lon','lat')]for x in pts]);assert np.isfinite(pp).all()and len(pp)>1
    if nz:assert (pp[:,0]>165).all()and (pp[:,0]<180).all()and (pp[:,1]>-48).all()and (pp[:,1]<-33).all()
    else:assert (pp[:,0]>-126).all()and (pp[:,0]<-118).all()and (pp[:,1]>48).all()and (pp[:,1]<54).all()
    meta=dict(key=key,title=title,motion=kind,file=name,archive=src.name,origin=q['source'],page=q['page']if nz else q['origin'],sha=sha256(b).hexdigest(),archive_sha=q['sha'],size=len(b))
    yield key,meta,pp,b
def measure268(pp):
 z=np.deg2rad(pp);u,v=np.diff(z,axis=0).T
 return 12742000.*np.arcsin(np.sqrt(np.sin(v*.5)**2+np.cos(z[:-1,1])*np.cos(z[1:,1])*np.sin(u*.5)**2))
def candidates268():
 current=index87('路线分类',101)
 prev={r['SHA256']for r in current}
 routes=[]
 for k,meta,x,b in records268():
  ds=measure268(x)
  n=len(x);km=float(ds.sum()/1000.)
  grids=set(map(tuple,np.floor(x).astype(int)))
  routes.append(dict(**meta,n=n,km=km,max_m=float(ds.max()),p95_m=float(np.percentile(ds,95)),dup=int(meta['sha']in prev),west=x[:,0].min(),south=x[:,1].min(),east=x[:,0].max(),north=x[:,1].max(),grids=len(grids)))
 rows=sorted(routes,key=lambda r:r['key'])
 assert len(rows)==len({q['key']for q in rows})==97
 save('新加原件268.csv',rows)
 print('inventory',sha(H/'新加原件268.csv'),len({q['sha']for q in rows}),sum(q['dup']for q in rows),flush=True)
 for r in sorted(rows,key=lambda q:q['km']):
  if r['key'].startswith('FD')or r['km']<10 or r['max_m']>800:print(r['key'],r['title'][:44],r['n'],round(r['km'],2),round(r['max_m']))
if __name__=='__main__':candidates268()
~~~~~

## 早期/采集接续-135/jobs280.py

同文位置 后期/jobs280.py

原文 SHA-256 c603b62de1ccce74d5277535c000578568102cb61b2e5f93cd8e914edc1107ff

~~~~~python
"""Evidence-backed requests in the 1.0.1 collector format. Original GPX bytes only."""
from extract269 import *
from grid272 import SOURCE269
from functools import lru_cache
@lru_cache(None)
def evidence280(n,k):
 x=load(H/f'供给查询{n}.json')[k];f=later(n)/x['file']
 assert f.resolve()==f and sha(f)==x['sha']and x['url'].startswith('https://')
 h=web.html.fromstring(f.read_bytes())
 for v in h.xpath('//script|//style|//noscript'):v.drop_tree()
 return x,' '.join(h.text_content().split())
def ev280(n,k,excerpt):
 x,s=evidence280(n,k);assert excerpt in s,excerpt
 return dict(来源=x['url'],页面摘要=x['sha'],摘录=excerpt)
def lines280():
 assert sha(H/'新加提取269.csv')==SOURCE269 and sha(H/'新西兰步道263.json')==TE
 planned=chosen269();te=load(H/'新西兰步道263.json')[1]
 ids={r['来源编号']for r in index87('路线来源',102)}
 refs={r['SHA256'] for r in index87('路线分类',102)}
 for r in read(H/'新加提取269.csv'):
  k=r['key'];n,v=planned[k];f=file(later(n),r['local'])
  assert int(r['task'])==n and r['sha']==sha(f)==v['sha'] and r['sha']not in refs and v['title']==r['header']
  nz=k.startswith('TE');title=r['header']
  root=ET.fromstring(f.read_bytes())
  path=later(263 if nz else 261)/v['archive'];assert path.resolve()==path and sha(path)==r['archive']
  with ZipFile(path)as z:assert z.read(v['file'])==f.read_bytes()
  note='公开原始 ZIP '+path.name+'，SHA256 '+r['archive']+'，内含原件 '+v['file']+'。原文件字节不变。'
  if nz:
   assert v['origin']==te['source']and v['page']==te['page']and te['sha']==r['archive']
   keywords='Te Araroa, trail, walking, tramping, New Zealand'
   assert root.findtext('.//{*}keywords')==keywords
   proof=[ev280(258,'te','Section routes GPXRoutes that line up with the sections listed on the region pages.'),ev280(258,'te','The GPX files are mostly generalised and are intended for navigation.'),ev280(258,'te','This season: 2026-27 (v45)'),ev280(260,'rights','must attribute the content to teararoa.org.nz. This content is licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence.')]
   item=dict(来源类型='公共步道',来源编号='te-araroa-section-'+k[2:],赛事或发布机构='Te Araroa Trust',组别或线路=title,国家或地区='新西兰',运动类型='徒步',运动依据='原始 GPX 的 keywords 明示 '+keywords+'。排除皮划艇段。',年份=None,年份依据='公共步道无赛事届次',证据=proof,补充证据=note+'来源署名 teararoa.org.nz，CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ 。2026-27 季，目录声明为导航概化线。原始 ZIP 的静态地址 '+te['redirect'][-1])
  else:
   assert n==271 and k in ['FD100K','FD120M','FD40M'] and v['page']==evidence280(258,'fat')[0]['url']
   label={'FD100K':'100 k Route Map','FD120M':'120 Mile Route','FD40M':'40 Mile Route Map'}[k]
   assert root.findtext('.//{*}rte/{*}name')==title
   s=evidence280(258,'fat')[1];u=s.index(label)
   proof=[ev280(258,'fat',s[u:u+154]),ev280(256,'fatdog','Fat Dog 120 Trail Race 2027'),ev280(256,'fatdog','For 2027 - the 120 mile event starts Friday, August 6 100 km and 40 mile events start Saturday, August 7'),ev280(276,'raceguide','The 2026 Racer Guide is available.'),ev280(275,'calendar','Friday August 6 6:15 am 120 Mile - Bus loads for Start Line')]
   code,year,detail={'FD100K':('70-route','2022','发布页 100 k Route Map 下载包与 GPX 内部 Fatdog 70 Route 2022 冲突，以文件标题及年份登记。70 未指明单位，不把现行 100 km 正文爬升配给该线。'),'FD120M':('120-mile',None,'原文件标题无届年。路径页未锚定年份。赛事指南写 2026，首页和周末赛历对应 2027，均未把该文件明确关联到当届组别。导出时间不能作为届次，年份留空。'),'FD40M':('40-mile','2022','原文件标题 Fatdog 40 2022。官网 40 Mile Route Map 未单独标届次。')}[k]
   why='原文件 rte/name'if year else'已查文件、组别官网、规程与赛历，届次未确认'
   item=dict(来源类型='赛事原版',来源编号='fatdog120-'+code,赛事或发布机构='Fat Dog 120',组别或线路=title,国家或地区='加拿大',运动类型='越野跑',运动依据='赛事主页明示 Trail Race，路线页面 '+label+' 链接对应 GPX，项目为山地小径越野。',年份=year,年份依据=why,年份说明=detail,证据=proof,补充证据=note+detail+'不同届的宣传数字均不直接配对。')
  item.update(来源页=v['page'],下载地址=v['origin'],文件=f.name,SHA256=r['sha'],已核对=True)
  assert item['来源编号']not in ids and len(title)<=130 and not re.search(r'[<>:"/\\|?*\x00-\x1f]',title)and title==title.rstrip('. ')
  yield n,k,item
def prepare280(apply=False):
 rows=list(lines280())
 assert len(rows)==len(set(item['来源编号']for n,k,item in rows))==37
 for n,count in [(269,20),(270,14),(271,3)]:
  docs=[(k,x)for j,k,x in rows if j==n]
  assert len(docs)==count
  # Short primary batch follows measured spatial coverage. OTA, application and official base remain untouched.
  order={r['key']:float(r['km']) for r in read(H/'新加提取269.csv')}
  entries=[v for k,v in sorted(docs,key=lambda z:order[z[0]])]
  assert len({r['来源类型']for r in entries})==1
  payload=(json.dumps(dict(items=entries),ensure_ascii=False,indent=1)+'\n').encode('utf8')
  f=file(later(n),'job.json')
  if apply and not f.exists():
   with f.open('xb')as out:out.write(payload)
  if apply:assert f.read_bytes()==payload
  print(n,count,sha256(payload).hexdigest(),f.exists())
if __name__=='__main__':prepare280('--apply'in sys.argv)
~~~~~

## 早期/采集接续-135/jobs308.py

同文位置 后期/jobs308.py

原文 SHA-256 8d2020d3098130cabff1a6bdb9f8773e449937c070bce6b2623b8c3ae11d5849

~~~~~python
"""Verify every Hokkaido ground station, source and licence prior to the 1.0.1 handoff."""
from gsi307 import *
from geo307 import geometry307,evidence305
import re
def evidence308(meta,text):
 return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=text)
def pages308(row):
 m,h,txt=evidence305(row['n'],row['k'])
 ix=txt.index('Hokkaido Hiking /')
 a=txt[ix:txt.index('mHighest point',ix)+len('mHighest point')]
 assert row['declared']in a and row['credit']in a and len(a)<=500
 credit,_,s=evidence305(298,'credit')
 auth='All content on the Hokkaido Wilds, unless stated otherwise, is now licensed under a Creative Commons Attribution-ShareAlike 4.0 license.'
 assert auth in s
 return [evidence308(m,a),evidence308(credit,auth)]
def tasks308(job,stage=105):
 opts={r['tag']:r for r in items307()}
 assert len(opts)==53
 log=H/'北海道测绘307_JP_a.jsonl';assets={}
 info={k['key']:k for k in load(H/'北海道补图307.json')['items']}
 for rec in map(json.loads,log.read_text('utf8').splitlines()):
  t=rec['tag'];assert t not in assets and all(rec[q]==v for q,v in opts[t].items())and rec['status']==200
  f=path288(rec['batch'],rec['file']);assert sha(f)==rec['sha'] and f.stat().st_size==rec['bytes']
  assets[t]=dict(**rec,matrix=validate288(rec,f.read_bytes()))
 assert len(assets)==53
 old=registry87(stage)
 rows=[];packages=defaultdict(list)
 for r,xy in verify307():
  n=r['task'];k=r['key'];item=info[k]
  p,km=geometry307(xy);seen=set();proof=pages308(r)
  assert all(item[q]==v for q,v in r.items())
  def tile(a,b):
   key=f'{a}_{b}';seen.add(key)
   return assets[key]['matrix']
  z=lib.raster(p,'JP',tile)
  assert sorted(seen)==item['gsi']
  bad=int(np.sum(~np.isfinite(z)))
  sep=float(np.max(np.diff(lib.single.dist(xy))))
  print(k[3:19],len(p),len(seen),bad,round(sep,1),flush=True)
  title=r['title']
  assert re.fullmatch(r'[^<>:"/\\|?*\x00-\x1f]+',title)and title==title.rstrip(' .')
  assert re.fullmatch(r'[a-z][a-z0-9-]{0,63}',k)
  extra='。Rakko-dake 网页中的 GPX 按钮实际链接另一个 KML，本次使用明确标注 KML 的下载链接，原样保留。'if r['file'].endswith('.kml')else '。'
  note=('原版公开徒步路线，未转换。署名 '+r['credit']+'，'+title+'，Hokkaido Wilds (hokkaidowilds.org)，来源 '+r['page']+'。许可 CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ ，署名指南 '+r['license']+'。转发原件保留署名、来源及许可，改编对外按相同许可并标注改动。发布方列 '+str(r['km_pub'])+' km，累计上升 '+str(r['up_pub'])+' m，未提供明确累计下降，均不作赛事同届数据'+extra)
  origin=dict(来源类型='公共步道',来源编号=k,赛事或发布机构='Hokkaido Wilds',组别或线路=title,国家或地区='日本',运动类型='徒步',运动依据='具体路线页标明 Hokkaido Hiking，链接直接对应所列徒步路线文件。',年份=None,年份依据='公共徒步路线无赛事届次',补充证据=note,证据=proof,来源页=r['page'],下载地址=r['src'],文件=r['file'],SHA256=r['sha'],已核对=True)
  refs=[]
  for t in sorted(seen):
   u=assets[t];why=f'国土地理院 地理院タイル DEM z14。原始 .txt 响应按字节保存为 bin，北在前，256×256，e 为无值。原线路站距约 10 米的双线性四邻涉及 {t}，{len(p)} 站中缺测 {bad} 站。出典：国土地理院。'
   if u['batch']==n:
    ref=dict(文件=u['file'],SHA256=u['sha'],来源=u['url'],发布机构='国土地理院',产品='DEM-z14',地区='日本',批次='20261226-'+str(n),关联依据=why)
   else:
    assert n==306 and u['batch']==305
    f='其他数据源/独立测绘/日本/国土地理院/DEM-z14/20261226-305/原件/'+u['file']
    if job==306:
     v=old['JP',t];assert v['路径']==f and v['SHA256']==sha(S.locate(f))==u['sha'] and v['来源']==u['url']
    ref=dict(资源路径=f,关联依据=why)
   refs.append(ref)
  origin.update(独立测绘=refs)
  packages[n].append(origin)
  rows.append(dict(key=k,batch=n,header=item['title_raw'],src=r['page'],download=r['src'],author=r['credit'],credit=r['license'],license='CC BY-SA 4.0',sha=r['sha'],declared_km=r['km_pub'],declared_up=r['up_pub'],declared_down='',km=km,vertices=len(xy),samples=len(p),maxgap=sep,grids=len(seen),invalid=bad))
 for n in [305,306]:
  assert len(packages[n])==(7 if n==305 else 5)
  b=(json.dumps(dict(items=packages[n]),ensure_ascii=False,indent=1)+'\n').encode('utf8')
  print(n,len(packages[n]),sha256(b).hexdigest(),flush=True)
  if n==job:
   f=path288(n,'job.json')
   if not f.exists():
    with f.open('xb')as out:out.write(b)
   assert f.read_bytes()==b
 if job==305:
  name='北海道交接308.csv'
  if not (H/name).exists():save(name,rows)
  print('audit',sha(H/name))
if __name__=='__main__':tasks308(*map(int,sys.argv[1:]))
~~~~~

## 早期/采集接续-135/leads253.py

同文位置 后期/leads253.py

原文 SHA-256 319105cb6367b2c7b03f2fb845427abf455d874481149e2484f510dc15d312e0

~~~~~python
"""Follow selected provider links and terms from verified public pages. Only ordinary hyperlinks."""
from public248 import web,later,ThreadPoolExecutor
from urllib.parse import urljoin,urlsplit
import sys
def investigate253():
 targets={'passages':(249,'az','/explore/passages/'),'maps':(249,'az','/explore/maps/'),'oh':(249,'oh','/maps/'),'easthike':(249,'eb','/trails-challenge'),'eastmaps':(249,'eb','/maps'),'outterms':(249,'out','/about/terms-use'),'calterms':(250,'hike','/terms-of-use/'),'socal':(250,'socal','/hikes/'),'red':(250,'rt','/AllHikes.html')}
 docs={}
 for name,(n,k,path) in targets.items():
  r=web.load(web.H/f'供给查询{n}.json')[k];f=later(n)/r['file'];assert f.resolve()==f and web.sha(f)==r['sha']
  h=web.html.fromstring(f.read_bytes());url=urljoin(r['url'],path)
  assert url in [urljoin(r['url'],q)for q in h.xpath('//a/@href')]
  docs[name]=url
 assert not(web.H/'供给查询253.json').exists()
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.browse134(253,docs)
if __name__=='__main__':investigate253()
~~~~~

## 早期/采集接续-135/leads256.py

同文位置 后期/leads256.py

原文 SHA-256 df5c8c8fd9cbd6f6d87bf9db9b62313f0b42ebffb6bee3e323139d1e576350e8

~~~~~python
"""Look for new public race organizers and official trail publishers. No coordinates, no accounts."""
from public248 import later,web,ThreadPoolExecutor
import sys
targets={
 256:{'coastal':'www.coastaltrailruns.com','nw':'nwtrailruns.com','sas':'www.sasquatchracing.com','tx':'www.trailracingovertexas.com','rabbit':'www.runrabbitrunsteamboat.com','sonoma':'www.lakesonoma50.com','pikes':'www.pikespeakmarathon.org','jfk':'www.jfk50mile.org','hat':'www.hatrun.com','mtn':'www.tahoemtnmilers.org','rim':'www.tahoerimtrail50.com','alpine':'www.alpinerunning.co','club':'www.trailrunnersclub.com','oregon':'www.oregontrailruns.com','montana':'www.montanatrailcrew.com','mud':'www.mudslingerevents.com','bad':'www.badtothebone.biz','fatdog':'www.fatdog120.ca'},
 257:{'doc':'www.doc.govt.nz','walk':'www.walkingaccess.govt.nz','council':'wellington.govt.nz','auk':'www.aucklandcouncil.govt.nz','otago':'www.orc.govt.nz','terrain':'www.linz.govt.nz','data':'data.linz.govt.nz','race':'tarawera.utmb.world','wuu':'wuu2k.co.nz','motatapu':'motatapu.com','akl':'www.totalsport.co.nz','great':'www.keplerchallenge.co.nz','trails':'www.greatjourneysnz.com','te':'www.teararoa.org.nz'}
}
if __name__=='__main__':
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 for n in map(int,sys.argv[1:]):
  assert not later(n).exists()and not(web.H/f'供给查询{n}.json').exists() and len(targets[n])<=20
  sites={k:'https://'+v+'/'for k,v in targets[n].items()}
  web.browse134(n,sites)
~~~~~

## 早期/采集接续-135/linz262.py

同文位置 后期/linz262.py

原文 SHA-256 b9d810a72ab3105983efb096758c1ddd4b79af230863502deaea49880c9ff4f5

~~~~~python
from follow258 import *
if __name__=='__main__':
 follow258(262,{'aws':(259,'aws','/nz-elevation/'),'opengov':'https://www2.gov.bc.ca/gov/content/data/geographic-data-services/lidarbc','data':'https://catalogue.data.gov.bc.ca/dataset/lidarbc-open-lidar-data'})
~~~~~

## 早期/采集接续-135/lux254.py

同文位置 后期/lux254.py

原文 SHA-256 a18970210d5a2ac00ccb2f90494d52fb7677391b9e8482e022803e384eddfd4f

~~~~~python
from geodirect200 import later
"""Read-only official GPX packages for local public walks. CC0 catalogue, no invented routes."""
from index170 import group170
from fetch40 import requests,rp,H,sha,write,load,time
from urllib.parse import urlsplit,urljoin
import io,zipfile,hashlib,sys
def list194(n):
 keys={0:'84e77176b9eb9810e6dbd2a8fc5096434216bdac3e1aa653bd000e0fbf141956',2:'b51d6b9c1c02fcf147b9b6215c591b12630fcc476c10b36df4518326aca4a559'}
 f=group170(193)/f'liste{n}.json'
 assert f.resolve()==f and sha(f)==keys[n]
 return load(f)['data']
def authority194(n):
 assert n in [18,19]
 r,=[r for r in list194(2)if r['slug']=='sentiers-de-randonnee-sentiers-locaux']
 assert r['license']=='cc-zero' and r['organization']['name']=="Ministère de l'Economie - Direction générale du tourisme"
 url=f'<source-url>
 v,=[v for v in r['resources'] if v['url']==url]
 assert 'gpx'in v['title'].lower() and v['format']=='zip'
 return dict(item=r['id'],page=r['page'],publisher=r['organization']['name'],license=r['license'],resource=v['id'],title=v['title'],url=url,modified=v['last_modified'])
def allowed194(s,url):
 host=urlsplit(url).netloc
 assert host in ['data.geoportail.lu','download.data.public.lu'] and url.startswith('https://')
 with s.get('https://'+host+'/robots.txt',allow_redirects=False,timeout=(30,60))as z:
  if z.status_code not in [200,404]:return None,str(z.status_code)
  bot=rp.RobotFileParser();bot.parse(z.text.splitlines()if z.status_code==200 else [])
  if not bot.can_fetch('*',url):return None,'robots'
 return max(4.,bot.crawl_delay('*')or 0.),'ok'
def fetch194(n):
 r=authority194(n);u=r['url']
 s=requests.Session();s.auth=lambda v:v
 wait,status=allowed194(s,u);r['rules']=status
 if not wait:return r
 g=later(254);g.mkdir(exist_ok=True);f=g/f'public-{n}.zip';assert f.resolve()==f and not f.exists()
 time.sleep(wait)
 with s.get(u,timeout=(30,160),allow_redirects=False,stream=True)as resp:
  r['status']=resp.status_code;r['mime']=resp.headers.get('Content-Type','')
  if resp.status_code in [301,302,303,307,308]:
   dst=urlsplit(urljoin(u,resp.headers['location']))
   r['next']=dst.hostname;r['path']=dst.path[:72]
  if resp.status_code!=200:return r
  content=resp.raw.read(50000001,decode_content=True)
 if not 0<len(content)<=50000000 or content[:4]!=b'PK\x03\x04':r['error']='format or size';return r
 with zipfile.ZipFile(io.BytesIO(content))as z:
  mem=z.infolist()
  assert len(mem)<5000 and sum(v.file_size for v in mem)<550000000
  assert all(not (v.flag_bits&1)and v.file_size<30000000 and (v.file_size==0 or v.file_size<=v.compress_size*120) for v in mem)
  assert z.testzip()is None
  names=[v.filename for v in mem if v.filename.lower().endswith('.gpx')]
  r['members']=len(mem);r['gpx']=len(names);r['first']=names[:2]
 with f.open('xb')as w:w.write(content)
 r['file']=f.name;r['bytes']=len(content);r['sha']=sha(f);assert r['sha']==hashlib.sha256(content).hexdigest()
 return r
if __name__=='__main__':
 for k in sys.argv[1:]:
  n=int(k);prev=load(H/f'公开步道核查194_{n}.json');assert prev.get('error')=='ConnectTimeout'and prev['url']==authority194(n)['url'];out=H/f'公开步道核查254_{n}.json';assert not out.exists()
  try:r=fetch194(n)
  except requests.RequestException as ex:r=dict(authority194(n),error=type(ex).__name__)
  write(out.name,r)
  print(n,{q:r[q]for q in ['status','mime','next','path','rules','error','bytes','gpx','first']if q in r},flush=True)
  if r.get('status')!=200 or not r.get('gpx'):break
~~~~~

## 早期/采集接续-135/more304.py

同文位置 后期/more304.py

原文 SHA-256 a9c662a0791a57632c693f0d409290459834f2f6859c1132d8261a95e7533848

~~~~~python
from hok301 import *
if __name__=='__main__':
 paths=set()
 for ik in web.load(web.H/'供给查询302.json'):
  for u in hk301(302,ik):
   if re.fullmatch('https://hokkaidowilds[.]org/hiking/[a-z0-9-]+',u):paths.add(u)
 paths=sorted(paths-set(hk301(298,'hike')))
 assert len(paths)==3
 send301(303,choices301()[303])
 send301(304,paths)
~~~~~

## 早期/采集接续-135/nz264.py

同文位置 后期/nz264.py

原文 SHA-256 d0ee513e0fe162cf9be05db4dd48ce643b0cd0704625f611eadc9ac9db6797a9

~~~~~python
"""Read only the public New Zealand Elevation bucket in the LINZ-documented AWS region."""
from follow258 import later,web
import sys
from urllib.parse import urlencode,urlsplit,urljoin
import xml.etree.ElementTree as ET
from hashlib import sha256
NZ='https://nz-elevation.s3.ap-southeast-2.amazonaws.com/'
def registry264():
 a=web.load(web.H/'供给查询262.json')['aws'];f=later(262)/a['file']
 assert a['url']=='https://registry.opendata.aws/nz-elevation/' and f.resolve()==f and web.sha(f)==a['sha']
 t=' '.join(web.html.fromstring(f.read_bytes()).text_content().split())
 for s in ['arn:aws:s3:::nz-elevation','ap-southeast-2','CC-BY-4.0','--no-sign-request s3://nz-elevation/']:assert s in t
 return a
class Source264:
 def __init__(self,n=264):
  self.evidence=registry264();self.session=web.requests.Session();self.session.auth=lambda r:r
  self.output=later(n);self.output.mkdir(exist_ok=True);self.gate=None
  with self.session.get(NZ+'robots.txt',allow_redirects=False,timeout=(15,50))as r:
   print('rules',r.status_code,flush=True)
   assert r.status_code in (200,404)
   bot=web.rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else []);self.gate=bot
 def data(self,u,name,limit=6000000):
  assert u.startswith(NZ)and self.gate.can_fetch('*',u)and not urlsplit(u).fragment
  f=web.file(self.output,name)
  if f.exists():return f.read_bytes()
  web.time.sleep(max(3.,self.gate.crawl_delay('*')or 0.))
  with self.session.get(u,allow_redirects=False,timeout=(15,85),stream=True)as r:
   print(name,r.status_code,flush=True);assert r.status_code==200
   b=r.raw.read(limit+1,decode_content=True)
   assert b and len(b)<=limit and b'<!DOCTYPE'not in b and b'<!ENTITY'not in b and b'<html'not in b[:400].lower()
  with f.open('xb')as w:w.write(b)
  assert sha256(b).hexdigest()==web.sha(f)
  return b
def probe264():
 c=Source264()
 url=NZ+'?'+urlencode([('list-type','2'),('delimiter','/'),('max-keys',100)])
 raw=c.data(url,'catalog.xml')
 a=ET.fromstring(raw)
 assert a.tag.endswith('ListBucketResult')and a.findtext('{*}Name')=='nz-elevation'
 children=[z.text for z in a.findall('{*}CommonPrefixes/{*}Prefix')]
 keys=[z.text for z in a.findall('{*}Contents/{*}Key')]
 print('prefixes',len(children),children[:23],keys[:14],flush=True)
 rec=dict(evidence=c.evidence['sha'],url=url,sha=sha256(raw).hexdigest(),folders=children,files=keys)
 f=web.H/'新西兰目录264.json'
 if not f.exists():web.write(f.name,rec)
 assert web.load(f)==rec
if __name__=='__main__':probe264()
~~~~~

## 早期/采集接续-135/nz265.py

同文位置 后期/nz265.py

原文 SHA-256 30508749db7efc71a3a99d303e33923dfb43510883a7f348e15c034649ed2738

~~~~~python
"""LINZ STAC root, only anonymous official URLs. No point queries."""
from nz264 import *
import json,re,posixpath
LOCK264='be6c9508cd7e6a41c492d982647589f3e5a6a7eab6365663bf692bd904f6655c'
def link265(parent,ref):
 if ref.startswith('s3://nz-elevation/'):return link265('',ref[len("s3://nz-elevation/"):])
 if ref.startswith(NZ):return link265('',ref[len(NZ):])
 v=urlsplit(ref)
 assert not v.scheme and not v.netloc and not v.query and not v.fragment
 p=posixpath.normpath(posixpath.join(posixpath.dirname(parent),ref))
 assert re.fullmatch('[a-zA-Z0-9._/-]+',p) and not p.startswith(('/','..')) and '/..'not in p
 return p
def stac265(path,raw,rel):
 a=json.loads(raw)
 pairs=[(v.get('title',''),link265(path,v['href']))for v in a['links']if v['rel']==rel]
 return a,pairs
def root265():
 f=web.H/'新西兰目录264.json';assert web.sha(f)==LOCK264
 a=web.load(f);assert 'catalog.json'in a['files']
 c=Source264(265);p='catalog.json';raw=c.data(NZ+p,p)
 m,r=stac265(p,raw,'child')
 print('catalog',m.get('id'),len(r),r[:2],flush=True)
 print('first',[(k,v)for k,v in r if 'bay-of-plenty'in v][:5])
if __name__=='__main__':root265()
~~~~~

## 早期/采集接续-135/nz266.py

同文位置 后期/nz266.py

原文 SHA-256 2309ee1573937fe5772b71ba9984b0f5b181265e750b05d83d9a0a94b0bda9b8

~~~~~python
"""Only the published LINZ ground 1 m STAC, EPSG:2193. No DSM inputs."""
from nz265 import *
ROOTNZ='d29bb09745b07c56625390ebf4b2cb3d87cdfc2de4f14a4ee5907793733d700e'
def candidates266():
 root=later(265)/'catalog.json';assert root.resolve()==root and web.sha(root)==ROOTNZ
 a=json.loads(root.read_bytes());v={}
 for j,q in enumerate(a['links']):
  if q['rel']!='child':continue
  uri=link265('catalog.json',q['href']);title=q.get('title','')
  if uri.endswith('/dem_1m/2193/collection.json') and '1m DEM'in title and 'LiDAR'in title:v[j]=(uri,title)
 return v
def exec266(picks):
 lookup=candidates266();assert picks and len(picks)<=12 and set(picks)<=set(lookup)
 c=Source264(266)
 for j in picks:
  p,title=lookup[j]
  raw=c.data(NZ+p,f'collection_{j}.json',30000000)
  a,items=stac265(p,raw,'item')
  print(j,a['id'],a.get('license'),len(raw),len(items),a['extent']['spatial']['bbox'][0],str(items[:1])[:135],flush=True)
if __name__=='__main__':exec266([int(x)for x in sys.argv[1:]])
~~~~~

## 早期/采集接续-135/nz267.py

同文位置 后期/nz267.py

原文 SHA-256 e86c63fa5acf69e27767b10fdbb166337102e2e17d46d01f031898ec15aa4827

~~~~~python
"""Read a few public STAC items to verify sheet boundaries and ground data conventions."""
from nz266 import *
from pathlib import Path
def collections267(j):
 p,title=candidates266()[j];f=later(266)/f'collection_{j}.json'
 assert f.resolve()==f
 doc,items=stac265(p,f.read_bytes(),'item')
 assert doc['type']=='Collection' and doc['license']=='CC-BY-4.0'and 'LiDAR'in title and '1m DEM'in title
 assert all(k.startswith(posixpath.dirname(p)+'/')and k.endswith('.json')for _,k in items)
 return doc,{Path(k).stem:k for _,k in items}
def get267(s,key,path):
 assert re.fullmatch('[A-Z]{2}[0-9]{2}_10000_0[1-5]0[1-5]',key)
 data=s.data(NZ+path,'sheet_'+key+'.json')
 d=json.loads(data)
 assert d['type']=='Feature' and key in path
 return d
def investigate267():
 c=Source264(267)
 d,keys=collections267(12)
 a=sorted(keys);print('names',a[0],a[1],a[-1],flush=True)
 for key in [a[0],a[1],a[len(a)//2],a[-1]]:
  doc=get267(c,key,keys[key]);v=doc['properties']
  print(key,v.get('proj:bbox'),v.get('proj:shape'),v.get('proj:transform'),list(doc['assets']),flush=True)
if __name__=='__main__':investigate267()
~~~~~

## 早期/采集接续-135/nz273.py

同文位置 后期/nz273.py

原文 SHA-256 6f2a7ca8c023dcd72d94a2b3ecd77efe06ed2d61b7d8d3d01df4c6333630519f

~~~~~python
"""Select the latest complete LINZ ground survey by native per-sheet coverage only."""
from grid272 import *
PICKS273=(2,4,6,8,10,12,14,84,88,90,92,100,102,108,133,135,145,157,159,161,182,188,190,198,200,208,210,212,220,222,224)
def source273(j):
 m,items=collections267(j)
 k,title=candidates266()[j];assert m['title']==title and 'Draft' not in title
 years=[int(s)for s in re.findall(r'20[0-9][0-9]',title)]
 assert years and max(years)<=2026
 cc=[x['name'] for x in m['providers'] if 'licensor'in x['roles']]
 assert cc and 'Toitū Te Whenua Land Information New Zealand'in str(m['providers'])
 return dict(id=m['id'],title=title,credit=cc,providers=m['providers'],path=k,url=NZ+k,collection=sha(later(266)/f'collection_{j}.json'),rank=[-max(years),-min(years),j]),items
def choose273():
 surveys={v:source273(v)for v in PICKS273};tasks={};a=[]
 for key,p,km,path in lines272():
  names=sheets272(p)
  order=sorted([j for j,(m,it)in surveys.items() if all(q in it for q in names)],key=lambda j:surveys[j][0]['rank'])
  j=order[0]if order else None
  a.append(dict(key=key,km=km,src=sha(path),n=len(p),sheets=names,options=order,survey=j))
 a.sort(key=lambda x:(0 if 2<=x['km']<10 else 1 if x['key'].startswith('TAR_')else 2,x['km'],x['key']))
 assert len(set(x['src']for x in a))==len(a)==37
 for r in a:
  j=r['survey']
  if not j:continue
  for name in r['sheets']:
   uid=f'{j}_{name}';path=surveys[j][1][name];assert path.endswith('/'+name+'.json')
   tasks.setdefault(uid,dict(key=uid,j=j,sheet=name,item=path,users=[]))['users'].append(r['key'])
 doc=dict(algorithm=sha(H/'nz273.py'),protocol=sha(H/'设计124.md'),source=SOURCE269,crs=NZTM.accuracy,products={j:m for j,(m,it)in surveys.items()},lines=a,items=list(tasks.values()))
 f=H/'图幅选择124.json'
 if not f.exists():write(f.name,doc)
 assert load(f)==json.loads(json.dumps(doc))
 print(len(a),sum(r['survey']is not None for r in a),len(tasks),len(set(r['survey']for r in a)),sha(f))
 print([(r['key'],r['survey'])for r in a])
if __name__=='__main__':choose273()
~~~~~

## 早期/采集接续-135/nz274.py

同文位置 后期/nz274.py

原文 SHA-256 db195ef1ef28669a2ab18c91dfb42899b02b39565ca7a7e72ae7465fee626d66

~~~~~python
"""Read only the declared LINZ public STAC items and unmodified ranges in public COGs."""
from nz273 import *
import time
C124='1b82bfd98ee02b3c0fb0644cc2364251a317052f24b1bbcf39709ccaaee96b67'
ROOT=later(274)
def lock274():
 f=H/'图幅选择124.json';assert sha(f)==C124
 d=load(f);assert d['algorithm']==sha(H/'nz273.py')and d['protocol']==sha(H/'设计124.md')and d['source']==SOURCE269
 assert len(d['items'])==98 and len(d['products'])==31
 for j,m in d['products'].items():assert m['collection']==sha(later(266)/f'collection_{j}.json')
 return d
def examine274(q):
 name=q['key'];sheet=q['sheet']
 assert re.fullmatch('[0-9]+_[A-Z]{2}[0-9]{2}_10000_0[1-5]0[1-5]',name)and name==str(q['j'])+'_'+sheet
 f=file(ROOT,name+'.json')
 d=load(f);assert d['type']=='Feature' and d['id']==sheet and d['geometry']['type']=='Polygon'
 diff=check272(sheet,d);asset=d['assets']['visual'];expected=asset['file:checksum']
 assert re.fullmatch('1220[a-fA-F0-9]{64}',expected) and 'cloud-optimized'in asset['type']
 url=link265(q['item'],asset['href'])
 assert url==q['item'][:-5]+'.tiff' and url.endswith('/'+sheet+'.tiff')
 return dict(url=NZ+url,identifier=expected[4:],meta=sha(f),delta=float(diff),props=d['properties'])
class Client274:
 def __init__(self,tag):
  assert re.fullmatch('[a-z0-9_]+',tag)
  self.log=H/f'新西兰响应274_{tag}.jsonl';assert not self.log.exists()and self.log.resolve().parent==H
  self.docs={};self.source=Source264(274)
  self.http=self.source.session
  self.http.headers.update({'Accept-Encoding':'identity'})
  self.delay=max(3,self.source.gate.crawl_delay('*')or 0)
  self.last=time.monotonic();self.stopped=False
  assert ROOT.resolve()==ROOT and not ROOT.is_junction()
 def activate(self,q):
  name=q['key']
  self.docs[name]=examine274(q)
  assert self.source.gate.can_fetch('*',self.docs[name]['url'])
 def fetch(self,name,lo,hi,prior=''):
  assert not self.stopped and 0<=lo<=hi and hi-lo<4096*1024
  dest=file(ROOT,f'{name}_{lo}_{hi}.bin');assert not dest.exists()
  url=self.docs[name]['url']
  row=dict(origin=url,sheet=name,lo=lo,hi=hi,path=dest.name,file_id=self.docs[name]['identifier'])
  time.sleep(max(0,self.delay+self.last-time.monotonic()));self.last=time.monotonic()
  try:
   headers={'Range':f'bytes={lo}-{hi}'}
   if prior:headers['If-Match']=prior
   with self.http.get(url,headers=headers,timeout=(15,60),allow_redirects=False,stream=True)as r:
    row.update(status=r.status_code,etag=r.headers.get('ETag'),modified=r.headers.get('Last-Modified'),content=r.headers.get('Content-Range'))
    if r.status_code in (401,403,429):self.stopped=True
    if r.status_code!=206:raise ValueError('no range '+str(r.status_code))
    assert r.headers.get('Content-Encoding','identity').lower()=='identity'
    mat=re.fullmatch(f'bytes {lo}-{hi}/([0-9]+)',row['content']or '')
    if not mat:raise ValueError('wrong bytes')
    row['size']=int(mat[1]);assert row['size']>hi and row['etag'] and not row['etag'].startswith('W/')
    if prior:assert prior==row['etag']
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

def source274(tag,end):
 d=lock274();assert end<=len(d['items'])
 c=Client274(tag);bad=0
 for q in d['items'][:end]:
  name=q['key']
  if file(ROOT,name+'_0_16383.bin').exists():continue
  if not file(ROOT,name+'.json').exists():
   c.source.data(NZ+q['item'],name+'.json');c.last=time.monotonic()
  c.activate(q)
  r=c.fetch(name,0,16383)
  if c.stopped:break
  if 'error'in r:
   bad+=1
   if r.get('status',206)!=206 or r['error'].startswith(('Assertion','Value'))or bad>=5:break
if __name__=='__main__':source274(sys.argv[1],int(sys.argv[2]))
~~~~~

## 早期/采集接续-135/nz277.py

同文位置 后期/nz277.py

原文 SHA-256 13e5684544aaff078f15271c2595ea7d80ddbfed48f7b2c598ddf29d8c06bdd8

~~~~~python
"""Resolve the full-resolution LINZ blocks for each non-reserved ground station using only TIFF headers."""
from nz274 import *
from cog247 import tags247
from struct import unpack_from
from collections import defaultdict,Counter
def grid277(q,v):
 uid=q['key'];d=examine274(q)
 assert v['status']==206 and v['lo']==0 and v['hi']==16383 and v['origin']==d['url']and v['file_id']==d['identifier']
 assert v['etag']and not v['etag'].startswith('W/')and v['content']=='bytes 0-16383/'+str(v['size'])
 assert v['path']==uid+'_0_16383.bin'and v['sheet']==uid
 raw=file(ROOT,v['path']);assert sha(raw)==v['sha'] and raw.stat().st_size==16384
 tags=tags247(raw.read_bytes());fields,meta=tags[0]
 assert len(fields)==len(meta)
 for k,z in [(256,4800),(257,7200),(258,32),(259,34887),(262,1),(277,1),(322,512),(323,512),(339,3)]:assert meta[k]==(z,),(uid,k,meta[k])
 assert meta[50674]in [(4,0),(4,1),(4,2)] and meta[33550][:2]==(1.,1.)
 geo={k:(loc,count,n)for k,loc,count,n in zip(*[iter(meta[34735][4:])]*4)}
 assert geo[3072]==(0,1,2193)and geo[1025]==(0,1,1)
 west,north=dims272(q['sheet'])
 assert meta[33922][:5]==(0.,0.,0.,west,north)
 invalid=float(b''.join(meta[42113]).split(b'\x00')[0]);assert invalid< -100
 sizes=meta[325];offs=meta[324]
 assert len(sizes)==len(offs)==150
 prev=None
 for j,(offset,n)in enumerate(zip(offs,sizes,strict=True)):
  if n==0:
   assert offset==0;continue
  assert n>0 and 4<offset<v['size'] and (prev is None or prev==offset-4)
  prev=offset+n+4
 assert prev==v['size'],(uid,prev,v['size'])
 return dict(key=uid,meta=d,source=v,x=west,y=north,nodata=invalid,codec=list(meta[50674]),offsets=offs,sizes=sizes)
def table277(d,allow_partial):
 index={v['key']:v for v in d['items']};tab={};headers={}
 for f in sorted(H.glob('新西兰响应274_header*.jsonl')):
  rows=f.read_bytes().splitlines(True)
  for line in rows:
   if not line.endswith(b'\n') and allow_partial:continue
   v=json.loads(line)
   if 'error'in v:continue
   x=v['sheet'];assert x not in tab
   tab[x]=grid277(index[x],v)
  headers[f.name]=sha(f)
 if not allow_partial:assert set(tab)==set(index),(len(tab),len(index),set(index)-set(tab))
 return tab,headers
def groups277(p,j):
 for w,n,x,y,dx,dy,a,b in cells272(p):
  assert min(x)>=0 and max(x)<4800 and min(y)>=0 and max(y)<7200
  wt=(dx if a else 1-dx)*(dy if b else 1-dy)
  for i,k in sorted(set(zip(w.tolist(),n.tolist()))):
   name=str(j)+'_'+code272(i,k);ix=np.flatnonzero((w==i)&(n==k))
   block=y[ix]//512*10+x[ix]//512
   for v in np.unique(block):
    use=ix[block==v]
    yield name,int(v),use,y[use]%512,x[use]%512,wt[use]
def plan277(commit=False):
 d=lock274();tables,headers=table277(d,not commit)
 xy={k:(p,km,sha(path))for k,p,km,path in lines272()}
 wanted={};lines=[];missing=[]
 for idx,r in enumerate(d['lines']):
  name=r['key'];j=r['survey'];p,km,h=xy[name];assert h==r['src']and abs(km-r['km'])<1.e-7
  if not j:continue
  visits=defaultdict(set);blank=set();w=np.zeros(len(p));bad=set()
  for key,b,ix,y,x,wt in groups277(p,j):
   assert min(wt)>=0 and max(wt)<=1
   w[ix]+=wt;visits[key].add(b)
   if key not in tables:bad.add(key)
   elif tables[key]['sizes'][b]==0:blank.update(ix.tolist())
  assert set(visits)=={str(j)+'_'+v for v in r['sheets']}
  np.testing.assert_allclose(w,1,rtol=0,atol=1.e-9)
  parts={k:sorted(v) for k,v in visits.items()}
  if bad:continue
  lines.append(dict(key=name,n=len(p),km=km,survey=j,sha=h,parts=parts,missing=len(blank)))
  if blank:
   missing.append((name,len(blank)));continue
  for key,ids in parts.items():
   for b in ids:wanted.setdefault((key,b),idx)
 chunks=[]
 for key,b in sorted(wanted):
  tab=tables[key];lo=tab['offsets'][b]-4;hi=lo+tab['sizes'][b]+7
  assert 16384<=lo<hi<tab['source']['size']
  if chunks and key==chunks[-1]['sheet'] and lo==chunks[-1]['hi']+1 and hi-chunks[-1]['lo']<3*1024*1024:
   chunks[-1]['hi']=hi;chunks[-1]['ids'].append(b)
  else:chunks.append(dict(sheet=key,lo=lo,hi=hi,ids=[b]))
 for c in chunks:
  c['priority']=min(wanted[c['sheet'],j]for j in c['ids']);c['size']=c['hi']-c['lo']+1
 chunks.sort(key=lambda v:(v['priority'],v['sheet'],v['lo']))
 print('tables,lines,valid,blocks,parts,bytes',len(tables),len(lines),len(lines)-len(missing),len(wanted),len(chunks),sum(q['size']for q in chunks),'missing',missing,'codec',Counter(tuple(z['codec'])for z in tables.values()))
 if commit:
  assert len(lines)==31 and len(tables)==98
  doc=dict(lock=C124,headers=headers,code={k:sha(H/k)for k in ['设计124.md','nz274.py','nz277.py','grid272.py','cog247.py','nz273.py']},lines=lines,parts=chunks,cells=len(wanted))
  f=H/'新西兰分块124.json'
  if not f.exists():write(f.name,doc)
  assert load(f)==doc
  print(sha(f))
if __name__=='__main__':plan277('--lock'in sys.argv)
~~~~~

## 早期/采集接续-135/nz286.py

同文位置 后期/nz286.py

原文 SHA-256 48774838d50f3b4589b77c30458896cd3bb036e88a5eb598e64f23fb8d38afad

~~~~~python
"""Only public COG raw segments expressly enumerated in the sealed index. No height decoding."""
from nz277 import *
PART124='2a759b6ba82a5d34657763bde02de77c29ea8f976443c9b748f78aa2f2d49527'
def sealed286():
 f=H/'新西兰分块124.json';assert sha(f)==PART124
 info=load(f);d=lock274();assert info['lock']==C124 and len(info['parts'])==674 and info['cells']==1245
 for k,h in {**info['code'],**info['headers']}.items():assert sha(H/k)==h,k
 tables,headers=table277(d,False);assert headers==info['headers']
 return info,d,tables
def sections286(b,q,t):
 assert len(b)==q['size']==q['hi']-q['lo']+1 and t['codec']==[4,0]
 ix=0
 for j in q['ids']:
  pos=t['offsets'][j]-4-q['lo'];n=t['sizes'][j]
  assert ix==pos and n>0 and unpack_from('<I',b,ix)[0]==n
  body=b[ix+4:ix+4+n]
  assert body.startswith(b'Lerc2 ')and body[-4:]==b[ix+4+n:ix+8+n]
  ix+=8+n
  yield j,body
 assert ix==len(b)
def path286(q):return file(ROOT,q['sheet']+'_'+str(q['lo'])+'_'+str(q['hi'])+'.bin')
def down286(name,stop):
 info,d,tables=sealed286();assert name.startswith('body')and 0<stop<=674
 for f in H.glob('新西兰响应274_body*.jsonl'):
  assert all(json.loads(s).get('status')not in (401,403,429)for s in f.read_bytes().splitlines())
 c=Client274(name);m={q['key']:q for q in d['items']}
 success=failed=total=0
 for i,q in enumerate(info['parts'][:stop]):
  key=q['sheet'];t=tables[key];dest=path286(q);r=t['source']
  if not dest.exists():
   if key not in c.docs:c.activate(m[key])
   assert c.docs[key]['url']==r['origin'] and c.docs[key]['identifier']==r['file_id']
   got=c.fetch(key,q['lo'],q['hi'],r['etag'])
   if c.stopped:break
   if 'error'in got:
    failed+=1
    if got['error'].startswith(('Assertion','Value'))or failed>=10 or got.get('status',206)!=206:break
    continue
   assert all(got[z]==r[z]for z in ['etag','size','modified','origin','file_id'])and got['sha']==sha(dest)
  assert len(list(sections286(dest.read_bytes(),q,t)))==len(q['ids'])
  total+=q['size'];success+=1
  if i%50==0:print('done',success,failed,total,flush=True)
 print('complete',success,failed,total,c.stopped)
if __name__=='__main__':down286(sys.argv[1],int(sys.argv[2]))
~~~~~

## 早期/采集接续-135/nzforward124.py

同文位置 后期/nzforward124.py

原文 SHA-256 d99988fd9be2e3745251f547678acd4bb70913cc8482dc90c9921292c1569dba

~~~~~python
"""Frozen 1.4, L65, and six direct networks with all seeds, CPU source-isolated predictions only."""
from nzisolation124 import *
from predict71 import models as direct124,fields71
from profile67 import end66,end67,residual66,residual67,half66,totals66
from engine63 import correction63
from control102 import S102,params102
NS124='3c87ea6cb1bd9c2620016dc2b0d33c6363bf2eee6fa3c439c64b9b2cdb5b58df'
TAGS124=['base']+[f'65s{s}' for s in S102]+[f'{n}{k}s{s}'for n in [66,67,68]for k in ['residual','end']for s in S102]
def checked124():
 f=H/'新西兰空间124.json';assert __debug__ and sha(f)==NS124
 doc=load(f);assert doc['selection']==C124 and doc['blocks']==PART124 and doc['old']==2345 and doc['windows']==95942
 for k,h in doc['files'].items():assert sha(H/k)==h
 for k in ['profile66.py','profile67.py','engine63.py','windows68.py','base40.py','空间冻结65.json']:assert sha(H/k)==sha(fixed87(15,k))
 assert sha(H/'predict71.py')==sha(fixed87(16,'predict71.py'))
 rows=read(H/'新西兰隔离124.csv')
 assert len(rows)==37 and all(r['fold']=='0'and r['independent']=='1'and r['repeat']=='0'for r in rows)
 return {v['key']:v for v in rows}
def model124():
 weights={};checks={}
 for s in S102:
  u=f'局部65s{s}_0.json';r=load(fixed87(15,f'冻结65s{s}.json'))
  assert r['space']==sha(H/'空间冻结65.json')and r['models'][u]==sha(fixed87(15,u))
  checks[u]=r['models'][u];weights[f'65s{s}']=params102(0,s,'L')
 for t in TAGS124[4:]:
  weights[t]=direct124(0,t)
  for name in (f'网络冻结{t}.json',f'参数{t}_0.json',f'参数{t}_0.npz'):checks[name]=sha(fixed87(15,name))
 assert set(weights)==set(TAGS124[1:]) and len(TAGS124)==22
 return weights,checks
def infer124(p,km,d,models):
 h,tile=fields71(p,km,d)
 out={}
 for tag in TAGS124:
  if 'end'not in tag:continue
  out[tag]=(end66(p,h[:9],km,models[tag]) if tag.startswith('66')else end67(p,h[:9],km,tile,models[tag]))[0]
 y=lib.rc.prior(p,h,km,lib.weights)[0];out['base']=y
 for tag in TAGS124:
  if tag.startswith('65s'):out[tag]=correction63(p,h[:9],y,km,models[tag])
  if 'residual'in tag:
   out[tag]=(residual66(p,h[:9],km,y,models[tag]) if tag.startswith('66')else residual67(p,h[:9],km,tile,y,models[tag]))[0]
 for z in out.values():
  assert np.isfinite(z).all() and max(abs(z[[0,-1]]-h[0,[0,-1]]))<1.e-6 and half66(z)<=half66(h[0])+1.e-6
 return np.stack([out[t]for t in TAGS124])
def run124(stage,cohort):
 cases=checked124();model,proof=model124();sources,records,pool,links=state150(stage)
 lines={k:(p,km,path) for k,p,km,path in lines272()}
 assert cohort in ('tar','269','270')
 desired=sorted(k for k in lines if k.startswith('TAR_')) if cohort=='tar'else sorted(x['key']for x in read(H/'新加提取269.csv')if x['task']==cohort)
 assert len(desired)=={'tar':3,'269':20,'270':14}[cohort]
 plan=dict(lock=NS124,stage=stage,cohort=cohort,tags=TAGS124,fold=0,weights=proof,code={k:sha(H/k)for k in ['nzforward124.py','predict71.py','control102.py','engine63.py','profile66.py','profile67.py','windows68.py','nzisolation124.py']})
 reports={}
 for lab in ['JAXA','NASA']:
  arrays={};log=[];used={}
  for k in desired:
   pp,km,f=lines[k];r=cases[k];p=pp[::2]
   sid=sources[k[4:]if k.startswith('TAR_')else 'te-araroa-section-'+k[2:]]['版本ID'];entry=records[sid]
   assert r['source']==sha(f)==entry['SHA256']==sha(S.locate(entry['目标路径']))
   assert entry['国家或地区']=='新西兰' and not exclusion68(pp).any()
   allsup={x['路径']:x for x in pool.values()if x['类别']==lab}
   registered=set()
   for ref in links[sid]:
    name=ref['资源路径']
    if name not in allsup:continue
    assert ref['资源摘要']==allsup[name]['SHA256']and ref['路线摘要']==r['source']
    registered.add(name)
   d=lib.Reader(allsup,lab);peak=0.;valid=0;reason=''
   try:
    z=infer124(p,km,d,model)
   except ArithmeticError as err:
    if str(err)not in ['incomplete underlying DEM','incomplete local surface']:raise
    reason=str(err)
   else:
    assert registered and not d.gaps
    rev=infer124(p[::-1],km,d,model)
    assert z.shape==rev.shape==(22,len(p))
    for pos,tag in enumerate(TAGS124):
     x=z[pos];y=rev[pos,::-1]
     u,v=totals66(x,km*1000),totals66(y,km*1000)
     peak=max(peak,float(max(abs(x-y))),float(max(abs(u-v))))
     assert u[2]>=km*1000-1.e-6 and abs(u[0]-u[1]-x[-1]+x[0])<1.e-6 and peak<1.e-5,(k,tag,peak)
    arrays[k]=z;valid=1
   for name in d.used:
    h=allsup[name]['SHA256'];assert sha(S.locate(name))==h
    used[name]=h
   log.append(dict(key=k,version=sid,source=r['source'],km=km,n=len(p),valid=valid,reverse=peak,reason=reason,gaps='/'.join(sorted(d.gaps)),extra=';'.join(sorted(set(d.used)-registered))))
   if valid:print(lab,k,len(p),peak,flush=True)
   else:print(lab,k,reason,log[-1]['gaps'],flush=True)
  files=[f'{lab}新西兰剖面124_{cohort}.npz',f'{lab}新西兰覆盖124_{cohort}.csv']
  np.savez(H/files[0],**arrays);save(files[1],log)
  reports[lab]=dict(files={k:sha(H/k)for k in files},assets=used,n=len(arrays)*len(TAGS124))
 doc=dict(plan=plan,reports=reports)
 f=H/f'新西兰两源124_{cohort}.json';write(f.name,doc)
 print('frozen',cohort,sha(f))
if __name__=='__main__':run124(int(sys.argv[1]),sys.argv[2])
~~~~~

## 早期/采集接续-135/nzisolation124.py

同文位置 后期/nzisolation124.py

原文 SHA-256 3dffcffeb22fadcc4cdc47558c026262495bc69b4869d2978e6832d0db28ac83

~~~~~python
"""Geographic and stable-source checks. Open development data only. No heights in the split."""
from space107 import *
from nz286 import lock274,C124,PART124,lines272
L107='6695f38de604975b6388244aa26d21a949bc18bb748668f556033caf767bbdc7'
V116='0484da0c3e2e520024e016804bf2145788b2b9cf418a7bd054ab82ec83079fb5'
def prior124():
 assert sha(H/'奥地利空间107.json')==L107
 for k,h in load(H/'奥地利空间107.json')['files'].items():assert sha(H/k)==h
 _,old,_,_,org,hk=past107()
 at=geometry107()
 prior=old+[hk]+at[3];assert len(old)==2223 and len(at[3])==16
 assert sha(H/'变体封存116.json')==V116
 doc=load(H/'变体封存116.json');assert sha(H/'变体几何116.npz')==doc['files']['变体几何116.npz']
 with np.load(H/'变体几何116.npz',allow_pickle=False)as a:
  more=[a['p'+str(i)]for i in doc['ids']]
 assert len(more)==193
 prior.extend(more)
 for tag in ['Te Araroa','Tarawera']:assert not any(tag.lower() in s.lower()for s in org if s)
 center,wcodes,inv,_=window_check();assert len(center)==95942
 mesh=set();cells=set();xyz=[]
 for p in prior:
  q=cart(p);xyz.append(q)
  mesh.update(code68(q)[::1]);cells.update(lib.cells16(p))
 return cKDTree(np.vstack(xyz)),mesh,cells,cKDTree(center),wcodes,inv
def group124(k):
 assert k.startswith(('TE','TAR_'))
 return 'NZ/TeAraroa'if k.startswith('TE')else 'NZ/Tarawera'
def split124():
 sel=lock274();assert sha(H/'新西兰分块124.json')==PART124
 shots=load(H/'新西兰分块124.json')
 spec={r['key']:r for r in sel['lines']}
 raw={k:(p,km,path)for k,p,km,path in lines272()};assert set(raw)==set(spec)
 available={r['key']:r for r in shots['lines']}
 shapes={};g=defaultdict(list);rows=[]
 for k in spec:
  p,km,path=raw[k];r=spec[k];assert sha(path)==r['src']and len(p)==r['n']and abs(km-r['km'])<1.e-7
  v,=lib.single.segments(path)
  pts=np.vstack((p,v,lib.rc.m.moved(p,-3,6)));assert not exclusion68(pts).any()
  name=group124(k);shapes[k]=lib.geom(path);g[name].append(pts)
  miss='no single project'if k not in available else 'empty source block'if available[k]['missing']else ''
  rows.append(dict(key=k,group=name,km=km,stations=len(p),source=r['src'],survey=r['survey'],gap=miss))
 assert len(g)==2 and len(rows)==37
 print('new input',len(raw),Counter(r['gap']for r in rows),flush=True)
 matches=[];dup=set()
 for i,x in enumerate(rows):
  k=x['key'];a=shapes[k]
  for y in rows[:i]:
   other=y['key'];b=shapes[other]
   if not lib.near(a[2],b[2]):continue
   u,v=lib.measure(a,b);s,t=lib.measure(b,a);same=min(u,s)>=.90
   matches.append(dict(key=k,other=other,share=u,reverse=s,repeat=int(same)))
   assert x['group']==y['group'] or max(u,s)<.4
   if same:dup.add(k)
 old,mc0,cells,win,wcodes,inv=prior124()
 print('previous spatial support',old.n,win.n,flush=True)
 checks=[];groups={}
 for label,rawpts in sorted(g.items()):
  pp=np.vstack(rawpts);xyz=cart(pp);codes=set(code68(xyz));coarse=lib.cells16(pp)
  w=float(min(win.query(xyz)[0]));d=float(min(old.query(xyz)[0]))
  touch=np.isin(wcodes,np.array(sorted(codes)),assume_unique=True,kind='sort')[inv].any(1)
  n=int(touch.sum());a=len(codes&mc0);b=len(coarse&cells)
  ok=n==a==b==0 and w>5300. and d>5100.
  groups[label]=int(ok);checks.append(dict(group=label,count=len(rawpts),nearest=d,window=w,conflicting_windows=n,grid=a,geo=b,clean=int(ok)))
  print(checks[-1],flush=True)
 for row in rows:
  row.update(repeat=int(row['key']in dup),independent=groups[row['group']],fold=0 if groups[row['group']]else -1)
 names=['新西兰隔离124.csv','新西兰距离124.csv','新西兰重合124.csv']
 save(names[0],rows);save(names[1],checks)
 if matches:save(names[2],matches)
 else:names=names[:2]
 meta=dict(selection=C124,blocks=PART124,past=L107,variants=V116,code=sha(H/'nzisolation124.py'),files={k:sha(H/k) for k in names+['设计124.md','空间冻结65.json','空间冻结105.json','窗口冻结68.json','space107.py']},cases=37,old=2345,windows=win.n,extra=193,groups=groups)
 write('新西兰空间124.json',meta)
 print('locked',sha(H/'新西兰空间124.json'),'duplicates',sorted(dup))
if __name__=='__main__':split124()
~~~~~

## 早期/采集接续-135/official260.py

同文位置 后期/official260.py

原文 SHA-256 d2c94ab95241a8017e2739fd57e57658ea1820059ac9a0d3bdfb892f2a26da91

~~~~~python
from follow258 import *
if __name__=='__main__':
 follow258(260,{'guide':(258,'fat','/about/race-guide.html'),'rights':(258,'te','/privacy-and-copyright/')})
~~~~~

## 早期/采集接续-135/opendata144.py

同文位置 后期/opendata144.py

原文 SHA-256 5be385b356785847fd2dc62329bf8d77b49f3fc76619442620a20cd49f6a70ab

~~~~~python
from public125 import *
def guide144():
 a=load(H/'供给查询135.json')['hkdata']
 assert a['url'].startswith('https://data.gov.hk/')
 src=file(input125(135),a['file']);assert sha(src)==a['sha']
 doc=html.fromstring(src.read_bytes());urls=['/en/help/ckan-api-development-guide','/en/terms-and-conditions']
 assert set(urls)<=set(doc.xpath('//a/@href'))
 refs={urljoin(a['url'],v):'gov'+str(i)+'.html' for i,v in enumerate(urls)}
 g=input125(144);download(g,refs,delay=3.5);out={}
 for u,name in refs.items():
  f=file(g,name)
  if not f.is_file():continue
  out[name]=dict(url=u,sha=sha(f));print(name,sha(f),flush=True)
 write('公共开放依据144.json',out)
if __name__=='__main__':guide144()
~~~~~

## 早期/采集接续-135/prepare294.py

同文位置 后期/prepare294.py

原文 SHA-256 87aae5fa57e76e3c8b99017e611849f038a934d4618bac5e2e424bc5f7dd990e

~~~~~python
"""RouteKit 1.0.1. Same original and route ID, independent edge data only."""
from assets288 import *
from functools import lru_cache
def prep294(nums,publish):
 prior,loc,entries,reg=inventory87();latest=registry87(102)
 info,lines=registration126()
 families={v['key']:v for v in lines}
 vs={v['版本ID']:v for v in index87('路线分类',102)}
 org={v['版本ID']:v for v in index87('路线来源',102)}
 found={};items=defaultdict(list);results=defaultdict(list);known={}
 for f in sorted(H.glob('扩边下载288_*.jsonl')):
  for r in map(json.loads,f.read_text('utf8').splitlines()):
   if 'sha'in r:
    k=r['src'],r['tag']
    assert r['status']==200 and k not in found
    found[k]=r
 for v in queue288():
  src,t=v['src'],v['tag'];k=src,t
  if k not in found:continue
  obs=found[k]
  path=path288(v['batch'],v['file'])
  assert all(obs[a]==b for a,b in v.items()) and sha(path)==obs['sha'] and path.stat().st_size==obs['bytes']
  known[k]=path
 def safe(x):
  return x and x==x.rstrip('. ') and not re.search(r'[<>:"/\\|?*\x00-\x1f]',x)
 @lru_cache(25)
 def newtile(src,t):
  a=validate288(found[src,t],known[src,t].read_bytes())
  if src=='FR':
   a=a.astype(float);a[(a<=-500)|(a>=5000)]=np.nan
  return a
 for r in read(H/'测绘支持287.csv'):
  vid=r['version'];v=vs[vid];o=org[vid];src=r['src'];first=families[r['key']]
  n=dict(JP=288,US=289,ES=291,FR=292)[src]+int(v['来源类型']=='公共步道')
  if n not in nums:continue
  assert src!='ES'
  i=int(first['i']);assert first['version']==vid and r['key']==prior[i]['key']
  g={key:z for (lab,key),z in reg.items()if lab==src}
  for t,f in prior[i]['tiles'].items():g[t]=loc[f]
  raw=S.locate(v['目标路径']);orig=o['来源编号']
  assert sha(raw)==v['SHA256']==o['路线摘要']==info['origin'][r['key']]['sha'] and raw.suffix.lower()=='.gpx'
  assert o['路线ID']==v['路线ID']and re.fullmatch('[a-zA-Z0-9_-]+',orig)
  p,km=get126(info,first);country,agency,prod,ext=PROD288[src];u=set();missing=set(r['missing'].split(','))
  assert not missing&set(g)
  for tag in missing:
   if tag in r['later'].split(','):
    g[tag]=latest[src,tag];assert sha(S.locate(g[tag]['路径']))==g[tag]['SHA256']
   else:assert (src,tag)in known and found[src,tag]['batch']==n
  def tile(i,j):
   key=f'{i}_{j}';u.add(key)
   if key in g:
    item=g[key];return grid68(src,key,item['路径'],item['SHA256'],item['来源'])
   assert key in missing
   return newtile(src,key)
  z,dz=observe126(p,lambda xy:lib.raster(xy,src,tile),True)
  assert len(u)==int(r['tiles']) and missing<=u
  bad=int(np.sum(~np.isfinite(z+dz)))
  notes=[];assert v['国家或地区']==country
  for tag in sorted(missing):
   prefix=dict(JP='国土地理院 DEM z14 原始文本，bin 内为原样 txt 响应，北在前，256×256，e 表示无值',FR='IGN RGE ALTI 地面 WMS 原始 BIL，CRS:84，512×512，北在前，小端单精度',US='USGS 3DEP 原始 GeoTIFF，EPSG:4326，512×512')[src]
   why=f'{prefix}。同一原件的边界邻格 {tag}，约 10 米站位的 12 邻格及各 3×3 子点覆盖检查共 {len(p)} 站，缺失 {bad} 站。不改旧测绘及路线。'
   if tag in g:notes.append(dict(资源路径=g[tag]['路径'],关联依据=why))
   else:
    meta=found[src,tag]
    notes.append(dict(文件=meta['file'],SHA256=meta['sha'],来源=meta['url'],发布机构=agency,产品=prod,地区=country,批次='20261226-'+str(n),关联依据=why))
  name=orig+'.gpx'
  doc={k:v[k]for k in ['来源类型','路线ID','年份','年份依据','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
  doc.update(来源编号=orig,文件=name,来源页=o.get('来源页')or o['下载地址'],下载地址=o['下载地址'],已核对=True,独立测绘=notes)
  assert o['下载地址'].startswith('https://') and doc['运动依据'] and doc['年份依据']
  for k in ['赛事或发布机构','组别或线路','国家或地区','文件']:assert safe(doc[k]),(k,doc[k])
  if v['运动类型']:assert safe(v['运动类型'])
  print(n,orig,len(p),len(u),bad,flush=True)
  results[n].append(dict(version=vid,original=v['SHA256'],key=r['key'],src=src,tiles=len(u),missing=r['missing'],reuse=r['later'],stations=len(p),bad=bad))
  items[n].append(doc)
  if publish:
   f=path288(n,name)
   if not f.exists():
    with f.open('xb')as fp:fp.write(raw.read_bytes())
   assert sha(f)==v['SHA256']
 for n in nums:
  assert len(items[n])=={288:9,289:1,290:2,291:1,292:1,293:4}[n]
  if publish:
   j=path288(n,'job.json')
   if not j.exists():
    with j.open('x',encoding='utf8')as fp:json.dump(dict(items=items[n]),fp,ensure_ascii=False,indent=1)
   assert load(j)==dict(items=items[n])
   file='扩边核验294_'+str(n)+'.csv';save(file,results[n])
   print('job',n,sha(j),sha(H/file))
if __name__=='__main__':prep294(list(map(int,filter(str.isdigit,sys.argv[1:]))),'--job'in sys.argv)
~~~~~

## 早期/采集接续-135/public155.py

同文位置 后期/public155.py

原文 SHA-256 e5135e0ad340b000f45ce978f4c66d651f8a1dd54b173f8e4080552a6b40d4fc

~~~~~python
"""Search official public catalogs for downloadable named hiking routes. No user tracks or location requests."""
from csdi146 import *
from urllib.parse import urlencode
def look155(n):
 if n==155:
  base='<source-url>
  refs={base+urlencode(q):'fr'+str(i)+'.json'for i,q in enumerate([
    dict(q='randonnée',format='gpx',page_size=80),dict(q='circuits pédestres',page_size=70),dict(q='randonnée pédestre',page_size=100),dict(q='randonnées',format='kml',page_size=70)])}
 elif n==156:
  base='<source-url>
  refs={base+urlencode(dict(q=s,rows=60)):'ca'+str(i)+'.json'for i,s in enumerate(['hiking trails','hiking GPX','recreation trails British Columbia'])}
 elif n==157:
  base='<source-url>
  refs={base+urlencode(dict(q=s,rows=60)):'us'+str(i)+'.json'for i,s in enumerate(['hiking trails','hiking GPX'])}
 elif n==158:
  base='https://www.ign.es/wcs/'
  refs={'https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign':'ign.html','https://www.ign.es/web/ign/portal/datos-abiertos':'license.html','https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign-buscar-servicios':'sources.html'}
 else:raise ValueError(n)
 g=input146(n);download(g,refs,delay=4.0)
 out={}
 for u,s in refs.items():
  a=file(g,s)
  if not a.exists():continue
  if n!=158:
   z=load(a);rows=z['data'] if n==155 else z['result']['results']
   types=Counter((w.get('format')or '').lower() for r in rows for w in r['resources'])
   print(n,s,len(rows),types.most_common(7),flush=True)
  out[s]=dict(url=u,sha=sha(a))
 write(f'公用目录{n}.json',out)
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(look155,[155,156,157,158]))
~~~~~

## 早期/采集接续-135/public237.py

同文位置 后期/public237.py

原文 SHA-256 364071eea8ef38b4bf943dd838c32c2b12c49d97cd171bb9fb0c1390deeca24a

~~~~~python
"""Independent terrain source and licensing search. Public catalogues only, no route geometry sent."""
from geodirect200 import later
import search134 as web
import sys
P237={
237:{'pl':'https://www.geoportal.gov.pl/en/data/digital-terrain-model-dtm/','nmt':'https://www.geoportal.gov.pl/pl/dane/numeryczny-model-terenu-nmt/','wcs':'https://www.geoportal.gov.pl/pl/usluga/uslugi-pobierania-wcs/','gugik':'https://www.gov.pl/web/gugik','geo':'https://mapy.geoportal.gov.pl/','open':'https://dane.gov.pl/'},
238:{'by':'https://geodaten.bayern.de/','open':'https://www.ldbv.bayern.de/produkte/weitere/opendata.html','bw':'https://www.lgl-bw.de/','bwd':'https://opengeodata.lgl-bw.de/','de':'https://www.bayernportal.de/','laz':'https://www.ldbv.bayern.de/produkte/3dprodukte/gelaende.html','dop':'https://geodatenonline.bayern.de/'},
239:{'at':'https://data.bev.gv.at/','geo':'https://www.geoland.at/','tirol':'https://www.tirol.gv.at/data/','tirold':'https://gis.tirol.gv.at/','austria':'https://www.data.gv.at/','salz':'https://www.salzburg.gv.at/sagis','vienna':'https://www.bev.gv.at/','kt':'https://www.ktn.gv.at/','stmk':'https://www.landesentwicklung.steiermark.at/'},
240:{'norge':'https://www.kartverket.no/en/geodata/terrain-models','ts':'https://hoydedata.no/','ngk':'https://kartkatalog.geonorge.no/','kart':'https://data.kartverket.no/','natur':'https://www.norgesnasjonalparker.no/','ut':'https://ut.no/','reiso':'https://www.visitnorway.com/','dnt':'https://www.dnt.no/','vest':'https://www.fjordnorway.com/en','nas':'https://www.nasjonaleturistveger.no/en/'}
}
if __name__=='__main__':
 web.input125=later
 from concurrent.futures import ThreadPoolExecutor
 web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 for n in map(int,sys.argv[1:]):
  assert not (web.H/f'供给查询{n}.json').exists()
  web.browse134(n,P237[n])
~~~~~

## 早期/采集接续-135/public248.py

同文位置 后期/public248.py

原文 SHA-256 b8ddb9510113b57a25d15246ed3fe0e933354c4e1b97a53bba670d438a4aedde

~~~~~python
"""Public source availability. Static landing pages only. Check each publisher's access rules and permissions."""
from geodirect200 import later
from concurrent.futures import ThreadPoolExecutor
import search134 as web
import sys
targets248={
 248:{'es':'https://www.idee.es/','icv':'https://icv.gva.es/','global':'https://idev.gva.es/','open':'https://dadesobertes.gva.es/','mdt':'https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura','mdt02':'https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt02-segunda-cobertura','pnoa':'https://pnoa.ign.es/','cv':'https://www.femecv.com/'},
 249:{'bc':'https://www.buffalocreektrails.org/','nps':'https://www.nps.gov/subjects/trails/index.htm','az':'https://aztrail.org/','ut':'https://stateparks.utah.gov/','va':'https://www.dcr.virginia.gov/state-parks/','oh':'https://www.metroparks.net/','ch':'https://www.clevelandmetroparks.com/','nc':'https://www.ncparks.gov/','wy':'https://www.wyotrails.state.wy.us/','ny':'https://parks.ny.gov/','mn':'https://www.dnr.state.mn.us/state_parks/index.html','or':'https://stateparks.oregon.gov/','king':'https://kingcounty.gov/','ca':'https://www.parks.ca.gov/','eb':'https://www.ebparks.org/','out':'https://www.parksconservancy.org/','marin':'https://www.parks.marincounty.org/','pc':'https://www.pcta.org/'},
 250:{'va':'https://www.hikingupward.com/','nj':'https://www.njhiking.com/','ny':'https://www.nynjtc.org/','hike':'https://hikingguy.com/','bct':'https://www.bayarearidge.org/','socal':'https://socalhiker.net/','wnc':'https://www.hikewnc.info/','adk':'https://adk.org/','rt':'https://redwoodhikes.com/','ar':'https://www.atlantatrails.com/','wi':'https://www.iceagetrail.org/','atc':'https://appalachiantrail.org/','amc':'https://www.outdoors.org/','sc':'https://www.scenictrails.org/'},
 251:{'walk':'https://www.walkni.com/','devon':'https://www.exploredevon.info/','pk':'https://www.peakdistrict.gov.uk/','ld':'https://www.lakedistrict.gov.uk/','nw':'https://www.northumberlandnationalpark.org.uk/','moor':'https://www.northyorkmoors.org.uk/','south':'https://www.southdowns.gov.uk/','nf':'https://www.newforestnpa.gov.uk/','sw':'https://www.southwestcoastpath.org.uk/','ex':'https://www.exmoor-nationalpark.gov.uk/','dar':'https://www.dartmoor.gov.uk/','nh':'https://www.nationaltrail.co.uk/en_GB/','yd':'https://www.yorkshiredales.org.uk/','land':'https://environment.data.gov.uk/','ea':'https://environment.data.gov.uk/DefraDataDownload/'}
}
if __name__=='__main__':
 web.input125=later
 web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 for n in map(int,sys.argv[1:]):
  assert not (web.H/f'供给查询{n}.json').exists()
  web.browse134(n,targets248[n])
~~~~~

## 早期/采集接续-135/public295.py

同文位置 后期/public295.py

原文 SHA-256 2cdc8127d648c5edc9011ce3e6e80d66aa9cf80c3c42ee5a1557c6aecf2800e0

~~~~~python
"""Publisher catalogues and terms only. No coordinates submitted."""
from geodirect200 import later
from concurrent.futures import ThreadPoolExecutor
import search134 as web
import sys
DIR295={
 295:{'hok':'https://hokkaidowilds.org/','hak':'https://www.hakone.or.jp/','alps':'https://www.alpen-route.com/en/','hakuba':'https://www.vill.hakuba.lg.jp/','tokyo':'https://www.tokyowalk.jp/','miya':'https://www.miyagiolle.jp/','trail':'https://www.longtrail.jp/','kumano':'https://www.pref.wakayama.lg.jp/','visithok':'https://www.visit-hokkaido.jp/','yama':'https://www.yamanashi-kankou.jp/','kyoto':'https://www.kyoto-trail.net/','izu':'https://www.izugeopark.org/','tozan':'https://www.pref.nagano.lg.jp/','chubu':'https://www.chubu-kankou.jp/'},
 296:{'swiss':'https://www.swisstopo.admin.ch/en/height-model-swissalti3d','geo':'https://www.geo.admin.ch/en/','data':'https://data.geo.admin.ch/','stac':'https://data.geo.admin.ch/api/stac/v0.9/','dl':'https://www.swisstopo.admin.ch/en/free-geodata','hike':'https://www.schweizer-wanderwege.ch/','grau':'https://www.graubuenden.ch/en','lucerne':'https://www.luzern.com/en/'},
 297:{'tnm':'https://apps.nationalmap.gov/','map':'https://www.nationalmap.gov/','elev':'https://registry.opendata.aws/usgs-lidar/','ept':'https://usgs.entwine.io/','pub':'https://prd-tnm.s3.amazonaws.com/','meta':'https://tnmaccess.nationalmap.gov/','az':'https://www.azgs.arizona.edu/','pa':'https://www.pasda.psu.edu/','wa':'https://lidarportal.dnr.wa.gov/','vt':'https://geodata.vermont.gov/','nc':'https://www.nconemap.gov/','va':'https://vgin.vdem.virginia.gov/','ma':'https://www.mass.gov/orgs/massgis-bureau-of-geographic-information','or':'https://www.oregongeology.org/lidar/'}
}
if __name__=='__main__':
 web.input125=later
 web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 for n in map(int,sys.argv[1:]):
  assert not (web.H/f'供给查询{n}.json').exists() and not later(n).exists()
  web.browse134(n,DIR295[n])
~~~~~

## 早期/采集接续-135/rasters214.py

同文位置 后期/rasters214.py

原文 SHA-256 6070de555999bf412974522a7ccedefbf9935eba2b4b7395b2a3cf48a9a90983

~~~~~python
"""Deduplicate verified public IGN WMS tiles across pending tasks. Only store primary responses in routekit inbox."""
from batch108 import *
from survey214 import later,meta214,S214
from batch108 import batch as prior
def batch(n):return later(n)if n>=214 else prior(n)
from urllib.parse import urlencode
import threading
def url108(tag):
 i,j=map(int,tag.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
 assert -5<b[0]<9 and 42<b[1]<51.3
 return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
def validate108(b):
 assert len(b)==1048576
 z=np.frombuffer(b,'<f4')
 ok=np.isfinite(z)&(z>-500)&(z<5000)
 assert ok.any() and z[ok].min()<z[ok].max() and np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
def plan108(nums):
 assets={r['来源']:r for r in lib.lib.lastindex('资源') if r.get('产品')=='RGE-ALTI'}
 own={};seen={};needed=[]
 for n in range(214,max(nums)+1):
  f=H/f'采集核对{n}.json'
  if not f.exists():continue
  meta=meta214(n,S214)
  spec=load(f);folder=batch(n)
  assert spec['folder']==folder.name
  d={r['key']:r['link']for r in meta['routes']};assert all(d.get(r['key'])==r['link']for r in spec['inputs'])
  check=set()
  for r in spec['inputs']:
   path=file(folder,r['link'].split('/')[-1]);assert sha(path)==r['hash']
   masks,xy,km,_=lib.lib.gridset(path,lib.lib.U);assert set(masks)==set(r['grids'])
   check.update(masks)
  assert check==set(spec['tiles']) and 0<len(spec['inputs'])<=20
  c=Counter()
  for t in sorted(check):
   if t in {'55_944','56_944','64_930'}:c['off grid']+=1;continue
   u=url108(t)
   if u in assets:c['registered']+=1;continue
   if t in seen:c['shared']+=1;continue
   seen[t]=n;g=file(folder,'rgealti_512_'+t+'.bin')
   if g.exists():validate108(g.read_bytes());c['received']+=1;continue
   if n not in nums:continue
   c['new']+=1;needed.append((t,n,u,g))
  if n in nums:print('tiles',n,c,flush=True)
 return sorted(needed,key=lambda item:nums.index(item[1]))
def run108(nums,tag):
 todo=plan108(nums);print('pool',len(todo),flush=True)
 if not todo:return
 if '--get'not in sys.argv:return
 log=H/f'格网取回{tag}.jsonl'
 assert log.resolve().parent==H and not log.exists()
 robot=rp.RobotFileParser()
 auth=lambda r:r
 res=requests.get('https://data.geopf.fr/robots.txt',allow_redirects=False,timeout=(14,40),auth=auth)
 if res.status_code not in (200,404):raise ValueError(('robots',res.status_code))
 robot.parse(res.text.splitlines() if res.status_code==200 else [])
 assert all(robot.can_fetch('*',u)for t,n,u,g in todo)
 wait=max(5.0,robot.crawl_delay('*')or 0.)
 local=threading.local();stop=threading.Event();lock=threading.Lock();clock=[time.monotonic()]
 def fetch(q):
  t,n,u,g=q
  if not hasattr(local,'session'):
   local.session=requests.Session();local.session.auth=auth
  for i in range(2):
   if stop.is_set():return 'stopped'
   before=time.monotonic();error='';digest=''
   try:
    with lock:
     time.sleep(max(0,clock[0]+wait-time.monotonic()));clock[0]=time.monotonic()
    if stop.is_set():return 'stopped'
    with local.session.get(u,timeout=(18,90),stream=True,allow_redirects=False)as resp:
     if resp.status_code in (401,403,429):stop.set()
     if resp.status_code!=200:raise ValueError('HTTP '+str(resp.status_code))
     blob=resp.raw.read(1048577,decode_content=True)
    validate108(blob)
    with g.open('xb')as w:w.write(blob)
    digest=sha(g);assert digest==hashlib.sha256(blob).hexdigest()
   except Exception as exc:
    error=type(exc).__name__+(' '+str(exc)[:32] if isinstance(exc,ValueError)else '')
   with lock:
    with log.open('a',encoding='utf8')as s:s.write(json.dumps(dict(task=n,tile=t,origin=u,attempt=i+1,error=error,sha=digest,seconds=round(time.monotonic()-before,2)))+'\n')
   if not error:return 'ok'
   if g.exists() or stop.is_set():break
   time.sleep(4)
  return error
 with ThreadPoolExecutor(1)as pool:
  c=Counter()
  for i,v in enumerate(pool.map(fetch,todo),1):
   c[v]+=1
   if i%10==0 or i==len(todo) or v!='ok':print(i,dict(c),flush=True)
if __name__=='__main__':
 nums=[int(v)for v in sys.argv[2:]if v.isnumeric()]
 assert re.fullmatch('[0-9]{3}[a-z]?',sys.argv[1])
 assert nums and 214<=min(nums)<=max(nums)<=236
 run108(nums,sys.argv[1])
~~~~~

## 早期/采集接续-135/receipt105.py

同文位置 后期/receipt105.py

原文 SHA-256 111371cfd088a461f98cc47f1600883435a21bc06ebc2f3c63a4d1a9b94de028

~~~~~python
"""Reconcile v1.0.1 registered versions, raw hashes, supplied grids and all central associations before admission."""
from space105 import *
from hkreceipt150 import state150
from rasters108 import url108,validate108
import sys
LOCK105='27770f8cc23b6ea39e6a8bc719e00e788563545629f9c2577eed079808a80332'
BADS={'55060':{'55_944'}}
def check105():
 assert sha(H/'空间冻结105.json')==LOCK105 and __debug__
 doc=load(H/'空间冻结105.json')
 for k,h in doc['scripts'].items():assert sha(H/k)==h,k
 return {r['key']:r for r in read(H/'短线扩样105.csv')}
def reconcile(last,nums):
 assert nums==sorted(set(nums))and all(k in NUM105 for k in nums)
 cases=check105();rows=[];items=[];kept={};jobs={};inputs={}
 a,b,assets,refs=state150(last)
 for n in nums:
  g=group170(n);job=g/'job.json'
  assert job.resolve()==job and job.is_file()
  spec=load(H/f'采集核对{n}.json')
  samples=H/f'逐点覆盖{n}.csv';valid={r['key']:r for r in read(samples)}
  jobs[str(n)]=sha(job);inputs[samples.name]=sha(samples)
  assert len(valid)==len(spec['inputs'])and g.name==spec['folder']
  for r,x in zip(spec['inputs'],load(job)['items'],strict=True):
   k=r['key'];q=cases[k];source=a[k];sid=source['版本ID'];v=b[sid];h=v['SHA256']
   assert sid==v['路线ID']+'-01'and k==x['来源编号']==source['来源编号'] and q['batch']==str(n)
   assert source['下载地址']==x['下载地址']==r['link'] and x['运动类型']==v['运动类型']==q['sport']
   assert v['年份']is None and v['来源类型']=='公共步道'and v['国家或地区']=='法国'and v['赛事或发布机构']==x['赛事或发布机构']
   raw=v['目标路径'];orig=g/x['文件'];assert orig.resolve()==orig and orig.parent==g
   assert h==source['路线摘要']==x['SHA256']==sha(orig)==sha(S.locate(raw))==q['hash']==r['hash']
   masks,pts,km,xy=S.gridset(orig,S.U)
   assert sorted(masks)==r['grids']and len(pts)==r['samples']==int(valid[k]['samples']) and abs(km-float(q['km']))<1.e-6
   documented=set()
   if '未采用的 IGN 格网为 ' in x.get('补充证据',''):
    documented=set(x['补充证据'].split('未采用的 IGN 格网为 ')[1].split('，整线')[0].split(', '))
   assert all(re.fullmatch('[0-9]+_[0-9]+',w)for w in documented)
   missing=documented;expected=set(masks)-missing;assert BADS.get(k,set())<=missing<=set(masks)
   provided={};links=[];types=Counter()
   for t in refs[sid]:
    name=t['资源路径'];asset=assets[name]
    assert asset['SHA256']==t['资源摘要'] and t['路线摘要']==h
    cat=asset['类别']
    if cat not in ('JAXA','NASA','独立测绘'):continue
    if cat=='独立测绘':
     assert asset.get('产品')=='RGE-ALTI' and asset['发布机构']=='IGN'
     tag=asset68(asset)
     assert tag and asset['来源']==url108(tag)and tag in expected and tag not in provided
     provided[tag]=name
    if name not in kept:assert sha(S.locate(name))==asset['SHA256']
    kept[name]=asset;links.append(name);types[cat]+=1
   assert set(provided)==expected and types['JAXA']and types['NASA']
   expected_hash={assets[z]['SHA256']for z in provided.values()}
   verified=set()
   for w in x['独立测绘']:
    if '资源路径'in w:verified.add(assets[w['资源路径']]['SHA256'])
    else:
     z=g/w['文件'];assert z.resolve()==z and z.parent==g and sha(z)==w['SHA256']
     verified.add(w['SHA256'])
   assert expected_hash==verified and len(x['独立测绘'])==len(expected)
   ok=np.ones(len(pts),bool)
   for tag,parts in masks.items():
    if tag in missing:
     for idx,iy,ix in parts:ok[idx]=False
    else:
     blob=S.locate(provided[tag]).read_bytes();validate108(blob);z=np.frombuffer(blob,'<f4').reshape(512,512)
     for idx,iy,ix in parts:ok[idx]&=np.isfinite(z[iy,ix])&(z[iy,ix]>-500)&(z[iy,ix]<5000)
   gaps=int((~ok).sum())
   assert gaps==int(valid[k]['gaps'])and int(ok.sum())==int(valid[k]['valid'])
   items.append(dict(r,batch=n,raw=raw,route=v['路线ID'],version=sid,links=sorted(links),source=spec['source'],missing=sorted(missing),gaps=gaps))
   rows.append(dict(key=k,version=sid,sport=v['运动类型'],km=km,batch=n,raw=h,grids=len(provided),JAXA=types['JAXA'],NASA=types['NASA'],gaps=gaps,missing='/'.join(sorted(missing)),keep=q['distinct'],short=q['short'],cohort=q['cohort'],group=q['group']))
 assert len(set(r['version']for r in rows))==len(rows)
 stem=f'短线回查105_{last}';v=H/(stem+'.csv')
 if not v.exists():save(v.name,rows)
 assert [r['raw']for r in read(v)]==[r['raw']for r in rows]
 info=dict(stage=last,exp=ROOT87,space=LOCK105,script=sha(H/'receipt105.py'),jobs=jobs,coverage=inputs,index=sha(v),inputs=items,assets=kept)
 f=H/(stem+'.json')
 if not f.exists():write(f.name,info)
 assert load(f)==info
 print(last,nums,len(rows),len(kept),sum(not r['gaps']and r['keep']=='1'for r in rows),[r['key']for r in rows if r['gaps']],sha(f))
if __name__=='__main__':reconcile(int(sys.argv[1]),list(map(int,sys.argv[2:])))
~~~~~

## 早期/采集接续-135/receiptbev108.py

同文位置 后期/receiptbev108.py

原文 SHA-256 c88e25a4ab9a54b5d625e0eb63890bd441db5dddb32607b6d7c4790d0b6e46ea

~~~~~python
"""Verify task receipts against the fixed public source IDs and actually linked COG byte ranges."""
from supplement247 import *
from forward107 import cases107
from common87 import read,index87
MAP108={'公布公里':('km','km'),'官方公里':('km','km'),'官方累计爬升米':('up','m'),'公布升':('up','m'),'up':('up','m'),'官方累计下降米':('down','m'),'公布降':('down','m'),'down':('down','m')}
def receipt108(last,slot):
 valid107();groups=cases107(N107);prior=sealed247()
 for f,h in load(H/'奥地利双源107.json')['plan']['code'].items():assert sha(H/f)==h
 proof=H/f'奥地利交接107_{slot}.json';assert proof.is_file()and proof.resolve().parent==H
 a=load(proof);assert a['model']==A107 and a['space']==N107 and a['script']==sha(H/'supplement247.py')
 assert sha(H/f'奥地利交接107_{slot}.csv')==a['coverage']
 srcs,versions,assets,refs=state150(last)
 task=file(ROOT,'job_'+slot+'.json')
 assert sha(task)==a['receipt']
 lines=prior['lines'][a['first']:a['stop']]
 pub=defaultdict(list)
 for row in index87('公布数据',last):
  if row['版本ID']in {r['version']for r in lines}:pub[row['版本ID']].append(row)
 source=load(task)['items'];docs={};entries=[]
 items=read(H/f'奥地利交接107_{slot}.csv')
 for r,job,check in zip(lines,source,items,strict=True):
  k=r['key'];sid=r['version'];x=srcs[k];v=versions[sid];g=groups[k]
  assert check['key']==k==job['来源编号']and check['version']==sid==x['版本ID']==g['version']
  assert job['路线ID']==v['路线ID']==x['路线ID']==check['route']
  assert r['sha']==sha(S.locate(v['目标路径']))==v['SHA256']==x['路线摘要']==job['SHA256']==check['source']
  assert job['下载地址']==x['下载地址'] and str(job['年份'])==str(v['年份'])==g['year']and job['运动类型']==v['运动类型']
  assert v['国家或地区']=='奥地利'and v['来源类型']=='赛事原版'and not g['reason']and g['independent']=='1'
  wanted={}
  for z in job['独立测绘']:
   if '文件'in z:fn=z['文件'];h=z['SHA256']
   else:
    t=assets[z['资源路径']];fn=Path(t['路径']).name;h=t['SHA256']
   rec=a['resources'][fn];assert rec['sha']==h
   assert fn not in wanted;wanted[fn]=h
  links=[];found=set();cats=defaultdict(list)
  for link in refs[sid]:
   u=link['资源路径'];t=assets[u];cat=t['类别']
   assert link['资源摘要']==t['SHA256']and link['路线摘要']==r['sha']
   if cat in ('JAXA','NASA'):
    assert sha(S.locate(u))==t['SHA256'];cats[cat].append(u);continue
   if cat!='独立测绘'or t.get('产品')!='ALS-DTM-1m':continue
   fn=Path(u).name;h=t['SHA256'];rec=a['resources'][fn]
   assert t['发布机构']=='BEV' and t['产品版本']=='20250915' and t['来源']==rec['origin']
   assert fn not in found and sha(S.locate(u))==h==wanted[fn]==rec['sha']
   assert rec['status']==206 and rec['content']==f"bytes {rec['lo']}-{rec['hi']}/{rec['size']}"
   found.add(fn);links.append(fn)
   entry=dict(path=u,sha=h,header=rec)
   if fn in docs:assert docs[fn]==entry
   docs[fn]=entry
  assert cats['JAXA']and cats['NASA']and found==set(wanted) and len(found)==int(check['resources']) and int(check['missing'])==0
  numbers=defaultdict(set);links_pub=set()
  for rr in pub[sid]:
   assert rr['路线ID']==v['路线ID']and rr['路线摘要']==r['sha']
   if rr['字段']not in MAP108:continue
   tag,unit=MAP108[rr['字段']]
   assert rr['单位']==unit and rr['来源'].startswith('https://')
   value=float(rr['原值']);assert np.isfinite(value)and value>=0
   numbers[tag].add(value);links_pub.add(rr['来源'])
  for vals in numbers.values():assert len(vals)==1
  measure={key:next(iter(val))for key,val in numbers.items()}
  entries.append(dict(key=k,route=v['路线ID'],version=sid,raw=r['raw'],sha=r['sha'],year=v['年份'],basis=v['年份依据'],association=v.get('来源关联年份'),group=g['group'],org=v['赛事或发布机构'],race=v['组别或线路'],url=x['下载地址'],press=sorted(links_pub),values=measure,sources={lab:sorted(lst)for lab,lst in cats.items()},files=sorted(found)))
 assert set(docs)==set(a['resources'])
 f=H/f'奥地利回查108_{slot}.json'
 book=dict(stage=last,slot=slot,prior=sha(proof),script=sha(H/'receiptbev108.py'),model=A107,items=entries,docs=docs)
 if not f.exists():write(f.name,book)
 assert load(f)==book
 print(slot,last,len(entries),len(docs),sum('km'in v['values'] for v in entries),sha(f))
if __name__=='__main__':receipt108(int(sys.argv[1]),sys.argv[2])
~~~~~

## 早期/采集接续-135/recheck252.py

同文位置 后期/recheck252.py

原文 SHA-256 a9f9007289e490c6019e7cc89e72872fe18e21f5485892ebac6000dc8d54a05f

~~~~~python
"""Revisit the one fixed public 0.04-degree WCS coverage, after the earlier connectivity failure."""
from geodirect200 import later
from mdtretry103 import *
def trial252():
 doc=inventory()
 assert doc==load(H/'西班牙库存103.json')and len(doc['missing'])==87
 pre=load(H/'西班牙复核137.json')
 assert pre['verified']==False and pre['stop']in ['ConnectionError','ConnectTimeout','ReadTimeout']
 tag=doc['missing'][0];assert tag==pre['key'] and url(tag)==pre['url']
 g=later(252);g.mkdir(exist_ok=True)
 dest=g/(tag+'.tif');f=H/'西班牙接续252.json';assert dest.resolve()==dest and dest.parent==g and not dest.exists() and not f.exists()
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
if __name__=='__main__':trial252()
~~~~~

## 早期/采集接续-135/retry247.py

同文位置 后期/retry247.py

原文 SHA-256 9f2420ce3bda12d403fa70a441c95f59088a0efce15ae063e0757b644906ced2

~~~~~python
"""One bounded retry for three already-processed gaps. No overlap with the main reader."""
from chunks247 import *
def retry247():
 q=sealed247();t={v['sheet']:v for v in index247().values()}
 h=H/'奥地利响应247_body2.jsonl';rows=[json.loads(x)for x in h.read_bytes().splitlines(True)if x.endswith(b'\n')]
 assert not any(r.get('status')in (401,403,429)for r in rows)
 attempted={(r['sheet'],r['lo'],r['hi']) for r in rows if r.get('error')in ('ConnectionError','ReadTimeoutError')}
 assert len(attempted)>=3
 plans=[]
 for j in (90,98,106):
  d=q['parts'][j];k=d['sheet'];lo=d['lo'];hi=d['hi']
  assert (k,lo,hi)in attempted and not file(ROOT,f'{k}_{lo}_{hi}.bin').exists()
  plans.append((j,k,lo,hi,d))
 assert any(r['sheet']==q['parts'][136]['sheet']and r['lo']==q['parts'][136]['lo']and 'sha'in r for r in rows)
 c=Client247('body_backfill')
 if c.delay>3:print('defer',c.delay);return
 c.delay=15
 for j,k,lo,hi,d in plans:
  u=c.fetch(k,lo,hi,t[k]['etag'])
  if c.stopped or u.get('status',206)!=206 or u.get('error','').startswith(('ValueError','AssertionError')):break
  if 'error'in u:print(j,u['error']);continue
  f=file(ROOT,u['path'])
  assert u['size']==t[k]['size'] and sha(f)==u['sha']
  assert len(list(boundaries247(f.read_bytes(),d,t[k])))==len(d['ids'])
  print(j,'valid',u['sha'],flush=True)
if __name__=='__main__':retry247()
~~~~~

## 早期/采集接续-135/retry247a.py

同文位置 后期/retry247a.py

原文 SHA-256 509ccf7f985c836704e0aa85877e89c84ad9e86c7ea43f2c5d9c4a2fe9445e4f

~~~~~python
"""One bounded retry for a failed connection, after earlier 90+98 complete. No overlap with the main reader."""
from chunks247 import *
def retry247():
 q=sealed247();t={v['sheet']:v for v in index247().values()}
 h=H/'奥地利响应247_body2.jsonl';rows=[json.loads(x)for x in h.read_bytes().splitlines(True)if x.endswith(b'\n')]
 assert not any(r.get('status')in (401,403,429)for r in rows)
 attempted={(r['sheet'],r['lo'],r['hi']) for r in rows if r.get('error')in ('ConnectionError','ReadTimeoutError')}
 assert len(attempted)>=3
 plans=[]
 for j in (106,):
  d=q['parts'][j];k=d['sheet'];lo=d['lo'];hi=d['hi']
  assert (k,lo,hi)in attempted and not file(ROOT,f'{k}_{lo}_{hi}.bin').exists()
  plans.append((j,k,lo,hi,d))
 assert any(r['sheet']==q['parts'][136]['sheet']and r['lo']==q['parts'][136]['lo']and 'sha'in r for r in rows)
 previous=[json.loads(x) for x in (H/'奥地利响应247_body_backfill.jsonl').read_bytes().splitlines()];assert len(previous)==3 and previous[-1].get('error')=='ConnectionError' and previous[-1].get('status')is None
 c=Client247('body_gap106')
 if c.delay>3:print('defer',c.delay);return
 c.delay=15
 for j,k,lo,hi,d in plans:
  u=c.fetch(k,lo,hi,t[k]['etag'])
  if c.stopped or u.get('status',206)!=206 or u.get('error','').startswith(('ValueError','AssertionError')):break
  if 'error'in u:print(j,u['error']);continue
  f=file(ROOT,u['path'])
  assert u['size']==t[k]['size'] and sha(f)==u['sha']
  assert len(list(boundaries247(f.read_bytes(),d,t[k])))==len(d['ids'])
  print(j,'valid',u['sha'],flush=True)
if __name__=='__main__':retry247()
~~~~~

## 早期/采集接续-135/retry247b.py

同文位置 后期/retry247b.py

原文 SHA-256 a5dab22b18faaf580ff0b54ba248948069fd0ce7ae618e1acc655306af084907

~~~~~python
"""Retry two past connection failures exactly once. Reject changed responses."""
from chunks247 import *
def retry247():
 q=sealed247();t={v['sheet']:v for v in index247().values()}
 h=H/'奥地利响应247_body2.jsonl';rows=[json.loads(x)for x in h.read_bytes().splitlines(True)if x.endswith(b'\n')]
 assert not any(r.get('status')in (401,403,429)for r in rows)
 attempted={(r['sheet'],r['lo'],r['hi']) for r in rows if r.get('error')in ('ConnectionError','ReadTimeoutError')}
 assert len(attempted)>=3
 plans=[]
 for j in (144,147):
  d=q['parts'][j];k=d['sheet'];lo=d['lo'];hi=d['hi']
  assert (k,lo,hi)in attempted and not file(ROOT,f'{k}_{lo}_{hi}.bin').exists()
  plans.append((j,k,lo,hi,d))
 assert any(r['sheet']==q['parts'][201]['sheet']and r['lo']==q['parts'][201]['lo']and 'sha'in r for r in rows)
 c=Client247('body_gap144')
 if c.delay>3:print('defer',c.delay);return
 c.delay=15
 for j,k,lo,hi,d in plans:
  u=c.fetch(k,lo,hi,t[k]['etag'])
  if c.stopped or u.get('status',206)!=206 or u.get('error','').startswith(('ValueError','AssertionError')):break
  if 'error'in u:print(j,u['error']);continue
  f=file(ROOT,u['path'])
  assert u['size']==t[k]['size'] and sha(f)==u['sha']
  assert len(list(boundaries247(f.read_bytes(),d,t[k])))==len(d['ids'])
  print(j,'valid',u['sha'],flush=True)
if __name__=='__main__':retry247()
~~~~~

## 早期/采集接续-135/score106.py

同文位置 后期/score106.py

原文 SHA-256 59894f5f389765819bac85ead87022b28c5b73a0929bb10b8ee53d748f6b164c

~~~~~python
"""Report eligible public training material without altering the 65 or 91 development denominators."""
from forward105 import *
from contextlib import ExitStack
from collections import Counter
def combine106(pairs):
 cases=check105();sources={};files={};cast=[];extra=[]
 for stage,lock in pairs:
  name=f'原线冻结105_{stage}.json';f=H/name;assert sha(f)==lock
  meta=load(f);info=meta['plan']
  assert info['space']==LOCK105 and info['algorithm']==sha(H/'forward105.py')and info['stage']==stage
  for k,v in {**info['src'],**info['weights'],**meta['files']}.items():assert sha(H/k)==v
  found,_,assets=inputs105(stage,info['receipt'])
  for k in found:assert k not in sources;sources[k]=stage
  files[name]=lock;cast+=list(found);extra+=meta['extra']
 assert len(cast)==len(cases)==396 and set(cast)==set(cases)
 out=dict(entries=sources,parts=files,extra=extra,method=sha(H/'score106.py'),space=LOCK105)
 f=H/'短线汇总冻结106.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(len(cast),'halos',len(extra),'lock',sha(f))
def sealed106(lock):
 f=H/'短线汇总冻结106.json';assert sha(f)==lock
 a=load(f);assert a['method']==sha(H/'score106.py')and a['space']==LOCK105
 rows={};active={};assets={};inputs={}
 for fname,ref in a['parts'].items():
  f=H/fname;assert sha(f)==ref
  meta=load(f);n=meta['plan']['stage']
  for k,v in meta['files'].items():assert sha(H/k)==v
  for r in read(f.with_suffix('.csv')):active[r['key'],r['dem']]=r
  part,x,sub=inputs105(n,meta['plan']['receipt'])
  for k,r in part.items():assert a['entries'][k]==n;inputs[k]=r
  for k,v in sub.items():
   if k in assets:assert v==assets[k]
   assets[k]=v
  rows.update({k:x[k]for k in part})
 assert len(rows)==len(inputs)==396 and len(active)==792
 return rows,inputs,assets,active,a['entries']
def summarize106(raw):
 out=[];checks=[]
 for kind in ('徒步','越野跑','全部'):
  for source in ('JAXA','NASA'):
   for level in ('常规','短常规','中常规','长常规','低','挑战','独立增量'):
    def use(q):
     if q['dem']!=source or kind not in ('全部',q['sport']):return False
     if level in (q['level'],q['cohort']):return True
     return q['level']=='常规'and level==('短常规'if q['short']else'中常规'if q['km']<30 else'长常规')
    chosen=[v for v in raw if use(v)]
    if not chosen:continue
    base=[v for v in chosen if v['model']=='1.4.0']
    groups=sorted({v['group']for v in base});nf=len(groups)
    table={v:i for i,v in enumerate(groups)}
    ix=np.array([table[v['group']]for v in base])
    scale=1/np.bincount(ix)[ix]
    idx=np.random.default_rng(10601).integers(0,nf,size=(2000,nf))
    weights=np.bincount((idx+np.arange(2000)[:,None]*nf).ravel(),minlength=2000*nf).reshape(2000,nf)[:,ix]*scale[None,:]
    field='rate'if level in ('低','独立增量')else'pct'
    def vec(a,name):return np.array([v[name]for v in a])
    def draw(a):
     values=vec(a,field);order=np.argsort(values);index=(np.cumsum(weights[:,order],axis=1)>=.90*nf-1e-9).argmax(axis=1)
     return values[order][index]
    for tag in ('1.4.0','L4231','L4321','L4379','A4231','A4321','A4379'):
     q=[v for v in chosen if v['model']==tag];assert [v['key']for v in q]==[v['key']for v in base]
     paired='L'+tag[1:]if tag.startswith('A')else '1.4.0'
     before=[v for v in chosen if v['model']==paired];assert [v['key']for v in before]==[v['key']for v in q]
     root=draw(before);bias=vec(before,'bias_per_km')
     old=lib.exact(before,field,90);p90=lib.exact(q,field,90);delta=p90-old
     diff=draw(q)-root
     lo,hi=np.quantile(diff,[.025,.975])if nf>=10 else ('','')
     err=vec(q,'bias_per_km')
     biasdelta=abs(err@scale/nf)-abs(bias@scale/nf)
     d=(np.abs(weights@err)-np.abs(weights@bias))/nf
     low,high=np.quantile(d,[.025,.975])if nf>=10 else ('','')
     row=dict(sport=kind,dem=source,level=level,model=tag,reference=paired,n=len(q),groups=nf,descriptive=int(nf<10),metric=field,p50=lib.exact(q,field,50),p90=p90,old=old,delta=delta,lo=lo,hi=hi,bias=err@scale/nf,abs_bias_delta=biasdelta,bias_lo=low,bias_hi=high,rate=lib.mean(q,'rate'),block=lib.mean(q,'block'),distance_mae_m_km=lib.mean(q,'abs3km'),dist2_mae_m_km=lib.mean(q,'err2'),profile=lib.mean(q,'profile'),slope=lib.mean(q,'slope'))
     out.append(row)
     if source=='JAXA'and kind=='全部'and level=='短常规'and tag.startswith('A'):
      checks.append(dict(row,ok=bool(nf>=10 and delta>0 and lo>0)))
 return out,checks
def score106(lock):
 cases,found,assets,active,stages=sealed106(lock)
 rows=[];raw=[];fail=[];data={};traces=Counter()
 with ExitStack()as stack:
  arrays={(n,lab):stack.enter_context(np.load(H/f'{lab}短线105_{n}.npz',allow_pickle=False))for n in sorted(set(stages.values()))for lab in ('JAXA','NASA')}
  for k,q in sorted(cases.items()):
   r=found[k];j=int(q['fold']);points,km=lib.route_points(r);n=stages[k]
   masks,dist,length,xy=S.gridset(S.locate(r['raw']),S.U)
   assert sorted(masks)==r['grids']and abs(length-km)<1.e-6 and len(dist)==len(points)==r['samples']
   np.testing.assert_allclose(points,np.column_stack([np.interp(dist,lib.single.dist(xy),a)for a in xy.T]),rtol=0,atol=2e-8)
   tiles={asset68(assets[s]):assets[s]for s in r['links']if assets[s]['类别']=='独立测绘'}
   assert set(tiles)==set(masks)-set(r['missing'])
   reason=q['reason']
   if r['missing']or r['gaps']:reason='测绘缺失'
   if any(active[k,lab]['valid']!='1'for lab in ('JAXA','NASA')):reason='单源缺口'
   if not reason:
    z,used=ground68(points,'FR',tiles);assert set(used)<=set(tiles)and len(z)==len(points)
    if not np.isfinite(z).all()or z.min()<-30 or z.max()>=5000:reason='地面范围异常'
   common=dict(key=k,batch=r['batch'],stage=n,sport=q['sport'],version=r['version'],sha=r['hash'],km=km,source=r['source'],level_source='IGN RGE-ALTI',group=q['group'],cohort=q['cohort'],fold=j,short=int(km<10),n=len(points))
   if reason:fail.append(dict(**common,reason=reason,gaps=r['gaps'],missing='/'.join(r['missing'])));continue
   ref=lib.ref(z,80);up,down=direction(ref);gold3=dist3(ref,km)
   item=dict(**common,level=lib.classify(km,ref),gold_up=up,gold_down=down,gold3=gold3)
   slot=str(len(rows));rows.append(item);data['p'+slot]=points[::2];data['z'+slot]=z
   for lab in ('JAXA','NASA'):
    batch=arrays[n,lab];np.testing.assert_array_equal(batch['p_'+k],data['p'+slot])
    if lab=='JAXA':data['h'+slot]=batch['h_'+k];data['y'+slot]=batch['y_'+k]
    if j<0:assert 'L4231_'+k not in batch;continue
    for mode in ('y','L4231','L4321','L4379','A4231','A4321','A4379'):
     v=batch[mode+'_'+k];a=score87(v,ref,km);diff=v-ref[::2]
     assert abs(a['du']-a['dd']-(diff[-1]-diff[0]))<1.e-6 and a['d3']>=km*1000-1.e-6
     raw.append(dict(**item,dem=lab,model='1.4.0'if mode=='y'else mode,**a,bias_per_km=a['bias']/km,abs3km=abs(a['d3e'])/km,err2=abs(km*1000-gold3)/km,profile=np.mean(abs(diff-np.median(diff))),slope=np.mean(abs(np.diff(diff)))))
     traces[lab]+=1
 assert len(rows)+len(fail)==396 and len(raw)==14*sum(q['fold']>=0 for q in rows)
 independent=len({v['group']for v in rows if v['cohort']=='独立增量'})
 stats,checks=summarize106(raw)
 nf=len({v['group']for v in rows if v['fold']>=0});short=sum(r['short']for r in rows)
 files={}
 for name,vals in [('入选',rows),('排除',fail),('逐线',raw),('分层',stats),('检验',checks)]:
  if not vals:continue
  f='短线监督106'+name+'.csv';save(f,vals);files[f]=sha(H/f)
 f='短线监督106.npz';np.savez(H/f,**data);files[f]=sha(H/f)
 rec=dict(locked=lock,script=sha(H/'score106.py'),files=files,accepted=len(rows),groups=len({q['group']for q in rows}),short=sum(r['short']for r in rows),km=sum(r['km']for r in rows),excluded=Counter(q['reason']for q in fail),labels=Counter(q['level']for q in rows),external=independent,isolated=len(raw)//14,traces=traces,isolated_groups=nf,expansion=(short>=300 and nf>=20),A_worse=len(checks)==3 and all(q['ok']for q in checks))
 write('短线监督106.json',rec)
 print({k:v for k,v in rec.items()if k not in ('files','script','locked')},sha(H/'短线监督106.json'))
if __name__=='__main__':
 if sys.argv[1]=='--combine':combine106([(int(x.split('=')[0]),x.split('=')[1])for x in sys.argv[2:]])
 else:score106(sys.argv[1])
~~~~~

## 早期/采集接续-135/search134.py

同文位置 后期/search134.py

原文 SHA-256 b33d2b9828838e76a553aa45e81edd6bb401fa13b5a48b8132e19ebdef161c37

~~~~~python
"""Read public landing pages only. Stop at access controls, mixed hosts and unverified sources."""
from public125 import *
from collections import defaultdict
PORTALS={
134:{'wser':'https://www.wser.org/','evergreen':'https://www.evergreentrailruns.com/','tejas':'https://www.tejastrails.com/','brazen':'https://brazenracing.com/','superior':'https://www.superiortrailrace.com/','runaz':'https://www.aravaiparunning.com/','utah':'https://www.destinationtrailrun.com/','co':'https://gnarrunners.com/','tcrc':'https://tucsontrailrunners.org/','cali':'https://www.pacifictrailruns.com/'},
135:{'hk':'https://www.hiking.gov.hk/','hkdata':'https://data.gov.hk/en/','afcd':'https://www.afcd.gov.hk/english/country/cou_vis/cou_vis_hik/cou_vis_hik.html','hk100':'https://www.hk100-ultra.com/','hk50':'https://www.actionasiaevents.com/','hkot':'https://www.oxfamtrailwalker.org.hk/','hkpeak':'https://www.lantau50.com/','camino':'https://www.caminodesantiago.gal/','causses':'https://rando.parc-grands-causses.fr/','val':'https://icv.gva.es/'},
136:{'walk':'https://www.wta.org/','snow':'https://www.mountaineers.org/','adk':'https://www.adk.org/','fltc':'https://fingerlakestrail.org/','cft':'https://coloradotrail.org/','hudson':'https://www.nynjtc.org/','nct':'https://northcountrytrail.org/','sierra':'https://www.sierraclub.org/','cascades':'https://www.oregonhikers.org/','mst':'https://mountainstoseatrail.org/'}}
def browse134(n,docs):
 assert len(docs)<=20
 g=input125(n);g.mkdir(exist_ok=True)
 def once(k):
  origin=docs[k];u=origin;h0=urlsplit(u).hostname
  target=file(g,k+'.html')
  q=dict(source=origin,steps=[])
  try:
   s=requests.Session();s.auth=lambda c:c
   for turn in range(4):
    v=urlsplit(u);h=v.hostname
    assert v.scheme=='https' and not v.username and not v.password and v.port is None and not v.query and not v.fragment
    root=h0.removeprefix('www.')
    if h not in (root,'www.'+root):q['stop']='external/'+h;return q
    with s.get('https://'+h+'/robots.txt',allow_redirects=False,timeout=(8,20))as resp:
     q['steps'].append([h,'rules',resp.status_code])
     if resp.status_code not in [200,404]:q['stop']='rules';return q
     bot=rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.status_code==200 and '<html'not in resp.text.lower()else [])
    if not bot.can_fetch('*',u):q['stop']='disallowed';return q
    time.sleep(max(2.,bot.crawl_delay('*')or 0.))
    with s.get(u,timeout=(10,27),allow_redirects=False,stream=True)as resp:
     q['steps'].append([u,'http',resp.status_code])
     if resp.status_code in [301,302,307,308]:u=urljoin(u,resp.headers['location']);continue
     if resp.status_code!=200:q['stop']='http';return q
     assert 'html'in resp.headers['Content-Type'].lower()
     b=resp.raw.read(6000001,decode_content=True);assert len(b)<=6000000
    pg=html.fromstring(b);title=' '.join(' '.join(pg.xpath('//title/text()')).split())[:95]
    if not title or re.search(r'just a moment|captcha|(^| )403 |access denied|please wait',title,re.I):q['stop']='challenge';return q
    if not target.exists():
     with target.open('xb')as w:w.write(b)
    else:assert target.read_bytes()==b
    q.update(url=u,file=target.name,sha=sha(target),title=title)
    a=[urljoin(u,x) for x in pg.xpath('//a/@href')]
    q['links']=len(set(a));q['gpx']=len(set(x for x in a if x.split('?')[0].lower().endswith('.gpx')))
    return q
   q['stop']='redirect'
  except Exception as exc:q['stop']=type(exc).__name__
  return q
 with ThreadPoolExecutor(3) as pool:
  rec={}
  for k,r in zip(docs,pool.map(once,docs),strict=True):
   rec[k]=r
   print(n,k,r.get('title',r.get('stop',''))[:33],r.get('gpx',''),flush=True)
 write(f'供给查询{n}.json',rec)
if __name__=='__main__':
 for n in [134,135,136]:browse134(n,PORTALS[n])
~~~~~

## 早期/采集接续-135/socal255.py

同文位置 后期/socal255.py

原文 SHA-256 7dff6b44e429bcbfd720af24171fab3243b137b345f30d3c35cd83d1051580f3

~~~~~python
"""Public hiking organization and license check. Follow only published route links. No user telemetry."""
from leads253 import web,ThreadPoolExecutor,later,urljoin,urlsplit
def pages255():
 r=web.load(web.H/'供给查询253.json')['socal']
 f=later(253)/r['file'];assert f.resolve()==f and web.sha(f)==r['sha']
 doc=web.html.fromstring(f.read_bytes());links=[urljoin(r['url'],v)for v in doc.xpath('//a/@href')]
 docs={}
 for k,part in {'about':'/about/','rules':'/privacy-policy/','cal':'/hikes/hiking-stonewall-peak-in-cuyamaca-state-park/','east':'/hikes/hiking-the-welch-dickey-loop-in-the-white-mountain-national-forest/','or':'/hikes/hiking-to-the-simpson-reef-overlook-on-the-oregon-coast-trail/','park':'/hikes/hiking-to-alamere-falls-in-point-reyes-national-seashore/'}.items():
  u=urljoin(r['url'],part);assert u in links and urlsplit(u).netloc=='socalhiker.net'
  docs[k]=u
 assert not(web.H/'供给查询255.json').exists()
 web.input125=later;web.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
 web.browse134(255,docs)
if __name__=='__main__':pages255()
~~~~~

## 早期/采集接续-135/space105.py

同文位置 后期/space105.py

原文 SHA-256 9154ab5418b818ad814c33849d7eaaba530b99ca1f5b3807ce965b44cdc9fa87

~~~~~python
"""No labels. Derive conservative clusters and reusable model folds before referencing the new survey."""
from cohort108 import *
from space93 import survey93
from geodirect200 import later as group170
from hkreceipt150 import state150
from batch214 import meta214
S214='687caadaac1d07f39f1bd5c16e048407505ef683796c2323ac3bc3305a2c0b45'
P105='a83ab898abe9d0cc6bdec3fd67a46fed6881db73808577b7eedbe4f76410f5b2'
NUM105=list(range(214,237))
def all105():
 assert sha(H/'设计105.md')==P105
 records=[];files={};seen=set()
 for n in NUM105:
  name=f'采集核对{n}.json';meta=load(H/name)
  f=group170(n);assert meta['folder']==f.name
  a=meta214(n,S214)
  allowed={r['key']:r for r in a['routes']}
  assert len(allowed)==len(meta['inputs'])+len(meta['excluded'])
  files[name]=sha(H/name)
  for r in meta['inputs']:
   k=r['key'];raw=f/r['link'].split('/')[-1]
   assert raw.resolve().parent==f and raw.resolve()==raw and sha(raw)==r['hash']
   assert k not in seen and not re.search('[^A-Z0-9]',k);seen.add(k)
   connector=bool(re.search('liaison|déviation',r['title'],flags=re.I))
   assert r['link']==allowed[k]['link'] and r['sport']==allowed[k]['sport']and r['title']==allowed[k]['title']
   records.append(dict(n=n,raw=raw,sport=a['sports'][str(r['sport'])],key=k,km=r['km'],sha=r['hash'],source=meta['source'],samples=r['samples'],tiles=r['grids'],connector=connector))
 assert len(records)==396 and sum(r['connector']for r in records)==2
 return sorted(records,key=lambda v:v['key']),files
def plan105():
 records,files=all105();sp,old,groups,paths=past108()
 oldreg=H/'回查108至124.json'
 assert sha(oldreg)=='8b99c0076164f653a78e478bd9c793acee16b1ce20fc2eba88c72be0ea46f68d'
 for item in load(oldreg)['inputs']:
  old.append(lib.route_points(item)[0]);paths.append(item['raw']);groups.append('fr21/'+item['key'])
 assert len(old)==1651
 history=H/'两类扩样99.csv';assert sha(H/'空间冻结99.json')=='37da9c613e17e1d2619e8bdc2e6b1e8d481ec9bb383e7bd021496d903292e776'
 assert sha(history)==load(H/'空间冻结99.json')['scripts'][history.name]
 a,b,_,_=state150(77)
 for row in read(history):
  k=row['key'];f=b[a[k]['版本ID']]['目标路径']
  assert sha(S.locate(f))==row['hash']
  old.append(lib.points(S.locate(f))[0]);paths.append(f);groups.append(row['group'])
 assert len(old)==1826
 pbj=load(H/'赛事复查64.json')['inputs']
 assert len(pbj)==1 and sha(S.locate(pbj[0]['raw']))==pbj[0]['hash']
 far=np.vstack([lib.points(S.locate(pbj[0]['raw']))[0]]+[v[2]for v in survey93().values()])
 away=cKDTree(cart(far))
 print('prior',len(old),'candidates',len(records),flush=True)
 n=len(records);pts=[];shapes=[];shared=[];historic=[];owner={};cl=[{i}for i in range(n)];dups=[{i}for i in range(n)]
 def merge(g,a,b):
  both=g[a]|g[b]
  for v in both:g[v]=both
 def check(a,b):
  x,r=lib.measure(a,b);y,t=lib.measure(b,a)
  linked=max(x,y)>=.70 or (x>=.4 and r>=10)or(y>=.4 and t>=10)
  return dict(agrees=x,back=y,chain=r,backchain=t,linked=bool(linked),same=bool(min(x,y)>=.90))
 oldbox=[[*v.min(0),*v.max(0)]for v in old]
 @lru_cache(None)
 def old_shape(j):return lib.geom(S.locate(paths[j]))
 repeated=set();related=set();cross={}
 for i,r in enumerate(records):
  p,km=lib.points(r['raw']);assert abs(km-r['km'])<1.e-7 and len(p)==r['samples']
  assert not exclusion68(p).any()
  pts.append(p);s=lib.geom(r['raw'])
  for cell in lib.cells16(p):merge(cl,i,owner.setdefault(cell,i))
  for j,a in enumerate(shapes):
   if lib.near(a[2],s[2]):
    ref=check(s,a)
    if ref['linked']:merge(cl,i,j)
    if ref['same']:merge(dups,i,j)
    shared.append(dict(left=r['key'],right=records[j]['key'],**ref))
  shapes.append(s)
  for j,box in enumerate(oldbox):
   if not lib.near(s[2],box):continue
   ref=check(s,old_shape(j))
   if ref['same']:repeated.add(i)
   if ref['linked']:
    related.add(i);merge(cl,i,cross.setdefault(groups[j],i))
   if max(ref['agrees'],ref['back'])>0:historic.append(dict(key=r['key'],old_index=j,group=groups[j],**ref))
  if (i+1)%70==0:print('shapes',i+1,len(historic),flush=True)
 print('pairs',len(shared),len(historic),flush=True)
 sets=sorted(set(tuple(sorted(s))for s in cl))
 center,codes,inv,permit=window_check()
 distant=float(away.query(cart(np.vstack(pts)))[0].min())
 assert distant>1000000
 oldxyz=[cart(v)for v in old];bins=[lib.cells16(p) for p in old];grids=[set(code68(x))for x in oldxyz]
 families=[]
 for ix in sets:
  ps=np.vstack([pts[i] for i in ix]);xyz=cart(ps);mesh=np.unique(code68(xyz))
  vals=set(mesh);cells=lib.cells16(ps)
  keys={records[i]['key']for i in ix};corr={r['group']for r in historic if r['linked']and r['key']in keys}
  near={groups[j]for j,t in enumerate(bins)if cells&t}|corr;conflict={j for j,t in enumerate(grids)if vals&t}
  touched=np.isin(codes,mesh,assume_unique=True,kind='sort')[inv].any(1)
  names=[records[i]['key']for i in ix]
  families.append(dict(group='extra105/'+min(names),ix=ix,near=near,conflict=conflict,touched=touched,xyz=xyz,valid=[]))
 print('groups',len(families),flush=True)
 checks=[]
 for j in [-1]+list(range(10))+[14,15]:
  ids=set(range(len(old)))if j==-1 else set(sp[j]['train'])
  full=np.ones(len(center),bool)if j==-1 else permit[j].astype(bool)
  tree=cKDTree(np.vstack([oldxyz[i]for i in sorted(ids)]));train={groups[i]for i in ids};wk=cKDTree(center[full])
  for g in families:
   dist=float(tree.query(g['xyz'])[0].min());wd=float(wk.query(g['xyz'])[0].min())
   nearby=len(g['near']&train);overlap=len(g['conflict']&ids);sharedmesh=int(g['touched'][full].sum())
   ok=dist>5100 and wd>5300 and nearby==overlap==sharedmesh==0
   checks.append(dict(group=g['group'],j=j,n=len(g['ix']),distance=dist,window=wd,near=nearby,overlap=overlap,window_grid=sharedmesh,valid=int(ok)))
   if j==-1:g['independent']=ok;g['distance']=dist
   elif ok:g['valid'].append(j)
  del tree,wk
 rows=[];legal=[];pairs=[]
 for g in families:
  families_by_area={records[i]['source']for i in g['ix']}
  regional={'上萨瓦':14,'东比利牛斯':15}.get(next(iter(families_by_area))) if len(families_by_area)==1 else None
  valid=[x for x in g['valid']if x<10]
  j=regional if regional in g['valid']else min(valid,default=-1)
  if j>=0:assert all(not(z['linked']and z['key']in [records[i]['key']for i in g['ix']]and z['old_index']in sp[j]['train'])for z in historic)
  for i in g['ix']:
   r=records[i]
   repeated_old=bool(dups[i]&repeated)
   eligible=[t for t in dups[i]if not records[t]['connector']]
   reason='接驳或绕行'if r['connector']else '历史重复'if repeated_old else '组内重复'if i!=min(eligible)else ''
   cohort='独立增量'if g['independent'] else '邻近增量'if j>=0 else '重分折'
   rows.append(dict(key=r['key'],batch=r['n'],source=r['source'],sport=r['sport'],km=r['km'],short=int(r['km']<10),group=g['group'],cohort=cohort,fold=j,distinct=int(not reason),overlap=int(i in related),distance=g['distance'],reason=reason,hash=r['sha']))
   if j>=0 and not reason:legal.append(r['key'])
 assert len(rows)==len(records) and len(set(x['key']for x in rows))==len(rows)
 for title,values in [('短线扩样105.csv',rows),('空间检查105.csv',checks),('新线相交105.csv',shared),('历史相交105.csv',historic)]:
  if values:save(title,values);files[title]=sha(H/title)
 files.update({s:sha(H/s)for s in ['设计105.md','space105.py','扩样登记214.md','锁定补采214.json','batch214.py','survey214.py','空间冻结99.json','两类扩样99.csv','回查108至124.json','赛事复查64.json','空间冻结91.json','香港空间冻结93.json','cohort108.py','扩样登记108.md','空间冻结65.json','窗口冻结68.json','增量分折102.json','isolate102.py']})
 out=dict(scripts=files,prior=len(old),n=len(records),legal=legal,groups=len(sets),check=P105,far=distant,manifest=ROOT87)
 frozen=H/'空间冻结105.json'
 if not frozen.exists():write(frozen.name,out)
 assert load(frozen)==out
 print('locked',sha(frozen),len(legal),Counter((x['cohort'],x['reason'])for x in rows),flush=True)
if __name__=='__main__':plan105()
~~~~~

## 早期/采集接续-135/space107.py

同文位置 后期/space107.py

原文 SHA-256 d7f2179229d6dc353acff70713c18cf887d449f9bc849a532a1d5ee462daaf96

~~~~~python
"""Conservative union of prior routes plus all previously inspected areas, never reads survey heights."""
from space105 import *
from chunks247 import lines247,sealed247,FREE107,P107,PROJ
L105='27770f8cc23b6ea39e6a8bc719e00e788563545629f9c2577eed079808a80332'
L99='37da9c613e17e1d2619e8bdc2e6b1e8d481ec9bb383e7bd021496d903292e776'
def past107():
 assert sha(H/'空间冻结105.json')==L105 and sha(H/'空间冻结99.json')==L99
 for m in [99,105]:
  v=load(H/f'空间冻结{m}.json')
  for k,h in v['scripts'].items():assert sha(H/k)==h,k
 sp,old,groups,paths=past108()
 def append(p,q,g):
  old.append(p);groups.append(g);paths.append(q)
 for item in load(H/'回查108至124.json')['inputs']:append(lib.route_points(item)[0],item['raw'],'fr21/'+item['key'])
 a,b,_,_=state150(77)
 for row in read(H/'两类扩样99.csv'):
  k=row['key'];f=b[a[k]['版本ID']]['目标路径']
  assert sha(S.locate(f))==row['hash']
  append(lib.points(S.locate(f))[0],f,row['group'])
 assert len(old)==1826
 names={r['目标路径']:r['赛事或发布机构']for r in b.values()}
 org=[names.get(x,'')for x in paths]
 history={v['key']:v for v in read(H/'短线扩样105.csv')}
 for r in all105()[0]:
  v=history[r['key']];assert v['hash']==r['sha']
  append(lib.points(r['raw'])[0],r['raw'],v['group']);org.append('')
 assert len(old)==2222
 for r in load(H/'赛事复查64.json')['inputs']:
  f=S.locate(r['raw']);assert sha(f)==r['hash']
  append(lib.points(f)[0],f,'additional64/'+r['key']);org.append('')
 far=[v[2]for v in survey93().values()]
 assert len(old)==len(org)==len(groups)==len(paths)==2223 and len(far)==106
 return sp,old,groups,paths,org,np.vstack(far)
def geometry107():
 doc=sealed247();paired={k:(r,v,p,km,xy)for k,r,v,p,km,xy in lines247()}
 assert len(paired)==len(doc['lines'])==16
 sequence=[];shapes=[];cells=[];paths=[]
 for a in doc['lines']:
  k=a['key'];r,v,p,km,xy=paired[k];u=S.locate(r['目标路径'])
  assert a['sha']==r['SHA256'] and a['version']==r['版本ID'] and a['org']==r['赛事或发布机构']
  assert abs(km-a['km'])<1.e-7 and not exclusion68(p).any()
  line,=lib.single.segments(u);assert not exclusion68(line).any()
  pts=np.vstack([p,line,lib.rc.m.moved(p,-3,6)])
  cells.append(lib.cells16(pts));shapes.append(lib.geom(u));paths.append(pts)
  sequence.append(dict(key=k,version=r['版本ID'],route=r['路线ID'],org=a['org'],year=int(r['年份']),km=km,n=len(p),sha=a['sha']))
 return sequence,shapes,cells,paths
def plan107():
 assert __debug__ and sha(H/'设计107.md')==P107
 rows,shapes,cells,samples=geometry107()
 sp,old,groups,paths,org,hk=past107()
 n=len(rows);fam=[{i}for i in range(n)];dups=[{i}for i in range(n)]
 def merge(cl,i,j):
  s=cl[i]|cl[j]
  for k in s:cl[k]=s
 def relation(a,b):
  x,r=lib.measure(a,b);y,t=lib.measure(b,a)
  return dict(share=x,reverse=y,linked=bool(max(x,y)>=.70 or (x>=.4 and r>=10)or(y>=.4 and t>=10)),same=bool(min(x,y)>=.90))
 def none():return dict(share=0.,reverse=0.,linked=False,same=False)
 checks=[];pairs=[];older=[];duphist=set();group_by={};rel=defaultdict(set)
 boxes=[[*v.min(0),*v.max(0)]for v in old]
 print('geometry',len(old),len(rows),len(hk),flush=True)
 for i,r in enumerate(rows):
  for j in range(i):
   v=relation(shapes[i],shapes[j]) if lib.near(shapes[i][2],shapes[j][2])else none()
   same=r['org']==rows[j]['org'];units=len(cells[i]&cells[j])
   if v['linked'] or same or units:merge(fam,i,j)
   if v['same']:merge(dups,i,j)
   pairs.append(dict(key=r['key'],other=rows[j]['key'],org=int(same),units=units,**v))
  for j,box in enumerate(boxes):
   same=org[j]==r['org']
   near=lib.near(shapes[i][2],box)
   if not (same or near):continue
   f=paths[j] if isinstance(paths[j],Path)else S.locate(paths[j])
   v=relation(shapes[i],lib.geom(f))if near else none()
   older.append(dict(key=r['key'],past=j,group=groups[j],org=int(same),**v))
   if v['same']:duphist.add(i)
   if same or v['linked']:
    rel[i].add(groups[j]);merge(fam,i,group_by.setdefault(groups[j],i))
 center,codes,inv,permit=window_check()
 assert len(center)==95942
 oldxyz=[cart(k)for k in old];oldunits=[lib.cells16(k)for k in old];mesh=[set(code68(v))for v in oldxyz]
 hkxyz=cart(hk);hkc=lib.cells16(hk);hkm=set(code68(hkxyz))
 fmt=[];valid={}
 for ix in sorted(set(tuple(sorted(x))for x in fam)):
  pp=np.vstack([samples[k]for k in ix]);xyz=cart(pp);mc=set(code68(xyz));ll=lib.cells16(pp)
  key='AT/'+min(rows[k]['key']for k in ix);valid[key]=[]
  related=set.union(*(rel[i]for i in ix))
  assert not (mc&hkm or ll&hkc)and min(cKDTree(hkxyz).query(xyz)[0])>5300
  rf={groups[j]for j,q in enumerate(oldunits)if ll&q}|related
  ov={j for j,v in enumerate(mesh)if mc&v}
  touched=np.isin(codes,np.array(sorted(mc)),assume_unique=True,kind='sort')[inv].any(1)
  fmt.append((key,ix,xyz,rf,ov,touched))
 print('families',len(fmt),'historic candidates',len(older),flush=True)
 for j in range(-1,10):
  ids=set(range(len(old))) if j<0 else set(sp[j]['train'])
  mask=np.ones(len(center),bool) if j<0 else permit[j].astype(bool)
  parents={groups[k] for k in ids}
  tree=cKDTree(np.vstack([oldxyz[k]for k in sorted(ids)]+([hkxyz]if j<0 else [])))
  win=cKDTree(center[mask])
  for name,ix,xyz,rf,ov,touched in fmt:
   near=len(rf&parents);mesh_count=len(ov&ids);touch=int(touched[mask].sum())
   d=float(min(tree.query(xyz)[0]));w=float(min(win.query(xyz)[0]))
   ok=near==mesh_count==touch==0 and d>5100 and w>5300
   checks.append(dict(group=name,fold=j,routes=len(ix),prior=len(ids)+(106 if j<0 else 0),held=d,window=w,shared_family_or_cell=near,shared_grid=mesh_count,shared_window=touch,valid=int(ok)))
   if ok:valid[name].append(j)
  del tree,win
 for name,ix,*_ in fmt:
  fold=min((j for j in valid[name]if j>=0),default=-1)
  for i in ix:
   reason='历史重复' if dups[i]&duphist else '组内重复'if i!=min(dups[i])else '无安全折' if fold<0 else ''
   rows[i].update(group=name,reason=reason,fold=fold,independent=int(-1 in valid[name]))
 assert len(set(v['version']for v in rows))==16
 docs=['设计107.md','space107.py','空间冻结105.json','空间冻结99.json','短线扩样105.csv','奥地利分块107.json','空间冻结65.json','窗口冻结68.json','空间冻结91.json','香港空间冻结93.json','赛事复查64.json']
 for k,v in [('奥地利隔离107.csv',rows),('奥地利空间107.csv',checks),('奥地利重合107.csv',pairs),('奥地利历史107.csv',older)]:
  if v:save(k,v);docs.append(k)
 info=dict(protocol=P107,parts=FREE107,route_count=n,history=len(old)+106,windows=len(center),files={k:sha(H/k)for k in docs},groups=valid)
 f=H/'奥地利空间107.json'
 if not f.exists():write(f.name,info)
 assert load(f)==info
 print('sealed',sha(f),valid,Counter(x['reason']for x in rows))
if __name__=='__main__':plan107()
~~~~~

## 早期/采集接续-135/station247.py

同文位置 后期/station247.py

原文 SHA-256 2cbf9e28832935c82e6a2504f7f238e8830d49ab0762e7d60e751a95042bfcf8

~~~~~python
"""Freeze a coverage inventory. Does not load any terrain heights."""
from cog247 import *
P107='54286d3f91e257261165b713cd8c13af56551c877469e7c47ef6a9df4a113c05'
def index247():
 heads=list(heads247());index=manifests247(['index1']);assert len(index)==9
 tables={}
 for name,v,edge in heads:
  tail=index[name,16384,edge-1]
  assert all(v[q]==tail[q]for q in ['size','origin','file_id','etag','sheet','modified'])
  prefix=b''.join(file(ROOT,r['path']).read_bytes() for r in [v,tail])
  pos,w,s,bad,x=sheet247(name,prefix)
  assert x[324][-1]+x[325][-1]+4==v['size']
  tables[w,s]=dict(sheet=name,etag=v['etag'],origin=v['origin'],file_id=v['file_id'],size=v['size'],nodata=bad,parts=[v,tail],offsets=x[324],sizes=x[325])
 return tables
def cells247(xy,tables):
 p=np.floor(xy/50000).astype(int)*50000
 for tag in sorted(set(map(tuple,p.tolist()))):
  d=tables[tag];ix=np.flatnonzero((p==tag).all(1))
  pts=np.column_stack([xy[ix,0]-tag[0],tag[1]+50000-xy[ix,1]])
  low=np.minimum(np.floor(pts).astype(int),49999)
  assert low.min()>=0 and (pts-low).min()>=0 and (pts-low).max()<=1
  for a,b in ((0,0),(0,1),(1,0),(1,1)):
   x,y=low[:,0]+a,low[:,1]+b
   grid=(y//512)*98+x//512
   for value in np.unique(grid):
    t=np.flatnonzero(grid==value)
    weights=(1-abs(pts[t,0]-x[t]))*(1-abs(pts[t,1]-y[t]))
    yield tag,int(value),ix[t],y[t]%512,x[t]%512,weights
def plan247():
 assert sha(H/'设计107.md')==P107
 tables=index247();stock={};need=[];rows=[];tiles={}
 for k,r,source,p,km,xy in sorted(lines247(),key=lambda v:v[4]):
  weights=np.zeros(len(xy));paths={}
  for tag,t,i,iy,ix,w in cells247(xy,tables):
   name=tables[tag]['sheet'];paths.setdefault(name,set()).add(t);weights[i]+=w
  np.testing.assert_allclose(weights,1,rtol=0,atol=1.e-10)
  rows.append(dict(key=k,km=km,version=r['版本ID'],raw=r['目标路径'],sha=r['SHA256'],n=len(xy),org=r['赛事或发布机构'],nickname=r['组别或线路'],parts={u:sorted(s)for u,s in paths.items()}))
 for tag,d in sorted(tables.items()):
  name=d['sheet'];tiles[name]={k:v for k,v in d.items()if k not in ['offsets','sizes']}
  blocks=sorted(set(j for r in rows for j in r['parts'].get(name,[])))
  for j in blocks:
   a=d['offsets'][j]-4;b=a+d['sizes'][j]+7
   assert 0<a<b<d['size']
   if need and need[-1]['sheet']==name and need[-1]['hi']+1==a and b-need[-1]['lo']<3*1024*1024:
    need[-1]['hi']=b;need[-1]['ids'].append(j)
   else:need.append(dict(sheet=name,lo=a,hi=b,ids=[j]))
   stock[name,j]=(a,b)
 def order(rec):
  g=rec['sheet'];s=set(rec['ids'])
  return min(i for i,r in enumerate(rows)if s.intersection(r['parts'].get(g,[])))
 need.sort(key=order)
 for v in need:v['size']=v['hi']+1-v['lo']
 assert all(0<r['size']<=3*1024*1024 for r in need)
 return dict(protocol=P107,parts=need,sheets=tiles,lines=rows,cells=len(stock),files={f:sha(H/f)for f in ['austria244.py','austria245.py','austria247.py','station247.py','cog247.py','开放图层244.json','开放图层245.json','奥地利响应247_header1.jsonl','奥地利响应247_index1.jsonl']})
if __name__=='__main__':
 obj=plan247();f=H/'奥地利分块107.json'
 if not f.exists():
  with f.open('x',encoding='utf8')as w:json.dump(obj,w,ensure_ascii=False,indent=1)
 assert load(f)==obj
 print(len(obj['lines']),obj['cells'],len(obj['parts']),sum(v['size']for v in obj['parts']),sha(f))
~~~~~

## 早期/采集接续-135/supplement247.py

同文位置 后期/supplement247.py

原文 SHA-256 707bc70148945b3999e2c787f1730a784f71cb7c96b441a31ad74f11a710c1df

~~~~~python
"""Check native COG response associations against a fixed set of already registered Austrian editions."""
from decode247 import *
from hkreceipt150 import state150
from common87 import save,write
import sys
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
A107='f3ef23434c3bc44b14a6df47208e6b0628ac9bf8b23da75e137a9ed29a577e71'
N107='6695f38de604975b6388244aa26d21a949bc18bb748668f556033caf767bbdc7'
def valid107():
 assert __debug__ and sha(H/'奥地利双源107.json')==A107 and sha(H/'奥地利空间107.json')==N107
 m=load(H/'奥地利双源107.json');assert m['plan']['space']==N107 and sorted(m['reports'])==['JAXA','NASA']
 for lab,v in m['reports'].items():
  f=H/(lab+'奥地利冻结107.json');assert sha(f)==v
  obj=load(f);assert obj['n']==112 and obj['dem']==lab and obj['plan']==m['plan']
  for k,h in obj['files'].items():assert sha(H/k)==h
 permit245()
def bytes107():
 doc=sealed247();tables=index247()
 # A concurrently growing file is read only up to its last complete line.
 avail={}
 for f in sorted(H.glob('奥地利响应247_body*.jsonl')):
  content=f.read_bytes()
  for line in content.splitlines(True):
   if not line.endswith(b'\n'):continue
   r=json.loads(line)
   if 'error'in r:continue
   key=r['sheet'],r['lo'],r['hi'];assert key not in avail
   avail[key]=r
 def ready(r,t):
  name,lo,hi=r['sheet'],r['lo'],r['hi']
  assert r['path']==f'{name}_{lo}_{hi}.bin'
  assert all(r[k]==t[k]for k in ['origin','etag','file_id','size','sheet'])
  assert r['status']==206 and r['content']==f'bytes {lo}-{hi}/'+str(t['size']) and r['etag'] and not r['etag'].startswith('W/')
  path=file(ROOT,r['path']);assert path.stat().st_size==hi-lo+1 and sha(path)==r['sha']
  return path
 needed={};resources={}
 for tag,t in tables.items():
  for r in t['parts']:
   ready(r,t);resources[r['path']]=r
  assert t['nodata']==-9999 and tag[0]%50000==0 and tag[1]%50000==0
 for q in doc['parts']:
  key=q['sheet'],q['lo'],q['hi'];t=doc['sheets'][q['sheet']]
  r=avail.get(key)
  if r:
   assert r['modified']==t['parts'][0]['modified']
   ready(r,t);resources[r['path']]=r
  for j in q['ids']:
   slot=q['sheet'],j;assert slot not in needed;needed[slot]=(q,r)
 assert len(needed)==759
 return doc,tables,needed,resources
def interp107(xy,tables,needed,lookup):
 touched=set();used=defaultdict(set);weights=np.zeros(len(xy));value=weights.copy();valid=np.ones(len(xy),bool)
 @lru_cache(6)
 def unpack107(tag,name,lo,hi):
  t=tables[tag];assert t['sheet']==name
  chosen=next(pair for (s,j),pair in needed.items()if s==name and pair[0]['lo']==lo and pair[0]['hi']==hi)
  q,r=chosen
  path=lookup(r);assert sha(path)==r['sha']
  return {j:little247(b)for j,b in boundaries247(path.read_bytes(),q,t)}
 for tag,j,ix,yy,xx,w in cells247(xy,tables):
  t=tables[tag];name=t['sheet'];q,r=needed[name,j];assert r and j in q['ids']
  used[name].add(j);touched.add(r['path'])
  touched.update(h['path']for h in t['parts'])
  arr=unpack107(tag,name,r['lo'],r['hi'])[j]
  z=arr[yy,xx];ok=np.isfinite(z)&(z!=t['nodata'])&(z>0)&(z<5000)
  valid[ix]&=ok;weights[ix]+=w;value[ix]+=w*z
 assert np.max(abs(weights-1.))<1.e-9
 value[~valid]=np.nan
 unpack107.cache_clear()
 return value,touched,{k:sorted(v)for k,v in used.items()}
def attachment107(r,tasks):
 name=r['sheet'];lo,hi=r['lo'],r['hi']
 part='原生 512×512 格压缩块及记录边界' if lo not in (0,16384) else '原图头或原生分块索引'
 basis=f"BEV 与合作单位 ALS DTM 1 m，CC BY 4.0，目录期 2025-09-15，EPSG:3035，高程 EPSG:9274。公开图幅 {name} 的 {part}，原字节 {lo} 至 {hi}（含），原图总长 {r['size']}，ETag {r['etag']}。配套头和块按字节区间解码，非整幅文件。核对本线约 10 米站位双线性四邻有效。"
 if r['path']in tasks:
  item=tasks[r['path']];assert item['来源']==r['origin'] and item['SHA256']==r['sha']
  return dict(资源路径=item['路径'],关联依据=basis)
 return dict(文件=r['path'],SHA256=r['sha'],来源=r['origin'],发布机构='BEV',产品='ALS-DTM-1m',地区='奥地利',批次='20250915',关联依据=basis)
def check247(start,stop,prior,confirm=False):
 valid107();doc,tables,needed,assets=bytes107()
 assert 0<=start<stop<=16
 listed=doc['lines'][start:stop]
 routes={k:(r,v,p,km,xy)for k,r,v,p,km,xy in lines247()}
 _,registry,pool,refs=state150(prior)
 seen={Path(a['路径']).name:a for a in pool.values()if a.get('发布机构')=='BEV'and a.get('产品')=='ALS-DTM-1m'and a.get('产品版本')=='20250915'}
 items=[];checks=[];allfiles={}
 for line in listed:
  k=line['key'];r,v,p,km,xy=routes[k];sid=r['版本ID'];name=k+'.gpx' # Staging basename only. The registered source filename stays intact.
  assert r==registry[sid] and line['version']==sid and r['SHA256']==line['sha'] and name==Path(name).name and name.lower().endswith('.gpx')
  assert v['来源编号']==k and v['版本ID']==sid and v['路线摘要']==r['SHA256']
  assert len(p)==line['n'] and abs(km-line['km'])<1.e-7 and v['来源页'].startswith(('https://','http://'))and v['下载地址'].startswith(('https://','http://'))
  missing=[(s,j)for s,ids in line['parts'].items()for j in ids if needed[s,j][1]is None]
  if missing:
   assert not confirm;print(k,'missing blocks',len(missing));continue
  z,used,touched=interp107(xy,tables,needed,lambda rec:file(ROOT,rec['path']))
  assert touched==line['parts'] and len(used)>2
  gap=int((~np.isfinite(z)).sum())
  print(k,len(z),gap,len(used),len(used&set(seen)),flush=True)
  assert gap==0
  records=[]
  for fn in sorted(used):
   known=assets[fn];records.append(attachment107(known,seen));allfiles[fn]=known
  checks.append(dict(key=k,version=sid,route=r['路线ID'],source=r['SHA256'],km=km,n=len(p),missing=gap,resources=len(used),reused=len(used&set(seen))))
  if not confirm:continue
  src=S.locate(line['raw']);dest=file(ROOT,name)
  if not dest.exists():
   with dest.open('xb')as fp:fp.write(src.read_bytes())
  assert sha(dest)==r['SHA256']
  entry={q:r[q]for q in ['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
  entry.update(来源编号=k,已核对=True,文件=name,来源页=v['来源页'],下载地址=v['下载地址'],独立测绘=records)
  items.append(entry)
 if confirm:
  assert len(items)==len(listed)
  slot=f'{start:02}_{stop:02}'
  f=file(ROOT,f'job_{slot}.json')
  if not f.exists():
   with f.open('x',encoding='utf8',newline='\n')as out:json.dump(dict(items=items),out,ensure_ascii=False,indent=1)
  assert load(f)==dict(items=items)
  save(f'奥地利交接107_{slot}.csv',checks)
  doc=dict(first=start,stop=stop,prior=prior,model=A107,space=N107,script=sha(H/'supplement247.py'),receipt=sha(f),coverage=sha(H/f'奥地利交接107_{slot}.csv'),resources=allfiles)
  ff=H/f'奥地利交接107_{slot}.json'
  if not ff.exists():write(ff.name,doc)
  assert load(ff)==doc
  print(slot,len(items),len(allfiles),len(set(allfiles)-set(seen)),sha(f),sha(ff))
if __name__=='__main__':check247(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),'--job'in sys.argv)
~~~~~

## 早期/采集接续-135/support287.py

同文位置 后期/support287.py

原文 SHA-256 af149d970ff8792b83c232478a6aaa94ab7bc0d2c4fe624c850020575fe3f7e9

~~~~~python
"""Inventory missing ground support for the immutable 126 record. No measurements, scores or network."""
from ideal126 import *
SEALED126='ea825345ce2b49cd25a76e546e6cabe02c8b67f35cab7c42742bd07a871e6d2f'
def missing287():
 f=H/'重建地面封存126.json';assert sha(f)==SEALED126
 doc=load(f);idx,items=frozen126(doc['actual'])
 for k,h in doc['files'].items():assert sha(H/k)==h
 prior,loc,routes,reg=inventory87();now=registry87(102)
 lines=[];gaps=defaultdict(set);found=defaultdict(set)
 for r in read(H/'重建格网覆盖126.csv'):
  if not r['loss']:continue
  p,km=get126(idx,r);src=r['source'];k=r['key'];use=set()
  def order(xy):
   if src=='ES':
    i,j=np.floor(xy/.04).astype(int).T
    use.update(f'{a}_{b}'for a,b in set(zip(i,j)))
   else:
    def visit(a,b):
     use.add(f'{a}_{b}')
     return np.zeros((256,256) if src=='JP'else (512,512))
    lib.raster(xy,src,visit)
   return np.zeros(len(xy))
  observe126(p,order,True)
  missing={t for t in use if (src,t) not in reg and t not in prior[int(r['i'])]['tiles']}
  recovered={t for t in missing if (src,t) in now}
  lines.append(dict(key=k,src=src,version=r['version'],tiles=len(use),missing=','.join(sorted(missing)),later=','.join(sorted(recovered))))
  gaps[src].update(missing-recovered);found[src].update(recovered)
 print('covered and missing',dict(found),dict(gaps),len(lines))
 assert len(lines)==18
 save('测绘支持287.csv',lines)
 print(sha(H/'测绘支持287.csv'))
if __name__=='__main__':missing287()
~~~~~

## 早期/采集接续-135/survey214.py

同文位置 后期/survey214.py

原文 SHA-256 20e19316a8be4f514ffc442115e74f9c6137fac4756a567422fc796e28f93df8

~~~~~python
"""New French short-route survey. Input origin and provider locked before retrieval."""
from batch214 import *
from lxml import etree as xml
import cev37 as geo
S214='687caadaac1d07f39f1bd5c16e048407505ef683796c2323ac3bc3305a2c0b45'
def build(n):
 assert 214<=n<=236 and '--get'not in sys.argv
 g=later(n);a=meta214(n,S214)
 docs=T/a['folder'];assert docs.resolve().parent==T
 proper,_,_=doc214(a['provider214'])
 assert proper['doc']==a['doc']and proper['sports']==a['sports']
 if '--partial' not in sys.argv:
  assert all(file(g,v['link'].split('/')[-1]).exists() for v in a['routes']),n
 def table(k):
  f=file(docs,k+'.json');assert sha(f)==a['doc'][k+'.json']['sha']
  return {x['id']:x for x in load(f)['results']}
 catalog=table('index');sports=table('practice')
 seen={v['SHA256'] for v in lib.lib.lastindex('路线分类')};existing={v['来源编号'] for v in lib.lib.lastindex('路线来源')}
 rows=[];bad=[]
 for r in a['routes']:
  k=r['key'];f=file(g,r['link'].split('/')[-1]);z=catalog[r['id']]
  assert z['gpx']==r['link'] and z['practice']==r['sport'] and z['name']['fr'].strip()==r['title']
  if not f.is_file() or k in existing or sha(f) in seen:bad.append([k,'missing/duplicate']);continue
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  assert len(f.read_bytes())<=12000000
  try:tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  except xml.XMLSyntaxError:bad.append([k,'invalid XML']);continue
  title=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not title or title not in {s.strip() for s in z['name'].values() if s} or {t.tag.split('}')[-1] for t in tree.iter() if isinstance(t.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'title/tags']);continue
  if len(tree.findall('.//{*}trk'))!=1 or len(tree.findall('.//{*}trkseg'))!=1:bad.append([k,'multi']);continue
  try:
   tags,pts,km,xy=lib.lib.gridset(f,lib.lib.U);p,m=lib.points(f)
   assert not exclusion68(p).any()and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(p)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  seen.add(sha(f));rows.append(dict(r,hash=sha(f),km=km,samples=len(p),grids=sorted(tags)))
 def address(k):
  i,j=map(int,k.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
  assert -5<b[0]<9 and 42<b[1]<51.3
  return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
 def validate(b):
  assert len(b)==512*512*4
  z=np.frombuffer(b,'<f4')
  ok=np.isfinite(z)&(z>-500)&(z<5000)
  if not ok.all():
   print('invalid off-route cells',int((~ok).sum()),np.unique(z[~ok])[:4],flush=True)
   assert np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
  assert ok.any() and z[ok].min()<z[ok].max()
 geo.validate=validate
 geo.url=address;geo.folder=g
 tags=sorted({t for r in rows for t in r['grids']})
 geo.missing=[k for k in tags if address(k) not in geo.existing and not geo.grid(k).is_file()]
 print('routes',len(rows),bad,'tiles',len(tags),'need',len(geo.missing),flush=True)
 assert 0<len(rows)<=20
 locked=dict(inputs=rows,excluded=bad,source=a['source'],folder=g.name,tiles=tags)
 if not (H/f'采集核对{n}.json').exists():write(f'采集核对{n}.json',locked)
 assert load(H/f'采集核对{n}.json')==locked
 if '--get' in sys.argv:geo.download()
 if '--job' not in sys.argv:return
 def ev(k,s):
  meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
 items=[]
 cover=[]
 for r in rows:
  refs=[]
  masks,points,km,xy=lib.lib.gridset(file(g,r['link'].split('/')[-1]),lib.lib.U)
  valid=np.ones(len(points),bool)
  blocked={'55_944','56_944','64_930'}&set(r['grids'])
  if '--partial-grid' in sys.argv:blocked=blocked|set(geo.missing)&set(r['grids'])
  for t in r['grids']:
   if t in blocked:
    assert t in geo.missing
    for idx,iy,ix in masks[t]:valid[idx]=False
    continue
   u=address(t);why='法国 IGN Géoplateforme 高程 WMS，RGE ALTI 区域，格网 '+t+'。CRS:84，512×512，步长 1/10800 度，像元中心，Float32 小端 BIL 原响应，首行北。按约 10 米原线核对四邻，批次为采集标识。'
   if blocked:why+='此路线其他格有待补部分，关联本格不等于全程覆盖。'
   if u in geo.existing:
    v=geo.existing[u];f=lib.lib.locate(v['路径']);assert sha(f)==v['SHA256'];refs.append(dict(资源路径=v['路径'],关联依据=why))
   else:
    f=geo.grid(t);assert f.resolve().parent==g and f.is_file(),t
    refs.append(dict(文件=f.name,SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-'+str(n),关联依据=why))
   geo.validate(f.read_bytes())
   arr=np.frombuffer(f.read_bytes(),'<f4').reshape(512,512)
   for idx,iy,ix in masks[t]:
    b=arr[iy,ix]
    valid[idx]&=np.isfinite(b)&(b>-500)&(b<5000)
  cover.append(dict(key=r['key'],samples=len(valid),valid=int(valid.sum()),gaps=int((~valid).sum())))
  if not valid.all():print('reference gaps',r['key'],int((~valid).sum()),flush=True)
  v=catalog[r['id']];s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=r['key'],赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=r['link'].split('/')[-1],SHA256=r['hash'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+r['key']+' 目录长度 '+str(r['length'])+' 米。'+('经校验未采用的 IGN 格网为 '+', '.join(sorted(blocked))+'，整线测绘未齐。'if blocked else''),独立测绘=refs))
 assert all(0<=v['valid']<=v['samples']for v in cover)
 save(f'逐点覆盖{n}.csv',cover)
 f=g/'job.json'
 if not f.exists():
  with f.open('x',encoding='utf8') as stream:json.dump(dict(items=items),stream,ensure_ascii=False,indent=1)
 assert load(f)==dict(items=items)
 print('verified',sha(f),len(items),sum(len(z['独立测绘']) for z in items))
if __name__=='__main__':
 nums=[int(v)for v in sys.argv[1:]if v.isnumeric()]
 assert 0<len(nums)<=23 and ('--job'not in sys.argv or len(nums)==1)
 for n in nums:build(n)
~~~~~

## 早期/采集接续-135/teararoa263.py

同文位置 后期/teararoa263.py

原文 SHA-256 3897933bf4a1aa854bc5008077d174fc360bbd5f8a6066aa530dec97c7b7ec09

~~~~~python
"""Official Te Araroa GPX public archive feasibility. Never fetch photos or cross publishers."""
from fatdog261 import *
from urllib.parse import urljoin
from collections import Counter
def get263():
 guide=web.load(web.H/'供给查询258.json')['te'];license=web.load(web.H/'供给查询260.json')['rights']
 def verify(d,n):
  f=later(n)/d['file'];assert f.resolve()==f and web.sha(f)==d['sha']
  return web.html.fromstring(f.read_bytes())
 ok=verify(license,260)
 assert 'https://creativecommons.org/licenses/by/4.0/'in ok.xpath('//a/@href')and 'attribute the content to teararoa.org.nz'in ' '.join(ok.text_content().split())
 pg=verify(guide,258);links={urljoin(guide['url'],q) for q in pg.xpath('//a/@href')}
 root='https://www.teararoa.org.nz/'
 items=[root+k+'/'for k in ('teararoatrail_2026_27','teararoatrail_section_routes_2026_27_gpx')]
 assert set(items)<=links
 folder=later(263);folder.mkdir(exist_ok=True);s=web.requests.Session();s.auth=lambda a:a
 with s.get(root+'robots.txt',timeout=(15,40),allow_redirects=False)as resp:
  assert resp.status_code in (200,404)
  bot=web.rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.status_code==200 else [])
 rec=[]
 for j,u in enumerate(items):
  f=zip261(folder,'te_araroa_2026_27_'+str(j)+'.zip');url=u
  note=dict(attribution='teararoa.org.nz',terms=license['url'],terms_sha=license['sha'],page=guide['url'],page_sha=guide['sha'],source=u,redirect=[])
  assert not f.exists()
  for step in range(4):
   v=urlsplit(url)
   assert v.scheme=='https'and v.netloc=='www.teararoa.org.nz' and not v.query and not v.fragment and bot.can_fetch('*',url)
   web.time.sleep(max(4.,bot.crawl_delay('*')or 0.))
   with s.get(url,timeout=(20,95),allow_redirects=False,stream=True)as res:
    if res.status_code in (301,302,307,308):
     url=urljoin(url,res.headers['Location'])
     note['redirect'].append(url);continue
    assert res.status_code==200
    raw=res.raw.read(12*1024*1024+1,decode_content=True)
    assert len(raw)<=12*1024*1024 and raw[:2]==b'PK',(len(raw),res.headers.get('Content-Type',''))
    break
  else:raise ValueError('unverified redirect')
  with ZipFile(BytesIO(raw))as z:
   assert len(z.infolist())<3000 and sum(v.file_size for v in z.infolist())<160*1024*1024 and z.testzip()is None
   names=[x.filename for x in z.infolist()if x.filename.lower().endswith('.gpx')and '__MACOSX/'not in x.filename]
   assert names
  with f.open('xb')as stream:stream.write(raw)
  note.update(size=len(raw),sha=web.sha(f),file=f.name,names=names)
  rec.append(note)
  print(j,len(raw),len(names),names[:2],note['sha'],flush=True)
 web.write('新西兰步道263.json',rec)
if __name__=='__main__':get263()
~~~~~

## 早期/采集接续-135/terms143.py

同文位置 后期/terms143.py

原文 SHA-256 44b34cf2536cc2c417efab6bcd80c03bd94e0bfdbcba856b0241205ed0374247

~~~~~python
from public125 import *
def terms143():
 meta=load(H/'原线公开页138.json')['entries'][0];a=file(input125(138),meta['file']);assert sha(a)==meta['sha']
 doc=html.fromstring(a.read_bytes().decode('utf8'));u='https://www.hiking.gov.hk/content/'
 pairs={u+k:k+'.html'for k in ('copyright_notice','disclaimer')};assert set(pairs)<=set(doc.xpath('//a/@href'))
 g=input125(143);download(g,pairs,delay=3.1)
 out={}
 for url,name in pairs.items():
  f=file(g,name)
  if f.is_file():out[name]=dict(url=url,hash=sha(f));print(name,sha(f),flush=True)
 write('香港条款143.json',out)
if __name__=='__main__':terms143()
~~~~~

## 早期/采集接续-155/check294.py

同文位置 后期/check294.py

原文 SHA-256 be52c74a6eba96f3457fa7defa02183e29e971c87d9f9e0f7faf2a945304fd51

~~~~~python
"""Verify JP and FR survey supplements against the same version, no new route counts."""
from hkreceipt150 import state150
from common87 import *
from assets288 import path288
def check():
 a,b,assets,refs=state150(111);rows=[]
 proof=load(H/'中断核对139.json')['jobs']
 for n in [288,292,293]:
  f=path288(n,'job.json');assert sha(f)==proof[str(n)]
  for rec,inp in zip(read(H/f'扩边核验294_{n}.csv'),load(f)['items'],strict=True):
   sid=rec['version'];o=a[inp['来源编号']];v=b[sid]
   assert sid==o['版本ID'] and sha(S.locate(v['目标路径']))==v['SHA256']==rec['original']==o['路线摘要']==inp['SHA256']
   assert o['下载地址']==inp['下载地址'] and v['路线ID']==inp['路线ID']
   assert len(inp['独立测绘'])==len(rec['missing'].split(','))
   for link in inp['独立测绘']:
    got=[]
    for ref in refs[sid]:
     u=ref['资源路径'];entry=assets[u]
     if entry['类别']!='独立测绘':continue
     if '资源路径'in link:
      if u!=link['资源路径']:continue
     elif entry['SHA256']!=link['SHA256']or entry['来源']!=link['来源']:continue
     assert ref['路线摘要']==rec['original']and sha(S.locate(u))==entry['SHA256']==ref['资源摘要']
     got.append(u)
    assert len(got)==1,(sid,len(got))
    rows.append(dict(n=n,key=rec['key'],sid=sid,src=rec['src'],path=got[0],sha=assets[got[0]]['SHA256'],bad=rec['bad']))
 assert len(set(x['sid']for x in rows))==14
 save('扩边回查294.csv',rows)
 print(len(rows),len(set(x['path']for x in rows)),Counter(x['bad']for x in rows),sha(H/'扩边回查294.csv'))
if __name__=='__main__':check()
~~~~~

## 早期/采集接续-155/checkpoint155.py

同文位置 后期/checkpoint155.py

原文 SHA-256 79c53446ffa78526e194f72fd55a3b81dcc7dc4a8b4058327cf1bbdae328069d

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-135'
dest=d/'采集接续-155'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单135.json'
 assert h(prior)=='48f6ff34869860b981ce59952510a04ba2be15a55842c7de6da21fd5566c33a7'
 meta=read(prior);items={};existing={}
 def add(k,pin=None):
  digest=h(p/k)
  if pin is not None:assert digest==pin,k
  dep=old if k in meta['files']else d/meta['old'][k]if k in meta['old']else None
  if dep:
   assert h(dep/k)==digest
   existing[k]=[dep.name,digest]
  else:items[k]=digest
 for k in """采集接续155.md checkpoint155.py resume139.py 中断核对139.json hkreceipt150.py hkincrement150.py grade94.py receiptbev108.py austria108.py supplement247.py prepare294.py check294.py 扩边回查294.csv 扩边核验294_288.csv 扩边核验294_292.csv 扩边核验294_293.csv 日本库存314.json jp314.py 香港网格hk3.jsonl 香港交接153_1.json 香港逐点核对153_1.csv 格网取回217b.jsonl 格网取回218c.jsonl survey214.py 逐点覆盖229.csv 逐点覆盖232.csv 逐点覆盖233.csv 奥地利交接107_12_14.json""".split():add(k)
 for k,receipt,pin in [('香港监督94_106','香港回查106','6f9c50dafbcd7187393875fd4d51db9d281df6c61694da833545c9e06b53970a'),('香港监督94_107','香港回查107','716aaef4188efe4e5a485e45e7c717bc00490b18b2bb906588d86e4f2b7bf5a8'),('奥地利评分108_12_14','奥地利回查108_12_14','6075e0d5589e1a76bcb71ebbb5cce8a8e567d099339af6f5bf66f3158884087e')]:
  add(k+'.json',pin);doc=read(p/(k+'.json'))
  for name,val in doc['files'].items():add(name,val)
  add(receipt+'.json',doc.get('earlier',doc.get('source')))
  if '香港'in receipt:add(receipt+'.csv',read(p/(receipt+'.json'))['summary'])
 job={}
 for n,name in [(153,'job_1.json'),(229,'job.json'),(232,'job.json'),(233,'job.json')]:
  path=d.parent/f'路线原料库/待导入/采集任务/terrain-20261226-{n}'/name
  job[str(n)]=[name,h(path),len(read(path)['items'])]
 assert sum(x[2]for x in job.values())==63
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续155.md').read_text('utf8')):
  assert ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=111,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单155.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单155.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-155/jp314.py

同文位置 后期/jp314.py

原文 SHA-256 b2379e372587118b2e137129ce0cf4ac529691b9d0be8f984b5d48150ae743bd

~~~~~python
"""Geometry-only inventory. No external query, no model, no independent heights."""
from geo307 import *
from hkreceipt150 import state150
from collections import Counter
def survey314():
 assert load(L/'文档/采集规范/当前版本.json')['spec']=='1.0.1'
 src,rows,reg,links=state150(111)
 gsi={x:v for (s,x),v in registry87(111).items()if s=='JP'}
 ids={v['版本ID']:k for k,v in src.items()}
 records=[]
 for sid,v in rows.items():
  if v['国家或地区']!='日本'or v['来源类型']!='赛事原版':continue
  kinds={reg[a['资源路径']]['类别']for a in links[sid]}
  if '独立测绘'in kinds or not {'JAXA','NASA'}<=kinds:continue
  f=S.locate(v['目标路径']);assert sha(f)==v['SHA256']and f.suffix.lower()=='.gpx'
  k=ids[sid];r=dict(sid=sid,key=k,sha=sha(f),year=v['年份'],kind=v['来源类型'],status='review')
  records.append(r)
  try:
   seg=lib.single.segments(f)
   if len(seg)!=1:r['status']='multiple';continue
   xy=seg[0];dist=lib.single.dist(xy)
   r.update(jump_m=float(np.max(np.diff(dist))),km=dist[-1]/1000.)
   if not ((xy>[127,30]).all() and (xy<[146,46]).all())or exclusion68(xy).any():r['status']='outside';continue
   if r['jump_m']>500:r['status']='gap';continue
   u,km=geometry307(xy);a,m=lib.points(f)
   assert np.array_equal(u,a)and m==km
  except ValueError as exc:
   r['status']=type(exc).__name__;continue
  keys=keys307(a);z=[t for t in keys if t not in gsi]
  r.update(status='checked',grids=keys,missing=z,n=len(a))
  print(k,round(km,2),len(keys),len(z))
 assert len(records)==21
 print(Counter(x['status']for x in records))
 write('日本库存314.json',dict(stage=111,source=ROOT87,code={k:sha(H/k)for k in ['jp314.py','geo307.py','common87.py','hkreceipt150.py']},available=len(gsi),rows=records))
 print(sha(H/'日本库存314.json'))
if __name__=='__main__':survey314()
~~~~~

## 早期/采集接续-155/resume139.py

同文位置 后期/resume139.py

原文 SHA-256 8a09f64bbb8b10c25d80e05df61fbb2816aa21bc30a8f2b5958ec82bdd452006

~~~~~python
"""Inspect without modifying the interrupted 269 collect. No fresh transaction."""
from pathlib import Path
import sys,re,json,hashlib
L=Path('<local-path>')
D=L.parent/'高程研究';W=L/'待导入';X=W/'采集任务';H=Path(__file__).resolve().parent
base='e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
sys.path[:0]=[str(L/'工具'/k) for k in ['基础/1.0.1','路线采集/1.0.1','高程补采/1.0.0']]
from rkcore import View,digest,clean,SPEC,KIT,IDX,R,D as GAPS
from terrain import tile
def prereq139():
 assert SPEC==KIT=='1.0.1'
 study=D/'采集接续-135'
 md=study/'采集接续135.md'
 manifest=study/'接续清单135.json'
 assert digest(manifest)=='48f6ff34869860b981ce59952510a04ba2be15a55842c7de6da21fd5566c33a7'
 assert digest(md)in manifest.read_text(encoding='utf8')
 jobs={}
 for n,f,key in re.findall(r'\| (\d+) \| (job[\w]*\.json) \| ([\da-f]{64}) \|',md.read_text(encoding='utf-8-sig')):
  job=clean(X/('terrain-20261226-'+n)/f)
  assert digest(job)==key
  jobs[n]=(job,key)
 assert len(jobs)==10
 return jobs
def inspect139():
 task=prereq139()
 assert not list((L/'临时').glob('rk-*/发布事务.json'))
 lock=clean(W/'写入.lock');assert lock.read_text().strip()=='42760'
 db=View(L/'数据',W);assert db.base==base and len(list(db.queue.iterdir()))==105
 assert len(db.rows(R))==4080 and not db.rows(GAPS)
 idx={k:v for k,v in db.old.items()if k.startswith(IDX)}
 assert idx and all(digest(clean(db.root/k))==h for k,h in idx.items())
 print('confirmed staged changes and base indexes',len(db.changes),len(idx),flush=True)
 orig={r['文件']:r['SHA256']for r in json.loads(task['269'][0].read_bytes())['items']}
 temp=clean(L/'临时/rk-u58sfrju/变更')
 docs={};gpx=tif=0
 for f in temp.rglob('*'):
  clean(f)
  if f.is_dir():continue
  path=f.relative_to(temp).as_posix()
  assert path not in db.m
  key=digest(f);docs[path]=key
  if f.suffix=='.gpx':
   assert orig[f.name]==key==digest(task['269'][0].parent/f.name);gpx+=1
  else:
   x,y=map(int,re.fullmatch(r'aw_(\d+)_(-\d+).tif',f.name).groups())
   provider=path.split('/')[1];assert provider in ('NASA','JAXA')
   tile(f.read_bytes(),provider,x,y);tif+=1
 assert (gpx,tif)==(6,7)
 info=dict(base=base,stages=105,indexes=len(idx),jobs={n:v for n,(_,v)in task.items()},snapshot=docs,pid=42760,locked=digest(lock),ts=lock.stat().st_mtime_ns)
 path=H/'中断核对139.json'
 if path.exists():assert info==json.loads(path.read_bytes())
 else:
  with path.open('x',encoding='utf8')as f:json.dump(info,f,ensure_ascii=False,indent=2)
 print('verified',len(docs),digest(path))
if __name__=='__main__':inspect139()
~~~~~

## 早期/采集接续-176/bea176.py

同文位置 后期/bea176.py

原文 SHA-256 6932a507b203ba0d38a286b9a8e4ee3b58fa55b6451184a12fb533dacf2a969a

~~~~~python
"""Audit frozen independent BEV comparisons, one family per connected event. No model access."""
from pathlib import Path
import hashlib,csv,json,math
from collections import Counter
from fractions import Fraction
P=Path(__file__).resolve().parent
def digest(f):
 assert f.resolve()==f and f.is_file()
 return hashlib.sha256(f.read_bytes()).hexdigest()
def get(k,h):
 for root in [P,P.parent/'采集接续-135',P.parent/'采集接续-155']:
  f=root/k
  if f.exists():assert digest(f)==h;return f
 raise FileNotFoundError(k)
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def run():
 hold={v['key']:v for v in rows(get('奥地利隔离107.csv','cbfa3ef298c13bd684eb6772c054e06270f5b3594f2628e7fc8ac7a5608e33fc'))}
 dupe=rows(get('奥地利重合107.csv','e3756907112f34f935320a34714994c858f9a0963caf41616d0aefefe8483dce'))
 assert len(hold)==16 and len(dupe)==120 and not any(v['same']=='True'for v in dupe)
 assert all(v['independent']=='1'and not v['reason'] for v in hold.values())
 slots=dict(zip('00_04 04_07 07_12 12_14 14_16'.split(),['65dae3c64b4a0911355df511c2d126e630b87a0c69844297b1c1f79bc0742564','94a7791367fb1b4643a5cd4cede0bd57d876e661a6e48e3663c3cc2ea27661fa','93250f652b97317b6ede8e5b772a8f8444ecba2f29ff4692ce91b00592851b9e','6075e0d5589e1a76bcb71ebbb5cce8a8e567d099339af6f5bf66f3158884087e','03cb948c4425e35e8521d6d7a25c8358fd6038908c7faafc6050f9ee9571b48a'],strict=True))
 ground={};scores={};public={};maxerr=0
 for suffix,key in slots.items():
  doc=json.loads(get(f'奥地利评分108_{suffix}.json',key).read_bytes())
  assert doc['model']=='f3ef23434c3bc44b14a6df47208e6b0628ac9bf8b23da75e137a9ed29a577e71'
  paths={k:get(k,v)for k,v in doc['files'].items()}
  for label,out in [('测绘',ground),('逐线',scores),('公告',public)]:
   for r in rows(paths[f'奥地利{label}108_{suffix}.csv']):
    k=r['key'];i=k if out is ground else (k,r['dem'],r['method'])
    assert i not in out and r['version']==hold[k]['version']and r['group']==hold[k]['group']
    out[i]=r
 assert len(ground)==16 and len(scores)==224 and len(public)==240 and ground.keys()==hold.keys()
 for idx,r in scores.items():
  k,lab,method=idx;a=ground[k];note=public[idx]
  e=max(abs(float(a[t])-float(r[t]))for t in ('up','down'))
  maxerr=max(maxerr,abs(e-float(r['meter'])),abs(float(note['wgs3_DTM_m'])-1000*(float(r['wgs3'])-float(a['wgs3']))))
  assert float(r['wgs3'])>=float(a['wgs2'])
  for s in ('down','up','km'):
   assert note[s+'_notice']==a['declared_'+s]
   if note[s+'_notice']:
    field=s if s!='km'else 'wgs3'
    error=s+'_notice_m'if s!='km'else 'wgs3_notice_m'
    maxerr=max(maxerr,abs((float(note[field])-float(note[s+'_notice']))*(1000 if s=='km'else 1)-float(note[error])))
 assert maxerr<1.e-6,maxerr
 result=[];tags=['base','L4231','A4231','L4321','A4321','L4379','A4379']
 for lab in ['JAXA','NASA']:
  for level in ['全部','低','常规','挑战']:
   for size in ['全部','短','中','长']:
    for method in tags:
     a=[r for (k,s,m),r in scores.items() if s==lab and method==m and level in ('全部',r['level']) and size in ('全部','短' if float(r['km'])<10 else '中' if float(r['km'])<30 else '长')]
     groups=Counter(r['group']for r in a);den=len(groups)
     metric='rate'if level=='低'else 'pct'
     def quantile(q):
      total=Fraction()
      for r in sorted(a,key=lambda v:float(v[metric])):
       total+=Fraction(1,den*groups[r['group']])
       if total>=Fraction(q,10):return float(r[metric])
     def avg(k):return sum(float(r[k])/den/groups[r['group']]for r in a)if a else None
     result.append(dict(dem=lab,level=level,size=size,method=method,metric=metric,n=len(a),families=den,p50=quantile(5),p90=quantile(9),meters=avg('meter'),block=avg('block'),abs3_m_km=avg('abs_m_km')))
  print(lab,[(r['method'],round(r['p90'],3),round(r['abs3_m_km'],3))for r in result if r['dem']==lab and r['size']=='全部'and r['level']=='常规'])
 for m in ['ground','base','L4231','A4231']:
  for lab in (['BEV'] if m=='ground'else ['JAXA','NASA']):
   a=[r for (_,s,t),r in public.items()if t==m and s==lab and r['km_notice']]
   print(lab,m,len(a),sum(abs(float(r['wgs3_notice_m']))<abs(float(r['wgs2_notice_m']))for r in a))
 print('max',maxerr,'up',sum(bool(v['declared_up'])for v in ground.values()),'down',sum(bool(v['declared_down'])for v in ground.values()))
 f=P/'奥地利分层176.csv'
 if not f.exists():
  with f.open('x',encoding='utf-8-sig',newline='')as fp:
   w=csv.DictWriter(fp,fieldnames=result[0].keys());w.writeheader();w.writerows(result)
 assert rows(f)==[{k:str(v)if v is not None else ''for k,v in r.items()}for r in result]
 print(digest(f))
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-176/checkpoint176.py

同文位置 后期/checkpoint176.py

原文 SHA-256 f94db27733887de2f9e98455142bc233d9b701d7cecb82323931e12f0289e022

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-155'
dest=d/'采集接续-176'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单155.json'
 assert h(prior)=='00de36030b2bfc6bef5af554f7d869777a512af38002d4f08cb2a7f502599879'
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
 for k in """采集接续176.md checkpoint176.py bea176.py 奥地利隔离107.csv 奥地利重合107.csv 奥地利交接107_14_16.json 奥地利交接107_14_16.csv receiptbev108.py austria108.py 设计107.md 香港交接153_2.json 香港逐点核对153_2.csv grade94.py hkreceipt150.py hkincrement150.py hforward136.py 设计136.md 加拿大真实范围315.csv canada315.py metadata316.py""".split():add(k)
 add('奥地利分层176.csv','b3c5523dd93be761291facb5fd6b00e6b7565ddef545a5f582b0bf638fa0b652')
 for k,receipt,pin in [('香港监督94_113','香港回查113','98fdcbd3099a2ed3a111fefc03b933d9b67947a4de9972379cb4f6a7b2035c7c'),('奥地利评分108_14_16','奥地利回查108_14_16','03cb948c4425e35e8521d6d7a25c8358fd6038908c7faafc6050f9ee9571b48a')]:
  add(k+'.json',pin);doc=read(p/(k+'.json'))
  for name,val in doc['files'].items():add(name,val)
  add(receipt+'.json',doc.get('earlier',doc.get('source')))
  if '香港'in receipt:add(receipt+'.csv',read(p/(receipt+'.json'))['summary'])
 fk='北海道两源136_305.json'
 add(fk,'b03f6cc8c3575803f1b2bc095a2abaecc9bc13f86190776a8f0bfb9f89dd613b')
 for r in read(p/fk)['reports'].values():
  for f,v in r['files'].items():add(f,v)
 job={}
 for n,name in [(306,'job.json'),(153,'job_2.json'),(229,'job.json'),(232,'job.json'),(233,'job.json')]:
  path=d.parent/f'路线原料库/待导入/采集任务/terrain-20261226-{n}'/name
  job[str(n)]=[name,h(path),len(read(path)['items'])]
 assert sum(x[2]for x in job.values())==68
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续176.md').read_text('utf8')):
  assert ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=114,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单176.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单176.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-194/checkpoint194.py

同文位置 后期/checkpoint194.py

原文 SHA-256 88125ae85f0d02f02d61bff0a9a7dd4bf3b9302fb0fd4e22d4678995bbe18d94

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-176'
dest=d/'采集接续-194'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单176.json'
 assert h(prior)=='901ed15cdd94ba074e51c6fc54cd62fb850b8de765eeaa11a1c22da46b439c7a'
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
 for k in """采集接续194.md checkpoint194.py 设计136.md hjudge136.py hforward136.py hspace136.py 北海道交接308.csv 北海道补图307.json 设计105.md forward105.py receipt105.py 设计124.md nzforward124.py nzisolation124.py 新西兰空间124.json 图幅选择124.json 新加提取269.csv nz274.py hkincrement150.py grade94.py 香港交接153_3.json 香港逐点核对153_3.csv""".split():add(k)
 def meta(k,v):
  add(k,v);r=read(p/k)
  for f,z in r.get('files',{}).items():add(f,z)
  for view in r.get('reports',{}).values():
   for f,z in view['files'].items():add(f,z)
  return r
 for n,digest in [(115,'6511f862ac2dd81c522f920676a55b042e72f2a0972125aff2ac13477c576e12'),(116,'16079cf814ea503082f8f01118d6a4f90e699fdb408cb5c3a9f3d7e670bad7de'),(117,'0445b643f0089ad1a2eb7c84a25cd0798394ddb408a05ea52ca6862ed3131059')]:
  v=meta(f'原线冻结105_{n}.json',digest)
  fn=f'短线回查105_{n}'
  add(fn+'.json',v['plan']['receipt']);add(fn+'.csv',read(p/(fn+'.json'))['index'])
 v=meta('北海道判定136.json','088e9ef2502218aefb4da4de8d495db83693311c48f9e6c82245a012c676c0c4')
 for n,digest in v['freeze'].items():meta(f'北海道两源136_{n}.json',digest)
 v=meta('香港监督94_119.json','c3533bfccd86923c2a8fa2d3f3a9fae6145e6d2ade2f6d88d6828ac911b071d7')
 add('香港回查119.json',v['source']);add('香港回查119.csv',read(p/'香港回查119.json')['summary'])
 meta('新西兰原生核对180.json','36b10a1089e0227590765d7d90fbd8f000b40b793249c7584737cd5936d462ef')
 meta('新西兰两源124_269.json','6bb9d54350aa08055406f91f1043083c00ea99d5219361b1e80263ff2ec5c0e1')
 job={}
 for n,name in [(270,'job.json'),(271,'job.json'),(153,'job_3.json'),(234,'job.json'),(235,'job.json'),(274,'job_race.json')]:
  path=d.parent/f'路线原料库/待导入/采集任务/terrain-20261226-{n}'/name
  job[str(n)]=[name,h(path),len(read(path)['items'])]
 assert sum(x[2]for x in job.values())==63
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续194.md').read_text('utf8')):
  assert ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=120,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单194.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单194.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-194/hjudge136.py

同文位置 后期/hjudge136.py

原文 SHA-256 9acf9a659b061f55caa1ca8ba0faf177377c1526c542fbe721da92a2d21fed31

~~~~~python
"""Hokkaido Wilds, CC BY-SA 4.0. Elevation data attribution: 国土地理院, 地理院タイル DEM z14."""
from hforward136 import *
from geo58 import measures,axes
from common87 import direction,dist3
from grade90 import diagnostic,details90
from contextlib import ExitStack
from assets288 import validate288
FIRST='b03f6cc8c3575803f1b2bc095a2abaecc9bc13f86190776a8f0bfb9f89dd613b'
def frozen136(keys,stack):
 pack={};cases=checked136()
 for batch,lock in keys.items():
  f=H/f'北海道两源136_{batch}.json';assert sha(f)==lock
  doc=load(f);a=doc['plan'];assert a['cohort']==batch and a['tags']==TAGS136 and a['lock']==SP136 and a['fold']==10
  for k,h in a['code'].items():assert sha(H/k)==h
  if batch=='305':
   reference=a;assert a['stage']==112
  else:
   assert a['stage']>112
   for tag in ['weights','new','code']:assert a[tag]==reference[tag]
  assert set(doc['reports'])=={'JAXA','NASA'}
  for lab,info in doc['reports'].items():
   for k,h in info['files'].items():assert sha(H/k)==h
   for k,h in info['assets'].items():assert sha(S.locate(k))==h
   f=H/f'{lab}北海道剖面136_{batch}.npz';assert f.name in info['files']
   lines=stack.enter_context(np.load(f,allow_pickle=False))
   checks={r['key']:r for r in read(H/f'{lab}北海道覆盖136_{batch}.csv')}
   assert set(checks)=={k for k,r in cases.items()if r['batch']==batch}
   assert set(lines.files)=={k for k,v in checks.items()if v['valid']=='1'}
   assert all(float(v['reverse'])<1.e-5 for v in checks.values())
   pack[lab,batch]=checks,lines
 return pack,a['stage']
def score136(second):
 assert __debug__
 locks={'305':FIRST,'306':second}
 with ExitStack()as stack:
  cache,stage=frozen136(locks,stack)
  entries,records,resources,links=state150(stage);assets=registry87(stage)
  hand={r['key']:r for r in read(H/'北海道交接308.csv')}
  grid={};opened={};samples=[];out=[];traces={};missing=[]
  for key,h,p,km,xy,batch in lines136():
   b=str(batch);r=hand[key];sid=entries[key]['版本ID'];entry=records[sid]
   path=S.locate(entry['目标路径']);assert sha(path)==entry['SHA256']==h==r['sha']
   assert entry['国家或地区']=='日本' and entry['来源类型']=='公共步道' and r['declared_down']==''and r['license']=='CC BY-SA 4.0'
   refs={v['资源路径']:v['资源摘要']for v in links[sid]if v['路线摘要']==h}
   seen=set()
   def tile(x,y):
    k=f'{x}_{y}';a=assets['JP',k];src=a['路径']
    assert a['SHA256']==refs[src] and a['产品']=='DEM-z14'
    if k not in grid:
     f=S.locate(src);assert sha(f)==a['SHA256']
     grid[k]=validate288(dict(src='JP',tag=k),f.read_bytes());opened[src]=a['SHA256']
    seen.add(k)
    return grid[k]
   raw=lib.raster(p,'JP',tile);rev=lib.raster(p[::-1],'JP',tile)
   assert len(seen)==int(r['grids'])and np.isfinite(raw).all()and max(abs(raw-rev[::-1]))<1.e-7
   axis=axes(xy,km);traces[key]=raw
   for scale in (80,40,120):
    z=lib.ref(raw,scale);truth=direction(z);level=lib.classify(km,z)
    assert max(abs(z-lib.ref(rev,scale)[::-1]))<1.e-6
    s,w,u,g=measures(axis,z);assert abs(u*1000-dist3(z,km))<1.e-5
    note=dict(version=sid,scale_m=scale,short=int(km<10),wgs2=w,wgs_ground3=g,guide_km=float(r['declared_km']),guide_up=float(r['declared_up']),guide_down='',author=r['author'],src=r['src'],license=r['license'])
    base=dict(key=key,source='JP',group='JP/HokkaidoWilds',km=km,level=level)
    samples.append(dict(**base,**note,up=truth[0],down=truth[1],sphere_ground3=u,flat_guide_m=(w-note['guide_km'])*1000,dtm_guide_m=(g-note['guide_km'])*1000))
    for lab in ['JAXA','NASA']:
     rows,model=cache[lab,b];status=rows[key];assert status['source']==h and status['version']==sid
     if status['valid']!='1':
      if scale==80:missing.append(dict(dem=lab,**status))
      continue
     lines=model[key];assert lines.shape==(28,(len(p)+1)//2)
     q=dict(r=base,km=km,z=z,truth=lib.blocks(z,50),y=lines[0])
     for tag,profile in zip(TAGS136,lines,strict=True):
      sc=diagnostic(q,profile,tag,'日本',10)
      st,wt,ds,dw=measures(axis,profile)
      assert abs(sc['pred3_km']-ds)<1.e-6 and abs(s-st)+abs(w-wt)<1.e-8 and dw>=w
      assert abs(sc['meter']-max(abs(direction(profile)-truth)))<1.e-6
      out.append(dict(**sc,**details90(profile,q),**note,dem=lab,wgs3=dw,flat_ground_m=(w-g)*1000,space_ground_m=(dw-g)*1000,flat_guide_m=(w-note['guide_km'])*1000,space_guide_m=(dw-note['guide_km'])*1000,up_guide_m=sc['up']-note['guide_up']))
    if scale==80:print(key,level,round(km,3),*[round(v,1)for v in truth],flush=True)
 assert len(grid)==53 and len(samples)==36 and len(out)==(24-len(missing))*28*3
 sums=[];verdict={}
 for lab in ['JAXA','NASA']:
  for level in ['常规','低','挑战']:
   for short in [False,True]:
    prev=None
    for tag in TAGS136:
     rows=[v for v in out if v['dem']==lab and v['method']==tag and v['scale_m']==80 and v['level']==level and (not short or v['short'])]
     measure='rate'if level=='低'else 'pct'
     v=sorted(float(a[measure])for a in rows)
     def q(x):return v[int(np.ceil(len(v)*x))-1]if v else None
     if tag=='base':prev=q(.9)
     stat=dict(dem=lab,level=level,only_short=int(short),tag=tag,metric=measure,n=len(v),families=int(bool(v)),p50=q(.5),p90=q(.9),base=prev)
     sums.append(stat)
     if tag.startswith('65s')and level=='常规':
      verdict[lab+tag+str(int(short))]=None if not v or any(v['dem']==lab for v in missing)else bool(q(.9)<=6 and (short or q(.9)<=prev))
      print(lab,level,int(short),tag,len(v),prev,q(.9))
 names=[]
 for name,rows in [('参考',samples),('逐线',out),('分组',sums),('缺测',missing)]:
  if rows:
   f='北海道'+name+'136.csv';save(f,rows);names.append(f)
 f='北海道地面136.npz'
 with (H/f).open('xb')as fp:np.savez(fp,**traces)
 names.append(f)
 write('北海道判定136.json',dict(script=sha(H/'hjudge136.py'),design=P136,freeze=locks,assets=opened,missing=missing,pass_L=verdict,files={name:sha(H/name) for name in names}))
 print(verdict,sha(H/'北海道判定136.json'))
if __name__=='__main__':score136(sys.argv[1])
~~~~~

## 早期/采集接续-194/nzcheck180.py

同文位置 后期/nzcheck180.py

原文 SHA-256 d69d7cb746e835f0343356998bbc66ba6603ac3716efbead9b3a8f28997f82fc

~~~~~python
"""Pure metadata and compressed-record verification before reading any new terrain samples."""
from nz286 import *
from nzforward124 import checked124
def validated180():
 info,source,tables=sealed286()
 selected=checked124()
 paths={}
 for f in sorted(H.glob('新西兰响应274_body*.jsonl')):
  for line in f.read_bytes().splitlines():
   r=json.loads(line)
   if 'error'in r:continue
   assert r['path']not in paths
   paths[r['path']]=r
 assert len(paths)==len(info['parts'])==674
 refs={};grid={};proof={t['source']['path']:t['source']for t in tables.values()}
 for q in info['parts']:
  k=q['sheet'];a=tables[k];b=a['source'];f=path286(q)
  r=paths[f.name]
  assert r['path']==f.name and all(r[t]==b[t]for t in ('origin','sheet','etag','file_id','size','modified'))
  assert r['status']==206 and (r['lo'],r['hi'])==(q['lo'],q['hi'])
  assert r['content']==f"bytes {q['lo']}-{q['hi']}/{b['size']}" and sha(f)==r['sha']
  assert [i for i,body in sections286(f.read_bytes(),q,a)]==q['ids']
  for i in q['ids']:
   assert (k,i)not in grid
   grid[k,i]=q;refs[k,i]=f.name
  proof[b['path']]=b;proof[f.name]=r
 assert len(grid)==1245
 out=[];by={v['key']:v for v in info['lines']}
 assert len(selected)==37 and set(by)<=set(selected)
 for k,r in selected.items():
  item=by.get(k);parts=set()
  if item:
   assert r['source']==item['sha']and int(r['stations'])==item['n'] and int(r['survey'])==item['survey']
   for sheet,ids in item['parts'].items():
    parts.add(tables[sheet]['source']['path'])
    for j in ids:
     if (sheet,j) in refs:parts.add(refs[sheet,j])
     else:assert item['missing']
   assert bool(r['gap'])==bool(item['missing'])
  else:assert r['gap']=='no single project'
  out.append(dict(key=k,group=r['group'],survey=r['survey'],sha=r['source'],gap=r['gap'],short=int(float(r['km'])<10),km=r['km'],station=r['stations'],usable_layout=int(not r['gap']),pieces=len(parts),bytes=sum(proof[t]['hi']-proof[t]['lo']+1 for t in parts)))
 return out,proof,grid,tables,by
def preflight():
 out,proof,grid,tables,by=validated180()
 assert len(out)==37 and sum(v['usable_layout']for v in out)==29
 f='新西兰原生覆盖180.csv';save(f,out)
 parts={k:sha(H/k)for k in ['nzcheck180.py','nz286.py','nz277.py','设计124.md','新西兰分块124.json','新西兰隔离124.csv',f]+[g.name for g in sorted(H.glob('新西兰响应274_body*.jsonl'))]}
 report=dict(lock=PART124,raw={k:v['sha']for k,v in proof.items()},files=parts,available=29,records=len(grid))
 write('新西兰原生核对180.json',report)
 print(len(proof),len(tables),len(by),Counter((v['group'],v['gap'],v['short'])for v in out),sha(H/'新西兰原生核对180.json'))
if __name__=='__main__':preflight()
~~~~~

## 早期/采集接续-201/checkpoint201.py

同文位置 后期/checkpoint201.py

原文 SHA-256 478f3d9d5ecd6eff06dfd3be7f72dff20877f078dd09ea935ae67b2a817f1d08

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-194'
dest=d/'采集接续-201'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单194.json'
 assert h(prior)=='6f8b5ca7fc343a3b1502b36b0797fb9be49e4523ed51337178f8bd6972968804'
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
 for k in """采集接续201.md checkpoint201.py 设计105.md score106.py 设计124.md nzjudge187.py nzattach187.py receipt201.py 新西兰赛事关联187.json 新西兰赛事关联187.csv 新西兰步道关联187.json 新西兰步道关联187.csv 新西兰赛事回查201.json""".split():add(k)
 def meta(k,v):
  add(k,v);r=read(p/k)
  for f,z in r.get('files',{}).items():add(f,z)
  for view in r.get('reports',{}).values():
   for f,z in view['files'].items():add(f,z)
  return r
 q=meta('短线监督106.json','48720b4595a1a5ed25538c58d37bea97b35ce0efb8c4f38db8eca58a34efcd1d')
 z=meta('短线汇总冻结106.json',q['locked'])
 for name,key in z['parts'].items():
  v=meta(name,key);n=v['plan']['stage'];fn=f'短线回查105_{n}'
  add(fn+'.json',v['plan']['receipt']);add(fn+'.csv',read(p/(fn+'.json'))['index'])
 q=meta('新西兰步道判定187.json','c1ad9f1e0a84e6b0fe3ba94cae73567776ad5f8cd919ce149690caf9cb64c124')
 for k,v in q['freeze'].items():meta(f'新西兰两源124_{k}.json',v)
 assert h(p/'新西兰赛事回查201.json')=='cb0a7f062ccc37b4e1627bd1a2bfd0b4d18e626eb08799e61f1a2adf9d5d522b'
 job={}
 for n in ['terrain-20261227-linz-walk.json','terrain-20261226-271/job.json','terrain-20261226-153/job_3.json']:
  path=d.parent/'路线原料库/待导入/采集任务'/n;job[n]=[h(path),len(read(path)['items'])]
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续201.md').read_text('utf8')):
  assert ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=125,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单201.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单201.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-201/nzattach187.py

同文位置 后期/nzattach187.py

原文 SHA-256 37b9e4c81abbe812570891180bb6442fcc9a62c568de31cb69ccbd5db229f535

~~~~~python
"""Prepare public measurement supplements. Score files stay in the research workspace."""
from nzjudge187 import *
from nz274 import ROOT
def attach187(mode,prior,lock,confirm=False):
 assert __debug__ and mode in ('race','walk') and prior>=120
 israce=mode=='race';prefix='新西兰赛事'if israce else '新西兰步道';suffix='156'if israce else '187'
 f=H/(prefix+'判定'+suffix+'.json');assert sha(f)==lock
 judge=load(f)
 for k,v in judge['files'].items():assert sha(H/k)==v
 if israce:assert lock=='4ddc43718b6d48f7e0761aa0570c01c8516d0b36059eb198e15415a163af94c9'and judge['freeze']==NZ156
 else:assert judge['ground']==PRE180 and judge['score']==sha(H/'nzjudge187.py')
 for k,v in load(H/'新西兰原生核对180.json')['files'].items():assert sha(H/k)==v
 assert sha(H/'新西兰原生核对180.json')==PRE180
 _,proof,src.patches,src.tables,by=validated180()
 route={k:(p,km,path)for k,p,km,path in lines272()}
 source,reg,pool,refs=state150(prior)
 seen={(x['SHA256'],x['来源']):x for x in pool.values()if x['类别']=='独立测绘' and x.get('发布机构')=='LINZ'}
 known=lock274()['products'];rows=read(H/(prefix+'地面'+suffix+'.csv'))
 g=ROOT if israce else ROOT.parent
 assert g.resolve()==g and ROOT.name=='terrain-20261226-274'
 filename='job_race.json'if israce else 'terrain-20261227-linz-walk.json'
 get=src.loader();items=[];records=[];used=set();shares=set()
 with np.load(H/(prefix+'核验'+suffix+'.npz'),allow_pickle=False)as data:
  for r in rows:
   k=r['key'];sid=r['version'];v=reg[sid];w=by[k]
   p,km,path=route[k];q=source[k[4:]if israce else 'te-araroa-section-'+k[2:]]
   assert q['版本ID']==sid and sha(path)==v['SHA256']==q['路线摘要']==w['sha'] and sha(S.locate(v['目标路径']))==w['sha']
   assert not w['missing']and not exclusion68(p).any()and v['来源类型']==('赛事原版'if israce else '公共步道')
   assert len(p)==w['n']and abs(km-float(r['sphere2']))<1.e-6
   z=height187(p,w,get)
   assert np.isfinite(z).all()and max(abs(z-data['raw_'+k]))<1.e-7
   s=known[str(w['survey'])];entries=set()
   for a,ids in w['parts'].items():
    entries.add(src.tables[a]['source']['path'])
    for i in ids:entries.add(path286(src.patches[a,i]).name)
   links=[]
   providers='、'.join(x['name']for x in s['providers'])
   for name in sorted(entries):
    o=proof[name];file=ROOT/name;assert file.resolve()==file and file.parent==ROOT and sha(file)==o['sha']
    lo,hi=o['lo'],o['hi'];role='原图头和块表'if lo==0 else '原生压缩块'
    basis=f"LINZ {s['title']}，EPSG 2193，CC BY 4.0，署名 {providers}。图幅 {o['sheet']} 的{role}，含首尾字节 {lo} 至 {hi}，原文件长 {o['size']}，ETag {o['etag']}，整文件声明 SHA256 {o['file_id']}。保留原始区间，非整幅。已核对原线上约 10 米站位的 1 米双线性四邻覆盖。"
    previous=seen.get((o['sha'],o['origin']))
    if previous:
     assert sha(S.locate(previous['路径']))==o['sha']
     links.append(dict(资源路径=previous['路径'],关联依据=basis));shares.add(name)
    else:
     links.append(dict(文件=file.relative_to(g).as_posix(),SHA256=o['sha'],来源=o['origin'],发布机构='LINZ',产品='LiDAR-DEM-1m',地区='新西兰',批次=s['id'],关联依据=basis))
    used.add(name)
   raw=path
   if israce:
    # The collector accepts only relative source names under the job directory.
    raw=g/path.name
    assert raw.resolve()==raw and raw.parent==g and raw.suffix.lower()=='.gpx'
    if confirm and not raw.exists():
     with raw.open('xb')as stream:stream.write(path.read_bytes())
   if confirm:assert raw.resolve()==raw and sha(raw)==v['SHA256']
   entry={name:v[name]for name in ['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
   entry.update(来源编号=q['来源编号'],已核对=True,文件=raw.relative_to(g).as_posix(),来源页=q['来源页'],下载地址=q['下载地址'],独立测绘=links)
   items.append(entry)
   records.append(dict(key=k,version=sid,sha=w['sha'],survey=w['survey'],stations=len(p),pieces=len(links),existing=len(shares&entries),gaps=0))
 assert len(items)==len(records)==len(rows) and rows
 print(mode,len(items),len(used),len(shares),sum(v['pieces']for v in records),sum((ROOT/x).stat().st_size for x in used-shares),flush=True)
 if not confirm:return
 task=g/filename;assert task.resolve()==task and task.parent==g
 if not task.exists():
  with task.open('x',encoding='utf8',newline='\n')as f:json.dump(dict(items=items),f,ensure_ascii=False,indent=1)
 assert load(task)==dict(items=items)
 stem=prefix+'关联187'
 if not (H/(stem+'.csv')).exists():save(stem+'.csv',records)
 audit=dict(prior=prior,auth=lock,script=sha(H/'nzattach187.py'),job=task.relative_to(ROOT.parent).as_posix(),digest=sha(task),resources={k:proof[k]['sha']for k in sorted(used)},rows=records,table=sha(H/(stem+'.csv')))
 if not (H/(stem+'.json')).exists():write(stem+'.json',audit)
 assert load(H/(stem+'.json'))==audit
 print(sha(task),sha(H/(stem+'.json')))
if __name__=='__main__':attach187(sys.argv[1],int(sys.argv[2]),sys.argv[3],'--job'in sys.argv)
~~~~~

## 早期/采集接续-201/nzjudge187.py

同文位置 后期/nzjudge187.py

原文 SHA-256 169f53f72c91991149843c0c15ca1df7f1b10f476c6eafe144a09c6da5ed71f5

~~~~~python
"""Only Te Araroa routes with a verified 124 freeze. No joining of surveys or padding of missing cells."""
from targround156 import *
from nzcheck180 import validated180
from nz274 import lock274
import targround156 as src
PRE180='36b10a1089e0227590765d7d90fbd8f000b40b793249c7584737cd5936d462ef'
def height187(p,r,get):
 values=np.zeros(len(p));wt=values.copy();seen=defaultdict(set)
 for sheet,j,ix,y,x,w in groups277(p,r['survey']):
  q=src.patches[sheet,j];seen[sheet].add(j)
  tile=get(path286(q),sheet,j);a=tile[y,x]
  values[ix]+=w*a;wt[ix]+=w
 assert max(abs(wt-1))<1e-9 and r['parts']=={k:sorted(s)for k,s in seen.items()}
 return values
def prereq(freeze):
 assert __debug__ and sha(H/'targround156.py')=='3cab86f60fe155d45624534e22343d97c7885bd737342bc519a55f9c68cc2799'
 assert sha(H/'新西兰原生核对180.json')==PRE180
 proof=load(H/'新西兰原生核对180.json')
 for k,v in proof['files'].items():assert sha(H/k)==v,k
 cases=checked124();weights=model124()[1]
 reports={};items={}
 for cohort,ref in freeze.items():
  f=H/f'新西兰两源124_{cohort}.json';assert sha(f)==ref
  obj=load(f);a=obj['plan']
  assert a['cohort']==cohort and a['tags']==TAGS124 and a['stage']==int(cohort)-149 and a['lock']==NS124 and a['fold']==0
  assert all(sha(H/k)==h for k,h in a['code'].items())and a['weights']==weights
  assert set(obj['reports'])=={'JAXA','NASA'}
  desired={r['key']for r in read(H/'新加提取269.csv')if r['task']==cohort}
  for lab,t in obj['reports'].items():
   for k,h in t['files'].items():assert sha(H/k)==h
   for k,h in t['assets'].items():assert sha(S.locate(k))==h
   a={r['key']:r for r in read(H/f'{lab}新西兰覆盖124_{cohort}.csv')}
   assert set(a)==desired
   assert t['n']==22*sum(int(r['valid'])for r in a.values())
   for k,r in a.items():
    assert k.startswith('TE')and r['source']==cases[k]['source'] and float(r['reverse'])<1.e-5 and cases[k]['independent']=='1'
    reports[lab,k]=r
  for k in desired:
   assert k not in items and reports['JAXA',k]['version']==reports['NASA',k]['version']
   items[k]=cohort
 assert len(items)==34
 rows,info,src.patches,src.tables,by=validated180()
 assert {k:v['sha']for k,v in info.items()}==proof['raw']
 return cases,reports,items,by
def judge187(one,two):
 freeze={'269':one,'270':two}
 cases,logs,items,by=prereq(freeze)
 get=src.loader();products=lock274()['products'];known={r['版本ID']:r for r in index87('路线分类',121)}
 xy={k:(p,km,path)for k,p,km,path in lines272()if k.startswith('TE')}
 assert set(xy)==set(items)
 data={};book=[];audit=[];out=[];grids={}
 with ExitStack()as stack:
  models={(lab,b):stack.enter_context(np.load(H/(lab+f'新西兰剖面124_{b}.npz'),allow_pickle=False))for lab in ('JAXA','NASA')for b in freeze}
  for k in sorted(items):
   p,km,path=xy[k];group='NZ/TeAraroa';b=items[k];sid=logs['JAXA',k]['version'];v=known[sid];case=cases[k]
   assert sha(path)==v['SHA256']==case['source']==sha(S.locate(v['目标路径'])) and not exclusion68(p).any()
   assert v['国家或地区']=='新西兰'and v['来源类型']=='公共步道'and case['group']==group
   row=dict(key=k,cohort=b,version=sid,sha=v['SHA256'],km=km,short=int(km<10),survey=case['survey'],stations=len(p),reason=case['gap'],missing='',level='')
   audit.append(row)
   if row['reason']:continue
   r=by[k];assert not r['missing']and len(p)==r['n']and r['sha']==row['sha']
   grids[str(r['survey'])]=products[str(r['survey'])]
   raw=height187(p,r,get);back=height187(p[::-1],r,get)
   np.testing.assert_allclose(raw,back[::-1],equal_nan=True,atol=1.e-7,rtol=0)
   row['missing']=int((~np.isfinite(raw)).sum())
   if row['missing']:row['reason']='no valid four-cell interpolation';continue
   gaps=[l for l in ['JAXA','NASA']if logs[l,k]['valid']!='1']
   if gaps:row['reason']='missing satellite '+'+'.join(gaps);continue
   z=lib.ref(raw,80);assert max(abs(z-lib.ref(back,80)[::-1]))<1.e-6
   actual=direction(z);level=lib.classify(km,z);row['level']=level
   seg,=lib.single.segments(path);axis=axes(seg,km);s2,w2,s3,w3=measures(axis,z)
   assert abs(1000*s3-dist3(z,km))<1.e-5 and w3>=w2 and s3>=s2
   book.append(dict(**row,group=group,ground_up=actual[0],ground_down=actual[1],sphere2=s2,wgs2=w2,sphere3_ground=s3,wgs3_ground=w3))
   data['raw_'+k]=raw
   for lab in ('JAXA','NASA'):
    line=models[lab,b][k];assert line.shape==(22,(len(p)+1)//2)
    q=dict(r=dict(key=k,group=group,source='NZ',level=level,km=km),km=km,z=z,truth=lib.blocks(z,50),y=line[0])
    for tag,val in zip(TAGS124,line,strict=True):
     sc=diagnostic(q,val,tag,'NZ',0);st,wt,ds,dw=measures(axis,val)
     assert abs(sc['pred3_km']-ds)<1.e-6 and abs(s2-st)+abs(w2-wt)<1.e-8 and dw>=w2
     assert abs(sc['meter']-max(abs(direction(val)-actual)))<1.e-6
     out.append(dict(**sc,**details90(val,q),version=sid,dem=lab,wgs2=w2,wgs3=dw,wgs3_ground=w3,wgs2_dtm_m=(w2-w3)*1000,wgs3_dtm_m=(dw-w3)*1000,over=int(sc['pct']>6),high=int(sum(direction(val))>sum(actual))))
   print(k,level,round(km,3),*[round(t,1)for t in actual],flush=True)
 assert len(audit)==34 and len(out)==44*len(book) and len(book)<=26
 tables=[];verdict={}
 for lab in ['JAXA','NASA']:
  for level,select in [('全部',lambda r:True),('常规',lambda r:r['level']=='常规'),('低',lambda r:r['level']=='低'),('挑战',lambda r:r['level']=='挑战'),('短',lambda r:r['km']<10),('中',lambda r:10<=r['km']<30),('长',lambda r:r['km']>=30),('常规短',lambda r:r['km']<10 and r['level']=='常规')]:
   for tag in TAGS124:
    rr=[r for r in out if r['dem']==lab and r['method']==tag and select(r)]
    if not rr:continue
    vals=sorted(float(r['pct'])for r in rr)
    med=vals[int(np.ceil(.5*len(vals)))-1];p90=vals[int(np.ceil(.9*len(vals)))-1]
    if tag=='base':ref=p90
    tables.append(dict(dem=lab,level=level,tag=tag,n=len(vals),families=1,p50=med,p90=p90,base=ref,above=sum(x>6 for x in vals),meter=lib.mean(rr,'meter'),rate=lib.mean(rr,'rate'),dist=lib.mean(rr,'abs_m_km')))
    if level=='常规'and tag.startswith('65s'):verdict[lab+tag]=bool(p90<=6 and p90<=ref)
 names=[]
 for stem,rows in [('准入',audit),('地面',book),('明细',out),('分层',tables)]:
  if rows:
   f='新西兰步道'+stem+'187.csv';save(f,rows);names.append(f)
 f='新西兰步道核验187.npz'
 with (H/f).open('xb')as w:np.savez(w,**data)
 names.append(f)
 write('新西兰步道判定187.json',dict(score=sha(H/'nzjudge187.py'),ground=PRE180,freeze=freeze,products=grids,files={name:sha(H/name)for name in names},regular=verdict))
 print(len(book),len(out),Counter(r['reason']for r in audit),verdict,sha(H/'新西兰步道判定187.json'))
if __name__=='__main__':judge187(*sys.argv[1:])
~~~~~

## 早期/采集接续-201/receipt201.py

同文位置 后期/receipt201.py

原文 SHA-256 9f47a51fb9c6be606774284641ae332be47d2ea1ccd68097ddffb9ef74c9680b

~~~~~python
"""Read-only staged CLI receipt verification for LINZ native byte ranges."""
from hkreceipt150 import *
from common87 import staged87,ROOT87
import sys
libroot=S.D.parent
kitroot=libroot/'工具/基础/1.0.1'
assert kitroot.resolve()==kitroot and (kitroot/'rkcore.py').is_file()
sys.path.insert(0,str(kitroot))
import rkcore
def verify(mode):
 assert __debug__ and mode in ('race','walk')and rkcore.KIT==rkcore.SPEC=='1.0.1'
 label,stage,lock=('赛事',125,'b39520d1f9c8e0ed062cde0ad25c24d0c8b34c8f17698916f438f752db02fc65')if mode=='race'else ('步道',126,'114cbfe13187c35e1fca2a519b3d693a8bf4d69052125c2a06d2e0fce937dab7')
 m=S.D/'SHA256SUMS.txt'
 assert sha(m)==ROOT87
 files=rkcore.parse(m.read_bytes())
 for j,folder in enumerate(staged87(stage)):
  status=folder.parent/'状态.json';a=load(status)
  assert a['基线']==ROOT87 and a['前次']==rkcore.sha(rkcore.manifest(files)),j
  files.update(a['写入'])
 for k,h in a['写入'].items():
  path=folder/k
  assert path==path.resolve()and path.is_relative_to(folder)and sha(path)==h
 prefix='新西兰'+label+'关联187'
 f=H/(prefix+'.json');doc=load(f)
 assert sha(H/(prefix+'.csv'))==doc['table']and sha(H/'nzattach187.py')==doc['script']
 task=libroot/'待导入/采集任务'/doc['job'];assert task.resolve()==task and sha(task)==lock==doc['digest']
 jobs=load(task)['items'];assert len(jobs)==len(doc['rows'])
 sources,versions,pool,refs=state150(stage)
 proof=doc['resources'];seen=set();report=[]
 for t,r in zip(jobs,doc['rows'],strict=True):
  sid=r['version'];route=versions[sid];assert r['sha']==t['SHA256']==route['SHA256']==sha(S.locate(route['目标路径']))
  assert sources[t['来源编号']]['版本ID']==sid
  lookup={v['资源路径']:v['资源摘要']for v in refs[sid]if v['路线摘要']==r['sha']}
  paired={k:v for k,v in lookup.items()if pool[k].get('发布机构')=='LINZ'}
  expected={v['SHA256']for v in t['独立测绘']}
  assert set(paired.values())==expected and len(paired)==r['pieces']
  for k,h in paired.items():
   v=pool[k]
   assert v['类别']=='独立测绘' and v['产品']=='LiDAR-DEM-1m' and v['SHA256']==files[k]==h
   assert h in proof.values()
   if k not in seen:assert sha(S.locate(k))==h
   seen.add(k)
  report.append(dict(version=sid,key=r['key'],segments=len(paired),stations=r['stations']))
 assert {files[k]for k in seen}==set(proof.values())
 total=sum(v['segments']for v in report)
 out='新西兰'+label+'回查201.json'
 record=dict(prior=a['前次'],stage=stage,sha=sha(status),base=ROOT87,kit=sha(kitroot/'rkcore.py'),script=sha(H/'receipt201.py'),task=lock,doc=sha(f),rows=report,links=total,resources=len(seen),added=len(set(a['写入'])&seen),manifest=rkcore.sha(rkcore.manifest(files)))
 if not (H/out).exists():write(out,record)
 assert load(H/out)==record
 print(stage,len(report),total,len(seen),len(set(a['写入'])&seen),sha(H/out))
if __name__=='__main__':verify(sys.argv[1])
~~~~~

## 早期/采集接续-214/audit214.py

同文位置 后期/audit214.py

原文 SHA-256 5a767c4a3d8d5ae0ab4b89ed4f181acf07a3b63ce2ee34ce1c85cda1c2e30726

~~~~~python
"""Offline supplement check. Uses archived research files only."""
from pathlib import Path
import hashlib,json,csv,sys,math
p=Path(__file__).resolve().parent
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def audit(key):
 assert __debug__
 mark=p/'接续清单214.json';assert h(mark)==key
 doc=json.loads(mark.read_bytes());assert h(p.parent/'采集接续-201/接续清单201.json')==doc['prior']
 pool={}
 for n,v in doc['old'].items():
  q=p.parent/v[0]/n;assert h(q)==v[1];pool[n]=q
 for n,v in doc['files'].items():
  assert h(p/n)==v;pool[n]=p/n
 def data(k):return json.loads(pool[k].read_bytes())
 def read(k):return list(csv.DictReader(pool[k].open(encoding='utf-8-sig')))
 nz=data('新西兰步道回查201.json')
 assert len(nz['rows'])==26 and nz['added']==714 and nz['links']==742
 ids=set()
 for j,n,g in [(127,3,4),(128,3,48),(129,2,16),(131,1,20)]:
  a=data(('原件回查214_'if j==127 else '原件回查214b_')+str(j)+'.json')
  assert a['stage']==j and len(a['rows'])==n and len(a['used'])==g
  assert all(z['jaxa']>0 and z['nasa']>0 for z in a['rows'])
  ids.update(z['sid']for z in a['rows'])
 assert len(ids)==9
 ready=read('香港监督94_128准入.csv')
 assert len(ready)==3 and all(r['status']=='eligible' and r['level']=='常规' and r['legacyfamily']=='1' and 2<=float(r['km'])<10 for r in ready)
 assert len(read('香港监督94_128评分.csv'))==252
 d=data('日本判定213.json');assert d['lock']==h(pool['日本冻结213.json'])
 ref=read('日本测绘213.csv');assert len(ref)==6 and all(r['version']in ids for r in ref)
 by={(r['key'],r['scale_m']):r for r in ref}
 scores=read('日本逐线213.csv');assert len(scores)==84
 for q in scores:
  r=by[q['key'],q['scale_m']]
  up,down=float(r['gold_up']),float(r['gold_down'])
  err=max(abs(float(q['up'])-up),abs(float(q['down'])-down))*200/(up+down)
  assert abs(float(q['error_pct'])-err)<1.e-8 and float(q['wgs3'])>=float(r['wgs2'])
 scores=[r for r in scores if r['scale_m']=='80' and r['dem']=='JAXA']
 base={r['key']:float(r['error_pct'])for r in scores if r['method']=='base'}
 assert len(scores)==14 and len(base)==2 and all(float(r['error_pct'])<=min(6,base[r['key']])for r in scores if r['method'].startswith('141C'))
 assert all(float(r['error_pct'])<=min(6,base[r['key']])for r in scores if r['method']!='base')==d['passed']
 print('214',len(pool),len(ids),len(ready),len(base),d['passed'])
if __name__=='__main__':audit(sys.argv[1])
~~~~~

## 早期/采集接续-214/checkpoint214.py

同文位置 后期/checkpoint214.py

原文 SHA-256 71f14a7809f2b2de57be57c0a3fb0aa70701fe78a5fb9dd34f3dd14375fe30a6

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-201'
dest=d/'采集接续-214'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单201.json'
 assert h(prior)=='5e220491468b71450cf0369e4bf7bfa23d4bf47d4aefdadad3eadb9f8bf29f78'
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
 for k in """采集接续214.md checkpoint214.py audit214.py receipt201.py links214.py links214b.py hkreceipt150.py grade94.py 香港回查128.csv 香港交接153_3.json 香港逐点核对153_3.csv 加拿大真实范围315.csv canada315.py 加拿大赛事261.json 华盛顿原件329.json 华盛顿图幅331.jsonl 华盛顿依据331.jsonl 华盛顿格网332.json 华盛顿分块332.jsonl crest329.py proof329.py us331.py us332.py us333.py head332.py 北海道下载320_a.jsonl 北海道测绘322_JP_a.jsonl hok320.py gsi322.py jobs323.py east345.py east346.py 供给查询345.json 供给查询346.json""".split():add(k)
 def proof(k,v):
  add(k,v);a=read(p/k)
  for name,hsh in a.get('files',{}).items():add(name,hsh)
  return a
 add('新西兰步道回查201.json','121cbd8f4f709901dd62bc1e1d305bfd48ad2309bc01ff6facbc7b739b9c27cf')
 add('原件回查214_127.json','c649a838a36440afc4b833be70a3aa2e087eed830468ca9d88ee25177a896072')
 add('原件回查214b_128.json','7294a6f935ebdd9fcb1b118ff6906c7d8a4035551fe5567d89844f1232667139')
 add('原件回查214b_129.json','ac88dc8a446579745ac9b2342ac1f0db60ebc8cd68682bd90c67b3b167efe067')
 add('原件回查214b_131.json','4889988d3ff875f7c3432c611d1c38d24e3d44a73c6840b103da6f350496c3eb')
 add('香港回查128.json','ab0f18bc995c5098a0e9b7560210ee167272d73d49ccc7ee6a91251d31e931db')
 proof('香港监督94_128.json','5008e4ddbbf7c6f4ada7e32abb9c6ae7cd64a9474973ff55f8de52f7d64fac5d')
 proof('日本边界213.json','0894c6584debfb8bc745edd09c635afa322028c4d671c166047de8ce9a6cfffb')
 proof('日本冻结213.json','9a54b0208d20df565c00bb22f63410f270e06bd3831c3d48dd62a9ba52ffc88c')
 proof('日本判定213.json','4049830cb171d9ab094e5739b5f199b13ba2a3f4d2af3975cd93202315d063f8')
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续214.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=131,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单214.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单214.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-214/crest329.py

同文位置 后期/crest329.py

原文 SHA-256 f1d911498f9dd7e23f05af824888b6484a1cc63d49904e70af5da78186ad4064

~~~~~python
"""Keep only the publisher's unchanged official public 2026 out-and-back GPX."""
from published327 import *
import time,requests,urllib.robotparser as rp
from urllib.parse import unquote
from lxml import etree
from common87 import index87
def run():
 r,h=page(327,'w')
 assert r['sha']=='2b14ee277e9ab121c1f9eaca39eb91fece0fe99a8c343dd7236aac75a0b6ed0a'
 line=' '.join(h.text_content().split());assert 'ELEVATION GAIN 23,000+ ft'in line and 'double passage through the 2.5-mile Snoqualmie Pass Tunnel'in line
 url,=[urljoin(r['url'],s)for s in h.xpath('//a/@href')if s.endswith('.gpx')]
 name='2026_Cascade_Crest_100.gpx';assert url=='https://www.cascadecrest100.com/s/'+name
 assert not any('cascadecrest'in str(v).lower()for v in index87('路线来源',125))
 folder=root318(329);assert not folder.exists();trace=[]
 s=requests.Session();s.auth=lambda x:x
 for _ in range(3):
  o=urlsplit(url);host=o.netloc
  if o.scheme!='https'or o.query or o.fragment or host not in ['www.cascadecrest100.com','static1.squarespace.com','static.squarespace.com','images.squarespace-cdn.com'] or not unquote(o.path).endswith('/'+name):
   print('unverified redirect',host,unquote(o.path).split('/')[-1][:70]);break
  with s.get('https://'+host+'/robots.txt',timeout=(9,20),allow_redirects=False)as x:
   if x.status_code not in (200,404):print('rules',x.status_code);break
   bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
   if not bot.can_fetch('*',url):print('robots');break
  time.sleep(max(4,bot.crawl_delay('*')or 0))
  with s.get(url,stream=True,timeout=(10,35),allow_redirects=False)as z:
   trace.append([url,z.status_code]);print(host,z.status_code,flush=True)
   if z.status_code in (301,302,303,307,308):url=urljoin(url,z.headers['Location']);continue
   if z.status_code!=200:break
   b=z.raw.read(12000001,decode_content=True)
   assert len(b)<=12000000 and b'<gpx'in b[:2000]and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
   root=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
   pts=root.findall('.//{*}trkpt');assert len(pts)>100
   folder.mkdir();target=folder/name
   with target.open('xb')as w:w.write(b)
   print(len(b),len(pts),len(root.findall('.//{*}trkseg')),[a.text[:80]for a in root.findall('.//{*}trk/{*}name')if a.text][:3])
   write('华盛顿原件329.json',dict(src=r['url'],hash=r['sha'],file=name,sha=web.sha(target),steps=trace))
   return
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-214/east345.py

同文位置 后期/east345.py

原文 SHA-256 ba66cf59d7922bb5505e240000730eaedbddbdd929be6861d72c9d803739589b

~~~~~python
"""Public event leads. Only HTTPS landing pages and three publisher links. No route submission."""
from published327 import page,web,urljoin,urlsplit,sys,load,H
from fetch40 import T
def path345(n):
 assert n in range(345,369)
 p=T/f'terrain-20261227-{n}'
 assert p.resolve()==p and p.parent==T and not p.is_junction()
 return p
def run345(n,docs):
 assert not (H/f'供给查询{n}.json').exists() and not path345(n).exists()
 prior={t.get('source')for a in H.glob('供给查询*.json') for t in load(a).values()if isinstance(t,dict)}
 assert all(x.startswith('https://') and x not in prior for x in docs.values())
 assert len({urlsplit(v).hostname for v in docs.values()})==len(docs)<=20
 print(n,len(docs),flush=True)
 if '--get'in sys.argv:
  web.input125=path345
  web.browse134(n,docs)
if __name__=='__main__':
 docs={'ma':'https://www.madmooseevents.com/','aft':'https://www.aftontrailrun.com/','vv':'https://www.voyageur50.com/','ar':'https://www.arrowheadultra.com/','su':'https://www.superiorspringtrailrace.com/','mn':'https://www.rocksteady-running.com/','go':'https://gobeyondracing.com/','nj':'https://www.njtrailseries.com/','od':'https://www.olddominionrun.org/','vt':'https://vermont100.com/','pn':'https://www.pinecreekchallenge.com/','goat':'https://goat50k.org/','me':'https://www.trailmonsterrunning.com/','ul':'https://www.rockcreekrunner.com/','nh':'https://www.whitemountainmilers.com/'}
 for k,n,s,url in [('vh',327,'vh','https://new.vhtrc.org/races/whm'),('atc',326,'atc','https://www.atlantatrackclub.org/2027-westside-beltline-race-10k-3k')]:
  a,b=page(n,s)
  assert url in [urljoin(a['url'],v).rstrip('/')for v in b.xpath('//a/@href')]
  docs[k]=url
 run345(345,docs)
~~~~~

## 早期/采集接续-214/east346.py

同文位置 后期/east346.py

原文 SHA-256 d958e21ef7bbb739f892d3a23d9e15d6e2c070d2ddce8ecf2e1d3a29bef1fa4c

~~~~~python
from east345 import *
from lxml import html
from urllib.parse import urljoin
def pub346(n,k):
 r=load(H/f'供给查询{n}.json')[k];p=path345(n)/r['file']
 assert p.resolve()==p and p.parent==path345(n)and web.sha(p)==r['sha']
 h=html.fromstring(p.read_bytes())
 for b in h.xpath('//script|//style|//noscript'):b.drop_tree()
 return r,h,' '.join(h.text_content().split())
def detail(n,spec):
 out={}
 for k,(j,label,url)in spec.items():
  r,h,t=pub346(j,label)
  assert url in [urljoin(r['url'],v)for v in h.xpath('//a/@href')]
  out[k]=url
 run345(n,out)
if __name__=='__main__':
 detail(346,{'vh':(345,'vh','https://new.vhtrc.org/races/whm/course'),'aft':(345,'aft','https://www.aftontrailrun.com/maps-and-data/'),'su':(345,'su','https://www.superiorspringtrailrace.com/maps-and-data/'),'vt':(345,'vt','https://vermont100.com/site-terms-conditions/'),'go':(345,'go','https://gobeyondracing.com/races/elk-kings-25k/')})
~~~~~

## 早期/采集接续-214/geo321.py

同文位置 后期/geo321.py

原文 SHA-256 3333f81eca129f9940ca48c3de8a0813d6ebd2b2ad018ea74377b794b56ae11f

~~~~~python
"""Local inventory check on original hiking files, retaining KML."""
from common87 import *
from hok320 import guides320,raw320,validate305 as validate320,ET,evidence320,root318
def verify321():
 rec={r['key']:r for r in map(json.loads,(H/'北海道下载320_a.jsonl').read_text('utf8').splitlines())}
 labels=guides320();assert len(rec)==len(labels)==2
 for row in labels:
  k=row['key'];f=raw320(row);h=validate320(row,f.read_bytes())
  assert rec[k]['code']==200 and h==rec[k]['sha']==sha(f)
  assert all(rec[k][key]==v for key,v in row.items())
  xml=ET.fromstring(f.read_bytes())
  if f.suffix=='.gpx':
   trk,=xml.findall('.//{*}trkseg');pts=trk.findall('{*}trkpt')
   xy=np.array([(v.get('lon'),v.get('lat'))for v in pts],float)
   title=xml.findtext('.//{*}trk/{*}name')
  else:
   assert f.suffix=='.kml' and k=='hw-rakko-dake'and not xml.findall('.//{*}Track')
   line,=xml.findall('.//{*}LineString')
   xy=np.array([v.split(',')[:2]for v in line.findtext('{*}coordinates').split()],float)
   title,=[t.findtext('{*}name')for t in xml.findall('.//{*}Placemark') if t.findall('.//{*}LineString')]
  assert 'Hokkaido' in title and len(xy)>4 and np.isfinite(xy).all()
  assert (xy>[139,41]).all() and (xy<[146,46]).all() and not exclusion68(xy).any()
  yield dict(row,sha=h,title_raw=title),xy
def geometry321(xy):
 dist=lib.single.dist(xy);v=np.diff(dist)
 if v.max()>500 or dist[-1]<=0:raise ValueError('gap')
 n=np.maximum(1,np.ceil(v/10).astype(int));idx=np.repeat(np.arange(len(n)),n)
 dt=(np.arange(len(idx))-np.repeat(np.cumsum(n)-n,n))/n[idx]
 ext=np.vstack([xy[:-1][idx]+np.diff(xy,axis=0)[idx]*dt[:,None],xy[-1]])
 d=lib.single.dist(ext);L=d[-1]
 points=np.stack([np.interp(np.linspace(0,L,2*round(L/20)+1),d,t)for t in ext.T],axis=1)
 return points,L/1000.
def keys321(p):
 u=set()
 def tile(a,b):
  u.add(f'{a}_{b}');return np.zeros((256,256))
 lib.raster(p,'JP',tile)
 return sorted(u)
def plan321():
 seen={r['SHA256']for r in index87('路线分类',125)}
 ids={r['来源编号']for r in index87('路线来源',125)}
 available={a:t for (s,a),t in registry87(125).items()if s=='JP'}
 sat={(r['类别'],int(r['西南角经度']),int(r['西南角纬度'])) for r in index87('资源',125)if r['类别']in ('JAXA','NASA')}
 inputs=[];required=defaultdict(list);missing=set()
 for r,xy in verify321():
  assert r['key']not in ids and r['sha'] not in seen
  seen.add(r['sha']);ids.add(r['key'])
  maxstep=max(np.diff(lib.single.dist(xy)));tiles=[];km=lib.single.dist(xy)[-1]/1000
  cells=sorted({(int(a),int(b))for a,b in np.floor(xy)})
  for lab in ['JAXA','NASA']:
   missing.update((lab,*pair)for pair in cells if(lab,*pair)not in sat)
  if maxstep<=500:
   pts,km=geometry321(xy);tiles=keys321(pts)
   if r['file'].endswith('.gpx'):
    q,x=lib.points(raw320(r));assert np.array_equal(q,pts)and x==km
   for j in tiles:required[j].append(r['key'])
  inputs.append(dict(**r,km=km,vertices=len(xy),maxgap=maxstep,gsi=tiles,cells=cells))
  print(r['key'][3:19],len(xy),round(km,2),round(maxstep),len(tiles),cells)
 plan=dict(version='1.0.0',code={k:sha(H/k)for k in ['hok320.py','geo321.py','北海道下载320_a.jsonl','common87.py']},items=inputs,required=dict(sorted(required.items())),inventory={t:available[t]for t in sorted(required) if t in available},pairs=sorted(missing))
 print('GSI',len(required),'reuse',len(plan['inventory']),'missing satellite',len(missing))
 write('北海道补图321.json',plan);print(sha(H/'北海道补图321.json'))
if __name__=='__main__':plan321()
~~~~~
