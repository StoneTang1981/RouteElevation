# 早期研究与原料接入 · 17

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/采集接续-565/terrain_net_agent/collection557/gsi_legal557.py

同文位置 后期/terrain_net_agent/collection557/gsi_legal557.py

原文 SHA-256 b8b0d01e8906b349b8bea367332d09a3b5ce3ba0df2c3d7e548a7608ac18577d

~~~~~python
"""Narrow extracts for product resolution, data sources and reuse. Native trusted CA validation."""
from terms557 import M,G,P
from catalog557 import HERE,clean,record,json,sha256,time,re,sys,robotparser,urlsplit
from urllib import request, error
from urllib.parse import urljoin
import ssl


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def get(client,u):
    assert urlsplit(u).netloc in ("maps.gsi.go.jp","www.gsi.go.jp") and u.startswith("https://")
    try:
        with client.open(u,timeout=22) as r:
            assert r.status==200
            b=r.read(3000001)
            assert len(b)<=3000000
            return 200,b
    except error.HTTPError as e:
        return e.code,b""


def collect(keys,filename):
    assert not (HERE/filename).exists()
    session=request.build_opener(NoRedirect,request.HTTPSHandler(context=ssl.create_default_context()))
    hosts={}
    old={r["name"]:r for r in (json.loads(line)for line in (HERE/"条款557.jsonl").read_text("utf8").splitlines())}
    for name in keys:
        u=P[name]
        base="https://"+urlsplit(u).netloc+"/"
        row=dict(name=name,url=u)
        try:
            if base not in hosts:
                status,b=get(session,base+"robots.txt")
                assert status in (200,404) and b"<html" not in b.lower()
                bot=robotparser.RobotFileParser()
                bot.parse(b.decode("utf8","replace").splitlines())
                hosts[base]=bot
            bot=hosts[base]
            assert bot.can_fetch("*",u)
            time.sleep(max(3.,bot.crawl_delay("*") or 0.))
            status,b=get(session,u)
            row["status"]=status
            if status==200:
                row["sha"]=sha256(b).hexdigest()
                if name in old:
                    row["same_hash"]=old[name].get("sha")==row["sha"]
                if re.search(b"(?i)charset=[\"']?shift.jis",b[:700]):
                    b=b.decode("cp932").encode()
                g,v=clean(b)
                row["title"]=g.xpath("//title/text()")
                links=[urljoin(u,x)for x in g.xpath("//a/@href")]
                row["refs"]=sorted(set(q for q in links if q.startswith((M,G,"https://www.digital.go.jp/")) and re.search(r"(dem[^/]*\.html|terms|kikakuchousei40182|public_data|pdlicense|public-data|service/standards)",q) and not urlsplit(q).query))
                anchors=["■2.","https://cyberjapandata.gsi.go.jp/xyz/dem5a/","■3."]if name=="list" else ["基盤地図","出典","公共データ","クリエイティブ","航空レーザ","数値標高モデル","申請","過度な","大量","負荷"]
                row["sections"]=[]
                for a in anchors:
                    k=v.find(a)
                    if k<0:continue
                    width=700 if "dem5a" in a else 190
                    txt=v[max(0,k-80):k+width]
                    row["sections"].append([k,txt])
                if name=="list":
                    row["order"]=[(z,v.find(z))for z in ("■2.","標高タイル（基盤地図情報数値標高モデル）","■3.")]
        except Exception as ex:
            row["error"]=type(ex).__name__
            if isinstance(ex,error.URLError):
                row["cause"]=type(ex.reason).__name__
                if isinstance(ex.reason,ssl.SSLCertVerificationError):
                    row["cert_error"]=ex.reason.verify_message
        record(filename,row)
        print(name,row.get("status"),row.get("refs",[])[:5],row.get("error"),row.get("cause"),flush=True)


if __name__=="__main__":
    collect(["list","use","map"],"产品条款557.jsonl")
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/gsi_type557.py

同文位置 后期/terrain_net_agent/collection557/gsi_type557.py

原文 SHA-256 6cb6be7aecf4f6dfa5b09c0c1796fa2bb431f3fd8103f6998aeac7039bf255cd

~~~~~python
"""Product-specific permission, georeferencing, survey type and current PNG contract."""
from gsi_legal557 import *
from catalog557 import requests,permit
from lxml import html
LOG=HERE/"DEM核查557.jsonl"
TILES="https://cyberjapandata.gsi.go.jp/xyz/"


def extract(origin,tag,query,clips):
    with requests.Session() as s:
        delay=permit(s,M,[origin])
        time.sleep(delay)
        with s.get(origin,stream=True,allow_redirects=False,timeout=(14,45)) as out:
            if out.status_code!=200:
                print(out.status_code,flush=True)
                return {}
            b=out.raw.read(3000001,decode_content=True)
            assert len(b)<=3000000
        g,v=clean(b)
        links=[urljoin(origin,x)for x in g.xpath("//a/@href")]
        text={k:v[max(0,k0-20):k0+win] for k,win in clips.items() if (k0:=v.find(k))>=0}
        data=dict(tag=tag,url=origin,sha=sha256(b).hexdigest(),links=sorted(set(u for u in links if u.startswith(M) and re.search(query,u) and not urlsplit(u).query)),clips=text)
        record(LOG.name,data)
        print(tag,data["links"][:7],list(text.keys()),flush=True)
        return data


if __name__=="__main__":
    if sys.argv[1:]==["--product"]:
        assert not LOG.exists()
        spec=extract(P["list"],"png",r"development/(?!ichiran|demtile)[^/]+\.html$",
                 {TILES+"dem5a_png/":290,"標高タイル（基盤地図情報数値標高モデル）":100,"■2.":200})
        detail=extract(P["elev"],"encoding",r"development/(?!ichiran|demtile)[^/]+\.html$",
                     {"PNG形式の場合":550,"256":250,"ピクセル":210})
    elif sys.argv[1:2]==["--survey"]:
        u=sys.argv[2] if len(sys.argv)>2 else ""
        assert any(u in json.loads(row)["links"] for row in LOG.read_text("utf8").splitlines())
        extract(u,"survey",r"dem.*\.html$",{"航空レーザ":350,"5A":350,"10B":350,"等高線":250,"写真測量":250,"線形":260})
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/handoff557.py

同文位置 后期/terrain_net_agent/collection557/handoff557.py

原文 SHA-256 b0ab9d5d58addef678e355ff96f395eba74f325aed275416d18cca67be18ec11

~~~~~python
"""Reviewable draft in work area only. No collect command, no derived profiles."""
from secondary557 import *
import math
from functools import lru_cache

@lru_cache(maxsize=128)
def grid(path):
    b=path.read_bytes()
    if b.startswith(b"\x89PNG"):
        with Image.open(io.BytesIO(b))as im:
            im.load()
            a=np.frombuffer(im.tobytes(),dtype=np.uint8).reshape((256,256,3)).astype(np.int32)
        c=(a[:,:,0]<<16)+(a[:,:,1]<<8)+a[:,:,2]
        mask=(c==1<<23)
        c[c>1<<23]-=1<<24
        z=c*.01
        z[mask]=np.nan
        assert np.allclose(z,matrix(b),equal_nan=True,atol=1e-10,rtol=0.)
        return z
    z=np.loadtxt(io.BytesIO(b.replace(b"e",b"nan")),delimiter=",")
    assert np.array_equal(z,text_grid(b),equal_nan=True)
    return z


def verify(r,xy,items,level):
    tiles={}
    used=defaultdict(int)
    for a,b in items:
        assert sha(b)==a["sha"]
        x,y=map(int,a["tag"].split("_")[1:])
        tiles[x,y]=(a["tag"],grid(b))
    mask=[]
    for lon,lat in xy:
        u=(lon+180)/360*256*(1<<level)-.5
        v=(1-math.log(math.tan(math.pi/4+math.radians(lat)/2))/math.pi)*128*(1<<level)-.5
        ok=True
        for x in [math.floor(u),math.floor(u)+1]:
            for y in [math.floor(v),math.floor(v)+1]:
                p,q=x//256,y//256
                if (p,q) not in tiles:
                    ok=False
                else:
                    tag,z=tiles[p,q]
                    if np.isfinite(z[y%256,x%256]):
                        used[tag]+=1
                    else:
                        ok=False
        mask.append(ok)
    return dict(vertices=int(sum(mask[:r["vertices"]])),dense=int(sum(mask[r["vertices"]:-r["stations"]])),
                stations=int(sum(mask[-r["stations"]:])),full=all(mask),corners=dict(used))


def official(r):
    snow=r["sport"]=="雪鞋徒步"
    proof=r["snippet"]
    i=proof.index("Dokuya-mine Snowshoeing" if snow else "Hokkaido Backcountry Ski Touring")
    excerpt=proof[i:proof.index("Highest point")+len("Highest point")]
    credit_url=HW+"hokkaido-wilds-attribution-guide"
    note=(f'署名 {r["author"]}，{r["title"]}，Hokkaido Wilds (hokkaidowilds.org)，来源 {r["article"]}。'
          f'CC BY-SA 4.0 {BYSA} 署名指南 {credit_url} 。原版 GPX，未修改。转发保留作者、来源及许可，改编外发按同许可并标注改动。'
          f'发布页标示 {r["km"]} km、累计上升 {r["gain"]} m，未见明确累计下降。原线按球面分段合计 {r["length"]:.3f} km。'
          '冬季路线。雪面与裸地有差异，步道运动方式分别记录。')
    return dict(来源类型="公共步道",来源编号=r["sid"],赛事或发布机构="Hokkaido Wilds",组别或线路=r["title"],国家或地区="日本",
              运动类型=r["sport"],运动依据="具体路线页标注 "+("Hokkaido Hiking 和 Dokuya-mine Snowshoeing。" if snow else "Hokkaido Backcountry Ski Touring。"),
              年份=None,年份依据="公共路线无赛事年份",补充证据=note,
              证据=[dict(来源=r["article"],页面摘要=r["article_sha"],摘录=excerpt),
                  dict(来源=credit_url,页面摘要=sha(SRC/"terrain-20261226-298/credit.html"),摘录=ATTR)],
              来源页=r["article"],下载地址=r["origin"],文件=r["file"],SHA256=r["sha"],独立测绘=[],已核对=True)


def ref(k,r,a,details):
    assert details["corners"].get(a["tag"],0)>0
    text=("DEM5A，国土地理院航空激光约 5 米，z15 Web Mercator 256×256。原 PNG 字节保存为 bin，RGB 24 位带符号厘米，0x800000 无值。"
          if k=="5A" else "DEM10B，国土地理院 1∶25000 地形图等高线，z14 文本 256×256，e 无值。仅二级对照，与航空激光分列。")
    text+=(f' {a["tag"]} 参与四邻插值。原件顶点有效 {details["vertices"]}/{r["vertices"]}，约 10 米站位有效 {details["stations"]}/{r["stations"]}，'
           f'加密复核点有效 {details["dense"]}/{r["dense"]}。出典：国土地理院，地理院タイル。')
    if not details["full"]:
        text+="仅局部覆盖，不补值或混接。"
    if "old"in a:
        return dict(资源路径=a["old"],关联依据=text)
    return dict(文件=a["file"],SHA256=a["sha"],来源=a["url"],发布机构="国土地理院",产品="DEM5A-z15" if k=="5A" else "DEM-z14",
             地区="日本",批次="20261227-557",关联依据=text)


def main():
    gsi()
    assert sha(ELEV)=="ef955bc12fc624a79c980f95bcd6fc564bb603f3824b372370d183ef1b47e688"
    assert sha(SECONDARY)=="aae101f085b0ebe6196b433f30a94633cee293dd2f77128c226868c876b247ef"
    snap,(sources,resources)=stock()
    doc={r["tag"]:r for r in map(json.loads,SECONDARY.read_text("utf8").splitlines())}
    primary=archive()
    assert all(a["kind"]=="5A" for a in primary.values()if "sha"in a)
    current=set()
    wanted={}
    sat={}
    for a in public_rows(resources):
        if a["类别"]in ("NASA","JAXA"):
            sat[(a["类别"],int(a["西南角经度"]),int(a["西南角纬度"]))]=a
        current.add(a["SHA256"])
        if a["类别"]=="独立测绘" and a.get("发布机构")=="国土地理院":
            wanted[a["路径"]]=a
    old={r["来源编号"] for r in public_rows(sources)}
    files={f.name:sha(f) for f in DEST.iterdir()if f.suffix in (".bin",".gpx")}
    assert len(files)==len(set(files.values()))==44
    assert not current.intersection(files.values()) and sum((DEST/k).stat().st_size for k in files)==9433952
    jobs=[]
    detail=[]
    eligible=[]
    allsat={}
    for r,xy in routes():
        assert r["sid"]not in old
        item=official(r)
        p=describe(r,xy,"5A",primary)
        report={}
        for k,level,table in [("5A",15,primary),("10B",14,doc)]:
            parts=[]
            for a in table.values():
                if r["slug"]not in a["routes"] or "sha"not in a:
                    continue
                if "old"in a:
                    refrow=wanted[a["old"]]
                    assert refrow["SHA256"]==a["sha"] and refrow["来源"]==a["url"]
                    src=locate(refrow)
                else:
                    src=DEST/a["file"]
                    assert files[a["file"]]==a["sha"]
                parts.append((a,src))
            if not parts:
                continue
            checks=verify(r,xy,parts,level)
            if k=="5A":
                assert all(value==p[q] for q,value in checks.items()if q!="corners")
                if checks["full"]:
                    eligible.append(r["slug"])
            else:
                assert checks["full"] and not p["full"]
                assert set(z14_cells(xy))=={a["tag"]for a,_ in parts}
            report[k]=checks
            for a,_ in parts:
                if checks["corners"].get(a["tag"],0)>0:
                    item["独立测绘"].append(ref(k,r,a,checks))
        assert (report.get("5A",{}).get("full")or report.get("10B",{}).get("full"))
        cells=[]
        for x,y in sorted(set(map(tuple,np.floor(xy).astype(int)))):
            for brand in ("JAXA","NASA"):
                key=f"{brand}/aw_{x}_{y}.tif"
                cells.append(key)
                if (brand,x,y)in sat:
                    tile=sat[brand,x,y]
                    locate(tile)
                    allsat[key]=tile["SHA256"]
                else:
                    allsat[key]=None
        print(r["slug"],round(r["length"],3),[(k,v["stations"],v["full"])for k,v in report.items()],flush=True)
        jobs.append(item)
        detail.append(dict(sid=r["sid"],source=r["origin"],sha=r["sha"],length_km=float(r["length"]),short=bool(2<=r["length"]<10),
                      official_km=r["km"],official_up=r["gain"],sport=r["sport"],stations=r["stations"],vertices=r["vertices"],
                      dense=r["dense"],maxgap=r["maxgap"],cells=cells,coverage=report))
    used={q["文件"] for a in jobs for q in [a]+a["独立测绘"] if "文件"in q}
    held=sorted(set(files)-used)
    assert len(eligible)==2 and len(jobs)==8
    pins={p.name:sha(p)for p in HERE.iterdir()if p.suffix in (".py",".jsonl")}
    audit=dict(snapshot=snap,script=pins,originals=files,not_linked=held,high_resolution=eligible,satellite=allsat,routes=detail)
    print(eligible,held,[k for k,v in allsat.items()if not v])
    if sys.argv[1:]==["--draft"]:
        print(save("交接核验557.json",audit))
        print(save("交接草案557.json",dict(items=jobs)))


if __name__=="__main__":
    main()
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/history557.py

同文位置 后期/terrain_net_agent/collection557/history557.py

原文 SHA-256 47e5adb8b1b39c91dbe21a84b00c011323ed0784bf2ef2004545c099ea156c71

~~~~~python
"""Check the exact Japanese development controls, using only named public links in stage 154."""
import csv
from collections import Counter,defaultdict
from secondary557 import *

PINS={
"日本来源77.json":"50ffa97e0a87e8628b2d1e1ed9d525bb83c3ed5dac92e7b8fd2ffaa9c4c0dff9",
"日本测绘对应77.csv":"5915113bcf8c285838d9ffc3d85bbf17b5eb38f91276090596c83b3283c1daa3",
"日本纳入77.csv":"26f61515a81df47fbbd529aa198d205d7a2ce08c905b490a167bbc359c261097",
"日本地面77.csv":"bb7a3389d224670d75c2061f0461989e89ba066b497a44f3628eeaaef9031500",
"扩区登记282.json":"d41722518643ea1ab11be399b9a914cddc9829b1652db9aa4c8411f7fd4f0024",
"北海道参考136.csv":"90a0cb6204967fb04c7b30679605daaf0a507daabc7b4ac5374f679ae2aa7030",
"北海道补图307.json":"a267e3b0fb26f71f9ea74e08f9d7bc75c0590a6428805dced9259c3f75b0a503",
"北海道补图321.json":"2f4baacd959868fe4b670270e85c7b2e3967fdba71fce3f1db72d113434c9177",
"日本测绘213.csv":"e3d46ce58e89325a07ca922a41610d2c1559d4b887bc86bb8c827e55e34e4070"}
DATABASE={"关联关系/路线资源.jsonl":"1e033376424f20322333d7bb25041d3b0c273dcbceb719facb48298bd27c8a26",
          "资源索引/资源.jsonl":"91e2a6798fad42f6be1b2efab42be5fe033089badf352ea457910c0b99243fe4"}


def read(name):
    f=SRCROOT/name
    assert sha(f)==PINS[name],name
    if f.suffix==".csv":
        with f.open(encoding="utf-8-sig") as reader:
            return list(csv.DictReader(reader))
    return json.loads(f.read_bytes())


def find():
    out={}
    base=read("日本来源77.json")
    labels=read("日本纳入77.csv")
    gold=read("日本地面77.csv")
    keep={r["version"]:r for r in gold if r["cohort"]=="独立"}
    assert len(labels)==21 and len(keep)==12
    assert {r["version"]for r in labels if r["cohort"]=="独立" and not r["issue"]}==set(keep)
    assert base["provider"]=="国土地理院 DEM-z14"
    docs=read("日本测绘对应77.csv")
    for item in base["inputs"]:
        k=item["version"]
        if k not in keep:
            continue
        paths=[r for r in docs if r["version"]==k]
        assert set(t["tile"]for t in paths)==set(item["grids"])
        assert keep[k]["sha"]==item["hash"]
        for v in paths:
            assert v["survey_path"]in item["links"]
            a=base["assets"][v["survey_path"]]
            assert a["SHA256"]==v["asset_sha"] and a["来源"]==v["source"]
            assert a["产品"]=="DEM-z14" and v["sha"]==item["hash"]
        out[k]=dict(key=item["key"],source="日本地面77.csv",raw=item["hash"],label=keep[k]["level"],tiles=sorted(item["grids"]))
    assert len(out)==12
    extra=[r for r in read("扩区登记282.json")["extra"] if r["origin"]=="JP"]
    assert len(extra)==14
    for history,name,catalog,num in [("北海道地面136.npz","北海道参考136.csv","北海道补图307.json",12),
                                     ("日本测绘213.npz","日本测绘213.csv","北海道补图321.json",2)]:
        files=read(name)
        items=read(catalog)["items"]
        chosen=[r for r in extra if r["source"]==history]
        assert len(chosen)==num
        for row in chosen:
            x,=[r for r in items if r["key"]==row["key"]]
            k,={r["version"]for r in files if r["key"]==x["key"]}
            level,={r["level"]for r in files if r["key"]==x["key"]}
            assert x["sha"]==row["raw"] and k not in out
            out[k]=dict(key=row["key"],source=history,idx=row["idx"],raw=row["raw"],label=level,tiles=sorted(x["gsi"]))
    return out


def main():
    gsi()
    expected=find()
    prefix=INDEX/"000154/变更/目录与索引"
    for rel,h in DATABASE.items():
        assert sha(prefix/rel)==h
    wanted=defaultdict(dict)
    for r in public_rows(prefix/list(DATABASE)[0]):
        sid=r["版本ID"]
        if sid in expected and r["资源路径"].startswith("其他数据源/独立测绘/"):
            assert r["路线摘要"]==expected[sid]["raw"]
            wanted[r["资源路径"]][sid]=r["资源摘要"]
    assets={}
    observed=defaultdict(set)
    for row in public_rows(prefix/list(DATABASE)[1]):
        p=row["路径"]
        if p not in wanted:
            continue
        assert row["产品"]=="DEM-z14" and row["发布机构"]=="国土地理院"
        m=re.fullmatch(re.escape(HOST)+r"xyz/dem/14/([0-9]+)/([0-9]+)\.txt",row["来源"])
        assert m
        tile="_".join(m.groups())
        assert all(h==row["SHA256"]for h in wanted[p].values())
        assert tile not in assets
        f=locate(row)
        assert f.stat().st_size==row["字节数"]
        assets[tile]=dict(sha=row["SHA256"],path=p,source=row["来源"])
        for sid in wanted[p]:
            observed[sid].add(tile)
    assert len(expected)==len(observed)==26
    totals={}
    for sid,r in expected.items():
        assert set(r["tiles"])==observed[sid],(sid,len(r["tiles"]),len(observed[sid]))
    for name in ["77","282","136","213","all"]:
        group=[r for r in expected.values()if (name=="all"or name in r["source"] or (name=="282"and "idx"in r))]
        totals[name]=dict(routes=len(group),labels=Counter(r["label"]for r in group),links=sum(len(r["tiles"]) for r in group),unique=len({v for r in group for v in r["tiles"]}))
    print(totals)
    print(save("历史测绘557.json",dict(stage=154,pins=PINS,database=DATABASE,source=sha(Path(__file__).resolve()),
        category="DEM10B z14, 1:25,000 map contours, secondary controls only",metadata=sha(HERE/"DEM核查557.jsonl"),
        totals=totals,rows=expected,tiles=assets)))


if __name__=="__main__":
    main()
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/inventory557.py

同文位置 后期/terrain_net_agent/collection557/inventory557.py

原文 SHA-256 92f2c6b17860aca665fdbd46b63fac4fe1d239cf0ebacbf5fcb1e5dc24d57fa3

~~~~~python
"""Only the public source, survey and tile indexes are examined."""
from pathlib import Path
from collections import Counter
import json,sys
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from inventory_es import INDEX,LIB,BATCH,PIN,sha,rows
SRC=LIB/"待导入/采集任务"
DEST=SRC/"terrain-20261227-557"
PAPER=LIB/"文档/采集规范"
SCOPE=500000000


def check():
    assert __debug__ and HERE.name=="collection557"
    for p in (LIB,SRC,HERE,DEST):
        assert p.resolve()==p and not p.is_symlink() and not p.is_junction()
    assert json.loads((PAPER/"当前版本.json").read_bytes())["spec"]=="1.0.1"
    assert sha(LIB/"数据/SHA256SUMS.txt")==BATCH
    assert json.loads((LIB/"数据/VERSION.json").read_bytes())["状态"]=="已发布"
    ids,_,assets=PIN
    stages=sorted(p for p in INDEX.iterdir() if p.is_dir() and p.name.isdigit())
    for j in (ids,assets):
        assert next(f for f in (q/Path(*Path(j).parts[1:]) for q in reversed(stages)) if f.exists())==INDEX/j
    return ids,assets,stages[-1].name


def save(name,value):
    f=HERE/name
    assert f.parent==HERE and f.resolve()==f and not f.exists()
    with f.open("x",encoding="utf8") as a:
        json.dump(value,a,ensure_ascii=False,indent=1,allow_nan=False)
    return sha(f)


def inv():
    ids,assets,stage=check()
    hosts,public,ground=Counter(),Counter(),Counter()
    for r in rows(ids):
        host=urlsplit(r["下载地址"] or "").hostname
        if host:
            hosts[host]+=1
    for r in rows(assets):
        if r["类别"]=="公共步道":
            public[urlsplit(r["来源"]).hostname]+=1
        if r["类别"]=="独立测绘":
            ground[(r["路径"].split("/")[2],r.get("产品"))]+=1
    ref=dict(batch=BATCH,stage=stage,routes=PIN[ids],assets=PIN[assets],source=sha(Path(__file__).resolve()),
             spec=sha(PAPER/"1.0.1/SPEC.md"),public=public.most_common(),surveys=ground.most_common())
    print(public.most_common()[:45],ground.most_common()[:40],"lu",hosts["data.geoportail.lu"])
    print(save("库存557.json",ref))


if __name__=="__main__":
    inv()
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/lu_probe557.py

同文位置 后期/terrain_net_agent/collection557/lu_probe557.py

原文 SHA-256 8c8f5f3250649b4f7caf61352ed99bebdc3a3ea7dd9c9c2dcd6f1aba25dbaf83

~~~~~python
"""Read only public robot rules for a new, certified tourism category."""
import json,time,sys
import requests
from urllib import robotparser
from urllib.parse import urlsplit
from inventory557 import check,save,HERE,DEST,SRC,sha,rows


def item():
    ids,assets,stage=check()
    page=SRC/"terrain-20261226-193/liste2.json"
    assert sha(page)=="b51d6b9c1c02fcf147b9b6215c591b12630fcc476c10b36df4518326aca4a559"
    d,=[r for r in json.loads(page.read_bytes())["data"] if r["id"]=="58aac8a9cc765e0b59484089"]
    assert d["license"]=="cc-zero" and "circular self-hiking trails" in d["description"]
    link="<source-url>"
    r,=[a for a in d["resources"] if a["url"]==link]
    assert r["format"]=="zip" and "gpx" in r["title"]
    assert r["url"] not in {a["下载地址"] for a in rows(ids)}
    assert r["url"] not in {a["来源"] for a in rows(assets)}
    return dict(feed=link,catalog=sha(page),resource=r["id"],publisher=d["organization"]["name"],license=d["license"],source=d["page"],stage=stage)


def rules(s,url):
    assert urlsplit(url).hostname=="data.geoportail.lu"
    s.auth=lambda r:r
    with s.get("https://data.geoportail.lu/robots.txt",allow_redirects=False,timeout=(14,25)) as r:
        if r.status_code not in (200,404) or (r.status_code==200 and b"<html" in r.content.lower()):
            return dict(status=r.status_code,permitted=False)
        bot=robotparser.RobotFileParser()
        bot.parse(r.text.splitlines() if r.status_code==200 else [])
        return dict(status=r.status_code,permitted=bool(bot.can_fetch("*",url)),delay=max(bot.crawl_delay("*") or 0,4))


if __name__=="__main__":
    row=item()
    print(row,flush=True)
    if sys.argv[1:]==["--rules"]:
        with requests.Session() as conn:
            try:
                report=rules(conn,row["feed"])
            except requests.RequestException as ex:
                report=dict(failure=type(ex).__name__)
        print(report)
        save("卢森堡查询557.json",dict(row,**report))
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/secondary557.py

同文位置 后期/terrain_net_agent/collection557/secondary557.py

原文 SHA-256 5107a254e525b0f93eacac94632b0542d1405dad078edd86d1bc7b7027c7c163

~~~~~python
"""Historical GSI z14 text, only secondary contour controls on incomplete laser routes."""
from coverage557 import *
SECONDARY=HERE/"等高线557.jsonl"


def locate(r):
    rel=r["路径"]
    assert rel.startswith(("其他数据源/独立测绘/日本/国土地理院/","其他数据源/JAXA/","其他数据源/NASA/"))
    for base in [LIB/"数据"]+[f/"变更" for f in sorted(INDEX.iterdir(),reverse=True) if f.name.isdigit()]:
        p=base/rel
        if p.exists():
            assert p.resolve()==p and p.is_relative_to(base)
            assert sha(p)==r["SHA256"]
            return p
    raise FileNotFoundError(rel)


def text_grid(b):
    lines=b.decode("ascii").splitlines()
    assert len(lines)==256 and all(len(t.split(","))==256 for t in lines)
    z=np.array([[float(x)if x!="e" else np.nan for x in row.split(",")]for row in lines])
    q=z[np.isfinite(z)]
    assert len(q)>0 and q.min()>-500 and q.max()<4000
    return z


def z14_cells(xy):
    tiles={}
    for item in products(xy,"10B").values():
        _,x,y=item["tag"].split("_")
        tag=f"DEM-z14_{x}_{y}"
        tiles[tag]=dict(tag=tag,file=tag+".bin",kind="10B",url=f"{HOST}xyz/dem/14/{x}/{y}.txt")
    return tiles


def stock10():
    gsi()
    assert not SECONDARY.exists()
    snap,cache,known=inventory()
    groups=coverage(True)
    seen={}
    for r,xy in routes():
        slug=r["slug"]
        assert slug in groups
        if any(v["full"] for v in groups[slug].values()):
            continue
        for k,v in sorted(z14_cells(xy).items()):
            if k not in seen:
                seen[k]=dict(v,routes=[])
            seen[k]["routes"].append(slug)
    for k,r in seen.items():
        if r["url"] in cache:
            tile=cache[r["url"]]
            assert tile["产品"]=="DEM-z14"
            f=locate(tile)
            z=text_grid(f.read_bytes())
            r.update(old=tile["路径"],sha=tile["SHA256"],valid=int(np.isfinite(z).sum()),size=f.stat().st_size)
    missing=[r for r in seen.values() if "old"not in r]
    for r in missing:
        assert not any(SRC.glob("terrain-*/"+r["file"]))
    print(len(seen),"wanted",len(missing),"new",len(seen)-len(missing),"reuse",snap["stage"],flush=True)
    return seen,missing,known


def main():
    seen,missing,known=stock10()
    if sys.argv[1:]!=["--official-z14"]:
        return
    assert 0<len(missing)<=35
    for row in seen.values():
        if "old"in row:
            record(SECONDARY.name,row)
    with requests.Session()as s:
        gap=permit(s,HOST,[r["url"]for r in missing])
        for r in missing:
            time.sleep(gap)
            try:
                with s.get(r["url"],allow_redirects=False,stream=True,timeout=(15,42)) as out:
                    r.update(status=out.status_code,mime=out.headers.get("Content-Type"))
                    if out.status_code==200:
                        b=out.raw.read(1000001,decode_content=True)
                        assert len(b)<1000000
                        z=text_grid(b)
                        assert sha256(b).hexdigest()not in known
                        r.update(sha=save_raw(r["file"],b),valid=int(np.isfinite(z).sum()),size=len(b))
                        known.add(r["sha"])
            except Exception as ex:
                r["error"]=type(ex).__name__
            print(r["tag"],r.get("status"),r.get("valid"),r.get("error"),flush=True)
            record(SECONDARY.name,r)
            if r.get("status") in (403,429,503)or r.get("error")=="AssertionError":
                break


if __name__=="__main__":
    main()
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/terms557.py

同文位置 后期/terrain_net_agent/collection557/terms557.py

原文 SHA-256 c4610e5ff4c41f4e962f71cd297439ee70b954b8d5c835f88c43302a9f4b38b8

~~~~~python
"""Review only named Geospatial Information Authority of Japan public terms and definitions."""
from catalog557 import HERE,clean,record,permit,requests,sha256,json,time,sys,re
from urllib.parse import urljoin,urlsplit
M="https://maps.gsi.go.jp/"
G="https://www.gsi.go.jp/"
P={"elev":M+"development/demtile.html","list":M+"development/ichiran.html","use":G+"kikakuchousei/kikakuchousei40182.html","map":M+"help/termsofuse.html"}
R=HERE/"条款557.jsonl"


def lookup(names):
    known=[json.loads(r) for r in R.read_text("utf8").splitlines()] if R.exists() else []
    docs=[P[k]for k in names]
    assert not set(docs)&{r["url"]for r in known}
    gaps={}
    with requests.Session() as s:
        for name in names:
            link=P[name]
            host=urlsplit(link).netloc
            root="https://"+host+"/"
            out=dict(name=name,url=link)
            try:
                if host not in gaps:
                    gaps[host]=permit(s,root,[u for u in docs if u.startswith(root)])
                time.sleep(gaps[host])
                with s.get(link,allow_redirects=False,stream=True,timeout=(12,40)) as r:
                    out["status"]=r.status_code
                    if r.status_code==200:
                        b=r.raw.read(2500001,decode_content=True)
                        assert 100<len(b)<=2500000
                        out["sha"]=sha256(b).hexdigest()
                        if "shift_jis" in b[:500].lower().decode("ascii","ignore"):
                            b=b.decode("cp932").encode()
                        g,v=clean(b)
                        a=[urljoin(link,z)for z in g.xpath("//a/@href")]
                        out["sources"]=sorted(set(u for u in a if u.startswith((M,G,"https://www.digital.go.jp/")) and any(k in u for k in ("terms","kikaku","demtile","ichiran","fukyu","chizuhensyu","mapsuse","usage","riyokiyaku","use/","w236")) and not urlsplit(u).query))
                        out["files"]=sorted(set(u for u in a if re.search("/xyz/(dem5a|dem)/",u) and u.startswith("https://cyberjapandata.gsi.go.jp/")))
                        clips=[]
                        for k in ["DEM5A","航空レーザ","基盤地図情報","dem5a/","dem/","DEM10B","利用規約","公共データ","申請","再配布","出典","利用条件","営利","測量成果","複製","標高タイル"]:
                            j=v.find(k)
                            if j>=0:
                                x=v[max(0,j-65):j+160]
                                if not any(x in q for q in clips):
                                    clips.append(x)
                        out["clips"]=clips
                    elif r.is_redirect:
                        loc=urljoin(link,r.headers["Location"])
                        if loc.startswith((G,M)) and not urlsplit(loc).query:
                            out["next"]=loc
            except Exception as e:
                out["failure"]=type(e).__name__
            record(R.name,out)
            print(name,out.get("status"),out.get("failure"),len(out.get("clips",[])),out.get("next",""),flush=True)


if __name__=="__main__":
    lookup(sys.argv[1:])
~~~~~

## 早期/采集接续-565/terrain_net_agent/collection557/terrain557.py

同文位置 后期/terrain_net_agent/collection557/terrain557.py

原文 SHA-256 7771bba6f519935b44d8d33f25cf2d00d724c9c8fea7299821188c608d2a6bc5

~~~~~python
"""Read elevation measurements from exact public GSI grid cells, first DEM5A z15."""
from fetch557 import *
from PIL import Image
import io
from collections import defaultdict
HOST="https://cyberjapandata.gsi.go.jp/"
ELEV=HERE/"测绘557.jsonl"
GRID={"5A":("dem5a_png",15),"10B":("dem_png",14)}
GPXHASH="63ef4b883e2aeb8bdcca0183791b0dd59244bc1c2038f9386a7f5bde850048c4"


def gsi():
    a=HERE/"产品条款557.jsonl"
    b=HERE/"DEM核查557.jsonl"
    assert sha(a)=="2be834c1c41e30f3bee5db9dfca37b0dc47ee97daf5fc62c66fd0e3900f2a12c"
    assert sha(b)=="b589f4f4d9305d6bb541dd0ee41b624bc75de012a248246040c432ce6b4faf92"
    t=json.loads(a.read_text("utf8").splitlines()[0])
    png,encoding,source=map(json.loads,b.read_text("utf8").splitlines())
    assert t["sha"]==png["sha"]
    assert t["order"]==[["■2.",873],["標高タイル（基盤地図情報数値標高モデル）",12704],["■3.",12762]]
    assert "申請なくご利用" in t["sections"][0][1]
    assert "0.01m"in encoding["clips"]["PNG形式の場合"]
    assert "航空レーザ"in source["clips"]["航空レーザ"] and "DEM5A"in source["clips"]["航空レーザ"]
    assert "DEM10B" in source["clips"]["等高線"] and "1/2.5万" in source["clips"]["等高線"]
    assert all(HOST+"xyz/"+name+"/" in str(png["clips"]) for name,_ in GRID.values())


def resample(p):
    counts=np.maximum(1,np.ceil(dist(p)/10).astype(int))
    dense=np.vstack([a+(b-a)*(np.arange(k)/k)[:,None] for a,b,k in zip(p[:-1],p[1:],counts)]+[p[-1]])
    d=np.r_[0.,np.cumsum(dist(dense))]
    grid=np.linspace(0,d[-1],2*round(d[-1]/20)+1)
    st=np.column_stack([np.interp(grid,d,x) for x in dense.T])
    return dense,st,d[-1]/1000


def routes():
    assert sha(JOURNAL)==GPXHASH
    doc={r["sid"]:r for r in evidence()}
    for line in JOURNAL.read_text("utf8").splitlines():
        r=json.loads(line)
        assert all(r[k]==v for k,v in doc.pop(r["sid"]).items())
        path=DEST/r["file"]
        assert path.parent==DEST and sha(path)==r["sha"]
        stats,[p]=track(path.read_bytes())
        assert all(r[k]==v for k,v in stats.items()) and r["maxgap"]<=500
        dense,st,km=resample(p)
        yield dict(r,length=km,stations=len(st),dense=len(dense)),np.vstack([p,dense,st])
    assert not doc


def corners(points,level):
    lon,lat=np.deg2rad(points.T)
    cell=np.stack((lon,-np.arcsinh(np.tan(lat))),axis=1)
    position=(1+cell/np.pi)*2**(level+7)-.5
    base=np.floor(position).astype(int)
    for delta in ([0,0],[1,0],[0,1],[1,1]):
        ix=base+delta
        w=np.prod(1.-np.abs(position-ix),axis=1)
        yield ix,w


def products(xy,kind):
    name,level=GRID[kind]
    cells={}
    for ix,w in corners(xy,level):
        for x,y in set(map(tuple,ix//256)):
            assert 14500< x/2**(level-14)<14900 and 5800<y/2**(level-14)<6200
            tag=f"DEM{kind}-z{level}_{x}_{y}"
            u=f"{HOST}xyz/{name}/{level}/{x}/{y}.png"
            cells[tag]=dict(file=tag+".bin",tag=tag,kind=kind,url=u)
    return cells


def matrix(b):
    assert len(b)<1000000 and b.startswith(b"\x89PNG\r\n\x1a\n")
    with Image.open(io.BytesIO(b)) as im:
        assert im.format=="PNG" and im.mode=="RGB" and im.size==(256,256)
        code=np.array(im,dtype=np.int32)@np.array([65536,256,1],np.int32)
    z=np.where(code==8388608,np.nan,np.where(code>8388608,code-16777216,code)*.01)
    ok=np.isfinite(z)
    assert np.all((z[ok]>-500)&(z[ok]<4000))
    return z


def archive():
    if not ELEV.exists():
        return {}
    rows={}
    for line in ELEV.read_text("utf8").splitlines():
        item=json.loads(line)
        assert item["tag"] not in rows
        rows[item["tag"]]=item
        if "sha" in item:
            assert sha(DEST/item["file"])==item["sha"]
    return rows


def inventory():
    snapshot,(sources,assets)=stock()
    known=set()
    stored={}
    for r in public_rows(assets):
        known.add(r["SHA256"])
        if (r["类别"] in ("NASA","JAXA")) or (r["类别"]=="独立测绘" and "国土地理院" in r["路径"]):
            stored[r["来源"]]=r
    return snapshot,stored,known


def plan(kind,select=None):
    gsi()
    snap,stored,known=inventory()
    journal=archive()
    pending={}
    for info,xy in routes():
        if select and info["slug"] not in select:
            continue
        slug=info["slug"]
        tiles=products(xy,kind)
        print(slug,len(tiles),round(info["length"],2),len(tiles.keys()&journal.keys()),flush=True)
        for tag,r in sorted(tiles.items()):
            if tag in journal:
                continue
            assert r["url"] not in stored,tag
            if tag not in pending:
                pending[tag]=dict(r,routes=[])
            pending[tag]["routes"].append(slug)
    for f in SRC.glob("terrain-*/DEM*-z*_*.bin"):
        assert f.stem not in pending
    return snap,known,pending


def acquire(what,keys):
    snap,known,pending=plan(what,keys)
    print(snap,len(pending),flush=True)
    if not pending or sys.argv[1]!="--public":
        return
    assert len(pending)<=90
    with requests.Session() as s:
        gap=permit(s,HOST,[v["url"]for v in pending.values()])
        absent=set()
        for tag,r in pending.items():
            if set(r["routes"])<=absent:
                continue
            time.sleep(gap)
            try:
                with s.get(r["url"],stream=True,allow_redirects=False,timeout=(13,38)) as out:
                    r.update(status=out.status_code,mime=out.headers.get("Content-Type"))
                    if out.status_code==200:
                        b=out.raw.read(1000001,decode_content=True)
                        z=matrix(b)
                        r.update(valid=int(np.isfinite(z).sum()))
                        if r["valid"]==0:
                            absent.update(r["routes"])
                        else:
                            assert sha256(b).hexdigest() not in known
                            r.update(size=len(b),sha=save_raw(r["file"],b))
                            known.add(r["sha"])
                    elif out.status_code==404:
                        absent.update(r["routes"])
            except Exception as ex:
                r.update(error=type(ex).__name__)
            record(ELEV.name,r)
            print(tag,r.get("status"),r.get("valid"),r.get("error",""),flush=True)
            if r.get("status") in (403,429,503) or r.get("error")=="AssertionError":
                break


if __name__=="__main__":
    acquire(sys.argv[2],sys.argv[3:])
~~~~~

## 早期/采集接续-567/audit567.py

同文位置 后期/audit567.py

原文 SHA-256 cf9bee87dc33bca8f7ec6fe79fcd021f7d8612079b1db6b0c10a9a67d98de2ea

~~~~~python
"""Standalone arithmetic and membership audit against staged receipts and profile arrays."""
from pathlib import Path
import numpy as np,json,hashlib,csv,sys,math
P=Path(__file__).resolve().parent
def check(k,h):
 f=P/k
 if not f.exists():f=P.parent/'采集接续-548'/k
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

## 早期/采集接续-567/bundle567.py

同文位置 后期/bundle567.py

原文 SHA-256 61b2089faac06e272132aa2728c637804bff5ed17ac3238608677beae6387f73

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
 locked={"意赛双源545_51570.json":"74b3333c8128bcb9c1571f224c43a1aff42015d636805161df9a1aed3c561a2c","意赛计量546_51570.json":"34f02205603a886a0c3cc4cd9799b77b05a1a3a3731501f3453a2f4de6d6c911","赛事核查544b_51570.json":"62879ee7075389cbab8df8fb29d0590310f0b8231054005e6f7f4113d9c23f88","new_ground_agent/美国两线原位复核155.json":"69abb45bb1562b38190be3e12f9f1c1a204f3b155036efd1decb482614418a72"}
 for k,h in locked.items():assert sha(W/k)==h
 stage=D.parent/'采集接续-548';f=stage/'接续清单548.json'
 assert sha(f)=='0a86f39ae66bbc22539c50e6395d0fbbd5e1a91a9bdc08725e754476bf583317'
 prior=json.loads(f.read_bytes())
 for k,h in prior['files'].items():assert sha(stage/k)==h
 names=set("采集接续567.md bundle567.py audit567.py us566.py".split())
 for k in "american_long.py american_links.py north_inventory.py available155.py 美国两线原位复核155.json 美国两线原位复核155.md 美国两线关联155.collect.json 美国短线关联155.json 美国空闲格网155.json 北美库存155.json".split():names.add('new_ground_agent/'+k)
 names.update(f.name for f in W.glob('*51570*')if f.is_file())
 assert len(names)==31
 assert sha(W/'new_ground_agent/美国两线关联155.collect.json')==sha(D.parent.parent/'路线原料库/terrain-20261227-566.collect.json')=='b2f89fb30eefad269c429928e41f6bb7e5fea8e95a4253702265ea8b57a3ce2d'
 for kind in ('意赛计量546_51570.json','意赛双源545_51570.json'):
  for k,v in json.loads((W/kind).read_bytes())['files'].items():
   assert sha(W/k)==v and k in names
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
 a=D/'接续清单567.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-567/new_ground_agent/american_links.py

同文位置 后期/new_ground_agent/american_links.py

原文 SHA-256 07da359c7cf652a2a6ff7b5173c87c3350d6e53d5baff0f99dc0589a484f738d

~~~~~python
"""Public 3DEP evidence only. No RouteKit writes, no official or fitted values."""
from north_inventory import *
from survey68 import grid68
PIN='098a85492022a3603aefdcac35e2b056dbdc0e85384b5fb3b5ab3baae7f9b5eb'
def run():
 f=N/'北美库存155.json';assert sha(f)==PIN;z=load(f);assert z['code']==sha(N/'north_inventory.py')
 route={r['版本ID']:r for r in index87('路线分类',STAGE)if r['国家或地区']=='美国'and r['来源类型']in {'公共步道','赛事原版','计时地图转GPX'}}
 tiles={};refs=defaultdict(set)
 for v in index87('资源',STAGE):
  if v['类别']!='独立测绘'or v['产品']!='3DEP':continue
  tag=asset68(v)
  if not tag:continue
  assert tiles.setdefault(tag,v)['SHA256']==v['SHA256']
 for v in index87('路线资源',STAGE):refs[v['资源路径']].add(v['版本ID'])
 def coords(sid):
  r=route[sid];f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']
  doc=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  lines=[np.array([(float(t.get('lon')),float(t.get('lat')))for t in q.findall('{*}trkpt')])for q in doc.findall('.//{*}trkseg')]
  assert lines and not doc.findall('.//{*}rte')
  assert not any(exclusion68(v).any()for v in lines)
  return f,lines
 def cover(xy):
  ix=np.floor(xy*10800.-.5).astype(int)
  needs=Counter()
  for a,b in ((0,0),(1,0),(0,1),(1,1)):
   x,y=(ix+[a,b]).T;groups=x//512*100000+y//512
   for n in np.unique(groups):
    mask=groups==n;tag='%d_%d'%divmod(int(n),100000);v=tiles[tag]
    tile=grid68('US',tag,v['路径'],v['SHA256'],v['来源'])
    raw=tile[511-y[mask]%512,x[mask]%512]
    assert np.isfinite(raw).all() and raw.min()>-500 and raw.max()<9000
    needs[tag]+=int(mask.sum())
  assert sum(needs.values())==4*len(xy)
  return needs
 detail=[];materials={}
 for row in z['rows']:
  if row['country']!='美国':continue
  sid=row['sid'];f,lines=coords(sid);q,km=lib.points(f);dense,=lib.single.segments(f)
  assert len(lines)==1 and abs(km-row['km'])<1e-3
  raw,=lines;values=raw,q,dense
  assert not exclusion68(np.vstack(values)).any()
  requests=[cover(v)for v in values];unique=set().union(*requests)
  assert {tiles[tag]['路径']for tag in unique}==set(row['links']+row['add'])
  gap=[]
  for history,sid2 in row['prior_family']:
   if history!='52':continue
   _,related=coords(sid2)
   m=cKDTree(cart(np.vstack(related))).query(cart(q))[0]
   gap.append(dict(related=sid2,min_m=float(m.min()),near50=int((m<=50).sum()),total=len(m)))
  links=[]
  for tag in sorted(unique):
   val=tiles[tag];path=val['路径'];already=(sid in refs[path])
   assert already==(path in row['links'])
   datum=dict(path=path,sha=val['SHA256'],count=len(refs[path]),source=val['来源'])
   assert materials.setdefault(tag,datum)==datum
   if already:continue
   evidence=f"USGS 3DEP 图幅 {tag}，原始顶点 {len(raw)}、约 10 米站 {len(q)} 及沿原线加密位置 {len(dense)}，全程四邻像元均有效。该图幅涉及的四邻像元读取次数分别为 {requests[0][tag]}、{requests[1][tag]}、{requests[2][tag]}。仅作现有栅格的公开路线覆盖佐证。"
   links.append(dict(资源路径=path,关联依据=evidence))
  detail.append(dict(key=row['key'],version=sid,raw=row['sha'],history=row['history'],km=km,maxgap=row['gap'],family_match=gap,counts=list(map(len,values)),references=[dict(v)for v in requests],add=links))
  if links or gap:print(row['key'],len(links),gap or [list(v.values()) for v in requests],flush=True)
 name='美国短线关联155.json'
 doc=dict(pins=PIN,stage=STAGE,code=sha(N/'american_links.py'),grid_count=len(tiles),unused=sum(not refs[v['路径']]for v in tiles.values()),materials=materials,rows=detail)
 put(name,doc);print('lines',len(detail),'potential links',sum(len(t['add']) for t in detail),'unused',doc['unused'],sha(N/name))
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-567/new_ground_agent/american_long.py

同文位置 后期/new_ground_agent/american_long.py

原文 SHA-256 57a82438e2b578488fcbd289193ad278a1e3d437bb01ff2ef658a12455038103

~~~~~python
"""Read-only USGS 3DEP assurance for two public courses. No requests, no calls to collect."""
from north_inventory import *
from common87 import L
from lxml import html
from urllib.parse import urljoin,parse_qs
from PIL import Image
import io
FROZEN='0ff618c748ac942de84e1f7e85c177199687a47e23009225377a2c1b362150ef'
IDS={'3b6731d91b389054ebb6-01':('fdc6480c3004b71a7323c49a2bec6d5d6be63a6c7a3c46042a8788d88b388b02',9,'https://silverstatestriders.com/maps/Silver-State-50.gpx'),'4b26327a2117857ae551-01':('4d20183432cb9aa875123c94804abc4366d128917520046f3e432730632e9f9e',31,'https://www.hardrock100.com/files/course/HR100-Course-Clockwise.gpx')}
JOB=N/'美国两线关联155.collect.json'
def validate_page(s):
 if s['来源页']:
  assert s['来源页']=='https://silverstatestriders.com/races/silver-state-5050/' and s['来源页SHA256']=='fb84d01af854f4f1c527d8424e727336263903d4816c88d4cd649a05e1e385a3'
  return dict(url=s['来源页'],sha=s['来源页SHA256'],basis='原有来源索引及页面摘要，本次未重新拉取。')
 ref=load(p/'供给查询477.json')['e11'];url=ref['url']
 assert url==ref['source']=='https://www.hardrock100.com/hardrock-course.php'
 f=L/'待导入/采集任务/terrain-20261227-477/e11.html'
 assert f.resolve()==f and ref['file']==f.name and sha(f)==ref['sha']=='54e02ccce3c39f380520cbfd1ced615e8f6115bd819db0a909dbcc3c662eef44'
 doc=html.fromstring(f.read_bytes())
 links=[(urljoin(url,a.attrib['href']),' '.join(a.text_content().split()))for a in doc.xpath('//a[@href]')if '.gpx'in a.attrib['href'].lower()]
 assert links==[(s['下载地址'],'GPX File - Clockwise 2026')]
 return dict(url=url,sha=ref['sha'],path=f.relative_to(L).as_posix(),basis='旧索引缺少来源页。复核同届顺时针下载锚点和既有原件下载地址完全一致。仅补入采集任务的来源页字段。')
def tiff(row,key):
 assert asset68(row)==key and row['类别']=='独立测绘' and row['产品']=='3DEP' and row['产品版本']=='20261225-001' and row['发布机构']=='USGS'
 path=S.locate(row['路径'])
 assert path==L/'数据'/row['路径'] and path.resolve()==path and path.name==key+'.tif'
 assert path.is_relative_to(L/'数据/其他数据源/独立测绘/美国/USGS/3DEP/20261225-001/栅格图幅')
 assert sha(path)==row['SHA256'] and row['字节数']==path.stat().st_size
 url=urlsplit(row['来源']);arg=parse_qs(url.query)
 assert url.scheme=='https'and url.hostname=='elevation.nationalmap.gov' and url.path=='/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
 assert arg['bboxSR']==arg['imageSR']==['4326']and arg['size']==['512,512']and arg['format']==['tiff']and arg['pixelType']==['F32']and arg['interpolation']==['RSP_BilinearInterpolation']
 b=path.read_bytes();values=S.parse(S.U,key,b)
 assert values.shape==(512,512)
 with Image.open(io.BytesIO(b))as im:
  tag=im.tag_v2;geo={k:q for k,t,n,q in zip(*[iter(tag[34735][4:])]*4)if t==0 and n==1}
  assert geo[2048]==4326 and geo[1025]==1
  assert tag[258]==(32,) and tag[339]==(3,)
 return values
def check():
 assert N.resolve()==N and JOB.resolve()==JOB and JOB.parent==N
 pins={'工具/路线采集/1.0.1/collect.py':'2a22c7ca4a60620e5bb8541611c9821d008f04e558c552083d66600c5ccc9f4c','文档/采集规范/1.0.1/SPEC.md':'45eba00bb7d5ec0aa6bb70474e716ed9834418f27a9877fa8978290db452ec9f'}
 for path,h in pins.items():assert (L/path).resolve()==L/path and sha(L/path)==h
 n=N/'美国空闲格网155.json';assert sha(n)==FROZEN and load(n)['code']==sha(N/'available155.py')
 chosen={r['version']:r for r in load(n)['routes']if r['version']in IDS}
 pub=[r for r in index87('路线分类',STAGE)if r['来源类型']=='赛事原版'and r['国家或地区']=='美国']
 rows={r['版本ID']:r for r in pub if r['版本ID']in IDS}
 by={r['版本ID']:r for r in index87('路线来源',STAGE)if r['版本ID']in IDS}
 stock={r['路径']:r for r in index87('资源',STAGE)}
 terrain={asset68(v):v for v in stock.values()if v['类别']=='独立测绘'and v['产品']=='3DEP'and asset68(v)}
 before=defaultdict(set);refs=set()
 for r in index87('路线资源',STAGE):
  refs.add(r['资源路径'])
  if r['版本ID']in IDS:before[r['版本ID']].add(stock[r['资源路径']]['类别'])
 assert set(rows)==set(chosen)==set(by)==set(IDS) and len(terrain)==333
 materials={};items=[];proof=[]
 for sid,(h,n,url)in IDS.items():
  r=rows[sid];s=by[sid];want=chosen[sid];f=S.locate(r['目标路径']);page=validate_page(s)
  assert f.resolve()==f and f==L/'数据'/r['目标路径'] and f.is_relative_to(L/'数据/线路/赛事原版')
  assert sha(f)==h==want['raw']==s['路线摘要']==r['SHA256']and s['下载地址']==url
  assert r['路线ID']==s['路线ID']==sid[:-3] and r['版本']=='r01' and r['运动类型']=='越野跑'
  assert [v['版本ID']for v in pub if v['路线ID']==r['路线ID']and v['SHA256']==h]==[sid]
  assert '独立测绘'not in before[sid]and {'NASA','JAXA'}<=before[sid]
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  doc=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  seg,=doc.findall('.//{*}trkseg');assert not doc.findall('.//{*}rte')
  raw=np.array([(float(t.get('lon')),float(t.get('lat')))for t in seg.findall('{*}trkpt')])
  ds=lib.single.dist(raw);dense,=lib.single.segments(f);q,km=lib.points(f)
  ds10=np.linspace(0,ds[-1],int(np.ceil(ds[-1]/10))+1)
  strict=np.column_stack([np.interp(ds10,ds,w)for w in raw.T])
  assert np.diff(ds10).max()<=10.0001 and abs(ds[-1]/1000-km)<1.e-4
  groups={'vertices':raw,'stations':q,'at_most_10m':strict,'densified':dense}
  unique=set(want['overlap']);assert len(unique)==n
  catalog={}
  for name in sorted(unique):
   v=terrain[name];path=v['路径'];assert path not in materials and path not in refs
   catalog[name]=tiff(v,name)
   materials[path]=dict(grid=name,sha=v['SHA256'],source=v['来源'],bytes=v['字节数'],issuer=v['发布机构'],product=v['产品'],batch=v['产品版本'],version=sid)
  mention={k:Counter()for k in groups}
  for label,pts in groups.items():
   assert not exclusion68(pts).any()
   ij=np.floor(pts*10800.-.5).astype(int)
   valid=np.zeros(len(pts),np.uint8)
   for a,b in ((0,0),(1,0),(0,1),(1,1)):
    x,y=(ij+[a,b]).T;ids=x//512*100000+y//512
    for k in np.unique(ids):
     mask=ids==k;name='%d_%d'%divmod(int(k),100000)
     vals=catalog[name][511-y[mask]%512,x[mask]%512]
     ok=np.isfinite(vals)&(vals>-500.)&(vals<6000.)
     valid[mask]+=ok.astype(np.uint8)
     mention[label][name]+=int(ok.sum())
   assert (valid==4).all()and sum(mention[label].values())==len(pts)*4
   via_library,used=ground68(pts,'US',{t:terrain[t]for t in unique})
   assert np.isfinite(via_library).all()and used<=unique
  assert set().union(*mention.values())==unique
  counts={k:len(q0)for k,q0 in groups.items()};links=[]
  for name in sorted(unique):
   path=terrain[name]['路径']
   details={k:q0[name]for k,q0 in mention.items()}
   materials[path]['corner_hits']=details
   why=f"USGS 3DEP，库存批次 20261225-001，图幅 {name}。EPSG 4326，512 × 512，1/3 角秒 Float32 双线性服务输出。原顶点 {len(raw)}、约 10 米站 {len(q)}、不大于 10 米等距站 {len(strict)}、原边加密位置 {len(dense)} 的四邻均有效。该图幅分别贡献 {details['vertices']}、{details['stations']}、{details['at_most_10m']}、{details['densified']} 次四邻像元核验。仅证明检查范围有地面数据。"
   links.append(dict(资源路径=path,关联依据=why))
  fields=['来源类型','路线ID','年份','年份依据','年份说明','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']
  item={k:r[k]for k in fields}
  item.update(已核对=True,来源编号=s['来源编号'],文件=f.relative_to(L).as_posix(),来源页=page['url'],下载地址=url,独立测绘=links)
  items.append(item)
  proof.append(dict(version=sid,raw=h,path=item['文件'],key=s['来源编号'],download=url,page=page,km=km,maxgap_m=float(np.max(np.diff(ds))),counts=counts,strict_spacing_m=float(np.max(np.diff(ds10))),invalid=0,grids=sorted(unique),prior_categories=sorted(before[sid])))
  print(sid,n,km,counts,max(np.diff(ds)),flush=True)
 assert len(materials)==len({r['sha']for r in materials.values()})==sum(len(v['独立测绘'])for v in items)==40
 b=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode()
 if not JOB.exists():
  with JOB.open('xb')as tmp:tmp.write(b)
 assert JOB.read_bytes()==b
 fn='美国两线原位复核155.json'
 result=dict(root=ROOT87,stage=STAGE,source=FROZEN,code=sha(N/'american_long.py'),pins=pins,job=JOB.name,digest=sha(JOB),proof=proof,materials=materials,
             note='只读预审。文件字段相对路线原料库根，资源路径相对数据根。只引用已有产品，未执行采集。下载日期批次不能替代测绘年份，服务输出不是 1 米 LiDAR，不能与同源 3DEP-13-COG 合算独立票数。')
 put(fn,result)
 print('draft',sha(JOB),'evidence',sha(N/fn))
if __name__=='__main__':check()
~~~~~

## 早期/采集接续-567/new_ground_agent/available155.py

同文位置 后期/new_ground_agent/available155.py

原文 SHA-256 d40c0ee6cb829e33d7eed667aeba102fbe9b2ebcd9ba61e30738c477a83d22cd

~~~~~python
"""Public US 3DEP stock grids and route geometry only. Coverage screen, not training eligibility."""
from north_inventory import *
def examine():
 refs=set(v['资源路径']for v in index87('路线资源',STAGE))
 z=[v for v in index87('资源',STAGE)if v['类别']=='独立测绘'and v['产品']=='3DEP' and v['路径'] not in refs]
 unused={asset68(r):r for r in z if asset68(r)}
 assert len(unused)==64
 families={'Hardrock 100','High Lonesome 100','Silver State 50-50','Pacific Trails California','Canyons Endurance Runs','Angeles Crest 100','Cascade Crest 100'}
 classes={'公共步道','赛事原版','计时地图转GPX'}
 public=[v for v in index87('路线分类',STAGE)if v['来源类型']in classes and v['国家或地区']=='美国'and v['赛事或发布机构']in families]
 seen={r['版本ID']for r in public}
 origin={r['版本ID']:r for r in index87('路线来源',STAGE)if r['版本ID']in seen}
 assert len(origin)==len(seen)==len(public)
 print('public',len(public),flush=True)
 a=load(p/'空间冻结140.json')['rows'];b=load(p/'扩域入选340.json')['extra'];c=load(p/'空间冻结183.json')['rows'];e=load(p/'扩区登记282.json')['extra']
 keys={r['key'] for r in a+b+c+e}
 aliases={r['version']:r['key']for f in ('尺度覆盖70.csv','尺度补查70.csv')for r in read(fixed87(16,f))}
 archive={r['SHA256'] for r in public if origin[r['版本ID']]['来源编号']in keys or r['版本ID']in aliases}|{r['sha']for r in c}|{r['raw']for r in b+e}
 extra={r['raw']for r in load(N/'增量预审52.json')['extra']}
 prior=[];total=Counter();opps=[]
 for r in public:
  sid=r['版本ID'];key=origin[sid]['来源编号'];f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']
  doc=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  lines=[np.array([(float(t.get('lon')),float(t.get('lat')))for t in q.findall('{*}trkpt')])for q in doc.findall('.//{*}trkseg')]
  if not lines:continue
  raw=np.vstack(lines)
  assert not exclusion68(raw).any()
  if r['SHA256'] in archive|extra:prior.append(raw)
  hits=set(unused)&need(raw,'US')
  if not hits:continue
  print(key,r['赛事或发布机构'],r['SHA256']in archive|extra,len(hits),flush=True)
  total.update(hits)
  opps.append(dict(version=sid,raw=r['SHA256'],family=r['赛事或发布机构'],prior=r['SHA256']in archive|extra,overlap=sorted(hits)))
 free=sorted(set(unused)-total.keys());print('unused by targets',len(free),flush=True)
 stats=[]
 if prior:
  ph=np.vstack(prior);idx=cKDTree(cart(ph))
  j=16
  xx,yy=np.meshgrid(np.arange(j)+.5,np.arange(j)+.5)
  g=np.column_stack([xx.flatten(),yy.flatten()])/j
  # Each point is within this conservative spherical radius of its subcell centre.
  radius=6371000.*np.pi/180.*512./10800./j*np.sqrt(.5)
  for tag in sorted(unused):
   i,k=map(int,tag.split('_'))
   loc=(g+np.array([i,k]))*512./10800.
   distances=idx.query(cart(loc))[0]
   blocked=(distances+radius<=5100)
   stats.append(dict(tag=tag,blocked=bool(blocked.all()),count=int(blocked.sum()),group=f'{int(np.floor(loc[:,0].mean()))}_{int(np.floor(loc[:,1].mean()))}'))
  print('old public upper bound unavailable',sum(r['blocked']for r in stats),flush=True)
 put('美国空闲格网155.json',dict(stage=STAGE,root=ROOT87,code=sha(N/'available155.py'),routes=opps,uncovered=free,partial_prior_screen=stats))
if __name__=='__main__':examine()
~~~~~

## 早期/采集接续-567/new_ground_agent/north_inventory.py

同文位置 后期/new_ground_agent/north_inventory.py

原文 SHA-256 7a5401474c1bd4e06181dbc2345facbb0052d39694cfcc415382ce3538acad53

~~~~~python
"""Offline public North America 2–10 km audit. Never inspect reserved inputs or personal routes."""
from screen import *
from survey68 import asset68,ground68
from urllib.parse import urlsplit
STAGE=155
def scan():
 classes={'公共步道','赛事原版','计时地图转GPX'}
 public=[v for v in index87('路线分类',STAGE)if v['来源类型']in classes and v['国家或地区']in {'美国','加拿大','墨西哥'}]
 seen={r['版本ID']for r in public}
 origin={r['版本ID']:r for r in index87('路线来源',STAGE)if r['版本ID']in seen}
 assert len(origin)==len(seen)==len(public)
 print('targets',len(seen),flush=True)
 catalog={v['路径']:v for v in index87('资源',STAGE)if v['类别']=='独立测绘'and v['产品']in ('3DEP','HRDEM')}
 refs=defaultdict(set)
 for r in index87('路线资源',STAGE):
  path=r['资源路径']
  if path not in catalog:continue
  assert catalog[path]['SHA256']==r['资源摘要']
  refs[r['版本ID']].add(path)
 us={};active=set().union(*refs.values())
 for v in catalog.values():
  if v['产品']!='3DEP':continue
  key=asset68(v)
  if key:
   assert us.setdefault(key,v)['SHA256']==v['SHA256']
 print('available',len(us),len(catalog),'unlinked',len(set(catalog)-active),flush=True)
 a=load(p/'空间冻结140.json')['rows'];b=load(p/'扩域入选340.json')['extra'];c=load(p/'空间冻结183.json')['rows'];e=load(p/'扩区登记282.json')['extra']
 keys={r['key'] for r in a+b+c+e}
 aliases={r['version']:r['key']for f in ('尺度覆盖70.csv','尺度补查70.csv')for r in read(fixed87(16,f))}
 archive={r['SHA256'] for r in public if origin[r['版本ID']]['来源编号']in keys or r['版本ID']in aliases}|{r['sha']for r in c}|{r['raw']for r in b+e}
 extra={r['raw']for r in load(N/'增量预审52.json')['extra']}
 pending={r['raw']:str(i) for i in (407,430,473,496,505,525,533) for r in load(p/f'空间登记{i}.json')['rows'].values()}
 fam=defaultdict(list);files={};records=[];sums=Counter()
 for r in public:
  sid=r['版本ID'];h=r['SHA256'];base=origin[sid];key=base['来源编号'];country=r['国家或地区'];event=r['赛事或发布机构']
  assert base['路线摘要']==h and Path(r['目标路径']).suffix.lower()=='.gpx'
  step='340'if h in archive else '52'if h in extra else pending.get(h,'')
  if step:fam[event].append((step,sid))
  f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==h and b'<!DOCTYPE'not in f.read_bytes().upper()
  tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  rte=tr.findall('.//{*}rte');tracks=tr.findall('.//{*}trkseg')
  if rte:print(key,'tracks',len(tracks),'route legs',len(rte),flush=True)
  child='{*}trkpt' if tracks else '{*}rtept'
  lines=[np.asarray([(float(z.attrib['lon']),float(z.attrib['lat']))for z in sg.findall(child)])for sg in tracks or rte]
  if not lines or not all(len(v)>=2 for v in lines):sums['underspecified']+=1;continue
  xy=np.vstack(lines);assert np.isfinite(xy).all()and not exclusion68(xy).any()
  d=[lib.single.dist(v)for v in lines];km=float(sum(v[-1]for v in d)/1000);maxgap=float(max(np.max(np.diff(v))for v in d))
  if not 2<=km<=10:sums['outside_2_10']+=1;continue
  files[sid]=f
  meta=dict(sid=sid,key=key,sha=h,kind=r['来源类型'],country=country,event=event,km=km,gap=maxgap,segments=len(d),history=step,linked=len(refs[sid]))
  meta.update(rte=len(rte),trkseg=len(tracks))
  if len(lines)==1 and country=='美国' and not rte:
   q,m=lib.points(f);dense,=lib.single.segments(f);pts=np.vstack([xy,q,dense])
   assert not exclusion68(pts).any()
   req=need(pts,'US');vals,used=ground68(pts,'US',us)
   paths=sorted(us[t]['路径']for t in req if t in us)
   assert set(used)==set(req)&set(us)
   meta.update(total=len(pts),valid=int(np.isfinite(vals).sum()),required=len(req),missing=sorted(set(req)-set(us)),
               add=sorted(set(paths)-refs[sid]),links=sorted(set(paths)&refs[sid]),globally_unused=sorted(set(paths)-active))
  records.append(meta);sums['short']+=1
 for r in records:
  r['prior_family']=[list(v)for v in fam[r['event']]if v[1]!=r['sid']]
  print(r['key'],r['kind'],r['history'],round(r['km'],3),round(r['gap'],1),'segments',r['segments'],'related',len(r['prior_family']),'attached',r['linked'],'new',len(r.get('add',[])),'empty',len(r.get('missing',[])),'valid',r.get('valid'),r.get('total'),flush=True)
 print(sums,flush=True)
 assert sum(sums.values())==len(public)
 put('北美库存155.json',dict(stage=STAGE,root=ROOT87,code=sha(N/'north_inventory.py'),country=dict(Counter(r['国家或地区']for r in public)),tally=dict(sums),stock=len(us),unused=len(set(catalog)-active),rows=records))
if __name__=='__main__':scan()
~~~~~

## 早期/采集接续-567/us566.py

同文位置 后期/us566.py

原文 SHA-256 7e2383d88cff3f156d1bd35182c55a2033561dd6528a91303e1060bafb7869ce

~~~~~python
"""Bind existing USGS service assets to their original event GPX. No refetch or release."""
from common87 import *
import sys,hashlib
N=H/'new_ground_agent'
US='69abb45bb1562b38190be3e12f9f1c1a204f3b155036efd1decb482614418a72'
SRC=N/'美国两线关联155.collect.json'
JOB=L/'terrain-20261227-566.collect.json'
def verify(stage):
 f=N/'美国两线原位复核155.json';assert sha(f)==US
 m=load(f);assert m['root']==ROOT87 and m['stage']==155
 assert sha(N/'american_long.py')==m['code']and sha(SRC)==m['digest']=='b2f89fb30eefad269c429928e41f6bb7e5fea8e95a4253702265ea8b57a3ce2d'
 for k,h in m['pins'].items():assert sha(L/k)==h
 src={v['版本ID']:v for v in index87('路线来源',stage)}
 lines={v['版本ID']:v for v in index87('路线分类',stage)}
 db={v['路径']:v for v in index87('资源',stage)}
 links={(r['版本ID'],r['资源路径'])for r in index87('路线资源',stage)}
 out={}
 for r,item in zip(m['proof'],load(SRC)['items'],strict=True):
  sid=r['version'];loc=L/r['path'];g=lines[sid];s=src[sid]
  assert loc.resolve()==loc==S.locate(g['目标路径'])and loc.is_relative_to(L/'数据/线路/赛事原版')
  assert r['path']==item['文件']and r['raw']==sha(loc)==item['SHA256']==g['SHA256']==s['路线摘要']
  assert r['key']==s['来源编号']==item['来源编号'] and r['download']==s['下载地址']==item['下载地址']
  assert r['page']['url']==item['来源页']and r['invalid']==0 and g['路线ID']==item['路线ID']
  if not s['来源页']:assert sha(L/r['page']['path'])==r['page']['sha']
  else:assert s['来源页']==item['来源页']
  assert not any(db[k]['类别']=='独立测绘'for v,k in links if v==sid)
  got=set()
  for a in item['独立测绘']:
   k=a['资源路径'];v=m['materials'][k];q=db[k]
   assert set(a)=={'资源路径','关联依据'}and a['关联依据']and (sid,k)not in links
   assert q['类别']=='独立测绘' and q['产品']=='3DEP'and q['发布机构']=='USGS'and q['来源']==v['source']
   assert q['SHA256']==v['sha']==sha(S.locate(k))
   got.add(v['grid']);out[sid,k]=(r['raw'],v['sha'],a['关联依据'])
  assert got==set(r['grids'])and len(got)==len(item['独立测绘'])
 assert len(out)==40==len(m['materials'])
 return out
def main():
 n=int(sys.argv[1]);q=verify(n)
 assert JOB.resolve()==JOB and JOB.parent==L
 if sys.argv[2:]==['prepare']:
  assert not JOB.exists()and not (L/'待导入/写入.lock').exists()
  with JOB.open('xb')as g:g.write(SRC.read_bytes())
  assert sha(SRC)==sha(JOB)
 elif sys.argv[2:]==['receipt']:
  assert sha(SRC)==sha(JOB)
  for k in ['路线分类','路线来源','资源','公布数据']:assert index87(k,n)==index87(k,n+1)
  def key(a):return (a['版本ID'],a['资源路径'])
  a,b=[index87('路线资源',i)for i in [n,n+1]]
  now={key(r):r for r in b}
  assert len(now)==len(b)==len(a)+40
  for r in a:assert now.pop(key(r))==r
  assert set(now)==set(q)
  for k,r in now.items():assert (r['路线摘要'],r['资源摘要'],r['依据'])==q[k]
  f=H/'美国两线收件566.json'
  result=dict(job=sha(JOB),stage=n+1,pin=US,code=sha(H/'us566.py'),links=list(now.values()))
  if not f.exists():write(f.name,result)
  assert load(f)==result
  print(n+1,40,sha(f));return
 else:assert len(sys.argv)==2
 print(n,len(q),sha(SRC))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-579/at568.py

同文位置 后期/at568.py

原文 SHA-256 9878a2a2621c69b24a508681c3c5268c2cb8a33fb3cec768aa3211a5fc477693

~~~~~python
"""Austrian event discovery. Public front pages only, no coordinates or identifiers sent."""
from us541 import start397
if __name__=='__main__':
 hosts=['www.innsbruckalpine.at','www.pitz-alpine.at','www.ultratrail.at','www.viennatrailrun.at','www.schneeberglauf.at','www.kaiserkrone.run','www.salzburgtrailrunningfestival.at','www.montafon-totale-trail.at','www.stubai-ultratrail.com','www.mayrhofen-ultraks.com','www.hochkoenigman.run','www.tourdetirol.com']
 start397(568,{f'a{i}':'https://'+h+'/'for i,h in enumerate(hosts)})
~~~~~

## 早期/采集接续-579/at570b.py

同文位置 后期/at570b.py

原文 SHA-256 2c48e2be2c5eb7d592aaf7c6f8c38754a3830e43cc6520e65b9d441fa40b5c73

~~~~~python
from us541 import *
from lxml import html
from urllib.parse import urljoin,urlsplit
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

## 早期/采集接续-579/at571.py

同文位置 后期/at571.py

原文 SHA-256 cffb6af76590b87b5714071712da65c3aad77d9b63435ba4b69b4b89cc53ee7f

~~~~~python
from at570b import pages,target397,web,H,T,load,html,urljoin,urlsplit,sys
from fetch40 import download
from common87 import index87
def base(n):
 assert 571<=n<=590 and n!=569
 a=T/f'terrain-20261227-{n}';assert a.resolve()==a and a.parent==T and not a.is_junction()
 return a
def files():
 assert web.sha(H/'供给查询570.json')=='0f4511842bb2e6e40249c93a5127df7b708015d7ed3935455f08f762fb036be2'
 src=pages();out={}
 seen={v['下载地址']for v in index87('路线来源',156)}|{v['来源']for v in index87('资源',156)}
 for key,r in load(H/'供给查询570.json').items():
  if key not in ('a10p0','a10p1','a10p2','a11p0','a11p1'):continue
  file=target397(570)/r['file'];assert file.resolve()==file and web.sha(file)==r['sha']and r['url']==src[key]
  doc=html.fromstring(file.read_text('utf-8'))
  link,=set(urljoin(r['url'],v)for v in doc.xpath('//a/@href')if '.gpx'in v.lower())
  a=urlsplit(link);assert a.scheme=='https' and not a.username and not a.password and a.path.endswith('.gpx')
  assert a.hostname in ('www.hochkoenig-ultraks.at','<id>.filesusr.com')
  if link not in seen:out[link]=key+'.gpx'
 assert len(out)==5
 return out
if __name__=='__main__':
 links=files();print(len(links),flush=True)
 if '--get'in sys.argv:
  assert not base(571).exists()
  download(base(571),links,4.0)
~~~~~

## 早期/采集接续-579/at572.py

同文位置 后期/at572.py

原文 SHA-256 4fac2d7230a45b6cde5fd9e7da17a3c08dcd41d15b72f38c27eb3c28ab3c7376

~~~~~python
from supplement247 import *
from at571 import base,files
from windows68 import exclusion68
import austria247
from lxml import etree as xml
STAMP='CRS3035RES50000mN2700000E4500000'
TAG=(4500000,2700000)
INP=['a2ff76a7f5ce7fd96c06865157175d80dad6389b7b2ba3e9067ced52bb92ff94','d82d710c7194b407c4b140d50daff79a254cece23079402a4a46a98bcda58dbb','60eb7b5f7193f27e0ac54b44dcf3233d37bca7adfc37f8a7231356145747e8bb']
def read571():
 for i,h in enumerate(INP):
  k=f'a10p{i}';f=base(571)/(k+'.gpx')
  assert f.resolve()==f and sha(f)==h
  tr=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  xy=np.array([(float(z.attrib['lon']),float(z.attrib['lat']))for z in tr.findall('.//{*}trkpt')])
  a,km=lib.points(f);b=np.vstack([xy,a])
  assert len(tr.findall('.//{*}trkseg'))==1 and len(a)>300 and not exclusion68(b).any()
  pos=np.column_stack(PROJ.transform(*b.T,errcheck=True))
  assert (np.floor(pos/50000)*50000==TAG).all()
  yield k,f,xy,a,km,pos
def existing():
 stock=index87('资源',156)
 seen={Path(q['路径']).name:q for q in stock if STAMP in q['路径']}
 assert all(q['发布机构']=='BEV'and q['产品']=='ALS-DTM-1m'and q['产品版本']=='20250915'for q in seen.values())
 return stock,seen
def plan():
 assert __debug__
 permit245();doc,tables,needed,resources=bytes107();tab=tables[TAG]
 assert tab['sheet']==STAMP
 stock,seen=existing();prior={h['SHA256']for h in stock}
 assert prior.isdisjoint(INP)
 alltiles=set();who={}
 for k,f,xy,a,km,pos in read571():
  picks=sorted(set(t for tag,t,*rest in cells247(pos,tables)))
  alltiles.update(picks)
  who[k]=dict(raw=sha(f),points=len(xy),stations=len(a),km=km,tiles=picks)
 own={q['路径']:q['SHA256'] for q in stock if q['类别']in ('JAXA','NASA')and int(q['西南角经度'])in(12,13)and int(q['西南角纬度'])==47}
 assert len(own)==4,own
 for path,h in own.items():assert sha(S.locate(path))==h
 skip=set();ranges=[]
 for t in sorted(alltiles):
  if (STAMP,t)in needed:
   q,r=needed[STAMP,t]
   assert r['path']in seen and r['sha']==seen[r['path']]['SHA256']
   skip.add(t);continue
  a=tab['offsets'][t]-4;b=a+tab['sizes'][t]+7
  assert 0<a<b<tab['size']
  for nm in seen:
   x,y=map(int,Path(nm).stem.split('_')[-2:]);assert x>b or y<a
  if ranges and ranges[-1]['hi']+1==a and b-ranges[-1]['lo']<3*1024*1024:
   ranges[-1]['hi']=b;ranges[-1]['ids'].append(t)
  else:ranges.append(dict(sheet=STAMP,lo=a,hi=b,ids=[t]))
 for r in ranges:r['size']=r['hi']-r['lo']+1
 n=sum(q['size']for q in ranges)
 assert n<=32*1024*1024 and len(ranges)<=32
 data=dict(code=sha(H/'at572.py'),inventory=156,who=who,source=tab['origin'],etag=tab['etag'],used=sorted(skip),own=own,prior=FREE107,parts=ranges)
 key='奥地利需求572.json'
 if not(H/key).exists():write(key,data)
 assert data==load(H/key)
 pin=sha(H/key)
 print(len(alltiles),len(skip),len(ranges),n,pin,flush=True)
 return pin,tab,ranges
def collect(tag,pin):
 assert tag in ('at572a','at572b','at572c')
 a,tab,parts=plan();assert pin==a
 folder=base(572)
 assert tag!='at572a'or not folder.exists()
 austria247.ROOT=folder
 c=Client247(tag)
 assert c.docs[STAMP]['url']==tab['origin']
 fails=0
 for q in parts:
  f=file(folder,f"{STAMP}_{q['lo']}_{q['hi']}.bin")
  if not f.exists():
   r=c.fetch(STAMP,q['lo'],q['hi'],tab['etag'])
   if 'error'in r:
    fails+=1
    if c.stopped or r.get('status',206)!=206 or fails>=3 or r['error'].startswith(('AssertionError','ValueError')):break
    continue
   assert r['size']==tab['size']and r['etag']==tab['etag'] and sha(f)==r['sha']
  assert set(j for j,blob in boundaries247(f.read_bytes(),q,tab))==set(q['ids'])
if __name__=='__main__':
 if len(sys.argv)==1:plan()
 else:collect(*sys.argv[1:])
~~~~~

## 早期/采集接续-579/audit578.py

同文位置 后期/audit578.py

原文 SHA-256 27f5e303af9b1c6236080aa5a299568eb1e972e740c030c146c6fe185b1046c2

~~~~~python
"""Portable recheck of all 578 materialized profiles, sphere lengths and pairwise decisions."""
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
 check(B,'新家族判定578.json',h)
 rep=load('新家族判定578.json');check(B,'grade578.py',rep['code'])
 check(B,'joint577.json',rep['lock']);pair=load('joint577.json')
 check(B,'register577.json',pair['reg']);check(B,'space576.json',pair['space'])
 reg=load('register577.json');check(B,'forward577.py',reg['script'])
 spec=load('space576.json');check(B,'space576.py',spec['code']);check(B,'设计576.md',spec['design'])
 assert set(spec['rows'])==set(('vertical','sprint','team','odyssee-100k','tremblante-50k'))
 for item in spec['allowed'].values():
  assert item['legal']==list(range(10)) and item['models']=='TRDLS' and not item['blocked']
  assert all(f['nearest']>5100 and not f['blocked']for f in item['folds'])
 for k in ['路线核验574.json','路线核验562.json','new_ground_agent/line575/ground575.py']:check(B,k,spec['receipts'][k])
 assert pair['space']==reg['space'] and reg['weights']==['f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2','7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc','c49ea3b43c56f4412d04aad47b0efebf9b3fb1304556cb4e4b74488530ab89e2','d954d46c20c278631f91580ce8ea0c17c16d95e472708d7b99be029d289255e2']
 for k,v in rep['files'].items():check(B,k,v)
 for lab,k in pair['parts'].items():
  check(B,lab+'577.json',k)
  branch=load(lab+'577.json')
  assert branch['reg']==pair['reg']and branch['peak']<1.e-5
  for key,v in branch['files'].items():check(B,key,v)
 reports=read('新家族明细578.csv');assert len(reports)==1500
 ref={x['key']:x for x in read('新家族测绘578.csv')}
 tab={};errors=[]
 for lab in ('JAXA','NASA'):
  with np.load(B/'新家族参考578.npz',allow_pickle=False)as t,np.load(B/(lab+'577.npz'),allow_pickle=False)as a:
   assert len(a.files)==750
   for q in reports:
    if q['lab']!=lab:continue
    k,m,j,s=[q[c]for c in ('key','model','j','seed')]
    km=float(ref[k]['km']);z=t[k];y=a['_'.join((k,m,j,s))]
    assert len(z)==2*len(y)-1 and np.isfinite(z).all()and np.isfinite(y).all()
    g,d=stats(z,km,50);p,r=stats(y,km,25);u,v=p.sum(0);du,dd=(p-g).sum(0)
    a1=max(abs(du),abs(dd));pr=y-z[::2]
    obs=dict(up=u,down=v,du=du,dd=dd,E=a1,pct=200*a1/g.sum(),rate=a1/km,bias=(du+dd)*.5,block=np.max(abs(p-g),axis=1).mean(),d3=r,d3e=r-d,profile=np.mean(abs(pr-np.median(pr))))
    errors.extend(abs(x-float(q[n]))for n,x in obs.items())
    dist=1000*abs(float(q['wgs3'])-float(ref[k]['wgs3']))
    assert abs(dist-float(q['distance']))<1.e-8
    for suffix,val in [('up',u),('dn',v)]:
     col=ref[k]['up_pub'if suffix=='up'else 'down_pub']
     if col:errors.append(abs(float(q['diff_'+suffix])-val+float(col)))
     else:assert q['diff_'+suffix]==''
    errors.extend([abs(float(q['diff_'+idx])-float(q['wgs'+idx])+float(ref[k]['km_pub']))for idx in ['2','3']])
    assert abs(u-v-y[-1]+y[0])<1e-6 and abs(float(ref[k]['sphere3'])*1000-d)<1e-6
    tab[lab,k,m,j,s]=np.array([a1,obs['block'],obs['profile'],dist])
 assert len(tab)==1500
 gates=read('新家族对照578.csv');assert len(gates)==90
 checks=[]
 for q in gates:
  lab,k,s=[q[n]for n in ('lab','key','seed')]
  c,b=q["arm"],q["control"]
  diff=np.stack([tab[lab,k,c,str(j),s]-tab[lab,k,b,str(j),s]for j in range(10)])
  av=diff.mean(0)
  for k,v in zip(('E','block','profile','distance'),av,strict=True):errors.append(abs(v-float(q[k])))
  wins=np.count_nonzero(diff[:,0]<-1.e-9)
  # Distinct folds can be exact ties. Use direct profile totals with reference summation order for true near ties.
  if np.any(abs(diff[:,0])<1.e-9):
   key=q['key']
   with np.load(B/'新家族参考578.npz',allow_pickle=False)as g,np.load(B/(lab+'577.npz'),allow_pickle=False)as f:
    def ud(y):
     u=np.diff(y);return np.array([np.maximum(u,0).sum(),np.maximum(-u,0).sum()])
    gold=ud(g[key])
    exact=np.array([[max(abs(ud(f[f'{key}_{model}_{j}_{s}'])-gold))for model in [c,b]]for j in range(10)])
    wins=int((exact[:,0]<exact[:,1]).sum())
    assert np.max(abs(exact[:,0]-exact[:,1]-diff[:,0]))<1.e-8
  assert wins==int(q['wins']),(lab,q,wins,diff[:,0])
  gate=wins>5 and max(av[1:])<=0
  assert gate==(q['passed']=='True')
  if lab=='JAXA'and c=='S':checks.append(gate)
 assert np.isfinite(errors).all()and max(errors)<1.e-6 and len(checks)==30 and all(checks)==rep['support'] and not rep['complete']
 print('578',len(tab),len(gates),max(errors),rep['support'])
if __name__=='__main__':main(sys.argv[1])
~~~~~

## 早期/采集接续-579/bundle579.py

同文位置 后期/bundle579.py

原文 SHA-256 cca8f154bf003f4c6529f9cb20eea119f05c374197876d7ec14ec7f30bd80d0d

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
 locked={"设计576.md":"4e9054625bd32bbe840b7558c238d4fdd49b0aef550a7a390f452c895580959b","space576.json":"a263c40f76327b0236b25f0a7d2e80914502d3beeb30c96296e63a013bbd133e","joint577.json":"a23c317373b42bc7d9af854d21703c2344cb472defecd35d22f453c292345211","新家族判定578.json":"a6d9fc09e75957fbb30882dcde4a1abf2ea4a0330f70c1b988f9165f31355dca","设计579.md":"c47da909702f4475b28203cdc330acda4ddb0a0fe9a9d2fd736d0c7b2217ea22","官网对照579.json":"98b5f8884b78e407475e1088d8071da0ae6123840bfea77476519c755a041ad3","路线核验574.json":"b38067996281f5dce56c1f8ce6f56b838101749b979a1f2790f732a9672ed8d0","路线核验562.json":"0bf45f49e6c6d8d764f630e4803007a474c6ac12ec96448e5217fa241aa535ec","new_ground_agent/line575/归档清单575.json":"b5e4627795ecc016b846664c1ad153b696ee34d2aca531e63acbdba068e256c6","new_ground_agent/拉脱维亚归档573.json":"be0760af41ac379cbd30983f496f264b5fa35b932118813ab3444ff74e75b1b7"}
 for k,h in locked.items():assert sha(W/k)==h
 names=set(locked)|set("""采集接续579.md bundle579.py at568.py 供给查询568.json at570b.py 供给查询570.json at571.py at572.py 奥地利需求572.json 奥地利响应247_at572a.jsonl job574c.py receipt574.py job562.py space576.py forward577.py register577.json grade578.py audit578.py compare579.py""".split())
 for f,root in [('new_ground_agent/line575/归档清单575.json',''),('new_ground_agent/拉脱维亚归档573.json','new_ground_agent')]:
  for k,h in json.loads((W/f).read_bytes())['files'].items():
   loc=Path(root)/k;assert sha(W/loc)==h and '..'not in loc.parts and not loc.is_absolute()
   names.add(loc.as_posix())
 for m in ('JAXA577.json','NASA577.json','新家族判定578.json'):
  names.add(m)
  for k,v in json.loads((W/m).read_bytes())['files'].items():
   assert sha(W/k)==v
   names.add(k)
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
 a=D/'接续清单579.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-579/compare579.py

同文位置 后期/compare579.py

原文 SHA-256 52fc854de925be4a2ba721bc0e2827dbaec03b1302e0dadd626af677f60384cb

~~~~~python
"""Published polylines remain in memory. No edits to a source or previous assessment."""
from space576 import *
from geo58 import G
from common87 import read
from pyproj import Transformer,network
network.set_network_enabled(False)
PROJ=Transformer.from_crs(4326,32618,always_xy=True)
def decode(s):
    numbers=[];v=b=0
    for x in s:
        k=ord(x)-63
        assert 0<=k<64 and b<=30
        v|=(k&31)<<b;b+=5
        if k<32:
            numbers.append(-(v//2)-1 if v&1 else v//2);v=b=0
    assert b==0 and len(numbers)%2==0
    return np.cumsum(np.array(numbers,dtype=np.int64).reshape(-1,2)[:,::-1],axis=0)
def encode(a):
    out=[]
    for s in np.diff(a[:,::-1],axis=0,prepend=np.zeros((1,2),dtype=np.int64)).ravel():
        k=2*int(s) if s>=0 else -2*int(s)-1
        while k>=32:out.append(chr(95+(k&31)));k>>=5
        out.append(chr(63+k))
    return ''.join(out)
def dist(a,b):return G.inv(a[:,0],a[:,1],b[:,0],b[:,1])[2]
def path(v):
    z=dist(v[:-1],v[1:]);n=np.maximum(1,np.ceil(z/9.).astype(int))
    b=np.r_[0,n.cumsum()];i=np.repeat(np.arange(len(n)),n)
    f=(np.arange(len(i))-b[i])/n[i]
    w=np.vstack([v[i]+np.diff(v,axis=0)[i]*f[:,None],v[-1]])
    q=np.column_stack(PROJ.transform(*w.T,errcheck=True))
    d=dist(w[:-1],w[1:]);assert max(d)<10
    return q,d,dict(count=len(v),meters=float(z.sum()),gap=int(z.argmax()),gap_m=float(max(z)),over200=int((z>200.).sum()))
def directed(q,d,t):
    # A segment closer than the nearest midpoint must have its own midpoint
    # inside the nearest distance plus the maximum half length of any segment.
    m=(t[1:]+t[:-1])/2;seg=np.diff(t,axis=0);r=np.linalg.norm(seg,axis=1).max()/2
    tree=cKDTree(m);probes=(q[:-1]+q[1:])/2
    val=tree.query(probes)[0]
    ds=np.zeros(len(probes))
    for i,candidates in enumerate(tree.query_ball_point(probes,val+r+1e-7)):
        x=probes[i]-t[candidates];v=seg[candidates]
        u=np.clip(np.sum(x*v,1)/np.maximum(1.e-30,np.sum(v*v,1)),0,1)
        ds[i]=np.linalg.norm(x-u[:,None]*v,axis=1).min()
    keep=ds>30.
    starts=np.flatnonzero(np.diff(np.r_[False,keep].astype(int))==1)
    ends=np.flatnonzero(np.diff(np.r_[keep,False].astype(int))==-1)+1
    chain=np.r_[0.,d.cumsum()]
    runs=[[float(chain[a]),float(chain[b])]for a,b in zip(starts,ends,strict=True)]
    return dict(p90_m=float(np.percentile(ds,90)),max_m=float(ds.max()),over30_m=float(d[keep].sum()),
                longest_m=max((y-x for x,y in runs),default=0.),runs=runs)
def run():
    assert sha(H/'设计579.md')=='c47da909702f4475b28203cdc330acda4ddb0a0fe9a9d2fd736d0c7b2217ea22'
    test='_p~iF~ps|U_ulLnnqC_mqNvxq`@'
    assert encode(decode(test))==test and tuple(decode(test)[0])==(-12020000,3850000)
    v=np.arange(201.);q=np.column_stack([v*4,v*0]);out=directed(q,np.full(200,4.),q+[0,40])
    assert out['longest_m']==800 and out['max_m']==40
    spec=load(H/'space576.json');assert sha(H/'space576.json')=='a263c40f76327b0236b25f0a7d2e80914502d3beeb30c96296e63a013bbd133e'
    rep=load(H/'新家族判定578.json');assert sha(H/'新家族判定578.json')=='a6d9fc09e75957fbb30882dcde4a1abf2ea4a0330f70c1b988f9165f31355dca'
    name='新家族测绘578.csv';assert sha(H/name)==rep['files'][name]
    data={}
    for row in read(H/name):
        k=row['key'];sample=spec['rows'][k]
        if sample['area']!='CA':continue
        gp,_,_,km=geometry(sample)
        pub=load(file(row['pub_asset'],row['pub_sha']))['官网地图字段']
        code=pub['track']['polyline'];a=decode(code);assert encode(a)==code
        xy=a/100000.
        assert np.all(np.floor(xy)==[-75,46])
        original,dl,g=path(gp);official,dt,t=path(xy)
        one=directed(original,dl,official);two=directed(official,dt,original)
        # Paired prefix only for different point counts. Route proximity is evaluated in both directions.
        n=min(len(xy),len(gp));err=np.max(abs(gp[:n]-xy[:n]),axis=1)
        match=err<=.000005000001
        ends=dist(gp[[0,-1]],xy[[0,-1]])
        i=g['gap'];gap=gp[i:i+2]
        nearest=[int(np.argmin(np.linalg.norm(xy-r,axis=1)))for r in gap]
        distgap=dist(xy[nearest],gap)
        delta=t['meters']-g['meters']
        residual=(float(row['km_pub'])-float(row['wgs3']))*1000
        assert residual>0
        risk=one['longest_m']>500 or two['longest_m']>500 or delta>=residual/2
        data[k]=dict(source=row['pub_sha'],file=sample['raw'],date=pub['webDate'],raw=g,poly=t,paired=n,matched=int(match.sum()),
                     identical=bool(len(xy)==len(gp)and match.all()),ends_m=ends.tolist(),gap_indices=nearest,gap_endpoint_error=distgap.tolist(),
                     raw_to_poly=one,poly_to_raw=two,delta_m=delta,residual_m=residual,risk=risk)
        print(k,g,t,n,match.sum(),nearest,distgap,delta,residual,one['longest_m'],two['longest_m'],risk)
    assert len(data)==2
    print(seal('官网对照579.json',dict(results=data,code=sha(H/'compare579.py'),prior=sha(H/'新家族判定578.json'),design=sha(H/'设计579.md'))))
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-579/forward577.py

同文位置 后期/forward577.py

原文 SHA-256 d274bd5cc835426ee7ce305f538b09f90cacbb644a3a073d05835bfb2fc98cd5

~~~~~python
"""Single-source CPU replay, IDs and seeds fixed. No ground samples or announced values."""
from space576 import *
from input224 import fetch224
from forward225 import prep225,predict224
from forward275 import prep275,E,LAB142,S141,totals66,tv224,T274
from forward368 import prep368
from forward402 import prep402,predict401
W401='d954d46c20c278631f91580ce8ea0c17c16d95e472708d7b99be029d289255e2'
from geo58 import axes,measures
import pyproj
pyproj.network.set_network_enabled(False)
assert 'torch'not in sys.modules
LOCK='a263c40f76327b0236b25f0a7d2e80914502d3beeb30c96296e63a013bbd133e'
R545='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
D563='c49ea3b43c56f4412d04aad47b0efebf9b3fb1304556cb4e4b74488530ab89e2'
def space():
    assert sha(OUT/'space576.json')==LOCK
    d=load(OUT/'space576.json')
    assert d['design']==sha(OUT/'设计576.md')==DES and sha(OUT/'space576.py')==d['code']
    assert d['space']==sha(H/'空间冻结140.json')==SPACE140 and d['extra']==sha(H/'扩域入选340.json')==EXT
    for f,h in (d['sources']|d['receipts']).items():assert sha(H/f)==h,f
    assert set(d['allowed'])==set(d['rows']) and len(d['rows'])==5
    return d
def register():
    d=space()
    assert T274=='f0b5bd9ea54e8b8c9cd515677e1661244f23fa8fe59a11a4b6e2ff6ca055d0f2'
    assert list(LAB142)==['JAXA','NASA']and list(S141)==[4231,4321,4379]
    src=['forward225.py','forward275.py','forward368.py','engine63.py','input224.py','plain224.py','profile66.py','geo58.py','distance40.py','forward402.py','predict401.py']
    reg=dict(space=LOCK,design=DES,seeds=S141,weights=[T274,R545,D563,W401],sources={k:sha(H/k)for k in src},
             script=sha(OUT/'forward577.py'),proj=pyproj.proj_version_str,
             eligible={k:v['legal']for k,v in d['allowed'].items()},methods=dict(T='224T',R='274R',D='367D',L='401L',S='401D'),training=False)
    return d,seal('register577.json',reg)
def branch(lab):
    assert lab in LAB142
    d,hreg=register()
    t,s=prep225(T274);r,c=prep275(R545);e,b=prep368(D563);w,k=prep402(W401)
    assert s==c==b==k and set(d['skip'])==set(load(H/'原位取样224.json')['missing'])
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
            vals=dict(T=first,R=E.correction63(x,h,first,km,r[j][f'274Rs{seed}']),
                      L=predict401(x,h,km,w[j]['L',seed],'L'),S=predict401(x,h,km,w[j]['D',seed],'D'))
            if 'D' in d['allowed'][key]['models']:vals['D']=E.correction63(x,h,first,km,e[j][f'367Ds{seed}'])
            return vals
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
    a=lab+'577.npz';b=lab+'577.csv'
    files={a:npz(a,prof),b:table(b,metrics)}
    rec=dict(reg=hreg,lab=lab,n=len(prof),files=files,inputs=nine,peak=max((x['max_reverse_m']for x in metrics),default=None))
    print(lab,len(prof),rec['peak'],seal(lab+'577.json',rec))
def join(left,right):
    d,hreg=register();joint={}
    for lab,pin in zip(LAB142,[left,right],strict=True):
        f=OUT/(lab+'577.json');assert sha(f)==pin
        a=load(f);assert a['lab']==lab and a['reg']==hreg
        for k,v in a['files'].items():assert sha(OUT/k)==v
        with np.load(OUT/(lab+'577.npz'),allow_pickle=False)as f:
            keys={f'{tag}_{m}_{j}_{s}'for tag,z in d['allowed'].items()for j in z['legal']for s in S141 for m in z['models']}
            assert set(f.files)==keys and len(keys)==a['n']
        joint[lab]=pin
    print('joint',seal('joint577.json',dict(reg=hreg,space=LOCK,parts=joint)))
if __name__=='__main__':
    if sys.argv[1]=='join':join(*sys.argv[2:])
    else:branch(sys.argv[1])
~~~~~

## 早期/采集接续-579/grade578.py

同文位置 后期/grade578.py

原文 SHA-256 7617ad8aaceaad7201abb29bcd7a94e869e4106909692ea0c9a379d772b39c58

~~~~~python
"""Ground join only after both single-source profiles are committed."""
from forward577 import *
from common87 import score87,direction,read
def terrain(d):
    from job574c import material, interp107, STAMP, PROJ
    from new_ground_agent.line575.ground575 import read575
    ca={v['version']:v for v in read575()}
    tab,tables,needed,resources=material()
    stock={x['路径']:x for x in index87('资源',158)}
    pub={x['版本ID']:x['资源路径']for x in index87('路线资源',158)if stock[x['资源路径']]['类别']=='官网摘录'}
    official_at=load(S.D.parent/'terrain-20261227-574.collect.json')
    assert sha(S.D.parent/'terrain-20261227-574.collect.json')==load(H/'路线核验574.json')['job']
    for tag,row in d['rows'].items():
        xy,dense,q,km=geometry(row)
        axis=axes(dense,km)
        if row['area']=='CA':
            e=ca.pop(row['sid']);assert np.array_equal(e['q'],q)
            y=e['z'];mask=e['gap_edges']
            assert len(y)==len(q) and mask.sum()==44
            path=pub[row['sid']];src=file(path,stock[path]['SHA256'])
            assert path.endswith('/官网摘录-'+row['key']+'.json')
            a=load(src)['官网地图字段'];v=a['track']
            info=dict(km_pub=float(v['distance'])/1000,up_pub=float(v['gainElevation']),down_pub=abs(float(v['lossElevation'])),hint=None,
                pub_asset=path,pub_sha=sha(src),gap_m=e['gap_length'],gap_n=int(mask.sum()))
        else:
            assert row['area']=='AT'
            lookup={Path(k).name:k for k in row['ground']}
            def look(v):
                path=lookup[v['path']];assert stock[path]['SHA256']==v['sha']==row['ground'][path]
                return file(path,v['sha'])
            pos=np.column_stack(PROJ.transform(*np.vstack([xy,q]).T,errcheck=True))
            z,touched,tiles=interp107(pos,tables,needed,look)
            assert set(touched)==set(lookup) and np.isfinite(z).all()
            y=lib.ref(z[len(xy):],80);mask=np.zeros(len(q)-1,dtype=bool)
            np.testing.assert_allclose(y,lib.ref(z[len(xy):][::-1],80)[::-1],rtol=0,atol=1.e-7)
            at,=[a for a in official_at["items"]if a['来源编号']==row['key']]
            dist,gain,hint={'vertical':(5.9,1080.,1080.),'sprint':(10.,None,310.),'team':(3.6,None,120.)}[tag]
            info=dict(km_pub=dist,up_pub=gain,down_pub=None,hint=hint,pub_asset=at['来源页'],pub_sha=load(H/'路线核验574.json')['job'],gap_m=0.,gap_n=0)
        def inside(line):
            dy=np.diff(line) if len(line)==len(y) else np.repeat(np.diff(line)/2,2)
            return direction(np.r_[0,np.cumsum(dy[mask])]) if mask.any() else np.zeros(2)
        yield tag,y,km,axis,info,inside
    assert not ca
def assess(joint):
    d,hreg=register()
    assert joint==sha(H/'joint577.json')
    lock=load(H/'joint577.json')
    assert lock['reg']==hreg and lock['space']==LOCK
    size=sum(3*len(x['models'])*len(x['legal']) for x in d['allowed'].values())
    assert size>0
    for lab in LAB142:
        k=lab+'577.json';assert sha(H/k)==lock['parts'][lab]
        r=load(H/k);assert r['reg']==hreg and r['n']==size and r['peak']<1.e-5
        for path,h in r['files'].items():assert sha(H/path)==h
    truth={};details=[];observed=[];decisions=[]
    for tag,y,km,axis,info,inside in terrain(d):
        truth[tag]=y
        up,dn=direction(y);v=measures(axis,y)
        gu,gd=inside(y)
        ref=dict(key=tag,level=lib.classify(km,y),n=len(y),up=up,down=dn,km=km,wgs2=v[1],sphere3=v[2],wgs3=v[3],gap_up=gu,gap_dn=gd,**info)
        observed.append(ref)
        print(tag,*(round(x,3)for x in [up,dn,*v,gu,gd]),flush=True)
        a=d['allowed'][tag]['legal'];arms=d['allowed'][tag]['models']
        for lab in LAB142:
            log={r['name']:r for r in read(H/(lab+'577.csv'))};assert len(log)==size
            with np.load(H/(lab+'577.npz'),allow_pickle=False)as z:
                assert set(z.files)==set(log)
                for seed in S141:
                    pool={}
                    for j in a:
                        for m in arms:
                            k=f'{tag}_{m}_{j}_{seed}';line=z[k];r=log[k]
                            s=score87(line,y,km);u=measures(axis,line);e=line-y[::2]
                            pu,pd=inside(line)
                            for field,val in zip(('up','down','sphere2','wgs2','sphere3','wgs3'),[s['up'],s['down'],*u],strict=True):
                                assert abs(float(r[field])-val)<1e-7
                            b=dict(**s,lab=lab,key=tag,name=k,seed=seed,j=j,model=m,profile=np.mean(abs(e-np.median(e))),wgs2=u[1],wgs3=u[3],distance=abs(u[3]-v[3])*1000,
                                   diff_up=None if info['up_pub']is None else s['up']-info['up_pub'],diff_dn=None if info['down_pub']is None else s['down']-info['down_pub'],
                                   diff_2=u[1]-info['km_pub'],diff_3=u[3]-info['km_pub'],gap_up=pu,gap_dn=pd)
                            details.append(b);pool[m,j]=b
                    for cand,ctrl in [('S','L'),('S','T'),('D','R')]:
                        if not a or cand not in arms:continue
                        wins=sum(int(pool[cand,j]['E']<pool[ctrl,j]['E'])for j in a)
                        delta={k:float(np.mean([pool[cand,j][k]-pool[ctrl,j][k]for j in a])) for k in ('E','block','profile','distance')}
                        gate=wins*2>len(a)and max(delta[k]for k in ('block','profile','distance'))<=0
                        decisions.append(dict(lab=lab,key=tag,seed=seed,arm=cand,control=ctrl,wins=wins,n=len(a),passed=gate,**delta))
    assert len(observed)==5 and len(details)==2*size
    files={k:table(k,x)for k,x in [('新家族测绘578.csv',observed),('新家族明细578.csv',details),('新家族对照578.csv',decisions)]}
    files['新家族参考578.npz']=npz('新家族参考578.npz',truth)
    main=[x['passed']for x in decisions if x['lab']=='JAXA' and x['arm']=='S']
    support=len(main)==30 and all(main)
    print(len(main),sum(main),support,seal('新家族判定578.json',dict(lock=joint,code=sha(H/'grade578.py'),files=files,support=support,complete=False)))
if __name__=='__main__':assess(sys.argv[1])
~~~~~

## 早期/采集接续-579/job562.py

同文位置 后期/job562.py

原文 SHA-256 26c34aa19c6bc819d5cb4f7bffd4d1b12bdfb997087698bcc6d7098b16b8502a

~~~~~python
from common87 import *
import json,hashlib,sys
PIN='ef3f128e905b646584e0fd3c92e1ce03f1c84ec2cb3b72e774aa9d10c5c532ba'
JOB=L/'terrain-20261227-562.collect.json'
def verify():
 a=H/'new_ground_agent';f=a/'加拿大双长线关联551.json'
 assert sha(f)==PIN and __debug__;m=load(f)
 assert m['base']==ROOT87 and m['grid_m']==1 and m['epsg']==3979 and m['datum']=='CGVD2013'
 for k,name in [('proof','加拿大核验551.json'),('code','joint551.py'),('index','加拿大关联复核551.json')]:assert m[k]==sha(a/name)
 assert m['project']=='QC-600018-23_DIF_Grand_Mtl_2018-1m'and m['totals']==dict(new=36,reused=12,unique=48,new_bytes=110774563,links=88,shared=40,shared_new=28)
 assert m['source']=='https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-lidar/QC-600018-23_DIF_Grand_Mtl_2018-1m-dtm.tif'
 return m
def main():
 m=verify()
 cls=index87('路线分类',157);sources=index87('路线来源',157)
 assoc=index87('路线资源',157)
 stock={v['路径']:v for v in index87('资源',157)}
 added={};existing=set();items=[];used=set();size=0
 for e in m['evidence']:
  sid=e['version'];c=m['coverage'][sid]
  r,=[v for v in cls if v['版本ID']==sid];s,=[v for v in sources if v['版本ID']==sid]
  f=S.locate(r['目标路径'])
  assert f.resolve()==f and f.is_relative_to(L/'数据/线路/赛事原版')
  assert e['raw']==r['SHA256']==c['raw']==sha(f)==s['路线摘要']and e['key']==s['来源编号']
  p,km=lib.points(f);assert abs(c['km']-km)<1.e-7 and not exclusion68(p).any()
  assert e['stations']==len(p)==c['station_valid']and e['all_points']==c['all_valid']and c['eligible']
  assert e['stations'] in (4457,7783)and c['family']=='Boréalys Mont-Tremblant by UTMB'
  assert abs(c['raw_gaps_over_200m'][0]['length_m']-429.5383)<1.e-4
  old={v['资源路径']for v in assoc if v['版本ID']==sid}
  assert not any(stock[k]['类别']=='独立测绘' for k in old)
  refs=[]
  for orig in e['evidence']:
   v=dict(orig);assert 'CGVD2013'in v['关联依据']
   if '资源路径'in v:
    path=v['资源路径'];a=stock[path];x=S.locate(path)
    assert x.resolve()==x and x.is_relative_to(L/'数据/其他数据源/独立测绘/加拿大/NRCan')and sha(x)==a['SHA256']==m['resources'][x.name]['sha']
    assert a['类别']=='独立测绘' and a['产品']=='HRDEM';existing.add(path)
   else:
    x=L/'待导入/采集任务'/v['文件']
    assert x.resolve()==x and x.parent==L/'待导入/采集任务/terrain-20261227-551'
    assert v['批次']==m['project'] and v['来源']==m['source']and sha(x)==v['SHA256']==m['resources'][x.name]['sha']
    path='其他数据源/独立测绘/加拿大/NRCan/HRDEM/'+m['project']+'/原件/'+x.name
    assert path not in stock
    if path in added:
     assert added[path]==v['SHA256'];v=dict(资源路径=path,关联依据=v['关联依据'])
    else:
     added[path]=v['SHA256'];size+=x.stat().st_size;v['文件']=x.relative_to(L).as_posix()
   assert (sid,path)not in used;used.add((sid,path));refs.append(v)
  item={k:r[k]for k in ['来源类型','路线ID','年份','年份依据','赛事或发布机构','组别或线路','运动类型','运动依据','国家或地区','SHA256']}
  assert s['来源页']and s['下载地址']
  item.update(已核对=True,来源编号=e['key'],文件=f.relative_to(L).as_posix(),来源页=s['来源页'],下载地址=s['下载地址'],独立测绘=refs)
  items.append(item)
 assert (len(items),len(existing),len(added),len(used),size)==(2,12,36,88,110774563)
 b=(json.dumps(dict(items=items),ensure_ascii=False,indent=1)+'\n').encode()
 h=hashlib.sha256(b).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[h,'--prepare'] and JOB.resolve()==JOB and not JOB.exists() and not(L/'待导入/写入.lock').exists()
  with JOB.open('xb')as dst:dst.write(b)
  assert sha(JOB)==h
 print(len(used),size,h)
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-579/job574c.py

同文位置 后期/job574c.py

原文 SHA-256 052321da4dc4a00bfd8380804ee6633643f6c881cf313e8f0f7080425de7fb6a

~~~~~python
"""Hochkönig original data and BEV native COG, limited to three verified linked files."""
from at572 import *
import hashlib,json,sys
from at570b import target397
from lxml import html
from urllib.parse import urlsplit
PIN572='1479550f944f4239cf80d8257531bda633314c575cea0d50d419e454952315fc'
LOG='f9b9db2d9affbb265d22ad16725b20f07afe90cfb4b33f4d52da6155984addb7'
JOB=S.D.parent/'terrain-20261227-574.collect.json'
items574=[
 ('hochkoenig_ultraks_vertical','Vertical Race','2026','GPX 内部版本名 HK Vertical V2_final_01062026 指向 2026，按原件版本年。官网 2027-06-04 仍提供此件。路径 /25/ 与 2025-10-23 为历史目录和导出时间，不推断赛事实际使用。','Dieser steile, technische Uphill-Trail','5,9 km Distanz 1080 hm Höhendifferenz','4. Juni 2027'),
 ('hochkoenig_ultraks_sprint','HK-SPRINT','2027','按官网当前同组赛程推定。链接含 /2026/，GPX 注明 Trace de Trail 制图，内部时间自 2025-05-22 起，均不能确定实际赛事届次。','Der HK Sprint bietet auf 10 km und 310 Hm Trailrunning pur','10,0 km Distanz 310 hm Höhendifferenz','5. Juni 2027'),
 ('hochkoenig_ultraks_team','Raiffeisen Team Trail','2027','文件内部无届次，按官网同组 2027 年赛事页推定。/25/ 目录不作年份依据。','Actionreicher 3er-Team Fun-Run in Maria Alm','3,6 km Distanz 120 hm Höhendifferenz','4. Juni 2027')]
def material():
 pin,tab,parts=plan()
 assert pin==PIN572 and sha(H/'奥地利响应247_at572a.jsonl')==LOG
 _,tables,needed,resources=bytes107()
 log=list(map(json.loads,(H/'奥地利响应247_at572a.jsonl').read_bytes().splitlines()))
 assert len(log)==len(parts)==16 and tab['nodata']==-9999
 for q,r in zip(parts,log,strict=True):
  assert [q[a]for a in ('sheet','lo','hi')]==[r[a]for a in ('sheet','lo','hi')]
  assert r['status']==206 and all(tab[a]==r[a]for a in ('etag','origin','sheet','size','file_id'))
  assert r['content']==f"bytes {q['lo']}-{q['hi']}/{tab['size']}"and r['path']==f"{STAMP}_{q['lo']}_{q['hi']}.bin"
  f=file(base(572),r['path']);assert sha(f)==r['sha'] and f.stat().st_size==q['size']
  assert set(j for j,b in boundaries247(f.read_bytes(),q,tab))==set(q['ids'])
  for t in q['ids']:
   assert (STAMP,t)not in needed
   needed[STAMP,t]=(q,r)
  resources[r['path']]=r
 return tab,tables,needed,resources
def job():
 L=S.D.parent
 assert JOB.resolve()==JOB and JOB.parent==L and L.name=='路线原料库'
 tab,tables,needed,resources=material()
 stock,seen=existing();rows=index87('路线来源',156)
 assert not {r['来源编号']for r in rows}&{s[0]for s in items574}
 paths={Path(v).stem:k for k,v in files().items()if v.endswith('.gpx')}
 cfg=load(H/'供给查询570.json')
 def lookup(r):
  k=r['path']
  if k in seen:return S.locate(seen[k]['路径'])
  return file(base(572),k)
 items=[];fresh={};audit=[]
 for i,(k,f,xy,q,km,pos)in enumerate(read571()):
  sid,title,year,why,sport,stat,day=items574[i];doc=cfg[k];link=paths[k]
  page=file(target397(570),doc['file']);assert sha(page)==doc['sha']
  g=html.fromstring(page.read_text('utf8'))
  text=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::footer or ancestor::nav)]')).split())
  assert all(v in text for v in [sport,stat,day])
  if i==2:
   assert 'Gemeinsam zum Ziel im Staffelformat'in text and 'Trailrunning Maria Alm'in g.xpath('//meta[@name="keywords"]/@content')[0]
   sport+=' / Gemeinsam zum Ziel im Staffelformat / 网页项目关键词 Trailrunning Maria Alm'
  evidence=dict(来源=doc['url'],页面摘要=doc['sha'],摘录=' / '.join([sport,stat,day]))
  vals,touched,used=interp107(pos,tables,needed,lookup)
  assert np.isfinite(vals).all()and used[STAMP]==load(H/'奥地利需求572.json')['who'][k]['tiles']
  refs=[]
  for name in sorted(touched):
   r=resources[name];assert sha(lookup(r))==r['sha']
   v=attachment107(r,seen)
   v['关联依据']+=' 同核全体原始轨迹点。'
   if '文件'in v:
    path='其他数据源/独立测绘/奥地利/BEV/ALS-DTM-1m/20250915/原件/'+name
    if path in fresh:
     assert fresh[path]==v['SHA256']
     v=dict(资源路径=path,关联依据=v['关联依据'])
    else:
     fresh[path]=v['SHA256'];v['文件']=lookup(r).relative_to(L).as_posix()
   refs.append(v)
  basis='同组官网原文 '+sport+'。'+('三人接力，按原件单条保存。'if i==2 else '')
  note='原链接文件名 '+Path(urlsplit(link).path).name+'。官网赛程 '+day+'，'+stat+'，未单列累计下降。页面与文件历史并存，未确认完赛线路。'+('Vertical 另载 1.080 m Anstieg。'if i==0 else 'hm 为官网标示高差，未明确等同累计爬升。')
  items.append(dict(来源类型='赛事原版',来源编号=sid,年份=year,年份依据=why,赛事或发布机构='Hochkönig Ultraks',组别或线路=title,国家或地区='奥地利',运动类型='越野跑',运动依据=basis,来源页=doc['url'],下载地址=link,文件=f.relative_to(L).as_posix(),SHA256=sha(f),已核对=True,证据=[evidence],补充证据=note,独立测绘=refs))
  audit.append(dict(id=sid,n=len(xy),stations=len(q),low=float(vals.min()),high=float(vals.max()),km=km,pieces=len(refs)))
 assert len(fresh)==16 and len(items)==3
 value=dict(items=items)
 b=(json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(b).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[digest,'--prepare']and not JOB.exists()and not(L/'待导入/写入.lock').exists()
  with JOB.open('xb')as dst:dst.write(b)
  assert sha(JOB)==digest
 print(audit,flush=True);print(digest)
if __name__=='__main__':job()
~~~~~

## 早期/采集接续-579/new_ground_agent/archive573.py

同文位置 后期/new_ground_agent/archive573.py

原文 SHA-256 40006269c7f9f06c84fd6b2d76885849469035854d89de76c8a8fd9ac2553ff0

~~~~~python
"""Archive metadata only, no network or raw writes."""
from pathlib import Path
import hashlib,json
N=Path(__file__).resolve().parent
ROOT=Path('<local-path>')
def hashfile(f):
 assert f.resolve()==f
 return hashlib.sha256(f.read_bytes()).hexdigest()
def verify():
 files={};materials={};stats={}
 for batch,logs,total in [(569,['公开目录回执569.jsonl','拉脱维亚目录回执569.jsonl'],5231018),
                         (573,['分幅目录回执573.jsonl','格网依据573.jsonl','公开格网回执573.jsonl','格网说明573.jsonl','原生点云头回执573.jsonl'],198782)]:
  base=ROOT/f'terrain-20261227-{batch}';assert base.resolve()==base
  names=set()
  for log in logs:
   for v in map(json.loads,(N/log).read_bytes().splitlines()):
    if 'file'not in v:continue
    f=base/v['file'];assert f.resolve()==f and f.parent==base and v['http']==200 and sha_ok(f,v)
    names.add(f.name)
    materials[f.relative_to(ROOT).as_posix()]=dict(sha=v['sha'],url=v.get('url',v.get('source')),size=f.stat().st_size,log=log)
  assert len(names)==5 and {f.name for f in base.iterdir()}==names
  assert sum(f.stat().st_size for f in base.iterdir())==total
  stats[str(batch)]=dict(n=len(names),size=total)
 for path in N.iterdir():
  if path.name=='拉脱维亚归档573.json' or not path.is_file()or path.suffix not in ('.py','.md','.json','.jsonl'):continue
  if path.stem.endswith(('569','573')):files[path.name]=hashfile(path)
 out=N/'拉脱维亚归档573.json';assert out.resolve()==out
 body=json.dumps(dict(stats=stats,files=files,materials=materials,eligible=0,collect=False),sort_keys=True,indent=1,ensure_ascii=False).encode('utf8')
 if not out.exists():
  with out.open('xb')as dst:dst.write(body)
 assert out.read_bytes()==body
 print('verified',len(files),len(materials),hashfile(out))
def sha_ok(f,row):
 return hashfile(f)==row['sha']and f.stat().st_size==row.get('size',row.get('bytes'))
if __name__=='__main__':verify()
~~~~~

## 早期/采集接续-579/new_ground_agent/catalog569.py

同文位置 后期/new_ground_agent/catalog569.py

原文 SHA-256 1732e50072704cbe20d4dbe388d5196c03f3db096c8f4d086cb46574edbc9799

~~~~~python
"""Fixed public government catalogue reads only. No trajectory, geographical grid or search coordinate."""
from pathlib import Path
import hashlib,json,time,sys,re,requests
from urllib.parse import urlsplit
from urllib import robotparser
from lxml import etree,html
N=Path(__file__).resolve().parent
ROOT=Path('<local-path>')
TARGET=ROOT/'待导入/采集任务/terrain-20261227-569'
PIN='14c9321e270fd6faffa2ea990e58c46385c2d5b2401fbfaedf3e34aceee667d1'
LOG=N/'公开目录回执569.jsonl'
ALLOWED={'www.lgia.gov.lv','data.gov.lv','dati.lgia.gov.lv','api.dane.gov.pl','mapy.geoportal.gov.pl','www.inegi.org.mx'}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def plan():
 f=N/'公开目录候选569.json';assert f.resolve()==f and sha(f)==PIN
 d=json.loads(f.read_bytes())
 assert Path(d['inbox'])==TARGET and ROOT.resolve()==ROOT and TARGET.resolve()==TARGET
 assert TARGET.parent.resolve()==TARGET.parent and TARGET.parent.is_dir()
 assert all((N/q).resolve()==N/q and sha(N/q)==h for q,h in d['scripts'].items())
 entries=d['entries'];assert len(entries)==7 and len({v['url']for v in entries})==7
 assert {urlsplit(t['url']).hostname for t in entries}==ALLOWED
 assert not TARGET.exists() and LOG.resolve()==LOG and not LOG.exists()
 for row in entries:
  u=urlsplit(row['url']);assert u.scheme=='https' and u.netloc==u.hostname
  assert re.fullmatch('[a-z_]{4,24}',row['id'])
 print('validated',len(entries),sha(N/'catalog569.py'),flush=True)
 return entries
def verify(data,code):
 if code in ('lv_catalog','pl_catalog'):
  d=json.loads(data);assert isinstance(d,dict) and 'error'not in d and d.get('success')is not False
  return 'json'
 if code=='pl_capabilities':
  assert b'<!DOCTYPE'not in data.upper()and b'<!ENTITY'not in data.upper()
  doc=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
  assert 'capabilities'in doc.tag.lower();return 'xml'
 doc=html.fromstring(data,parser=html.HTMLParser(no_network=True))
 title=' '.join(t.strip()for t in doc.xpath('//title/text()')).lower()
 assert not re.search(r'captcha|access denied|request blocked|verify you|sign in|just a moment|error 40|forbidden|not found',title)
 assert not doc.xpath('//input[@type="password"]')
 return 'html'
def collect(entries):
 forbidden=set();checked={};last=0.;sent=set()
 def fetch(url,cap,delay,record):
  nonlocal last
  assert url not in sent and urlsplit(url).hostname in ALLOWED
  sent.add(url);time.sleep(max(0,last+delay-time.monotonic()));last=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda r:r;h.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with h.get(url,allow_redirects=False,stream=True,timeout=(15,45))as resp:
    record['http']=resp.status_code
    record['mime']=resp.headers.get('Content-Type','').split(';')[0].lower()
    if resp.status_code!=200:return b''
    assert resp.headers.get('Content-Encoding','identity')=='identity'
    length=resp.headers.get('Content-Length')
    if length:assert 0<int(length)<=cap
    chunks=[]
    for chunk in resp.raw.stream(32768,decode_content=False):
     chunks.append(chunk);assert sum(map(len,chunks))<=cap and time.monotonic()-last<=150
    data=b''.join(chunks);assert 0<len(data)<=cap and (not length or len(data)==int(length))
    record['bytes']=len(data);record['sha']=hashlib.sha256(data).hexdigest()
    return data
 for row in entries:
  code=row['id'];url=row['url'];host=urlsplit(url).hostname
  info=dict(plan=PIN,script=sha(N/'catalog569.py'),id=code,source=url)
  try:
   if host in forbidden:info['stop']='previous-host-stop'
   else:
    if host not in checked:
     boturl='https://'+host+'/robots.txt'
     state={};info['robots']=state
     payload=fetch(boturl,512000,3.,state)
     assert state['http'] in (200,404)and b'<html'not in payload.lower()
     rules=robotparser.RobotFileParser();rules.parse(payload.decode('utf-8-sig',errors='replace').splitlines())
     rate=rules.request_rate('PublicTerrainResearch')
     delay=max(3.,rules.crawl_delay('PublicTerrainResearch')or 0.,(rate.seconds/rate.requests)if rate else 0.)
     checked[host]=(rules,delay)
    rules,delay=checked[host]
    assert rules.can_fetch('PublicTerrainResearch',url)
    info['delay']=delay
    data=fetch(url,5_000_000,delay,info)
    if info['http']!=200:
     info['stop']='http';forbidden.add(host)
    else:
     ext=verify(data,code);name='meta569_'+code+'.'+ext
     assert not any(TARGET.parent.glob('terrain-*/'+name))
     if not TARGET.exists():TARGET.mkdir(exist_ok=False)
     assert TARGET.resolve()==TARGET and not TARGET.is_junction()
     f=TARGET/name;assert f.resolve()==f and not f.exists() and f.parent==TARGET
     with f.open('xb')as out:out.write(data)
     assert sha(f)==info['sha'];info['file']=name
  except (requests.exceptions.RequestException,AssertionError,ValueError,OSError,etree.Error)as exc:
   info['stop']=type(exc).__name__;forbidden.add(host)
  assert LOG.resolve()==LOG and LOG.parent==N
  with LOG.open('a',encoding='utf8')as log:log.write(json.dumps(info,ensure_ascii=False)+'\n')
  print(code,info.get('http'),info.get('robots',{}).get('http'),info.get('stop','success'),info.get('bytes',0),flush=True)
 print('done',len(sent),sha(LOG))
if __name__=='__main__':
 e=plan()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[PIN,'--catalog']
  collect(e)
~~~~~

## 早期/采集接续-579/new_ground_agent/follow569.py

同文位置 后期/new_ground_agent/follow569.py

原文 SHA-256 17ff38b1289be7447b9e71842f03072c8d5ad703d895eb534bfee5d24a0f9c40

~~~~~python
"""Three linked public LĢIA metadata entries only. No raw point data."""
from catalog569 import *
from urllib.parse import urljoin
EVIDENCE=N/'公开目录回执569.jsonl'
EXTRA=N/'拉脱维亚目录计划569.json'
RESULT=N/'拉脱维亚目录回执569.jsonl'
GUIDE='3091100978a2c6adb10021f34549e4f04b59cfa7357e2710484e17308a96c40e'
def inspect():
 assert EVIDENCE.resolve()==EVIDENCE and sha(EVIDENCE)==GUIDE
 d={q['id']:q for q in map(json.loads,EVIDENCE.read_bytes().splitlines())}
 assert len(d)==7 and all(q['plan']==PIN for q in d.values())
 def doc(k):
  r=d[k];f=TARGET/r['file']
  assert r['http']==200 and f.resolve()==f and f.parent==TARGET and sha(f)==r['sha']
  return f
 y=json.loads(doc('lv_catalog').read_bytes())['result']['results']
 x,=[m for m in y if m['name']=='digitl-augstuma-modea-pamatdati']
 assert x['license_id']=='CC0-1.0'and all(v in x['notes']for v in ('LKS-92 TM','LAS-2000,5','4 p/m²','1,5 p/m²','2013.-2019.'))
 las=x['resources'][1]['url'];web=x['resources'][0]['url']
 assert las=='https://s3.storage.pub.lvdc.gov.lv/lgia-opendata/las/LGIA_OpenData_las_saites.txt'
 assert web=='https://www.lgia.gov.lv/lv/Digit%C4%81lais%20virsmas%20modelis'
 a=html.fromstring(doc('lv_products').read_text('utf8'))
 pdf,=set(urljoin(d['lv_products']['source'],m.get('href'))for m in a.xpath('//a[@href]')if 'Creative Commons Attiecinājums 4.0'in m.text_content())
 assert pdf=='https://www.lgia.gov.lv/sites/lgia/files/document/Atverto%20datu%20licence%20CC%20BY_0.pdf'
 entries=[dict(code=k,url=u,name='meta569_'+k+'.'+ext,limit=lim)for k,u,ext,lim in (('lv_index',las,'txt',16000000),('lv_product',web,'html',5000000),('lv_terms',pdf,'pdf',5000000))]
 details=dict(prior=GUIDE,method=sha(N/'follow569.py'),domain='Latvijas Ģeotelpiskās informācijas aģentūra',inbox=TARGET.name,items=entries,
  purpose='仅获取政府数据页已列出的 LAS 文件目录、官方产品说明、授权文件。国家文件目录上限 16 MB，另两项各 5 MB。保持 569 原定访问限制，不下载点云或栅格。')
 assert EXTRA.resolve()==EXTRA and TARGET.resolve()==TARGET and not TARGET.is_junction()
 if not EXTRA.exists():
  with EXTRA.open('x',encoding='utf8')as g:json.dump(details,g,ensure_ascii=False,indent=1)
 assert json.loads(EXTRA.read_bytes())==details
 print('plan',sha(EXTRA),flush=True)
 return entries
def get(rows):
 assert RESULT.resolve()==RESULT and not RESULT.exists()
 assert {v.name for v in TARGET.iterdir()}=={'meta569_lv_products.html','meta569_lv_catalog.json'}
 for rec in rows:assert not list(TARGET.parent.glob('terrain-*/'+rec['name']))
 last=0.;stopped=set();visited={}
 def once(u,limit,wait,item):
  nonlocal last
  assert urlsplit(u).scheme=='https'and urlsplit(u).netloc in ('s3.storage.pub.lvdc.gov.lv','www.lgia.gov.lv')
  time.sleep(max(0.,last+wait-time.monotonic()));last=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda r:r;h.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with h.get(u,allow_redirects=False,stream=True,timeout=(15,45))as r:
    item['http']=r.status_code;item['mime']=r.headers.get('Content-Type','').split(';')[0]
    if r.status_code!=200:return b''
    assert r.headers.get('Content-Encoding','identity')=='identity'
    total=r.headers.get('Content-Length')
    if total:item['declared']=int(total);assert 0<int(total)<=limit
    data=bytearray()
    for q in r.raw.stream(65536,decode_content=False):
     data.extend(q);assert len(data)<=limit and time.monotonic()-last<=240.
     if len(data)%1048576==0:print('bytes',len(data),flush=True)
    assert data and (total is None or len(data)==int(total))
    item['size']=len(data);item['sha']=hashlib.sha256(data).hexdigest()
    return bytes(data)
 for row in rows:
  u=row['url'];host=urlsplit(u).netloc;code=row['code'];item=dict(plan=sha(EXTRA),code=code,url=u)
  if host in stopped:item['stop']='prior-host-stop'
  else:
   try:
    if host not in visited:
     state={};item['robots']=state
     rule=once('https://'+host+'/robots.txt',512000,3.,state)
     assert state['http']in(200,404)and b'<html'not in rule.lower()
     bot=robotparser.RobotFileParser();bot.parse(rule.decode('utf-8-sig',errors='replace').splitlines())
     rate=bot.request_rate('PublicTerrainResearch');delay=max(3.,bot.crawl_delay('PublicTerrainResearch')or 0.,rate.seconds/rate.requests if rate else 0.)
     visited[host]=bot,delay
    bot,delay=visited[host]
    if not bot.can_fetch('PublicTerrainResearch',u):item['stop']='robots-denied';stopped.add(host)
    else:
     data=once(u,row['limit'],delay,item)
     if item['http']!=200:item['stop']='http';stopped.add(host)
     else:
      if code=='lv_terms':assert data.startswith(b'%PDF-')and b'%%EOF'in data[-2048:]
      elif code=='lv_product':assert verify(data,code)=='html'
      else:
       assert b'<html'not in data.lower()and b'.las'in data.lower().replace(b'.laz',b'.las') and b'https://'in data.lower()
      path=TARGET/row['name'];assert path.resolve()==path and path.parent==TARGET and not path.exists()
      with path.open('xb')as g:g.write(data)
      assert sha(path)==item['sha'];item['file']=path.name
   except (requests.exceptions.RequestException,ValueError,OSError,AssertionError,etree.Error)as exc:
    stopped.add(host);item['stop']=type(exc).__name__
  with RESULT.open('a',encoding='utf8')as g:g.write(json.dumps(item,ensure_ascii=False)+'\n')
  print(code,item.get('http'),item.get('size'),item.get('stop','success'),flush=True)
 print('receipts',sha(RESULT),flush=True)
if __name__=='__main__':
 rows=inspect()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[sha(EXTRA),'--metadata']
  get(rows)
~~~~~

## 早期/采集接续-579/new_ground_agent/headers573.py

同文位置 后期/new_ground_agent/headers573.py

原文 SHA-256 e90b8091603666119a30b05f113f055bba1036dd5e2185c346d85dd4d9d055fe

~~~~~python
"""HEAD and confirmed <=4096-byte file fronts only, never a complete LAS download."""
from sheets573 import *
import struct
HPIN='14be99d000ef6ba7d9d54bfb5d2a6aada94792f777bb514e9a4e053385ebe808'
HL=N/'原生点云头回执573.jsonl'
def items():
 assert LVPLAN.resolve()==LVPLAN and sha(LVPLAN)==HPIN
 plan=json.loads(LVPLAN.read_bytes());assert plan['script']==sha(N/'sheets573.py')and plan['prior']==SOURCE
 rows=plan['items'];links=idx();assert len(rows)==len({r['url']for r in rows})==5
 known={v['来源']for v in index87('资源',155)if v['类别']=='独立测绘'}
 for t in rows:
  key=t['code'];u=t['url'];assert links[key]==u and u not in known
  assert u==PUB+'las/'+key[:4]+'/'+key+'.las'
  assert not list(RAW.parent.glob('terrain-*/'+key+'.las*'))
 assert HL.resolve()==HL and not HL.exists()
 return rows
def fetch(rows):
 cl=Reader573()
 for t in rows:
  url=t['url'];k=t['code'];rec=dict(code=k,url=url,pin=HPIN,method=sha(N/'headers573.py'))
  try:
   gap=cl.rules(url,rec);header={};rec['header']=header
   cl.call('HEAD',url,header,4096,gap)
   assert header['http']==200 and 'Content-Length'in header
   length=int(header['Content-Length']);assert length>4096 and header.get('Accept-Ranges','bytes')=='bytes'
   assert 'ETag' in header and header['ETag'].startswith('"')
   args={'Range':'bytes=0-4095','If-Match':header['ETag']}
   data=cl.call('GET',url,rec,4096,gap,args)
   assert rec['http']==206 and rec['ETag']==header['ETag']and rec.get('Last-Modified')==header.get('Last-Modified')
   assert rec['Content-Range']==f'bytes 0-4095/{length}'and len(data)==4096 and data[:4]==b'LASF'
   x1,x0,y1,y0=struct.unpack_from('<4d',data,179)
   i,j=t['projected_cell_km'];assert i*1000-2<=x0<x1<=(i+1)*1000+2 and j*1000-2<=y0<y1<=(j+1)*1000+2
   rec['bbox_checked']=True
   store573(k+'.las.bytes-0-4095',data,rec)
  except (requests.exceptions.RequestException,OSError,ValueError,AssertionError,KeyError)as exc:rec['stop']=type(exc).__name__
  with HL.open('a',encoding='utf8')as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
  print(k,rec.get('header',{}).get('http'),rec.get('header',{}).get('Content-Length'),rec.get('http'),rec.get('stop','verified'),flush=True)
  if 'stop'in rec:break
 print(sha(HL))
if __name__=='__main__':
 r=items();print(len(r),sha(N/'headers573.py'),flush=True)
 if sys.argv[1:]==[HPIN,'--fetch']:fetch(r)
~~~~~

## 早期/采集接续-579/new_ground_agent/joint551.py

同文位置 后期/new_ground_agent/joint551.py

原文 SHA-256 4de1c49c8ff654003085a09fbddde2304d0efe08155b6d283114c2ec726d9b76

~~~~~python
"""Frozen, read-only union of the two Canadian long-course resource associations. No collect."""
from verify551 import *
from scipy.spatial import cKDTree
from windows68 import cart
from collections import defaultdict
def audit():
 check_file(N,'verify551.py','031f65fd8e068b589ae159e4efda73061277e97177122fb6d2d62a19f0963750')
 check_file(N,'assoc551.py','dd4d1529dc0961bb736e96ec5f5908a66acb11551259fe2299887b9d84f5b621')
 manifest=load(N/'加拿大核验551.json');doc=load(N/'加拿大关联复核551.json');prior,files=check_prior()
 assert manifest['receipts']==sha(N/LOG)and manifest['blocks']==BLOCK and manifest['old']==LOCK
 assert doc['source']==SHA and doc['version']==ETAG and doc['prior']==LOCK
 assert all(sha(N/n)==h for n,h in manifest['scripts'].items())
 part=load(check_file(N,'加拿大Tremblante关联551.json','d679c40828cc81cec8d748e992b123d6a2e16863cf3fda16256a277f1adb7407'))
 short=load(check_file(N,'加拿大既有5K关联551.json','e6025d1f66a64b97e562171027a7f950d33edcd98620c2cb035836caa5cbcda8'))
 assert all(r in doc['evidence'] for r in part['evidence']+short['evidence'])
 ids={'accb53614995f7ca1baa-01','cfa7a40fd6208e79fc8a-01'}
 desc=[v for v in doc['evidence']if v['version']in ids]
 refs={v['sid']:v for v in manifest['reports']if v['sid']in ids}
 assert len(desc)==len(refs)==2 and all(v['eligible'] for v in refs.values())
 got=entries();assert len(got)==36 and len({v['sha']for v in got.values()})==36
 source={};mapping=defaultdict(list);paths={};tables,parts=blockplan(prior,files)
 linked=set()
 # Validate both the content identifiers and the unique original byte intervals.
 for rec in desc:
  k=rec['version'];r=refs[k];assert rec['raw']==r['raw']
  assert all(r[j]==0 for j in ('full_missing','full_nodata','unavailable','nodata'))
  assert len(rec['tiles'])==r['tiles_found']==r['required_tiles']
  assert rec['stations']==r['station_valid']==r['stations'] and r['all_valid']==rec['all_points']==r['all_points']
  assert len(rec['evidence'])==r['links']
  per=set()
  for v in rec['evidence']:
   if '资源路径'in v:
    name=Path(v['资源路径']).name;meta=prior['existing'][name];h=meta['SHA256']
    assert meta['路径']==v['资源路径'] and sha(S.locate(v['资源路径']))==h
    obj=dict(kind='reused',path=v['资源路径'],sha=h,bytes=meta['字节数'])
   else:
    name=Path(v['文件']).name;m=got[name];h=m['sha'];assert v['SHA256']==h
    assert v['文件']==DEST.name+'/'+name and v['来源']==URL and v['批次']==KEY
    assert v['地区']=='加拿大'and v['产品']=='HRDEM'and v['发布机构']=='NRCan'
    obj=dict(kind='new',path=v['文件'],sha=h,bytes=m['length'],lo=m['lo'],hi=m['hi'])
   assert name not in per and obj==source.setdefault(name,obj)
   assert paths.setdefault(h,name)==name
   per.add(name);mapping[name].append(k)
  assert per==set(r['resources'])
  rec['unique_names']=sorted(per)
  linked.update(per)
 assert set(got)<=linked
 for name,x in source.items():x['versions']=sorted(mapping[name])
 spans=sorted((r['lo'],r['hi'])for r in got.values())
 assert all(l[1]<r[0]for l,r in zip(spans,spans[1:]))
 for obj in prior['existing'].values():
  if '字节起点'not in obj:continue
  a=obj['字节起点'];b=a+obj['字节长度']-1
  assert not any(lo<=b and hi>=a for lo,hi in spans)
 assert len({i for v in parts for i in v['ids']})==109
 # Additional same-family geometry evidence. No station coordinates leave memory.
 q={};gaps={}
 for row,p0,full in get_lines():
  sid=row['sid']
  if sid not in refs:continue
  r=refs[sid];assert row['raw']==r['raw']
  q[sid]=cart(p0)
  raw=full[:row['vertices']]
  s=lib.single.dist(raw);lengths=np.diff(s);idx=np.flatnonzero(lengths>200.)
  r['raw_gaps_over_200m']=[dict(start_m=float(s[i]),length_m=float(lengths[i]))for i in idx]
  r['consecutive_distance_below_1e_6m']=int((lengths<1e-6).sum())
  gaps[sid]={tuple(raw[i:i+2].reshape(-1))for i in idx}
 for sid,r in refs.items():
  other,=ids-{sid};near=cKDTree(q[other]).query(q[sid])[0]
  r['within_50m_of_other_stations']=int(np.sum(near<=50))
  r['within_50m_fraction']=float(np.mean(near<=50))
  r['identical_directed_gaps_over_200m']=len(gaps[sid]&gaps[other])
  r['family']='Boréalys Mont-Tremblant by UTMB'
 k=next(iter(got.values()))
 totals=dict(new=len(got),reused=len(source)-len(got),unique=len(source),new_bytes=sum(v['length']for v in got.values()),links=sum(map(len,mapping.values())),
             shared=sum(len(a)==2 for a in mapping.values()),shared_new=sum(len(a)==2 and name in got for name,a in mapping.items()))
 print(totals)
 result=dict(notes='仅作两条长线关联证据。旧材料引用资源路径，新文件相对于 待导入/采集任务。共同区间仅保留一件，按两条路线分别引用。两线为同一赛事家族。',base=ROOT87,stage=manifest['stage'],
             source=URL,project=KEY,issuer='Natural Resources Canada',terms=manifest['terms'],notice=manifest['notice'],
             epsg=3979,datum='CGVD2013',grid_m=1,etag=ETAG,size=k['size'],last_modified=k['modified'],
             catalog=SHA,receipts=sha(N/LOG),proof=sha(N/'加拿大核验551.json'),index=sha(N/'加拿大关联复核551.json'),
             code=sha(N/'joint551.py'),totals=totals,resources=source,coverage=refs,evidence=desc)
 print('fingerprint',store('加拿大双长线关联551.json',result))
if __name__=='__main__':audit()
~~~~~

## 早期/采集接续-579/new_ground_agent/line575/audit575.py

同文位置 后期/new_ground_agent/line575/audit575.py

原文 SHA-256 8015848e76aa9fc88d363993f6b54438acad7958dd1349601d0e0c3c72ec225d

~~~~~python
"""CPU-only consistency audit of 575. No prediction, model, user, holdout, network or raw writes."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
import ground575 as g
D=Path(__file__).resolve().parent;P=D.parent.parent
def existing_deps():
 try:import pyproj
 except ModuleNotFoundError:
  deps=P.parent/'terrain-china/deps'
  if deps.is_dir()and deps.resolve()==deps:sys.path.append(str(deps))
  import pyproj
 return pyproj
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(root=g.DEFAULT):
 pyproj=existing_deps()
 source=g._data;calls=[]
 def record(f,h):
  calls.append(f);return source(f,h)
 g._data=record
 try:
  seed=g.geometry575(root)
  assert len(calls)==3 and [f.suffix for f in calls]==['.json','.gpx','.gpx']
  assert calls[0].name=='原版站列575.json'and all('z'not in a for a in seed)
  calls.clear()
  out=g.read575(root)
 finally:g._data=source
 assert len(out)==2
 actual=[f for f in calls if f.suffix not in ('.gpx','.json')]
 assert len(actual)==len(set(actual))==48 and sum(f.suffix=='.tile'for f in actual)==8 and sum(f.suffix=='.bin'for f in actual)==36
 assert all(f.resolve()==f for f in actual)
 try:source(D/'原版站列575.json','0'*64)
 except ValueError:pass
 else:raise AssertionError('failed digest must reject')
 try:g._sample(np.array([[-74.,46.]]),(0.,0.,2,2),{},[])
 except ValueError:pass
 else:raise AssertionError('missing terrain must reject')
 impulse=np.zeros(31);impulse[15]=1.
 np.testing.assert_allclose(g._smooth80(impulse)[11:20],np.array([1,2,3,4,5,4,3,2,1])/25.,atol=2e-16,rtol=0.)
 sig=json.loads((D/'测绘签名575.json').read_bytes())
 summaries={}
 for info,r in zip(seed,out,strict=True):
  for k in info:
   if isinstance(info[k],np.ndarray):
    assert not info[k].flags.writeable and not r[k].flags.writeable
    np.testing.assert_array_equal(info[k],r[k])
   else:assert info[k]==r[k]
  sid=r['version'];z=r['z'];q=r['q'];km=r['km'];pair=np.diff(z)
  assert not z.flags.writeable and z.shape==(len(q),)and np.isfinite(z).all()
  assert g.array_sha(z)==sig['samples'][sid]['z_sha']and r['span']==80 and r['tiles']==sig['samples'][sid]['tiles']
  assert len(q)==2*len(r['p'])-1 and np.array_equal(q[::2],r['p'])
  assert np.isclose(np.ptp(r['station_m']),km*1000,atol=1e-8,rtol=0)
  i,j=np.flatnonzero(r['gap_edges'])[[0,-1]]
  assert i<j and r['gap_mask'][i+1:j+1].all()
  pos=pair.clip(min=0.).sum();neg=(-pair).clip(min=0.).sum()
  assert abs((pos-neg)-(z[-1]-z[0]))<1e-8
  assert abs(np.hypot(pair,km*1000/len(pair)).sum()-np.hypot(pair[::-1],km*1000/len(pair)).sum())<1.e-7
  summaries[sid]=dict(tiles=r['tiles'],n=len(q),n20=len(r['p']),vertices=len(r['xy']),gap_edge=r['gap_edge'],gap_stations=int(r['gap_mask'].sum()),crossing_edges=int(r['gap_edges'].sum()),z_sha=g.array_sha(z))
 assert out[0]['family']==out[1]['family']
 v,w=[r['xy'][r['gap_edge']:r['gap_edge']+2]for r in out]
 np.testing.assert_array_equal(v,w)
 print('valid',len(seed),len(actual),len(set(actual)),pyproj.__version__)
 print(json.dumps(summaries,ensure_ascii=False))
 return summaries
if __name__=='__main__':
 assert __debug__ and len(sys.argv)<=2
 check(Path(sys.argv[1]).resolve()if len(sys.argv)>1 else g.DEFAULT)
~~~~~

## 早期/采集接续-579/new_ground_agent/line575/freeze575.py

同文位置 后期/new_ground_agent/line575/freeze575.py

原文 SHA-256 9d4ecacaa49fcd73e2a2c7b63ed602ef421ef2ee2038505aa8190216dda270e9

~~~~~python
"""Development-only freeze. Use original 551 sampling and the research lib.ref(y,80). No model imports."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from verify551 import (L,N,PLAN,BLOCK,LOCK,KEY,URL,ETAG,check_file,check_prior,lib,S,sha,load,index87,xml,np,exclusion68,
                      entries,blockplan,payload,catalog,native,required,pixels,recheck)
JOINT='ef3f128e905b646584e0fd3c92e1ce03f1c84ec2cb3b72e774aa9d10c5c532ba'
def digest(x):return hashlib.sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()
def write575(fn,d):
 f=D/fn;assert f.resolve()==f and f.parent==D
 body=(json.dumps(d,indent=1,ensure_ascii=False,allow_nan=False)+'\n').encode('utf8')
 if not f.exists():
  with f.open('xb')as out:out.write(body)
 assert f.read_bytes()==body
 print(fn,sha(f))
def freeze():
 assert __debug__ and D.parent==N and D.name=='line575'
 joint=load(check_file(N,'加拿大双长线关联551.json',JOINT))
 assert joint['source']==URL and joint['project']==KEY and joint['etag']==ETAG
 assert sha(N/'verify551.py')=='031f65fd8e068b589ae159e4efda73061277e97177122fb6d2d62a19f0963750'
 plan,files=check_prior();full=entries();table,parts=blockplan(plan,files)
 assert load(check_file(N,PLAN,BLOCK))['parts']==parts
 production=catalog()[KEY];ids={t['version']for t in joint['evidence']}
 rows={r['版本ID']:r for r in index87('路线分类',150)if r['版本ID']in ids}
 assert len(ids)==len(rows)==2 and len(full)==36
 needed=set().union(*(t['tiles']for t in joint['evidence']))
 assert len(needed)==117
 cache={i:native(files[f'{i}.tile'].read_bytes())for i in needed if f'{i}.tile'in files}
 assert len(cache)==8
 for part in parts:
  for i,body in payload(part,table):
   assert i in needed and i not in cache
   cache[i]=native(body)
 assert set(cache)==needed
 methods={'joint':JOINT,'parts':BLOCK,'prior':LOCK,'lib':sha(Path(lib.__file__)),'single':sha(Path(lib.single.__file__)),
          'verification':sha(N/'verify551.py'),'code':sha(D/'freeze575.py'),'design':sha(D/'设计575.md')}
 paths=[];profiles={}
 for rec in joint['evidence']:
  sid=rec['version'];row=rows[sid];old=joint['coverage'][sid];f=S.locate(row['目标路径'])
  assert f.resolve()==f and f.is_relative_to(L/'数据/线路/赛事原版')and sha(f)==row['SHA256']==rec['raw']==old['raw']
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(resolve_entities=False,no_network=True))
  seg,=tree.findall('.//{*}trkseg');assert not tree.findall('.//{*}rte')
  v=np.array([(float(t.get('lon')),float(t.get('lat')))for t in seg.findall('{*}trkpt')])
  q,km=lib.points(f);dense,=lib.single.segments(f)
  assert km==old['km']and len(q)==old['stations']and len(v)==old['vertices']
  xyz=np.vstack([v,q,dense]);assert len(xyz)==old['all_points']and not exclusion68(xyz).any()
  def read_ground(p):
   a,proj=pixels(production,p);assert proj==plan['projection']and required(a)==rec['tiles']
   h,ok,read=recheck(a,cache);assert ok.all()and read.all()
   return h
  allg=read_ground(xyz);h=read_ground(q);assert np.array_equal(h,allg[len(v):len(v)+len(q)])
  z=lib.ref(h,80);assert len(h)==len(z)and np.isfinite(z).all()
  d=lib.single.dist(v);dd=np.diff(d);index,=np.flatnonzero(dd>200.)
  assert old['identical_directed_gaps_over_200m']==1 and old['maxgap']==dd[index]
  positions=np.linspace(0.,lib.single.dist(dense)[-1],len(q))
  paths.append(dict(version=sid,key=rec['key'],title=old['title'],family=old['family'],raw=old['raw'],file=f.relative_to(L).as_posix(),km=km,
            vertices=len(v),stations=len(q),densified=len(dense),vertex_sha=digest(v),q_sha=digest(q),dense_sha=digest(dense),chainage_sha=digest(positions),
            gap_edge=int(index),gap_offset=float(d[index]),gap_length=float(dd[index]),edge_sha=digest(v[index:index+2])))
  profiles[sid]=dict(ground_sha=digest(h),z_sha=digest(z),all_ground_sha=digest(allg),all_points=len(xyz),tiles=len(rec['tiles']))
  print(rec['key'],len(q),len(xyz),len(rec['tiles']))
 assert paths[0]['edge_sha']==paths[1]['edge_sha']
 write575('原版站列575.json',dict(stage=150,paths=paths))
 write575('测绘签名575.json',dict(provenance=methods,samples=profiles,span=80,epsg=3979,datum='CGVD2013'))
if __name__=='__main__':freeze()
~~~~~

## 早期/采集接续-579/new_ground_agent/line575/ground575.py

同文位置 后期/new_ground_agent/line575/ground575.py

原文 SHA-256 10adf94b729a8eea15ff343acd46c486665feb8d03ce63fb84eae29010c7627f

~~~~~python
"""Two public Boréalys lines. geometry575() is label-free. read575() returns the unique 80 m DTM target.
Never calls any network, model or RouteKit writer. Standalone replay uses numpy, Pillow and pyproj.
"""
from pathlib import Path
import hashlib,io,json,struct
from xml.etree import ElementTree as ET
import numpy as np

HERE=Path(__file__).resolve().parent
DEFAULT=Path('<local-path>')
QPIN='5e808b0ac5789beb7ce29734a7e1385a91469904678ba0fea0228f6352f372f4'
ZPIN='7984966ad7475deede2a2f3f4d1ec16f3b9568431fc343609c4f0d84fb1bd219'
SOURCES=('加拿大双长线关联551.json','加拿大分块551.json','加拿大区间计划551.json')
PROJECT='QC-600018-23_DIF_Grand_Mtl_2018-1m'
def _require(ok,detail):
 if not ok:raise ValueError('575 '+str(detail))
def _digest(data):return hashlib.sha256(data).hexdigest()
def array_sha(a):return _digest(np.ascontiguousarray(a,dtype='<f8').tobytes())
def _data(path,h):
 _require(path.is_absolute()and path.resolve()==path and path.is_file(),path)
 b=path.read_bytes();_require(_digest(b)==h,path)
 return b
def _doc(path,h):return json.loads(_data(path,h))
def _fixed(a):a.flags.writeable=False;return a
def _dist(xy):
 lon,lat=np.radians(xy.T)
 return np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[1:])*np.cos(lat[:-1])*np.sin(np.diff(lon)/2)**2)))]
def _geom(root):
 # Independent numerical replay. Freeze derived from the project's original functions.
 _require(root.resolve()==root and root.is_dir(),root)
 rows=_doc(HERE/'原版站列575.json',QPIN)['paths'];_require(len(rows)==2,'route count')
 ret=[]
 for r in rows:
  f=root/r['file']
  _require(f.is_relative_to(root/'数据/线路/赛事原版'),'public GPX')
  body=_data(f,r['raw']);_require(b'<!DOCTYPE'not in body.upper(),'doctype')
  doc=ET.fromstring(body);seg,=doc.findall('.//{*}trkseg')
  _require(not doc.findall('.//{*}rte'),'unexpected rte')
  xy=np.array([(float(t.attrib['lon']),float(t.attrib['lat']))for t in seg.findall('{*}trkpt')])
  _require(len(xy)==r['vertices'] and array_sha(xy)==r['vertex_sha'] and np.all(np.floor(xy)==[-75,46]),'vertices')
  d=_dist(xy);dd=np.diff(d);g,=np.flatnonzero(dd>200.)
  _require(g==r['gap_edge']and dd[g]==r['gap_length'] and array_sha(xy[g:g+2])==r['edge_sha'],'gap')
  counts=np.maximum(1,np.ceil(dd/10.).astype(int))
  i=np.repeat(np.arange(len(counts)),counts);t=(np.arange(len(i))-np.repeat(np.cumsum(counts)-counts,counts))/counts[i]
  dense=np.vstack([xy[:-1][i]+np.diff(xy,axis=0)[i]*t[:,None],xy[-1]])
  _require(len(dense)==r['densified']and array_sha(dense)==r['dense_sha'],'densified')
  s=_dist(dense);chain=np.linspace(0,s[-1],2*round(s[-1]/20)+1)
  q=np.stack([np.interp(chain,s,v)for v in dense.T],axis=1)
  _require(s[-1]/1000.==r['km']and array_sha(chain)==r['chainage_sha'] and array_sha(q)==r['q_sha'],'stations')
  # Masks mark unsupported physical geometry. Do not cut these observations from the denominator.
  starts=np.r_[0,np.cumsum(counts)];left,right=s[starts[g]],s[starts[g+1]]
  gap=(chain>=left)&(chain<=right);edges=(chain[1:]>left)&(chain[:-1]<right)
  _require(len(q)==r['stations'] and len(q)==2*len(q[::2])-1 and gap.any(),'spacing')
  ret.append((dict(r,file=str(f),xy=_fixed(xy),q=_fixed(q),p=_fixed(q[::2]),station_m=_fixed(chain),
              gap_mask=_fixed(gap),gap_edges=_fixed(edges)),dense))
 _require(rows[0]['edge_sha']==rows[1]['edge_sha'],'shared gap')
 return ret
def geometry575(root=DEFAULT):
 """List of two dicts. xy is original lon/lat. q is the study station chain, p=q[::2]. No DTM IO."""
 return [r for r,_ in _geom(Path(root))]
def _native(payload):
 from PIL import Image
 # Wrap the immutable LZW payload as a one-strip TIFF entirely in memory.
 tags=[(256,4,512),(257,4,512),(258,3,32),(259,3,5),(262,3,1),(273,4,0),(277,3,1),(278,4,512),(279,4,len(payload)),(284,3,1),(317,3,1),(339,3,3)]
 off=14+12*len(tags)
 head=b'II'+struct.pack('<HIH',42,8,len(tags))+b''.join(struct.pack('<HHII',k,t,1,off if k==273 else v)for k,t,v in tags)+bytes(4)
 with Image.open(io.BytesIO(head+payload))as im:
  _require(im.size==(512,512)and im.mode=='F','block format')
  return np.array(im)
def _where(root,joint,name):
 # Prefer a staged or formal resource with matching fixed identity, then the original 551 deposit.
 r=joint['resources'][name]
 if r['kind']=='reused':return root/'数据'/r['path']
 rel=Path('其他数据源/独立测绘/加拿大/NRCan/HRDEM')/PROJECT/'原件'/name
 ordered=[root/'数据'/rel]
 stage=root/'待导入/暂存'/joint['base']
 if stage.is_dir():
  _require(stage.resolve()==stage,stage)
  ordered.extend(f/'变更'/rel for f in sorted(stage.iterdir(),reverse=True)if f.name.isnumeric())
 ordered.append(root/'待导入/采集任务'/r['path'])
 f=next((f for f in ordered if f.is_file()),None)
 _require(f is not None and f.name==name and f.is_relative_to(root),name)
 return f
def _tiles(root,joint,parts,prior):
 _require(joint['project']==PROJECT and joint['epsg']==3979 and joint['grid_m']==1 and joint['datum']=='CGVD2013','product')
 _require(parts['source']==joint['source']==prior['source'] and parts['etag']==joint['etag']==prior['etag'],'version')
 docs=joint['resources'];_require(len(docs)==48,'unique source count')
 needed=set().union(*(r['tiles']for r in joint['evidence']))
 touched=set()
 def original(name):
  _require(name not in touched,name);touched.add(name)
  f=_where(root,joint,name);r=docs[name];b=_data(f,r['sha'])
  _require(len(b)==r['bytes'] and (r['kind']=='reused'or len(b)==r['hi']-r['lo']+1),name)
  return b
 _require(original('qc1.tag').decode('utf8')==joint['etag'],'original ETag')
 head=original('qc1.16k');_require(head[:8]==b'II+\x00\x08\x00\x00\x00','BigTIFF')
 off=struct.unpack_from('<Q',head,8)[0];total=struct.unpack_from('<Q',head,off)[0]
 tags={k:(t,n,v)for k,t,n,v in (struct.unpack_from('<HHQQ',head,off+8+i*20)for i in range(total))}
 _require(tags[324]==(16,55620,3328)and tags[325]==(4,55620,448288),'block table')
 _require(all(tags[k][-1]==v for k,v in [(258,32),(259,5),(262,1),(277,1),(284,1),(317,1),(322,512),(323,512),(339,3)]),'compression')
 _require(struct.pack('<Q',tags[42113][-1]).split(b'\x00')[0]==b'-32767','no data')
 geo=struct.unpack_from('<32H',head,tags[34735][-1]);epsg={k:v for k,t,n,v in zip(*[iter(geo[4:])]*4)if t==0 and n==1}
 _require(epsg[3072]==3979 and epsg[1025]==1 and struct.unpack_from('<dd',head,tags[33550][-1])==(1.,1.),'pixel alignment')
 left,top=struct.unpack_from('<dd',head,tags[33922][-1]+24)
 grid=(left,top,tags[256][-1],tags[257][-1])
 fragments=[]
 for name,r in docs.items():
  if name.startswith('qc1.')and '-'in name:
   a,b=map(int,name[4:].split('-'));fragments.append((a,b,original(name)))
  elif r['kind']=='new' and r['lo']<1000000:fragments.append((r['lo'],r['hi'],original(name)))
 _require(len(fragments)==6 and all(b-a+1==len(s)for a,b,s in fragments),'index fragments')
 def find(offset,size,fmt):
  value,=[struct.unpack_from(fmt,piece,offset-a)[0]for a,b,piece in fragments if a<=offset and offset+size-1<=b]
  return value
 table={};result={}
 for i in sorted(needed):
  addr=find(3328+8*i,8,'<Q');length=find(448288+4*i,4,'<I');table[i]=addr,length
  _require([addr,length]==parts['table'][str(i)],i)
  name=f'{i}.tile'
  if name in docs:
   old=prior['existing'][name];_require(old['字节起点']==addr and old['字节长度']==length,i)
   result[i]=_native(original(name))
 _require(len(result)==8,'original tile count')
 for part in parts['parts']:
  name='qc1_%d_%d.bin'%(part['lo'],part['hi']);buf=original(name);pos=0
  for i in part['ids']:
   addr,n=table[i]
   _require(i not in result and pos==addr-4-part['lo']and struct.unpack_from('<I',buf,pos)[0]==n,i)
   payload=buf[pos+4:pos+4+n];_require(len(payload)==n and payload[-4:]==buf[pos+4+n:pos+8+n],i)
   result[i]=_native(payload);pos+=n+8
  _require(pos==len(buf),name)
 _require(touched==set(docs) and len(result)==117 and set(result)==needed,'original map coverage')
 return grid,result
def _sample(points,grid,tiles,expected):
 try:import pyproj
 except ModuleNotFoundError as exc:
  raise RuntimeError('Use the existing pyproj dependency directory first, e.g. import geo58 before read575().')from exc
 left,top,w,h=grid
 tr=pyproj.Transformer.from_crs(4326,3979,always_xy=True,allow_ballpark=False)
 x,y=tr.transform(*points.T,errcheck=True);op=tr.get_last_used_operation()
 _require(0<=op.accuracy<=1.,'projection')
 u=x-left-.5;v=top-y-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int)
 _require(i.min()>=0 and i.max()+1<w and j.min()>=0 and j.max()+1<h,'map bounds')
 out=np.zeros(len(x));weights=np.zeros(len(x));used=set()
 for dx in (0,1):
  for dy in (0,1):
   a=i+dx;b=j+dy;group=b//512*((w+511)//512)+a//512
   weight=(1-abs(u-a))*(1-abs(v-b));weights+=weight
   for k in np.unique(group):
    used.add(int(k));m=group==k;vals=tiles[k][b[m]%512,a[m]%512]
    _require((np.isfinite(vals)&(vals!=-32767.)&(vals>-500.)&(vals<9000.)).all(),'invalid neighbour')
    out[m]+=vals*weight[m]
 _require(used==set(expected) and np.max(abs(weights-1.))<1.e-8,'interpolation')
 return out
def _smooth80(y):
 # Identical to lib.ref(y,80). The two ends keep their measured elevations.
 w=np.bartlett(11)[1:-1];w=w/w.sum()
 z=np.convolve(np.pad(y,4,mode='reflect',reflect_type='odd'),w,'valid')
 z[0]=y[0];z[-1]=y[-1]
 return z
def _proof(root,signed):
 # Older 551 evidence already archived with 560 must be reused there, without creating a second copy.
 evidence=[]
 for f,k in zip(SOURCES,('joint','parts','prior'),strict=True):
  path=HERE.parent/f
  if not path.is_file() and k in ('parts','prior'):
   path=root.parent/'高程研究/采集接续-560/new_ground_agent'/f
  evidence.append(_doc(path,signed['provenance'][k]))
 return evidence
def read575(root=DEFAULT):
 """List in geometry575 order. Only z is the 80 m target. z has one value per q row."""
 root=Path(root);lines=_geom(root)
 signed=_doc(HERE/'测绘签名575.json',ZPIN)
 _require(signed['span']==80,'reference span')
 joint,parts,prior=_proof(root,signed)
 grid,tiles=_tiles(root,joint,parts,prior)
 result=[]
 for row,dense in lines:
  sid=row['version'];e,=[v for v in joint['evidence']if v['version']==sid]
  _require(row['raw']==e['raw']and row['key']==e['key'],'version')
  expected=signed['samples'][sid];q=row['q'];v=row['xy']
  values=_sample(np.vstack([v,q,dense]),grid,tiles,e['tiles'])
  _require(len(values)==expected['all_points'] and array_sha(values)==expected['all_ground_sha'],'all points')
  y=values[len(v):len(v)+len(q)];_require(array_sha(y)==expected['ground_sha'],'stations')
  z=_smooth80(y);_require(len(z)==len(q) and array_sha(z)==expected['z_sha'],'80 m reference')
  result.append(dict(row,z=_fixed(z),span=80,datum='CGVD2013',source=PROJECT,tiles=len(e['tiles'])))
 return result
~~~~~

## 早期/采集接续-579/new_ground_agent/line575/manifest575.py

同文位置 后期/new_ground_agent/line575/manifest575.py

原文 SHA-256 da2dbc8e2701e346502ecbbd1b2c2f2ef1b5a54b76c93e29dc63cc659343acc9

~~~~~python
"""Build or verify the archive index only, with no copying of prior evidence or inputs."""
from audit575 import D,P,check,sha,g,json
from pathlib import Path
def files():
 current=['README.md','设计575.md','原版站列575.json','测绘签名575.json','ground575.py','freeze575.py','audit575.py','manifest575.py']
 fresh=[D/x for x in current]
 fresh += [D.parent/f for f in ('加拿大双长线关联551.json','加拿大双长线复核551.md','加拿大区间回执551.jsonl','加拿大区间辅回执551.jsonl','加拿大补段回执551.jsonl','加拿大续补计划551.json','加拿大核验551.json','加拿大关联复核551.json','加拿大Tremblante核验551.json','加拿大Tremblante关联551.json','parallel551.py','resume551.py','joint551.py')]
 oldroot=g.DEFAULT.parent/'高程研究/采集接续-560'
 prior=['加拿大分块551.json','加拿大区间计划551.json','加拿大候选551.json','加拿大下载登记551.json','加拿大既有5K关联551.json','加拿大5K原位复核551.md','verify551.py','hrdem551.py','range551.py','canada551.py','assoc551.py']
 known=[D.parent/f for f in prior]+[P/'加拿大目录549.json']
 previous={}
 for f in known:
  key=f.relative_to(P).as_posix()
  prev=oldroot/key
  assert prev.resolve()==prev and sha(prev)==sha(f)
  previous[key]=sha(prev)
 signed={}
 for f in fresh:
  assert f.resolve()==f and f.parent in (D,D.parent)and f.is_file()
  if f.suffix=='.py':compile(f.read_bytes(),f.name,'exec')
  key=f.relative_to(P).as_posix()
  assert key not in previous
  signed[key]=sha(f)
 assert len(signed)==len(fresh)
 return signed,previous
def main():
 assert __debug__
 signed,previous=files()
 signed_keys=check()
 target=D/'归档清单575.json';assert target.resolve()==target
 z=dict(files=signed,prior_560=previous,prior_root='高程研究/采集接续-560',reader='new_ground_agent/line575/ground575.py',
        proof=signed_keys,scope='575 读取及 551 尚未归档的元数据。files 键相对 temp/terrain40，清单本身另作摘要，prior_560 只核对原件。')
 body=(json.dumps(z,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode('utf8')
 if not target.exists():
  with target.open('xb')as f:f.write(body)
 assert target.read_bytes()==body
 print('archive',len(signed),len(previous),sha(target))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-579/new_ground_agent/map573.py

同文位置 后期/new_ground_agent/map573.py

原文 SHA-256 46e1b62cd20277c3928f6674a6d8d00b6a6e8fb2185ba6aa202a3faa0e39622e

~~~~~python
"""Actor-approved public Latvian sheet catalogue, by official product names only."""
from metadata573 import *
BASE='https://wms.lgia.gov.lv/open/rest/services/OPEN_METADATA/Nomenklatura/MapServer'
REG='70b3305ee3bffe0178a153fc2a9abf66e9a748003274f874e9c78a7c4d28de8a'
LOGMAP=N/'公开格网回执573.jsonl'
def metadata():
 assert LOG573.resolve()==LOG573 and sha(LOG573)==REG
 source={}
 for row in map(json.loads,LOG573.read_bytes().splitlines()):
  f=RAW/row['file'];assert f.resolve()==f and f.parent==RAW and sha(f)==row['sha']
  assert row['plan']==sha(PLAN573)
  source[row['code']]=f
 page=html.fromstring(source['nomenclature'].read_text('utf-8'))
 assert BASE in page.xpath('//a/@href')and 'M1:2000'in page.text_content()
 return source
def previous():
 records={}
 assert LOGMAP.resolve()==LOGMAP
 if LOGMAP.exists():
  for row in map(json.loads,LOGMAP.read_bytes().splitlines()):
   assert row['code']not in records
   if 'file'in row:
    f=RAW/row['file'];assert f.resolve()==f and f.parent==RAW and sha(f)==row['sha']
   records[row['code']]=row
 return records
class Access(Reader573):
 def call(self,method,url,item,limit,delay,headers=None):
  assert method=='GET'and urlsplit(url).netloc=='wms.lgia.gov.lv'and url.startswith('https://')
  assert url=='https://wms.lgia.gov.lv/robots.txt'or url.startswith(BASE)
  assert not any(x in url.lower()for x in ('bbox=','geometry=','distance=','lat=','lon=','point='))
  assert url not in self.done;self.done.add(url)
  time.sleep(max(0.,self.last+delay-time.monotonic()));self.last=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda q:q;h.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with h.get(url,allow_redirects=False,stream=True,timeout=(15,45))as r:
    item['http']=r.status_code
    if r.status_code!=200:return b''
    assert r.headers.get('Content-Encoding','identity')=='identity'
    if r.headers.get('Content-Length'):assert 0<int(r.headers['Content-Length'])<=limit
    buf=bytearray()
    for q in r.raw.stream(32768,decode_content=False):
     buf.extend(q);assert len(buf)<=limit and time.monotonic()-self.last<240
    assert buf and int(r.headers.get('Content-Length',len(buf)))==len(buf)
    item['size']=len(buf);item['sha']=hashlib.sha256(buf).hexdigest()
    return bytes(buf)
 def payload(self,k,u):
  metadata();old=previous()
  assert not any('stop'in r for r in old.values())and not any(r['url']==u for r in old.values())
  assert k not in old and re.fullmatch('[a-z0-9_]+',k)
  name='meta573_'+k+'.json'
  assert RAW.resolve()==RAW and RAW.is_dir()and not list(RAW.parent.glob('terrain-*/'+name))
  row=dict(code=k,url=u,pin=REG,method=sha(N/'map573.py'))
  result=None
  try:
   wait=self.rules(u,row);data=self.call('GET',u,row,8_000_000,wait)
   if not data:row['stop']='http'
   else:
    result=json.loads(data);assert isinstance(result,dict)and 'error'not in result
    store573(name,data,row)
  except (requests.exceptions.RequestException,ValueError,OSError,AssertionError,etree.Error)as exc:row['stop']=type(exc).__name__;result=None
  with LOGMAP.open('a',encoding='utf8')as g:g.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(k,row.get('http'),row.get('size'),row.get('stop','success'),flush=True)
  return result
def root():
 d=Access();x=d.payload('mapservice',BASE+'?f=pjson')
 if x is None:return
 print([(v['id'],v['name'])for v in x.get('layers',[])],x.get('spatialReference'))
if __name__=='__main__':
 assert sys.argv[1:]==['--root']
 root()
~~~~~

## 早期/采集接续-579/new_ground_agent/metadata573.py

同文位置 后期/new_ground_agent/metadata573.py

原文 SHA-256 f7b642c0589e4ce23a4fdfebb64f750f21f00eb036aba70774af993870284783

~~~~~python
"""Registered LĢIA official nomenclature, producer metadata and sheet guide."""
from follow569 import *
RAW=ROOT/'待导入/采集任务/terrain-20261227-573'
SOURCE='7296442ef48ad6a5fd4be296865e5d91275180a40dd03a71563ac54cfea63a19'
PLAN573=N/'分幅目录计划573.json'
LOG573=N/'分幅目录回执573.jsonl'
PUB='https://s3.storage.pub.lvdc.gov.lv/lgia-opendata/'
def source569():
 assert EVIDENCE.resolve()==EVIDENCE and sha(EVIDENCE)==GUIDE
 assert RESULT.resolve()==RESULT and sha(RESULT)==SOURCE
 receipts=[json.loads(x)for f in [EVIDENCE,RESULT]for x in f.read_bytes().splitlines()]
 docs={}
 for q in receipts:
  if 'file'not in q:continue
  path=TARGET/q['file'];assert path.resolve()==path and path.parent==TARGET and sha(path)==q['sha']
  docs[q.get('id',q.get('code'))]=path
 assert len(docs)==5
 return docs
def plan573():
 f=source569();links={a.get('href')for t in ('lv_product','lv_products')for a in html.fromstring(f[t].read_text('utf8')).xpath('//a[@href]')}
 docs={'nomenclature':'https://www.lgia.gov.lv/lv/karsu-nomenklatura','registry':'https://geolatvija.lv/geonetwork/srv/api/records/<id>/formatters/xml','guide':PUB+'pakalpojumu%20kartinas/Vadl%C4%ABnijas%20kar%C5%A1u%20lapu%20lejupiel%C4%81dei.pdf'}
 assert set(docs.values())<=links
 assert RAW.resolve()==RAW and RAW.parent.resolve()==RAW.parent and not RAW.exists()and not LOG573.exists()
 items=[dict(code=k,url=u,file='meta573_'+k+'.'+ext)for (k,u),ext in zip(docs.items(),['html','xml','pdf'],strict=True)]
 x=dict(method=sha(N/'metadata573.py'),prior=SOURCE,first=GUIDE,inbox=RAW.name,items=items,scope='只读三份官网目录和说明，每件不超过 5 MB。后续经图号另行分配 HEAD 和 4 KB 文件头。')
 assert PLAN573.resolve()==PLAN573
 if not PLAN573.exists():
  with PLAN573.open('x',encoding='utf8')as fp:json.dump(x,fp,ensure_ascii=False,indent=1)
 assert json.loads(PLAN573.read_bytes())==x
 print('registered',sha(PLAN573),flush=True)
 return items
class Reader573:
 def __init__(self):self.last=0.;self.bots={};self.done=set()
 def call(self,method,url,item,limit,delay,headers=None):
  assert urlsplit(url).scheme=='https'and urlsplit(url).netloc in {'www.lgia.gov.lv','geolatvija.lv','s3.storage.pub.lvdc.gov.lv'}
  assert (method,url)not in self.done;self.done.add((method,url));assert method in ('HEAD','GET')
  time.sleep(max(0.,self.last+delay-time.monotonic()));self.last=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda r:r;h.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with h.request(method,url,stream=True,headers=headers or {},allow_redirects=False,timeout=(15,45))as r:
    item['http']=r.status_code
    for q in ('Content-Length','Content-Type','ETag','Last-Modified','Content-Range','Accept-Ranges','Content-Encoding'):
     if q in r.headers:item[q]=r.headers[q]
    if r.status_code!=(206 if headers and 'Range'in headers else 200)or method=='HEAD':return b''
    assert r.headers.get('Content-Encoding','identity')=='identity'
    if 'Content-Length'in item:assert 0<int(item['Content-Length'])<=limit
    buf=bytearray()
    for s in r.raw.stream(min(limit,32768),decode_content=False):
     buf.extend(s);assert len(buf)<=limit and time.monotonic()-self.last<=330.
    assert buf and ('Content-Length'not in item or len(buf)==int(item['Content-Length']))
    item['size']=len(buf);item['sha']=hashlib.sha256(buf).hexdigest()
    return bytes(buf)
 def rules(self,url,item):
  host=urlsplit(url).netloc
  if host not in self.bots:
   state={};item['robots']=state
   data=self.call('GET','https://'+host+'/robots.txt',state,512000,3.)
   assert state['http']in (200,404)and b'<html'not in data.lower()
   bot=robotparser.RobotFileParser();bot.parse(data.decode('utf8',errors='replace').splitlines())
   rate=bot.request_rate('PublicTerrainResearch')
   self.bots[host]=(bot,max(3.,bot.crawl_delay('PublicTerrainResearch')or 0.,rate.seconds/rate.requests if rate else 0.))
  bot,delay=self.bots[host];assert bot.can_fetch('PublicTerrainResearch',url)
  return delay
def store573(name,data,row):
 assert RAW.resolve()==RAW and not RAW.is_junction()and RAW.parent.resolve()==RAW.parent
 if not RAW.exists():RAW.mkdir(exist_ok=False)
 assert not any(RAW.parent.glob('terrain-*/'+name))
 f=RAW/name;assert f.resolve()==f and f.parent==RAW and not f.exists()
 assert row['sha']==hashlib.sha256(data).hexdigest()
 with f.open('xb')as w:w.write(data)
 assert sha(f)==row['sha'];row['file']=name
def fetch573(entries):
 read=Reader573()
 for entry in entries:
  u=entry['url'];name=entry['file'];code=entry['code']
  row=dict(plan=sha(PLAN573),url=u,code=code)
  try:
   delay=read.rules(u,row);data=read.call('GET',u,row,5_000_000,delay)
   if not data:row['stop']='http'
   else:
    if code=='guide':assert data.startswith(b'%PDF-')and b'%%EOF'in data[-2048:]
    if code=='nomenclature':assert verify(data,code)=='html'
    if code=='registry':
     assert b'<!DOCTYPE'not in data.upper() and b'<!ENTITY' not in data.upper()
     root=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
     assert root.tag.endswith('MD_Metadata')
    store573(name,data,row)
  except (requests.exceptions.RequestException,ValueError,OSError,AssertionError,etree.Error)as exc:row['stop']=type(exc).__name__
  assert LOG573.resolve()==LOG573
  with LOG573.open('a',encoding='utf8')as g:g.write(json.dumps(row,ensure_ascii=False)+'\n')
  print(code,row.get('http'),row.get('size'),row.get('stop','success'),flush=True)
 print('complete',sha(LOG573),flush=True)
if __name__=='__main__':
 records=plan573()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[sha(PLAN573),'--read']
  fetch573(records)
~~~~~

## 早期/采集接续-579/new_ground_agent/options569.py

同文位置 后期/new_ground_agent/options569.py

原文 SHA-256 b34f5a55115ed93d07df234df66421f60bbfd290b4a5e46e793a2688c9dcbb10

~~~~~python
"""Plan seven official catalogue reads only. No network calls, no raw writes."""
from north_inventory import *
from common87 import L
from urllib.parse import quote
RAW=L/'待导入/采集任务/terrain-20261227-569'
PLAN='公开目录候选569.json'
URLS={
 'lv_products':('LV','https://www.lgia.gov.lv/lv/atvertie-dati','国家测绘机构 LĢIA 开放数据及许可，寻找裸地模型、分辨率和适用范围。'),
 'lv_catalog':('LV','<source-url> reljefa modelis'),'政府开放目录，检索固定数字地面模型的发布者、许可和数据集链接。'),
 'lv_files':('LV','https://dati.lgia.gov.lv/','核对 LĢIA 官方产品目录与固定分幅索引入口。'),
 'pl_catalog':('PL','<source-url> model terenu'),'政府开放目录，查 GUGiK NMT 裸地高程公开和许可证据。'),
 'pl_capabilities':('PL','<source-url> GUGiK NMT GRID1 正式产品、分辨率、覆盖和元数据链接。只取服务能力声明。'),
 'mx_relief':('MX','https://www.inegi.org.mx/temas/relieve/continental/','核实 INEGI 的陆地高程产品和许可入口，区分地面模型和表面模型。'),
 'mx_catalog':('MX','https://www.inegi.org.mx/app/geo2/elevacionesmex/','核实 INEGI 官方高程目录是否提供 LiDAR 数据的固定分幅和公开下载入口。')
}
def plan():
 assert RAW.parent.resolve()==RAW.parent and RAW.resolve()==RAW and not RAW.exists()
 assert not (p/'供给查询569.json').exists() and len(URLS)==len({x[1]for x in URLS.values()})<=10
 prior=set()
 for f in p.glob('供给查询*.json'):
  assert f.resolve()==f
  data=load(f)
  if isinstance(data,dict):
   for r in data.values():
    if isinstance(r,dict):prior.update(r.get(s)for s in ('source','url')if isinstance(r.get(s),str))
 assert not any(url in prior for _,url,_ in URLS.values())
 before=load(p/'供给查询237.json')
 assert all(r.get('stop')in ('ConnectionError','ConnectTimeout')and not r.get('steps')for r in before.values())
 targets={'271c2e':'PL','5b34fb':'PL','292db7':'PL','official_gauja_2026_gty6k':'LV','utmb_2026_puerto-vallarta_patasalada':'MX'}
 safe={'PL':'波兰','LV':'拉脱维亚','MX':'墨西哥'}
 candidates=[v for v in index87('路线分类',STAGE)if v['来源类型']=='赛事原版'and v['国家或地区']in safe.values()]
 keys={v['版本ID']:v for v in index87('路线来源',STAGE)if v['来源编号']in targets}
 cat={v['路径']:v for v in index87('资源',STAGE)}
 refs=defaultdict(list)
 for rec in index87('路线资源',STAGE):
  if rec['版本ID']in keys:
   obj=cat[rec['资源路径']];assert obj['SHA256']==rec['资源摘要'];refs[rec['版本ID']].append(obj['类别'])
 _,_,seen,registered,_=inventory()
 preflight={r['sha']:r for r in load(N/'screen.json')['rows']}
 extra={r['raw']for r in load(N/'增量预审52.json')['extra']}
 detail=[]
 for r in candidates:
  sid=r['版本ID'];h=r['SHA256']
  if sid not in keys:continue
  src=keys[sid];k=src['来源编号'];area=targets[k];assert r['国家或地区']==safe[area]
  assert src['路线摘要']==h and h not in seen|extra and h not in registered
  assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}',k)and src['来源页'].startswith('https://')
  assert '独立测绘' not in refs[sid]and {'NASA','JAXA'}<=set(refs[sid])
  xy,q,allp,km=geometry(r);assert 2<=km<10 and not exclusion68(allp).any()
  if area in ('PL','LV'):
   assert not preflight[h]['issues']
   prev=preflight[h]['gap_m']
  else:
   u=load(N/'北美库存155.json')['rows'];v,=[t for t in u if t['sha']==h];assert not v['history']and not v['prior_family']
   prev=None
  detail.append(dict(key=k,version=sid,org=r['赛事或发布机构'],title=r['组别或线路'],sha=h,page=src['来源页'],country=area,km=km,maxgap_m=float(np.diff(lib.single.dist(xy)).max()),stations=len(q),prior_1807_distance_m=prev,prior='历史候选，待全量空间清退、测绘和监督适用性核查。'))
 print([(v['key'],v['km'],v['stations'])for v in detail],flush=True)
 assert len(detail)==5 and len({r['org']for r in detail})==4
 result=dict(stage=STAGE,base=ROOT87,inbox=str(RAW),scripts={q:sha(N/q)for q in ('options569.py','screen.py','north_inventory.py')},prior_237=sha(p/'供给查询237.json'),status='待确认，不自动下载。无写锁、无路线改动。',entries=[dict(id=k,country=a,url=u,evidence=w)for k,(a,u,w) in URLS.items()],candidates=detail,
            conditions=['仅核实政府公开目录、产品声明和使用依据，不查询点位，不发送轨迹、精细坐标或身份。','先检查各域 robots.txt。禁止、异常、身份要求或限流即停该域，不切换域规避。仅接受同源公开访问，禁带登录信息、禁自动跳转。','最多七个固定元数据地址，逐个请求，连接 15 秒、读取 45 秒，每件最多 5 MB，域间至少间隔 3 秒并遵守更严的站点要求。','只保留完整公开响应。SHA256 与接收证据存研究区，禁止占用未完成原件的最终路径。','仅在命中正式地面产品、地区覆盖、合法使用和分辨率均确认后另定分幅计划。本次不请求任何栅格、点云或原版路线。'])
 put(PLAN,result)
 print(sha(N/PLAN))
if __name__=='__main__':plan()
~~~~~

## 早期/采集接续-579/new_ground_agent/parallel551.py

同文位置 后期/new_ground_agent/parallel551.py

原文 SHA-256 ef9ec74e30cea1ddffbe2c41fd5bbd86c60c0ef691e32b2a84596acb5425bf0f

~~~~~python
"""Fixed second worker for range slots 16–31, own receipts. Primary has an on-disk duplicate guard."""
from verify551 import *
SIDE='加拿大区间辅回执551.jsonl'
def sides():
 log=N/SIDE;assert log.resolve()==log
 out={}
 if not log.exists():return out
 for line in log.read_bytes().splitlines():
  r=json.loads(line);fn=r['file']
  assert fn==names(r['lo'],r['hi'])and fn not in out and r['length']==r['hi']-r['lo']+1
  assert r['url']==URL and r['etag']==ETAG and r['status']==206
  check_file(DEST,fn,r['sha']);out[fn]=r
 return out
def second():
 plan,files=check_prior();table,parts=blockplan(plan,files)
 assert len(parts)==32 and load(check_file(N,PLAN,BLOCK))['parts']==parts
 first=receipt();own=sides()
 old={(r['size'],r['modified'])for r in first.values()}
 assert len(old)==1 and not set(first)&set(own)
 stop=names(parts[16]['lo'],parts[16]['hi'])
 legal={names(p['lo'],p['hi'])for p in parts[16:]}
 assert legal.isdisjoint(first)and set(own)<=legal
 # The primary is still many transfers before the split when the first guarded file is made.
 if not own:assert len(first)<=12 and not (DEST/stop).exists()
 else:assert stop in own
 assert DEST.resolve()==DEST and DEST.is_dir() and not DEST.is_junction()
 assert sum(r['hi']-r['lo']+1 for r in parts)<120_000_000
 with requests.Session()as http:
  http.auth=lambda x:x;http.headers['Accept-Encoding']='identity'
  with http.get('https://canelevation-dem.s3.ca-central-1.amazonaws.com/robots.txt',stream=True,allow_redirects=False,timeout=(15,45))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   s=r.raw.read(512001,decode_content=True);assert len(s)<=512000
   bot=rp.RobotFileParser();bot.parse(s.decode('utf8').splitlines()if r.status_code==200 else[])
   assert bot.can_fetch('*',URL)and not bot.crawl_delay('*')and not bot.request_rate('*')
  last=time.monotonic()
  for slot,part in enumerate(parts[16:],16):
   lo=part['lo'];hi=part['hi'];fn=names(lo,hi)
   if fn in own:continue
   assert legal.isdisjoint(receipt())and fn in legal and 0<lo<=hi and hi-lo<8_000_000
   assert not list(T.glob('terrain-*/'+fn))
   dest=DEST/fn;assert dest.resolve()==dest and dest.parent==DEST and not dest.exists()
   headers={'Range':f'bytes={lo}-{hi}','If-Match':ETAG}
   time.sleep(max(0.,last+3.-time.monotonic()));last=time.monotonic()
   with http.get(URL,headers=headers,stream=True,timeout=(20,120),allow_redirects=False)as res:
    assert res.status_code==206,(res.status_code,slot)
    hd=res.headers;content=hd.get('Content-Range','')
    assert content.startswith(f'bytes {lo}-{hi}/') and hd.get('ETag')==ETAG
    size=int(content.split('/')[-1]);assert size>hi and hd.get('Content-Encoding','identity')=='identity'
    assert int(hd.get('Content-Length'))==hi-lo+1 and (size,hd['Last-Modified'])in old
    b=res.raw.read(hi-lo+2,decode_content=False);assert len(b)==hi-lo+1
   assert dest.resolve()==dest and DEST.resolve()==DEST and legal.isdisjoint(receipt())
   with dest.open('xb')as w:w.write(b)
   h=sha(dest);assert h==hashlib.sha256(b).hexdigest()
   rec=dict(url=URL,lo=lo,hi=hi,size=size,modified=hd['Last-Modified'],etag=ETAG,status=206,file=fn,sha=h,length=len(b))
   with (N/SIDE).open('a',encoding='utf8')as w:w.write(json.dumps(rec)+'\n')
   own[fn]=rec
   for i,body in payload(part,table):assert native(body).shape==(512,512)
   print('verified side slot',slot,'received',sum(r['length']for r in own.values()),flush=True)
 assert set(own)==legal
def combine():
 # No active writers. Preserve all original side and primary receipts.
 a=receipt();b=sides();assert len(a)==20 and len(b)==16 and set(a).isdisjoint(b)
 q=load(check_file(N,PLAN,BLOCK));assert {names(r['lo'],r['hi'])for r in q['parts'][16:]}==set(b)
 assert {x.name for x in DEST.iterdir()}==set(a)|set(b)
 assert len({(r['size'],r['modified'])for r in (a|b).values()})==1
 with (N/LOG).open('ab')as out:out.write((N/SIDE).read_bytes())
 assert entries()==a|b
 print('merged',len(entries()),sha(N/LOG))
if __name__=='__main__':
 assert sys.argv[1]in ('side','combine')
 second()if sys.argv[1]=='side'else combine()
~~~~~

## 早期/采集接续-579/new_ground_agent/resume551.py

同文位置 后期/new_ground_agent/resume551.py

原文 SHA-256 c4ffd5c275d308f2203731fb43314e2ccdab60472ac9fc46494220c99247a2e7

~~~~~python
"""Only slots 29–31. The original socket exited 10054 without saving any of these intervals."""
from parallel551 import *
from concurrent.futures import ThreadPoolExecutor
import urllib3,threading,struct
REC=N/'加拿大补段回执551.jsonl'
PLAN2=N/'加拿大续补计划551.json'
def validate():
 assert DEST.resolve()==DEST and not DEST.is_junction() and REC.resolve()==REC
 plan,files=check_prior();table,parts=blockplan(plan,files)
 assert parts==load(check_file(N,PLAN,BLOCK))['parts'] and len(parts)==32
 names0=[names(p['lo'],p['hi'])for p in parts]
 a=receipt();b=sides();assert len(a)==20 and len(b)==13 and set(names0[16:29])==set(b)and not set(a)&set(b)
 assert len({(q['size'],q['modified'])for q in (a|b).values()})==1
 size,modified=next(iter({(q['size'],q['modified'])for q in a.values()}))
 assert sum(v['length']for v in (a|b).values())==99815201
 assert sum(q['hi']-q['lo']+1 for q in parts[29:])==10959362
 complete={}
 if REC.exists():
  for row in map(json.loads,REC.read_bytes().splitlines()):
   fn=row['file'];assert fn in names0[29:] and fn not in complete and row['etag']==ETAG and row['url']==URL
   assert row['status']==206 and row['size']==size and row['modified']==modified
   check_file(DEST,fn,row['sha']);valid=0
   with (DEST/fn).open('rb')as fp:
    for v in row['recovery_parts']:
     assert v['lo']==row['lo']+valid and v['status']==206
     k=v['hi']-v['lo']+1;assert hashlib.sha256(fp.read(k)).hexdigest()==v['sha'];valid+=k
    assert not fp.read(1) and valid==row['length']==row['hi']-row['lo']+1
   complete[fn]=row
 assert {f.name for f in DEST.iterdir()}==set(a)|set(b)|set(complete)
 x=dict(prior=sha(N/SIDE),primary=sha(N/LOG),plan=BLOCK,method=sha(N/'resume551.py'),assignments=[[29],[30,31]],max_read=524288,delay_s=4,items=parts[29:],etag=ETAG,
        note='先前队列在 29 号段传输中远端重置 10054。复核已有 33 份。只重试没有完成的 3 段，最多两路，单路区间不重叠，单段全量校验后才写唯一文件。')
 assert PLAN2.resolve()==PLAN2
 if not PLAN2.exists():
  with PLAN2.open('x',encoding='utf8')as g:json.dump(x,g,ensure_ascii=False,indent=1)
 assert load(PLAN2)==x
 print('known',len(a)+len(b)+len(complete),sha(PLAN2),flush=True)
 return parts,table,complete,size,modified
def run(ctx):
 parts,table,complete,size,modified=ctx
 gate=threading.Lock();writes=threading.Lock();halt=threading.Event();last=0.
 def session():
  h=requests.Session();h.auth=lambda q:q;h.headers['Accept-Encoding']='identity'
  return h
 with session()as h:
  with h.get('https://canelevation-dem.s3.ca-central-1.amazonaws.com/robots.txt',allow_redirects=False,stream=True,timeout=(15,45))as res:
   assert res.status_code in (200,404)
   body=res.raw.read(512001,decode_content=True);assert len(body)<=512000
   rules=rp.RobotFileParser();rules.parse(body.decode('utf8').splitlines()if res.status_code==200 else[])
   assert rules.can_fetch('*',URL)
   rate=rules.request_rate('*');delay=max(4.,rules.crawl_delay('*')or 0.,rate.seconds/rate.requests if rate else 0.)
   last=time.monotonic()
 def worker(slots):
  nonlocal last
  with session()as http:
   for slot in slots:
    part=parts[slot];lo=part['lo'];hi=part['hi'];fn=names(lo,hi)
    if fn in complete:continue
    dest=DEST/fn;assert not list(T.glob('terrain-*/'+fn))and dest.resolve()==dest and not dest.exists()
    buf=bytearray();detail=[];errors=0
    while len(buf)<hi-lo+1:
     pos=lo+len(buf);end=min(hi,pos+524287)
     with gate:
      time.sleep(max(0.,last+delay-time.monotonic()));last=time.monotonic()
      if halt.is_set():return
     start=time.monotonic();initial=len(buf)
     try:
      with http.get(URL,headers={'Range':f'bytes={pos}-{end}','If-Match':ETAG},allow_redirects=False,stream=True,timeout=(16,60))as res:
       hd=res.headers
       if res.status_code!=206:halt.set();raise RuntimeError(('unexpected status',res.status_code))
       assert hd['ETag']==ETAG and hd.get('Content-Encoding','identity')=='identity'and hd['Last-Modified']==modified
       assert hd['Content-Range']==f'bytes {pos}-{end}/{size}'and int(hd['Content-Length'])==end-pos+1
       while len(buf)<end-lo+1:
        block=res.raw.read(min(16384,end-lo+1-len(buf)),decode_content=False)
        if not block:raise EOFError()
        buf.extend(block)
        if time.monotonic()-start>180. and len(buf)<end-lo+1:raise TimeoutError()
     except (requests.exceptions.Timeout,requests.exceptions.ConnectionError,urllib3.exceptions.HTTPError,EOFError,TimeoutError)as exc:
      errors+=1;print('transport',slot,len(buf),type(exc).__name__,flush=True)
      if errors>2:raise
     finally:
      if len(buf)>initial:
       detail.append(dict(lo=pos,hi=lo+len(buf)-1,sha=hashlib.sha256(buf[initial:]).hexdigest(),status=206))
     print('slot',slot,len(buf),'of',hi-lo+1,flush=True)
    assert len(buf)==hi-lo+1 and not halt.is_set()
    pos=0
    for i in part['ids']:
     a,n=table[i];assert pos==a-4-lo and struct.unpack_from('<I',buf,pos)[0]==n
     body=bytes(buf[pos+4:pos+4+n]);assert body[-4:]==buf[pos+4+n:pos+8+n]
     assert native(body).shape==(512,512);pos+=n+8
    assert pos==len(buf)and dest.resolve()==dest and DEST.resolve()==DEST and not dest.exists()
    with dest.open('xb')as out:out.write(buf)
    h=sha(dest);assert h==hashlib.sha256(buf).hexdigest()
    record=dict(url=URL,lo=lo,hi=hi,size=size,modified=modified,etag=ETAG,status=206,file=fn,sha=h,length=len(buf),recovery=sha(PLAN2),recovery_parts=detail)
    with writes,REC.open('a',encoding='utf8')as g:g.write(json.dumps(record)+'\n')
    print('verified',slot,h,flush=True)
 with ThreadPoolExecutor(2)as pool:list(pool.map(worker,[[29],[30,31]]))
 assert len(validate()[2])==3
def merge(ctx):
 c=ctx[2];assert len(c)==3 and len(sides())==13
 with (N/SIDE).open('a',encoding='utf8')as g:
  for r in sorted(c.values(),key=lambda t:t['lo']):g.write(json.dumps(r)+'\n')
 assert len(sides())==16
 print('merged',sha(N/SIDE))
if __name__=='__main__':
 ctx=validate()
 if len(sys.argv)>1:
  assert sys.argv[1]==sha(PLAN2) and sys.argv[2]in ('--get','--merge')
  run(ctx)if sys.argv[2]=='--get'else merge(ctx)
~~~~~

## 早期/采集接续-579/new_ground_agent/sheetinfo573.py

同文位置 后期/new_ground_agent/sheetinfo573.py

原文 SHA-256 41c4864fb88fe97b9cda6e5960e95a400cd8dbcf5f99020a2f8acaa77922bcba

~~~~~python
"""Public fixed national sheet references, derived from the official catalogue only."""
from map573 import *
from urllib.parse import quote
EX=N/'格网依据573.jsonl'
def report():
 d=metadata();prod=source569()
 nom=html.fromstring(d['nomenclature'].read_text('utf8'))
 lidar=html.fromstring(prod['lv_product'].read_text('utf8'))
 paths=[('registry2','<source-url> nomenklatūra'),'json'),('sheetmap','https://koordinatas.lgia.gov.lv/lv/lidar','html')]
 assert paths[0][1]in nom.xpath('//a/@href')and paths[2][1]in lidar.xpath('//iframe/@src')
 assert EX.resolve()==EX and not EX.exists()
 assert RAW.resolve()==RAW and RAW.is_dir() and not RAW.is_junction()
 return paths
class Direct(Reader573):
 def call(self,method,url,item,limit,delay,headers=None):
  assert method=='GET' and urlsplit(url).scheme=='https'
  assert url in {u for k,u,e in PATHS}|{'https://'+urlsplit(u).netloc+'/robots.txt'for k,u,e in PATHS}
  assert url not in self.done;self.done.add(url)
  time.sleep(max(0.,self.last+delay-time.monotonic()));self.last=time.monotonic()
  with requests.Session()as h:
   h.auth=lambda q:q;h.headers.update({'Accept-Encoding':'identity','User-Agent':'PublicTerrainResearch/1.0'})
   with h.get(url,allow_redirects=False,stream=True,timeout=(15,45))as r:
    item['http']=r.status_code
    if r.status_code!=200:return b''
    assert r.headers.get('Content-Encoding','identity')=='identity'
    size=r.headers.get('Content-Length');assert not size or 0<int(size)<=limit
    buf=r.raw.read(limit+1,decode_content=False)
    assert buf and len(buf)<=limit and (not size or len(buf)==int(size))
    item['size']=len(buf);item['sha']=hashlib.sha256(buf).hexdigest()
    return buf
def query(rows):
 cl=Direct()
 for code,url,ext in rows:
  name='meta573_'+code+'.'+ext
  assert not list(RAW.parent.glob('terrain-*/'+name))
  row=dict(code=code,pin=REG,prior=SOURCE,method=sha(N/'sheetinfo573.py'),url=url)
  try:
   delay=cl.rules(url,row);data=cl.call('GET',url,row,2500000,delay)
   if not data:row['stop']='http'
   else:
    if ext=='xml':
     assert b'<!DOCTYPE'not in data.upper() and b'<!ENTITY'not in data.upper()
     d=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True));assert d.tag.endswith('MD_Metadata')
    if ext=='json':assert json.loads(data)['success']
    if ext=='html':assert verify(data,code)=='html'
    store573(name,data,row)
  except (requests.exceptions.RequestException,ValueError,OSError,AssertionError,etree.Error)as exc:row['stop']=type(exc).__name__
  print(code,row.get('http'),row.get('size'),row.get('stop','success'),flush=True)
  with EX.open('a',encoding='utf8')as g:g.write(json.dumps(row,ensure_ascii=False)+'\n')
 print('complete',sha(EX))
if __name__=='__main__':
 PATHS=report()
 print(len(PATHS),sha(N/'sheetinfo573.py'),flush=True)
 if sys.argv[1:]==['--get']:query(PATHS)
~~~~~

## 早期/采集接续-579/new_ground_agent/sheetpublic573.py

同文位置 后期/new_ground_agent/sheetpublic573.py

原文 SHA-256 780990d9cd31c0f48d99cff87e6dfe59e4da96256ebdf05e5cda03a358cea182

~~~~~python
"""Read the two public map-sheet references named by Latvian data.gov.lv only."""
import sheetinfo573 as docs
from sheetinfo573 import *
LOGPUBLIC=N/'格网说明573.jsonl'
def urls():
 assert sha(EX)=='d3a3f4896975f146c9aad0d95c3f1efb6c3252755205f5bf98bfc38c2af05698'
 out={}
 for row in map(json.loads,EX.read_bytes().splitlines()):
  if 'file'not in row:continue
  name=RAW/row['file'];assert name.resolve()==name and sha(name)==row['sha']
  out[row['code']]=name
 x=json.loads(out['catalog2'].read_bytes())['result']['results'][0]
 assert 'nomenklatūra'in x['title']and x['license_id']=='CC0-1.0'
 z=[r['url']for r in x['resources']]
 assert z[1]=='https://www.lgia.gov.lv/lv/karsu-nomenklatura-1'
 assert re.fullmatch('https://geo-dpps[.]viss[.]gov[.]lv/api/DPPSPackage/client/Karsu_nome_344_nEhfkP/[0-9a-f-]{36}',z[0])
 assert z[0].encode()in out['registry2'].read_bytes()
 return [('gridcatalog',z[1],'html'),('gridpublic',z[0],'xml')]
def fetch():
 docs.PATHS=urls();cl=Direct()
 assert LOGPUBLIC.resolve()==LOGPUBLIC and not LOGPUBLIC.exists()
 for k,u,ext in docs.PATHS:
  row=dict(code=k,url=u,source=sha(EX),method=sha(N/'sheetpublic573.py'))
  try:
   delay=cl.rules(u,row);data=cl.call('GET',u,row,2500000,delay)
   if not data:row['stop']='http'
   else:
    if b'<html'in data[:1200].lower():assert verify(data,k)=='html';ext='html'
    else:
     assert b'<!DOCTYPE'not in data.upper() and b'<!ENTITY'not in data.upper()
     doc=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True))
     assert 'exception' not in doc.tag.lower()
     ext='xml'
    store573('meta573_'+k+'.'+ext,data,row)
  except (requests.exceptions.RequestException,ValueError,OSError,AssertionError,etree.Error)as exc:row['stop']=type(exc).__name__
  print(k,row.get('http'),row.get('size'),row.get('stop','success'),flush=True)
  with LOGPUBLIC.open('a',encoding='utf8')as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print('complete',sha(LOGPUBLIC))
if __name__=='__main__':
 print(len(urls()))
 if sys.argv[1:]==['--get']:fetch()
~~~~~

## 早期/采集接续-579/new_ground_agent/sheets573.py

同文位置 后期/new_ground_agent/sheets573.py

原文 SHA-256 36ee3d001d14852070393da939c56020aa4b70bbcb40dfb3adc771bdf4cbfad9

~~~~~python
"""Local GRIDs from Latvia's fixed LAS index. Hypothesis only until cross-checked against real LAS bounds."""
from map573 import *
import numpy as np,itertools
H=N.parent
if str(H) not in sys.path:sys.path.insert(0,str(H))
from geo58 import Geod
from common87 import S,index87,exclusion68,lib
import pyproj
LVPLAN=N/'固定图号核验计划573.json'
LV='bc560bcb32d611aa51c1-01'
def local():
 docs=source569();m=metadata();assert sha(EXTERNAL)==EXTERNAL_SHA
 assert 'LKS-2020 TM'in docs['lv_product'].read_text('utf8')and 'LKS 1992 Latvia TM'in m['registry'].read_text('utf8')
 versions=[v for v in index87('路线分类',155)if v['版本ID']==LV];r,=versions
 assert r['国家或地区']=='拉脱维亚'and r['赛事或发布机构']=='Gauja Trail'and r['来源类型']=='赛事原版'
 f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']=='50fcac8d617c1363aad5bd8974b15cca19cd16aa79ac8d38106445db0f8eb088'
 tree=etree.parse(str(f),parser=etree.XMLParser(no_network=True,resolve_entities=False))
 seg,=tree.findall('.//{*}trkseg');raw=np.array([(float(z.get('lon')),float(z.get('lat')))for z in seg.findall('{*}trkpt')])
 q,km=lib.points(f);v,=lib.single.segments(f);xy=np.vstack([raw,q,v]);assert not exclusion68(xy).any()and len(q)==607
 coords={};ops={}
 for code in (3059,10306):
  tr=pyproj.Transformer.from_crs(4326,code,always_xy=True,allow_ballpark=False)
  uv=np.column_stack(tr.transform(*xy.T,errcheck=True));op=tr.get_last_used_operation()
  assert 0<=op.accuracy<=1. and np.isfinite(uv).all()
  coords[code]=uv;ops[str(code)]=dict(operation=op.description,accuracy=op.accuracy)
 assert np.array_equal(coords[3059]//1000,coords[10306]//1000)
 delta=float(np.linalg.norm(coords[3059]-coords[10306],axis=1).max())
 return dict(version=LV,sha=r['SHA256'],vertices=len(raw),stations=len(q),densified=len(v),km=km,operations=ops,max_shift=delta),coords[10306]
EXTERNAL=N/'格网依据573.jsonl';EXTERNAL_SHA='d3a3f4896975f146c9aad0d95c3f1efb6c3252755205f5bf98bfc38c2af05698'
def idx():
 docs=source569();rows=docs['lv_index'].read_text('utf-8-sig').splitlines()
 assert len(rows)==len(set(rows))==65918
 links={};non=[]
 for u in rows:
  t=re.fullmatch(re.escape(PUB)+r'las/([0-9]{4})/([0-9]{4}-[1-5]{2}-[1-5]{2})(?:_Kolkas_baka)?[.]las',u)
  if not t:non.append(u.rsplit('/',1)[-1]);continue
  assert t[1]==t[2][:4] and t[2]not in links
  links[t[2]]=u
 assert non==['Thumbs.db']and len(links)==65917
 return links
def propose():
 raw,uv=local();db=idx();grid=np.array([[int(d)for d in code.replace('-','')]for code in db])
 # Candidate national indexing only. Test all orientations at each 25/5/1 km sub-level.
 root=(grid[:,[1,0]]-[1,2])*100+[300,100]
 sub={}
 for off,n in [(2,4),(4,5),(6,5)]:
  a=grid[:,[off+1,off]]-1;assert a.max()==n-1 and a.min()==0
  for i in range(8):
   b=(a[:,::-1]if i&4 else a).copy()
   if i&1:b[:,0]=n-1-b[:,0]
   if i&2:b[:,1]=n-1-b[:,1]
   sub[off,i]=b
 scores=[]
 for i,j,k in itertools.product(range(8),repeat=3):
  cells=root+sub[2,i]*25+sub[4,j]*5+sub[6,k]
  mask=np.zeros((500,400),bool);mask[cells[:,0]-300,cells[:,1]-100]=True
  v=(mask[:-1]&mask[1:]).sum()+(mask[:,:-1]&mask[:,1:]).sum()
  scores.append([int(v),i,j,k])
 scores.sort(reverse=True);assert scores[0][1:]==[0,0,0]and scores[0][0]>scores[1][0]
 xy=root+sub[2,0]*25+sub[4,0]*5+sub[6,0]
 select=dict(zip(map(tuple,xy),db));assert len(select)==len(db)
 tiles=set(map(tuple,(uv//1000).astype(int)))
 assert len(tiles)==5 and all(set(map(tuple,((uv+[a,b])//1000).astype(int)))<=tiles for a in (-50,0,50)for b in (-50,0,50))
 requests=[]
 for x,y in sorted(tiles):
  code=select[x,y];u=db[code];assert u.endswith('/'+code+'.las')
  mask=((uv//1000)==[x,y]).all(1);v=raw['vertices'];s=raw['stations']
  requests.append(dict(code=code,url=u,projected_cell_km=[int(x),int(y)],vertices=int(mask[:v].sum()),stations=int(mask[v:v+s].sum()),dense=int(mask[v+s:].sum())))
 assert sum(a['stations']for a in requests)==607
 out=dict(prior=SOURCE,catalog=REG,registry=EXTERNAL_SHA,version=raw,script=sha(N/'sheets573.py'),items=requests,orientations=len(scores),best=scores[:2],observed_50m_invariance=True,
    caveat='按 LĢIA 固定分幅推导局部地址。全国相邻格一致性仅用于定位候选。真实地理范围必须读取文件头复核，不能由名称确定地面覆盖。仅允许 HEAD 和原件前 4096 字节。')
 assert LVPLAN.resolve()==LVPLAN
 if not LVPLAN.exists():
  with LVPLAN.open('x',encoding='utf8')as f:json.dump(out,f,ensure_ascii=False,indent=1)
 assert json.loads(LVPLAN.read_bytes())==out
 print(sha(LVPLAN),[(t['code'],t['stations'])for t in requests])
if __name__=='__main__':propose()
~~~~~

## 早期/采集接续-579/receipt574.py

同文位置 后期/receipt574.py

原文 SHA-256 b1e1412ce5924fdc88f5520ac083683fca33daafad8f03d5ce0e6b27aa0d92cd

~~~~~python
"""Verify every prior row and all GPX and elevation links of stages 157 and 158."""
from common87 import *
import sys,hashlib,json
from collections import Counter
def main(end):
 assert __debug__ and end in (157,158)
 new=end==157;number=574 if new else 562
 job=L/f'terrain-20261227-{number}.collect.json'
 assert job.resolve()==job and sha(job)==('0a74397c4ab77843e72295ba373136ad7a412056cdbe57bb70b3cd4be3177168'if new else '867659338d17f06c106cd1569ff4c4a245d2fa2536eede0c01246cce4b1be7d5')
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
 assert len(raw)==(19 if new else 36) and len(ref)==(30 if new else 88)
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
 assert not raw and not ref and len(assets)==(22 if new else 48)
 result=dict(job=sha(job),end=end,prior=end-1,rows=rows,assets=assets,code=sha(H/'receipt574.py'))
 name=f'路线核验{number}.json'
 if not (H/name).exists():write(name,result)
 assert load(H/name)==result
 print(sha(H/name))
if __name__=='__main__':main(int(sys.argv[1]))
~~~~~

## 早期/采集接续-579/space576.py

同文位置 后期/space576.py

原文 SHA-256 833191962f97df47ddff113619c2504a809a7024a6829edd44ecdbc21d774c3d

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
DES='4e9054625bd32bbe840b7558c238d4fdd49b0aef550a7a390f452c895580959b'
EXT='1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'
PIN={'路线核验574.json':'b38067996281f5dce56c1f8ce6f56b838101749b979a1f2790f732a9672ed8d0','路线核验562.json':'0bf45f49e6c6d8d764f630e4803007a474c6ac12ec96448e5217fa241aa535ec','new_ground_agent/line575/ground575.py':'10adf94b729a8eea15ff343acd46c486665feb8d03ce63fb84eae29010c7627f','精细增量366.json':'15972e39cb9a7356d65391d64e1edf6411e1a64084b776168f9a41ffef9f4b5a','new_ground_agent/增量预审52.json':'8f1ca86f23ebc7e91f3e164b4c320fe789922baeb016163aa4be789dc1c97bc7'}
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
    assert q.shape==(row['n'],2)and 2<=km<100 and not exclusion68(np.vstack([pts,dense,q])).any()
    assert np.max(cKDTree(dense).query(pts)[0])<1.e-8 and len(pts)>1
    assert len(q)%2==1 and np.isfinite(dense).all() and np.isfinite(q).all()
    if 'km'in row:assert abs(km-row['km'])<1.e-8
    return pts,dense,q,float(km)
def key(s):
    return ''.join(t for t in unicodedata.normalize('NFKD',s).lower()if t.isalnum())
def get_sources():
    assert sha(H/'设计576.md')==DES
    for k,v in PIN.items():assert sha(H/k)==v
    from new_ground_agent.line575.ground575 import geometry575
    ca={v['version']:v for v in geometry575()}
    routes={};stock={x['路径']:x for x in index87('资源',158)}
    resource=defaultdict(set)
    for r in index87('路线资源',158):resource[r['版本ID']].add(r['资源路径'])
    for area,cache in [('AT','路线核验574.json'),('CA','路线核验562.json')]:
        for r in load(H/cache)['rows']:
            tag=r['key'].split('_')[-1];fields=resource[r['id']]
            path=r['file'];f=file(path,r['sha'])
            q,km=lib.points(f)
            assert tag not in routes and not exclusion68(q).any()
            src={k:stock[k] for k in sorted(fields) if stock[k]['类别']in ('NASA','JAXA')}
            assert len(src)==2 and {v['类别']for v in src.values()}=={'NASA','JAXA'}
            ground={k:stock[k]['SHA256']for k in sorted(fields)if stock[k]['类别']=='独立测绘'}
            assert len(ground)==r['links']['独立测绘']
            if area=='CA':
                proof=ca.pop(r['id']);assert np.array_equal(proof['q'],q) and proof['raw']==r['sha'] and 30<=km<80
            else:assert 2<km<10
            routes[tag]=dict(sid=r['id'],path=path,raw=r['sha'],key=r['key'],area=area,dem=src,ground=ground,km=float(km),n=len(q),family_keys=[key(r['key'])])
    assert not ca and len(routes)==5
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
    assert len(rows) in (2,3) and len(set(r['area'] for r in rows.values()))==1
    area=next(iter(rows.values()))['area']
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
        if any(n in key(r['key']+' '+r['group']) for n in (['hochkoenig','hochkonig','hkultraks'] if area=='AT' else ['borealys','tremblante','odyssee100k'])) or any(r.get('raw')==v['raw']or key(r['key'])in v['family_keys']for v in rows.values()):reasons.append('family')
        if reasons:
            (hit if i<1672 or i in eligible else other).append(dict(i=i,key=r['key'],group=r['group'],why=reasons,metres=gaps[-1]))
    legal=[];basic=[];details=[]
    for j,s in enumerate(spec['splits'][:10]):
        assert s['area']=='full' and s['minimum_m']>5100
        tr=[i for i in s['train'] if i not in skip];ids=tr+eligible
        assert not {old[i]['group']for i in ids}&{old[i]['group']for i in s['test']}
        conflict=sorted({old[i]['group']for i in ids}&{r['group'] for r in hit})
        main=sorted({old[i]['group']for i in tr}&{r['group'] for r in hit})
        if not conflict:legal.append(j)
        if not main:basic.append(j)
        details.append(dict(fold=j,count=len(ids),nearest=min(gaps[i]for i in ids),blocked=conflict,base_nearest=min(gaps[i]for i in tr),base_blocked=main))
    assert set(legal)<=set(basic)
    print(area,legal,basic,len(hit),len(other),min(v['nearest']for v in details),flush=True)
    return dict(legal=legal or basic,models='TRDLS'if legal else 'TRLS',folds=details,blocked=hit,off_training=other)
def main():
    rows=get_sources()
    area={k:spatial({i:r for i,r in rows.items() if r['area']==k})for k in ['AT','CA']}
    _,_,skip=layout224()
    out=dict(rows=rows,allowed={k:area[v['area']]for k,v in rows.items()},skip=sorted(skip),space=SPACE140,extra=EXT,receipts=PIN,design=DES,code=sha(H/'space576.py'),sources={k:sha(H/k)for k in ('input224.py','new_ground_agent/load52.py','windows68.py','common87.py','space65.py','receipt574.py')})
    print(seal('space576.json',out))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-583/bundle583.py

同文位置 后期/bundle583.py

原文 SHA-256 8b3893b4f6df9c0ebf7c9f5a39138a271f5f9573194fe7cac6f5fb39fa44b7fa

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
 assert __debug__ and D.resolve()==D and D.parent.is_dir()
 audit=sys.argv[1:]==['--verify']
 if audit:assert W==D
 else:assert not D.exists()
 locked={'job582.py':'720518cc03d6b021480596ebe1e010e7cecffb3315daf0eb5738718c49727689','receipt582.py':'87f8b0f51b224fa2b6b3f2fdccad5245f8ffea3f57eafeebffb480d41032b27b','路线核验582.json':'af2d0d4236722b73ea1831bebdac31dd6f3ad487cc475dc0f107a1810196244b','new_ground_agent/公开增量留档580-583.json':'cee11f2a72e72cc0502e8ab88370a5cac5fb3c12fb3d4eb10234b71b8851d6eb'}
 for k,h in locked.items():assert sha(W/k)==h
 src=W/'new_ground_agent/公开增量留档580-583.json';data=json.loads(src.read_bytes())
 for file,h in data['proof'].items():
  assert Path(file).name==file and sha(src.parent/file)==h
  locked['new_ground_agent/'+file]=h
 names=set(locked)|{'采集接续583.md','bundle583.py'}
 root=D.parent.parent/'路线原料库';meta=json.loads((W/'路线核验582.json').read_bytes())
 assert data['received']['stage']==159==meta['end'] and data['independent_added']==0 and data['native_routes']==1
 assert len(data['source_index'])==58
 count=0
 for a in data['source_index']:
  if a.get('raw'):
   f=root/a['raw']
   assert f.resolve()==f and f.is_relative_to(root)and sha(f)==a['sha256']and f.stat().st_size==a['bytes'],f
   count+=1
 assert count==40
 main=meta['rows'][0];assert main['id']==data['received']['id']and main['sha']==data['received']['raw']
 stage=root/'待导入/暂存/e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
 for file,h in (meta['assets']|{main['file']:main['sha']}).items():
  pool=[stage/f'{j:06d}/变更'/file for j in range(159,0,-1)]+[root/'数据'/file]
  item=next(f for f in pool if f.is_file());assert item.resolve()==item and item.is_relative_to(root)and sha(item)==h
 files={}
 for k in names:
  f=W/k;assert f.suffix in ('.md','.py','.csv','.npz','.json','.jsonl','.partial')and f.is_relative_to(W)
  if f.suffix=='.py':compile(f.read_bytes(),k,'exec')
  files[k]=sha(f)
 assert all(k in files for k in locked)
 b=json.dumps(files,sort_keys=True,ensure_ascii=False,indent=1).encode('utf8');h=hashlib.sha256(b).hexdigest()
 print(len(files),sum((W/k).stat().st_size for k in files),h)
 if audit:
  assert sha(W/'接续清单583.json')==h;return
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[h]
 D.mkdir()
 for k,v in sorted(files.items()):
  f=D/k;assert f.resolve()==f and f.is_relative_to(D)
  f.parent.mkdir(exist_ok=True,parents=True)
  with (W/k).open('rb')as src,f.open('xb')as dst:shutil.copyfileobj(src,dst)
  assert sha(f)==v
 a=D/'接续清单583.json'
 with a.open('xb')as g:g.write(b)
 assert sha(a)==h
 print('verified',len(files))
if __name__=='__main__':main()
~~~~~

## 早期/采集接续-583/job582.py

同文位置 后期/job582.py

原文 SHA-256 720518cc03d6b021480596ebe1e010e7cecffb3315daf0eb5738718c49727689

~~~~~python
from common87 import *
import sys
TASK=L/'待导入/采集任务/terrain-20261227-582'
JOB=TASK/'job.json'
PIN='07a6bb1487bfc19a05d67ec027ca56f14ee99d6f070382233e2cdd4662a3f2c7'
def run():
 f=H/'new_ground_agent/香港文物径收件草案582.json';r=H/'new_ground_agent/香港文物径复核582.json'
 assert __debug__ and sha(f)==PIN and sha(r)=='02fbf2a2d7a3418d9502483422b1c387225d1a0616d72c79918efbc1692dc2eb'
 assert JOB.resolve()==JOB and not JOB.exists()and not(L/'待导入/写入.lock').exists()
 v,=load(f)['items'];audit=load(r)
 assert audit['clearance']['dist_m']<1. and audit['stage']==157
 assert v['来源编号']=='HKAMO-95'and v['下载地址']==audit['input']['url']and v['来源类型']=='公共步道'and v['已核对'] and v['运动类型']=='徒步'
 x=TASK/v['文件'];assert x.parent==TASK and x.resolve()==x and x.suffix=='.kml' and sha(x)==v['SHA256']==audit['geometry']['raw_sha']
 a=index87('路线来源',158);assert len(a)==4352
 assert not any(k['来源编号']==v['来源编号']or k['路线摘要']==v['SHA256'] for k in a)
 old={k['路径']:k for k in index87('资源',158)}
 for item in v['独立测绘']:
  b=item['资源路径'];assert old[b]['类别']=='独立测绘' and 'LiDAR-DTM-2020'in b and sha(S.locate(b))==old[b]['SHA256']
 assert len(set(q['资源路径']for q in v['独立测绘']))==4
 for source in ('JAXA','NASA'):
  n,=audit['sources'][source]['files']
  assert old[n]['类别']==source and sha(S.locate(n))==old[n]['SHA256']
 from lxml import etree
 tree=etree.parse(str(x),etree.XMLParser(no_network=True,resolve_entities=False))
 line,=tree.findall('.//{*}LineString/{*}coordinates')
 xy=np.array([list(map(float,c.split(',')[:2]))for c in line.text.split()])
 assert xy.shape==(175,2)and np.isfinite(xy).all()and not exclusion68(xy).any()
 axis=lib.single.dist(xy);assert max(np.diff(axis))<83
 km=axis[-1]/1000.;s=np.linspace(0,axis[-1],round(axis[-1]/20)*2+1)
 q=np.stack([np.interp(s,axis,c)for c in xy.T],axis=1)
 assert len(q)==235 and abs(km-audit['geometry']['km'])<1e-6 and not exclusion68(q).any()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[PIN,'--prepare']
  with JOB.open('xb')as fp:fp.write(f.read_bytes())
  assert sha(JOB)==PIN
 print(v['来源编号'],round(km,4),len(q),PIN)
if __name__=='__main__':run()
~~~~~

## 早期/采集接续-583/new_ground_agent/ahn583.py

同文位置 后期/new_ground_agent/ahn583.py

原文 SHA-256 cb4aa3077c7b80ac82db1e42a4c6c381f9d64c37fc73a93af830ce8799f5a68f

~~~~~python
"""Check independent support of a whole Dutch public route feature. No synthetic GPX/KML."""
from kml582 import lines,Transformer,selected
from nl580 import *
from urllib.parse import urlencode
from common87 import S,index87,lib
from windows68 import exclusion68
import numpy as np
from PIL import Image
from pyproj import network
network.set_network_enabled(False)
def route():
 a=lines()[914];v=np.array(a['geometry']['coordinates'][0]);assert a['properties']['ROUTENUMME']==12
 assert len([x for x in lines().values()if x['properties']['ROUTENUMME']==12])==1
 rd=Transformer.from_crs(28992,4326,always_xy=True,allow_ballpark=False)
 xy=np.column_stack(rd.transform(*v.T,errcheck=True))
 assert np.all(np.floor(xy)==[6,53])and not exclusion68(xy).any()
 ds=np.diff(lib.single.dist(xy));assert ds.max()<=200 and 2000<ds.sum()<10000
 n=np.maximum(1,np.ceil(ds/10).astype(int));ix=np.repeat(np.arange(len(ds)),n)
 t=(np.arange(len(ix))-np.repeat(np.cumsum(n)-n,n))/n[ix]
 dense=np.vstack([xy[:-1][ix]+np.diff(xy,axis=0)[ix]*t[:,None],xy[-1]])
 d=lib.single.dist(dense);q=np.stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,w)for w in dense.T],1)
 full=np.vstack([q,dense,xy])
 aa=np.column_stack(rd.transform(*full.T,errcheck=True,direction='INVERSE'))
 err=float(np.linalg.norm(aa[-len(xy):]-v,axis=1).max());assert err<.01
 return dict(path='frwalks',origin_sha=sha(source('frwalks',581)),projection=rd.get_last_used_operation().description,roundtrip_m=err,route=12,id=914,vertices=len(v),dense=len(dense),stations=len(q),length_m=float(d[-1]),max_step=float(ds.max()),station_hash=hashlib.sha256(np.asarray(q,dtype='<f8').tobytes()).hexdigest()),full,aa
def neighbors(aa):
 for a,b in ((0,0),(0,1),(1,0),(1,1)):
  x,y=(np.floor(aa/2.-.5).astype(int)+[a,b]).T
  yield x,y
def need(aa):
 return sorted(set((int(i),int(j))for x,y in neighbors(aa)for i,j in zip(x//1000,y//1000)))
def gridurl(i,j):
 assert 5<=i<140 and 154<=j<309
 m=2000*i;n=2000*j
 return PD+urlencode([('request','GetCoverage'),('service','WCS'),('version','2.0.1'),('coverageid','dtm_05m'),('subset',f'X({m},{m+2000})'),('subset',f'Y({n},{n+2000})'),('scalefactor','.25'),('format','image/tiff')])
def calls583():
 d,ll,aa=route();grids=need(aa);assert grids==[(101,289),(101,290),(102,289)]
 q=source('pddes');assert sha(q)=='32624544dbe4e39b13472d7de5a0bb37c936b8a5e9dda89c83f6507d41560ed5'
 z=validxml(q.read_bytes());assert z.findtext('.//{*}CoverageId')=='dtm_05m'and z.find('.//{*}Envelope').get('srsName').endswith('/28992')
 assert z.findtext('.//{*}pos')=='10000.250000 618749.750000'and 'NAP'in z.findtext('.//{*}description')
 inv=index87('资源',157);ahn=[t for t in inv if t.get('产品')=='AHN']
 cap,=[t for t in ahn if t['路径'].endswith('/ahn.xml')]
 f=S.locate(cap['路径']);assert sha(f)==cap['SHA256']==sha(source('pdcap'))
 assert 'creativecommons.org/publicdomain/zero/1.0/'in f.read_text('utf8')
 prior=[v for v in ahn if v['来源']];assert len(prior)==17 and prior[0]['来源']==gridurl(45,215)
 assert not {v['来源']for v in prior}&{gridurl(i,j)for i,j in grids}
 digests.update(r.get('SHA256')for r in inv)
 for i,j in grids:
  name=f'ahn_{i}_{j}';tiles[name]=(i,j)
  yield(name,gridurl(i,j),'tif',12000000)
def image(key,b,row):
 i,j=map(int,key.split('_')[1:])
 assert b[:4]in (b'II*\x00',b'MM\x00*')and row['sha']not in digests
 with Image.open(io.BytesIO(b))as im:
  assert im.size==(1000,1000)and im.mode=='F'
  tags=im.tag_v2
  assert tags[33550]==(2.,2.,0.)and tags[33922]==(0.,0.,0.,2000*i,2000*j+2000,0.)
  g={k:v for k,_,_,v in np.array(tags[34735][4:]).reshape(-1,4)}
  assert g[1025]==1 and g[3072]==28992 and g[3076]==9001
  data=np.array(im);nodata=np.float32(tags[42113]);valid=data!=nodata
  assert np.isfinite(data[valid]).all()and valid.any()and data[valid].min()>-50 and data[valid].max()<400
  row.update(grid=[i,j],crs=28992,spacing=2,valid=int(valid.sum()),void=int((~valid).sum()),nodata=str(nodata));data[~valid]=np.nan
 return data
digests=set();tiles={}
if __name__=='__main__':
 d,_,_=route();print(d['stations'],round(d['length_m'],2),round(d['max_step'],2),flush=True)
 run(583,'ahn',list(calls583()),{'service.pdok.nl'},'--get'in sys.argv,image)
~~~~~

## 早期/采集接续-583/new_ground_agent/amo582.py

同文位置 后期/new_ground_agent/amo582.py

原文 SHA-256 5a28fc39d6b8594715facd7a6dbcdbdcbd421d700e4093fcb5628b2c72201a69

~~~~~python
"""HK Development Bureau AMO. One public LineString feature remains a sub-section."""
from line581 import *
import traceback
sys.path.insert(0,str(P))
from hkplan149 import stock149,needs149,wgs149,xy149,pts149,np,index87
fname='hk-devb-htrails-heritage-trails-established-by-amo.json'
def find():
 a=T/'terrain-20261226-145'/fname;lic=T/'terrain-20261226-144/gov1.html';folder=where(582)[0]
 assert sha(P/'hkplan149.py')=='097a12e9ec79d4eb3f3da0409d4cc72e71f94e1628e5e4469d3dc112365e9391'
 assert a.resolve()==a and sha(a)=='457e2c5cc8bbf599d0d4fddfbcd32b7655d266a3618ac781805179e5d531b12f'
 assert lic.resolve()==lic and sha(lic)=='c901a8f56c42a4cbcb2502c10d3623309529500e38f5d6c247aab68c6149dde0'
 assert 'download, distribute, reproduce'in lic.read_text('utf8')
 cap=source('amocap',581);walk=source('amocapwalk',581)
 assert sha(cap)=='b5ab150f682797e44b1da462987c1dcd84478ad9715bc5b03f7a78b8e310208d'
 assert sha(walk)=='900984a20a66f83525e29099c1eec210ff82f44b09bdcfd02b5fdf19d7baa189'
 z=json.loads(a.read_bytes())['result'];base=z['resources'][0]['url'];assert z['organization']['title']=='Development Bureau'and base==list(plan())[-1][1]
 x=validxml(cap.read_bytes());assert any('TRUE'==''.join(t.itertext()).strip()and t.get('name')=='ImplementsResourceId'for t in x.findall('.//{*}Constraint'))
 q=json.loads(walk.read_bytes());assert q['crs']['properties']['name']=='EPSG:2326'
 v,=[f for f in q['features']if f['properties']['TRAIL_ID']==95]
 prop=v['properties'];assert prop['GmlID']=='HT_Polyline_20250121_161219.7'
 assert sum(k['properties']['TRAIL']==prop['TRAIL']for k in q['features'])==7
 u=next(hk())[1].split('?')[0]+'?'+urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',resourceID=prop['GmlID'],outputFormat='KML',typeNames='csdi:HT_Polyline_20250121_161219'))
 pts,=v['geometry']['coordinates'];p=np.array(pts)
 assert np.linalg.norm(np.diff(p,axis=0),axis=1).max()<=200
 points,km=pts149(wgs149(p));assert 2<km<10
 tiles=sorted(needs149(points));assert tiles==['11SW12B','11SW12D','11SW13A','11SW13C']
 reg=stock149()[1];existing={r['来源']for r in index87('资源',157)if r.get('产品')=='LiDAR-DTM-2020'}
 assert {reg[t]['url']for t in tiles}<=existing
 conf=dict(key='hkamo95',id='HKAMO-95',url=u,feature=prop,members=7,version=157,code=sha(N/'amo582.py'),catalog=sha(a),terms=sha(lic),cap=sha(cap),layer=sha(walk),tiles=tiles,folder=folder.name)
 return conf,p
def check582(b,conf,p):
 x=validxml(b)
 assert x.tag.endswith('kml')
 a,=x.findall('.//{*}Placemark')
 fields={r.get('name'):r.text for r in a.findall('.//{*}SimpleData')}
 assert a.findtext('{*}name')==conf['feature']['GmlID']
 for k in ('TRAIL_ID','TRAIL','TRAIL_TC'):assert str(fields[k]).strip()==str(conf['feature'][k]).strip()
 g,=x.findall('.//{*}LineString')
 xy=np.array([list(map(float,z.split(',')[:2]))for z in g.findtext('{*}coordinates').split()])
 assert xy.shape==p.shape
 err,sign=min((float(np.linalg.norm(xy149(xy)-p[::k],axis=1).max()),k)for k in (1,-1))
 assert err<.02
 pts,km=pts149(xy);assert sorted(needs149(pts))==conf['tiles']
 return dict(error_m=err,order=sign,n=len(xy),km=km,stations=len(pts)),xy
def execute():
 conf,p=find()
 f,log=where(582);u=conf['url'];pin=N/'香港文物径582.json'
 entries=index87('路线来源',157)
 assert u not in {t.get('下载地址')for t in entries}and conf['id']not in {t.get('来源编号')for t in entries}
 assert all(t['url']!=u for t in rows(582))
 assert pin.resolve()==pin and (not f.exists()or rows(582))
 if not pin.exists():
  assert '--get'not in sys.argv
  with pin.open('x',encoding='utf8')as w:json.dump(conf,w,indent=1,ensure_ascii=False)
 assert json.loads(pin.read_bytes())==conf
 print('registered',sha(pin),flush=True)
 if '--get'not in sys.argv:return
 read=Reader({'portal.csdi.gov.hk'});row=dict(key=conf['key'],url=u,plan=sha(pin),time=datetime.datetime.now(datetime.timezone.utc).isoformat())
 try:
  d=read.rules(u,row);b=read.get(u,row,3000000,d)
  assert b and row['sha']not in {t.get('路线摘要')for t in entries}
  check,xy=check582(b,conf,p);row.update(check)
  if not f.exists():f.mkdir(exist_ok=False)
  q=f/'582_amo95.kml';assert q.resolve()==q and q.parent==f and not q.exists()and not any(T.glob('terrain-*/'+q.name))
  with q.open('xb')as out:out.write(b)
  assert sha(q)==row['sha'];row['file']=q.name
 except (requests.RequestException,AssertionError,etree.Error,ValueError,RuntimeError,OSError,KeyError)as e:
  row['stop']=type(e).__name__;row['line']=traceback.extract_tb(e.__traceback__)[-1].lineno
 with log.open('a',encoding='utf8')as out:out.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(row['key'],row.get('http'),row.get('size'),row.get('error_m'),row.get('stop','ok'),flush=True)
if __name__=='__main__':execute()
~~~~~

## 早期/采集接续-583/new_ground_agent/ams581.py

同文位置 后期/new_ground_agent/ams581.py

原文 SHA-256 b724766b667b33e3594485308a91f9a21860a6a4fa15ea069e8a34932e93d4e2

~~~~~python
from nl580 import *
def records():
 q=source('nl_sport_hardlooproutes',581)
 assert sha(q)=='6c168bb8852afcde378afe555e72a94539c23f61c55043e054003d0dfc6fc011'
 x,=json.loads(q.read_bytes())['result']['results']
 v,=x['resources']
 assert x['authority']=='http://standaarden.overheid.nl/owms/terms/Amsterdam'and x['license_id']=='http://creativecommons.org/licenses/by/4.0/deed.nl'
 assert x['title']=='Hardlooproutes'and v['title']=='Hardlooproutes in Amsterdam'and int(v['size'])==123521
 assert v['url']=='https://e85bcf2124fb4437b1bc6eb75dfc3abf.objectstore.eu/dcatd/145941d7dc8740919b737741afe919c8'
 return [('amsterdam',v['url'],'json',123521)]
def check(k,b,row):
 assert len(b)==123521
 x=json.loads(b);assert x['type']=='FeatureCollection'and x['features']
 row.update(count=len(x['features']),agency='Gemeente Amsterdam, Sport en Bos',license='CC-BY-4.0')
if __name__=='__main__':
 u=records();run(581,'ams',u,{urlsplit(u[0][1]).netloc},'--get'in sys.argv,check)
~~~~~

## 早期/采集接续-583/new_ground_agent/api581.py

同文位置 后期/new_ground_agent/api581.py

原文 SHA-256 ed996a22bc1325c77721f455d380ca7b7a4071a07b51dcad7cefc9378f23da7d

~~~~~python
from nl580 import *
def runapi():
 u='https://data.overheid.nl/ondersteuning/data-publiceren/api'
 assert u in html.fromstring(source('nlsearch1',581).read_text('utf8')).xpath('//a/@href')
 run(581,'api',[('nlapi',u,'html',3000000)],{'data.overheid.nl'},'--get'in sys.argv)
if __name__=='__main__':runapi()
~~~~~

## 早期/采集接续-583/new_ground_agent/archive583.py

同文位置 后期/new_ground_agent/archive583.py

原文 SHA-256 69e7b83aac3f638f1d1ad6c9cad82497ad03d285f7a8b22b96ba8994b881c279

~~~~~python
"""Offline audit. Include only checked raw data, not RouteKit jobs or mutable intermediate files."""
from nl580 import *
sys.path.insert(0,str(P))
from common87 import index87
def recorded():
 item,=[v for v in index87('路线来源',159)if v.get('来源编号')=='HKAMO-95']
 ver=item['版本ID']
 meta=json.loads((N/'香港文物径复核582.json').read_bytes())
 assert ver=='a8b42266ede3df6e82c9-01'and item['路线摘要']==meta['geometry']['raw_sha']
 linked=[r for r in index87('路线资源',159)if r['版本ID']==ver]
 assert len(linked)==6 and {r['资源路径']:r['资源摘要']for r in linked}==meta['products']
 return dict(stage=159,id=ver,source='HKAMO-95',raw=meta['geometry']['raw_sha'],attachments=6)
def sealed():
 info={}
 for i in (580,581,582,583):
  f,log=where(i)
  catalog={sha(a):a.name for a in N.glob(f'{i}_*.json')}
  if i==582:catalog.update({sha(N/x):x for x in ('完整步道计划582.json','香港文物径582.json')})
  records=rows(i)
  assert len(records)==len(set(v['key']for v in records))
  data=[]
  for r in records:
   key=r['key'];assert r['plan']in catalog
   if 'file'in r:
    q=source(key,i);assert q.stat().st_size==r['size']
    data.append(dict(file=r['file'],sha=r['sha'],size=r['size'],origin=r['url']))
  info[str(i)]={'folder':f.name,'log':sha(log),'plans':catalog,'checked':data,'failed':[v['key']for v in records if v.get('stop')],'bytes':sum(v['size']for v in data)}
  print(i,len(records),len(data),info[str(i)]['bytes'])
 p=json.loads((N/'香港空间交叉582.json').read_bytes());assert p['total']==p['near_30']==235 and p['conflicts'][0]['key']=='HKAFCD-HK_1'
 q=json.loads((N/'荷兰步道资格583.json').read_bytes());assert q['spatial']['old']==1807 and q['source']['stations']==323
 evidence={f.name:sha(f)for f in N.glob('*58[0123].py')}
 evidence['增量采集说明580-583.md']=sha(N/'增量采集说明580-583.md')
 evidence['美国空闲复核583.json']=sha(N/'美国空闲复核583.json')
 for s in ('香港文物径收件草案582.json','香港文物径复核582.json','香港空间交叉582.json','香港同段确认582.json','荷兰步道资格583.json','荷兰地面核验583.json','荷兰缺口583.json'):evidence[s]=sha(N/s)
 evidence.update({f.name:sha(f)for f in N.glob('citations58[0123].jsonl')})
 doc=dict(branch='research-only',supplier=info,proof=evidence,independent_added=0,native_routes=1,do_not_use=['Natuurmonumenten protected content','fries_914 route lacks RouteKit input and DEM products','hkamo95 overlaps HKAFCD-HK_1'],prior_duplicate={'580_pdcap.xml':'AHN/20261225-001/供应方资料/ahn.xml'})
 doc['received']=recorded()
 from catalog583 import index
 doc['routekit']='1.0.1'
 doc['path_root']='路线原料库'
 doc['source_index']=index()
 z=N/'公开增量留档580-583.json'
 assert z.resolve()==z and z.parent==N
 if not z.exists():
  with z.open('x',encoding='utf8')as w:json.dump(doc,w,ensure_ascii=False,indent=1)
 assert json.loads(z.read_bytes())==doc;print(sha(z))
if __name__=='__main__':sealed()
~~~~~

## 早期/采集接续-583/new_ground_agent/audit582.py

同文位置 后期/new_ground_agent/audit582.py

原文 SHA-256 c78dbefcc5403f6bd8514f6ff1cfd0611c5ad2f7cd61d4dd61dd5ce83b9aa653

~~~~~python
from amo582 import *
from common87 import S,lib,ROOT87
from hksupply149 import coverage149
from input224 import fetch224
from verify import oldpoints,Proximity
from build52 import windows
from windows68 import cart,code68,exclusion68
def arr(a):return hashlib.sha256(np.asarray(a,dtype='<f8').tobytes()).hexdigest()
def kml():
 conf,p=find();f=source('hkamo95',582)
 assert sha(f)=='ae85eddbae6b9a3c4f29f81295bc22567f122aefdf1b944a97c863a9b3f2e500'
 a,xy=check582(f.read_bytes(),conf,p)
 ds=np.diff(lib.single.dist(xy));n=np.maximum(1,np.ceil(ds/10.).astype(int))
 i=np.repeat(np.arange(len(n)),n);t=(np.arange(len(i))-np.repeat(np.cumsum(n)-n,n))/n[i]
 dense=np.vstack([xy[:-1][i]+np.diff(xy,axis=0)[i]*t[:,None],xy[-1]])
 q,km=pts149(dense);allpts=np.vstack([xy,dense,q])
 assert 2<=km<10 and ds.max()<=200 and not exclusion68(allpts).any()
 meta=dict(**a,km_densified=km,max_step_m=float(ds.max()),raw_sha=sha(f),xy_sha=arr(xy),dense_sha=arr(dense),station_sha=arr(q),dense_n=len(dense),q_n=len(q))
 return conf,f,allpts,q,meta
def evidence():
 conf,f,allpts,q,meta=kml()
 pool=index87('资源',157);reg=stock149()[1]
 dtm={v['来源']:v for v in pool if v.get('产品')=='LiDAR-DTM-2020'and v['路径'].endswith('.zip')}
 files={};refs=[];used={}
 for k in conf['tiles']:
  v=dtm[reg[k]['url']];z=S.locate(v['路径']);assert sha(z)==v['SHA256']
  files[k]=(z,v['SHA256']);used[v['路径']]=v['SHA256']
  refs.append(dict(资源路径=v['路径'],关联依据='香港发展局古物古迹办事处文物径 TRAIL_ID 95 的原始 KML 单条分线。按原点序在 HK1980 检查约 10 米站及全部原顶点、加密点，0.5 米地面图幅 '+k+' 实际参与四邻插值。'))
 assert sorted(needs149(q))==sorted(needs149(allpts))==conf['tiles']
 gt=coverage149(q,files);gt2=coverage149(allpts,files);assert gt.all()and gt2.all()
 meta.update(stations_ok=int(gt.sum()),total_checks=int(len(allpts)),valid_checks=int(gt2.sum()))
 models={}
 for typ in ('JAXA','NASA'):
  tiles={v['路径']:v for v in pool if v['类别']==typ and (v['西南角经度'],v['西南角纬度'])==(114,22)}
  assert len(tiles)==1
  rd=lib.Reader(tiles,typ);h=fetch224(q[::2],rd)
  assert h is not None and np.isfinite(h).all() and not rd.gaps and np.array_equal(h,fetch224(q[::2][::-1],rd)[:,::-1])
  for k in rd.used:
   v=tiles[k];assert sha(S.locate(k))==v['SHA256'];used[k]=v['SHA256']
  models[typ]=dict(shape=list(h.shape),sha=arr(h),files=sorted(rd.used))
 ev=conf['feature'];idx=json.loads((P/'政府步道许可145.json').read_bytes())['items'][fname]
 row=next(r for r in rows(581)if r['key']=='amocapwalk')
 evidence=[dict(来源=idx['url'],页面摘要=idx['sha'],摘录='Heritage trails established by the Antiquities and Monuments Office, Development Bureau'),dict(来源=row['url'],页面摘要=row['sha'],摘录=json.dumps(ev,ensure_ascii=False,separators=(',',':')))]
 detail='香港特别行政区政府发展局古物古迹办事处，Heritage trails established by the Antiquities and Monuments Office, Development Bureau。知识产权归香港特别行政区政府及相关机构所有。https://data.gov.hk/en/terms-and-conditions 。同名 A 段在官方层有 7 个线要素，本原件仅为 TRAIL_ID 95 分线，不能代表整段。CSDI 官方 KML 的点序相对 EPSG:2326 整层方向相反，按原件保留。'
 rec=dict(来源类型='公共步道',来源编号=conf['id'],赛事或发布机构='香港发展局古物古迹办事处',组别或线路='中西區文物徑 - 西區及山頂線A段（分线 95）',国家或地区='中国香港',运动类型='徒步',运动依据='政府文物径 Heritage trails，CSDI 线要素 TRAIL_ID 95，TRAIL_TC '+ev['TRAIL_TC'],年份=None,年份依据='政府公共步道无赛事年份',来源页=idx['url'],下载地址=conf['url'],文件=f.name,SHA256=sha(f),已核对=True,证据=evidence,补充证据=detail,独立测绘=refs)
 print('data validated',meta['stations_ok'],len(used),flush=True)
 return rec,allpts,dict(scope='public section only, no official qualification',root=ROOT87,stage=157,method=sha(N/'audit582.py'),input=conf,geometry=meta,products=used,sources=models)
def write(name,b):
 x=N/name;assert x.resolve()==x and x.parent==N
 if not x.exists():
  with x.open('x',encoding='utf8')as out:json.dump(b,out,indent=1,ensure_ascii=False)
 assert json.loads(x.read_bytes())==b;print(name,sha(x),flush=True)
def audit():
 raw,allpts,doc=evidence()
 write('香港文物径收件草案582.json',dict(items=[raw]))
 labels,pts=oldpoints();m=Proximity(labels,pts).check(allpts)
 w,codes=windows()
 gap=float(w.query(cart(allpts))[0].min())
 m.update(total=len(pts),window_m=gap,window_grid=len(codes&set(code68(cart(allpts)))))
 doc.update(clearance=m)
 print(m,flush=True);write('香港文物径复核582.json',doc)
if __name__=='__main__':audit()
~~~~~

## 早期/采集接续-583/new_ground_agent/audit583.py

同文位置 后期/new_ground_agent/audit583.py

原文 SHA-256 39b44a6ad7c48ca2642e05be8b20f33193b4a484fd3f3fec06b96237c4748d47

~~~~~python
from ahn583 import *
from verify import oldpoints,Proximity
from build52 import windows
from windows68 import cart,code68
def lock(name,value):
 f=N/name;assert f.resolve()==f and f.parent==N
 if not f.exists():
  with f.open('x',encoding='utf8')as s:json.dump(value,s,ensure_ascii=False,indent=1)
 assert json.loads(f.read_bytes())==value
 print(name,sha(f),flush=True)
def eligibility():
 detail,ll,rd=route();labs,points=oldpoints();m=Proximity(labs,points).check(ll)
 win,codes=windows();m.update(window_m=float(win.query(cart(ll))[0].min()),window_grid=len(codes&set(code68(cart(ll)))),old=len(labs))
 pool=index87('资源',157)
 missing={k:not any(t['类别']==k and (t['西南角经度'],t['西南角纬度'])==(6,53)for t in pool)for k in ('JAXA','NASA')}
 doc=dict(stage=157,method=sha(N/'audit583.py'),stationing=sha(N/'ahn583.py'),plan=sha(N/'583_ahn.json'),source=detail,spatial=m,dem_missing=missing)
 print(m,missing,flush=True);lock('荷兰步道资格583.json',doc)
def assess():
 d,ll,rd=route();n=d['stations'];grids=list(calls583());known={}
 for key,u,*_ in grids:
  r=[z for z in rows(583)if z['key']==key and 'file'in z]
  if not r:continue
  row,=r;assert row['url']==u and row['plan']==sha(N/'583_ahn.json')
  f=source(key,583)
  known[tiles[key]]=image(key,f.read_bytes(),row)
 pending=np.zeros(len(rd),int);ok=np.zeros(len(rd),int)
 for x,y in neighbors(rd):
  for i,j in tiles.values():
   use=(x//1000==i)&(y//1000==j)
   if (i,j)not in known:pending[use]+=1;continue
   ok[use]+=np.isfinite(known[i,j][999-y[use]%1000,x[use]%1000])
 detail=dict(stations=n,sites=len(rd),read=len(known),need=len(grids),station_full=int((ok[:n]==4).sum()),full=int((ok==4).sum()),station_wait=int((pending[:n]>0).sum()),station_void=int(((pending[:n]==0)&(ok[:n]!=4)).sum()),receipts=sha(where(583)[1]),metadata=sha(N/'荷兰步道资格583.json'))
 print(detail,flush=True)
 if '--seal'in sys.argv:lock('荷兰地面核验583.json',detail)
if __name__=='__main__':
 if '--coverage'in sys.argv:assess()
 else:eligibility()
~~~~~

## 早期/采集接续-583/new_ground_agent/can581.py

同文位置 后期/new_ground_agent/can581.py

原文 SHA-256 487e45f76e094e7f5a4df41353f254db27eeef5976808992546d58788343e507

~~~~~python
from nl580 import *
from urllib.parse import urlencode
def canada():
 q=P/'公用目录156.json'
 assert sha(q)=='c555ee9d941e15136313e43eee0e2020b52498ecc707045a3578febcc27d948e'
 docs=json.loads(q.read_bytes())
 u='<source-url>
 for name,row in docs.items():
  src=T/'terrain-20261226-156'/name
  assert src.resolve()==src and sha(src)==row['sha']and row['url'].startswith(u)
 for k,s in [('caformat',dict(fq='res_format:GPX',rows=50)),('casentiers',dict(q='sentiers pédestres',rows=50))]:
  uri=u+urlencode(s)
  assert not any(v['url']==uri for v in docs.values())
  yield k,uri,'json',5000000
def check(k,b,row):
 q=json.loads(b);assert q.get('success')is True and isinstance(q['result']['results'],list)
 row['count']=q['result']['count']
if __name__=='__main__':run(581,'can',list(canada()),{'open.canada.ca'},'--get'in sys.argv,check)
~~~~~

## 早期/采集接续-583/new_ground_agent/catalog581.py

同文位置 后期/new_ground_agent/catalog581.py

原文 SHA-256 65c508c1ff899d3947345d26cbf798ce4963e1b58b93c742b953d45c9a407ee2

~~~~~python
from nl580 import *
src=source('nlgov',581)
urls=set(urljoin('https://data.overheid.nl/',v)for v in html.fromstring(src.read_text('utf8')).xpath('//a/@href'))
items=['https://data.overheid.nl/zoek','https://data.overheid.nl/ondersteuning/data-gebruiken/zoeken-naar-data']
assert set(items)<=urls
if __name__=='__main__':
 run(581,'catalog',[('nlsearch'+str(i),u,'html',3000000)for i,u in enumerate(items)],{'data.overheid.nl'},'--get'in sys.argv)
~~~~~

## 早期/采集接续-583/new_ground_agent/catalog583.py

同文位置 后期/new_ground_agent/catalog583.py

原文 SHA-256 56d28bb6943ecc7cacabec6cf4d0eff35cab810898c76ba58c55c8a179446b70

~~~~~python
"""One line per original public citation, failed request, reuse or raw attachment."""
from nl580 import *
sys.path.insert(0,str(P))
from common87 import S,index87
def rule(i,k):
 if k.startswith('pd')or k.startswith('ahn_'):
  return 'PDOK / Rijkswaterstaat, AHN4 DTM','CC0 1.0','https://creativecommons.org/publicdomain/zero/1.0/deed.nl','580_pdcap.xml','既有能力资料同摘要，不重复收件'if k=='pdcap'else '公开产品说明'if k=='pddes'else '固定 2 km 图块，2 m 像元。仅作库存候选，整条参考有缺口'
 if i==580:
  return 'Natuurmonumenten','站方版权声明限制复制及使用','https://www.natuurmonumenten.nl/disclaimer','580_disclaimer.html','仅核实网页和限制，不入库、不分发、不取 GPX'
 if k in ('chgov','begov','nzgov','salida','ouray','silverton','cotrex'):
  return dict(chgov='opendata.swiss',begov='data.gov.be',nzgov='catalogue.data.govt.nz',salida='Chaffee County tourism',ouray='Visit Ouray',silverton='Silverton tourism',cotrex='Colorado Trail Explorer')[k],'未核准路线再利用许可',None,None,'仅供给入口，网址本身不构成授权'
 if k in ('lcsd','amo','lcsdcap','amocap','amocapwalk','lcsdcapwalk','hkamo95'):
  author='香港特别行政区政府康乐及文化事务署'if k.startswith('lcsd')else '香港特别行政区政府发展局古物古迹办事处'
  return author,'香港政府资料开放条款，须按要求注明来源及知识产权归属','https://data.gov.hk/en/terms-and-conditions','terrain-20261226-144/gov1.html','原生 KML 仅登记分线，关联 4 幅独立测绘和 2 个整度单源'if k=='hkamo95'else '公开目录、能力说明或政府整层证据，不以目录单独认定路线'
 if k in ('friescap','frwalks','utrcap')or k.startswith('fries_'):
  return 'Provincie Utrecht'if k=='utrcap'else 'Provincie Fryslân','Public Domain Mark 1.0，公有领域标记','https://creativecommons.org/publicdomain/mark/1.0/deed.nl','581_nlwandelroutes.json','官方 WFS 目录或整层。未转换格式，不提交路线'
 if k=='amsterdam':
  return 'Gemeente Amsterdam, Sport en Bos','CC BY 4.0','https://creativecommons.org/licenses/by/4.0/deed.nl','581_nl_sport_hardlooproutes.json','目录声明授权，但未取路线文件'
 if k.startswith('nl'):
  return 'data.overheid.nl','CC0，限政府门户目录本身，链接产品按各自许可','https://data.overheid.nl/ondersteuning/data-publiceren/api','581_nlapi.html','目录查询，仅作来源及许可依据'
 if k.startswith('ca'):
  return 'Open Government Canada','仅目录检索，链接数据须逐产品确认许可','https://open.canada.ca/en/open-government-licence-canada',None,'查询依据，无路线入库'
 if k in ('annemasse','chlo','hermine'):
  return 'Annemasse Agglo'if k=='annemasse'else 'Ville de Saint-Malo','Licence Ouverte 2.0'if k=='annemasse'else 'Licence Ouverte','https://www.data.gouv.fr/','terrain-20261226-195/catalogue0.json','按访问指引停止，未取 GPX'
 if k=='luivv':
  return 'Ministère de l’Economie – Direction générale du tourisme','CC0 1.0','https://creativecommons.org/publicdomain/zero/1.0/','terrain-20261226-193/liste2.json','IVV 路线原包未接收'
 raise ValueError(k)
def notes(r):
 if 'file'in r:return '核验通过'
 if 'duplicate'in r:return '同摘要，引用 '+r['duplicate']
 if r.get('allowed')is False:return 'robots 明示禁止，未读取目标'
 if r.get('robots',{}).get('http')in (401,403,429):return 'robots 请求受限，停止该站'
 if r['key']=='ahn_102_289':return '240 秒总时限，未写原件，见同原件重试回执'
 if r['key']=='nzgov':return '不符合有效门户页面条件，未保存'
 if r.get('http')in (301,302,307,308):return '重定向，未跟随'
 return r.get('reason')or ('HTTP '+str(r['http'])if r.get('http')else r.get('stop'))
def index():
 ver='a8b42266ede3df6e82c9-01'
 path,=[x['目标路径']for x in index87('路线分类',159)if x['版本ID']==ver]
 link=[x for x in index87('路线资源',159)if x['版本ID']==ver]
 base=T.parent.parent
 output=[]
 for i in (580,581,582,583):
  folder,log=where(i)
  for r in rows(i):
   key=r['key'];by,license,ref,proof,scope=rule(i,key)
   rel=source(key,i).relative_to(base).as_posix()if 'file'in r else None
   evidence=None;digest=None
   if proof:
    fp=T/proof if '/'in proof else where(int(proof[:3]))[0]/proof
    assert fp.resolve()==fp and fp.is_file();evidence=fp.relative_to(base).as_posix();digest=sha(fp)
   row=dict(batch=i,key=key,provider=by,source=r['url'],plan=r['plan'],license=license,license_url=ref,proof=evidence,proof_sha256=digest,scope=scope,received=r.get('time'),http=r.get('http'),status=notes(r),raw=rel,sha256=r.get('sha')if rel else None,bytes=r.get('size')if rel else 0,receipt=log.name)
   if key=='hkamo95':
    row.update(logical_path=path,stage=159,version=ver,actual_path=S.locate(path).relative_to(base).as_posix(),associated=[dict(logical=t['资源路径'],sha=t['资源摘要'],actual=S.locate(t['资源路径']).relative_to(base).as_posix())for t in link])
   if key=='pdcap':
    p='其他数据源/独立测绘/荷兰/PDOK/AHN/20261225-001/供应方资料/ahn.xml'
    assert sha(S.locate(p))==row['sha256'];row['indexed_duplicate']=p
   output.append(row)
 return output
if __name__=='__main__':print('sources validated',len(index()))
~~~~~

## 早期/采集接续-583/new_ground_agent/ckan581.py

同文位置 后期/new_ground_agent/ckan581.py

原文 SHA-256 5921f667a61a83ec3f6d7dcb62a54557fa928d25b64c9aa73a7732779b80a79c

~~~~~python
from nl580 import *
base='https://data.overheid.nl/data/api/3/'
def validate(k,b,row):
 d=json.loads(b)
 assert d.get('success')is True
 row['count']=d['result']['count']
if __name__=='__main__':
 assert base in html.fromstring(source('nlapi',581).read_text('utf8')).xpath('//a/@href')
 run(581,'ckan',[('nl'+k,base+'action/package_search?q='+k+'&rows=40','json',5000000)for k in ('gpx','wandelroute','wandelroutes')],{'data.overheid.nl'},'--get'in sys.argv,validate)
~~~~~

## 早期/采集接续-583/new_ground_agent/co581.py

同文位置 后期/new_ground_agent/co581.py

原文 SHA-256 b1532506dbd853a88849265c77abdeda2b391caae68ecee8907cfb81bec3b57f

~~~~~python
from nl580 import *
def entries():
 f=N/'美国空闲格网155.json';assert sha(f)=='0ff618c748ac942de84e1f7e85c177199687a47e23009225377a2c1b362150ef'
 arr=json.loads(f.read_bytes())['partial_prior_screen']
 assert sum(not a['blocked']and a['group']in ('-107_38','-108_37','-108_38')for a in arr)==55
 domains={'cotrex':'trails.colorado.gov','salida':'www.colorfulcolorado.com','ouray':'www.visitouray.com','silverton':'www.silvertoncolorado.com'}
 prev={urlsplit(t.get('source')or'').netloc for z in P.glob('供给查询*.json')for t in json.loads(z.read_bytes()).values()if isinstance(t,dict)}
 prior=prev|{urlsplit(r['url']).netloc for i in (580,581,582,583)for r in rows(i)}
 assert not set(domains.values())&prior
 return [(k,'https://'+h+'/','html',3200000)for k,h in domains.items()]
if __name__=='__main__':
 calls=entries();run(581,'co',calls,{urlsplit(x[1]).netloc for x in calls},'--get'in sys.argv)
~~~~~
