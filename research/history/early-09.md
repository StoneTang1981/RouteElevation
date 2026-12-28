# 早期研究与原料接入 · 10

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/扩样-01/sites2.py

原文 SHA-256 3651f5cb1628a1ae891766ba47a41843587e99b09c7264eba3f07da338313291

~~~~~python
"""Review only approved public event hosts from the calendar. Store evidence and unconfirmed exemplars locally."""
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from urllib.robotparser import RobotFileParser
from concurrent.futures import ThreadPoolExecutor,as_completed
from lxml import html,etree
import re,requests,csv,json,time,hashlib,io
from datetime import datetime,timezone
from partner_tdt import geom
home=Path(__file__).resolve().parent
folder=home/'待核官网'
allowed="""moganshan.saihuitong.com www.letoursports.com www.verticalmarathon.cn www.huayuanpt.com sport.luojiweiye.com
www.cocodona.com www.aravaiparunning.com bishopultras.com leavenworthtrailfestival.com santaclaritatrailrace.com silvermoonrace.com silverstatestriders.com valenciatrailrace.com
barlatay.ch www.course-du-mandement.ch www.mont-terrible.ch www.swissalps100.com arosa-trailrun.ch bernina.ultraks.com run-evasion-rhone.ch traildugrandgeneve.com trailvalleedejoux.ch utjb.ch www.churfirstentrailrun.ch
ut4m.fr www.grandraid-reunion.com www.traildespyramidesnoires-bassinminier.com coursedelaresistance.fr grandraiddufinistere.bzh passionsportevenements.fr trailduventoux.fr ultratrailgrandcolombier.com urban-trail-chaumont.fr uthg-trail.com www.grandraidpyrenees.com www.laviking.com www.luchonanetotrail.fr www.trail-edf-valcenis.com www.traildestranchees.com www.volvic-vvx.com
100kmadridsegovia.com 3diastrailibiza.com www.artenaratrail.com www.gtpe.es www.trail2heaven.com www.trencacims.com grantrailgtp.com quirogatrail.es trailmenorca.es www.costablancatrails.com
fun-trails.com go-trail.net hiroshima-trailrun.com onagawa-100trails-running.com s-mountain.com tokyograndtrail.tokyo trailrun-tamba.com trainic-world.org www.deepjapanultra.com""".split()
def digest(b):return hashlib.sha256(b).hexdigest()
def write(p,data):
 assert p.resolve()==p and p.is_relative_to(folder) and not p.is_symlink()
 if p.exists():assert p.read_bytes()==data;return
 with p.open('xb') as f:f.write(data)
def scan(host,rows):
 prefix='https://'+host
 entries=list(dict.fromkeys(prefix+(urlsplit(r['赛事网站']).path or '/') for r in rows))[:4]
 status=dict(host=host,planned=len(entries),pages=0,links=[],errors=[],finished=False)
 s=requests.Session();delay=2
 def fetch(url,limit):
  u=urlsplit(url)
  assert u.scheme=='https' and u.netloc==host and host in allowed and not u.query and not u.fragment
  time.sleep(delay)
  with s.get(url,timeout=(10,24),stream=True,allow_redirects=False) as resp:
   if resp.status_code==404 and url.endswith('/robots.txt'):return b''
   if resp.status_code in [401,403,429]:raise PermissionError('denied')
   if resp.status_code!=200:status['errors'].append([url,resp.status_code]);return None
   b=bytearray()
   for block in resp.iter_content(32768):
    b.extend(block)
    if len(b)>limit:return None
   return bytes(b)
 try:
  rules=fetch(prefix+'/robots.txt',500000)
  if rules is None:return status
  rp=RobotFileParser();rp.parse(rules.decode('utf8','replace').splitlines())
  delay=max(delay,rp.crawl_delay('*') or 0)
  if delay>15:return status
  pairs={r['赛道ID']:r for r in rows};seen=set()
  for page in entries:
   if not rp.can_fetch('*',page):continue
   data=fetch(page,5000000)
   if not data:continue
   status['pages']+=1
   doc=html.fromstring(data.decode('utf8','replace'))
   loc=[];tracks=set()
   for a in doc.xpath('//a[@href]'):
    url=urljoin(page,a.get('href')).split('#')[0]
    u=urlsplit(url)
    if u.scheme!='https' or u.username or u.password or u.query:continue
    if u.netloc=='tracedetrail.fr' and re.fullmatch(r'/[a-z]{2}/trace/[0-9]+',u.path):
     tracks.add(u.path.split('/')[-1])
    if u.netloc!=host or len(u.path)>500:continue
    if u.path.lower().endswith('.gpx'):
     if url not in seen:loc.append(url);seen.add(url)
     continue
    label=' '.join(a.text_content().split())[:80]
    if len(entries)<8 and url not in entries and not re.search(r'\.[a-z]{2,5}$|login|account|inscription|cart|logout|delete|register|apply|shop|wp-admin|callback',u.path,re.I) and re.search(r'parcours|courses?[/ -]|trails?[/ -]|trac[eé]s? |races?[/ -]|[0-9]+\s*km?\b|赛道|路书|路线|轨迹|コース|distances?[/ -]|recorrido',label+' '+u.path,re.I):entries.append(url)
   for url in loc[:12]:
    if len(status['links'])>=15:break
    hit=dict(page=page,page_sha=digest(data),url=url,matching=sorted(tracks.intersection(pairs)),state='待核')
    status['links'].append(hit)
    if not rp.can_fetch('*',url) or re.search(r'202[789]',url) or not hit['matching']:continue
    b=fetch(url,15000000)
    if not b or b'<gpx' not in b[:2500] or b'<!DOCTYPE' in b.upper():continue
    try:
     docg=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
     name=docg.findtext('.//{*}metadata/{*}name') or ''
     href=docg.find('.//{*}metadata/{*}link').get('href')
     k=href.rstrip('/').split('/')[-1]
     if k not in hit['matching'] or urlsplit(href).netloc!='tracedetrail.fr':continue
     row=pairs[k];year=row['日期'][-4:]
     if year not in name:continue
     z=geom(b)
     if abs(z['actual']/float(row['公布公里'])-1)>.03 or z['maximum']>500 or z['p95']>100:continue
     write(folder/(z['sha256']+'.gpx'),b)
     write(folder/(hit['page_sha']+'.txt'),data)
     hit.update(state='编号与年份一致，待复核去重及地形',metadata=name,geometry=z,ref=row)
    except (ValueError,AssertionError,AttributeError,etree.XMLSyntaxError):continue
  status['finished']=True
 except Exception as exc:status['errors'].append([host,type(exc).__name__])
 return status
if __name__=='__main__':
 assert folder.resolve()==folder and not folder.is_junction() and not folder.is_symlink()
 folder.mkdir(exist_ok=True)
 with (home/'赛历线索.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 with ThreadPoolExecutor(3) as pool:
  pending=[]
  for host in allowed:
   cases=[r for r in rows if urlsplit(r['赛事网站']).netloc==host]
   if cases and not (folder/(host+'.json')).exists():pending.append(pool.submit(scan,host,cases))
  print('sites',len(pending),flush=True)
  for future in as_completed(pending):
   status=future.result()
   write(folder/(status['host']+'.json'),json.dumps(status,ensure_ascii=False,indent=1).encode())
   print(datetime.now(timezone.utc).isoformat(),status['host'],status['pages'],len(status['links']),len(status['errors']),flush=True)
~~~~~

## 早期/扩样-01/sites3.py

原文 SHA-256 6c973b34509bfaecb1e2c5a3d3a4a32be8ed0b116a3a1514a82cc2022a7d2930

~~~~~python
"""Read a fixed calendar-derived list of public event sites. No sessions, no new hosts, no login."""
from sites2 import *
from collections import Counter
from urllib.parse import unquote
from threading import Lock
import socket,ipaddress
from datetime import datetime,timezone
queue=home/'赛站清单.json'
assert digest(queue.read_bytes())=='3472577bba6a8e46a65a6337535f5f2887f087fb4ac09a8dd8d78c80f51ba1d7'
hosts=json.loads(queue.read_bytes())
out=home/'公开原件核验'
def guard(p):
 assert p.resolve()==p and p.is_relative_to(out) and not p.is_symlink() and not p.is_junction()
def put(p,b):
 guard(p)
 if p.exists():assert p.read_bytes()==b;return
 with p.open('xb') as f:f.write(b)
def match(b,pairs):
 if b'<gpx' not in b[:3000] or b'<!DOCTYPE' in b.upper():return None
 doc=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
 links={m.group(1) for h in doc.xpath('//*[local-name()="metadata"]//*[local-name()="link"]/@href') if (m:=re.fullmatch(r'https?://(?:www\.)?tracedetrail\.(?:fr|com)/(?:[a-z]{2}/)?trace/(\d+)/?',h))}
 name=doc.findtext('.//{*}metadata/{*}name') or doc.findtext('.//{*}trk/{*}name') or ''
 g=geom(b);k=next(iter(links)) if len(links)==1 else ''
 possible=[e for e in pairs.values() if abs(g['actual']/float(e['公布公里'])-1)<=.03]
 if len(possible)==0:return None
 if k in pairs and pairs[k] in possible:
  row=pairs[k]
  good=row['日期'][-4:] in name and g['maximum']<=500 and g['p95']<=100
 else:good=False;row=None
 return dict(state='编号年份一致待去重' if good else '同里程待核版本',key=k if k.isdigit() else '',geometry=g,ref=row,candidates=[r['赛道ID'] for r in possible],name=name[:160])
def scan(host,rows):
 prefix='https://'+host
 progress=dict(host=host,pages=0,errors=[],links=[],state='未完成')
 delay=2.0
 def safe(u):
  q=urlsplit(u)
  return q.netloc==host and q.scheme=='https' and not q.fragment and not q.query and len(q.path)<360 and not re.search(r'(?:[\\;@]|\.\.|login|logout|/edit|user/|order|wp-admin|wp-json|callback|shop|/cart|panier|account|register|connexion|purchase|unsubscribe|inscription|abmelden|/admin|remove|delete|\.php)',unquote(q.path),re.I)
 def fetch(url,limit):
  if host not in hosts or not safe(url):raise ValueError('url')
  time.sleep(delay)
  with requests.get(url,allow_redirects=False,stream=True,timeout=(9,23)) as r:
   if r.status_code in (401,403,429):raise PermissionError('restricted')
   if r.status_code==404 and url==prefix+'/robots.txt':return b''
   if r.status_code!=200:progress['errors'].append([url,r.status_code]);return
   b=bytearray()
   for block in r.iter_content(65536):
    b.extend(block)
    if len(b)>limit:return
   return bytes(b)
 try:
  if not all(ipaddress.ip_address(t[4][0]).is_global for t in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)):raise PermissionError('nonpublic')
  rules=fetch(prefix+'/robots.txt',500000)
  if rules is None:progress['state']='未读取访问约定';return progress
  rp=RobotFileParser();rp.parse(rules.decode('utf8','replace').splitlines())
  delay=max(delay,rp.crawl_delay('*') or 0)
  if rp.request_rate('*'):delay=max(delay,rp.request_rate('*').seconds/rp.request_rate('*').requests)
  if delay>12:progress['state']='长延时';return progress
  pairs={q['赛道ID']:q for q in rows}
  if not pairs:return progress
  pages=list(dict.fromkeys(prefix+(urlsplit(q['赛事网站']).path or '/') for q in rows))[:4]
  seen=set()
  for page in pages:
   if not safe(page) or not rp.can_fetch('*',page):continue
   b=fetch(page,5000000)
   if not b:continue
   progress['pages']+=1
   doc=html.fromstring(b.decode('utf8','replace'));ranked={}
   for a in doc.xpath('//a[@href]'):
    addr=urljoin(page,a.get('href')).split('#')[0]
    if not safe(addr) or addr in seen or not rp.can_fetch('*',addr):continue
    label=' '.join(a.text_content().split())[:80]
    if re.search(r'\.gpx$',addr,re.I):
     if len(seen)>=12 or re.search(r'202[789]|20(?:0\d|1[0-6])|(?:rando|velo|marche|vtt|kids|relais|walk|bike|cyclo)',label+' '+addr,re.I):continue
     seen.add(addr);key=dict(page=page,page_sha=digest(b),url=addr,state='待核')
     progress['links'].append(key)
     try:
      track=fetch(addr,12000000)
      if track:
       result=match(track,pairs)
       if result:
        put(out/(digest(track)+'.gpx'),track)
        put(out/(digest(b)+'.txt'),b)
        key.update(result,utc=datetime.now(timezone.utc).isoformat())
     except (ValueError,AssertionError,AttributeError,TypeError,etree.XMLSyntaxError) as exc:key['state']=type(exc).__name__
    elif addr not in pages and not re.search(r'\.[a-z0-9]{2,5}$',addr,re.I):
     term=label+' '+urlsplit(addr).path
     if re.search(r'parcours|course|trail|race|route|course|gpx|\d+\s*k|赛道|路书|路线|轨迹|コース|distanc|recorrido|percorso|strecke',term,re.I):
      ranked[addr]=0 if re.search(r'parcours|gpx|\d+\s*k|赛道|路书|轨迹|コース|recorrido|percorso',term,re.I) else 1
   pages+=sorted(ranked,key=ranked.get)[:max(0,9-len(pages))]
  progress['state']='完成'
 except Exception as exc:progress['state']=type(exc).__name__
 return progress
def run():
 guard(out);out.mkdir(exist_ok=True)
 with (home/'赛历线索.csv').open(encoding='utf-8-sig') as f:allrows=list(csv.DictReader(f))
 groups={d:[r for r in allrows if urlsplit(r['赛事网站']).hostname==d] for d in hosts}
 pool=ThreadPoolExecutor(4);pending=[];records=[]
 for d in hosts:
  p=out/(d+'.json');guard(p)
  if p.exists():records.append(json.loads(p.read_bytes()))
  else:pending.append(pool.submit(scan,d,groups[d]))
 for f in as_completed(pending):
  obj=f.result();put(out/(obj['host']+'.json'),json.dumps(obj,ensure_ascii=False,indent=1).encode());records.append(obj)
  counts=Counter(k['state'] for a in records for k in a['links'])
  print(datetime.now(timezone.utc).isoformat(),len(records),len(hosts),obj['host'],obj['state'],sum(a['pages'] for a in records),sum(counts.values()),counts['编号年份一致待去重'],counts['同里程待核版本'],flush=True)
 pool.shutdown()
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/sites4.py

原文 SHA-256 7c68ac56ab564b978ba0977dde7c207a50e207d6f0b7eb99a50a25866d8ff20c

~~~~~python
"""Read a fixed calendar-derived list of public event sites. No sessions, no new hosts, no login."""
from sites2 import *
from collections import Counter
from urllib.parse import unquote
from threading import Lock
import socket,ipaddress
from datetime import datetime,timezone
queue=home/'补充赛站清单.json'
assert digest(queue.read_bytes())=='bec76988a2f1f0a751fbef62253050f752c1f5a786a546a988371ff75e6019b5'
hosts=json.loads(queue.read_bytes())
out=home/'增补官网证据'
def guard(p):
 assert p.resolve()==p and p.is_relative_to(out) and not p.is_symlink() and not p.is_junction()
def put(p,b):
 guard(p)
 if p.exists():assert p.read_bytes()==b;return
 with p.open('xb') as f:f.write(b)
def match(b,pairs):
 if b'<gpx' not in b[:3000] or b'<!DOCTYPE' in b.upper():return None
 doc=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
 links={m.group(1) for h in doc.xpath('//*[local-name()="metadata"]//*[local-name()="link"]/@href') if (m:=re.fullmatch(r'https?://(?:www\.)?tracedetrail\.(?:fr|com)/(?:[a-z]{2}/)?trace/(\d+)/?',h))}
 name=doc.findtext('.//{*}metadata/{*}name') or doc.findtext('.//{*}trk/{*}name') or ''
 g=geom(b);k=next(iter(links)) if len(links)==1 else ''
 possible=[e for e in pairs.values() if abs(g['actual']/float(e['公布公里'])-1)<=.03]
 if len(possible)==0:return None
 if k in pairs and pairs[k] in possible:
  row=pairs[k]
  good=row['日期'][-4:] in name and g['maximum']<=500 and g['p95']<=100
 else:good=False;row=None
 return dict(state='编号年份一致待去重' if good else '同里程待核版本',key=k if k.isdigit() else '',geometry=g,ref=row,candidates=[r['赛道ID'] for r in possible],name=name[:160])
def scan(host,rows):
 prefix='https://'+host
 progress=dict(host=host,pages=0,errors=[],links=[],state='未完成')
 delay=2.0
 def safe(u):
  q=urlsplit(u)
  return q.netloc==host and q.scheme=='https' and not q.fragment and not q.query and len(q.path)<360 and not re.search(r'(?:[\\;@]|\.\.|login|logout|/edit|user/|order|wp-admin|wp-json|callback|shop|/cart|panier|account|register|connexion|purchase|unsubscribe|inscription|abmelden|/admin|remove|delete|\.php)',unquote(q.path),re.I)
 def fetch(url,limit):
  if host not in hosts or not safe(url):raise ValueError('url')
  time.sleep(delay)
  with requests.Session() as session:
   session.auth=lambda request:request
   with session.get(url,allow_redirects=False,stream=True,timeout=(9,23)) as r:
    if r.status_code in (401,403,429):raise PermissionError('restricted')
    if r.status_code==404 and url==prefix+'/robots.txt':return b''
    if r.status_code!=200:progress['errors'].append([url,r.status_code]);return
    b=bytearray()
    for block in r.iter_content(65536):
     b.extend(block)
     if len(b)>limit:return
    return bytes(b)
 try:
  if not all(ipaddress.ip_address(t[4][0]).is_global for t in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)):raise PermissionError('nonpublic')
  rules=fetch(prefix+'/robots.txt',500000)
  if rules is None:progress['state']='未读取访问约定';return progress
  rp=RobotFileParser();rp.parse(rules.decode('utf8','replace').splitlines())
  delay=max(delay,rp.crawl_delay('*') or 0)
  if rp.request_rate('*'):delay=max(delay,rp.request_rate('*').seconds/rp.request_rate('*').requests)
  if delay>12:progress['state']='长延时';return progress
  pairs={q['赛道ID']:q for q in rows}
  if not pairs:return progress
  pages=list(dict.fromkeys(prefix+(urlsplit(q['赛事网站']).path or '/') for q in rows))[:4]
  seen=set()
  for page in pages:
   if not safe(page) or not rp.can_fetch('*',page):continue
   b=fetch(page,5000000)
   if not b:continue
   progress['pages']+=1
   doc=html.fromstring(b.decode('utf8','replace'));ranked={}
   for a in doc.xpath('//a[@href]'):
    addr=urljoin(page,a.get('href')).split('#')[0]
    if not safe(addr) or addr in seen or not rp.can_fetch('*',addr):continue
    label=' '.join(a.text_content().split())[:80]
    if re.search(r'\.gpx$',addr,re.I):
     if len(seen)>=12 or re.search(r'202[789]|20(?:0\d|1[0-6])|(?:rando|velo|marche|vtt|kids|relais|walk|bike|cyclo)',label+' '+addr,re.I):continue
     seen.add(addr);key=dict(page=page,page_sha=digest(b),url=addr,state='待核')
     progress['links'].append(key)
     try:
      track=fetch(addr,12000000)
      if track:
       result=match(track,pairs)
       if result:
        put(out/(digest(track)+'.gpx'),track)
        put(out/(digest(b)+'.txt'),b)
        key.update(result,utc=datetime.now(timezone.utc).isoformat())
     except (ValueError,AssertionError,AttributeError,TypeError,etree.XMLSyntaxError) as exc:key['state']=type(exc).__name__
    elif addr not in pages and not re.search(r'\.[a-z0-9]{2,5}$',addr,re.I):
     term=label+' '+urlsplit(addr).path
     if re.search(r'parcours|course|trail|race|route|course|gpx|\d+\s*k|赛道|路书|路线|轨迹|コース|distanc|recorrido|percorso|strecke|trasa|trasy|percursos?|distanz|download|lauf|races?|gpx',term,re.I):
      ranked[addr]=0 if re.search(r'parcours|gpx|\d+\s*k|赛道|路书|轨迹|コース|recorrido|percorso',term,re.I) else 1
   pages+=sorted(ranked,key=ranked.get)[:max(0,9-len(pages))]
  progress['state']='完成'
 except Exception as exc:progress['state']=type(exc).__name__
 return progress
def run():
 guard(out);out.mkdir(exist_ok=True)
 with (home/'赛历线索.csv').open(encoding='utf-8-sig') as f:allrows=list(csv.DictReader(f))
 groups={d:[r for r in allrows if urlsplit(r['赛事网站']).hostname==d] for d in hosts}
 pool=ThreadPoolExecutor(3);pending=[];records=[]
 for d in hosts:
  p=out/(d+'.json');guard(p)
  if p.exists():records.append(json.loads(p.read_bytes()))
  else:pending.append(pool.submit(scan,d,groups[d]))
 for f in as_completed(pending):
  obj=f.result();put(out/(obj['host']+'.json'),json.dumps(obj,ensure_ascii=False,indent=1).encode());records.append(obj)
  counts=Counter(k['state'] for a in records for k in a['links'])
  print(datetime.now(timezone.utc).isoformat(),len(records),len(hosts),obj['host'],obj['state'],sum(a['pages'] for a in records),sum(counts.values()),counts['编号年份一致待去重'],counts['同里程待核版本'],flush=True)
 pool.shutdown()
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/verify_expansion.py

原文 SHA-256 479f19e84b40004411eab51b711c89e4ba52b0a2b349490ed9b343d2d49ea257

~~~~~python
from progress_a import *
from statistics import mean
def run():
 def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
 md=(root/'赛事轨迹索引.md').read_text(encoding='utf8')
 for doc in [base/'扩样总览.md',base/'扩样单源对照.md',base/'批次外原件核查.md',w/'研究进度.md',w/'官方数据异常台账.md']:
  for a in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8-sig')):
   if a.startswith('http') or '#' in a:continue
   if not (doc.parent/a.strip('<>')).is_file():print('check older link',a)
 paths={}
 for name in ['原版增补','官网增补','GRF原件']:
  for q in load(base/(name+'.json')):
   f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256']
   line,=[line for line in md.splitlines() if q['file'] in line]
   assert q.get('k',q.get('赛道ID')) in line
   for k in ['up','down'] if name=='原版增补' else ['页面升','页面降']:
    assert str(int(float(q[k]))) in line,(q['id'],line)
   paths[q['file']]=q['sha256']
 assert len(paths)==20
 for q in read(base/'存量起点.csv'):paths[q['file']]=q['sha256']
 for q in read(base/'批次外原件核查.csv'):paths[q['原件']]=q['哈希']
 assert len(paths)==668
 for q in load(w/'扩样-02'/'秩父原件.json'):
  f=root/q['file']
  assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line
  paths[q['file']]=q['sha256']
 assert len(paths)==671
 for q in load(w/'扩样-02'/'法日原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['group'] in line and q['download'] in line
  paths[q['file']]=q['sha256']
 assert len(paths)==675
 for q in load(w/'扩样-02'/'卡比洛努姆原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line
  paths[q['file']]=q['sha256']
 assert len(paths)==677
 for q in load(w/'扩样-02'/'阿科莱原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line
  paths[q['file']]=q['sha256']
 assert len(paths)==678
 for q in load(w/'扩样-02'/'马蒂格原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line
  paths[q['file']]=q['sha256']
 assert len(paths)==680
 for q in load(w/'扩样-02'/'月亮山原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line and f"{q['mapup']} / {q['mapdown']}" in line
  paths[q['file']]=q['sha256']
 assert len(paths)==683
 for q in load(w/'扩样-02'/'莱姆科原件.json'):
  f=root/q['file'];assert f.resolve()==f and digest(f)==q['sha256'] and q['file'] not in paths
  line,=[s for s in md.splitlines() if q['file'] in s]
  assert q['key'] in line and q['download'] in line and f"{q['up2027']} / {q['down2027']}" in line
  paths[q['file']]=q['sha256']
 assert len(paths)==690
 assert set(paths)=={p.relative_to(root).as_posix() for p in (root/'官方原版').glob('*.gpx')}
 for f,h in paths.items():assert digest(root/f)==h
 print('verified',len(paths),'GPX, 42 additions')
 for f,n in [('官网参考请求.csv',257),('新增参考请求.csv',0),('请求清单.csv',0),('跨批美国来源.csv',11),('跨批法国来源.csv',0)]:
  a=read(base/f)
  if n:assert len(a)==n
  for q in a:
   p=base/q.get('path',q.get('file'))
   assert p.resolve().is_relative_to(base.resolve()) and digest(p)==q['sha256'],p
  print(f,len(a))
 ref=read(base/'全部有效路线.csv');det=read(base/'双单源逐条复核.csv');stats=read(base/'单源分组汇总.csv')
 assert len(ref)*4==len(det) and len(ref)==len(set(r['编号'] for r in ref))
 for q in ref:assert q['sha256']==paths[q['文件相对tracks']]
 for group in stats:
  if group['范围']!='全部':continue
  rows=[r for r in det if r['单源']==group['单源'] and r['版本']==group['版本']]
  assert len(rows)==len(ref)
  error=[max(abs(float(r['估计'+k])-float(r['参考'+k])) for k in ('升','降')) for r in rows]
  assert abs(mean(error)-float(group['路线均值']))<=.005001
 print('paired',len(ref),'families',len(set(r['线路家族'] for r in ref)),'discrepancies',len(read(base/'全部差异复核.csv')))
 print('active',distribution(ref,'地区'))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/vos_east.py

原文 SHA-256 d718b18ee50ce886a7086613a1c24dfe57bb202a7714acaa132eade39b02cab8

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,7,47) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(7,47)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,7,47))
~~~~~

## 早期/扩样-01/vos_south.py

原文 SHA-256 9a78f461db8031faa1e1ab19166c03026912d05edabc915385750398669a9e8d

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,6,47) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(6,47)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,6,47))
~~~~~

## 早期/扩样-01/vos_tile.py

原文 SHA-256 9c0228e602ba025351125083a69c5925811dcee6551b8b2eb1977d2333cd6a13

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,6,48) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(6,48)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,6,48))
~~~~~

## 早期/扩样-02/acc_ign.py

原文 SHA-256 aee393765eb466f7dbbe6ed030a7caecb32beef6492c36e3855e758d74a0653c

~~~~~python
from approve11 import *
from run_a import *
import expand_a
BASE=home
expand_a.BASE=BASE
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'阿科莱测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'阿科莱原件.json').read_text(encoding='utf8')):
  if not q['id'].startswith('acc_'):continue
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['key'];p=points(dict(file=q['file'],km=q['km']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='阿科莱测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('阿科莱参考请求.csv',logs);save('阿科莱测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-02/acc_predict.py

原文 SHA-256 3c0a66118678a6e9b050c8b8d25c3c6ed1a4ba182e4c6763e0c90e9fdcfb8d72

~~~~~python
from pathlib import Path as JobPath
import sys
job=JobPath(__file__).resolve().parent
sys.path.insert(0,str(job.parent/'扩样-01'))
from extra_prediction import *
from approve11 import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(3,47)]:
  name=f'aw_{x}_{y}.tif'
  for i,folder in enumerate(('aw3d30-v3.2','nasadem-hgt-v001')):
   f=local/folder/name
   if not f.is_file():continue
   meta=json.loads((local/'下载记录'/f'{i}_{name}.json').read_text(encoding='utf8'))
   assert f.resolve()==f and sha(f)==meta['sha256'] and meta['grid']==3600+i
   if i:comparator.catalogue()[x,y]=(f,meta['sha256'],meta['nodata'])
   else:single.manifest[f'{x},{y}']=dict(file=f.relative_to(A.parents[1]).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
def predict(f,src,k):
 xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
 h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
 v=dict(id=k,source=src,km=km,missing_ring=m)
 for scale,z in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
  v[scale+'up'],v[scale+'down']=pair(z,tv(z))
 return v
def run():
 prep()
 data=json.loads((job/'阿科莱原件.json').read_text(encoding='utf8'))
 out=job/'阿科莱预测.csv'
 old={(r['id'],r['source']):r for r in read(out)} if out.is_file() else {}
 for trial in range(241 if '--watch' in sys.argv else 1):
  register()
  for r in data:
   k=r['id'];f=A.parents[1]/r['file']
   assert f.resolve()==f and sha(f)==r['sha256']
   for src in ('JAXA','NASA'):
    if (k,src) in old:continue
    try:q=predict(f,src,k)
    except single.MissingData:continue
    if q['missing_ring']:continue
    old[k,src]=q
    table('阿科莱预测.csv',list(old.values()))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/acc_tile.py

原文 SHA-256 5aca91f31be9e051831b0f03531ccc66d138162fb8c95de41b052315a3b643a8

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,3,47) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(3,47)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,3,47))
~~~~~

## 早期/扩样-02/acccase.py

原文 SHA-256 0a42a6d38de3008d6533533414a87e3496e852ff994dd4dcf8291aeb9c7ec3ea

~~~~~python
from approve11 import *
from lxml import html
from urllib.parse import urljoin
def case():
 folder=A/'公开原件核验'
 r,=[v for v in load(folder/'www.trail-accolay.fr.json')['links'] if v.get('key')=='353772']
 x=r['ref'];g=r['geometry'];src=folder/(r['page_sha']+'.txt');f=folder/(g['sha256']+'.gpx')
 assert sha(f)==f.stem and sha(src)==src.stem and x['组别']=='Maratrail' and x['日期'].endswith('2026')
 doc=html.fromstring(src.read_bytes().decode('utf8','replace'))
 txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
 assert r['url'] in [urljoin(r['page'],v) for v in doc.xpath('//a/@href')]
 assert '44,5 km et 1550 m D+' in txt and '44,5 km Dénivelé 1500 D+' in txt
 meta=etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).find('.//{*}metadata')
 assert meta.find('{*}link').get('href')==x['赛道页面'] and x['组别'] in meta.findtext('{*}name') and '2026' in meta.findtext('{*}name')
 xy,=segments(f);t=tree(xy);assert np.all(np.floor(xy)==[3,47])
 assert abs(g['actual']/float(x['公布公里'])-1)<.03 and g['p95']<100
 B=home if home.parent.name=='高程研究' else W/'扩样-02'
 pairs=[]
 for row in read(B/'几何分组.csv')+[dict(id=v['编号'],file=v['原件']) for v in read(B/'九条补充复核.csv')]:
  other,=segments(root/row['file']);a,b=pair(tree(other),t)
  if max(a,b)>0:pairs.append([row['id'],a,b])
 assert len(pairs)==0,pairs
 v=dict(id='acc_2026_353772',key='353772',km=g['actual'],file='官方原版/acc_2026_353772.gpx',sha256=f.stem,page=r['page'],download=r['url'],page_sha=src.stem,calendar=x,officialup=[1550,1500],officialdown=None)
 put('阿科莱原件.json',json.dumps([v],ensure_ascii=False,indent=1))
 print(v['km'])
if __name__=='__main__':case()
~~~~~

## 早期/扩样-02/alpe_check.py

原文 SHA-256 dbc7eaab3cb198fcf73a32951704fb8d286169504009f13cc9bf6de8444a2c03

~~~~~python
from approve11 import *
from lxml import html
from urllib.parse import urljoin
def run():
 dr=A/'公开原件核验';data=load(dr/'alpedellalunatrail.it.json')['links']
 dated={r['赛道ID']:r for r in read(A/'赛历线索.csv')}
 labels={'Alpe-traccia-13k.gpx':('13K',800,741,740,'12.59','325183'),'Alpe-traccia-27k.gpx':('27K',1500,1455,1454,'26.60','325181'),'Alpe-traccia-ULTRA-52k.gpx':('52K',3300,4597,4604,'51.54','325182')}
 raw=[];trees=[]
 for v in data:
  g=v['geometry'];f=dr/(g['sha256']+'.gpx');s=dr/(v['page_sha']+'.txt')
  assert sha(f)==f.stem and sha(s)==s.stem=='49becedad82e61529626aec9b8189227181f4cb15147652e046aa83ea737eca5'
  doc=html.fromstring(s.read_bytes().decode('utf8','replace'));txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  url=v['url']
  assert '/uploads/2024/02/' in url and url in [urljoin(v['page'],u) for u in doc.xpath('//a/@href')]
  group,up,a,b,km,k=labels[url.rsplit('/',1)[1]]
  assert f'Ascent/Descent: {a} m {b} m Distance: {km} km' in txt and abs(g['actual']-float(km))<=.005 and f'{group} {up}D+' in txt.replace(' D+','D+')
  assert k in v['candidates'] and dated[k]['日期'].endswith('2026')
  xy,=segments(f);t=tree(xy);assert np.all(np.floor(xy)==[12,43]) and all(min(pair(t,u))<.9 for u in trees)
  trees.append(t)
  idx='alpe_file2024_'+group.lower()
  raw.append(dict(id=idx,file='官方原版/'+idx+'.gpx',group=group,km=g['actual'],key=k,officialup=up,officialdown=None,mapup=a,mapdown=b,mapkm=km,calendar=dated[k],page=v['page'],download=url,page_sha=s.stem,sha256=f.stem))
 assert len(raw)==3
 for file in (root/'官方原版').glob('*.gpx'):
  if file.stem.startswith('alpe_file2024_'):continue
  doc=etree.parse(str(file),etree.XMLParser(resolve_entities=False,no_network=True))
  pts=doc.xpath('//*[local-name()="trkpt" or local-name()="rtept"]')
  if not any(12.14<float(q.get('lon'))<12.26 and 43.60<float(q.get('lat'))<43.72 for q in pts):continue
  for xy in segments(file):
   u=tree(xy);assert all(min(pair(t,u))<.90 for t in trees),file.name
 put('月亮山原件.json',json.dumps(raw,ensure_ascii=False,indent=1))
 print(len(raw))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/alpe_predict.py

原文 SHA-256 e32746224f0ffa0fb056a915ab88714d23867d7d9c871bfbd73be44aea590864

~~~~~python
from pathlib import Path as JobPath
import sys
job=JobPath(__file__).resolve().parent
sys.path.insert(0,str(job.parent/'扩样-01'))
from extra_prediction import *
from approve11 import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(12,43)]:
  name=f'aw_{x}_{y}.tif'
  for i,folder in enumerate(('aw3d30-v3.2','nasadem-hgt-v001')):
   f=local/folder/name
   if not f.is_file():continue
   meta=json.loads((local/'下载记录'/f'{i}_{name}.json').read_text(encoding='utf8'))
   assert f.resolve()==f and sha(f)==meta['sha256'] and meta['grid']==3600+i
   if i:comparator.catalogue()[x,y]=(f,meta['sha256'],meta['nodata'])
   else:single.manifest[f'{x},{y}']=dict(file=f.relative_to(A.parents[1]).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
def predict(f,src,k):
 xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
 h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
 v=dict(id=k,source=src,km=km,missing_ring=m)
 for scale,z in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
  v[scale+'up'],v[scale+'down']=pair(z,tv(z))
 return v
def run():
 prep()
 data=json.loads((job/'月亮山原件.json').read_text(encoding='utf8'))
 out=job/'月亮山预测.csv'
 old={(r['id'],r['source']):r for r in read(out)} if out.is_file() else {}
 for trial in range(241 if '--watch' in sys.argv else 1):
  register()
  for r in data:
   k=r['id'];f=A.parents[1]/r['file']
   assert f.resolve()==f and sha(f)==r['sha256']
   for src in ('JAXA','NASA'):
    if (k,src) in old:continue
    try:q=predict(f,src,k)
    except single.MissingData:continue
    if q['missing_ring']:continue
    old[k,src]=q
    table('月亮山预测.csv',list(old.values()))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/alpe_tile.py

原文 SHA-256 a6b798bf2a12b9e38372db446e56a356964d47c9ca7dd02c00694d77f15c4c66

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,12,43) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(12,43)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,12,43))
~~~~~

## 早期/扩样-02/approve11.py

原文 SHA-256 4a716ea9964ca95dc3c702f65f2e0bc8c51949270069d7ae42ef54613f6c1876

~~~~~python
from pathlib import Path
import sys,os,csv,json,hashlib,math,io
from lxml import etree
import numpy as np
from scipy.spatial import cKDTree
home=Path(__file__).resolve().parent
W=home.parent if home.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
A=W/'扩样-01';root=W.parent
sys.path.insert(0,str(A))
from run_a import parse,points,smooth
from single import grid,segments,dist
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):
 with f.open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
def load(f):return json.loads(f.read_bytes())
def put(n,s):
 p=home/n;t=p.with_suffix(p.suffix+'.working')
 for f in (p,t):assert f.resolve()==f and not f.is_symlink() and not f.is_junction() and f.parent==home
 t.write_text(s,encoding='utf8',newline='');t.replace(p)
def table(n,rows):
 b=io.StringIO(newline='');w=csv.DictWriter(b,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 put(n,'\ufeff'+b.getvalue())
def tree(xy):
 x,y=np.radians(grid(xy,50).T)
 return cKDTree(6371000*np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1))
def pair(t,u):
 if (t.maxes+51<u.mins).any() or (u.maxes+51<t.mins).any():return 0.,0.
 return tuple(float(np.mean(p.query(q.data,distance_upper_bound=51)[0]<=50)) for p,q in [(t,u),(u,t)])
def check():
 logs=read(A/'跨批法国来源.csv')+read(A/'GRF参考请求.csv')
 other={r['编号']:r for r in read(A/'批次外原件核查.csv')}
 sources={r['编号']:r for r in read(W/'JAXA单源'/'全量证据.csv')}
 append={r['key']:r for r in read(W/'第二阶段'/'appendix.csv')}
 entries=load(A/'GRF原件.json')
 predictions={(r['id'],r['source']):r for r in read(A/'跨批预测.csv')+read(A/'GRF预测.csv')}
 ref={r['id']:r for r in read(A/'跨批测绘_us.csv')+read(A/'跨批测绘_fr.csv') if r['span']=='80'}
 cases=[]
 for k,row in ref.items():
  r=other[k];s=sources[k];assert r['原因']=='待补地形和版本复核' and not int(row['missing'])
  assert r['哈希']==s['原件哈希'] and r['原件']==s['原件']
  us=k.startswith('utmb')
  if us:
   assert '2026' in s['下载'] and '100_K' in s['下载'] and s['主出处']=='https://chattanooga.utmb.world/races/100k'
  else:
   entry=append[k]
   assert entry['sha256']==r['哈希'] and entry['source']==s['主出处'] and s['主出处'].endswith('#nav-parcours-'+k)
  for x,y in [('up','升'),('down','降')]:
   assert float(row['official'+x])==float(r['公布'+y])==float(s['官方'+y])
   if not us:assert float(entry[x])==float(r['公布'+y])
  cases.append(dict(id=k,file=r['原件'],sha256=r['哈希'],family='UTMB-Chattanooga' if us else 'TDT-TransMartinique',region='美国' if us else '法国·马提尼克',platform='UTMB' if us else 'TDT',event=row['family'],year=s['年份'],group=r['组别'],page=s['主出处'],km=float(r['官方公里']),up=float(r['公布升']),down=float(r['公布降']),refup=float(row['refup']),refdown=float(row['refdown']),evidence='扩样-01/跨批测绘_'+('us' if us else 'fr')+'.csv',source=row['source'],key=k))
 for r in entries:
  z,=[z for z in read(A/'GRF测绘结果.csv') if z['id']==r['id']]
  assert not int(z['missing'])
  link,=[v for v in load(A/'待核官网'/'grandraiddufinistere.bzh.json')['links'] if v['url']==r['下载']]
  assert link['page']==r['官网'] and link['page_sha']==r['官网摘要']
  s,=[s for s in read(A/'赛历线索.csv') if s['赛道ID']==r['赛道ID']]
  for q in ['页面摘要','组别','页面升','页面降','赛事页面','赛道页面','公布公里','日期']:assert r[q]==s[q]
  cases.append(dict(id=r['id'],file=r['file'],sha256=r['sha256'],family=r['family'],region='法国',platform='官网+TDT',event=r['赛事'],year='2026',group=r['组别'],page=r['官网'],km=float(r['公布公里']),up=float(r['页面升']),down=float(r['页面降']),refup=float(z['up80']),refdown=float(z['down80']),evidence='扩样-01/GRF测绘结果.csv',source='IGN RGE ALTI',key=r['赛道ID']))
 assert len(cases)==11
 trees=[];results=[]
 for r in cases:
  k=r['id'];f=root/r['file']
  assert f.resolve()==f and f.is_relative_to(root/'官方原版') and sha(f)==r['sha256']
  xy,=segments(f);l=dist(xy);m=tree(xy);km=l[-1]/1000
  assert max(np.diff(l))<=500 and np.percentile(np.diff(l),95)<=100 and abs(km/r['km']-1)<.03
  for src in ('JAXA','NASA'):
   q=predictions[k,src];assert abs(float(q['km'])-km)<1.e-5
   assert all(math.isfinite(float(q[a+b])) for a in ('base','40','80','120') for b in ('up','down'))
  doc=etree.parse(str(f),parser=etree.XMLParser(resolve_entities=False,no_network=True))
  name=doc.findtext('.//{*}metadata/{*}name')
  p=points(dict(file=r['file'],km=km))
  if r['platform']=='UTMB':
   assert '100K' in name and 'chatt' in name.lower()
   from PIL import Image
   x,y=(p*10800-.5).T;i=np.floor(x).astype(int);j=np.floor(y).astype(int)
   z=np.zeros(len(p));ws=z.copy()
   for record in read(A/'跨批美国来源.csv'):
    img=A/record['file'];assert sha(img)==record['sha256']
    u,v=map(int,img.stem.split('_'))
    with Image.open(img) as im:
     assert im.size==(512,512) and im.mode=='F'
     np.testing.assert_allclose(im.tag_v2[33550][:2],1/10800,rtol=0,atol=1.e-10)
     np.testing.assert_allclose(im.tag_v2[33922][3:5],np.array([u,v+1])*512/10800,rtol=0,atol=1.e-8)
     b=np.asarray(im)
    for dx,dy in [(0,0),(0,1),(1,0),(1,1)]:
     mask=((i+dx)//512==u)&((j+dy)//512==v)
     weight=(1-abs(x[mask]-i[mask]-dx))*(1-abs(y[mask]-j[mask]-dy))
     z[mask]+=b[511-(j[mask]+dy)%512,(i[mask]+dx)%512]*weight;ws[mask]+=weight
   assert np.allclose(ws,1)
  else:
   assert r['year'] in name and doc.find('.//{*}metadata/{*}link').get('href')=='https://tracedetrail.fr/fr/trace/'+r['key']
   z=[]
   for rec in sorted((v for v in logs if v['key']==r['key']),key=lambda x:int(x['start'])):
    a=A/rec['path'];assert sha(a)==rec['sha256'] and len(z)==int(rec['start']) and not int(rec['missing'])
    z.extend(parse(p[len(z):len(z)+int(rec['n'])],a.read_bytes()))
   z=np.array(z)
  assert len(z)==len(p) and np.isfinite(z).all() and z.min()>-500 and z.max()<7000
  delta=np.diff(smooth(z,'tri',9))
  np.testing.assert_allclose([r['refup'],r['refdown']],[np.maximum(0,sgn*delta).sum() for sgn in (1,-1)],atol=1.e-6,rtol=0)
  trees.append((r,m));results.append(dict(**r,actual=km,n=len(p),meta=name,best=0.,related=''))
 main=read(A/'存量起点.csv')+load(A/'原版增补.json')+load(A/'官网增补.json')
 for r in main+cases:
  xy,=segments(root/r['file']);u=tree(xy)
  for (s,t),out in zip(trees,results):
   if s['id']==r['id']:continue
   ab=pair(t,u);score=min(ab)
   if score>out['best']:out.update(best=score,related=r['id'])
   assert score<.90 and (max(ab)<.4 or s['family']==r['family']),(r['id'],s['id'],ab)
 table('通过复核11条.csv',results)
 print('checked',len(results),sum(v['n'] for v in results),max(v['best'] for v in results))
if __name__=='__main__':check()
~~~~~

## 早期/扩样-02/cab_ign.py

原文 SHA-256 679a0e09f0405b37c15bde9dae4e6144bae2b611b3a6d8cff0613f66f4005bc6

~~~~~python
from approve11 import *
from run_a import *
import expand_a
BASE=home
expand_a.BASE=BASE
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'卡比洛努姆测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'卡比洛努姆原件.json').read_text(encoding='utf8')):
  if not q['id'].startswith('cab_'):continue
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['key'];p=points(dict(file=q['file'],km=q['km']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='卡比洛努姆测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('卡比洛努姆参考请求.csv',logs);save('卡比洛努姆测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-02/cab_predict.py

原文 SHA-256 ab978801dc0dcfc5a814a59a383c40a99bf0d33f49d78f8015806e013b35560d

~~~~~python
from pathlib import Path as JobPath
import sys
job=JobPath(__file__).resolve().parent
sys.path.insert(0,str(job.parent/'扩样-01'))
from extra_prediction import *
from approve11 import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(4,46)]:
  name=f'aw_{x}_{y}.tif'
  for i,folder in enumerate(('aw3d30-v3.2','nasadem-hgt-v001')):
   f=local/folder/name
   if not f.is_file():continue
   meta=json.loads((local/'下载记录'/f'{i}_{name}.json').read_text(encoding='utf8'))
   assert f.resolve()==f and sha(f)==meta['sha256'] and meta['grid']==3600+i
   if i:comparator.catalogue()[x,y]=(f,meta['sha256'],meta['nodata'])
   else:single.manifest[f'{x},{y}']=dict(file=f.relative_to(A.parents[1]).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
def predict(f,src,k):
 xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
 h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
 v=dict(id=k,source=src,km=km,missing_ring=m)
 for scale,z in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
  v[scale+'up'],v[scale+'down']=pair(z,tv(z))
 return v
def run():
 prep()
 data=json.loads((job/'卡比洛努姆原件.json').read_text(encoding='utf8'))
 out=job/'卡比洛努姆预测.csv'
 old={(r['id'],r['source']):r for r in read(out)} if out.is_file() else {}
 for trial in range(241 if '--watch' in sys.argv else 1):
  register()
  for r in data:
   k=r['id'];f=A.parents[1]/r['file']
   assert f.resolve()==f and sha(f)==r['sha256']
   for src in ('JAXA','NASA'):
    if (k,src) in old:continue
    try:q=predict(f,src,k)
    except single.MissingData:continue
    if q['missing_ring']:continue
    old[k,src]=q
    table('卡比洛努姆预测.csv',list(old.values()))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/cabinet.py

原文 SHA-256 a2fa6302dcf50813259abe6b5db20ef9d0491fd8f2ff70d10f10a4d1b0ba73b0

~~~~~python
from approve11 import *
from partner_tdt import geom
from lxml import html
from urllib.parse import urljoin
import re
def run():
 dr=A/'公开原件核验'
 events={r['赛道ID']:r for r in read(A/'赛历线索.csv')}
 info=load(dr/'traildugrandcabillonum.fr.json')
 results=[];trees=[]
 for hit in info['links']:
  if hit.get('key') not in ('315360','315279'):continue
  k=hit['key'];official={'315360':487,'315279':280}[k]
  row=events[k];f=dr/(hit['geometry']['sha256']+'.gpx');raw=geom(f.read_bytes())
  assert raw['sha256']==f.stem and hit['ref']['页面摘要']==row['页面摘要'] and row['日期'].endswith('2026')
  page=dr/(hit['page_sha']+'.txt');assert sha(page)==hit['page_sha']
  doc=html.fromstring(page.read_bytes().decode('utf8','replace'))
  txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  assert hit['url'] in [urljoin(hit['page'],v) for v in doc.xpath('//a/@href')]
  assert ('13,9 km 487 m Dénivelé +' if official==487 else '7,3 km 280 m Dénivelé +') in txt
  meta=etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).find('.//{*}metadata')
  assert row['赛道页面']==meta.find('{*}link').get('href') and row['组别'] in meta.findtext('{*}name') and '2026' in meta.findtext('{*}name')
  p,=segments(f);t=tree(p);assert all(min(pair(t,u))<.90 for u in trees)
  trees.append(t)
  assert raw['p95']<=100 and abs(raw['actual']/float(row['公布公里'])-1)<.03
  idx='cab_2026_'+k
  results.append(dict(id=idx,year=2026,key=k,event=row['赛事'],group=row['组别'],family='ORG-cab',file='官方原版/'+idx+'.gpx',sha256=f.stem,coord=raw['coord'],km=raw['actual'],officialup=official,page=hit['page'],page_sha=hit['page_sha'],download=hit['url'],calendar=row['赛事页面'],published=row['公布公里'],calendarup=row['页面升'],calendardown=row['页面降'],meta_sha=row['页面摘要']))
 assert len(results)==2
 for r in read(home/'几何分组.csv')+load(home/'秩父原件.json')+load(home/'法日原件.json'):
  xy,=segments(root/r['file'])
  if xy[:,0].max()<4 or xy[:,0].min()>5 or xy[:,1].max()<46 or xy[:,1].min()>47:continue
  assert all(max(pair(t,tree(xy)))<.4 for t in trees)
 print([(r['id'],r['km'],r['officialup'],r['calendarup']) for r in results])
 put('卡比洛努姆原件.json',json.dumps(results,ensure_ascii=False,indent=1))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/check_hk_guard.py

原文 SHA-256 f6ef96a630ac9edb862a161baede023123b02272eeaf9cadb4e80abfcaab7ab5

~~~~~python
from pathlib import Path
import sys,os
_base=Path(__file__).resolve().parent
sys.path.insert(0,str((_base.parent if _base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')/'扩样-01'))
from extra_prediction import field,nsample,profile,tv
from combined import *
from guard_profile import blend,protection
B=home if home.parent.name=='高程研究' else W/'扩样-02'
C=W/'中国赛道验证'
def block(y):
 return np.add.reduceat(np.maximum(0,np.diff(y)[:,None]*[1,-1]),np.arange(0,len(y)-1,25),axis=0)
def run():
 assert sha(home/'横坡系数.json')=='c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659'
 w=load(home/'横坡系数.json')['地区']['中国']
 for name,h in load(C/'lock.json')['hashes'].items():
  if name in ['points.npz','predictions.npz','forecast.csv']:assert sha(C/name)==h
 pts=np.load(C/'points.npz');old=np.load(C/'predictions.npz')
 db={q['id']:q for q in read(C/'forecast.csv')}
 refs=defaultdict(list);srcfile=C/'激光验证'/'有效段分块.csv'
 digest=sha(srcfile)
 for r in read(srcfile):refs[r['编号'],r['源']].append(r)
 assert sha(srcfile)==digest
 out=[];details=[]
 for (rid,src),rows in refs.items():
  info=db[rid];k=info['key']
  p=pts[k][::2]
  h,miss=field(p) if src=='JAXA' else field(p,nsample,(0,0))
  a,b,c=profile(h,float(info['km']))
  np.testing.assert_allclose(b,old[src+'_'+k+'_4'],rtol=0,atol=1e-6)
  base=old[src+'_'+k+'_0']
  delta,edge,risk=protection(p,h,w,a,b,c,base)
  z,t=blend(b,edge,delta)
  valid=np.array([int(q['有效'])>0 for q in rows])
  if valid.mean()<.90:continue
  ref=np.array([[float(q['激光升']),float(q['激光降'])] for q in rows if q['有效']=='1'])
  olderr=block(b)[valid]-ref;newerr=block(z)[valid]-ref
  prev=np.array([[float(q['升偏差']),float(q['降偏差'])] for q in rows if q['有效']=='1'])
  np.testing.assert_allclose(olderr,prev,rtol=0,atol=1e-5)
  reg=dict(编号=rid,赛事=info['event'],源=src,块数=len(valid),有效=int(valid.sum()),完整=int(valid.all()),升降调整=delta)
  for label,errors in [('原',olderr),('试验',newerr)]:
   reg[label+'分块']=abs(errors).max(1).mean()
   reg[label+'平均方向偏差']=errors.mean()
   reg[label+'全程']=abs(errors.sum(0)).max() if valid.all() else ''
  out.append(reg)
  for i,j in enumerate(np.flatnonzero(valid)):
   details.append(dict(编号=rid,源=src,公里=rows[j]['起点公里'],原升差=olderr[i,0],原降差=olderr[i,1],试验升差=newerr[i,0],试验降差=newerr[i,1]))
 sums=[]
 for src in ('JAXA','NASA'):
  for scope in ('分块','全程'):
   sub=[v for v in out if v['源']==src and v['原'+scope]!='']
   family=sorted(set(v['赛事'] for v in sub))
   r=dict(源=src,统计=scope,条数=len(sub),赛事数=len(family),有效块=sum(v['有效'] for v in sub))
   for label in ['原','试验']:
    r[label+'路线均值']=np.mean([v[label+scope] for v in sub])
    r[label+'赛事均值']=np.mean([np.mean([v[label+scope] for v in sub if v['赛事']==g]) for g in family])
   r['改善路线']=sum(v['试验'+scope]<v['原'+scope] for v in sub)
   sums.append(r);print(src,scope,len(sub),len(family),r['有效块'],*[round(r[k],3) for k in list(r)[5:]])
 table('香港横坡分块.csv',details);table('香港横坡逐线.csv',out);table('香港横坡汇总.csv',sums);put('香港横坡证据.txt',digest+'\n')
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/check_hk_scale.py

原文 SHA-256 9882047d76bfc988f9a40ed30f0c05ffce52c5956fc9edfd106f1bb210b4a9bf

~~~~~python
from pathlib import Path
import sys,os
_base=Path(__file__).resolve().parent
sys.path.insert(0,str((_base.parent if _base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')/'扩样-01'))
from extra_prediction import field,nsample,profile,tv
from combined import *
from scale_profile import blend
B=home if home.parent.name=='高程研究' else W/'扩样-02'
C=W/'中国赛道验证'
def block(y):
 return np.add.reduceat(np.maximum(0,np.diff(y)[:,None]*[1,-1]),np.arange(0,len(y)-1,25),axis=0)
def run():
 assert sha(home/'尺度系数.json')=='ea5a3320b84b4fad6cb35b3dfc8381bc8e3de096893d97e5ab99a169b5bc60bd'
 w=load(home/'尺度系数.json')['地区']['中国']
 for name,h in load(C/'lock.json')['hashes'].items():
  if name in ['points.npz','predictions.npz','forecast.csv']:assert sha(C/name)==h
 pts=np.load(C/'points.npz');old=np.load(C/'predictions.npz')
 db={q['id']:q for q in read(C/'forecast.csv')}
 refs=defaultdict(list);srcfile=C/'激光验证'/'有效段分块.csv'
 digest=sha(srcfile)
 for r in read(srcfile):refs[r['编号'],r['源']].append(r)
 assert sha(srcfile)==digest
 out=[];details=[]
 for (rid,src),rows in refs.items():
  info=db[rid];k=info['key']
  p=pts[k][::2]
  h,miss=field(p) if src=='JAXA' else field(p,nsample,(0,0))
  a,b,c=profile(h,float(info['km']))
  np.testing.assert_allclose(b,old[src+'_'+k+'_4'],rtol=0,atol=1e-6)
  base=old[src+'_'+k+'_0']
  delta=np.clip(w[0]*(tv(b)-tv(base))*.5+w[1]*(tv(a)-tv(c))*.5,(tv(c)-tv(b))*.25,(tv(a)-tv(b))*.25)
  z,t=blend(b,a if delta>0 else c,delta)
  valid=np.array([int(q['有效'])>0 for q in rows])
  if valid.mean()<.90:continue
  ref=np.array([[float(q['激光升']),float(q['激光降'])] for q in rows if q['有效']=='1'])
  olderr=block(b)[valid]-ref;newerr=block(z)[valid]-ref
  prev=np.array([[float(q['升偏差']),float(q['降偏差'])] for q in rows if q['有效']=='1'])
  np.testing.assert_allclose(olderr,prev,rtol=0,atol=1e-5)
  reg=dict(编号=rid,赛事=info['event'],源=src,块数=len(valid),有效=int(valid.sum()),完整=int(valid.all()),升降调整=delta)
  for label,errors in [('原',olderr),('试验',newerr)]:
   reg[label+'分块']=abs(errors).max(1).mean()
   reg[label+'平均方向偏差']=errors.mean()
   reg[label+'全程']=abs(errors.sum(0)).max() if valid.all() else ''
  out.append(reg)
  for i,j in enumerate(np.flatnonzero(valid)):
   details.append(dict(编号=rid,源=src,公里=rows[j]['起点公里'],原升差=olderr[i,0],原降差=olderr[i,1],试验升差=newerr[i,0],试验降差=newerr[i,1]))
 sums=[]
 for src in ('JAXA','NASA'):
  for scope in ('分块','全程'):
   sub=[v for v in out if v['源']==src and v['原'+scope]!='']
   family=sorted(set(v['赛事'] for v in sub))
   r=dict(源=src,统计=scope,条数=len(sub),赛事数=len(family),有效块=sum(v['有效'] for v in sub))
   for label in ['原','试验']:
    r[label+'路线均值']=np.mean([v[label+scope] for v in sub])
    r[label+'赛事均值']=np.mean([np.mean([v[label+scope] for v in sub if v['赛事']==g]) for g in family])
   r['改善路线']=sum(v['试验'+scope]<v['原'+scope] for v in sub)
   sums.append(r);print(src,scope,len(sub),len(family),r['有效块'],*[round(r[k],3) for k in list(r)[5:]])
 table('香港尺度分块.csv',details);table('香港尺度逐线.csv',out);table('香港尺度汇总.csv',sums);put('香港尺度证据.txt',digest+'\n')
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/check_seven.py

原文 SHA-256 15e74b14c97a9df1a9980a252329094ea58400f1b6930d46af3738ac31255b1c

~~~~~python
from combined import *
from lxml import html
from urllib.parse import urljoin
from functools import lru_cache
from ftr_gsi import pix
B=home if home.parent.name=='高程研究' else W/'扩样-02'
def get(f):return read(B/f) if (B/f).is_file() else []
@lru_cache(180)
def tile(file,digest):
 path=B/file
 assert path.resolve()==path and path.is_relative_to(B) and sha(path)==digest
 v=np.genfromtxt(path,delimiter=',');assert v.shape==(256,256)
 return v
def proof(r,ref):
 f=root/r['file'];assert f.resolve()==f and f.is_relative_to(root/'官方原版') and sha(f)==r['sha256']
 source=A/'公开原件核验'/(r['page_sha']+'.txt')
 assert sha(source)==r['page_sha']
 doc=html.fromstring(source.read_bytes().decode('utf8','replace'))
 assert r['download'] in [urljoin(r['page'],u) for u in doc.xpath('//a/@href')]
 p=points(r);n=len(p)
 if r['id'].startswith('gap'):
  text=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  assert r['source'] in text
  z=[]
  for row in get('加普参考请求.csv'):
   if row['key']!=r['key']:continue
   assert len(z)==int(row['start'])
   blob=B/row['path'];assert sha(blob)==row['sha256']
   z.extend(parse(p[len(z):len(z)+int(row['n'])],blob.read_bytes()))
  z=np.asarray(z)
 else:
  label='秩父' if r['id'].startswith('ftr') else '富士'
  db={(int(q['i']),int(q['j'])):tile(q['file'],q['sha256']) for q in get(label+'测绘来源.csv')}
  z=np.zeros(n);weights=np.zeros(n)
  for x,y,w in pix(p):
   vals=np.array([db[i//256,j//256][j%256,i%256] for i,j in zip(x,y)])
   z+=np.where(w>1.e-10,w*vals,0)
   weights+=w
  assert np.max(abs(weights-1))<1.e-7
 assert len(z)==n==int(ref['n']) and int(ref['missing'])==int(np.sum(~np.isfinite(z)))
 if int(ref['missing']):return None
 delta=np.diff(smooth(z,'tri',9))
 pair=[np.maximum(delta*s,0).sum() for s in (1,-1)]
 np.testing.assert_allclose(pair,[float(ref['up']),float(ref['down'])],rtol=0,atol=1.e-7)
 return pair
def roll():
 jobs=load(B/'秩父原件.json')+load(B/'法日原件.json')
 pred={(r['id'],r['source']):r for f in ['秩父预测.csv','法日预测.csv'] for r in get(f)}
 refs={r['id']:r for label in ('秩父','富士') for r in get(label+'地形参考.csv') if r['span']=='80'}
 for r in get('加普测绘结果.csv'):refs[r['id']]=dict(n=r['n'],missing=r['missing'],up=r['up80'],down=r['down80'])
 assert len(jobs)==7
 stage=[];complete=0
 for r in jobs:
  k=r['id'];official=k.startswith('gap')
  v=dict(编号=k,组别=r['group'],实测公里=round(r['km'],3),官网升=r.get('officialup') or '',官网降=r.get('officialdown') or '',赛历升=r.get('calendarup',r.get('up')),赛历降=r.get('calendardown',r.get('down')),地形来源='IGN RGE ALTI' if official else 'GSI DEM z14',总点数='',缺点='',地形升='',地形降='',官网误差='',赛历差='',JAXA升='',JAXA降='',JAXA误差='',NASA升='',NASA降='',NASA误差='',状态='待测绘',来源=r['page'],原件=r['file'],sha256=r['sha256'])
  stage.append(v)
  if k not in refs:continue
  ref=refs[k];v.update(总点数=ref['n'],缺点=ref['missing'])
  pair=proof(r,ref)
  if pair is None:v['状态']='缺测';continue
  u,d=pair
  v.update(地形升=round(u,2),地形降=round(d,2),赛历差=round(max(abs(u-float(v['赛历升'])),abs(d-float(v['赛历降']))),2),状态='待预测')
  if official:v['官网误差']=round(max(abs(u-v['官网升']),abs(d-v['官网降'])),2)
  for src in ('JAXA','NASA'):
   if (k,src) not in pred:continue
   q=pred[k,src];assert abs(float(q['km'])-float(r['km']))<1.e-5
   a,b=float(q['80up']),float(q['80down'])
   v[src+'升']=round(a,2);v[src+'降']=round(b,2);v[src+'误差']=round(max(abs(a-u),abs(b-d)),2)
  if all((k,src) in pred for src in ('JAXA','NASA')):
   complete+=1;v['状态']='官网成对' if official else '仅地形验证'
 table('新增七条核验.csv',stage)
 def val(x):return str(x) if x!='' else '—'
 md=f"""# 新增法日赛事测绘回放

更新于 {now()}。已完成两套单源对照 {complete}/7 条。独立于 [576 条候选统计](统一进度.md) 和 [257 条开发样本](修正结论.md)，本批没有用于拟合。只验证冻结的 1.3.0。区分同一页面明确公布的升降与赛历记录。保留赛历差异，不作算法标签。

|组别|地形升/降 m|JAXA 误差 m|NASA 误差 m|官网误差 m|状态|
|---|---:|---:|---:|---:|---|
"""
 for r in stage:md+=f"|[{r['组别']}]({r['来源']})|{val(r['地形升'])} / {val(r['地形降'])}|{val(r['JAXA误差'])}|{val(r['NASA误差'])}|{val(r['官网误差'])}|{r['状态']}|\n"
 md+="""
[原件与逐项数值](新增七条核验.csv) · [秩父证据](秩父原件.json) · [富士和加普证据](法日原件.json)

每条按原版坐标约 10 米取点，以 80 米跨度三角平滑。法国从 IGN 原始响应复算并检查点序、坐标和来源。日本逐幅验哈希，用国土地理院公开的第 14 级 DEM 格网双线性插值。误差均取升降两方向绝对值中的较大者。地表格网不能完全代表桥隧路面，分辨率与垂直精度也不同。本批赛事不足以概括整个地区。
"""
 for v in stage:
  if v['官网升']!='':md+=f"\n- {v['组别']} 官网 {v['官网升']}/{v['官网降']} 米，赛历 {v['赛历升']}/{v['赛历降']} 米。两项来源保留，未判定哪个统计口径正确。\n"
 md+="""
- 秩父三组 GPX 标注 11 月 9 日更新，缺少对应赛历的内部编号。富士山官网含路线调整提示。日本五条不作同版官方升降样本，只保留实际下载版本的几何和地形验证。
- 计算脚本 check_seven.py 可单次重算，加 --watch 可等待本地采样任务，最多跟踪 4 小时。所有来源在本目录及相邻扩样目录留存。
"""
 put('新增七条报告.md',md)
 print(now(),len(refs),len(pred),complete,flush=True)
 return len(refs)==7 and len(pred)==14
if __name__=='__main__':
 for i in range(241 if '--watch' in sys.argv else 1):
  if i:time.sleep(60)
  try:
   if roll():break
  except (FileNotFoundError,PermissionError,json.JSONDecodeError):
   if '--watch' not in sys.argv:raise
   print(now(),'deferred',flush=True)
~~~~~

## 早期/扩样-02/coherent.py

原文 SHA-256 d95b322393d70d72b2cb561177483dcaafefcb843dfd9114c16eafbf03e2ef08

~~~~~python
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as gauss
import numpy as np
def direct(a):
 n=a.shape[-1]
 t=np.arange(n)
 z=CubicSpline(t,a,axis=-1)(np.arange(2*n-1)/2)
 def tri(x):
  q=np.r_[2*x[0]-x[4:0:-1],x,2*x[-1]-x[-2:-6:-1]]
  return np.convolve(np.convolve(q,np.ones(5)/5,'valid'),np.ones(5)/5,'valid')[::2]
 return np.asarray([tri(q) for q in z])
def sides(p,centre,sampler,offset):
 scale=np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
 a=np.gradient(p,axis=0)*scale
 norm=np.column_stack([-a[:,1],a[:,0]])/np.maximum(np.linalg.norm(a,axis=1)[:,None],1.e-9)
 c=p+np.array(offset)/scale
 z=sampler(np.vstack([c+15*norm/scale,c-15*norm/scale])).reshape(2,-1)
 return np.vstack([centre,z])
def trial(start,swath):
 if len(start)<12 or not np.isfinite(swath).all():return start,0.
 direct_z=direct(swath)
 small=direct_z-gauss(direct_z,3,axis=1)
 diff=gauss(np.mean((small[1:]-small[0])**2,axis=0),5)
 power=gauss(small[0]**2,5)
 trust=(power/(power+.25+8*diff))**2
 weight=trust*np.minimum(1,np.minimum(np.arange(len(start)),np.arange(len(start))[::-1])/4)
 y=start+weight*(direct_z[0]-start)
 if np.abs(np.diff(y)).sum()>np.abs(np.diff(swath[0])).sum()+1e-7:return start,0.
 return y,float(weight.mean())
~~~~~

## 早期/扩样-02/combined.py

原文 SHA-256 bb097741747c1ae5cc3e0084da56f5ec6fc8f5f1168ab3c6ea1a8ed1d19d235b

~~~~~python
from approve11 import *
import time
from collections import defaultdict,Counter
from datetime import datetime,timezone,timedelta
def now():return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
def preds():
 db={}
 for f in [W/'JAXA单源-04'/'replay.csv',A/'预测增补.csv',A/'官网预测.csv',A/'GRF预测.csv',A/'跨批预测.csv']:
  for r in read(f):
   key=(r['id'],r['source']);assert key not in db and r.get('status','OK')=='OK'
   db[key]=r
 return db
def choose(data,info):
 neighbors=defaultdict(dict)
 for r in read(home/'近重复配对.csv'):
  i,j=r['one'],r['two'];neighbors[i][j]=neighbors[j][i]=float(r['score'])
 keep={};skips=[]
 for k in sorted(data,key=lambda k:(-int(info[k]['year']),float(info[k]['p95']),k)):
  tied=neighbors[k].keys() & keep.keys()
  if not tied:keep[k]=data[k];continue
  j=max(sorted(tied),key=neighbors[k].get)
  skips.append(dict(原件=k,代表=j,双向较小重合率=neighbors[k][j],家族=info[k]['cohort']))
 assert len(keep)+len(skips)==len(data)
 return keep,skips
def cohort():
 old=read(A/'全部有效路线.csv')
 data={r['编号']:r for r in old}
 for s in read(home/'通过复核11条.csv'):
  k=s['id'];assert k not in data
  data[k]=dict(编号=k,地区=s['region'],赛事=s['event'],年份=s['year'],组别=s['group'],平台=s['platform'],线路家族=s['family'],官方升=s['up'],官方降=s['down'],地形升=s['refup'],地形降=s['refdown'],地形来源=s['source'],证据相对高程研究=s['evidence'],页面=s['page'],文件相对tracks=s['file'],sha256=s['sha256'])
 assert len(data)==len(old)+11
 return data
def add(r,meta,p):
 k=r['编号']
 assert r['sha256']==meta['sha256'] and r['文件相对tracks']==meta['file']
 assert (W/r['证据相对高程研究']).is_file()
 result={q:r[q] for q in ['编号','地区','赛事','年份','组别','平台','线路家族','官方升','官方降','地形升','地形降','地形来源','证据相对高程研究','页面','文件相对tracks','sha256']}
 result.update(公里=meta['km'],家族=meta['cohort'])
 u,d=float(r['地形升']),float(r['地形降'])
 for src in ('JAXA','NASA'):
  pr=p[k,src];assert abs(float(pr['km'])-float(meta['km']))<1.e-4
  for key,ver in [('base','基线'),('80','')]:
   m,n=float(pr[key+'up']),float(pr[key+'down'])
   assert all(math.isfinite(v) and v>=0 for v in [m,n,u,d])
   if src=='JAXA' and not ver and 'JAXA升' in r:
    assert max(abs(m-float(r['JAXA升'])),abs(n-float(r['JAXA降'])))<.00501
   result.update({src+ver+'升':m,src+ver+'降':n,src+ver+'误差':max(abs(m-u),abs(n-d))})
 gap=[float(r['官方升'])-u,float(r['官方降'])-d]
 result.update(官方减地形升=round(gap[0],2),官方减地形降=round(gap[1],2),复核方向='、'.join(t for t,v in zip('升降',gap) if abs(v)>max(50,.05*float(r['官方'+t]))))
 return result
def show(data,k):return '、'.join(f'{k} {n}' for k,n in Counter(r[k] for r in data).most_common())
def stats(rows):
 summary=[]
 for tag,rr in [('整体',rows)]+[(c,[r for r in rows if r['地区']==c]) for c in sorted({r['地区'] for r in rows})]:
  for src in ['JAXA','NASA']:
   for ver in ['基线','']:
    er=np.array([r[src+ver+'误差'] for r in rr])
    fam=defaultdict(list)
    for e,r in zip(er,rr):fam[r['家族']].append(e)
    summary.append(dict(地区=tag,单源=src,版本=ver or '1.3.0',路线=len(rr),家族=len(fam),均值=round(er.mean(),2),中位数=round(np.median(er),2),P90=round(np.quantile(er,.90),2),家族等权=round(float(np.mean([np.mean(x) for x in fam.values()])),2)))
 return summary
def run():
 p=preds();meta={r['id']:r for r in read(home/'几何分组.csv')};raw=cohort()
 data={k:add(r,meta[k],p) for k,r in raw.items()}
 chosen,skips=choose(data,meta);items=list(chosen.values())
 for r in data.values():r.update(代表资格='是' if r['编号'] in chosen else '近重复')
 assert len(set(r['sha256'] for r in data.values()))==len(data)
 summary=stats(items);n=len(items);count=len(set(r['家族'] for r in items))
 flags=sorted([r for r in data.values() if r['复核方向']],key=lambda r:-max(abs(r['官方减地形升']),abs(r['官方减地形降'])))
 table('全部具备参考.csv',list(data.values()));table('有效代表.csv',items);table('近重复归属.csv',skips)
 table('差异复核.csv',flags);table('单源分层结果.csv',summary)
 rawstatus=load(A/'存量进度.json');hk=load(W/'中国赛道验证'/'激光验证'/'进度.json')
 sites=[load(f) for f in (A/'公开原件核验').glob('*.json')]
 links=[x for s in sites for x in s['links']]
 jsonstat=dict(更新=now(),验过的原件=len(meta),完整参考=len(data),近重复=len(skips),代表=n,家族=count,复核差异=len(flags),里程碑缺口={str(i):max(0,i-n) for i in [500,1000,2000,3000]},检索网站=len(sites),直接链接=len(links),编号匹配=sum(v['state'].startswith('编号年份') for v in links),同里程=sum(v['state'].startswith('同里程') for v in links),存量状态=rawstatus,香港=hk)
 put('汇总.json',json.dumps(jsonstat,indent=1,ensure_ascii=False))
 md=f"""# 扩样与单源验证

{jsonstat['更新']} 北京时间。**具备完整参考 {len(data)} 条，按几何去重后 {n} 条，来自 {count} 个线路家族。** 代表路线数用于保守跟踪扩样节点，家族数用于评估独立性。

[去重代表](有效代表.csv) · [全部参考](全部具备参考.csv) · [近重复归属](近重复归属.csv) · [官方差异](差异复核.csv) · [两套单源分层](单源分层结果.csv) · [可复算规则](核验设计.md)

|统计范围|条数|
|---|---:|
|原有 565 条中通过的原件|{len(data)-11}|
|跨批新核验通过的原件|11|
|有完整测绘但与入选路线高度重合|{len(skips)}|
|保留的代表路线|{n}|

新增的 11 条来自美国 Chattanooga、法国马提尼克岛和菲尼斯泰尔。[逐条核对](通过复核11条.csv)覆盖 69,175 个测绘采样点。主批次取上次完整汇总，目前继续运行。香港已验 {hk['verified']}/{hk['target']} 幅，法国存量 {rawstatus['法国复核']}/{rawstatus['法国计划']} 条。不同进程最多有数分钟的时间差，原件质量和测绘缺失均可影响最终计数。

分地区为 {show(items,'地区')}。按发布渠道为 {show(items,'平台')}。同家族的路线不分配到训练和测试两侧。完整参考中有 {len(flags)} 条的官方升或降与地形参考同时相差超过 50 米及公布值的 5%，只提示复核，见[历史证据](../官方数据异常台账.md)。

|里程碑|还需代表路线|用途|
|---|---:|---|
|500|{max(0,500-n)}|复核工程可重复性|
|1,000|{max(0,1000-n)}|首批选择器|
|2,000|{max(0,2000-n)}|跨区泛化|
|3,000|{max(0,3000-n)}|完整研究规划规模|

已查 {len(sites)}/296 个赛站，发现 {len(links)} 个公开链接，编号和年份初筛相符 {jsonstat['编号匹配']} 条，仅匹配里程 {jsonstat['同里程']} 条。未经去重与版本、地形复核的候选不计入上表。

## 冻结算法回放

先取每条路线升和降中较大的绝对误差，再按路线或家族汇总，均以米计。统一采用约 80 米跨度的地形参考。两种 DEM 独立计算。部分区域曾参与开发，不能作为未见样本精度承诺。

|来源|版本|路线均值|中位数|P90|家族等权|
|---|---|---:|---:|---:|---:|
"""
 for r in summary[:4]:md+='|'+'|'.join(str(r[k]) for k in ['单源','版本','均值','中位数','P90','家族等权'])+'|\n'
 put('统一进度.md',md)
 print(now(),len(data),len(skips),n,count,len(flags),len(sites),flush=True)
 return rawstatus['状态']!='运行中' and hk['verified']==hk['target'] and len(sites)==296 and len(data)==rawstatus['A']+25
if __name__=='__main__':
 watch='--watch' in sys.argv
 for i in range(361 if watch else 1):
  if i:time.sleep(120)
  try:
   if run():break
  except (PermissionError,FileNotFoundError,json.JSONDecodeError):
   if not watch:raise
   print(now(),'wait for complete snapshot',flush=True)
~~~~~

## 早期/扩样-02/cv_jaxa.py

原文 SHA-256 f161883dd4363bd9195f906409294d9b397ab1812091b7a312cfa9cd3852ac19

~~~~~python
"""Development-only, label-independent grouping. Fit only JAXA, then separately score either sensor."""
from combined import *
from scipy.optimize import minimize
def base_data():
 snap=home/'开发快照257.csv'
 if not snap.exists():snap=home/'有效代表.csv'
 assert sha(snap)=='144dcd10be6c665d017853e7b4ed5761aaa2066b217cf6b23b42aeb29a8c8e03'
 assert sha(home/'核验设计.md')=='bdc0444b64d50b6d7def6b0bf7a9a8e6d40ba1917a98a246aca36f63413751de'
 rows=read(snap)
 ids=[v['编号'] for v in rows];fam=np.array([v['家族'] for v in rows]);region=np.array([v['地区'] for v in rows])
 ref=np.array([[float(v[s]) for s in ['地形升','地形降']] for v in rows])
 assert len(rows)==257 and len(set(fam))==51
 return ids,fam,region,ref
def features(ids,source):
 db={k:r for (k,s),r in preds().items() if s==source}
 km=np.array([float(db[k]['km']) for k in ids])
 def uv(label):return np.array([[float(db[k][label+s]) for s in ['up','down']] for k in ids])
 a,b,c=uv('40'),uv('80'),uv('120')
 assert min((a-b).min(),(b-c).min())>-1.e-5
 def level(q):return q.mean(1)/km
 base=level(b)
 axes=np.stack([base,(level(a)-base),(base-level(c)),base-level(uv('base')),abs(b[:,0]-b[:,1])/(10+b.sum(1))],axis=1)
 return axes,b,km,level(c)-base,level(a)-base
def fit(x,y,group):
 cnt=Counter(group);wt=np.array([1/cnt[f] for f in group]);wt/=wt.sum()
 mu=wt@x;std=np.sqrt(wt@((x-mu)**2))+1.e-6
 z=np.column_stack([np.ones(len(x)),np.clip((x-mu)/std,-3.,3.)])
 penalty=np.array([.01]+[.1]*x.shape[1])
 def step(w):
  r=z@w-y;h=np.sqrt(1+r*r)
  return wt@(h-1)+.5*penalty@(w*w), z.T@(wt*r/h)+penalty*w
 res=minimize(step,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'gtol':1e-9,'ftol':1e-12})
 if not res.success:raise ValueError(res.message)
 return dict(mu=mu.tolist(),std=std.tolist(),w=res.x.tolist())
def freeze():
 ids,fam,region,ref=base_data();x,b,km,*_=features(ids,'JAXA')
 y=(ref-b).mean(1)/km
 params=dict(source='JAXA',created=now(),code=sha(home/'cv_jaxa.py'),models={})
 for tag,groups in [('家族',fam),('地区',region)]:
  params['models'][tag]={}
  for g in sorted(set(groups)):
   tr=groups!=g
   assert not set(fam[tr]).intersection(fam[~tr])
   params['models'][tag][g]=fit(x[tr],y[tr],fam[tr])
 path=home/'按组封存.json'
 assert path.resolve()==path
 with path.open('x',encoding='utf8') as f:json.dump(params,f,ensure_ascii=False,indent=1)
 print('frozen',sha(path))
def compare(tag,src,rows):
 fam=sorted(set(r['家族'] for r in rows))
 metrics={}
 for col in ('原误差','试验误差'):
  vals=np.array([r[col] for r in rows]);arr=np.array([np.mean([r[col] for r in rows if r['家族']==g]) for g in fam])
  metrics[col]=arr
  metrics[col+'均值']=float(vals.mean())
  metrics[col+'P90']=float(np.quantile(vals,.90))
 d=metrics['试验误差']-metrics['原误差']
 low,high=np.quantile(np.random.default_rng(20261224).choice(d,(10000,len(d))).mean(axis=1),[.025,.975])
 a,b=[float(metrics[c].mean()) for c in ('原误差','试验误差')]
 return dict(留出=tag,单源=src,路线数=len(rows),家族数=len(fam),原家族=a,试验家族=b,改善百分比=100*(1-b/a),区间低=float(low),区间高=float(high),原均值=metrics['原误差均值'],试验均值=metrics['试验误差均值'],原P90=metrics['原误差P90'],试验P90=metrics['试验误差P90'],改善家族=int((d<0).sum()))
def score(h):
 path=home/'按组封存.json';assert sha(path)==h
 model=load(path);assert model['code']==sha(home/'cv_jaxa.py') and model['source']=='JAXA'
 ids,fam,region,ref=base_data();detail=[];summary=[];groupscore=[]
 for src in ('JAXA','NASA'):
  x,b,km,lo,hi=features(ids,src)
  for tag,groups in [('家族',fam),('地区',region)]:
   vals=[]
   for i,k in enumerate(ids):
    p=model['models'][tag][groups[i]]
    z=np.r_[1,np.clip((x[i]-p['mu'])/p['std'],-3.,3.)]
    delta=np.clip(z@p['w'],lo[i],hi[i])*km[i]
    y=b[i]+delta
    assert abs((y[0]-y[1])-(b[i,0]-b[i,1]))<1e-7 and min(y)>=-1e-7
    vals.append(dict(编号=k,家族=fam[i],地区=region[i],留出=tag,单源=src,公里=km[i],同向变化=delta,原升=b[i,0],原降=b[i,1],试验升=y[0],试验降=y[1],地形升=ref[i,0],地形降=ref[i,1],原误差=max(abs(b[i]-ref[i])),试验误差=max(abs(y-ref[i]))))
   summary.append(compare(tag,src,vals));detail.extend(vals)
   for regionkey in sorted(set(region)):
    g=[r for r in vals if r['地区']==regionkey];groupscore.append(dict(地区=regionkey,**compare(tag,src,g)))
 table('修正试验逐线.csv',detail);table('修正试验汇总.csv',summary);table('修正试验地区.csv',groupscore)
 first,second=summary[:2]
 gate=dict(家族改善至少百分之五=first['改善百分比']>=5,区间上界小于零=first['区间高']<0,尾部未退化=first['试验P90']<=first['原P90'],跨区未退化=second['试验家族']<=second['原家族'])
 put('修正判定.json',json.dumps(dict(封存=h,时间=now(),条件=gate,可进入剖面验证=all(gate.values())),ensure_ascii=False,indent=1))
 for r in summary:print(r['单源'],r['留出'],*[round(r[k],2) for k in ['原家族','试验家族','改善百分比','区间低','区间高','原P90','试验P90']])
 print(gate)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='score':score(sys.argv[2])
 else:raise ValueError('freeze or score')
~~~~~

## 早期/扩样-02/cv_slope.py

原文 SHA-256 34fd689e4b81782bd76dae648cda29a95464eaf8a8764ec24a07794683aca31c

~~~~~python
"""Development-only, label-independent grouping. Fit only JAXA, then separately score either sensor."""
from combined import *
from scipy.optimize import minimize
def base_data():
 snap=home/'开发快照257.csv'
 if not snap.exists():snap=home/'有效代表.csv'
 assert sha(snap)=='144dcd10be6c665d017853e7b4ed5761aaa2066b217cf6b23b42aeb29a8c8e03'
 assert sha(home/'核验设计.md')=='bdc0444b64d50b6d7def6b0bf7a9a8e6d40ba1917a98a246aca36f63413751de'
 rows=read(snap)
 ids=[v['编号'] for v in rows];fam=np.array([v['家族'] for v in rows]);region=np.array([v['地区'] for v in rows])
 ref=np.array([[float(v[s]) for s in ['地形升','地形降']] for v in rows])
 assert len(rows)==257 and len(set(fam))==51
 return ids,fam,region,ref
def features(ids,source):
 db={k:r for (k,s),r in preds().items() if s==source}
 km=np.array([float(db[k]['km']) for k in ids])
 def uv(label):return np.array([[float(db[k][label+s]) for s in ['up','down']] for k in ids])
 a,b,c=uv('40'),uv('80'),uv('120')
 assert min((a-b).min(),(b-c).min())>-1.e-5
 def level(q):return q.mean(1)/km
 base=level(b)
 axes=np.stack([base,(level(a)-base),(base-level(c)),base-level(uv('base')),abs(b[:,0]-b[:,1])/(10+b.sum(1))],axis=1)
 records={r['id']:r for r in read(home/(source+'地形特征.csv'))}
 assert set(records)==set(ids)
 variables=[key for key in records[ids[0]] if key not in ('id','n','missing')]
 extra=np.array([[float(records[k][q]) for q in variables] for k in ids])
 return np.column_stack([axes,extra]),b,km,level(c)-base,level(a)-base
def fit(x,y,group):
 cnt=Counter(group);wt=np.array([1/cnt[f] for f in group]);wt/=wt.sum()
 mu=wt@x;std=np.sqrt(wt@((x-mu)**2))+1.e-6
 z=np.column_stack([np.ones(len(x)),np.clip((x-mu)/std,-3.,3.)])
 penalty=np.array([.01]+[.1]*x.shape[1])
 def step(w):
  r=z@w-y;h=np.sqrt(1+r*r)
  return wt@(h-1)+.5*penalty@(w*w), z.T@(wt*r/h)+penalty*w
 res=minimize(step,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'gtol':1e-9,'ftol':1e-12})
 if not res.success:raise ValueError(res.message)
 return dict(mu=mu.tolist(),std=std.tolist(),w=res.x.tolist())
def freeze():
 ids,fam,region,ref=base_data();x,b,km,*_=features(ids,'JAXA')
 y=(ref-b).mean(1)/km
 params=dict(source='JAXA',created=now(),code=sha(home/'cv_slope.py'),models={})
 for tag,groups in [('家族',fam),('地区',region)]:
  params['models'][tag]={}
  for g in sorted(set(groups)):
   tr=groups!=g
   assert not set(fam[tr]).intersection(fam[~tr])
   params['models'][tag][g]=fit(x[tr],y[tr],fam[tr])
 path=home/'坡面封存.json'
 assert path.resolve()==path
 with path.open('x',encoding='utf8') as f:json.dump(params,f,ensure_ascii=False,indent=1)
 print('frozen',sha(path))
def compare(tag,src,rows):
 fam=sorted(set(r['家族'] for r in rows))
 metrics={}
 for col in ('原误差','试验误差'):
  vals=np.array([r[col] for r in rows]);arr=np.array([np.mean([r[col] for r in rows if r['家族']==g]) for g in fam])
  metrics[col]=arr
  metrics[col+'均值']=float(vals.mean())
  metrics[col+'P90']=float(np.quantile(vals,.90))
 d=metrics['试验误差']-metrics['原误差']
 low,high=np.quantile(np.random.default_rng(20261224).choice(d,(10000,len(d))).mean(axis=1),[.025,.975])
 a,b=[float(metrics[c].mean()) for c in ('原误差','试验误差')]
 return dict(留出=tag,单源=src,路线数=len(rows),家族数=len(fam),原家族=a,试验家族=b,改善百分比=100*(1-b/a),区间低=float(low),区间高=float(high),原均值=metrics['原误差均值'],试验均值=metrics['试验误差均值'],原P90=metrics['原误差P90'],试验P90=metrics['试验误差P90'],改善家族=int((d<0).sum()))
def score(h):
 path=home/'坡面封存.json';assert sha(path)==h
 model=load(path);assert model['code']==sha(home/'cv_slope.py') and model['source']=='JAXA'
 ids,fam,region,ref=base_data();detail=[];summary=[];groupscore=[]
 for src in ('JAXA','NASA'):
  x,b,km,lo,hi=features(ids,src)
  for tag,groups in [('家族',fam),('地区',region)]:
   vals=[]
   for i,k in enumerate(ids):
    p=model['models'][tag][groups[i]]
    z=np.r_[1,np.clip((x[i]-p['mu'])/p['std'],-3.,3.)]
    delta=np.clip(z@p['w'],lo[i],hi[i])*km[i]
    y=b[i]+delta
    assert abs((y[0]-y[1])-(b[i,0]-b[i,1]))<1e-7 and min(y)>=-1e-7
    vals.append(dict(编号=k,家族=fam[i],地区=region[i],留出=tag,单源=src,公里=km[i],同向变化=delta,原升=b[i,0],原降=b[i,1],试验升=y[0],试验降=y[1],地形升=ref[i,0],地形降=ref[i,1],原误差=max(abs(b[i]-ref[i])),试验误差=max(abs(y-ref[i]))))
   summary.append(compare(tag,src,vals));detail.extend(vals)
   for regionkey in sorted(set(region)):
    g=[r for r in vals if r['地区']==regionkey];groupscore.append(dict(地区=regionkey,**compare(tag,src,g)))
 table('坡面试验逐线.csv',detail);table('坡面试验汇总.csv',summary);table('坡面试验地区.csv',groupscore)
 first,second=summary[:2]
 gate=dict(家族改善至少百分之五=first['改善百分比']>=5,区间上界小于零=first['区间高']<0,尾部未退化=first['试验P90']<=first['原P90'],跨区未退化=second['试验家族']<=second['原家族'])
 reg=next(r for r in groupscore if r['单源']=='JAXA' and r['留出']=='地区' and r['地区']=='中国')
 gate['中国未退化']=reg['试验家族']<=reg['原家族']
 put('坡面判定.json',json.dumps(dict(封存=h,时间=now(),条件=gate,可进入剖面验证=all(gate.values())),ensure_ascii=False,indent=1))
 for r in summary:print(r['单源'],r['留出'],*[round(r[k],2) for k in ['原家族','试验家族','改善百分比','区间低','区间高','原P90','试验P90']])
 print(gate)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='score':score(sys.argv[2])
 else:raise ValueError('freeze or score')
~~~~~

## 早期/扩样-02/frjp_predict.py

原文 SHA-256 834fb5e49b863bce43adc44bb5aaabcd2523418457e7241ccc0e340e87ff9162

~~~~~python
from pathlib import Path as JobPath
import sys
job=JobPath(__file__).resolve().parent
sys.path.insert(0,str(job.parent/'扩样-01'))
from extra_prediction import *
from approve11 import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(138,35)]:
  name=f'aw_{x}_{y}.tif'
  for i,folder in enumerate(('aw3d30-v3.2','nasadem-hgt-v001')):
   f=local/folder/name
   if not f.is_file():continue
   meta=json.loads((local/'下载记录'/f'{i}_{name}.json').read_text(encoding='utf8'))
   assert f.resolve()==f and sha(f)==meta['sha256'] and meta['grid']==3600+i
   if i:comparator.catalogue()[x,y]=(f,meta['sha256'],meta['nodata'])
   else:single.manifest[f'{x},{y}']=dict(file=f.relative_to(A.parents[1]).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
def predict(f,src,k):
 xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
 h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
 v=dict(id=k,source=src,km=km,missing_ring=m)
 for scale,z in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
  v[scale+'up'],v[scale+'down']=pair(z,tv(z))
 return v
def run():
 prep()
 data=json.loads((job/'法日原件.json').read_text(encoding='utf8'))
 out=job/'法日预测.csv'
 old={(r['id'],r['source']):r for r in read(out)} if out.is_file() else {}
 for trial in range(241 if '--watch' in sys.argv else 1):
  register()
  for r in data:
   k=r['id'];f=A.parents[1]/r['file']
   assert f.resolve()==f and sha(f)==r['sha256']
   for src in ('JAXA','NASA'):
    if (k,src) in old:continue
    try:q=predict(f,src,k)
    except single.MissingData:continue
    if q['missing_ring']:continue
    old[k,src]=q
    table('法日预测.csv',list(old.values()))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/ftr_check.py

原文 SHA-256 4d5332ace65c5c0bc1d66797be144c9b4a9c8901e1f38b2a7dfea58f270b7bb9

~~~~~python
from approve11 import *
from lxml import html
from partner_tdt import geom
def work():
 dr=A/'公开原件核验'
 refs={r['赛道ID']:r for r in read(A/'赛历线索.csv')}
 jobs=[]
 for v in load(dr/'fun-trails.com.json')['links']:
  site=dr/(v['page_sha']+'.txt')
  assert sha(site)==v['page_sha'] and v['page']=='https://fun-trails.com/race/100k/course/'
  doc=html.fromstring(site.read_bytes().decode('utf8'))
  a=next(a for a in doc.xpath('//a[@href]') if a.get('href')==v['url'])
  label=' '.join(a.text_content().split())
  assert v['url'].startswith('https://fun-trails.com/race/100k/2024/wp-content/uploads/2026/11/')
  k,=v['candidates'];s=refs[k]
  assert s['日期']=='samedi 14 novembre 2026' and s['赛事网站']=='https://fun-trails.com/race/100k/' and s['国家']=='JP' and 'Chichibu' in s['赛事']
  group={'368203':'100MILE','368201':'100K','368202':'50K'}[k]
  assert s['组别']=='FTR'+group.removesuffix('K') and group in label.upper() and 'GPX' in label.upper()
  f=dr/(v['geometry']['sha256']+'.gpx')
  raw=geom(f.read_bytes());assert raw['sha256']==f.stem and raw['p95']<=100 and raw['maximum']<=500
  name=etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).findtext('.//{*}metadata/{*}name') or v['name']
  assert '秩父' in name and '奥武蔵' in name and name.upper().endswith(group)
  assert abs(raw['actual']/float(s['公布公里'])-1)<=.03
  idx='ftr_2026_'+k
  jobs.append(dict(id=idx,key=k,name=name,group=group,year=2026,event=s['赛事'],km=raw['actual'],sha256=f.stem,coord=raw['coord'],file='官方原版/'+idx+'.gpx',page=v['page'],page_sha=v['page_sha'],download=v['url'],label=label,date=s['日期'],metadata=s['赛事页面'],tdt=s['赛道页面'],meta_sha=s['页面摘要'],printed=s['公布公里'],up=s['页面升'],down=s['页面降'],source='主办方 11 月 GPX 原件与同年赛历同组别。GPX 内无平台赛道 ID，保留口径待核。'))
 trees=[]
 for j in jobs:
  p,=segments(dr/(j['sha256']+'.gpx'));trees.append(tree(p))
 for r in read(home/'几何分组.csv'):
  xy,=segments(root/r['file'])
  if xy[:,0].max()<139 or xy[:,0].min()>139.4 or xy[:,1].max()<35.75 or xy[:,1].min()>36.1:continue
  assert all(max(pair(q,tree(xy)))<.4 for q in trees)
 for i,t in enumerate(trees):
  overlap=max(min(pair(t,u)) for j,u in enumerate(trees) if i!=j)
  assert overlap<.9
  jobs[i]['overlap']=overlap
 print([(j['group'],j['label'],j['printed'],round(j['km'],2),round(j['overlap'],2))for j in jobs])
 put('秩父原件.json',json.dumps(jobs,ensure_ascii=False,indent=1))
if __name__=='__main__':work()
~~~~~

## 早期/扩样-02/ftr_gsi.py

原文 SHA-256 60d839c7ccf9fdf97f22c60548722f5759d506d16a9fe42de7387d75cf9d679a

~~~~~python
from approve11 import *
import requests,time
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
from threading import Event
stop=Event()
folder=home/'日本国土地理院'
def gettile(pair):
 i,j=pair
 assert 14460<i<14650 and 6300<j<6600
 f=folder/f'{i}_{j}.txt';assert f.resolve()==f and f.parent==folder
 url=f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{i}/{j}.txt'
 for t in range(3):
  if stop.is_set():raise RuntimeError('paused')
  if f.exists():b=f.read_bytes()
  else:
   time.sleep(1.7+4*t)
   try:
    r=requests.get(url,timeout=(12,45),allow_redirects=False)
    if r.status_code in [401,403,429]:stop.set();raise RuntimeError('denied')
    if r.status_code!=200:continue
    b=r.content
   except requests.RequestException:continue
  z=np.genfromtxt(io.BytesIO(b),delimiter=',')
  if z.shape!=(256,256) or np.nanmax(z)>4000 or np.nanmin(z)<-300:raise ValueError('grid error')
  if not f.exists():
   with f.open('xb') as g:g.write(b)
  return z,dict(i=i,j=j,file=f.relative_to(home).as_posix(),url=url,sha256=sha(f),utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat())
 raise RuntimeError('missing tile '+str(pair))
def pix(p):
 x,y=np.deg2rad(p.T)
 x=(x/np.pi+1)*.5*(256<<14)-.5;y=(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5
 for i,j in [(0,0),(0,1),(1,0),(1,1)]:
  q=np.floor(x).astype(int)+i;r=np.floor(y).astype(int)+j
  yield q,r,(1-abs(q-x))*(1-abs(r-y))
def run():
 assert folder.resolve()==folder and not folder.is_junction()
 folder.mkdir(exist_ok=True)
 db={};logs=[];rows=[]
 for r in sorted(load(home/'秩父原件.json'),key=lambda r:r['km']):
  f=root/r['file'];assert f.resolve()==f and sha(f)==r['sha256']
  p=points(r);xy=list(pix(p))
  new=sorted({(int(i),int(j)) for u,v,z in xy for i,j in zip(u//256,v//256)}-set(db))
  print(r['id'],len(p),len(new),flush=True)
  with ThreadPoolExecutor(2) as pool:
   for t,(z,q) in zip(new,pool.map(gettile,new)):
    db[t]=z;logs.append(q)
    if len(logs)%10==0:table('秩父测绘来源.csv',logs);print('tiles',len(logs),flush=True)
  table('秩父测绘来源.csv',logs)
  z=np.zeros(len(p))
  for u,v,weight in xy:
   value=np.array([db[i//256,j//256][j%256,i%256] for i,j in zip(u,v)])
   z+=np.where(weight>1.e-10,weight*value,0)
  n=int(np.sum(~np.isfinite(z)))
  for span in (40,80,120):
   dy=np.diff(smooth(z,'tri',1+span//10))
   rows.append(dict(id=r['id'],source='GSI Japan DEM z14',span=span,n=len(p),missing=n,up=np.maximum(dy,0).sum() if n==0 else '',down=np.maximum(-dy,0).sum() if n==0 else ''))
  table('秩父地形参考.csv',rows)
  print('end',r['id'],len(logs),n,flush=True)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/ftr_predict.py

原文 SHA-256 1111d2da18b4094c3a60b8b94f72a9e74cc82a5cb49615c0788b3628fdb56962

~~~~~python
from pathlib import Path as JobPath
import sys
job=JobPath(__file__).resolve().parent
sys.path.insert(0,str(job.parent/'扩样-01'))
from extra_prediction import *
from approve11 import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(139,35)]:
  name=f'aw_{x}_{y}.tif'
  for i,folder in enumerate(('aw3d30-v3.2','nasadem-hgt-v001')):
   f=local/folder/name
   if not f.is_file():continue
   meta=json.loads((local/'下载记录'/f'{i}_{name}.json').read_text(encoding='utf8'))
   assert f.resolve()==f and sha(f)==meta['sha256'] and meta['grid']==3600+i
   if i:comparator.catalogue()[x,y]=(f,meta['sha256'],meta['nodata'])
   else:single.manifest[f'{x},{y}']=dict(file=f.relative_to(A.parents[1]).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
def predict(f,src,k):
 xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
 h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
 v=dict(id=k,source=src,km=km,missing_ring=m)
 for scale,z in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
  v[scale+'up'],v[scale+'down']=pair(z,tv(z))
 return v
def run():
 prep()
 data=json.loads((job/'秩父原件.json').read_text(encoding='utf8'))
 out=job/'秩父预测.csv'
 old={(r['id'],r['source']):r for r in read(out)} if out.is_file() else {}
 for trial in range(241 if '--watch' in sys.argv else 1):
  register()
  for r in data:
   k=r['id'];f=A.parents[1]/r['file']
   assert f.resolve()==f and sha(f)==r['sha256']
   for src in ('JAXA','NASA'):
    if (k,src) in old:continue
    try:q=predict(f,src,k)
    except single.MissingData:continue
    if q['missing_ring']:continue
    old[k,src]=q
    table('秩父预测.csv',list(old.values()))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/ftr_segments.py

原文 SHA-256 a7113f41138cd9f7730d4422f14d0587a678f6ae8a2d5bf9ff8a99f903b8a52c

~~~~~python
"""Diagnose along-track sampling loss in GSI and the frozen 1.3.0 profiles."""
from relief_cv import initialize,work,a1,here
from extra_prediction import field,nsample,profile
from check_seven import tile,pix,get,points,smooth,table,put,load,sha,root,np,B
import csv,json,sys
def measures(z):
 return [float(np.maximum(0,sign*np.diff(z)).sum()) for sign in (1,-1)]
def gsi(p,db):
 out=np.zeros(len(p))
 for x,y,w in pix(p):
  z=np.array([db[i//256,j//256][j%256,i%256] for i,j in zip(x,y)])
  out+=np.where(w>1e-10,w*z,0)
 assert np.isfinite(out).all()
 return out
def run():
 for source in ('JAXA','NASA'):initialize(source)
 db={(int(r['i']),int(r['j'])):tile(r['file'],r['sha256']) for r in get('秩父测绘来源.csv')}
 check={(v['id'],v['source']):v for v in get('秩父预测.csv')}
 ref={(v['id'],int(v['span'])):v for v in get('秩父地形参考.csv')}
 scores=[];segments=[];total=[]
 for r in load(B/'秩父原件.json'):
  k=r['id'];km=r['km'];f=root/r['file'];assert sha(f)==r['sha256']
  p=points(r);q=p[::2];z=gsi(p,db)
  spans=(40,80,120);zz={s:smooth(z,'tri',s//10+1) for s in spans}
  for s in spans:
   np.testing.assert_allclose(measures(zz[s]),[float(ref[k,s][name]) for name in ('up','down')],atol=1.e-6,rtol=0)
  fields={}
  for src in ('JAXA','NASA'):
   h,m=field(q) if src=='JAXA' else field(q,nsample,(0,0))
   assert m==0
   fields[src]=profile(h,km)
   for span,y in zip(spans,fields[src]):
    u,d=measures(y);t,v=measures(zz[span]);expect=check[k,src]
    np.testing.assert_allclose([u,d],[float(expect[str(span)+name]) for name in ('up','down')],atol=.01,rtol=0)
    scores.append(dict(组别=r['group'],源=src,跨度=span,参考升=t,参考降=v,预测升=u,预测降=d,升偏差=u-t,降偏差=d-v))
  cuts=np.arange(0,len(q)-1,50).tolist()+[len(q)-1]
  if cuts[-1]-cuts[-2]<15:cuts.pop(-2)
  group=[]
  for i,j in zip(cuts,cuts[1:]):
   window=zz[80][2*i:2*j+1];u,d=measures(window)
   sample=measures(window[::2]);net=abs(u-d)
   row=dict(组别=r['group'],起点公里=km*i/(len(q)-1),终点公里=km*j/(len(q)-1),经度=q[(i+j)//2,0],纬度=q[(i+j)//2,1],参考升=u,参考降=d,去除净高差后的起伏=(u+d-net)/2,二十米抽样损失=u-sample[0])
   for src in ('JAXA','NASA'):
    a,b=measures(fields[src][1][i:j+1])
    row.update({src+'升':a,src+'降':b,src+'升偏差':a-u,src+'降偏差':b-d,src+'起伏偏差':(a+b-u-d)/2})
   segments.append(row);group.append(row)
  for src in fields:
   for d in '升降':
    delta=sum(x[src+d+'偏差'] for x in group)
    expect=next(r[d+'偏差'] for r in scores if r['组别']==group[0]['组别'] and r['源']==src and r['跨度']==80)
    assert abs(delta-expect)<1e-6
   residual=np.array([x[src+'起伏偏差'] for x in group])
   order=np.argsort(residual);worst=group[order[0]]
   total.append(dict(组别=r['group'],源=src,路段数=len(group),低估段=int(sum(residual<0)),双源都低估=sum(x['JAXA起伏偏差']<0 and x['NASA起伏偏差']<0 for x in group),低估合计=float(-np.minimum(0,residual).sum()),高估合计=float(np.maximum(0,residual).sum()),净偏差=residual.sum(),最差十段合计=-residual[order[:10]].sum(),最差位置=worst['起点公里'],最差一段=residual.min(),抽样损失=sum(x['二十米抽样损失'] for x in group)))
 table('秩父三尺度.csv',scores);table('秩父分公里.csv',segments);table('秩父误差构成.csv',total)
 for r in total:print(r['组别'],r['源'],*[round(v,1) for v in list(r.values())[2:]])
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/ftr_tile.py

原文 SHA-256 29cb07478680d3505d027162e4ed264977c2fcaf5eaf10861f90ab238ce9bc80

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,139,35) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(139,35)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,139,35))
~~~~~

## 早期/扩样-02/fuji_gsi.py

原文 SHA-256 41d393be7f5ffdaf5c2e3599eb25d4b74cf3cfa9fd6167f250c5052cdcd35db5

~~~~~python
from approve11 import *
import requests,time
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
from threading import Event
stop=Event()
folder=home/'日本国土地理院'
def gettile(pair):
 i,j=pair
 assert 14400<i<14650 and 6300<j<6600
 f=folder/f'{i}_{j}.txt';assert f.resolve()==f and f.parent==folder
 url=f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{i}/{j}.txt'
 for t in range(3):
  if stop.is_set():raise RuntimeError('paused')
  if f.exists():b=f.read_bytes()
  else:
   time.sleep(1.7+4*t)
   try:
    r=requests.get(url,timeout=(12,45),allow_redirects=False)
    if r.status_code in [401,403,429]:stop.set();raise RuntimeError('denied')
    if r.status_code!=200:continue
    b=r.content
   except requests.RequestException:continue
  z=np.genfromtxt(io.BytesIO(b),delimiter=',')
  if z.shape!=(256,256) or np.nanmax(z)>4000 or np.nanmin(z)<-300:raise ValueError('grid error')
  if not f.exists():
   with f.open('xb') as g:g.write(b)
  return z,dict(i=i,j=j,file=f.relative_to(home).as_posix(),url=url,sha256=sha(f),utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat())
 raise RuntimeError('missing tile '+str(pair))
def pix(p):
 x,y=np.deg2rad(p.T)
 x=(x/np.pi+1)*.5*(256<<14)-.5;y=(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5
 for i,j in [(0,0),(0,1),(1,0),(1,1)]:
  q=np.floor(x).astype(int)+i;r=np.floor(y).astype(int)+j
  yield q,r,(1-abs(q-x))*(1-abs(r-y))
def run():
 assert folder.resolve()==folder and not folder.is_junction()
 folder.mkdir(exist_ok=True)
 db={};logs=[];rows=[]
 for r in sorted([r for r in load(home/'法日原件.json') if r['id'].startswith('fuji_')],key=lambda r:r['km']):
  f=root/r['file'];assert f.resolve()==f and sha(f)==r['sha256']
  p=points(r);xy=list(pix(p))
  new=sorted({(int(i),int(j)) for u,v,z in xy for i,j in zip(u//256,v//256)}-set(db))
  print(r['id'],len(p),len(new),flush=True)
  with ThreadPoolExecutor(2) as pool:
   for t,(z,q) in zip(new,pool.map(gettile,new)):
    db[t]=z;logs.append(q)
    if len(logs)%10==0:table('富士测绘来源.csv',logs);print('tiles',len(logs),flush=True)
  table('富士测绘来源.csv',logs)
  z=np.zeros(len(p))
  for u,v,weight in xy:
   value=np.array([db[i//256,j//256][j%256,i%256] for i,j in zip(u,v)])
   z+=np.where(weight>1.e-10,weight*value,0)
  n=int(np.sum(~np.isfinite(z)))
  for span in (40,80,120):
   dy=np.diff(smooth(z,'tri',1+span//10))
   rows.append(dict(id=r['id'],source='GSI Japan DEM z14',span=span,n=len(p),missing=n,up=np.maximum(dy,0).sum() if n==0 else '',down=np.maximum(-dy,0).sum() if n==0 else ''))
  table('富士地形参考.csv',rows)
  print('end',r['id'],len(logs),n,flush=True)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/fuji_tile.py

原文 SHA-256 e4140390adbfdbc597c57a28ee7f2b6edf6673882ccc1edfee937f87b8987dc2

~~~~~python
import sys,os
from pathlib import Path
base=Path(__file__).resolve().parent
w=base.parent if base.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(w/'工具'))
import fetch_dem as fd
os.chdir(base)
assert fd.work==w and w.resolve()==w
fd.work=w/'扩样-01'/'补充地形'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
if __name__=='__main__':
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,138,35) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(138,35)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,138,35))
~~~~~

## 早期/扩样-02/gap_ign.py

原文 SHA-256 d584a9af34fb536d13d56e4749f269b4d7d370ac4665f1fd5a87bbab70fc8211

~~~~~python
from approve11 import *
from run_a import *
import expand_a
BASE=home
expand_a.BASE=BASE
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'加普测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'法日原件.json').read_text(encoding='utf8')):
  if not q['id'].startswith('gap_'):continue
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['key'];p=points(dict(file=q['file'],km=q['km']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='加普测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('加普参考请求.csv',logs);save('加普测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-02/grid_effect.py

原文 SHA-256 cab9b523f6d4e7b71f321e704d7927e61ac21089ca47490d5fdecad5002dbe1f

~~~~~python
"""Counterfactual spatial sampling on GSI. Separate from forecasting, no model training."""
from ftr_segments import *
from single import moved
def interpolate(p,db):
 out=np.zeros(len(p))
 for i,j,w in pix(p):
  u=i//256;v=j//256
  indices=u*100000+v
  for pair in np.unique(indices):
   z=indices==pair
   arr=db.get(divmod(int(pair),100000))
   if arr is None:out[z]=np.nan
   else:out[z]+=arr[j[z]%256,i[z]%256]*w[z]
 return out
def coarsen(p,db,sub):
 x,y=p.T*3600-.5;i=np.floor(x).astype('i4');j=np.floor(y).astype('i4')
 out=np.zeros(len(p))
 for a,b in [(0,0),(1,0),(0,1),(1,1)]:
  cells,inverse=np.unique(np.stack([i+a,j+b],axis=1),axis=0,return_inverse=True)
  subcoords=(np.arange(sub)+.5)/sub
  pts=np.array([(cells+[dx,dy])/3600 for dx in subcoords for dy in subcoords])
  val=interpolate(pts.reshape(-1,2),db).reshape(sub*sub,len(cells)).mean(axis=0)
  weights=(1-abs(x-i-a))*(1-abs(y-j-b))
  out+=val[inverse.reshape(-1)]*weights
 return out
def intervals(mask):
 return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
def run():
 db={(int(r['i']),int(r['j'])):tile(r['file'],r['sha256']) for r in get('秩父测绘来源.csv')};rows=[]
 for r in load(B/'秩父原件.json'):
  assert sha(root/r['file'])==r['sha256']
  p=points(r);ref=gsi(p,db)
  np.testing.assert_allclose(ref,interpolate(p,db),atol=1.e-7,rtol=0)
  estimates={'原参考':ref,'仅平移':interpolate(moved(p,-3,6),db),'格心':coarsen(p,db,1),'格内均值':coarsen(p,db,4),'格内均值再平移':coarsen(moved(p,-3,6),db,4)}
  mask=np.isfinite(np.array(list(estimates.values()))).all(0)
  spans=[(a,b)for a,b in intervals(mask)if b-a>=101]
  for span in (40,80,120):
   result={}
   for name,z in estimates.items():
    diff=np.concatenate([np.diff(smooth(z[a:b],'tri',1+span//10)) for a,b in spans])
    result[name]=sum(abs(diff))*.5
   valid=sum(b-a-1 for a,b in spans)
   v=dict(编号=r['id'],组别=r['group'],跨度=span,总点数=len(p),共同缺点=int((~mask).sum()),有效区间数=len(spans),有效公里=r['km']*valid/(len(p)-1),**result)
   for name in list(estimates)[1:]:v[name+'变化']=result[name]-result['原参考']
   rows.append(v)
   if span==80:print(r['group'],v['共同缺点'],len(spans),round(v['有效公里'],2),*[round(v[s+'变化'],1) for s in list(estimates)[1:]],flush=True)
 table('秩父格网敏感性.csv',rows)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/group576.py

原文 SHA-256 7468afaa55abb9ebf644ba6de2422c0189058b401046c78de85948f5d8948447

~~~~~python
from approve11 import *
def work():
 orig={r['编号']:r for r in read(root/'index.csv')}
 rows=[dict(id=r['id'],family=r['family'],file=r['file'],sha256=r['sha256'],year=orig[r['id']]['年份']) for r in read(A/'存量起点.csv')]
 for r in load(A/'原版增补.json')+load(A/'官网增补.json')+read(home/'通过复核11条.csv'):
  rows.append(dict(id=r['id'],family=r['family'],file=r['file'],sha256=r['sha256'],year=str(r.get('year',2026))))
 assert len(rows)==576==len(set(r['id'] for r in rows))==len(set(r['sha256'] for r in rows))
 trees=[];pairs=[];cross=[]
 for r in rows:
  f=root/r['file'];assert f.resolve()==f and sha(f)==r['sha256']
  xy,=segments(f);t=tree(xy);r.update(km=dist(xy)[-1]/1000,p95=float(np.percentile(np.diff(dist(xy)),95)))
  for s,u in trees:
   if (t.maxes+51<u.mins).any() or (u.maxes+51<t.mins).any():continue
   ab=t.query(u.data,distance_upper_bound=51)[0]<=50
   if not ab.any():continue
   ba=u.query(t.data,distance_upper_bound=51)[0]<=50
   a,b=float(ab.mean()),float(ba.mean());m=min(a,b)
   if m>=.90:pairs.append(dict(one=r['id'],two=s['id'],a=a,b=b,score=m))
   if s['family']==r['family']:continue
   run=lambda b:int(np.diff(np.where(np.r_[True,~b,True])[0]).max()-1)
   length=min(run(ab),run(ba))*.05
   ov=a if len(ab)<=len(ba) else b
   if ov>=.70 or (ov>=.40 and length>=10):cross.append((r['family'],s['family']))
  trees.append((r,t))
 for f1,f2 in cross:
  x,y=sorted((next(r['cohort'] if 'cohort' in r else r['family'] for r in rows if r['family']==f) for f in [f1,f2]))
  for r in rows:
   if r.get('cohort',r['family'])==y:r['cohort']=x
 for r in rows:r.setdefault('cohort',r['family'])
 table('几何分组.csv',rows);table('近重复配对.csv',pairs)
 print('grouped',len(rows),len(pairs),len(cross),len(set(r['cohort'] for r in rows)),flush=True)
if __name__=='__main__':work()
~~~~~

## 早期/扩样-02/guard_check.py

原文 SHA-256 4a6848f177fbc324088e9f78ca0c4f7582530aa8d4c0fdc37d655b399d671cc7

~~~~~python
from guard_profile import *
from datetime import datetime
def read(f):
 with f.open(encoding='utf-8-sig') as t:return list(csv.DictReader(t))
def verify():
 cfg=prepare()
 cohort=H if H.parent.name=='高程研究' else W/'扩样-02'
 db=read(cohort/'开发快照257.csv')
 scores={(r['编号'],r['留出']):r for r in read(H/'横坡逐线.csv') if r['单源']=='JAXA'}
 assert len(scores)==514
 assert 'comparator' not in sys.modules and 'study' not in sys.modules
 out=H/'横坡剖面复算.csv';assert out.resolve()==out
 with out.open('x',encoding='utf-8-sig',newline='') as handle:
  for i,row in enumerate(db):
   k=row['编号'];f=W.parent/row['文件相对tracks']
   assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
   line,=single.segments(f)
   for label in ('家族','地区','全量'):
    w=cfg[label] if label=='全量' else cfg[label][row[label]]
    v,p,z,b=segment(line,w)
    start_end=max(abs(z[0]-b[0]),abs(z[-1]-b[-1]))
    diff=0
    if label!='全量':
     target=scores[k,label]
     diff=max(abs(v[a]-float(target[c])) for a,c in [('up_m','试验升'),('down_m','试验降'),('old_up_m','原升'),('old_down_m','原降')])
     assert diff<.001,(k,label,diff)
    rev,_,q,_=segment(line[::-1],w)
    reverse=max(abs(v['up_m']-rev['down_m']),abs(v['down_m']-rev['up_m']))
    drift=np.max(abs(q[::-1]-z))
    rec=dict(编号=k,验证=label,**v,端点变化=start_end,与封存差=diff if label!='全量' else '',反向升降差=reverse,反向剖面差=drift)
    if i==0 and label=='家族':writer=csv.DictWriter(handle,list(rec));writer.writeheader()
    writer.writerow(rec)
   if (i+1)%10==0 or i==0 or i+1==len(db):handle.flush();print(datetime.now(),i+1,len(db),flush=True)
 assert len(read(out))==771
if __name__=='__main__':verify()
~~~~~

## 早期/扩样-02/guard_cv.py

原文 SHA-256 547a5e1f5cf016d29f6f4fca620393617edc0bcd7fe60819c87f6098a7b2c724

~~~~~python
from scale_limit import *
def aux(ids,src):
 f=B/(src+'地形特征.csv')
 assert sha(f)==dict(JAXA='b834561f767eafda651370abcea34fad8907169532d957c0e7cead93ccbc222e',NASA='11f291ea221d4d262b249677700be1b243155491b5ae5b505c55edc3eb3ffa0d')[src]
 db={v['id']:v for v in read(f)}
 return np.array([[float(db[k][key]) for key in ('contour','micro')] for k in ids])
def params():
 rows,folds=data();f=home/'尺度系数.json'
 assert sha(f)=='ea5a3320b84b4fad6cb35b3dfc8381bc8e3de096893d97e5ab99a169b5bc60bd'
 assert sha(home/'横坡保护设计.md')=='b34ecd4b83588634cf0b3af58e0256b5c04936d86d03f2818f0fbfdc5be814a9'
 x=aux([r['编号'] for r in rows],'JAXA')
 m=load(f)
 def coef(w,x):
  a,b=np.quantile(x,[.90,.99],axis=0);assert np.all(b>a)
  return [*w,*a.tolist(),*b.tolist()]
 out=dict(程序=sha(home/'guard_cv.py'),来源=sha(f),设计=sha(home/'横坡保护设计.md'),全量=coef(m['全量'],x))
 for label,g in folds.items():out[label]={k:coef(m[label][k],x[g!=k]) for k in sorted(set(g))}
 return out
def score2(h):
 f=home/'横坡系数.json';assert sha(f)==h;cfg=load(f);assert cfg==params()
 rows,folds=data();detail=[];overall=[];reg=[]
 for src in ['JAXA','NASA']:
  x,b,ref,lo,hi=design(rows,src)
  feat=aux([r['编号'] for r in rows],src)
  for tag,g in folds.items():
   w=np.array([cfg[tag][k] for k in g])
   risk=np.clip((feat-w[:,2:4])/(w[:,4:6]-w[:,2:4]),0,1)
   raw=np.clip((x*w[:,:2]).sum(1),lo,hi)
   limit=np.maximum(raw,0)*(1-risk.max(1))+np.minimum(raw,0)
   delta=np.maximum(limit-risk.prod(1)*np.maximum(x[:,0],0),np.minimum(-x[:,0],np.minimum(raw,0)))
   trial=b+delta[:,None]
   assert np.min(trial)>-1.e-6
   sub=[]
   for i,r in enumerate(rows):
    sub.append(dict(编号=r['编号'],家族=r['家族'],地区=r['地区'],单源=src,留出=tag,横坡权重=risk[i,0],短波权重=risk[i,1],调整=delta[i],原升=b[i,0],原降=b[i,1],试验升=trial[i,0],试验降=trial[i,1],地形升=ref[i,0],地形降=ref[i,1],原误差=max(abs(b[i]-ref[i])),试验误差=max(abs(trial[i]-ref[i]))))
   overall.append(compare(tag,src,sub));detail+=sub
   for region in sorted(set(folds['地区']))+['除法国','除中国']:
    part=[r for r in sub if (r['地区']!=region[1:] if region.startswith('除') else r['地区']==region)]
    reg.append(dict(地区=region,**compare(tag,src,part)))
 table('横坡逐线.csv',detail);table('横坡汇总.csv',overall);table('横坡地区.csv',reg)
 a,b=overall[:2];gates=dict(家族改善至少百分之五=a['改善百分比']>=5,区间上界小于零=a['区间高']<0,尾部未退化=a['试验P90']<=a['原P90'],跨区未退化=b['试验家族']<=b['原家族'])
 put('横坡判定.json',json.dumps(dict(封存=h,条件=gates,进入剖面验证=all(gates.values())),ensure_ascii=False,indent=1))
 for v in overall:print(v['单源'],v['留出'],*[round(v[k],2) for k in ['原家族','试验家族','改善百分比','区间低','区间高','原P90','试验P90','改善家族']])
 print(gates)
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  p=home/'横坡系数.json';assert p.resolve()==p
  m=params()
  with p.open('x',encoding='utf8') as f:json.dump(m,f,ensure_ascii=False,indent=1)
  print(sha(p),m['全量'])
 elif sys.argv[1]=='score':score2(sys.argv[2])
 else:raise ValueError('freeze or score')
~~~~~

## 早期/扩样-02/guard_known.py

原文 SHA-256 407e6eff127c635383ed87144f43c9d257cf50997ce99cf79d7f19e050a8b4bb

~~~~~python
from guard_profile import *
def test():
 cfg=prepare();w=cfg['全量']
 def known(kind):
  def surface(q):
   t=(q[:,0]-110)*111195
   if kind=='负海拔平路':return t*0-47
   if kind=='单调上升':return .1*t-150
   if kind=='单调下降':return 150-.1*t
   if kind=='横切陡坡':return q[:,1]*111195*.6
   if kind=='窄峰谷':return np.maximum(0,40-abs(t-1000)) - np.maximum(0,40-abs(t-3000))
   if kind=='重复短坡':return 8*np.sin(np.pi*t/80)
   if kind=='长短坡叠加':return 8*np.sin(np.pi*t/80)+70*np.sin(np.pi*t/1000)
   raise ValueError(kind)
  return surface
 output=[]
 for kind in ['负海拔平路','单调上升','单调下降','横切陡坡','窄峰谷','重复短坡','长短坡叠加']:
  p=np.column_stack([110+np.arange(201)*20/111195,np.zeros(201)])
  surface=known(kind)
  t=np.column_stack([110+np.arange(401)*10/111195,np.zeros(401)])
  truth=surface(t)
  q=np.r_[2*truth[0]-truth[4:0:-1],truth,2*truth[-1]-truth[-2:-6:-1]]
  ref=np.convolve(np.convolve(q,np.ones(5)/5,'valid'),np.ones(5)/5,'valid')
  h,missing=m.field(p,surface,(0,0));assert not missing
  a,b,c=m.profile(h,4);base=m.baseline(h,4)
  delta,edge,risk=protection(p,h,w,a,b,c,base)
  z,_=blend(b,edge,delta)
  out=dict(剖面=kind,参考爬升=np.maximum(np.diff(ref),0).sum(),原版爬升=np.maximum(np.diff(b),0).sum(),候选爬升=np.maximum(np.diff(z),0).sum(),候选下降=np.maximum(-np.diff(z),0).sum(),净高差偏离=abs(z[-1]-z[0]-truth[-1]+truth[0]),高端过冲=max(0,max(z)-max(truth)),低端过冲=max(0,min(truth)-min(z)))
  output.append(out)
  print(kind,*[round(v,5) for v in list(out.values())[1:]],flush=True)
  assert out['净高差偏离']<1e-6
  if len(output)<=4:assert abs(out['候选爬升']-out['参考爬升'])<1e-6
 def absent(q):return np.full(len(q),np.nan)
 try:m.field(p,absent,(0,0))
 except single.MissingData:pass
 else:raise AssertionError('missing main DEM')
 out=H/'已知剖面.csv';assert out.resolve()==out
 with out.open('x',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,list(output[0]));writer.writeheader();writer.writerows(output)
if __name__=='__main__':test()
~~~~~

## 早期/扩样-02/guard_new.py

原文 SHA-256 b3ad6bf826aebe03a086c6ea1de3cb8f7f01dbb0d0873fddb4d6ac2a392e18eb

~~~~~python
from relief_cv import initialize,nsample
from extra_prediction import field,profile,tv,baseline
from combined import *
from guard_profile import protection,blend
B=home if home.parent.name=='高程研究' else W/'扩样-02'
def history():
 seen={r['编号'] for r in read(B/'开发快照257.csv')}
 assert sha(home/'后增快照291.csv')=='3628b76e97052840f6f2f4e04c82549fa86703cd5345fbdeb2040558c44cc67b'
 old=read(home/'后增快照291.csv')
 return [dict(id=r['编号'],family=r['家族'],file=r['文件相对tracks'],sha256=r['sha256'],up=float(r['地形升']),down=float(r['地形降']),row=r) for r in old if r['编号'] not in seen]
def extras():
 rows=[]
 for x in read(B/'九条补充复核.csv'):
  rows.append(dict(id=x['编号'],family=x['编号'].split('_')[0],file=x['原件'],sha256=x['sha256'],up=float(x['地形升']),down=float(x['地形降']),row=x))
 for tag in ['阿科莱','马蒂格']:
  for x in load(B/(tag+'原件.json')):
   ref,=[v for v in read(B/(tag+'测绘结果.csv')) if v['id']==x['id']]
   assert int(ref['missing'])==0
   pts=points(x);z=[]
   for m in read(B/(tag+'参考请求.csv')):
    if m['key']!=x['key']:continue
    f=B/m['path'];assert f.resolve()==f and f.is_relative_to(B) and sha(f)==m['sha256'] and len(z)==int(m['start'])
    z.extend(parse(pts[len(z):len(z)+int(m['n'])],f.read_bytes()))
   assert len(z)==len(pts)==int(ref['n']) and np.isfinite(z).all()
   delta=np.diff(smooth(np.array(z),'tri',9))
   u,d=[np.maximum(0,s*delta).sum() for s in (1,-1)]
   np.testing.assert_allclose([u,d],[float(ref['up80']),float(ref['down80'])],rtol=0,atol=1e-6)
   rows.append(dict(id=x['id'],family=x['id'].split('_')[0],file=x['file'],sha256=x['sha256'],up=u,down=d,row={}))
 assert len(rows)==12
 return rows
def collect(rows,name,external):
 assert sha(home/'横坡系数.json')=='c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659'
 cfg=load(home/'横坡系数.json')
 out=[]
 for src in ['JAXA','NASA']:
  initialize(src)
  for x in rows:
   k=x['id'];old=x['row']
   if external and x['family'] in ['acc','fuji']:
    key='aw_3_47.tif' if x['family']=='acc' else 'aw_138_35.tif'
    if not (A/'补充地形'/'下载记录'/('01'[int(src=='NASA')]+'_'+key+'.json')).exists():continue
   f=root/x['file'];assert f.resolve()==f and sha(f)==x['sha256']
   xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
   h,missing=field(p) if src=='JAXA' else field(p,nsample,(0,0))
   a,b,c=profile(h,km);base=baseline(h,km)
   w=cfg['全量'] if external else cfg['家族'][x['family']]
   change,edge,risk=protection(p,h,w,a,b,c,base)
   z,t=blend(b,edge,change)
   rec=dict(编号=k,家族=x['family'],源=src,公里=km,缺邻域=missing,地形升=x['up'],地形降=x['down'],横坡权重=risk[0],短波权重=risk[1],调整=change)
   for label,y in [('原',b),('横坡',z)]:
    u,d=[np.maximum(0,s*np.diff(y)).sum() for s in (1,-1)]
    rec[label+'升']=u;rec[label+'降']=d;rec[label+'误差']=max(abs(u-x['up']),abs(d-x['down']))
   assert abs(rec['横坡升']-rec['原升']-change)<1e-6 and abs(rec['横坡降']-rec['原降']-change)<1e-6
   if old.get(src+'升'):assert abs(float(old[src+'升'])-rec['原升'])<.01
   out.append(rec)
 table(name+'逐线.csv',out)
 groups=[]
 for src in ['JAXA','NASA']:
  keys=sorted(set(v['家族'] for v in out if v['源']==src))
  for key in keys:
   sub=[v for v in out if v['家族']==key and v['源']==src]
   groups.append(dict(家族=key,源=src,路线数=len(sub),原误差=np.mean([v['原误差'] for v in sub]),横坡误差=np.mean([v['横坡误差'] for v in sub]),改善条数=sum(v['原误差']>v['横坡误差'] for v in sub)))
  print(now(),name,src,len(keys),sum(v['源']==src for v in out),*[round(np.mean([v[k] for v in groups if v['源']==src]),2) for k in ['原误差','横坡误差']],flush=True)
 table(name+'汇总.csv',groups);return len(out)
if __name__=='__main__':
 if sys.argv[1]=='history':collect(history(),'横坡后增代表',False)
 elif sys.argv[1]=='extras':
  for i in range(120 if '--watch' in sys.argv else 1):
   if collect(extras(),'横坡后增六站',True)==24 or '--watch' not in sys.argv:break
   time.sleep(120)
 else:raise ValueError('history/extras')
~~~~~

## 早期/扩样-02/guard_profile.py

原文 SHA-256 8f5f1856fe1ac80df5f12532c3c90a5a2ef9ba191e79bba2619072c60cebe6d4

~~~~~python
"""Experimental JAXA-only continuous profile, requires the archived 1.3.0 implementation."""
from pathlib import Path
import sys,os,hashlib,json,argparse,csv
import numpy as np
from scipy.optimize import brentq
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
D=W/'JAXA单源-04'/'JAXA'
sys.path.insert(0,str(D))
import model4 as m
import single
VERSION='1.4.0-rc.2'
def readchecked(p,h):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=h:raise ValueError('文件校验失败 '+p.name)
 return json.loads(b)
def prepare():
 cfg=readchecked(H/'尺度系数.json','ea5a3320b84b4fad6cb35b3dfc8381bc8e3de096893d97e5ab99a169b5bc60bd')
 readchecked(D/'aw3d30.json','873914356e84641630b823141f56765dafb28572b69fb4199745183429b9844e')
 if cfg['输入']!='JAXA':raise ValueError('参数源不一致')
 for base in (W/'第二阶段'/'tiles',W/'扩样-01'/'补充地形'):
  for meta in (base/'下载记录').glob('0_aw_*.tif.json'):
   file=base/'aw3d30-v3.2'/meta.name[2:-5]
   _,x,y=file.stem.split('_')
   if not file.is_file():continue
   if file.resolve()!=file or meta.resolve()!=meta:raise ValueError('JAXA 文件路径异常')
   obj=json.loads(meta.read_bytes())
   if obj['grid']!=3600:raise ValueError('JAXA 格网不符')
   single.manifest.setdefault(f'{int(x)},{int(y)}',dict(file=file.relative_to(W.parent).as_posix(),sha256=obj['sha256'],nodata=obj['nodata']))
 return readchecked(H/'横坡系数.json','c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659')
def blend(main,edge,change):
 if abs(change)<1e-8:return main.copy(),0.
 goal=m.tv(main)+2*change
 r=brentq(lambda v:m.tv(main+v*(edge-main))-goal,0.,1.,xtol=1.e-13)
 z=main+r*(edge-main)
 if np.max(np.abs(z[[0,-1]]-main[[0,-1]]))>1e-6 or abs(m.tv(z)-goal)>1.e-6:raise ValueError('端点或累计量不一致')
 return z,r
def protection(p,h,w,a,b,c,base):
 from scipy.ndimage import gaussian_filter1d
 v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
 x,y,e,n=h[5:9];z=h[0]
 cross=abs((x-y)*u[:,1]-(e-n)*u[:,0])/90
 features=np.array([np.mean(cross/(1+np.square(np.gradient(z)/1.5))),np.mean(abs(z-gaussian_filter1d(z,1.25,mode='reflect')))/20])
 coef=np.asarray(w)
 risk=np.clip((features-coef[2:4])/(coef[4:6]-coef[2:4]),0,1)
 va,vb,vc,v0=np.array([m.tv(q) for q in [a,b,c,base]])/2
 excess=vb-v0
 raw=np.clip(w[0]*excess+w[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
 change=max(min(raw,0)+max(raw,0)*(1-max(risk))-risk.prod()*max(excess,0),min(-excess,raw,0))
 edge=a if change>0 else (base if change<vc-vb or (risk.prod()>0 and change>=-excess) else c)
 return change,edge,risk
def segment(xy,w):
 km=single.dist(xy)[-1]/1000
 p=single.grid(xy,20)
 h,miss=m.field(p)
 a,b,c=m.profile(h,km)
 base=m.baseline(h,km)
 change,edge,risk=protection(p,h,w,a,b,c,base)
 z,r=blend(b,edge,change)
 if not np.isfinite(z).all() or np.any(z<np.minimum(b,edge)-1e-7) or np.any(z>np.maximum(b,edge)+1e-7):raise ValueError('剖面超出边界')
 def totals(v):return [float(np.maximum(0,s*np.diff(v)).sum()) for s in (1,-1)]
 u,d=totals(z);u0,d0=totals(b)
 if max(abs(u-u0-change),abs(d-d0-change),abs(u-d-h[0,-1]+h[0,0]))>1e-6:raise ValueError('累计量守恒错误')
 return dict(km=km,up_m=u,down_m=d,old_up_m=u0,old_down_m=d0,adjust_m=change,contour_risk=risk[0],micro_risk=risk[1],blend=r,missing_ring=miss,samples=len(z),max_offset_m=np.max(np.abs(z-b))),p,z,b
def run(path,export=None):
 w=prepare()['全量'];parts=[];rows=[];km=u=d=0.
 for i,xy in enumerate(single.segments(path)):
  item,p,z,b=segment(xy,w)
  if export:
   du=np.r_[0,np.diff(z)]
   rows.extend(zip([i]*len(z),np.linspace(km,km+item['km'],len(z)),p[:,0],p[:,1],z,b,u+np.maximum(0,du).cumsum(),d+np.maximum(0,-du).cumsum()))
  parts.append(item);km+=item['km'];u+=item['up_m'];d+=item['down_m']
 if export:
  with export.open('x',encoding='utf-8-sig',newline='') as f:
   q=csv.writer(f);q.writerow('segment km lon lat profile_m profile_130_m up_m down_m'.split());q.writerows(rows)
 return dict(version=VERSION,source='JAXA',experimental=True,km=km,up_m=u,down_m=d,segments=parts)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('gpx',type=Path);p.add_argument('--profile',type=Path)
 a=p.parse_args()
 try:print(json.dumps(run(a.gpx,a.profile),ensure_ascii=False,allow_nan=False,indent=1))
 except (ValueError,OSError,KeyError,TypeError) as e:p.error(str(e))
~~~~~

## 早期/扩样-02/guard_stability.py

原文 SHA-256 7ef0087a2d7304d6bfda33fd2f9fa889ff74c4984a9d6436e734acce2ecc8190

~~~~~python
"""Perturbation test. Keeps variants together with the original. No model selection."""
from relief_cv import initialize,nsample
from extra_prediction import field,profile,tv,baseline
from combined import *
from guard_profile import protection
def scenarios(xy):
 d=dist(xy);n=round(d[-1]/20);t=np.linspace(0,d[-1],n+1)
 p=grid(xy,20)
 yield '原线',p,d[-1]/1000
 for phase in (.25,.5,.75):
  q=t.copy();q[1:-1]+=phase*d[-1]/n
  yield f'相位{phase}',np.column_stack([np.interp(q,d,v) for v in xy.T]),d[-1]/1000
 sc=np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
 a=np.gradient(p,axis=0)*sc
 normal=np.column_stack([-a[:,1],a[:,0]])/np.maximum(np.linalg.norm(a,axis=1)[:,None],1.e-6)/sc
 normal[[0,-1]]=0
 for width in (3,5,10):
  for sign in (-1,1):yield f'横移{sign*width:+d}',p+sign*width*normal,d[-1]/1000
 yield '连续扰动',p+normal*(3*np.sin(2*np.pi*t[:,None]/500)),d[-1]/1000
 for step in (10,20,50):
  q=grid(xy,step)
  yield f'轨迹点距{step}',grid(q,20),dist(q)[-1]/1000
def run(src):
 initialize(src)
 params=home/'横坡系数.json'
 assert sha(params)=='c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659'
 w=load(params)['全量']
 items=read(W/'中国赛道验证'/'中国41条逐线.csv')
 index={r['编号']:r for r in read(root/'index.csv')}
 assert len(items)==41 and src in ('JAXA','NASA')
 path=home/('稳定性'+src+'.csv');assert path.resolve()==path
 with path.open('x',encoding='utf-8-sig',newline='') as out:
  written=False
  for i,q in enumerate(items):
   k=q['编号'];r=index[k];f=root/r['文件'];assert f.resolve()==f and sha(f)==r['sha256']
   xy,=segments(f)
   for tag,p,km in scenarios(xy):
    h,miss=field(p) if src=='JAXA' else field(p,nsample,(0,0))
    a,b,c=profile(h,km);base=baseline(h,km)
    change,edge,risk=protection(p,h,w,a,b,c,base)
    s=np.array([np.maximum(0,np.diff(b)*v).sum() for v in (1,-1)])
    if tag=='原线':
     start=s;main=s+change;orig=risk.copy();length=km
     assert abs(s[0]-float(q[src+'升']))<.01
    va,vb,vc,v0=np.array([tv(z)/2 for z in (a,b,c,base)])
    raw=np.clip(w[0]*(vb-v0)+w[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
    frozen=max(min(raw,0)+max(raw,0)*(1-max(orig))-orig.prod()*max(vb-v0,0),min(v0-vb,raw,0))
    if tag=='原线':assert abs(change-frozen)<1e-6
    row=dict(编号=k,源=src,变体=tag,公里=km,长度差米=(km-length)*1000,邻域回退数=miss,原版升=s[0],原版降=s[1],横坡权重=risk[0],短波权重=risk[1],权重变化=max(abs(risk-orig)),候选升=s[0]+change,候选降=s[1]+change,固定权重升=s[0]+frozen,固定权重降=s[1]+frozen,原版波动=max(abs(s-start)),固定权重波动=max(abs(s+frozen-main)),候选波动=max(abs(s+change-main)),重选差异=abs(frozen-change))
    if not written:writer=csv.DictWriter(out,list(row));writer.writeheader();written=True
    writer.writerow(row)
   out.flush();print(now(),src,i+1,k,flush=True)
 rows=read(path);assert len(rows)==41*14
 summary=[]
 for name in sorted(set(v['变体'] for v in rows)-{'原线'}):
  cases=[v for v in rows if v['变体']==name]
  for label in ['原版波动','固定权重波动','候选波动','重选差异']:
   vals=np.array([float(v[label]) for v in cases])
   summary.append(dict(源=src,变体=name,指标=label,中位=np.median(vals),P90=np.quantile(vals,.90),P95=np.quantile(vals,.95),最大=max(vals),最大路线=cases[np.argmax(vals)]['编号'],邻域回退数=sum(int(v['邻域回退数']) for v in cases)))
 table('稳定性'+src+'汇总.csv',summary)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/扩样-02/lemko_check.py

原文 SHA-256 e4c5a7212c4f1bd12acbb13c03611f122a88499dbdee188c6d88f625797b6f64

~~~~~python
from approve11 import *
from lxml import html
from urllib.parse import urljoin
import re
def run():
 dr=A/'增补官网证据'
 db={q['赛道ID']:q for q in read(A/'赛历线索.csv')}
 rows=[];trees=[]
 for v in load(dr/'www.ultralemkowyna.pl.json')['links']:
  g=v['geometry'];f=dr/(g['sha256']+'.gpx');s=dr/(v['page_sha']+'.txt')
  assert sha(f)==f.stem and sha(s)==s.stem
  doc=html.fromstring(s.read_bytes().decode('utf8','replace'))
  t=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  assert re.search('Date: [^:]{0,32}2027',t)
  u,d=re.findall(r'Elevation change:\s*\+(\d+)m/-(\d+)m',t)[0]
  assert v['url'] in [urljoin(v['page'],a) for a in doc.xpath('//a/@href')]
  assert '2026' in v['name'] and '2026' in v['url'].split('/')[-1]
  label=re.findall(r' (150|100|70|48|30|18|10) ',v['name'])[0]
  assert v['page'].endswith('-'+label)
  k,=v['candidates'];x=db[k]
  assert x['日期'].endswith('2026') and x['国家']=='PL' and abs(g['actual']/float(x['公布公里'])-1)<.03
  xy,=segments(f);p=tree(xy)
  assert all(min(pair(p,z))<.9 for z in trees)
  trees.append(p);idx='lemko_2026_'+label
  rows.append(dict(id=idx,file='官方原版/'+idx+'.gpx',group=label+'K',name=v['name'],km=g['actual'],p95=g['p95'],maximum=g['maximum'],key=k,up2027=int(u),down2027=int(d),calendar=x,page=v['page'],download=v['url'],page_sha=s.stem,sha256=f.stem))
 assert len(rows)==7
 B=home if home.parent.name=='高程研究' else W/'扩样-02'
 for r in read(B/'几何分组.csv')+load(B/'阿科莱原件.json')+load(B/'马蒂格原件.json')+load(B/'月亮山原件.json')+[dict(id=v['编号'],file=v['原件']) for v in read(B/'九条补充复核.csv')]:
  xy,=segments(root/r['file']);z=tree(xy);assert all(min(pair(t,z))<.9 for t in trees)
 put('莱姆科原件.json',json.dumps(rows,ensure_ascii=False,indent=1))
 print('new files',len(rows),'p95 over 100',sum(q['p95']>100 for q in rows))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/mart_case.py

原文 SHA-256 f545b7a9d1ba67f9f507b1018cc12fc45f075175d7284a569ffd9ce9054577ca

~~~~~python
from approve11 import *
from lxml import html
from urllib.parse import urljoin
def run():
 dr=A/'增补官网证据';B=home if home.parent.name=='高程研究' else W/'扩样-02'
 entries=[];ts=[];hits=[]
 for v in load(dr/'slc-martigues-course.com.json')['links']:
  if v.get('key') not in ['340714','340711']:continue
  k=v['key'];x=v['ref'];g=v['geometry']
  title,up={'340714':('Trail 28km 950D+',950),'340711':('Short Trail 16km 350D+',350)}[k]
  f=dr/(g['sha256']+'.gpx');src=dr/(v['page_sha']+'.txt')
  assert sha(f)==f.stem and sha(src)==src.stem and v['state']=='编号年份一致待去重'
  doc=html.fromstring(src.read_bytes().decode('utf8','replace'))
  txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  assert 'Trace - GPX Trail & Marche 2026' in txt and title in txt and '5-6%' in txt and v['url'] in [urljoin(v['page'],u) for u in doc.xpath('//a/@href')]
  meta=etree.parse(str(f),etree.XMLParser(resolve_entities=False,no_network=True)).find('.//{*}metadata')
  assert meta.find('{*}link').get('href')==x['赛道页面'] and x['组别'].replace('Crédit','Credit') in meta.findtext('{*}name') and '2026' in meta.findtext('{*}name')
  xy,=segments(f);t=tree(xy);assert np.all(np.floor(xy)==[5,43])
  assert all(min(pair(t,s))<.9 for _,s in ts)
  ts.append((k,t))
  idx='mart_2026_'+k
  entries.append(dict(id=idx,key=k,group=x['组别'],km=g['actual'],file='官方原版/'+idx+'.gpx',sha256=f.stem,page=v['page'],download=v['url'],page_sha=src.stem,calendar=x,officialup=up,officialdown=None))
 assert len(entries)==2
 for r in read(B/'几何分组.csv')+load(B/'阿科莱原件.json')+[dict(id=v['编号'],file=v['原件']) for v in read(B/'九条补充复核.csv')]:
  xy,=segments(root/r['file']);s=tree(xy)
  for k,t in ts:
   a,b=pair(t,s)
   if max(a,b)>0:hits.append([k,r['id'],a,b])
   assert min(a,b)<.9
 print(hits[:12])
 put('马蒂格原件.json',json.dumps(entries,ensure_ascii=False,indent=1))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/mart_ign.py

原文 SHA-256 c039f4a90b74baabf13167dab1e6dde640e2b4d77307f6ecdb05103f8b5c9a5d

~~~~~python
from approve11 import *
from run_a import *
import expand_a
BASE=home
expand_a.BASE=BASE
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'马蒂格测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'马蒂格原件.json').read_text(encoding='utf8')):
  if not q['id'].startswith('mart_'):continue
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['key'];p=points(dict(file=q['file'],km=q['km']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='马蒂格测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('马蒂格参考请求.csv',logs);save('马蒂格测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-02/next_validation.py

原文 SHA-256 5cbf8a0e337bfdf22a99d3e9adcce2d054ba824afc502d6693d55c54a2d21599

~~~~~python
"""Bounded offline follow-up on approved, independently running downloads. Never changes historical scores."""
import check_hk_guard as hk
from guard_new import *
def alpe():
 srcfile=B/'月亮山预测.csv'
 rows=read(srcfile) if srcfile.is_file() else []
 raw=load(B/'月亮山原件.json');w=load(home/'横坡系数.json')['全量']
 out=[]
 for src in ['JAXA','NASA']:
  ready={r['id']:r for r in rows if r['source']==src}
  if not ready:continue
  initialize(src)
  for x in raw:
   k=x['id']
   if k not in ready:continue
   xyfile=root/x['file'];assert xyfile.resolve()==xyfile and sha(xyfile)==x['sha256']
   xy,=segments(xyfile);p=grid(xy,20);km=dist(xy)[-1]/1000
   h,m=field(p) if src=='JAXA' else field(p,nsample,(0,0))
   assert not m
   a,b,c=profile(h,km);base=baseline(h,km)
   delta,edge,risk=protection(p,h,w,a,b,c,base);z,_=blend(b,edge,delta)
   row=dict(编号=k,组别=x['group'],源=src,简介升=x['officialup'],官网图升=x['mapup'],官网图降=x['mapdown'],地形验证='待取得测绘',横坡权重=risk[0],短波权重=risk[1])
   for label,v in [('原版',b),('候选',z)]:
    u,d=[float(np.maximum(s*np.diff(v),0).sum()) for s in (1,-1)]
    row[label+'升']=u;row[label+'降']=d
    if label=='原版':assert max(abs(u-float(ready[k]['80up'])),abs(d-float(ready[k]['80down'])))<1.e-5
    else:assert abs(u-d-h[0,-1]+h[0,0])<1.e-5
   out.append(row)
 if out:table('月亮山候选.csv',out)
 return len(out)
def current():
 return load(W/'中国赛道验证'/'激光验证'/'进度.json')
def follow():
 assert sha(home/'横坡系数.json')=='c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659'
 assert sha(home/'guard_profile.py')=='8f5f1856fe1ac80df5f12532c3c90a5a2ef9ba191e79bba2619072c60cebe6d4'
 assert sha(home/'check_hk_guard.py')=='f6ef96a630ac9edb862a161baede023123b02272eeaf9cadb4e80abfcaab7ab5'
 hk.table=lambda name,rows:table('后续'+name,rows)
 hk.put=lambda name,text:put('后续'+name,text)
 src=W/'中国赛道验证'/'激光验证'/'有效段分块.csv'
 prev=None;last=None;count=0
 for i in range(360 if '--watch' in sys.argv else 1):
  try:
   latest=sha(src)
   if latest!=prev:
    hk.run()
    prev=(home/'后续香港横坡证据.txt').read_text(encoding='utf8').strip()
    if prev!=sha(src):prev=None;continue
   file=B/'月亮山预测.csv';sig=sha(file) if file.exists() else '-'
   if last!=sig:count=alpe();last=sig
   scores=read(home/'后续香港横坡汇总.csv')
   status=current()
   label=(src.parent/'有效路段报告.md').read_text(encoding='utf8').splitlines()[2]
   end=status['verified']==status['target'] and '311 / 311' in label and count==6
   md=f"""# 后续重放

更新于 {now()}。保持[初始报告](横坡试验报告.md)与系数不变。香港下载已验 {status['verified']} / {status['target']} 幅，复核侧分批取用已完成的有效块。{label}

|单源|计分|路线|有效块|1.3.0 路线均值 m|候选路线均值 m|改善条数|
|---|---|---:|---:|---:|---:|---:|
"""
   for v in scores:md+=f"|{v['源']}|{v['统计']}|{v['条数']}|{v['有效块']}|{float(v['原路线均值']):.3f}|{float(v['试验路线均值']):.3f}|{v['改善路线']}|\n"
   md+="""
[逐块](后续香港横坡分块.csv) · [逐线](后续香港横坡逐线.csv) · [赛事等权](后续香港横坡汇总.csv) · [参考文件摘要](后续香港横坡证据.txt)

"""
   md+=f"意大利三条分别以两套单源复算，已完成 {count} / 6 项。[来源与版本](月亮山原件.json)。"
   if count:md+="[候选与原版](月亮山候选.csv)。"
   md+="意大利暂缺独立测绘，不能将官网地图或赛历作为准确度依据。"
   md+="\n\n本机任务最长 12 小时。只在既有下载资料有更新时重算，复核完成或达到时限时退出。单次复跑可执行 python -B next_validation.py。\n"
   put('后续重放.md',md)
   print(now(),status['verified'],count,'complete' if end else 'pending',flush=True)
   if end or '--watch' not in sys.argv:return
  except (PermissionError,json.JSONDecodeError) as exc:
   print(now(),type(exc).__name__,flush=True)
   if '--watch' not in sys.argv:raise
  time.sleep(120)
if __name__=='__main__':follow()
~~~~~

## 早期/扩样-02/phase_probe.py

原文 SHA-256 830e8798ef0c6d16d5d37164bde9ca5a6c687cc52cb0a8c2eefc142c065adbb6

~~~~~python
"""Hold geometry and target terrain fixed. Average four sampling phases of the same route."""
from relief_cv import initialize,nsample
from extra_prediction import field,profile,tv,baseline
from combined import *
from guard_profile import protection
from scipy.ndimage import gaussian_filter1d
def run(src):
 initialize(src)
 cfg=home/'横坡系数.json';assert sha(cfg)=='c5f724a23d3d0ba143d7562962645915cebc567cd58d08f8441d6249d387c659'
 w=load(cfg)['全量']
 items=read(W/'中国赛道验证'/'中国41条逐线.csv');idx={r['编号']:r for r in read(root/'index.csv')}
 assert len(items)==41 and src in ('NASA','JAXA')
 out=[]
 for i,r in enumerate(items):
  k=r['编号'];q=idx[k];f=root/q['文件'];assert f.resolve()==f and sha(f)==q['sha256']
  xy,=segments(f);d=dist(xy);length=d[-1]/1000;n=round(d[-1]/20);t=np.linspace(0,d[-1],n+1)
  views=[]
  for step in range(8):
   u=t.copy();u[1:-1]+=step/8*d[-1]/n
   p=np.column_stack([np.interp(u,d,v) for v in xy.T])
   h,missing=field(p) if src=='JAXA' else field(p,nsample,(0,0))
   a,b,c=profile(h,length);base=baseline(h,length)
   change,edge,risk=protection(p,h,w,a,b,c,base)
   y=np.array([np.maximum(0,np.diff(b)*v).sum() for v in (1,-1)])
   views.append(y+change)
  a=np.array(views)
  before=abs(a-a[0]).max(1)
  b=np.array([a[::2].mean(0),a[1::2].mean(0)])
  err=abs(b[1]-b[0]).max()
  out.append(dict(编号=k,源=src,单算八相位跨度=np.ptp(a,axis=0).max(),单算偏移八分之一步=before[1],单算偏移半步=before[4],四相位平均偏移八分之一步=err,平均相对原线变化=max(abs(b[0]-a[0])),原线升=a[0,0],原线降=a[0,1],四相位平均升=b[0,0],四相位平均降=b[0,1]))
  if (i+1)%10==0:print(now(),src,i+1,flush=True)
 table('四相位'+src+'.csv',out)
 for name in list(out[0])[2:7]:
  v=np.array([r[name] for r in out]);print(name,*np.round(np.quantile(v,[.5,.9,1]),3),out[np.argmax(v)]['编号'])
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/扩样-02/profile_check.py

原文 SHA-256 6a8eb6bd93513f8ba86f3a6e5168b36ac66a55cc75b2cb2c078c782ee8f9fd53

~~~~~python
from scale_profile import *
from datetime import datetime
def read(f):
 with f.open(encoding='utf-8-sig') as t:return list(csv.DictReader(t))
def verify():
 cfg=prepare()
 cohort=H if H.parent.name=='高程研究' else W/'扩样-02'
 db=read(cohort/'开发快照257.csv')
 scores={(r['编号'],r['留出']):r for r in read(H/'尺度试验逐线.csv') if r['单源']=='JAXA'}
 assert len(scores)==514
 assert 'comparator' not in sys.modules and 'study' not in sys.modules
 out=H/'尺度剖面复算.csv';assert out.resolve()==out
 with out.open('x',encoding='utf-8-sig',newline='') as handle:
  for i,row in enumerate(db):
   k=row['编号'];f=W.parent/row['文件相对tracks']
   assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
   line,=single.segments(f)
   for label in ('家族','地区','全量'):
    w=cfg[label] if label=='全量' else cfg[label][row[label]]
    v,p,z,b=segment(line,w)
    start_end=max(abs(z[0]-b[0]),abs(z[-1]-b[-1]))
    diff=0
    if label!='全量':
     target=scores[k,label]
     diff=max(abs(v[a]-float(target[c])) for a,c in [('up_m','试验升'),('down_m','试验降'),('old_up_m','原升'),('old_down_m','原降')])
     assert diff<.001,(k,label,diff)
    rev,_,q,_=segment(line[::-1],w)
    reverse=max(abs(v['up_m']-rev['down_m']),abs(v['down_m']-rev['up_m']))
    drift=np.max(abs(q[::-1]-z))
    rec=dict(编号=k,验证=label,**v,端点变化=start_end,与封存差=diff if label!='全量' else '',反向升降差=reverse,反向剖面差=drift)
    if i==0 and label=='家族':writer=csv.DictWriter(handle,list(rec));writer.writeheader()
    writer.writerow(rec)
   if (i+1)%10==0 or i==0 or i+1==len(db):handle.flush();print(datetime.now(),i+1,len(db),flush=True)
 assert len(read(out))==771
if __name__=='__main__':verify()
~~~~~

## 早期/扩样-02/public_roll.py

原文 SHA-256 cef381449768873b4dc30dcc219e9d3abbfedb8105dd32830e8d294c20476435

~~~~~python
"""Offline evidence roll-up. Does not treat matching lengths or public links as independent routes."""
from combined import *
import re
from lxml import html
from functools import lru_cache
from urllib.parse import urljoin
B=home if home.parent.name=='高程研究' else W/'扩样-02'
@lru_cache(1024)
def inspect(f):
 folder=f.parent
 db=load(f);assert f.stem==db['host']
 out=[]
 for v in db['links']:
  g=v.get('geometry')
  if not g:continue
  k=v.get('key','')
  src=folder/(v['page_sha']+'.txt');track=folder/(g['sha256']+'.gpx')
  assert src.resolve()==src and track.resolve()==track and src.parent==track.parent==folder and sha(src)==src.stem and sha(track)==track.stem
  doc=html.fromstring(src.read_bytes().decode('utf8','replace'))
  assert v['url'] in [urljoin(v['page'],u).split('#')[0] for u in doc.xpath('//a/@href')]
  txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
  matches=re.findall(r'(?:[0-9][0-9,. \u202f]{0,7}\s*(?:m\s*)?(?:d\s*[−+\-]|[hH][mM]|m[+−\-])|(?:ascent|descent|denivel[eé]|dénivel[eé]|dislivello|elevation gain|elevation loss|höhenmeter|d[+\-]|累積標高|累计爬升)\s*[:=]?\s*\d[\d., ]{0,7}\s*m?)',txt,re.I)
  x=v.get('ref') or {}
  out.append(dict(站点=f.stem,分级='',赛道ID=k,轨迹名=v['name'],年份=x.get('日期','')[-4:],组别=x.get('组别',''),公里=round(g['actual'],3),点距P95=round(g['p95'],2),赛历升=x.get('页面升',''),赛历降=x.get('页面降',''),页面数字线索=' / '.join(dict.fromkeys(matches))[:240],匹配编号=' '.join(v['candidates']),采集状态=v['state'],官网=v['page'],原链接=v['url'],网页SHA256=v['page_sha'],GPX哈希=g['sha256'],证据相对高程研究=track.relative_to(W).as_posix()))
 return db['state'],len(db['links']),out
def run(known):
 lines=[];counts=[];seen=set()
 for folder,listfile,label in [('公开原件核验','赛站清单.json','一'),('增补官网证据','补充赛站清单.json','二')]:
  stats=Counter();hosts=load(A/listfile)
  for host in hosts:
   f=A/folder/(host+'.json')
   if not f.is_file() or not f.stat().st_size:continue
   try:state,n,rows=inspect(f)
   except (json.JSONDecodeError,PermissionError):continue
   stats['站点']+=1;stats['链接']+=n;stats['完成']+=int(state=='完成')
   for item in rows:
    g=item['GPX哈希']
    cat='已归档' if g in known else '批内重复' if g in seen else '编号匹配待复核' if item['采集状态']=='编号年份一致待去重' else '仅候选'
    stats[cat]+=1;seen.add(g)
    lines.append(dict(批次=label,**{**item,'分级':cat}))
  counts.append((len(hosts),stats))
 lines.sort(key=lambda r:(['编号匹配待复核','仅候选','已归档','批内重复'].index(r['分级']),r['站点']))
 for line in lines:
  for key,value in line.items():
   if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@')):line[key]=chr(39)+value
 table('公开补查线索.csv',lines)
 info=load(B/'汇总.json');hk=load(W/'中国赛道验证'/'激光验证'/'进度.json')
 md=f"""# 公开原件与有效样本进度

北京时间 {now()}。独立统计[主批次](统一进度.md)、[法日补充验证](横坡试验报告.md)和待复核候选。已归档原版 GPX 共 {sum(known.values())} 份，含缺少成对官网数据、待核、预告等。主批次 {info['完整参考']} 条具备完整地形对照，去掉 {info['近重复']} 条近重复后保留 **{info['代表']} 条代表，{info['家族']} 个家族**。距 1,000 条差 {1000-info['代表']} 条，距 3,000 条差 {3000-info['代表']} 条。法日另有 12 条补充验证。意大利另有 3 条版本待核，官网地图与组别简介分列，本表不追加入主批次。

法国存量请求已跑完。香港已验 {hk['verified']} / {hk['target']} 幅，{hk['full']} 条可计全程。[香港详细状态](../中国赛道验证/激光验证/进度.json) · [候选最新结果](横坡试验报告.md) · [赛事索引](../../赛事轨迹索引.md)

|官网批次|已检查 / 计划|正常完成|公开链接|原件已归档|编号匹配待复核|仅候选|重复|
|---|---:|---:|---:|---:|---:|---:|---:|
"""
 for label,(num,r) in zip(('一','二'),counts):
  md+=f"|{label}|{r['站点']} / {num}|{r['完成']}|{r['链接']}|{r['已归档']}|{r['编号匹配待复核']}|{r['仅候选']}|{r['批内重复']}|\n"
 md+="""
[逐项链接与证据](公开补查线索.csv) · [首批日志](../扩样-01/赛站运行.log) · [第二批日志](../扩样-01/增补赛站运行.log)

已检查包括超时、访问受限和无法确认爬取规则的站点。原件核对网页留档、原始链接和 GPX 摘要。链接数包括无版本佐证或未能下载的链接，不能直接加到原件数。同一个页面可能有多组数字，线索栏仅供查找，未作为官方升降字段使用。候选仍须核对年份、组别、路线几何、来源和独立地形参考。赛历与官网值分别记录。

本地跟踪每两分钟更新一次，至本批站点及香港下载完成或达到 12 小时。关闭进程或重启会中止跟踪。单次离线重建可在本目录执行 python -B public_roll.py。
"""
 put('专项总览.md',md)
 print(now(),[(s['站点'],n,s['链接'],s['编号匹配待复核']) for n,s in counts],hk['verified'],flush=True)
 return all(n==s['站点'] for n,s in counts) and hk['verified']>=hk['target']
if __name__=='__main__':
 for i in range(360 if '--watch' in sys.argv else 1):
  known=Counter(sha(f) for f in (root/'官方原版').glob('*.gpx'))
  if run(known) or '--watch' not in sys.argv:break
  time.sleep(120)
~~~~~

## 早期/扩样-02/real_short.py

原文 SHA-256 a3693e976fca08e9d431a32fb80cafc1a0dc63d55463f62799174d3f987f7169

~~~~~python
from guard_new import *
from coherent import trial,sides
import single
def block(y):
 return np.add.reduceat(np.maximum(0,np.diff(y)[:,None]*[1,-1]),np.arange(0,len(y)-1,25),axis=0)
def run(src):
 assert src in ['JAXA','NASA']
 initialize(src)
 cfg=load(home/'横坡系数.json');out=[]
 hk=defaultdict(list)
 for v in read(W/'中国赛道验证'/'激光验证'/'有效段分块.csv'):
  if v['源']==src:hk[v['编号']].append(v)
 ix={v['编号']:v for v in read(root/'index.csv')}
 valid=[dict(id=k,file=ix[k]['文件'],sha256=ix[k]['sha256'],family='HK') for k,seq in hk.items() if np.mean([int(v['有效']) for v in seq])>=.9]
 for name,seq in [('六站',extras()),('后增',history()),('香港',valid)]:
  expected={v['编号']:v for v in read(B/('横坡后增'+('六站' if name=='六站' else '代表')+'逐线.csv')) if v['源']==src}
  for x in seq:
   k=x['id'];f=root/x['file'];assert f.resolve()==f and sha(f)==x['sha256']
   xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
   h,miss=field(p) if src=='JAXA' else field(p,nsample,(0,0))
   a,b,c=profile(h,km);base=baseline(h,km)
   w=cfg['地区']['中国'] if name=='香港' else cfg['全量'] if name=='六站' else cfg['家族'][x['family']]
   change,edge,risk=protection(p,h,w,a,b,c,base)
   z,_=blend(b,edge,change)
   sw=sides(p,h[0],single.sample if src=='JAXA' else nsample,(-3,6) if src=='JAXA' else (0,0))
   y,weight=trial(z,sw);rev,_=trial(z[::-1],sw[::-1][[2,0,1],::-1])
   assert np.max(abs(y-rev[::-1]))<1.e-6 and max(abs(z[[0,-1]]-y[[0,-1]]))<1.e-6
   row=dict(组=name,源=src,编号=k,家族=x['family'],权重=weight,缺侧线=int(not np.isfinite(sw).all()))
   if name=='香港':
    ok=np.array([v['有效']=='1' for v in hk[k]])
    ref=np.array([[float(v['激光升']),float(v['激光降'])] for v in hk[k] if v['有效']=='1'])
   for label,line in [('原版',b),('横坡',z),('短坡',y)]:
    if name=='香港':
     err=block(line)[ok]-ref
     row[label+'全程']=float(np.max(abs(err.sum(0)))) if ok.all() else ''
     row[label+'分段']=float(np.mean(abs(err).max(1)))
    else:
     u,d=[np.maximum(0,np.diff(line)*sign).sum() for sign in (1,-1)]
     row[label+'全程']=max(abs(u-x['up']),abs(d-x['down']))
     if label=='横坡':assert abs(float(expected[k]['横坡误差'])-row[label+'全程'])<1e-5
     row[label+'分段']=''
   out.append(row)
  for metric in (['分段','全程'] if name=='香港' else ['全程']):
   group=[v for v in out if v['组']==name and v['横坡'+metric]!='']
   def stat(label):
    return np.mean([np.mean([v[label+metric] for v in group if v['家族']==fam]) for fam in set(v['家族'] for v in group)])
   print(src,name,metric,len(group),*[round(stat(label),3) for label in ['原版','横坡','短坡']],sum(v['短坡'+metric]<v['横坡'+metric] for v in group),flush=True)
 table('真实短坡'+src+'.csv',out)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/扩样-02/relief_cv.py

原文 SHA-256 f7274c34230c97f5be298ad3297868f8618d9cee2e851964134dc0964ef68887

~~~~~python
"""Read only one DEM per call. Never use GPX elevations or published totals."""
from pathlib import Path
import os,sys,csv,time,json
import numpy as np
from scipy.ndimage import gaussian_filter1d
here=Path(__file__).resolve().parent
work=here.parent if here.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
a1=work/'扩样-01'
sys.path.insert(0,str(a1))
from org_predict import prep,register,comparator,single,nsample,sha,segments,grid,dist
import engine
def initialize(source):
 prep();register()
 for d in [work/'第二阶段'/'tiles',a1/'补充地形']:
  for f in (d/'下载记录').glob('*.json'):
   meta=json.loads(f.read_bytes())
   s,_,x,y=f.stem.split('_')
   x,y=int(x),int(y.split('.')[0])
   if source=='NASA' and s=='1':
    p=d/'nasadem-hgt-v001'/f.stem[2:]
    comparator.catalogue().setdefault((x,y),(p,meta['sha256'],meta['nodata']))
   if source=='JAXA' and s=='0':
    p=d/'aw3d30-v3.2'/f.stem[2:]
    single.manifest.setdefault(f'{x},{y}',dict(file=p.relative_to(work.parent).as_posix(),sha256=meta['sha256'],nodata=meta['nodata']))
def calc(p,h):
 # Direction over about 40 m. Cross slope removes the component parallel to the track.
 v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 speed=np.linalg.norm(v,axis=1)
 u=v/np.maximum(speed,1.e-9)[:,None]
 z=h[0];out={}
 for size,i in [(15,1),(45,5),(90,9)]:
  x,y,e,w=h[i:i+4]
  dx,dy=(x-y)/(2*size),(e-w)/(2*size)
  cross=np.abs(dx*u[:,1]-dy*u[:,0])
  out[f'cross{size}']=cross.mean()
  out[f'grad{size}']=np.hypot(dx,dy).mean()
  out[f'residual{size}']=np.abs(z-(x+y+e+w)*.25).mean()/size
  if size==45:
   out['steep_cross']=np.maximum(0,cross-.3).mean()
   out['contour']=np.mean(cross/(1+np.square(np.gradient(z)/1.5)))
   out['switchbacks']=np.mean(cross*np.maximum(0,1-speed/20))
   out['flat']=np.mean(1/(1+(np.hypot(dx,dy)/.08)**2))
 out['turns']=np.maximum(0,1-speed/20).mean()
 out['along']=np.mean(abs(np.diff(z)))/20
 out['micro']=np.mean(abs(z-gaussian_filter1d(z,1.25,mode='reflect')))/20
 out['macro']=np.mean(abs(z-gaussian_filter1d(z,6,mode='reflect')))/120
 return out
def run(source):
 assert source in ('NASA','JAXA')
 initialize(source)
 snap=here/'开发快照257.csv'
 if not snap.exists():snap=here/'有效代表.csv'
 assert sha(snap)=='144dcd10be6c665d017853e7b4ed5761aaa2066b217cf6b23b42aeb29a8c8e03'
 out=here/(source+'地形特征.csv');assert out.resolve()==out
 with snap.open(encoding='utf-8-sig') as f:records=list(csv.DictReader(f))
 with out.open('x',encoding='utf-8-sig',newline='') as f:
  for i,r in enumerate(records):
   p=work.parent/r['文件相对tracks']
   assert p.resolve()==p and sha(p)==r['sha256']
   xy,=segments(p);q=grid(xy,20)
   h,miss=engine.field(q) if source=='JAXA' else engine.field(q,nsample,(0,0))
   assert np.isfinite(h).all()
   v=calc(q,h);reverse=calc(q[::-1],h[:,::-1])
   np.testing.assert_allclose(list(v.values()),list(reverse.values()),rtol=1e-7,atol=1e-7)
   row=dict(id=r['编号'],n=len(q),missing=miss,**v)
   if i==0:writer=csv.DictWriter(f,list(row));writer.writeheader()
   writer.writerow(row)
   if (i+1)%25==0 or i==len(records)-1:f.flush();print(source,i+1,flush=True)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/扩样-02/review4.py

原文 SHA-256 29ba93e11e0b7fee447b117b643b18f5abff78fcaa2efa3e2d11e9b8fddae19a

~~~~~python
from approve11 import *
from partner_tdt import geom
from lxml import html
from urllib.parse import urljoin
import re
dr=A/'公开原件核验'
def check4():
 refs={r['赛道ID']:r for r in read(A/'赛历线索.csv')};jobs=[];trees=[]
 for host in ['mtfuji100.com','gapencimes.fr']:
  for row in load(dr/(host+'.json'))['links']:
   if not row.get('geometry'):continue
   k,=row['candidates'];s=refs[k]
   key,label,km,up,down={'334999':('FUJI100mi','26FUJI100mi',None,None,None),'335025':('ASUMI40k','26ASUMI40k',None,None,None),'358213':('Trail des 3 Cols','trail_3_cols_2026',44,2172,2481),'358215':('Trail des Crêtes','trail_cretes_2026',26,1271,1580)}[k]
   page=dr/(row['page_sha']+'.txt')
   assert sha(page)==row['page_sha'] and row['page'].startswith('https://'+host+'/')
   doc=html.fromstring(page.read_bytes().decode('utf8','replace'))
   txt=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::style|ancestor::script)]')).split())
   assert label in row['url'] and s['日期'].endswith('2026') and k in row['candidates'] and row['url'] in [urljoin(row['page'],url) for url in doc.xpath('//a/@href')]
   f=dr/(row['geometry']['sha256']+'.gpx');z=geom(f.read_bytes())
   assert z['sha256']==f.stem and z['p95']<=100 and z['maximum']<=500
   xy,=segments(f)
   if up:
    match=re.search(r'Distance\s*:\s*(\d+) km Dénivelés\s*:\s*(\d+) m D\+ / (\d+) m D-',txt)
    assert match and tuple(map(int,match.groups()))==(km,up,down) and '2026' in row['name']
    tag='gap';source=match[0];event='Gapen’cimes'
   else:
    assert key.lower() in txt.lower() and '2026' in txt
    km=float(s['公布公里']);tag='fuji';source='GPX version '+row['url'].split('/')[-1];event='Mt.FUJI 100'
   assert abs(z['actual']/km-1)<.03
   name=tag+'_2026_'+k
   jobs.append(dict(id=name,year=2026,key=k,group=key,event=event,file='官方原版/'+name+'.gpx',page=row['page'],download=row['url'],page_sha=row['page_sha'],sha256=f.stem,source=source,km=z['actual'],published=km,officialup=up,officialdown=down,calendarup=s['页面升'],calendardown=s['页面降'],calendar=s['赛事页面'],meta_sha=s['页面摘要'],family='ORG-'+tag))
   trees.append(tree(xy))
 assert len(jobs)==4
 for i,(r,t) in enumerate(zip(jobs,trees)):
  assert all(min(pair(t,u))<.9 for j,u in enumerate(trees) if j!=i)
  r['max_fraction']=0.;r['partner']=''
 for row in read(home/'几何分组.csv')+load(home/'秩父原件.json'):
  xy,=segments(root/row['file'])
  if not ((xy[:,0].min()<7.1 and xy[:,0].max()>4.9 and xy[:,1].min()<45.1 and xy[:,1].max()>43.9) or (xy[:,0].min()<139.1 and xy[:,0].max()>137.9 and xy[:,1].min()<36.1 and xy[:,1].max()>34.9)):continue
  u=tree(xy)
  for r,t in zip(jobs,trees):
   ab=pair(t,u);assert min(ab)<.9
   if max(ab)>r['max_fraction']:r.update(max_fraction=max(ab),partner=row['id'])
 for r in jobs:print(r['id'],r['max_fraction'],r['partner'],r['source'])
 put('法日原件.json',json.dumps(jobs,ensure_ascii=False,indent=1))
if __name__=='__main__':check4()
~~~~~

## 早期/扩样-02/scale_limit.py

原文 SHA-256 c9dd723a5e8252e283871900376a9410e6de6e224594ef90236ab8b0074f1c59

~~~~~python
from cv_jaxa import *
B=home if home.parent.name=='高程研究' else W/'扩样-02'
def data():
 assert sha(home/'尺度收缩设计.md')=='d05e09f06e1651a98ea423ec9b612420a8c04a8752abbd59df3904bfaff1ded4'
 assert sha(home/'cv_jaxa.py')=='f161883dd4363bd9195f906409294d9b397ab1812091b7a312cfa9cd3852ac19'
 assert sha(B/'开发快照257.csv')=='144dcd10be6c665d017853e7b4ed5761aaa2066b217cf6b23b42aeb29a8c8e03'
 rows=read(B/'开发快照257.csv')
 groups={label:np.array([r[label] for r in rows]) for label in ('家族','地区')}
 assert len(rows)==257 and len(set(groups['家族']))==51
 return rows,groups
def design(rows,src,new=False):
 if not new:db={k:v for (k,s),v in preds().items() if s==src}
 else:db={v['id']:v for f in ('法日','秩父','卡比洛努姆') for v in read(B/(f+'预测.csv')) if v['source']==src}
 def uv(label):return np.array([[float(db[v['编号']][label+x]) for x in ('up','down')] for v in rows])
 a,b,c,d=map(uv,['40','80','120','base'])
 assert np.min(a-b)>-1.e-5 and np.min(b-c)>-1.e-5
 x=np.column_stack([(b-d).mean(1),(a-c).mean(1)])
 target=np.array([[float(v[i]) for i in ('地形升','地形降')] for v in rows])
 return x,b,target,.5*(c-b).mean(1),.5*(a-b).mean(1)
def train(x,y,g):
 n=Counter(g);w=np.array([1/n[k] for k in g]);w/=w.sum()
 def obj(t):
  e=x@t-y;s=np.hypot(e,10)
  return w@(s-10)+5*t@t,x.T@(w*e/s)+10*t
 fit=minimize(obj,np.zeros(2),jac=True,method='BFGS')
 assert np.linalg.norm(obj(fit.x)[1])<2e-5
 return fit.x.tolist()
def learn():
 rows,folds=data();x,b,ref,*_=design(rows,'JAXA');y=(ref-b).mean(1);g=folds['家族']
 m=dict(设计=sha(home/'尺度收缩设计.md'),程序=sha(home/'scale_limit.py'),输入='JAXA',全量=train(x,y,g))
 for label,fold in folds.items():
  m[label]={}
  for k in sorted(set(fold)):
   mask=fold!=k;assert not set(g[mask]) & set(g[~mask])
   m[label][k]=train(x[mask],y[mask],g[mask])
 return m
def freeze():
 m=learn();f=home/'尺度系数.json';assert f.resolve()==f
 with f.open('x',encoding='utf8') as h:json.dump(m,h,ensure_ascii=False,indent=1)
 print(sha(f),m['全量'])
def replay(rows,src,label,weights,new=False):
 x,b,ref,lo,hi=design(rows,src,new)
 delta=np.clip(np.sum(x*weights,axis=1),lo,hi)
 adj=b+delta[:,None]
 assert np.min(adj)>-1.e-6 and np.isfinite(adj).all()
 np.testing.assert_allclose(np.diff(adj),np.diff(b),rtol=0,atol=1e-7)
 return [dict(编号=v['编号'],家族=v['家族'],地区=v['地区'],单源=src,留出=label,调整=delta[i],原升=b[i,0],原降=b[i,1],试验升=adj[i,0],试验降=adj[i,1],地形升=ref[i,0],地形降=ref[i,1],原误差=max(abs(b[i]-ref[i])),试验误差=max(abs(adj[i]-ref[i]))) for i,v in enumerate(rows)]
def evaluate(h):
 f=home/'尺度系数.json';assert sha(f)==h
 m=load(f);assert m==learn()
 rows,folds=data();detail=[];overall=[];regional=[]
 for src in ['JAXA','NASA']:
  for label,fold in folds.items():
   records=replay(rows,src,label,np.array([m[label][k] for k in fold]))
   detail.extend(records);overall.append(compare(label,src,records))
   for region in sorted(set(folds['地区']))+['除法国本土']:
    part=[v for v in records if (v['地区']!='法国' if region=='除法国本土' else v['地区']==region)]
    regional.append(dict(地区=region,**compare(label,src,part)))
 table('尺度试验逐线.csv',detail);table('尺度试验汇总.csv',overall);table('尺度试验地区.csv',regional)
 a,b=overall[:2]
 gates=dict(家族改善至少百分之五=a['改善百分比']>=5,区间上界小于零=a['区间高']<0,尾部未退化=a['试验P90']<=a['原P90'],跨区未退化=b['试验家族']<=b['原家族'])
 put('尺度试验判定.json',json.dumps(dict(封存=h,条件=gates,进入剖面验证=all(gates.values())),ensure_ascii=False,indent=1))
 for v in overall:print(v['单源'],v['留出'],*[round(v[k],2) for k in ['原家族','试验家族','改善百分比','区间低','区间高','原P90','试验P90','改善家族']])
 print(gates)
def fresh(h):
 f=home/'尺度系数.json';assert sha(f)==h
 m=load(f);assert m['程序']==sha(home/'scale_limit.py')
 rows=read(B/'九条补充复核.csv');assert len(rows)==9
 for r in rows:
  k=r['编号'].split('_')[0];r['家族']=k;r['地区']='日本' if k in ('fuji','ftr') else '法国'
 hits=read(B/'增补九条相交.csv')
 assert all(v['新增'].split('_')[0]==v['对方'].split('_')[0] for v in hits)
 rows=[v for v in rows if v['JAXA误差'] and v['NASA误差']]
 detail=[];summ=[]
 for src in ['JAXA','NASA']:
  part=replay(rows,src,'增补',np.array(m['全量']),True)
  for r,v in zip(rows,part):assert abs(float(r[src+'误差'])-v['原误差'])<.011
  detail.extend(part)
  for name in sorted(set(r['家族'] for r in rows)):
   summ.append(dict(家族=name,**compare('增补',src,[q for q in part if q['家族']==name])))
 table('尺度试验新增逐线.csv',detail);table('尺度试验新增分组.csv',summ)
 print(now(),'paired',len(rows),flush=True)
 return len(rows)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='score':evaluate(sys.argv[2])
 elif sys.argv[1]=='fresh':
  for i in range(120 if '--watch' in sys.argv else 1):
   if fresh(sys.argv[2])==9 or '--watch' not in sys.argv:break
   time.sleep(120)
 else:raise ValueError('freeze/score/fresh')
~~~~~

## 早期/扩样-02/scale_profile.py

原文 SHA-256 9e9c7aa739505d2157437003c6d9f9642b108a2746777f64c4d4023e6a183009

~~~~~python
"""Experimental JAXA-only continuous profile, requires the archived 1.3.0 implementation."""
from pathlib import Path
import sys,os,hashlib,json,argparse,csv
import numpy as np
from scipy.optimize import brentq
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
D=W/'JAXA单源-04'/'JAXA'
sys.path.insert(0,str(D))
import model4 as m
import single
VERSION='1.4.0-rc.1'
def readchecked(p,h):
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=h:raise ValueError('文件校验失败 '+p.name)
 return json.loads(b)
def prepare():
 cfg=readchecked(H/'尺度系数.json','ea5a3320b84b4fad6cb35b3dfc8381bc8e3de096893d97e5ab99a169b5bc60bd')
 readchecked(D/'aw3d30.json','873914356e84641630b823141f56765dafb28572b69fb4199745183429b9844e')
 if cfg['输入']!='JAXA':raise ValueError('参数源不一致')
 for base in (W/'第二阶段'/'tiles',W/'扩样-01'/'补充地形'):
  for meta in (base/'下载记录').glob('0_aw_*.tif.json'):
   file=base/'aw3d30-v3.2'/meta.name[2:-5]
   _,x,y=file.stem.split('_')
   if not file.is_file():continue
   if file.resolve()!=file or meta.resolve()!=meta:raise ValueError('JAXA 文件路径异常')
   obj=json.loads(meta.read_bytes())
   if obj['grid']!=3600:raise ValueError('JAXA 格网不符')
   single.manifest.setdefault(f'{int(x)},{int(y)}',dict(file=file.relative_to(W.parent).as_posix(),sha256=obj['sha256'],nodata=obj['nodata']))
 return cfg
def blend(main,edge,change):
 if abs(change)<1e-8:return main.copy(),0.
 goal=m.tv(main)+2*change
 r=brentq(lambda v:m.tv(main+v*(edge-main))-goal,0.,1.,xtol=1.e-13)
 z=main+r*(edge-main)
 if np.max(np.abs(z[[0,-1]]-main[[0,-1]]))>1e-6 or abs(m.tv(z)-goal)>1.e-6:raise ValueError('端点或累计量不一致')
 return z,r
def segment(xy,w):
 km=single.dist(xy)[-1]/1000
 p=single.grid(xy,20)
 h,miss=m.field(p)
 a,b,c=m.profile(h,km)
 base=m.baseline(h,km)
 volumes=np.array([m.tv(q) for q in [a,b,c,base]])/2
 change=np.clip(w[0]*(volumes[1]-volumes[3])+w[1]*(volumes[0]-volumes[2]),.5*(volumes[2]-volumes[1]),.5*(volumes[0]-volumes[1]))
 edge=a if change>=0 else c
 z,r=blend(b,edge,change)
 if not np.isfinite(z).all() or np.any(z<np.minimum(b,edge)-1e-7) or np.any(z>np.maximum(b,edge)+1e-7):raise ValueError('剖面超出边界')
 def totals(v):return [float(np.maximum(0,s*np.diff(v)).sum()) for s in (1,-1)]
 u,d=totals(z);u0,d0=totals(b)
 if max(abs(u-u0-change),abs(d-d0-change),abs(u-d-h[0,-1]+h[0,0]))>1e-6:raise ValueError('累计量守恒错误')
 return dict(km=km,up_m=u,down_m=d,old_up_m=u0,old_down_m=d0,adjust_m=change,blend=r,missing_ring=miss,samples=len(z),max_offset_m=np.max(np.abs(z-b))),p,z,b
def run(path,export=None):
 w=prepare()['全量'];parts=[];rows=[];km=u=d=0.
 for i,xy in enumerate(single.segments(path)):
  item,p,z,b=segment(xy,w)
  if export:
   du=np.r_[0,np.diff(z)]
   rows.extend(zip([i]*len(z),np.linspace(km,km+item['km'],len(z)),p[:,0],p[:,1],z,b,u+np.maximum(0,du).cumsum(),d+np.maximum(0,-du).cumsum()))
  parts.append(item);km+=item['km'];u+=item['up_m'];d+=item['down_m']
 if export:
  with export.open('x',encoding='utf-8-sig',newline='') as f:
   q=csv.writer(f);q.writerow('segment km lon lat profile_m profile_130_m up_m down_m'.split());q.writerows(rows)
 return dict(version=VERSION,source='JAXA',experimental=True,km=km,up_m=u,down_m=d,segments=parts)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('gpx',type=Path);p.add_argument('--profile',type=Path)
 a=p.parse_args()
 try:print(json.dumps(run(a.gpx,a.profile),ensure_ascii=False,allow_nan=False,indent=1))
 except (ValueError,OSError,KeyError,TypeError) as e:p.error(str(e))
~~~~~

## 早期/扩样-02/short_probe.py

原文 SHA-256 232ca83f8a5181de1001ed7686d5508d6e3a311dfaadd74c2745549a4eb07ac6

~~~~~python
from guard_profile import *
from coherent import trial,direct,sides
def run():
 w=prepare()['全量'];rows=[]
 for wave in (80,100,120,160,200,240,320,480,640):
  for lateral in ('一致','错相','长短混合'):
   def surface(q):
    t=(q[:,0]-110)*111195
    r=8*np.sin(2*np.pi*t/wave+(q[:,1]*111195*np.pi/15 if lateral=='错相' else 0))
    return r+(70*np.sin(np.pi*t/1000) if lateral=='长短混合' else 0)
   p=np.column_stack([110+np.arange(201)*20/111195,np.zeros(201)])
   t=np.column_stack([110+np.arange(401)*10/111195,np.zeros(401)])
   truth=surface(t);q=np.r_[2*truth[0]-truth[4:0:-1],truth,2*truth[-1]-truth[-2:-6:-1]]
   ref=np.convolve(np.convolve(q,np.ones(5)/5,'valid'),np.ones(5)/5,'valid')
   h,miss=m.field(p,surface,(0,0))
   a,b,c=m.profile(h,4);base=m.baseline(h,4)
   delta,edge,risk=protection(p,h,w,a,b,c,base);z,_=blend(b,edge,delta)
   swath=sides(p,h[0],surface,(0,0))
   y,weight=trial(z,swath)
   rev,_=trial(z[::-1],swath[:,::-1])
   assert max(abs(rev[::-1]-y))<1e-6 and abs(y[0]-z[0])+abs(y[-1]-z[-1])<1e-6
   v=dict(周期米=wave,侧线=lateral,权重=weight)
   for name,arr in [('参考',ref),('原采样',h[0]),('固定基线',base),('四十米',a),('原版',b),('横坡',z),('直接',direct(swath)[0]),('短坡',y)]:v[name]=np.maximum(np.diff(arr),0).sum()
   rows.append(v)
   if lateral=='一致':print(wave,*[round(x,2) for x in list(v.values())[2:]])
 with (H/'短坡解析试验.csv').open('x',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/summarize9.py

原文 SHA-256 b4defb4550841adce2a9d72d33281b1981f31457a97326952c61b415ec193cec

~~~~~python
from check_seven import *
def reference(r):
 p=points(r);z=[]
 for row in get('卡比洛努姆参考请求.csv'):
  if row['key']!=r['key']:continue
  assert int(row['start'])==len(z) and not row['error'] and not int(row['missing'])
  f=B/row['path'];assert f.resolve()==f and f.is_relative_to(B) and sha(f)==row['sha256']
  z.extend(parse(p[len(z):len(z)+int(row['n'])],f.read_bytes()))
 row,=[x for x in get('卡比洛努姆测绘结果.csv') if x['id']==r['id']]
 assert len(z)==len(p)==int(row['n']) and np.isfinite(z).all()
 dz=np.diff(smooth(np.array(z),'tri',9))
 u,d=[np.maximum(0,s*dz).sum() for s in (1,-1)]
 np.testing.assert_allclose([u,d],[float(row[k]) for k in ('up80','down80')],atol=1.e-7,rtol=0)
 return len(z),u,d
def gather():
 raw=[r for tag in ['秩父','法日','卡比洛努姆'] for r in load(B/(tag+'原件.json'))]
 db={v['编号']:v for v in get('新增七条核验.csv')}
 preds={(x['id'],x['source']):x for tag in ['秩父','法日','卡比洛努姆'] for x in get(tag+'预测.csv')}
 out=[];trees=[]
 for r in raw:
  k=r['id'];f=root/r['file'];assert f.resolve()==f and f.is_relative_to(root/'官方原版') and sha(f)==r['sha256']
  xy,=segments(f);trees.append((k,tree(xy)))
  if k in db:
   item=db[k];assert item['sha256']==r['sha256'] and not int(item['缺点'])
   n,u,d=int(item['总点数']),float(item['地形升']),float(item['地形降'])
  else:n,u,d=reference(r)
  a,b=r.get('officialup') or '',r.get('officialdown') or ''
  x,y=map(float,[r.get('calendarup',r.get('up')),r.get('calendardown',r.get('down'))])
  v=dict(编号=k,赛事=r['event'],组别=r['group'],公里=round(r['km'],3),官网升=a,官网降=b,赛历升=x,赛历降=y,测绘点=n,地形升=round(u,2),地形降=round(d,2),官网升减地形=round(a-u,2) if a else '',官网降减地形=round(b-d,2) if b else '',赛历升减地形=round(x-u,2),赛历降减地形=round(y-d,2),证据='官网成对' if b else ('官网仅爬升' if a else '对应版本待核'),官网=r['page'],赛历=r.get('calendar',r.get('metadata')),原件=r['file'],sha256=r['sha256'])
  for src in ['JAXA','NASA']:
   for suffix in ['升','降','误差']:v[src+suffix]=''
   if (k,src) not in preds:continue
   p=preds[k,src];assert not int(p['missing_ring']) and abs(float(p['km'])-r['km'])<1e-5
   s,t=[float(p['80'+col]) for col in ['up','down']]
   for suffix,number in zip(['升','降','误差'],[s,t,max(abs(s-u),abs(t-d))]):
    if k in db and item[src+suffix]:
     assert abs(number-float(item[src+suffix]))<=.011
     number=float(item[src+suffix])
    v[src+suffix]=round(number,2)
  out.append(v)
 assert len(set(q['sha256'] for q in out))==len(out)==9
 return out,trees
def overlap(trees):
 hits=[]
 for i,(k,t) in enumerate(trees):
  for j,u in trees[:i]:
   a,b=pair(t,u)
   if max(a,b)>0:hits.append(dict(新增=k,对方=j,新增落在对方=b,对方落在新增=a))
 old=get('几何分组.csv');assert len(old)==576
 for r in old:
  f=root/r['file'];assert sha(f)==r['sha256']
  xy,=segments(f);u=tree(xy)
  for k,t in trees:
   a,b=pair(t,u)
   if max(a,b)>0:hits.append(dict(新增=k,对方=r['id'],新增落在对方=b,对方落在新增=a))
 assert hits
 table('增补九条相交.csv',hits)
 return hits
def run():
 out,trees=gather()
 hits=overlap(trees)
 assert all(min(r['新增落在对方'],r['对方落在新增'])<.9 for r in hits)
 table('九条补充复核.csv',out)
 n=sum(r['JAXA误差']!='' and r['NASA误差']!='' for r in out)
 md=f"""# 法日九条原版赛道补充验证

[主批进度](统一进度.md) · [逐项数值和原件哈希](九条补充复核.csv) · [路线重合](增补九条相交.csv) · [秩父逐段试验](秩父诊断.md) · [冻结算法试验](修正结论.md)

9 份原件全部有测绘参考，共 {sum(r['测绘点'] for r in out):,} 个采样点。两套单源预测均完成 {n}/9。单独列出以保持 576 条主批和 257 条开发快照可复算。以约 50 米采样、50 米邻域、双向覆盖率均达到 90% 为近重复，与主批及本批交叉检查未发现近重复。9 条分属 4 个赛事家族。同场长短组别之间的重合不用于划分独立验证集。

原始坐标约每 10 米采样，统一用约 80 米三角平滑。日本采用国土地理院 z14 DEM，法国采用 IGN RGE ALTI。JAXA 与 NASA 各自运行冻结版 1.3.0。误差按爬升与下降绝对误差较大者统计。单位为米，空缺表示未获对应证据。各列表示不同来源，地形参考受空间分辨率、桥隧等限制。

|官网组别|官网升 / 降|赛历升 / 降|测绘升 / 降|JAXA 误差|NASA 误差|证据|
|---|---:|---:|---:|---:|---:|---|
"""
 def val(x):return '—' if x=='' else f'{x:g}'
 for r in out:
  md+=f"|[{r['组别']}]({r['官网']})|{val(r['官网升'])} / {val(r['官网降'])}|[{val(r['赛历升'])} / {val(r['赛历降'])}]({r['赛历']})|{r['地形升']} / {r['地形降']}|{val(r['JAXA误差'])}|{val(r['NASA误差'])}|{r['证据']}|\n"
 md+="""
## 需要复核的公布值

- Gapen’cimes 的两个组别同一官网页面均有 GPX 和成对的升降。相对测绘，三山口组官网数值低约 353 / 356 米，山脊组相差约 128 / 129 米。官网与赛历的两组升降本身也不一致。均超过 50 米且超过官网值的 5%，列为待复核。尚不能确定是比赛版本、计算尺度还是发布错误。
- Cabillonum 官网只列爬升，比相同赛道编号的赛历分别低 3 米和 8 米。官网下降留空。两组差异均未达到复核阈值。
- 秩父、富士的官网 GPX 和赛历在里程或版本上仍需核对。保留赛历字段供复查。秩父 100 英里组赛历爬升比地形参考低约 848 米，不能据此指认主办方发布错误。
- 本批不参与拟合。只有 Gapen’cimes 两条有直接对应的官网双值。各赛道的原始文件与公布值见[总索引](../../赛事轨迹索引.md)。

[秩父来源](秩父原件.json) · [加普与富士来源](法日原件.json) · [卡比洛努姆来源](卡比洛努姆原件.json) · [七条复核过程](新增七条报告.md) · [卡比洛努姆测绘请求](卡比洛努姆参考请求.csv)
"""
 put('九条补充复核.md',md)
 print('verified',n,sum(r['测绘点'] for r in out),len(hits),flush=True)
 return n
if __name__=='__main__':
 for i in range(120 if '--watch' in sys.argv else 1):
  if run()==9 or '--watch' not in sys.argv:break
  time.sleep(120)
~~~~~

## 早期/扩样-02/verify_cv.py

原文 SHA-256 101f089ed5be7fad806fee05ef0f981606acbbc8615080d21583cae71fcfab1b

~~~~~python
"""Verify every fit from JAXA only and recompute evaluation statistics without rewriting evidence."""
from combined import *
import cv_jaxa,cv_slope
def check(lib,file):
 data=load(home/file);assert sha(Path(lib.__file__))==data['code']
 ids,g,c,ref=lib.base_data()
 features=lib.features
 def j_only(ids,source):
  assert source=='JAXA'
  return features(ids,source)
 x,b,km,_,_=j_only(ids,'JAXA')
 delta=(ref-b).mean(1)/km
 n=0
 for tag,groups in [('家族',g),('地区',c)]:
  for key in sorted(set(groups)):
   m=groups!=key;assert not set(g[m])&set(g[~m])
   trained=lib.fit(x[m],delta[m],g[m])
   for name,v in trained.items():np.testing.assert_allclose(v,data['models'][tag][key][name],rtol=1.e-7,atol=1.e-7)
   n+=1
 def compare_table(name,rows):
  prior=read(home/name)
  assert len(rows)==len(prior)
  for p,q in zip(prior,rows):
   assert p.keys()==q.keys()
   for k,v in q.items():
    if str(v)!=p[k]:assert math.isclose(float(v),float(p[k]),abs_tol=1.e-7,rel_tol=1.e-7)
 def compare_json(name,text):
  result=json.loads(text);prior=load(home/name)
  assert prior['条件']==result['条件'] and prior['封存']==result['封存']
  assert prior['可进入剖面验证']==result['可进入剖面验证']==False
 lib.table=compare_table;lib.put=compare_json
 lib.score(sha(home/file))
 print('verified',file,n,len(ids))
if __name__=='__main__':
 for f,h in load(home/'开发封存.json').items():assert sha(home/f)==h,f
 check(cv_jaxa,'按组封存.json')
 check(cv_slope,'坡面封存.json')
~~~~~

## 早期/扩样-02/wide.py

原文 SHA-256 2854cdddebd1ae151bdcb0140c8fd274d24be2acad30548750acc4b99ebe907e

~~~~~python
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as gauss
import numpy as np
def direct(a):
 n=a.shape[-1]
 t=np.arange(n)
 z=CubicSpline(t,a,axis=-1)(np.arange(2*n-1)/2)
 def tri(x):
  q=np.r_[2*x[0]-x[4:0:-1],x,2*x[-1]-x[-2:-6:-1]]
  return np.convolve(np.convolve(q,np.ones(5)/5,'valid'),np.ones(5)/5,'valid')[::2]
 return np.asarray([tri(q) for q in z])
def sides(p,centre,sampler,offset):
 scale=np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
 a=np.gradient(p,axis=0)*scale
 norm=np.column_stack([-a[:,1],a[:,0]])/np.maximum(np.linalg.norm(a,axis=1)[:,None],1.e-9)
 c=p+np.array(offset)/scale
 z=sampler(np.vstack([c+s*norm/scale for s in (15,-15,45,-45)])).reshape(4,-1)
 return np.vstack([centre,z])
def trial(start,swath):
 if len(start)<12 or not np.isfinite(swath).all():return start,0.
 direct_z=direct(swath)
 small=direct_z-gauss(direct_z,3,axis=1)
 diff=gauss((small[1:]-small[0])**2,5,axis=1).max(0)
 power=gauss(small[0]**2,5)
 ratio=power/(power+.25+8*diff)
 t=np.clip((ratio-.8)/.15,0,1)
 trust=t*t*(3-2*t)
 weight=trust*np.minimum(1,np.minimum(np.arange(len(start)),np.arange(len(start))[::-1])/4)
 y=start+weight*(direct_z[0]-start)
 if np.abs(np.diff(y)).sum()>np.abs(np.diff(swath[0])).sum()+1e-7:return start,0.
 return y,float(weight.mean())
~~~~~

## 早期/扩样-02/wide_known.py

原文 SHA-256 301c937f81e3f3a09e94df6fa5c463883d1b93e233090a5bf3a8a495ac9387a6

~~~~~python
from guard_profile import *
from wide import trial,direct,sides
def run():
 w=prepare()['全量'];rows=[]
 for wave in (80,100,120,160,200,240,320,480,640):
  for lateral in ('一致','错相','长短混合'):
   def surface(q):
    t=(q[:,0]-110)*111195
    r=8*np.sin(2*np.pi*t/wave+(q[:,1]*111195*np.pi/15 if lateral=='错相' else 0))
    return r+(70*np.sin(np.pi*t/1000) if lateral=='长短混合' else 0)
   p=np.column_stack([110+np.arange(201)*20/111195,np.zeros(201)])
   t=np.column_stack([110+np.arange(401)*10/111195,np.zeros(401)])
   truth=surface(t);q=np.r_[2*truth[0]-truth[4:0:-1],truth,2*truth[-1]-truth[-2:-6:-1]]
   ref=np.convolve(np.convolve(q,np.ones(5)/5,'valid'),np.ones(5)/5,'valid')
   h,miss=m.field(p,surface,(0,0))
   a,b,c=m.profile(h,4);base=m.baseline(h,4)
   delta,edge,risk=protection(p,h,w,a,b,c,base);z,_=blend(b,edge,delta)
   swath=sides(p,h[0],surface,(0,0))
   y,weight=trial(z,swath)
   rev,_=trial(z[::-1],swath[:,::-1])
   assert max(abs(rev[::-1]-y))<1e-6 and abs(y[0]-z[0])+abs(y[-1]-z[-1])<1e-6
   v=dict(周期米=wave,侧线=lateral,权重=weight)
   for name,arr in [('参考',ref),('原采样',h[0]),('固定基线',base),('四十米',a),('原版',b),('横坡',z),('直接',direct(swath)[0]),('短坡',y)]:v[name]=np.maximum(np.diff(arr),0).sum()
   rows.append(v)
   if lateral=='一致':print(wave,*[round(x,2) for x in list(v.values())[2:]])
 with (H/'双侧解析试验.csv').open('x',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-02/wide_real.py

原文 SHA-256 cca89f4452656d1c670836ec4825770e06bc5ebaaebda4f030736a7da6ecdc11

~~~~~python
from guard_new import *
from wide import trial,sides
import single
def block(y):
 return np.add.reduceat(np.maximum(0,np.diff(y)[:,None]*[1,-1]),np.arange(0,len(y)-1,25),axis=0)
def run(src):
 assert src in ['JAXA','NASA']
 initialize(src)
 cfg=load(home/'横坡系数.json');out=[]
 hk=defaultdict(list)
 for v in read(W/'中国赛道验证'/'激光验证'/'有效段分块.csv'):
  if v['源']==src:hk[v['编号']].append(v)
 ix={v['编号']:v for v in read(root/'index.csv')}
 valid=[dict(id=k,file=ix[k]['文件'],sha256=ix[k]['sha256'],family='HK') for k,seq in hk.items() if np.mean([int(v['有效']) for v in seq])>=.9]
 for name,seq in [('六站',extras()),('后增',history()),('香港',valid)]:
  expected={v['编号']:v for v in read(B/('横坡后增'+('六站' if name=='六站' else '代表')+'逐线.csv')) if v['源']==src}
  for x in seq:
   k=x['id'];f=root/x['file'];assert f.resolve()==f and sha(f)==x['sha256']
   xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
   h,miss=field(p) if src=='JAXA' else field(p,nsample,(0,0))
   a,b,c=profile(h,km);base=baseline(h,km)
   w=cfg['地区']['中国'] if name=='香港' else cfg['全量'] if name=='六站' else cfg['家族'][x['family']]
   change,edge,risk=protection(p,h,w,a,b,c,base)
   z,_=blend(b,edge,change)
   sw=sides(p,h[0],single.sample if src=='JAXA' else nsample,(-3,6) if src=='JAXA' else (0,0))
   y,weight=trial(z,sw);rev,_=trial(z[::-1],sw[[0,2,1,4,3],::-1])
   assert np.max(abs(y-rev[::-1]))<1.e-6 and max(abs(z[[0,-1]]-y[[0,-1]]))<1.e-6
   row=dict(组=name,源=src,编号=k,家族=x['family'],权重=weight,缺侧线=int(not np.isfinite(sw).all()))
   if name=='香港':
    ok=np.array([v['有效']=='1' for v in hk[k]])
    ref=np.array([[float(v['激光升']),float(v['激光降'])] for v in hk[k] if v['有效']=='1'])
   for label,line in [('原版',b),('横坡',z),('短坡',y)]:
    if name=='香港':
     err=block(line)[ok]-ref
     row[label+'全程']=float(np.max(abs(err.sum(0)))) if ok.all() else ''
     row[label+'分段']=float(np.mean(abs(err).max(1)))
    else:
     u,d=[np.maximum(0,np.diff(line)*sign).sum() for sign in (1,-1)]
     row[label+'全程']=max(abs(u-x['up']),abs(d-x['down']))
     if label=='横坡':assert abs(float(expected[k]['横坡误差'])-row[label+'全程'])<1e-5
     row[label+'分段']=''
   out.append(row)
  for metric in (['分段','全程'] if name=='香港' else ['全程']):
   group=[v for v in out if v['组']==name and v['横坡'+metric]!='']
   def stat(label):
    return np.mean([np.mean([v[label+metric] for v in group if v['家族']==fam]) for fam in set(v['家族'] for v in group)])
   print(src,name,metric,len(group),*[round(stat(label),3) for label in ['原版','横坡','短坡']],sum(v['短坡'+metric]<v['横坡'+metric] for v in group),flush=True)
 table('真实双侧'+src+'.csv',out)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/方向诊断-01/direction.py

原文 SHA-256 fac1602ea860a739ea0b2eded994677c9f110d1e7ce904836cfa774f285b7020

~~~~~python
"""Known sample diagnostic. Run against a verified historical replay workspace."""
import sys
from pathlib import Path
folder=Path(sys.argv[1]).resolve()
work=folder/'高程研究/1.5.0研究-01'
sys.path.insert(0,str(work))
from curve15 import archive,evaluate,blocks,np,smooth,mean,group,quant,boot,read,B,hashlib,check
import csv,io
here=Path(__file__).resolve().parent
def local(h,y):
 x=h[0]
 z=np.vstack([x,h[5:9]])
 d=np.gradient(smooth(z,1.,axis=1),axis=1)
 den=smooth((d[:1]**2+d[1:]**2).mean(axis=0),10)
 num=smooth((2*d[:1]*d[1:]).mean(axis=0),10)
 coherence=np.clip(num/(den+1e-9),-1,1)
 slope=smooth(abs(np.gradient(smooth(y,10))),10)*50
 i=np.arange(len(x))
 edge=np.clip(np.minimum(i,i[::-1])/10,0.,1.)
 gain=edge/(1+(slope/35.)**6)*den/(den+.25)
 base=(smooth(y,4)-y)*gain
 return base,base*np.clip((.85-coherence)/.6,0.,1.)
def predict(h,y):
 out={'base':y};x=h[0]
 skip=len(y)<52 or np.all(np.diff(x)>=0) or np.all(np.diff(x)<=0)
 a,b=local(h,y)
 for k,g,v in [('ungated',.6,a),('weak',.3,b),('medium',.6,b),('strong',.9,b)]:
  t=y+g*v
  assert np.isfinite(t).all() and np.array_equal(t[[0,-1]],y[[0,-1]])
  out[k]=y if skip or abs(np.diff(t)).sum()>abs(np.diff(x)).sum() else t
 return out
def write(name,rows):
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,list(rows[0]));w.writeheader();w.writerows(rows)
 p=here/name;d=buf.getvalue().encode('utf-8-sig')
 if p.exists():assert p.read_bytes()==d
 else:
  with p.open('xb') as f:f.write(d)
def main():
 logs=[];stats=[];known={r['key']:r for r in read(B/'横向收缩逐条.csv') if r['split']=='full' and r['model']=='base'}
 assert len(known)==1131 and len({v['group'] for v in known.values()})==295
 for i,(row,h,y,z) in enumerate(archive()):
  if i%200==0:print(i,flush=True)
  km=float(row['km']);truth=blocks(z,50);pred=predict(h,y)
  rev=predict(h[:,::-1],y[::-1])
  for name,t in pred.items():
   assert np.allclose(t,rev[name][::-1],rtol=0,atol=1e-7)
   r=evaluate((row,t,h[0],None,truth,km),None)
   if name=='base':
    old=known.pop(row['key']);assert all(abs(float(old[m])-r[m])<1e-7 for m in ['meter','rate','block'])
   logs.append(dict(model=name,**r))
 assert not known
 for region in ['all']+sorted(set(r['source'] for r in logs)):
  for lev in ['低','常规','挑战']:
   a=[r for r in logs if (region=='all' or r['source']==region) and r['level']==lev]
   if not a:continue
   metric='rate' if lev=='低' else 'meter'
   ref=[r for r in a if r['model']=='base']
   for model in pred:
    v=[r for r in a if r['model']==model];main=mean(v,metric);block=mean(v,'block')
    lo,hi=boot(v,ref,metric)
    val=dict(region=region,level=lev,model=model,n=len(v),groups=len(group(v,metric)),metric=metric,average=main,change=100*(main/mean(ref,metric)-1),block=block,block_change=100*(block/mean(ref,'block')-1),lo=lo,hi=hi,p50=quant(v,'pct',50),p90=quant(v,'pct',90))
    stats.append(val)
    if region=='all' or (lev=='低' and model=='medium'):print(region,lev,model,round(main,3),round(val['change'],2),round(val['block_change'],2),flush=True)
 write('方向一致性逐条.csv',logs);write('方向一致性汇总.csv',stats)
if __name__=='__main__':main()
~~~~~

## 早期/方向诊断-01/neighbors.py

原文 SHA-256 b63330b9cb011a9220a3f0e18bbb069cbfdc7c7f4bd94dfc386e99f3a4c016d9

~~~~~python
from direction import *
import json
def features(h,y,km):
 d=np.gradient(smooth(np.vstack([h[0],h[5:9]]),1.,axis=1),axis=1)
 inner=2*(d[:1]*d[1:]).mean(axis=0)
 energy=(d[:1]**2+d[1:]**2).mean(axis=0)
 agree=smooth(inner,10)/(smooth(energy,10)+1e-9)
 a,b,c,e=h[5:9];x=h[0]
 lap=np.hypot(a+b-2*x,c+e-2*x)
 side=np.hypot(a-b,c-e)
 return [np.abs(np.diff(q)).sum()/(2*km) for q in [x,y,smooth(y,5),smooth(y,12)]]+[np.quantile(t,p) for t in (agree,abs(np.diff(x,2)),side,lap,lap/(2+side),abs(y-smooth(y,5))) for p in (.25,.5,.75)]
def main():
 raw=read(here/'方向一致性逐条.csv')
 lookup={(r['key'],r['model']):r for r in raw}
 X=[];keys=[];families=[];regions=[]
 for r,h,y,z in archive():
  X.append(features(h,y,float(r['km'])));keys.append(r['key']);families.append(r['group']);regions.append(r['source'])
 X=np.array(X);assert len(X)==1131 and np.isfinite(X).all()
 fam=np.array(families);areas=np.array(regions)
 def val(m):return np.array([[float(lookup[k,m][a]) for a in ('rate','block')] for k in keys])
 gains={m:val('base')-val(m) for m in ('medium','strong')}
 splits=[('full',f['fold'],set(f['held_groups'])) for f in json.loads((B/'扩样折内选择.json').read_bytes()) if f['target']=='full']
 splits.extend((a,-1,set(fam[areas==a])) for a in sorted(set(regions)))
 logs=[];stats=[]
 for name,fold,held in splits:
  train=np.flatnonzero(~np.isin(fam,list(held)))
  query=np.flatnonzero(np.isin(fam,list(held)))
  assert not set(fam[train])&set(fam[query])
  p,q,t=np.quantile(X[train],[.25,.5,.75],axis=0)
  a=(X-q)/np.maximum(t-p,1e-8)
  for i in query:
   order=train[np.argsort(np.sum((a[train]-a[i])**2,axis=1),kind='stable')]
   _,r=np.unique(fam[order],return_index=True)
   nbr=order[np.sort(r)[:12]]
   assert len(set(fam[nbr]))==12 and fam[i] not in fam[nbr]
   for model in ['base','medium','strong']:
    votes=0;better=False
    if model!='base':
     gain=gains[model][nbr];votes=int((gain[:,0]>0).sum());better=bool((gain.mean(0)>0).all())
    for threshold in ([0] if model=='base' else [8,10]):
     tag=model+str(threshold);use=better and votes>=threshold
     rec=lookup[keys[i],model if use else 'base']
     logs.append(dict(split=name,fold=fold,rule=tag,use=int(use),votes=votes,**rec))
 for name in sorted({r[0] for r in splits}):
  for lev in ['低','常规','挑战']:
   a=[r for r in logs if r['split']==name and r['level']==lev]
   if not a:continue
   ref=[r for r in a if r['rule']=='base0']
   assert len({r['key'] for r in ref})==len(ref)
   for rule in ['base0','medium8','medium10','strong8','strong10']:
    v=[r for r in a if r['rule']==rule]
    metric='rate' if lev=='低' else 'meter'
    main=mean(v,metric);block=mean(v,'block')
    lo,hi=boot(v,ref,metric)
    val=dict(region=name,level=lev,rule=rule,n=len(v),groups=len(group(v,metric)),changed=sum(r['use'] for r in v),metric=metric,average=main,change=100*(main/mean(ref,metric)-1),block=block,block_change=100*(block/mean(ref,'block')-1),lo=lo,hi=hi,p50=quant(v,'pct',50),p90=quant(v,'pct',90))
    stats.append(val)
    if name=='full' or (lev=='低' and rule=='strong8'):print(name,lev,rule,val['changed'],round(val['change'],2),round(val['block_change'],2),flush=True)
 assert len([r for r in logs if r['split']=='full'])==5655
 write('邻组逐条.csv',logs);write('邻组汇总.csv',stats)
if __name__=='__main__':main()
~~~~~

## 早期/样本分层-01/lists.py

原文 SHA-256 b0aa70a042e199a160b5eeee554f2fc1a82e54aefa815953f4b8bffac4de8f6b

~~~~~python
from study import *
from terrain_inputs import N,check
def tables():
 base,trial=[dict(zip(A,weights(A,q))) for q in [False,True]]
 def info(k):return dict(编号=k,地区=D[k]['地区'],赛事=D[k]['赛事'],家族=D[k]['家族'],公里=J[k]['公里'],起伏密度=density(k),横坡=J[k]['横坡'],短波=J[k]['短波'],地形格=cell(k))
 core=[dict(**info(k),参考来源=D[k]['参考来源'],平台=D[k]['平台'],对照权重=base[k],试验权重=trial[k]) for k in A]
 areas=[]
 for v in sorted(col(A,'地区')):
  ks=[k for k in A if D[k]['地区']==v]
  areas.append(dict(地区=v,路线=len(ks),家族=len(col(ks,'家族')),地形格数=len({cell(k) for k in ks}),对照权重=sum(base[k] for k in ks),试验权重=sum(trial[k] for k in ks)))
 grid=[]
 for d in bins:
  for s in slopes:
   g=d+' '+s;ks=[k for k in A if cell(k)==g]
   grid.append(dict(地形格=g,路线=len(ks),家族=len(col(ks,'家族')),法国本土外家族=len(col([k for k in ks if D[k]['地区']!='法国'],'家族')),地区='、'.join(sorted(col(ks,'地区'))),大陆适用性=sum(cell(k)==g and D[k]['地区']=='中国大陆' for k in B),补充回归=sum(cell(k)==g for k in X)))
 f=N/'稳定性JAXA.csv';check(f,'0d7cd0a603089ba23a5bc65ae0c463fbc182465da1edfa2cd6be11318a985810')
 st=read(f)
 f=N/'后续香港横坡逐线.csv';check(f,'c52144efae368cc950e597c5391e213d592cfb0c3abae3c90e1cd44a96542bd8')
 hk={q['编号']:q for q in read(f) if q['源']=='JAXA'}
 f=N.parent/'中国赛道验证'/'激光验证'/'有效段逐线.csv'
 check(f,'8df57c8e7b70253160d8b2a32ae4ae235f53bab55ec487c9e049ff913931f330')
 allhk={q['编号']:q for q in read(f) if q['源']=='JAXA' and q['参考跨度']=='80' and q['轮次']=='0'}
 assert set(allhk)=={k for k in A+B if D[k]['地区']=='中国香港'}
 assert set(hk)=={k for k,q in allhk.items() if q['可计局部']=='1'}
 assert {k for k in hk if hk[k]['完整']=='1'}==set(hk)&set(A)
 extra=[]
 for k in B:
  tests=[r for r in st if r['编号']==k and r['变体']!='原线']
  assert len(tests)==13
  q=info(k);q['可计全程']='否'
  q['香港参考有效块']=allhk[k]['有效块'] if k in allhk else ''
  q['香港总块']=allhk[k]['块数'] if k in allhk else ''
  q['可计香港局部']=allhk[k]['可计局部'] if k in allhk else ''
  for desc in ('横移','相位','轨迹点距','连续扰动'):
   q[desc+'最大波动米']=max(float(r['候选波动']) for r in tests if r['变体'].startswith(desc))
  q['同格参考家族']=next(a['家族'] for a in grid if a['地形格']==cell(k))
  extra.append(q)
 return {'核心训练清单':core,'地区分布':areas,'地形覆盖':grid,'适用性清单':extra}
if __name__=='__main__':
 for name,rows in tables().items():save(H/(name+'.csv'),rows)
~~~~~

## 早期/样本分层-01/pending.py

原文 SHA-256 0d4151557429e766eaf5c3df7444a6afba691425672fea8d527e59d30706a219

~~~~~python
"""Review-only queue, excluded from calibration and scoring."""
from study import *
from terrain_inputs import W,N,prepare,check
Z=W/'扩样-01'
def backlog():
 for f,h in [(Z/'存量分级.csv','83aac18fd8688c40cd7d349122fdec00830e7319167169eeee43f0105230a7d8'),(Z/'原版增补核验.csv','0d339e7e05ce367a815f9a20e780b79c5c02e164b8fd07ce37be5ca7602a7533'),(N/'几何分组.csv','4f05001fb0644cee1707b8360ea6b8bf6f7e87b8c74edb9bbc14c45accaa94f7'),(N/'全部具备参考.csv','b26b8543ce03baf83e028b11e07cb3db1b4b42c80532a2e8b2274a53c3a51a42')]:check(f,h)
 old={r['id']:r for r in read(Z/'存量分级.csv')}
 plus={r['id']:r for r in read(Z/'原版增补核验.csv')}
 full={r['编号'] for r in read(N/'全部具备参考.csv')}
 rest=[r for r in read(N/'几何分组.csv') if r['id'] not in full|set(B)]
 assert len(rest)==115 and len(full)==426
 single,field,base,profile=prepare('JAXA')
 items=[]
 for r in rest:
  k=r['id'];f=W.parent/r['file'];check(f,r['sha256'])
  v=old.get(k,plus.get(k));state=v['group'] if k in old else v['state']
  assert state in ('B','C','Q') and v['sha256']==r['sha256']
  xy,=single.segments(f);p=single.grid(xy,20);km=float(r['km'])
  h,miss=field(p)
  assert np.isfinite(h).all()
  _,b,_=profile(h,km)
  density=abs(np.diff(b)).sum()/2/km
  vec=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
  u=vec/np.maximum(np.linalg.norm(vec,axis=1),1.e-9)[:,None]
  x,y,e,m=h[5:9];slope=(abs((x-y)*u[:,1]-(e-m)*u[:,0])/90).mean()
  g=bins[np.searchsorted([5,15,30,50,80],density,side='right')]+' '+slopes[int(slope>=.2)]
  fam=col([a for a in A if cell(a)==g],'家族')
  items.append(dict(编号=k,地区=v.get('region','法国'),赛事=v['event'],家族=r['cohort'],状态=state,参考进展=v['state'] if k in old else '见原版增补核验',公里=km,起伏密度=density,横坡=slope,地形格=g,核心同格家族=len(fam),已有家族=int(r['cohort'] in col(A,'家族')),缺邻域=miss,文件=r['file'],sha256=r['sha256']))
 items.sort(key=lambda q:(q['状态']!='B',q['缺邻域']>0,q['核心同格家族'],q['已有家族'],q['地区']=='法国',q['家族'],q['编号']))
 seen=set()
 for r in items:
  f=r['家族']
  r['复核顺序']='暂缓' if r['状态']!='B' or r['缺邻域'] else ('同家族备选' if f in seen else len(seen)+1)
  if isinstance(r['复核顺序'],int):seen.add(f)
 return items
if __name__=='__main__':
 items=backlog()
 print(Counter(r['状态'] for r in items),Counter(r['地形格'] for r in items))
 save(H/'待补参考.csv',items)
~~~~~

## 早期/样本分层-01/score.py

原文 SHA-256 800eda17e902c4d844fec80eb981402761c3ece85a45a5817bf249343cb267f0

~~~~~python
"""Post-freeze evaluation. NASA is a separate replay."""
from study import *
from terrain_inputs import N,check
def adjust(q,w):
 a,b,c,d,t,m=features(q)
 p,r=np.clip((np.array([t,m])-w[2:4])/(np.array(w[4:6])-w[2:4]),0,1)
 raw=np.clip(w[0]*(b-d)+w[1]*(a-c),.5*(c-b),.5*(a-b))
 change=max(min(raw,0)+max(raw,0)*(1-max(p,r))-p*r*max(b-d,0),min(d-b,raw,0))
 return change
def group(rows):
 fs=sorted(set(q['家族'] for q in rows))
 return np.array([[np.mean([r[t+'误差'] for r in rows if r['家族']==f]) for t in ('原版','对照','试验')] for f in fs])
def summary(rows,area='全部'):
 g=group(rows);b,c,t=g.mean(0)
 sample=np.random.default_rng(20261224).choice(g[:,2]-g[:,1],(10000,len(g)),replace=True).mean(1)
 lo,hi=np.quantile(sample,[.025,.975]) if len(g)>=3 else ('','')
 return dict(源=rows[0]['源'],模式=rows[0]['模式'],地区=area,路线=len(rows),家族=len(g),原版=b,对照=c,试验=t,改善百分比=(1-t/c)*100,差值下界=lo,差值上界=hi,对照P90=np.quantile([r['对照误差'] for r in rows],.9),试验P90=np.quantile([r['试验误差'] for r in rows],.9),改善家族=sum(g[:,2]<g[:,1]))
def replay():
 model=load(H/'模型封存.json')
 check(H/'样本快照.csv',model['样本']);check(H/'JAXA输入.csv',model['特征'])
 prev={r['编号']:r for r in read(N/'后增快照291.csv')}
 extra={(r['编号'],r['源']):r for r in read(N/'横坡后增六站逐线.csv')}
 totals=[];details=[];areas=[]
 for src in ('JAXA','NASA'):
  data=indexed(src+'输入')
  assert set(data)==set(A+X+(B if src=='JAXA' else []))
  for fold in model['折']:
   rows=[]
   for k in fold['验证编号']:
    q=data[k]
    assert int(q['邻域缺失'])==0
    row=dict(源=src,模式=fold['模式'],留出=fold['留出'],编号=k,地区=D[k]['地区'],家族=D[k]['家族'],地形格=cell(k))
    for s in '升降':
     row['地形'+s]=float(D[k]['地形'+s])
     historical=float(prev[k][src+s] if k in prev else extra[k,src]['原'+s])
     assert abs(float(q['主'+s])-historical)<.01,(src,k,historical,q['主'+s])
    for t in ('原版','对照','试验'):
     delta=0 if t=='原版' else adjust(q,fold[t])
     for s in '升降':
      row[t+s]=float(q['主'+s])+delta
      assert row[t+s]>=0
     assert abs(row[t+'升']-row[t+'降']-row['原版升']+row['原版降'])<1e-7
     row[t+'误差']=max(abs(row[t+s]-row['地形'+s]) for s in '升降')
    rows.append(row)
   details.extend(rows)
   if fold['模式']=='留地区':areas.append(summary(rows,fold['留出']))
  for mode in ('留家族','留地区','补充六站'):
   rows=[r for r in details if r['源']==src and r['模式']==mode]
   assert Counter(r['编号'] for r in rows)==Counter(X if mode=='补充六站' else A)
   totals.append(summary(rows))
 return totals,details,areas
def gate(totals):
 f,r,e=[q for q in totals if q['源']=='JAXA']
 return {'留家族改善至少5%':f['改善百分比']>=5,'区间上界小于零':f['差值上界']<0,'路线P90不升':f['试验P90']<=f['对照P90'],'留地区不升':r['试验']<=r['对照'],'补充六站不升':e['试验']<=e['对照']}
if __name__=='__main__':
 results=replay()
 for name,data in zip(('结果汇总','逐线重放','逐地区'),results):
  save(H/(name+'.csv'),data)
 print(gate(results[0]))
~~~~~

## 早期/样本分层-01/study.py

原文 SHA-256 7dc8f162fc0d5dc11195f7c568a62299077818fb77079af34d2a6ac890a85bcc

~~~~~python
"""Training stage. No NASA inputs or results are loaded."""
from terrain_inputs import H,sha,read,save,load,np,sys,json
from collections import Counter
from scipy.optimize import minimize
def indexed(name):return {r['编号']:r for r in read(H/(name+'.csv'))}
D=indexed('样本快照')
J=indexed('JAXA输入')
A=[k for k,r in D.items() if r['用途']=='核心开发']
B=[k for k,r in D.items() if r['用途']=='适用性']
X=[k for k,r in D.items() if r['用途']=='补充回归']
def col(keys,c):return {D[k][c] for k in keys}
assert len(A)==291 and len(B)==35 and len(X)==12 and set(D)==set(J)
assert not col(A,'赛事')&col(X,'赛事')
assert len(col(A,'家族'))==51 and len(col(A,'地区'))==7
for field,value in [('赛事','家族'),('家族','地区')]:
 assert all(len(col([k for k in A if D[k][field]==v],value))==1 for v in col(A,field))
bins=['0–5','5–15','15–30','30–50','50–80','80+']
slopes=['普通横坡','陡横坡']
def density(k):return (float(J[k]['主升'])+float(J[k]['主降']))/2/float(J[k]['公里'])
def cell(k):return bins[np.searchsorted([5,15,30,50,80],density(k),side='right')]+' '+slopes[int(float(J[k]['横坡'])>=.2)]
def features(q):
 a,b,c,d=[(float(q[x+'升'])+float(q[x+'降']))/2 for x in ('短','主','长','固定')]
 return a,b,c,d,float(q['轮廓']),float(q['短波'])
def weights(keys,trial):
 nf=Counter(D[k]['家族'] for k in keys)
 if trial:
  nc=Counter((D[k]['家族'],cell(k)) for k in keys)
  fc=Counter(f for f,c in nc)
  rf=set((D[k]['地区'],D[k]['家族']) for k in keys)
  nr=Counter(r for r,f in rf)
  w=np.array([1/np.sqrt(nr[D[k]['地区']])/fc[f]/nc[f,cell(k)] for k in keys for f in [D[k]['家族']]])
 else:w=np.array([1/nf[D[k]['家族']] for k in keys])
 w/=w.sum()
 assert np.isclose(w.sum(),1) and min(w)>0
 return w
def train(keys,trial):
 w=weights(keys,trial)
 a,b,c,d,t,m=np.array([features(J[k]) for k in keys]).T
 x=np.column_stack([b-d,a-c])
 y=np.array([(float(D[k]['地形升'])+float(D[k]['地形降']))/2 for k in keys])-b
 def obj(v):
  e=x@v-y;s=np.hypot(e,10)
  return w@(s-10)+5*v@v,x.T@(w*e/s)+10*v
 fit=minimize(obj,np.zeros(2),jac=True,method='BFGS')
 assert np.linalg.norm(obj(fit.x)[1])<2e-5
 def qt(z):
  if not trial:return np.quantile(z,[.9,.99])
  o=np.argsort(z,kind='stable')
  return np.interp([.9,.99],np.cumsum(w[o])-.5*w[o],z[o])
 lo,hi=np.array([qt(t),qt(m)]).T
 assert np.all(hi>lo)
 return [*fit.x,*lo,*hi]
def folds():
 for fld in ('家族','地区'):
  for v in sorted(col(A,fld)):
   train_ids=[k for k in A if D[k][fld]!=v]
   test_ids=[k for k in A if D[k][fld]==v]
   yield '留'+fld,v,train_ids,test_ids
 yield '补充六站','全开发',A,X
def freeze():
 data=[]
 for mode,v,tr,te in folds():
  for fld in ('家族','赛事','sha256'):assert not col(tr,fld)&col(te,fld)
  assert not set(tr)&set(te) and set(tr)<=set(A)
  data.append(dict(模式=mode,留出=v,训练数=len(tr),训练家族=sorted(col(tr,'家族')),验证编号=te,对照=train(tr,False),试验=train(tr,True)))
 return dict(版本='1.0.0',样本=sha(H/'样本快照.csv'),特征=sha(H/'JAXA输入.csv'),设计=sha(H/'分层设计.md'),训练脚本=sha(H/'study.py'),采样脚本=sha(H/'terrain_inputs.py'),折=data)
if __name__=='__main__':
 result=freeze()
 with (H/'模型封存.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=1,allow_nan=False)
 print(len(result['折']),result['折'][-1]['对照'],result['折'][-1]['试验'])
~~~~~

## 早期/样本分层-01/terrain_inputs.py

原文 SHA-256 30c25ccee9bd777c9bea4515a6d445968c4c10b837ec417ec04315fd4b61a1ae

~~~~~python
"""Offline feature builder, 1.0.0. Uses only geometry and one DEM per process."""
import sys,os,csv,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
N=W/'扩样-02'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(f,s):
 if f.resolve()!=f or sha(f)!=s:raise RuntimeError(f)
def read(f):
 with f.open(encoding='utf-8-sig') as t:return list(csv.DictReader(t))
def save(f,rows):
 if f.resolve()!=f or not rows or f.parent!=H:raise ValueError(f)
 with f.open('x',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,list(rows[0]));w.writeheader();w.writerows(rows)
def load(f):return json.loads(f.read_bytes())
def sources():
 snap=N/'后增快照291.csv'
 check(snap,'3628b76e97052840f6f2f4e04c82549fa86703cd5345fbdeb2040558c44cc67b')
 check(N/'近重复配对.csv','734b101ee9dc323924ba1b3bd3134eafff64cd0431370c74efb7a8d98648030d')
 check(N/'横坡后增六站逐线.csv','525e1afe8de7a27882cfd90461cf4e91c16891c402517b9f4b98b7f8ff17c240')
 a=read(snap)
 core={q['编号'] for q in a}
 assert len(core)==len(a)==291
 assert not any({r['one'],r['two']}<=core for r in read(N/'近重复配对.csv'))
 data=[]
 def push(k,role,fam,area,event,platform,f,h,ref,up='',down=''):
  raw=W.parent/f
  assert raw.resolve()==raw and raw.parent==W.parent/'官方原版'
  check(raw,h)
  info=dict(编号=k,用途=role,家族=fam,地区=area,赛事=event,平台=platform,文件=f,sha256=h,参考来源=ref,地形升=up,地形降=down)
  data.append(info)
 for r in a:
  assert r['代表资格']=='是' and (W/r['证据相对高程研究']).is_file()
  region='中国香港' if r['地区']=='中国' else r['地区']
  if region=='中国香港':assert r['地形来源']=='CEDD DTM 2020'
  push(r['编号'],'核心开发',r['家族'],region,r['赛事'],r['平台'],r['文件相对tracks'],r['sha256'],r['地形来源'],r['地形升'],r['地形降'])
 chinese=read(W/'中国赛道验证'/'中国41条逐线.csv')
 index={r['编号']:r for r in read(W.parent/'index.csv') if r['范围']=='主表' and r['地区']=='中国'}
 assert len(index)==41 and set(index)=={r['编号'] for r in chinese} and len(core&index.keys())==6
 for k,r in index.items():
  if k in core:continue
  ev=r['赛事'];region='中国香港' if '香港' in ev else '中国台湾' if '台湾' in ev else '中国大陆'
  push(k,'适用性','B-'+ev,region,ev,'',r['文件'],r['sha256'],'无完整独立参考')
 extras={r['编号']:r for r in read(N/'横坡后增六站逐线.csv') if r['源']=='JAXA'}
 for tag in ('秩父','法日','卡比洛努姆','阿科莱','马蒂格'):
  for r in load(N/(tag+'原件.json')):
   k=r['id'];q=extras[k];japan=q['家族'] in ('ftr','fuji')
   push(k,'补充回归','X-'+q['家族'],'日本' if japan else '法国',r.get('event',tag),'官网',r['file'],r['sha256'],'GSI Japan' if japan else 'IGN RGE ALTI',q['地形升'],q['地形降'])
 assert len(data)==len({r['编号'] for r in data})==len({r['sha256'] for r in data})==338
 return data
def prepare(src):
 sys.path.insert(0,str(N))
 if src=='JAXA':
  check(N/'guard_profile.py','8f5f1856fe1ac80df5f12532c3c90a5a2ef9ba191e79bba2619072c60cebe6d4')
  import guard_profile as gp
  gp.prepare()
  assert 'comparator' not in sys.modules
  return gp.single,gp.m.field,gp.m.baseline,gp.m.profile
 if src=='NASA':
  seal=load(H/'模型封存.json')
  check(H/'JAXA输入.csv',seal['特征'])
  from relief_cv import initialize,nsample,single
  from extra_prediction import field,baseline,profile
  initialize('NASA')
  return single,lambda p:field(p,nsample,(0,0)),baseline,profile
 raise ValueError(src)
def compute(src):
 raw=sources()
 if src=='JAXA':
  save(H/'样本快照.csv',raw)
 else:
  assert read(H/'样本快照.csv')==raw
 single,field,baseline,profile=prepare(src)
 rows=[]
 for i,r in enumerate(raw):
  if src=='NASA' and r['用途']=='适用性':continue
  xy,=single.segments(W.parent/r['文件']);km=single.dist(xy)[-1]/1000
  p=single.grid(xy,20);h,miss=field(p)
  assert km>0 and np.isfinite(h).all()
  a,b,c=profile(h,km);d=baseline(h,km)
  v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
  u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
  x,y,e,m=h[5:9];z=h[0];cross=abs((x-y)*u[:,1]-(e-m)*u[:,0])/90
  item=dict(编号=r['编号'],公里=km,邻域缺失=miss,横坡=cross.mean(),轮廓=np.mean(cross/(1+np.square(np.gradient(z)/1.5))),短波=np.mean(abs(z-gaussian_filter1d(z,1.25,mode='reflect')))/20)
  for name,q in [('短',a),('主',b),('长',c),('固定',d)]:
   for col,sign in [('升',1),('降',-1)]:item[name+col]=float(np.maximum(sign*np.diff(q),0).sum())
  rows.append(item)
  if i%50==0:print(src,i+1,flush=True)
 save(H/(src+'输入.csv'),rows)
 print(src,len(rows),sum(int(q['邻域缺失'])>0 for q in rows),flush=True)
if __name__=='__main__':compute(sys.argv[1])
~~~~~

## 早期/样本分层-01/verify.py

原文 SHA-256 1bf6caba6b27fb80f1fc7dec4278dbfb32bf8f627c4393509edfe96cf4893819

~~~~~python
"""Read-only integrity, grouping, fit and prediction checks. Run with python -B."""
from terrain_inputs import sources,prepare,W,N,check
from score import *
from lists import tables
from scipy.spatial import cKDTree
def compare(rows,f):
 saved=read(H/(f+'.csv'))
 assert len(saved)==len(rows)
 for a,b in zip(rows,saved):
  assert a.keys()==b.keys()
  for k,v in a.items():
   if isinstance(v,(int,float,np.number)):assert np.isclose(float(b[k]),v,atol=1e-7,rtol=1e-9),(f,k,v,b[k])
   else:assert b[k]==v,(f,k,v,b[k])
def audit():
 assert sys.flags.optimize==0
 if (H/'校验.json').exists():
  for f,h in load(H/'校验.json').items():check(H/f,h)
 assert sources()==list(D.values())
 model=load(H/'模型封存.json')
 repeated=freeze()
 for a,b in zip(repeated['折'],model['折'],strict=True):
  for t in ['对照','试验']:
   assert np.allclose(a[t],b[t],atol=1e-8,rtol=1.e-9)
   a[t]=b[t]
 assert repeated==model
 for f,rows in tables().items():compare(rows,f)
 totals,detail,areas=replay()
 for name,rows in zip(('结果汇总','逐线重放','逐地区'),[totals,detail,areas]):compare(rows,name)
 assert not all(gate(totals).values())
 for r in read(H/'待补参考.csv'):check(W.parent/r['文件'],r['sha256'])
 print('原件摘要、训练参数、清单与逐线重放一致',flush=True)
 single,field,base,profile=prepare('JAXA')
 from guard_profile import protection
 trees=[];links=[]
 for k in A+X:
  xy,=single.segments(W.parent/D[k]['文件'])
  x,y=np.radians(single.grid(xy,50).T)
  t=cKDTree(6371000*np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1))
  for m,u in trees:
   if (t.maxes+51<u.mins).any() or (u.maxes+51<t.mins).any():continue
   ab=t.query(u.data,distance_upper_bound=51)[0]<=50
   if not ab.any():continue
   ba=u.query(t.data,distance_upper_bound=51)[0]<=50
   assert min(ab.mean(),ba.mean())<.90,(k,m,'近重复')
   if D[k]['家族']==D[m]['家族']:continue
   run=lambda b:int(np.diff(np.where(np.r_[True,~b,True])[0]).max()-1)
   length=min(run(ab),run(ba))*.05
   ov=ab.mean() if len(ab)<=len(ba) else ba.mean()
   if ov>=.70 or (ov>=.40 and length>=10):links.append((k,m))
  trees.append((k,t))
 assert not links,links
 print('303 条重新核对几何，跨家族重合检查通过',flush=True)
 for fold in model['折']:
  k=fold['验证编号'][0];xy,=single.segments(W.parent/D[k]['文件'])
  p=single.grid(xy,20);h,miss=field(p);km=single.dist(xy)[-1]/1000
  for method in ['对照','试验']:
   coef=fold[method]
   d=protection(p,h,coef,*profile(h,km),base(h,km))[0]
   assert abs(d-adjust(J[k],coef))<1.e-6
 print('59 折共 118 次与已有横坡修正实现逐项一致',flush=True)
 if '--backlog' in sys.argv:
  from pending import backlog
  compare(backlog(),'待补参考')
  print('115 条待核队列重算一致')
if __name__=='__main__':audit()
~~~~~

## 早期/欧美验证/priority_test.py

原文 SHA-256 0b147bac100800191bb915b415d51e1943bc75ceef547efed85cb2b1549dd68e

~~~~~python
"""External check of the already frozen Chinese route review order."""
from west_score import *
sys.path.insert(0,str(WORK6/'中国赛道验证'))
from rank_cn import priority,rank,model4,errors
from comparator import nsample
import itertools
def run_priority(folder):
 cfg=WORK6/'中国赛道验证'/'priority.json'
 assert sha(cfg)=='25c4ef2122ed680ec2ac7fc7063ad8e65a6d696852862c08b7130f434b575ddb'
 params=load(cfg)
 closures={r['key']:r for r in read(folder/'selection6.csv')}
 fr=np.load(folder/'points6.npz')
 it=itertools.chain(history(folder),france(folder))
 details=[];ratios=[];pairs=[];out=[]
 for area,k,z,v,km in it:
  if area in ['full','new']:
   p=fr[k]
   if area=='new':
    i=int(closures[k]['start']);p=p[i:i+int(closures[k]['count'])]
  else:p=v[f'{area}_{k}_p']
  assert len(p)==len(z)
  for src in ['JAXA','NASA']:
   y=v[f'{area}_{src}_{k}_4'];e=errors(z,y);valid=np.isfinite(e)
   if sum(valid)<5 or valid.mean()<.9:continue
   err=e[valid];n=len(err);budget=(n+4)//5
   xy=p[::2]
   h=(model4.field(xy) if src=='JAXA' else model4.field(xy,nsample,(0,0)))[0]
   np.testing.assert_allclose(model4.profile(h,km)[1],y,rtol=0,atol=1.e-5)
   score=priority(h,y,params);relief=parts(y).sum(1)
   for method,rule in [('起伏',relief),('预测',score)]:
    r=rank(rule[valid]);top=r<=budget
    details.append(dict(area=area,key=k,src=src,method=method,n=n,budget=budget,peak=int(r[err.argmax()]<=budget),peak_rank=r[err.argmax()],mass=err[top].sum()/max(1e-10,err.sum()),big=int(sum(err>=15)),hit=int(sum(err[top]>=15)),maximum=err.max()))
   if src=='JAXA':
    for i,j in enumerate(np.flatnonzero(valid)):
     pairs.append(dict(area=area,key=k,start_km=km*25*j/(len(y)-1),end_km=km*min(25*j+25,len(y)-1)/(len(y)-1),relief_rank=rank(relief[valid])[i],model_rank=rank(score[valid])[i],actual_rank=rank(err)[i],error=err[i],budget=budget))
 for area in ['US','ES','CH','full','new']:
  for src in ['JAXA','NASA']:
   for method in ['起伏','预测']:
    g=[r for r in details if r['area']==area and r['src']==src and r['method']==method]
    def tot(name):return sum(a[name] for a in g)
    rates=np.array([a['mass'] for a in g])
    if method=='起伏':old=rates
    idx=np.random.default_rng(623).integers(len(g),size=(10000,len(g)))
    lo,hi=np.percentile((rates-old)[idx].mean(1),[2.5,97.5])
    out.append(dict(area=area,source=src,method=method,routes=len(g),blocks=tot('n'),selected=tot('budget'),peak=tot('peak'),covered=rates.mean(),delta=(rates-old).mean(),low=lo,high=hi,big=tot('big'),hit=tot('hit')))
    if src=='JAXA':print(area,src,method,len(g),tot('peak'),round(rates.mean(),4),round(lo,4),round(hi,4),tot('hit'),tot('big'))
 for name,values in [('复核顺序汇总.csv',out),('复核顺序路线.csv',details),('复核顺序路段.csv',pairs)]:save(WEST/name,values)
if __name__=='__main__':run_priority(WEST)
~~~~~

## 早期/欧美验证/swiss6.py

原文 SHA-256 cab095c15e32bb031d8ee6406da86bf9e335df8963f5003462e7f10d7d350bca

~~~~~python
from west_freeze import *
from PIL import Image
def lv(p):
 l,b=p.T;l=(l*3600-26782.5)/10000;b=(b*3600-169028.66)/10000
 return np.array([2600072.37+211455.93*l-10938.51*l*b-.36*l*b*b-44.54*l**3,1200147.07+308807.95*b+3745.25*l*l+76.63*b*b-194.56*l*l*b+119.79*b**3]).T
def sample_cells(p):
 a,b=(lv(p)/2-.5).T
 for x in [0,1]:
  for y in [0,1]:
   i=np.floor(a).astype(int)+x;j=np.floor(b).astype(int)+y
   yield i,j,(1-abs(i-a))*(1-abs(j-b))
def inventory():
 known={};available={}
 for folder,name,sub in [(stage(1),'swiss.csv','swiss'),(stage(2),'swiss_extra.csv','alti2'),(stage(8),'alps.csv','alps')]:
  for row in read(folder/name):
   key=tuple(map(int,row['name'].split('_')[2].split('-')))
   known[key]=folder/sub/row['name'],row
  for log in (folder/sub).glob('catalog*.json'):
   for file,url in sorted(load(log)):
    key=tuple(map(int,file.split('_')[2].split('-')))
    if key not in available or file>available[key][0]:available[key]=file,url
 return known,available
def swiss_points():
 co=np.load(W/'清单'/'coords.npz')
 for r in rows:
  if r['region']!='瑞士':continue
  k=r['index'];xy=co[k];d=dist(xy)
  p=np.array([np.interp(np.linspace(0,d[-1],round(d[-1]/20)*2+1),d,y) for y in xy.T]).T
  yield r,p,d[-1]/1000
def needed(p):return set((int(x),int(y)) for i,j,_ in sample_cells(p) for x,y in zip(i//500,j//500))
def inspect():
 known,available=inventory()
 more=set()
 for r,p,km in swiss_points():
  names=needed(p);missing=names-known.keys()
  print(r['index'],len(names),len(missing),len(missing-available.keys()))
  more.update(missing)
 print(len(known),len(more),len(more-available.keys()))
if __name__=='__main__':inspect()
~~~~~

## 早期/欧美验证/swiss_calc.py

原文 SHA-256 84ab13a3a911be2f0977b8a0baca617710e305d4f8150631b2730c006e4ae5c3

~~~~~python
from swiss6 import *
def generate():
 available,_=inventory();a={};db={};details=[]
 used={r['key'] for r in read(J/'full_routes.csv') if r['role']=='训练参考'}
 cfg=load(WORK6/'JAXA单源-05'/'frozen5.json')['params']
 prior={(r['key'],r['source']):r for r in read(D4/'replay.csv')}
 for r,p,km in swiss_points():
  k=r['index']
  for key in needed(p):
   if key in a:continue
   f,q=available[key];assert sha(f)==q['sha256']
   with Image.open(f) as im:
    assert im.mode=='F' and im.size==(500,500) and im.tag_v2[33550][:2]==(2.,2.)
    assert 2056 in im.tag_v2[34735] and im.tag_v2[33922][3:5]==(1000*key[0],1000*(key[1]+1))
    a[key]=np.array(im)
  z=np.zeros(len(p))
  for i,j,w in sample_cells(p):
   z+=w*np.array([a[x//500,y//500][499-y%500,x%500] for x,y in zip(i,j)],float)
  z[(z<0)|(z>4900)]=np.nan
  db[f'CH_{k}_ref']=z
  db[f'CH_{k}_p']=p
  details.append(dict(key=k,id=r['id'],family=r['family'],km=km,previous_training=int(r['id'] in used),missing=sum(~np.isfinite(z))))
  for src in ['JAXA','NASA']:
   h=(model4.field(p[::2]) if src=='JAXA' else model4.field(p[::2],nsample,(0,0)))[0]
   b=prepare(h,km)
   np.testing.assert_allclose(pair(b[0],tv(b[0])),[float(prior[k,src]['80'+name]) for name in ('up','down')],rtol=0,atol=1e-5)
   for m,y in [(0,baseline(h,km)),(4,b[0]),(5,adjust(h,b,cfg))]:db[f'CH_{src}_{k}_{m}']=y
   db[f'CH_{src}_{k}_s']=h[13:38].std(0)
 save(WEST/'swiss_cases.csv',details)
 np.savez_compressed(WEST/'swiss_cache.npz',**db)
 print('used tiles',len(a),'training',sum(r['previous_training'] for r in details),'missing',sum(r['missing'] for r in details),sha(WEST/'swiss_cache.npz'))
if __name__=='__main__':generate()
~~~~~

## 早期/欧美验证/verify_west.py

原文 SHA-256 792aeb3a4b38effd680f6aa9a4fee327e1578104758b37501c8bfbd086f3735f

~~~~~python
"""Read-only replay of the research tables and geographic isolation."""
from west_score import *
from west_bias import attribution
from scipy.spatial import cKDTree
from west import past_tree
def run_checks():
 os.chdir(WEST)
 for name,d in load('manifest6.json').items():assert sha(name)==d,name
 def compare(name,values):
  old=read(name);assert len(old)==len(values),name
  for r,a in zip(old,values):
   assert r.keys()==a.keys()
   for key,v in a.items():
    if str(v)!=r[key]:np.testing.assert_allclose(float(r[key]),float(v),atol=.00001,rtol=0,equal_nan=True)
  print('validated',name,len(old))
 run(WEST,compare)
 attribution(WEST,emit=compare)
 past=past_tree();families=set();ev=set();p=np.load('points6.npz');pool=[];mind=1.e10
 for row in read('selection6.csv'):
  assert row['family'] not in families and row['event'] not in ev
  families.add(row['family']);ev.add(row['event'])
  i,n=int(row['start']),int(row['count']);assert n>=201
  q=xyz(p[row['key']][i:i+n])
  for t in [past]+pool:mind=min(mind,float(t.query(q)[0].min()))
  pool.append(cKDTree(q))
 assert mind>=150 and len(pool)==24
 print('PASS',len(pool),mind)
if __name__=='__main__':run_checks()
~~~~~

## 早期/欧美验证/west.py

原文 SHA-256 f8057f8aa9ec613ed38c00502fa44b745e1ede4562aa50a62dfef096876a4ef8

~~~~~python
from pathlib import Path
import sys,os
WEST=Path(__file__).resolve().parent
WORK6=(WEST.parent if WEST.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')
D4=WORK6/'JAXA单源-04'
sys.path.insert(0,str(D4))
from sample4 import *
D4=WORK6/'JAXA单源-04'
def past_tree():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for f in [P2/'new_sections.npz',P2/'reserved.npz',P3/'new.npz',P3/'confirm.npz',C/'holdout.npz',J/'holdout.npz',B/'holdout.npz',B/'spain.npz',B/'development.npz',D4/'holdout.npz',D4/'complete.npz',P3/'america.npz']:
  db=np.load(f);past.extend(db[k] for k in db.files if f.name!='development.npz' or k.endswith('_p'))
 past.extend(co[k] for k in ('168','169'))
 return cKDTree(xyz(np.vstack(past)))
def choices():
 tree=past_tree();co=np.load(W/'清单'/'coords.npz')
 known={r['key'] for r in read(J/'full_routes.csv')}
 known.update(r['id'] for r in read(D4/'complete.csv'))
 candidates=[]
 for r in rows:
  if r['region']!='法国' or r['id'] in known:continue
  k=r['index'];xy=co[k];d=dist(xy);km=d[-1]/1000
  if not 7<=km<=110 or not (-5<xy[:,0].min() and xy[:,0].max()<9.7 and 42<xy[:,1].min() and xy[:,1].max()<51.2):continue
  p=np.column_stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,y) for y in xy.T])
  ds=tree.query(xyz(p),distance_upper_bound=150)[0]
  m=ds>=150
  candidates.append((dict(key=k,id=r['id'],event=r['event'],family=r['family'],km=km,fresh=m.mean(),longest=max([b-a for a,b in np.flatnonzero(np.diff(np.r_[False,m,False])).reshape(-1,2)]+[0])),p,m))
 return candidates
if __name__=='__main__':
 cases=choices()
 for t in [0,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.99]:
  eligible=[r for r,p,m in cases if r['fresh']>=t]
  print(t,len(eligible),len(set(r['event'] for r in eligible)),len(set(r['family'] for r in eligible)),sum(r['km'] for r in eligible))
 print('at least 2km',len(set(r['event'] for r,p,m in cases if r['longest']>=201)))
~~~~~

## 早期/欧美验证/west_bias.py

原文 SHA-256 5cb63022f9af53b827bd36436fe018247d633cc8b73f089f2c2d71767e43f166

~~~~~python
"""Attribution only, without modification of the model or of the input routes."""
from west import *
from scipy.stats import spearmanr
from itertools import groupby
def attribution(folder,tag='',emit=save):
 rows0=read(folder/(tag+'measures6.csv'))
 q=[r for r in rows0 if r['span']=='80' and not int(r['missing']) and r['model']=='4' and r['source']=='JAXA']
 v=defaultdict(list)
 for r in read(folder/(tag+'blocks6.csv')):
  if r['source']=='JAXA':v[r['area'],r['id']].append(r)
 out=[];agg=[];controls=[];byfam=[]
 for r in q:
  area=r['area'];rid=r['id']
  q0=v[area,rid];signed=np.array([float(a['relief_error']) for a in q0])
  direction=np.sign(signed.sum())
  top=np.argsort(-(signed*direction))
  gross=sum(abs(signed));up=float(r['up'])-float(r['ref_up']);dn=float(r['down'])-float(r['ref_down'])
  err=float(r['worst']);net=float(r['net_abs'])/2
  assert abs(signed.sum()-(up+dn)/2)<1.e-6 and abs(err-abs(signed.sum())-net)<1.e-6
  share=np.maximum(signed*direction,0)
  concentration=share[top[:3]].sum()/max(1.e-8,share.sum())
  out.append(dict(分组=area,编号=rid,赛事家族=r['family'],公里=float(r['km']),全程或段误差=err,升差=up,降差=dn,起伏偏差=signed.sum(),端点贡献=net,正偏差累加=np.maximum(signed,0).sum(),负偏差累加=np.minimum(signed,0).sum(),抵消占比=1-abs(signed.sum())/max(gross,1.e-9),同向前三占比=concentration,首要贡献段起点=q0[top[0]]['start'],首要贡献段终点=q0[top[0]]['end'],首要贡献段偏差=signed[top[0]],起伏偏多块=int(sum(signed>0)),起伏偏少块=int(sum(signed<0)),单位偏差=float(r['bias_per_km']),邻域离散度=float(r['rough']),参考起伏密度=(float(r['ref_up'])+float(r['ref_down']))/float(r['km'])))
 for area in ['US','ES','full','new','CH']:
  group=[r for r in out if r['分组']==area]
  if not group:continue
  def col(k):return np.array([r[k] for r in group])
  def ratio(a,b):return col(a).sum()/col(b).sum()
  families=sorted(set(col('赛事家族')))
  family_bias=[]
  for fam in families:
   sub=[r for r in group if r['赛事家族']==fam]
   b=np.mean([r['单位偏差'] for r in sub]);family_bias.append(b)
   byfam.append(dict(分组=area,家族=fam,代表线路=sub[0]['编号'],条数=len(sub),平均每公里偏差=b,全程误差=np.mean([r['全程或段误差'] for r in sub])))
  agg.append(dict(分组=area,数量=len(group),赛事家族=len(families),端点误差份额=ratio('端点贡献','全程或段误差'),起伏误差份额=1-ratio('端点贡献','全程或段误差'),平均抵消比例=col('抵消占比').mean(),同向前三贡献中位=np.median(col('同向前三占比')),每公里偏差均值=col('单位偏差').mean(),家族等权每公里偏差=np.mean(family_bias),正偏路线数=sum(col('单位偏差')>0)))
  for predictor in ['公里','邻域离散度','参考起伏密度']:
   rho=spearmanr(col(predictor),col('单位偏差')).statistic
   leave=[]
   for f in families:
    use=col('赛事家族')!=f
    if use.sum()>=3:leave.append(spearmanr(col(predictor)[use],col('单位偏差')[use]).statistic)
   controls.append(dict(分组=area,变量=predictor,等级相关=rho,去一赛事最小=min(leave) if leave else '',去一赛事最大=max(leave) if leave else ''))
 for name,tab in [('误差拆解.csv',out),('分组归因.csv',agg),('家族归因.csv',byfam),('偏差相关.csv',controls)]:emit(folder/(tag+name),tab)
 for r in agg:print(*[round(x,4) if isinstance(x,float) else x for x in r.values()])
if __name__=='__main__':attribution(WEST)
~~~~~

## 早期/欧美验证/west_fetch.py

原文 SHA-256 15fbca408ba8c47b4081f6e0482c43e593f120a2e979afc4247f907fa929e01a

~~~~~python
from west import *
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
import requests,time,threading
local=threading.local()
URL='https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json'
def validate(p,data):
 items=data['elevations']
 if len(items)!=len(p):raise ValueError('wrong count')
 if np.max(abs(np.array([[a['lon'],a['lat']] for a in items])-p))>1e-6:raise ValueError('different point')
 return np.array([a['z'] if a.get('measures') and a['measures'][0].get('source_name')=='RGE Alti IGN' and -500<a['z']<7000 else np.nan for a in items])
def task(k,i,p):
 f=P('ign6')/f'{k}_{i}.json'
 if not k.isdigit() or f.resolve()!=WEST/f or f.is_symlink():raise ValueError('invalid path')
 if not f.exists():
  if not hasattr(local,'session'):local.session=requests.Session()
  join=lambda a:'|'.join('%.7f'%n for n in a)
  payload=dict(lon=join(p[:,0]),lat=join(p[:,1]),resource='ign_rge_alti_wld',measures='true',zonly='false')
  for trial in range(4):
   try:
    time.sleep(.7)
    r=local.session.get(URL,params=payload,timeout=(12,55),allow_redirects=False)
    if r.status_code==429:time.sleep(40)
    r.raise_for_status();assert r.status_code==200
    validate(p,r.json())
    tmp=f.with_suffix('.part')
    if tmp.is_symlink():raise ValueError('link')
    tmp.write_bytes(r.content);tmp.rename(f);break
   except Exception as e:
    if trial==3:return dict(key=k,start=i,n=len(p),source=URL,path=f.as_posix(),sha256='',utc='',missing=len(p),error=type(e).__name__)
    time.sleep(3+trial*trial*2)
 z=validate(p,load(f))
 return dict(key=k,start=i,n=len(p),source=URL,path=f.as_posix(),sha256=sha(f),utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat(),missing=int(sum(~np.isfinite(z))),error='')
def check6():
 os.chdir(WEST)
 for fp,d in load('hold6.json')['hashes'].items():assert sha(fp)==d
def run():
 check6()
 dst=WEST/'ign6'
 if dst.resolve()!=dst or dst.is_symlink() or dst.is_junction():raise ValueError('target link')
 dst.mkdir(exist_ok=True)
 pts=np.load('points6.npz')
 jobs=[(k,i,p[i:i+190]) for k,p in pts.items() for i in range(0,len(p),190)]
 previous=read('ign6.csv') if P('ign6.csv').exists() else []
 for r in previous:
  if not r['error']:assert sha(r['path'])==r['sha256']
 logs=[]
 with ThreadPoolExecutor(3) as pool:
  futures=[pool.submit(task,*a) for a in jobs]
  for f in as_completed(futures):
   logs.append(f.result())
   if len(logs)%20==0 or len(logs)==len(jobs):
    save('ign6.tmp',sorted(logs,key=lambda a:(int(a['key']),a['start'])))
    P('ign6.tmp').replace('ign6.csv')
    print(datetime.now().isoformat(),len(logs),len(jobs),sum(bool(a['error']) for a in logs),flush=True)
if __name__=='__main__':run()
~~~~~

## 早期/欧美验证/west_freeze.py

原文 SHA-256 0b483f3f0073f4251bd4e28de9ce9c3a50d0f8e376da7b00f93dbc2e762b9007

~~~~~python
from west import *
sys.path.insert(0,str(WORK6/'JAXA单源-05'))
from adapt5 import adjust,prepare,model4
from comparator import nsample
from datetime import datetime,timezone
def choose():
 cand=sorted(choices(),key=lambda x:(-x[0]['longest'],-x[0]['fresh'],x[0]['key']))
 tracks={};picks=[];past=[]
 for r,p,free in cand:
  if r['longest']<201 or any(g['event']==r['event'] or g['family']==r['family'] for g in picks):continue
  for tree in past:free&=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  n,i=max([(b-a,a) for a,b in np.flatnonzero(np.diff(np.r_[False,free,False])).reshape(-1,2)]+[(0,0)])
  if n<201:continue
  count=2*min(400,(n-1)//2)+1;i+=(n-count)//2
  q=p[i:i+count];k=r['key']
  past.append(cKDTree(xyz(q)));tracks[k]=p
  picks.append(dict(**r,start=i,count=count,section_km=r['km']*(count-1)/(len(p)-1)))
 return picks,tracks
def run():
 os.chdir(WEST)
 assert not P('hold6.json').exists()
 for d,key in [(D4,'manifest.json'),(WORK6/'JAXA单源-05','manifest5.json')]:
  for f,h in load(d/key).items():assert sha(d/f)==h
 picks,pts=choose()
 save('selection6.csv',picks)
 v={};cfg=load(WORK6/'JAXA单源-05'/'frozen5.json')['params']
 idx={r['编号']:r for r in read(ROOT/'index.csv')}
 for r in picks:
  k=r['key'];p=pts[k];i=r['start'];q=p[i:i+r['count']]
  info=idx[r['id']];assert sha(ROOT/info['文件'])==info['sha256']
  xy,=segments(ROOT/info['文件']);s=dist(xy)
  np.testing.assert_allclose(np.column_stack([np.interp(np.linspace(0,s[-1],len(p)),s,y) for y in xy.T]),p,rtol=0,atol=1e-7)
  for area,a,km in [('full',p,r['km']),('new',q,r['section_km'])]:
   for src in ['JAXA','NASA']:
    h=(model4.field(a[::2]) if src=='JAXA' else model4.field(a[::2],nsample,(0,0)))[0]
    b=prepare(h,km)
    for m,y in [(0,baseline(h,km)),(4,b[0]),(5,adjust(h,b,cfg))]:v[f'{area}_{src}_{k}_{m}']=y
    v[f'{area}_{src}_{k}_s']=h[13:38].std(0)
 np.savez_compressed('predict6.npz',**v);np.savez_compressed('points6.npz',**pts)
 dump('hold6.json',dict(utc=datetime.now(timezone.utc).isoformat(),hashes={f:sha(f) for f in ['欧美验证设计.md','west.py','west_freeze.py','selection6.csv','predict6.npz','points6.npz']}))
 print(len(picks),sum(r['km'] for r in picks),sum(r['section_km'] for r in picks),sum((len(p)+189)//190 for p in pts.values()))
if __name__=='__main__':run()
~~~~~

## 早期/欧美验证/west_history.py

原文 SHA-256 8392f0f246dfbb342237ffdebe9b72ae5fd54a6769ef1425e315b4daf314f6cb

~~~~~python
from west_freeze import *
from PIL import Image
def usgs():
 grid0={}
 for folder in [stage(6),P3]:
  for r in read(folder/'usgs.csv'):
   f=folder/r['file'];assert sha(f)==r['sha256']
   i,j=int(r['x']),int(r['y'])
   with Image.open(f) as im:
    assert im.size==(512,512) and im.mode=='F'
    np.testing.assert_allclose(im.tag_v2[33550][:2],[1/10800]*2,rtol=0,atol=1e-9)
    np.testing.assert_allclose(im.tag_v2[33922][3:5],np.array([i,j+1])*512/10800,rtol=0,atol=1e-8)
    grid0[i,j]=np.array(im)
 for k,p in np.load(P3/'america.npz').items():
  u,v=p.T*10800-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int)
  z=np.zeros(len(p))
  for dx in [0,1]:
   for dy in [0,1]:
    a=np.array([grid0[x//512,y//512][511-y%512,x%512] for x,y in zip(i+dx,j+dy)])
    assert ((a>-500)&(a<7000)).all()
    z+=a*(1-abs(i+dx-u))*(1-abs(j+dy-v))
  yield k,p,z
def espa():
 import score
 os.chdir(B)
 ps=np.load('spain.npz')
 for group,k,z in score.refs():
  if group=='ES':yield k,ps[k],z
 import reference_j
 co=np.load(W/'清单'/'coords.npz')
 for k,z in reference_j.spain():yield k,reference_j.fine(co[k]),z
def run_history():
 cache={};known={(r['key'],r['source']):r for r in read(D4/'replay.csv')};cfg=load(WORK6/'JAXA单源-05'/'frozen5.json')['params']
 cases={r['index']:r for r in rows}
 for country,part in [('US',usgs()),('ES',espa())]:
  for k,p,z in part:
   km=float(known[k,'JAXA']['km'])
   assert cases[k]['region']==('美国' if country=='US' else '西班牙')
   cache[f'{country}_{k}_ref']=z
   cache[f'{country}_{k}_p']=p
   for src in ['JAXA','NASA']:
    h=(model4.field(p[::2]) if src=='JAXA' else model4.field(p[::2],nsample,(0,0)))[0]
    b=prepare(h,km)
    r=known[k,src]
    up,down=pair(b[0],tv(b[0]))
    np.testing.assert_allclose([up,down],[float(r['80up']),float(r['80down'])],atol=.00001,rtol=0)
    prefix=country+'_'+src+'_'+k+'_'
    for m,y in [(0,baseline(h,km)),(4,b[0]),(5,adjust(h,b,cfg))]:cache[prefix+str(m)]=y
    cache[prefix+'s']=h[13:38].std(0)
   print(country,k,len(z),sum(~np.isfinite(z)),flush=True)
 os.chdir(WEST)
 assert sum(k.endswith('_ref') for k in cache)==32
 np.savez_compressed('west_cache.npz',**cache)
 print(len(cache),sha('west_cache.npz'))
if __name__=='__main__':run_history()
~~~~~

## 早期/欧美验证/west_score.py

原文 SHA-256 55581e09d7e17c0aeec1cd04de43eae5fdd3640f03608be29c3ed699e839eab9

~~~~~python
from west_fetch import *
from collections import defaultdict
import csv
def france(folder):
 hold=load(folder/'hold6.json')
 for name,h in hold['hashes'].items():assert sha(folder/name)==h
 v=np.load(folder/'predict6.npz');pts=np.load(folder/'points6.npz')
 logs=read(folder/'ign6.csv');assert len(logs)==823
 for r in read(folder/'selection6.csv'):
  k=r['key'];p=pts[k];z=[]
  for a in logs:
   if a['key']!=k:continue
   f=folder/a['path']
   assert not a['error'] and sha(f)==a['sha256'] and int(a['start'])==len(z)
   assert datetime.fromisoformat(a['utc'])>datetime.fromisoformat(hold['utc'])
   z.extend(validate(p[len(z):len(z)+int(a['n'])],load(f)))
  assert len(z)==len(p)
  z=np.array(z);i=int(r['start']);n=int(r['count'])
  yield 'full',k,z,v,float(r['km'])
  yield 'new',k,z[i:i+n],v,float(r['section_km'])
def history(folder):
 f=folder/'west_cache.npz'
 assert sha(f)=='c799f7a27330ce3211a83ad5342170b2ea3623fcac2d3feb32837fe483f1b38a'
 v=np.load(f);distances={r['key']:float(r['km']) for r in read(D4/'replay.csv')}
 for key in v.files:
  if key.endswith('_ref'):
   group,k,_=key.split('_')
   yield group,k,v[key],v,distances[k]
 f=folder/'swiss_cache.npz'
 assert sha(f)=='abae0e605e3426bb8e0c4ead08c82d7d72cc8d4105289743cfb5b72e3a2afe6e'
 v=np.load(f)
 for rec in read(folder/'swiss_cases.csv'):
  k=rec['key']
  yield 'CH',k,v['CH_'+k+'_ref'],v,float(rec['km'])
def stats(g,label):
 p=np.array([r['mae'] for r in g])
 entire=[r for r in g if r['missing']==0]
 def avg(col):return np.mean([r[col] for r in entire]) if entire else ''
 groups={r['family'] for r in g}
 w=np.mean([np.mean([r['mae'] for r in g if r['family']==f]) for f in groups])
 return dict(label=label,n=len(g),families=len(groups),block=p.mean(),family_block=w,full=len(entire),worst=avg('worst'),bias=avg('bias'),bias_per_km=avg('bias_per_km'),over=sum(r['bias']>0 for r in entire),net_mae=avg('net_abs'),cancel=avg('cancel'),short=sum(r['short'] for r in entire),short_hits=sum(r['short_hits'] for r in entire))
def summarize(records):
 out=[]
 for area in ['US','ES','new','full','CH']:
  a=[r for r in records if r['area']==area and r['eligible']]
  for span in [40,80,120]:
   for src in ['JAXA','NASA']:
    for m in [0,4,5]:
     s=[r for r in a if r['model']==m and r['source']==src and r['span']==span]
     if not s:continue
     def add(aa,name):
      if aa:out.append(dict(area=area,span=span,source=src,model=m,**stats(aa,name)))
     add(s,'all')
     if area=='new' and m!=0:
      e=np.array([r['mae'] for r in s]);b=np.array([r['mae'] for r in a if r['model']==0 and r['source']==src and r['span']==span])
      idx=np.random.default_rng(613).integers(len(e),size=(10000,len(e)))
      low,high=np.percentile((e-b)[idx].mean(1),[2.5,97.5])
      out[-1].update(low=low,high=high,wins=int(sum(e<b)))
     if span==80:
      for level in ['<30','30–70','>=70']:
       add([r for r in s if r['relief']==level],level)
      if area in ('US','CH'):
       for d in [0,1]:add([r for r in s if r['known']==d],'旧开发' if d else '其他')
      for rough in ['<10','10–20','>=20']:add([r for r in s if r['texture']==rough],'邻域'+rough)
 for q in out:
  for key in ['low','high','wins']:q.setdefault(key,'')
 return out
def compute(it):
 records=[];issues=[];blocks=[];coverage=[]
 roster={r['index']:r for r in rows}
 index={r['编号']:r for r in read(ROOT/'index.csv')}
 swiss_training={r['id'] for r in read(WEST/'swiss_cases.csv') if r['previous_training']=='1'}
 known={r['key'] for r in read(P3/'us_results.csv') if r['known']=='1'}
 for area,k,z,v,km in it:
  r=roster[k];rid=r['id'];raw=index[rid]
  assert sha(ROOT/raw['文件'])==r['hash']==raw['sha256']
  nmiss=int(sum(~np.isfinite(z)))
  coverage.append(dict(area=area,key=k,id=rid,event=r['event'],family=r['family'],points=len(z),missing=nmiss,km=km))
  refs={s:smooth(z,'tri',s//10+1) for s in [0,40,80,120]}
  if not nmiss and area!='new':
   rec={key:raw[key] for key in ['编号','年份','赛事','组别','官方累计爬升米','官方累计下降米','数据出处','原表出处','下载','文件','sha256']}
   rec.update(区域=area,参考={'US':'USGS 3DEP','ES':'IGN España MDT','full':'IGN RGE ALTI','CH':'swissALTI3D'}[area])
   flags=[]
   for j,(word,name) in enumerate([('升','官方累计爬升米'),('降','官方累计下降米')]):
    diff=[]
    val=float(raw[name]);threshold=max(50,.05*val)
    for s,y in refs.items():
     ref=pair(y,tv(y))[j];rec[str(s)+'米'+word]=ref;diff.append(val-ref)
    rec['官方减80米'+word]=diff[2]
    if abs(diff[2])>threshold:
     mask=np.array(diff)*np.sign(diff[2])>threshold
     flags.append(word+('跨尺度偏差' if mask.all() else '平滑后持续偏差' if mask[1:].all() else '尺度敏感'))
   rec.update(判断='、'.join(flags) if flags else '未超限',核查ID='WEST-'+rid if flags else '')
   issues.append(rec)
  rough=v[f'{area}_JAXA_{k}_s'].mean()
  for span in [40,80,120]:
   ref=refs[span];b=parts(ref,50);valid=np.isfinite(b).all(1)
   rate=float(b.sum()/km) if not nmiss else None
   for src in ['JAXA','NASA']:
    for m in [0,4,5]:
     y=v[f'{area}_{src}_{k}_{m}'];a=parts(y);d=a-b
     q=measure(z,y,span//10+1)
     row=dict(area=area,key=k,id=rid,event=r['event'],family=r['family'],known=int(rid in swiss_training if area=='CH' else k in known),km=km,span=span,source=src,model=m,n=len(valid),valid=sum(valid),missing=nmiss,eligible=int(valid.mean()>=.9),mae=q['mae'],up=a[:,0].sum(),down=a[:,1].sum(),ref_up='',ref_down='',bias='',bias_per_km='',worst='',net_abs='',cancel='',short=q['short'],short_hits=q['short_hits'],rough=rough,texture='<10' if rough<10 else '10–20' if rough<20 else '>=20',relief='缺测' if nmiss else '<30' if rate<30 else '30–70' if rate<70 else '>=70')
     if not nmiss:
      signed=d.mean(1);bias=signed.sum();net=abs(d.sum(0)[0]-d.sum(0)[1])
      assert abs(q['route']-abs(bias)-net*.5)<1e-6
      row.update(ref_up=b[:,0].sum(),ref_down=b[:,1].sum(),bias=bias,bias_per_km=bias/km,worst=q['route'],net_abs=net,cancel=1-abs(bias)/max(abs(signed).sum(),1.e-10))
     records.append(row)
     if span==80 and m==4:
      for i in np.flatnonzero(valid):
       blocks.append(dict(area=area,id=rid,source=src,start=km*25*i/(len(y)-1),end=km*min(25*(i+1),len(y)-1)/(len(y)-1),up_error=d[i,0],down_error=d[i,1],error=max(abs(d[i])),relief_error=d[i].mean()))
 return {'measures6.csv':records,'groups6.csv':summarize(records),'blocks6.csv':blocks,'coverage6.csv':coverage,'官方核查.csv':issues}
def run(folder,emit,fr=True):
 import itertools
 it=itertools.chain(history(folder),france(folder)) if fr else history(folder)
 data=compute(it)
 for f,tab in data.items():emit(f,tab)
 for r in data['groups6.csv']:
  if r['span']==80 and r['label']=='all':
   print(*[round(float(r[x]),3) if isinstance(r[x],float) else r[x] for x in 'area source model n block full worst bias bias_per_km over low high'.split()])
if __name__=='__main__':run(WEST,lambda f,a:save(WEST/f,a))
~~~~~
