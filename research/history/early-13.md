# 早期研究与原料接入 · 14

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-214/gsi322.py

同文位置 后期/gsi322.py

原文 SHA-256 c5ac2d624b595bf50ae2ebe54676f53b458e3e7a991681484ed5ebcab292e280

~~~~~python
"""GSI Japan ground tiles, published at z14. Only named tiles, byte-preserving text."""
from assets288 import *
from geo321 import verify321,root318
def safe322(n,k):
 assert n==320
 f=root318(n)/k
 assert f.resolve()==f and f.parent==root318(n)and re.fullmatch(r'[a-zA-Z0-9_.-]+',k)
 return f
GP322='2f4baacd959868fe4b670270e85c7b2e3967fdba71fce3f1db72d113434c9177'
def items322():
 f=H/'北海道补图321.json';assert sha(f)==GP322
 q=load(f)
 assert all(sha(H/k)==v for k,v in q['code'].items()) and len(q['required'])==14 and len(q['inventory'])==5
 owners={r['key']:r['task']for r,xy in verify321()}
 out=[]
 for t,ids in q['required'].items():
  if t in q['inventory']:continue
  a,b=map(int,t.split('_'));assert 14550<a<14850 and 5900<b<6130
  u=f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{a}/{b}.txt'
  name='DEM-z14_'+t+'.bin';n=min(owners[k]for k in ids)
  assert asset68(dict(路径=name,产品='DEM-z14',来源=u))==t
  out.append(dict(batch=n,src='JP',tag=t,url=u,file=name))
 return sorted(out,key=lambda u:(u['batch'],u['tag']))
def fetch322(src,name):
 q=[v for v in items322()if v['src']==src and not safe322(v['batch'],v['file']).exists()]
 assert re.fullmatch('[a-z0-9]+',name)
 log=H/f'北海道测绘322_{src}_{name}.jsonl';assert log.resolve().parent==H and not log.exists()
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
  dst=safe322(v['batch'],v['file']);status=0;rec=dict(v);t=time.monotonic()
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
 if len(sys.argv)>1:fetch322('JP',sys.argv[1])
 else:print(Counter(v['batch']for v in items322()))
~~~~~

## 早期/采集接续-214/head332.py

同文位置 后期/head332.py

原文 SHA-256 42e6a50a56b1294a262308dd639dee0e04bb9b7e42d2fa6e584a1523ce0ca280

~~~~~python
from us331 import *
def resume():
 rec,=map(json.loads,(H/'华盛顿图幅331.jsonl').read_bytes().splitlines())
 assert rec['status']==200 and all(rec[k]==v for k,v in inspect331().items())
 tag=rec['tag'];prefix='StagedProducts/Elevation/13/TIFF/current/'+tag+'/USGS_13_'+tag
 _,bot=web310()
 log=H/'华盛顿依据331.jsonl'
 old={a['name']:a for a in map(json.loads,log.read_bytes().splitlines())}if log.exists()else {}
 for suf in ['.xml','.tif']:
  key=prefix+suf;size=rec['objects'][key];assert size>0
  out=root318(329)/('USGS_13_'+tag+'.xml'if suf=='.xml'else tag+'_0_32767.bin')
  assert out.resolve()==out
  if out.name in old:
   assert sha(out)==old[out.name]['sha']
   continue
  assert not out.exists()
  c=requests.Session();c.auth=lambda x:x;c.headers['Connection']='close'
  print(out.name,'query',flush=True)
  try:obs=take311(c,bot,PUB310+key,out,0,size-1 if suf=='.xml'else 32767,None if suf=='.xml'else size)
  except (requests.exceptions.ConnectionError,requests.exceptions.Timeout)as exc:
   print('connect',type(exc).__name__,flush=True);continue
  with log.open('a',encoding='utf8')as stream:stream.write(json.dumps(obs)+'\n')
  print(obs['name'],obs['sha'],flush=True)
if __name__=='__main__':resume()
~~~~~

## 早期/采集接续-214/hok320.py

同文位置 后期/hok320.py

原文 SHA-256 b7bee3029c4388daf302e6e8413466b44fa3c8fc047faa83d6f0c41950d9421c

~~~~~python
from guide318 import *
from common87 import index87
def evidence320(n,k):
 if n==298:return evidence305(n,k)
 assert n==319
 f=H/'供给查询319.json';assert sha(f)=='699f8ae126d32f8a54c7db38ed3f0abc35041a40c31728efc30c8270fcf072f3'
 meta=load(f)[k];q=root318(n)/meta['file'];assert q.resolve()==q and q.is_file()and sha(q)==meta['sha']
 h=html.fromstring(q.read_bytes())
 for node in h.xpath('//script|//style|//noscript'):node.drop_tree()
 return meta,h,' '.join(h.text_content().split())
def guides320():
 credit,_,s=evidence320(298,'credit')
 assert credit['url']==HOME305+'hokkaido-wilds-attribution-guide' and 'Creative Commons Attribution-ShareAlike 4.0' in s
 rows=[]
 for n in (319,):
  for k in load(H/f'供给查询{n}.json'):
   r,h,v=evidence320(n,k);page=r['url'];slug=page.split('/')[-1]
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
   assert re.fullmatch(r'https://hokkaidowilds[.]org/wp-content/uploads/20[0-9]{2}/[0-9]{2}/[-a-zA-Z0-9_.]+[.](gpx|kml)',u),u
   assert u in {a.get('href')for a in h.xpath('//a[@href]')if 'route file download'in a.text_content()}
   task=320;assert not is_kml and '..'not in u
   rows.append(dict(task=task,key='hw-'+slug,n=n,k=k,page=page,sha_page=r['sha'],title=title,credit=author,license=credit['url'],src=u,declared=match[0],km_pub=float(match[1]),up_pub=float(match[2]),file=u.split('/')[-1]))
 assert len(rows)==len({r['src']for r in rows})==2
 return sorted(rows,key=lambda r:(r['km_pub'],r['key']))
def raw320(r):
 root=root318(r['task']);f=root/r['file'];assert f.resolve()==f and f.parent==root
 return f
def validate305(r,b):
 assert 500<len(b)<=8000000 and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
 xml=ET.fromstring(b);ext=r['file'].split('.')[-1]
 assert xml.tag.split('}')[-1].lower()==ext and ext in ('kml','gpx')
 if ext=='gpx':
  assert len(xml.findall('.//{*}trkpt'))+len(xml.findall('.//{*}rtept'))>=4
 else:assert xml.findall('.//{*}LineString')or xml.findall('.//{*}Track')
 return hashlib.sha256(b).hexdigest()
def fetch320(label):
 plan=guides320()
 assert re.fullmatch('[a-z]+',label)
 log=H/f'北海道下载320_{label}.jsonl';assert not log.exists()
 ses=requests.Session();ses.auth=lambda x:x
 with ses.get(HOME305+'robots.txt',timeout=(12,30),allow_redirects=False)as r:
  if r.status_code not in (200,404):print(r.status_code);return
  bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else [])
 for rec in plan:
  dst=raw320(rec);u=rec['src'];code=0;info=dict(rec)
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
 q=guides320()
 src={r.get('下载地址')for r in index87('路线来源',125)}
 assert all(r['src']not in src for r in q)
 if len(sys.argv)>1:fetch320(sys.argv[1])
 else:print([(v['key'],v['km_pub'],v['up_pub'])for v in q])
~~~~~

## 早期/采集接续-214/jobs323.py

同文位置 后期/jobs323.py

原文 SHA-256 7c2b5ec2450633d31611c4d717b8c3ab61606d5ed822b926c20d4598ccc4ad61

~~~~~python
"""Verify every Hokkaido ground station, source and licence prior to the 1.0.1 handoff."""
from gsi322 import *
from geo321 import geometry321,evidence320
import re
def evidence323(meta,text):
 return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=text)
def pages323(row):
 m,h,txt=evidence320(row['n'],row['k'])
 ix=txt.index('Hokkaido Hiking /')
 a=txt[ix:txt.index('mHighest point',ix)+len('mHighest point')]
 assert row['declared']in a and row['credit']in a and len(a)<=500
 credit,_,s=evidence320(298,'credit')
 auth='All content on the Hokkaido Wilds, unless stated otherwise, is now licensed under a Creative Commons Attribution-ShareAlike 4.0 license.'
 assert auth in s
 return [evidence323(m,a),evidence323(credit,auth)]
def tasks323(job,stage=125):
 opts={r['tag']:r for r in items322()}
 assert len(opts)==9
 log=H/'北海道测绘322_JP_a.jsonl';assets={}
 info={k['key']:k for k in load(H/'北海道补图321.json')['items']}
 for rec in map(json.loads,log.read_text('utf8').splitlines()):
  t=rec['tag'];assert t not in assets and all(rec[q]==v for q,v in opts[t].items())and rec['status']==200
  f=safe322(rec['batch'],rec['file']);assert sha(f)==rec['sha'] and f.stat().st_size==rec['bytes']
  assets[t]=dict(**rec,matrix=validate288(rec,f.read_bytes()))
 assert len(assets)==9
 old=registry87(stage)
 for t,item in load(H/'北海道补图321.json')['inventory'].items():
  v=old['JP',t];assert v==item and t not in assets
  p=S.locate(v['路径']);assert sha(p)==v['SHA256']
  meta=dict(tag=t,src='JP',url=v['来源'],sha=v['SHA256'],path=v['路径'],batch=None)
  assets[t]=dict(**meta,matrix=validate288(meta,p.read_bytes()))
 rows=[];packages=defaultdict(list)
 for r,xy in verify321():
  n=r['task'];k=r['key'];item=info[k]
  p,km=geometry321(xy);seen=set();proof=pages323(r)
  assert all(item[q]==v for q,v in r.items())
  def tile(a,b):
   key=f'{a}_{b}';seen.add(key)
   return assets[key]['matrix']
  z=lib.raster(p,'JP',tile)
  assert sorted(seen)==item['gsi']
  bad=int(np.sum(~np.isfinite(z)))
  sep=float(np.max(np.diff(lib.single.dist(xy))))
  print(k[3:19],len(p),len(seen),bad,round(sep,1),flush=True)
  assert bad==0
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
    ref=dict(文件=u['file'],SHA256=u['sha'],来源=u['url'],发布机构='国土地理院',产品='DEM-z14',地区='日本',批次='20261227-'+str(n),关联依据=why)
   else:
    f=u['path']
    ref=dict(资源路径=f,关联依据=why)
   refs.append(ref)
  origin.update(独立测绘=refs)
  packages[n].append(origin)
  rows.append(dict(key=k,batch=n,header=item['title_raw'],src=r['page'],download=r['src'],author=r['credit'],credit=r['license'],license='CC BY-SA 4.0',sha=r['sha'],declared_km=r['km_pub'],declared_up=r['up_pub'],declared_down='',km=km,vertices=len(xy),samples=len(p),maxgap=sep,grids=len(seen),invalid=bad))
 for n in [320]:
  assert len(packages[n])==2
  b=(json.dumps(dict(items=packages[n]),ensure_ascii=False,indent=1)+'\n').encode('utf8')
  print(n,len(packages[n]),sha256(b).hexdigest(),flush=True)
  if n==job:
   f=safe322(n,'job.json')
   if not f.exists():
    with f.open('xb')as out:out.write(b)
   assert f.read_bytes()==b
 if job==320:
  name='北海道交接323.csv'
  if not (H/name).exists():save(name,rows)
  print('audit',sha(H/name))
if __name__=='__main__':tasks323(*map(int,sys.argv[1:]))
~~~~~

## 早期/采集接续-214/jp213.py

同文位置 后期/jp213.py

原文 SHA-256 6bf020fbede60d49255c7135ffa255139edbcda08c503fbcbcd6e6912f2fdec5

~~~~~python
from control141 import *
from geo321 import verify321,geometry321
from hspace136 import lines136,geom136
from hkreceipt150 import state150
from geo58 import axes,measures
from profile66 import totals66
from windows68 import code68
import sys
LOCK='3ade09278b8a2436e4e997a276301ea050c2806ca5f79ea9a0a4c3e010fef26e'
def cohort():
 assert sha(H/'设计213.md')=='1b243e91ce5cb5a18545bbcaca750ee6d5b8318791852c1c5fcd89efe7a6ec9e'
 assert sha(H/'北海道交接323.csv')=='690a0a81c21bb5b685e8d39d8b6b5e71fb12e04b318850bb8639a2884ac86fe7'
 assert sha(H/'北海道补图321.json')=='2f4baacd959868fe4b670270e85c7b2e3967fdba71fce3f1db72d113434c9177'
 labels={a['key']:a for a in read(H/'北海道交接323.csv')}
 for v,xy in verify321():
  p,km=geometry321(xy);k=v['key'];a=labels.pop(k)
  assert a['sha']==v['sha']and km==float(a['km'])and not exclusion68(np.vstack((p,xy,lib.rc.m.moved(p,-3,6)))).any()
  yield k,p,xy,km,a
 assert not labels
def space():
 assert sha(H/'空间冻结140.json')==SPACE140
 spec=load(H/'空间冻结140.json');old=load(fixed87(15,'空间冻结65.json'))
 pts=[q['p']for q in read_data87()]
 for label,n in [('新增监督124',220),('增补监督100',155)]:
  file=label+'.npz';assert sha(H/file)==load(H/(label+'.json'))['files'][file]
  with np.load(H/file,allow_pickle=False)as a:pts.extend(a['p'+str(i)]for i in range(n))
 assert len(pts)==len(spec['rows'])==1672
 subset=spec['splits'][10];assert subset['area']==old['splits'][10]['area']=='日本'
 assert set(old['splits'][10]['train'])<=set(subset['train'])
 assert all(spec['rows'][i]['source']!='日本'for i in subset['train'])
 train=np.vstack([cart(pts[i])for i in subset['train']]);tree=cKDTree(train);cells=set(code68(train))
 whole=cKDTree(np.vstack([cart(p)for p in pts]))
 oldgeo={k:geom136(xy)for k,_,_,__,xy,___ in lines136()}
 rows=[];overlap=[]
 for k,p,xy,km,r in cohort():
  test=cart(np.vstack((xy,p,lib.rc.m.moved(p,-3,6))))
  gap=tree.query(test)[0].min();assert gap>5100 and cells.isdisjoint(set(code68(test)))
  x=geom136(xy)
  for peer,y in oldgeo.items():
   u,v=lib.measure(x,y);s,t=lib.measure(y,x)
   overlap.append(dict(key=k,peer=peer,new=u,old=s,similar=int(min(u,s)>=.9)))
  oldgeo[k]=x
  rows.append(dict(key=k,km=km,sha=r['sha'],group='JP/HokkaidoWilds',gap=gap,prior=whole.query(test)[0].min(),fold=10))
 assert len(rows)==2 and len(overlap)==25
 save('日本重合213.csv',overlap);save('日本隔离213.csv',rows)
 print('min',min(t['gap']for t in rows),'matches',sum(r['similar']for r in overlap))
 write('日本边界213.json',dict(files={k:sha(H/k)for k in ['jp213.py','设计213.md','日本重合213.csv','日本隔离213.csv','北海道交接323.csv','geo321.py','control141.py','engine63.py','北海道补图321.json']},space=SPACE140))
 print(sha(H/'日本边界213.json'))
def predict(stage,pin):
 assert sha(H/'日本边界213.json')==pin
 for k,h in load(H/'日本边界213.json')['files'].items():assert sha(H/k)==h
 assert not any(int(r['similar'])for r in read(H/'日本重合213.csv'))
 locked141(LOCK);weights={};local={}
 for seed in S141:
  f=f'局部65s{seed}_10.json';m=fixed87(15,f)
  assert sha(m)==load(fixed87(15,f'冻结65s{seed}.json'))['models'][f]
  weights[f]=sha(m);local[f'65s{seed}']=E.model63(load(m))
  for a in ('C',):local[f'141{a}s{seed}']=state141(name141(a,seed,10))
 tags=['base',*local]
 def solve(p,h,km):
  y,_,_=lib.rc.prior(p,h,km,lib.weights)
  result={'base':y,**solve92(p,h[:9],y,km,local)}
  return np.stack([result[k]for k in tags])
 sources,records,pool,links=state150(stage);items={}
 for k,points,xy,km,r in cohort():
  sid=sources[k]['版本ID'];raw=records[sid]
  assert raw['SHA256']==sha(S.locate(raw['目标路径']))==r['sha']
  assets={a['资源路径']:pool[a['资源路径']]for a in links[sid]if pool[a['资源路径']]['类别']in ('NASA','JAXA')}
  for path,v in assets.items():assert sha(S.locate(path))==v['SHA256']
  items[k]=(r,points,km,axes(xy,km),assets)
 arrays={};log=[];used={};meta=[]
 for source in ['JAXA','NASA']:
  for tag,(info,points,km,axis,assets)in items.items():
   p=points[::2];rdr=lib.Reader(assets,source);h,gap=lib.field(p,rdr)
   assert not gap and rdr.used and not rdr.gaps and set(rdr.used)<=set(assets)
   used.update({k:assets[k]['SHA256']for k in sorted(rdr.used)})
   out=solve(p,h,km);reverse=solve(p[::-1],h[:,::-1],km)
   arrays[source+'_'+tag]=out
   for label,y,back in zip(tags,out,reverse,strict=True):
    diff=max(float(abs(y-back[::-1]).max()),float(abs(totals66(y,km*1000)-totals66(back[::-1],km*1000)).max()))
    assert diff<1e-5 and max(abs(y[[0,-1]]-h[0,[0,-1]]))<1e-7 and E.tv(y)<=E.tv(h[0])+1e-6
    up,down=direction(y);a,b,c,d=measures(axis,y)
    log.append(dict(source=source,key=info['key'],method=label,up=up,down=down,km2=a,wgs2=b,km3=c,wgs3=d,reverse=diff))
 assert len(log)==28 and len(arrays)==4
 fn='日本剖面213.npz';assert not (H/fn).exists()
 np.savez(H/fn,**arrays);save('日本剖面213.csv',log)
 write('日本冻结213.json',dict(space=pin,stage=stage,model=LOCK,weights=weights,assets=used,tags=tags,files={k:sha(H/k)for k in [fn,'日本剖面213.csv']}))
 print(sha(H/'日本冻结213.json'))
if __name__=='__main__':
 if len(sys.argv)==1:space()
 else:predict(int(sys.argv[1]),sys.argv[2])
~~~~~

## 早期/采集接续-214/links214.py

同文位置 后期/links214.py

原文 SHA-256 e70243eab32808caedaa6bce80b5dc6e8ff551859ef8911c670988b9d47a470c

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
# Validate one previously agreed batch. Count SHA-distinct associations separately from new files.
JOBS={
 127:("terrain-20261226-271/job.json","2ac016fe8a52f2f7d5e861a6c7d8b9b454d483c49cb9d9b3298d6635706398d6",3,0),
 128:("terrain-20261226-153/job_3.json","63a6514b9675a50ac7d27d38f86f9668603544204e9186c8ef18d1ca6b98c778",3,-1),
 129:("terrain-20261227-320/job.json","58808da9a00e961cc4c5381bb9e2dafd353a07c84afeb9caa05d473858a7a87a",2,14),
 130:("terrain-20261227-329/job.json","3ceb58063bf521d0612966fce2bfecdbe191e76bcd6e9fa89f0117976c74f1e9",1,18)}
def verify(stage):
 assert __debug__ and rkcore.KIT==rkcore.SPEC=='1.0.1'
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
 task,lock,number,ground=JOBS[stage];job=libroot/'待导入/采集任务'/task
 assert job.resolve()==job and sha(job)==lock
 tasks=load(job)['items'];assert len(tasks)==number
 src,vers,res,refs=state150(stage);report=[];used={};seen=set()
 for t in tasks:
  k=t['来源编号'];sid=src[k]['版本ID'];a0=vers[sid];path=a0['目标路径']
  assert a0['SHA256']==t['SHA256']==files[path]==sha(S.locate(path))
  assert path in a['写入']and a0['来源类型']==t['来源类型'] and a0['国家或地区']==t['国家或地区']
  hits=[x for x in refs[sid]if x['路线摘要']==t['SHA256']]
  linked={x['资源路径']:x['资源摘要']for x in hits}
  for name,h in linked.items():
   assert files[name]==h==res[name]['SHA256']
   if name not in used:
    assert sha(S.locate(name))==h
    used[name]=h
  matched={h for name,h in linked.items()if res[name]['类别']=='独立测绘'}
  expected={x['SHA256']if '文件'in x else res[x['资源路径']]['SHA256']for x in t.get('独立测绘',[])}
  assert matched==expected
  seen|=matched
  count=Counter(res[name]['类别']for name in linked)
  assert count['JAXA']and count['NASA']
  report.append(dict(key=k,sid=sid,raw=a0['SHA256'],jaxa=count['JAXA'],nasa=count['NASA'],survey=len(matched),survey_new=sum(n in a['写入']for n,h in linked.items()if h in matched)))
 if ground>=0:assert len(seen)==ground
 output=H/f'原件回查214_{stage}.json'
 doc=dict(stage=stage,verify=sha(H/'links214.py'),kit=sha(kitroot/'rkcore.py'),lock=lock,status=sha(status),base=ROOT87,rows=report,used=used,new=[n for n in used if n in a['写入']])
 if not output.exists():write(output.name,doc)
 assert load(output)==doc
 print(stage,number,len(seen),len(used),len(doc['new']),sha(output),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:verify(int(k))
~~~~~

## 早期/采集接续-214/links214b.py

同文位置 后期/links214b.py

原文 SHA-256 7c734511661b9b8cbfe703fc26cd0e3b92a59cee41a4b44e5a57af105119257c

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
# Validate one previously agreed batch. Count SHA-distinct associations separately from new files.
JOBS={
 127:("terrain-20261226-271/job.json","2ac016fe8a52f2f7d5e861a6c7d8b9b454d483c49cb9d9b3298d6635706398d6",3,0),
 128:("terrain-20261226-153/job_3.json","63a6514b9675a50ac7d27d38f86f9668603544204e9186c8ef18d1ca6b98c778",3,-1),
 129:("terrain-20261227-320/job.json","58808da9a00e961cc4c5381bb9e2dafd353a07c84afeb9caa05d473858a7a87a",2,14),
 130:("terrain-20261227-329/job.json","3ceb58063bf521d0612966fce2bfecdbe191e76bcd6e9fa89f0117976c74f1e9",1,18)}
def verify(stage):
 assert __debug__ and rkcore.KIT==rkcore.SPEC=='1.0.1'
 m=S.D/'SHA256SUMS.txt'
 assert sha(m)==ROOT87
 files=rkcore.parse(m.read_bytes())
 for j,folder in enumerate(staged87(stage)):
  status=folder.parent/'状态.json';a=load(status)
  assert a['基线']==ROOT87 and a['前次']==rkcore.sha(rkcore.manifest(files)),j
  files.update(a['写入'])
 if stage==131:
  prev=staged87(stage)[-2];issued=load(prev.parent/'状态.json')
  def gaps(folder):
   f,=folder.glob('目录与索引/*/图幅缺项.jsonl')
   return [v for v in map(json.loads,f.read_text('utf8').splitlines()) if '237639b1b4fb6371cef2-01'in str(v)]
  assert len(gaps(prev))==1 and not gaps(folder)
  for k,h in issued['写入'].items():assert sha(prev/k)==h
  a=dict(a,写入=issued['写入']|a['写入'])
 for k,h in load(status)['写入'].items():
  path=folder/k
  assert path==path.resolve()and path.is_relative_to(folder)and sha(path)==h
 task,lock,number,ground=JOBS[130 if stage==131 else stage];job=libroot/'待导入/采集任务'/task
 assert job.resolve()==job and sha(job)==lock
 tasks=load(job)['items'];assert len(tasks)==number
 src,vers,res,refs=state150(stage);report=[];used={};seen=set()
 for t in tasks:
  k=t['来源编号'];sid=src[k]['版本ID'];a0=vers[sid];path=a0['目标路径']
  assert a0['SHA256']==t['SHA256']==files[path]==sha(S.locate(path))
  assert path in a['写入']and a0['来源类型']==t['来源类型'] and a0['国家或地区']==t['国家或地区']
  hits=[x for x in refs[sid]if x['路线摘要']==t['SHA256']]
  linked={x['资源路径']:x['资源摘要']for x in hits}
  for name,h in linked.items():
   assert files[name]==h==res[name]['SHA256']
   if name not in used:
    assert sha(S.locate(name))==h
    used[name]=h
  matched={h for name,h in linked.items()if res[name]['类别']=='独立测绘'}
  expected={x['SHA256']if '文件'in x else res[x['资源路径']]['SHA256']for x in t.get('独立测绘',[])}
  assert matched==expected
  seen|=matched
  count=Counter(res[name]['类别']for name in linked)
  assert count['JAXA']and count['NASA']
  report.append(dict(key=k,sid=sid,raw=a0['SHA256'],jaxa=count['JAXA'],nasa=count['NASA'],survey=len(matched),survey_new=sum(n in a['写入']for n,h in linked.items()if h in matched)))
 if ground>=0:assert len(seen)==ground
 output=H/f'原件回查214b_{stage}.json'
 doc=dict(stage=stage,verify=sha(H/'links214b.py'),kit=sha(kitroot/'rkcore.py'),lock=lock,status=sha(status),base=ROOT87,rows=report,used=used,new=[n for n in used if n in a['写入']])
 if not output.exists():write(output.name,doc)
 assert load(output)==doc
 print(stage,number,len(seen),len(used),len(doc['new']),sha(output),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:verify(int(k))
~~~~~

## 早期/采集接续-214/proof329.py

同文位置 后期/proof329.py

原文 SHA-256 c1a844c280195035355317b6c92887b93b83aed1cb948b3c3c4f1fa5e7f93884

~~~~~python
"""Keep only the publisher's unchanged official public 2026 out-and-back GPX."""
from published327 import *
import time,requests,urllib.robotparser as rp
from urllib.parse import unquote
from lxml import etree
from common87 import index87,write
def run():
 r,h=page(327,'w')
 assert r['sha']=='2b14ee277e9ab121c1f9eaca39eb91fece0fe99a8c343dd7236aac75a0b6ed0a'
 line=' '.join(h.text_content().split());assert 'ELEVATION GAIN 23,000+ ft'in line and 'double passage through the 2.5-mile Snoqualmie Pass Tunnel'in line
 url,=[urljoin(r['url'],s)for s in h.xpath('//a/@href')if s.endswith('.gpx')]
 name='2026_Cascade_Crest_100.gpx';assert url=='https://www.cascadecrest100.com/s/'+name
 assert not any('cascadecrest'in str(v).lower()for v in index87('路线来源',125))
 folder=root318(329);assert folder.is_dir();trace=[]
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
  with s.head(url,stream=True,timeout=(10,35),allow_redirects=False)as z:
   trace.append([url,z.status_code]);print(host,z.status_code,flush=True)
   if z.status_code in (301,302,303,307,308):url=urljoin(url,z.headers['Location']);continue
   if z.status_code!=200:break
   target=folder/name;assert target.resolve()==target and target.stat().st_size==130756
   b=target.read_bytes();enc=z.headers.get('Content-Encoding','identity');wire=int(z.headers.get('Content-Length','0'))
   assert (enc=='gzip'and 0<wire<len(b))or(enc=='identity'and wire==len(b))
   assert web.sha(target)=='a336a190b5136e1adc88a1b70cc761989043b2f639f6add24f3121d4286dd972'
   assert len(b)<=12000000 and b'<gpx'in b[:2000]and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
   root=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
   pts=root.findall('.//{*}trkpt');assert len(pts)>100

   print(len(b),len(pts),len(root.findall('.//{*}trkseg')),[a.text[:80]for a in root.findall('.//{*}trk/{*}name')if a.text][:3])
   write('华盛顿原件329.json',dict(content_encoding=enc,head_length=wire,decoded=len(b),recovery='GET 日志记录前缺少 write 导入，保留已存原件。采用 HEAD 核对重定向链和原文件，首次 HEAD 将压缩长度和解压后的 XML 长度比较未通过，后续分列，仅凭 HEAD 无法独立复算实体摘要。未重新下载。',src=r['url'],hash=r['sha'],file=name,sha=web.sha(target),steps=trace))
   return
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-214/score213.py

同文位置 后期/score213.py

原文 SHA-256 2aa8cb5dde4d273b1097843ead53a953220c27cc10c50d8bff471439993eeaa9

~~~~~python
from jp213 import *
from assets288 import validate288
def score(lock):
 f=H/'日本冻结213.json';assert sha(f)==lock;v=load(f);stage=v['stage']
 assert v['space']=='0894c6584debfb8bc745edd09c635afa322028c4d671c166047de8ce9a6cfffb'and v['model']==LOCK
 for k,h in v['files'].items():assert sha(H/k)==h
 entries,records,resources,links=state150(stage)
 assets=registry87(stage);grid={};opened={};out=[];survey=[];pinned={};primary=[]
 obs={(a['source'],a['key'],a['method']):a for a in read(H/'日本剖面213.csv')}
 with np.load(H/'日本剖面213.npz',allow_pickle=False)as data:
  for key,p,xy,km,r in cohort():
   sid=entries[key]['版本ID'];entry=records[sid]
   path=S.locate(entry['目标路径']);h=r['sha'];assert sha(path)==entry['SHA256']==h
   assert entry['国家或地区']=='日本'and entry['来源类型']=='公共步道'and r['declared_down']==''and r['license']=='CC BY-SA 4.0'
   refs={v['资源路径']:v['资源摘要']for v in links[sid]if v['路线摘要']==h};seen=set()
   def tile(x,y):
    k=f'{x}_{y}';a=assets['JP',k];src=a['路径']
    assert a['SHA256']==refs[src]and a['产品']=='DEM-z14'
    if k not in grid:
     f=S.locate(src);assert sha(f)==a['SHA256']
     grid[k]=validate288(dict(src='JP',tag=k),f.read_bytes());opened[src]=a['SHA256']
    seen.add(k);return grid[k]
   raw=lib.raster(p,'JP',tile);rev=lib.raster(p[::-1],'JP',tile)
   assert len(seen)==int(r['grids'])and np.isfinite(raw).all()and max(abs(raw-rev[::-1]))<1.e-7
   axis=axes(xy,km);pinned[key]=raw
   for scale in (80,40,120):
    z=lib.ref(raw,scale);truth=direction(z);level=lib.classify(km,z)
    assert max(abs(z-lib.ref(rev,scale)[::-1]))<1.e-6
    s,w,u,g=measures(axis,z);assert abs(u*1000-dist3(z,km))<1.e-5
    note=dict(key=key,sha=h,level=level,version=sid,scale_m=scale,km=km,wgs2=w,wgs_ground3=g,guide_km=float(r['declared_km']),guide_up=float(r['declared_up']),guide_down='',author=r['author'],src=r['src'],license=r['license'],gold_up=truth[0],gold_down=truth[1],ground3=u)
    survey.append(note)
    for lab in ('JAXA','NASA'):
     lines=data[lab+'_'+key];assert lines.shape==(7,(len(p)+1)//2)
     for tag,profile in zip(v['tags'],lines,strict=True):
      a=obs[lab,key,tag];t=direction(profile);st,wt,ds,dw=measures(axis,profile)
      assert abs(s-st)+abs(w-wt)+abs(float(a['wgs3'])-dw)+abs(t[0]-float(a['up']))+abs(t[1]-float(a['down']))<1.e-6
      rate=float(max(abs(t-truth))/np.mean(truth)*100)
      out.append(dict(**note,dem=lab,method=tag,up=t[0],down=t[1],error_pct=rate,km3=ds,wgs3=dw,wgs2_ref_m=(w-g)*1000,wgs3_ref_m=(dw-g)*1000,guide2_m=1000*(w-note['guide_km']),guide3_m=1000*(dw-note['guide_km'])))
      if scale==80 and lab=='JAXA':
       if tag=='base':base=rate;print(key,level,round(km,3),*(round(z,1)for z in truth),round(rate,3))
       else:primary.append(rate<=6 and rate<=base);print(tag,round(rate,3))
 assert len(out)==84 and len(primary)==12 and len(opened)==14
 save('日本测绘213.csv',survey);save('日本逐线213.csv',out)
 f=H/'日本测绘213.npz'
 with f.open('xb')as stream:np.savez(stream,**pinned)
 write('日本判定213.json',dict(lock=lock,files={k:sha(H/k)for k in ['日本测绘213.csv','日本逐线213.csv','日本测绘213.npz','score213.py']},assets=opened,passed=all(primary)))
 print(all(primary),sha(H/'日本判定213.json'))
if __name__=='__main__':score(sys.argv[1])
~~~~~

## 早期/采集接续-214/us331.py

同文位置 后期/us331.py

原文 SHA-256 c6651502a144dc753e39bb005cc81e5b5dab87e77bc5781daf133508bb7585e9

~~~~~python
"""One public outbound GPX to Hyak. Keep source exactly as supplied and outside training."""
from usa311 import *
from guide318 import root318
from published327 import page
import sys
def inspect331():
 r,h=page(327,'w');meta=load(H/'华盛顿原件329.json');folder=root318(329);f=folder/meta['file']
 assert f.resolve()==f and f.parent==folder and sha(f)==meta['sha']=='a336a190b5136e1adc88a1b70cc761989043b2f639f6add24f3121d4286dd972'
 assert r['sha']==meta['hash']and r['url']==meta['src']and meta['steps'][0][0]in [urljoin(r['url'],u)for u in h.xpath('//a/@href')]
 assert all(x['SHA256']!=sha(f)for x in index87('路线分类',125))
 root=etree.parse(str(f),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 assert root.findtext('.//{*}metadata/{*}name')=='2026 Cascade Crest 100'and len(root.findall('.//{*}trkseg'))==1
 def pt(x):return [float(x.get(q))for q in ('lon','lat')]
 points=np.array(list(map(pt,root.findall('.//{*}trkpt'))))
 w={x.findtext('{*}name'):pt(x)for x in root.findall('.//{*}wpt')}
 assert len(points)==3145 and not exclusion68(points).any()
 delta=lib.single.dist(points)
 dist=lambda a,b:float(lib.single.dist(np.array([a,b]))[-1])
 start=dist(w['0 - 100 - Start / Finish'],points[0]);end=dist(w['51 - Hyak'],points[-1])
 assert start<60 and end<100 and dist(points[0],points[-1])>20000
 assert np.all(np.floor(points)==[-122,47])
 existing=index87('资源',125)
 miss={lab:len([a for a in existing if pat in a['路径'].lower()])for lab,pat in [('US','n48w122'),('JAXA','n047w122'),('NASA','aw_-122_47')]}
 assert not any(miss.values())
 return dict(file=f.name,sha=meta['sha'],tag='n48w122',n=len(points),km=float(delta[-1]/1000),maxgap=float(max(np.diff(delta))),gaps=int(sum(np.diff(delta)>500)),start=start,end=end,stock=miss,eligible=False)
def catalog():
 jobs=[inspect331()];print('eligible',len(jobs),flush=True)
 client,bot=web310()
 dest=H/'华盛顿图幅331.jsonl'
 assert dest.resolve().parent==H and not dest.exists()
 for item in jobs:
  tag=item['tag'];prefix='StagedProducts/Elevation/13/TIFF/current/'+tag+'/'
  uri=PUB310+'?'+urlencode({'list-type':'2','prefix':prefix,'max-keys':'12'})
  if not bot.can_fetch('*',uri):break
  time.sleep(max(5,bot.crawl_delay('*')or 0))
  rec=dict(item,source=uri);status=0
  try:
   with client.get(uri,allow_redirects=False,timeout=(15,65),stream=True)as r:
    status=r.status_code
    if status==200:
     body=r.raw.read(130001,decode_content=True);assert len(body)<130001
     doc=etree.fromstring(body,parser=etree.XMLParser(resolve_entities=False,no_network=True))
     files={x.findtext('{*}Key'):int(x.findtext('{*}Size'))for x in doc.findall('{*}Contents')}
     assert all(k.startswith(prefix)for k in files)
     rec.update(hash=hashlib.sha256(body).hexdigest(),objects=files)
  except Exception as exc:rec.update(error=type(exc).__name__)
  rec['status']=status
  with dest.open('a',encoding='utf8')as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
  print(tag,status,len(rec.get('objects',{})),rec.get('error',''),flush=True)
  if status in (401,403,429)or 'error'in rec:break

def head():
 rec,=map(json.loads,(H/'华盛顿图幅331.jsonl').read_bytes().splitlines())
 assert rec['status']==200 and all(rec[k]==v for k,v in inspect331().items())
 name=rec['tag'];prefix='StagedProducts/Elevation/13/TIFF/current/'+name+'/USGS_13_'+name
 c,bot=web310()
 for suf in ['.xml','.tif']:
  key=prefix+suf;size=rec['objects'][key];assert size>0
  out=(root318(329)/('USGS_13_'+name+'.xml'if suf=='.xml'else name+'_0_32767.bin'))
  assert out.resolve()==out and not out.exists()
  obs=take311(c,bot,PUB310+key,out,0,size-1 if suf=='.xml'else 32767,None if suf=='.xml'else size)
  with (H/'华盛顿依据331.jsonl').open('a',encoding='utf8')as stream:stream.write(json.dumps(obs)+'\n')
  print(obs['name'],obs['sha'],flush=True)
if __name__=='__main__':
 if '--catalog'in sys.argv:catalog()
 elif '--meta'in sys.argv:head()
 else:print(inspect331())
~~~~~

## 早期/采集接续-214/us332.py

同文位置 后期/us332.py

原文 SHA-256 dc3b1f66c97c26dba839ec90db5828800218a8e33cb8e77fcff34e872c453d91

~~~~~python
"""Native USGS blocks along the exact published geometry. For stock coverage only, not training."""
from us331 import *
from usa312 import coords312,tags312,tile312
def path332(name):
 f=root318(329)/name
 assert f.parent==root318(329) and f.resolve()==f and not f.is_symlink()
 return f
def manifest():
 item=inspect331()
 entries=[json.loads(z)for z in (H/'华盛顿依据331.jsonl').read_bytes().splitlines()]
 assert len(entries)==2
 md,header=entries
 for r in entries:assert sha(path332(r['name']))==r['sha']
 xml=etree.parse(str(path332(md['name'])),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 def field(q):return xml.findtext('.//'+q)
 assert field('origin')=='U.S. Geological Survey'and field('title').startswith('USGS 1/3 Arc Second n48w122 ')and '3D Elevation Program'in field('abstract')
 assert field('altdatum')=='North American Vertical Datum of 1988' and field('altunits')=='meters'
 assert field('horizdn')=='North American Datum of 1983' and field('accconst').startswith('None.')and 'no guarantee'in field('useconst')
 t=tags312(path332(header['name']).read_bytes())
 pts=etree.parse(str(path332(item['file'])),parser=etree.XMLParser(no_network=True,resolve_entities=False)).findall('.//{*}trkpt')
 x=np.array([(float(v.get('lon')),float(v.get('lat')))for v in pts])
 # Interpolation here only determines raster coverage. Large gaps are reported and fail research eligibility.
 d=lib.single.dist(x);m=np.unique(np.r_[d,np.arange(0.,d[-1],10.)])
 points=np.column_stack([np.interp(m,d,v)for v in x.T]);q,op,acc=coords312(points,item['tag'],t)
 i,j=q.astype(int).T
 grid=np.unique(np.concatenate([((i+a)//512)+22*((j+b)//512)for a in (0,1)for b in (0,1)]))
 rows=[]
 for idx in grid.tolist():
  lo=t[324][idx]-4;hi=lo+t[325][idx]+7
  assert 32767<lo<hi<header['total']and hi-lo<2500000
  rows.append(dict(idx=idx,lo=lo,hi=hi,name=f'n48w122_{lo}_{hi}.bin'))
 print(len(rows),len(q),field('title'),op,acc,flush=True)
 return dict(source=item,xml=md,head=header,title=field('title'),points=len(q),blocks=rows,code={v:sha(H/v)for v in ['us331.py','us332.py','usa311.py','usa312.py']}),q
def get(pin):
 f=H/'华盛顿格网332.json';assert sha(f)==pin and load(f)==manifest()[0]
 plan=load(f);h=plan['head'];log=H/'华盛顿分块332.jsonl'
 old={r['idx']:r for r in map(json.loads,log.read_bytes().splitlines())}if log.exists()else {}
 c,b=web310();c.close();c=requests.Session();c.auth=lambda x:x;c.headers['Connection']='close'
 for target in plan['blocks']:
  dst=path332(target['name']);idx=target['idx']
  if idx in old:
   assert sha(dst)==old[idx]['sha']and all(old[idx][k]==v for k,v in target.items())
   continue
  assert not dst.exists()
  for retry in range(3):
   try:r=take311(c,b,h['url'],dst,target['lo'],target['hi'],h['total'],h['etag']);break
   except (requests.exceptions.ConnectionError,requests.exceptions.Timeout)as e:
    print('connect',idx,retry+1,type(e).__name__,flush=True)
    if retry==2:raise
    time.sleep(20)
  assert all(target[k]==r[k]for k in ['lo','hi','name'])
  with log.open('a',encoding='utf8')as s:s.write(json.dumps(dict(idx=idx,**r))+'\n')
  print(idx,dst.stat().st_size,flush=True)
if __name__=='__main__':
 if len(sys.argv)==2:get(sys.argv[1])
 else:
  info,_=manifest();f=H/'华盛顿格网332.json'
  if not f.exists():write(f.name,info)
  assert info==load(f)
  print(sha(f))
~~~~~

## 早期/采集接续-214/us333.py

同文位置 后期/us333.py

原文 SHA-256 b2079b7611e9b00c8a794b27e1110ffd48c58289c845239243630f75876826c6

~~~~~python
"""Verify USGS native byte ranges and linkage evidence, without inferring a return leg."""
from us332 import *
PIN='6b47a1c10a94f38df091d64be73b522d62f3596937526248f7c493ebd3d3b7fa'
def prepare():
 f=H/'华盛顿格网332.json';assert sha(f)==PIN
 plan,q=manifest();assert load(f)==plan
 raw=plan['source'];md=plan['xml'];head=plan['head']
 rows=[json.loads(z)for z in (H/'华盛顿分块332.jsonl').read_bytes().splitlines()]
 assert len(rows)==16
 x,y=q.T;xi=x.astype(int);yi=y.astype(int)
 used=set()
 valid=np.zeros((len(q),4),bool)
 for goal,r in zip(plan['blocks'],rows,strict=True):
  assert all(r[k]==v for k,v in goal.items())and r['etag']==head['etag']and r['url']==head['url']and r['total']==head['total']
  dst=path332(r['name']);assert sha(dst)==r['sha']and dst.stat().st_size==r['hi']-r['lo']+1
  a=tile312(dst.read_bytes());idx=r['idx']
  for c,(i,j)in enumerate([(0,0),(1,0),(0,1),(1,1)]):
   mask=((xi+i)//512+22*((yi+j)//512))==idx
   if not mask.any():continue
   assert not valid[mask,c].any();used.add(idx)
   z=a[(yi[mask]+j)%512,(xi[mask]+i)%512]
   valid[mask,c]=np.isfinite(z)&(z>-400)&(z<5000)
 assert len(used)==len(rows)and valid.all()
 print('native cells',len(used),len(valid),int(valid.sum()))
 refs=[]
 for a in [md,head]+rows:
  info=('官方 FGDC 说明，含发布日期、垂直坐标和使用声明。'if a==md else '原生 TIFF 目录与坐标系，前 32768 字节。'if a==head else '原生 TIFF 压缩块，索引 '+str(a['idx'])+'，字节闭区间 '+str(a['lo'])+'–'+str(a['hi'])+'。')
  why=plan['title']+'。'+info+'3DEP NAD83 / NAVD88。仅用于 GPX 去程原有范围，原点及约 10 米加密覆盖检查合计 10947 站，四邻有效。大点距间插点只核对覆盖。格网不代表隧道内高程，不作整场累计升降监督。'
  refs.append(dict(文件=a['name'],SHA256=a['sha'],来源=a['url'],发布机构='USGS',产品='3DEP-13-COG',地区='美国',批次='20250813-n48w122',关联依据=why))
 r,h=page(327,'w');s=' '.join(h.text_content().split())
 a=s.index('A captivating out-n-back course');b=s.index('RUnners Manual',a)
 proof=[dict(来源=r['url'],页面摘要=r['sha'],摘录=s[a:s.index('Out-and-Back Course stats',a)].strip()),dict(来源=r['url'],页面摘要=r['sha'],摘录=s[s.index('Out-and-Back Course stats',a):b].strip()),dict(来源=r['url'],页面摘要=r['sha'],摘录=s[b:s.index('Online Map',b)].strip())]
 assert all(x['摘录']in s and len(x['摘录'])<=500 for x in proof)
 short='官网为往返赛的路线下载。该原版 GPX 从 Easton 至 51 - Hyak 折返点附近，仅去程约 79.98 km。保留原貌，未补返程。网页所列 ELEVATION GAIN 23,000+ ft 指整个往返方案，非本文件的累计升降。未查得明确累计下降。全程两次经过 2.5 英里隧道，地表格网不能表示隧道。3 处原点距超过 500 米，最长约 1413 米。禁止作完整百英里或测绘训练样本。'
 item=dict(来源类型='赛事原版',来源编号='cascadecrest100-2026-hyak',赛事或发布机构='Cascade Crest 100',组别或线路='Out-and-back Easton to Hyak 去程原件',国家或地区='美国',运动类型='越野跑',运动依据='赛事官网该往返赛道的 Runners Manual 与路线说明列出跑者、越野赛道和补给站，赛道 86% trail。',年份='2026',年份依据='文件名称和 GPX 元数据标题 2026 Cascade Crest 100、轨迹名称 2026。',年份说明='导航栏显示次年抽签，不更改原件年份。',补充证据=short,证据=proof,来源页=r['url'],下载地址=load(H/'华盛顿原件329.json')['steps'][0][0],文件=raw['file'],SHA256=raw['sha'],已核对=True,独立测绘=refs)
 dest=path332('job.json');b=(json.dumps(dict(items=[item]),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 print(len(refs),len(b),hashlib.sha256(b).hexdigest())
 if '--apply'in sys.argv:
  if not dest.exists():
   with dest.open('xb')as g:g.write(b)
  assert dest.read_bytes()==b
if __name__=='__main__':prepare()
~~~~~

## 早期/采集接续-353/audit353.py

同文位置 后期/audit353.py

原文 SHA-256 dfea42432f754b26f579aeeea9862f3322d95b2eafe7387298a6fca61a760fde

~~~~~python
from pathlib import Path
import numpy as np
import hashlib,csv,json,sys
p=Path(__file__).resolve().parent
def h(f):
 assert f.resolve()==f and f.is_file()
 return hashlib.sha256(f.read_bytes()).hexdigest()
def read(k):return list(csv.DictReader((p/k).open(encoding='utf-8-sig')))
def meta(k,key):
 assert h(p/k)==key,k
 doc=json.loads((p/k).read_bytes())
 for name,v in doc.get('files',{}).items():assert h(p/name)==v,name
 return doc
def audit(key):
 d=p.parent if p.name=='采集接续-353'else Path('<local-path>')
 a=meta('美国原生判据353.json',key);assert a['ground_code']==h(p/'truth353.py')
 v=meta('美国两源352.json',a['prediction']);plan=meta('美国两线352.json',v['plan'])
 assert plan['fold']==11 and plan['design']==h(p/'设计352.md')and h(p/'west352.py')==plan['code']['west352.py']
 rec=meta('美国补充回查350_132.json',plan['receipt']);assert rec['stage']==132 and len(rec['rows'])==3 and len(rec['new'])==38 and len(rec['used'])==43
 assert a['grid']==h(p/'美国补采格网349.json')and a['receipts']==h(p/'美国补采分块349.jsonl')
 geo=read('美国覆盖350.csv');assert len(geo)==6 and sum(int(r['stations'])for r in geo)==80738
 assert all(int(r['neighbours'])==4*int(r['stations'])for r in geo)
 assert {r['version']for r in geo if r['submission']=='True'}=={r['sid']for r in rec['rows']}
 lines=read('美国空间352.csv')
 assert {q['sid']for q in lines}=={r['sid']for r in rec['rows']}-{plan['repeat']}
 assert all(all(r[k+'_linked']=='0'and float(r[k+'_distance'])>5100 for k in ('train141','train140','dev'))for r in lines)
 f=d/'1.5.0研究-13'/'日美距离58.csv'
 assert h(f)=='2ab7b416d017c90dcddc59787120c8493ec554d9adf0042e24403cc9e1d9e9a0'
 old={r['version']:r for r in csv.DictReader(f.open(encoding='utf-8-sig'))if r['method']=='ground'}
 tab=read('美国原生复核353.csv');assert len(tab)==16 and len(read('美国位置核对353.csv'))==14
 outputs={(q['sid'],q['lab'],q['method']):q for q in read('美国预测352.csv')}
 assert len(outputs)==16
 def ud(y):
  t=np.diff(y);return np.maximum(0,t).sum(),np.maximum(0,-t).sum()
 ok=True
 with np.load(p/'美国预测352.npz',allow_pickle=False)as pred,np.load(p/'美国测绘站点353.npz',allow_pickle=False)as ground:
  for q in lines:
   sid=q['sid'];assert old[sid]['key']==q['key']
   z=ground[q['tag']+'_primary'];assert np.isfinite(z).all()
   for r in [r for r in tab if r['version']==sid]:
    u,d=ud(pred['_'.join([r['dem'],sid,r['method']])])
    g,l=float(r['reference_up']),float(r['reference_down'])
    assert max(abs(u-float(r['up'])),abs(d-float(r['down'])))<1.e-6
    e=200*max(abs(u-g),abs(d-l))/(g+l)
    assert abs(e-float(r['pct']))<1.e-6 and abs(float(r['wgs2'])-float(old[sid]['wgs2km']))<1.e-6
    if r['dem']=='JAXA'and r['method']!='base':ok=ok and bool(e<=6)
   print(sid,round(g-float(old[sid]['up']),4),round(l-float(old[sid]['down']),4))
 assert ok==a['passed']
 print(353,16,'new independent versions',0,'result',ok)
if __name__=='__main__':audit(sys.argv[1])
~~~~~

## 早期/采集接续-353/checkpoint353.py

同文位置 后期/checkpoint353.py

原文 SHA-256 fdc90e14ecb53e9547cd6b197ec920baf3dc68ff17e41b91d1b650c149ebb3ff

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-214'
dest=d/'采集接续-353'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单214.json'
 assert h(prior)=='9836c56f66008cd83ff43e8f49ca4ee3061c51926369c072084348d7ccb76d93'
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
 for k in """采集接续353.md checkpoint353.py audit353.py us347.py us348.py us349.py us350.py job351.py links351.py 美国补采目录347.jsonl 美国补采依据348.jsonl 美国补采格网349.json 美国补采分块349.jsonl 美国覆盖350.csv 美国关联350.json 设计352.md west352.py truth353.py 美国两线352.json""".split():add(k)
 add('美国补充回查350_132.json','1c5948d597b4b0d6ec72d29091a15094f8070c4682bb8fb106e422ca73ac92b5')
 for k,v in [('美国两源352.json','f7e8075dec3a14db5b31ef3e65f6b82c8c557a203ada5bf08c4df49ec22ab184'),('美国原生判据353.json','124c34b252813c08e700a264636cb65b255512b7c9f6de31ce2c4c704b921a84')]:
  add(k,v)
  for key,val in read(p/k)['files'].items():add(key,val)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续353.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=132,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单353.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单353.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-353/job351.py

同文位置 后期/job351.py

原文 SHA-256 7c149ea53449ea2bc195a44b6291c7a37cb083b821b82c814c54aee2aa90e8c0

~~~~~python
"""Use route IDs for legacy supplements. The source index is immutable for duplicate version rows."""
from pathlib import Path
import json,sys,hashlib,re
wd=Path('<local-path>')
base=wd/'待导入/采集任务'
def task():
 f=base/'terrain-20261227-usgs350.json';assert f.resolve()==f
 assert hashlib.sha256(f.read_bytes()).hexdigest()=='234cc15646eef9176035f8884b0bc629f47efe11408109b051ff112e2cb7d95b'
 q=json.loads(f.read_bytes());p=base.parent/'暂存/e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1/000130/变更'
 def read(k):
  a,=p.glob('目录与索引/*/'+k+'.jsonl');assert a.resolve()==a
  return list(map(json.loads,a.read_bytes().splitlines()))
 old=read('路线来源');versions=read('路线分类')
 for item in q['items']:
  rid=item['路线ID'];sid=item['来源编号']
  v,=[r for r in versions if r['路线ID']==rid and r['SHA256']==item['SHA256'] and r['来源类型']==item['来源类型']]
  assert v['版本ID']==rid+'-01'
  w,=[r for r in old if r['来源编号']==sid and r['版本ID']==v['版本ID']]
  assert w['路线摘要']==item['SHA256']and w['下载地址']==item['下载地址']
  assert not re.fullmatch('[A-Za-z0-9_-]{1,64}',sid)
  # The CLI validates even the unused legacy source field. Use the stable existing ID of the route for this submission.
  assert re.fullmatch('[0-9a-f]{20}',rid)and not any(q['来源编号']==rid and q['路线ID']!=rid for q in old)
  item['来源编号']=rid
 b=(json.dumps(q,ensure_ascii=False,indent=1)+'\n').encode('utf8')
 h=hashlib.sha256(b).hexdigest();print(h)
 if len(sys.argv)>1:
  assert sys.argv[1]==h
  g=base/'terrain-20261227-usgs351.json';assert g.resolve()==g
  if not g.exists():
   with g.open('xb')as o:o.write(b)
  assert g.read_bytes()==b
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-353/links351.py

同文位置 后期/links351.py

原文 SHA-256 aa022ba8e4f56186a3fa545aa3f7cb0ffc0a03df54a70ab48da43a934e359305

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
# Validate one previously agreed batch. Count SHA-distinct associations separately from new files.
JOBS={
 127:("terrain-20261226-271/job.json","2ac016fe8a52f2f7d5e861a6c7d8b9b454d483c49cb9d9b3298d6635706398d6",3,0),
 128:("terrain-20261226-153/job_3.json","63a6514b9675a50ac7d27d38f86f9668603544204e9186c8ef18d1ca6b98c778",3,-1),
 129:("terrain-20261227-320/job.json","58808da9a00e961cc4c5381bb9e2dafd353a07c84afeb9caa05d473858a7a87a",2,14),
 130:("terrain-20261227-329/job.json","3ceb58063bf521d0612966fce2bfecdbe191e76bcd6e9fa89f0117976c74f1e9",1,18)}
JOBS[132]=('terrain-20261227-usgs351.json','c22e020ed1ce168288e354666f456e5a2895a1775b8bdcaccb1035068d0e8e5f',3,38)
def verify(stage):
 assert stage==132
 assert __debug__ and rkcore.KIT==rkcore.SPEC=='1.0.1'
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
 task,lock,number,ground=JOBS[stage];job=libroot/'待导入/采集任务'/task
 assert job.resolve()==job and sha(job)==lock
 tasks=load(job)['items'];assert len(tasks)==number
 src,vers,res,refs=state150(stage);report=[];used={};seen=set()
 for t in tasks:
  assert t['来源编号']==t['路线ID']
  sid=t['路线ID']+'-01';k,=[key for key,v in src.items()if v['版本ID']==sid and v['下载地址']==t['下载地址']]
  assert not any(q in name for name in a['写入']for q in ['路线版本','路线分类','路线来源','线路/'])
  a0=vers[sid];path=a0['目标路径']
  assert a0['SHA256']==t['SHA256']==files[path]==sha(S.locate(path))
  assert path not in a['写入']and a0['来源类型']==t['来源类型'] and a0['国家或地区']==t['国家或地区']
  hits=[x for x in refs[sid]if x['路线摘要']==t['SHA256']]
  linked={x['资源路径']:x['资源摘要']for x in hits}
  for name,h in linked.items():
   assert files[name]==h==res[name]['SHA256']
   if name not in used:
    assert sha(S.locate(name))==h
    used[name]=h
  matched={h for name,h in linked.items()if res[name]['类别']=='独立测绘'}
  expected={x['SHA256']if '文件'in x else res[x['资源路径']]['SHA256']for x in t.get('独立测绘',[])}
  assert matched==expected and any(v['version']==sid and v['key']==k for v in read(H/'美国覆盖350.csv'))
  seen|=matched
  count=Counter(res[name]['类别']for name in linked)
  assert count['JAXA']and count['NASA']
  report.append(dict(key=k,sid=sid,raw=a0['SHA256'],jaxa=count['JAXA'],nasa=count['NASA'],survey=len(matched),survey_new=sum(n in a['写入']for n,h in linked.items()if h in matched)))
 if ground>=0:assert len(seen)==ground
 output=H/f'美国补充回查350_{stage}.json'
 doc=dict(stage=stage,verify=sha(H/'links351.py'),kit=sha(kitroot/'rkcore.py'),lock=lock,status=sha(status),base=ROOT87,rows=report,used=used,new=[n for n in used if n in a['写入']])
 if not output.exists():write(output.name,doc)
 assert load(output)==doc
 print(stage,number,len(seen),len(used),len(doc['new']),sha(output),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:verify(int(k))
~~~~~

## 早期/采集接续-353/truth353.py

同文位置 后期/truth353.py

原文 SHA-256 2aff14867def098ad8d4a0cfc9e7b85d9cafc5e048b54fb1418d4fa17550f304

~~~~~python
from west352 import *
from us350 import loc348,PLAN,BLOCKS
from geo58 import G
def grade(lock):
 f=H/'美国两源352.json';assert sha(f)==lock
 doc=load(f);assert doc['plan']==sha(H/'美国两线352.json')
 for k,v in load(H/'美国两线352.json')['code'].items():assert sha(H/k)==v
 for k,v in doc['files'].items():assert sha(H/k)==v
 items=list(selected())
 f=H/'美国补采格网349.json';assert sha(f)==PLAN
 plan=load(f)
 for k,h in plan['code'].items():assert sha(H/k)==h
 f=H/'美国补采分块349.jsonl';assert sha(f)==BLOCKS
 rows=list(map(json.loads,f.read_bytes().splitlines()));assert len(rows)==58
 f=H/'美国原生分块313.jsonl';assert sha(f)==load(H/'美国原生判据147.json')['receipts'][f.name]
 rows.extend(r for r in map(json.loads,f.read_bytes().splitlines())if r['tag']=='n40w120')
 assert len(rows)==61
 blobs={(r['tag'],r['idx']):r for r in rows}
 assert len(blobs)==61
 def locate(r):
  old={b['name']for b in plan['blocks']if b['old']}|{plan['grids']['n40w120'][k]['name']for k in ['md','head']}
  path=loc311(r['name']) if r['name'] in old else loc348(r['name'])
  assert sha(path)==r['sha']
  return path
 for b in plan['blocks']:
  r=blobs[b['tag'],b['idx']];h=plan['grids'][b['tag']]['head']
  assert all(r[k]==b[k]for k in ['lo','hi','name'])and r['url']==h['url'] and r['etag']==h['etag']and h['total']==r['total']
 blocks={}
 for info,_,_,_ in items:
  r,=[x for x in plan['routes']if x['sid']==info['sid']]
  for idx in r['blocks']:
   t=r['tag'];blocks[t,idx]=tile312(locate(blobs[t,idx]).read_bytes())
 def bilinear(tag,p):
  table=tags312(locate(plan['grids'][tag]['head']).read_bytes())
  xy,_,_=coords312(p,tag,table)
  x,y=xy.T;ix,iy=np.floor(x).astype(int),np.floor(y).astype(int)
  result=np.zeros(len(ix))
  for a in [0,1]:
   for b in [0,1]:
    dx,dy=ix+a,iy+b;ids=dx//512+22*(dy//512);g=np.empty(len(x))
    for j in np.unique(ids):
     if (tag,j)not in blocks:return None
     mask=ids==j;g[mask]=blocks[tag,j][dy[mask]%512,dx[mask]%512]
    assert np.isfinite(g).all()and g.min()>-400 and g.max()<5000
    result+=g*(1-abs(x-dx))*(1-abs(y-dy))
  return result
 results=[];sensitivity=[];heights={}
 with np.load(H/'美国预测352.npz',allow_pickle=False)as src:
  for info,pts,axis,assets in items:
   tag=info['tag'];km=info['km'];sid=info['sid']
   levels={}
   for side,az in [('primary',None),('east',90),('west',270),('north',0),('south',180)]:
    ll=pts
    if az is not None:
     lon,lat,_=G.fwd(*pts.T,np.full(len(pts),float(az)),np.full(len(pts),4.))
     ll=np.column_stack([lon,lat])
    z=bilinear(tag,ll)
    if z is not None:heights[tag+'_'+side]=z
    for scale in ([80,40,120]if az is None else [80]):
     row=dict(tag=tag,key=info['key'],side=side,scale=scale,valid=int(z is not None),up='',down='',wgs3='')
     if z is not None:
      y=lib.ref(z,scale);u,d=direction(y)
      row.update(up=u,down=d,wgs3=measures(axis,y)[-1])
      levels[side,scale]=y
     sensitivity.append(row)
   gold=levels['primary',80];gup,gdn=direction(gold);wg=measures(axis,gold)[-1]
   print(tag,lib.classify(km,gold),round(gup,1),round(gdn,1),len(levels),flush=True)
   for lab in ['JAXA','NASA']:
    for name in ['base']+['141Cs'+str(s)for s in S141]:
     y=src[lab+'_'+sid+'_'+name]
     metrics=score87(y,gold,km)
     a,b,c,d=measures(axis,y)
     errs=[score87(y,q,km)['pct']for (side,scale),q in levels.items()if scale==80]
     results.append(dict(key=info['key'],version=info['sid'],kind='赛事原版',sheet=tag,dem=lab,method=name,level=lib.classify(km,gold),reference_up=gup,reference_down=gdn,**metrics,min_pct=min(errs),max_pct=max(errs),wgs2=b,wgs3=d,gold3=wg,flat_m=1000*(b-wg),spatial_m=1000*(d-wg)))
 assert len(results)==16 and len(sensitivity)==14
 files={}
 for k,v in [('美国原生复核353.csv',results),('美国位置核对353.csv',sensitivity)]:
  if not (H/k).exists():save(k,v)
  else:assert read(H/k)==[{k:str(x)for k,x in r.items()}for r in v]
  files[k]=sha(H/k)
 k='美国测绘站点353.npz'
 if not (H/k).exists():np.savez(H/k,**heights)
 else:
  with np.load(H/k,allow_pickle=False)as a:assert all(np.array_equal(a[n],v)for n,v in heights.items())
 files[k]=sha(H/k)
 k='美国原生判据353.json'
 write(k,dict(prediction=lock,ground_code=sha(H/'truth353.py'),grid=PLAN,receipts=BLOCKS,files=files,passed=all(r['pct']<=6 for r in results if r['method']!='base'and r['dem']=='JAXA')))
 print(sha(H/k))
if __name__=='__main__':grade(sys.argv[1])
~~~~~

## 早期/采集接续-353/us347.py

同文位置 后期/us347.py

原文 SHA-256 51ccab77aafb4ec320b1cd71c8d54cd5ea4a3c7e7129ac856d5c4f7e77050714

~~~~~python
"""Coverage for already indexed public US GPX only. No user or holdout inputs."""
from usa312 import *
from east345 import path345
NAMES347={'www.rednewtracing.com-4cf07c1f903b':'n43w077','www.rednewtracing.com-0d99db27dad3':'n43w077','silverstatestriders.com-a17ad3ba62bd':'n40w120','silverstatestriders.com-3952c162eff5':'n40w120','www.highlonesome100.com-e177fea7069b':'n39w107','53cd5f1c5f4ad4be':'n39w079'}
def items347():
 v=staged87(127)[-1]
 def read347(k):
  f,=v.glob('目录与索引/*/'+k+'.jsonl');assert f.resolve()==f
  return list(map(json.loads,f.read_text('utf8').splitlines()))
 a={q['来源编号']:q for q in read347('路线来源')if q['来源编号']in NAMES347}
 b={q['版本ID']:q for q in read347('路线分类')if q['国家或地区']=='美国'and q['来源类型']=='赛事原版'}
 assets={q['路径']:q for q in read347('资源')}
 links=defaultdict(list)
 for q in read347('路线资源'):links[q['版本ID']].append(assets[q['资源路径']])
 assert all(not any(t in str(r).lower()for t in set(NAMES347.values()))for r in assets.values()if r['类别']=='独立测绘')
 for k,tag in NAMES347.items():
  x=a[k];sid=x['版本ID'];r=b[sid]
  assert {'NASA','JAXA'}<={v['类别']for v in links[sid]} and not any(v['类别']=='独立测绘'for v in links[sid])
  path=S.locate(r['目标路径']);assert path.resolve()==path and sha(path)==r['SHA256']==x['路线摘要']
  root=etree.parse(str(path),parser=etree.XMLParser(no_network=True,resolve_entities=False))
  assert len(root.findall('.//{*}trkseg'))==1 and path.suffix.lower()=='.gpx'
  xy=np.array([(float(t.get('lon')),float(t.get('lat')))for t in root.findall('.//{*}trkpt')])
  assert not exclusion68(xy).any()and np.isfinite(xy).all()and np.all(np.floor(xy)==[-int(tag[4:]),int(tag[1:3])-1])
  d=lib.single.dist(xy);m=np.unique(np.r_[d,np.linspace(0,d[-1],int(np.ceil(d[-1]/10))+1)])
  points=np.column_stack([np.interp(m,d,s)for s in xy.T])
  yield dict(tag=tag,key=k,sid=sid,km=float(d[-1]/1.e3),maxgap=float(max(np.diff(d))),sha=sha(path),n=len(xy),dense=len(points)),points,r,x,path
def check347():
 a=[v for v,*_ in items347()];print([(v['key'],round(v['km'],2),round(v['maxgap']))for v in a],flush=True)
 assert len(a)==6
 return [dict(tag=v)for v in sorted(set(NAMES347.values())-{'n40w120'})]
def query347():
 jobs=check347();print('eligible',len(jobs),flush=True)
 client,bot=web310()
 dest=H/'美国补采目录347.jsonl'
 assert dest.resolve().parent==H and not dest.exists()
 for item in jobs:
  tag=item['tag'];prefix='StagedProducts/Elevation/13/TIFF/current/'+tag+'/'
  uri=PUB310+'?'+urlencode({'list-type':'2','prefix':prefix,'max-keys':'12'})
  if not bot.can_fetch('*',uri):break
  time.sleep(max(5,bot.crawl_delay('*')or 0))
  rec=dict(item,source=uri);status=0
  try:
   with client.get(uri,allow_redirects=False,timeout=(15,65),stream=True)as r:
    status=r.status_code
    if status==200:
     body=r.raw.read(130001,decode_content=True);assert len(body)<130001
     doc=etree.fromstring(body,parser=etree.XMLParser(resolve_entities=False,no_network=True))
     files={x.findtext('{*}Key'):int(x.findtext('{*}Size'))for x in doc.findall('{*}Contents')}
     assert all(k.startswith(prefix)for k in files)
     rec.update(hash=hashlib.sha256(body).hexdigest(),objects=files)
  except Exception as exc:rec.update(error=type(exc).__name__)
  rec['status']=status
  with dest.open('a',encoding='utf8')as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
  print(tag,status,len(rec.get('objects',{})),rec.get('error',''),flush=True)
  if status in (401,403,429)or 'error'in rec:break
if __name__=='__main__':
 if '--get'in sys.argv:query347()
 else:check347()
~~~~~

## 早期/采集接续-353/us348.py

同文位置 后期/us348.py

原文 SHA-256 2b155d9eb499ce4f534a317c59e02621436fd2bee2c8ab1ad37e1f831b4d0e12

~~~~~python
from us347 import *
ROOT348=path345(347)
def catalog348():
 f=H/'美国补采目录347.jsonl';assert sha(f)=='59b087b9e88e7f5a1d98ca4ed0925fdab52d720c43604dfa1556fd474b79119d'
 doc=list(map(json.loads,f.read_bytes().splitlines()))
 assert [v['tag']for v in doc]==['n39w079','n39w107','n43w077']
 for v in doc:
  k=v['tag'];v['prefix']=f'StagedProducts/Elevation/13/TIFF/current/{k}/USGS_13_{k}'
  assert v['status']==200 and all(v['prefix']+ext in v['objects']for ext in ('.xml','.tif'))
 return doc
def loc348(name):
 f=ROOT348/name;assert f.resolve()==f and f.parent==ROOT348
 return f
def get348(c,bot,url,dest,lo,hi,size,ref=''):
 for attempt in range(3):
  try:return take311(c,bot,url,dest,lo,hi,size,ref)
  except (requests.exceptions.ConnectionError,requests.exceptions.Timeout)as exc:
   print(dest.name,type(exc).__name__,attempt+1,flush=True)
   if attempt==2:raise
   c.close();c=requests.Session();c.auth=lambda r:r;time.sleep(6*(attempt+1))
def collect348():
 doc=catalog348();c,bot=web310();ROOT348.mkdir(exist_ok=True)
 log=H/'美国补采依据348.jsonl'
 prior={v['name']:v for v in map(json.loads,log.read_bytes().splitlines())}if log.exists()else {}
 for d in doc:
  for ext in ['.xml','.tif']:
   key=d['prefix']+ext;url=PUB310+key;n=d['objects'][key];xml=ext=='.xml'
   dst=loc348(Path(key).name if xml else d['tag']+'_0_32767.bin')
   if dst.name in prior:
    assert sha(dst)==prior[dst.name]['sha']and prior[dst.name]['url']==url
    continue
   row=get348(c,bot,url,dst,0,n-1 if xml else 32767,None if xml else n)
   with log.open('a',encoding='utf8')as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
   print(dst.name,row['date'],flush=True)
 print(sha(log))
if __name__=='__main__':collect348()
~~~~~

## 早期/采集接续-353/us349.py

同文位置 后期/us349.py

原文 SHA-256 cd16b60ac6b7d9247d8cd44dfb1b6eabf6796e38b1008f174e64fa26b0e0e70a

~~~~~python
"""Check all original horizontal positions and a ten metre coverage grid, with no height inference."""
from us348 import *
def product349(lock):
 f=H/'美国补采依据348.jsonl';assert sha(f)==lock
 fs=list(map(json.loads,f.read_bytes().splitlines()))
 assert len(fs)==6
 table={r['name']:r for r in fs}
 for r in fs:assert sha(loc348(r['name']))==r['sha']
 p=H/'美国分块312.json';assert sha(p)=='7049600ccb8e556c501fefa77dafe50a200230bb63800ef50fdc0d02c2ecff0d'
 old=load(p)['grids']['n40w120']
 for r in [old['xml'],old['header']]:
  assert sha(loc311(r['name']))==r['sha'];table[r['name']]=r
 manifest=H/'美国原生判据147.json';assert sha(manifest)=='17a3d8e390bcf0658f4b0014f3218c80a1f4017e09c15d35dee699bb79acdfdf'
 f=H/'美国原生分块313.jsonl';assert sha(f)==load(manifest)['receipts'][f.name]
 stored={r['name']:r for r in map(json.loads,f.read_bytes().splitlines())if r['tag']=='n40w120'}
 assert len(stored)==3 and all(sha(loc311(k))==r['sha']for k,r in stored.items())
 dct={};want={};tracks=[];catalog={r['tag']:r for r in catalog348()}
 for item,pts,*_ in items347():
  tag=item['tag']
  if tag not in dct:
   loc=loc311 if tag=='n40w120'else loc348
   md=table['USGS_13_'+tag+'.xml'];head=table[tag+'_0_32767.bin']
   a=etree.parse(str(loc(md['name'])),parser=etree.XMLParser(no_network=True,resolve_entities=False))
   def field(k):return a.findtext('.//'+k)
   assert field('origin')=='U.S. Geological Survey'and field('title').startswith('USGS 1/3 Arc Second '+tag+' ')and '3D Elevation Program'in field('abstract')
   assert field('altdatum')=='North American Vertical Datum of 1988'and field('altunits')=='meters'
   assert field('horizdn')=='North American Datum of 1983'and field('accconst').startswith('None.')and 'no guarantee'in field('useconst')
   if tag in catalog:
    assert md['url']==PUB310+catalog[tag]['prefix']+'.xml' and head['url']==PUB310+catalog[tag]['prefix']+'.tif'
   dct[tag]=dict(title=field('title'),date=field('pubdate'),md=md,head=head)
  rec=dct[tag];head=rec['head'];t=tags312((loc311 if tag=='n40w120'else loc348)(head['name']).read_bytes())
  xy,op,acc=coords312(pts,tag,t)
  i,j=xy.astype(int).T
  ids=np.unique(np.concatenate([((i+a)//512)+22*((j+b)//512)for a in (0,1)for b in (0,1)])).tolist()
  for idx in ids:
   lo=t[324][idx]-4;hi=lo+t[325][idx]+7
   assert 32767<lo<hi<head['total']and hi-lo<2500000
   name=f'{tag}_{lo}_{hi}.bin'
   if name in stored:
    v=stored[name]
    assert v['lo']==lo and v['hi']==hi and v['idx']==idx and v['etag']==head['etag']and v['url']==head['url']
   want[name]=dict(tag=tag,idx=idx,lo=lo,hi=hi,name=name,old=name in stored)
  tracks.append(dict(**item,blocks=ids,operation=op,accuracy=acc))
  print(tag,len(ids),rec['title'],acc,flush=True)
 out=dict(lock=lock,source=sha(manifest),grids=dct,routes=tracks,blocks=list(want.values()),code={k:sha(H/k)for k in ['us347.py','us348.py','us349.py','usa312.py','usa311.py']})
 return out
def take349(lock):
 fn='美国补采格网349.json';assert sha(H/fn)==lock
 doc=load(H/fn)
 for k,v in doc['code'].items():assert sha(H/k)==v
 f=H/'美国补采分块349.jsonl'
 done={r['name']:r for r in map(json.loads,f.read_bytes().splitlines())}if f.exists()else {}
 c,bot=web310()
 for b in doc['blocks']:
  if b['old']:continue
  tag=b['tag'];h=doc['grids'][tag]['head'];dst=loc348(b['name'])
  if b['name'] in done:
   assert sha(dst)==done[b['name']]['sha'];continue
  r=get348(c,bot,h['url'],dst,b['lo'],b['hi'],h['total'],h['etag'])
  tile312(dst.read_bytes());r.update(tag=tag,idx=b['idx'])
  with f.open('a',encoding='utf8')as stream:stream.write(json.dumps(r,ensure_ascii=False)+'\n')
  print(tag,r['idx'],flush=True)
 print(sha(f))
if __name__=='__main__':
 if sys.argv[1]=='plan':
  r=product349(sys.argv[2]);fn='美国补采格网349.json'
  if not (H/fn).exists():write(fn,r)
  assert load(H/fn)==r
  print(len(r['blocks']),sum(u['old']for u in r['blocks']),sum(u['hi']-u['lo']+1 for u in r['blocks']if not u['old']),sha(H/fn))
 elif sys.argv[1]=='get':take349(sys.argv[2])
~~~~~

## 早期/采集接续-353/us350.py

同文位置 后期/us350.py

原文 SHA-256 9b88f7a1857b5818819f9a14d7ac148da969925e87ee00655684cd42d848253d

~~~~~python
"""Prepare updates to existing public route versions without rebuilding or copying originals."""
from us349 import *
PLAN='f13902c12d69b7391f7a9ea969133c75f6b74ca5689731fa1786f956c20cce36'
BLOCKS='2ae598c3cec081c87faf471cbd7008d2b318d7bda9dd6ffeb973623faf921130'
def prepare350(confirm):
 folder=ROOT348.parent;assert folder.resolve()==folder and folder.name=='采集任务'
 f=H/'美国补采格网349.json';assert sha(f)==PLAN
 plan=load(f)
 for k,h in plan['code'].items():assert sha(H/k)==h
 f=H/'美国补采分块349.jsonl';assert sha(f)==BLOCKS
 rows=list(map(json.loads,f.read_bytes().splitlines()));assert len(rows)==58
 f=H/'美国原生分块313.jsonl';assert sha(f)==load(H/'美国原生判据147.json')['receipts'][f.name]
 rows.extend(r for r in map(json.loads,f.read_bytes().splitlines())if r['tag']=='n40w120')
 assert len(rows)==61
 blobs={(r['tag'],r['idx']):r for r in rows}
 assert len(blobs)==61
 def locate(r):
  old={b['name']for b in plan['blocks']if b['old']}|{plan['grids']['n40w120'][k]['name']for k in ['md','head']}
  path=loc311(r['name']) if r['name'] in old else loc348(r['name'])
  assert sha(path)==r['sha']
  return path
 for b in plan['blocks']:
  r=blobs[b['tag'],b['idx']];h=plan['grids'][b['tag']]['head']
  assert all(r[k]==b[k]for k in ['lo','hi','name'])and r['url']==h['url'] and r['etag']==h['etag']and h['total']==r['total']
 records=[];items=[];used=set()
 for (item,pts,route,src,official),r in zip(items347(),plan['routes'],strict=True):
  assert all(r[k]==v for k,v in item.items())
  tag=r['tag'];g=plan['grids'][tag];md,head=g['md'],g['head']
  t=tags312(locate(head).read_bytes())
  xy,op,acc=coords312(pts,tag,t);assert acc==r['accuracy'] and op==r['operation']
  x,y=xy.astype(int).T;valid=np.zeros((len(x),4),bool)
  pieces=[md,head]
  for idx in r['blocks']:
   b=blobs[tag,idx];pieces.append(b);w=tile312(locate(b).read_bytes())
   for c,(i,j)in enumerate([(0,0),(1,0),(0,1),(1,1)]):
    mask=((x+i)//512+22*((y+j)//512))==idx
    if not mask.any():continue
    z=w[(y[mask]+j)%512,(x[mask]+i)%512]
    valid[mask,c]=np.isfinite(z)&(z>-400)&(z<5000)
  assert valid.all()
  raw=folder/'terrain-20261226-59'/official.name
  present=raw.exists()
  records.append(dict(key=r['key'],version=r['sid'],km=r['km'],tag=tag,maxgap=r['maxgap'],original=r['n'],stations=len(x),neighbours=int(valid.sum()),resources=len(pieces),submission=present))
  if not present:continue
  assert raw.resolve()==raw and raw.is_relative_to(folder)and sha(raw)==r['sha']and sha(official)==r['sha']
  links=[]
  for row in pieces:
   p=locate(row);used.add(p.name)
   t='官方 FGDC 元数据。' if row is md else ('TIFF 头，字节 0 至 32767。'if row is head else f"原压缩块 {row['idx']}，字节 {row['lo']} 至 {row['hi']}。")
   info=g['title']+'。'+t+f"原水平轨迹点与十米以内等距覆盖站合计 {len(x)} 个，NAD83、NAVD88，高程单位米。坐标操作名义精度 {acc} 米，四邻有效。仅证明覆盖，不代表赛时通行面。"
   links.append(dict(文件=p.relative_to(folder).as_posix(),SHA256=row['sha'],来源=row['url'],发布机构='USGS',产品='3DEP-13-COG',地区='美国',批次=g['date']+'-'+tag,关联依据=info))
  fields=['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']
  q={k:route[k]for k in fields}
  q.update(已核对=True,来源编号=r['key'],文件=raw.relative_to(folder).as_posix(),来源页=src['来源页'],下载地址=src['下载地址'],独立测绘=links)
  if not q['来源页']:
   early=raw.parent/'job.json';assert early.resolve()==early and sha(early)=='94cda2fae241fa87104d8439b98c44f61e9338b92a8366b549859c2114e5711e'
   prior,=[a for a in load(early)['items']if a['来源编号']==r['key']]
   assert prior['下载地址']==q['下载地址']and prior['SHA256']==q['SHA256']and prior['已核对']and prior['来源页']=='https://www.highlonesome100.com/course'
   q['来源页']=prior['来源页']
  assert q['来源页'].startswith('https://') and q['下载地址'].startswith('https://') and q['运动依据'] and q['年份依据']
  items.append(q)
 assert len(records)==6 and len(items)==3
 body=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(body).hexdigest()
 print('total',sum(r['stations']for r in records),'references',len(used),'prepared',len(items),digest,flush=True)
 if confirm:
  assert confirm==digest
  job=folder/'terrain-20261227-usgs350.json';assert job.resolve()==job
  if not job.exists():
   with job.open('xb')as g:g.write(body)
  assert sha(job)==digest
  save('美国覆盖350.csv',records)
  fn='美国关联350.json';write(fn,dict(job=digest,source=PLAN,blocks=BLOCKS,script=sha(H/'us350.py'),files={'美国覆盖350.csv':sha(H/'美国覆盖350.csv')}))
  print(sha(H/fn))
if __name__=='__main__':prepare350(sys.argv[1]if len(sys.argv)>1 else None)
~~~~~

## 早期/采集接续-353/west352.py

同文位置 后期/west352.py

原文 SHA-256 47d245fe5043b5f08def43a3ad817c8b6a17997c586e90151591b2c90d319723

~~~~~python
from west147 import *
from us347 import items347
from legacy223 import old223,geom140
RECEIPT='1c5948d597b4b0d6ec72d29091a15094f8070c4682bb8fb106e422ca73ac92b5'
MODEL='3ade09278b8a2436e4e997a276301ea050c2806ca5f79ea9a0a4c3e010fef26e'
def selected():
 f=H/'美国补充回查350_132.json';assert sha(f)==RECEIPT
 doc=load(f);_,rows,pool,links=state150(132)
 want={r['sid']:r for r in doc['rows']}
 already={r['sid']for r in read(H/'美国复核空间147.csv')}
 assert set(want)&already=={'6d046b3ae3c099f1ee05-01'}
 for item,_,row,x,path in items347():
  sid=item['sid']
  if sid not in want or sid in already:continue
  assert item['sha']==want[sid]['raw']==sha(path)and item['maxgap']<500
  xy,=lib.single.segments(path);pts,km=lib.points(path)
  assert abs(km-item['km'])<1.e-6 and not exclusion68(pts).any()
  assets={}
  for t in links[sid]:
   k=t['资源路径'];v=pool[k]
   if v['类别']in ['NASA','JAXA']:
    assert t['路线摘要']==item['sha']and t['资源摘要']==v['SHA256']==sha(S.locate(k))
    assets[k]=v
  assert {v['类别']for v in assets.values()}=={'NASA','JAXA'}
  yield dict(**item,event=row['赛事或发布机构'],course=row['组别或线路'],year=row['年份']),pts,axes(xy,km),assets
def checkspace(items):
 spec=load(H/'空间冻结140.json');assert sha(H/'空间冻结140.json')==SPACE140
 rows,pts=geom140();old=old223()
 split=spec['splits'][11];assert split['area']=='美国'and all(rows[i]['source']!='美国'for i in split['train'])
 train=[pts[i]for i in split['train']]
 def build(geo):
  x=cart(np.vstack(geo))
  return cKDTree(x),set(code68(x)),set().union(*(lib.cells16(p)for p in geo))
 out=[dict(**info,wgs2=a[1][-1]/1000)for info,p,a,v in items]
 for label,q in [('train141',train),('train140',list(old.values())),('dev',pts)]:
  tree,cells,ll=build(q)
  for o,(info,points,axis,assets)in zip(out,items):
   a=cart(points);gap=tree.query(a)[0].min()
   m=(gap<=5100 or not cells.isdisjoint(code68(a))or not ll.isdisjoint(lib.cells16(points)))
   o[label+'_distance']=gap;o[label+'_linked']=int(m)
   if label=='train141':assert not m
  del tree,cells,ll
 for q in out:print(q['tag'],round(q['km'],2),*[q[k+'_linked'] for k in ['train141','train140','dev']],flush=True)
 return out
def main():
 locked141(MODEL)
 items=list(selected());assert len(items)==2
 spatial=checkspace(items)
 plan=dict(model=MODEL,receipt=RECEIPT,fold=11,design=sha(H/'设计352.md'),code={k:sha(H/k)for k in ['west352.py','us347.py','west147.py','legacy223.py','engine63.py','geo58.py','space140.py','forward92.py']},space=SPACE140,repeat='6d046b3ae3c099f1ee05-01')
 f=H/'美国两线352.json'
 if not f.exists():write(f.name,plan)
 assert load(f)==plan
 def solve(p,h,km):
  b=lib.rc.prior(p,h,km,lib.weights)[0]
  return dict(base=b,**solve92(p,h[:9],b,km,{f'141Cs{s}':state141(name141('C',s,11))for s in S141}))
 logs=[];profiles={};refs={};files={}
 for lab in ('JAXA','NASA'):
  for q,pts,axis,assets in items:
   p=pts[::2];km=q['km'];rd=lib.Reader(assets,lab)
   h,gap=lib.field(p,rd);assert not gap and rd.used and not rd.gaps and all(assets[k]['类别']==lab for k in rd.used)
   refs.update({k:assets[k]['SHA256']for k in rd.used})
   curve=solve(p,h,km);back=solve(p[::-1],h[:,::-1],km)
   for k,y in curve.items():
    rev=back[k][::-1];diff=max(float(max(abs(y-rev))),float(max(abs(totals66(y,km*1e3)-totals66(rev,km*1e3)))))
    assert diff<1.e-5 and E.tv(y)<=E.tv(h[0])+1.e-6 and abs(y[[0,-1]]-h[0,[0,-1]]).max()<1.e-6
    up,down=direction(y);a,b,c,d=measures(axis,y)
    profiles[lab+'_'+q['sid']+'_'+k]=y
    logs.append(dict(lab=lab,sid=q['sid'],method=k,up=up,down=down,km2=a,wgs2=b,km3=c,wgs3=d,reverse=diff))
 assert len(logs)==len(profiles)==16
 for fn,tab in [('美国空间352.csv',spatial),('美国预测352.csv',logs)]:
  if not (H/fn).exists():save(fn,tab)
  else:assert read(H/fn)==[{k:str(v)for k,v in r.items()}for r in tab]
  files[fn]=sha(H/fn)
 fn='美国预测352.npz'
 if not (H/fn).exists():np.savez(H/fn,**profiles)
 else:
  with np.load(H/fn,allow_pickle=False)as f0:assert all(np.array_equal(f0[k],v)for k,v in profiles.items())
 files[fn]=sha(H/fn)
 k='美国两源352.json';write(k,dict(plan=sha(f),files=files,refs=refs))
 print(sha(H/k))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-354/checkpoint354.py

同文位置 后期/checkpoint354.py

原文 SHA-256 cb420520399fdfff4e450f342041ccbcbc7a860d2c4b0071739eb142ce2289f9

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-353'
dest=d/'采集接续-354'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单353.json'
 assert h(prior)=='ecbf1adb7ac578c6430821a882e4e4d518f7018a934c60cc13895c0de35616de'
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
 for k in """采集接续354.md checkpoint354.py hkreceipt150.py grade94.py hkincrement150.py 香港交接153_4.json 香港逐点核对153_4.csv 香港回查133.csv""".split():add(k)
 add('香港回查133.json','0389cdf295313e9fb4c626389b29821dec942923a5abc9796636578347d468cc')
 add('香港监督94_133.json','ac1fd2572424d52b214b1f5fc3508a5ce05677f03d25dd258bdd162cd2a5602e')
 q=read(p/'香港监督94_133.json')
 assert q['source']==h(p/'香港回查133.json')and q['script']==h(p/'grade94.py')
 for key,val in q['files'].items():add(key,val)
 import csv
 rows=list(csv.DictReader((p/'香港监督94_133准入.csv').open(encoding='utf-8-sig')))
 assert len(rows)==8 and sum(r['status']=='eligible'for r in rows)==5
 assert len({r['group']for r in rows if r['status']=='eligible'})==1
 assert sum(int(r['gaps'])for r in rows)==3
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续354.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=133,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单354.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单354.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-355/checkpoint355.py

同文位置 后期/checkpoint355.py

原文 SHA-256 f6624ce2e71d04e0650356f2997dd59ed39a62ab4890f44e9cf8d5a5de434413

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-354'
dest=d/'采集接续-355'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单354.json'
 assert h(prior)=='3b695a8ee6299400eae578ffeb061d320876d856585bcb3607369b5ede38c714'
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
 for k in """采集接续355.md checkpoint355.py hkreceipt150.py grade94.py hkincrement150.py""".split():add(k)
 import csv
 allrows=[]
 for batch,seq,n,x,y in [(134,'154_0',4,'eaf5751ab4ca684a37698cd29661baef16f956081fd4ce2c2ba6855830a670cf','c3fa2053b75ff66fbedcf6ee6801ab7b98f35575e1f4507363c66190dbe2a7ab'),(135,'154_1',1,'5002a386e67b26129545397dd2efef0ad90b7ddb28ffd6207828096c3156e2e4','70cbefcb08f332bf02611357097f56a74f4169bb32d34223a2aac4f86abc983e')]:
  for k in [f'香港交接{seq}.json',f'香港逐点核对{seq}.csv',f'香港回查{batch}.csv']:add(k)
  add(f'香港回查{batch}.json',x)
  add(f'香港监督94_{batch}.json',y)
  q=read(p/f'香港监督94_{batch}.json')
  assert q['source']==x and q['script']==h(p/'grade94.py')
  for key,val in q['files'].items():add(key,val)
  rows=list(csv.DictReader((p/f'香港监督94_{batch}准入.csv').open(encoding='utf-8-sig')))
  assert len(rows)==n and all(r['status']=='eligible'and r['level']=='常规' and int(r['gaps'])==0 and int(r['legacyfamily'])==1 for r in rows)
  assert len(list(csv.DictReader((p/f'香港监督94_{batch}评分.csv').open(encoding='utf-8-sig'))))==84*n
  allrows.extend(rows)
 assert len({r['group']for r in allrows})==1 and sum(int(r['points'])for r in allrows)==6755
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续355.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=135,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单355.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单355.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-356/audit362.py

同文位置 后期/audit362.py

原文 SHA-256 49be3308e668f34de81b493ef76c5ccfb489255345411166ae562b348081c803

~~~~~python
"""Offline arithmetic and checksum audit. Source for independent surface is ©swisstopo."""
from pathlib import Path
import numpy as np
import hashlib,sys,csv,json
P=Path(__file__).resolve().parent
D=P.parent if P.name.startswith('采集接续-')else Path('<local-path>')
def check(k,h):
 for f in [P/k]+[D/('1.5.0研究-'+str(n))/k for n in (60,67,68)]:
  if f.exists():
   assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,k
   return f
 raise ValueError(k)
def doc(k,h):
 r=json.loads(check(k,h).read_bytes())
 for j,v in r.get('files',{}).items():check(j,v)
 return r
def read(k):return list(csv.DictReader((P/k).open(encoding='utf-8-sig')))
def main(lock):
 a=doc('瑞士判据362.json',lock);check('grade362.py',a['script'])
 b=doc('瑞士双源361.json',a['lock']);assert b['peak']<1.e-5
 c=doc('瑞士登记361.json',b['plan']);r=doc('瑞士回查360.json',c['source'])
 for k,h in c['code'].items():check(k,h)
 for model,m in [('T',224),('L',253),('U',257)]:check(f'权重冻结{m}.json',c[model])
 assert not r['groups']and not any(q['linked']for q in r['stats'].values())and a['n']==1 and r['stage']==136
 peak=0.;ground={}
 with np.load(P/'瑞士参考362.npz',allow_pickle=False)as h:
  def calc(curve):
   g=np.diff(curve)
   up=(abs(g).sum()+g.sum())/2;down=up-g.sum()
   axis=np.interp(np.linspace(0,h['geometry'][-1],len(curve)),h['geometry'],h['wgs'])
   return np.array([up,down,axis[-1]/1000,np.sqrt(g*g+np.diff(axis)**2).sum()/1000])
  for row in read('瑞士敏感362.csv'):
   label=row['location'];s=int(row['scale']);z=h[label];radius=s//20
   wt=radius+1-abs(np.arange(-radius,radius+1))
   y=np.convolve(np.pad(z,radius,mode='reflect',reflect_type='odd'),wt/wt.sum(),mode='valid')
   y[[0,-1]]=z[[0,-1]];metrics=calc(y)
   peak=max(peak,max(abs(metrics-[float(row[k])for k in ['up','down','km2','km3']])))
   ground[label,s]=metrics
   if label=='center'and s==80:ref=y
  assert len(ground)==7
  with np.load(P/'瑞士剖面361.npz',allow_pickle=False)as net:
   scores={};truth=calc(ref)
   for row in read('瑞士逐卷362.csv'):
    key='_'.join(row[k]for k in ['lab','name','fold','seed']if row[k])
    y=net[key];v=calc(y);d=y-ref[::2]
    v1=max(abs(v[:2]-truth[:2]))/np.mean(truth[:2])*100
    v2=np.mean(abs(d-d.mean()))
    scores[key]=(v1,v2)
    peak=max(peak,max(abs(v-[float(row[k])for k in ['up','down','km2','km3']])),abs(float(row['pct'])-v1),abs(float(row['profile'])-v2))
   assert len(scores)==202 and set(scores)==set(net.files)
   for row in read('瑞士分组362.csv'):
    lab,model=row['lab'],row['name'];names=[k for k in scores if k.split('_')[:2]==[lab,model]]
    assert int(row['n'])==len(names)
    peak=max(peak,abs(np.median([scores[k][0]for k in names])-float(row['pct_med'])))
    if model in 'UL':assert int(row['better_T'])==sum(all(x<y for x,y in zip(scores[k],scores[k.replace('_'+model+'_','_T_')]))for k in names)
 assert peak<1.e-6;print('checked 202 7',peak)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-356/ch356.py

同文位置 后期/ch356.py

原文 SHA-256 fb4b3cc765b7cd4f77fb3ec25b753b981be27d153472ad1bcdffd8f033d4f268

~~~~~python
"""Inspect only publicly listed Swiss race GPX versions lacking surveyed ground. Use native LV95 product grid IDs."""
from usa312 import *
from east345 import path345
from urllib.parse import urlsplit
import datetime
D356=path345(356)
INFO='https://www.swisstopo.admin.ch/en/terms-of-use-free-geodata-and-geoservices'
API='https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d'
def routes356():
 g=defaultdict(set);catalog={v['路径']:v for v in index87('资源',135)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in catalog.values()if v.get('产品')=='swissALTI3D' and v['路径'].endswith('_2_2056_5728.tif')}
 assert len(stock)>0
 for v in index87('路线资源',135):g[v['版本ID']].add(catalog[v['资源路径']]['类别'])
 src={r['版本ID']:r for r in index87('路线来源',135)}
 proj=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 for v in index87('路线分类',135):
  sid=v['版本ID'];key=src[sid]['来源编号'];a=g[sid]
  if v['国家或地区']!='瑞士'or v['来源类型']!='赛事原版'or'独立测绘'in a or not {'JAXA','NASA'}<=a:continue
  f=S.locate(v['目标路径'])
  if f.suffix.lower()!='.gpx':continue
  assert f.resolve()==f and sha(f)==v['SHA256']==src[sid]['路线摘要']
  try:
   seg=lib.single.segments(f)
   if len(seg)!=1:continue
   x=seg[0];dm=lib.single.dist(x)
   if dm[-1]>22000 or dm[-1]<2000 or np.max(np.diff(dm))>500 or exclusion68(x).any():continue
   pts,km=lib.points(f)
  except (ValueError,AssertionError):continue
  if exclusion68(pts).any():continue
  e,n=proj.transform(*pts.T,errcheck=True)
  if not (np.min(e)>2480000 and np.max(e)<2850000 and np.min(n)>1070000 and np.max(n)<1305000):continue
  tiles=sorted({f'{a}-{b}'for de in (-10.,10.)for dn in (-10.,10.)for a,b in zip(np.floor((e+de)/1000).astype(int),np.floor((n+dn)/1000).astype(int))})
  yield dict(sid=sid,key=key,sha=sha(f),km=km,tiles=tiles,missing=sorted(set(tiles)-set(stock)),jump=float(max(np.diff(dm))),stage=135),pts,v,src[sid],f
def get356(c,uri,limit,bot=None,kind=''):
 hh=urlsplit(uri);assert hh.scheme=='https' and hh.netloc in ('www.swisstopo.admin.ch','data.geo.admin.ch')
 if bot:
  assert bot.can_fetch('*',uri);time.sleep(max(4,bot.crawl_delay('*')or 0))
 with c.get(uri,timeout=(15,55),stream=True,allow_redirects=False)as r:
  data=r.raw.read(limit+1,decode_content=True)
  assert len(data)<=limit
  print(hh.path[-35:],r.status_code,len(data),flush=True)
  return r.status_code,data
def web356(uri):
 c=requests.Session();c.auth=lambda r:r
 url='https://'+urlsplit(uri).netloc+'/robots.txt'
 code,body=get356(c,url,500000);assert code in(200,404)
 bot=RobotFileParser(url);bot.parse(body.decode('utf-8-sig').splitlines()if code==200 else [])
 return c,bot
def inventory():
 rows=[a for a,*_ in routes356()]
 print([(v['key'],round(v['km'],2),len(v['tiles']),len(v['missing']))for v in rows],flush=True)
 assert rows
 f='瑞士盘点356.json';doc=dict(source=ROOT87,code=sha(H/'ch356.py'),items=rows)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc
 if '--online'in sys.argv:
  D356.mkdir(exist_ok=True)
  for k,uri in [('terms.html',INFO),('collection.json',API)]:
   path=D356/k
   if path.exists():continue
   try:
    c,bot=web356(uri);code,data=get356(c,uri,2000000,bot)
    if code!=200:continue
    if k.endswith('.json'):assert json.loads(data)['id']=='ch.swisstopo.swissalti3d'
    assert path.resolve().parent==D356
    with path.open('xb')as out:out.write(data)
    print(k,sha(path),flush=True)
   except (requests.RequestException,AssertionError,ValueError)as e:print(k,type(e).__name__,flush=True)
if __name__=='__main__':inventory()
~~~~~

## 早期/采集接续-356/ch357.py

同文位置 后期/ch357.py

原文 SHA-256 e0c171fdc419addb0c937b2ed451fd5801c8550e250dd7b7b54320846f092eed

~~~~~python
"""Inventory public LV95 cells by official STAC metadata. ©swisstopo."""
from ch356 import *
from urllib.parse import urlencode
def fixed356():
 f=H/'瑞士盘点356.json'
 assert sha(f)=='d60938dedb436ef2e56bb92d9dd677d163178a9c665d69b88c7803070c8ff995'
 q=load(f);assert sha(H/'ch356.py')==q['code']and sha(D356/'collection.json')=='9aa9dae8db311dce9aa8d64a4eba1611f5cd3b1fbceaa158617dca0e0182bc49'
 assert sha(D356/'terms.html')=='54d555b901e409aaf25c976fd50987f1e8aa909f50951e9c76f6b4597155f624'
 assert load(D356/'collection.json')['id']=='ch.swisstopo.swissalti3d'and all(r['stage']==135 for r in q['items'])
 r,=[x for x in q['items']if x['missing']]
 assert r['tiles']==r['missing']==[f'{x}-1151'for x in range(2789,2794)]
 return q,r
def query():
 q,r=fixed356()
 xyz=pyproj.Transformer.from_crs(2056,4326,always_xy=True,allow_ballpark=False)
 x,y=xyz.transform(np.arange(2789,2794)*1000+500,np.full(5,1151500.),errcheck=True)
 # Only a coarsened bounding box of the missing 1km product centres, no GPX coordinates.
 bbox=','.join(str(v)for v in [np.floor(min(x)*1000)/1000,np.floor(min(y)*1000)/1000,np.ceil(max(x)*1000)/1000,np.ceil(max(y)*1000)/1000])
 uri=API+'/items?'+urlencode(dict(bbox=bbox,limit=100),safe=',')
 dst=D356/'grid-357.json'
 if not dst.exists():
  c,bot=web356(uri);status,data=get356(c,uri,2500000,bot)
  assert status==200 and json.loads(data)['type']=='FeatureCollection'
  with dst.open('xb')as g:g.write(data)
 d=load(dst);assert not any(v['rel']=='next'for v in d['links'])
 tiles=defaultdict(list)
 for row in d['features']:
  assert row['collection']=='ch.swisstopo.swissalti3d'
  for k,item in row['assets'].items():
   if not k.endswith('_2_2056_5728.tif'):continue
   a,year,num,*_=k.split('_')
   if num not in r['missing']:continue
   assert a=='swissalti3d'and year.isdigit()and 2019<=int(year)<=2026 and row['id']==k[:-len('_2_2056_5728.tif')]
   href=item['href'];assert href=='https://data.geo.admin.ch/ch.swisstopo.swissalti3d/'+row['id']+'/'+k
   tiles[num].append(dict(year=int(year),name=k,url=href,meta=item))
 print(len(d['features']),{k:[v['year']for v in a]for k,a in tiles.items()},flush=True)
 assert set(tiles)==set(r['missing'])
 picked={k:max(a,key=lambda t:t['year'])for k,a in tiles.items()}
 f='瑞士产品357.json';doc=dict(source=uri,grid=sha(dst),prior=sha(H/'瑞士盘点356.json'),script=sha(H/'ch357.py'),items=picked)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':query()
~~~~~

## 早期/采集接续-356/ch358.py

同文位置 后期/ch358.py

原文 SHA-256 8e969bc96ea337b680db2c9a0d787b6478d3242d4ce95091cdecd85a4a6c7062

~~~~~python
"""Download five official swisstopo rasters and validate each before saving any original."""
from ch357 import *
PLAN358='7496e09d9a20aca666a5128a041428bd4a1ba714f158faa5066387ffc57a51bc'
def verify358(data,item,k):
 meta=item['meta'];a,b=map(int,k.split('-'))
 assert meta['proj:epsg']==2056 and meta['eo:gsd']==2. and item['year']==2023
 digest=hashlib.sha256(data).hexdigest()
 assert '1220'+digest==meta['checksum:multihash'].lower()
 with Image.open(BytesIO(data))as im:
  assert im.mode=='F' and im.size==(500,500)and im.tag_v2[33550][:2]==(2.,2.)and 2056 in im.tag_v2[34735]and im.tag_v2[33922][3:5]==(1000*a,1000*(b+1))
  z=np.asarray(im);assert np.any(np.isfinite(z)&(z>0)&(z<5000))
 return digest
def main():
 fixed356()
 assert sha(H/'瑞士产品357.json')==PLAN358
 q=load(H/'瑞士产品357.json');assert q['grid']==sha(D356/'grid-357.json')
 c,bot=web356(API);rows={}
 for k,item in sorted(q['items'].items()):
  dst=D356/item['name'];assert dst.resolve()==dst and dst.parent==D356
  if dst.exists():data=dst.read_bytes()
  else:
   status,data=get356(c,item['url'],4000000,bot);assert status==200
  digest=verify358(data,item,k)
  if not dst.exists():
   with dst.open('xb')as out:out.write(data)
  assert sha(dst)==digest
  rows[k]=dict(name=dst.name,sha=digest,bytes=len(data),url=item['url'])
 f='瑞士补采358.json';doc=dict(plan=PLAN358,script=sha(H/'ch358.py'),items=rows,attribution='©swisstopo',terms=INFO)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-356/ch359.py

同文位置 后期/ch359.py

原文 SHA-256 9341e7fe712546f216eda5f32cc77d93fe4270520b7b0cde14029469145bb613

~~~~~python
"""Verify pre-existing, publicly listed GPX survey coverage, prior to RouteKit submission."""
from ch358 import *
import re
RECEIPT='b77d196cbd459d3e502e929eecaf21b50acb8f5a282edc77e397373a59d02d7f'
def gather359(points):
 assert sha(H/'瑞士补采358.json')==RECEIPT
 prev=load(H/'瑞士补采358.json')
 assert prev['plan']==PLAN358 and prev['script']==sha(H/'ch358.py')
 tiles={}
 for key,item in prev['items'].items():
  x,y=map(int,key.split('-'));f=D356/item['name'];assert f.resolve()==f and sha(f)==item['sha']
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
def course():
 old,r=fixed356()
 a,p,route,x,f=next(row for row in routes356() if row[0]['key']==r['key'])
 assert r==a and route['版本ID']==r['sid']==x['版本ID']and route['赛事或发布机构']=='Bernina Ultraks'
 assert route['运动类型']=='越野跑'and route['年份']=='2027'and route['组别或线路']=='GoVertical'
 assert x['下载地址']=='https://bernina.ultraks.com/wp-content/uploads/2026/06/go-vertical.gpx'and x['来源页']==route['证据页']
 return p,route,x,f
def main():
 p,r,x,f=course();xy=lib.single.segments(f)[0]
 d=lib.single.dist(xy);t=np.linspace(0,d[-1],math.ceil(d[-1]/10)+1);dense=np.column_stack([np.interp(t,d,q)for q in xy.T])
 pts=np.vstack([xy,dense,p]);assert not exclusion68(pts).any()
 v,acc=gather359(pts)
 print(len(xy),len(dense),len(p),acc,flush=True)
 assert acc>0 and acc<=2
 if '--rules'in sys.argv:
  u=x['下载地址'];url='https://bernina.ultraks.com/robots.txt';c=requests.Session();c.auth=lambda r:r
  with c.get(url,stream=True,timeout=(12,45),allow_redirects=False)as res:
   data=res.raw.read(500001,decode_content=True)
   assert res.status_code in (200,404) and len(data)<=500000
   bot=RobotFileParser(url);bot.parse(data.decode('utf-8-sig').splitlines()if res.status_code==200 else [])
   assert bot.can_fetch('*',u)
   m=dict(source=url,code=res.status_code,digest=hashlib.sha256(data).hexdigest(),url=u,wait=bot.crawl_delay('*')or 0,timestamp=int(time.time()),ok=True)
   write('赛事许可359.json',m);print('allowed',sha(H/'赛事许可359.json'))
  return
 policy=load(H/'赛事许可359.json');assert policy['ok']and policy['url']==x['下载地址']and 86400>time.time()-policy['timestamp']>=policy['wait']
 fields=['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256','文件名']
 q={k:r[k]for k in fields}
 links=[]
 for k,v in load(H/'瑞士补采358.json')['items'].items():
  desc=f"©swisstopo，swissALTI3D 2 m，LV95 / LN02，2023 图幅 {k}。官方目录摘要校验通过。GPX 原线 {len(xy)} 点与 {len(dense)} 个十米内加密站四邻覆盖完整。投影操作名义精度 {acc} 米。独立地面资料，非赛时路面。"
  links.append(dict(文件=v['name'],来源=v['url'],SHA256=v['sha'],发布机构='swisstopo',产品='swissALTI3D',地区='瑞士',批次='2023-2m-2056',关联依据=desc))
 q.update(来源编号=x['来源编号'],来源页=x['来源页'],下载地址=x['下载地址'],已核对=True,独立测绘=links)
 body=(json.dumps(dict(items=[q]),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 digest=hashlib.sha256(body).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[digest]
  job=D356/'job.json';assert job.resolve()==job and not (D356.parent.parent/'写入.lock').exists()
  if not job.exists():
   with job.open('xb')as dst:dst.write(body)
  assert sha(job)==digest
 print(digest)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-356/ch360.py

同文位置 后期/ch360.py

原文 SHA-256 40fbd960e55ede9daeacf183fb58b7aa660c8da315bc56ae4fd1999a3a0bbf56

~~~~~python
"""Read committed staged references. No private tracks or reserve routes."""
from ch359 import *
from legacy223 import old223,geom140,SPACE140,code68
TASK='e615f4de32f35f73e788885e7c61cf573cffe359f8878ab67e58a9c343d04e1d'
def linked360():
 a,route,src,f=course()
 assert sha(D356/'job.json')==TASK and sha(H/'瑞士补采358.json')==RECEIPT
 doc=load(H/'瑞士补采358.json');assets={r['路径']:r for r in index87('资源',136)}
 v=[r for r in index87('路线资源',136)if r['版本ID']==route['版本ID']]
 refs={};dem={}
 for r in v:
  k=r['资源路径'];q=assets[k];b=S.locate(k)
  assert r['路线摘要']==route['SHA256']and b.resolve()==b and r['资源摘要']==q['SHA256']==sha(b)
  if q['类别']=='独立测绘':
   x,=[t for t,s in doc['items'].items()if s['sha']==q['SHA256']and s['url']==q['来源']]
   assert q['产品']=='swissALTI3D'and q['发布机构']=='swisstopo'
   refs[x]=q
  if q['类别']in ('JAXA','NASA'):dem[k]=q
 assert len(refs)==5 and {v['类别']for v in dem.values()}=={'JAXA','NASA'}
 return a,route,src,f,refs,dem
def main():
 a,route,src,f,refs,dem=linked360();q=load(H/'瑞士盘点356.json')['items'][-1]
 assert sha(H/'空间冻结140.json')==SPACE140
 rows,pts=geom140()
 test={'dev':pts,'old':list(old223().values())};report={}
 for label,allpts in test.items():
  cloud=cart(np.vstack(allpts));target=cart(a)
  distance=float(cKDTree(cloud).query(target)[0].min())
  xyz=bool(set(code68(target))&set(code68(cloud)));ll=bool(set(lib.cells16(a))&set.union(set(),*(set(lib.cells16(x))for x in allpts)))
  report[label]=dict(n=len(allpts),gap=distance,grid=ll,cell=xyz,linked=bool(distance<=5100 or ll or xyz))
  print(label,report[label],flush=True)
 tags=sorted({r['group']for r in rows if 'bernina'in r['key'].lower()or q['key']==r['key']})
 g=read(H/'原位保护224.csv')
 assert not any(x['key']==q['key'] for x in g)
 fields=['ch356.py','ch357.py','ch358.py','ch359.py','ch360.py','瑞士盘点356.json','瑞士产品357.json','瑞士补采358.json','赛事许可359.json']
 h=staged87(136)[-1]
 db={k:sha(next(h.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源']}
 x=dict(stage=136,root=ROOT87,files={k:sha(H/k)for k in fields},database=db,task=TASK,version=q,stats=report,groups=tags,survey=refs,dem=dem,source=src,space=SPACE140,protected=False,credit='©swisstopo')
 name='瑞士回查360.json'
 if not(H/name).exists():write(name,x)
 assert load(H/name)==x;print(sha(H/name))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-356/checkpoint356.py

同文位置 后期/checkpoint356.py

原文 SHA-256 4d3f1e1f8e7111d1d3abdce4ca1d3f20ab79f60aaca54cb80c11ca197eb28491

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-355'
dest=d/'采集接续-356'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单355.json'
 assert h(prior)=='d19cf32a90a59a2d78dd9accb47fb5184ca51e6e91349dbbb77c24d202ad985e'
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
 for k in """采集接续356.md checkpoint356.py 设计361.md forward361.py grade362.py audit362.py 瑞士登记361.json""".split():add(k)
 for key,pin in [('瑞士回查360.json','9a0a0a9561fb6344eecd47e2db92fe5e4c3c3d6c327feb38fe318325c100c105'),('瑞士双源361.json','27d09b2d3a1aa2fbaa37ca294514658be9a94b3c65b1ed00393656fcdd199247'),('瑞士判据362.json','ff63ebbfdb64e9b110e99398c1a54a2d797ea2c7a907ec3d7203c226f8506bb6')]:
  add(key,pin)
  for name,digest in read(p/key)['files'].items():add(name,digest)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续356.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=136,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单356.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单356.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-356/forward361.py

同文位置 后期/forward361.py

原文 SHA-256 6f708a17eb41625330311fb1767c385e0ec785d751fcf53893132418019cf02a

~~~~~python
from ch360 import *
from forward225 import prep225,predict224
from forward254 import prep254,predict253
from forward258 import prep258,predict257,start256,S141,fetch224,prior224
from west147 import axes,measures,score87
CH360='9a0a0a9561fb6344eecd47e2db92fe5e4c3c3d6c327feb38fe318325c100c105'
PREVIOUS='f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2'
LOW='719810796d1de62453ad3307e4c895cfb4d788a2afc1a40119084c58178b4770'
def basis361():
 assert sha(H/'瑞士回查360.json')==CH360
 doc=load(H/'瑞士回查360.json');assert not doc['groups']and all(not c['linked'] for c in doc['stats'].values())
 for k,h in doc['files'].items():assert sha(H/k)==h
 a,r,x,f,survey,dem=linked360()
 assert dem==doc['dem']and survey==doc['survey']
 p=a[::2];assert 2*len(p)==len(a)+1 and not exclusion68(a).any()
 xy=lib.single.segments(f)[0];km=doc['version']['km']
 return a,p,km,axes(xy,km),dem
def main(lock):
 _,p,km,axis,dem=basis361()
 M,_=prep225(PREVIOUS);L,_=prep254(LOW);U,_=prep258(lock)
 uv=load(H/'定位校准256.json')['uv']
 codes=['设计361.md','forward361.py','forward258.py','forward254.py','forward225.py','grad256.py','bands253.py','plain224.py']
 plan=dict(version='1.0.0',code={k:sha(H/k)for k in codes},source=CH360,T=PREVIOUS,L=LOW,U=lock)
 key='瑞士登记361.json'
 if not(H/key).exists():write(key,plan)
 assert load(H/key)==plan
 shots={};amount={};rev=0.
 for lab in ('JAXA','NASA'):
  assets={k:v for k,v in dem.items()if v['类别']==lab}
  rd=lib.Reader(assets,lab);h=fetch224(p,rd)
  assert h is not None and not rd.gaps and set(rd.used)==set(assets)
  def calculate(x,y):
   z={'S':prior224(y[0],'T')}
   for j in range(10):
    z[f'P_{j}']=start256(y,uv[j])
    for s in S141:
     z[f'T_{j}_{s}']=predict224(x,y,km,M[j]['T',s],'T')
     z[f'L_{j}_{s}']=predict253(x,y,km,L[j]['L',s])
     z[f'U_{j}_{s}']=predict257(x,y,km,U[j]['U',s],uv[j])
   return z
  a,b=calculate(p,h),calculate(p[::-1],h[:,::-1]);assert len(a)==101
  for name,item in a.items():
   rev=max(rev,float(np.max(abs(item-b[name][::-1]))))
   assert np.array_equal(item[[0,-1]],h[0,[0,-1]])and abs(np.diff(item)).sum()<=abs(np.diff(h[0])).sum()+1.e-6
   shots[lab+'_'+name]=item
  amount[lab]=len(a)
 assert rev<1.e-5
 f='瑞士剖面361.npz'
 if not(H/f).exists():np.savez_compressed(H/f,**shots)
 with np.load(H/f,allow_pickle=False)as saved:assert all(np.array_equal(saved[k],v)for k,v in shots.items())
 k='瑞士双源361.json';z=dict(files={f:sha(H/f)},plan=sha(H/key),amount=amount,peak=rev)
 if not(H/k).exists():write(k,z)
 assert load(H/k)==z;print(amount,rev,sha(H/k))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-356/grade362.py

同文位置 后期/grade362.py

原文 SHA-256 ed15da714aff53bd7b74ae8885299446833d14dbfa6a19bb31f8882f1cf71a15

~~~~~python
from forward361 import *
from geo58 import G
from common87 import direction
def survey(points,items,dx,dy):
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 x,y=tr.transform(*points.T,errcheck=True)
 px=(x+dx)/2-.5;py=(y+dy)/2-.5;ix=np.floor(px).astype(int);iy=np.floor(py).astype(int)
 out=np.zeros(len(points))
 for u in (ix,ix+1):
  for v in (iy,iy+1):
   z=np.full(len(u),np.nan)
   for (a,b),q in items.items():
    sel=(u//500==a)&(v//500==b)
    z[sel]=q[499-v[sel]%500,u[sel]%500]
   assert np.all(np.isfinite(z)&(z>0)&(z<5000))
   out+=z*(1-abs(px-u))*(1-abs(py-v))
 return out
def main(lock):
 assert sha(H/'瑞士双源361.json')==lock
 shot=load(H/'瑞士双源361.json');assert sha(H/'瑞士登记361.json')==shot['plan']
 plan=load(H/'瑞士登记361.json')
 for k,h in (plan['code']|shot['files']).items():assert sha(H/k)==h
 p,_,km,axis,dem=basis361();doc=load(H/'瑞士回查360.json')
 tiles={}
 for k,q in doc['survey'].items():
  f=S.locate(q['路径']);assert sha(f)==q['SHA256']
  with Image.open(f)as im:tiles[tuple(map(int,k.split('-')))]=np.asarray(im)
 ref={};stat=[];payload={};rows=[];report=[];peak=0.
 for key,dx,dy in [('center',0,0),('east',4,0),('west',-4,0),('north',0,4),('south',0,-4)]:
  z=survey(p,tiles,dx,dy);payload[key]=z
  for scale in ([40,80,120]if key=='center'else[80]):
   curve=lib.ref(z,scale);u,d=direction(curve);dist=measures(axis,curve)
   ref[key,scale]=curve
   stat.append(dict(location=key,scale=scale,up=u,down=d,km2=dist[1],km3=dist[3],source='©swisstopo'))
 primary=ref['center',80];print('reference',lib.classify(km,primary),*np.round(direction(primary),2),flush=True)
 with np.load(H/'瑞士剖面361.npz',allow_pickle=False)as archive:
  assert len(archive.files)==202
  for key in archive.files:
   lab,method,*tag=key.split('_');curve=archive[key]
   scores=score87(curve,primary,km);dist=measures(axis,curve);err=curve-primary[::2]
   rows.append(dict(lab=lab,name=method,fold=tag[0]if tag else'',seed=tag[1]if len(tag)>1 else'',**scores,profile=np.mean(abs(err-err.mean())),km2=dist[1],km3=dist[3],maxoffset=max(score87(curve,y,km)['pct']for (label,s),y in ref.items()if s==80)))
 by={(r['lab'],r['name'],r['fold'],r['seed']):r for r in rows};assert len(by)==202
 for lab in ('JAXA','NASA'):
  for m in 'SPTLU':
   a=[v for v in rows if v['lab']==lab and v['name']==m];r=dict(lab=lab,name=m,n=len(a))
   for k in ('pct','up','down','profile','km3','maxoffset'):
    z=[v[k]for v in a];r[k+'_min']=min(z);r[k+'_max']=max(z);r[k+'_med']=float(np.median(z))
   r['better_T']=sum(all(v[k]<by[lab,'T',v['fold'],v['seed']][k]for k in ('pct','profile'))for v in a)if m in 'LU'else ''
   print(lab,m,len(a),round(r['pct_med'],3),round(r['profile_med'],3),r['better_T'])
   report.append(r)
 files={}
 for k,v in [('瑞士逐卷362.csv',rows),('瑞士分组362.csv',report),('瑞士敏感362.csv',stat)]:
  save(k,v);files[k]=sha(H/k)
 f='瑞士参考362.npz'
 if not(H/f).exists():np.savez_compressed(H/f,**payload,geometry=axis[0],wgs=axis[1])
 with np.load(H/f,allow_pickle=False)as a:assert all(np.array_equal(a[k],v)for k,v in payload.items())
 files[f]=sha(H/f)
 f='瑞士判据362.json';q=dict(files=files,lock=lock,script=sha(H/'grade362.py'),version=doc['version']['sid'],n=1,credit='©swisstopo')
 if not (H/f).exists():write(f,q)
 assert q==load(H/f);print(sha(H/f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-373/checkpoint373.py

同文位置 后期/checkpoint373.py

原文 SHA-256 9ffa847c091ce6dab7844b16ee8bf9eeb7474e5c5bea5b3bc8671014d55c3e06

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-356'
dest=d/'采集接续-373'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单356.json'
 assert h(prior)=='1199e185e4dd8dc89469d0a1ef513a9541dc92704d6aeacb243ca967ee07254c'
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
 for k in ['采集接续373.md','checkpoint373.py']:add(k)
 assert h(d/'1.5.0研究-69/研究清单263.json')=='536da3a1cd79adfac9a9284a2b0593205c9aee3071af422372ae100e6bb05275'
 for key,pin in [('赛事核验373.json','92ca14ce040e7fb28cfb06f0847ea7496d9d85c8c422044bc2efb4aca088184b'),('林地双源374.json','2e64d91f8a8f381f29cd99e4b50ce92e42c31e454651003389c9e04520e71210'),('林地判据375.json','b9b1fb684c6b82a10e0f382eee38d1506cfa90669e4d1dbfa02ee18bab51bcb5')]:
  add(key,pin)
  for name,digest in read(p/key)['files'].items():add(name,digest)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续373.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=137,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单373.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单373.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-380/checkpoint380.py

同文位置 后期/checkpoint380.py

原文 SHA-256 9a61f9df70e70710ec1efbe3654ffedc0dfc2a705d6e856ce67f97c3de9f1c4e

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-373'
dest=d/'采集接续-380'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单373.json'
 assert h(prior)=='7b99759081715c57f801a7f8fa5537621d20162d3f21f5f9ea10367168ee7e30'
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
 for k in ['采集接续380.md','checkpoint380.py']:add(k)
 for key,pin in [('日本补链核验378.json','08f193a173d9da3d0af2a7f2f2d831169d13528b89cbca94f5275030198ca61f'),('日本核验380.json','ed025099f1754eddfe5202cc07c88dd2055a0d151ca2827605797984aa8f1d45')]:
  add(key,pin)
  for name,digest in read(p/key)['files'].items():add(name,digest)
 assert h(d/'1.5.0研究-17/日本纳入77.csv')==read(p/'日本补链核验378.json')['old']
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续380.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=139,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单380.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单380.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-380/jpn376.py

同文位置 后期/jpn376.py

原文 SHA-256 2d2d808fd81439a4214a4442b5ef57d268a9561ff78c127883b3dd02ee022dc0

~~~~~python
"""Public Japan inventory only, GSI elevation tiles, no remote requests."""
from jp314 import *
from lxml import etree
from legacy223 import geom140
def scan():
 assert sha(H/'日本库存314.json')=='5e67b8ee4e339aaec6e6a2dfd15ad4561f51298ba570ed3963fbd8673f771759'
 original=load(H/'日本库存314.json')
 rows={a['版本ID']:a for a in index87('路线分类',137)}
 sources={a['版本ID']:a for a in index87('路线来源',137)}
 assets={a['路径']:a for a in index87('资源',137)}
 links=defaultdict(list)
 for v in index87('路线资源',137):links[v['版本ID']].append(assets[v['资源路径']])
 gsi={x:v for (s,x),v in registry87(137).items()if s=='JP'}
 grp,geometry=geom140();tree=cKDTree(cart(np.vstack(geometry)))
 for prev in original['rows']:
  if prev['status']!='checked'or prev.get('missing'):continue
  sid=prev['sid'];v=rows[sid];r=sources[sid];key=prev['key']
  if any(a['类别']=='独立测绘' for a in links[sid]):continue
  f=S.locate(v['目标路径']);assert f.resolve()==f and sha(f)==prev['sha']==v['SHA256']==r['路线摘要']
  path=L/'待导入/采集任务/terrain-20261226-59'/f.name
  if not path.exists():path=None
  else:assert path.resolve()==path and sha(path)==sha(f)
  doc=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
  xy=np.array([(float(x.get('lon')),float(x.get('lat')))for x in doc.findall('.//{*}trkpt')])
  pts,km=lib.points(f);dense=lib.single.segments(f)[0];u=np.vstack([xy,dense,pts])
  if not len(xy)or exclusion68(u).any():continue
  tiles=keys307(u);z,used=ground68(u,'JP',gsi)
  assert sorted(used)==tiles and np.isfinite(z).all()
  dist=float(tree.query(cart(pts))[0].min())
  match=[i for i,t in enumerate(grp)if t['key']==key]
  yield dict(key=key,sid=sid,km=km,sha=sha(f),raw=len(xy),stations=len(pts),tiles=tiles,prior=dist,dev=match,job=bool(path),name=doc.findtext('.//{*}name')or''),v,r,path,{k:gsi[k]for k in tiles}
if __name__=='__main__':
 records=[]
 for v,row,r,f,tiles in scan():
  print(v['sid'],round(v['km'],1),v['job'],round(v['prior']),v['dev'],str(v['name'])[:34],row['年份'],bool(r['来源页']),bool(r['下载地址']))
  records.append(v)
 f='日本补链376.json';q=dict(stage=137,records=records,script=sha(H/'jpn376.py'))
 if not(H/f).exists():write(f,q)
 assert load(H/f)==q;print(len(records),sha(H/f))
~~~~~

## 早期/采集接续-380/jpn377.py

同文位置 后期/jpn377.py

原文 SHA-256 cee69db378b2d41644cc51d5370d01afe219d2a2d17912a7569f8be4a1d96b56

~~~~~python
"""Repair only missing GSI index links to existing issuer tracks, no new route versions."""
from jpn376 import *
import re
pins={60:'53e78875560d6ba6d0e6c2e43d7a1855bc829088f5f9a2cbe6ff429c65c20d1d',61:'f89fb873b78676334ce3ad0c42905f9e64566ef7b330475120c6b178ab14ba9e'}
def main():
 assert sha(H/'日本补链376.json')=='0a1b83ae263cf94bf550382990061a8b9e63d7334860446ed331436fd40c0082'
 snap=load(H/'日本补链376.json');assert snap['script']==sha(H/'jpn376.py')
 rows={r['sid']:r for r in snap['records']}
 old={r['version']:r for r in read(H/'日本纳入77.csv')}
 assert set(old)==set(rows)and len(rows)==21
 base=L/'待导入/采集任务';items=[];paths=set()
 idx=index87('路线来源',137)
 for n,seal in pins.items():
  orig=base/f'terrain-20261226-{n}'/'job.json';assert orig.resolve()==orig and sha(orig)==seal
  for a in load(orig)['items']:
   name=a['文件'];assert Path(name).name==name
   f=orig.parent/name;assert f.resolve()==f and sha(f)==a['SHA256']
   ident=a['路线ID'];sid=ident+'-01';v=rows.pop(sid)
   src,=[x for x in idx if x['版本ID']==sid]
   assert v['sha']==a['SHA256']==src['路线摘要']and src['来源编号']==a['来源编号']==v['key']and a['下载地址']==src['下载地址']
   assert re.fullmatch('[0-9a-f]{20}',ident)and not any(r['来源编号']==ident and r['路线ID']!=ident for r in idx)
   assert a['来源类型']=='赛事原版'and a['已核对']
   # Preserve the canonical existing source. RouteKit only uses the stable route ID on duplicate rows.
   if not re.fullmatch('[A-Za-z0-9_-]{1,64}',v['key']):a['来源编号']=ident
   a['文件']=f.relative_to(base).as_posix()
   if v['km']<30 and a['组别或线路']=='100 Mile':
    print(sid,'length-group conflict, kept out of update');continue
   items.append((sid,a))
 assert not rows
 match={q['sid']:(q,r,t)for q,r,_,_,t in scan()};assert len(match)==21
 for sid,a in items:
  v,r,t=match[sid]
  assert r['路线ID']==a['路线ID']and r['年份']==a['年份']
  links=[]
  for k,asset in t.items():
   paths.add(asset['路径'])
   links.append(dict(资源路径=asset['路径'],关联依据=f"日本国土地理院 DEM-z14 图幅 {k}，原始 GPX {v['raw']} 点及 {v['stations']} 个约十米站和细分原线四邻有效。同摘要历史原件只补测绘关联，文件年份不等同于赛事年份。"))
  a['独立测绘']=links
 body=(json.dumps(dict(items=[v for _,v in items]),ensure_ascii=False,indent=1)+'\n').encode('utf8')
 key=hashlib.sha256(body).hexdigest()
 print(len(items),len(paths),sum(len(a['独立测绘'])for _,a in items),key)
 if len(sys.argv)>1:
  assert sys.argv[1:]==[key]and not(base.parent/'写入.lock').exists()
  dest=base/'terrain-20261227-jpn377.json';assert dest.resolve()==dest
  if not dest.exists():
   with dest.open('xb')as g:g.write(body)
  assert sha(dest)==key
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-380/jpn378.py

同文位置 后期/jpn378.py

原文 SHA-256 37e49d86653865dfc2b8b8852d439fb7c0b1f28ef2b0143bb184b0dc7a51c85f

~~~~~python
"""Read back existing Japanese routes, explicitly distinguish previous research results from new raw links."""
from jpn376 import *
def main():
 f=L/'待导入/采集任务/terrain-20261227-jpn377.json'
 assert sha(f)=='3d1e98e7e28d0566cc3abe62d4de91885aefe9733e87d05ebcf1a3bea3c62022'
 jobs={v['路线ID']+'-01':v for v in load(f)['items']}
 t=staged87(138)[-1]
 assert index87('路线分类',137)==index87('路线分类',138)and index87('路线来源',137)==index87('路线来源',138)
 assert index87('资源',137)==index87('资源',138)
 assets={v['路径']:v for v in index87('资源',138)}
 a=index87('路线资源',137);b=index87('路线资源',138)
 def mapkey(v):return v['版本ID'],v['资源路径']
 prev=set(map(mapkey,a));now=set(map(mapkey,b))
 assert prev<=now and len(b)-len(a)==358
 missing=now-prev
 expected={(sid,w['资源路径'])for sid,q in jobs.items()for w in q['独立测绘']}
 assert expected==missing
 for v in b:
  if mapkey(v)not in missing:continue
  assert v['路线摘要']==jobs[v['版本ID']]['SHA256']and v['资源摘要']==assets[v['资源路径']]['SHA256']
  assert sha(S.locate(v['资源路径']))==v['资源摘要']
 old={q['version']:q for q in read(H/'日本纳入77.csv')}
 assert jobs.keys()<=old.keys()
 db=next(t.glob('目录与索引/*/路线资源.jsonl'))
 names=['jpn376.py','jpn377.py','jpn378.py','日本补链376.json']
 q=dict(through=138,items=sorted(jobs),source=sha(f),old=sha(H/'日本纳入77.csv'),files={k:sha(H/k)for k in names},staged=sha(db),prior=ROOT87,links=len(expected),tiles=len({k for _,k in expected}),added_versions=0,added_supervision=0)
 k='日本补链核验378.json'
 if not(H/k).exists():write(k,q)
 assert load(H/k)==q;print(len(jobs),len(expected),q['tiles'],sha(H/k))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-380/jpn379.py

同文位置 后期/jpn379.py

原文 SHA-256 3b97997880cd9ef52cc6d54095daabc7b8d88cd37091753e6ee1cc2d38cd7099

~~~~~python
"""Resolve lap/full-event distinction with the immutable issuer page. Preserve the one-lap GPX."""
from jpn376 import *
from lxml import html
from urllib.parse import urljoin
def main():
 route='7b11595b63adbecdc847';sid=route+'-01'
 assert sha(H/'日本补链核验378.json')=='08f193a173d9da3d0af2a7f2f2d831169d13528b89cbca94f5275030198ca61f'and sid not in load(H/'日本补链核验378.json')['items']
 prev=load(H/'日本补链376.json');v,=[r for r in prev['records']if r['sid']==sid]
 assert v['key']=='www.rh-track.com-d77498295d48'
 page='其他数据源/官方参考/越野跑/2026/日本/ROUND GIRLS 100/100 Mile/r01/网页/c84df9c69d14346f.page'
 f=L/'数据'/page;assert f.resolve()==f and sha(f)=='7f8287738cd7c57a1aa8160603ac200e52ca2e69786c1ee650eccf931807c108'
 h=html.fromstring(f.read_bytes().decode('utf8'))
 text=' '.join(' '.join(h.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
 quote='160km(20km×8周)／累積標高3760m';assert quote in text
 orig=L/'待导入/采集任务/terrain-20261226-61/job.json'
 assert sha(orig)=='f89fb873b78676334ce3ad0c42905f9e64566ef7b330475120c6b178ab14ba9e'
 q,=[a for a in load(orig)['items']if a['路线ID']==route]
 assert q['下载地址']in [urljoin(q['来源页'],u)for u in h.xpath('//a/@href')]
 assert sha(orig.parent/q['文件'])==q['SHA256']==v['sha']
 xy,=lib.single.segments(orig.parent/q['文件'])
 assert abs(lib.single.dist(xy)[-1]/1000.-v['km'])<1.e-6 and 19<v['km']<22
 gap=float(lib.single.dist(xy[[0,-1]])[-1]);print('closure',gap)
 assert gap<200.
 idx,=[x for x in index87('路线来源',138)if x['版本ID']==sid]
 assert q['来源编号']==idx['来源编号']==v['key']and idx['路线摘要']==v['sha']
 q['来源编号']=route
 tiles={x:t for (s,x),t in registry87(138).items()if s=='JP'}
 q['独立测绘']=[dict(资源路径=tiles[k]['路径'],关联依据=f"日本国土地理院 DEM-z14 图幅 {k}，原始 GPX {v['raw']} 点、细分原线和 {v['stations']} 个等距站四邻有效。官网 {quote}。原件是单圈，共用路线，不复制八圈，单圈不与全程直接比较。")for k in v['tiles']]
 body=(json.dumps(dict(items=[q]),ensure_ascii=False,indent=1)+'\n').encode()
 key=hashlib.sha256(body).hexdigest()
 name='圈数核对379.json';doc=dict(page=page,sha=sha(f),quote=quote,raw=v['sha'],sid=sid,url=q['来源页'],km=v['km'],gap=gap,hash=key)
 if not(H/name).exists():write(name,doc)
 assert load(H/name)==doc
 if len(sys.argv)>1:
  assert sys.argv[1:]==[key]and not(orig.parent.parent.parent/'写入.lock').exists()
  dest=orig.parent/'jp379.json';assert dest.resolve()==dest
  if not dest.exists():
   with dest.open('xb')as a:a.write(body)
  assert sha(dest)==key
 print(sha(H/name),len(q['独立测绘']),key)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-380/jpn380.py

同文位置 后期/jpn380.py

原文 SHA-256 8e2c2b1c7d1f4a1bdb9037e05f92cf589fa8cd56836e76da0db2fa3822f62de8

~~~~~python
"""Read-only check of both JP supplements against known 77 and prior frozen indexes."""
from jpn376 import *
def main():
 r=load(H/'日本补链核验378.json');assert sha(H/'日本补链核验378.json')=='08f193a173d9da3d0af2a7f2f2d831169d13528b89cbca94f5275030198ca61f'
 q=load(H/'圈数核对379.json');assert sha(H/'圈数核对379.json')=='e7fd545114b1873ceb69e0aa8d35491c0f6f1766c6c117a3ccbdb86ae6dc8d24'
 f=L/'待导入/采集任务/terrain-20261226-61/jp379.json';assert sha(f)==q['hash']and sha(L/'数据'/q['page'])==q['sha']
 a=load(f)['items'][0];assert q['sid']==a['路线ID']+'-01'
 for name in ('路线分类','路线来源','资源'):assert index87(name,137)==index87(name,139)
 fn='路线资源'
 before=index87(fn,137);after=index87(fn,139)
 def key(x):return x['版本ID'],x['资源路径']
 diff=set(map(key,after))-set(map(key,before))
 j=load(L/'待导入/采集任务/terrain-20261227-jpn377.json')['items']+[a]
 assert diff=={(u['路线ID']+'-01',v['资源路径'])for u in j for v in u['独立测绘']}
 assert len(after)-len(before)==len(diff)==365
 for x in after:
  if key(x)in diff and x['版本ID']==q['sid']:assert sha(S.locate(x['资源路径']))==x['资源摘要']and x['路线摘要']==a['SHA256']==q['raw']
 old={t['version']for t in read(H/'日本纳入77.csv')};assert old==set(t for t,_ in diff)
 k='日本核验380.json'
 z=dict(stage=139,code=sha(H/'jpn380.py'),versions=len(old),tiles=len({v for _,v in diff}),links=len(diff),added_versions=0,added_supervision=0,prior=sha(H/'日本补链核验378.json'),files={k:sha(H/k)for k in ['jpn379.py','圈数核对379.json','jpn380.py']},database=sha(next(staged87(139)[-1].glob('目录与索引/*/路线资源.jsonl'))))
 if not(H/k).exists():write(k,z)
 assert load(H/k)==z;print(len(old),len(diff),z['tiles'],sha(H/k))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/audit409.py

同文位置 后期/audit409.py

原文 SHA-256 15f5024a024f44a0a7d83b41f3b9b4a7b76573daa1b6410cecac820ac7779055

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
 m=unpack('外部计量409.json',key);check('grade409.py',m['code'])
 src=unpack('新线双源408.json',m['lock']);reg=unpack('新线登记408.json',src['reg'])
 loc=unpack('空间登记407.json',reg['space'])
 check('设计407.md',loc['design']);check('space407.py',loc['code'])
 assert len(loc['rows'])==16 and m['comparison']==2 and not m['formal']
 seen=set()
 for k,v in loc['inputs'].items():
  info=unpack(k,v);assert info['stage'] in [140,141];check('receipt407.py',info['code'])
  for lab,x in info['rows'].items():
   assert loc['rows'][lab]==x and x['raw']not in seen
   seen.add(x['raw'])
   assert len(x['surface'])>0 and {z['类别']for z in x['dem'].values()}=={'JAXA','NASA'}
 assert len(seen)==16
 assert loc['eligibility']['morat']['eligible']==list(range(10)) and loc['eligibility']['morat']['gap']>41000
 refs={(v['key'],v['scale']):v for v in read('外部测绘409.csv')};assert len(refs)==48
 obs=read('外部逐次409.csv');assert len(obs)==392
 err=0.;calls=0
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'新线剖面408.npz'),allow_pickle=False)as a:
   assert len(a.files)==196
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    if q['family']!='morat':assert tag=='S' and not loc['eligibility'][q['family']]['eligible']
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    if tag.startswith('R'):calls+=1
 for r in read('外部汇总409.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']=='R':
   assert int(r['both'])==sum(all(float(v[m])<float(by[t+v['tag'][1:]][m])for t in 'TL'for m in ('pct','profile'))for v in a)
 assert err<1.e-6 and calls==120
 print(409,len(obs),calls,err)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-409/ch399.py

同文位置 后期/ch399.py

原文 SHA-256 c7e57f4b7596afa8ddbc4624e7f7f2e0982d46105d5cf4ffe6e8f38d7b46c6d3

~~~~~python
from discover397 import *
from lxml import html
from fetch40 import sha
import time
def pages399(n):
 links={399:dict(w='/races/wild-10',mo='/en/the-races',morat='/courses/courtepin-fribourg-9-65-km/'),400:dict(morat='/courses/trail-moitie-moitie/',w='/races/Wild-NextGen',mo='/en/mxsky')}
 docs={}
 for k,x in links[n].items():
  a=load(H/'供给查询397.json')[k];f=target397(397)/a['file'];assert f.resolve()==f and sha(f)==a['sha']
  u=urljoin(a['url'],x);g=html.fromstring(f.read_text('utf8'))
  assert u in {urljoin(a['url'],v)for v in g.xpath('//a/@href')}
  docs[k]=u
 return docs
if __name__=='__main__':
 web.input125=target397
 for n in (399,400):
  assert not target397(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,pages399(n));time.sleep(5)
~~~~~

## 早期/采集接续-409/checkpoint409.py

同文位置 后期/checkpoint409.py

原文 SHA-256 bc9e5b1c00967a45b8b6d3245d14699db2a5cb80993296dc0169fdbe51c4c885

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-380'
dest=d/'采集接续-409'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单380.json'
 assert h(prior)=='83c2f5c6f6cdc25ba127c5869cbc9e4e4d031ea71ee38c4fa3499747c0e13c4e'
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
 for k in ['采集接续409.md','checkpoint409.py']:add(k)
 for k in """fr385.py fr386.py fr389.py fr390.py fr391.py fr396.py discover397.py more398.py survey398.py recover398.py verify398.py job398.py ch399.py morat401.py morat402.py morat403.py morat404.py morat405.py morat406.py 设计407.md receipt407.py space407.py forward408.py grade409.py audit409.py 新区域边缘398.json 法国核验398.json 法国逐点398.csv 格网取回398a.jsonl 格网取回398b.jsonl 单格核对398.json 赛道缺口402.json 瑞士产品403.json 瑞士补采404.json 新线登记408.json""".split():add(k)
 for n in [385,386,387,388,390,391,392,393,394,395,397,399,400,405]:add(f'供给查询{n}.json')
 for key,pin in [('新增核查407_398.json','b95d129e48fad43c2a48971ced1ff5c9c256906b2ca478dda550eb58b261b5b4'),('新增核查407_401.json','b6be573f12d59303d9dae4557dcc3bd78739b50aaa40dd64150992b86ad6f8c5'),('空间登记407.json','35d7fcf9eb25f7c75c1b8a261539bf2f2393d214d3d952f02b25d0217ea63bf3'),('新线双源408.json','3adf00766cc9eacb56808bb32b170477c2c2b183d5fe419624a67bb79d20b676'),('外部计量409.json','6fcc563e3d1c6faabb57a0a775609e6cf095d2d6ee27c09a7f69bda006787e8d')]:
  add(key,pin)
  for name,digest in read(p/key).get('files',{}).items():add(name,digest)
 for k,v in read(p/'新线登记408.json')['code'].items():add(k,v)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续409.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=141,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单409.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单409.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-409/discover397.py

同文位置 后期/discover397.py

原文 SHA-256 03ebfff0e9046dc10f8a1daa1cbd83571224c0d390969e2244054c4bef5de1a4

~~~~~python
"""Public event and tourism sites only. Read landing pages without route coordinates."""
from east345 import *
def target397(n):
 assert 397<=n<=420
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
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
 start397(397,dict(sky='https://www.skyrace.ch/',narc='https://www.narcisses.ch/',trail='https://www.trailvalleedejoux.ch/',w='https://wildstrubel.utmb.world/',l='https://www.lausanne-20km.ch/',t='https://www.traildujura.ch/',p='https://www.panoramatrail.ch/',morat='https://www.morat-fribourg.ch/',tgi='https://www.traildespaccots.ch/',f='https://www.freibi-trophy.ch/',u='https://www.trailverbier.ch/',gr='https://www.graubuendentrail.ch/',s='https://www.swissalpine.ch/',eiger='https://www.eigerultratrail.ch/',a='https://www.alpenfestival.ch/',b='https://www.bieler-lauftage.ch/',z='https://www.zermattultraks.ch/',lac='https://www.moleson.ch/',g='https://www.gornergrat-zermatt-marathon.ch/',mo='https://www.montreux-trail.ch/'))
~~~~~

## 早期/采集接续-409/forward408.py

同文位置 后期/forward408.py

原文 SHA-256 1791810da047999a350b609bd297922db00c2f639f3d1c15db4e5cc8ba4933db

~~~~~python
"""Freeze new public validation profiles with separate DEMs and the exact same eligible folds."""
from space407 import *
from forward225 import prep225,predict224
from forward229 import prep229
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
L408='44bd2f138c5c88b595134a796e2847791968fcf0d228fb538e6633d2472f880f'
R408='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
def main(h):
 f=H/'空间登记407.json';assert sha(f)==h
 a=load(f);assert a['design']==sha(H/'设计407.md') and a['code']==sha(H/'space407.py')
 t,s=prep225(T274);l,b=prep229(L408);r,c=prep275(R408);assert s==b==c and a['space']==SPACE140
 reg=dict(space=h,weights=[T274,L408,R408],code={k:sha(H/k)for k in ['forward408.py','forward225.py','forward229.py','forward275.py','engine63.py','input224.py','receipt407.py']})
 f=H/'新线登记408.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in a['rows'].items():
   pt,km,sg=profiles407(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   folds=a['eligibility'][v['family']]['eligible']
   def infer(x,h):
    y=prior224(h[0],'T');seen={'S':y}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for tag,line in [('T',first),('L',E.correction63(x,h,y,km,l[j][f'228Ls{seed}'])),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}']))]:
       seen[f'{tag}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'新线剖面408.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'新线冻结408.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'新线双源408.json';write(f2.name,dict(reg=sha(f),files=allfiles))
 print(sha(f2))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-409/fr385.py

同文位置 后期/fr385.py

原文 SHA-256 91f51e7517813cdafea8dd9f4163e2e8532136e147605b3e3f105496bb0ec40b

~~~~~python
"""Select new publishers from the existing public Geotrek directory, excluding our previous cohorts."""
from east345 import *
import re
def target385(n):
 assert 385<=n<=391
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def main():
 f=T/'terrain-20261226-129/portals.json';assert f.resolve()==f and web.sha(f)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 prior={urlsplit(t.get('source')or'').hostname for a in H.glob('供给查询*.json')for t in load(a).values()if isinstance(t,dict)}
 pages={}
 for i in (24,37,42,48,53,54,55,65,67,70,80):
  u=load(f)['features'][i]['properties']['website'].rstrip('/')+'/'
  if urlsplit(u).hostname in prior:continue
  assert re.fullmatch(r'<source-url>
  pages['g'+str(i)]=u
 print(len(pages),flush=True)
 if '--get'in sys.argv:
  assert not target385(385).exists()and not (H/'供给查询385.json').exists()
  web.input125=target385
  web.browse134(385,pages)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/fr386.py

同文位置 后期/fr386.py

原文 SHA-256 bbccb28cfe77dd1720362b2c1301e7f778174619c3df42cb0536984ee2d36cc3

~~~~~python
"""Inspect public issuer route pages for exact download links before acquiring GPX."""
from fr385 import *
from lxml import html
from urllib.parse import urljoin
def selected(n):
 opts={386:{'g24':13402,'g80':8873,'g65':30730,'g55':10},387:{'g24':11815,'g80':8371,'g65':27669},388:{'g24':13580,'g80':7716,'g65':29517}}
 pages={}
 for name,num in opts[n].items():
  q=load(H/'供给查询385.json')[name];f=target385(385)/q['file'];assert f.resolve()==f and web.sha(f)==q['sha']
  g=html.fromstring(f.read_bytes())
  key='/information/'if name=='g55'else '/trek/'
  path,=set(x for x in g.xpath('//a/@href')if x.startswith(key+str(num)+'-'))
  pages[name]=urljoin(q['url'],path)
 return pages
def main():
 web.input125=target385
 for n in [386,387,388]:
  pages=selected(n);print(n,len(pages),flush=True)
  if '--get'in sys.argv:
   assert not target385(n).exists()and not (H/f'供给查询{n}.json').exists()
   web.browse134(n,pages)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/fr389.py

同文位置 后期/fr389.py

原文 SHA-256 85c6de58a8f2e3a4e027791dce5eff46133f49caf0ceb2a426fd6e737254a056

~~~~~python
"""Seven public walking routes with signed official totals. No other sports."""
from fr386 import *
from fetch40 import download,file,sha
from common87 import index87
def candidates389():
 known=index87('路线来源',139)
 links={x.get('下载地址')for x in known}
 keys={x['来源编号']for x in known}
 out=[]
 for n in (386,387,388):
  for k,x in load(H/f'供给查询{n}.json').items():
   if k=='g55'or k=='g24'and n!=388:continue
   f=target385(n)/x['file'];assert f.resolve()==f and sha(f)==x['sha'] and x['url']==selected(n)[k]
   g=html.fromstring(f.read_text('utf8'))
   z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
   assert re.search('> (Pédestre|A Pied|Randonnée pédestre) >',z)
   u,=set(a for a in g.xpath('//a/@href')if '.gpx'in a)
   i,=re.fullmatch(r'<source-url>
   assert '/trek/'+i+'-'in x['url'] and urlsplit(u).hostname in {'gestion-sportnature.var.fr','adminrando.coeurcoteaux-comminges.fr','geotrek65admin.openig.org'}
   km,up,down=re.search(r'([0-9,]+)km Longueur \+(\d+)m Dénivelé positif -(\d+)m Dénivelé négatif',z).groups()
   name=z.split('Télécharger GPX KML Télécharger ')[1].split(' Voir la carte')[0].strip()
   key={'g24':'VAR','g80':'COM','g65':'GAV'}[k]+i
   if key in keys or u in links:continue
   out.append(dict(key=key,url=u,title=name,page=x['url'],evidence=str(f.relative_to(T)),sha=x['sha'],km=float(km.replace(',','.')),up=int(up),down=int(down)))
 assert len({r['key']for r in out})==len(out)
 return out
if __name__=='__main__':
 a=candidates389()
 print([(x['key'],x['title'])for x in a],flush=True)
 if '--get'in sys.argv:
  dest=target385(389);assert not dest.exists()
  download(dest,{x['url']:x['key']+'.gpx'for x in a},4.0)
~~~~~

## 早期/采集接续-409/fr390.py

同文位置 后期/fr390.py

原文 SHA-256 03a893aaa107e23faffc79454b9d014328f96c30a188a4716ac4e5c078d1ccf6

~~~~~python
"""Select new publishers from the existing public Geotrek directory, excluding our previous cohorts."""
from east345 import *
import re
def target385(n):
 assert 385<=n<=391
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def main():
 f=T/'terrain-20261226-129/portals.json';assert f.resolve()==f and web.sha(f)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 prior={urlsplit(t.get('source')or'').hostname for a in H.glob('供给查询*.json')for t in load(a).values()if isinstance(t,dict)}
 pages={}
 for i in (1,5,13,27,28,32,52,57,62,73,74):
  u=load(f)['features'][i]['properties']['website'].replace('http://','https://').rstrip('/')+'/'
  if urlsplit(u).hostname in prior:continue
  assert re.fullmatch(r'<source-url>
  pages['g'+str(i)]=u
 print(len(pages),flush=True)
 if '--get'in sys.argv:
  assert not target385(390).exists()and not (H/'供给查询390.json').exists()
  web.input125=target385
  web.browse134(390,pages)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/fr391.py

同文位置 后期/fr391.py

原文 SHA-256 3429c8a4efe3cdc157c326769a3be307a932f0d735282d4dfbebbb919476464e

~~~~~python
"""Inspect public issuer route pages for exact download links before acquiring GPX."""
from fr385 import *
from lxml import html
from urllib.parse import urljoin
from fr385 import target385 as initial
import time
def target385(n):
 if n<391:return initial(n)
 assert 391<=n<=396
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def selected(n):
 opts={391:{'g13':205,'g27':24,'g73':45660,'g74':3339},392:{'g13':215,'g27':28,'g74':59773},393:{'g13':175,'g27':33},394:{'g13':171,'g27':29},395:{'g13':238,'g27':35}}
 pages={}
 for name,num in opts[n].items():
  q=load(H/'供给查询390.json')[name];f=target385(390)/q['file'];assert f.resolve()==f and web.sha(f)==q['sha']
  g=html.fromstring(f.read_bytes())
  key='/information/'if name=='g55'else '/trek/'
  path,=set(x for x in g.xpath('//a/@href')if x.startswith(key+str(num)+'-'))
  pages[name]=urljoin(q['url'],path)
 return pages
def main():
 web.input125=target385
 for n in [391,392,393,394,395]:
  pages=selected(n);print(n,len(pages),flush=True)
  if '--get'in sys.argv:
   assert not target385(n).exists()and not (H/f'供给查询{n}.json').exists()
   web.browse134(n,pages)
   time.sleep(5)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/fr396.py

同文位置 后期/fr396.py

原文 SHA-256 66adf996879aa98b3ec9032403964cd607bd4ff914f659e3e58f3701cda2dca9

~~~~~python
"""Thirteen public walking routes with signed official totals. No other sports."""
from fr391 import *
from fetch40 import download,file,sha
from common87 import index87
def candidates396():
 known=index87('路线来源',139)
 links={x.get('下载地址')for x in known}
 keys={x['来源编号']for x in known}
 out=[]
 for n in range(391,396):
  for k,x in load(H/f'供给查询{n}.json').items():
   if not x.get('file'):continue
   f=target385(n)/x['file'];assert f.resolve()==f and sha(f)==x['sha'] and x['url']==selected(n)[k]
   g=html.fromstring(f.read_text('utf8'))
   z=' '.join(' '.join(g.xpath('//main//text()[not(ancestor::script or ancestor::style)]')).split())
   assert re.search('> (Pédestre|A pied|À pied) >',z)
   u,=set(a for a in g.xpath('//a/@href')if '.gpx'in a)
   i,=re.fullmatch(r'<source-url>
   assert '/trek/'+i+'-'in x['url'] and urlsplit(u).hostname in {'geotrek-agg.parc-livradois-forez.org','rando.admin.intercauxvexin.fr','geo.pnr-vercors.fr','adminrando.vanoise.com'}
   km,up,down=re.search(r'([0-9,]+)km Longueur \+(\d+)m Dénivelé positif -(\d+)m Dénivelé négatif',z).groups()
   name=x['title'].rsplit(' - ',1)[0].strip()
   key={'g13':'LFR','g27':'ICV','g73':'VRD','g74':'VAN'}[k]+i
   if key in keys or u in links:continue
   out.append(dict(key=key,url=u,title=name,page=x['url'],evidence=str(f.relative_to(T)),sha=x['sha'],km=float(km.replace(',','.')),up=int(up),down=int(down)))
 assert len({r['key']for r in out})==len(out)
 return out
if __name__=='__main__':
 a=candidates396()
 print([(x['key'],x['title'])for x in a],flush=True)
 if '--get'in sys.argv:
  dest=target385(396);assert not dest.exists()
  download(dest,{x['url']:x['key']+'.gpx'for x in a},4.0)
~~~~~

## 早期/采集接续-409/grade409.py

同文位置 后期/grade409.py

原文 SHA-256 afddf7e301819de799c02780ab565a7cf9d64873437838a0a4c464f8fdca75e0

~~~~~python
"""Post-prediction terrain diagnostics only. No published figures used for scoring or eligibility."""
from forward408 import *
from grade362 import survey
from geo58 import axes,measures
from PIL import Image
from common87 import ground68,score87,direction
def main(lock):
 f=H/'新线双源408.json';assert sha(f)==lock
 res=load(f);f=H/'新线登记408.json';assert sha(f)==res['reg']
 plan=load(f);f=H/'空间登记407.json';assert sha(f)==plan['space']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f)
 data=[];ref=[];obs=[];baselines={};peaks={};summ=[]
 for key,r in spec['rows'].items():
  pts,km,seg=profiles407(r);axis=axes(seg,km)
  if r['family']=='morat':
   tiles={}
   for k,v in r['surface'].items():
    file=S.locate(v['路径']);assert sha(file)==v['SHA256']
    with Image.open(file)as im:tiles[tuple(map(int,k.split('-')))]=np.asarray(im)
   z=survey(pts,tiles,0.,0.);year=sorted({Path(v['路径']).name.split('_')[1]for v in r['surface'].values()});credit='©swisstopo '+'+'.join(year)
  else:
   z,used=ground68(pts,'FR',r['surface']);assert used<=r['surface'].keys()
   credit='IGN RGE-ALTI'
  assert len(z)==len(pts)and np.isfinite(z).all()and z.min()>-500 and z.max()<5000
  pub,up={'morat-fribourg-2027-CF':(9.65,47),'morat-fribourg-2027-MM':(26.,630)}.get(key,(None,None))
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,pub_down=None,credit=credit))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'新线冻结408.csv'))}
  with np.load(H/(lab+'新线剖面408.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'STLR':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m=='R':
     a['both']=sum(all(r[c]<table[lab,k,b+r['tag'][1:]][c]for b in 'TL'for c in ('pct','profile'))for r in vals)
     print(lab,k,a['n'],a['both'],round(a['pct'],3),flush=True)
    summ.append(a)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ)]:
  k='外部'+name+'409.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'外部计量409.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade409.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='R'for r in summ),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-409/job398.py

同文位置 后期/job398.py

原文 SHA-256 318e74768fb844a8f5642bb63ad26f02550b1caba70ef0cb8d89f36652b74c84

~~~~~python
"""Verify all original + evaluation stations with four IGN cells before preparing the public-route task."""
from survey398 import *
from common87 import S
LOCK398='36fc0e14b4c1ab4290f049df6b6a1e4688a9bd0523795f23a6bbd01cbfcc680b'
def task():
 f=H/'法国核验398.json';assert sha(f)==LOCK398
 receipt=load(f);assert receipt['code']==sha(H/'survey398.py')
 assets=registry87(139);items=[];notes=[];seen=set();refs_total=set()
 for r in receipt['accepted']:
  a,t,h=doc214(r['source398']);v=t[r['id']]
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
   if tag=='63_937':why+='该原幅 134 个栅格值不在有效高程范围，取样时屏蔽，均在路线所有采样点四邻之外，不用于无关区域。'
   if tag in receipt['prior']:
    z=assets['FR',tag];src=S.locate(z['路径']);assert sha(src)==receipt['prior'][tag]==z['SHA256']and z['来源']==u
    refs.append(dict(资源路径=z['路径'],关联依据=why))
   else:
    src=file(G,'rgealti_512_'+tag+'.bin')
    if not src.exists():missing.append(tag);continue
    assert ('FR',tag)not in assets
    assert any(row['tile']==tag and row['sha']==sha(src) and row['origin']==u for log in H.glob('格网取回398*.jsonl') for row in map(json.loads,log.read_text('utf8').splitlines()))
    refs.append(dict(文件=src.name,SHA256=sha(src),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261227-398',关联依据=why))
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
 assert len(items)==len(receipt['accepted'])
 j=G/'job.json';assert j.resolve()==j
 data=dict(items=items)
 payload=(json.dumps(data,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(payload).hexdigest()
 if '--prepare'in sys.argv:
  assert digest==sys.argv[1]and not j.exists()
  with j.open('xb')as stream:stream.write(payload)
  assert sha(j)==digest and load(j)==data
  save('法国逐点398.csv',notes)
 print(len(notes),len(refs_total),sum(r['raw']for r in notes),sum(r['samples']for r in notes),digest,flush=True)
if __name__=='__main__':task()
~~~~~

## 早期/采集接续-409/morat401.py

同文位置 后期/morat401.py

原文 SHA-256 d6d3c94acf133fe19898ca0416516bd70330378dd1e005779583b01ce7996167

~~~~~python
"""Two GPX originals linked from the organizer's race pages. Check time, distance and terrain semantics separately."""
from ch399 import *
from fetch40 import file,download
from common87 import index87
G=target397(401)
def items401():
 seen={v.get('下载地址') for v in index87('路线来源',139)}
 for n,key,name in [(399,'CF','Courtepin-Fribourg_gpx_data.gpx'),(400,'MM','Trail-Moitie-Moitie_gpx_data.gpx')]:
  x=load(H/f'供给查询{n}.json')['morat'];f=target397(n)/x['file'];assert x['url']==pages399(n)['morat']and f.resolve()==f and sha(f)==x['sha']
  g=html.fromstring(f.read_text('utf8'));u='https://www.morat-fribourg.ch/gpx/'+name
  z=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
  assert u in g.xpath('//a/@href')and '3 oct. 2027'in z and u not in seen
  yield key,n,name,u,x,z
if __name__=='__main__':
 a=list(items401());assert len(a)==2 and not G.exists()
 download(G,{u:name for k,n,name,u,x,z in a},5.)
~~~~~

## 早期/采集接续-409/morat402.py

同文位置 后期/morat402.py

原文 SHA-256 4695a7878b2f79c15341560c944be0475d799923fb3679f0906bc3b657850cd3

~~~~~python
"""Identify a minimal set of missing public Swiss grid cells. No external access."""
from ch358 import *
from morat401 import items401,G
from sce372 import original
ROOT=G
def cases():
 hashes={q['SHA256']for q in index87('路线分类',139)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in index87('资源',139)if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 for k,n,name,u,x,text in items401():
  f=ROOT/name;assert f.resolve()==f and sha(f)not in hashes
  raw,title=original(f);assert title is None
  r=dict(url=u,page=x['url'],page_sha=x['sha'],key=k,name=name,n=n)
  xy,=lib.single.segments(f);dm=lib.single.dist(xy)
  p,km=lib.points(f);assert 2<km<32 and np.max(np.diff(dm))<200
  t=np.linspace(0,dm[-1],math.ceil(dm[-1]/10)+1);dense=np.column_stack([np.interp(t,dm,q)for q in xy.T]);pts=np.vstack([xy,p,dense,raw])
  assert not exclusion68(pts).any()
  x,y=tr.transform(*pts.T,errcheck=True)
  keys=sorted({f'{a}-{b}'for di in [0,1]for dj in [0,1]for a,b in zip((np.floor(x/2-.5).astype(int)+di)//500,(np.floor(y/2-.5).astype(int)+dj)//500)})
  assert all(2480<int(v.split('-')[0])<2850 and 1070<int(v.split('-')[1])<1305 for v in keys)
  yield dict(k=k,km=km,sha=sha(f),points=len(raw),details=r,dense=len(dense),stepmax=float(max(np.diff(dm))),tiles=keys,missing=sorted(set(keys)-set(stock)),stage=139),pts,f,r
def main():
 a=[q for q,*_ in cases()];print(a)
 f='赛道缺口402.json';doc=dict(proof=sha(H/'morat401.py'),code=sha(H/'morat402.py'),items=a)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/morat403.py

同文位置 后期/morat403.py

原文 SHA-256 6ce902654d856c148b558c47e1aaeccc2aab828dda53bdb0fd237a0669ef7af5

~~~~~python
"""Missing Swiss grid cells on two public race routes. ©swisstopo."""
from morat402 import *
def query():
 fixed356()
 a=H/'赛道缺口402.json';assert sha(a)=='bced33e1355e3057fd58c3da250af8d87eb0ed3cab9038f9f185dd87700d65cc'and sha(H/'morat402.py')==load(a)['code']
 r=dict(missing=sorted(set().union(*(set(x['missing'])for x in load(a)['items']))))
 assert len(r['missing'])==31
 tiles0={};refs={};c,bot=web356(API)
 for j in range(3):
  relevant=[k for k in r['missing']if (int(k.split('-')[1])-1183)//5==j]
  ij=np.array([[int(x)for x in k.split('-')]for k in relevant])
  xyz=pyproj.Transformer.from_crs(2056,4326,always_xy=True,allow_ballpark=False)
  x,y=xyz.transform(*(ij.T*1000+500),errcheck=True)
  bbox=','.join(str(v)for v in [np.floor(min(x)*1000)/1000,np.floor(min(y)*1000)/1000,np.ceil(max(x)*1000)/1000,np.ceil(max(y)*1000)/1000])
  uri=API+'/items?'+urlencode(dict(bbox=bbox,limit=100),safe=',')
  dst=ROOT/f'grid-403-{j}.json'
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
 f='瑞士产品403.json';doc=dict(catalogs=refs,prior=sha(H/'赛道缺口402.json'),script=sha(H/'morat403.py'),items=picked)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':query()
~~~~~

## 早期/采集接续-409/morat404.py

同文位置 后期/morat404.py

原文 SHA-256 cd4007241cd459d9b57f4af9080a071cff655cb056509ccb4bb7d02d6f354c20

~~~~~python
"""Download 31 official swisstopo rasters and validate each before saving any original."""
from morat403 import *
PLAN404='bcd44f00f1970dba41fc568aeb78e68226f287a1ffcd4b8a2b0ee763312d8ed8'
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
 assert sha(H/'瑞士产品403.json')==PLAN404
 q=load(H/'瑞士产品403.json');assert all(sha(ROOT/k)==v['sha']for k,v in q['catalogs'].items()) and len(q['items'])==31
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
 f='瑞士补采404.json';doc=dict(plan=PLAN404,script=sha(H/'morat404.py'),items=rows,attribution='©swisstopo',terms=INFO)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/morat405.py

同文位置 后期/morat405.py

原文 SHA-256 a8ded822e82d3d6cb9ad58d6fe3ffb59d1c99213309ae6d685af364348ed6a9a

~~~~~python
from ch399 import *
a=load(H/'供给查询399.json')['morat'];f=target397(399)/a['file'];assert sha(f)==a['sha']
u='https://www.morat-fribourg.ch/inscriptions/reglement/'
assert u in html.fromstring(f.read_text('utf8')).xpath('//a/@href')
if __name__=='__main__':
 assert not target397(405).exists()
 web.input125=target397
 web.browse134(405,dict(rules=u))
~~~~~

## 早期/采集接续-409/morat406.py

同文位置 后期/morat406.py

原文 SHA-256 63d9a336730ecada7459a0b47eafd512cf3cf393fce578aa2675f3f95ab0cdfe

~~~~~python
"""Verify original vertices and ten metre stations, prepare RouteKit input for issuer GPX."""
from morat404 import *
from lxml import etree
RECEIPT=sha(H/'瑞士补采404.json')
def gather406(points,keys):
 assert sha(H/'瑞士补采404.json')==RECEIPT
 prev=load(H/'瑞士补采404.json')
 assert prev['plan']==PLAN404 and prev['script']==sha(H/'morat404.py')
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
from discover397 import target397
from lxml import html
def prep():
 rr=load(H/'供给查询405.json')['rules'];rul=target397(405)/rr['file'];assert rul.resolve()==rul and sha(rul)==rr['sha']
 def textdoc(f):
  return ' '.join(' '.join(html.fromstring(f.read_text('utf8')).xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
 rule='Courtepin-Fribourg 9,65 km et 26 km pour le Trail Moitié-Moitié'
 assert rule in textdoc(rul)
 for v,pts,f,src in cases():
  k=v['k'];one=k=='CF';xy,name=original(f)
  tr=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
  assert not name and not tr.findall('.//{*}time')and len(tr.findall('.//{*}trkseg'))==1
  assert v in load(H/'赛道缺口402.json')['items']and sha(H/'赛道缺口402.json')==load(H/'瑞士产品403.json')['prior']
  title='Courtepin-Fribourg 9.65 km' if one else 'Trail moitié-moitié'
  a=load(H/f"供给查询{src['n']}.json")['morat']
  page=textdoc(target397(src['n'])/a['file'])
  quote=title+" S'inscrire Date 3 oct. 2027 Départ "+('10h48 Distance 9.65 km Dénivelé + 47 m'if one else '8h40 Distance 26 km Dénivelé + 630 m')
  sport='10h48 - Bloc CR1 / Course'if one else 'Le parcours est un mélange de trail et de course sur route.'
  assert quote in page and sport in page and src['page_sha']==a['sha']
  assert abs(v['km']/(9.65 if one else 26)-1)<.01
  elev,acc=gather406(pts,v['tiles']);assert 0<acc<=2
  print(k,len(xy),v['dense'],len(v['tiles']),acc,flush=True)
  refs=[]
  for key in v['tiles']:
   z=load(H/'瑞士补采404.json')['items'][key];year=z['year']
   desc=f"©swisstopo，swissALTI3D 2 m，LV95 / LN02，{year} 图幅 {key}，官方摘要一致。原始 GPX {len(xy)} 点及 {v['dense']} 个十米内加密站四邻有效。投影操作名义精度 {acc} 米。历史地面模型，不能代表赛时桥面或道路施工后的地形。"
   refs.append(dict(文件=z['name'],来源=z['url'],SHA256=z['sha'],发布机构='swisstopo',产品='swissALTI3D',地区='瑞士',批次=f'{year}-2m-2056',关联依据=desc))
  yield dict(来源类型='赛事原版',来源编号='morat-fribourg-2027-'+k,年份='2027',年份依据='官网关联',年份说明='原文件无内部名称与日期。官网同组下载页列 2027-10-03，规程列同距离。依据为公布路线，未确认赛日实际采用。',赛事或发布机构='Association Morat-Fribourg',组别或线路=title,国家或地区='瑞士',运动类型='公路跑'if one else '越野跑',运动依据='组别页 Course 起跑分区与规程公路开放说明，区别于单列的 Walking 及 Trail。'if one else '组别页明示为越野与公路混合跑，步道 60%、铺装路 40%。',文件=f.name,来源页=src['page'],下载地址=src['url'],已核对=True,SHA256=v['sha'],补充证据=quote+'。官网未列下降，Dénivelé 数字原样记录，不推定计算口径。',证据=[dict(来源=src['page'],页面摘要=src['page_sha'],摘录=quote),dict(来源=src['page'],页面摘要=src['page_sha'],摘录=sport),dict(来源=rr['url'],页面摘要=rr['sha'],摘录=rule)],独立测绘=refs)
def main():
 assert RECEIPT==sys.argv[1] and sha(H/'morat403.py')==load(H/'瑞士产品403.json')['script']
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

## 早期/采集接续-409/more398.py

同文位置 后期/more398.py

原文 SHA-256 33ace3b3e48117cb8c67ea0bba3b426cbeaba00d472c893fc61104e789de9328

~~~~~python
"""Short / fringe trails chosen by coverage alone. Reuse indexed French source catalogs."""
from batch214 import *
from discover397 import target397
from common87 import index87,registry87
def select():
 src=index87('路线来源',139)
 keys={r['来源编号']for r in src};urls={r.get('下载地址')for r in src}
 for f in H.glob('候选*.json'):
  data=load(f)
  if isinstance(data,dict):
   for r in data.get('routes',[]):
    if isinstance(r,dict):keys.add(r.get('key'));urls.add(r.get('link'))
 pool=[]
 for n in [28,44,102]:
  a,t,h=doc214(n)
  for r in load(H/f'起点筛查133_{n}.json'):
   if r['key']in keys or r['link']in urls or not (r['length']<10000 and r['distance']>=1600 or r['length']<=12500 and r['distance']>5050):continue
   z=t[r['id']];u=r['link']
   assert r['key']==PREFIX[n]+str(z['id'])and r['sport']==z['practice']and str(r['sport'])in a['sports']and z['name']['fr'].strip()==r['title']
   assert z['gpx']==u and z['departure_geom']==r['point']and z['length_2d']==r['length']and not exclusion68(np.asarray([r['point']])).any()
   assert re.fullmatch('https://'+re.escape(h)+'/api/(fr|en)/treks/'+str(r['id'])+'/[a-z0-9_-]{1,63}[.]gpx',u)
   pool.append(dict(r,source398=n))
 out=[]
 for r in sorted(pool,key=lambda t:(t['length']>=10000,-t['distance'],t['key'])):
  if any(np.linalg.norm((np.array(v['point'])-r['point'])*[79,111])<6 for v in out):continue
  out.append(r)
  if len(out)==16:break
 return out
def main():
 a=select();f=H/'新区域边缘398.json'
 print([(x['key'],round(x['length']))for x in a],flush=True)
 rec=dict(script=sha(H/'more398.py'),routes=a)
 if not f.exists():write(f.name,rec)
 assert load(f)==rec;print(sha(f),flush=True)
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(f)
  g=target397(398);assert not g.exists()
  download(g,{r['link']:r['key']+'.gpx'for r in a},4.)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-409/receipt407.py

同文位置 后期/receipt407.py

原文 SHA-256 cdd91461aa8415fa06c5222a6533a331f6e3562dd67ed2fe5dfc0c1adff1ba4f

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from discover397 import target397
def source407(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={398:14,401:2}[number]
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
  k=q['来源编号'];group='morat' if number==401 else ('CEV'if k.startswith('CEV')else 'SBU'if k.startswith('SBU')else'GCA')
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt407.py'))
 dest=H/f'新增核查407_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source407(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-409/recover398.py

同文位置 后期/recover398.py

原文 SHA-256 8185ceb378edaf9618fe534cbb4ce8d80808e79c5c5a466e516ef9af6b0e09fd

~~~~~python
"""Only re-check the unresolved IGN response, preserve status and raster diagnostics without treating invalid pixels as measurements."""
from survey398 import *
def diagnostic():
 (tag,n,u,g),=plan398()
 assert tag=='63_937'and n==398 and u==url108(tag)and not g.exists()
 verify=[json.loads(r)for r in (H/'格网取回398a.jsonl').read_text('utf8').splitlines() if json.loads(r)['tile']==tag]
 assert len(verify)==2 and all(r['origin']==u and r['error']=='AssertionError'for r in verify)
 s=requests.Session();s.auth=lambda r:r
 r=s.get('https://data.geopf.fr/robots.txt',timeout=(12,30),allow_redirects=False)
 assert r.status_code in (200,404)
 robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 else [])
 assert robot.can_fetch('*',u)
 time.sleep(max(5,robot.crawl_delay('*')or 0))
 out=dict(tile=tag,origin=u,script=sha(H/'recover398.py'))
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
    v,=[r for r in load(H/'法国核验398.json')['accepted']if tag in r['tiles']]
    assert v['key']=='49418'
    f=file(G,'49418.gpx');assert sha(f)==v['raw']
    a,km=lib.points(f);tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
    raw=[(float(q.attrib['lon']),float(q.attrib['lat']))for q in tr.findall('.//{*}trkpt')]
    def mask(i,j):
     if f'{i}_{j}'!=tag:return np.zeros((512,512))
     return np.where(mn.reshape(512,512),0.,np.nan)
    errs=lib.raster(np.vstack((raw,a)),'FR',mask)
    out['route_missing']=int((~np.isfinite(errs)).sum())
   else:
    with g.open('xb')as stream:stream.write(body)
    assert sha(g)==out['sha'];out['verified']=True
  elif resp.status_code==200 and len(body)<4000 and b'Exception'in body:
   out.update(serviceException=True)
 write('单格核对398.json',out)
 print({k:v for k,v in out.items()if k not in ['origin','script','sha']})
if __name__=='__main__':diagnostic()
~~~~~

## 早期/采集接续-409/space407.py

同文位置 后期/space407.py

原文 SHA-256 12261cfa8c0f124cdca420615f3549b9f683aae96cb83e95565629c718a2b222

~~~~~python
"""A conservative eligibility map for two new development batches. Geometry only."""
from receipt407 import *
from windows68 import cart,code68,cKDTree
def profiles407(r):
 f=S.locate(r['path']);assert f.resolve()==f and sha(f)==r['raw']
 seg,=lib.single.segments(f)
 p,km=lib.points(f)
 assert len(p)==r['samples']and abs(r['km']-km)<1e-7 and not exclusion68(p).any()
 return p,km,seg
def build(left,right):
 inputs={};rows={}
 for n,key in [(398,left),(401,right)]:
  f=H/f'新增核查407_{n}.json';assert sha(f)==key
  rec=load(f);assert rec['code']==sha(H/'receipt407.py') and rec['library']==ROOT87
  inputs[f.name]=key;rows.update(rec['rows'])
 assert len(rows)==16
 spec,pt,skip=layout224()
 old=spec['rows'];xyz=[cart(v)for v in pt];g1=[set(code68(q))for q in xyz];g2=[set(lib.cells16(q))for q in pt]
 pool=defaultdict(list)
 for k,v in rows.items():
  assert k not in {q['key']for q in old}
  p,_,seg=profiles407(v);pool[v['family']].extend([p,seg])
 cloud={k:np.vstack(z)for k,z in pool.items()}
 source={'CEV':{'塞文'},'SBU':{'锡斯特龙和比埃什'},'GCA':{'大考斯','大考斯新增','PNRGCA'},'morat':set()}
 blocked={};extra={};nearest={}
 for k,p in cloud.items():
  x=cart(p);ind=cKDTree(x);ll=set(lib.cells16(p));mesh=set(code68(x))
  allgap=[float(np.min(ind.query(y,distance_upper_bound=500000.)[0]))for y in xyz]
  nearest[k]=min(allgap)
  group={old[i]['group']for i in range(len(old)) if old[i]['source']in source[k]or allgap[i]<=5100. or g1[i]&mesh or g2[i]&ll or (k=='morat'and 'morat'in old[i]['key'].lower())}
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
 out=dict(rows=rows,design=sha(H/'设计407.md'),code=sha(H/'space407.py'),space=SPACE140,inputs=inputs,eligibility=allowed)
 f=H/'空间登记407.json'
 if not f.exists():write(f.name,out)
 assert load(f)==out
 print(sha(f))
if __name__=='__main__':build(*sys.argv[1:])
~~~~~

## 早期/采集接续-409/survey398.py

同文位置 后期/survey398.py

原文 SHA-256 e30963558b7d91ba7121071828e517444ad6c6131cd3953bbef8c7f5602603f7

~~~~~python
"""Read only candidate geometries. Public index files are the sole origin of the routes."""
from more398 import *
import rasters214 as engine
from rasters214 import validate108,url108
from lxml import etree as xml
KEY398='65295ae92ab144afa7240b22f2b3cba6f3bb484fa4302d3caad933a3c9f459a1'
G=target397(398)
def plan398():
 f=H/'新区域边缘398.json';assert sha(f)==KEY398 and sha(H/'more398.py')==load(f)['script']
 pool=registry87(139);seen={r['SHA256']for r in index87('路线分类',139)}
 ok=[];bad=[];alltiles=set()
 for r in load(f)['routes']:
  k=r['key'];a,t,h=doc214(r['source398']);v=t[r['id']]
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
  todo.append((key,398,url,dest))
 print('original',len(ok),'excluded',bad,'short',sum(x['km']<10 for x in ok),'registered',len(reused),'tiles',len(alltiles),'missing',len(todo),flush=True)
 assert ok and len(ok)<=14
 rec=dict(accepted=ok,excluded=bad,prior=reused,source=KEY398,code=sha(H/'survey398.py'),engine=sha(H/'rasters214.py'))
 dst=H/'法国核验398.json'
 if '--plan'in sys.argv and not dst.exists():write(dst.name,rec)
 if dst.exists():assert load(dst)==rec;print(sha(dst),flush=True)
 return todo
if __name__=='__main__':
 todo=plan398()
 if '--get'in sys.argv:
  assert sys.argv[1]==sha(H/'法国核验398.json')
  engine.plan108=lambda nums:todo
  engine.run108([398],'398a')
~~~~~

## 早期/采集接续-409/verify398.py

同文位置 后期/verify398.py

原文 SHA-256 85d7d274afee55877575698709f354c05bd2298871eddbbc746585f55048f5cc

~~~~~python
"""Exact response match, with any invalid pixel masked when sampling. Never edit the original."""
from survey398 import *
def main():
 f=H/'单格核对398.json';d=load(f);assert d['tile']=='63_937'and d['route_missing']==0 and d['invalid']and d['origin']==url108('63_937')
 dst=file(G,'rgealti_512_63_937.bin')
 assert not dst.exists()
 s=requests.Session();s.auth=lambda x:x
 r=s.get('https://data.geopf.fr/robots.txt',timeout=(12,33),allow_redirects=False);assert r.status_code in (200,404)
 bot=rp.RobotFileParser();bot.parse(r.text.splitlines()if r.status_code==200 else []);assert bot.can_fetch('*',d['origin'])
 time.sleep(max(5.,bot.crawl_delay('*')or 0))
 with s.get(d['origin'],timeout=(20,120),stream=True,allow_redirects=False)as response:
  assert response.status_code==200 and response.headers.get('Content-Type')==d['mime']
  body=response.raw.read(1048577,decode_content=True);assert len(body)==1048576 and hashlib.sha256(body).hexdigest()==d['sha']
 z=np.frombuffer(body,'<f4');bad=~(np.isfinite(z)&(z>-500)&(z<5000))
 print(int(bad.sum()),z[bad].min(),z[bad].max(),flush=True)
 assert bad.sum()==134
 assert np.all(z[bad]<=-500)
 with dst.open('xb')as fp:fp.write(body)
 assert sha(dst)==d['sha']
 with (H/'格网取回398b.jsonl').open('x',encoding='utf8')as w:w.write(json.dumps(dict(origin=d['origin'],tile=d['tile'],sha=sha(dst),source=sha(f),code=sha(H/'verify398.py'),offroute=134))+'\n')
 print(sha(dst))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-419/ch410.py

同文位置 后期/ch410.py

原文 SHA-256 8f9b1c9ce185aec5b83576bede4567982c4baedc5e808af0055c3563cd9f3c52

~~~~~python
from ch399 import *
opts410={410:'parcours-17-17-km',411:'parcours-mini',412:'parcours-walking',413:'course-des-temeraires'}
def pages410(n):
 a=load(H/'供给查询397.json')['morat'];f=target397(397)/a['file'];assert f.resolve()==f and sha(f)==a['sha']
 u=urljoin(a['url'],'/courses/'+opts410[n]+'/');g=html.fromstring(f.read_text('utf8'))
 assert u in {urljoin(a['url'],v)for v in g.xpath('//a/@href')}
 return {'morat':u}
if __name__=='__main__':
 web.input125=target397
 for n in opts410:
  assert not target397(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,pages410(n))
  if n<413:time.sleep(6)
~~~~~

## 早期/采集接续-419/checkpoint419.py

同文位置 后期/checkpoint419.py

原文 SHA-256 2ee35b7352c935c5db2dd04d0064e625895257cf2ce5e3be94b1a8641bfeff14

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-409'
dest=d/'采集接续-419'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单409.json'
 assert h(prior)=='ea29a28a38a6dd3713aa5d7ab7f81889bbca028c200b25d86463d5a7ba736d77'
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
 for k in ['采集接续419.md','checkpoint419.py']:add(k)
 for k in """ch410.py morat414.py morat415.py morat416.py morat417.py morat418.py receipt419.py""".split():add(k)
 for n in range(410,414):add(f'供给查询{n}.json')
 for key,pin in [('赛道缺口415.json','3fc645e8201c3d78b02b173bd4b787b473accf4e1cd4c4d3a1dbc9f0f909be6c'),('瑞士产品416.json','73e6f10151e9e4cea9466d7efdeeb080113d6bf0224b8b85927ac4c2658a25f5'),('瑞士补采417.json','b3fc6e4e7014736ad6ea21543c1393af2453c9b41d378daf52278a6a627e7d1d'),('新增核查419_414.json','078b0ed9a8c3ba27de9019dfcc53a0c3c9c84872b0c2a34985d0f4f448aaae0a')]:add(key,pin)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续419.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=142,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单419.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单419.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-419/morat414.py

同文位置 后期/morat414.py

原文 SHA-256 cb5ecab88b1af0d3cb3822be840f52d0800c37600ac7162275ad9e64fce36e37

~~~~~python
from ch410 import *
from fetch40 import download
from common87 import index87
G=target397(414)
def evidence414(i):
 a=load(H/f'供给查询{i}.json')['morat'];f=target397(i)/a['file']
 assert a['url']==pages410(i)['morat']and f.resolve()==f and sha(f)==a['sha']
 g=html.fromstring(f.read_text('utf8'))
 z=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
 return a,z,g.xpath('//a/@href')
def items414():
 name='Morat-Fribourg_gpx_data.gpx';u='https://www.morat-fribourg.ch/gpx/'+name
 assert u not in {v.get('下载地址')for v in index87('路线来源',141)}
 a,z,links=evidence414(410);b,s,others=evidence414(412)
 assert u in links and u in others and "Distance 17.17 km Dénivelé + 388 m"in z and "Distance 17.17 / 9.65 km Dénivelé +162 /+47 m"in s and '3 oct. 2027'in z and '3 oct. 2027'in s
 yield 'MF',410,name,u,a,z
if __name__=='__main__':
 rows=list(items414());assert len(rows)==1 and not G.exists()
 download(G,{u:name for k,n,name,u,x,z in rows},5.)
~~~~~

## 早期/采集接续-419/morat415.py

同文位置 后期/morat415.py

原文 SHA-256 b801a01345ae30a8730525baa810c0bf25ef1cff5acdaf856ae28761c52f1945

~~~~~python
"""Identify a minimal set of missing public Swiss grid cells. No external access."""
from ch358 import *
from morat414 import items414,G
from sce372 import original
ROOT=G
def cases():
 hashes={q['SHA256']for q in index87('路线分类',141)}
 stock={Path(v['路径']).name.split('_')[2]:v['SHA256']for v in index87('资源',141)if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 for k,n,name,u,x,text in items414():
  f=ROOT/name;assert f.resolve()==f and sha(f)not in hashes
  raw,title=original(f);assert title is None
  r=dict(url=u,page=x['url'],page_sha=x['sha'],key=k,name=name,n=n)
  xy=raw;dm=lib.single.dist(xy)
  km=dm[-1]/1000;assert 17<km<17.5 and 598<np.max(np.diff(dm))<599 and (np.diff(dm)>500).sum()==1
  t=np.linspace(0,dm[-1],math.ceil(dm[-1]/10)+1);dense=np.column_stack([np.interp(t,dm,q)for q in xy.T]);pts=np.vstack([xy,dense])
  assert not exclusion68(pts).any()
  x,y=tr.transform(*pts.T,errcheck=True)
  keys=sorted({f'{a}-{b}'for di in [0,1]for dj in [0,1]for a,b in zip((np.floor(x/2-.5).astype(int)+di)//500,(np.floor(y/2-.5).astype(int)+dj)//500)})
  assert all(2480<int(v.split('-')[0])<2850 and 1070<int(v.split('-')[1])<1305 for v in keys)
  yield dict(k=k,km=km,sha=sha(f),points=len(raw),details=r,dense=len(dense),stepmax=float(max(np.diff(dm))),tiles=keys,missing=sorted(set(keys)-set(stock)),status="diagnostic_only_gap_gt_500m",stage=141),pts,f,r
def main():
 a=[q for q,*_ in cases()];print(a)
 f='赛道缺口415.json';doc=dict(proof=sha(H/'morat414.py'),code=sha(H/'morat415.py'),items=a)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-419/morat416.py

同文位置 后期/morat416.py

原文 SHA-256 0af87ed63a2f5524484fcce7c1a748b9cd262cd2b973dea69ae811bf7616360e

~~~~~python
"""Missing Swiss grid cells on two public race routes. ©swisstopo."""
from morat415 import *
def query():
 fixed356()
 a=H/'赛道缺口415.json';assert sha(a)=='3fc645e8201c3d78b02b173bd4b787b473accf4e1cd4c4d3a1dbc9f0f909be6c'and sha(H/'morat415.py')==load(a)['code']
 r=dict(missing=sorted(set().union(*(set(x['missing'])for x in load(a)['items']))))
 assert len(r['missing'])==5
 from morat401 import G as previous
 rec=load(H/'瑞士产品403.json')
 assert sha(H/'瑞士产品403.json')=='bcd44f00f1970dba41fc568aeb78e68226f287a1ffcd4b8a2b0ee763312d8ed8'
 tiles0={};refs={}
 for fn,proof in rec['catalogs'].items():
  f=previous/fn;assert f.resolve()==f and sha(f)==proof['sha']
  refs[fn]=proof
  for v in load(f)['features']:
   if v['id'].split('_')[-1]in r['missing']:tiles0[v['id']]=v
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
 f='瑞士产品416.json';doc=dict(catalogs=refs,prior=sha(H/'赛道缺口415.json'),script=sha(H/'morat416.py'),items=picked)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':query()
~~~~~

## 早期/采集接续-419/morat417.py

同文位置 后期/morat417.py

原文 SHA-256 4627ac86706e649521c29033bf10d5e46b558337795719e711d4ae20209df564

~~~~~python
"""Download 5 official swisstopo rasters and validate each before saving any original."""
from morat416 import *
from morat401 import G as previous
PLAN404='73e6f10151e9e4cea9466d7efdeeb080113d6bf0224b8b85927ac4c2658a25f5'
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
 assert sha(H/'瑞士产品416.json')==PLAN404
 q=load(H/'瑞士产品416.json');assert all(sha(previous/k)==v['sha']for k,v in q['catalogs'].items()) and len(q['items'])==5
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
 f='瑞士补采417.json';doc=dict(plan=PLAN404,script=sha(H/'morat417.py'),items=rows,attribution='©swisstopo',terms=INFO)
 if not(H/f).exists():write(f,doc)
 assert load(H/f)==doc;print(sha(H/f))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-419/morat418.py

同文位置 后期/morat418.py

原文 SHA-256 afd2ab429c9354e7153dbd80132b980e5891881bebd5dc15a216c04bfde022e3

~~~~~python
"""Public raw data only. The long gap disqualifies this line from the training pipeline."""
from morat417 import *
from morat414 import evidence414
from lxml import etree
RECEIPT='b3fc6e4e7014736ad6ea21543c1393af2453c9b41d378daf52278a6a627e7d1d'
def grid418(keys):
 assert sha(H/'瑞士补采417.json')==RECEIPT
 prev=load(H/'瑞士补采417.json')
 assert prev['plan']==PLAN404 and prev['script']==sha(H/'morat417.py')
 stock={Path(v['路径']).name.split('_')[2]:v for v in index87('资源',141)if v.get('产品')=='swissALTI3D'and v['路径'].endswith('_2_2056_5728.tif')}
 assert set(keys)-set(stock)==set(prev['items'])
 tiles={};refs=[]
 for key in keys:
  x,y=map(int,key.split('-'))
  reason=f"©swisstopo，swissALTI3D 2 m，LV95 / LN02，2021 图幅 {key}。原版 421 个顶点与 1725 个十米内等距站四邻均有效。单段最大点距 598.51 米，长间隔内仅核对直线覆盖，无法确认实际赛道经过位置。"
  if key in stock:
   entry=stock[key];f=S.locate(entry['路径']);assert sha(f)==entry['SHA256'] and 'swissalti3d_2021_'in f.name
   refs.append(dict(资源路径=entry['路径'],关联依据=reason))
  else:
   z=prev['items'][key];f=ROOT/z['name'];assert f.resolve()==f and z['year']==2021 and sha(f)==z['sha']
   refs.append(dict(文件=z['name'],来源=z['url'],SHA256=z['sha'],发布机构='swisstopo',产品='swissALTI3D',地区='瑞士',批次='2021-2m-2056',关联依据=reason))
  with Image.open(f)as im:
   assert im.mode=='F' and im.size==(500,500)and im.tag_v2[33550][:2]==(2.,2.)and 2056 in im.tag_v2[34735]and im.tag_v2[33922][3:5]==(1000*x,1000*(y+1))
   tiles[x,y]=np.asarray(im)
 return tiles,refs
def gather418(points,tiles):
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
from discover397 import target397
from lxml import html
def prep():
 rr=load(H/'供给查询405.json')['rules'];rul=target397(405)/rr['file'];assert rul.resolve()==rul and sha(rul)==rr['sha']
 rule='Les distances sont de 17,17 km pour la Morat-Fribourg'
 assert rule in ' '.join(' '.join(html.fromstring(rul.read_text('utf8')).xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
 (v,pts,f,src),=list(cases())
 xy,name=original(f);tr=etree.fromstring(f.read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 assert not name and not tr.findall('.//{*}time')and len(tr.findall('.//{*}trkseg'))==1
 assert [v]==load(H/'赛道缺口415.json')['items']and sha(H/'赛道缺口415.json')==load(H/'瑞士产品416.json')['prior']
 a,page,_=evidence414(410);b,walk,_=evidence414(412)
 quote="Morat-Fribourg 17.17 km S'inscrire Date 3 oct. 2027 Départ 9h00 Distance 17.17 km Dénivelé + 388 m"
 context="Départ : Morat – Hauptgasse (453 m.) Courtepin – Rue de l’Industrie (568 m.) Arrivée : Fribourg – Place Georges Python (615 m.) Dénivellation Morat-Fribourg : +388m / -176m / total +162m Dénivellation Courtepin-Fribourg : total + 47m"
 assert quote in page and context in walk and src['page_sha']==a['sha']and len(xy)==421 and v['dense']==1725 and len(v['tiles'])==23
 tiles,refs=grid418(v['tiles']);elev,acc=gather418(pts,tiles)
 assert 0<acc<=2 and abs(elev[0]-elev[len(xy)])<1e-7 and abs(elev[len(xy)-1]-elev[-1])<1e-7
 print(len(tiles),elev[0],elev[-1],elev[-1]-elev[0],flush=True)
 return dict(来源类型='赛事原版',来源编号='morat-fribourg-2027-MF',年份='2027',年份依据='官网关联',年份说明='原件无日期和名称。官网同组下载页列 2027-10-03，规程列同距离，未确认赛日实际采用。',赛事或发布机构='Association Morat-Fribourg',组别或线路='Morat-Fribourg 17.17 km',国家或地区='瑞士',运动类型='公路跑',运动依据='组别页 92ème Course Morat-Fribourg 与规程分列的公路竞跑。Walking 共用下载地址，这里仅收录一份。',文件=f.name,来源页=src['page'],下载地址=src['url'],已核对=True,SHA256=v['sha'],补充证据='官网跑步组 +388 米。同一 GPX 的 Walking 页列升 388、降 176、总计 +162 米。起终点 453 至 615 米净升 162，与 388−176=212 相差 50 米，保留矛盾。原件最大点距 598.51 米，超过高程研究 500 米限制，只作原件与公告核查。',证据=[dict(来源=a['url'],页面摘要=a['sha'],摘录=quote),dict(来源=b['url'],页面摘要=b['sha'],摘录=context),dict(来源=rr['url'],页面摘要=rr['sha'],摘录=rule)],独立测绘=refs)
def main():
 assert RECEIPT==sys.argv[1] and sha(H/'morat416.py')==load(H/'瑞士产品416.json')['script']
 items=[prep()]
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

## 早期/采集接续-419/receipt419.py

同文位置 后期/receipt419.py

原文 SHA-256 d8391bda65e03088ce4784eeea9075a60c5f042d6178d43e988d2ab4bdf1763d

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from discover397 import target397
def source419(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={414:1}[number]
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
  assert original.shape==(421,2)
  try:lib.points(path)
  except ValueError as e:assert '500' in str(e)
  else:raise AssertionError('expected gap exclusion')
  d=lib.single.dist(original);assert 598<np.max(np.diff(d))<599
  km=float(d[-1]/1000);p=original
  assert not exclusion68(original).any()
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
  k=q['来源编号'];group='morat' if number==414 else ('CEV'if k.startswith('CEV')else 'SBU'if k.startswith('SBU')else'GCA')
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),status='excluded_gap_gt_500m',samples=0,path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt419.py'))
 dest=H/f'新增核查419_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source419(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-435/audit432.py

同文位置 后期/audit432.py

原文 SHA-256 6006e83f09a858ed9b4bfdbf7ddcbefdb3f89f7ae356e3183d05e9d9e6174d04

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
 m=unpack('外部计量432.json',key);check('grade432.py',m['code'])
 src=unpack('新线双源431.json',m['lock']);reg=unpack('新线登记431.json',src['reg'])
 loc=unpack('空间登记430.json',reg['space'])
 check('设计430.md',loc['design']);check('space430.py',loc['code'])
 assert len(loc['rows'])==2 and m['comparison']==2 and not m['formal']
 seen=set()
 for k,v in loc['inputs'].items():
  info=unpack(k,v);assert info['stage'] ==143;check('receipt430.py',info['code'])
  for lab,x in info['rows'].items():
   assert loc['rows'][lab]==x and x['raw']not in seen
   seen.add(x['raw'])
   assert len(x['surface'])>0 and {z['类别']for z in x['dem'].values()}=={'JAXA','NASA'}
 assert len(seen)==2
 entry=loc['eligibility']['SWT'];folds=entry['eligible']
 assert len(set(folds))==len(folds) and set(folds)<=set(range(10)) and len(folds)>=3
 assert entry['gap']>0 and all(i>=0 for i in folds)
 count=2*(1+12*len(folds))
 refs={(v['key'],v['scale']):v for v in read('外部测绘432.csv')};assert len(refs)==6
 obs=read('外部逐次432.csv');assert len(obs)==2*count
 err=0.;calls=0
 for lab in ('JAXA','NASA'):
  with np.load(P/(lab+'新线剖面431.npz'),allow_pickle=False)as a:
   assert len(a.files)==count
   for r in obs:
    if r['lab']!=lab:continue
    k=r['key'];tag=r['tag'];ref=refs[k,'80'];q=loc['rows'][k]
    assert q['family']=='SWT'
    if tag!='S':
     arm,index,seed=tag.split('_');assert arm in ('C','T','R','L')and int(index)in folds and int(seed)in (4231,4321,4379)
    y=a[k+'_'+tag];d=np.diff(y);pair=np.array([sum(d[d>0]),-sum(d[d<0])])
    truth=np.array([float(ref['up']),float(ref['down'])]);pct=max(abs(pair-truth))/truth.mean()*100
    assert np.isfinite(y).all()
    err=max(err,abs(pair[0]-float(r['up'])),abs(pair[1]-float(r['down'])),abs(pct-float(r['pct'])),abs(sum(np.hypot(d,q['km']*1000/len(d)))-float(r['d3'])))
    if tag.startswith('C'):calls+=1
 for r in read('外部汇总432.csv'):
  by={v['tag']:v for v in obs if v['key']==r['key'] and v['lab']==r['lab']}
  a=[v for v in by.values()if v['method']==r['method']]
  for x in ('pct','up','down','km2','km3','profile'):
   err=max(err,abs(np.median([float(v[x])for v in a])-float(r[x])))
  if r['method']=='C':
   assert all(abs(float(r['med'+s])-np.median([float(t['pct'])for t in a if t['tag'].endswith(s)]))<1e-8 for s in ['4231','4321','4379'])
   assert int(r['both'])==sum(all(float(v[m])<float(by[t+v['tag'][1:]][m])for t in 'RL'for m in ('pct','profile'))for v in a)
 assert err<1.e-6 and calls==12*len(folds)
 print(432,len(obs),calls,err)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/audit434.py

同文位置 后期/audit434.py

原文 SHA-256 3100eec54d86e36c120730de110db0ce4ce9c40142e21d7accc59408c8ddebf5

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
def main(h):
 result=unpack('瑞士复核434.json',h);check('grade434.py',result['script'])
 blob=unpack('瑞士实源433.json',result['lock']);check('grid433.py',blob['script']);check('设计433.md',blob['design'])
 f=P.parent/'1.5.0研究-15'/'development40.npz'
 if not f.exists():f=Path('<local-path>')
 assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==result['old']
 data={v['sid']:v for v in read('瑞士匹配433.csv')}
 assert len(data)==result['coverage']==18 and len(blob['sources'])==385 and not blob['eligible']
 passed=0;peak=0;count=0
 with np.load(f,allow_pickle=False)as old,np.load(P/'瑞士实源433.npz',allow_pickle=False)as grids:
  assert set(grids.files)==set(data)
  for q in read('瑞士复算434.csv'):
   sid=q['sid'];r=data.pop(sid);count+=1
   assert r['key']==q['key']and r['i']==q['i'] and r['missing']=='0'
   assert all(k in blob['sources']for k in r['used'].split(','))
   assert np.isfinite(grids[sid]).all()and len(grids[sid])==int(r['stations'])
   if int(q['i'])<0:
    k=q['key']+'/'+q['nearest']
    assert blob['pairs'][k]==[float(q['shared']),float(q['back'])]
    continue
   y=old['z'+q['i']];g=np.diff(y)
   u,d=math.fsum(g[g>0]),-math.fsum(g[g<0])
   arc=math.fsum(np.hypot(g,float(q['km'])*1000/len(g)))
   e=max(abs(u-float(q['up'])),abs(d-float(q['down'])))
   m=abs(arc-float(q['d3']))
   peak=max(peak,abs(u-float(q['up0'])),abs(d-float(q['down0'])),abs(e-float(q['err'])),abs(m-float(q['d3err'])))
   ok=int(e<=.1 and m<1 and float(q['mae'])<.1)
   assert int(q['same'])==ok;passed+=ok
 assert not data and peak<1e-7 and passed==result['matched']
 print(count,passed,peak)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/audit435.py

同文位置 后期/audit435.py

原文 SHA-256 8f6da7eb8d81fd8455e649e4d6a33e421e77af2044b385879192abfce1824af6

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
def main(pin):
 reg=unpack('重叠核查435.json',pin);check('site435.py',reg['script']);check('设计435.md',reg['design'])
 prev=unpack('外部计量432.json',reg['source'])
 raw={(q['key'],q['lab'],q['tag']):q for q in read('外部逐次432.csv')}
 gold={q['key']:(float(q['up'])+float(q['down']))*.5 for q in read('外部测绘432.csv')if q['scale']=='80'}
 pieces={(q['key'],int(q['group'])):q for q in read('重叠组别435.csv')}
 rows=read('重叠逐次435.csv');peak=0
 for a in rows:
  k=a['key'];src=raw.pop((k,a['source'],a['tag']));total=0.
  for j in range(3):
   q=pieces[k,j];v=(float(q['up'])+float(q['down']))/2
   part=int(a['over'])*float(q['km'])*float(a['rate'+str(j)])-.06*v
   peak=max(peak,abs(part-float(a['part'+str(j)])));total+=part
  err=(float(src['pct'])-6)*gold[k]/100
  peak=max(peak,abs(total+float(a['net'])-float(a['excess'])),abs(err-float(a['excess'])))
  ok=err>0 and int(a['over'])>0 and float(a['part2'])>.5*err and float(a['rate2'])>float(a['rate0'])
  assert int(a['hit'])==int(ok)
 assert not raw and len(rows)==484
 for row in read('重叠分解435.csv'):
  group=[r for r in rows if all(r[c]==row[c]for c in ['source','key','model'])]
  assert len(group)==int(row['n'])and int(row['hits'])==sum(int(v['hit'])for v in group)
  for c in ['net','excess','part0','part1','part2','rate0','rate1','rate2']:
   peak=max(peak,abs(float(row[c])-np.median([float(v[c])for v in group])))
 assert peak<1e-7
 print('435',len(rows),peak)
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/ch421.py

同文位置 后期/ch421.py

原文 SHA-256 53af6ba7b323d7235f05e929d3c2c13636cfb1574ae7e8443285627d08223087

~~~~~python
from ch410 import *
opts421={421:{'canyon':'/pages/16k','geneve':'/le-5-km-by-always'},422:{'canyon':'/pages/swt','geneve':'/10-km'},423:{'canyon':'/pages/31k','geneve':'/marathon'}}
def root421(n):
 assert 421<=n<=450
 dst=T/f'terrain-20261227-{n}'
 assert dst.parent==T and dst.resolve()==dst and not dst.is_junction()
 return dst
def find421(n):
 links={}
 for key,fragment in opts421[n].items():
  a=load(H/'供给查询420.json')[key];f=target397(420)/a['file'];assert f.resolve()==f and sha(f)==a['sha']
  u=urljoin(a['url'],fragment);g=html.fromstring(f.read_text('utf8'))
  assert u in {urljoin(a['url'],v)for v in g.xpath('//a/@href')}
  links[key]=u
 return links
if __name__=='__main__':
 web.input125=root421
 for n in opts421:
  assert not root421(n).exists()and not(H/f'供给查询{n}.json').exists()
  web.browse134(n,find421(n))
  if n<423:time.sleep(5)
~~~~~

## 早期/采集接续-435/checkpoint435.py

同文位置 后期/checkpoint435.py

原文 SHA-256 5b9944d6eea838801c9eca2f2e98489629c8c91bc38cda52b0df2b73596e350a

~~~~~python
"""Pin verified receipts only. Never snapshot transient GPX, rasters, partial requests or source responses."""
from pathlib import Path
import hashlib,json,sys,shutil,re
p=Path(__file__).resolve().parent
d=Path('<local-path>')
old=d/'采集接续-419'
dest=d/'采集接续-435'
def h(f):
 assert f.resolve()==f and f.is_file()
 with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def run():
 assert __debug__ and dest.resolve()==dest and not dest.exists()
 prior=old/'接续清单419.json'
 assert h(prior)=='a5788f7af965e48809607c8e08e237a1429b649af1923095b40748fad62f2d2e'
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
 for k in ['采集接续435.md','checkpoint435.py']:add(k)
 for k in """leads420.py ch421.py gva424.py swt425.py swtread425.py swt426.py swt427.py swt428.py swt429.py 设计430.md receipt430.py space430.py forward431.py grade432.py audit432.py 新线登记431.json swiss433.py 设计433.md grid433.py grade434.py audit434.py 设计435.md site435.py audit435.py""".split():add(k)
 for n in range(420,424):add(f'供给查询{n}.json')
 for key,pin in [('赛道缺口426.json','5c2acd28979f7b7ed038cbfdbb9a026de34c0a0b28bea3206969453a46698875'),('瑞士产品427.json','56242a74140611b6a2978108422606b5313bca9208485ecbeef0fbfd65ace290'),('瑞士补采428.json','b8944e07160d4f4ad85764162a27909f7fe4ebf4335b0f474b56308a46aca044'),('新增核查430_424.json','a8e91da3c25e0ee3b76163d26c023c146b84b408d44fa7daef1f0014a660ac69'),('空间登记430.json','b364e1f9f5a5e311cb42d604c800d28c13560070c2090d9b9525d17baab50186'),('新线双源431.json','b613d23e069959fe47fc8049c3b0c2a7cda50ff3d28056a431c9a62ff0695a04'),('外部计量432.json','6adc069b03b814d176fcf6ed86706f785ae8aaa8d7d8459b4290e7b0b3cd8d90'),('瑞士实源433.json','42e7a851a45bb9d6cc723f1ed3dfa437b8664ce6efa951cb506f113b73636d62'),('瑞士复核434.json','822b3c8535afae6a2f1f54039123f27ae8cf37d66938829c330a025909b14eec'),('重叠核查435.json','9c8a3d9a9fcdbafbef4d79a068ff9c8ebce1857436be7348d0e5d7ffc168b2c6')]:
  add(key,pin)
  for f,h0 in read(p/key).get('files',{}).items():add(f,h0)
 for k,v in read(p/'新线登记431.json')['code'].items():add(k,v)
 job={}
 for ref in re.findall(r'\]\(([^)]+)\)',(p/'采集接续435.md').read_text('utf8')):
  assert ref.startswith('https://')or ref in items or (dest/ref).resolve().is_relative_to(d)and (dest/ref).resolve().is_file(),ref
 doc=dict(schema='1.0.0',through=143,prior=h(prior),files=items,old=existing,pending=job)
 body=json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=1).encode('utf8');key=hashlib.sha256(body).hexdigest()
 print(len(items),len(existing),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dest.mkdir()
 for k,v in items.items():
  assert (dest/k).resolve().parent==dest and (p/k).resolve().parent==p
  with (p/k).open('rb')as src,(dest/k).open('xb')as out:shutil.copyfileobj(src,out)
  assert h(dest/k)==v
 with (dest/'接续清单435.json').open('xb')as out:out.write(body)
 assert h(dest/'接续清单435.json')==key
 print('verified')
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-435/forward431.py

同文位置 后期/forward431.py

原文 SHA-256 1354a2eee61da39e210952c682ce39c6cc20748b87384b324233eaebe5c7ac0b

~~~~~python
"""Freeze new public validation profiles with separate DEMs and the exact same eligible folds."""
from space430 import *
from forward287 import curve287,prep287
from forward225 import prep225,predict224
from forward229 import prep229
from forward275 import prep275,E,LAB142,S141,totals66,tv224,prior224,T274
L431='44bd2f138c5c88b595134a796e2847791968fcf0d228fb538e6633d2472f880f'
R431='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
def main(h):
 f=H/'空间登记430.json';assert sha(f)==h
 a=load(f);assert a['design']==sha(H/'设计430.md') and a['code']==sha(H/'space430.py')
 t,s=prep225(T274);l,b=prep229(L431);r,c=prep275(R431);assert s==b==c and a['space']==SPACE140
 pin='e2d552e8090d1de8df983c097ea60614c28fbd274f6086841994483835a6f38c'
 prep287(pin)
 reg=dict(combo=pin,space=h,weights=[T274,L431,R431],code={k:sha(H/k)for k in ['forward431.py','forward287.py','组合登记287.json','forward225.py','forward229.py','forward275.py','engine63.py','input224.py','receipt430.py']})
 f=H/'新线登记431.json'
 if not f.exists():write(f.name,reg)
 assert reg==load(f)
 allfiles={}
 for lab in LAB142:
  out={};summary=[];peak=0.
  for key,v in a['rows'].items():
   pt,km,sg=profiles430(v);p=pt[::2]
   assets={k:q for k,q in v['dem'].items()if q['类别']==lab}
   assert assets and all(sha(S.locate(k))==q['SHA256']for k,q in assets.items())
   rd=lib.Reader(assets,lab);z=fetch224(p,rd);assert z is not None and not rd.gaps
   folds=a['eligibility'][v['family']]['eligible']
   def infer(x,h):
    y=prior224(h[0],'T');seen={'S':y}
    for j in folds:
     for seed in S141:
      first=predict224(x,h,km,t[j]['T',seed],'T')
      for tag,line in [('C',curve287(x,h,first,km,l[j][f'228Ls{seed}'])),('T',first),('L',E.correction63(x,h,y,km,l[j][f'228Ls{seed}'])),('R',E.correction63(x,h,first,km,r[j][f'274Rs{seed}']))]:
       seen[f'{tag}_{j}_{seed}']=line
    return seen
   front=infer(p,z);back=infer(p[::-1],z[:,::-1])
   for k,q in front.items():
    rev=back[k];a1=totals66(q,km*1000);a2=totals66(rev,km*1000)
    err=max(np.max(abs(q-rev[::-1])),np.max(abs(a1-a2[[1,0,2]])))
    assert np.isfinite(q).all()and err<1.e-5 and np.array_equal(q[[0,-1]],z[0,[0,-1]])and tv224(q)<=tv224(z[0])+1.e-6 and abs(a1[0]-a1[1]-q[-1]+q[0])<1.e-6
    peak=max(peak,err);out[key+'_'+k]=q
    summary.append(dict(key=key,tag=k,up=a1[0],down=a1[1],sphere3=a1[2],reverse=err))
  dest=H/(lab+'新线剖面431.npz')
  if not dest.exists():
   with dest.open('xb')as fs:np.savez(fs,**out)
  else:
   with np.load(dest,allow_pickle=False)as fs:assert fs.files==list(out)and all(np.array_equal(fs[k],x)for k,x in out.items())
  k=lab+'新线冻结431.csv';save(k,summary)
  allfiles[dest.name]=sha(dest);allfiles[k]=sha(H/k)
  print(lab,len(out),peak,flush=True)
 f2=H/'新线双源431.json';write(f2.name,dict(reg=sha(f),files=allfiles))
 print(sha(f2))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/grade432.py

同文位置 后期/grade432.py

原文 SHA-256 fa4e3b86f101df44bce02692fe332f28e856d14c83bbd9861fa97dd2e8f80ad7

~~~~~python
"""Post-prediction terrain diagnostics only. No published figures used for scoring or eligibility."""
from forward431 import *
from grade362 import survey
from geo58 import axes,measures
from PIL import Image
from common87 import ground68,score87,direction
def main(lock):
 f=H/'新线双源431.json';assert sha(f)==lock
 res=load(f);f=H/'新线登记431.json';assert sha(f)==res['reg']
 plan=load(f);f=H/'空间登记430.json';assert sha(f)==plan['space']
 for k,h in (res['files']|plan['code']).items():assert sha(H/k)==h
 spec=load(f)
 data=[];ref=[];obs=[];baselines={};peaks={};summ=[]
 for key,r in spec['rows'].items():
  pts,km,seg=profiles430(r);axis=axes(seg,km)
  if r['family']=='SWT':
   tiles={}
   for k,v in r['surface'].items():
    file=S.locate(v['路径']);assert sha(file)==v['SHA256']
    with Image.open(file)as im:tiles[tuple(map(int,k.split('-')))]=np.asarray(im)
   z=survey(pts,tiles,0.,0.);year=sorted({Path(v['路径']).name.split('_')[1]for v in r['surface'].values()});credit='©swisstopo '+'+'.join(year)
  else:
   z,used=ground68(pts,'FR',r['surface']);assert used<=r['surface'].keys()
   credit='IGN RGE-ALTI'
  assert len(z)==len(pts)and np.isfinite(z).all()and z.min()>-500 and z.max()<5000
  pub,up={'swiss-womens-trail-SWT21':(22.,750),'swiss-womens-trail-SWT38':(37.7,1450)}[key]
  for scale in (40,80,120):
   y=lib.ref(z,scale);u,d=direction(y);a=measures(axis,y);level=lib.classify(km,y)
   ref.append(dict(key=key,version=r['version'],km=km,scale=scale,level=level,up=u,down=d,net=u-d,km2=a[1],km3=a[3],pub=pub,plus=up,page_up=750 if up==750 else 1400,pub_down=None,credit=credit))
   if scale==80:
    baselines[key]=(axis,y,a[3],pub,level);print(key,round(km,3),level,round(u,2),round(d,2),round(u-d,2),flush=True)
 for lab in LAB142:
  allvalues={(r['key'],r['tag']):r for r in read(H/(lab+'新线冻结431.csv'))}
  with np.load(H/(lab+'新线剖面431.npz'),allow_pickle=False)as archive:
   assert len(allvalues)==len(archive.files)
   for (k,tag),v in allvalues.items():
    r=spec['rows'][k];axis,truth,gold,pub,level=baselines[k];km=r['km']
    y=archive[k+'_'+tag];a=measures(axis,y)
    data1=score87(y,truth,km);dz=y-truth[::2]
    assert abs(data1['up']-float(v['up']))<1.e-6 and abs(data1['down']-float(v['down']))<1.e-6 and abs(a[2]*1000-float(v['sphere3']))<1.e-6
    obs.append(dict(lab=lab,key=k,method=tag[0],tag=tag,km=km,level=level,**data1,profile=np.mean(abs(dz-dz.mean())),km2=a[1],km3=a[3],vs_ref2=a[1]-gold,vs_ref3=a[3]-gold,vs_pub2=a[1]-pub if pub else None,vs_pub3=a[3]-pub if pub else None))
 table={(r['lab'],r['key'],r['tag']):r for r in obs};assert len(table)==len(obs)
 for lab in LAB142:
  for k in baselines:
   for m in 'STLRC':
    vals=[r for r in obs if r['lab']==lab and r['key']==k and r['method']==m]
    if not vals:continue
    q=vals[0]
    a=dict(lab=lab,key=k,km=q['km'],level=q['level'],method=m,n=len(vals),both='',med4231='',med4321='',med4379='')
    for key in ['pct','rate','up','down','profile','km2','km3','vs_ref2','vs_ref3']:
     a[key]=float(np.median([r[key]for r in vals]))
    if m=='C':
     a['both']=sum(all(r[c]<table[lab,k,b+r['tag'][1:]][c]for b in 'RL'for c in ('pct','profile'))for r in vals)
     print(lab,k,a['n'],a['both'],round(a['pct'],3),flush=True)
     for seed in S141:a['med'+str(seed)]=float(np.median([r['pct']for r in vals if r['tag'].endswith(str(seed))]))
    summ.append(a)
 files={}
 for name,rows in [('测绘',ref),('逐次',obs),('汇总',summ)]:
  k='外部'+name+'432.csv'
  if not (H/k).exists():save(k,rows)
  else:
   import io,csv
   stream=io.StringIO(newline='');w=csv.DictWriter(stream,list(rows[0]));w.writeheader();w.writerows(rows)
   assert (H/k).read_bytes()==stream.getvalue().encode('utf-8-sig')
  files[k]=sha(H/k)
 f=H/'外部计量432.json'
 write(f.name,dict(files=files,lock=lock,code=sha(H/'grade432.py'),count=len(baselines),comparison=sum(r['lab']=='JAXA'and r['method']=='C'for r in summ),formal=False))
 print(sha(f))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/grade434.py

同文位置 后期/grade434.py

原文 SHA-256 63caa162a3e7e3c9651b5912811e1413c91c170a10c331f9efee554664aaef0b

~~~~~python
from input224 import *
from common87 import direction
def main(key):
 f=H/'瑞士实源433.json';assert sha(f)==key
 info=load(f);assert info['space']==SPACE140 and info['script']==sha(H/'grid433.py') and info['design']==sha(H/'设计433.md')and info['helper']==sha(H/'morat418.py')
 for name,h in info['files'].items():assert sha(H/name)==h
 rows=read(H/'瑞士匹配433.csv');out=[]
 f=fixed87(15,'development40.npz')
 with np.load(H/'瑞士实源433.npz',allow_pickle=False)as data,np.load(f,allow_pickle=False)as old:
  for v in rows:
   sid=v['sid'];i=int(v['i']);km=float(v['km']);gap=int(v['missing'])
   a=dict(key=v['key'],sid=sid,i=i,km=km,gaps=gap,up='',down='',d3='',up0='',down0='',d30='',err='',mae='',d3err='',same='',nearest='',shared='',back='')
   if not gap:
    y=lib.ref(data[sid],80);u,d=direction(y)
    def arc(w):return float(np.hypot(np.diff(w),km*1000/(len(w)-1)).sum())
    a.update(up=u,down=d,d3=arc(y))
    if i>=0:
     truth=old['z'+str(i)];assert y.shape==truth.shape and np.isfinite(y).all()
     u0,d0=direction(truth);e=max(abs(u-u0),abs(d-d0));dz=y-truth
     mae=float(abs(dz-dz.mean()).mean());diff=abs(arc(y)-arc(truth))
     a.update(up0=u0,down0=d0,d30=arc(truth),err=e,mae=mae,d3err=diff,same=int(e<=.1 and mae<.1 and diff<1))
     print(i,*map(lambda q:round(q,5),[e,mae,diff]))
    else:
     matches=[(min(x),k,x)for k,x in info['pairs'].items()if k.startswith(v['key']+'/')]
     _,other,(x,z)=max(matches);a.update(nearest=other.split('/')[1],shared=x,back=z);print(i,v['key'],a['nearest'],round(x,3),round(z,3))
   out.append(a)
 assert len(out)==18
 k='瑞士复算434.csv';save(k,out)
 doc=dict(lock=key,old=sha(f),script=sha(H/'grade434.py'),matched=sum(a['same']==1 for a in out),coverage=sum(not a['gaps']for a in out),files={k:sha(H/k)})
 k='瑞士复核434.json';write(k,doc);print(sha(H/k))
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-435/grid433.py

同文位置 后期/grid433.py

原文 SHA-256 3a6d7fa5b23785b6ae40715fdb7597917d366f5dd31ae1b8a97c441096399a7e

~~~~~python
"""Read only the pre-existing 142 inventory. No terrain scoring or model access."""
from space407 import *
from lxml import etree
from ch356 import pyproj
from PIL import Image
from collections import Counter
from morat418 import gather418
def main():
 his=H/'参照谱系127.csv';lst=H/'瑞士盘点356.json'
 assert sha(his)=='a3c050d82e9f73179bcec5109baa54add13bdf04a212b93a01a9856c4dbfb41f'and sha(lst)=='d60938dedb436ef2e56bb92d9dd677d163178a9c665d69b88c7803070c8ff995'
 todo={r['version']:(int(r['i']),r['key'],r['sha'])for r in read(his)if r['src']=='historical_CH'}
 assert len(todo)==12
 for r in load(lst)['items']:
  if r['missing']or r['sid']in todo:continue
  todo[r['sid']]=(-1,r['key'],r['sha'])
 assert len(todo)==18
 spec,pt,skip=layout224()
 tr=pyproj.Transformer.from_crs(4326,2056,always_xy=True,allow_ballpark=False)
 routes={v['版本ID']:v for v in index87('路线分类',142)}
 stock=defaultdict(list)
 for a in index87('资源',142):
  if a.get('产品')!='swissALTI3D' or not a['路径'].endswith('_2_2056_5728.tif'):continue
  name=Path(a['路径']).name
  assert a['来源'].startswith('https://data.geo.admin.ch/ch.swisstopo.swissalti3d/')and a['来源'].endswith(name)
  x,y=map(int,name.split('_')[2].split('-'));stock[x,y].append((int(name.split('_')[1]),a))
 pairs={};sources={};yvals={};coverage=[];pathways={}
 for sid,(i,key,h)in todo.items():
  v=routes[sid];src=S.locate(v['目标路径']);assert v['来源类型']=='赛事原版' and sha(src)==v['SHA256']==h
  pts,km=lib.points(src)
  raw=etree.parse(str(src),etree.XMLParser(no_network=True,resolve_entities=False))
  vertices=np.asarray([(float(t.get('lon')),float(t.get('lat')))for t in raw.findall('.//{*}trkpt')])
  geom=np.vstack([pts,vertices])
  assert not exclusion68(geom).any()and i not in skip
  if i>=0:assert spec['rows'][i]['key']==key and abs(spec['rows'][i]['km']-km)<1e-6 and np.max(np.abs(pt[i]-pts[::2]))<1e-9
  pathways[sid]=geom
  a,b=tr.transform(*geom.T,errcheck=True)
  x,y=np.floor(a/2-.5).astype(int),np.floor(b/2-.5).astype(int)
  keys=sorted({(int(u),int(w))for dx in (0,1)for dy in (0,1)for u,w in zip((x+dx)//500,(y+dy)//500)})
  missing=[k for k in keys if k not in stock]
  tiles={};used=[]
  if not missing:
   for k in keys:
    year,r=max(stock[k],key=lambda ab:ab[0]);f=S.locate(r['路径'])
    assert f.resolve()==f and sha(f)==r['SHA256']
    sources[f.name]=r
    used.append(f.name)
    with Image.open(f)as pic:
     assert pic.mode=='F'and pic.size==(500,500)and pic.tag_v2[33550][:2]==(2.,2.)and 2056 in pic.tag_v2[34735]and pic.tag_v2[33922][3:5]==(1000*k[0],1000*(k[1]+1))
     tiles[k]=np.asarray(pic)
   z,acc=gather418(geom,tiles);assert 0<acc<=2
   yvals[sid]=z[:len(pts)]
  coverage.append(dict(sid=sid,i=i,key=key,hash=h,km=km,vertices=len(vertices),stations=len(pts),required=len(keys),missing=len(missing),used=','.join(used)))
  print(i,key,len(keys),len(missing),flush=True)
 old=[cart(v)for v in pt];ids=[r for r in coverage if r['i']<0]
 assert len(ids)==6
 cloud=np.vstack([pathways[x['sid']]for x in ids]);ecef=cart(cloud);mesh=set(code68(ecef));ll=set(lib.cells16(cloud));tr=cKDTree(ecef)
 blocked=set()
 for i,a in enumerate(spec['rows']):
  if any(w in a['key']for w in ('tdt_2026_310','tdt_2026_336839'))or mesh&set(code68(old[i]))or ll&set(lib.cells16(pt[i]))or tr.query(old[i])[0].min()<=5100:blocked.add(a['group'])
 eligible=[j for j,v in enumerate(spec['splits'][:10])if not blocked&{spec['rows'][i]['group']for i in v['train']if i not in skip}]
 for a in ids:
  x=cart(pathways[a['sid']][:a['stations']])
  for b in coverage:
   if b['i']<0 or not b['key'].startswith('tdt_2026_'):continue
   y=cart(pathways[b['sid']][:b['stations']])
   pairs[a['key']+'/'+b['key']]=[float(np.mean(cKDTree(v).query(u)[0]<=30))for u,v in ((x,y),(y,x))]
 name='瑞士实源433.npz'
 if not(H/name).exists():
  with (H/name).open('xb')as fd:np.savez(fd,**yvals)
 with np.load(H/name,allow_pickle=False)as z:assert set(yvals)==set(z.files)and all(np.array_equal(yvals[k],z[k])for k in z.files)
 f='瑞士匹配433.csv';save(f,coverage)
 k='瑞士实源433.json';write(k,dict(old=sha(his),inventory=sha(lst),space=SPACE140,script=sha(H/'grid433.py'),design=sha(H/'设计433.md'),helper=sha(H/'morat418.py'),files={n:sha(H/n)for n in [name,f]},blocked=sorted(blocked),eligible=eligible,pairs=pairs,sources=sources))
 print(len(yvals),len(sources),eligible,sha(H/k))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-435/gva424.py

同文位置 后期/gva424.py

原文 SHA-256 0bf1e8f098a75e5c5629e5cb6d5ab2f414b782d87dd3abee78df75caf0de5016

~~~~~python
"""Download one copy per link. Published lengths, dates and embedded years to be adjudicated separately."""
from ch421 import *
from fetch40 import file,download
from common87 import index87
G=root421(424)
def evidence424():
 for n in opts421:
  for key,u in find421(n).items():
   if key=='canyon'and n!=422:continue
   a=load(H/f'供给查询{n}.json')[key];f=root421(n)/a['file'];assert f.resolve()==f and sha(f)==a['sha'] and a['url']==u
   g=html.fromstring(f.read_text('utf8'));v=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style)]')).split())
   hrefs=list(dict.fromkeys(s for s in g.xpath('//a/@href')if '.gpx'in s))
   if key=='geneve':
    assert 'TÉLÉCHARGER LE GPX'in v and 'MAI 2027'in v and len(hrefs)==1
    assert hrefs[0].startswith('https://<id>.filesusr.com/ugd/')
    yield {421:'GVA5',422:'GVA10',423:'GVA42'}[n],n,hrefs[0],a,v
   else:
    assert '19K | 750 m D+'in v and '38K | 1400 m D+'in v and len(hrefs)==2 and '11 septembre 2027'in v
    for link in hrefs:
     assert link.startswith('https://cdn.shopify.com/s/files/1/0728/0240/2521/files/Women_Trail_')
     yield ('SWT38'if '38K'in link else 'SWT19'),n,link,a,v
if __name__=='__main__':
 rows=list(evidence424());assert len(rows)==5 and not G.exists()
 known={r.get('下载地址')for r in index87('路线来源',142)}
 todo={u:k+'.gpx'for k,n,u,a,v in rows if u not in known}
 print(list(todo.values()),flush=True)
 download(G,todo,4.)
~~~~~

## 早期/采集接续-435/leads420.py

同文位置 后期/leads420.py

原文 SHA-256 4ecda383617df352a28e71df82f3669f39a5d810aa6ba592362135c9c39e8e10

~~~~~python
"""Check sports organisations' public landing pages. No route locations are sent."""
from discover397 import *
if __name__=='__main__':
 start397(420,dict(city='https://www.luzernmarathon.ch/',canyon='https://www.swisscanyontrail.com/',jura='https://www.jurapics.ch/',sierre='https://www.sierre-zinal.com/',grand='https://www.gpbern.ch/',laus='https://www.lausanne-marathon.com/',vevey='https://www.traildelavallee.ch/',geneve='https://www.generaligenevemarathon.com/',run='https://www.zurichmarathon.ch/',luc='https://www.stadtlauf.ch/',arc='https://www.arcjurassien.ch/',vall='https://www.trailvsb.com/',dole='https://www.traildeladole.ch/',lavaux='https://www.traildelavaux.ch/',tls='https://www.traildelapierreavoir.ch/',mara='https://www.marathondestamelines.ch/',trail='https://www.traildevallorbe.ch/',zug='https://www.zugerberg-finanz-trophy.ch/',ultra='https://www.swissalps100.com/',tr='https://www.traildelabarillette.ch/'))
~~~~~

## 早期/采集接续-435/receipt430.py

同文位置 后期/receipt430.py

原文 SHA-256 a394a2e6fd3509a1db92dc04e830669d807a3edd88ec55e44029accbfe2adc22

~~~~~python
"""Only registered public assets and geometry. No new labels on the evaluation path."""
from input224 import *
from pathlib import Path
from lxml import etree
from common87 import staged87,ROOT87,index87
from ch421 import root421 as target397
def source430(stage,number,h):
 f=target397(number)/'job.json';assert f.resolve()==f and sha(f)==h
 entries={x['SHA256']:x for x in load(f)['items']}
 assert len(entries)=={424:2}[number]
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
  k=q['来源编号'];group='SWT'
  rows[k]=dict(family=group,km=km,key=k,version=sid,raw=key,count=len(original),samples=len(p),path=r['目标路径'],surface=sur,dem=dem)
 folder=staged87(stage)[-1]
 db={k:sha(next(folder.glob('目录与索引/*/'+k+'.jsonl')))for k in ['路线资源','资源','路线分类','路线来源']}
 rec=dict(task=h,stage=stage,library=ROOT87,database=db,rows=rows,code=sha(H/'receipt430.py'))
 dest=H/f'新增核查430_{number}.json'
 if not dest.exists():write(dest.name,rec)
 assert load(dest)==rec
 print(stage,len(rows),sum(r['count']for r in rows.values()),sum(r['samples']for r in rows.values()),len(set().union(*(set(r['surface'])for r in rows.values()))),sha(dest))
if __name__=='__main__':source430(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
~~~~~

## 早期/采集接续-435/site435.py

同文位置 后期/site435.py

原文 SHA-256 a9b8ccd61d9619e25df7c5701b696f9bf86a4447520b803c83bc60a6fd1146c3

~~~~~python
from grade432 import *
def main(lock):
 f=H/'外部计量432.json';assert sha(f)==lock
 result=load(f);assert sha(H/'新线双源431.json')==result['lock']
 src=load(H/'新线双源431.json')
 assert sha(H/'新线登记431.json')==src['reg']and sha(H/'空间登记430.json')==load(H/'新线登记431.json')['space']
 for k,h in (result['files']|src['files']).items():assert sha(H/k)==h
 group=load(H/'空间登记430.json')['rows'];assert len(group)==2
 pts={k:profiles430(v)[0]for k,v in group.items()}
 lines=[];summary=[];intervals=[];peak=0.
 refs={r['key']:r for r in read(H/'外部测绘432.csv')if r['scale']=='80'}
 fixed={(r['lab'],r['key'],r['tag']):r for r in read(H/'外部逐次432.csv')}
 for k,v in group.items():
  other,=set(pts)-{k};q=cart(pts[k]);d=cKDTree(cart(pts[other])).query(.5*(q[:-1]+q[1:]))[0]
  typ=np.searchsorted([30.,100.],d);km=v['km'];tiles={}
  for name,r in v['surface'].items():
   a=S.locate(r['路径']);assert sha(a)==r['SHA256']
   with Image.open(a)as im:tiles[tuple(map(int,name.split('-')))]=np.asarray(im)
  y=lib.ref(survey(pts[k],tiles,0.,0.),80);dy=np.diff(y);gold=np.abs(dy)*.5
  assert np.max(abs(np.array(direction(y))-[float(refs[k][x])for x in ['up','down']]))<1.e-7
  masks=[typ==j for j in range(3)]
  dist=np.array([km*m.mean()for m in masks])
  assert abs(sum(dist)-km)<1.e-6
  for j,m in enumerate(masks):
   intervals.append(dict(key=k,group=j,km=dist[j],edges=int(m.sum()),up=dy[m&(dy>0)].sum(),down=-dy[m&(dy<0)].sum()))
  for lab in LAB142:
   with np.load(H/(lab+'新线剖面431.npz'),allow_pickle=False)as profile:
    for key in profile.files:
     if not key.startswith(k+'_'):continue
     z=profile[key];tag=key[len(k)+1:];orig=fixed.pop((lab,k,tag))
     pred=np.repeat(abs(np.diff(z))*.25,2)
     gap=pred-gold;sign=1 if gap.sum()>=0 else -1
     end=abs(z[-1]-z[0]-y[-1]+y[0])*.5
     mass=gap*sign-.06*gold
     values=[mass[m].sum()for m in masks];total=sum(values)+end
     peak=max(peak,abs(100*(total/gold.sum()+.06)-float(orig['pct'])))
     out=dict(key=k,source=lab,tag=tag,model=tag[0],over=sign,net=end,excess=total)
     for j,m in enumerate(masks):
      out['part'+str(j)]=values[j];out['rate'+str(j)]=gap[m].sum()/dist[j]if dist[j]else None
     out['hit']=int(sign>0 and total>0 and dist[2]>0 and dist[0]>0 and values[2]>total/2 and out['rate2']>out['rate0'])
     lines.append(out)
   for model in 'STLRC':
    cases=[a for a in lines if a['key']==k and a['source']==lab and a['model']==model]
    assert len(cases)==(1 if model=='S'else 30)
    s=dict(key=k,source=lab,model=model,n=len(cases),hits=sum(a['hit']for a in cases))
    for fld in ['net','excess','part0','part1','part2','rate0','rate1','rate2']:
     s[fld]=float(np.median([a[fld]for a in cases]))if cases[0][fld]is not None else ''
    summary.append(s)
    if model=='C':print(lab,k,dist,s['hits'],s['excess'],s['part2'],flush=True)
 assert not fixed and peak<1.e-7
 files={}
 for k,vals in [('组别',intervals),('逐次',lines),('分解',summary)]:
  name='重叠'+k+'435.csv';save(name,vals);files[name]=sha(H/name)
 k='重叠核查435.json';write(k,dict(files=files,source=lock,peak=peak,script=sha(H/'site435.py'),design=sha(H/'设计435.md')));print(sha(H/k))
if __name__=='__main__':main(sys.argv[1])
~~~~~
