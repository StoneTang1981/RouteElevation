# 早期研究与原料接入 · 7

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/官方线路对照-01/复算工具/pair87.py

原文 SHA-256 2220858cf46a324a9ac43511219c44e9cc6a9b4eb5ea05161521788d3f72f4f9

~~~~~python
"""The morning table used R36 fitted on its entire development pool. Use its historical group holdouts for a separate comparison."""
from evaluate87 import *
TARGETS=('pub','survey')
METHODS=['base','R36','hold36',L,'C4231',S,'S4321','S4379']
def context(f,lock):
    assert f==f.resolve()
    assert sha(f/'复测核对.json')==lock=='f46f23312834b187e4fcd60fc402982d88adee66d045cb0e03d027d77ae39f89'
    rec=doc(f/'复测核对.json')
    assert sha(HERE/'evaluate87.py')==rec['script']
    for k,h in rec['files'].items():assert sha(f/k)==h
    rows=facts(f,rec['prior'])
    wide=read(f/'逐场复测.csv')
    assert [q['version']for q in rows]==[v['version']for v in wide]
    return rows
def paired(rows):
    home=root(10);path=home/'研究清单36.json'
    assert sha(path)=='3e7ee6112be8975f29cd2aeb247d256427b0f66d3d32321e3d44f064b99933f1'
    meta=doc(path)
    for k in ('训练冻结36.json','地表逐线36.csv','fit36.py','rate36.npz'):assert sha(home/k)==meta[k]
    old=doc(home/'训练冻结36.json')
    assert old['models']['rate']==meta['rate36.npz']and old['source']=='JAXA'
    groups=dict(zip(old['train'],old['groups'],strict=True));assert len(groups)==1223
    test={r['fold']:r for r in old['trace']if r['region']=='full'}
    for v in test.values():
        assert {groups[k]for k in v['train']}.isdisjoint({groups[k]for k in v['test']})
    prev={(r['key'],r['method']):r for r in read(home/'地表逐线36.csv') if r['region']=='full'}
    current=doc(checked(15,'空间冻结65.json'))['splits']
    catalog=doc(checked(15,'扩样折52.json'))['rows']
    index={r['key']:i for i,r in enumerate(catalog)}
    matched=[];individual=[]
    for r in rows:
        k=r['key'];j=r['fold']
        assert bool(r['reference'])==(k in groups)==(k in index)
        if k not in groups:continue
        v=prev[k,'rate'];base=prev[k,'base']
        assert int(v['fold'])==j and k in test[j]['test'] and k not in test[j]['train']
        assert index[k]in current[j]['test']and index[k]not in current[j]['train']
        close(v['km'],r['km2'])
        close(fields(base,['up','down']),r['values']['base'][1:])
        oldvalue=fields(v,['up','down'])
        assert abs(float(v['meter'])-np.max(np.abs(oldvalue-r['values']['survey'][1:])))<1.e-6
        a=dict(r,values={**r['values'],'hold36':np.r_[np.nan,oldvalue]})
        matched.append(a)
        line={key:r[key]for key in ('id','key','event','fold','version')}
        line.update(level=v['level'],training36=1,original_fold=int(v['fold']))
        for m in ['pub','survey',*METHODS]:
            for t,field in enumerate(['up','down'],1):line[m+'_'+field]=a['values'][m][t]
        individual.append(line)
    assert len(matched)==len({groups[r['key']]for r in matched})==15
    stats=[]
    for ref in TARGETS:
        z=values(matched,ref)[:,1:]
        for k in METHODS:
            ab=abs(values(matched,k)[:,1:]-z)
            for y,which in enumerate(['up','down']):
                rel=ab[:,y]/z[:,y]
                other=abs(values(matched,'hold36')[:,y+1]-z[:,y])
                d=ab[:,y]-other
                result=dict(target=ref,model=k,metric=which,n=len(d),p50=np.median(rel),mean=np.mean(rel),p90=np.percentile(rel,90),mae_m=ab[:,y].mean(),
                            better=int((d<-1.e-6).sum()),worse=int((d>1.e-6).sum()),tie=int((abs(d)<=1.e-6).sum()))
                if k!='hold36':
                    u=np.random.default_rng(20261226).integers(0,len(d),(10000,len(d)))
                    lo,hi=np.percentile(d[u].mean(axis=1),[2.5,97.5])
                    result.update(delta=d.mean(),lo=lo,hi=hi)
                else:result.update(delta=0.,lo='',hi='')
                stats.append(result)
                if ref=='survey'and k in ['hold36',S,'S4321','S4379']:print(result)
    return individual,stats
def main():
    f=Path(sys.argv[1]).absolute();lock=sys.argv[2]
    assert not f.is_relative_to(D.parent)
    rows=context(f,lock)
    indiv,stats=paired(rows)
    save(f/'同折升降15.csv',indiv);save(f/'同折配对汇总.csv',stats)
    write(f/'同折核对.json',dict(score=lock,script=sha(HERE/'pair87.py'),files={n:sha(f/n)for n in ['同折升降15.csv','同折配对汇总.csv']}))
    print(sha(f/'同折核对.json'))
if __name__=='__main__':main()
~~~~~

## 早期/官方线路对照-01/复算工具/predict87.py

原文 SHA-256 9faaee15ecc139008ad45c41b9e58b38b926544a86dfc393c92ec5f6c26d1dfd

~~~~~python
"""One JAXA-only inference run. No ground labels or announcement figures used."""
from source87 import *
from time import perf_counter
def assignments(f,h):
    assert sha(f/'补充分折.json')==h=='766db78e9fcf89c61cb785e1be61274c05c0a9d0288e536b24bb86d12162e260'
    alt=doc(f/'补充分折.json');a=doc(f/'复测分折.json')
    assert alt['prior']==sha(f/'复测分折.json')=='d5dc282abbd45455ad8b68d741b6851aefaa660bdfe30b2553d0f86a01623955'
    assert all(sha(HERE/k)==v for k,v in {**a['protocol'],**alt['extra']}.items())
    for k,v in a['data'].items():assert sha(f/k)==v
    assert a['seed']==list(SEEDS)and a['models']==WEIGHTS==sha(checked(18,'卷积权重冻结76.json'))
    assert a['main']==SEEDS[0]and len(a['rows'])==33
    index=read(f/'隔离复核.csv')
    for r in a['rows']:
        r['strict']=int(r['fold']>=0)
        if not r['strict']:
            assert r['id']==28 and alt['fold']==5
            r['fold']=alt['fold']
        v,=[z for z in index if z['key']==r['key'] and int(z['fold'])==r['fold']]
        assert int(v['valid'])==r['strict'] and float(v['route_gap_m'])>5100 and float(v['window_gap_m'])>5300
        assert int(v['training_family'])==int(v['training_grid'])==int(v['window_grid'])==0
    return a
def run(f,h):
    assert f==f.resolve()and not f.is_relative_to(D.parent)
    config=assignments(f,h)
    lib,net=sdk()
    import test36
    assert Path(test36.__file__).resolve()==root(10)/'test36.py'
    old=test36.models36()['rate']
    model=doc(checked(18,'卷积权重冻结76.json'))
    assert model['plan']==sha(checked(18,'训练冻结76.json'))
    @lru_cache(None)
    def layer(j,seed):
        u=net.model63(doc(checked(15,f'局部65s{seed}_{j}.json')))
        nets={}
        for kind in 'CS':
            key=f'卷积76{kind}s{seed}_{j}'
            md=checked(18,key+'.json');fp=checked(18,key+'.npz');t=doc(md)
            assert sha(md)==model['weights'][md.name]and t['case']==[kind,j,seed]and t['purpose']=='development'
            assert t['hash']==sha(fp)and t['plan']==model['plan']
            with np.load(fp,allow_pickle=False)as a:nets[kind]={k:a[k].astype(float)for k in a}
            assert sum(a.size for a in nets[kind].values())==3187
        return u,nets
    tiles={r['路径']:r for r in journal('资源')if r['路径']in config['tiles']}
    assert len(tiles)==40 and all(a['类别']=='JAXA' and a['产品版本']=='aw3d30-v3.2'and sha(safe(k))==a['SHA256']==config['tiles'][k]for k,a in tiles.items())
    profiles={};table=[];log=[];clock=perf_counter()
    for row in config['rows']:
        id0=row['id'];j=row['fold']
        pts,=lib.single.segments(raw(row))
        resources={k:tiles[k]for k in row['tiles']}
        assert all(lib.lib.locate(k)==safe(k) for k in resources)
        sampler=lib.Reader(resources,'JAXA')
        def calculate(q):
            km=lib.single.dist(q)[-1]/1000.;p=lib.single.grid(q,20)
            close(km,row['km'],1e-8)
            assert len(p)==row['n']
            raw_z=sampler(p);hh,gaps=lib.field(p,sampler)
            assert not gaps and not sampler.gaps and np.isfinite(hh).all()and hh.shape==(87,len(p))
            base=lib.rc.prior(p,hh,km,lib.weights)[0]
            reference=test36.bench30(q,sampler,{'rate':old})
            close(reference['base'],base)
            z={'direct':raw_z,'base':base,'R36':reference['rate']}
            for seed in SEEDS:
                u,m=layer(j,seed)
                y=net.correction63(p,hh[:9],base,km,u)
                z['L'+str(seed)]=y
                for mode in 'CS':
                    z[mode+str(seed)]=net.adjust76(p,hh[:9],y,km,m[mode],mode)[0]
            for key,v in z.items():
                assert len(v)==len(p) and np.isfinite(v).all()
                if key!='direct':
                    close(v[[0,-1]],hh[0,[0,-1]])
                    assert net.half66(v)<=net.half66(hh[0])+1.e-6
            return km,z
        km,z=calculate(pts);km_r,rev=calculate(pts[::-1])
        assert set(z)==set(rev)and len(z)==12 and not sampler.gaps and sampler.used==set(resources)
        for tag,y in z.items():
            l,up,dn=metric(y,km)
            a,b,c=metric(rev[tag],km_r)
            delta=max(float(abs(y-rev[tag][::-1]).max()),abs(b-dn),abs(c-up),abs(a-l)*1000.)
            assert l>=km and delta<1.e-5 and abs(up-dn-y[-1]+y[0])<1.e-6,(id0,tag,delta)
            table.append(dict(id=id0,key=row['key'],fold=j,strict=row['strict'],method=tag,km2=km,km3=l,up=up,down=dn,n=len(y),reverse_m=delta))
        profiles[str(id0)]=np.stack(list(z.values()))
        log.append(dict(id=id0,fold=j,tiles=sorted(sampler.used),n=len(pts)))
        print(id0,row['key'],round(perf_counter()-clock,2),flush=True)
    assert len(profiles)==33 and len(table)==396
    with (f/'同线剖面.npz').open('xb')as out:np.savez_compressed(out,**profiles)
    save(f/'推理明细.csv',table)
    write(f/'预测冻结.json',dict(script=sha(HERE/'predict87.py'),input=h,tags=list(z),route=log,
        files={k:sha(f/k)for k in ['推理明细.csv','同线剖面.npz']},max_reverse=max(v['reverse_m']for v in table)))
    print('done',len(table),sha(f/'预测冻结.json'))
if __name__=='__main__':run(Path(sys.argv[1]).absolute(),sys.argv[2])
~~~~~

## 早期/官方线路对照-01/复算工具/readout87.py

原文 SHA-256 37781db4879261132223fca40ea82cfe46cb33646abf294542d685ebf0759e24

~~~~~python
from source87 import *
def make(f):
    rows=read(f/'逐场复测.csv')
    one=read(f/'同组汇总.csv')
    index={(r['group'],r['target'],r['model']):r for r in one}
    pct=lambda v:f'{float(v)*100:.3f}%'
    label={'2D':'球面二维','direct':'JAXA 直接采样','base':'1.4.0','R36':'早间 R36','L4231':'局部 L','C4231':'卷积 C','S4231':'最新 S'}
    parts=['''# 33 场官方原线对照　早间 R36 与最新剖面模型

2026-12-26　[打开 Excel](33场官方线路复测.xlsx)　[逐场原始精度表](明细/逐场复测.csv)　[重算与口径](重算说明.md)

**新模型比上一版局部模型 L 更接近官方升降，但与早上的 R36 相比，没有整体改善。** 距离变化很小，爬升和下降的典型差距略有增加。33 条中 15 条的升降同时更接近公告，18 条同时偏离更多。升降均在公告 ±3% 内的依旧有 16 场，厦门进入范围，天津盘山移出。计数只解释公告差异。

最新 S 是研究 18 第 76 轮的多尺度网络，研究 19 只检查了其误差。主种子 4231 沿用之前的指定值。早间 06:40 的工作簿包含 33 场、33 个不同家族。原始 GPX 共 319,661 点，水平里程合计 2,723.412 公里。没有修改原始文件与公告。本次以 JAXA 为唯一 DEM，未调参，未使用正式预留。深圳 100 未列入早间工作簿。

## 同一批原线与公告的绝对相对差

每场等权，单位为百分比。表中的三项中位数和两个 P90 分别计算，最后一列要求同一场的升降同时在 ±3% 内。距离为各自剖面的三维里程，首行为二维。直接采样保留了更多未经抑制的起伏，里程最接近公告时爬升差仍很大。

|方法|里程中位数|爬升中位数|下降中位数|爬升 P90|下降 P90|升降均在范围内|
|---|---:|---:|---:|---:|---:|---:|''']
    for k,v in label.items():
        r=index['全部 33','pub',k]
        parts.append('|'+v+'|'+'|'.join(pct(r[name])if r[name]else '—'for name in ['km_p50','up_p50','down_p50','up_p90','down_p90'])+'|'+(r['within3']or '—')+'|')
    parts.append('''
S 相比 R36 的爬升与下降变化量中位数均为 11.60 米，最大为香港西贡 50 的 46.28 米。这里取两种计算结果之差的绝对值。三维里程变化量中位数 4.73 米，最大 14.52 米。S 的里程在 8 场更接近公告，另外 25 场更远。R36、L、S 和 1.4.0 各有 27 场的三维里程比二维更接近公告。

|来源或地区|场数|爬升中位数 R36 → S|下降中位数 R36 → S|升降均在 ±3% 内 R36 → S|
|---|---:|---:|---:|---:|''')
    for k in ['隔离 32','UTMB 官网','其他官网','中国','美国','欧洲']:
        old,new=[index[k,'pub',arm]for arm in ('R36','S4231')]
        d='|'.join(pct(old[t])+' → '+pct(new[t])for t in ('up_p50','down_p50'))
        parts.append(f"|{k}|{new['count']}|{d}|{old['within3']} → {new['within3']}|")
    parts.append('''
另两个种子 4321、4379 的三维里程差中位数分别为 0.607% 和 0.609%，爬升为 3.271% 和 3.185%，下降为 3.369% 和 3.422%。三种子均有 16 场满足上述 ±3% 条件。没有一种子同时缩小相对 R36 的三项中位数。

## 15 条同版独立测绘路线

这 15 场包含 11 条常规和 4 条挑战路线。早间 R36 的整套参数训练时包含这 15 条。为观察泛化，另取 R36 当时在对应家族留出折记录的升降，与相同折号的 S 比较。两版训练样本总量和地理排除条件不同，且 1.4.0 可能在早期接触过历史路线。以下为描述性复核。

|方法|对测绘的爬升平均绝对误差|对测绘的下降平均绝对误差|与 R36 同折相比，爬升更准的场数|
|---|---:|---:|---:|
|1.4.0|42.45 米|41.61 米|—|
|早间 R36|47.19 米|46.57 米|—|
|R36 家族留出|48.19 米|47.57 米|基准|
|最新 S · 4231|45.03 米|44.40 米|7 / 15|
|最新 S · 4321|46.66 米|46.11 米|7 / 15|
|最新 S · 4379|47.40 米|46.79 米|8 / 15|

主种子平均爬升误差减少 3.15 米，配对差 95% 区间为 −12.12 至 +5.11 米。下降误差减少 3.17 米，区间为 −12.12 至 +5.10 米。其他两个种子的区间也都跨零，不能宣称新模型稳定胜出。此小组与研发验收的 787 条常规路线分母不同。

比较早间原表 R36 与 S 的爬升，15 场中有 5 场在公告和测绘两侧得出相反判断。其中 3 场靠近公告却偏离测绘，另 2 场相反。尼斯 100K 公告爬升 4,864 米，测绘为 5,840.6 米。早间 R36 给出 5,754.5 米，S 给出 5,786.5 米。S 对测绘的误差缩小约 32 米，对公告的差距扩大约 32 米。相反，Tenerife 110K 的 S 比早间结果更接近公告约 10 米，离测绘更远约 10 米。仅凭这种差异无法认定实际走线或官方测量有误。

## 33 条逐场结果

每个单元格依次为爬升 / 下降，单位为米，保留一位小数。最后两列为最新模型里程与公告里程，单位为公里。点击赛名可打开原索引中的官方来源。更多小数、早间距离、三个种子与公告百分差见工作簿。

|赛事和组别|官方|早间 R36|最新 S|独立测绘|S 三维|公告|
|---|---:|---:|---:|---:|---:|---:|''')
    assert len(rows)==33
    for row in rows:
        name=f"{row['event']} · {row['year']} {row['category'].strip()}"+(' ＊'if row['strict']=='0'else '')
        pair=lambda k:' / '.join(f"{float(row[k+'_'+v]):,.1f}"for v in ['up','down'])if row[k+'_up']else '—'
        line='|'.join(pair(k)for k in ('pub','R36','S4231','survey'))
        parts.append(f"|[{name}]({row['url']})|{line}|{float(row['S4231_km']):.3f}|{float(row['pub_km']):.3f}|")
    parts.append('''
＊ CCC 的同场家族在第 5 折留出，最近训练站相距 7.58 公里。与 Verbier 的一条训练线共用一个附加经纬度粗网格，因此仅用于复现早间 33 场的完整名单。去掉 CCC 的 32 场结论相同。

独立地面采用历史同版原线的 80 米尺度参考。统一按原表 6,371 公里半径计算球面距离，沿原线每约 20 米取模型站点。升降和三维来自同一份剖面。测绘比较共用 GPX 水平几何，无法验证路线平面本身。保留原有 1.4.0 和 1.5.0 各模型。此对照不改变原验收结论。''')
    return '\n'.join(parts)+'\n'
if __name__=='__main__':
    f=Path(sys.argv[1]).absolute()
    assert f==f.resolve()and not f.is_relative_to(D.parent)
    body=make(f)
    with (f/'复测结果.md').open('x',encoding='utf8',newline='\n')as g:g.write(body)
~~~~~

## 早期/官方线路对照-01/复算工具/replay87.py

原文 SHA-256 7adb5af01e97a93be05ee735627ed8817dc725c1c0a766d81b22ead9cd5e4f9c

~~~~~python
"""Fresh CPU replay from the archived assignment, exact raw GPX and DEM. No selection or fitting."""
import os, sys, subprocess, hashlib, json, shutil
from pathlib import Path
def sha(f):
    with f.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def run(src,original,folder):
    if not __debug__:raise RuntimeError('Enable assertions')
    root=Path('<local-path>')
    src=src.absolute()
    assert src.resolve()==src and original==original.resolve()
    if folder.exists() or folder.resolve()!=folder or not folder.parent.is_dir()or folder.is_relative_to(root):
        raise ValueError('New output directory outside tracks required')
    steps=[
      ['predict87.py','补充分折.json','预测冻结.json'],
      ['evaluate87.py','预测冻结.json','复测核对.json'],
      ['pair87.py','复测核对.json','同折核对.json'],
      ['book87.py','同折核对.json',None],
      ['audit87.py',None,None]]
    env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
    env.pop('PYTHONPATH',None)
    folder.mkdir()
    for key in ['复测分折.json','补充分折.json','隔离复核.csv','早间基线.csv']:
        with (original/key).open('rb')as raw,(folder/key).open('xb')as target:shutil.copyfileobj(raw,target)
        assert sha(folder/key)==sha(original/key)
    for name,prior,lock in steps:
        script=src/name
        assert script.resolve()==script
        args=[sys.executable,'-B',str(script),str(folder)]
        if prior:args.append(sha(original/prior))
        subprocess.run(args,cwd=folder,env=env,check=True)
        if lock:
            assert sha(folder/lock)==sha(original/lock)
            for k,v in json.loads((folder/lock).read_bytes())['files'].items():
                assert sha(folder/k)==sha(original/k)==v
    print('Replayed 33 courses without training. All six data files and three result hashes match.')
def main():
    src=Path(__file__).resolve().parent
    root=src.parent
    if len(sys.argv)!=3:raise SystemExit('replay87.py manifest_sha256 new_folder')
    file=root/'复测清单.json'
    assert file.resolve()==file and sha(file)==sys.argv[1]
    for k,h in json.loads(file.read_bytes()).items():
        f=root/k;assert f.resolve()==f and f.is_relative_to(root)and sha(f)==h
    run(src,root/'明细',Path(sys.argv[2]).absolute())
if __name__=='__main__':main()
~~~~~

## 早期/官方线路对照-01/复算工具/source87.py

原文 SHA-256 8dbeeec1a13e90a726e62f623d37c882e7eeca1af77d7978b18020a1570faadf

~~~~~python
"""Compare the exact 33 previously published GPX files. Read-only archive access."""
from pathlib import Path
import csv, hashlib, json, os, re, sys
from collections import defaultdict, Counter
from urllib.parse import urlsplit
from functools import lru_cache
import numpy as np

if not __debug__: raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
D=Path('<local-path>')
ROOT=D.parent/'路线原料库/数据'
D15=D/'1.5.0研究-15'
D16=D/'1.5.0研究-16'
D18=D/'1.5.0研究-18'
assert all(p.resolve()==p for p in (ROOT,D15,D16,D18))
LEGACY={'retest.py':'1b0070ea33e800d5acbec05cea518dea7859c34ea6ba279abba8098348ee57b5',
'对照.csv':'5c181b17f5b38560c3e0145c21f11a38cd25211ab2ab2477e934ed6af3b404b2',
'赛事三维里程复测.xlsx':'43f85556eeef167e239c2ccac468d8858149ea90754f1e7edf0c4be23ad87b1c'}
LOCKS={15:(69,'7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'),16:(72,'45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'),18:(80,'d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b')}
SEEDS=(4231,4321,4379)
WEIGHTS='d629c86eea549e50402c1d943456ea066e07911c705fa439424159aa8eeb7bf7'
def sha(f):
    with f.open('rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
def doc(f):return json.loads(f.read_bytes())
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as s:return list(csv.DictReader(s))
def write(f,d):
    with f.open('x',encoding='utf8',newline='\n')as s:
        json.dump(d,s,indent=1,ensure_ascii=False,allow_nan=False)
def save(f,rows):
    with f.open('x',encoding='utf-8-sig',newline='')as s:
        w=csv.DictWriter(s,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def close(a,b,eps=1.e-6):
    a,b=np.asarray(a,dtype='f8'),np.asarray(b,dtype='f8')
    assert a.shape==b.shape and np.isfinite(a).all()and np.isfinite(b).all()and np.max(abs(a-b))<eps,(a,b)
def root(k):return D/f'1.5.0研究-{k}'
@lru_cache(None)
def archive(k):
    idx,h=LOCKS[k]
    f=root(k)/f'研究清单{idx}.json'
    assert f.resolve()==f and sha(f)==h
    return doc(f)
@lru_cache(None)
def checked(k,n):
    f=root(k)/n
    assert f.resolve()==f and f.parent==root(k) and sha(f)==archive(k)[n],n
    return f
def journal(n):
    f,=(ROOT/'目录与索引').rglob(n+'.jsonl')
    assert f.resolve()==f
    with f.open(encoding='utf-8-sig')as fp:
        for line in fp:yield json.loads(line)
def safe(q):
    f=ROOT/q
    assert f.resolve()==f and f.is_relative_to(ROOT)
    return f
def raw(row):
    f=safe(row['path'])
    assert f.suffix.lower()=='.gpx' and sha(f)==row['sha']
    return f
def baseline(folder):
    import openpyxl
    for name,digest in LEGACY.items():
        f=folder/name
        assert f.resolve()==f and sha(f)==digest, name
    rows=read(folder/'对照.csv')
    assert len(rows)==len({r['家族']for r in rows})==len({r['版本ID']for r in rows})==33
    book=openpyxl.load_workbook(folder/'赛事三维里程复测.xlsx',data_only=True)
    assert book.sheetnames==['总体对照','里程','累计爬升','累计下降','来源与校验']
    cols=['赛事','版本ID','家族','轨迹号','段号','原始点数','原件SHA256','JAXA图幅与SHA256']
    for i,v in enumerate(rows,5):
        rec=[cell.value for cell in book['来源与校验'][i]]
        assert [rec[0],*rec[2:]]==[v[c]for c in cols]
        target=book['来源与校验'].cell(i,2).hyperlink.target
        assert v['出处']==target
        for key,tab in [('km','里程'),('升m','累计爬升'),('降m','累计下降')]:
            a=[cell.value for cell in book[tab][i]]
            assert [str(k)for k in a[:4]]==[v[k] for k in ['地区','赛事','年份','组别']]
            ref=float(v['官方'+key])
            close(a[4],ref)
            methods=['直接','1.4','R36']
            if key=='km':methods.insert(0,'2D')
            for j,m in enumerate(methods):
                x=float(v[m+key])
                close(a[5+2*j:7+2*j],[x,x/ref-1],1e-8)
                close(v[m+key.replace('km','').replace('m','')+'差%'],(x/ref-1)*100,1e-8)
            if key=='km':
                v['原GPXkm']=a[-2] if a[-2]!=None else ''
                if v['原GPXkm']!='':close(a[-1],float(a[-2])/ref-1,1e-9)
        site=urlsplit(v['出处'])
        assert site.scheme in ('https','http') and site.hostname and not site.username
        v['来源组']='UTMB 官网' if site.hostname.endswith('.utmb.world')else '其他官网'
    book.close()
    assert Counter(v['来源组']for v in rows)=={'UTMB 官网':26,'其他官网':7}
    return rows
def register(rows):
    m=read(D/'清单/逐线审计.csv')
    base={v['版本ID']:v for v in journal('路线分类')}
    pub=defaultdict(dict);sg=defaultdict(list);cover=defaultdict(dict)
    for item in journal('公布数据'):
        if item['字段'] in ('公布公里','官方累计爬升米','官方累计下降米'):
            bucket=pub[item['版本ID']]
            assert item['字段'] not in bucket
            bucket[item['字段']]=item
    for item in journal('轨迹分段'):sg[item['版本ID']].append(item)
    tiles={(a['西南角经度'],a['西南角纬度']):a for a in journal('资源')if a['类别']=='JAXA'and a['产品版本']=='aw3d30-v3.2'}
    for item in journal('路线资源'):cover[item['版本ID']][item['资源路径']]=item['资源摘要']
    inputs=[];assets={}
    for j,v in enumerate(rows,1):
        version=v['版本ID'];item=base[version];t,=sg[version]
        key=item['SHA256']
        a,=[i for i in m if i['SHA256']==key]
        assert a['状态']=='双源初筛通过'and a['分集限制']=='开发侧'and a['家族']==v['家族']and a['赛事']==v['赛事']
        assert item['来源类型']=='赛事原版'and item['组别或线路']==v['组别']and str(item['年份'])==v['年份']
        assert t['路线摘要']==key==v['原件SHA256']and str(t['点数'])==v['原始点数']and t['轨迹号']==t['段号']==1
        for name,label in zip(('公布公里','官方累计爬升米','官方累计下降米'),('km','升m','降m')):
            w=pub[version][name]
            assert w['路线摘要']==key and w['来源']==item['证据页']==v['出处']
            assert float(w['原值'])==float(v['官方'+label])>0.
        links=[]
        for entry in v['JAXA图幅与SHA256'].split(' | '):
            x,y,code=re.fullmatch(r'\((-?\d+), (-?\d+)\) ([0-9a-f]{64})',entry).groups()
            z=tiles[int(x),int(y)];rel=z['路径']
            if rel not in assets:assert sha(safe(rel))==z['SHA256']
            assert z['SHA256']==cover[version][rel]==code
            assets[rel]=z;links.append(rel)
        r=dict(id=j,key=a['编号'],version=version,sha=key,path=item['目标路径'],family=a['家族'],tiles=links)
        assert raw(r).is_file()and links
        inputs.append(r)
    return inputs,assets
def sdk():
    for k in LOCKS:
        for f in archive(k):
            if f.endswith('.py'):checked(k,f)
    for n,code in [(10,'3e7ee6112be8975f29cd2aeb247d256427b0f66d3d32321e3d44f064b99933f1'),(11,'22a73ef7fdfcce8f9b92893c05ee75dc70ce5d9e7f52e66252d5d6f7aa6357ac')]:
        f=root(n)/('研究清单36.json' if n==10 else '研究清单39.json')
        assert sha(f)==code
        for k,h in doc(f).items():assert sha(f.parent/k)==h
    os.environ['TRACKS_DIR']=str(D.parent)
    sys.path[:0]=list(map(str,[D18,D16,D15]))
    import base40 as b,profile76 as net
    assert b.H==D15 and Path(net.__file__).resolve()==D18/'profile76.py'
    return b.lib,net
def metric(y,km):
    d=np.diff(y)
    return np.array([np.hypot(km*1000/len(d),d).sum()/1000,d.clip(min=0).sum(),(-d).clip(min=0).sum()])
~~~~~

## 早期/定型后复核-02/audit_web.py

原文 SHA-256 0f00de3ad7c919854f4fcaa2b7ac85254dbbada7fbd4ecb9d77ab10dfb4d9a98

~~~~~python
from study import *
from survey import frozen
from events import RobotFileParser,urlsplit,time,requests,html
def run():
 frozen()
 for host in ['ac100.com','new.vhtrc.org','www.mtfuji100.com']:
  urls=[]
  for f in (B/'events'/host).glob('*.page'):
   doc=html.parse(str(f),html.HTMLParser(encoding='utf-8'))
   for link in doc.xpath('//a/@href|//img/@src'):
    if link.startswith('https://i0.wp.com/ac100.com/wp-content/uploads/') and 'ElevationProfile' in link and '100K' not in link and 'fit=' not in link:urls.append(link.split('?')[0].replace('i0.wp.com/',''))
    if link.startswith('https://new.vhtrc.org/races/') and link.endswith(('/100-km','/50-mile','/100-mile')):urls.append(link)
    if 'mtfuji' in host and link.startswith('/wp-content/uploads/2026/') and 'pdf' not in link and ('height' in link or 'kou' in link or 'high' in link):urls.append('https://'+host+link)
  if not urls:continue
  s=requests.Session();bots=RobotFileParser()
  try:
   q=s.get('https://'+host+'/robots.txt',allow_redirects=False,timeout=12)
   if q.status_code not in (200,404):continue
   bots.parse(q.text.splitlines() if q.ok else [])
   for u in sorted(set(urls)):
    if urlsplit(u).hostname!=host or not bots.can_fetch('*',u):continue
    f=B/'audit'/(u.split('/')[-1]+('' if '.' in u.split('/')[-1] else '.page'))
    if f.exists():continue
    time.sleep(max(1.5,bots.crawl_delay('*') or 0))
    r=s.get(u,allow_redirects=False,timeout=20)
    print(r.status_code,f.name,len(r.content),flush=True)
    if r.status_code in [401,403,429]:break
    if r.status_code==200 and len(r.content)<8000000:
     save(f,r.content);save(f.with_suffix(f.suffix+'.url'),u.encode())
  except Exception as e:print(type(e).__name__)
if __name__=='__main__':run()
~~~~~

## 早期/定型后复核-02/catalog.py

原文 SHA-256 0088aca8e1cd51d937bd32d103d2127ad4e3c3012a6b031232a6a488ee41f638

~~~~~python
from study import *
info={
'a0af':('AC100 · 2026 文件','6182.56 / 6182.56 或 6096 / 6096','两图分别为 ±20,284 和 ±20,000 英尺，页面同时出现 2027，待核'),
'2236':('Hashawha Hills','50 km 页合列升降 5800 ft','原件自称 Single Loop，不能给单圈套用全程数值'),
'53cd':('Massanutten 100 mile','5547.36 / —','官网约 18,200 英尺爬升，最大点距 565.14 米，未评分'),
'b777':('Bull Run Run 50','1609.34 / —','页面爬升 5280 英尺，原件名含 18，届次待核'),
'ebd7':('Massanutten 100 km','3429 / —','官网约 11,250 英尺爬升，赛事里程 65.2 英里'),
'3959':('Mt.FUJI KAI70k v1.3','— / —','与历史家族相连，地图 PDF 标 v1.6，未混用'),
'6b46':('Mt.FUJI FUJI100mi v1.5','— / —','与既有原件字节相同，沿用原索引的赛历旁证'),
'bfb3':('Mt.FUJI ASUMI40k v1.2','— / —','与既有原件字节相同，沿用原索引的赛历旁证')}
def make():
 hist=load(B/'历史清单.json');rows=[];index=[]
 for r in read(B/'新赛道分组.csv'):
  k=r['编号'];u=r['来源'];a,b,c=info[k[:4]]
  old=next((n for n,h in hist.items() if n.startswith('官方原版/') and h==r['sha256']),None)
  name=old or '官方原版/定型补查-02/'+u.split('/')[-1]
  rows.append(dict(编号=k,名称=a,归档=name,原有=int(bool(old)),官网升降米或原文=b,说明=c,**{x:r[x] for x in ['原件','sha256','来源','页面','状态']}))
  index.append(f"|[{a}]({r['页面']})|[GPX]({name}) · [下载]({u})|{float(r['原始公里']):.2f}|{b}|{c}|")
 assert len(rows)==8 and sum(x['原有'] for x in rows)==2
 table('原件对照.csv',rows)
 return '\n'.join(index)
if __name__=='__main__':make()
~~~~~

## 早期/定型后复核-02/events.py

原文 SHA-256 0e98baac14bb4fc7e60391ed9f8cda056ad481c2376c5b581fd3c0a7b4749b7b

~~~~~python
"""Public organiser GPX evidence collection, no account and no third-party route export."""
from pathlib import Path
import re,requests,time,json,hashlib,concurrent.futures as cf
from urllib.parse import urlsplit,urljoin,unquote
from urllib.robotparser import RobotFileParser
from lxml import html,etree
H=Path(__file__).resolve().parent
base=H/'events'
sites="""wasatch100.com www.wasatch100.com www.squamish50.com www.brycecanyon100.com www.cirqueseries.com www.speedgoatmountainraces.com www.utahmountainracing.com www.wasatchtrailrunseries.com www.mountaintrails.org www.runrevel.com www.sanfranciscomarathon.com www.runtahoe.com tahoerimtrailendurance.org tahoetrailrunning.com www.tahoe200.com www.tahoemarathon.com www.laketahoemarathon.com www.roadlesstraveledraces.com www.silvertonultramarathon.com www.silvertonalpine.com www.silvertonultradirty.com www.runsilverton.com www.imogene-pass-run.com www.imogenerun.com www.sanjuansolstice.com www.ouray100.com www.jemezmountaintrailruns.org www.salidaraces.com www.chaffee300.com www.mountainpeakfitness.com www.ultrasignup.com www.runrocknroll.com www.socalultrarunning.com www.angelescrest100.com ac100.com www.oldgoattrailraces.com www.catalinamarathon.com www.socaltrail.events www.socaltrailrunners.org www.lakehodgestrailfest.com www.sunrisetrails.com www.trailrunevents.com www.coastaltrailruns.com www.pacificcoasttrailruns.com www.runthecoast.com www.dirtyfeet.ca www.ironmountaintrailrun.com www.mountainmist50k.com www.huntsvilletrackclub.org www.ultrasignup.org www.pserunners.com www.trailanimals.com www.wvmtr.org www.vhtrc.org new.vhtrc.org www.runwildmissoula.org www.rocknrun.com www.runreg.org www.aravaiparunning.com www.desertratsfestival.com www.geminiadventures.com www.trailrunningseries.com www.parkcitytrailseries.com www.saltlakecitymarathon.com www.telyouth.com www.tahoe100.com www.satoyamaworks.com www.otari-shionomichi-trail.com www.outdoor-sports.info tokyo-trail.com www.tokyotrailrunning.com www.koumi100.com www.izutrailjourney.com www.fujisan-marathon.com www.mtfuji100.com www.fujimountainrace.jp www.kitamara.com www.ohmetrail.com www.tokyomarathon.jp www.j-stc.com www.japan-skyrunning.jp www.nature-scene.net www.fields-co.jp www.ontake-ultra.com www.osjtrailrunning.com www.kirintail.com www.mtsn.jp www.fuji-trailrunning.com www.shinetsu110.com www.kanna-mountain.com www.kaga-trail.com www.noto-satoyama.com"""
sites=[h for h in sites.split() if h not in {'www.ultrasignup.com','www.ultrasignup.org','www.runreg.org','www.telyouth.com','www.mountaintrails.org','www.rocknrun.com','www.kirintail.com'}]
def store(f,b):
 assert f.resolve()==f and base in f.parents
 if f.exists():assert f.read_bytes()==b
 else:
  with f.open('xb') as q:q.write(b)
def ident(u):return hashlib.sha256(u.encode()).hexdigest()[:16]
def inspect(host):
 dir=base/host
 assert dir.resolve()==dir and dir.parent==base
 dir.mkdir(exist_ok=True)
 if (dir/'log.json').exists():return
 s=requests.Session();status=[];bots={}
 def allowed(url):
  p=urlsplit(url)
  return p.scheme=='https' and p.hostname in {host,host.removeprefix('www.'),'www.'+host.removeprefix('www.')} and not p.port and not p.username and (not p.query or re.fullmatch(r'(\d{1,14}|t=\d+|v=\d+|download=1)',p.query))
 def get(url,limit,depth=0):
  if depth>3 or not allowed(url):return
  h=urlsplit(url).hostname
  if h not in bots:
   q=s.get('https://'+h+'/robots.txt',timeout=(5,10),allow_redirects=False)
   if q.status_code not in (200,404):return
   bot=RobotFileParser();bot.parse(q.text.splitlines() if q.ok and '<html' not in q.text.lower() else [])
   bots[h]=bot
  if not bots[h].can_fetch('*',url):return
  time.sleep(max(1.1,bots[h].crawl_delay('*') or 0))
  with s.get(url,timeout=(6,20),allow_redirects=False,stream=True) as r:
   status.append([url,r.status_code])
   if r.is_redirect:return get(urljoin(url,r.headers['Location']),limit,depth+1)
   if r.status_code in (403,401,429):raise PermissionError()
   if not r.ok:return
   data=bytearray()
   for block in r.iter_content(65536):
    data+=block
    if len(data)>limit:return
   return url,bytes(data)
 try:
  q=['https://'+host+'/'];done=set();links={}
  for url in q:
   if len(done)>=10:break
   if url in done:continue
   done.add(url);a=get(url,4500000)
   if not a:continue
   u,b=a;done.add(u)
   if not b:continue
   doc=html.fromstring(b)
   for z in doc.xpath('//a[@href]'):
    link=urljoin(u,z.get('href').split('#')[0])
    if not allowed(link):continue
    if urlsplit(link).path.lower().endswith('.gpx') and '2027' not in unquote(link):
     links[link]=(u,b)
    elif re.search(r'course|maps?|download|gpx|race|trail|ultra|marathon|route|running|100mi|50km|コース|大会|マップ',unquote(link)+' '+z.text_content(),re.I) and not re.search(r'\.(pdf|jpg|png|zip|gpx|docx?)$',link,re.I) and link not in q and len(q)<60:q.append(link)
   if links and len(done)>4:break
  for link,(u,b) in list(links.items())[:10]:
   a=get(link,13000000)
   if not a:continue
   real,data=a
   if b'<gpx' not in data[:1500] or b'<!DOCTYPE' in data:continue
   root=etree.fromstring(data,etree.XMLParser(no_network=True,resolve_entities=False))
   if not root.findall('.//{*}trkpt') and not root.findall('.//{*}rtept'):continue
   name=ident(link)
   store(dir/(ident(u)+'.page'),b);store(dir/(name+'.gpx'),data)
   store(dir/(name+'.json'),json.dumps(dict(page=u,url=link,final=real,doc=ident(u)+'.page',page_sha=hashlib.sha256(b).hexdigest(),sha256=hashlib.sha256(data).hexdigest()),ensure_ascii=False).encode())
   print('GPX',host,name,flush=True)
 except Exception as e:status.append(['error',type(e).__name__])
 store(dir/'log.json',json.dumps(status,ensure_ascii=False).encode())
if __name__=='__main__':
 assert base.resolve()==base;base.mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(6) as pool:list(pool.map(inspect,sites))
 print('sites',len(sites),'GPX',len(list(base.glob('*/*.gpx'))))
~~~~~

## 早期/定型后复核-02/extend.py

原文 SHA-256 276e6735538ac54daa892e0f786f19952a2c6e02c596ac987c758e3e0c8f422b

~~~~~python
"""Same JAXA implementation, expanded data catalogue only. No changes to the prior package."""
from study import *
import subprocess
from predict import cohort
folder=B/'扩展图幅复算'
def build():
 verify('预测冻结.json')
 manifest=load(J/'aw3d30.json');lock=load(J/'lock.json')
 assert len(manifest)==138
 for k,(root,name,h,nd) in load(B/'JAXA瓦片.json').items():
  f=B/name
  assert root=='B' and k not in manifest and f.parent.name=='aw3d30-v3.2'
  check(f,h);manifest[k]=dict(file='高程研究/定型后复核-02/'+name,sha256=h,nodata=nd)
 assert len(manifest)==143
 for k,h in lock['hashes'].items():
  check(J/k,h)
  if k!='aw3d30.json':save(folder/k,(J/k).read_bytes())
 dump(folder/'aw3d30.json',manifest)
 lock['hashes']['aw3d30.json']=digest(folder/'aw3d30.json')
 dump(folder/'lock.json',lock)
def test():
 src=read(B/'新赛道分组.csv')
 def call(f,flat=False):
  args=[sys.executable,'-B',str(folder/'route.py'),str(f)]
  if flat:args+=['--tiles',str(B/'tiles/aw3d30-v3.2')]
  return subprocess.run(args,encoding='utf8',capture_output=True,env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1'),timeout=90)
 out=[]
 for r in cohort():
  q=call(B/r['原件'],B.parent!=W)
  assert not q.returncode,q.stderr
  parsed=json.loads(q.stdout);expected=next(u for u in read(B/'JAXA.csv') if u['编号']==r['编号'])
  assert parsed['source']=='JAXA' and parsed['version']=='1.4.0'
  delta=max(abs(parsed[x]-float(expected[y])) for x,y in [('up_m','升'),('down_m','降')])
  assert delta<1.e-6
  out.append(dict(编号=r['编号'],入口=parsed['version'],最大升降差米=delta))
 bad=next(r for r in src if float(r['最大点距'])>500)
 q=call(B/bad['原件'])
 assert q.returncode and '500 m' in q.stderr and not q.stdout
 if B.parent==W:
  for r in src:
   if r['地区']=='JP':
    f=B/r['原件'];a=json.loads(call(f).stdout);b=route.run(f)
    assert a==b
  for k,m in load(folder/'aw3d30.json').items():check(W.parent/m['file'],m['sha256'])
 table('命令行对照.csv',out);print('verified',len(out),'reject >500m, full tree:',B.parent==W,flush=True)
if __name__=='__main__':build();test()
~~~~~

## 早期/定型后复核-02/grid_test.py

原文 SHA-256 ad1243030e7f311dd4dc2f2d53977c8f1afcb9f7a1929126c8e708055f7de0a3

~~~~~python
"""Post hoc scale diagnostic. No estimates or fitted models are produced here."""
from study import *
from score import readtile,frozen
from common import coords,raster
from predict import Local
def coarse(p):
 center=np.zeros(len(p));avg=np.zeros(len(p))
 for i,j,w in coords(*(p*3600-.5).T):
  z=[]
  for dx in [0,1,2]:
   for dy in [0,1,2]:
    x=i*3+dx;y=j*3+dy;v=np.zeros(len(p));ids=x//512*100000+y//512
    for code in np.unique(ids):
     t=(ids==code)&(w>1e-10)
     if t.any():v[t]=readtile('新增',*divmod(int(code),100000))[511-y[t]%512,x[t]%512]
    z.append(v)
  center+=w*z[4];avg+=w*np.mean(z,0)
 return center,avg
def run():
 d=Local(0);out=[]
 verify('测绘冻结.json')
 for r in frozen():
  p,km=points(B/r['原件']);k=r['编号']
  raw=raster(p,'US',lambda i,j:readtile('新增',i,j))
  center,mean=coarse(p);q=single.moved(p,-3,6)
  fields={'3DEP':raw,'中心抽点':center,'九格平均':mean,'九格平均偏移':coarse(q)[1],'AW3D30':d(p),'AW3D30偏移':d(q)}
  assert not d.gaps
  for name,x in fields.items():
   assert np.isfinite(x).all()
   for span in (80,40,120):
    u=ref(x,span);g=ref(raw,span)
    err=np.max(abs(blocks(u,50)-blocks(g,50)),1)
    out.append(dict(编号=k,输入=name,尺度=span,升=pair(u)[0],降=pair(u)[1],升差=pair(u)[0]-pair(g)[0],分块=err.mean(),去中位高差后绝对偏差中位数=np.median(abs(u-g-np.median(u-g)))))
    if span==80:print(k[:5],name,round(pair(u)[0],1),round(err.mean(),1))
 table('美国格网尺度.csv',out)
if __name__=='__main__':run()
~~~~~

## 早期/定型后复核-02/new_tiles.py

原文 SHA-256 1db590eb086430cb8b0c657107c21c6ff49653aa4e69f023d194fe42f3fa30ff

~~~~~python
from study import *
import concurrent.futures as cf,requests,threading,re,time
sys.path.insert(0,str(W/'工具'))
import fetch_dem as fd
state=threading.local()
def product(s,x,y):
 name=fd.tile(x,y);source=fd.url(s,x,y);folder=B/'tiles'/['aw3d30-v3.2','nasadem-hgt-v001'][s]
 f=folder/name;m=folder/(name+'.json')
 if m.exists():check(f,load(m)['sha256']);return
 stop=threading.Event()
 def chunk(start,end,etag):
  if not hasattr(state,'client'):state.client=requests.Session()
  for i in range(4):
   if stop.is_set():raise ValueError('service unavailable')
   try:
    headers={'Range':f'bytes={start}-{end}'}
    if etag:headers['If-Match']=etag
    r=state.client.get(source+'?'+fd.token(s),headers=headers,timeout=(12,60))
    if r.status_code in (401,403,429):stop.set();raise ValueError(r.status_code)
    assert r.status_code==206
    a,b,n=map(int,re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',r.headers['Content-Range']).groups())
    assert start==a and b==end and len(r.content)==b-a+1 and n<100000000
    if etag:assert r.headers['ETag']==etag
    return n,r.headers['ETag'],r.content
   except Exception as e:
    if i==3:raise RuntimeError(s,x,y,start,type(e).__name__) from None
    time.sleep(2+i*3)
 size,tag,_=chunk(0,0,None)
 task=B/'parts'/hashlib.sha256((source+tag).encode()).hexdigest()
 assert task.resolve()==task;task.mkdir(parents=True,exist_ok=True)
 step=524288
 def get(a):
  target=task/str(a);end=min(a+step,size)-1
  if not target.exists():save(target,chunk(a,end,tag)[2])
  assert target.stat().st_size==end-a+1
  return target.read_bytes()
 print(name,s,size,flush=True)
 with cf.ThreadPoolExecutor(3) as pool:buf=b''.join(pool.map(get,range(0,size,step)))
 assert len(buf)==size
 save(f,buf);data=fd.check(f,s,x,y)
 dump(m,dict(source=source,sha256=digest(f),etag=tag,bytes=size,**data));print(name,s,'verified',flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as pool:list(pool.map(lambda s:product(s,-119,34),[0,1]))
~~~~~

## 早期/定型后复核-02/phase.py

原文 SHA-256 9d77dcfc7242189d0ac0fb63a83bfa4209b32b386b83efba5709e922a4bd2e3e

~~~~~python
from study import *
def profiles(p,km):
 h,miss=core.m.field(p);assert not miss
 old=core.m.profile(h,km)[1]
 base=core.base(p,h,km,weights)[0]
 change=base
 if len(p)>=52:
  residual=np.mean([core.predict(p,h,base,net) for net in core.networks()],0)
  change=core.change(base,h[0],residual,.25)
 final=core.estimate(p,h,km,weights)[0]
 assert max(abs(final-core.recover(change,h,1.)))<1.e-6
 return [single.smooth(h[0],'tri',7),old,base,change,final]
def scores(y,z,a,b):
 def sumxy(t,i,j):
  v=np.r_[0.,np.cumsum(abs(np.diff(t)))]
  return np.stack((t[j]-t[i],v[j]-v[i]),1)
 error=(sumxy(y,a,b)-sumxy(z,2*a,2*b))*.5
 net,vol=abs(error).T
 return np.stack((net+vol,net,vol),1)
def getdata(tag):
 for name in [tag+'预测冻结',tag+'分组冻结']:
  for k,h in load(H/(name+'.json')).items():check(H/k,h)
 prior=np.load(H/(tag+'JAXA.npz'));survey=np.load(H/'references'/(tag+'.npz'))
 for r in read(H/(tag+'分层.csv')):
  k=r['编号'];f=H/r['原件'];check(f,r['sha256'])
  p,km=points(f);p=p[::2];z=survey[k]
  assert np.isfinite(z).all() and len(z)==2*len(p)-1
  if tag in ['us','race']:
   ys=profiles(p,km)
   np.testing.assert_allclose(ys[1],prior[k][2],atol=1.e-6,rtol=0)
   np.testing.assert_allclose(ys[2],prior[k][3],atol=1.e-6,rtol=0)
   if tag=='us':np.testing.assert_allclose(ys[-1],prior[k][-1],atol=1.e-6,rtol=0)
  else:
   ys=[*prior[k][1:4],None,prior[k][-1]]
  yield r,km,z,ys
def run():
 out=[];regions=[];segments=[];variants=[]
 for tag in ['us','race','grand']:
  prev={(r['编号'],r['算法']):float(r['分块']) for r in read(H/(tag+'全线.csv')) if r['源']=='JAXA' and r['参考窗']=='80'}
  for r,km,z,ys in getdata(tag):
   k=r['编号'];n=len(ys[0])-1
   for span in [80,40,120]:
    ground=ref(z,span)
    a=np.arange(0,n,25);b=np.minimum(n,a+25)
    l=np.arange(n-24);m=l+25
    ctx=dict(批次=tag,层=r['层'],地区=r['地区'],组=r['分组'],编号=k,尺度=span)
    for name,y in zip(['T7','1.3.0','rc3','仅形状','1.4.0'],ys):
     if y is None:continue
     main=scores(y,ground,a,b);full=scores(y,ground,l,m)
     assert max(abs(main[:,0]-abs(blocks(y)-blocks(ground,50)).max(1)))<1.e-6
     if span==80:
      oldname='rc4' if name=='1.4.0' else name
      if (k,oldname) in prev:assert abs(prev[k,oldname]-main[:,0].mean())<1.e-6
     if name=='1.3.0':base=main;fixed=full
     if name=='1.4.0' and span==80 and tag=='us':
      for i,(x,v) in enumerate(zip(base,main)):
       segments.append(dict(编号=k,块=i,起公里=a[i]*km/n,止公里=b[i]*km/n,旧误差=x[0],新误差=v[0],差=v[0]-x[0],净差变化=v[1]-x[1],起伏变化=v[2]-x[2]))
     if name in ['1.3.0','1.4.0'] and tag=='us':
      for j in range(25):
       part=full[j::25]
       variants.append(dict(**ctx,算法=name,相位=j,偏移米=j*1000*km/n,窗口数=len(part),误差=part[:,0].mean()))
     err,net,vol=main.mean(0)
     out.append(dict(**ctx,算法=name,主分块=err,净差贡献=net,起伏贡献=vol,完整窗口均值=full[:,0].mean(),无尾块=full[::25,0].mean(),全程=max(abs(pair(y)-pair(ground)))))
  print('done',tag,flush=True)
 for tag in ('us','race','grand'):
  for level in sorted({r['层'] for r in out if r['批次']==tag}):
   for span in (80,40,120):
    sel=[r for r in out if (r['批次'],r['层'],r['尺度'])==(tag,level,span)]
    for name in dict.fromkeys(v['算法'] for v in sel):
     rows=[x for x in sel if x['算法']==name];g=sorted(set(r['组'] for r in rows))
     v={k:np.mean([np.mean([r[k] for r in rows if r['组']==f]) for f in g]) for k in ['主分块','净差贡献','起伏贡献','完整窗口均值','无尾块','全程']}
     regions.append(dict(批次=tag,层=level,尺度=span,算法=name,组数=len(g),路线=len(rows),**v))
 table('分块复核.csv',out);table('分组复核.csv',regions);table('美国逐块差异.csv',segments);table('美国相位.csv',variants)
if __name__=='__main__':run()
~~~~~

## 早期/定型后复核-02/predict.py

原文 SHA-256 e39832805d3636112c898927ef430b5a6e0bae781716c62c415e53ca921c15b1

~~~~~python
from study import *
from forecast import Dem,lru_cache,Image
class Local(Dem):
 def __init__(self,s):
  super().__init__(s)
  for m in (B/'tiles'/['aw3d30-v3.2','nasadem-hgt-v001'][s]).glob('*.tif.json'):
   a=load(m);k=m.stem[3:-4].replace('_',',')
   self.d[k]=m.with_suffix(''),a['sha256'],int(a['nodata'])
 @lru_cache(7)
 def tile(self,k):
  f,h,n=self.d[k];check(f,h)
  root=B if B in f.parents else W
  self.log[k]=['B' if root==B else 'W',f.relative_to(root).as_posix(),h,n]
  with Image.open(f) as im:b=np.array(im)
  assert b.shape==(3600+self.s,)*2
  return b,n
def cohort():
 verify('分组冻结.json')
 return [r for r in read(B/'新赛道分组.csv') if r['状态']=='预选']
def run():
 rows=cohort();files=[B/n for n in ['分组冻结.json','predict.py','phase.py']]
 for s,name in enumerate(['JAXA','NASA']):
  d=Local(s);data={};out=[]
  for r in rows:
   k=r['编号'];p,km=points(B/r['原件']);p=p[::2]
   h,miss=core.m.field(p,d,(0,0) if s else (-3,6));assert not d.gaps and not miss
   y,risk,delta=core.estimate(p,h,km,weights)
   inv=core.estimate(p[::-1],h[:,::-1],km,weights)[0]
   base=core.base(p,h,km,weights)[0]
   change=core.change(base,h[0],np.mean([core.predict(p,h,base,net) for net in core.networks()],0),.25)
   assert max(abs(core.recover(change,h,1.)-y))<1.e-6
   data[k]=np.stack([single.smooth(h[0],'tri',7),core.m.profile(h,km)[1],base,change,y])
   err=max(abs(pair(inv)[::-1]-pair(y)))
   assert err<1.e-5 and abs(np.diff(pair(y))[0]+y[-1]-y[0])<1.e-5
   out.append(dict(编号=k,公里=km,升=pair(y)[0],降=pair(y)[1],反向差=err,修正=delta))
  table(name+'.csv',out);dump(name+'瓦片.json',d.log)
  buf=io.BytesIO();np.savez_compressed(buf,**data);save(name+'.npz',buf.getvalue())
  files.extend([B/(name+ext) for ext in ['.csv','.npz','瓦片.json']]);d.tile.cache_clear()
  print(name,len(data),len(d.log),flush=True)
 dump('依赖.json',{p.relative_to(W).as_posix():digest(p) for p in [J/'lock.json',H/'common.py',H/'forecast.py',H/'partition.py',H/'isolate.py']})
 stamp('预测冻结.json',files+[B/'依赖.json']+list((B/'tiles').rglob('*.json')))
if __name__=='__main__':run()
~~~~~

## 早期/定型后复核-02/score.py

原文 SHA-256 0aa0579f1faeffed92f5d49b2726f93d42c1fe65a272383039f9f90e2f1dd454

~~~~~python
from study import *
from phase import scores,getdata
from survey import frozen,samples,target
from common import raster
from functools import lru_cache
from PIL import Image
names=['T7','1.3.0','rc3','仅形状','1.4.0']
def data():
 rows=frozen();verify('测绘冻结.json')
 for r in rows:
  p,km=points(B/r['原件'])
  for source in ['JAXA','NASA']:
   with np.load(B/(source+'.npz')) as ar:ys=ar[r['编号']]
   yield '新增',r,source,km,p,ys,None
 for r,km,z,ys in getdata('us'):yield '既有',r,'JAXA',km,points(H/r['原件'])[0],ys,z
@lru_cache(80)
def readtile(tag,i,j):
 if tag=='新增':f=target(i,j)
 else:
  name=f'sealed/US/{i}_{j}.tif';f=H/name
  if not f.exists():return np.full((512,512),np.nan)
  check(f,load(H/'us测绘来源.json')['H/'+name])
 with Image.open(f) as im:b=np.array(im,dtype=float)
 assert b.shape==(512,512)
 b[(b<-500)|(b>6000)]=np.nan
 return b
def run():
 out=[];shifts=[];slopes=[];peak=[];phases=[]
 for tag,r,source,km,p,ys,old in data():
  k=r['编号'];c=dict(批次=tag,编号=k,组=r['分组'],层=r['层'],源=source)
  n=len(ys[0])-1;a=np.arange(0,n,25);b=np.minimum(n,a+25)
  assert len(p)==2*n+1
  for (dx,dy),u in samples(p):
   v=raster(u,'US',lambda i,j:readtile(tag,i,j))
   missing=int(np.sum(~np.isfinite(v)))
   ctx=dict(**c,东米=dx,北米=dy,缺点=missing,旧分块='',新分块='',旧全线='',新全线='',参考升='',参考降='')
   shifts.append(ctx)
   if missing:continue
   g=ref(v,80)
   ctx.update(旧分块=scores(ys[1],g,a,b)[:,0].mean(),新分块=scores(ys[-1],g,a,b)[:,0].mean(),旧全线=max(abs(pair(ys[1])-pair(g))),新全线=max(abs(pair(ys[-1])-pair(g))),参考升=pair(g)[0],参考降=pair(g)[1])
   if dx or dy:continue
   if old is not None:np.testing.assert_allclose(old,v,atol=1.e-6,rtol=0)
   for span in [80,40,120]:
    ground=ref(v,span);refblk=blocks(ground,50);level=refblk.sum(1)/((b-a)*1000*km/n)
    gr=pair(ground);e=[]
    for name,y in zip(names,ys):
     main=scores(y,ground,a,b);e.append(main[:,0])
     np.testing.assert_allclose(main[:,0],abs(blocks(y)-refblk).max(1),rtol=0,atol=1.e-6)
     q=pair(y);err=max(abs(q-gr))
     out.append(dict(**c,尺度=span,算法=name,公里=km,升=q[0],降=q[1],参考升=gr[0],参考降=gr[1],升偏差=q[0]-gr[0],降偏差=q[1]-gr[1],全程=err,分块=main[:,0].mean(),净差贡献=main[:,1].mean(),起伏贡献=main[:,2].mean()))
     if name in ['1.3.0','1.4.0']:
      l=np.arange(n-24);full=scores(y,ground,l,l+25)[:,0]
      if name=='1.3.0':prior=full
      else:
       for i in range(25):
        x=prior[i::25].mean();z=full[i::25].mean()
        phases.append(dict(**c,尺度=span,相位=i,旧=x,新=z,变化百分比=(z/x-1)*100))
    if span!=80:continue
    _,prev,base,shape,final=e
    for j,title in enumerate(['低','中','陡']):
     t=np.digitize(level,[.05,.15])==j
     if not np.any(t):continue
     dif=lambda x,y:float((y-x)[t].sum())
     slopes.append(dict(**c,起伏=title,块数=int(t.sum()),旧均值=prev[t].mean(),新均值=final[t].mean(),基础差总和=dif(prev,base),形状差总和=dif(base,shape),短波差总和=dif(shape,final),误差差总和=dif(prev,final),总起伏有向变化=(blocks(ys[-1])-blocks(ys[1]))[t].sum()))
    delta=final-prev;ten=np.convolve(delta[b-a==25],np.ones(10),'valid')
    for label,i in [('加重',ten.argmax()),('减轻',ten.argmin())]:
     t=slice(i,i+10)
     peak.append(dict(**c,方向=label,起公里=a[i]*km/n,止公里=b[i+9]*km/n,十块差总和=ten[i],旧均值=prev[t].mean(),新均值=final[t].mean(),参考升=refblk[t,0].sum(),参考降=refblk[t,1].sum()))
   print(tag,k,source,round(ctx['参考升'],2),round(ctx['旧分块'],3),round(ctx['新分块'],3),flush=True)
 assert len(out)==150
 for name,rows in [('美国测绘对照',out),('美国坐标敏感性',shifts),('美国起伏归因',slopes),('美国连续五公里',peak),('美国全相位',phases)]:table(name+'.csv',rows)
if __name__=='__main__':run()
~~~~~

## 早期/定型后复核-02/screen.py

原文 SHA-256 ff74c0de18f691775bd65fb975264386c96043580e6a90816bab3602c3c9b491

~~~~~python
from study import *
from partition import make_tree,overlap,Groups,rawgeo,et
def history():
 src=W.parent/'官方原版'
 old=B/'历史清单.json'
 if not old.exists():
  rows={p.relative_to(W.parent).as_posix():digest(p) for root in [src,H/'park',H/'additional/admin-pnrgca.openig.org/raw',H/'originals',H/'external'] for p in sorted(root.rglob('*.gpx'))}
  assert sum(k.startswith('官方原版/') for k in rows)==721
  dump(old,rows)
 for k,h in load(old).items():
  f=W.parent/k;check(f,h)
  try:yield k,make_tree(points(f)[0])
  except (AssertionError,ValueError):
   doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
   for seg in doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte'):
    a=np.array([(float(x.get('lon')),float(x.get('lat'))) for x in seg.findall('{*}trkpt')+seg.findall('{*}rtept')])
    if len(a)<2:continue
    for v in np.split(a,np.where(np.diff(single.dist(a))>500)[0]+1):
     if len(v)>1 and single.dist(v)[-1]>1000:yield k,make_tree(single.grid(v,10))
def screen():
 old=list(history());pairs=[];group=Groups();dupe=Groups();host={};new={};rows=[];lock=[]
 for site in ['ac100.com','new.vhtrc.org','www.mtfuji100.com']:
  for f in sorted((B/'events'/site).glob('*.gpx')):
   k=f.stem;m=f.with_suffix('.json');a=load(m);page=f.parent/a['doc'];check(f,a['sha256']);check(page,a['page_sha'])
   lock.extend([f,m,page])
   row=dict(编号=k,原件=f.relative_to(B).as_posix(),来源=a['url'],页面=a['page'],sha256=a['sha256'],**rawgeo(f),地区='JP' if 'mtfuji' in site else 'US',分组='',层='',状态='')
   rows.append(row)
   try:p,km=points(f)
   except ValueError as e:row['状态']=str(e);continue
   row['层']='挑战' if row['地区']=='JP' or km>120 else '常规'
   group.join(k,host.setdefault(site,k))
   t=make_tree(p)
   for z,u in [*old,*new.items()]:
    a,b,d=overlap(t,u)
    if max(a,b)>=.7 or (max(a,b)>=.4 and d>=10):
     group.join(k,z)
     if min(a,b)>=.9:dupe.join(k,z)
     pairs.append(dict(本条=k,关联=z,关联落入本条=a,本条落入关联=b,共同公里=d,近重复=int(min(a,b)>=.9)))
   new[k]=t
 past={group.get(k) for k,t in old}
 assert len(rows)==8
 for r in rows:
  if r['状态']:continue
  k=r['编号'];g=group.get(k);r['分组']=g
  r['状态']='历史相连' if g in past else '近重复' if dupe.get(k)!=k else '预选'
 table('新赛道分组.csv',rows);dump('几何相连.json',pairs)
 stamp('分组冻结.json',set(lock+[B/n for n in ['screen.py','study.py','定型后复核设计.md','美西增补预注册.md','美东和日本预注册.md','历史清单.json','新赛道分组.csv','几何相连.json']]))
 print([(r['编号'],r['状态']) for r in rows],len(old),len(pairs))
if __name__=='__main__':screen()
~~~~~

## 早期/定型后复核-02/study.py

原文 SHA-256 4ed84c959bacf873951652f4b57b301cac8a1bbc1d3f3476e3379ea60ff9ca17

~~~~~python
from pathlib import Path
import csv,io,json,os,sys,hashlib
import numpy as np
from collections import Counter,defaultdict
B=Path(__file__).resolve().parent
W=B.parent if B.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
H=W/'定型验证-01'
J=H/'JAXA地形算法-1.4.0'
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(f,h):
 if not (f.resolve()==f and digest(f)==h):raise ValueError(f)
check(J/'lock.json','bb33ea6d35a48f239d7964be1598f5a127dd27020bcee31a70b7239b00dc7314')
sys.path[:0]=[str(J),str(H)]
import route
core,weights=route.setup()
import single
assert core.VERSION=='1.4.0' and single.HOME==J
from common import read,load,points,blocks,pair,ref
def save(f,b):
 p=B/f
 assert p.resolve()==p and B in p.parents
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  if p.read_bytes()!=b:raise ValueError('frozen '+str(f))
 else:
  with p.open('xb') as s:s.write(b)
def dump(n,a):save(n,json.dumps(a,ensure_ascii=False,indent=1,allow_nan=False).encode())
def table(n,rows):
 assert rows
 s=io.StringIO(newline='');w=csv.DictWriter(s,list(rows[0]))
 w.writeheader();w.writerows(rows);save(n,s.getvalue().encode('utf-8-sig'))
def stamp(name,paths):
 dump(name,{p.relative_to(B).as_posix():digest(p) for p in sorted(paths)})
def verify(name):
 for path,h in load(B/name).items():check(B/path,h)
~~~~~

## 早期/定型后复核-02/survey.py

原文 SHA-256 a4686f0d46971c14830a1fe2ee43a82d6133b4155790209e674e6d9995e77178

~~~~~python
from study import *
from predict import cohort
from isolate import address,coords,requests,cf,time,threading
from urllib.parse import urlsplit
def frozen():
 verify('预测冻结.json')
 for name,h in load(B/'依赖.json').items():check(W/name,h)
 return cohort()
def samples(p):
 for dx,dy in [(0,0),(5,0),(-5,0),(0,5),(0,-5)]:
  yield (dx,dy),p+np.stack([dx/np.cos(np.deg2rad(p[:,1])),np.full(len(p),dy)],1)/111195.
def tasklist():
 ids=set()
 for r in frozen():
  assert r['地区']=='US'
  for pos,p in samples(points(B/r['原件'])[0]):
   for x,y,w in coords(*(p*10800-.5).T):ids.update(zip(x//512,y//512))
 return sorted(ids)
def target(i,j):return B/'reference'/f'{i}_{j}.tif'
stop=threading.Event();local=threading.local()
def get(q):
 i,j=q;f=target(i,j)
 if f.exists() and f.with_suffix('.url').exists():return True
 if not hasattr(local,'client'):local.client=requests.Session()
 u,p=address('US',i,j)
 for n in range(3):
  if stop.is_set():return False
  try:
   time.sleep(1.6+n*4)
   r=local.client.get(u,params=p,timeout=(10,50))
   if r.status_code in (401,403,429):stop.set();print('stop',r.status_code,flush=True);return False
   r.raise_for_status();b=r.content
   assert urlsplit(r.url).hostname=='elevation.nationalmap.gov' and b[:2] in (b'II',b'MM') and len(b)<3000000
   save(f,b);save(f.with_suffix('.url'),r.url.encode());return True
  except Exception as e:
   if n==2:print(i,j,type(e).__name__,flush=True)
 return False
if __name__=='__main__':
 tasks=tasklist();print('USGS',len(tasks),flush=True)
 if '--web' in sys.argv:
  with cf.ThreadPoolExecutor(3) as pool:print('received',sum(pool.map(get,tasks)),flush=True)
 assert all(target(*q).exists() and target(*q).with_suffix('.url').exists() for q in tasks)
 stamp('测绘冻结.json',[B/'survey.py',B/'预测冻结.json']+list((B/'reference').glob('*')))
~~~~~

## 早期/定型后复核-02/verify_offline.py

原文 SHA-256 5c9454c9472a94942b446475675e6946e76182963c8eb56db44a405ae35f6b28

~~~~~python
"""Local only. Use --replay for the complete fixed experiment."""
from study import *
import subprocess
from survey import frozen,tasklist,target,address
from PIL import Image
from urllib.parse import urlsplit,parse_qs
def audit():
 assert __debug__
 verify('归档校验.json');verify('测绘冻结.json')
 for k,h in load(B/'历史清单.json').items():check(W.parent/k,h)
 for r in read(B/'原件对照.csv'):check(W.parent/r['归档'],r['sha256'])
 assert digest(B/'预测冻结.json')=='f80f9d1a73e8f13100e9b42ce8de4737bcb56f0ce70c6880b04819619c38d132'
 assert len(frozen())==4
 tasks=tasklist()
 assert len(tasks)==43
 for i,j in tasks:
  f=target(i,j);u,m=address('US',i,j);v=urlsplit(f.with_suffix('.url').read_text())
  assert v._replace(query='').geturl()==u and parse_qs(v.query)=={k:[str(x)] for k,x in m.items()}
  with Image.open(f) as im:
   assert im.mode=='F' and im.size==(512,512)
   np.testing.assert_allclose(im.tag_v2[33550][:2],[1/10800]*2,rtol=0,atol=1.e-12)
   np.testing.assert_allclose(im.tag_v2[33922][:5],[0,0,0,i*512/10800,(j+1)*512/10800],rtol=0,atol=1.e-9)
   tags=im.tag_v2[34735][4:];crs=dict(zip(tags[::4],tags[3::4]));assert crs[2048]==4326 and crs[1025]==1
 for n in ['JAXA','NASA']:
  rows=read(B/(n+'.csv'))
  assert len(rows)==4 and max(float(x['反向差']) for x in rows)<1.e-5
  with np.load(B/(n+'.npz')) as a:
   for r in rows:
    y=a[r['编号']][-1]
    np.testing.assert_allclose(pair(y),[float(r['升']),float(r['降'])],rtol=0,atol=1.e-6)
 assert len(read(B/'美国测绘对照.csv'))==150
 assert all(r['缺点']=='0' for r in read(B/'美国坐标敏感性.csv'))
 assert len(read(B/'美国全相位.csv'))==750
 print('checked 43 USGS tiles, 8 GPX links, 8 single-source forecasts, 150 scores, 750 offsets',flush=True)
if __name__=='__main__':
 audit()
 if '--replay' in sys.argv:
  for name in ['screen','predict','survey','phase','score','grid_test','extend']:
   print('replay',name,flush=True)
   subprocess.run([sys.executable,'-B',str(B/(name+'.py'))],check=True,cwd=B,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONUTF8='1'))
  audit()
~~~~~

## 早期/定型后复核-02/扩展图幅复算/profile_rc.py

同文位置 早期/定型验证-01/JAXA地形算法-1.4.0/profile_rc.py

原文 SHA-256 efdb79c4788be8c204e5d9d1b44cec0f94cc43e1b8bbeae7c9fad0621e4f4a0e

~~~~~python
"""Shared numerical core. Inputs are the geometry and one height field."""
import numpy as np
import model4 as m
from scipy.optimize import brentq
VERSION='1.4.0'
def correction(p,h,a,b,c,d,weights,frozen=None):
    # Uphill/downhill receive identical increments so the endpoint delta cannot change.
    v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
    u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
    e,w,n,s=h[5:9]
    cross=abs((e-w)*u[:,1]-(n-s)*u[:,0])/90
    raw=h[0]
    signals=np.array([np.mean(cross/(1+np.square(np.gradient(raw)/1.5))),np.mean(abs(raw-m.blur(raw,1.25)))/20])
    coef=np.asarray(weights)
    risk=np.clip((signals-coef[2:4])/(coef[4:6]-coef[2:4]),0,1)
    risk=np.minimum(1.,1.05*risk) if frozen is None else frozen
    va,vb,vc,v0=[m.tv(y)/2 for y in (a,b,c,d)]
    extra=vb-v0
    step=np.clip(coef[0]*extra+coef[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
    adjustment=max(min(step,0)+max(step,0)*(1-max(risk))-np.prod(risk)*max(extra,0),min(-extra,step,0))
    adjustment=np.clip(adjustment,min(vc-vb,-extra,0),max(0,va-vb))
    adjustment=np.clip(adjustment,abs(raw[-1]-raw[0])/2-vb,m.tv(raw)/2-vb)
    edge=a if adjustment>0 else d if adjustment<vc-vb or (np.prod(risk)>0 and adjustment>=-extra) else c
    return adjustment,edge,risk
def base(p,h,km,w):
    if len(p)<2 or not np.isfinite(h).all() or km<=0:raise ValueError('连续段无效或含缺测')
    raw=h[0]
    if np.all(np.diff(raw)>=0) or np.all(np.diff(raw)<=0):
        return raw.copy(),np.zeros(2),0.
    a,b,c=m.profile(h,km)
    d=m.baseline(h,km)
    delta,edge,risk=correction(p,h,a,b,c,d,w)
    target=m.tv(b)+2*delta
    if abs(delta)<1e-9:z=b
    elif abs(m.tv(edge)-target)<1e-8:z=edge
    else:
        t=brentq(lambda v:m.tv(b+v*(edge-b))-target,0.,1.,xtol=1.e-13)
        z=b+t*(edge-b)
    if not np.isfinite(z).all() or abs(m.tv(z)-target)>1e-6 or max(abs(z[[0,-1]]-raw[[0,-1]]))>1.e-6:
        raise ArithmeticError('端点或总起伏不一致')
    return z,risk,delta
def segment(xy,w):
    km=m.dist(xy)[-1]/1000
    if not np.isfinite(km) or km<=0:raise ValueError('轨迹长度无效')
    p=m.grid(xy,20)
    h,miss=m.field(p)
    z,risk,delta=estimate(p,h,km,w)
    return p,h[0],z,km,miss,risk,delta

from pathlib import Path
import json
from functools import lru_cache
from shape_model import predict,change
from wave_filter import recover
@lru_cache(None)
def networks():
    return [json.loads(Path(__file__).with_name('shape_'+str(i)+'.json').read_bytes()) for i in (4,5)]
def estimate(p,h,km,w):
    z,risk,delta=base(p,h,km,w)
    if len(p)<52 or np.all(np.diff(h[0])>=0) or np.all(np.diff(h[0])<=0):
        return z,risk,delta
    residual=np.mean([predict(p,h,z,net) for net in networks()],axis=0)
    first=change(z,h[0],residual,.25)
    final=recover(first,h,1.)
    if not np.isfinite(final).all() or max(abs(final[[0,-1]]-z[[0,-1]]))>1e-6 or m.tv(final)>m.tv(h[0])+1e-6:
        raise ArithmeticError('修正超出目标范围')
    return final,risk,delta+(m.tv(final)-m.tv(z))/2
~~~~~

## 早期/定型验证-01/JAXA/profile_rc.py

同文位置 早期/定型验证-01/profile_rc.py、早期/定型验证-01/trial/profile_rc.py

原文 SHA-256 3fca027c63f6a6696d5b10ba1284c31ed2b71633fdbac9afbb54f4f3a70d0958

~~~~~python
"""Shared numerical core. Inputs are the geometry and one height field."""
import numpy as np
import model4 as m
from scipy.optimize import brentq
VERSION='1.4.0-rc.3'
def correction(p,h,a,b,c,d,weights,frozen=None):
    # Uphill/downhill receive identical increments so the endpoint delta cannot change.
    v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
    u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
    e,w,n,s=h[5:9]
    cross=abs((e-w)*u[:,1]-(n-s)*u[:,0])/90
    raw=h[0]
    signals=np.array([np.mean(cross/(1+np.square(np.gradient(raw)/1.5))),np.mean(abs(raw-m.blur(raw,1.25)))/20])
    coef=np.asarray(weights)
    risk=np.clip((signals-coef[2:4])/(coef[4:6]-coef[2:4]),0,1)
    risk=np.minimum(1.,1.05*risk) if frozen is None else frozen
    va,vb,vc,v0=[m.tv(y)/2 for y in (a,b,c,d)]
    extra=vb-v0
    step=np.clip(coef[0]*extra+coef[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
    adjustment=max(min(step,0)+max(step,0)*(1-max(risk))-np.prod(risk)*max(extra,0),min(-extra,step,0))
    adjustment=np.clip(adjustment,min(vc-vb,-extra,0),max(0,va-vb))
    adjustment=np.clip(adjustment,abs(raw[-1]-raw[0])/2-vb,m.tv(raw)/2-vb)
    edge=a if adjustment>0 else d if adjustment<vc-vb or (np.prod(risk)>0 and adjustment>=-extra) else c
    return adjustment,edge,risk
def estimate(p,h,km,w):
    if len(p)<2 or not np.isfinite(h).all() or km<=0:raise ValueError('连续段无效或含缺测')
    raw=h[0]
    if np.all(np.diff(raw)>=0) or np.all(np.diff(raw)<=0):
        return raw.copy(),np.zeros(2),0.
    a,b,c=m.profile(h,km)
    d=m.baseline(h,km)
    delta,edge,risk=correction(p,h,a,b,c,d,w)
    target=m.tv(b)+2*delta
    if abs(delta)<1e-9:z=b
    elif abs(m.tv(edge)-target)<1e-8:z=edge
    else:
        t=brentq(lambda v:m.tv(b+v*(edge-b))-target,0.,1.,xtol=1.e-13)
        z=b+t*(edge-b)
    if not np.isfinite(z).all() or abs(m.tv(z)-target)>1e-6 or max(abs(z[[0,-1]]-raw[[0,-1]]))>1.e-6:
        raise ArithmeticError('端点或总起伏不一致')
    return z,risk,delta
def segment(xy,w):
    km=m.dist(xy)[-1]/1000
    if not np.isfinite(km) or km<=0:raise ValueError('轨迹长度无效')
    p=m.grid(xy,20)
    h,miss=m.field(p)
    z,risk,delta=estimate(p,h,km,w)
    return p,h[0],z,km,miss,risk,delta
~~~~~

## 早期/定型验证-01/JAXA/route.py

同文位置 早期/定型验证-01/rc4/route.py、早期/定型验证-01/route.py、早期/定型验证-01/trial/route.py

原文 SHA-256 b6288aa6e6ee5ff3b5675b3da07badad369f916d380adc2a1927af9706b7062f

~~~~~python
"""单源 GPX 计算入口，自动校验研究包和本地瓦片。"""
from pathlib import Path
import sys,os,json,hashlib,argparse,csv
BASE=Path(__file__).resolve().parent
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def setup(folder=None):
    lock=json.loads((BASE/'lock.json').read_bytes())
    for k,h in lock['hashes'].items():
        f=BASE/k
        if f.resolve()!=f or f.parent!=BASE or digest(f)!=h:raise ValueError('文件校验失败 '+k)
    import profile_rc as core
    if core.VERSION!=lock['version']:raise ValueError('计算版本与参数不一致')
    import single
    if folder:single.use_tiles(folder)
    return core,lock['weights']
def run(f,folder=None,output=None):
    core,w=setup(folder)
    import single
    import numpy as np
    rows=[];parts=[];km=u=d=0.
    for i,xy in enumerate(single.segments(f)):
        p,x,z,length,miss,risk,delta=core.segment(xy,w)
        dy=np.diff(z,prepend=z[0])
        up=np.maximum(dy,0).cumsum()
        down=np.maximum(-dy,0).cumsum()
        if abs(up[-1]-down[-1]-x[-1]+x[0])>1e-6:raise ArithmeticError('累计量不守恒')
        if output:
            rows.extend(zip([i]*len(p),km+np.linspace(0,length,len(z)),p[:,0],p[:,1],x,z,u+up,d+down))
        parts.append(dict(segment=i,km=length,samples=len(p),up_m=up[-1],down_m=down[-1],start_m=z[0],end_m=z[-1],missing_ring=int(miss),adjust_m=delta,contour_weight=risk[0],texture_weight=risk[1]))
        km+=length;u+=up[-1];d+=down[-1]
    if output:
        if output.resolve()!=output.absolute():raise ValueError('输出不能指向链接')
        with output.open('x',encoding='utf-8-sig',newline='') as t:
            g=csv.writer(t);g.writerow('segment km lon lat raw_m profile_m up_m down_m'.split());g.writerows(rows)
    return dict(version=core.VERSION,source='JAXA',km=km,up_m=u,down_m=d,segments=parts)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gpx',type=Path)
    parser.add_argument('--tiles',type=Path,help='已核验的 AW3D30 平铺目录')
    parser.add_argument('--profile',type=Path,help='输出新的逐点 CSV 文件')
    args=parser.parse_args()
    try:print(json.dumps(run(args.gpx,args.tiles,args.profile),allow_nan=False,ensure_ascii=False))
    except (ArithmeticError,OSError,ValueError,KeyError,SyntaxError) as e:parser.error(str(e))
~~~~~

## 早期/定型验证-01/addendum.py

原文 SHA-256 67c2958c2927583a7c8d2b9317963490da22aa08787482ba171624ef7bae489b

~~~~~python
from common import *
def amend(root,n,expected,summary,append=False):
 f=root/n
 assert f.parent==root and root.resolve()==root and f.resolve()==f
 b=f.read_bytes()
 if summary.encode() in b:return
 check(f,expected);tmp=H/(n+'.writing')
 if append:data=b+b'\n'+summary.encode()+b'\n'
 else:
  head,tail=b.split(b'\n',1)
  data=head+b'\n\n'+summary.encode()+b'\n'+tail
 write(tmp,data);check(f,expected);os.replace(tmp,f)
 assert f.read_bytes()==data
 print(n,sha(f))
def place():
 root=W.parent
 assert H==W/'定型验证-01' and root.name=='tracks'
 path=root/'官方原版'/'定型补查-01'
 assert path.resolve()==path and path.is_dir()
 known={sha(f) for f in (root/'官方原版').glob('*.gpx')}
 rows=read(H/'萨尔马特证据.csv')
 items=[];lines=[]
 for r in rows:
  f=H/r['原件'];check(f,r['sha256']);assert sha(f) not in known
  name=r['下载'].split('/')[-1];g=path/name;assert path==g.parent and g.resolve()==g
  items.append((f,g))
  lines.append(f"|[{name}]({r['网页']})|[GPX](官方原版/定型补查-01/{name}) · [下载]({r['下载']})|{float(r['原始公里']):.2f}|{r['官网升']} / —|[{r['赛历升']} / {r['赛历降']}]({r['赛历']})|{r['说明']}|")
 assert len(items)==3
 body="""## 法国 Les Foulées Sarmates · 2026

[原件与网页证据](高程研究/定型验证-01/萨尔马特证据.csv) · [5 公里组地形核查](高程研究/定型验证-01/萨尔马特诊断.csv)。新增 3 份，官方原版目录合计 721 份 GPX。官网缺下降，赛历与官网分开保留，未加到成对主表。

|官方页面|原件|几何公里|官网升 / 降米|赛历升 / 降米|说明|
|---|---|---:|---:|---:|---|
""" + '\n'.join(lines)
 n='赛事轨迹索引.md';h='4e42df0cc7cdf440261e036c785d10f4b55d8acd98d821f6fcf49ccaa4335699'
 if body.encode() not in (root/n).read_bytes():check(root/n,h)
 for f,g in items:
  if not g.exists():
   with g.open('xb') as s:s.write(f.read_bytes())
  check(g,sha(f))
 amend(root,n,h,body,True)
 amend(W,'官方数据异常台账.md','edcf0130994238401beae2ff46bd696d69d6c9bf422e88eea499d68a5992397c',
"""[开发侧 291 条差异明细](定型验证-01/开发291官方差异.csv)按官方减测绘、算法减测绘、算法减官方三个方向记录。98 条至少一项差额同时超过 50 米和官网值的 5%，95 条升降同时触发。KAGASPA 20K 和 50K 存档年份 2026，组名含 2027，先核对版本。Eiger E250 的尺度证据仍按下文保留。Grindstone 2024 百英里本轮 JAXA 计算爬升 6,413.7 米，USGS 约 6,384.8 米，官网路线图 5,532 米。开发侧数据不能当作独立证明。

[法国短程证据](定型验证-01/萨尔马特证据.csv)的 5.69 公里组，官网给出 91 米，赛历给出 83 / 82 米，IGN 80 米跨度为 85.49 / 84.47 米，JAXA 为 90.44 / 88.09 米。10 公里与半马 GPX 各含 695 米点距，未补线。 [科罗拉多官网来源](定型验证-01/美西来源.csv)中，High Lonesome 同一页给出 23,300 与 23,500 英尺两种爬升，差 60.96 米。Hardrock GPX 标有 Sydney Basin 绕行，单页常规概述不能直接认作同版。""")
if __name__=='__main__':place()
~~~~~

## 早期/定型验证-01/archive.py

原文 SHA-256 4837760bd83a09f96bb325608b4c951a5facaed1e41573dd8f2bb31ad4eae211

~~~~~python
"""Append only. Run from the staging directory, never replaces past results."""
from common import *
import shutil
out=W/'定型验证-01'
def pick():
 for f in H.iterdir():
  if f.is_file() and (f.suffix in ['.py','.csv','.md','.npz','.json'] or f.name in ('ecrins-index.json.url','ecrins-sports.json.url')) and f.name not in ['工程验收.json','geotrek3.json']:yield f
 for d in ['dev','fields','variants','park','originals','trial','JAXA','sealed','tiles','references']:
  for f in (H/d).rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts and '.part' not in f.name:yield f
 for a in (H/'originals').glob('*.json'):
  for p,h in load(a)['pages']:
   f=H/p;check(f,h)
   yield f;yield f.with_suffix('.url')
def run():
 assert out.absolute()==out.resolve() and W.parent.name=='tracks' and H!=out
 files=sorted(set(pick()))
 print(out,len(files),sum(f.stat().st_size for f in files),flush=True)
 for f in files:
  assert H in f.parents and f.resolve()==f
  g=out/f.relative_to(H)
  assert g.resolve()==g and out in g.parents
  if g.exists():check(g,sha(f));continue
  if '--copy' in sys.argv:
   g.parent.mkdir(exist_ok=True,parents=True)
   with g.open('xb') as q,f.open('rb') as s:shutil.copyfileobj(s,q)
   check(g,sha(f))
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/audit_291.py

原文 SHA-256 263ad53767fc5f0db25ec06f54390b18b6d62889e6ce45bdb9819c90f436daa8

~~~~~python
"""Post-freeze administrative check only. Never imported for parameter choice."""
from common import *
def run():
 for file,digest in load(H/'第四版冻结.json').items():check(H/file,digest)
 calc={r['编号']:r for r in read(H/'开发四逐线.csv') if r['算法']=='rc4'}
 rows=[]
 for r in selected():
  k=r['编号'];f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
  a=calc[k];p,km=points(f)
  o=np.array([float(r['官方'+s]) for s in '升降'])
  b=np.array([float(r['地形'+s]) for s in '升降'])
  y=np.array([float(a[s]) for s in '升降'])
  v=single.dist(p[[0,-1]])[-1]
  flags=[]
  for s,z,q in zip('升降',o,o-b):
   if abs(q)>50 and abs(q)>.05*z:flags.append(s)
  issue=[]
  if v<30 and abs(o[0]-o[1])>50:issue.append('起终点近但公布净差超过50米')
  if any(str(date) in r['组别'] for date in range(2017,2029) if str(date)!=r['年份']):issue.append('组别含异年标识')
  row={key:r[key] for key in ['编号','地区','家族','年份','赛事','组别','平台','页面','文件相对tracks','sha256','地形来源','证据相对高程研究']}
  row.update(公里=km,首尾距离米=v,复核方向=''.join(flags),额外核查='、'.join(issue))
  for label,vals in [('官方',o),('地形80',b),('JAXA候选四',y),('官方减地形',o-b),('算法减地形',y-b),('算法减官方',y-o)]:
   row[label+'升'],row[label+'降']=vals
  rows.append(row)
 assert len(rows)==len(calc)==291
 rows.sort(key=lambda a:-max(abs(a['官方减地形升']),abs(a['官方减地形降'])))
 table('开发291官方差异.csv',rows)
 print(Counter(r['复核方向'] for r in rows),Counter(r['额外核查'] for r in rows))
 for a in rows[:7]:print(a['编号'],[round(a[k],1) for k in ['官方升','地形80升','JAXA候选四升','官方减地形升','算法减地形升']])
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/audit_old.py

原文 SHA-256 736dc6c878f15a90dde35597d65a3e3c9a37cb29380ede0f971c8bd9b4b3294c

~~~~~python
from partition import *
def audit():
 old=load(H/'旧几何.json')
 new=[(r['编号'],make_tree(points(H/r['原件'])[0])) for r in read(H/'几何清单.csv') if r['参考资格'] in ['公园空间组','赛事几何']]
 rows=[]
 for f in sorted((W.parent/'官方原版').glob('*.gpx')):
  if f.name in old:check(f,old[f.name]);continue
  doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
  for s in doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte'):
   p=np.array([(float(q.get('lon')),float(q.get('lat'))) for q in s.findall('{*}trkpt')+s.findall('{*}rtept')])
   d=np.diff(single.dist(p))
   for i,xy in enumerate(np.split(p,np.flatnonzero(d>500)+1)):
    if len(xy)<2:continue
    u=make_tree(single.grid(xy,10))
    m=max(max(overlap(t,u)[:2]) for k,t in new)
    rows.append(dict(文件=f.name,sha256=sha(f),断段=i,点=len(xy),最大覆盖=m))
 print(len(rows),max(q['最大覆盖'] for q in rows))
 table('断段重合补查.csv',rows)
if __name__=='__main__':audit()
~~~~~

## 早期/定型验证-01/blind_stress.py

原文 SHA-256 1f76bc017c6fc8e6ced433f4162c4a9133919af908223c195ee2764f8be79ae1

~~~~~python
from forecast import *
from stability import scenarios
from compare import lim
def run(kind):
 d=Dem(0);params=load(H/'trial'/'lock.json')['weights']
 verify=load(H/(kind+'预测冻结.json'))
 for name,h in verify.items():check(H/name,h)
 test=np.load(H/(kind+'JAXA.npz'));results=[]
 for i,r in enumerate(read(H/(kind+'分层.csv'))):
  k=r['编号'];f=H/r['原件'];check(f,r['sha256']);xy,=single.segments(f)
  for tag,p,km in scenarios(xy):
   h,miss=field(p,d)
   if tag=='原线':
    y,risk,delta=core.estimate(p,h,km,params)
    np.testing.assert_allclose(y,test[k][3],atol=1.e-6,rtol=0)
    base=pair(y);den=max(200,base.mean());continue
   a,b,c=core.m.profile(h,km);v=core.m.baseline(h,km)
   auto,fixed=[pair(b)+core.correction(p,h,a,b,c,v,params,rr)[0] for rr in (None,risk)]
   results.append(dict(编号=k,层=r['层'],变体=tag,升=auto[0],降=auto[1],原升=base[0],原降=base[1],波动率=max(abs(auto-base))/den,固定率=max(abs(fixed-base))/den,重选差异率=max(abs(auto-fixed))/den,缺测=miss))
  if i%25==0:print(i,flush=True)
 stats=[]
 for tag in sorted({r['变体'] for r in results}):
  rows=[r for r in results if r['变体']==tag]
  vals=np.array([[r[k] for k in ['波动率','固定率','重选差异率']] for r in rows])
  a,b,c=np.percentile(vals,95,axis=0)
  stats.append(dict(变体=tag,波动率P95=a,固定率P95=b,重选差异率P95=c,通过=int(a<=lim(tag) and c<=.02),波动超限率=np.mean(vals[:,0]>lim(tag)),重选超限率=np.mean(vals[:,2]>.02),最坏编号=rows[vals[:,0].argmax()]['编号'],最大波动率=vals[:,0].max()))
 print([r['变体'] for r in stats if not r['通过']],d.gaps)
 table(kind+'扰动.csv',results);table(kind+'扰动统计.csv',stats)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/定型验证-01/build4.py

原文 SHA-256 855bcbc96b53a09d41199841c6f46152cfa7510e38df0209c36b00261867152f

~~~~~python
from common import *
def make(out,extra):
 assert out.resolve()==out and H in out.parents
 out.mkdir(exist_ok=True)
 prior=H/'trial';lock=load(prior/'lock.json')
 for name,h in lock['hashes'].items():
  f=prior/name;check(f,h)
  if name in ['profile_rc.py','aw3d30.json']:continue
  write(out/name,f.read_bytes())
 manifest=load(prior/'aw3d30.json');manifest.update(extra)
 write(out/'aw3d30.json',json.dumps(manifest,ensure_ascii=False,indent=1,sort_keys=True).encode())
 version='1.4.0-rc.4'
 code=(prior/'profile_rc.py').read_text(encoding='utf8').replace(lock['version'],version).replace('def estimate(p,h,km,w):','def base(p,h,km,w):')
 code+="""
from pathlib import Path
import json
from functools import lru_cache
from shape_model import predict,change
from wave_filter import recover
@lru_cache(None)
def networks():
    return [json.loads(Path(__file__).with_name('shape_'+str(i)+'.json').read_bytes()) for i in (4,5)]
def estimate(p,h,km,w):
    z,risk,delta=base(p,h,km,w)
    if len(p)<52 or np.all(np.diff(h[0])>=0) or np.all(np.diff(h[0])<=0):
        return z,risk,delta
    residual=np.mean([predict(p,h,z,net) for net in networks()],axis=0)
    first=change(z,h[0],residual,.25)
    final=recover(first,h,1.)
    if not np.isfinite(final).all() or max(abs(final[[0,-1]]-z[[0,-1]]))>1e-6 or m.tv(final)>m.tv(h[0])+1e-6:
        raise ArithmeticError('修正超出目标范围')
    return final,risk,delta+(m.tv(final)-m.tv(z))/2
"""
 write(out/'profile_rc.py',code.encode())
 for name in ['shape_model.py','shape_4.json','shape_5.json','wave.py']:
  write(out/('wave_filter.py' if name=='wave.py' else name),(H/name).read_bytes())
 data=dict(weights=lock['weights'],version=version,hashes={f.name:sha(f) for f in sorted(out.iterdir()) if f.is_file() and f.name!='lock.json'})
 write(out/'lock.json',json.dumps(data,indent=1).encode())
def extra():
 d={}
 for f in sorted((H/'tiles'/'下载记录').glob('0_*.tif.json')):
  meta=load(f);name=f.stem[2:];path=H/'tiles'/'aw3d30-v3.2'/name;check(path,meta['sha256'])
  d[name[3:-4].replace('_',',')]=dict(file='高程研究/定型验证-01/'+path.relative_to(H).as_posix(),sha256=meta['sha256'],nodata=meta['nodata'])
 assert len(d)==6
 return d
if __name__=='__main__':
 import builder
 tiles=extra();builder.build(H/'JAXA',tiles)
 make(H/'rc4',tiles)
~~~~~

## 早期/定型验证-01/builder.py

原文 SHA-256 60f6cc5412cec08c5f87a201b6e10de9b251f337e22817e8ce35536764ab55c6

~~~~~python
from common import *
def build(out,extra=None):
 assert out.resolve()==out and out.is_relative_to(H)
 out.mkdir(exist_ok=True)
 import guard_profile as gp
 w=gp.prepare()['全量']
 files='single.py engine.py engine3a.py relief3.py patch3.py combine.py features4.py model4.py nets.json patch_models.json models.json config.json choice.json cfg.json requirements.txt'.split()
 for name in files:write(out/name,(D/'JAXA'/name).read_bytes())
 for name in ['profile_rc.py','route.py']:write(out/name,(H/name).read_bytes())
 manifest=single.manifest.copy()
 if extra:manifest.update(extra)
 write(out/'aw3d30.json',json.dumps(manifest,ensure_ascii=False,indent=1,sort_keys=True).encode())
 data=dict(weights=w,version='1.4.0-rc.3',hashes={n:sha(out/n) for n in files+['profile_rc.py','route.py','aw3d30.json']})
 write(out/'lock.json',json.dumps(data,indent=1).encode())
if __name__=='__main__':build(H/'trial')
~~~~~

## 早期/定型验证-01/candidate.py

原文 SHA-256 24bbbb9415e844e418a4d4ce098d4fdef072eec285ca0c0c33a31f10fbebe195

~~~~~python
"""Continuous single DEM estimator. All fit weights are supplied by caller."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
def variation(y):
 return np.abs(np.diff(y)).sum()
def signals(raw,cross):
 return np.array([np.mean(cross/(1+np.square(np.gradient(raw)/1.5))),np.mean(abs(raw-gaussian_filter1d(raw,1.25,mode='reflect')))/20])
def localize(p,h):
 vel=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 u=vel/np.maximum(np.linalg.norm(vel,axis=1),1.e-9)[:,None]
 x,y,e,m=h[5:9]
 return abs((x-y)*u[:,1]-(e-m)*u[:,0])/90
def factors(x,a,b,c,d,cross,w):
 va,vb,vc,v0=[variation(y)/2 for y in [a,b,c,d]]
 risk=np.clip((signals(x,cross)-w[2:4])/(np.asarray(w[4:6])-w[2:4]),0,1)
 excess=vb-v0
 raw=np.clip(w[0]*excess+w[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
 return va,vb,vc,v0,risk,raw
def correction(f,mode,risk0=None):
 va,vb,vc,v0,risk,raw=f
 if risk0 is not None:risk=risk0
 excess=vb-v0
 cap=max(vb,1.)
 if mode=='origin':return 0.
 if mode.startswith('wide'):
  risk=np.clip(risk*float(mode[4:]),0,1)
 if mode=='soft':
  risk=risk*risk*(3-2*risk)
 if mode=='balanced':
  risk=np.sqrt(risk)
 delta=max(min(raw,0)+max(raw,0)*(1-max(risk))-risk.prod()*max(excess,0),min(-excess,raw,0))
 if mode.startswith('cap'):
  lim=cap*float(mode[3:])/100
  delta=lim*np.tanh(delta/lim)
 if mode.startswith('bias'):
  # Bounded positive restoration, scaled by loss between short and main spans.
  delta+=max(0,min(.5*(va-vb)-delta, .01*float(mode[4:])*cap))*(1-max(risk))
 return np.clip(delta,min(vc-vb,-excess,0),max(0,va-vb))
def solve(x,a,b,c,d,f,delta):
 if abs(delta)<1e-9:return b.copy()
 va,vb,vc,v0,risk,raw=f
 target=2*(vb+delta)
 edge=a if delta>0 else d if delta<vc-vb or (risk.prod()>0 and delta>=v0-vb) else c
 if abs(variation(edge)-target)<1e-8:return edge.copy()
 t=brentq(lambda r:variation(b+r*(edge-b))-target,0,1,xtol=1.e-13)
 z=b+t*(edge-b)
 if max(abs(z[[0,-1]]-x[[0,-1]]))>1.e-6 or abs(variation(z)-target)>1.e-6:raise ArithmeticError('profile bounds')
 return z
~~~~~

## 早期/定型验证-01/catalog_delta.py

原文 SHA-256 4a87aa50989c54693eba35bbc5a2f99b683ba0b5ebd10db065246ffc471ea6c3

~~~~~python
"""Publish an evidence appendix without changing any frozen main-set rows."""
from common import *
from urllib.parse import unquote,urlsplit
def main():
 root=W.parent;folder=root/'官方原版'/'定型补查-01'
 assert root.name=='tracks' and folder.resolve()==folder and H==W/'定型验证-01'
 rows=[r for r in read(H/'几何清单.csv') if r['类别']=='赛事原件']+read(H/'美西预选.csv')
 notes={r['编号']:r for r in read(H/'赛事差异复核.csv')}
 past={sha(f) for f in (root/'官方原版').glob('*.gpx')}
 urls={v['编号']:v['页面'] for v in read(H/'美西来源.csv')}
 targets=[];lines=[]
 for r in rows:
  k=r['编号'];f=H/r['原件'];check(f,r['sha256']);assert sha(f) not in past
  g=folder/f.name;assert g.resolve()==g and g.parent==folder
  info=load(f.with_suffix('.json'));assert info['url']==r['来源'] and info['sha']==sha(f)
  for path,h in info['pages']:check(H/path,h)
  if g.exists():check(g,sha(f))
  targets.append((f,g))
  label=unquote(urlsplit(info['url']).path.split('/')[-1]).replace('|',' ').replace('[','').replace(']','')
  up=down='—'
  if k in notes:
   a=notes[k];url=a['网址'];issue=a['备注'];hint=a['口径'] or '—'
   if 'silverstatestriders' in k:hint+='，仅为合并概数'
   elif 'lamontee' in k:hint+='，版本待核'
   elif a['官网升或累计标高米']:hint+='，'+a['官网升或累计标高米']+' 米'
   if r['参考资格']!='赛事几何':issue=r['参考资格']+'，'+issue
  else:
   url=urls[k];hint='—'
   if 'hardrock' in k:
    up=down='10,192.82';hint='33,441 / 33,441 英尺'
    issue='概述为 101.8 英里，GPX 标注 Sydney Basin 绕行，待核是否同版'
   else:
    hint='23,300 和 23,500 英尺均指升'
    issue='同页两种值，未见独立降'
  lines.append(f"|[{label}]({url})|[原件](<官方原版/定型补查-01/{f.name}>) · [下载](<{info['url']}>)|{float(r['原始公里']):.2f}|{up} / {down}|{hint}|{issue}|")
 assert len(lines)==28 and len(set(sha(f) for f,g in targets))==28
 text='''## 定型研究增补原件 · 28 份待核

[原页和几何](高程研究/定型验证-01/几何清单.csv) · [日美差异](高程研究/定型验证-01/赛事差异复核.csv) · [科罗拉多来源](高程研究/定型验证-01/美西来源.csv) · [开发 291 条差异](高程研究/定型验证-01/开发291官方差异.csv)

按原版文件归档。与原 690 份合计 718 份，研究目录中的同字节副本不重复计数。保留版本或几何尚待核对的原件，主表成对升降和有效家族数保持不变。公园公开路线另作地形检验。表中合并概数和仅标累计标高的数值列在口径栏，缺失栏不按环线补全。Hardrock 的升降为官网概述，未确认适用于绕行版。

|官网与文件名|GPX|轨迹公里|公布升 / 降米|原文口径或线索|核查说明|
|---|---|---:|---:|---|---|
'''+'\n'.join(lines)+'\n'
 path=root/'赛事轨迹索引.md'
 new=H/'索引增补.tmp';old=path.read_bytes()
 if text.encode() in old:
  for f,g in targets:check(g,sha(f))
  return
 expected='a5080df71845ad61c536774b801fb969a00e90caeabb3a7574b63d7261d371a0'
 check(path,expected)
 assert new.resolve()==new
 if '--publish' not in sys.argv:print(text[-640:]);return
 folder.mkdir(exist_ok=True)
 for f,g in targets:
  if not g.exists():
   with g.open('xb') as q:q.write(f.read_bytes())
  check(g,sha(f))
 with new.open('xb') as q:q.write(old+b'\n\n'+text.encode())
 check(path,expected);os.replace(new,path)
 assert path.read_bytes()==old+b'\n\n'+text.encode()
 print('copied and verified',len(targets),sha(path))
if __name__=='__main__':main()
~~~~~

## 早期/定型验证-01/causses.py

原文 SHA-256 7d8bdb8918c266311ec26b16e5869a8fb229caad81d33a46f726599027cdb72b

~~~~~python
from common import *
from inspect_public import requests,cf,urlsplit,time,rp
from ign_blind import job,bad
import ign_blind
host='admin-pnrgca.openig.org';base=H/'additional'/host
raw=base/'raw';measure=base/'sealed'
ign_blind.F=measure
def select2():
 data=load(base/'index.json')['results'];counts=Counter();rows=[]
 for r in sorted(data,key=lambda r:(r['practice']!=18,hashlib.sha256(('20261225/'+str(r['id'])).encode()).hexdigest())):
  if r['practice'] not in (18,12) or not r.get('gpx') or not r['departure_geom'] or not 4500<=r['length_2d']<=43000:continue
  x,y=r['departure_geom']
  if not (2<=x<4 and 43<=y<45):continue
  cell=(int(12*x),int(16*y))
  if r['practice']==12 and counts[cell]>=2:continue
  counts[cell]+=1;rows.append(r)
 return rows[:240]
def crawl2(rows):
 s=requests.Session();b=s.get('https://'+host+'/robots.txt',timeout=20)
 if b.status_code in (401,403,429):return
 bot=rp.RobotFileParser();bot.parse(b.text.splitlines() if b.ok and '<html' not in b.text.lower() else [])
 for i,r in enumerate(rows):
  k=str(r['id']);u=r['gpx'];f=raw/(k+'.gpx')
  if f.exists():continue
  if not u.startswith('https://'+host+'/api/') or '/'+k+'/' not in u or not bot.can_fetch('*',u):continue
  try:
   time.sleep(max(1.25,bot.crawl_delay('*') or 0))
   z=s.get(u,timeout=(10,30))
   if z.status_code in (401,403,429):print(z.status_code,flush=True);return
   z.raise_for_status();assert b'<gpx' in z.content[:2000] and len(z.content)<8000000
   write(f,z.content)
   if i%20==0:print('GPX',i,flush=True)
  except Exception as e:print(k,type(e).__name__,flush=True)
def gather():
 rows=select2()
 for g in [raw,measure]:
  assert g.resolve()==g;g.mkdir(exist_ok=True)
 table('大考斯预选.csv',[dict(编号=r['id'],名称=r['name']['fr'],类型=r['practice'],米=r['length_2d'],网址=r['gpx']) for r in rows])
 print(len(rows),Counter(r['practice'] for r in rows),flush=True)
 with cf.ThreadPoolExecutor(1) as gp,cf.ThreadPoolExecutor(3) as pool:
  pending=gp.submit(crawl2,rows);done=set();ns=0
  while not bad['fr'].is_set():
   final=pending.done()
   for r in rows:
    k=str(r['id']);f=raw/(k+'.gpx')
    if k in done or not f.exists():continue
    try:p,km=points(f)
    except Exception:continue
    done.add(k)
    if abs(km*1000/r['length_2d']-1)>.03:continue
    plans=[(k,i,p[i:i+190]) for i in range(0,len(p),190)]
    ns+=sum(pool.map(job,plans))
    if len(done)%10==0:print('IGN',len(done),ns,flush=True)
    if bad['fr'].is_set():break
   if final:break
   time.sleep(3)
  print('end',pending.result(),len(done),ns,flush=True)
if __name__=='__main__':gather()
~~~~~

## 早期/定型验证-01/checks_offline.py

原文 SHA-256 5dfa8373216b9b1c8290f7eb27b3975f44a77e9e07b850aa66ee467210796f1a

~~~~~python
"""Offline evidence verification confined to the research tree. Fails on missing data."""
from common import *
def valid(tag):
 seals=['初始冻结'] if tag in ['park','race'] else ['第四版冻结']
 seals.extend([tag+'分组冻结',tag+'预测冻结'])
 for n in seals:
  for file,h in load(H/(n+'.json')).items():check(H/file,h)
 studies=read(H/(tag+'分层.csv'))
 labels=load(H/(tag+'测绘来源.json'))
 for name,h in labels.items():
  a,path=name.split('/',1);assert a in ['H','W']
  f=(H if a=='H' else W)/path
  assert f.is_relative_to(H) or f.is_relative_to(W)
  check(f,h)
 print(tag,'raw',len(labels),flush=True)
 for source in ['JAXA','NASA']:
  used=load(H/(tag+source+'瓦片.json'))
  for a,path,h,n in used.values():
   f=(H if a=='H' else W)/path
   assert f.parent.name==('aw3d30-v3.2' if source=='JAXA' else 'nasadem-hgt-v001')
   check(f,h)
  with np.load(H/(tag+source+'.npz')) as pred,np.load(H/'references'/(tag+'.npz')) as truth:
   assert set(pred)==set(truth)=={r['编号'] for r in studies}
   stats={v['编号']:v for v in read(H/(tag+source+'.csv'))}
   rows=[v for v in read(H/(tag+'全线.csv')) if v['源']==source and v['参考窗']=='80' and v['算法']==('rc3' if tag in ['park','race'] else 'rc4')]
   assert len(rows)==len(studies)
   for r in studies:
    k=r['编号'];check(H/r['原件'],r['sha256'])
    p=pred[k][-1];z=truth[k];h=pred[k][0]
    assert np.isfinite(p).all() and 2*len(p)-1==len(z)
    assert max(abs(p[[0,-1]]-h[[0,-1]]))<1.e-6
    assert abs(np.diff(p)).sum()<=abs(np.diff(h)).sum()+1.e-5
    v=next(v for v in rows if v['编号']==k)
    def totals(y):
     d=np.diff(y)
     return np.array([d[d>0].sum(),-d[d<0].sum()])
    # Rebuild the benchmark independently from interval boundaries.
    b=single.smooth(z,'tri',9)
    e=np.array([totals(p[i:i+26])-totals(b[2*i:2*i+51]) for i in range(0,len(p)-1,25)])
    if np.isfinite(z).all():
     np.testing.assert_allclose([float(v['分块']),float(v['全程'])],[np.mean(np.max(abs(e),1)),max(abs(totals(p)-totals(b)))],rtol=0,atol=1e-6)
    else:assert not v['全程']
    for obj in [stats[k],v]:np.testing.assert_allclose([float(obj['升']),float(obj['降'])],totals(p),rtol=0,atol=1e-6)
   print(tag,source,len(used),'tiles',len(studies),'verified',flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]:valid(tag)
~~~~~

## 早期/定型验证-01/collect.py

原文 SHA-256 37125bb007da070e9dcb34ba6edd73229ec1a0e4a2cecda86cbd106f5904b34a

~~~~~python
from inspect_public import *
from collections import Counter
def save(path,b):
 assert path.resolve()==path and path.parent==H/'park'
 if path.exists():assert path.read_bytes()==b
 else:
  with path.open('xb') as t:t.write(b)
def select():
 rows=json.loads((H/'ecrins-index.json').read_bytes())['results']
 busy=Counter();out=[]
 for r in sorted(rows,key=lambda r:(r['practice']!=8,hashlib.sha256(('20261224/'+str(r['id'])).encode()).hexdigest())):
  if r['practice'] not in [8,4] or not r['gpx'] or not r['departure_geom']:continue
  if not 4500<=r['length_2d']<=43000:continue
  x,y=r['departure_geom'];cell=(int(12*x),int(16*y))
  if r['practice']==4 and busy[cell]>=2:continue
  busy[cell]+=1;out.append(r)
 return out
def run():
 P=H/'park';assert P.resolve()==P;P.mkdir(exist_ok=True)
 data=select();print('plan',len(data),Counter(r['practice'] for r in data),flush=True)
 s=requests.Session()
 for i,r in enumerate(data):
  k=str(r['id']);u=r['gpx']
  assert u.startswith('https://geotrek-admin.ecrins-parcnational.fr/api/') and '/'+k+'/' in u
  f=P/(k+'.gpx')
  if not f.exists():
   for t in range(2):
    try:
     time.sleep(1.2)
     v=s.get(u,timeout=(10,30))
     if v.status_code in (401,403,429):print(v.status_code);return
     v.raise_for_status()
     assert b'<gpx' in v.content[:2500] and len(v.content)<12000000
     save(f,v.content);break
    except Exception as e:print(k,type(e).__name__,flush=True);time.sleep(3)
  if i%10==0:print(i,flush=True)
 print('done',len(list(P.glob('*.gpx'))))
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/colorado.py

原文 SHA-256 88cff02da24edc05559cd67f6489402a21d5112019e4148a7e2e4d53955285b8

~~~~~python
"""Separate long-course audit, no fitted scores are read during prediction."""
from grand import *
from scoring import reference as ground
from source_review import page
from collections import Counter
X=H/'external'
def inventory():
 rows=[];pages=[]
 trees={}
 for f in sorted(X.glob('*.gpx')):
  meta=load(f.with_suffix('.json'));check(f,meta['sha'])
  k=meta['key'];p,km=points(f)
  row=dict(编号=k,类别='赛事原件',名称='Hardrock 100' if 'hardrock' in k else 'High Lonesome 100',原件=f.relative_to(H).as_posix(),来源=meta['url'],sha256=sha(f),公里=km,分组=k,地区='US',层='挑战',横坡='',**rawgeo(f))
  rows.append(row);trees[k]=make_tree(p)
  for name,h in meta['pages']:
   g=H/name;check(g,h)
   pages.append(dict(编号=k,页面=g.with_suffix('.url').read_text().splitlines()[0],原件=name,sha256=h))
 paths=sorted((W.parent/'官方原版').glob('*.gpx'))+sorted((H/'originals').glob('*.gpx'))
 logs=[]
 for f in paths:
  try:p,km=points(f)
  except ValueError:
   from lxml import etree as et
   doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
   pts=np.array([(float(a.get('lon')),float(a.get('lat'))) for a in doc.findall('.//{*}trkpt')+doc.findall('.//{*}rtept')])
   if len(pts) and ((pts[:,0]>-110)&(pts[:,0]<-105)&(pts[:,1]>36)&(pts[:,1]<40)).any():raise
   continue
  u=make_tree(p)
  for k,t in trees.items():
   a,b,z=overlap(t,u)
   if max(a,b):logs.append([k,f.name,float(a),float(b),float(z)])
   assert max(a,b)<.7 and (max(a,b)<.4 or z<10)
 a,b,z=overlap(*trees.values());assert max(a,b)<.4
 dump('美西重合.json',dict(已核=len(paths),相交=logs,两线互查=[float(a),float(b),float(z)]))
 table('美西预选.csv',rows);table('美西来源.csv',pages)
 print('overlaps',logs)
def predict_us(s,rows):
 mode='NASA' if s else 'JAXA';d=Dem(s);name='us'+mode
 for f in sorted((X/'tiles'/'下载记录').glob(f'{s}_aw_*.tif.json')):
  v=load(f);file=f.stem[2:];key=file[3:-4].replace('_',',')
  d.d[key]=(X/'tiles'/('nasadem-hgt-v001' if s else 'aw3d30-v3.2')/file,v['sha256'],v['nodata'])
 data={};detail=[]
 for r in rows:
  k=r['编号'];p,km=geom(r);h,miss=field(p,d)
  z,risk,delta=core.estimate(p,h,km,w)
  rev=core.estimate(p[::-1],h[:,::-1],km,w)[0]
  assert max(abs(z-rev[::-1]))<1.e-5
  r['横坡']=cross(p,h) if s==0 else r['横坡']
  data[k]=np.stack([h[0],single.smooth(h[0],'tri',7),core.m.profile(h,km)[1],core.base(p,h,km,w)[0],z])
  detail.append(dict(编号=k,点数=len(p),缺测=miss,横坡风险=risk[0],粗糙风险=risk[1],修正=delta,反向差=max(abs(z-rev[::-1])),升=pair(z)[0],降=pair(z)[1]))
 assert not d.gaps
 table(name+'.csv',detail);dump(name+'瓦片.json',d.log)
 buf=io.BytesIO();np.savez_compressed(buf,**data);write(H/(name+'.npz'),buf.getvalue())
 d.tile.cache_clear()
def freeze_us():
 rows=read(H/'美西预选.csv')
 lock('us分组冻结',[H/f for f in ['第四版冻结.json','美西预选.csv','美西重合.json','colorado.py','grand_score.py','grand_stats.py']])
 for s in [0,1]:predict_us(s,rows)
 table('us分层.csv',rows)
 lock('us预测冻结',[H/'us分组冻结.json',H/'us分层.csv']+[H/('us'+m+f) for m in ['JAXA','NASA'] for f in ['.csv','.npz','瓦片.json']])
if __name__=='__main__':
 if '--predict' in sys.argv:freeze_us()
 else:inventory()
~~~~~

## 早期/定型验证-01/common.py

原文 SHA-256 0d9861d7fbacee3d0dad3bbf503a86d0f112c009f6a1f219423e08d0c19580cc

~~~~~python
from pathlib import Path
import os,sys,hashlib,json,csv,io
from collections import Counter,defaultdict
import numpy as np
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
A=W/'扩样-01';N=W/'扩样-02';T=W/'样本分层-01';D=W/'JAXA单源-04'
sys.path[:0]=[str(N),str(D/'JAXA')]
import single
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(f,h):
 if f.resolve()!=f or sha(f)!=h:raise ValueError(str(f))
def read(f):
 with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def load(f):return json.loads(f.read_bytes())
def write(p,b):
 assert p.resolve()==p and p.is_relative_to(H)
 if p.exists():
  if p.read_bytes()!=b:raise ValueError('frozen '+p.name)
 else:
  with p.open('xb') as t:t.write(b)
def dump(f,o):write(H/f,json.dumps(o,indent=1,ensure_ascii=False,allow_nan=False).encode())
def table(f,rows):
 assert rows
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,list(rows[0]));w.writeheader();w.writerows(rows)
 write(H/f,s.getvalue().encode('utf-8-sig'))
def points(f):
 xy,=single.segments(f);d=single.dist(xy);l=d[-1]
 p=np.stack([np.interp(np.linspace(0,l,2*round(l/20)+1),d,y) for y in xy.T],axis=1)
 assert len(p)>=5
 return p,l/1000
def pair(y):
 return np.maximum(np.diff(y)[:,None]*[1,-1],0).sum(0)
def blocks(y,step=25):return np.add.reduceat(np.maximum(np.diff(y)[:,None]*[1,-1],0),np.arange(0,len(y)-1,step),axis=0)
def ref(y,span=80):return single.smooth(y,'tri',1+span//10)
def gsi(p):
 x,y=np.deg2rad(p.T)
 x=(x/np.pi+1)*.5*(256<<14)-.5;y=(1-np.arcsinh(np.tan(y))/np.pi)*.5*(256<<14)-.5
 return coords(x,y)
def coords(x,y):
 for a,b in [(0,0),(1,0),(0,1),(1,1)]:
  i=np.floor(x).astype(int)+a;j=np.floor(y).astype(int)+b
  yield i,j,(1-abs(x-i))*(1-abs(y-j))
def asc(b):
 z=np.fromstring(b.replace(b'e',b'nan').replace(b'\r',b'').replace(b'\n',b',').strip(b','),sep=',')
 assert z.size==65536 and np.nanmin(z)>-500 and np.nanmax(z)<4000
 return z.reshape(256,256)
def raster(p,src,tile):
 out=np.zeros(len(p));size=256 if src=='JP' else 512
 for x,y,weight in gsi(p) if src=='JP' else coords(*(p*10800-.5).T):
  ids=x//size*100000+y//size
  for t in np.unique(ids):
   mask=(ids==t)&(weight>1e-10)
   if not mask.any():continue
   a=tile(*divmod(int(t),100000))
   out[mask]+=weight[mask]*a[y[mask]%size if src=='JP' else size-1-y[mask]%size,x[mask]%size]
 return out
def parse(p,b):
 a=json.loads(b)['elevations']
 if len(a)!=len(p) or np.max(abs(np.array([[q['lon'],q['lat']] for q in a])-p))>1.e-6:raise ValueError('coordinate mismatch')
 return np.array([q['z'] if q.get('measures') and q['measures'][0].get('source_name')=='RGE Alti IGN' and -500<q['z']<7000 else np.nan for q in a],float)
def selected():
 check(N/'后增快照291.csv','3628b76e97052840f6f2f4e04c82549fa86703cd5345fbdeb2040558c44cc67b')
 return read(N/'后增快照291.csv')
~~~~~

## 早期/定型验证-01/compare.py

原文 SHA-256 d2af2f5716ef21ae8ca5d66ece365874645a0c10a9a1fb3bc6a9e9fa206b447a

~~~~~python
from devpred import *
from candidate import *
mods=['origin','rc2','wide0.85','wide0.95','wide1.05','wide1.15','soft','balanced','cap4','cap8','cap12','bias0.25','bias0.5','bias1']
def lim(s):
 if s.startswith('相位'):return .01
 if s.startswith('横移'):return {3:.05,5:.08,10:.15}[abs(int(s[2:]))]
 if s=='连续扰动':return .03
 return .05
def stability(cfg):
 tests=defaultdict(list);values=[]
 for file in sorted((H/'variants').glob('*.npz')):
  initial={}
  with np.load(file) as data:
   for tag in data.files:
    x,a,b,c,d,y,cross=data[tag][:7]
    f=factors(x,a,b,c,d,cross,cfg['全量'])
    if tag=='原线':r=f[4]
    for name in mods:
     auto=pair(b)+correction(f,name)
     locked=pair(b)+correction(f,name,r)
     if name=='rc2':np.testing.assert_allclose(auto,pair(y),atol=1e-6,rtol=0)
     if tag=='原线':initial[name]=auto;continue
     base=initial[name];den=max(200,base.mean())
     delta=max(abs(auto-base));gap=max(abs(auto-locked))
     tests[name,tag].append([delta/den,gap/den,delta,max(abs(locked-base)),gap])
     values.append(dict(编号=file.stem,算法=name,变体=tag,波动=delta,波动率=delta/den,固定波动=max(abs(locked-base)),重选差异=gap,重选差异率=gap/den))
 facts=[];bad=Counter()
 for (name,tag),arr in tests.items():
  assert len(arr)==41
  a,b,c,d,e=np.array(arr).T
  ok=np.percentile(a,95)<=lim(tag) and np.percentile(b,95)<=.02
  bad[name]+=int(not ok)
  facts.append(dict(算法=name,变体=tag,通过=int(ok),波动率P95=np.percentile(a,95),重选差异率P95=np.percentile(b,95),限值=lim(tag),波动率超限率=np.mean(a>lim(tag)),重选超限率=np.mean(b>.02),中位=np.median(c),P90=np.percentile(c,90),P95=np.percentile(c,95),最大=max(c),固定P95=np.percentile(d,95),重选差异P95=np.percentile(e,95)))
 table('开发扰动统计.csv',facts);table('开发扰动详情.csv',values)
 return bad
def dev(cfg,bad):
 rows=[]
 for r in selected():
  k=r['编号'];t=np.load(H/'dev'/(k+'.npy'))
  with np.load(H/'fields'/(k+'.npz')) as db:x,a,b,c,d,y,cross=db['v'][:7]
  f=factors(x,a,b,c,d,cross,cfg['家族'][r['家族']])
  for name in mods:
   delta=correction(f,name)
   z=solve(x,a,b,c,d,f,delta)
   if name=='rc2':np.testing.assert_allclose(z,y,atol=1e-6,rtol=0)
   rows.append(score(r,name,z,t))
 report=summarize('开发',rows,None)
 v=next(r for r in report if r['算法']=='origin')
 for r in report:
  r['全程改善']=1-r['全程']/v['全程'];r['分块改善']=1-r['分块']/v['分块'];r['未过扰动']=bad[r['算法']]
  r['入围']=int(r['全程改善']>=.05 and r['分块改善']>=-.01 and not r['未过扰动'])
 table('候选诊断.csv',report);table('逐线候选诊断.csv',rows)
 for r in report:print(r['算法'],round(r['分块'],4),round(r['全程'],3),r['未过扰动'],r['入围'])
if __name__=='__main__':
 cfg=gp.prepare()
 bad=stability(cfg);dev(cfg,bad)
~~~~~

## 早期/定型验证-01/decision4.py

原文 SHA-256 22cf8a7a16733df6b0c5e44a0d57563fb23d7e9b2b040595fd032b52b4ab4582

~~~~~python
"""Apply the pre-committed thresholds. Keep scope, insufficient evidence and failures explicit."""
from common import *
from checks_offline import valid
def num(a,k):return float(a[k])
def assess():
 for f,h in load(H/'第四版冻结.json').items():check(H/f,h)
 valid('grand')
 dev={r['算法']:r for r in read(H/'开发四复核.csv')}
 def ratio(metric):return num(dev['rc4'],metric)/num(dev['1.3.0'],metric)
 tests={}
 tests['开发分块相对旧版']=ratio('分块')<=1.01
 tests['开发全程相对旧版']=ratio('全程')<=.95
 runs=load(H/'工程四结果.json')
 tests['热启动和内存']=runs['性能']['中位秒']<=2 and runs['性能']['进程峰值MiB']<512
 tests['隔离及缺测']=all(r['缺测拒绝']==r['成功']=='True' for r in read(H/'隔离复核.csv'))
 for tag in ['dev','park','grand']:
  stats=read(H/(tag+'RC4扰动统计.csv'))
  total=[v for v in stats if v['层']=='全部']
  tests[tag+'扰动']=len(total)==15 and all(v['通过']=='1' for v in total)
 layers=read(H/'grand分层.csv')
 official=read(H/'grand几何.csv')
 eligible=[r for r in official if r['参考资格']=='公园空间组']
 assert len(eligible)==len(layers)
 tests['JAXA覆盖率']=len(read(H/'grandJAXA.csv'))==len(layers) and len(layers)>=.95*len(eligible)
 tests['主采样完整及计算可用']=all(float(r['反向差'])<=1e-5 for r in read(H/'grandJAXA.csv'))
 tests['分层无组间交叉']=not ({r['分组'] for r in layers if r['层']=='常规'}&{r['分组'] for r in layers if r['层']=='挑战'})
 summary=read(H/'grand统计.csv')
 gates=read(H/'grand门槛.csv')
 for layer in ['常规','挑战']:
  r=next(r for r in summary if r['参考窗']=='80' and r['层']==layer and r['源']=='JAXA' and r['算法']=='rc4' and r['子集']=='全部')
  tests[layer+'组数']=min(int(r['全程组']),int(r['分块组']))>=10
  for baseline in ['1.3.0','T7']:
   gate=next(v for v in gates if v['层']==layer and v['源']=='JAXA' and v['算法']=='rc4' and v['对照']==baseline)
   tests[layer+'相对'+baseline]=gate['结论']=='通过'
   print(layer,baseline,gate['结论'],round(float(gate['分块比']),4),round(float(gate['全程比']),4),gate['数值超限'])
 print(tests)
 dump('第四版判定.json',dict(适用范围='大考斯独立地形；赛事、跨国家与地区不足部分仍须单列',版本='1.4.0-rc.4',检验=tests,本批是否达标=all(tests.values()),未过=[k for k,q in tests.items() if not q]))
if __name__=='__main__':assess()
~~~~~

## 早期/定型验证-01/deliver_summary.py

原文 SHA-256 d43b3a13a17ec37a1692f4ab831a7e6de99c5daa996c3a567ef564f9693f6a8f

~~~~~python
from common import *
from addendum import amend
from release_check import run,OUT
def summary():
 assert W.name=='高程研究' and H==W/'定型验证-01' and W.parent.name=='tracks'
 run()
 assert len(list((W.parent/'官方原版').rglob('*.gpx')))==721
 tests=load(H/'交付逐线复核.json')['记录']
 choices=read(H/'科罗拉多差异.csv')
 assert len(choices)==2
 extra=[]
 for r in choices:
  name='Hardrock 100' if 'hardrock' in r['编号'] else 'High Lonesome 100'
  u,v,x,y,n,m=[float(r[p]) for p in ['测绘80升','测绘80降','JAXA升','JAXA降','NASA升','NASA降']]
  extra.append(f"|[{name}]({r['官网']})|{float(r['原件公里']):.2f}|{u:,.1f} / {v:,.1f}|{x:,.1f} / {y:,.1f}|{n:,.1f} / {m:,.1f}|")
 head="""# JAXA 单源地形算法 1.4.0

2026-12-25 · 限定适用范围的离线研究定型 · [直接使用](离线使用.md) · [计算程序](JAXA地形算法-1.4.0/route.py) · [独立评价](大考斯独立地形评估.md) · [初次未通过记录](首轮封闭报告.md)

## 实际结论

采用原版 GPX 平面几何与 JAXA AW3D30，按连续路段求剖面、累计爬升与下降。全部 16 项本轮独立地形及工程判定通过。[冻结清单](第四版冻结.json)、[检验结果](第四版判定.json)、[实现交付条件](离线定型交付条件.md)与[实际逐线复核](交付逐线复核.json)均可查。冻结后唯一数值路径沿用 1.4.0-rc.4，正式研究包仅改版本号、同源图幅清单和装载校验。最初的 1.4.0-rc.3 在埃克兰常规分块改善 4.28%，没有达到 5%，该结果永久保留。随后把埃克兰整体用于开发，换用大考斯作为新封闭地区。

大考斯共 209 条，88 个隔离空间组，合计 2,581.56 公里。用 80 米尺度测绘沿线参考，常规组约 500 米分块误差 2.497 米、全程误差 9.80 米，分别比 T7 低 12.02% 和 39.07%。挑战组为 3.910 米、16.79 米，分别低 8.09% 和 6.99%。与此前 1.3.0 相比，常规全程改善 24.98%，挑战分块退化 0.22%，在事前范围内。全程误差为同一路线升降绝对误差的较大值，按组等权。挑战组全程误差 P95 仍有 43.34 米。六条线路归一化误差超过 10%，已做[尾部复查](大考斯尾部诊断.csv)。

独立地形验证支持本轮研究定型。证据覆盖一个新的法国区域，长度 4.62 至 40.84 公里，其中跑步路线 41 条。不能将公园线路计为正式赛事、将同源各尺度算作多份测绘，或将阈值理解为任意用户路线的保证。主批 291 条代表、51 家族，待核原件、法日加回归和机理挑战样例另列。千条及三千条 A 集规划尚未达到。普通和困难赛事的全新独立家族均不足以作跨赛事放行，超长赛、城市平路及中国大陆的推断尤其有限。没有将研究包接入生产或手表。

## 交付核查

[隔离入口](交付入口复核.json)通过，空目录缺地形、错误文件、参数不符、输出冲突都终止。切换内嵌高程与时间结果不变，反向升降互换，重复经过按圈数计，断段不连接。归档内初次测试因自动找到上级地形目录，未能模拟数据缺失。使用 delivery_verify.py 在缓存查找范围外重新建立临时目录复核通过。独立地形批次与交付复核已在 tracks 内重放。"""

 text=head+f"""

核对 {len(tests)} 条交付样例中，209 条包含逐点剖面对照。累计升降最大差 {max(r['最大升降差'] for r in tests):.3g} 米，逐点最大差 {max((r['最大剖面差'] or 0) for r in tests):.3g} 米。交付包摘要为 `{sha(H/OUT/'lock.json')}`。研究使用原 135 张和科罗拉多新增 3 张 AW3D30 瓦片。数值版本验证了 95.63 公里的云丘山原件，热运行中位 0.67 秒，进程峰值约 264 MiB。实跑爬升 4,580.72 米、下降 4,580.62 米，缺少同轨独立测绘，不依此判断准确度。

## 赛事资料与外部复核

- [原版索引](../../赛事轨迹索引.md)总计 721 份。新增美国、日本及法国共 31 份，保留网页、链接和原件。额外副本不重复计数。首轮主表 588 份的升降对保持原值。已有 291 条代表的[差异表](开发291官方差异.csv)中 98 条需要复查，95 条两向均超过 50 米和官网值的 5%。表中保留所有符号方向。版本冲突与官方差异不能等同于已确认的官方错误。
- [开发 291 条双单源](复核291分源地区.csv)中，JAXA 分块和全程为 3.764 米和 36.98 米，NASA 为 5.590 米和 99.98 米。NASA 只作独立迁移诊断。大考斯挑战组 NASA 全程相对自身 T7 退化 7.78%，本版不提供跨源回退。具体图幅依赖分列于[主源](复核291JAXA.csv)和[对照源](复核291NASA.csv)。
- [既有 13 条法日加复查](法日加十三线复核.csv)中，按 7 个家族等权 JAXA 全程误差 80.8 米，T7 为 81.2 米。加拿大首次诊断误读同区未覆盖的 qc0，发现缺值后按原覆盖表换回已选的 qc1，逐一核实 573 点与原升降总数。[18 条日美已见回归](race已见回归.csv)和[埃克兰开发回归](park已见回归.csv)不可算作新盲测。
- [法国短程](萨尔马特诊断.csv)官网列 91 米，赛历 83 米，IGN 爬升 85.49 米，JAXA 90.44 米，NASA 101.39 米。另两条存在 695 米跳点，未补线。[美国两条超长原件](科罗拉多差异.csv)采用 USGS 3DEP 复核，记录如下。数值为爬升 / 下降米。Hardrock 官网概述与绕行 GPX 的对应关系待核，High Lonesome 同页出现两组爬升数值，均只作诊断。两条 JAXA 全程误差均值为 38.40 米，1.3.0 为 46.03 米，T7 为 144.87 米。分块由旧版 2.242 米升至 2.275 米，退化 1.49%，超出相对旧版 1% 的数值条件。两组不足以作独立赛事统计放行，应继续保留该反例。

|官网|公里|USGS 80 米|JAXA|NASA|
|---|---:|---:|---:|---:|
"""+'\n'.join(extra)+'\n'
 write(H/'研究定型报告.md',text.encode())
 amend(W,'研究进度.md','05cb2b4604bf7a7173e0378c0caae03c2ef7f1b900c493dfaf0803a2eda4e620','[JAXA 1.4.0 离线研究定型](定型验证-01/研究定型报告.md) · [运行与复核](定型验证-01/离线使用.md) · [验证边界](定型验证-01/大考斯独立地形评估.md)。大考斯 209 条地形路线、88 个空间组通过预设独立检验，交付包 503 条一致性回放通过。普通及困难赛事的新家族不足，千条与三千条 A 集尚未达到。未改产品。')
 amend(W,'官方数据异常台账.md','822b0a23084b9b917bed8b124d6f5687de53a988a42e9af561373f08352ad021','[美国科罗拉多百英里赛道差异](定型验证-01/科罗拉多差异.csv)保存官方说法、原版公里、测绘 40 / 80 / 120 米尺度、JAXA 与 NASA 两套独立结果。官网版本问题保留，不以哪一个更接近为准。')
if __name__=='__main__':summary()
~~~~~

## 早期/定型验证-01/delivery_test.py

原文 SHA-256 58eef20e8f1e1355cc354e05a856de860c2cab6a17df61ea14b454071889025f

~~~~~python
"""Independent entry point tests. No historical modules are added to sys.path."""
from pathlib import Path
import os,sys,time,json,hashlib,csv,tempfile,shutil,subprocess
import numpy as np
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
trial='--test' in sys.argv
pkg=H/('delivery_check' if trial else 'JAXA地形算法-1.4.0')
sys.path.insert(0,str(pkg))
import route
core,_=route.setup()
import single
assert route.BASE==pkg and core.VERSION=='1.4.0'
if H.parent!=W:single.ROOT=W.parent
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def output(name,data):
 if trial:return
 path=H/name;assert path.resolve()==path
 b=json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False).encode()
 if path.exists():assert path.read_bytes()==b
 else:
  with path.open('xb') as f:f.write(b)
def check_geometry():
 env={k:v for k,v in os.environ.items() if k not in ['PYTHONPATH','TRACKS_DIR']}
 with tempfile.TemporaryDirectory(dir=H) as folder:
  root=Path(folder);assert root.resolve()==root and root.parent==H
  d=root/'bundle';shutil.copytree(pkg,d,ignore=shutil.ignore_patterns('__pycache__'))
  p=root/'test.gpx';o=root/'profile.csv'
  archive=json.loads((pkg/'aw3d30.json').read_bytes())
  f=H/'park'/'959283.gpx';shutil.copyfile(f,p)
  def run(error='',path=None):
   args=[sys.executable,'-B','bundle/route.py','test.gpx']
   if path:args+=['--profile',path.name]
   v=subprocess.run(args,cwd=root,env=env,capture_output=True,encoding='utf8',timeout=45)
   if error:
    assert v.returncode!=0 and error in v.stderr,(v.returncode,v.stderr);return
   assert v.returncode==0,v.stderr
   r=json.loads(v.stdout);assert r['source']=='JAXA' and r['version']=='1.4.0'
   return np.array([r['up_m'],r['down_m']])
  run('主采样缺失',o);assert not o.exists()
  folder=d/'tiles';folder.mkdir()
  path=folder/'aw_6_44.tif';orig=W.parent/archive['6,44']['file']
  path.write_bytes(b'invalid DEM')
  run('瓦片哈希错误',o);assert not o.exists()
  shutil.copyfile(orig,path)
  lock=d/'lock.json';data=json.loads(lock.read_bytes());data['weights'][0]+=1
  lock.write_text(json.dumps(data));run('参数不匹配',o);assert not o.exists()
  shutil.copyfile(pkg/'lock.json',lock)
  good=run(path=o);digest=h(o);run('profile.csv',o);assert h(o)==digest
  xy,=single.segments(f)
  # Use the original file vertices to avoid changing the interpolation experiment.
  from lxml import etree as et
  doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
  pts=doc.findall('.//{*}trkpt')
  if not pts:pts=doc.findall('.//{*}rtept')
  arr=[(a.get('lon'),a.get('lat')) for a in pts];assert len(arr)>10
  def encode(parts):
   body=[]
   for q in parts:
    body.append('<trkseg>'+''.join(f'<trkpt lon="{x}" lat="{y}"><ele>{10000*(-1)**i}</ele><time>2026-12-24T12:00:00Z</time></trkpt>' for i,(x,y) in enumerate(q))+'</trkseg>')
   p.write_text('<gpx><trk>'+''.join(body)+'</trk></gpx>')
  for parts,expect in [([arr],good),([arr[::-1]],good[::-1]),([arr,arr],2*good),([arr,arr[::-1]],good+good[::-1])]:
   encode(parts);np.testing.assert_allclose(run(),expect,rtol=0,atol=1.e-6)
  # Deliberately separate the two shorter segments by a large horizontal gap.
  a,b=arr[:len(arr)//4],arr[len(arr)*3//4:]
  encode([a]);x=run();encode([b]);y=run();encode([a,b]);np.testing.assert_allclose(run(),x+y,rtol=0,atol=1.e-6)
  print('fresh process suite OK',good,flush=True)
  output('交付入口复核.json',dict(版本=core.VERSION,程序摘要=h(pkg/'lock.json'),无瓦片拒绝=True,错误文件拒绝=True,错误参数拒绝=True,既有输出保留=True,忽略自带高度和时间=True,反向升降互换=True,多圈=True,往返=True,断段不连=True))
def replay():
 result=[]
 dev={t['编号']:t for t in read(H/'开发四逐线.csv') if t['算法']=='rc4'}
 frozen=np.load(H/'grandJAXA.npz')
 with tempfile.TemporaryDirectory(dir=H) as tmp:
  folder=Path(tmp);assert folder.resolve()==folder
  def verify(f,k,source,ref,profile=None):
   fp=folder/(k+'.csv') if profile is not None else None
   v=route.run(f,output=fp);p=[v['up_m'],v['down_m']]
   d=max(abs(np.array(p)-ref))
   assert d<1.e-6
   pe=None
   if profile is not None:
    values=read(fp);pe=float(max(abs(np.array([float(r['profile_m']) for r in values])-profile)))
    assert pe<1.e-6
   result.append(dict(编号=k,组=source,最大升降差=d,最大剖面差=pe))
  for i,r in enumerate(read(H/'grand分层.csv')):
   k=r['编号'];f=H/r['原件'];assert h(f)==r['sha256']
   y=frozen[k][-1];a=np.diff(y)
   verify(f,k,'独立地形',[np.maximum(a,0).sum(),np.maximum(-a,0).sum()],y)
  print('terrain',len(result),flush=True)
  for i,r in enumerate(read(W/'扩样-02'/'后增快照291.csv')):
   k=r['编号'];f=W.parent/r['文件相对tracks'];assert h(f)==r['sha256']
   verify(f,k,'开发回放',[float(dev[k][x]) for x in '升降'])
   if i%75==0:print(i,flush=True)
  f=next(r for r in read(H/'萨尔马特证据.csv') if float(r['最大点距'])<=500)
  t=next(r for r in read(H/'萨尔马特诊断.csv') if r['参考跨度']=='80' and r['源']=='JAXA' and r['版本']=='rc4')
  verify(H/f['原件'],f['编号'],'法国赛事',[float(t['预测'+x]) for x in '升降'])
  if not trial:
   for t in read(H/'usJAXA.csv'):
    f=H/'external'/(t['编号']+'.gpx')
    verify(f,t['编号'],'科罗拉多',[float(t[x]) for x in '升降'])
 assert len(result)==(501 if trial else 503)
 print('OK',len(result),max(x['最大升降差'] for x in result),flush=True)
 output('交付逐线复核.json',dict(版本=core.VERSION,程序摘要=h(pkg/'lock.json'),记录=result))
if __name__=='__main__':
 if '--quick' in sys.argv:check_geometry()
 else:replay()
~~~~~

## 早期/定型验证-01/delivery_verify.py

原文 SHA-256 ffb8a06dc4e51503c48d7d964a806a3f14c536745698a7d03a41f31c944ce7b6

~~~~~python
"""Independent entry point tests. No historical modules are added to sys.path."""
from pathlib import Path
import os,sys,time,json,hashlib,csv,tempfile,shutil,subprocess
import numpy as np
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
trial='--test' in sys.argv
pkg=H/('delivery_check' if trial else 'JAXA地形算法-1.4.0')
sys.path.insert(0,str(pkg))
import route
core,_=route.setup()
import single
assert route.BASE==pkg and core.VERSION=='1.4.0'
if H.parent!=W:single.ROOT=W.parent
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def output(name,data):
 if trial:return
 path=H/name;assert path.resolve()==path
 b=json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False).encode()
 if path.exists():assert path.read_bytes()==b
 else:
  with path.open('xb') as f:f.write(b)
def check_geometry():
 env={k:v for k,v in os.environ.items() if k not in ['PYTHONPATH','TRACKS_DIR']}
 isolated=W.parent if H.parent==W else H
 assert isolated.resolve()==isolated and not any(p.name=="高程研究" for p in [isolated,*isolated.parents])
 with tempfile.TemporaryDirectory(dir=isolated) as folder:
  root=Path(folder);assert root.resolve()==root and root.parent==isolated
  d=root/'bundle';shutil.copytree(pkg,d,ignore=shutil.ignore_patterns('__pycache__'))
  p=root/'test.gpx';o=root/'profile.csv'
  archive=json.loads((pkg/'aw3d30.json').read_bytes())
  f=H/'park'/'959283.gpx';shutil.copyfile(f,p)
  def run(error='',path=None):
   args=[sys.executable,'-B','bundle/route.py','test.gpx']
   if path:args+=['--profile',path.name]
   v=subprocess.run(args,cwd=root,env=env,capture_output=True,encoding='utf8',timeout=45)
   if error:
    assert v.returncode!=0 and error in v.stderr,(v.returncode,v.stderr);return
   assert v.returncode==0,v.stderr
   r=json.loads(v.stdout);assert r['source']=='JAXA' and r['version']=='1.4.0'
   return np.array([r['up_m'],r['down_m']])
  run('主采样缺失',o);assert not o.exists()
  folder=d/'tiles';folder.mkdir()
  path=folder/'aw_6_44.tif';orig=W.parent/archive['6,44']['file']
  path.write_bytes(b'invalid DEM')
  run('瓦片哈希错误',o);assert not o.exists()
  shutil.copyfile(orig,path)
  lock=d/'lock.json';data=json.loads(lock.read_bytes());data['weights'][0]+=1
  lock.write_text(json.dumps(data));run('参数不匹配',o);assert not o.exists()
  shutil.copyfile(pkg/'lock.json',lock)
  good=run(path=o);digest=h(o);run('profile.csv',o);assert h(o)==digest
  xy,=single.segments(f)
  # Use the original file vertices to avoid changing the interpolation experiment.
  from lxml import etree as et
  doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
  pts=doc.findall('.//{*}trkpt')
  if not pts:pts=doc.findall('.//{*}rtept')
  arr=[(a.get('lon'),a.get('lat')) for a in pts];assert len(arr)>10
  def encode(parts):
   body=[]
   for q in parts:
    body.append('<trkseg>'+''.join(f'<trkpt lon="{x}" lat="{y}"><ele>{10000*(-1)**i}</ele><time>2026-12-24T12:00:00Z</time></trkpt>' for i,(x,y) in enumerate(q))+'</trkseg>')
   p.write_text('<gpx><trk>'+''.join(body)+'</trk></gpx>')
  for parts,expect in [([arr],good),([arr[::-1]],good[::-1]),([arr,arr],2*good),([arr,arr[::-1]],good+good[::-1])]:
   encode(parts);np.testing.assert_allclose(run(),expect,rtol=0,atol=1.e-6)
  # Deliberately separate the two shorter segments by a large horizontal gap.
  a,b=arr[:len(arr)//4],arr[len(arr)*3//4:]
  encode([a]);x=run();encode([b]);y=run();encode([a,b]);np.testing.assert_allclose(run(),x+y,rtol=0,atol=1.e-6)
  print('fresh process suite OK',good,flush=True)
  output('交付入口复核.json',dict(版本=core.VERSION,程序摘要=h(pkg/'lock.json'),无瓦片拒绝=True,错误文件拒绝=True,错误参数拒绝=True,既有输出保留=True,忽略自带高度和时间=True,反向升降互换=True,多圈=True,往返=True,断段不连=True))
def replay():
 result=[]
 dev={t['编号']:t for t in read(H/'开发四逐线.csv') if t['算法']=='rc4'}
 frozen=np.load(H/'grandJAXA.npz')
 with tempfile.TemporaryDirectory(dir=H) as tmp:
  folder=Path(tmp);assert folder.resolve()==folder
  def verify(f,k,source,ref,profile=None):
   fp=folder/(k+'.csv') if profile is not None else None
   v=route.run(f,output=fp);p=[v['up_m'],v['down_m']]
   d=max(abs(np.array(p)-ref))
   assert d<1.e-6
   pe=None
   if profile is not None:
    values=read(fp);pe=float(max(abs(np.array([float(r['profile_m']) for r in values])-profile)))
    assert pe<1.e-6
   result.append(dict(编号=k,组=source,最大升降差=d,最大剖面差=pe))
  for i,r in enumerate(read(H/'grand分层.csv')):
   k=r['编号'];f=H/r['原件'];assert h(f)==r['sha256']
   y=frozen[k][-1];a=np.diff(y)
   verify(f,k,'独立地形',[np.maximum(a,0).sum(),np.maximum(-a,0).sum()],y)
  print('terrain',len(result),flush=True)
  for i,r in enumerate(read(W/'扩样-02'/'后增快照291.csv')):
   k=r['编号'];f=W.parent/r['文件相对tracks'];assert h(f)==r['sha256']
   verify(f,k,'开发回放',[float(dev[k][x]) for x in '升降'])
   if i%75==0:print(i,flush=True)
  f=next(r for r in read(H/'萨尔马特证据.csv') if float(r['最大点距'])<=500)
  t=next(r for r in read(H/'萨尔马特诊断.csv') if r['参考跨度']=='80' and r['源']=='JAXA' and r['版本']=='rc4')
  verify(H/f['原件'],f['编号'],'法国赛事',[float(t['预测'+x]) for x in '升降'])
  if not trial:
   for t in read(H/'usJAXA.csv'):
    f=H/'external'/(t['编号']+'.gpx')
    verify(f,t['编号'],'科罗拉多',[float(t[x]) for x in '升降'])
 assert len(result)==(501 if trial else 503)
 print('OK',len(result),max(x['最大升降差'] for x in result),flush=True)
 output('交付逐线复核.json',dict(版本=core.VERSION,程序摘要=h(pkg/'lock.json'),记录=result))
if __name__=='__main__':
 if '--quick' in sys.argv:check_geometry()
 else:replay()
~~~~~

## 早期/定型验证-01/dem_batch.py

原文 SHA-256 1a912103e751c53a59f645ca618690d9818bdf6a99f3cf83fc57eba63bcea7b2

~~~~~python
from pathlib import Path
import sys,os,time,json
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
sys.path.insert(0,str(W/'工具'))
import fetch_dem as fd
sys.path.insert(0,str(W/'JAXA单源-04'/'JAXA'))
import single
os.chdir(H)
assert fd.work==W and H.resolve()==H and not H.is_junction()
fd.work=H/'tiles'
fd.out=[fd.work/'aw3d30-v3.2',fd.work/'nasadem-hgt-v001']
def tasks():
 for p in [fd.work,*fd.out,fd.work/'下载记录']:
  fd.safe(p);assert not p.is_junction()
  p.mkdir(exist_ok=True)
 seen=set()
 for f in sorted((H/'originals').glob('*.gpx')):
  if 'rednewt' in f.name:continue
  xy,=single.segments(f)
  p=single.grid(xy,10)
  assert p.shape[1]==2
  for a,b in [(-.002,0),(.002,0),(0,-.002),(0,.002),(0,0)]:
   for x,y in set(map(tuple,fd.np.floor(p+[a,b]).astype(int))):
    for s,folder in enumerate(fd.out):
     if not any((base/folder.name/fd.tile(x,y)).exists() for base in [W,W/'第二阶段'/'tiles',W/'扩样-01'/'补充地形',fd.work]):
      seen.add((s,int(x),int(y)))
 return sorted(seen)
if __name__=='__main__':
 args=tasks()
 print(args,flush=True)
 if '--web' in sys.argv:
  with ThreadPoolExecutor(6) as ex:list(ex.map(fd.task,args))
  print('missing',tasks(),flush=True)
~~~~~

## 早期/定型验证-01/development.py

原文 SHA-256 3554827d3d60796c5cbf7f5acb8f951f74209c52cb64fef29cf66952b2e22433

~~~~~python
from common import *
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
E=W/'欧美验证'
@lru_cache(None)
def groups(f):
 d=defaultdict(list)
 for r in read(f):
  d[r.get('index',r.get('key'))].append(r)
 return d
def ign(log,k,p):
 out=[]
 for t in groups(log)[k]:
  f=log.parent/t['path'];check(f,t['sha256'])
  i=len(out);assert i==int(t['start'])
  out.extend(parse(p[i:i+int(t['n'])],f.read_bytes()))
 return np.array(out)
def geo(r,k,p,area):
 src=r['证据相对高程研究'];rid=r['编号']
 if src=='第二阶段/development.npz':
  with np.load(W/src) as z:return z[k+'_z']
 if src=='欧美验证/measures6.csv':
  if area=='full':return ign(E/'ign6.csv',k,p)
  f=E/('swiss_cache.npz' if area=='CH' else 'west_cache.npz')
  with np.load(f) as z:return z[area+'_'+k+'_ref']
 if src=='离线验证-08/metrics.csv':
  @lru_cache(None)
  def tile(x,y):
   f=W/'离线验证-08'/'gsi'/f'{x}_{y}.txt'
   check(f,next(row['sha256'] for row in read(f.parent.parent/'gsi.csv') if row['path'].endswith(f.name)))
   return asc(f.read_bytes())
  return raster(p,'JP',tile)
 if src=='扩样-01/法国测绘.csv':return ign(A/'请求清单.csv',k,p)
 if src=='扩样-01/跨批测绘_fr.csv':return ign(A/'跨批法国来源.csv',rid,p)
 if src=='扩样-01/原版增补核验.csv':return ign(A/'新增参考请求.csv',rid.split('_')[-1],p)
 if src=='扩样-01/官网测绘结果.csv':return ign(A/'官网参考请求.csv',rid.split('_')[-1],p)
 if src=='扩样-01/GRF测绘结果.csv':return ign(A/'GRF参考请求.csv',rid.split('_')[-1],p)
 if src=='JAXA单源-04/reference.csv':return ign(D/'ign.csv','X'+k,p)
 if src in ('JAXA单源/nice.csv','离线验证-10/ign.csv'):return ign(W/src,k,p)
 if src=='中国赛道验证/激光验证/测绘升降.csv':return None
 if src=='扩样-01/跨批测绘_us.csv':
  from PIL import Image
  @lru_cache(None)
  def tile(x,y):
   path=A/'跨批美国'/f'{x}_{y}.tif'
   check(path,next(row['sha256'] for row in read(A/'跨批美国来源.csv') if row['file'].endswith('/'+path.name)))
   with Image.open(path) as im:return np.asarray(im)
  return raster(p,'US',tile)
 raise ValueError(src)
def terrain(r,k,p,area):
 z=geo(r,k,p,area)
 if z is None:
  data=read(W/'中国赛道验证'/'激光验证'/'有效段分块.csv')
  a=np.array([[float(t['激光升']),float(t['激光降'])] for t in data if t['编号']==r['编号'] and t['源']=='JAXA' and t['有效']=='1'])
  assert len(a)==int(np.ceil((len(p)-1)/50))
  return a
 assert len(z)==len(p),(len(z),len(p))
 assert np.isfinite(z).all()
 return blocks(ref(z),50)
def main():
 area={r['id']:r['area'] for r in read(E/'measures6.csv') if r['area']!='new'}
 ids={r['id']:r['key'] for r in read(D/'replay.csv')}
 rows=selected();out=H/'dev'
 assert out.resolve()==out;out.mkdir(exist_ok=True)
 def job(r):
  k=r['编号'];f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
  try:
   p,km=points(f)
   a=terrain(r,ids.get(k),p,area.get(k))
   e=max(abs(a.sum(axis=0)-np.array([float(r['地形升']),float(r['地形降'])])))
   assert e<.011,e
   path=out/(k+'.npy');assert path.parent==out
   if path.exists():np.testing.assert_allclose(np.load(path),a,atol=1e-6,rtol=0)
   else:
    with path.open('xb') as t:np.save(t,a)
   return (k,len(a),sha(path))
  except Exception as e:
   print('FAIL',k,r['证据相对高程研究'],type(e).__name__,str(e)[:85],flush=True)
   return (k,0,'')
 with ThreadPoolExecutor(4) as ex:result=list(ex.map(job,rows))
 print('verified',sum(q[1]>0 for q in result),'blocks',sum(q[1] for q in result))
 if all(q[1] for q in result):table('开发参考.csv',[dict(编号=k,块数=n,sha256=h) for k,n,h in result])
if __name__=='__main__':main()
~~~~~

## 早期/定型验证-01/development_replay.py

原文 SHA-256 33d6a151329051e18b71ec35463cea7f207a99b2820095530779374b5f7036c8

~~~~~python
"""Re-evaluate the frozen parameters on both single-source backends, including route dependencies."""
from grand import *
from statistics_eval import metric
class Logged(Dem):
 def tile(self,k):
  self.used.add(k)
  return super().tile(k)
def evaluate(s):
 source='NASA' if s else 'JAXA'
 db={r['编号']:r for r in read(H/'开发四逐线.csv') if r['算法']=='rc4'}
 x=Logged(s);res=[]
 for i,r in enumerate(selected()):
  k=r['编号'];f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
  p,km=points(f);p=p[::2];x.used=set()
  h,miss=field(p,x);z,risk,delta=core.estimate(p,h,km,w)
  if not s:np.testing.assert_allclose(pair(z),[float(db[k][a]) for a in ['升','降']],rtol=0,atol=1.e-6)
  ref=np.load(H/'dev'/(k+'.npy'))
  for tag,y in [('rc4',z),('1.3.0',core.m.profile(h,km)[1]),('T7',single.smooth(h[0],'tri',7))]:
   a=blocks(y);e=a-ref
   res.append(dict(编号=k,地区=r['地区'],分组=r['家族'],源=source,算法=tag,公里=km,瓦片=' '.join(sorted(x.used)),分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0))),缺测=miss,升=a[:,0].sum(),降=a[:,1].sum(),测绘升=ref[:,0].sum(),测绘降=ref[:,1].sum()))
  if i%60==0:print(source,i,flush=True)
 assert not x.gaps
 dump('复核291'+source+'瓦片.json',x.log)
 table('复核291'+source+'.csv',res)
 return res
def report(data):
 rows=[]
 for s in ['JAXA','NASA']:
  for g in ['全体']+sorted({r['地区'] for r in data}):
   for name in ['rc4','1.3.0','T7']:
    t=[r for r in data if r['源']==s and r['算法']==name and g in ('全体',r['地区'])]
    rows.append(dict(源=s,地区=g,算法=name,路线=len(t),组=len(metric(t,'全程')),分块=np.mean(list(metric(t,'分块').values())),全程=np.mean(list(metric(t,'全程').values())),全程P90=np.percentile([float(r['全程']) for r in t],90),全程P95=np.percentile([float(r['全程']) for r in t],95)))
 table('复核291分源地区.csv',rows)
if __name__=='__main__':
 if len(sys.argv)>1:evaluate(int(sys.argv[1]))
 else:report(read(H/'复核291JAXA.csv')+read(H/'复核291NASA.csv'))
~~~~~

## 早期/定型验证-01/devpred.py

原文 SHA-256 cc910cc402d577eec86fce1c300780d890245bbefd55b5a2b8b1a9ab61762177

~~~~~python
from common import *
import guard_profile as gp
from scipy.ndimage import gaussian_filter1d
def fixed(x):
 for n in [3,5,7,9,11,13,17,21]:
  yield 'T'+str(n),single.smooth(x,'tri',n)
 for s in [.75,1,1.25,1.5,2,2.5,3]:
  y=gaussian_filter1d(x,s,mode='reflect');y[[0,-1]]=x[[0,-1]]
  yield 'G'+str(s),y
def summarize(q,rows,z):
 out=[]
 for m in sorted(set(x['算法'] for x in rows)):
  rs=[x for x in rows if x['算法']==m]
  fam=sorted(set(r['家族'] for r in rs))
  vals=np.array([[np.mean([r[k] for r in rs if r['家族']==f]) for k in ('分块','全程')] for f in fam])
  m1,m2=vals.mean(0)
  out.append(dict(统计=q,算法=m,条数=len(rs),家族=len(fam),分块=m1,全程=m2,分块P90=np.percentile([r['分块'] for r in rs],90),全程P90=np.percentile([r['全程'] for r in rs],90)))
 return sorted(out,key=lambda v:v['分块'])
def score(r,name,y,t):
 a=blocks(y);assert len(t)==len(a)
 e=a-t
 return dict(编号=r['编号'],地区=r['地区'],家族=r['家族'],算法=name,分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0))),升=a[:,0].sum(),降=a[:,1].sum())
def generate(r,params):
 k=r['编号'];f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
 p,km=points(f);p=p[::2]
 h,miss=gp.m.field(p)
 assert not miss
 a,b,c=gp.m.profile(h,km);v=gp.m.baseline(h,km)
 delta,edge,risk=gp.protection(p,h,params,a,b,c,v)
 y=gp.blend(b,edge,delta)[0]
 np.testing.assert_allclose(pair(b),[float(r['JAXA升']),float(r['JAXA降'])],atol=.01,rtol=0)
 xy=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 u=xy/np.maximum(np.linalg.norm(xy,axis=1),1.e-9)[:,None]
 x1,x2,e1,e2=h[5:9];cross=abs((x1-x2)*u[:,1]-(e1-e2)*u[:,0])/90
 return np.stack([h[0],a,b,c,v,y,cross,*h[1:9]])
def main():
 cfg=gp.prepare();assert 'comparator' not in sys.modules
 folder=H/'fields';assert folder.resolve()==folder;folder.mkdir(exist_ok=True)
 refs={r['编号']:r for r in read(H/'开发参考.csv')}
 rs=[]
 for i,r in enumerate(selected()):
  k=r['编号'];target=H/'dev'/(k+'.npy');check(target,refs[k]['sha256']);t=np.load(target)
  f=folder/(k+'.npz')
  if not f.exists():
   vals=generate(r,cfg['家族'][r['家族']])
   with f.open('xb') as s:np.savez_compressed(s,v=vals)
  else:
   with np.load(f) as s:vals=s['v']
  x,a,b,c,v,y=vals[:6]
  for m,z in [('原始',x),('1.3.0',b),('rc2留家族',y),('自适应基线',v),*fixed(x)]:rs.append(score(r,m,z,t))
  if i%50==0:print(i,flush=True)
 table('开发全量对照.csv',rs)
 v=summarize('全体',rs,None);table('开发方案对照.csv',v)
 print([(q['算法'],round(q['分块'],3),round(q['全程'],2)) for q in v])
if __name__=='__main__':main()
~~~~~

## 早期/定型验证-01/discrepancy.py

原文 SHA-256 50a46969934ff8f5a9349906108d2aa51635297022a40e930c1cdf6cbf1ccfeb

~~~~~python
from source_review import *
def run():
 source=read(H/'几何清单.csv')
 sr=read(H/'race全线.csv')
 evidence=[];out=[]
 for r in source:
  if r['类别']!='赛事原件':continue
  f=H/r['原件'];k=r['编号'];m=load(f.with_suffix('.json'));host=r['名称']
  files=[H/q for q,h in m['pages']]
  if host=='okushinano100.com':files.append(H/'survey'/host/'7b0232371dc248b3.page')
  if host=='www.lamontee.net':files.append(H/'survey'/host/'68816ecd0f571ee9.page')
  for doc in files:
   evidence.append(dict(编号=k,页面=doc.with_suffix('.url').read_text().splitlines()[0],原件=doc.relative_to(H).as_posix(),sha256=sha(doc)))
  doc=files[-1];t=page(doc)
  up=down='';notes=r['说明'];label=''
  if host=='silverstatestriders.com':
   ft={'3952':1800,'a17a':5500,'e716':9000}[k[-12:-8]]
   assert f'{ft:,} feet of ascent/descent' in t
   up=down=ft*.3048;label=f'约 {ft:,} 英尺 ascent/descent'
   notes='官网为合并升降概数，不能当作独立实测对；另核原件版次'
  elif host=='okushinano100.com':
   if '50km' in f.with_suffix('.json').read_text(encoding='utf8'):
    assert '2,450m' in t and '2650m' in t
    label='2,450 / 2650 m 两处累计标高';notes='2026 上越妙高 50 km 同一页面两处差 200 m，不择一'
   else:up=500;label='14km 累积标高 500 m';notes='原件约 13.2 km，仅有累计标高'
  elif host=='www.forestrail.com':
   up={'12b2':2720,'b519':1250,'bb66':460}[k[-12:-8]]
   assert f'{up:,}m' in t
   label='2026 累积标高';notes='未见单列下降'
  elif host=='www.rh-track.com':
   assert '累積標高470m' in t
   up=470;label='20 km 一圈';notes='仅计单圈，不能拿单圈对比八圈'
  elif host=='www.lamontee.net':
   up=6500 if 'klesha' in r['来源'] else 3600
   label='2026 约 108 km' if up==6500 else '2026 约 55 km'
   notes='几何里程与官网不一致，版本待核，暂不比较'
  elif host=='www.hasetsune.jp':notes='GPX 约 62.9 km，先核实是否完整及是否临时变更'
  elif r['参考资格']=='赛事几何':notes='未核实同版升降对，待补证'
  row=dict(编号=k,几何公里=r['原始公里'],资格=r['参考资格'],网址=doc.with_suffix('.url').read_text().splitlines()[0],口径=label,官网升或累计标高米=up,官网降米=down,备注=notes)
  for s in ['JAXA','NASA']:
   for span in ['80','40','120']:
    a=next((v for v in sr if v['源']==s and v['编号']==k and v['算法']=='rc3' and v['参考窗']==span),{})
    for name in '升降':
     row[s+name]=a.get(name,'')
     row['测绘'+span+name]=a.get('参考'+name,'')
  out.append(row)
 table('赛事差异复核.csv',out);table('赛事页面.csv',evidence)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/engineering.py

原文 SHA-256 5cead7548872afca61f7f97c00ea6618dba68911b31284aab2298099739fba44

~~~~~python
"""Independent functional checks and performance measurements, no training."""
from pathlib import Path
import os,sys,csv,json,hashlib,time,statistics,ctypes,io
import numpy as np
H=Path(__file__).resolve().parent
W=H.parent if H.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
B=H/('JAXA' if (H/'JAXA').exists() else 'trial')
sys.path.insert(0,str(B))
import route
core,w=route.setup()
import single,model4
def pair(z):return np.maximum(np.diff(z)[:,None]*[1,-1],0).sum(0)
def mem():
 if os.name=='nt':
  x=(ctypes.c_size_t*10)()
  ok=ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(x),ctypes.sizeof(x))
  if not ok:raise OSError('memory info')
  return x[1]/(1024*1024)
 import resource
 return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
def assertion(x,msg):
 if not x:raise AssertionError(msg)
def test():
 x0=110.;L=4000
 def p(t):return np.column_stack([x0+np.asarray(t)/111195,np.zeros(len(t))])
 logs=[]
 for name,func in [('平路',lambda t:0*t+300),('负海拔',lambda t:0*t-35),('长坡',lambda t:t*.12-25),('单调下坡',lambda t:-.012*t),('窄峰',lambda t:30*np.exp(-((t-1700)/30)**2)),('窄谷',lambda t:-30*np.exp(-((t-2100)/30)**2)),('短坡120',lambda t:8*np.sin(2*np.pi*t/120)),('短坡160',lambda t:8*np.sin(2*np.pi*t/160)),('长短混合',lambda t:40*np.sin(2*np.pi*t/1000)+5*np.cos(2*np.pi*t/140))]:
  a=np.linspace(0,L,201);g=p(a)
  h,miss=model4.field(g,lambda xy:func((xy[:,0]-x0)*111195),(0,0))
  assert miss==0
  z,risk,delta=core.estimate(g,h,4.,w)
  ref=single.smooth(func(np.linspace(0,L,401)),'tri',9)
  rev=core.estimate(g[::-1],h[:,::-1],4.,w)[0]
  assert max(abs(z-rev[::-1]))<1.e-5
  assert abs(pair(z)[0]-pair(z)[1]-h[0,-1]+h[0,0])<1e-5
  if name in ['平路','负海拔','长坡','单调下坡']:assert max(abs(pair(z)-pair(ref)))<1.e-5
  logs.append(dict(测试=name,参考升=pair(ref)[0],参考降=pair(ref)[1],候选升=pair(z)[0],候选降=pair(z)[1],峰偏移米=abs(np.argmax(ref)*10-np.argmax(z)*20) if '窄峰'==name else None,谷偏移米=abs(np.argmin(ref)*10-np.argmin(z)*20) if '窄谷'==name else None,过冲=max(0.,z.max()-func(a).max(),func(a).min()-z.min())))
 # Four synthetic adjacent tiles with a common analytic plane, including negative coordinates.
 old=single.tile
 class Tile:
  def __init__(self,x,y,hole):self.x=x;self.y=y;self.hole=hole
  def __getitem__(self,ij):
   row,col=ij;x=self.x*3600+col;y=self.y*3600+3599-row
   return np.where(self.hole&(x==0)&(y==0),-32768,100+x+2*y)
 try:
  single.tile=lambda x,y:(Tile(x,y,False),-32768)
  uv=np.array([[.5,.5],[-.5,.5],[0.,0.],[-.125,.375],[.5,-1.5],[1.,2.]])
  np.testing.assert_allclose(single.sample(uv/3600),100+uv[:,0]+2*uv[:,1]-1.5,rtol=0,atol=1.e-9)
  single.tile=lambda x,y:(Tile(x,y,True),-32768)
  a=single.sample(uv/3600)
  assert np.isnan(a[0]) and np.isnan(a[2]) and np.isfinite(a[1])
  try:model4.field(uv/3600,single.sample,(0,0))
  except single.MissingData:pass
  else:raise AssertionError('NoData')
  h,n=model4.field(np.array([[2.5,.5],[3.5,.5],[4.5,.5]])/3600,single.sample,(0,0))
  assert n and np.isfinite(h).all()
 finally:single.tile=old
 # The parser expects paths. Use its real file entry with a scoped temporary.
 import tempfile
 def filetest(body):
  b=('<gpx><trk>'+''.join('<trkseg>'+''.join('<trkpt lat="0" lon="'+str(x)+'"/>' for x in row)+'</trkseg>' for row in body)+'</trk></gpx>').encode()
  with tempfile.TemporaryDirectory(dir=os.environ['TEMP']) as dst:
   f=Path(dst)/'input.gpx';f.write_bytes(b);return single.segments(f)
 q=filetest([[0,.001],[1,1.001]]);assert len(q)==2 and 221<sum(single.dist(v)[-1] for v in q)<224
 for case in [[[0,.1]],[[0,0]],[[0]],[[0,181]]]:
  try:filetest(case)
  except ValueError:pass
  else:raise AssertionError('invalid input')
 # Repeated traversal must not be deduplicated. Out-and-back is real geometry.
 q=filetest([[0,.001,0,.001,0]])[0]
 assert 444<single.dist(q)[-1]<446
 for n in (1,2):
  t=np.tile(np.r_[np.arange(100),np.arange(100,0,-1)],n);t=np.r_[t,0]
  xy=p(20*t)
  h,_=model4.field(xy,lambda u:.04*(u[:,0]-x0)*111195,(0,0))
  z=core.estimate(xy,h,4*n,w)[0]
  assert abs(pair(z)[0]-pair(z)[1])<1e-6 and pair(z)[0]>60*n
  logs.append(dict(测试='往返圈数'+str(n),候选升=pair(z)[0],候选降=pair(z)[1]))
 return logs
def bench():
 f=W.parent/'官方原版'/'mount-yun_100k-2026.gpx'
 route.run(f,W/'aw3d30-v3.2')
 vals=[];m=mem()
 for i in range(6):
  t=time.perf_counter();v=route.run(f,W/'aw3d30-v3.2');vals.append(time.perf_counter()-t)
 peak=mem();s=statistics.median(vals)
 assert s<=2 and peak<512
 return dict(原件=f.name,公里=v['km'],测量秒=vals,中位秒=s,进程峰值MiB=peak,热身峰值MiB=m)
if __name__=='__main__':
 results=test();b=bench()
 out=dict(剖面=results,性能=b,单源='comparator' not in sys.modules)
 print(json.dumps(b,ensure_ascii=False))
 if '--record' in sys.argv:
  with (H/'工程复核.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=1,default=lambda v:v.item(),allow_nan=False)
~~~~~

## 早期/定型验证-01/fetch_public.py

原文 SHA-256 d21da26200c6cdabb6eff6b93c11131d4532698e29f3cb0c59cc14fac26861ff

~~~~~python
from inspect_public import *
def fetch(s):
 k,u=s.strip().split(' ',1);assert safe(u) and re.fullmatch(r'[A-Za-z0-9._-]+',k)
 f=H/k
 if f.exists():return
 try:
  with requests.get(u,timeout=(9,38),stream=True) as r:
   r.raise_for_status();b=bytearray()
   for q in r.iter_content(65536):
    b.extend(q)
    if len(b)>16000000:raise ValueError('oversize')
   if k.endswith('.gpx'):assert b'<gpx' in b[:1800]
   with f.open('xb') as t:t.write(b)
   f.with_suffix(f.suffix+'.url').write_text(u+'\n'+r.url,encoding='utf8')
   print(k,r.status_code,len(b),flush=True)
 except Exception as e:print(k,str(e)[:100],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(fetch,sys.stdin.read().strip().splitlines()))
~~~~~

## 早期/定型验证-01/fit_shape.py

原文 SHA-256 4ba70db6849d7b29001fc8327ffb00bd6644a085d2b6f854a28109d938562b2a

~~~~~python
from common import *
import shape_model as sm
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
def fold(r):return int(sha256(r['分组'].encode()).hexdigest()[:8],16)%4
from hashlib import sha256
def case(r):
 f=H/'learn'/(r['编号']+'.npz');check(f,r['sha256'])
 with np.load(f) as z:return z['p'],z['h'],z['z'],z['y']
def fit(j):
 seed=20261225+j;random=np.random.default_rng(seed)
 rows=[r for r in read(H/'学习输入.csv') if j>=4 or fold(r)!=j]
 counts=Counter(r['分组'] for r in rows)
 X=[];Y=[];lens=[];pairs=[];n=0
 for r in rows:
  p,h,z,y=case(r);size=min(620,len(y));a=random.integers(len(y)-size+1)
  X.append(sm.design(p,h,y)[a:a+size]);Y.append(y[a:a+size]);lens.append(size)
  t=z[2*a:2*(a+size)-1]
  for span,step,w in [(5,6,.18),(12,7,.4),(25,6,1.),(55,18,.75),(160,40,.6)]:
   left=np.arange(5+random.integers(step),size-span-5,step);right=left+span
   v=np.r_[0,np.cumsum(abs(np.diff(t)))]
   pairs.extend(zip(left+n,right+n,t[2*right]-t[2*left],v[2*right]-v[2*left],np.full(len(left),w/np.sqrt(counts[r['分组']]*(size/500)))))
  n+=size
 x=np.vstack(X);mu=x.mean(0);sd=x.std(0)+.0001
 x=np.column_stack([np.clip((x-mu)/sd,-4,4),np.ones(n)])
 y0=np.concatenate(Y);l,r,net,tv,w=np.array(pairs).T;l=l.astype(int);r=r.astype(int);w/=w.sum()
 width=1.12;dim=15
 start=np.repeat(np.cumsum(lens)-lens,lens);size=np.repeat(lens,lens)
 k=np.arange(-4,5);f=np.exp(-.5*(k/width)**2);f/=f.sum()
 ids=np.arange(n)[:,None]-start[:,None]+k
 ids=np.where(ids<0,-1-ids,ids);ids=np.where(ids>=size[:,None],size[:,None]*2-1-ids,ids)+start[:,None]
 smooth=csr_matrix((np.tile(f,n),(np.repeat(np.arange(n),9),ids.ravel())),shape=(n,n))
 def cost(theta):
  a=theta[:-dim].reshape(-1,dim);v=theta[-dim:]
  u=np.tanh(x@a)
  y=y0+smooth@(u@v)
  step=np.diff(y);cum=np.r_[0,np.cumsum(abs(step))]
  e=y[r]-y[l]-net;b=cum[r]-cum[l]-tv
  t1=np.hypot(e,.85);t2=np.hypot(b,.85)
  def grad(t):return np.bincount(r,t,minlength=n)-np.bincount(l,t,minlength=n)
  d=-np.cumsum(grad(w*b/t2))[:-1]*np.sign(step)
  g=smooth.T@(grad(w*e/t1)+.85*(np.r_[0,d]-np.r_[d,0]))
  reg=.0014
  return w@(t1+.85*t2)+reg*(theta@theta),np.r_[(x.T@((1-u*u)*g[:,None]*v)).ravel(),g@u]+2*reg*theta
 initial=random.normal(0,.04,(x.shape[1]+1,dim));initial[-2]=.25;initial[-1]=-.35
 theta=initial.ravel();u=random.normal(size=theta.shape);eps=1.e-7
 err=abs((cost(theta+eps*u)[0]-cost(theta-eps*u)[0])/(2*eps)-cost(theta)[1]@u)
 print('gradient',j,err,n,flush=True);assert err<.0005
 res=minimize(cost,theta,jac=True,method='L-BFGS-B',options=dict(maxiter=130,maxcor=8))
 a=res.x[:-dim].reshape(-1,dim)
 net=dict(mu=mu.tolist(),sd=sd.tolist(),w=a[:-1].tolist(),b=a[-1].tolist(),v=res.x[-dim:].tolist(),smooth=width,seed=seed,nit=int(res.nit),loss=res.fun)
 dump(f'shape_{j}.json',net);print(j,res.nit,res.fun,flush=True)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(2) as pool:list(pool.map(fit,[j for j in range(6) if not (H/f'shape_{j}.json').exists()]))
~~~~~

## 早期/定型验证-01/forecast.py

原文 SHA-256 21f8d4d95f988f2e27f8272c18844b3031af538cf09b90adb3c81f9959501597

~~~~~python
"""Only geometry and the named DEM are read. Never load survey or official totals."""
from common import *
from functools import lru_cache
from PIL import Image
sys.path.insert(0,str(H/'trial'))
import profile_rc as core
def catalog(s):
 d={}
 if s==0:
  for k,a in load(H/'trial'/'aw3d30.json').items():d[k]=W.parent/a['file'],a['sha256'],a['nodata']
 else:
  for r in read(W/'清单'/'瓦片状态.csv'):
   if r['grid']=='3601' and r['sha256']:d[r['经度']+','+r['纬度']]=W.parent/r['文件'],r['sha256'],int(r['nodata'])
 for b in [W/'离线验证-01'/'timing_tiles',W/'离线验证-02'/'tiles',W/'离线验证-03'/'tiles',W/'第二阶段'/'tiles',A/'补充地形',H/'tiles']:
  for f in sorted((b/'下载记录').glob(f'{s}_aw_*.tif.json')):
   a=load(f);name=f.stem[2:];k=name[3:-4].replace('_',',')
   g=b/('nasadem-hgt-v001' if s else 'aw3d30-v3.2')/name
   if g.exists() and int(a['grid'])==3600+s:d.setdefault(k,(g,a['sha256'],int(a['nodata'])))
 return d
class Dem:
 def __init__(self,s):
  self.s=s;self.d=catalog(s);self.log={};self.gaps=set()
 @lru_cache(7)
 def tile(self,k):
  f,h,n=self.d[k];check(f,h)
  assert f.is_relative_to(W) or f.is_relative_to(H)
  root=H if f.is_relative_to(H) else W
  self.log[k]=['H' if root==H else 'W',f.relative_to(root).as_posix(),h,n]
  with Image.open(f) as im:b=np.array(im)
  assert b.shape==(3600+self.s,)*2
  return b,n
 def __call__(self,xy):
  u,v=xy.T*3600-(0 if self.s else .5)
  out=np.zeros(len(u))
  for i,j,w in coords(u,v):
   code=(i//3600+180)*1000+j//3600+90
   for c in np.unique(code):
    t=(code==c)&(w>1e-10)
    if not t.any():continue
    k=f'{c//1000-180},{c%1000-90}'
    try:b,n=self.tile(k)
    except KeyError:self.gaps.add(k);out[t]=np.nan;continue
    z=b[3599+self.s-j[t]%3600,i[t]%3600]
    out[t]+=np.where(z==n,np.nan,z*w[t])
  return out
def geom(r):
 f=H/r['原件'];check(f,r['sha256'])
 p,km=points(f)
 return p[::2],km
def field(p,d):
 return core.m.field(p,d,(0,0) if d.s else (-3,6))
def cross(p,h):
 v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
 u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
 e,w,n,s=h[5:9]
 return float(abs((e-w)*u[:,1]-(n-s)*u[:,0]).mean()/90)
def prep(kind):
 d=Dem(0);rows=[];groups=defaultdict(float)
 for r in read(H/'几何清单.csv'):
  if r['参考资格']!=('公园空间组' if kind=='park' else '赛事几何'):continue
  p,km=geom(r);h,miss=field(p,d)
  area='FR' if kind=='park' else 'JP' if p[0,0]>120 else 'US'
  score=cross(p,h);g=r['分组']
  groups[g]=max(groups[g],score if kind=='park' else float(area=='JP' or km>120))
  rows.append(dict(**r,地区=area,横坡=score,公里=km))
 print(kind,len(groups),len(rows),d.gaps,flush=True)
 assert len(groups)==(38 if kind=='park' else 9) and not d.gaps
 hard=set(sorted(groups,key=lambda g:(-groups[g],g))[:14]) if kind=='park' else {g for g,z in groups.items() if z}
 for r in rows:r['层']='挑战' if r['分组'] in hard else '常规'
 table(kind+'分层.csv',rows)
 d.tile.cache_clear()
def forecast(kind,s):
 d=Dem(s);mode=['JAXA','NASA'][s];name=kind+mode
 rows=[];data={};w=load(H/'trial'/'lock.json')['weights']
 for r in read(H/(kind+'分层.csv')):
  k=r['编号'];p,km=geom(r);h,miss=field(p,d)
  y,risk,delta=core.estimate(p,h,km,w)
  inv=core.estimate(p[::-1],h[:,::-1],km,w)[0]
  a=core.m.profile(h,km)[1]
  data[k]=np.stack([h[0],single.smooth(h[0],'tri',7),a,y])
  err=max(abs(pair(inv)[::-1]-pair(y)))
  assert err<1.e-5 and abs(np.diff(pair(y))[0]+y[-1]-y[0])<1.e-5
  rows.append(dict(编号=k,点数=len(p),缺测=miss,横坡风险=risk[0],粗糙风险=risk[1],修正=delta,反向差=err,升=pair(y)[0],降=pair(y)[1]))
 print(name,len(rows),d.gaps,flush=True)
 assert not d.gaps
 table(name+'.csv',rows);dump(name+'瓦片.json',d.log)
 buf=io.BytesIO();np.savez_compressed(buf,**data);write(H/(name+'.npz'),buf.getvalue())
 d.tile.cache_clear()
def lock(name,files):
 dump(name+'.json',{f.relative_to(H).as_posix():sha(f) for f in sorted(files)})
def freeze(kind):
 lock('初始冻结',[H/f for f in ['定型设计.md','盲测方案.md','几何清单.csv','重合记录.csv','common.py','partition.py','forecast.py']]+[f for f in (H/'trial').iterdir() if f.is_file()])
 prep(kind)
 lock(kind+'分组冻结',[H/'初始冻结.json',H/(kind+'分层.csv')])
 for s in [0,1]:forecast(kind,s)
 lock(kind+'预测冻结',[H/(kind+'分组冻结.json')]+[H/(kind+m+f) for m in ['JAXA','NASA'] for f in ['.csv','.npz','瓦片.json']])
if __name__=='__main__':freeze(sys.argv[1])
~~~~~

## 早期/定型验证-01/fr_events.py

原文 SHA-256 3effe39333d42b9250c0025be84048e3dc637a17b7cec0108e26812468bc647f

~~~~~python
"""Public federation / organizer homepages linked from the stored competition calendar."""
from common import *
from inspect_public import cf,requests,rp,time,html,urlsplit,urljoin,re
base=H/'external'/'frsites'
targets="""albatrail.wixsite.com alnmathletisme.athle.fr apedurouret.com apetralbinca.fr asbyvelines.fr asspvergeze.athle.fr ata.athle.fr avdsa.net bvhcpeyrollais.fr cahm-athle.fr comitedesfetes-reyvroz.fr csendurance.wixsite.com csmezzavia.com lasancylienne.wixsite.com les-foulees-sarmates.com macadam07.fr madeloc-skytrail.wixsite.com ohmorsbronn.fr perigordnoirathletisme.jimdofree.com peronne.rotaryd1520.org roanne.ffcam.fr tcfc.fr traildesruthenes.wixsite.com trailmontaigoual.wordpress.com trailmontsardeche.wordpress.com trailpaysdedieulefitdrome.jimdofree.com trailsvalleedubrevon.weebly.com usprunningtrail36.wixsite.com vcpaysvallonnais.wordpress.com www.alpha-sport-event.fr www.alpizancon.fr www.cfmesigny.com www.combloux.com www.crosstriathlondulacdepaladru.fr www.crra.run www.dainville-ac.fr www.fsgt93.fr www.grandes-heures-nature.fr www.la-plagne.com www.la4pattes.fr www.lacannetoise.com www.lechambon.org www.ledevoluy.com www.lesgets.com www.lesorres.com www.lespoumpils.fr www.lesrunnersdeladigue.com www.macadam07.fr www.meribel-sport-montagne.com www.occ-omnisports.com www.passy-mont-blanc.com www.pulse-sports-agency.com www.spuclasterka.fr www.team-volt.com www.teambostet.fr www.tkal.fr www.tourdescrus.fr www.tropevent.com www.unavita.fr www.vars.com www.vytajog.fr""".split()
def ok(u,host):
 q=urlsplit(u)
 return q.scheme=='https' and q.hostname==host and not q.port and not q.username and not q.query and not q.fragment
def checksite(x):
 host,u=x;folder=base/host;file=folder/'status.json'
 assert folder.parent==base and folder.resolve()==folder
 folder.mkdir(exist_ok=True)
 if file.exists():return
 client=requests.Session()
 results=[];queue=[u];links=set()
 try:
  res=client.get('https://'+host+'/robots.txt',timeout=(6,10),allow_redirects=False)
  if res.status_code not in (200,404):return
  bot=rp.RobotFileParser();bot.parse(res.text.splitlines() if res.ok and '<html' not in res.text.lower() else [])
  for v in queue:
   if len(results)>=8:break
   if not ok(v,host) or not bot.can_fetch('*',v):continue
   time.sleep(max(1.1,bot.crawl_delay('*') or 0))
   response=client.get(v,timeout=(7,19),allow_redirects=False)
   if response.status_code in (401,403,429):break
   if response.is_redirect:
    target=urljoin(v,response.headers.get('Location',''))
    if target not in queue and len(queue)<60 and ok(target,host):queue.append(target)
    continue
   if not response.ok or len(response.content)>5000000:continue
   results.append(v)
   doc=html.fromstring(response.content)
   for a in doc.xpath('//a[@href]'):
    link=urljoin(v,a.get('href').split('#')[0])
    if not ok(link,host):continue
    if link.lower().endswith('.gpx'):
     links.add(link);tag=hashlib.sha256(v.encode()).hexdigest()[:18]
     write(folder/(tag+'.page'),response.content);write(folder/(tag+'.url'),v.encode())
    elif link not in queue and re.search(r'parcours|epreuve|trac[eé]|t[rR]ail|course|gpx|20[1-2]\d|boucle|inscription|kilom|distance|[0-9]\s*km',link+' '+a.text_content(),re.I) and not re.search(r'\.(pdf|jpg|png|zip|gpx|docx?)$',link,re.I) and len(queue)<60:queue.append(link)
  for link in sorted(links)[:10]:
   if not bot.can_fetch('*',link):continue
   time.sleep(max(1.2,bot.crawl_delay('*') or 0))
   resp=client.get(link,timeout=(8,25),allow_redirects=False)
   if resp.status_code in (401,403,429):break
   if resp.ok and b'<gpx' in resp.content[:1500] and len(resp.content)<15000000:
    name=hashlib.sha256(link.encode()).hexdigest()[:16]
    write(folder/(name+'.gpx'),resp.content);write(folder/(name+'.url'),link.encode())
    print('GPX',host,name,flush=True)
  write(file,json.dumps(dict(pages=results,links=sorted(links))).encode())
 except Exception as e:print(host,type(e).__name__,flush=True)
if __name__=='__main__':
 assert base.resolve()==base;base.mkdir(exist_ok=True)
 urls={}
 for r in read(A/'赛历线索.csv'):
  u=r['赛事网站'];host=urlsplit(u).hostname
  if host in targets and r['国家']=='FR' and ok(u,host):urls.setdefault(host,u)
 print('public sites',len(urls),flush=True)
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(checksite,urls.items()))
~~~~~

## 早期/定型验证-01/grand.py

原文 SHA-256 641f82ccc1a77b32b3dc4c1d1a569bd4fd513af89924aad972a5ca521be8fff4

~~~~~python
"""Independent Grand Causses pre-registration and prediction."""
from common import *
sys.path.insert(0,str(H/'rc4'))
import route
core,w=route.setup()
assert core.VERSION=='1.4.0-rc.4'
from partition import make_tree,overlap,Groups,rawgeo
from forecast import Dem,field,geom,cross,lock
base=H/'additional'/'admin-pnrgca.openig.org'
def partition():
 old=[]
 for f in sorted((W.parent/'官方原版').glob('*.gpx'))+sorted((H/'park').glob('*.gpx'))+sorted((H/'originals').glob('*.gpx')):
  try:q,l=points(f)
  except ValueError:
   # Keep jump-separated portions for overlap checks only.
   from lxml import etree as et
   x=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
   for seg in x.findall('.//{*}trkseg')+x.findall('.//{*}rte'):
    p=np.array([(float(t.get('lon')),float(t.get('lat'))) for t in seg.findall('{*}trkpt')+seg.findall('{*}rtept')])
    if len(p)<2:continue
    for xy in np.split(p,np.flatnonzero(np.diff(single.dist(p))>500)+1):
     if len(xy)>=2:old.append((f.name,make_tree(single.grid(xy,10))))
   continue
  old.append((f.name,make_tree(q)))
 rows=[];links=[];group=Groups();dupe=Groups();cells={};trees={}
 for r in read(H/'大考斯预选.csv'):
  k=r['编号'];f=base/'raw'/(k+'.gpx')
  a=dict(编号=k,类别='公园越野' if r['类型']=='18' else '公园步行',名称=r['名称'],原件=f.relative_to(H).as_posix(),来源=r['网址'],sha256='',目录公里=float(r['米'])/1000,分组='',参考资格='',说明='',段='',点数='',原始公里='',中位点距='',点距P95='',最大点距='')
  rows.append(a)
  if not f.exists():a.update(参考资格='原件缺失');continue
  a['sha256']=sha(f)
  try:a.update(rawgeo(f));p,km=points(f)
  except (ValueError,AssertionError) as e:a.update(参考资格='待核',说明=str(e));continue
  if abs(km/a['目录公里']-1)>.03:a.update(参考资格='待核',说明='里程差大于3%');continue
  x,y=p[0];cell=(int(np.floor((x-5)*7.88)),int(np.floor((y-43)*11.1195)))
  group.join(k,cells.setdefault(cell,k))
  tree=make_tree(p)
  for t,u in old+list(trees.items()):
   left,right,span=overlap(tree,u)
   if max(left,right)>=.70 or (max(left,right)>=.40 and span>=10):
    links.append(dict(本条=k,关联=t,关联覆盖=left,本条覆盖=right,连续公里=span))
    group.join(k,t)
    if min(left,right)>=.9:dupe.join(k,t)
  trees[k]=tree
 past={group.get(k) for k,t in old}
 eligible=[]
 for r in rows:
  if r['参考资格']:continue
  k=r['编号'];g=group.get(k);r['分组']=g
  if g in past:r['参考资格']='旧走廊'
  elif dupe.get(k)!=k:r.update(参考资格='近重复',说明=dupe.get(k))
  else:r['参考资格']='公园空间组';eligible.append(r)
 print(Counter(r['参考资格'] for r in rows),flush=True)
 if '--freeze' in sys.argv:
  table('grand几何.csv',rows)
  if links:table('grand关联.csv',links)
 return eligible
def layer(rows):
 d=Dem(0);groups=defaultdict(float);split=[]
 for r in rows:
  p,km=geom(r);h,miss=field(p,d);g=r['分组'];v=cross(p,h)
  groups[g]=max(groups[g],v)
  split.append(dict(**r,地区='FR',横坡=v,公里=km))
 top=set(sorted(groups,key=lambda g:(-groups[g],g))[:len(groups)//3])
 for r in split:r['层']='挑战' if r['分组'] in top else '常规'
 print(len(groups),len(top),Counter(r['层'] for r in split),d.gaps,flush=True)
 assert not d.gaps
 if '--freeze' in sys.argv:table('grand分层.csv',split)
 d.tile.cache_clear()
def predict(s):
 d=Dem(s);out=[];data={};name='grand'+('NASA' if s else 'JAXA')
 for r in read(H/'grand分层.csv'):
  k=r['编号'];p,km=geom(r);h,miss=field(p,d)
  z,risk,delta=core.estimate(p,h,km,w)
  inv=core.estimate(p[::-1],h[:,::-1],km,w)[0]
  old=core.base(p,h,km,w)[0]
  err=max(abs(z-inv[::-1]))
  assert err<1.e-5 and abs(np.diff(pair(z))[0]+z[-1]-z[0])<1.e-5
  data[k]=np.stack([h[0],single.smooth(h[0],'tri',7),core.m.profile(h,km)[1],old,z])
  out.append(dict(编号=k,点数=len(p),缺测=miss,横坡风险=risk[0],粗糙风险=risk[1],修正=delta,反向差=err,升=pair(z)[0],降=pair(z)[1]))
 print(name,len(out),d.gaps,flush=True);assert not d.gaps
 table(name+'.csv',out);dump(name+'瓦片.json',d.log)
 buf=io.BytesIO();np.savez_compressed(buf,**data);write(H/(name+'.npz'),buf.getvalue())
 d.tile.cache_clear()
def freeze():
 rows=partition();layer(rows)
 if '--freeze' not in sys.argv:return
 lock('grand分组冻结',[H/f for f in ['第四版冻结.json','grand几何.csv','grand分层.csv','grand.py','grand_score.py','grand_stats.py']])
 for s in [0,1]:predict(s)
 lock('grand预测冻结',[H/'grand分组冻结.json']+[H/('grand'+m+f) for m in ['JAXA','NASA'] for f in ['.csv','.npz','瓦片.json']])
if __name__=='__main__':freeze()
~~~~~

## 早期/定型验证-01/grand_batch.py

原文 SHA-256 dcb1d9b4f45536a754971fba37f2dde848c04691271f4cc32329382a2f3f3cf2

~~~~~python
"""Bounded wait for complete input, freeze predictions, then score."""
from common import *
import time,subprocess
base=H/'additional'/'admin-pnrgca.openig.org'
def launch(*args):
 subprocess.run([sys.executable,'-B',*args],cwd=H,check=True)
def run():
 deadline=time.monotonic()+5400
 ready=[base/'raw'/(r['编号']+'.gpx') for r in read(H/'大考斯预选.csv')]
 assert len(ready)==240
 def wait(files):
  while True:
   missing=[f for f in files if not f.exists() or time.time()-f.stat().st_mtime<2]
   if not missing:return
   print('incomplete',len(missing),missing[0].name,flush=True)
   if time.monotonic()>deadline:raise TimeoutError('incomplete original data, review')
   time.sleep(25)
 wait(ready)
 launch('grand.py','--freeze')
 required=[]
 for r in read(H/'grand分层.csv'):
  p,km=points(H/r['原件']);k=r['编号']
  required.extend([base/'sealed'/f'{k}_{i}.json' for i in range(0,len(p),190)])
 print('required',len(required),flush=True)
 with subprocess.Popen([sys.executable,'-B','stress4.py','grand'],cwd=H) as s:
  wait(required)
  launch('grand_score.py','grand','--save')
  launch('grand_stats.py','grand')
  if s.wait()!=0:raise ValueError('perturbation')
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/grand_score.py

原文 SHA-256 e0742a23fb15d5a077e8b22da8522852084f86b16a5237d79c3e0810994c16de

~~~~~python
"""Post-prediction survey evaluation. Does not refit or select any hyperparameters."""
from common import *
from functools import lru_cache
from PIL import Image
from scipy.signal import find_peaks
def verify(kind):
 for n in [kind+'预测冻结',kind+'分组冻结','第四版冻结']:
  for name,h in load(H/(n+'.json')).items():check(H/name,h)
def reference(r,log):
 f=H/r['原件'];check(f,r['sha256'])
 p,km=points(f);k=r['编号'];src=r['地区']
 def data(f):
  root=H if H in f.parents else W
  assert root in f.parents and f.resolve()==f
  key=('H/' if root==H else 'W/')+f.relative_to(root).as_posix()
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest()
  assert log.setdefault(key,h)==h
  return b
 if src=='FR':
  items=[]
  for i in range(0,len(p),190):
   a=p[i:i+190];g=H/'additional'/'admin-pnrgca.openig.org'/'sealed'/f'{k}_{i}.json'
   items.append(parse(a,data(g)) if g.exists() else np.full(len(a),np.nan))
  return np.concatenate(items)
 @lru_cache(40)
 def tile(i,j):
  if src=='JP':
   for base in (H/'sealed'/src,N/'日本国土地理院',W/'离线验证-08'/'gsi'):
    g=base/f'{i}_{j}.txt'
    if g.exists():return asc(data(g))
   return np.full((256,256),np.nan)
  g=H/'sealed'/src/f'{i}_{j}.tif'
  if not g.exists():return np.full((512,512),np.nan)
  with Image.open(io.BytesIO(data(g))) as im:v=np.array(im,dtype=float)
  assert v.shape==(512,512)
  v[(v<-500)|(v>6000)]=np.nan
  return v
 return raster(p,src,tile)
def peaks(y,z,km):
 # 5 m prominence and same-sign nearest available peak within 60 m.
 step=km*1000/(len(z)-1);matched=[];total=found=0
 for sign in (1,-1):
  a=find_peaks(sign*y,prominence=5)[0]*2;b=find_peaks(sign*z,prominence=5)[0]
  total+=len(b);found+=len(a)
  candidates=[]
  for i in a:
   for j in b[np.searchsorted(b,i-60/step):np.searchsorted(b,i+60/step,'right')]:candidates.append((abs(i-j)*step,i,j))
  left=set();right=set()
  for dist,i,j in sorted(candidates):
   if i in left or j in right:continue
   left.add(i);right.add(j);matched.append(dist)
 return dict(参考峰谷=total,预测峰谷=found,匹配数=len(matched),位置误差和=sum(matched))
def measure(kind):
 verify(kind)
 log={};rows=[];detail=[];out={};summary=[]
 predictions={s:np.load(H/(kind+s+'.npz')) for s in ('JAXA','NASA')}
 for r in read(H/(kind+'分层.csv')):
  k=r['编号'];z=reference(r,log);out[k]=z
  km=float(r['公里']);summary.append(dict(编号=k,地区=r['地区'],点数=len(z),缺值=int(np.isnan(z).sum())))
  for span in [80,40,120]:
   t=ref(z,span);b=blocks(t,50);ok=np.isfinite(b).all(1);full=ok.all()
   for src,pred in predictions.items():
    for m,y in zip(['原始','T7','1.3.0','rc3','rc4'],pred[k]):
     assert len(y)*2-1==len(z) and np.isfinite(y).all()
     a=blocks(y);diff=a-b;u,d=pair(y);v,w=pair(t)
     rows.append(dict(编号=k,分组=r['分组'],层=r['层'],地区=r['地区'],类别=r['类别'],公里=km,横坡=r['横坡'],源=src,算法=m,参考窗=span,总块=len(a),可用块=ok.sum(),
      分块=abs(diff[ok]).max(1).mean() if ok.mean()>=.9 else '',全程=max(abs(u-v),abs(d-w)) if full else '',升=u,降=d,参考升=v if full else '',参考降=w if full else '',净差=(u-d)-(v-w) if full else '',
      **(peaks(y,t,km) if full and span==80 else dict(参考峰谷='',预测峰谷='',匹配数='',位置误差和=''))))
     if span==80:
      for i,(ab,bb) in enumerate(zip(a,b)):
       detail.append(dict(编号=k,源=src,算法=m,块=i,起点公里=km*i*25/(len(y)-1),有效=int(ok[i]),预测升=ab[0],预测降=ab[1],参考升=bb[0] if ok[i] else '',参考降=bb[1] if ok[i] else ''))
 print(kind,'missing',sum(a['缺值'] for a in summary),'of',sum(a['点数'] for a in summary),flush=True)
 if '--save' not in sys.argv:return
 dump(kind+'测绘来源.json',log);table(kind+'测绘覆盖.csv',summary)
 table(kind+'全线.csv',rows);table(kind+'分块.csv',detail)
 g=H/'references';assert g.resolve()==g;g.mkdir(exist_ok=True)
 buf=io.BytesIO();np.savez_compressed(buf,**out);write(g/(kind+'.npz'),buf.getvalue())
if __name__=='__main__':measure(sys.argv[1])
~~~~~

## 早期/定型验证-01/grand_stats.py

原文 SHA-256 bf4e14cd3a31b53e57f38774dcfb50906f0905787705b000db6e510bc9454a8d

~~~~~python
from common import *
def metric(rows,k):
 d=defaultdict(list)
 for r in rows:
  if r[k]!='':d[r['分组']].append(float(r[k]))
 return {g:np.mean(d[g]) for g in sorted(d)}
def rank(v,q):return np.percentile(v,q) if len(v) else np.nan
def summary(rows):
 a=metric(rows,'分块');b=metric(rows,'全程')
 local=[float(r['分块']) for r in rows if r['分块']!='']
 allr=[r for r in rows if r['全程']!=''];err=[float(r['全程']) for r in allr]
 net=[abs(float(r['净差'])) for r in allr]
 v=dict(路线=len(rows),分块有效=len(local),全程有效=len(err),分块组=len(a),全程组=len(b),分块均值=np.mean(list(a.values())) if a else np.nan,全程均值=np.mean(list(b.values())) if b else np.nan)
 for k,t in [('分块',local),('全程',err),('净差绝对值',net)]:
  for q in [50,90,95,100]:v[k+'P'+str(q)]=rank(t,q)
 v['最差全程编号']=allr[np.argmax(err)]['编号'] if err else ''
 t,n,m,z=[sum(float(r[k] or 0) for r in allr) for k in ['参考峰谷','预测峰谷','匹配数','位置误差和']]
 v.update(峰谷召回=m/t if t else '',峰谷精度=m/n if n else '',峰谷平均距离=z/m if m else '')
 return v
def boot(a,b):
 assert a.keys()==b.keys()
 if not a:return np.nan,np.nan
 d=np.array([a[k]-b[k] for k in a])
 return np.percentile(np.random.default_rng(20261224).choice(d,(10000,len(d))).mean(1),[2.5,97.5])
def assess(kind):
 rows=read(H/(kind+'全线.csv'));out=[];tests=[]
 for span in ['80','40','120']:
  for layer in ['常规','挑战']:
   for s in ['JAXA','NASA']:
    data=[r for r in rows if r['源']==s and r['参考窗']==span and r['层']==layer]
    if not data:continue
    for label in ['全部']+sorted(set(r['类别'] for r in data)|set(r['地区'] for r in data)):
     if label!='全部' and span!='80':continue
     sel=[r for r in data if label in ('全部',r['类别'],r['地区'])]
     res={};by={}
     for m in ['rc4','rc3','1.3.0','T7','原始']:
      by[m]=[r for r in sel if r['算法']==m];res[m]=summary(by[m])
      out.append(dict(参考窗=span,层=layer,源=s,子集=label,算法=m,**res[m]))
     if span!='80' or label!='全部':continue
     for c,b in [('rc4','T7'),('rc4','1.3.0'),('rc4','rc3'),('1.3.0','T7')]:
      l,h=boot(*[metric(by[m],'分块') for m in [c,b]])
      x,y,z=[res[c][k]/res[b][k] for k in ['分块均值','全程均值','分块P90']]
      fail=[];normal=layer=='常规'
      if b=='T7':
       if not x<=(.95 if normal else 1.05):fail.append('分块')
       if normal and not h<0:fail.append('置信区间')
       if not z<=(1.05 if normal else 1.10):fail.append('分块P90')
      elif not x<=1.01:fail.append('相对旧版分块')
      if not y<=1.05:fail.append('全程')
      enough=min(res[c]['分块组'],res[c]['全程组'])>=10
      row=dict(层=layer,源=s,算法=c,对照=b,分块比=x,全程比=y,分块P90比=z,分块差下限=l,分块差上限=h,数值超限=','.join(fail),结论='仅诊断' if s=='NASA' or not enough else '未通过' if fail else '通过')
      tests.append(row)
      print(s,layer,c,b,*[round(v,4) for v in (x,y,z,l,h)],row['结论'],fail)
 table(kind+'统计.csv',out);table(kind+'门槛.csv',tests)
if __name__=='__main__':assess(sys.argv[1])
~~~~~

## 早期/定型验证-01/held_regression.py

原文 SHA-256 155954586a319c3208c6d829f35af2bf179b3ea03f6fc9ed8622eceb8acf65c4

~~~~~python
"""Replay the earlier campaigns for diagnostic comparison only."""
from grand import *
from statistics_eval import metric
def run(kind):
 for f,h in load(H/'第四版冻结.json').items():check(H/f,h)
 entries=read(H/(kind+'分层.csv'));results=[]
 old=read(H/(kind+'全线.csv'))
 z=np.load(H/'references'/(kind+'.npz'))
 for s,tag in enumerate(['JAXA','NASA']):
  d=Dem(s)
  for r in entries:
   k=r['编号'];p,km=geom(r);h,miss=field(p,d);t=ref(z[k])
   raw=core.base(p,h,km,w)[0];y=core.estimate(p,h,km,w)[0]
   pri=next(v for v in old if v['编号']==k and v['源']==tag and v['参考窗']=='80' and v['算法']=='rc3')
   np.testing.assert_allclose(pair(raw),[float(pri['升']),float(pri['降'])],atol=1.e-6,rtol=0)
   for name,a in [('rc4',y),('rc3',raw),('1.3.0',core.m.profile(h,km)[1]),('T7',single.smooth(h[0],'tri',7))]:
    e=blocks(a)-blocks(t,50)
    results.append(dict(编号=k,地区=r['地区'],层=r['层'],分组=r['分组'],源=tag,算法=name,升=pair(a)[0],降=pair(a)[1],测绘升=pair(t)[0],测绘降=pair(t)[1],分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0))),缺测=miss))
  assert not d.gaps
  d.tile.cache_clear()
  print(kind,tag,len(entries),flush=True)
 rows=[]
 for s in ['JAXA','NASA']:
  for group in ['常规','挑战']:
   for name in ['rc4','rc3','1.3.0','T7']:
    v=[r for r in results if r['源']==s and r['层']==group and r['算法']==name]
    rows.append(dict(层=group,源=s,版本=name,路线=len(v),组=len(metric(v,'全程')),分块=np.mean(list(metric(v,'分块').values())),全程=np.mean(list(metric(v,'全程').values()))))
 table(kind+'已见回归逐线.csv',results);table(kind+'已见回归.csv',rows)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/定型验证-01/ign_blind.py

原文 SHA-256 51fe48aa14eb52919b4dd75f0acabc2cf94e858092862f23fc98cb2942dd9abd

~~~~~python
from common import *
from isolate import local,bad,cf,requests,time
from collect import select
url='https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json'
F=H/'sealed'/'FR'
def job(arg):
 k,start,p=arg
 f=F/(str(k)+'_'+str(start)+'.json')
 if f.exists():return 1
 if not hasattr(local,'s'):local.s=requests.Session()
 fmt=lambda x:'|'.join('%.7f'%a for a in x)
 params=dict(lon=fmt(p[:,0]),lat=fmt(p[:,1]),resource='ign_rge_alti_wld',measures='true',zonly='false')
 for i in range(3):
  if bad['fr'].is_set():return 0
  try:
   time.sleep(1.3+i*6)
   r=local.s.get(url,params=params,timeout=(10,45))
   if r.status_code in (401,403,429):bad['fr'].set();print('stop',r.status_code,flush=True);return 0
   r.raise_for_status()
   assert b'"elevations"' in r.content[:110] and len(r.content)<500000
   write(f,r.content);return 1
  except Exception as e:
   if i==2:print(k,start,type(e).__name__,flush=True)
 return 0
def work():
 assert F.resolve()==F;F.mkdir(parents=True,exist_ok=True)
 rows=select();done=set();start=time.time()
 with cf.ThreadPoolExecutor(3) as ex:
  while len(done)<len(rows) and time.time()-start<14400:
   for r in rows:
    k=r['id'];f=H/'park'/(str(k)+'.gpx')
    if k in done or not f.exists() or time.time()-f.stat().st_mtime<1:continue
    try:p,km=points(f)
    except Exception:done.add(k);continue
    if abs(km*1000/r['length_2d']-1)>.03:done.add(k);continue
    jobs=[(k,i,p[i:i+190]) for i in range(0,len(p),190)]
    count=sum(ex.map(job,jobs))
    print(k,count,len(jobs),flush=True);done.add(k)
    if bad['fr'].is_set():return
   if len(done)<len(rows):
    if max([f.stat().st_mtime for f in (H/'park').glob('*.gpx')],default=start)<time.time()-300:break
    time.sleep(5)
if __name__=='__main__':work()
~~~~~

## 早期/定型验证-01/index_update.py

原文 SHA-256 2be4bbc7ebac6725dc2b41a2ac7a0bf9c63e367ddc8249471a4f84cb6464b7e3

~~~~~python
from common import *
updates=[
('研究进度.md','c84ab6799bb75f5e3f513636e37143ddfd47def2e501042c184cf29984d11db4','[单源定型首轮封闭报告](定型验证-01/首轮封闭报告.md) · [153 条独立公园地形检验](定型验证-01/park统计.csv) · [日美 18 条赛道诊断](定型验证-01/race统计.csv)。1.4.0-rc.3 常规组的分块改善 4.28%，未达到 5%。保留原对照，下一轮换区域验证。公园与同届版本待核的赛道均不计入主批次。'),
('官方数据异常台账.md','da44e0db5a99d907a13cf47a69c71abdc4d5b05c472d6e8d97ddd8b709f776a4','[日美原件、官方值和三尺度地形复核](定型验证-01/赛事差异复核.csv) · [网页来源及摘要](定型验证-01/赛事页面.csv)。[上越妙高 2026 年 50 km](https://okushinano100.com/jyoetsu/raceinfo/) 同页写有 2,450 米与 2,650 米，两处相差 200 米。原件约 49.3 km，GSI 80 米尺度约 2,386 米，JAXA 1.4.0-rc.3 约 2,214 米。保留冲突，未判定真值。ROUND GIRLS 100 为单圈原件；甲州阿尔卑斯长线约 97.9 km，与网页约 108 km 不符，暂不配对。')]
def patch():
 assert H==W/'定型验证-01'
 assert (H/'首轮封闭报告.md').is_file() and (H/'赛事差异复核.csv').is_file()
 for n,h,s in updates:
  f=W/n;tmp=H/(n+'.update')
  assert tmp.resolve()==tmp and f.resolve()==f
  old=f.read_bytes()
  if s.encode() in old:continue
  check(f,h)
  head,tail=old.split(b'\n',1)
  nl=b'\r\n' if head.endswith(b'\r') else b'\n'
  data=head+b'\n'+nl+s.encode()+nl+tail
  with tmp.open('xb') as o:o.write(data)
  check(f,h)
  os.replace(tmp,f)
  assert f.read_bytes()==data
  print(n,sha(f))
if __name__=='__main__':patch()
~~~~~

## 早期/定型验证-01/inspect_public.py

原文 SHA-256 4f81547aa34cbb7ab805023236d8e1355237c9470b2f4b293d1af5b5562c538e

~~~~~python
import os,re,json,requests,sys,urllib.robotparser as rp,concurrent.futures as cf,hashlib,time
from urllib.parse import urljoin,urlsplit
from lxml import html
from pathlib import Path
H=Path(__file__).resolve().parent
P=H/'survey'
def safe(u):
 a=urlsplit(u)
 return a.scheme=='https' and a.hostname and not a.username and not a.port
def get(u):
 assert safe(u)
 s=requests.Session()
 host=urlsplit(u).hostname
 dest=P/host
 try:
  dest.mkdir(parents=True,exist_ok=True)
  assert dest.resolve()==dest and dest.parent==P
  robots=s.get(urljoin(u,'/robots.txt'),timeout=(6,10))
  if robots.status_code in (401,403,429):raise ValueError(robots.status_code)
  bot=rp.RobotFileParser()
  bot.parse(robots.text.splitlines() if robots.ok and '<html' not in robots.text.lower() else [])
  def getpage(link):
   if not safe(link) or not bot.can_fetch('*',link):raise ValueError('robots')
   path=dest/(hashlib.sha256(link.encode()).hexdigest()[:16]+'.page')
   if path.exists():return path.read_bytes()
   time.sleep(max(.7,bot.crawl_delay('*') or 0))
   r=s.get(link,timeout=(8,17));r.raise_for_status()
   if len(r.content)>5000000:raise ValueError('large')
   path.write_bytes(r.content);path.with_suffix('.url').write_text(link+'\n'+r.url)
   return r.content
  def links(b,base):
   doc=html.fromstring(b)
   return list(dict.fromkeys(urljoin(base,v.split('#')[0]) for v in doc.xpath('//a/@href') if v and not v.startswith('#')))
  home=getpage(u)
  opts=links(home,u)
  allowed=[q for q in opts if urlsplit(q).hostname==host and re.search('course|route|race|events|trail|run|map|marathon|gpx|download|ultra|challenge|series',urlsplit(q).path,re.I) and not re.search(r'\.(gpx|zip|pdf|jpg|png)$',q,re.I)]
  for q in list(dict.fromkeys(allowed))[:13]:
   try:opts+=links(getpage(q),q)
   except requests.HTTPError as e:
    if e.response.status_code in (401,403,429):break
   except Exception:pass
  found=list(dict.fromkeys(q for q in opts if re.search(r'\.gpx|gpxdownload|\.kml|\.kmz|\.zip|tracedetrail|ridewithgps|plotaroute|gaia[g]?ps|strava.com/routes|alltrails|\.fit\b',q,re.I)))
  (dest/'links.json').write_text(json.dumps(found,ensure_ascii=False),encoding='utf8')
  print(host,len(allowed),len(found),sum('.gpx' in q.lower() for q in found),str(found[:1])[:115],flush=True)
 except Exception as e:print(host,'failed',str(e)[:85],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(get,sys.stdin.read().split()))
~~~~~

## 早期/定型验证-01/isolate.py

原文 SHA-256 72678620c7cbe81a665b64f5bc252d03589d18a0b710dd21fa25d80c46200684

~~~~~python
"""Blind storage. Does not decode or score elevations."""
from common import *
import concurrent.futures as cf
import threading,time,requests
local=threading.local()
bad=defaultdict(threading.Event)
def plans():
 task={}
 for f in sorted((H/'originals').glob('*.gpx')):
  try:p,l=points(f)
  except (ValueError,AssertionError):continue
  if l<4:continue
  if (p[:,0]<-75).all():src='US';size=512
  elif (p[:,0]>120).all():src='JP';size=256
  else:continue
  indices=gsi(p) if src=='JP' else coords(*(p*10800-.5).T)
  for x,y,weight in indices:
   for i,j in set(zip(x//size,y//size)):
    if src=='JP' and any((q/f'{i}_{j}.txt').exists() for q in [N/'日本国土地理院',W/'离线验证-08'/'gsi']):continue
    task[src,int(i),int(j)]=True
 return sorted(task)
def address(src,i,j):
 if src=='JP':
  return f'https://cyberjapandata.gsi.go.jp/xyz/dem/14/{i}/{j}.txt',None
 box=np.array([i,j,i+1,j+1])*512/10800
 return 'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage',dict(bboxSR=4326,imageSR=4326,bbox=','.join('%.11f'%v for v in box),size='512,512',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',compression='LZ77',f='image')
def get(q):
 src,i,j=q;f=H/'sealed'/src/(f'{i}_{j}'+('.txt' if src=='JP' else '.tif'))
 if f.exists():return True
 u,p=address(*q)
 if not hasattr(local,'http'):local.http=requests.Session()
 for n in range(3):
  if bad[src].is_set():return False
  try:
   time.sleep(1.8+5*n)
   r=local.http.get(u,params=p,timeout=(10,50))
   if r.status_code in (401,403,429):bad[src].set();return False
   if r.status_code==404:return False
   r.raise_for_status()
   b=r.content
   if src=='JP':assert len(b.splitlines())==256
   else:assert b[:2] in (b'II',b'MM') and len(b)<3000000
   write(f,b);write(f.with_suffix('.url'),r.url.encode());return True
  except Exception as e:
   if n==2:print(src,i,j,type(e).__name__,flush=True)
 return False
if __name__=='__main__':
 for name in ['JP','US']:
  f=H/'sealed'/name;assert f.resolve()==f;f.mkdir(exist_ok=True,parents=True)
 tasks=plans()
 print('planned',Counter(q[0] for q in tasks),flush=True)
 if '--web' in sys.argv:
  groups=[(src,[q for q in tasks if q[0]==src]) for src in ('JP','US')]
  def run(t):
   src,l=t
   with cf.ThreadPoolExecutor(3) as ex:
    print(src,sum(ex.map(get,l)),len(l),flush=True)
  with cf.ThreadPoolExecutor(2) as ex:list(ex.map(run,groups))
~~~~~

## 早期/定型验证-01/isolation.py

原文 SHA-256 480caaf6911a10b8328bd6da5afce6027fd00102bcb852d16bedeebb883e14e5

~~~~~python
"""Use a fresh process with only the single-source bundle and its own data."""
from common import *
from tempfile import TemporaryDirectory
import subprocess,shutil
def run():
 events=[]
 for version,name in [('rc4','1.4.0-rc.4'),('JAXA','1.4.0-rc.3')]:
  for kind in ['park','race']:
   t=read(H/(kind+'分层.csv'))[0];f=H/t['原件'];check(f,t['sha256'])
   with TemporaryDirectory(dir=H) as tmp:
    root=Path(tmp);assert root.resolve()==root and root.parent==H
    pkg=root/'bundle';shutil.copytree(H/version,pkg,ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copyfile(f,root/'case.gpx')
    folder=pkg/'tiles';folder.mkdir()
    env={k:v for k,v in os.environ.items() if k not in ('TRACKS_DIR','PYTHONPATH')}
    args=[sys.executable,'-B','bundle/route.py','case.gpx','--profile','out.csv']
    def invoke():return subprocess.run(args,cwd=root,capture_output=True,env=env,timeout=45,encoding='utf8')
    fail=invoke();assert fail.returncode!=0 and not (root/'out.csv').exists() and '主采样缺失' in fail.stderr
    p,km=points(f);keys=set()
    for a,b in [(0,0),(-.003,-.003),(.003,-.003),(-.003,.003),(.003,.003)]:
     keys.update(f'{x},{y}' for x,y in np.unique(np.floor(p+[a,b]).astype(int),axis=0))
    log=load(H/(kind+'JAXA瓦片.json'))
    for k in keys:
     j=load(pkg/'aw3d30.json')[k]
     path=Path(j['file']);src=H/'tiles'/'aw3d30-v3.2'/path.name if '定型验证-01' in path.parts else W.parent/path
     check(src,j['sha256']);shutil.copyfile(src,folder/path.name)
    ok=invoke();assert not ok.returncode,ok.stderr
    v=json.loads(ok.stdout);assert v['source']=='JAXA' and v['version']==name
    if version=='JAXA':
     q=np.load(H/(kind+'JAXA.npz'))[t['编号']][3]
     np.testing.assert_allclose([float(r['profile_m']) for r in read(root/'out.csv')],q,rtol=0,atol=1.e-6)
    events.append(dict(版本=name,编号=t['编号'],升=v['up_m'],降=v['down_m'],瓦片=' '.join(sorted(keys)),缺测拒绝=True,成功=True))
 print(events);table('隔离复核.csv',events)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/known4.py

原文 SHA-256 f1f8c2bf4ad33f4b2af89b9d33a9f65f9da1e1493c85b4c6ba699fc85ab0e83c

~~~~~python
from grand import *
def previous():
 ca=W/'增补测绘-01';rows=[r for r in read(N/'横坡后增六站逐线.csv') if r['源']=='JAXA']
 c=read(ca/'准入.csv')[0];key=c['编号']
 z=np.load(ca/'参考采样.npz')['qc1__'+key];assert np.isfinite(z).all() and len(z)==573;up,down=pair(ref(z));np.testing.assert_allclose([up,down],[366.17,366.20],atol=.01,rtol=0)
 rows.append(dict(编号=key,家族=c['家族'],地形升=up,地形降=down))
 files={r['编号']:r['sha256'] for r in read(N/'九条补充复核.csv')}
 for tag in ['阿科莱','马蒂格']:
  files.update({r['id']:r['sha256'] for r in load(N/(tag+'原件.json'))})
 files[key]=c['sha256']
 out=[]
 for s in [0,1]:
  d=Dem(s)
  for r in rows:
   k=r['编号'];f=W.parent/'官方原版'/(k+'.gpx');check(f,files[k]);p,km=points(f)
   h,miss=field(p[::2],d);arr=core.estimate(p[::2],h,km,w)[0]
   t=np.array([float(r['地形升']),float(r['地形降'])])
   for name,y in [('rc4',arr),('1.3.0',core.m.profile(h,km)[1]),('T7',single.smooth(h[0],'tri',7))]:
    u,v=pair(y)
    out.append(dict(编号=k,家族=r['家族'],源='NASA' if s else 'JAXA',算法=name,测绘升=t[0],测绘降=t[1],升=u,降=v,全程误差=max(abs(pair(y)-t)),缺测=miss,sha256=files[k]))
  print(s,len(out),d.gaps);d.tile.cache_clear()
 table('法日加十三线复核.csv',out)
if __name__=='__main__':previous()
~~~~~

## 早期/定型验证-01/learn_inputs.py

原文 SHA-256 749998d4e38913d02843f5dd36766557b0f8d0d91d6d255112278341118ac182

~~~~~python
from forecast import *
import development as dev
def generate():
 area={r['id']:r['area'] for r in read(dev.E/'measures6.csv') if r['area']!='new'}
 ids={r['id']:r['key'] for r in read(D/'replay.csv')}
 park=read(H/'park分层.csv')
 data=np.load(H/'references'/'park.npz')
 dem=Dem(0);cfg=load(H/'trial'/'lock.json')['weights']
 folder=H/'learn';assert folder.resolve()==folder;folder.mkdir(exist_ok=True)
 rows=[]
 for i,r in enumerate(selected()+park):
  k=r['编号'];g=folder/(k+'.npz');old='家族' in r
  if old and '激光验证' in r['证据相对高程研究']:continue
  if not g.exists():
   if old:
    f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
    p,km=points(f);t=dev.geo(r,ids.get(k),p,area.get(k));p=p[::2]
    truth=np.load(H/'dev'/(k+'.npy'))
    np.testing.assert_allclose(blocks(ref(t),50),truth,rtol=0,atol=1e-6)
    with np.load(H/'fields'/(k+'.npz')) as s:
     v=s['v'];h=np.vstack([v[0],v[7:]])
     a,b,c,d=v[1:5]
     delta,edge,risk=core.correction(p,h,a,b,c,d,cfg)
     from candidate import factors,solve
     y=solve(h[0],a,b,c,d,factors(h[0],a,b,c,d,v[6],cfg),delta)
   else:
    p,km=geom(r);t=data[k];h,miss=field(p,dem)
    y=core.estimate(p,h,km,cfg)[0];h=h[:9]
   assert len(t)==2*len(p)-1 and np.isfinite(t).all()
   with g.open('xb') as s:np.savez_compressed(s,p=p,h=h,z=ref(t),y=y)
  rows.append(dict(编号=k,分组=r['家族'] if old else 'FRP'+r['分组'],类别='旧' if old else '埃克兰',sha256=sha(g)))
  if i%70==0:print(i,flush=True)
 print('complete',len(rows),flush=True);table('学习输入.csv',rows)
if __name__=='__main__':generate()
~~~~~

## 早期/定型验证-01/make_delivery.py

原文 SHA-256 43f9fdd0217e0624723d8cd2313015abcd1b7fe17384739f3a617a4afd21919e

~~~~~python
"""Generate the scoped, offline research implementation with unchanged numerical path."""
from common import *
OUT='JAXA地形算法-1.4.0'
def package(include_us=True):
 old=H/'rc4'
 for path,digest in load(H/'第四版冻结.json').items():check(H/path,digest)
 decision=load(H/'第四版判定.json')
 assert decision['本批是否达标'] and len(decision['检验'])==16 and all(decision['检验'].values())
 for g in ('grand分组冻结','grand预测冻结'):
  for path,digest in load(H/(g+'.json')).items():check(H/path,digest)
 dest=H/(OUT if include_us else 'delivery_check')
 assert dest.resolve()==dest and dest.parent==H
 dest.mkdir(exist_ok=True)
 lock=load(old/'lock.json');src=lock['version'];assert src=='1.4.0-rc.4'
 paths=load(old/'aw3d30.json')
 if include_us:
  extra=load(H/'usJAXA瓦片.json')
  assert len(extra)==3
  for key,(origin,name,digest,nd) in extra.items():
   assert key not in paths and origin=='H' and name.startswith('external/tiles/aw3d30-v3.2/')
   check(H/name,digest)
   paths[key]=dict(file='高程研究/定型验证-01/'+name,sha256=digest,nodata=nd)
 lock['version']='1.4.0'
 for name,digest in lock['hashes'].items():
  f=old/name;check(f,digest);content=f.read_bytes()
  if name=='profile_rc.py':
   assert content.count(src.encode())==1
   content=content.replace(src.encode(),b'1.4.0')
  elif name=='aw3d30.json':content=json.dumps(paths,indent=1,ensure_ascii=False,sort_keys=True).encode()
  elif name=='route.py':
   weights=repr(lock['weights'])
   content=content.replace(b"    for k,h in lock['hashes'].items():",f"""    if lock.get('weights')!={weights}:
        raise ValueError('参数不匹配')
    for k,h in lock['hashes'].items():""".encode())
   content=content.replace(b"    if folder:single.use_tiles(folder)",b"""    if Path(single.__file__).parent!=BASE or Path(core.__file__).parent!=BASE:raise ValueError('incorrect module directory')
    if folder:single.use_tiles(folder)""")
  write(dest/name,content)
  lock['hashes'][name]=sha(dest/name)
 write(dest/'lock.json',json.dumps(lock,indent=1).encode())
 print('bundle',dest.name,sha(dest/'lock.json'),len(paths),flush=True)
if __name__=='__main__':package('--test' not in sys.argv)
~~~~~

## 早期/定型验证-01/newcatalog.py

原文 SHA-256 def449d68fb7df48a1f2ac6c83268a1964944b5b2be1304fd139d03533c23ee0

~~~~~python
from inspect_public import *
fields='id,name,practice,departure_geom,length_2d,gpx,updated_at'
urls=['adminrando.vanoise.com','admin-pnrgca.openig.org','admin.cheminsdesparcs.fr','admin-rando.loire-atlantique.fr']
def getlist(host):
 base='https://'+host
 d=H/'additional'/host
 assert d.resolve()==d and d.parent==H/'additional'
 d.mkdir(exist_ok=True,parents=True)
 try:
  s=requests.Session()
  b=s.get(base+'/robots.txt',timeout=14)
  if b.status_code in (401,403,429):return
  bot=rp.RobotFileParser();bot.parse(b.text.splitlines() if b.ok and '<html' not in b.text.lower() else [])
  for name,url in [('types','/api/v2/trek_practice/?format=json'),('index','/api/v2/trek/?format=json&page_size=2000&fields='+fields)]:
   if not bot.can_fetch('*',base+url):break
   file=d/(name+'.json')
   if file.exists():data=json.loads(file.read_bytes())
   else:
    time.sleep(max(1.2,bot.crawl_delay('*') or 0))
    q=s.get(base+url,timeout=(10,50));q.raise_for_status()
    data=q.json()
    assert isinstance(data['results'],list)
    with file.open('xb') as f:f.write(q.content)
    file.with_suffix('.url').write_text(q.url)
   print(host,name,data['count'],len(data['results']),str([(r['id'],r.get('name',{}).get('fr')) for r in data['results']][:15]) if name=='types' else '',flush=True)
 except Exception as e:print(host,type(e).__name__,str(e)[:75])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(getlist,urls))
~~~~~

## 早期/定型验证-01/next_sources.py

原文 SHA-256 9c5b3eb7b295e1eab1670355a004a30f40eaab99e8a4fff852894c84f7dbe869

~~~~~python
from inspect_public import *
urls=['https://rando.vanoise.com/','https://rando.mercantour-parcnational.fr/','https://rando.cevennes-parcnational.fr/','https://rando.parc-du-vercors.fr/','https://www.cheminsdesparcs.fr/','https://rando.parc-grands-causses.fr/','https://www.rando-hauteloire.fr/','https://www.rando-pyrenees-parcnational.fr/','https://rando.doubs.fr/','https://rando.loire-atlantique.fr/','https://www.rando-millevaches.fr/','https://www.destination-parc-monts-ardeche.fr/','https://rando.aisne.com/','https://www.rando-haut-jura.fr/','https://www.geotrek.fr/']
def test(u):
 try:
  s=requests.Session()
  b=s.get(urljoin(u,'/robots.txt'),timeout=9)
  if b.status_code in (401,403,429):return
  bot=rp.RobotFileParser();bot.parse(b.text.splitlines() if b.ok and '<html' not in b.text.lower() else [])
  if not bot.can_fetch('*',u):return
  time.sleep(1)
  r=s.get(u,timeout=15)
  hosts=sorted(set(re.findall(r'https?://[a-zA-Z0-9\-\.]+',r.text)))
  print(u,r.status_code,[v for v in hosts if any(a in v for a in ['admin','geotrek','api.','rando','back'])][:10],flush=True)
 except Exception as e:print(u,type(e).__name__,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(test,urls))
~~~~~

## 早期/定型验证-01/park_tasks.py

原文 SHA-256 8b45843b1108d536ab2e21d872cbc7aa60afa7990377d25a17ebe13587b537ce

~~~~~python
from collect import *
import threading
stop=threading.Event();lock=threading.Lock();thread=threading.local()
def job(r):
 P=H/'park';k=str(r['id']);u=r['gpx'];f=P/(k+'.gpx')
 assert f.resolve()==f and u.startswith('https://geotrek-admin.ecrins-parcnational.fr/api/') and '/'+k+'/' in u
 if f.exists():
  assert b'</gpx>' in f.read_bytes()[-1000:]
  return 1
 if not hasattr(thread,'s'):thread.s=requests.Session()
 for t in range(2):
  if stop.is_set():return 0
  try:
   with lock:time.sleep(1.15)
   v=thread.s.get(u,timeout=(10,65))
   if v.status_code in (401,403,429):stop.set();print(v.status_code);return 0
   v.raise_for_status()
   assert b'<gpx' in v.content[:2500] and b'</gpx>' in v.content[-1000:] and len(v.content)<12000000
   save(f,v.content);return 1
  except Exception as e:print(k,type(e).__name__,flush=True);time.sleep(3)
 return 0
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:
  for i,v in enumerate(ex.map(job,select())):
   if i%20==0:print(i,flush=True)
 print('done',len(list((H/'park').glob('*.gpx'))))
~~~~~

## 早期/定型验证-01/partition.py

原文 SHA-256 d7abc3df39a216d68ba702164346f293847eb1c017b53df929da5070cf50140b

~~~~~python
"""Feature-free geometry screen. No measured elevations used."""
from common import *
from collect import select
from scipy.spatial import cKDTree
from lxml import etree as et
def make_tree(p):
 x,y=np.deg2rad(p[::5].T)
 return cKDTree(6371000*np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1))
def overlap(t,u):
 if (t.maxes+51<u.mins).any() or (u.maxes+51<t.mins).any():return 0.,0.,0.
 a=t.query(u.data,distance_upper_bound=51)[0]<=50
 if not a.any():return 0.,0.,0.
 b=u.query(t.data,distance_upper_bound=51)[0]<=50
 run=lambda s:np.diff(np.where(np.r_[True,~s,True])[0]).max()-1
 return a.mean(),b.mean(),min(run(a),run(b))*.05
def rawgeo(f):
 doc=et.parse(str(f),et.XMLParser(no_network=True,resolve_entities=False))
 segments=doc.findall('.//{*}trkseg')+doc.findall('.//{*}rte')
 pts=[np.array([(float(x.get('lon')),float(x.get('lat'))) for x in s.findall('{*}trkpt')+s.findall('{*}rtept')]) for s in segments]
 d=np.concatenate([np.diff(single.dist(p)) for p in pts if len(p)>1])
 return dict(段=len(pts),点数=sum(map(len,pts)),原始公里=d.sum()/1000,中位点距=np.median(d),点距P95=np.percentile(d,95),最大点距=d.max())
class Groups:
 def __init__(self):self.parent={}
 def get(self,k):
  p=self.parent.setdefault(k,k)
  if p!=k:self.parent[k]=self.get(p)
  return self.parent[k]
 def join(self,a,b):
  x,y=sorted((self.get(a),self.get(b)))
  self.parent[y]=x
def run():
 group=Groups();dupe=Groups();old=[];links=[];rows=[];trees={};families={}
 base=W.parent/'官方原版'
 for f in sorted(base.glob('*.gpx')):
  try:p,km=points(f)
  except Exception:continue
  old.append((f.name,make_tree(p)))
 print('historical',len(old),flush=True)
 jobs=[]
 for r in select():
  k=str(r['id']);path=H/'park'/(k+'.gpx')
  if path.exists():jobs.append((k,'公园越野' if r['practice']==8 else '公园步行',path,r['length_2d']/1000,r['gpx'],r['name']['fr']))
 for f in sorted((H/'originals').glob('*.json')):
  r=load(f);path=f.with_suffix('.gpx');check(path,r['sha'])
  for page,h in r['pages']:check(H/page,h)
  jobs.append((r['key'],'赛事原件',path,0,r['url'],r['key'][:-13]))
 for k,kind,f,published,url,name in jobs:
  row=dict(编号=k,类别=kind,名称=name,原件=f.relative_to(H).as_posix(),来源=url,sha256=sha(f),目录公里=published if published else '',**rawgeo(f),分组='',参考资格='',说明='')
  rows.append(row)
  try:p,km=points(f)
  except Exception as e:row.update(参考资格='待核',说明=str(e));continue
  if published and abs(km/published-1)>.03:row.update(参考资格='待核',说明='目录与几何里程差超过3%');continue
  if kind=='赛事原件':
   # Eligibility reflects geometry only. Official event versions audited separately.
   key='赛事-'+name
  else:
   x,y=p[0]
   key='空间-%d-%d'%(np.floor((x-5)*7.88),np.floor((y-43)*11.1195))
  if key in families:group.join(k,families[key])
  else:families[key]=k
  t=make_tree(p)
  for z,u in [*old,*trees.items()]:
   a,b,span=overlap(t,u)
   if max(a,b)>=.7 or (max(a,b)>=.4 and span>=10):
    group.join(k,z)
    if min(a,b)>=.9:dupe.join(k,z)
    links.append(dict(本条=k,关联=z,关联落入本条=a,本条落入关联=b,最长共同公里=span,近重复=int(min(a,b)>=.9)))
  trees[k]=t
 past={group.get(k) for k,t in old}
 for row in rows:
  if row['参考资格']:continue
  k=row['编号'];g=group.get(k);row['分组']=g
  if g in past:row.update(参考资格='既有走廊',说明='与既有几何重合，仅作回归')
  elif dupe.get(k)!=k:row.update(参考资格='近重复',说明=dupe.get(k))
  elif row['类别']=='赛事原件':row.update(参考资格='赛事几何',说明='另核版本、同届里程和官方升降，不计入主表')
  else:row.update(参考资格='公园空间组',说明='单独报告')
 print(Counter((r['类别'],r['参考资格']) for r in rows))
 print(Counter(k for k in [len(set(r['分组'] for r in rows if r['参考资格']==tag)) for tag in ['赛事几何','公园空间组']]))
 return rows,links,old
if __name__=='__main__':
 rows,links,old=run()
 if '--freeze' in sys.argv:
  table('几何清单.csv',rows);table('重合记录.csv',links)
  dump('旧几何.json',{k:sha(W.parent/'官方原版'/k) for k,t in old})
~~~~~

## 早期/定型验证-01/races.py

原文 SHA-256 443002c9bddf2855b6b4fc7a681465ad422d12863e176f210d810e6ee06a03f0

~~~~~python
from inspect_public import *
from urllib.parse import unquote
import csv
G=H/'originals'
def crawl(f):
 host=f.parent.name
 s=requests.Session()
 links=[u for u in json.loads(f.read_bytes()) if '.gpx' in u.lower() and '2027' not in unquote(u).lower() and safe(u)]
 if not links:return
 if host=='trainic-world.org':links=links[3:5]
 if host=='mtfuji100.com':return
 bots={}
 for u in links:
  try:
   h=urlsplit(u).hostname
   if h not in bots:
    robot=s.get(urljoin(u,'/robots.txt'),timeout=10)
    if robot.status_code in (401,403,429):return
    bot=rp.RobotFileParser();bot.parse(robot.text.splitlines() if robot.ok and '<html' not in robot.text.lower() else [])
    bots[h]=bot
   if not bots[h].can_fetch('*',u):continue
   time.sleep(max(.9,bots[h].crawl_delay('*') or 0))
   key=host+'-'+hashlib.sha256(u.encode()).hexdigest()[:12]
   path=G/(key+'.gpx')
   if path.exists():continue
   if host=='www.hasetsune.jp':b=(H/'hasetsune34.gpx').read_bytes()
   else:
    r=s.get(u,timeout=(10,32))
    if r.status_code in (401,403,429):return
    r.raise_for_status();b=r.content
   if b'<gpx' not in b[:1500] or len(b)>20000000:continue
   sources=[]
   for page in f.parent.glob('*.page'):
    data=page.read_bytes()
    if u in [urljoin(page.with_suffix('.url').read_text().splitlines()[0],v.split('#')[0]) for v in html.fromstring(data).xpath('//a/@href')]:
     sources.append([page.relative_to(H).as_posix(),hashlib.sha256(data).hexdigest()])
   if not sources:continue
   with path.open('xb') as t:t.write(b)
   path.with_suffix('.json').write_text(json.dumps(dict(key=key,url=u,pages=sources,sha=hashlib.sha256(b).hexdigest()),ensure_ascii=False),encoding='utf8')
   print(key,len(b),flush=True)
  except Exception as e:print(host,str(e)[:85],flush=True)
if __name__=='__main__':
 assert G.resolve()==G
 G.mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(crawl,sorted(P.glob('*/links.json'))))
~~~~~

## 早期/定型验证-01/rc4/profile_rc.py

原文 SHA-256 52f6e68f73d08537783144c9861852e2e8435a237ceef080ee87898a06fd3ae3

~~~~~python
"""Shared numerical core. Inputs are the geometry and one height field."""
import numpy as np
import model4 as m
from scipy.optimize import brentq
VERSION='1.4.0-rc.4'
def correction(p,h,a,b,c,d,weights,frozen=None):
    # Uphill/downhill receive identical increments so the endpoint delta cannot change.
    v=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
    u=v/np.maximum(np.linalg.norm(v,axis=1),1.e-9)[:,None]
    e,w,n,s=h[5:9]
    cross=abs((e-w)*u[:,1]-(n-s)*u[:,0])/90
    raw=h[0]
    signals=np.array([np.mean(cross/(1+np.square(np.gradient(raw)/1.5))),np.mean(abs(raw-m.blur(raw,1.25)))/20])
    coef=np.asarray(weights)
    risk=np.clip((signals-coef[2:4])/(coef[4:6]-coef[2:4]),0,1)
    risk=np.minimum(1.,1.05*risk) if frozen is None else frozen
    va,vb,vc,v0=[m.tv(y)/2 for y in (a,b,c,d)]
    extra=vb-v0
    step=np.clip(coef[0]*extra+coef[1]*(va-vc),.5*(vc-vb),.5*(va-vb))
    adjustment=max(min(step,0)+max(step,0)*(1-max(risk))-np.prod(risk)*max(extra,0),min(-extra,step,0))
    adjustment=np.clip(adjustment,min(vc-vb,-extra,0),max(0,va-vb))
    adjustment=np.clip(adjustment,abs(raw[-1]-raw[0])/2-vb,m.tv(raw)/2-vb)
    edge=a if adjustment>0 else d if adjustment<vc-vb or (np.prod(risk)>0 and adjustment>=-extra) else c
    return adjustment,edge,risk
def base(p,h,km,w):
    if len(p)<2 or not np.isfinite(h).all() or km<=0:raise ValueError('连续段无效或含缺测')
    raw=h[0]
    if np.all(np.diff(raw)>=0) or np.all(np.diff(raw)<=0):
        return raw.copy(),np.zeros(2),0.
    a,b,c=m.profile(h,km)
    d=m.baseline(h,km)
    delta,edge,risk=correction(p,h,a,b,c,d,w)
    target=m.tv(b)+2*delta
    if abs(delta)<1e-9:z=b
    elif abs(m.tv(edge)-target)<1e-8:z=edge
    else:
        t=brentq(lambda v:m.tv(b+v*(edge-b))-target,0.,1.,xtol=1.e-13)
        z=b+t*(edge-b)
    if not np.isfinite(z).all() or abs(m.tv(z)-target)>1e-6 or max(abs(z[[0,-1]]-raw[[0,-1]]))>1.e-6:
        raise ArithmeticError('端点或总起伏不一致')
    return z,risk,delta
def segment(xy,w):
    km=m.dist(xy)[-1]/1000
    if not np.isfinite(km) or km<=0:raise ValueError('轨迹长度无效')
    p=m.grid(xy,20)
    h,miss=m.field(p)
    z,risk,delta=estimate(p,h,km,w)
    return p,h[0],z,km,miss,risk,delta

from pathlib import Path
import json
from functools import lru_cache
from shape_model import predict,change
from wave_filter import recover
@lru_cache(None)
def networks():
    return [json.loads(Path(__file__).with_name('shape_'+str(i)+'.json').read_bytes()) for i in (4,5)]
def estimate(p,h,km,w):
    z,risk,delta=base(p,h,km,w)
    if len(p)<52 or np.all(np.diff(h[0])>=0) or np.all(np.diff(h[0])<=0):
        return z,risk,delta
    residual=np.mean([predict(p,h,z,net) for net in networks()],axis=0)
    first=change(z,h[0],residual,.25)
    final=recover(first,h,1.)
    if not np.isfinite(final).all() or max(abs(final[[0,-1]]-z[[0,-1]]))>1e-6 or m.tv(final)>m.tv(h[0])+1e-6:
        raise ArithmeticError('修正超出目标范围')
    return final,risk,delta+(m.tv(final)-m.tv(z))/2
~~~~~

## 早期/定型验证-01/recheck_isolation.py

原文 SHA-256 b3ff979923ca0de6efdfcc03091c6309cf8a046e389ee92e54882c40afe404a5

~~~~~python
"""Use a fresh process with only the single-source bundle and its own data."""
from common import *
from tempfile import TemporaryDirectory
import subprocess,shutil
def run():
 events=[]
 for version,name in [('rc4','1.4.0-rc.4'),('JAXA','1.4.0-rc.3')]:
  for kind in ['park','race']:
   t=read(H/(kind+'分层.csv'))[0];f=H/t['原件'];check(f,t['sha256'])
   isolated=W.parent if H.parent==W else H
   assert isolated.resolve()==isolated and not any(p.name=="高程研究" for p in [isolated,*isolated.parents])
   with TemporaryDirectory(dir=isolated) as tmp:
    root=Path(tmp);assert root.resolve()==root and root.parent==isolated
    pkg=root/'bundle';shutil.copytree(H/version,pkg,ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copyfile(f,root/'case.gpx')
    folder=pkg/'tiles';folder.mkdir()
    env={k:v for k,v in os.environ.items() if k not in ('TRACKS_DIR','PYTHONPATH')}
    args=[sys.executable,'-B','bundle/route.py','case.gpx','--profile','out.csv']
    def invoke():return subprocess.run(args,cwd=root,capture_output=True,env=env,timeout=45,encoding='utf8')
    fail=invoke();assert fail.returncode!=0 and not (root/'out.csv').exists() and '主采样缺失' in fail.stderr
    p,km=points(f);keys=set()
    for a,b in [(0,0),(-.003,-.003),(.003,-.003),(-.003,.003),(.003,.003)]:
     keys.update(f'{x},{y}' for x,y in np.unique(np.floor(p+[a,b]).astype(int),axis=0))
    log=load(H/(kind+'JAXA瓦片.json'))
    for k in keys:
     j=load(pkg/'aw3d30.json')[k]
     path=Path(j['file']);src=H/'tiles'/'aw3d30-v3.2'/path.name if '定型验证-01' in path.parts else W.parent/path
     check(src,j['sha256']);shutil.copyfile(src,folder/path.name)
    ok=invoke();assert not ok.returncode,ok.stderr
    v=json.loads(ok.stdout);assert v['source']=='JAXA' and v['version']==name
    if version=='JAXA':
     q=np.load(H/(kind+'JAXA.npz'))[t['编号']][3]
     np.testing.assert_allclose([float(r['profile_m']) for r in read(root/'out.csv')],q,rtol=0,atol=1.e-6)
    events.append(dict(版本=name,编号=t['编号'],升=v['up_m'],降=v['down_m'],瓦片=' '.join(sorted(keys)),缺测拒绝=True,成功=True))
 print(events);table('隔离复核.csv',events)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/release_check.py

原文 SHA-256 4a410a8f6557052312bd0847deaacae1d8647b45908f326dd83b4d42fc8c0bb5

~~~~~python
"""Validate the local scientific package, not a production or device release."""
from common import *
from make_delivery import OUT
from checks_offline import valid
def run():
 f=H/OUT;old=H/'rc4';lock=load(f/'lock.json')
 assert lock['version']=='1.4.0' and lock['weights']==load(old/'lock.json')['weights']
 for path,digest in load(H/'第四版冻结.json').items():check(H/path,digest)
 for name,digest in lock['hashes'].items():
  check(f/name,digest)
  if name=='profile_rc.py':
   assert (f/name).read_bytes()==(old/name).read_bytes().replace(b'1.4.0-rc.4',b'1.4.0')
  elif name not in ('route.py','aw3d30.json'):
   assert (old/name).read_bytes()==(f/name).read_bytes()
 for k,v in load(old/'aw3d30.json').items():assert load(f/'aw3d30.json')[k]==v
 tests=load(H/'交付逐线复核.json');smoke=load(H/'交付入口复核.json')
 assert tests['程序摘要']==smoke['程序摘要']==sha(f/'lock.json')
 assert len(tests['记录'])==503 and max(a['最大升降差'] for a in tests['记录'])<1.e-6
 assert all(v is True for k,v in smoke.items() if k not in ['版本','程序摘要'])
 assert load(H/'第四版判定.json')['本批是否达标']
 maps=load(f/'aw3d30.json');assert len(maps)==138
 for k,v in maps.items():
  tile=W.parent/v['file'];assert tile.parent.name=='aw3d30-v3.2' and W in tile.parents
  if '--tiles' in sys.argv:check(tile,v['sha256'])
  else:assert tile.exists()
 for source in ['JAXA','NASA']:
  for key,(tag,path,digest,no) in load(H/('复核291'+source+'瓦片.json')).items():
   tile=(H if tag=='H' else W)/path
   assert tile.parent.name==('aw3d30-v3.2' if source=='JAXA' else 'nasadem-hgt-v001')
   if '--tiles' in sys.argv:check(tile,digest)
   else:assert tile.is_file()
  assert len([r for r in read(H/('复核291'+source+'.csv')) if r['算法']=='rc4'])==291
 for g in ['park','race','grand','us']:valid(g)
 for text in ['大考斯独立地形评估.md','离线使用.md','首轮封闭报告.md','第四版说明.md','定型设计.md']:
  assert (H/text).is_file()
 print('verified',lock['version'],sha(f/'lock.json'),len(maps),'AW3D30',len(tests['记录']),'routes')
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/replay4.py

原文 SHA-256 e1fc385a4bfdda7b41d8dba2a32308eec7583c906c91b3deea6aee9996c6470d

~~~~~python
"""Run the standalone production-shaped entry against 291 known development geometries."""
from pathlib import Path
import sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'rc4'))
import route
core,w=route.setup()
from common import *
assert single.HOME==H/'rc4'
single.ROOT=W.parent
from statistics_eval import metric
def run():
 rows=[];summary=[]
 for i,r in enumerate(selected()):
  k=r['编号'];f=W.parent/r['文件相对tracks'];check(f,r['sha256'])
  xy,=single.segments(f);p=single.grid(xy,20);km=single.dist(xy)[-1]/1000
  h,missing=core.m.field(p);z,risk,ad=core.estimate(p,h,km,w)
  rev=core.estimate(p[::-1],h[:,::-1],km,w)[0]
  checkrev=max(abs(z-rev[::-1]))
  assert checkrev<1.e-5
  ref=np.load(H/'dev'/(k+'.npy'))
  with np.load(H/'fields'/(k+'.npz')) as v:old=v['v'][2]
  np.testing.assert_allclose(core.m.profile(h,km)[1],old,rtol=0,atol=1.e-7)
  for tag,y in [('rc4',z),('1.3.0',old),('T7',single.smooth(h[0],'tri',7))]:
   a=blocks(y);e=a-ref
   rows.append(dict(编号=k,分组=r['家族'],算法=tag,公里=km,分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0))),缺测=missing,反向差=checkrev if tag=='rc4' else '',升=a[:,0].sum(),降=a[:,1].sum()))
  if i%50==0:print(i,flush=True)
 for tag in ['rc4','1.3.0','T7']:
  a=[r for r in rows if r['算法']==tag]
  summary.append(dict(算法=tag,条数=len(a),分块=np.mean(list(metric(a,'分块').values())),全程=np.mean(list(metric(a,'全程').values())),分块P90=np.percentile([r['分块'] for r in a],90)))
 print(summary);table('开发四逐线.csv',rows);table('开发四复核.csv',summary)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/rollup.py

原文 SHA-256 9c372db7b5f7a61ac9edfc1f38e3044da5f9e5d69c3da929aaa97d583a7029d0

~~~~~python
"""Verified, append-only archive extension."""
import archive as a
from common import *
import time
def supplemental():
 yield from old()
 for d in ['additional','rc4','learn','external']:
  for f in (H/d).rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts and time.time()-f.stat().st_mtime>3:yield f
 for r in read(H/'赛事页面.csv'):
  f=H/r['原件'];check(f,r['sha256']);yield f;yield f.with_suffix('.url')
old=a.pick
if __name__=='__main__':
 a.pick=supplemental
 a.run()
~~~~~

## 早期/定型验证-01/sarmates.py

原文 SHA-256 38ae7a83cc0a7d8e70f9cd1db0cc211066a8c985e5f53f1f624faf1d23f15c8b

~~~~~python
"""Separate 5 km race diagnostic. No training or formal release inference."""
from grand import *
from source_review import page
from ign_blind import job
import ign_blind
from common import parse
import re
B=H/'external'/'frsites'/'les-foulees-sarmates.com';db=B/'survey'
def review():
 rec=[]
 for f in sorted(B.glob('*.gpx')):
  u=f.with_suffix('.url').read_text()
  meta=rawgeo(f)
  g=next(g for g in B.glob('*.page') if u.split('/')[-1] in g.read_text(encoding='utf8'))
  site=g.with_suffix('.url').read_text()
  t=page(g);up=int(re.search(r'D\+ *: *(\d+)',t)[1])
  year=next(v for v in read(A/'赛历线索.csv') if 'les-foulees-sarmates' in v['赛事网站'] and abs(float(v['公布公里'])-meta['原始公里'])<.1)
  rec.append(dict(编号=f.stem,原件=f.relative_to(H).as_posix(),下载=u,sha256=sha(f),网页=site,网页摘要=sha(g),**meta,官网升=up,官网降='',赛历=year['赛事页面'],赛历编号=year['赛道ID'],赛历升=year['页面升'],赛历降=year['页面降'],说明='原始点距超限，未补线' if meta['最大点距']>500 else '官网与赛历数值不同，地形核查单列'))
 table('萨尔马特证据.csv',rec);return rec
def predict():
 r,=[r for r in review() if r['最大点距']<=500];f=H/r['原件']
 q,km=points(f);p=q[::2];tree=make_tree(q)
 existing=sorted((W.parent/'官方原版').rglob('*.gpx'))+sorted((H/'park').glob('*.gpx'))+sorted((H/'additional').rglob('*.gpx'))
 for g in existing:
  try:xy,=single.segments(g)
  except ValueError:continue
  if not ((abs(xy[:,0]-2.08)<.4)&(abs(xy[:,1]-48.53)<.4)).any():continue
  a,b,s=overlap(tree,make_tree(points(g)[0]));assert max(a,b)<.4
 arr={};inputs={}
 for s,tag in enumerate(['JAXA','NASA']):
  d=Dem(s);h,miss=field(p,d);assert not d.gaps
  arr[tag]=np.stack([single.smooth(h[0],'tri',7),core.m.profile(h,km)[1],core.estimate(p,h,km,w)[0]])
  inputs[tag]=d.log
 dump('萨尔马特瓦片.json',inputs)
 buf=io.BytesIO();np.savez_compressed(buf,**arr);write(H/'萨尔马特预测.npz',buf.getvalue())
 lock('萨尔马特冻结',[H/name for name in ['第四版冻结.json','萨尔马特预测.npz','萨尔马特证据.csv','萨尔马特瓦片.json','sarmates.py']])
def score():
 for file,h in load(H/'萨尔马特冻结.json').items():check(H/file,h)
 r,=[r for r in read(H/'萨尔马特证据.csv') if float(r['最大点距'])<=500]
 check(H/r['原件'],r['sha256'])
 q,km=points(H/r['原件']);k=r['编号']
 ign_blind.F=db;assert db.resolve()==db;db.mkdir(exist_ok=True)
 t=[];ev={}
 for i in range(0,len(q),190):
  u=q[i:i+190];f=db/f'{k}_{i}.json'
  if '--web' in sys.argv:assert job((k,i,u))
  t.extend(parse(u,f.read_bytes()));ev[f.name]=sha(f)
 assert np.isfinite(t).all()
 dump('萨尔马特测绘.json',ev)
 vals=[]
 with np.load(H/'萨尔马特预测.npz') as x:
  for s in x.files:
   for label,y in zip(['T7','1.3.0','rc4'],x[s]):
    for span in [80,40,120]:
     z=ref(np.array(t),span);err=blocks(y)-blocks(z,50)
     vals.append(dict(源=s,版本=label,参考跨度=span,测绘升=pair(z)[0],测绘降=pair(z)[1],预测升=pair(y)[0],预测降=pair(y)[1],分块=abs(err).max(1).mean(),全程=max(abs(err.sum(0)))))
 table('萨尔马特诊断.csv',vals)
if __name__=='__main__':
 if '--predict' in sys.argv:predict()
 else:score()
~~~~~

## 早期/定型验证-01/save4.py

原文 SHA-256 76483581dde8ca7a9db2d8c677d5dff06ef5ef6cd7a62e0d626f66273f689cec

~~~~~python
from rollup import *
def ready():
 for f in supplemental():
  if '.part' not in f.name and f.name!='法日加已知回归.csv':yield f
 for r in read(H/'美西来源.csv'):
  f=H/r['原件'];check(f,r['sha256']);yield f;yield f.with_suffix('.url')
if __name__=='__main__':
 a.pick=ready
 a.run()
~~~~~

## 早期/定型验证-01/scoring.py

原文 SHA-256 1c837dae912ca978e0e272c129ee0e86c73b9afc586d5aad0cd735cd9bba7e04

~~~~~python
"""Post-prediction survey evaluation. Does not refit or select any hyperparameters."""
from common import *
from functools import lru_cache
from PIL import Image
from scipy.signal import find_peaks
def verify(kind):
 for n in [kind+'预测冻结',kind+'分组冻结','初始冻结']:
  for name,h in load(H/(n+'.json')).items():check(H/name,h)
def reference(r,log):
 f=H/r['原件'];check(f,r['sha256'])
 p,km=points(f);k=r['编号'];src=r['地区']
 def data(f):
  root=H if H in f.parents else W
  assert root in f.parents and f.resolve()==f
  key=('H/' if root==H else 'W/')+f.relative_to(root).as_posix()
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest()
  assert log.setdefault(key,h)==h
  return b
 if src=='FR':
  items=[]
  for i in range(0,len(p),190):
   a=p[i:i+190];g=H/'sealed'/src/f'{k}_{i}.json'
   items.append(parse(a,data(g)) if g.exists() else np.full(len(a),np.nan))
  return np.concatenate(items)
 @lru_cache(40)
 def tile(i,j):
  if src=='JP':
   for base in (H/'sealed'/src,N/'日本国土地理院',W/'离线验证-08'/'gsi'):
    g=base/f'{i}_{j}.txt'
    if g.exists():return asc(data(g))
   return np.full((256,256),np.nan)
  g=H/'sealed'/src/f'{i}_{j}.tif'
  if not g.exists():return np.full((512,512),np.nan)
  with Image.open(io.BytesIO(data(g))) as im:v=np.array(im,dtype=float)
  assert v.shape==(512,512)
  v[(v<-500)|(v>6000)]=np.nan
  return v
 return raster(p,src,tile)
def peaks(y,z,km):
 # 5 m prominence and same-sign nearest available peak within 60 m.
 step=km*1000/(len(z)-1);matched=[];total=found=0
 for sign in (1,-1):
  a=find_peaks(sign*y,prominence=5)[0]*2;b=find_peaks(sign*z,prominence=5)[0]
  total+=len(b);found+=len(a)
  candidates=[]
  for i in a:
   for j in b[np.searchsorted(b,i-60/step):np.searchsorted(b,i+60/step,'right')]:candidates.append((abs(i-j)*step,i,j))
  left=set();right=set()
  for dist,i,j in sorted(candidates):
   if i in left or j in right:continue
   left.add(i);right.add(j);matched.append(dist)
 return dict(参考峰谷=total,预测峰谷=found,匹配数=len(matched),位置误差和=sum(matched))
def measure(kind):
 verify(kind)
 log={};rows=[];detail=[];out={};summary=[]
 predictions={s:np.load(H/(kind+s+'.npz')) for s in ('JAXA','NASA')}
 for r in read(H/(kind+'分层.csv')):
  k=r['编号'];z=reference(r,log);out[k]=z
  km=float(r['公里']);summary.append(dict(编号=k,地区=r['地区'],点数=len(z),缺值=int(np.isnan(z).sum())))
  for span in [80,40,120]:
   t=ref(z,span);b=blocks(t,50);ok=np.isfinite(b).all(1);full=ok.all()
   for src,pred in predictions.items():
    for m,y in zip(['原始','T7','1.3.0','rc3'],pred[k]):
     assert len(y)*2-1==len(z) and np.isfinite(y).all()
     a=blocks(y);diff=a-b;u,d=pair(y);v,w=pair(t)
     rows.append(dict(编号=k,分组=r['分组'],层=r['层'],地区=r['地区'],类别=r['类别'],公里=km,横坡=r['横坡'],源=src,算法=m,参考窗=span,总块=len(a),可用块=ok.sum(),
      分块=abs(diff[ok]).max(1).mean() if ok.mean()>=.9 else '',全程=max(abs(u-v),abs(d-w)) if full else '',升=u,降=d,参考升=v if full else '',参考降=w if full else '',净差=(u-d)-(v-w) if full else '',
      **(peaks(y,t,km) if full and span==80 else dict(参考峰谷='',预测峰谷='',匹配数='',位置误差和=''))))
     if span==80:
      for i,(ab,bb) in enumerate(zip(a,b)):
       detail.append(dict(编号=k,源=src,算法=m,块=i,起点公里=km*i*25/(len(y)-1),有效=int(ok[i]),预测升=ab[0],预测降=ab[1],参考升=bb[0] if ok[i] else '',参考降=bb[1] if ok[i] else ''))
 print(kind,'missing',sum(a['缺值'] for a in summary),'of',sum(a['点数'] for a in summary),flush=True)
 if '--save' not in sys.argv:return
 dump(kind+'测绘来源.json',log);table(kind+'测绘覆盖.csv',summary)
 table(kind+'全线.csv',rows);table(kind+'分块.csv',detail)
 g=H/'references';assert g.resolve()==g;g.mkdir(exist_ok=True)
 buf=io.BytesIO();np.savez_compressed(buf,**out);write(g/(kind+'.npz'),buf.getvalue())
if __name__=='__main__':measure(sys.argv[1])
~~~~~

## 早期/定型验证-01/sensitivity.py

原文 SHA-256 7185a31cd6aee80ae6650cf6b3c1b611a0a51c137d35a9fdb75a4261c522905a

~~~~~python
"""Evaluate how much reference resolution and along-route registration can move a score."""
from common import *
from statistics_eval import metric
def run(kind):
 for name,h in load(H/(kind+'预测冻结.json')).items():check(H/name,h)
 version='rc4' if kind in ('grand','us') else 'rc3'
 survey=np.load(H/'references'/(kind+'.npz'))
 out=[]
 for source in ['JAXA','NASA']:
  prediction=np.load(H/(kind+source+'.npz'))
  for r in read(H/(kind+'分层.csv')):
   k=r['编号'];y=prediction[k][-1];z=survey[k]
   if not np.isfinite(z).all():continue
   km=float(r['公里']);a=blocks(y);main=ref(z)
   index=np.arange(len(z));d=km*1000/(len(z)-1)
   variants={'原始参考':main,'40米窗':ref(z,40),'120米窗':ref(z,120)}
   for delta in [-5,5]:
    q=index.astype(float);q[1:-1]+=delta/d
    variants[f'沿线偏移{delta:+d}米']=ref(np.interp(q,index,z))
   for stride in (2,3):
    for phase in range(stride):
     i=np.unique(np.r_[0,index[phase::stride],len(z)-1])
     variants[f'导出{stride*10}米相位{phase}']=ref(np.interp(index,i,z[i]))
   for label,t in variants.items():
    b=blocks(t,50)
    out.append(dict(编号=k,分组=r['分组'],层=r['层'],源=source,版本=version,变体=label,分块=abs(a-b).max(1).mean(),全程=max(abs((a-b).sum(0))),参考升=pair(t)[0],参考降=pair(t)[1],参考变化=max(abs(pair(t)-pair(main)))))
 stats=[]
 for level in ['常规','挑战']:
  for source in ['JAXA','NASA']:
   for label in sorted(set(r['变体'] for r in out)):
    selected=[r for r in out if r['层']==level and r['源']==source and r['变体']==label]
    if not selected:continue
    stats.append(dict(层=level,源=source,版本=version,变体=label,路线=len(selected),独立组=len(metric(selected,'分块')),分块=np.mean(list(metric(selected,'分块').values())),全程=np.mean(list(metric(selected,'全程').values())),参考变化P95=np.percentile([r['参考变化'] for r in selected],95)))
 table(kind+'参考敏感性.csv',stats);table(kind+'参考敏感明细.csv',out)
if __name__=='__main__':
 for arg in sys.argv[1:]:run(arg)
~~~~~

## 早期/定型验证-01/source_review.py

原文 SHA-256 af7d05cc92d87e1e22f0d60a995bb74b2f64b729d6c66deec764fdd60a3d418b

~~~~~python
from common import *
from lxml import html
import re
def page(f):
 doc=html.fromstring(f.read_bytes(),parser=html.HTMLParser(encoding='utf8',no_network=True))
 for node in doc.xpath('//style|//script|//noscript|//nav'):node.drop_tree()
 return ' '.join(doc.text_content().split())
if __name__=='__main__':
 seen=set()
 for r in read(H/'几何清单.csv'):
  if r['参考资格']!='赛事几何':continue
  m=load((H/r['原件']).with_suffix('.json'))
  for path,digest in m['pages']:
   if path in seen:continue
   seen.add(path);f=H/path;check(f,digest);t=page(f)
   print(r['名称'],len(t),' / '.join(re.findall('.{0,23}(?:上り|標高|獲得|標髙|登り|gain|ascent|elevation|[Dd][+-]|累積|累計|下降).{0,55}',t,re.I)[:6]))
~~~~~

## 早期/定型验证-01/stability.py

原文 SHA-256 ca3997d27fbb8450a675b2b3f021dfb807e2a1634b7b4de35736aa6dfcdee63c

~~~~~python
from devpred import *
def simplify(xy,tol):
 # Iterative Ramer–Douglas–Peucker in a local metric frame.
 p=(xy-xy[0])*[111195*np.cos(np.deg2rad(xy[:,1].mean())),111195]
 keep=np.zeros(len(xy),bool);keep[[0,-1]]=1
 work=[(0,len(xy)-1)]
 while work:
  a,b=work.pop()
  if b-a<2:continue
  ab=p[b]-p[a];d=p[a+1:b]-p[a]
  dev=d-np.outer(np.clip((d@ab)/max(1.e-20,ab@ab),0,1),ab)
  dist=np.sum(dev**2,axis=1);k=dist.argmax()
  if dist[k]>tol**2:
   m=a+1+k;keep[m]=1;work.extend([(a,m),(m,b)])
 return xy[keep]
def scenarios(xy):
 d=single.dist(xy);n=round(d[-1]/20);t=np.linspace(0,d[-1],n+1)
 p=single.grid(xy,20)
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
  q=single.grid(xy,step)
  yield f'轨迹点距{step}',single.grid(q,20),single.dist(q)[-1]/1000
 for tol in (3,10):
  q=simplify(xy,tol)
  yield f'简化{tol}',single.grid(q,20),single.dist(q)[-1]/1000
def run():
 params=gp.prepare()['全量']
 folder=H/'variants';assert folder.resolve()==folder;folder.mkdir(exist_ok=True)
 old={(r['编号'],r['变体']):r for r in read(N/'稳定性JAXA.csv')}
 idx={r['编号']:r for r in read(W.parent/'index.csv') if r['编号'] in {k for k,t in old}}
 assert len(idx)==41
 rows=[]
 for i,(k,r) in enumerate(idx.items()):
  f=W.parent/r['文件'];check(f,r['sha256']);xy,=single.segments(f)
  path=folder/(k+'.npz')
  if path.exists():
   with np.load(path) as values:out=dict(values)
  else:out={}
  for name,p,km in scenarios(xy):
   key=name
   if key not in out:
    h,miss=gp.m.field(p);assert not miss
    a,b,c=gp.m.profile(h,km);v=gp.m.baseline(h,km)
    change,edge,risk=gp.protection(p,h,params,a,b,c,v)
    z=gp.blend(b,edge,change)[0]
    vel=np.gradient(p,axis=0)*np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195
    u=vel/np.maximum(np.linalg.norm(vel,axis=1),1.e-9)[:,None]
    x,y,ee,m=h[5:9]
    cross=abs((x-y)*u[:,1]-(ee-m)*u[:,0])/90
    out[key]=np.stack([h[0],a,b,c,v,z,cross,*h[1:9]])
   z=out[key][5]
   if (k,name) in old:np.testing.assert_allclose(pair(z),[float(old[k,name]['候选'+s]) for s in '升降'],atol=1.e-5,rtol=0)
   rows.append(dict(编号=k,变体=name,公里=km,点数=len(p)))
  if not path.exists():
   with path.open('xb') as t:np.savez_compressed(t,**out)
  if i%5==0:print(i,flush=True)
 table('扰动清单.csv',rows)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/statistics_eval.py

原文 SHA-256 eafdc26d91c9839381a4f09482fa22b556e4757eda3cdfd3ef0323439ebe5b04

~~~~~python
from common import *
def metric(rows,k):
 d=defaultdict(list)
 for r in rows:
  if r[k]!='':d[r['分组']].append(float(r[k]))
 return {g:np.mean(d[g]) for g in sorted(d)}
def rank(v,q):return np.percentile(v,q) if len(v) else np.nan
def summary(rows):
 a=metric(rows,'分块');b=metric(rows,'全程')
 local=[float(r['分块']) for r in rows if r['分块']!='']
 allr=[r for r in rows if r['全程']!=''];err=[float(r['全程']) for r in allr]
 net=[abs(float(r['净差'])) for r in allr]
 v=dict(路线=len(rows),分块有效=len(local),全程有效=len(err),分块组=len(a),全程组=len(b),分块均值=np.mean(list(a.values())) if a else np.nan,全程均值=np.mean(list(b.values())) if b else np.nan)
 for k,t in [('分块',local),('全程',err),('净差绝对值',net)]:
  for q in [50,90,95,100]:v[k+'P'+str(q)]=rank(t,q)
 v['最差全程编号']=allr[np.argmax(err)]['编号'] if err else ''
 t,n,m,z=[sum(float(r[k] or 0) for r in allr) for k in ['参考峰谷','预测峰谷','匹配数','位置误差和']]
 v.update(峰谷召回=m/t if t else '',峰谷精度=m/n if n else '',峰谷平均距离=z/m if m else '')
 return v
def boot(a,b):
 assert a.keys()==b.keys()
 if not a:return np.nan,np.nan
 d=np.array([a[k]-b[k] for k in a])
 return np.percentile(np.random.default_rng(20261224).choice(d,(10000,len(d))).mean(1),[2.5,97.5])
def assess(kind):
 rows=read(H/(kind+'全线.csv'));out=[];tests=[]
 for span in ['80','40','120']:
  for layer in ['常规','挑战']:
   for s in ['JAXA','NASA']:
    data=[r for r in rows if r['源']==s and r['参考窗']==span and r['层']==layer]
    if not data:continue
    for label in ['全部']+sorted(set(r['类别'] for r in data)|set(r['地区'] for r in data)):
     if label!='全部' and span!='80':continue
     sel=[r for r in data if label in ('全部',r['类别'],r['地区'])]
     res={};by={}
     for m in ['rc3','1.3.0','T7','原始']:
      by[m]=[r for r in sel if r['算法']==m];res[m]=summary(by[m])
      out.append(dict(参考窗=span,层=layer,源=s,子集=label,算法=m,**res[m]))
     if span!='80' or label!='全部':continue
     for c,b in [('rc3','T7'),('rc3','1.3.0'),('1.3.0','T7')]:
      l,h=boot(*[metric(by[m],'分块') for m in [c,b]])
      x,y,z=[res[c][k]/res[b][k] for k in ['分块均值','全程均值','分块P90']]
      fail=[];normal=layer=='常规'
      if b=='T7':
       if not x<=(.95 if normal else 1.05):fail.append('分块')
       if normal and not h<0:fail.append('置信区间')
       if not z<=(1.05 if normal else 1.10):fail.append('分块P90')
      elif not x<=1.01:fail.append('相对旧版分块')
      if not y<=1.05:fail.append('全程')
      enough=min(res[c]['分块组'],res[c]['全程组'])>=10
      row=dict(层=layer,源=s,算法=c,对照=b,分块比=x,全程比=y,分块P90比=z,分块差下限=l,分块差上限=h,数值超限=','.join(fail),结论='仅诊断' if s=='NASA' or not enough else '未通过' if fail else '通过')
      tests.append(row)
      print(s,layer,c,b,*[round(v,4) for v in (x,y,z,l,h)],row['结论'],fail)
 table(kind+'统计.csv',out);table(kind+'门槛.csv',tests)
if __name__=='__main__':assess(sys.argv[1])
~~~~~

## 早期/定型验证-01/stress4.py

原文 SHA-256 27b899b6d1a655b404f4aa7d53203f549f2e863a764f57b5c6f30fd6b836f684

~~~~~python
"""Run the release calculation on original and perturbed geometry."""
from common import *
sys.path.insert(0,str(H/'rc4'))
import route
rc,w=route.setup()
assert rc.VERSION=='1.4.0-rc.4'
from forecast import Dem,field
from stability import scenarios
from compare import lim
from scipy.spatial import cKDTree
def test(mode):
 d=Dem(0);out=[]
 if mode=='dev':
  keys={r['编号'] for r in read(H/'扰动清单.csv')}
  jobs=[(r['编号'],W.parent/r['文件'],r['sha256'],'已知') for r in read(W.parent/'index.csv') if r['编号'] in keys]
  assert len(jobs)==41
 elif mode=='grand':jobs=[(r['编号'],H/r['原件'],r['sha256'],r['层']) for r in read(H/'grand分层.csv')]
 else:jobs=[(r['编号'],H/r['原件'],r['sha256'],r['层']) for r in read(H/(mode+'分层.csv'))]
 for i,(k,f,digest,level) in enumerate(jobs):
  check(f,digest);xy,=single.segments(f)
  for tag,p,km in scenarios(xy):
   h,miss=field(p,d)
   if tag=='原线':
    z,risk,delta=rc.estimate(p,h,km,w)
    base=pair(z);den=max(200,base.mean())
    scale=np.array([111195*np.cos(np.deg2rad(p[:,1].mean())),111195])
    start=p[0];tree=cKDTree((p-start)*scale);length=km
    continue
   a,b,c=rc.m.profile(h,km);v=rc.m.baseline(h,km)
   def calc(locked):
    from candidate import solve,factors,localize
    delta,edge,rk=rc.correction(p,h,a,b,c,v,w,locked)
    z=solve(h[0],a,b,c,v,(*factors(h[0],a,b,c,v,localize(p,h),w)[:4],rk,0),delta)
    if len(p)<52:return pair(z),rk
    residual=np.mean([rc.predict(p,h,z,net) for net in rc.networks()],0)
    return pair(rc.recover(rc.change(z,h[0],residual,.25),h,1.)),rk
   auto,r=calc(None);fixed,_=calc(risk)
   if i==0:np.testing.assert_allclose(auto,pair(rc.estimate(p,h,km,w)[0]),atol=1.e-6,rtol=0)
   dist=tree.query((p-start)*scale)[0]
   out.append(dict(编号=k,层=level,变体=tag,公里=km,公里变化=km-length,原采样点最近距离P95=np.percentile(dist,95),原升=base[0],原降=base[1],升=auto[0],降=auto[1],波动=max(abs(auto-base)),波动率=max(abs(auto-base))/den,固定波动=max(abs(fixed-base)),重选差=max(abs(fixed-auto)),重选差率=max(abs(fixed-auto))/den,权重最大变化=max(abs(r-risk)),缺测=miss))
  if i%20==0:print(i,flush=True)
 summary=[]
 for level in ['全部']+sorted(set(row['层'] for row in out)):
  for tag in sorted({r['变体'] for r in out}):
   rows=[r for r in out if r['变体']==tag and level in ('全部',r['层'])]
   v=np.array([[r[key] for key in ['波动','波动率','固定波动','重选差率']] for r in rows])
   a,b,c,e=np.percentile(v,95,axis=0)
   summary.append(dict(层=level,变体=tag,条数=len(rows),中位=np.median(v[:,0]),P90=np.percentile(v[:,0],90),P95=a,最大=v[:,0].max(),固定P95=c,波动率P95=b,重选差率P95=e,通过=int(b<=lim(tag) and e<=.02),波动超限率=np.mean(v[:,1]>lim(tag)),重选超限率=np.mean(v[:,3]>.02),最坏编号=rows[v[:,1].argmax()]['编号'],最大波动率=v[:,1].max()))
 print('limits',[(r['层'],r['变体'],round(r['波动率P95'],4),round(r['重选差率P95'],4)) for r in summary if not r['通过']],d.gaps,flush=True)
 table(mode+'RC4扰动.csv',out);table(mode+'RC4扰动统计.csv',summary)
if __name__=='__main__':test(sys.argv[1])
~~~~~

## 早期/定型验证-01/summarize4.py

原文 SHA-256 b0fb8912dd2d5989e234394fc368ba378db291c95f0bfc884e97c73009ab83e8

~~~~~python
"""Combine only within homogeneous independent cohorts, with signed official differences separate."""
from common import *
def sheet(key):
 stats=read(H/(key+'统计.csv'));tests=read(H/(key+'门槛.csv'));out=[]
 for a in stats:
  if a['参考窗']!='80' or a['子集']!='全部' or a['算法']!='rc4':continue
  t=next(t for t in tests if t['层']==a['层'] and t['源']==a['源'] and t['算法']=='rc4' and t['对照']=='T7')
  out.append(dict(批次=key,源=a['源'],层=a['层'],有效=a['全程有效'],组=a['全程组'],分块=a['分块均值'],全程=a['全程均值'],全程中位=a['全程P50'],全程P95=a['全程P95'],全程最差=a['全程P100'],最差编号=a['最差全程编号'],分块改善=1-float(t['分块比']),全程改善=1-float(t['全程比']),下界=t['分块差下限'],上界=t['分块差上限'],峰谷召回=a['峰谷召回'],峰谷精度=a['峰谷精度'],命中平均米=a['峰谷平均距离']))
 return out
def detail(key):
 out=[]
 rows=read(H/(key+'全线.csv'))
 for r in rows:
  if r['源']!='JAXA' or r['算法']!='rc4' or r['参考窗']!='80' or not r['全程']:continue
  err=float(r['全程']);size=max(200,.5*(float(r['参考升'])+float(r['参考降'])))
  out.append(dict(编号=r['编号'],地区=r['地区'],层=r['层'],类别=r['类别'],里程=r['公里'],升=r['升'],降=r['降'],参考升=r['参考升'],参考降=r['参考降'],全程误差=err,归一化误差=err/size,分块=r['分块']))
 table(key+'尾部.csv',sorted(out,key=lambda a:-a['全程误差']))
 for level in sorted(set(r['层'] for r in out)):
  a=np.array([v['归一化误差'] for v in out if v['层']==level])
  print(key,level,len(a),np.round(np.percentile(a,[50,90,95,100])*100,3),np.sum(a>.1))
if __name__=='__main__':
 for arg in sys.argv[1:]:
  table(arg+'对照摘要.csv',sheet(arg));detail(arg)
~~~~~

## 早期/定型验证-01/tail4.py

原文 SHA-256 4a0ed7a76469f0e61fe97b47858f2638a84f8dc8f887b979ceec0e8817572623

~~~~~python
"""Post-hoc diagnostics on the precommitted validation. Never tune using these outputs."""
from common import *
from statistics_eval import metric,boot
rows=read(H/'grand全线.csv')
variants=read(H/'grand参考敏感明细.csv')
risk=read(H/'grandRC4扰动.csv')
def run():
 more=[]
 for layer in ['常规','挑战']:
  for name in ['公园越野','公园步行']:
   valid=[r for r in rows if r['层']==layer and r['类别']==name and r['参考窗']=='80' and r['源']=='JAXA']
   for met in ['分块','全程']:
    a,b=[metric([r for r in valid if r['算法']==m],met) for m in ['rc4','T7']]
    lo,hi=boot(a,b)
    more.append(dict(层=layer,用途=name,指标=met,组数=len(a),JAXA=np.mean(list(a.values())),T7=np.mean(list(b.values())),差下界=lo,差上界=hi,备注='仅描述' if len(a)<10 else '事后分层'))
 table('大考斯分用途复查.csv',more)
 out=[]
 for case in read(H/'grand尾部.csv'):
  if float(case['归一化误差'])<=.1 and float(case['全程误差'])<50:continue
  k=case['编号'];v=[r for r in rows if r['编号']==k and r['源']=='JAXA' and r['算法']=='rc4']
  r=next(r for r in v if r['参考窗']=='80')
  terrain={t['参考窗']:float(t['参考升']) for t in v}
  def val(mode):return next(float(t['升']) for t in rows if t['编号']==k and t['参考窗']=='80' and t['源']=='JAXA' and t['算法']==mode)
  change=lambda key:max(float(t['参考变化']) for t in variants if t['编号']==k and t['源']=='JAXA' and t['变体'].startswith(key))
  shift=lambda key:max(float(t['波动']) for t in risk if t['编号']==k and t['变体'].startswith(key))
  curve=np.load(H/'grandJAXA.npz')[k][-1];q=np.load(H/'references'/'grand.npz')[k]
  e=blocks(curve)-blocks(ref(q),50);i=abs(e).max(1).argmax()
  out.append(dict(编号=k,类别=r['类别'],层=r['层'],公里=r['公里'],全程归一=case['归一化误差'],测绘40=terrain['40'],测绘80=terrain['80'],测绘120=terrain['120'],原始升=val('原始'),固定升=val('T7'),候选升=val('rc4'),候选降=float(r['降']),测绘降=float(r['参考降']),最大块起点公里=i*25*float(r['公里'])/(len(curve)-1),最大块误差=max(abs(e[i])),测绘改变导出步长=change('导出'),测绘沿线偏移5米=change('沿线'),预测横移最大=shift('横移'),预测简化最大=shift('简化'),预测点距最大=shift('轨迹点距'),测绘三尺度能否覆盖预测爬升='能' if min(terrain.values())<=val('rc4')<=max(terrain.values()) else '不能'))
 table('大考斯尾部诊断.csv',out)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/tdt_review.py

原文 SHA-256 b530b994d138839f1e1c66424cf618864c92139f463c2c63d95b480bd7a47508

~~~~~python
from common import *
sys.path.insert(0,str(A))
from partner_tdt import geom
from public_tdt import gpx,requests,time
from urllib.parse import urlsplit
import urllib.robotparser as rp
from lxml import html
folder=H/'external'/'tdt'
def scan():
 assert folder.resolve()==folder;folder.mkdir(exist_ok=True)
 base='https://tracedetrail.fr'
 s=requests.Session()
 bot=rp.RobotFileParser()
 z=s.get(base+'/robots.txt',timeout=12)
 if z.status_code in (401,403,429):return
 bot.parse(z.text.splitlines() if z.ok and '<html' not in z.text.lower() else [])
 data=read(A/'赛历线索.csv');seen=set()
 for country in ('US','JP','FR'):
  count=0
  for r in data:
   page=r['赛事页面'];key=r['赛道ID']
   if not key.isdigit() or not page.startswith(base+'/fr/event/'):continue
   if r['国家']!=country or '2026' not in r['日期'] or page in seen:continue
   if count>=3:break
   if not (bot.can_fetch('*',page) and bot.can_fetch('*',base+'/download/getFile/tracedetrail')):print('not allowed');return
   seen.add(page);count+=1
   try:
    time.sleep(max(2,bot.crawl_delay('*') or 0))
    resp=s.get(page,timeout=18);resp.raise_for_status()
    doc=html.fromstring(resp.content)
    if not doc.xpath('//*[contains(@class,"toolGpx") and @data-id=$k]',k=key):
     print(country,key,'no link',flush=True);continue
    time.sleep(1)
    b=gpx(s,page,key);geo=geom(b)
    write(folder/(key+'.gpx'),b);write(folder/(key+'.page'),resp.content)
    dump('external/tdt/'+key+'.json',dict(row=r,geo=geo,sha=sha(folder/(key+'.page'))))
    print(country,key,'ok',len(b),flush=True)
   except Exception as e:
    print(country,key,type(e).__name__,str(e)[:60] if type(e)==ValueError else '',flush=True)
    if isinstance(e,requests.HTTPError) and e.response.status_code in (401,403,429):return
if __name__=='__main__':scan()
~~~~~

## 早期/定型验证-01/test_shape.py

原文 SHA-256 f79731e8045644651edfc8729116655ca9f5687fa46ff2a9b25768632074df5b

~~~~~python
from fit_shape import *
from statistics_eval import metric
def run():
 rows=[];models=[load(H/f'shape_{j}.json') for j in range(6)]
 for r in read(H/'学习输入.csv'):
  k=r['编号'];p,h,z,y=case(r);truth=blocks(z,50)
  j=fold(r);res=sm.predict(p,h,y,models[j])
  if k==read(H/'学习输入.csv')[0]['编号']:
   np.testing.assert_allclose(res,sm.predict(p[::-1],h[:,::-1],y[::-1],models[j])[::-1],rtol=0,atol=1.e-8)
  for wt in [-1,0,.25,.5,.75,1,1.25]:
   pred=single.smooth(h[0],'tri',7) if wt<0 else y if not wt else sm.change(y,h[0],res,wt)
   e=blocks(pred)-truth
   rows.append(dict(编号=k,分组=r['分组'],来源=r['类别'],折=j,权重=wt,分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0)))))
 summary=[]
 for s in ['旧','埃克兰','全部']:
  for wt in sorted(set(q['权重'] for q in rows)):
   a=[r for r in rows if r['权重']==wt and s in (r['来源'],'全部')]
   summary.append(dict(来源=s,权重=wt,分块=np.mean(list(metric(a,'分块').values())),全程=np.mean(list(metric(a,'全程').values())),分块P90=np.percentile([r['分块'] for r in a],90)))
   print(s,wt,*[round(q,5) for q in list(summary[-1].values())[2:]])
 table('形状交叉验证.csv',summary);table('形状交叉明细.csv',rows)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/test_wave.py

原文 SHA-256 00299b7d64a54be3a256a795f2190cf90b308f00d41c1906fb72fba88a937f2b

~~~~~python
from fit_shape import *
from statistics_eval import metric
from wave import recover
def run():
 rows=[]
 for r in read(H/'学习输入.csv'):
  k=r['编号'];p,h,z,y=case(r);truth=blocks(z,50)
  for wt in [0,.5,1.]:
   pred=recover(y,h,wt);e=blocks(pred)-truth
   rows.append(dict(编号=k,分组=r['分组'],来源=r['类别'],权重=wt,分块=abs(e).max(1).mean(),全程=max(abs(e.sum(0))),变化=max(abs(pair(y)-pair(pred)))))
 summary=[]
 for s in ['旧','埃克兰','全部']:
  for wt in [0,.5,1.]:
   a=[r for r in rows if r['权重']==wt and s in (r['来源'],'全部')]
   summary.append(dict(来源=s,权重=wt,分块=np.mean(list(metric(a,'分块').values())),全程=np.mean(list(metric(a,'全程').values())),分块P90=np.percentile([r['分块'] for r in a],90),变化P95=np.percentile([r['变化'] for r in a],95),最大变化=max(r['变化'] for r in a)))
   print(s,wt,*[round(q,5) for q in list(summary[-1].values())[2:]])
 table('短波开发.csv',summary);table('短波明细.csv',rows)
if __name__=='__main__':run()
~~~~~

## 早期/定型验证-01/tile_audit.py

原文 SHA-256 61b4b0be7dcc3c3e06b7140dcee0513d23a51f1482552d1253e5bf6941317788

~~~~~python
from common import *
from PIL import Image
import importlib.metadata
def test():
 results=[]
 for key,a in load(H/'rc4'/'aw3d30.json').items():
  f=W.parent/a['file'];assert f.parent.name=='aw3d30-v3.2' and W in f.parents
  check(f,a['sha256'])
  x,y=map(int,key.split(','))
  with Image.open(f) as im:
   tag=im.tag_v2;dx,dy,_=tag[33550];i,j,_,u,v,_=tag[33922]
   geo={k:z for k,o,n,z in zip(*[iter(tag[34735][4:])]*4) if o==0 and n==1}
   assert geo[2048]==4326 and geo[1025]==1 and im.size==(3600,3600)
   assert abs(u-i*dx-x)<1e-8 and abs(v+j*dy-y-1)<1e-8
   assert abs(dx-1/3600)<1.e-10 and abs(dy-1/3600)<1.e-10
   assert tag[339]==(2,) and tag[258]==(16,)
   grid=np.asarray(im);assert grid.dtype.kind=='i' and grid.min()>=-32768 and grid.max()<32768
   valid=grid!=a['nodata']
   results.append(dict(瓦片=key,文件=a['file'],sha256=a['sha256'],字节=f.stat().st_size,缺值像元=int((~valid).sum()),最低=int(grid[valid].min()),最高=int(grid[valid].max())))
 print('tiles',len(results),sum(t['字节'] for t in results),sum(t['缺值像元'] for t in results))
 table('主源135图幅.csv',results)
 print('python',sys.version.split()[0],{p:importlib.metadata.version(p) for p in ('numpy','scipy','pillow','lxml')})
if __name__=='__main__':test()
~~~~~
