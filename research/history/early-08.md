# 早期研究与原料接入 · 9

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/并行诊断-02/short_bias_agent/review354/frozen.py

同文位置 后期/short_bias_agent/review354/frozen.py

原文 SHA-256 f26004b3e450d92aa8f934e55522c88efd144bc363edfc35141d72cadf0d3019

~~~~~python
"""Check exported weights and split manifests only, with synthetic input profiles."""
from synth import *
def read(n):
    return json.loads((SRC/n).read_bytes())

def main():
    lockname='权重冻结354.json'
    native=read(lockname)
    assert sha(SRC/'训练登记354.json')==native['plan']
    assert sha(SRC/'训练记录354.csv')==native['log']
    assert len(native['files'])==30
    plan=read('训练登记354.json')
    for name,digest in plan['code'].items():
        assert sha(SRC/name)==digest
    assert plan['space']==sha(SRC/'空间冻结140.json')
    assert plan['seeds']==[4231,4321,4379] and plan['epochs']==48
    assert plan['base']==sha(SRC/'权重冻结224.json')
    assert plan['source']==sha(SRC/'原位取样224.json')
    assert sha(SRC/'权重冻结274.json')=='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
    base=read('权重冻结274.json')
    before=read('权重冻结224.json')
    spec=read('空间冻结140.json')
    skip=set(plan['skip'])
    assert len(skip)==13 and skip==set(read('原位取样224.json')['missing'])
    with (SRC/'训练记录354.csv').open(encoding='utf-8-sig')as f:
        traces={(int(r['j']),int(r['seed'])):r for r in csv.DictReader(f)}
    assert len(traces)==30
    ids=set()
    result=[]
    for j,split in enumerate(spec['splits'][:10]):
        assert split['area']=='full' and split['minimum_m']>5100
        train=[i for i in split['train']if i not in skip]
        test=split['test']
        assert not ids.intersection(test)
        ids.update(test)
        assert not {spec['rows'][i]['group']for i in train}.intersection(spec['rows'][i]['group']for i in test)
        for sd in plan['seeds']:
            name=f'相对组354Vs{sd}_{j}.json'
            old=f'级联274Rs{sd}_{j}.json'
            t0=f'原位224Ts{sd}_{j}.json'
            log=traces[j,sd]
            assert sha(SRC/name)==native['files'][name]==log['sha']
            assert sha(SRC/old)==base['files'][old]
            assert sha(SRC/t0)==before['files'][t0]
            a=read(name)
            b=read(old)
            t=read(t0)
            assert a['plan']==native['plan'] and a['seed']==sd and a['j']==j
            assert t['seed']==b['seed']==sd and t['j']==b['j']==j
            assert a['train']==train==b['train']==t['train'] and a['test']==b['test']==t['test']==test
            assert int(log['train'])==len(train) and int(log['test'])==len(test)
            assert a['mu']==b['mu'] and a['scale']==b['scale']
            assert len(a['loss'])==48 and np.isfinite(a['loss']).all()
            assert float(log['first'])==a['loss'][0] and float(log['last'])==a['loss'][-1]
            zz,mu,sdv=E.model63(a)
            prior=E.model63(b)
            first=zz[0][0]
            nul=np.flatnonzero(~np.any(first!=0.,axis=1))
            assert nul.tolist()==[177,178]
            assert np.count_nonzero(prior[0][0][0][177:179])==64
            d=0.;control=0.;reverse=0.;vertical=0.
            for n in [52,55,56,57,105,251]:
                q=synth(n,kind=1)
                q['y']=P.prior224(q['h'][0],'T')
                fwd,rev=E.features63(q)
                for x in (fwd,rev):
                    x=x.astype(float)
                    y=x.copy();y[:,177:179]=mu[177:179]
                    y0=x.copy();y0[:,177:179]=[1e5,-1e5]
                    for other in [y,y0]:
                        d=max(d,float(np.max(abs(E.forward59(x,zz,mu,sdv,'window')-E.forward59(other,zz,mu,sdv,'window')))))
                    control=max(control,float(np.max(abs(E.forward59(x,*prior,'window')-E.forward59(y,*prior,'window')))))
                def run(z,orientation=1):
                    p=q['p'][::orientation]
                    h=q['h'][:,::orientation]+z
                    y=q['y'][::orientation]+z
                    return E.correction63(p,h,y,q['km'],(zz,mu,sdv))[::orientation]-z
                calc=run(0.)
                reverse=max(reverse,float(np.max(abs(calc-run(0.,-1)))))
                vertical=max(vertical,float(np.max(abs(calc-run(-1450.)))))
                assert np.array_equal(calc[[0,-1]],q['h'][0,[0,-1]])
                assert E.tv(calc)<=E.tv(q['h'][0])+1.e-6
            assert d==0 and control>0 and reverse<1e-5 and vertical<1e-5
            result.append(dict(fold=j,seed=sd,ntrain=len(train),ntest=len(test)-len(skip.intersection(test)),
                           minimum_m=split['minimum_m'],mask_error=d,old_delta=control,
                           reversal=reverse,shift_difference=vertical,zero_rows=nul.tolist()))
    assert ids==set(range(1297)) and len(result)==30
    assert sum(q['ntest']for q in result)==3*1284
    for k in ['mask_error','old_delta','reversal','shift_difference','minimum_m']:
        print(k,min(q[k]for q in result),max(q[k]for q in result))
    write('frozen.json',dict(lock=sha(SRC/lockname),script=sha(HERE/'frozen.py'),synth=sha(HERE/'synth.py'),entries=result))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/review354/synth.py

同文位置 后期/short_bias_agent/review354/synth.py

原文 SHA-256 c87415711cc3f766a40db9cc7df90188ef5918135e2a6ed8b515fc98ded05d50

~~~~~python
"""Synthetic-only tests, NumPy. No historical scores or elevation labels."""
import ast,csv,sys,json,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
from types import SimpleNamespace
import numpy as np
HERE=Path(__file__).resolve().parent
SRC=HERE.parent.parent
sys.path.insert(0,str(SRC))
import engine63 as E
import plain224 as P
ROOT=Path('<local-path>')
COMMON=ROOT/'定型验证-01'/'common.py'
CURVE=ROOT/'1.5.0研究-01'/'curve15.py'

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def write(k,node):
    with (HERE/k).open('x',encoding='utf8')as f:json.dump(node,f,ensure_ascii=False,indent=2)

def tree(file):
    return ast.parse(file.read_bytes())

def func(file,name):
    node,=[x for x in tree(file).body if isinstance(x,ast.FunctionDef)and x.name==name]
    return node

def execute(nodes,env):
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<source>','exec'),env)

def arr(v,dtype=float):return np.asarray(v,dtype=dtype)
env=dict(np=np,Counter=Counter,defaultdict=defaultdict,math=math,E=E,t=SimpleNamespace(long=np.int64),arr=arr)
for module,names in [(SRC/'fit45.py',['flatten']),(SRC/'fit354.py',['tests354','export354']),
                     (SRC/'fit42.py',['trainset']),(COMMON,['pair','blocks']),(CURVE,['evaluate']),
                     (SRC/'grade142.py',['details142']),(SRC/'distance40.py',['arc','diagnostic'])]:
    execute([func(module,name)for name in names],env)
env['lib']=SimpleNamespace(pair=env['pair'],blocks=env['blocks'],evaluate=env['evaluate'],tv=P.half66)

def synth(n,shift=0.,kind=0):
    idx=np.arange(n,dtype=float)
    lon=44.+idx*.00021
    lat=-31.+np.cos(idx*.13)*.0006
    if kind==1:
        lon[2::11]=lon[1:-1:11]
        lat[2::11]=lat[1:-1:11]
    p=np.column_stack([lon,lat])
    base=1840.+9.7*np.cos(idx/4)+idx*.33
    h=np.stack([base]+[base+2.3*np.cos(.34*idx+j)for j in range(8)])+shift
    y=base+1.7*np.sin(idx/8)+shift
    return dict(p=p,h=h,y=y,km=.02*(n-1))

def channels():
    env['tests354']()
    look=np.r_[0:177,179:200]
    others=0.; key=0.; reverse=0.
    rows=[]
    for n in [52,53,54,55,56,57,101,126,129,131,132,413]:
        q=synth(n,kind=1)
        altered=synth(n,shift=-1450.,kind=1)
        assert np.array_equal(q['p'],altered['p'])
        before=E.features63(q);after=E.features63(altered)
        flipped=E.features63(dict(h=q['h'][:,::-1],y=q['y'][::-1],p=q['p'][::-1],km=q['km']))
        for j,(a,b)in enumerate(zip(before,after,strict=True)):
            s=q['h'][0,::1 if j==0 else -1]
            expected=[]
            for start in range(0,n-1,5):
                h=s[start:start+6];m=(h[1:]+h[:-1])/2
                expected.append([np.mean(np.arcsinh(m/500)),np.mean(np.tanh((m-1500.)/450))])
            assert a.shape==((n+3)//5,200)
            others=max(others,float(np.max(abs(a[:,look]-b[:,look]))))
            key=max(key,float(np.max(abs(a[:,177:179]-expected))))
            reverse=max(reverse,float(np.max(abs(a-flipped[1-j]))))
            assert np.min(np.max(abs(a-b),axis=0)[177:179])>.1
            rows.append(a)
    assert key<1.e-6 and reverse<1.e-6 and others<2.e-6
    return rows,dict(channel_abs=key,other_abs=others,reverse_abs=reverse)

def export(rows):
    rng=np.random.default_rng(35401)
    x=np.vstack(rows)
    counts=np.array([len(v)for v in rows])
    ids=np.repeat(np.arange(len(rows)),counts)
    parts=[list(range(d,len(rows),10))for d in range(10)]
    pack=(counts,ids,*[rng.normal(size=len(x))for _ in range(4)],parts)
    data=[dict(r=dict(group=str(i%5)))for i in range(len(rows))]
    tr=list(range(0,len(rows)-1))
    batches,mu,sd=env['trainset'](data,x,pack,tr)
    assert np.array_equal(mu,x[:sum(counts[:-1])].mean(axis=0,dtype=float))
    xbad=x.copy();xbad[ids==len(rows)-1]=1e6
    _,mu1,sd1=env['trainset'](data,xbad,pack,tr)
    assert np.array_equal(mu1,mu) and np.array_equal(sd,sd1)
    # Execute the exact training masking loop on NumPy-backed batches.
    loop,=[n for n in ast.walk(func(SRC/'fit354.py','main'))if isinstance(n,ast.For)and ast.unparse(n.target)=='batch']
    old=[b[0].copy()for b in batches]
    execute([loop],dict(b=batches))
    retain=np.r_[0:177,179:200]
    for before,b in zip(old,batches,strict=True):
        assert not np.count_nonzero(b[0][:,177:179])
        assert np.array_equal(before[:,retain],b[0][:,retain])
    co=[(rng.normal(size=(u,v))*.1,rng.normal(size=v)*.03)for u,v in [(200,32),(96,24),(24,2)]]
    raw=env['export354'](co,x,mu,sd)
    trimmed=E.model63(dict(model=raw,mu=mu,scale=sd))
    assert np.count_nonzero(co[0][0][177:179])==64
    maxerr=0.;contrast=0.;rawzero=0.
    for a in rows:
        original=a.astype(float)
        centered=original.copy();centered[:,177:179]=mu[177:179]
        bad=original.copy();bad[:,177:179]=0.
        removed=original.copy();removed[:,177:179]=[-100.,100.]
        output=E.forward59(original,*trimmed,'window')
        assert np.array_equal(output,E.forward59(removed,*trimmed,'window'))
        maxerr=max(maxerr,float(max(abs(output-E.forward59(centered,co,mu,sd,'window')).flat)))
        contrast=max(contrast,float(max(abs(output-E.forward59(original,co,mu,sd,'window')).flat)))
        rawzero=max(rawzero,float(max(abs(output-E.forward59(bad,co,mu,sd,'window')).flat)))
    assert maxerr<1e-10 and min(contrast,rawzero)>1e-3
    return dict(mask_error=maxerr,control_unmasked=contrast,counterexample_raw_zero=rawzero)

def metrics():
    worst=0.;diameter=0.;denom=0.
    for n in [51,52,55,74,75,76,77,124,126,127]:
        i=np.arange(n)
        z=np.sin(np.arange(2*n-1)*.008)*40
        z[1::2]+=np.sin(i[:-1]*.13)*2
        y=z[::2]+7.+np.where(i%7==0,12.,0)
        rec=dict(key='q',level='常规',group='synthetic',source='test')
        q=dict(z=z,km=.02*(n-1),y=y,truth=env['blocks'](z,50),r=rec,peaks={})
        d=env['diagnostic'](q,y,'fake')
        loc=env['details142'](y,q)
        # A mean offset and an odd-site-subsampled reference are both incorrect.
        offset=y-z[::2]
        mae=np.mean(abs(offset-np.median(offset)))
        denom=max(denom,abs(np.mean(abs(offset-offset.mean()))-mae))
        vals=[]
        for j in range(0,n-1,25):
            v=np.diff(y[j:j+26]);w=np.diff(z[2*j:2*j+51])
            vals.append(max(abs(sum(v[v>0])-sum(w[w>0])),abs(sum(v[v<0])-sum(w[w<0]))))
        worst=max(worst,abs(loc['profile']-mae),abs(d['block']-np.mean(vals)))
        diameter=max(diameter,abs(np.mean(vals)-np.mean(vals[:(n-1)//25])))
    assert worst<1.e-10 and denom>.1 and diameter>.1
    return dict(error=float(worst),err_if_mean=float(denom),err_if_drop_tail=float(diameter))

def aggregate():
    fn=func(SRC/'grade356.py','report')
    sloop,=[n for n in fn.body if isinstance(n,ast.For)and ast.unparse(n.iter)=='S141']
    start=next(j for j,n in enumerate(sloop.body)if ast.unparse(n).startswith('detail ='))
    stop=next(j for j,n in enumerate(sloop.body)if ast.unparse(n).startswith('local_ok ='))+1
    audit=func(SRC/'audit356.py','audit')
    aloop,=[n for n in ast.walk(audit)if isinstance(n,ast.For)and ast.unparse(n.iter).startswith("read('相对组判定")]
    u=next(j for j,n in enumerate(aloop.body)if ast.unparse(n).startswith('local ='))
    v=next(j for j,n in enumerate(aloop.body)if ast.unparse(n).startswith("assert int(s['local_pass']"))+1
    rows=[dict(group=g)for g in ['a','a','a','b','c','a','a','a']]
    masks={'常规':list(range(8)),'常规短':list(range(6))}
    # Line-weighted mean would favor model t. Equal merged-family weighting rejects it.
    cache={k:{i:dict(profile=z,block=z*2)for i,z in enumerate(values)}for k,values in [
            ('t',[0,0,0,12,100,0,0,0]),('d',[5,5,5,5,0,5,5,5])]}
    globalenv=dict(np=np,math=math,defaultdict=defaultdict,masks=masks,skip={4},spec=dict(rows=rows),cache=cache,t='t',d='d')
    execute(sloop.body[start:stop],globalenv)
    d=globalenv['detail']
    assert not globalenv['local_ok']
    for mask in masks:
        assert d[mask+'testedprofile']==6. and d[mask+'baseprofile']==5.
        assert d[mask+'testedblock']==12. and d[mask+'baseblock']==10.
    table={(idx,k):row for k,record in cache.items()for idx,row in record.items()}
    globalenv.update(tab=table,s=dict(d,local_pass=0))
    execute(aloop.body[u:v],globalenv)
    assert not globalenv['local']
    # Revised namespace remains a metadata mapping after the local gate.
    access=[n for n in ast.walk(audit)if isinstance(n,ast.Subscript)and ast.unparse(n)=="archive230['files'][k]"]
    assert len(access)==1
    globalenv['archive230']=dict(files={'JAXA':1,'NASA':2})
    for k,w in [('JAXA',1),('NASA',2)]:
        globalenv['k']=k
        assert eval(compile(ast.Expression(access[0]),'<audit>','eval'),globalenv)==w
        execute(aloop.body[u:v],globalenv)
    return d

def main():
    script=HERE/'synth.py'
    inputs=['设计354.md','fit354.py','forward355.py','grade356.py','audit356.py','engine63.py','fit42.py','fit45.py','distance40.py','grade142.py']
    rows,features=channels()
    report=dict(script=sha(script),inputs={k:sha(SRC/k)for k in inputs},features=features,
                export=export(rows),metrics=metrics(),group_test=aggregate())
    print(report['features'],report['export'],report['metrics'],report['group_test'])
    write('synth.json',report)
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/check357.py

同文位置 后期/short_bias_agent/spatial_shared/check357.py

原文 SHA-256 7482a90b2d1992d33c2eabde90227848c0f54696c0dac614a997b7b0a4a9ad07

~~~~~python
"""Secondary spot checks of edge multiplicity by direct enumeration, no model or survey."""
import hashlib,json,math
from pathlib import Path
from contextlib import ExitStack
from collections import defaultdict
from scipy.spatial import cKDTree
import numpy as np
OUT=Path(__file__).resolve().parent
P=OUT.parent.parent
A=Path('<local-path>')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_bytes())
def main():
    lock=OUT/'counts357.json'
    assert sha(lock)=='c64f1d8c731c48b1682d738611e551e251620f48b6141856f2b009e1d12d339e'
    record=read(lock)
    for k,v in record['files'].items():assert sha((OUT/k)if(OUT/k).exists()else(P/k))==v
    s=read(P/'空间冻结140.json')
    meta=s['rows'];skip=set(record['skip'])
    rng=np.random.default_rng(357001)
    tally=rep=0
    with ExitStack()as stack:
        def use(f):return stack.enter_context(np.load(f,allow_pickle=False))
        counts=use(OUT/'scores357.npz')
        assert len(counts.files)==4154
        books=[use(f)for f in [A/'development40.npz',A/'extra44.npz',A/'extra51.npz',P/'新增监督124.npz',P/'增补监督100.npz']]
        for j,split in enumerate(s['splits'][:10]):
            tr=[i for i in split['train']if i not in skip]
            assert tr==record['folds'][j]['train'] and not set(tr)&set(split['test'])
            by=defaultdict(list)
            points={};trees={}
            for i in tr:
                which=np.searchsorted([1223,1258,1297,1517],i,'right')
                p=books[which]['p'+str(i-[0,1223,1258,1297,1517][which])]
                assert hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()==record['geometry_sha256'][str(i)]
                lon,lat=np.radians(p).T
                points[i]=np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])*6371000.
                trees[i]=cKDTree(points[i]);by[meta[i]['group']].append(i)
            for i in tr:
                current=points[i]
                values=counts[f'{j}_{i}']
                assert len(values)==len(current)-1 and values.min()>=1 and values.dtype==np.uint16
                # One uniform random edge and a maximum-multiplicity edge per route and fold.
                chosen={int(rng.integers(0,len(values))),int(np.argmax(values))}
                for edge in chosen:
                    unique={i}
                    r=len(current)-27
                    a=13+(r%16)/2.
                    for middle in range(max(13,edge-7),min(len(current)-14,edge+8)+1):
                        if (middle-math.floor(a))%16 and (middle-math.ceil(a))%16:continue
                        v=current[middle-8:middle+9]
                        x=np.diff(v,axis=0).ravel()
                        for d in by[meta[i]['group']]:
                            if d in unique:continue
                            others=trees[d].query_ball_point(current[middle],r=15.)
                            for center in others:
                                if center<13 or center>len(points[d])-14:continue
                                for sign in [1,-1]:
                                    g=points[d][center-8:center+9][::sign]
                                    ds=np.linalg.norm(g-v,axis=1)
                                    if max(ds)>15 or np.count_nonzero(ds<=10)<9:continue
                                    y=np.diff(g,axis=0).ravel()
                                    if x@y<.8*max(1.e-12,np.linalg.norm(x)*np.linalg.norm(y)):continue
                                    u,z=sorted((meta[i]['km'],meta[d]['km']))
                                    if u>=.95*z and all(np.mean(trees[other].query(points[src])[0]<=20)>=.95 for src,other in [(i,d),(d,i)]):continue
                                    unique.add(d)
                    assert int(values[edge])==len(unique),(j,i,edge,values[edge],len(unique))
                    tally+=1;rep+=int(len(unique)>1)
    print(tally,rep)
    with (OUT/'check357.json').open('x',encoding='utf-8')as f:json.dump(dict(lock=sha(lock),script=sha(OUT/'check357.py'),verified_edges=tally,repeated=rep),f)

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/counts357.py

同文位置 后期/short_bias_agent/spatial_shared/counts357.py

原文 SHA-256 84006cf5792eb89e3d51713fe41f506977076508a4b3d5d7b5baddc0d4e98d14

~~~~~python
"""Fold-local geometry multiplicity for research 357. Only loads p arrays, never z or h."""
from match import (P,OUT,ARCH,archive,xyz,candidates,load,sha,write)
import numpy as np
import json,csv,hashlib
from collections import defaultdict
from contextlib import ExitStack

def group_edges(ids,geos,meta):
    pts={}
    for i in ids:
        a,b=archive(i)if i<1297 else ((3,i-1297)if i<1517 else(4,i-1517))
        points=geos[a]['p'+str(b)]
        assert points.ndim==2 and points.shape[1]==2 and np.isfinite(points).all()
        pts[i]=xyz(points)
    hits,discard=candidates(pts,meta,set(ids))if len(ids)>1 else([],0)
    # Within each query, union intervals from a single distinct donor before counting it.
    ranges=defaultdict(list)
    for mx,med,cos,i,k,d,l,sign in hits:
        assert i!=d and i in ids and d in ids and meta[i]['group']==meta[d]['group']
        assert 13<=k<=len(pts[i])-14 and 13<=l<=len(pts[d])-14
        ranges[i,d].append(k)
    tally={i:np.ones(len(pts[i])-1,dtype=np.uint16)for i in ids}
    for (i,d),pos in ranges.items():
        last=0
        for k in sorted(set(pos)):
            left=max(last,k-8)
            right=k+8
            if left<right:tally[i][left:right]+=1
            last=max(last,right)
    for i,m in tally.items():
        assert len(m)==len(pts[i])-1 and min(m)>=1 and max(m)<=len(ids)
    return tally,discard

def main():
    control=load(P/'权重冻结274.json')
    assert sha(P/'权重冻结274.json')=='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
    assert sha(P/'训练登记274.json')==control['plan']
    plan=load(P/'训练登记274.json')
    assert plan['space']==sha(P/'空间冻结140.json') and plan['source']==sha(P/'原位取样224.json')
    spec=load(P/'空间冻结140.json');meta=spec['rows']
    skip=set(load(P/'原位取样224.json')['missing'])
    assert len(skip)==13 and set(plan['skip'])==skip and len(meta)==1672
    files={p.name:sha(p) for p in [OUT/'counts357.py',OUT/'match.py',OUT/'plan.md',OUT/'train_coverage_plan.md',
              OUT/'train_coverage.csv',P/'空间冻结140.json',P/'训练登记274.json',P/'权重冻结274.json',P/'原位取样224.json']}
    seed_inputs=[]
    for j,r in enumerate(spec['splits'][:10]):
        # Authorize this fold's exact ids and exclude protected rows before opening any geometry.
        ids=[i for i in r['train']if i not in skip]
        assert len(set(ids))==len(ids) and set(ids).isdisjoint(skip) and set(ids).isdisjoint(r['test'])
        assert r['minimum_m']>5100 and r['area']=='full'
        assert {meta[i]['group']for i in ids}.isdisjoint(meta[i]['group']for i in r['test'])
        for s in [4231,4321,4379]:
            name=f'级联274Rs{s}_{j}.json'
            assert sha(P/name)==control['files'][name]
            doc=load(P/name)
            assert doc['train']==ids and doc['test']==r['test'] and doc['seed']==s and doc['j']==j
        seed_inputs.append(ids)
    assert len(seed_inputs)==10
    with (OUT/'train_coverage.csv').open(encoding='utf-8-sig')as h:
        checks={(int(r['fold']),r['stratum']):r for r in csv.DictReader(h)}
    data={};folds=[];fingerprints={}
    with ExitStack()as stack:
        geos=[stack.enter_context(np.load(p,allow_pickle=False))for p in [*ARCH,P/'新增监督124.npz',P/'增补监督100.npz']]
        for j,allowed in enumerate(seed_inputs):
            groups=defaultdict(list)
            for i in allowed:groups[meta[i]['group']].append(i)
            assert set(sum(list(groups.values()),[]))==set(allowed)
            out={};discard=0
            for family,ids in sorted(groups.items()):
                assert all(i in allowed and i not in skip and meta[i]['group']==family for i in ids)
                tally,count=group_edges(tuple(sorted(ids)),geos,meta)
                assert set(tally)==set(ids) and not set(tally).intersection(out)
                out.update(tally);discard+=count
            assert set(out)==set(allowed)
            for i,m in out.items():
                a,b=archive(i)if i<1297 else ((3,i-1297)if i<1517 else(4,i-1517))
                p=geos[a]['p'+str(b)]
                fp=hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()
                assert fingerprints.setdefault(str(i),fp)==fp and len(m)==len(p)-1
                data[f'{j}_{i}']=m
            for label in ['all','short']:
                ids=[i for i in allowed if label=='all' or meta[i]['km']<10]
                ref=checks[j,label]
                assert sum(len(out[i])for i in ids)==int(ref['edges'])
                assert sum(int((out[i]>=2).sum())for i in ids)==int(ref['shared'])
                assert sum(int((out[i]>=3).sum())for i in ids)==int(ref['three_or_more'])
                assert max(int(out[i].max())for i in ids)==int(ref['max_mult'])
                assert discard==int(ref['excluded_pairs'])
                w=np.asarray([1./len(groups[meta[i]['group']])for i in ids])
                w/=w.sum()
                change=[]
                for i in ids:
                    inv=1./out[i].astype(float)
                    change.append(abs(inv/inv.sum()-1./len(inv)).sum()/2.)
                assert abs(w@change-float(ref['change_tv']))<1.e-12
            folds.append(dict(j=j,train=allowed,groups=len(groups),minimum_m=spec['splits'][j]['minimum_m'],
                              edges=sum(map(len,out.values())),shared=sum(int((m>1).sum())for m in out.values()),
                              max_mult=max(int(m.max())for m in out.values())))
            print(j,len(allowed),folds[-1]['shared'],flush=True)
    filename=OUT/'scores357.npz'
    if not filename.exists():
        with filename.open('xb')as h:np.savez_compressed(h,**data)
    with np.load(filename,allow_pickle=False)as z:
        assert set(z.files)==set(data)
        for k,v in data.items():assert np.array_equal(v,z[k])
    files[filename.name]=sha(filename)
    lock=dict(version='1.0.0',space=plan['space'],skip=sorted(skip),dtype='uint16',format='j_i',
              counts='one plus distinct other training lines in the same family covering the forward edge, 320m window',
              rows=len(data),npoints=len(fingerprints),folds=folds,geometry_sha256=fingerprints,files=files)
    print('npz',files[filename.name],len(data),len(fingerprints))
    print('lock',write(OUT/'counts357.json',lock))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/crosscheck.py

同文位置 后期/short_bias_agent/spatial_shared/crosscheck.py

原文 SHA-256 771e5b889cff31b93d422c51a39628e27e4c3e00afb47b26756c578ee5536f76

~~~~~python
"""Independent checks on accepted pairs. No tuning or extra prediction."""
from pathlib import Path
import csv,json,hashlib,math
from collections import defaultdict,Counter
from contextlib import ExitStack
import numpy as np
from scipy.spatial import cKDTree

OUT=Path(__file__).resolve().parent
P=OUT.parent.parent
ARCH=Path('<local-path>')
LOCK='f2e8c6d8ac03189ed65347de3fe33fef88b545cd97147264873daba3dc46cd9a'
def sha(f):
    with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def read(name):
    with (OUT/name).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def jsonread(k):return json.loads(k.read_bytes())
def check_geometry(pair,pt):
    stored=defaultdict(list);distances=defaultdict(list)
    min_dist=float('inf')
    worst=0.
    for row in pair:
        i,j,k,l,c,r=map(int,[row[f]for f in ['qi','di','qp','dp','cp','direction']])
        assert i!=j and r in (-1,1)
        x=pt[i][k-8:k+9];y=pt[j][l-8:l+9][::r]
        d=np.linalg.norm(x-y,axis=1)
        a=np.diff(x,axis=0).flatten();b=np.diff(y,axis=0).flatten()
        co=a@b/np.linalg.norm(a)/np.linalg.norm(b)
        w=np.linalg.norm(x[8]-pt[j][c])
        assert d.max()<=15.00001 and sorted(d)[8]<=10.00001 and co>=.799999 and w>=899.999
        worst=max(worst,abs(d.max()-float(row['max_m'])),abs(sorted(d)[8]-float(row['median_m'])),abs(co-float(row['cosine'])))
        stored[row['tag'],row['family']].extend([x[8],pt[j][c]])
        distances[row['tag']].append([d.max(),sorted(d)[8],w,float(row['feature_distance'])])
    for pts in stored.values():
        near=cKDTree(pts).query(pts,k=2)[0][:,1]
        min_dist=min(min_dist,float(np.min(near)))
    assert min_dist>=380-1.e-6 and worst<1.e-6
    return dict(min_spacing_m=min_dist,max_geometry_error=worst,
        median={k:list(np.median(v,axis=0))for k,v in distances.items()})
def main():
    assert sha(OUT/'results.json')==LOCK
    result=jsonread(OUT/'results.json')
    for k,v in result['files'].items():assert sha((OUT if (OUT/k).exists()else P)/k)==v
    assert sha(OUT/'locked.json')==result['lock']
    geom=jsonread(OUT/'locked.json')
    assert sha(OUT/'pairs.csv')==geom['files']['pairs.csv']
    pair=read('pairs.csv');vals=read('estimates.csv')
    key=lambda q:tuple(q[k]for k in ['tag','qi','qp','di','dp','cp'])
    ps={key(r):r for r in pair};vs={key(r):r for r in vals}
    assert ps.keys()==vs.keys() and len(pair)==len(ps)==len(vals)
    spec=jsonread(P/'空间冻结140.json')
    groups=[r['group']for r in spec['rows']]
    skip=set(jsonread(P/'原位取样224.json')['missing'])
    requested=defaultdict(set);points={};calc={}
    for r in pair:
        i,j=int(r['qi']),int(r['di'])
        assert groups[i]==groups[j]==r['family']
        requested[i].add(int(r['qp']));requested[j].update((int(r['dp']),int(r['cp'])))
        for a,k in [(i,'fold_query'),(j,'fold_donor')]:
            split=spec['splits'][int(r[k])]
            assert a in split['test']and not set((i,j)).intersection(split['train'])
    assert set(requested).isdisjoint(skip)
    with ExitStack()as stack:
        def use(f):return stack.enter_context(np.load(f,allow_pickle=False))
        geo=[use(ARCH/n)for n in ('development40.npz','extra44.npz','extra51.npz')]
        for j,sp in enumerate(spec['splits'][:10]):
            pack=[use(P/f'JAXA{k}_{j}.npz')for k in ('级联剖面275','增域组剖面342')]
            for i in set(sp['test']).intersection(requested):
                idx=max(k for k,z in enumerate((0,1223,1258))if i>=z)
                pos=str(i-[0,1223,1258][idx])
                p=geo[idx]['p'+pos];gold=geo[idx]['z'+pos]
                la,lo=np.radians(p[:,::-1]).T
                points[i]=6371000.*np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],axis=1)
                assert len(gold)==2*len(p)-1
                km=spec['rows'][i]['km']
                for role,block in zip(['274R','341E'],pack,strict=True):
                    for seed,y in zip((4231,4321,4379),block[str(i)],strict=True):
                        tag=f'{role}_{seed}'
                        total=(abs(np.diff(y)).sum()-abs(np.diff(gold)).sum())/(2*km)
                        for k in requested[i]:
                            assert 13<=k<=len(y)-14
                            dist=km*16/(len(y)-1)
                            q=math.fsum(abs(np.diff(y[k-8:k+9])))
                            v=math.fsum(abs(np.diff(gold[2*k-16:2*k+17])))
                            calc[i,k,tag]=(q-v)/(2*dist)-total
    measures=check_geometry(pair,points)
    peak=0.;score=defaultdict(list)
    for k,r in ps.items():
        i,p,j,d,c=map(int,k[1:])
        for model in ['274R','341E']:
            for seed in [4231,4321,4379]:
                tag=f'{model}_{seed}'
                a,b,n=[calc[u,v,tag]for u,v in [(i,p),(j,d),(j,c)]]
                for col,val in zip('qpc',[a,b,n]):
                    peak=max(peak,abs(float(vs[k][tag+'_'+col])-val))
                def sign(z):return .5 if z==0 else float(z>0)
                score[k[0],model,str(seed),r['family']].append([sign(a*b),sign(a*n),abs(a-b),abs(a-n)])
    assert peak<1e-7
    gap=0.
    summary=read('summary.csv')
    for r in summary:
        if r['view']!='main':continue
        stats=[np.mean(v,axis=0)for k,v in score.items()if k[:3]==(r['tag'],r['model'],r['seed'])]
        assert len(stats)==int(r['families'])
        for v,k in zip(np.mean(stats,axis=0),['agree','negative_agree','abs_diff','negative_diff'],strict=True):
            gap=max(gap,abs(v-float(r[k])))
    assert gap<1.e-7
    checks=dict(files=LOCK,script=sha(OUT/'crosscheck.py'),peak=peak,summary_gap=gap,matched=len(ps),**measures)
    print(checks)
    with (OUT/'audit.json').open('x',encoding='utf8')as h:json.dump(checks,h,indent=2)
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/match.py

同文位置 后期/short_bias_agent/spatial_shared/match.py

原文 SHA-256 5a406e590dcf7c2e8a974a18951d23d648a55c441aab9feab68c7640bcf463d7

~~~~~python
"""Match geographical repeats and unrelated sections without reading survey or outcomes."""
from pathlib import Path
import hashlib,json,csv,time
from contextlib import ExitStack
from collections import defaultdict
from itertools import product
import numpy as np
from scipy.spatial import cKDTree
OUT=Path(__file__).resolve().parent
P=OUT.parent.parent
A=Path('<local-path>')
ARCH=[A/n for n in ('development40.npz','extra44.npz','extra51.npz')]
META=[A/n for n in ('样本40.json','新增样本44.json','新增样本51.json')]
STRATA=['regular','short','hard','hard_short']
SEEDS=[4231,4321,4379]
BINS=list(product([-1,0,1],repeat=3))
def load(f):return json.loads(f.read_bytes())
def sha(f):
    with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def write(f,d):
    if f.suffix=='.csv':
        with f.open('x',encoding='utf-8-sig',newline='')as h:
            w=csv.DictWriter(h,fieldnames=list(d[0]))
            w.writeheader();w.writerows(d)
    else:
        with f.open('x',encoding='utf8')as h:json.dump(d,h,ensure_ascii=False,indent=2)
    return sha(f)
def archive(i):
    assert 0<=i<1297
    return (0,i)if i<1223 else (1,i-1223)if i<1258 else (2,i-1258)
def xyz(p):
    lon,lat=np.deg2rad(p).T
    return 6371000.*np.column_stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)))
def centers(n,step):
    excess=n-1-26
    if excess<0:return np.zeros(0,dtype=int)
    w=np.arange(13+(excess%step)//2,n-13,step)
    return np.union1d(w,n-1-w)
def roster():
    spec=load(P/'空间冻结140.json')
    skip=set(load(P/'原位取样224.json')['missing'])
    meta=sum([load(p)['rows']for p in META],[])
    assert len(meta)==1297 and len(skip)==13
    groups=[x['group']for x in spec['rows']]
    folds={};seen=set();trained=set()
    for k,r in enumerate(spec['splits'][:10]):
        assert r['minimum_m']>5100.
        a={groups[i]for i in r['train']}
        assert not a.intersection(groups[i]for i in r['test'])
        assert not seen.intersection(r['test'])
        for i in r['test']:folds[i]=k
        seen.update(r['test']);trained.update(a)
    large=set(groups)-trained
    assert len(large)==2 and seen==set(range(1297))
    hard=set(spec['splits'][16]['test']);assert len(hard)==87
    for i,x in enumerate(meta):
        v=spec['rows'][i]
        assert x['key']==v['key']and abs(x['km']-v['km'])<1.e-6
        x.update(i=i,merged=groups[i],fold=folds[i],large=int(groups[i]in large))
    strata={'regular':{i for i,r in enumerate(meta) if r['level']=='常规'},'hard':hard}
    strata.update(short={i for i in strata['regular']if meta[i]['km']<10},
                  hard_short={i for i in hard if meta[i]['km']<10})
    assert [len(strata[t])for t in STRATA]==[787,311,87,59]
    return meta,skip,strata
def near_copy(a,b):
    def inside(x,y):
        return (cKDTree(y).query(x,distance_upper_bound=20.0000001)[0]<=20).mean()>=.95
    return inside(a,b)and inside(b,a)
def candidates(pts,meta,query):
    ids=sorted(pts)
    x=np.vstack([pts[i]for i in ids])
    sizes=[len(pts[i])for i in ids]
    index=np.repeat(ids,sizes)
    offset=np.arange(len(x))-np.repeat(np.r_[0,np.cumsum(sizes)[:-1]],sizes)
    q=np.concatenate([centers(len(pts[i]),16)+off for i,off in zip(ids,np.r_[0,np.cumsum(sizes)[:-1]])if i in query])
    nn=cKDTree(x)
    near=nn.query_ball_point(x[q],15.)
    rows=np.repeat(q,[len(t)for t in near])
    cols=np.concatenate(near)
    ok=(index[cols]!=index[rows])&(offset[cols]>=13)&(offset[cols]<=np.asarray(sizes).repeat(sizes)[cols]-14)
    rows,cols=rows[ok],cols[ok]
    kept={};copies={}
    for j in range(0,len(rows),4096):
        r=rows[j:j+4096];c=cols[j:j+4096]
        u=x[r[:,None]+np.arange(-8,9)]
        du=np.diff(u,axis=1)
        for sign in [1,-1]:
            v=x[c[:,None]+np.arange(-8,9)*sign]
            dv=np.diff(v,axis=1)
            dist=np.linalg.norm(u-v,axis=2)
            peak=dist.max(1);median=np.median(dist,axis=1)
            num=(du*dv).sum((1,2))
            den=np.sqrt((du*du).sum((1,2))*(dv*dv).sum((1,2)))
            cosine=num/np.maximum(1e-12,den)
            for k in np.flatnonzero((peak<=15)&(median<=10)&(cosine>=.8)):
                qi,di=int(index[r[k]]),int(index[c[k]])
                qp,dp=int(offset[r[k]]),int(offset[c[k]])
                pair=tuple(sorted((qi,di)))
                if pair not in copies:
                    a,b=sorted((meta[qi]['km'],meta[di]['km']))
                    copies[pair]=bool(a>=.95*b and near_copy(pts[qi],pts[di]))
                if copies[pair]:continue
                key=(qi,qp,di)
                value=(float(peak[k]),float(median[k]),float(-cosine[k]),qi,qp,di,dp,-sign)
                if key not in kept or value<kept[key]:kept[key]=value
    return sorted(kept.values()),sum(copies.values())
def features(h,x,idx):
    n=idx[:,None]+np.arange(-8,9)
    direct=h[0,n]
    smooth=np.convolve(h[0],[1/9,2/9,3/9,2/9,1/9],'same')[n]
    side=np.sqrt(((h[5,n]-h[6,n])**2+(h[7,n]-h[8,n])**2).mean(1))
    chord=np.linalg.norm(x[idx+8]-x[idx-8],axis=1)
    return np.column_stack((np.arcsinh(np.abs(np.diff(direct)).sum(1)/10),
      np.arcsinh(np.abs(np.diff(smooth)).sum(1)/10),np.arcsinh((direct[:,-1]-direct[:,0])/15),
      np.arcsinh(side/15),direct.mean(1)/300,chord/160))
class Used:
    def __init__(self):self.bins=defaultdict(list)
    def free(self,pt):
        i,j,k=np.floor(pt/380).astype(int)
        for a,b,c in BINS:
            for y in self.bins.get((i+a,j+b,k+c),()):
                if np.sum((y-pt)**2)<380**2:return False
        return True
    def add(self,pt):self.bins[tuple(np.floor(pt/380).astype(int))].append(pt)
def pick(meta,pts,selected,cohorts,candidates,raw):
    # Common donor orientation changes the sign of feature 3 in both vectors,
    # so the Euclidean feature distance is invariant to their shared reversal.
    caches={};match={};used={t:Used()for t in STRATA}
    chosen=[];coverage=[]
    for peak,med,neg,qi,qp,di,dp,direction in candidates:
        anchor=pts[qi][qp]
        labels=[t for t in STRATA if qi in cohorts[t]]
        for t in labels:selected[t]['geometry'].add(qi)
        if di not in caches:
            pos=centers(len(pts[di]),4)
            h=raw[str(di)]
            caches[di]=(pos,h,features(h,pts[di],pos))
        poss,h,control=caches[di]
        if (di,dp)not in match:
            same=features(h,pts[di],np.array([dp]))[0]
            dis=np.linalg.norm(control-same,axis=1)
            ix=np.flatnonzero(dis<=1.5)
            match[di,dp]=(ix[np.argsort(dis[ix],kind='stable')],dis)
        options,dist=match[di,dp]
        far=np.sum((pts[di][poss[options]]-anchor)**2,axis=1)>=900**2
        options=options[far]
        if not len(options):continue
        for tag in labels:
            selected[tag]['control'].add(qi)
            occupied=used[tag]
            if not occupied.free(anchor):continue
            k=next((a for a in options if occupied.free(pts[di][poss[a]])),None)
            if k is None:continue
            cp=int(poss[k]); negcenter=pts[di][cp]
            selected[tag]['accepted'].add(qi)
            occupied.add(anchor);occupied.add(negcenter)
            chosen.append(dict(tag=tag,family=meta[qi]['merged'],large=meta[qi]['large'],
               qi=qi,qp=qp,di=di,dp=dp,cp=cp,direction=-direction,median_m=med,max_m=peak,
               cosine=-neg,fold_query=meta[qi]['fold'],fold_donor=meta[di]['fold'],
               negative_m=float(np.linalg.norm(anchor-negcenter)),feature_distance=float(dist[k])))
    return chosen

def main():
    tick=time.perf_counter()
    meta,skip,cohorts=roster()
    files={k.name:sha(k)for k in (*META,OUT/'plan.md',OUT/'match.py',P/'空间冻结140.json',P/'原位取样224.json')}
    # The npz files are only indexed for p{j}; no reference z{j} is selected here.
    checks=load(A/'研究清单69.json')
    for k in ARCH:files[k.name]=checks[k.name]
    files['原位九列224.npz']=sha(P/'原位九列224.npz')
    assert files['原位九列224.npz']==load(P/'原位取样224.json')['files']['原位九列224.npz']
    query=(cohorts['regular']|cohorts['hard'])-skip
    fam=defaultdict(list)
    for i in set(range(1297))-skip:fam[meta[i]['merged']].append(i)
    selected={t:{name:set()for name in ['geometry','control','accepted']}for t in STRATA}
    copies=0;rows=[];nc=0
    with ExitStack()as stack:
        def reader(f):return stack.enter_context(np.load(f,allow_pickle=False))
        geo=[reader(f)for f in ARCH];raw=reader(P/'原位九列224.npz')
        for name,ids in sorted(fam.items(),key=lambda v:-len(v[1])):
            if len(ids)<2 or not set(ids).intersection(query):continue
            pts={}
            for i in ids:
                a,b=archive(i)
                pts[i]=xyz(geo[a]['p'+str(b)])
            pairs,dups=candidates(pts,meta,query)
            nc+=len(pairs);copies+=dups
            rows.extend(pick(meta,pts,selected,cohorts,pairs,raw))
            if len(ids)>25:print(len(ids),len(pairs),dups,len(rows),round(time.perf_counter()-tick,1),flush=True)
    summary=[]
    for name in STRATA:
        vals=[r for r in rows if r['tag']==name]
        state=dict(name=name,total=len(cohorts[name]),available=len(cohorts[name]-skip),segments=len(vals))
        for score,ix in selected[name].items():
            state[score+'_queries']=len(ix)
            state[score+'_families']=len({meta[i]['merged']for i in ix})
        summary.append(state);print(state)
    files['pairs.csv']=write(OUT/'pairs.csv',rows)
    files['coverage.csv']=write(OUT/'coverage.csv',summary)
    print(write(OUT/'locked.json',dict(files=files,near_duplicates=copies,positive_candidates=nc)))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/score.py

同文位置 后期/short_bias_agent/spatial_shared/score.py

原文 SHA-256 8d9336eab915972bb475960ddc1a13dcd9b944f16e1730afc8e93964716162f0

~~~~~python
"""Frozen correspondence evaluation. No predictor, no cross-route correction."""
from match import *
LOCK='cec304a85227437eb5abd5eaa12fedbf1a3b13d14cff1ea878c7edb71232dec4'
MODELS=['274R','341E']
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def pairset():
    assert sha(OUT/'locked.json')==LOCK
    pins=load(OUT/'locked.json')['files']
    for f in [OUT/'match.py',OUT/'plan.md',OUT/'pairs.csv',OUT/'coverage.csv',*ARCH,*META,P/'原位九列224.npz',P/'空间冻结140.json',P/'原位取样224.json']:
        assert sha(f)==pins[f.name],f
    q=read(OUT/'pairs.csv')
    for row in q:
        for k in ['qi','di','qp','dp','cp','direction','large','fold_query','fold_donor']:row[k]=int(row[k])
        for k in ['median_m','max_m','cosine','negative_m','feature_distance']:row[k]=float(row[k])
    return q

def prepare(pair,meta,skip,cohorts):
    ids={r[x]for r in pair for x in ['qi','di']}
    assert ids.isdisjoint(skip)
    spec=load(P/'空间冻结140.json')
    spots=defaultdict(set)
    for r in pair:
        assert r['qi']!=r['di'] and r['qi']in cohorts[r['tag']]
        assert r['family']==meta[r['qi']]['merged']==meta[r['di']]['merged']
        assert r['negative_m']>=900 and r['feature_distance']<=1.5
        assert r['max_m']<=15 and r['median_m']<=10 and r['cosine']>=.8
        for label in ['fold_query','fold_donor']:
            train=set(spec['splits'][r[label]]['train'])
            assert not train.intersection([r['qi'],r['di']])
        spots[r['qi']].add(r['qp'])
        spots[r['di']].update([r['dp'],r['cp']])
    old=load(OUT.parent/'locked.json')['files']
    refs=[]
    for path in ['JAXA级联逐线276.csv','JAXA增域组逐线343.csv']:
        refs.append({(int(a['i']),int(a['method'][-4:])):a for a in read(P/path)})
    results={};files={}
    with ExitStack()as stack:
        def open_npz(f):return stack.enter_context(np.load(f,allow_pickle=False))
        raw=[open_npz(f)for f in ARCH]
        for j,sp in enumerate(spec['splits'][:10]):
            paths=[P/f'JAXA{s}_{j}.npz'for s in ['级联剖面275','增域组剖面342']]
            for f in paths:
                files[f.name]=sha(f);assert files[f.name]==old[f.name]
            models=[open_npz(f)for f in paths]
            for i in sorted(ids.intersection(sp['test'])):
                assert i not in {k[0] for k in results}
                assert meta[i]['fold']==j
                km=meta[i]['km']
                a,b=archive(i)
                gold=raw[a]['z'+str(b)]
                profiles=np.stack([x[str(i)]for x in models])
                n=profiles.shape[-1]-1
                assert profiles.shape==(2,3,n+1)and len(gold)==2*n+1
                g=.5*abs(np.diff(gold)).reshape(n,2).sum(1)
                v=.5*abs(np.diff(profiles,axis=2))
                d=v-g[None,None,:]
                overall=d.sum(2)/km
                for m,tab in enumerate(refs):
                    for k,s in enumerate(SEEDS):
                        row=tab[i,s]
                        assert row['key']==meta[i]['key']and int(row['split'])==j
                        assert abs(.5*(float(row['up'])+float(row['down']))-v[m,k].sum())<1e-6
                        assert abs(.5*(float(row['gold_up'])+float(row['gold_down']))-g.sum())<1e-6
                length=km*16/n
                for pos in sorted(spots[i]):
                    assert pos>=13 and pos+13<=n
                    e=d[:,:,pos-8:pos+8].sum(2)/length
                    results[i,pos]=(e-overall,e,length)
    assert len(results)==sum(map(len,spots.values()))
    return results,files
def aggregate(query,other,control,fams):
    match=.5*(1+np.sign(query)*np.sign(other))
    mismatch=.5*(1+np.sign(query)*np.sign(control))
    dist1=abs(query-other);dist2=abs(query-control)
    raw=np.stack((match,mismatch,match-mismatch,dist1,dist2,dist2-dist1),axis=-1)
    # Simultaneous paired family resampling for all versions and seeds.
    keys,ix,cnt=np.unique(fams,return_inverse=True,return_counts=True)
    f=len(keys)
    arr=np.zeros((f,2,3,6));np.add.at(arr,ix,raw/cnt[ix,None,None,None])
    mean=arr.mean(axis=0)
    draws=np.random.default_rng(140354).multinomial(f,np.ones(f)/f,size=4096)
    boot=(draws@arr.reshape(f,-1)/f).reshape(4096,2,3,6)
    lo,hi=np.quantile(boot,[.025,.975],axis=0)
    out=[]
    for j,name in enumerate(MODELS):
        for k,seed in enumerate(SEEDS):
            a,b,gain,u,v,impr=mean[j,k]
            assert abs(gain-a+b)<1e-10 and abs(impr-v+u)<1e-10
            out.append(dict(model=name,seed=seed,pairs=len(query),families=f,
                agree=a,negative_agree=b,delta=gain,delta_lo=lo[j,k,2],delta_hi=hi[j,k,2],
                abs_diff=u,negative_diff=v,saved=impr,saved_lo=lo[j,k,5],saved_hi=hi[j,k,5]))
    return out

def main():
    pairs=pairset()
    meta,skip,cohorts=roster()
    results,files=prepare(pairs,meta,skip,cohorts)
    files['score.py']=sha(OUT/'score.py')
    for f in ['JAXA级联逐线276.csv','JAXA增域组逐线343.csv']:files[f]=sha(P/f)
    values=[];report=[];decisions=[]
    for tag in STRATA:
        rows=[r for r in pairs if r['tag']==tag]
        fam=np.array([r['family']for r in rows])
        def select(key,pos,j):return np.stack([results[r[key],r[pos]][j]for r in rows])
        q=select('qi','qp',0);p=select('di','dp',0);c=select('di','cp',0)
        for i,r in enumerate(rows):
            trace=dict(tag=tag,qi=r['qi'],qp=r['qp'],di=r['di'],dp=r['dp'],cp=r['cp'],
                       query_km=results[r['qi'],r['qp']][2],donor_km=results[r['di'],r['dp']][2])
            for m,name in enumerate(MODELS):
                for k,seed in enumerate(SEEDS):
                    for label,arr in [('q',q),('p',p),('c',c)]:trace[f'{name}_{seed}_{label}']=float(arr[i,m,k])
            values.append(trace)
        by={}
        for title,mask in [('main',lambda r:True),('forward',lambda r:r['direction']==1),
             ('reverse',lambda r:r['direction']==-1),('same_fold',lambda r:r['fold_query']==r['fold_donor']),
             ('different_fold',lambda r:r['fold_query']!=r['fold_donor']),
             ('offset_gt_1m',lambda r:r['median_m']>1),('outside_big',lambda r:not r['large']),('uncentered',lambda r:True)]:
            keep=np.array([mask(r)for r in rows])
            if not np.any(keep):continue
            if title!='uncentered':a,b,d=q,p,c
            else:a,b,d=select('qi','qp',1),select('di','dp',1),select('di','cp',1)
            by[title]=aggregate(a[keep],b[keep],d[keep],fam[keep])
            for diag in by[title]:
                report.append(dict(tag=tag,view=title,**diag))
        strong=all(r['families']>=10 and r['pairs']>=30 and r['delta']>=.10 and r['delta_lo']>0 and r['saved_lo']>0 for r in by['main'])
        stable='outside_big'in by and all(r['delta']>0 and r['saved']>0 for r in by['outside_big'])
        decision=dict(tag=tag,primary=tag=='regular',enough=by['main'][0]['families']>=10 and len(rows)>=30,evidence=bool(strong),outside=bool(stable))
        decisions.append(decision);print(decision)
        for key in ['agree','negative_agree','delta','delta_lo','abs_diff','negative_diff','saved_lo']:
            nums=[v[key]for v in by['main']]
            print(key,round(min(nums),4),round(max(nums),4))
    files['estimates.csv']=write(OUT/'estimates.csv',values)
    files['summary.csv']=write(OUT/'summary.csv',report)
    print(write(OUT/'results.json',dict(lock=LOCK,decisions=decisions,files=files)))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/short_bias_agent/spatial_shared/train_coverage.py

同文位置 后期/short_bias_agent/spatial_shared/train_coverage.py

原文 SHA-256 e0939ef52063d4cbabcc7568ac797434bb797dcf04b30a5935c7348b05087e48

~~~~~python
"""Count distinct within-fold, within-family potential duplicate supervision. Geometry only."""
from match import *
def one_group(ids,meta,geos):
    pts={}
    for i in ids:
        a,b=archive(i) if i<1297 else ((3,i-1297) if i<1517 else (4,i-1517))
        pts[i]=xyz(geos[a]['p'+str(b)])
    probes,discard=(candidates(pts,meta,set(ids))if len(ids)>1 else ([],0))
    hits=defaultdict(lambda:defaultdict(list))
    for peak,med,ncos,i,center,j,donor,direction in probes:
        hits[i][j].append(center)
    out={}
    for i in ids:
        n=len(pts[i])-1
        m=np.ones(n,np.int32)
        for j,windows in hits[i].items():
            diff=np.zeros(n+1,dtype=np.int32)
            ix=np.asarray(windows)
            np.add.at(diff,ix-8,1);np.add.at(diff,ix+8,-1)
            m+=diff.cumsum()[:-1]>0
        q=(1/m);q=q/q.sum()
        assert abs(q.sum()-1)<1e-8 and np.all(q>0)
        out[i]=dict(n=n,repeated=int((m>=2).sum()),count3=int((m>=3).sum()),max_mult=int(m.max()),
                    fraction=float((m>=2).mean()),local_change=float(abs(q-1/n).sum()/2))
    return out,discard
def main():
    spec=load(P/'空间冻结140.json')
    skip=set(load(P/'原位取样224.json')['missing'])
    plan=load(P/'训练登记274.json')
    old=load(P/'权重冻结274.json')
    assert sha(P/'权重冻结274.json')=='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
    assert sha(P/'训练登记274.json')==old['plan']
    assert plan['space']==sha(P/'空间冻结140.json') and set(plan['skip'])==skip
    meta=spec['rows'];records=[];cache={}
    with ExitStack()as stack:
        geos=[stack.enter_context(np.load(f,allow_pickle=False))for f in [*ARCH,P/'新增监督124.npz',P/'增补监督100.npz']]
        for j,r in enumerate(spec['splits'][:10]):
            tr=[i for i in r['train']if i not in skip]
            assert r['minimum_m']>5100 and not set(tr).intersection(r['test'])
            for s in SEEDS:
                name=f'级联274Rs{s}_{j}.json'
                assert sha(P/name)==old['files'][name]
                assert load(P/name)['train']==tr
            fam=defaultdict(list)
            for i in tr:fam[meta[i]['group']].append(i)
            assert not set(fam).intersection(meta[i]['group']for i in r['test'])
            routes={};discard=0
            for family,ix in fam.items():
                key=tuple(sorted(ix))
                if key not in cache:cache[key]=one_group(key,meta,geos)
                d,dups=cache[key]
                assert set(d)==set(ix)
                routes.update(d);discard+=dups
            assert set(routes)==set(tr)
            for strat in ['all','short']:
                ids=[i for i in tr if strat=='all'or meta[i]['km']<10]
                # Preserve each original route's training mass when conditioning on short.
                w=np.array([1/len(fam[meta[i]['group']])for i in ids])
                w/=w.sum()
                active=[i for i in ids if routes[i]['repeated']>0]
                all_edges=sum(routes[i]['n']for i in ids)
                shared=sum(routes[i]['repeated']for i in ids)
                r=dict(fold=j,stratum=strat,train=len(ids),groups=len({meta[i]['group']for i in ids}),
                       touched=len(active),touched_families=len({meta[i]['group']for i in active}),
                       edges=all_edges,shared=shared,edge_share=shared/all_edges,
                       three_or_more=sum(routes[i]['count3']for i in ids),max_mult=max(routes[i]['max_mult']for i in ids),
                       weighted_share=w@np.array([routes[i]['fraction']for i in ids]),
                       change_tv=w@np.array([routes[i]['local_change']for i in ids]),excluded_pairs=discard)
                records.append(r)
    for strat in ['all','short']:
        for col in ['train','groups','touched','touched_families','edge_share','weighted_share','change_tv','max_mult','excluded_pairs']:
            a=[q[col]for q in records if q['stratum']==strat]
            print(strat,col,min(a),max(a))
    f=OUT/'train_coverage.csv';digest=write(f,records)
    inp={f.name:sha(f)for f in [OUT/'train_coverage_plan.md',OUT/'train_coverage.py',OUT/'match.py',P/'权重冻结274.json',P/'空间冻结140.json']}
    print(write(OUT/'train_checked.json',dict(files=inp,summary=digest,groups_cached=len(cache))))

if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-02/terrain_net_agent/registration_signal/audit_signal.py

同文位置 后期/terrain_net_agent/registration_signal/audit_signal.py

原文 SHA-256 3975812954fa326ec6c6fdafc59aca0eb15b3325ccf9d05a978e92ec868c40a8

~~~~~python
"""Independent cell membership, SVD fits and direct windows for short panels."""
from collections import defaultdict
from pathlib import Path
import sys, json
import numpy as np
from scipy.spatial.distance import cdist
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from audit import read_refs, route_data
from probe import digest
from signal_probe import save

PIN = "b2bc1562666621738aa66cdd697aaa6da42b20d809ffba4a61d95a686a248cc3"


def solve(x,y):
    x,y = x-x.mean(0),y-y.mean(0)
    u,d,v = np.linalg.svd(x,full_matrices=False)
    use = d>max(d[0]*1e-6,1.e-8)
    d = d[use]
    b = d[:,None]*(u[:,use].T@y)
    out = np.zeros((2,3))
    for seed in range(3):
        def point(lam):
            return v[use].T@(b[:,seed]/(d*d+lam))
        def residual(lam):
            return np.linalg.norm(point(lam))-10
        lam = brentq(residual,0.,np.linalg.norm(b[:,seed])+1,xtol=1e-15) if residual(0)>0 else 0
        out[:,seed] = point(lam)
    return out


def audit(p,h,z,y,km):
    lon,lat = np.radians(p.T)
    cart = 6371000*np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
    cells = defaultdict(list)
    dist = cdist(cart,cart)
    for j,idx in enumerate(np.floor(cart/1000).astype(int)):
        cells[tuple(idx)].append(j)
    # Odd extension of the centre and symmetric extension of the gradients.
    a = h[0]
    tail = np.r_[2*a[0]-a[2:0:-1],a,2*a[-1]-a[-2:-4:-1]]
    x = np.column_stack((h[1]-h[2],h[3]-h[4]))/30
    x = np.vstack((x[1::-1],x,x[-1:-3:-1]))
    w = np.array([1,2,3,2,1])/9
    g = np.lib.stride_tricks.sliding_window_view(x,5,axis=0) @ w
    diff = y.T-(np.lib.stride_tricks.sliding_window_view(tail,5)@w)[:,None]
    arr = np.full((len(y[0]),3,3),np.nan)
    starts = []
    for ix in cells.values():
        tr = np.flatnonzero(dist[ix].min(0)>200.)
        if len(tr)<30:
            continue
        local = solve(g[ix],diff[ix])
        common = solve(g[tr],diff[tr])
        xx = g[ix]-g[ix].mean(0)
        arr[ix,:,0] = y[:,ix].T
        arr[ix,:,1] = y[:,ix].T-xx@local
        arr[ix,:,2] = y[:,ix].T+xx@(common-local)
        starts.extend(a for a,b in zip(ix,ix[5:]) if b-a==5)
    ok = np.isfinite(arr[:,0,0])
    if 2*len(starts)<len(p)-5 or 2*sum(ok)<len(p):
        return None
    start = np.array(starts)[:,None]
    def signals(q):
        d = np.diff(q,axis=1)
        up = d.clip(min=0.).sum(1)
        down = (-d).clip(min=0.).sum(1)
        step = 5000*km/(len(p)-1)/d.shape[1]
        length = np.sqrt(d*d+step*step).sum(1)
        return np.stack([up-down,(up+down)/2,length,up,down],axis=-1)
    truth = signals(z[2*start+np.arange(11)])
    pred = signals(arr[start+np.arange(6)])
    errs = abs(pred-truth[:,None,None,:])
    errs[...,0] **= 2
    h2 = ((arr[ok]-z[::2][ok,None,None])**2).mean(0)
    return np.concatenate([h2[:,:,None],errs.mean(0)],axis=-1)


def main():
    assert __debug__ and digest(HERE/"计量.json")==PIN
    prior = json.loads((HERE/"计量.json").read_bytes())
    assert digest(HERE/"冻结.json")==prior["seal"]
    seal = json.loads((HERE/"冻结.json").read_bytes())
    assert digest(HERE/"signal_probe.py")==seal["code"] and digest(HERE/"预登记.md")==seal["plan"]
    assert all(digest(HERE.parent/f)==h for f,h in seal["dependencies"].items())
    refs = read_refs()
    _,spec,_,rows,_ = refs
    hard = set(spec["splits"][16]["test"])
    groups = defaultdict(lambda:defaultdict(list))
    for i,p,h,z,y in route_data(refs):
        r = rows[i]
        if r["km"]>=10 or (r["level"]!="常规" and i not in hard):
            continue
        mat = audit(p,h,z,y,r["km"])
        if mat is None:
            continue
        fam = spec["rows"][i]["group"]
        if r["level"]=="常规":
            groups["常规短"][fam].append(mat)
        if i in hard:
            groups["困难短"][fam].append(mat)
    report = []
    assert set(groups)=={"常规短","困难短"}
    for panel,g in sorted(groups.items()):
        saved, = [row for row in prior["panels"] if row["panel"]==panel]
        assert saved["groups"]==len(g) and saved["eligible"]==sum(map(len,g.values()))
        a = np.stack([np.mean(g[k],axis=0) for k in sorted(g)])
        delta = abs(a.mean(0)-np.asarray(saved["means"])).max()
        assert delta<1e-7,delta
        idx = np.random.default_rng(150556).integers(0,len(g),size=(8192,len(g)))
        net = a[:,:,:,1][idx].mean(1)
        gains = 1-net[:,:,2:3]/net[:,:,:2]
        ci_lo,ci_hi = np.percentile(gains,[2.5,97.5],axis=0)
        assert (a.mean(0)[:,2,1]>a.mean(0)[:,0,1]).all()
        assert (ci_lo[:,0]<0).all() and (ci_lo[:,1]>0).all()
        report.append(dict(panel=panel,max_delta=delta,net100_gain_lower=ci_lo.tolist(),net100_gain_upper=ci_hi.tolist()))
        print(panel,delta,ci_lo,ci_hi)
    print(save("复核.json",dict(measured=PIN,code=digest(Path(__file__).resolve()),report=report)))


if __name__=="__main__":
    main()
~~~~~

## 早期/并行诊断-02/terrain_net_agent/registration_signal/signal_probe.py

同文位置 后期/terrain_net_agent/registration_signal/signal_probe.py

原文 SHA-256 fda93675ace340940475538e1a0182857a1e757de3dd2c66275a8e718aa93bd3

~~~~~python
"""JAXA-only, development-fold, within-route spatial coherence diagnostic."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import sys, json
import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from audit import read_refs, fold_stats
from probe import digest, checked, INPUTS, SEEDS, panels
from registration import TOOLS, blocks, smooth, fit

PLAN = "7b182d54fe93d2ce8864839348b80bf8a07c185f5fcf4d7e54f604c18a670d46"
DEPS = {**TOOLS, "registration.py":"0190995d9af64eae32c689ab870e175896adf80ec1493c1bdd2e681cce52c167"}
LABELS = ["point_mse","net100_mse","tv100_mae","d3_100_mae","up100_mae","down100_mae"]
ARMS = ["R","C","H"]
PRIMARY = ("常规短","困难短")


def save(name, value):
    dest = BASE/name
    data = (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
    assert dest.resolve()==dest
    if dest.exists():
        assert data==dest.read_bytes(), "Refuse overwrite: "+name
    else:
        with dest.open("xb") as f:
            f.write(data)
    return digest(dest)


def profiles(g, r, base, splits):
    difference = r-base[:,None]
    mu,_,u = fit(g,difference,[(te,tr) for tr,te in splits])
    _,_,v = fit(g,difference,splits)
    out = np.zeros((*r.shape,3))
    for k,(_,te) in enumerate(splits):
        x = g[te]-mu[k]
        c = r[te]-x@u[k]
        h = c+x@v[k]
        out[te] = np.stack((r[te],c,h),axis=-1)
        assert abs((h-r[te]).mean(0)).max()<1e-9
        assert abs((c-r[te]).mean(0)).max()<1e-9
    return out


def build(p,h,r):
    splits,ok,keep = blocks(p)
    if ok.mean()<.5 or keep.mean()<.5:
        return len(splits),ok,keep,None
    s = np.convolve(np.pad(h[0],2,mode="reflect",reflect_type="odd"),np.array([1,2,3,2,1])/9,"valid")
    return len(splits),ok,keep,profiles(smooth(h),r,s,splits)


def tests():
    rng = np.random.default_rng(150555)
    p = np.column_stack((np.linspace(0,.05,278), np.zeros(278)))
    splits,ok,keep = blocks(p)
    assert len(splits)>=5 and ok.all() and keep.mean()>.8
    g = rng.normal(size=(len(p),2))
    base = rng.normal(size=len(p))
    r = base[:,None]+[3,-7,2]+g@np.array([[2.,-1,0],[0,4.5,0]])
    q = profiles(g,r,base,splits)
    assert np.max(abs(q[:,:,0]-q[:,:,2]))<1e-11
    assert np.max(abs(q[:,2,1]-r[:,2]))<1e-11
    _,te = splits[1]
    r[te] += (g[te]-g[te].mean(0))@np.ones((2,3))
    modified = profiles(g,r,base,splits)
    assert np.max(abs(modified[te,:,2]-q[te,:,2]))<1e-11
    h = rng.normal(size=(9,len(p)))
    raw = build(p,h,r)
    rev = build(p[::-1],h[:,::-1],r[::-1])
    for a,b in zip(raw[1:3],rev[1:3]):
        assert np.array_equal(a,b[::-1])
    assert abs(raw[-1]-rev[-1][::-1]).max()<1e-9
    z = np.arange(2*len(p)-1,dtype=float)
    a = np.broadcast_to(z[::2,None,None],(len(p),3,3))
    e = measure(a,z,ok,keep,20.)
    assert e.max()<1e-10
    print("coherent shift, inconsistent cell, intercept, reverse and constant slope OK",flush=True)


def freeze(refs):
    meta,spec,nine,rows,variants = refs
    skip = set(nine["missing"])
    folds = fold_stats(spec,skip)
    bank = {}
    for k,split in enumerate(spec["splits"][:10]):
        name = f"JAXA级联剖面275_{k}.npz"
        with np.load(checked(72,name,variants["files"][name]),allow_pickle=False) as ar:
            assert set(map(int,ar.files))==set(split["test"])-skip
            for key in ar.files:
                bank[int(key)] = ar[key].T.astype(float)
    assert len(bank)==1284
    hsh = sha256()
    cache = {}
    seen = 0
    stats = Counter()
    paths = [(checked(15,f,meta[f]),n) for f,n in INPUTS]
    name = "原位九列224.npz"
    with np.load(checked(60,name,nine["files"][name]),allow_pickle=False) as raw:
        for path,count in paths:
            with np.load(path,allow_pickle=False) as arc:
                for k in range(count):
                    i,seen = seen,seen+1
                    if i not in bank:
                        continue
                    p = arc[f"p{k}"].astype(float)
                    h = raw[str(i)].astype(float)
                    r = bank.pop(i)
                    assert p.shape==(len(r),2) and h.shape==(9,len(r)) and r.shape[1]==3
                    assert abs(r[[0,-1]]-h[0,[0,-1],None]).max()<1e-6
                    nb,ok,keep,values = build(p,h,r)
                    hsh.update(np.array([i,len(p),nb],dtype="<i8").tobytes())
                    hsh.update(ok.tobytes()+keep.tobytes())
                    stats.update(dict(routes=1,blocks=nb,stations=len(ok),windows=len(keep),
                                      valid_stations=int(ok.sum()),valid_windows=int(keep.sum())))
                    if values is None:
                        continue
                    assert np.isfinite(values).all()
                    hsh.update(values.astype("<f8",copy=False).tobytes())
                    cache[i] = (ok,keep,values)
                    stats.update(dict(eligible=1,scored_stations=int(ok.sum()),scored_windows=int(keep.sum())))
    assert not bank and seen==1297
    record = dict(plan=PLAN,dependencies=DEPS,code=digest(Path(__file__).resolve()),
                  folds=folds,stats=stats,heads=ARMS,sha256=hsh.hexdigest())
    sealed = save("冻结.json",record)
    print("pre-score seal",sealed,stats,flush=True)
    return cache,paths,sealed


def measure(q,z,ok,keep,step):
    assert len(z)==2*len(q)-1 and np.isfinite(z).all()
    def windows(a,s,n):
        da = np.diff(a,axis=0)
        def summed(x):
            return np.lib.stride_tricks.sliding_window_view(x,n,axis=0).sum(-1)
        tv = summed(abs(da))*.5
        delta = a[n:]-a[:-n]
        d3 = summed(np.hypot(s,da))
        return np.stack([delta,tv,d3,tv+.5*delta,tv-.5*delta],axis=-1)
    e = windows(q,step,5)[keep]-windows(z,step/2,10)[::2][keep,None,None,:]
    m = abs(e).mean(0)
    m[...,0] = np.mean(np.square(e[...,0]),axis=0)
    pt = np.mean((q[ok]-z[::2][ok,None,None])**2,axis=0)
    return np.concatenate((pt[...,None],m),axis=2)


def evaluate(refs,cache,paths,sealed):
    assert digest(BASE/"冻结.json")==sealed
    _,spec,nine,rows,_ = refs
    hard = set(spec["splits"][16]["test"])
    tags = [panels(r,i in hard) for i,r in enumerate(rows)]
    totals = Counter(t for row in tags for t in row)
    covered = Counter(t for i,row in enumerate(tags) if i not in nine["missing"] for t in row)
    assert [totals[t] for t in PRIMARY]==[311,59]
    data = defaultdict(lambda:defaultdict(list))
    seen = 0
    for path,n in paths:
        with np.load(path,allow_pickle=False) as ar:
            for k in range(n):
                i,seen = seen,seen+1
                if i not in cache:
                    continue
                ok,keep,q = cache.pop(i)
                z = ar[f"z{k}"].astype(float)
                step = 1000*rows[i]["km"]/(len(q)-1)
                sample = measure(q,z,ok,keep,step)
                for tag in tags[i]:
                    data[tag][spec["rows"][i]["group"]].append(sample)
    assert not cache and seen==1297
    summary = []
    gates = {}
    for tag,families in sorted(data.items()):
        m = np.stack([np.mean(families[key],axis=0) for key in sorted(families)])
        n = len(m)
        count = sum(map(len,families.values()))
        draws = np.random.default_rng(150555).multinomial(n,np.full(n,1/n),4096)
        boot = ((draws@m.reshape(n,-1))/n).reshape(4096,3,3,6)
        means = m.mean(0)
        row = dict(panel=tag,total=totals[tag],covered=covered[tag],eligible=count,groups=n,means=means.tolist())
        for j,label in enumerate(["H_R","H_C"]):
            gain = 1-means[:,2]/means[:,j]
            lo,hi = np.quantile(1-boot[:,:,2]/boot[:,:,j],[.025,.975],axis=0)
            row[label] = dict(gain=gain.tolist(),lo=lo.tolist(),hi=hi.tolist())
            if tag in PRIMARY:
                gates[tag+"-"+label] = bool(np.all(lo[:,1]>0))
                if j==0:
                    gates[tag+"-coverage"] = bool(n>=10 and count>=.9*totals[tag])
                    gates[tag+"-net"] = bool(np.all(gain[:,1]>=.05))
            if tag in (*PRIMARY,"低") and j==0:
                gates[tag+"-other"] = bool(np.all(gain[:,[0,2,3,4,5]]>=0))
                print(tag,count,n,"gain (%)",np.round(100*gain,3),flush=True)
        summary.append(row)
    assert len(gates)==11
    print("pass",all(gates.values()),"checks",gates)
    print(save("计量.json",dict(seal=sealed,seeds=SEEDS,arms=ARMS,metrics=LABELS,
                          panels=summary,gates=gates,proceed=all(gates.values()))))


if __name__=="__main__":
    assert __debug__ and digest(BASE/"预登记.md")==PLAN
    assert all(digest(BASE.parent/f)==pin for f,pin in DEPS.items())
    tests()
    if sys.argv[1:]==["--development"]:
        refs = read_refs()
        evaluate(refs,*freeze(refs))
~~~~~

## 早期/并行诊断-03/parallel369.py

同文位置 后期/parallel369.py

原文 SHA-256 8fbca97a79dfa02252e3d322768eead525ec3a6804326e1b4d6bbebd860d27ea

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
 locked={"short_bias_agent/review363/source.json":"e150b6193861f8116041a965129520b021a01f2674412b8971f7ddf66512bc90","short_bias_agent/review366/check.json":"5cf31276109f7d447d6f51824a74790d48398a07dd282c73cbb8baf20ec54402","short_bias_agent/invert/verified.json":"f9d658e94cf3b45f6b9cafb8aafb7b97726633b1fe7080941eede12b59a6dca3","short_bias_agent/review371/checked.json":"d2a1db35bf7b006607659277acb9d2b4376ef5e31a897429cae0f2e59a2ef28f"}
 for k,h in locked.items():assert sha(W/k)==h
 files={}
 for folder in sorted({str(Path(i).parent)for i in locked}):
  root=W/folder
  assert root.resolve()==root and not root.is_junction()
  for f in root.iterdir():
   if f.is_dir()or '551'in f.name or f.name.startswith(('QC','加拿大','canada','qc_')):continue
   assert f.suffix in ('.csv','.md','.py','.json','.npz')and f.is_file()
   if f.suffix=='.npz':assert f.name=='mirror.npz'
   if f.suffix=='.py':compile(f.read_bytes(),f.name,'exec')
   files[f.relative_to(W).as_posix()]=sha(f)
 for name in ['parallel369.py','并行诊断说明03.md']:files[name]=sha(W/name)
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

## 早期/并行诊断-03/short_bias_agent/invert/analysis.py

同文位置 后期/short_bias_agent/invert/analysis.py

原文 SHA-256 087f754bcf52bb0ec066000c716c1e0ceebd553e503a00e8d33e7e2003d42a2c

~~~~~python
"""Survey scoring of previously sealed estimates only."""
from estimate import P,OUT,TBASE,RBASE,load,sha,write,archive,ARCH,S141,fixed87,ExitStack
from match import META,roster
from common87 import score87,direction,group87,q87,ci87
import sys
import numpy as np
def collect(lock):
    assert sha(OUT/'seal.json')==lock
    s=load(OUT/'seal.json')
    assert s['new']==sha(OUT/'mirror.npz') and s['space']==sha(P/'空间冻结140.json')
    assert s['baseline']==[TBASE,RBASE] and RBASE==sha(P/'JAXA级联冻结275.json')
    assert s['design']==sha(OUT/'design.md') and s['program']==sha(OUT/'estimate.py') and s['match']==sha(OUT.parent/'spatial_shared'/'match.py')
    for f in META:assert f==fixed87(15,f.name)
    meta,skip,cohorts=roster();assert skip==set(s['skip'])
    assert len(cohorts['short']-skip)==309
    baseprof=load(P/'JAXA级联冻结275.json')['files']
    results=[];err=0.
    with ExitStack()as stack:
        def opened(f):return stack.enter_context(np.load(f,allow_pickle=False))
        mirr=opened(OUT/'mirror.npz')
        assert set(s['ids'])==set(map(int,mirr))=={v['i']for v in meta if v['km']<10}-skip
        arcs=[opened(fixed87(15,p.name))for p in ARCH]
        ref=[]
        for j in range(10):
            name=f'JAXA级联剖面275_{j}.npz'
            assert sha(P/name)==baseprof[name]
            ref.append(opened(P/name))
        for i in s['ids']:
            v=meta[i];j=v['fold'];km=float(v['km']);a,b=archive(i);g=arcs[a]['z'+str(b)]
            lv=v['level'];assert lv in ('常规','低','挑战')
            gu,gd=direction(g);den=(gu+gd)/2
            sig=mirr[str(i)];orig=ref[j][str(i)]
            assert len(g)==2*orig.shape[1]-1
            for ix,seed in enumerate(S141):
                base=orig[ix];d=np.diff(base)
                row=dict(i=i,j=j,group=v['merged'],seed=seed,km=km,level=lv,large=v['large'],hard=int(i in cohorts['hard_short']),gu=gu,gd=gd)
                def score(y,k):
                    z=score87(y,g,km)
                    e=y-g[::2]
                    out={key:z[key]for key in ('up','down','pct','E','rate','bias','block','d3','d3e')}
                    out.update(alt=np.mean(abs(e)),med=np.mean(abs(e-np.median(e))),delta=np.mean(abs(y-base)),slant=abs(z['d3e']),loss=z['rate']if lv=='低'else z['pct'])
                    assert out['loss']is not None
                    row.update({k+'_'+name:q for name,q in out.items()})
                    return z['bias']
                ob=score(base,'B')
                for k,m in zip(('R','C'),sig[ix],strict=True):
                    om=score(m,'M'+k)
                    oy=score((base+m)*.5,k)
                    dm=np.diff(m)
                    sign=(om-ob)*.5
                    cancellation=.5*np.minimum(abs(d),abs(dm))[d*dm<0].sum()
                    err=max(err,abs(oy-ob-sign+cancellation))
                    assert err<1e-7
                    fac=1/km if lv=='低'else 100/den
                    row[k+'_signal']=sign*fac;row[k+'_cancellation']=cancellation*fac
                    row[k+'_shift']=(oy-ob)*fac
                results.append(row)
    return results,meta,skip,cohorts,err
def report(results,meta,skip,cohorts):
    tables=[];checks=[];seeds={}
    for seed in S141:
        rows=[x for x in results if x['seed']==seed]
        reg=[x for x in rows if x['level']=='常规']
        strata={'regular':reg,'hard':[x for x in rows if x['hard']],'low':[x for x in rows if x['level']=='低'],
            'challenge':[x for x in rows if x['level']=='挑战'],'large':[x for x in reg if x['large']],'rest':[x for x in reg if not x['large']]}
        for side,dir in [('over',1),('under',-1)]:
            strata[side]=[x for x in reg if dir*x['B_bias']>0]
            strata[side+'6']=[x for x in strata[side]if x['B_loss']>6]
        scores={}
        for name,rr in strata.items():
            if not rr:continue
            if name=='low':assert all(x['level']=='低'for x in rr)
            else:assert all(x['level']!='低'for x in rr)
            w,n=group87(rr)
            def val(k):return np.asarray([x[k] for x in rr],float)
            def avg(x):return float(w@x/w.sum())
            b=val('B_loss')
            for tag in ('B','R','C','MR','MC'):
                a=val(tag+'_loss');delta=a-b
                entry=dict(seed=seed,group=name,arm=tag,unit='m/km'if name=='low'else 'pp',
                    n=len(rr),families=n,p90=q87(a,w),p90_change=q87(a,w)-q87(b,w),mean=avg(a),change=avg(delta),
                    failures=int((a>6).sum())if name!='low'else None,
                    recover=int(((b>6)&(a<=6)).sum())if name!='low'else None,
                    new=int(((b<=6)&(a>6)).sum())if name!='low'else None,
                    better=avg((delta<0).astype(float)),worse=avg((delta>0).astype(float)))
                for key in ('alt','med','block','slant','delta','signal','cancellation','shift'):
                    k=tag+'_'+key
                    entry[key]=avg(val(k))if k in rr[0]else None
                lo,hi=ci87(rr,a,b,mode='mean',seed=20261227,reps=4096)if tag in ('R','C')and name in ('regular','over','under','over6','under6')else (None,None)
                entry.update(lo=lo,hi=hi)
                tables.append(entry);scores[name,tag]=entry
        def check(g,t,k):return scores[g,t][k]
        test=dict(seed=seed,p90=check('regular','R','p90_change')<=-.30,over=check('over','R','hi')<0,under=check('under','R','hi')<0,
            recover=check('regular','R','failures')<check('regular','B','failures'),hard=check('hard','R','failures')<=check('hard','B','failures'))
        checks.append(test)
        print(seed,test,flush=True)
        for nm in ['regular','over','under','over6','under6','hard','low','challenge','rest']:
            if (nm,'R') not in scores:continue
            print(nm,scores[nm,'R']['n'],scores[nm,'R']['families'],' '.join(f"{k}={scores[nm,'R'][k]:.4f}"for k in ('p90','p90_change','change','lo','hi','signal','cancellation','recover','new')if scores[nm,'R'][k]is not None))
    totals={nm:dict(total=len(ids),valid=len(ids-skip),missing=sorted(ids&skip))for nm,ids in cohorts.items()if nm in ('short','hard_short')}
    for name in ('低','挑战'):
        ids={v['i']for v in meta if v['level']==name and v['km']<10}
        totals[name]=dict(total=len(ids),valid=len(ids-skip),missing=sorted(ids&skip))
    return tables,checks,totals
if __name__=='__main__':
    lock,=sys.argv[1:]
    results,meta,skip,cohorts,err=collect(lock)
    tables,checks,counts=report(results,meta,skip,cohorts)
    outputs={p:write(OUT/p,d)for p,d in [('paired.csv',results),('summary.csv',tables)]}
    print(write(OUT/'judgment.json',dict(archive=lock,program=sha(OUT/'analysis.py'),counts=counts,checks=checks,
        proceed=all(all(x.values())for x in checks),closure=err,files=outputs)))
~~~~~

## 早期/并行诊断-03/short_bias_agent/invert/estimate.py

同文位置 后期/short_bias_agent/invert/estimate.py

原文 SHA-256 562134a0dbb215fdeb33f509d1c8f59a7110dd514e3a61846a810aa910cecbf8

~~~~~python
"""CPU-only vertical parity diagnostic. No z/ground or score reads."""
from pathlib import Path
from contextlib import ExitStack
from types import FunctionType
import sys,time
import numpy as np
OUT=Path(__file__).resolve().parent
P=OUT.parents[1]
sys.path[:0]=[str(P),str(OUT.parent/'spatial_shared')]
from forward275 import prep225,prep275,predict224,T274,E,S141,tv224,totals66,tags225,tags275
from input224 import H,SPACE140
from common87 import fixed87
from match import sha,load,write,archive,ARCH
assert H.resolve()==P and 'torch' not in sys.modules and __debug__
R='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
TBASE='4ad47f2322ec46a59083c3f83ab1c4ded6b42e04cd2ed2293be846a5e12e96d0'
RBASE='fa6d6ec9dd9860c47f0e3a70fdde315db658507b2cc9696b01616a4941fcc1ba'
def anchored_prior(p,h,km,net):
    # Supply only the real absolute altitude to the first stem channel.
    raw=predict224.__globals__['input66']
    def anchored(*a):
        xy=raw(*a)
        alt=np.arcsinh(h[0]/1000).astype('f4')
        for x in xy:
            assert x.shape==(len(p),16) and np.array_equal(x[:,0],-alt)
            x[:,0]=alt
        return xy
    f=FunctionType(predict224.__code__,dict(predict224.__globals__,input66=anchored))
    return f(p,-h,km,net,'T')

def anchored_final(p,h,y,km,net):
    # Absolute altitude enters in the first two columns of the 23 extras.
    raw=E.features63
    def anchored(q,symmetric):
        xy=raw(q,symmetric)
        for x,d in zip(xy,(1,-1),strict=True):
            alt=h[0,::d]
            a=(alt[1:]+alt[:-1])*.5
            vals=E.compress(np.column_stack([np.arcsinh(a/500),np.tanh((a-1500)/450)])).astype('f4')
            assert x.shape==(len(vals),200) and np.array_equal(x[:,177],-vals[:,0])
            assert np.array_equal(x[:,178],E.compress(np.tanh((-a-1500)/450)[:,None]).astype('f4')[:,0])
            x[:,177:179]=vals
        return xy
    f=FunctionType(E.correction63.__code__,dict(E.correction63.__globals__,features63=anchored))
    return -f(p,-h,y,km,net,True)
def test(p,h,km,t,r):
    b=predict224(p,h,km,t,'T')
    c=anchored_prior(p,h,km,t)
    z=E.correction63(p,h,b,km,r)
    m=anchored_final(p,h,-b,km,r)
    a=anchored_final(p,h,c,km,r)
    return b,np.stack([z,m,a,(m+z)*.5,(a+z)*.5])
def freeze():
    t0=time.monotonic()
    assert sha(P/'空间冻结140.json')==SPACE140
    for f,s in [('JAXA原位冻结225.json',TBASE),('JAXA级联冻结275.json',RBASE)]:
        assert sha(P/f)==s
    orig=load(P/'JAXA原位冻结225.json');ref=load(P/'JAXA级联冻结275.json')
    assert orig['lock']==T274 and ref['lock']==R and tags225()==orig['tags'] and tags275()==ref['tags']
    pri,sp=prep225(T274);net,s=prep275(R);assert sp==s
    src=load(P/'原位取样224.json')
    assert sha(P/'原位九列224.npz')==src['files']['原位九列224.npz']
    skip=set(src['missing']);assert len(skip)==13 and max(skip)<1297
    seen=set();pack={};peak=np.zeros(3);groups=[]
    with ExitStack() as stack:
        def opened(f):return stack.enter_context(np.load(f,allow_pickle=False))
        h0=opened(P/'原位九列224.npz')
        arc=[opened(fixed87(15,x.name))for x in ARCH]
        assert all(x==fixed87(15,x.name)for x in ARCH)
        assert not set(map(str,skip)).intersection(h0.files)
        for j,v in enumerate(s['splits'][:10]):
            assert v['minimum_m']>5100.
            assert not seen.intersection(v['test'])
            seen.update(v['test'])
            assert not {s['rows'][i]['group']for i in v['train']}.intersection(s['rows'][i]['group']for i in v['test'])
            b=f'JAXA原位剖面225_{j}.npz';z=f'JAXA级联剖面275_{j}.npz'
            assert sha(P/b)==orig['files'][b] and sha(P/z)==ref['files'][z]
            tprev=opened(P/b);rprev=opened(P/z)
            for i in v['test']:
                km=s['rows'][i]['km']
                if i in skip or km>=10:continue
                k,l=archive(i);p=arc[k]['p'+str(l)];h=h0[str(i)]
                assert len(p)==h.shape[1] and h.shape[0]==9
                prev=tprev[str(i)];base=rprev[str(i)]
                result=[]
                for ix,seed in enumerate(S141):
                    t=pri[j]['T',seed];r=net[j]['274Rs'+str(seed)]
                    b,Y=test(p,h,km,t,r)
                    _,Z=test(p[::-1],h[:,::-1],km,t,r)
                    assert np.max(abs(prev[tags225().index(f'224Ts{seed}')]-b))<1e-8
                    assert np.max(abs(base[ix]-Y[0]))<1e-8
                    for y,zz in zip(Y,Z,strict=True):
                        assert np.array_equal(y[[0,-1]],h[0,[0,-1]]) and tv224(y)<=tv224(h[0])+1e-6
                        a=totals66(y,km*1000);u=totals66(zz,km*1000)
                        assert abs(a[0]-a[1]-h[0,-1]+h[0,0])<1e-6 and a[2]>=km*1000-1e-6
                        peak=np.maximum(peak,[np.max(abs(y-zz[::-1])),np.max(abs(a-u[[1,0,2]])),np.max(abs(base[ix]-Y[0]))])
                    assert peak.max()<1e-5
                    result.append(Y[1:3])
                pack[str(i)]=np.stack(result)
            groups.append(len(pack));print(j,len(pack),round(time.monotonic()-t0,1),flush=True)
    assert seen==set(range(1297))
    assert set(map(int,pack))=={i for i in seen-skip if s['rows'][i]['km']<10}
    assert 'torch' not in sys.modules
    f=OUT/'mirror.npz'
    with f.open('xb')as fd:np.savez(fd,**pack)
    print(write(OUT/'seal.json',dict(design=sha(OUT/'design.md'),program=sha(OUT/'estimate.py'),
        match=sha(OUT.parent/'spatial_shared'/'match.py'),model=[T274,R],baseline=[TBASE,RBASE],source=sha(P/'原位取样224.json'),
        space=SPACE140,seeds=S141,skip=sorted(skip),ids=sorted(map(int,pack)),reverse_and_replay=peak.tolist(),new=sha(f))))
if __name__=='__main__':freeze()
~~~~~

## 早期/并行诊断-03/short_bias_agent/invert/recheck.py

同文位置 后期/short_bias_agent/invert/recheck.py

原文 SHA-256 67f30f3fa0740a9669312a3ad2d46cdd941bd81a8bcd895b9304979d035f7644

~~~~~python
"""Independent short-line audit from sealed profiles and the 276 JAXA development score sheet."""
from pathlib import Path
from contextlib import ExitStack
from fractions import Fraction
from collections import Counter, defaultdict
import numpy as np
import sys, csv
OUT=Path(__file__).resolve().parent
P=OUT.parents[1]
sys.path.insert(0,str(OUT.parent/'spatial_shared'))
from match import sha,load,write
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def weighted(r,tag):
    c=Counter(t['group']for t in r)
    obs=sorted((float(t[tag+'_loss']),Fraction(1,c[t['group']]*len(c)))for t in r)
    p=None;w=0
    for y,d in obs:
        w+=d
        if p is None and w>=Fraction(9,10):p=y
    assert w==1
    return p,sum(x*float(w)for x,w in obs)
def run():
    f=OUT/'judgment.json';assert sha(f)=='e6f5792b50ab17b25aa6d9bd1371267e57488f378ce708b6eb9579b1496fa1d0'
    j=load(f);assert not j['proceed'] and sha(OUT/'seal.json')==j['archive']
    seal=load(OUT/'seal.json')
    assert sha(OUT/'mirror.npz')==seal['new'] and all(sha(OUT/k)==v for k,v in j['files'].items())
    assert sha(P/'空间冻结140.json')==seal['space']
    spec=load(P/'空间冻结140.json');sk=set(seal['skip'])
    nm='JAXA级联逐线276.csv'
    assert sha(P/nm)==load(P/'级联结论276.json')['files'][nm]
    original={(int(v['i']),int(v['method'][-4:])):v for v in read(P/nm)if int(v['i'])in seal['ids']}
    obs=read(OUT/'paired.csv')
    key=lambda r:(int(r['i']),int(r['seed']))
    assert len(obs)==len(original)==524*3 and {key(t)for t in obs}==set(original)
    prev=load(P/'JAXA级联冻结275.json')
    assert sha(P/'JAXA级联冻结275.json')==seal['baseline'][1]
    peak=0.;compared=0;diff276=0.
    with ExitStack()as stack:
        def npz(f):return stack.enter_context(np.load(f,allow_pickle=False))
        h=npz(P/'原位九列224.npz');m=npz(OUT/'mirror.npz')
        pp=[]
        for fold in range(10):
            n=f'JAXA级联剖面275_{fold}.npz'
            assert sha(P/n)==prev['files'][n]
            pp.append(npz(P/n))
        for row in obs:
            idx,seed=key(row);fold=int(row['j']);x=original[idx,seed];km=float(row['km'])
            assert idx in spec['splits'][fold]['test'] and idx not in sk
            assert spec['rows'][idx]['group']==row['group'] and row['level']==x['level']
            for k,l in [('gu','gold_up'),('gd','gold_down'),('B_up','up'),('B_down','down'),('B_E','meter'),('B_rate','rate')]:
                diff276=max(diff276,abs(float(x[l])-float(row[k])))
            assert diff276<1e-6
            gu=float(row['gu']);gd=float(row['gd'])
            n=seal['seeds'].index(seed)
            b=pp[fold][str(idx)][n];r,c=m[str(idx)][n];center=h[str(idx)][0]
            for name,y in [('B',b),('MR',r),('MC',c),('R',(r+b)/2),('C',(c+b)/2)]:
                assert np.array_equal(y[[0,-1]],center[[0,-1]])
                d=np.diff(y)
                total=np.linalg.norm(d,ord=1)
                assert total<=np.linalg.norm(np.diff(center),ord=1)+2.1e-6
                net=y[-1]-y[0]
                a=(total+net)/2;dd=(total-net)/2
                sl=np.sqrt(d*d+(1000*km/len(d))**2).sum()
                loss=max(abs(a-gu),abs(dd-gd))/(km if x['level']=='低'else (gu+gd)*.005)
                for col,val in [('up',a),('down',dd),('d3',sl),('loss',loss)]:
                    peak=max(peak,abs(float(row[name+'_'+col])-val))
                compared+=1
    assert peak<1e-6 and compared==7860
    checked=0
    for row in read(OUT/'summary.csv'):
        seed=int(row['seed']);tag=row['arm'];sg=row['group']
        sub=[r for r in obs if int(r['seed'])==seed]
        def take(t):
            if sg=='hard':return t['hard']=='1'
            if sg=='low':return t['level']=='低'
            if sg=='challenge':return t['level']=='挑战'
            if t['level']!='常规':return False
            if sg in ('large','rest'):return (sg=='large')==(t['large']=='1')
            if sg=='regular':return True
            d=(float(t['B_up'])+float(t['B_down'])-float(t['gu'])-float(t['gd']))
            return d*(1 if sg.startswith('over')else -1)>0 and (not sg.endswith('6')or float(t['B_loss'])>6)
        valid=[t for t in sub if take(t)]
        assert len(valid)==int(row['n']) and len(set(v['group']for v in valid))==int(row['families'])
        p,avg=weighted(valid,tag)
        assert abs(p-float(row['p90']))<1e-8 and abs(avg-float(row['mean']))<1e-8
        if sg!='low':assert sum(float(t[tag+'_loss'])>6 for t in valid)==int(row['failures'])
        checked+=1
    result=dict(assessment=sha(f),program=sha(OUT/'recheck.py'),base_rows=len(obs),baseline276_max=diff276,profiles=compared,peak=peak,exact_quantiles=checked)
    print(result,write(OUT/'verified.json',result))
if __name__=='__main__':run()
~~~~~

## 早期/并行诊断-03/short_bias_agent/review363/static.py

同文位置 后期/short_bias_agent/review363/static.py

原文 SHA-256 ae61497fc52c75b95e030d95d367614611d181183afe84edcb31d0cf75fa7951

~~~~~python
"""AST-only structural review: no model imports, no manifests, no logs or results opened."""
from pathlib import Path
from hashlib import sha256
import ast,json
D=Path(__file__).resolve().parent
P=D.parent.parent
assert D.name=='review363' and P.name=='terrain40'
pins={'fit363c':'177dda8d5d9d759f5d2d8dcfb55cf47e878982397eb9b41ff8174e798291148d',
      'bridge363':'aaf20dd29032f3d002a23f9abc5d0361f60e85843d04b18b65ae083befdf122c',
      'forward364':'03aca0b94b3154d6c74abf88e5989d2cbe075c34179017075439e9bc67a3b393',
      'grade365':'8adb02e2f5a3c8b82039669129c1d61c415b5c631f8697dd531c825a0118c5bc',
      'audit365':'48486dc64298d0d28db1366d810490d384c2a0d21efc56e2ddefcebcb2e3f21a'}
deps='fit363 fit363b fit274 fit141 fit91 fit64 fit62 fit59 fit54 fit42 fit41 fit224 input224 profile66 plain224 engine63 forward225 forward275 grade356 audit356 grade142 judge142 compare66 compare72 distance40'.split()
files={f+'.py':(P/(f+'.py')).read_bytes()for f in list(pins)+deps}
files.update({f:(P/f).read_bytes()for f in ['设计363.md','设计354.md']})
fingerprints={k:sha256(v).hexdigest()for k,v in files.items()}
for k,h in pins.items():assert fingerprints[k+'.py']==h
def function(file,name):
    fn,=[n for n in ast.parse(files[file+'.py']).body if isinstance(n,ast.FunctionDef)and n.name==name]
    return fn
def body(file,name):return [ast.unparse(n)for n in function(file,name).body]
def text(f,name):return ast.unparse(function(f,name))
def check():
    a=body('bridge363','bridge');b=body('plain224','predict224')
    assert a[0]=="arm = 'T'"and a[1:-1]==b[:-1]
    saved=function('bridge363','bridge').body[-1].value
    assert ast.unparse(saved.elts[0])==b[-1][7:]
    assert ast.unparse(saved.elts[1])==ast.unparse(function('bridge363','bridge').body[-2].value.value.args[0])
    f=body('bridge363','correction363')
    prior=body('engine63','correction63')[1:]
    assert [s.replace('E.','').replace('features363(q, f)','features63(q, symmetric)')for s in f]==prior
    assert body('fit64','solve64')[3:]==body('fit363c','solve363')[1:]
    for name in ['init363','checks363','solve363']:
        assert body('fit363',''+name)==body('fit363b',name)==body('fit363c',name)
    assert body('fit363b','arrays')==body('fit363c','arrays')
    assert 'y, f = bridge' in text('fit363','arrays') and 'as f:'in text('fit363','arrays')
    for k in ['fit363b','fit363c']:
        assert 'y, features = bridge'in text(k,'arrays')and 'latent=features'in text(k,'arrays')
    assert 'sha256(json.dumps(plan' in text('fit363b','main')and 'head = sha(f)'in text('fit363c','main')
    a=text('fit274','arrays');b=text('fit363c','arrays')
    assert a[a.index("z = q['z']"):].replace('220','200')==b[b.index("z = q['z']"):].replace('220','200')
    a=text('grade356','report').replace('354V','363H').replace('tags355','tags364').replace("'354'","'363'")
    b=text('grade365','report')
    assert a=='\n'.join(s for s in b.splitlines()if "g['merged90'] ="not in s)
    assert body('grade356','summary356')==body('grade365','summary365')
    a=text('audit356','audit');b=text('audit365','audit')
    assert a[a.index('for s in read('):].replace('354V','363H').replace('相对组','卷积组').replace('356.csv','365.csv').replace("'356'","'365'")==b[b.index('for s in read('):]
    assert "if t['dem'] == 'JAXA'"in text('grade365','main')
    assert 'if lab == \'JAXA\':'in b and 'len(passes) == 3'in b
    return dict(version='1.0.0',kind='static-only',files=fingerprints,
        checked=['224T pre-output expression and every preceding statement','same second-stage projection and reversal',
         'same optimizer, scheduler, minibatch order, objective and targets','pretraining exceptions addressed',
         '356 report and 365 report equivalent modulo names and additional merged90 output',
         '356 and 365 decision audit gate equivalence','JAXA-only screen'])
if __name__=='__main__':
    result=check();raw=json.dumps(result,ensure_ascii=False,indent=1).encode('utf8')
    file=D/'source.json';assert file.resolve()==file
    if file.exists():assert file.read_bytes()==raw
    else:
        with file.open('xb')as h:h.write(raw)
    print(sha256(raw).hexdigest(),len(result['files']))
~~~~~

## 早期/并行诊断-03/short_bias_agent/review366/check.py

同文位置 后期/short_bias_agent/review366/check.py

原文 SHA-256 00c9ac75064a8da5425c6590c2e85c489b7905a0635c419473c34e54a3e6c8b3

~~~~~python
"""Structural activation probe for 367. No deep learning runtime, trained weights, model scores, or real targets."""
from headers import *
from windows68 import cart,code68,cKDTree
from geometry import coordinates
from types import SimpleNamespace
FIT='f875bc3beee8ddbf6be52f060775570b4f7f62e4b1ea05b793891ed2afd541df'
SOURCE='26096c8dced60e1064488fb807fcac55cd7ec1d2d8e2e4412a094b85598741b0'
assert hashfile(P/'fit367.py')==FIT and hashfile(P/'check366.py')==SOURCE
def test_sources(d,a,b,chosen):
    active={r['idx']for r in chosen};old=load(P/'空间冻结140.json')
    assert len(active)==146 and active==set(d['selected'])
    with ExitStack()as pool:
        channels={k:pool.enter_context(np.load(P/k,allow_pickle=False))for k in set(r['inputs']for r in a['extra'])}
        # Only geometry is opened for excluded rows. No additional elevation or label is extracted.
        anchors=np.vstack([channels[r['inputs']]['p'+str(r['slot'])] for r in a['extra']if r['idx']not in active])
        assert len([r for r in a['extra']if r['idx']not in active])==15
        extra=np.vstack([coordinates(S.locate(r['path']),r)[1] for r in chosen if r['idx']>=1807])
        aa=cart(anchors);bb=cart(extra)
        assert set(code68(aa)).isdisjoint(code68(bb))and not lib.cells16(anchors)&lib.cells16(extra)
        assert not np.isfinite(cKDTree(aa).query(bb,distance_upper_bound=5100.001)[0]).any()
    inventory={row['路径']:row for row in index87('资源',150)}
    frozen={**a['assets'],**b['assets']}
    for k in a['assets'].keys()&b['assets'].keys():assert a['assets'][k]==b['assets'][k]
    for k,v in frozen.items():
        o=inventory[k]
        assert o['类别']=='JAXA'and o['产品版本']=='aw3d30-v3.2'and o['SHA256']==v and hashfile(S.locate(k))==v
    return len(frozen)
def nodes(f):
    return {q.name:q for q in ast.parse((P/f).read_bytes()).body if isinstance(q,ast.FunctionDef)}
def activate(d,a,b):
    spec=load(P/'空间冻结140.json')
    allrows=spec['rows']+a['extra']+b['extra']
    ids0=[r['idx'] for r in a['extra']+b['extra']]
    assert ids0==list(range(1672,1859))
    env=dict(np=np,Counter=Counter,t=SimpleNamespace(long=np.int64),arr=lambda x,dtype=np.float32:np.asarray(x,dtype))
    for f,ops in [('check366.py',['eligible366']),('fit341.py',['arrays']),('fit42.py',['trainset'])]:
        tree=nodes(f)
        exec(compile(ast.Module(body=[tree[x]for x in ops],type_ignores=[]),f,'exec'),env)
    actual=nodes('fit367.py')['main'];text=ast.unparse(actual)
    assert 'alltr = tr + list(added)'in text and 'arrays(spec, pts, set(tr) | set(added)'in text
    assert 'trainset(rows, x, pack, alltr)'in text and 'if not set(alltr)' not in text
    src=ast.unparse(nodes('check366.py')['check366'])
    assert src.index('if i not in indices:')<src.index("buf[r['field']]")
    assert 'old.extend(one + two)'in src and 'pts.append(None)'in src and 'list(keep) == indices'in src
    selected=[r['idx']for r in env['eligible366'](a,b)]
    assert selected==d['selected']==[r['idx']for r in d['traces']]
    parts=[u+v+w for u,v,w in zip(spec['parts'],a['parts'],b['parts'],strict=True)]
    assert sorted(sum(parts,[]))==list(range(1859))
    assert len(parts)==10 and all(sorted(v)==v for v in [ids0,selected])
    where={i:j for j,v in enumerate(parts)for i in v}
    groups=defaultdict(set)
    for i in selected:groups[allrows[i]['group']].add(where[i])
    assert all(len(v)==1 for v in groups.values())
    # Synthetic per-row signatures at the true slot IDs. No real supervision requested or read.
    selected_set=set(selected)
    excluded=set(d['excluded'])
    old_seen=set()
    class Sentinel:
        def load(self,*args,**kw):return self
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def __getattr__(self,item):return getattr(np,item)
        def __getitem__(self,key):
            i=int(key);assert i in expected_old
            old_seen.add(i)
            return np.full((9,8),i)
    def dummy_targets(ids):
        assert set(ids)==expected_old
        return {i:np.full(15,i,dtype=float)for i in ids}
    def dummy_features(q):
        i=int(q['h'][0,0])
        assert np.all(q['y']==i)and np.all(q['p']==i) and np.all(q['z']==i) and q['r']==allrows[i]
        return [np.full((2,200),i,dtype=float)]
    env.update(np=Sentinel(),H=P,targets224=dummy_targets,predict224=lambda p,h,km,w,a:h[0],features63=dummy_features,
               arc=lambda y,km:np.zeros(len(y)-1,dtype=float))
    skip=set(load(P/'原位取样224.json')['missing']);assert len(skip)==13
    pts=[None if i in excluded else np.full((8,2),i)for i in range(1859)]
    added={i:(np.full((9,8),i),np.full(15,i,dtype=float))for i in selected}
    report=[];aggregate=set();registered=dict(rows=allrows,parts=parts)
    for j,fold in enumerate(spec['splits'][:10]):
        tr=[i for i in fold['train']if i not in skip];alltr=tr+list(added);expected_old=set(tr);old_seen.clear()
        assert len(alltr)==len(set(alltr)) and set(alltr).isdisjoint(excluded|skip|set(fold['test']))
        assert {allrows[i]['group'] for i in alltr}.isdisjoint(allrows[i]['group']for i in fold['test'])
        rr,x,pack=env['arrays'](registered,pts,set(alltr),None,added)
        assert old_seen==expected_old and set(np.flatnonzero(pack[0]))==set(alltr)
        assert all(rr[i]is None for i in excluded|skip|set(fold['test']))
        assert np.array_equal(pack[1],x[:,0])
        for roster in [tr,alltr]:
            data,mu,sd=env['trainset'](rr,x,pack,roster)
            original=set(roster)
            assert np.allclose(mu,np.mean(roster)) and np.allclose(sd,np.std(roster))
            nonempty=[sorted(set(o)&original) for o in parts if set(o)&original]
            assert len(data)==len(nonempty)
            families=defaultdict(float);order=[]
            for batch,idx in zip(data,nonempty,strict=True):
                x0,truth,g,km,span,total,n,w=batch
                recover=np.rint(x0[:,0]*sd[0]+mu[0]).astype(int)
                assert np.array_equal(recover,np.repeat(idx,2))
                for i,wt in zip(idx,w,strict=True):
                    families[allrows[i]['group']]+=float(wt)
                order.extend(idx)
            assert len(order)==len(original)and set(order)==original
            assert all(abs(v-10/len(families))<1.e-7 for v in families.values())
            if roster is tr:old=len(families);continue
            assert len(families)==old+7
            report.append(dict(j=j,n_old=len(tr),n_now=len(alltr),batches=list(map(len,nonempty)),old_groups=old,
                          groups=len(families),old_scale=old/len(families),extra_mass=7/len(families),
                          max_weight_error=max(abs(v-10/len(families))for v in families.values()),
                          order=hashlib.sha256(np.array(order,dtype='<i8').tobytes()).hexdigest()))
        aggregate.update(alltr)
    assert len(aggregate)==831 and len(aggregate-selected_set)==685
    results=dict(added_by_batch=[sum(i in selected_set for i in v)for v in parts],excluded_by_batch=[sum(i in excluded for i in v)for v in parts],
                  active={k:next(iter(s))for k,s in groups.items()},folds=report,union=len(aggregate),instances=sum(x['n_now']for x in report))
    return results
def main():
    d,a,b,chosen=metadata()
    follow=activate(d,a,b);print('activation',follow['added_by_batch'],follow['excluded_by_batch'],follow['union'],follow['instances'],flush=True)
    inputs=test_sources(d,a,b,chosen)
    pins={g:hashfile(P/g)for g in ['fit367.py','fit341.py','fit42.py','check366.py','input224.py','space140.py','grow340.py','new_ground_agent/build52.py','new_ground_agent/load52.py']}
    pin=save('check.json',dict(source=PIN,inputs=inputs,script=hashfile(OUT/'check.py'),pins=pins,
                  checks={k:hashfile(OUT/k)for k in ['headers.py','geometry.py','headers.json','geometry.json']},verified=follow))
    print('JAXA',inputs,pin)
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-03/short_bias_agent/review366/geometry.py

同文位置 后期/short_bias_agent/review366/geometry.py

原文 SHA-256 2fc9a5a5f9b8eb415848dde076981c8ed68cb02ce64400e02d6e54f876a0be40

~~~~~python
"""Independent 366 eligibility and label provenance from actual original geometry."""
from headers import *
from windows68 import cart,code68,cKDTree,mesh68
from lxml import etree
def coordinates(f,row):
    doc=etree.parse(str(f),etree.XMLParser(no_network=True,resolve_entities=False))
    if row['origin']=='HK':
        line,=doc.findall('.//{*}LineString')
        xy=np.array([[float(k)for k in item.split(',')[:2]]for item in line.findtext('{*}coordinates').split()])
        dense=xy
    else:
        seg,=doc.findall('.//{*}trkseg')
        xy=np.array([(float(x.get('lon')),float(x.get('lat')))for x in seg.findall('{*}trkpt')])
        dense,=lib.single.segments(f)
    d=lib.single.dist(dense)
    assert abs(row['km']*1000-d[-1])<.001
    q=np.column_stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,k)for k in dense.T])
    full=np.vstack([xy,dense,q])
    assert not exclusion68(full).any()and len(q)==row['n'] and np.isfinite(full).all()
    # Every shifted nine-channel footprint must also lie outside both forbidden rectangles.
    p=q[::2]
    for offset in [(0,0)]+[(i,j)for d0 in (15,45)for i,j in [(d0,0),(-d0,0),(0,d0),(0,-d0)]]:
        u=lib.rc.m.moved(p,*offset)
        ix=np.floor(u*3600-.5)+.5
        for i,j in [(0,0),(0,1),(1,0),(1,1)]:assert not exclusion68((ix+[i,j])/3600.).any()
    return q,full
def digest(v):return hashlib.sha256(np.ascontiguousarray(v,dtype='<f8').tobytes()).hexdigest()
def labels(d,a,b,chosen,by):
    trace={q['idx']:q for q in d['traces']}
    blocks=defaultdict(list);raws={};err=0.;maxgap=0.;full_count=0;refs=0;refs_native=0
    assert list(trace)==d['selected']
    pool={}
    with ExitStack()as st:
        def get(k):
            if k not in pool:
                f=(N if k=='JAXA九列52.npz'else P)/k
                h=(a['prior']|a['files']|a['ground']|b['files']|b['ground'])[k]
                assert hashfile(f)==h
                pool[k]=st.enter_context(np.load(f,allow_pickle=False))
            return pool[k]
        for r in chosen:
            i=r['idx'];s=str(r['slot']);v=trace[i]
            assert int(s)==i and all(r[k]==v[k]for k in ['idx','raw','key','group','km'])
            q,full=coordinates(S.locate(by[r['raw']]['目标路径']),r)
            full_count+=len(full)
            archive=get(r['inputs']);native=get(r['source'])
            if i<1807:
                p=archive['p'+s]
                assert np.array_equal(p,q[::2]),(i,r['key'],abs(p-q[::2]).max())
            else:
                assert r['origin']=='NZ'and r['reference_mode']=='native_to_80'and digest(q)==r['geometry_sha']
            h=archive['h'+s];assert h.shape==(9,(len(q)+1)//2) and digest(h)==v['h']and np.isfinite(h).all()
            if i>=1807:assert digest(h)==r['input_sha']
            # HK stores native Z as z_*, AT and NZ store it as raw_*.
            assert r['field']==('z_'if r['origin']=='HK'else'raw_')+r['key']
            y=native[r['field']]
            assert len(y)==len(q) and np.isfinite(y).all()and min(y)>-500 and max(y)<9000
            if 'p_'+r['key']in native:
                coord=native['p_'+r['key']]
                assert np.array_equal(coord,q[::2]if r['origin']=='HK'else q),(r['key'],coord.shape,q.shape)
            z=lib.ref(y,80)
            assert digest(z)==v['z'] and ('refhash'not in r or digest(z)==r['refhash'])
            p=np.r_[2*y[0]-y[4:0:-1],y,2*y[-1]-y[-2:-6:-1]]
            manual=np.convolve(p,np.array([1,2,3,4,5,4,3,2,1])/25,'valid')
            assert max(abs(manual-z))<1.e-8
            err=max(err,float(abs(manual-z).max()))
            if r['origin']!='HK'and 'z_'+r['key']in native:
                np.testing.assert_allclose(z,native['z_'+r['key']],atol=1.e-7,rtol=0)
                refs+=1
            assert max(abs(lib.ref(z,80)-z))>1.e-6
            refs_native+=len(y)
            blocks[r['group']].append(full);raws[i]=r['raw']
    print('labels',len(raws),refs_native,refs,err,flush=True)
    return {k:np.vstack(v)for k,v in blocks.items()},dict(lines=len(raws),full_check_points=full_count,stations=refs_native,
                 redundant_80=refs,manual_max_error=err,archives=len(pool))
def ecef_codes(x):return set(np.unique(code68(x)))
def flat_cells(p):
    a,b=np.floor(p*np.array([8.6,11.1])).astype('i8').T
    return set(np.unique(a*10000+b))
def proximity(pts,cloud):
    xyz=cart(np.vstack(pts));old=cKDTree(xyz)
    oc=ecef_codes(xyz);ll=flat_cells(np.vstack(pts))
    f=fixed87(15,'窗口68.npz')
    assert hashfile(f)=='177e4d4d590f7e20a7a77f79ecb7957594078ed666e13881bff5010060802916'
    with np.load(f,allow_pickle=False)as arc:c=arc['center']
    assert len(c)==95942
    wc=set()
    for i in range(0,len(c),2000):
        u=c[i:i+2000]
        for k in [u,lib.rc.m.moved(u,-3,6)]:wc.update(ecef_codes(cart(mesh68(k).reshape(-1,2))))
    wt=cKDTree(cart(c));pairs={};groups={}
    def exact(tree,x):
        # Query filtered reference points against each new full footprint.
        radius=np.linalg.norm(x-x[0],axis=1).max()+float(tree.query(x[0])[0])+1.
        near=tree.query_ball_point(x[0],radius)
        return float(cKDTree(x).query(tree.data[near])[0].min())
    for k,p in cloud.items():
        x=cart(p);mesh=ecef_codes(x);flat=flat_cells(p)
        oldgap=exact(old,x);wingap=exact(wt,x)
        assert not mesh&oc and not mesh&wc and not flat&ll and oldgap>5100 and wingap>5300,(k,oldgap,wingap)
        for other,q in cloud.items():
            if other>=k:continue
            y=cart(q)
            assert not mesh&ecef_codes(y) and not flat&flat_cells(q)
            assert not np.isfinite(cKDTree(x).query(y,distance_upper_bound=5100.001)[0]).any()
            pairs[k+' | '+other]=True
        groups[k]=dict(old=oldgap,windows=wingap,checked=len(p))
        print(k,round(oldgap,1),round(wingap,1),flush=True)
    return dict(groups=groups,disjoint_pairs=len(pairs),old=len(pts),windows=len(c))
def main():
    d,a,b,chosen=metadata();by=registry(chosen)
    cloud,report=labels(d,a,b,chosen,by)
    spec,pts,skip=layout224()
    assert len(pts)==1672 and len(skip)==13
    assert not {r['key']for r in chosen}&{v['key']for v in spec['rows']}
    assert not set(cloud)&{v['group']for v in spec['rows']}
    props=proximity(pts,cloud)
    print('space',save('geometry.json',dict(source=PIN,script=hashfile(OUT/'geometry.py'),headers=hashfile(OUT/'headers.py'),labels=report,
                selected=d['selected'],excluded=d['excluded'],space=props)))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-03/short_bias_agent/review366/headers.py

同文位置 后期/short_bias_agent/review366/headers.py

原文 SHA-256 dd3f83f520e714dd079569230ba60d644290c9b9f43fe9a76e3d79a54f28f7fe

~~~~~python
"""366 review. Only receipts, metadata and original asset bytes, no weights or score files."""
from pathlib import Path
import sys,hashlib,json,struct,zipfile,io,ast
from collections import defaultdict,Counter
from contextlib import ExitStack
from urllib.parse import parse_qs,urlparse
import numpy as np
OUT=Path(__file__).resolve().parent;P=OUT.parent.parent;N=P/'new_ground_agent'
assert OUT.name=='review366' and P.name=='terrain40' and OUT.resolve()==OUT
sys.path.insert(0,str(P))
from input224 import lib,S,load,index87,layout224,exclusion68,SPACE140
from common87 import fixed87
assert 'torch' not in sys.modules
PIN='15972e39cb9a7356d65391d64e1edf6411e1a64084b776168f9a41ffef9f4b5a'
A='1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086'
B='8f1ca86f23ebc7e91f3e164b4c320fe789922baeb016163aa4be789dc1c97bc7'
def hashfile(p):
    assert p.resolve()==p
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(k,v):
    f=OUT/k;assert f.resolve()==f and f.parent==OUT
    data=json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False).encode('utf-8')
    if f.exists():assert f.read_bytes()==data
    else:
        with f.open('xb')as h:h.write(data)
    return hashfile(f)
def metadata():
    src=P/'精细增量366.json';a=P/'扩域入选340.json';b=N/'增量预审52.json'
    assert hashfile(src)==PIN and hashfile(a)==A and hashfile(b)==B
    d=load(src);a=load(a);b=load(b)
    assert hashfile(P/'设计366.md')==d['design'] and hashfile(P/'设计366b.md')==d['revision']
    assert hashfile(P/'check366.py')==d['code']
    assert d['space']==SPACE140==a['space']==b['space'] and a['gate'] and not b['enabled']
    assert b['mode']=='train_only_prescreen' and b['prior']==1807
    items=a['extra']+b['extra']
    assert [v['idx']for v in items]==list(range(1672,1859))
    chosen=[v for v in items if v['origin']in {'HK','AT','NZ'}]
    assert [v['idx']for v in chosen]==d['selected']and len(chosen)==146
    assert [v['idx']for v in items if v not in chosen]==d['excluded']and Counter(v['origin']for v in items if v not in chosen)==dict(JP=26,US=9,FR=6)
    assert Counter(v['origin']for v in chosen)==dict(HK=101,AT=16,NZ=29)
    assert len({v['raw']for v in chosen})==len({v['key']for v in chosen})==146
    assert {v['group']for v in chosen}.isdisjoint(v['group']for v in items if v not in chosen)
    assert len({v['group']for v in chosen})==7
    assert len([v for v in chosen if v['idx']>=1807])==26
    return d,a,b,chosen
def registry(selected):
    need={v['raw']for v in selected}
    rr=[v for v in index87('路线分类',150)if v['SHA256']in need]
    assert len(rr)==len(need)==146
    by={r['SHA256']:r for r in rr}
    for v in selected:
        r=by[v['raw']]
        assert hashfile(S.locate(r['目标路径']))==v['raw']
        if 'version'in v:assert (v['version'],v['path'])==(r['版本ID'],r['目标路径'])
    return by
def read_tiff(f):
    head=f.read(16)
    assert head[:2]==b'II'
    big=head[2:4]==b'+\0';assert big or head[2:4]==b'*\0'
    fmt='<Q'if big else '<I'
    off=struct.unpack_from(fmt,head,8 if big else 4)[0]
    f.seek(off)
    n=struct.unpack('<Q'if big else '<H',f.read(8 if big else 2))[0]
    assert 5<n<1000
    values={};jobs=[]
    for _ in range(n):
        kind,dt,ct,v=struct.unpack('<HHQQ'if big else '<HHII',f.read(20 if big else 12))
        if kind in [256,257,258,277,339]:values[kind]=v
        if kind in [33550,34735]:
            assert ct>2 and dt in (3,12)
            jobs.append((v,ct,kind,'d'if dt==12 else'H'))
    for off,ct,k,w in sorted(jobs):
        f.seek(off)
        values[k]=struct.unpack('<'+str(ct)+w,f.read(ct*struct.calcsize(w)))
    v=values[34735]
    geo=dict((k,m)for k,_,_,m in zip(*[iter(v[4:])]*4))
    return values,geo
def main():
    d,a,b,chosen=metadata();by=registry(chosen)
    expected={'HK':'LiDAR-DTM-2020','NZ':'LiDAR-DEM-1m','AT':'ALS-DTM-1m'}
    lookup={v['raw']:v for v in chosen}
    stock={v['路径']:v for v in index87('资源',150)if v['类别']=='独立测绘'}
    links=defaultdict(dict);pool=defaultdict(dict);seen=set()
    for rec in index87('路线资源',150):
        k=rec['资源路径'];raw=rec['路线摘要']
        if k not in stock or raw not in by:continue
        v=lookup[raw];src=v['origin'];r=stock[k]
        assert r['产品']==expected[src] and r['SHA256']==rec['资源摘要'] and rec['版本ID']==by[raw]['版本ID']
        links[raw][k]=r['SHA256']
        if k not in seen:
            f=S.locate(k)
            assert f.stat().st_size==r['字节数'] and hashfile(f)==r['SHA256']
            seen.add(k)
        pool[src][k]=r
    assert len(links)==146 and all(links.values())
    for v in chosen:
        if 'resource_set_sha'in v:
            item=links[v['raw']]
            assert len(item)==v['resource_count'] and hashlib.sha256('\n'.join(k+' '+item[k]for k in sorted(item)).encode()).hexdigest()==v['resource_set_sha']
    checks={}
    for src,items in sorted(pool.items()):
        uris={v['来源'] for v in items.values()};checked=set();hist=Counter()
        for k,v in items.items():
            p=S.locate(k)
            if src!='HK'and not p.name.endswith('_0_16383.bin'):continue
            if src=='HK':
                with zipfile.ZipFile(p)as z:
                    field,=[x for x in z.namelist()if x.lower().endswith(('.tif','.tiff'))]
                    # Stream only the directory and metadata tags. Never create a second copy of the TIFF.
                    with z.open(field)as f:vals,geo=read_tiff(f)
            else:
                with p.open('rb')as f:vals,geo=read_tiff(f)
            assert geo[1025]==1 and vals[277]==1
            size=vals[33550][:2]
            if src=='HK':
                assert geo[2050]==6611 and geo[3076]==9001 and (vals[256],vals[257])==(1500,1200)
                assert np.allclose(size,[.5,.5],rtol=0,atol=1.e-6)
            else:
                assert size==(1.,1.)and geo[3072]==(3035 if src=='AT'else 2193)
                if src=='AT':assert (vals[256],vals[257])==(50001,50001)
                if src=='NZ':assert '/dem_1m/2193/' in v['来源']
            checked.add(v['来源'])
            hist[str((vals[256],vals[257],size))]+=1
        assert checked==uris,(src,len(checked),len(uris))
        checks[src]=dict(n=len(items),nheaders=len(checked),grid=dict(hist))
        print(src,checks[src],flush=True)
    f=load(P/'空间登记533.json')
    fr={r['路径']:r for v in f['rows'].values()for r in v['surface'].values()}
    assert len(fr)==36
    for k,r in fr.items():
        q=parse_qs(urlparse(r['来源']).query)
        lon,lat,east,north=map(float,q['BBOX'][0].split(','))
        assert q['CRS']==['CRS:84'] and hashfile(S.locate(k))==r['SHA256']
        assert all(abs(delta*3600/int(q[n][0])-1/3)<1.e-8 for delta,n in [(east-lon,'WIDTH'),(north-lat,'HEIGHT')])
    result=dict(script=hashfile(OUT/'headers.py'),source=PIN,a=A,b=B,headers=checks,originals=len(links),
                assets=len(seen),link_count=sum(map(len,links.values())),fr_reject=len(fr))
    print(save('headers.json',result))
if __name__=='__main__':main()
~~~~~

## 早期/并行诊断-03/short_bias_agent/review371/check.py

同文位置 后期/short_bias_agent/review371/check.py

原文 SHA-256 50c3ee3dfef42574c6ba02967054a7db4b341a656a76ffe64dc2aa88c8ea84df

~~~~~python
"""Static + synthetic read-only CPU verification. No trainer entry point or model outcome read."""
import os,sys
from pathlib import Path
os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
    MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',BLIS_NUM_THREADS='1')
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]
sys.path[:0]=[str(P),str(HERE.parent/'spatial_shared')]
import fit41
fit41.D='cpu'
import fit371b as F
F.D='cpu'
from match import sha,load,write
from fit371b import t,np,E
t.set_num_interop_threads(1)
assert t.get_num_threads()==t.get_num_interop_threads()==1 and not t.cuda.is_initialized() and F.arr([1]).device.type=='cpu'
PLAN='d03bdcd826e221df5c61ecd6e485bba23a1da91913338d32f12c590df5baa7f9'
def source():
    assert sha(P/'训练登记371b.json')==PLAN
    q=load(P/'训练登记371b.json')
    for k,v in q['code'].items():assert sha(P/k)==v
    extra=['fit41.py','fit54.py','fit59.py','fit371.py','forward372.py','grade373.py','audit373.py','设计357.md','设计370.md']
    for k in ['forward372.py','audit373.py']:
        s=(P/k).read_text('utf8')
        assert '训练登记371b.json'in s and '训练登记371.json'not in s
    for k,v in load(P/'训练登记274.json')['code'].items():assert sha(P/k)==v
    assert F.arr.__module__=='fit41'and F.trainset.__module__=='fit42'and F.make62.__module__=='fit62'
    return {k:sha(P/k)for k in extra}
def probe():
    rng=np.random.default_rng(371)
    # Every tail modulo 25 plus both window on/off thresholds.
    edges=np.r_[np.arange(51,76),149,150,151,299,300,301];n=(edges+4)//5
    z=np.arange(len(n));rows=[dict(r=dict(group=i//3)) for i in z]
    sizes=np.concatenate([np.diff(np.r_[np.arange(0,l,5),l])for l in edges])
    cnt=n.sum()
    pack=(n,np.repeat(z,n),rng.normal(size=cnt),rng.normal(size=cnt),rng.uniform(.1,3,size=cnt),sizes*.02,[z[::-1]])
    batches,mu,sd=F.trainset(rows,rng.normal(size=(cnt,200)),pack,z)
    b,=batches
    for idx,vals in [(4,n),(5,np.concatenate([np.diff(np.r_[np.arange(0,l,5),l])for l in n])),(6,(edges+24)//25)]:
        assert np.array_equal(b[idx].numpy(),vals)
    win=F.make62(b,b[1]);F.test371(b,win)
    net=F.nn.Sequential(F.nn.Linear(200,32),F.nn.SiLU(),F.nn.Linear(96,24),F.nn.SiLU(),F.nn.Linear(24,2))
    rr=F.apply62(net,b[0],win[0])[:,0]
    s=rr*10*b[3]-b[1][:,0]
    err=F.sumseg(s,b[5])
    loss=.65*(F.rad(err/1.7,b[6])*b[7]).sum()
    grad,=t.autograd.grad(loss,rr)
    field=err.detach().numpy().astype(float)
    lens=b[6].numpy()
    expected=np.concatenate([w*.65*a/(len(a)*1.7**2*np.sqrt(1+np.mean((a/1.7)**2)))for w,a in zip(b[7].numpy().astype(float),np.split(field,np.cumsum(lens)[:-1]),strict=True)])
    expected=np.repeat(expected,b[5].numpy())*10*b[3].numpy()
    gap=float(np.max(abs(grad.numpy()-expected)))
    assert gap<2e-6
    n=200;y=100+12*np.sin(np.arange(n+1)/13.)
    h=np.tile(y,(9,1));km=4.;q=dict(y=y,km=km)
    rate=np.repeat([4.,-4.,0.,0.,0.,0.,0.,0.],5)
    r=E.perkm(q,rate)
    assert not np.any(r)
    out=E.predict(q|dict(h=h),np.r_[r,r],E.describe(h,y,km))
    assert np.array_equal(out,y)
    u=np.add.reduceat(rate*.1,np.arange(0,len(rate),5))/1.7
    v=F.rad(t.tensor(u),t.tensor([len(u)]))
    prev=np.mean(np.sqrt(1+u**2)-1)
    assert float(v)>prev>0.
    return dict(synthetic_len=len(edges),max_grad_gap=gap,delta_profile=float(max(abs(y-out))),nonzero_blocks=2,
        old=float(prev),new=float(v),cuda=t.cuda.is_initialized(),threads=t.get_num_threads())
if __name__=='__main__':
    files=source();res=probe()
    data=dict(plan=PLAN,checked=files,code=sha(HERE/'check.py'),description=sha(HERE/'审查.md'),results=res)
    print(res,write(HERE/'checked.json',data))
~~~~~

## 早期/并行诊断-04/parallel385.py

同文位置 后期/parallel385.py

原文 SHA-256 ae470d25a9ed0c57a320ed15984f112b5ad65924c6d743f1a89fb4015ec30691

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
 locked={"short_bias_agent/interaction381/verified.json":"d910bcc03d2b0e3bffcb7813b1d2512bc314edf86237fbccabcf65d1a991222c","short_bias_agent/interaction381/seal.json":"600f9e7cf0434413cbee6093f80f00043e2fcbae6ba2268756684bf268ccef5b","short_bias_agent/interaction381/results.json":"a2cceb3cdec2254e8c5047d635c61cf3e935eb17b7418683e78af12716cb83dc","terrain_net_agent/texture380/配对封存380.json":"b191cd2c0b1b7dcdb3a7021dc6b0ba9ca26521e842fc21d7ce69aaf34f625041","terrain_net_agent/texture380/几何复核380.json":"c21dcb3eeb7d3960e3c07240c97439a5b343b6852e24c3c49a6de9faebf271a9","terrain_net_agent/texture385/纹理判定385.json":"ba41b5f4d71bc61c732b94fb68a5379ef18db66bb042823e87d7b6c794b33c66","terrain_net_agent/texture385/纹理封存385.json":"a9b8dec4d3187767dbfee691580431f7c19071b27326a67b24e58082dbbe5107"}
 for k,h in locked.items():assert sha(W/k)==h
 files={}
 for folder in sorted({str(Path(i).parent)for i in locked}):
  root=W/folder
  assert root.resolve()==root and not root.is_junction()
  for f in root.iterdir():
   if f.is_dir()or '551'in f.name or f.name.startswith(('QC','加拿大','canada','qc_')):continue
   assert f.suffix in ('.csv','.md','.py','.json','.npz')and f.is_file()
   if f.suffix=='.npz':assert f.name=='balance.npz'
   if f.suffix=='.py':compile(f.read_bytes(),f.name,'exec')
   files[f.relative_to(W).as_posix()]=sha(f)
 for name in ['parallel385.py','并行诊断说明04.md']:files[name]=sha(W/name)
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

## 早期/并行诊断-04/short_bias_agent/interaction381/probe.py

同文位置 后期/short_bias_agent/interaction381/probe.py

原文 SHA-256 3f63d0b70103076a53d27bc972281b3da9f07154429dacd3571684fa04e8a53f

~~~~~python
"""Predictions, pairs and controls, without reading terrain labels."""
import os,sys
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
D=Path(__file__).resolve().parent
O=D.parent/'oblique'
sys.path.insert(0,str(O))
from register import P,S,SEEDS,slot,PATHS,locked,sha,load,write,ExitStack,hashlib,np
from scipy.spatial import cKDTree
from forward275 import prep275,prep225,E,predict224,T274
from types import FunctionType
import time
PLAN='2ca6f3297848b5632789d5f074004d1dd0df0a9a3effa6fc391afc5a679ee71e'
MASK='df056cbc0e3c28beb4228c75563b17976100b56485930f5f93e8d38e1a2375de'
REG='6a3716d3aa29c69b4c3e82609ec0398e75f5653fa907bd2adf9517859c51f8a9'
R='7c24b5b915f5399e644bdcdbc252863a7c430ec49cefdb8d5bc8253b065c0bbc'
CAL=np.array([.85,1.6,1.6,.6]+[3.]*6)
def lag(n,f,d):
    top=(n[...,:-1]*f[...,1:]-f[...,:-1]*n[...,1:]).sum(axis=-1)
    return np.sign(d)*top/np.sqrt((1+(n*n).sum(axis=-1))*(1+(f*f).sum(axis=-1)))
def examples():
    center=np.arange(501)*.25+10.;center[0]=11
    n=np.r_[np.tile([0,1,2,-1,-2],100),0];f=np.r_[np.tile([0,1,-1,2,-2],100),0]
    def one(a,b):
        h=center+np.vstack((np.zeros_like(center),np.tile(a,(4,1)),np.tile(b,(4,1))))
        q=dict(y=center,h=h,p=np.column_stack([np.arange(len(center))*20/111195.,np.zeros_like(center)]),km=10.)
        u,v=np.diff(h[[1,5],245:251],axis=1)
        l=lag(u,v,1.)
        assert l==-lag(v,u,1.) and l==lag(-u[::-1],-v[::-1],-1.) and lag(u,u,1.)==lag(u,v,0.)==0.
        assert l==lag(np.diff(h[1,245:251]+10),np.diff(h[5,245:251]+10),1.)
        return E.features63(q),l
    a,l=one(n,f);b,m=one(-n[::-1],-f[::-1])
    assert l==-m and l>0 and all(np.array_equal(i[33:67],j[33:67])for i,j in zip(a,b,strict=True))
    return dict(equal=34,dim=200,first=l,second=m)
def signals(p,h,y,km,model):
    # Record the exact features of the existing CPU implementation without changing its return value.
    raw=E.features63;buf=[]
    def tap(q,symmetric):
        r=raw(q,symmetric);buf.extend(r);return r
    fn=FunctionType(E.correction63.__code__,dict(E.correction63.__globals__,features63=tap))
    b=fn(p,h,y,km,model,True)
    if not buf:buf=raw(dict(p=p,h=h,km=km,y=y))
    _,mu,sd=model
    both=[]
    for a in buf:
        x=np.clip((a-mu)/sd,-5.,5.)
        r=E.forward59(a,*model,'window')[:,0]*.1
        both.append(np.column_stack([r,x]))
    return b,both
def events(h,y,b,feat):
    n=len(y)-1
    idx=np.arange(0,n-4,5)
    idx=np.union1d(idx,n-5-idx)
    idx=idx[(idx>=2)&(idx+7<=n)]
    x=np.stack([h[0],h[1:5].mean(0),h[5:9].mean(0),y,b])
    d=x[:,idx+5]-x[:,idx]
    sel=abs(d[3])>=.5
    idx=idx[sel];d=d[:,sel]
    pos=idx[:,None]+np.arange(5)
    N,F,B=np.diff(x[[1,2,4]],axis=1)[:,pos]
    L=lag(N,F,d[3])
    assert np.max(abs(L+lag(F,N,d[3])),initial=0)<1e-12
    fixed=(abs(B)).sum(1)*.5
    shift=.5*np.sign(d[3])*(abs(B[:,:2]).sum(1)-abs(B[:,-2:]).sum(1))
    right=(n-1-pos)//5;left=pos//5
    # Accumulate each aligned feature over its exact five-edge overlap.
    mid=np.zeros((len(idx),201))
    for a in range(5):
        mid+=(feat[0][left[:,a]]+feat[1][right[:,a]])*.1
    c=np.column_stack([fixed,abs(d[3]),abs(d[4]),mid[:,0],(abs(d[:3])-abs(d[3])).T,abs(d[:3]-d[3]).T])
    v=np.flatnonzero(abs(L)>=.04)
    return len(idx),dict(pos=idx[v],sign=np.sign(d[3,v]),grade=np.searchsorted([2,5],abs(d[3,v]),side='right'),
        L=L[v],N=N[v],F=F[v],C=c[v],Z=mid[v,1:],shift=shift[v])
def match(e):
    x=e['C']/CAL;idx=e['pos'];l=e['L'];z=e['Z']
    rows=np.column_stack([x,abs(l)/.25,2*e['sign'],2*e['grade']])
    a=np.flatnonzero(l>0);b=np.flatnonzero(l<0)
    if not len(a)or not len(b):return []
    t=cKDTree(rows[b]);cand=[]
    for start in range(0,len(a),50):
        piece=a[start:start+50]
        good=t.query_ball_point(rows[piece],1.,p=np.inf)
        for i,g in zip(piece,good,strict=True):
            if not len(g):continue
            j=b[g];j=j[abs(idx[i]-idx[j])>=10]
            if not len(j):continue
            dz=z[j]-z[i]
            dist=np.einsum('ij,ij->i',dz,dz)/200
            cost=dist/.85**2+np.mean((x[i]-x[j])**2,axis=1)+((l[i]+l[j])/.25)**2
            for k in np.flatnonzero(dist<=.85**2):
                u=int(j[k])
                cand.append((round(float(cost[k]),9),int(idx[i]),int(idx[u]),int(i),u))
    bad=np.zeros(int(idx.max())+5,bool);pick=[]
    for cost,p,q,i,j in sorted(cand):
        if bad[p]or bad[q]:continue
        pick.append((i,j))
        for k in (p,q):bad[max(0,k-4):k+5]=True
    return pick
def prepare():
    assert sha(D/'plan.md')==PLAN and sha(O/'register.py')==REG and sha(O/'mask.json')==MASK
    info=locked();assert 'torch'not in sys.modules
    return info
def run():
    start=time.monotonic()
    info=prepare()
    example=examples()
    nets,s=prep275(R);priors,u=prep225(T274);assert u==s
    nine=P/'原位九列224.npz';assert sha(nine)==load(P/'原位取样224.json')['files'][nine.name]
    geom=load(S/'counts357.json')['geometry_sha256']
    pair=[];cov=[];balance={};peak=0.
    with ExitStack()as st:
        geo=[st.enter_context(np.load(f,allow_pickle=False))for f in PATHS]
        dem=st.enter_context(np.load(nine,allow_pickle=False))
        for cnt,r in enumerate(info['selected']):
            i=r['i'];j=r['j'];km=r['km'];a,b=slot(i)
            assert i in s['splits'][j]['train'] and i not in s['splits'][j]['test']
            p=geo[a]['p'+str(b)];h=dem[str(i)];n=len(p)-1
            assert hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()==geom[str(i)]
            for seed in SEEDS:
                t=priors[j]['T',seed];model=nets[j][f'274Rs{seed}']
                y=predict224(p,h,km,t,'T');B,feat=signals(p,h,y,km,model)
                total,e=events(h,y,B,feat)
                raw,rev=events(h[:,::-1],y[::-1],B[::-1],feat[::-1])
                assert total==raw
                for key in rev:rev[key]=rev[key][::-1]
                rev['pos']=n-5-rev['pos'];rev['sign']*=-1
                for key in ['N','F']:rev[key]=-rev[key][:,::-1]
                for key in rev:
                    assert rev[key].shape==e[key].shape
                    peak=max(peak,np.max(abs(rev[key]-e[key]),initial=0.))
                assert peak<1.e-8,peak
                picks=match(e);assert picks==match(rev)
                co=dict(**r,seed=seed,edges=n,eligible=total,scored=len(e['L']),positive=int((e['L']>0).sum()),pairs=len(picks))
                cov.append(co)
                if not picks:continue
                a1,b1=np.array(picks).T
                diff=np.column_stack([(e['C'][a1]-e['C'][b1])/CAL,e['Z'][a1]-e['Z'][b1]])
                assert np.max(abs(diff[:,:10]))<=1+1e-9 and np.max(np.mean(diff[:,10:]**2,axis=1))<=.85**2+1e-8
                balance[f'{seed}_{i}']=diff.mean(axis=0)
                for x,z in picks:
                    assert e['grade'][x]==e['grade'][z] and e['sign'][x]==e['sign'][z]
                    sgn=int(e['sign'][x])
                    la=lag(e['N'][x],e['F'][z],sgn);lb=lag(e['N'][z],e['F'][x],sgn)
                    pair.append(dict(i=i,j=j,seed=seed,a=int(e['pos'][x]),b=int(e['pos'][z]),sign=sgn,grade=int(e['grade'][x]),
                        Lp=e['L'][x],Lm=e['L'][z],mock_plus=la,mock_minus=lb,Vp=e['C'][x,0],Vm=e['C'][z,0],
                        shiftp=e['shift'][x],shiftm=e['shift'][z],request_p=e['C'][x,3],request_m=e['C'][z,3]))
            if cnt%100==0:print(cnt,len(pair),round(time.monotonic()-start,1),flush=True)
    assert len(cov)==685*3 and 'torch'not in sys.modules
    files={p:write(D/p,t)for p,t in [('coverage.csv',cov),('pairs.csv',pair)]}
    key=D/'balance.npz'
    with key.open('xb')as fd:np.savez(fd,**balance)
    files[key.name]=sha(key)
    print(write(D/'seal.json',dict(design=PLAN,mask=MASK,registration=REG,code=sha(D/'probe.py'),weights=[T274,R],
        families=info['families'],routes=info['chosen'],examples=example,pairs=len(pair),max_reverse=peak,files=files)))
if __name__=='__main__':run()
~~~~~

## 早期/并行诊断-04/short_bias_agent/interaction381/recheck.py

同文位置 后期/short_bias_agent/interaction381/recheck.py

原文 SHA-256 90a667a3f6473bb7ac918378bab6e8696ae0c0cca115b1d03c34f6e1b4f77672

~~~~~python
"""Independent slope cross-correlation, TV and equal-family reaggregation on legal matched training rows."""
from pathlib import Path
import sys,csv,os,itertools,math
from collections import defaultdict
from contextlib import ExitStack
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
D=Path(__file__).resolve().parent
O=D.parent/'oblique';sys.path.insert(0,str(O))
from register import P,SEEDS,slot,PATHS,sha,load,write,locked,np,hashlib
from plain224 import predict224
import engine63 as E
PIN='a2cceb3cdec2254e8c5047d635c61cf3e935eb17b7418683e78af12716cb83dc'
def cross(a,b):
    k=np.correlate(b,a,'full')
    return (k[5]-k[3])/math.sqrt((1+a@a)*(1+b@b))
def run():
    assert sha(D/'results.json')==PIN
    result=load(D/'results.json');assert not result['passed'] and sha(D/'seal.json')==result['seal']
    seal=load(D/'seal.json')
    assert sha(O/'mask.json')==seal['mask']and sha(O/'register.py')==seal['registration']
    for k,v in seal['files'].items():assert sha(D/k)==v
    assert sha(D/'score.py')==result['analysis'] and sha(D/'probe.py')==seal['code']
    spec=load(P/'空间冻结140.json');meta={v['i']:v for v in locked()['selected']}
    hname='原位九列224.npz'
    assert sha(P/hname)==load(P/'原位取样224.json')['files'][hname]
    # Deterministic per-family replay check of T and the unmodified profile.
    picks=defaultdict(list)
    with (D/'coverage.csv').open(encoding='utf-8-sig',newline='')as f:
        for r in csv.DictReader(f):
            if int(r['pairs'])>0:picks[r['group']].append((float(r['km']),int(r['i'])))
    sample={min(v)[1]for v in picks.values()};nets={};seen=set()
    stats=defaultdict(list);count=0;peak=0.;rep=0;ties=0
    with ExitStack()as pool:
        raw=[pool.enter_context(np.load(f,allow_pickle=False))for f in PATHS]
        hfile=pool.enter_context(np.load(P/hname,allow_pickle=False))
        reader=csv.DictReader(pool.enter_context((D/'pairs.csv').open(encoding='utf-8-sig',newline='')))
        for idx,rows in itertools.groupby(reader,key=lambda v:int(v['i'])):
            m=meta[idx];j=m['j'];fold=spec['splits'][j]
            assert idx in fold['train']and idx not in fold['test']and idx not in seen
            seen.add(idx)
            ai,bi=slot(idx);h=hfile[str(idx)];z=raw[ai]['z'+str(bi)]
            assert hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest()==result['touched'][str(idx)]
            if idx>=1297:
                z=np.convolve(z,[.04,.08,.12,.16,.2,.16,.12,.08,.04],'same')
            # Every covered z edge is at least four samples from both ends.
            a,b=[np.diff((h[k]+h[k+1]+h[k+2]+h[k+3])/4.)for k in (1,5)]
            for s,items in itertools.groupby(rows,key=lambda v:int(v['seed'])):
                if idx in sample:
                    if (j,s)not in nets:
                        with np.load(P/f'原位224Ts{s}_{j}.npz',allow_pickle=False)as f:t={k:f[k].astype(float)for k in f.files}
                        net=E.model63(load(P/f'级联274Rs{s}_{j}.json'));nets[j,s]=(t,net)
                    t,net=nets[j,s];p=raw[ai]['p'+str(bi)]
                    y=predict224(p,h,m['km'],t,'T');B=E.correction63(p,h,y,m['km'],net)
                used=set()
                for item in items:
                    first,last=int(item['a']),int(item['b']);d=int(item['sign']);count+=1
                    assert abs(first-last)>=10 and int(item['j'])==j
                    values=[]
                    for k,tag in [(first,'p'),(last,'m')]:
                        assert k>=2 and k+7<=len(a)
                        hit=set(range(k,k+5));assert used.isdisjoint(hit);used.update(hit)
                        v=float(item['V'+tag]);shift=float(item['shift'+tag])
                        if idx in sample:
                            assert d==np.sign(y[k+5]-y[k])
                            dy=abs(np.diff(B[k:k+6]))
                            peak=max(peak,abs(v-.5*sum(dy)),abs(shift-.5*d*(sum(dy[:2])-sum(dy[3:]))))
                            rep+=1
                        diff=abs(np.diff(z[k*2:k*2+11]))
                        target=.5*sum(diff)-v
                        phase=.5*d*(sum(diff[:5])-sum(diff[5:]))-shift
                        n,f=a[k:k+5],b[k:k+5]
                        measured=d*cross(n,f)
                        peak=max(peak,abs(measured-float(item['L'+tag])))
                        values.append((target,phase,n,f))
                    (x,y1,n1,f1),(u,y2,n2,f2)=values
                    fake1=d*cross(n1,f2);fake2=d*cross(n2,f1)
                    peak=max(peak,abs(fake1-float(item['mock_plus'])),abs(fake2-float(item['mock_minus'])))
                    orient=np.sign(float(item['mock_plus'])-float(item['mock_minus']))
                    if abs(fake1-fake2)<1e-12:ties+=1
                    else:assert orient==np.sign(fake1-fake2)
                    stats[s,idx].append((x-u,(x-u)*orient,y1-y2))
    assert count==seal['pairs'] and peak<1e-8 and seen==set(map(int,result['touched']))
    for r in result['groups']:
        sets=defaultdict(list);pair_count=0
        for (s,i),v in stats.items():
            if s==r['seed'] and (not r['short']or meta[i]['km']<10):
                sets[meta[i]['group']].append([math.fsum(x)/len(x)for x in zip(*v)])
                pair_count+=len(v)
        assert len(sets)==r['families'] and pair_count==r['pairs']
        exact=np.asarray([np.mean(sets[g],axis=0)for g in sorted(sets)])
        ix=np.random.default_rng(381).integers(0,len(sets),size=(4096,len(sets)))
        bootstrap=exact[ix].mean(axis=1)
        for k,label in enumerate(['primary','swapped','location']):
            a=r['stats'][label]
            peak=max(peak,abs(exact[:,k].mean()-a['mean']),*abs(np.percentile(bootstrap[:,k],[2.5,97.5])-[a['lo'],a['hi']]))
        z=r['stats']['primary']
        assert r['checks']['coverage']and r['checks']['balance']and z['lo']<0<z['hi']and abs(z['mean'])<.1
        assert abs(z['mean'])<abs(r['stats']['swapped']['mean']) and not r['passes']
    assert peak<1e-8 and 'torch'not in sys.modules
    ans=dict(key=PIN,code=sha(D/'recheck.py'),routes=len(seen),pairs=count,profile_sample_routes=len(sample),
        replayed_windows=rep,family_comparisons=6,nearly_tied=ties,max_gap=peak)
    print(ans,write(D/'verified.json',ans))
if __name__=='__main__':run()
~~~~~

## 早期/并行诊断-04/short_bias_agent/interaction381/score.py

同文位置 后期/short_bias_agent/interaction381/score.py

原文 SHA-256 11738f135fa5bcfadec4b0543ee697c6d3a07ece79d5c2ebf8fce48d8e4ab5a5

~~~~~python
"""After-lock 80 m training-reference test at exactly the registered positions."""
from probe import D,O,SEEDS,np,PATHS,slot,ExitStack,sys,sha,load,write,prepare,hashlib
from collections import defaultdict
import csv,importlib.util
REF='7b5d1115444691b375b90b4f13bff07c933adf1bbfab4022ba9b3e6cf3305be5'
def read(k):
    with (D/k).open(encoding='utf-8-sig',newline='')as fd:return list(csv.DictReader(fd))
def verify(key):
    assert sha(D/'seal.json')==key
    manifest=load(D/'seal.json')
    assert manifest['code']==sha(D/'probe.py') and manifest['design']==sha(D/'plan.md')
    for k,v in manifest['files'].items():assert sha(D/k)==v
    assert sha(O/'grade.py')==REF
    sl=importlib.util.spec_from_file_location('oblique_grade',O/'grade.py')
    old=importlib.util.module_from_spec(sl);sl.loader.exec_module(old)
    return prepare(),old.reference
def assess(seed,small,meta,cov,rows,balance):
    ids=[i for i,r in meta.items()if (not small or r['km']<10)]
    def count(k):return sum(int(cov[i,seed][k])for i in ids)
    families=defaultdict(list);weights={};controls=[];data=[]
    for i in ids:
        pos=rows[i,seed]
        assert len(pos)==int(cov[i,seed]['pairs'])
        if pos:families[meta[i]['group']].append(i)
    rng=np.random.default_rng(381);den=float(len(families))
    for group,v in sorted(families.items()):
        z=[];f=[]
        for i in sorted(v):
            x=np.array(rows[i,seed]);z.append(x.mean(axis=0))
            f.append(balance[f'{seed}_{i}'])
            weights[i]=x[:,0]/(len(x)*len(v)*den)
        controls.append(np.mean(f,axis=0));data.append(np.mean(z,axis=0))
    ctr=np.mean(controls,axis=0)
    val=np.array(data)
    index=rng.integers(len(val),size=(4096,len(val)))
    draw=val[index].mean(axis=1);means=val.mean(axis=0)
    lo,hi=np.quantile(draw,[.025,.975],axis=0)
    null=np.quantile(abs(draw[:,0])-abs(draw[:,1]),[.025,.975])
    w=np.concatenate(list(weights.values()))
    assert abs(w.sum()-means[0])<1e-8
    r=0
    for _ in range(64):
        noise=rng.integers(0,2,size=(64,len(w)),dtype=np.int8)*2-1
        r+=int((abs(noise@w)>=abs(means[0])-1e-12).sum())
    p=(r+1)/4097.
    stats={name:dict(mean=mean,lo=low,hi=high)for name,mean,low,high in zip(
        ['primary','swapped','location','B_gap','G_gap','requested','L_gap','raw_high','raw_low'],means,lo,hi,strict=True)}
    nr,nf,npair=len(weights),len(families),len(w)
    edges=count('edges');selected=10*npair/edges
    enough=all(a>=b for a,b in zip([nr,nf,npair,selected],([90,20,180,.02]if small else [300,50,2000,.02])))
    rms=float(np.mean(ctr[10:]**2)**.5);mx=float(np.max(abs(ctr[:10])))
    balanced=rms<=.15 and mx<=.25
    check=dict(coverage=enough,balance=balanced,magnitude=bool(abs(means[0])>=.1),
        interval=bool(lo[0]*hi[0]>0),control=bool(null[0]>0),p=p<.05)
    out=dict(seed=seed,short=small,lines=len(ids),family_total=len({meta[i]['group']for i in ids}),
        used=nr,families=nf,pairs=npair,edges=edges,edge_fraction=selected,eligible=count('eligible'),scored=count('scored'),
        positive=count('positive'),pair_fraction=2*npair/count('eligible'),pair_fraction_scored=2*npair/count('scored'),
        balance_rms=rms,max_control=mx,controls=ctr[:10].tolist(),stats=stats,control_interval=null.tolist(),
        random_p=p,checks=check,passes=all(check.values()))
    print(seed,small,'coverage',nr,nf,npair,round(selected,5),'balance',round(rms,4),round(mx,4),check,
        'D L/H',round(means[0],4),round(lo[0],4),round(hi[0],4),'negative',round(means[1],4),
        'phase',round(means[2],4),'p',round(p,4),flush=True)
    return out
def run(key):
    info,reference=verify(key)
    c=read('coverage.csv')
    meta={r['i']:r for r in info['selected']}
    cov={(int(r['i']),int(r['seed'])):r for r in c}
    assert len(cov)==len(c)==2055 and set(cov)=={(i,s)for i in meta for s in SEEDS}
    records=defaultdict(list);outcomes=defaultdict(list);used={};seen=defaultdict(list)
    for r in read('pairs.csv'):
        i=int(r['i']);assert int(r['j'])==meta[i]['j']
        records[i].append(r)
    with ExitStack()as st:
        arr=[st.enter_context(np.load(f,allow_pickle=False))for f in PATHS]
        for i,items in sorted(records.items()):
            a,b=slot(i)
            z=arr[a]['z'+str(b)]
            used[str(i)]=hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest()
            if i>=1297:z=reference(z)
            edges=abs(np.diff(z))
            for r in items:
                k=int(r['seed']);sgn=int(r['sign']);n=int(cov[i,k]['edges'])
                u,v=int(r['a']),int(r['b'])
                assert abs(u-v)>=10 and len(edges)==2*n and 2<=min(u,v)and max(u,v)+7<=n
                assert sgn in [-1,1]
                seen[i,k].extend([u,v])
                def tv(j):
                    d=edges[2*j:2*j+10]
                    return d.sum()/2.,sgn*(d[:5].sum()-d[5:].sum())/2.
                a1,a2=tv(u);b1,b2=tv(v)
                va,vb=float(r['Vp']),float(r['Vm'])
                d=(a1-va)-(b1-vb)
                l1,l2=float(r['Lp']),float(r['Lm'])
                assert l1>=.04 and l2<=-.04 and abs(l1+l2)<=.25+1e-9
                mock=np.sign(float(r['mock_plus'])-float(r['mock_minus']))
                shift=a2-b2-float(r['shiftp'])+float(r['shiftm'])
                outcomes[i,k].append((d,mock*d,shift,va-vb,a1-b1,float(r['request_p'])-float(r['request_m']),l1-l2,a1-va,b1-vb))
    for k,x in cov.items():
        ix=np.sort(seen[k])
        assert len(ix)==2*int(x['pairs']) and np.all(np.diff(ix)>=5)
    with np.load(D/'balance.npz',allow_pickle=False)as b:
        summary=[assess(seed,small,meta,cov,outcomes,b)for seed in SEEDS for small in (False,True)]
    agreed=len(set(np.sign(r['stats']['primary']['mean'])for r in summary))==1
    doc=dict(seal=key,analysis=sha(D/'score.py'),ref=REF,touched=used,groups=summary,same_sign=agreed,
        passed=agreed and all(r['passes']for r in summary))
    assert 'torch'not in sys.modules
    print(write(D/'results.json',doc))
if __name__=='__main__':run(*sys.argv[1:])
~~~~~

## 早期/并行诊断-04/terrain_net_agent/texture380/audit380.py

同文位置 后期/terrain_net_agent/texture380/audit380.py

原文 SHA-256 ec1c340998335e486553a675ccebe610efbd553d3a040c3e0fdf55b0f679dd79

~~~~~python
"""Recheck geometry and stopping decision. This file never opens any reference or model profile."""
from match380 import *
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

LOCK="b191cd2c0b1b7dcdb3a7021dc6b0ba9ca26521e842fc21d7ce69aaf34f625041"


def alt(u,p,km):
    n=len(p)-1
    size=km*1000.
    bins=max(1,round(size/200))
    loc=np.arange(n)
    x=(loc*bins)//n
    y=np.minimum(n,(x+1)*n-loc*bins)/bins
    y=np.minimum(1.,y)
    overlap=csr_matrix((np.r_[y,1-y],(np.r_[x,np.minimum(bins-1,x+1)],np.r_[loc,loc])),shape=(bins,n))
    assert np.max(abs(np.ravel(overlap.sum(axis=1))-n/bins))<1e-9
    dif=np.diff(u[0])
    net=abs(overlap@dif)*bins/size
    gross=(overlap@abs(dif))*bins/size
    curvature=np.zeros(n+1)
    for j in [1,3]:
        curvature+=((9*u[j]+9*u[j+1]-16*u[0]-u[j+4]-u[j+5])/9)**2
    plane=np.hypot(u[5]-u[6],u[7]-u[8])/90.
    phase=abs((p*3600-.5)-np.rint(p*3600-.5))
    dp=np.diff(p,axis=0)
    dx=dp[:,0]*np.cos(np.deg2rad((p[1:,1]+p[:-1,1])/2))
    theta=np.angle(dx+dp[:,1]*1j)
    angles=abs(np.rad2deg(np.angle(np.exp(1j*np.diff(theta)))))
    valid=abs(dx)+abs(dp[:,1])>0
    angles[~(valid[1:]&valid[:-1])]=0.
    q=np.column_stack([plane,np.r_[0,angles,0],phase,curvature])
    return np.column_stack([net,gross,overlap@((q[1:]+q[:-1])*.5)*bins/n])


def cost(u,pairs):
    if not pairs:
        return 0.
    idx=np.asarray(pairs)
    e=(u[idx[:,0],:-1]-u[idx[:,1],:-1])/CAL
    assert abs(e).max()<1+1e-10
    return float((e**2).sum())


def support(v,idx,old):
    q=[]
    for t in v:
        i=t["i"]
        if not idx[str(i)]:
            continue
        for j,k in idx[str(i)]:
            x=old[str(i)][1]
            q.append((t["joint"],i,x[j][:-1],x[k][:-1]))
    nf=len(set(t[0]for t in q))
    ng=Counter(f for f,i in set(t[:2]for t in q))
    nl=Counter(i for f,i,x,y in q)
    w=np.array([1./(nf*ng[f]*nl[i])for f,i,x,y in q])
    X=np.asarray([t[2:]for t in q])
    assert abs(w.sum()-1)<1e-12
    u=np.tensordot(w,X,axes=([0],[0]))
    v=np.tensordot(w,X*X,axes=([0],[0]))-u**2
    return dict(nf=nf,n=len(q),smd=((u[1]-u[0])/np.sqrt(v.mean(0))).tolist())


def run():
    report=OUT/"配对封存380.json"
    assert sha(report)==LOCK
    r=json.loads(report.read_bytes())
    assert not r["allow"] and sha(OUT/"几何配对380.json")==r["geometry"]
    t=json.loads((OUT/"几何配对380.json").read_bytes())
    assert sha(OUT/"inputs380.py")==t["inputs"] and sha(OUT/"match380.py")==t["script"]
    a,meta,nine,*_=get()
    good=[q for q in t["rows"]if q["reason"]=="eligible"]
    xy=max(q["xy_m"]for q in good)
    dz=max(q["z_m"]for q in good)
    summaries={}
    for tag in MAIN:
        z=support([q for q in good if tag in panels(q)],t["pairs"],t["stats"])
        b=r["panels"][tag]
        assert z["n"]==b["pairs"] and z["nf"]==b["matched"]["n"][2]
        assert np.max(abs(np.array(z["smd"])-b["smd"]))<1e-10
        assert np.max(abs(np.asarray(z["smd"])))>.25
        summaries[tag]=z
    name="原位九列224.npz"
    err=0.
    delta=[]
    off=0
    with np.load(path(60,name,nine["files"][name]),allow_pickle=False)as m:
        for source,n in INPUTS:
            with np.load(path(15,source,meta[source]),allow_pickle=False)as d:
                for j in range(n):
                    key=str(j+off)
                    if key not in t["pairs"]:
                        continue
                    p=d["p"+str(j)].astype(float)
                    h=m[key].astype(float)
                    km=a[j+off]["km"]
                    u=np.array(t["stats"][key][1])
                    w=alt(h,p,km)
                    err=max(err,float(abs(u-w).max()))
                    assert err<1e-7
                    left,right=tail(u[:,-1])
                    x=np.max(abs(u[left,None,:-1]-u[None,right,:-1])/CAL,axis=2)
                    maxn=int(np.count_nonzero(maximum_bipartite_matching(csr_matrix(x<=1))>=0))
                    pairs=t["pairs"][key]
                    assert maxn==len(pairs)
                    reverse=matrix(h[:,::-1],p[::-1],km)
                    reversed_pairs={(len(u)-1-k,len(u)-1-l)for k,l in match(reverse)[2]}
                    if reversed_pairs!=set(map(tuple,pairs)):
                        gap=abs(cost(u,pairs)-cost(u,sorted(reversed_pairs)))
                        delta.append(dict(i=int(key),original=len(pairs),back=len(reversed_pairs),gap=gap,
                             diff=len(reversed_pairs-set(map(tuple,pairs))),short="常规短"in panels(a[j+off])))
            off+=n
    assert len(delta)==r["pair_reversal"]
    out=dict(lock=LOCK,code=sha(Path(__file__).resolve()),xy_m=xy,max_z_m=dz,geometry_error=err,
              controls=summaries,reverse_differences=delta,allow=False)
    print(out)
    print(save("几何复核380.json",out))


if __name__=="__main__":
    run()
~~~~~

## 早期/并行诊断-04/terrain_net_agent/texture380/inputs380.py

同文位置 后期/terrain_net_agent/texture380/inputs380.py

原文 SHA-256 d241ed9e3f3e7838856d60ea87e7e02df0f115cf20bb90af4f9d049add2cb600

~~~~~python
"""Only public development inputs used. Ground profiles and model outputs stay closed here."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import file_digest
import json,csv,sys
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=Path("<local-path>")
PLAN="6c533ea17b913696b6754c99ef772aac8a5f3a894089a736429135cea69e7768"
INPUTS=(("development40.npz",1223),("extra44.npz",35),("extra51.npz",39))


def sha(f):
    assert f.resolve()==f and f.is_file()
    with f.open('rb') as h:
        return file_digest(h,"sha256").hexdigest()


def path(d,k,h):
    p=ROOT/(f"1.5.0研究-{d}" if d else "采集接续-510")/k
    assert sha(p)==h,k
    return p


def obj(*args):
    return json.loads(path(*args).read_bytes())


def table(d,m,k,cols=None):
    with path(d,k,m["files"][k]).open(encoding="utf-8-sig",newline="") as f:
        return [{j:r[j]for j in cols} if cols else dict(r)for r in csv.DictReader(f)]


def save(k,obj):
    p=OUT/k
    assert p.parent==OUT and p.resolve()==p
    s=json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=1)
    if p.exists():
        assert p.read_text("utf8")==s
    else:
        with p.open("x",encoding="utf8")as f:
            f.write(s)
    return sha(p)


def get():
    assert __debug__ and sha(OUT/"设计380.md")==PLAN
    meta=obj(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    base=obj(15,"扩样折52.json",meta["扩样折52.json"])["rows"]
    space=obj(39,"空间冻结140.json","e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65")
    nine=obj(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")
    blocked=set(nine["missing"])
    hard=set(space["splits"][16]["test"])
    assert len(base)==1297 and len(blocked)==13 and max(blocked)<1297 and len(hard)==87
    docs=[obj(16,"地面原线索引70.json","716cbb1b34f39c016df3ae438ffd79879ba1b38a838a53e0726e67afdb577de6"),
          obj(16,"补充索引70.json","6c932adaf684ffc13c7b38b528e766f381109e1c66d44923bf22f447eba1b47b")]
    assert set(docs[0]["providers"])=={"RGE Alti IGN"}
    h114=obj(29,"测绘对照114.json","97860e79d5631c73bfb483a9e72926f6eee9d7c03e7ab1e31309447cf9d4e048")
    h508=obj(0,"贝桑松对照508.json","5faabf6ac1e5e8d1c20f0bb4f58e4e003de6279b215609e8e15b2d6993ed7874")
    fold={}
    for n,s in enumerate(space["splits"][:10]):
        assert s["minimum_m"]>5100.
        assert not {space["rows"][i]["group"]for i in s["test"]}&{space["rows"][i]["group"]for i in s["train"]}
        for i in s["test"]:
            assert i not in fold
            fold[i]=n
    assert set(fold)==set(range(1297))
    old={}
    for n,k in enumerate(["尺度覆盖70.csv","尺度补查70.csv"]):
        for r in table(16,docs[n],k):
            i=int(r["i"])
            if i in old:
                assert n and old[i]["result"]!="matched"
            old[i]=dict(r,supplement=n)
    assert len(old)==1297
    flags={}
    for r in table(29,h114,"测绘折线114.csv",["i","key","source","step","level","km"]):
        i=int(r["i"])
        if i<1297 and r["source"]=="FR" and r["step"]=="20":
            assert i not in flags
            flags[i]=dict(r,site='FR')
    assert len(flags)==433
    for r in table(0,h508,"贝桑松来源508.csv",["i","key","level","km","version","max_xy"]):
        i=int(r["i"])
        assert i not in flags
        flags[i]=dict(r,site='BES')
    assert len(flags)==466
    catalog={}
    for i,v in enumerate(base):
        q=space["rows"][i]
        assert q["key"]==v["key"]==old[i]["key"] and old[i]["group"]==v["group"]
        assert abs(float(q["km"])-v["km"])<1e-6
        r=dict(i=i,key=v["key"],km=v["km"],group=v["group"],joint=q["group"],fold=fold[i],level=v["level"],
               hard=i in hard,site='none',reason='not_paired_fr')
        catalog[i]=r
        if i not in flags:
            continue
        u=flags[i]
        assert u["key"]==v["key"]and u["level"]==v["level"] and abs(float(u["km"])-v["km"])<1e-6
        r["site"]=u["site"]
        x=old[i]
        if i in blocked:
            r["reason"]="protected"
            continue
        if x["result"]!="matched" or x["evidence"]not in ("points","relinked_IGN"):
            r["reason"]="source_"+x["evidence"]
            continue
        if float(x["max_xy_m"])>.1 or float(x["max_z"])>1e-4:
            r["reason"]="registration"
            continue
        key=v["key"]
        src=docs[x["supplement"]]["inputs"][key]
        f=h114["refs"][key]if u["site"]=="FR"else h508["proof"][key]
        if u["site"]=="BES":
            assert f["version"]==u["version"] and float(u["max_xy"])<.1
        if f["version"]!=x["version"]:
            r["reason"]="different_version"
            continue
        assert src and f["tiles"]and not set(src.values())&set(f["tiles"].values())
        if u["site"]=="FR":
            assert all("IGN/RGE-ALTI/"in t.replace("\\","/") for t in f["tiles"])
        assert all(t.lower().endswith(".json")for t in src)
        r.update(reason="eligible",version=x["version"],evidence=x["evidence"],supplement=x["supplement"],
             xy_m=float(x["max_xy_m"]),z_m=float(x["max_z"]))
    return catalog,meta,nine,docs,h114,h508


def panels(v):
    tags=["全部",v["level"]]
    if v["level"]=="常规":
        tags.append("常规"+("短" if v["km"]<10 else "中" if v["km"]<30 else "长"))
    if v["hard"]:
        tags.append("困难")
        if v["km"]<10:
            tags.append("困难短")
    return tags


def count(a):
    return [len(a),len({x["group"]for x in a}),len({x["joint"]for x in a})]


if __name__=="__main__":
    rows,*_=get()
    print(Counter(r["reason"]for r in rows.values()))
    for tag in ["全部","常规","常规短","困难","困难短","挑战","低"]:
        a=[v for v in rows.values()if tag in panels(v)]
        b=[v for v in a if v["site"]!="none"]
        c=[v for v in b if v["reason"]=="eligible"]
        print(tag,count(a),count(b),count(c),Counter(x["evidence"]for x in c))
~~~~~

## 早期/并行诊断-04/terrain_net_agent/texture380/match380.py

同文位置 后期/terrain_net_agent/texture380/match380.py

原文 SHA-256 1bdc5d83a37e5cec9930fee76cc5b12eb65bc443c2c18e2b6e31b8ccd90c5e45

~~~~~python
"""Non-overlapping texture contrasts on locked JAXA nine-column data. No scores here."""
from inputs380 import *
from scipy.optimize import linear_sum_assignment
CAL=np.array([.02,.03,.05,15.,.12,.12])
KEY=["net","gross","slope45","turn_deg","phase_E","phase_N"]
MAIN=["常规短","常规"]


def edges(a,n):
    # Integrate quantities that are constant on each edge, with fractional endpoint allocation.
    a=np.asarray(a)
    c=np.r_[np.zeros((1,*a.shape[1:])),a.cumsum(axis=0)]
    x=np.linspace(0,len(a),n+1)
    i=np.minimum(x.astype(int),len(a)-1)
    scale=(x-i).reshape((len(x),)+(1,)*(a.ndim-1))
    return np.diff(c[i]+a[i]*scale,axis=0)


def texture(h):
    q15=h[[1,3]]+h[[2,4]]-2*h[0]
    q45=h[[5,7]]+h[[6,8]]-2*h[0]
    return ((q15-q45/9)**2).sum(axis=0)


def matrix(h,p,km):
    assert h.shape==(9,len(p)) and p.shape[1]==2 and np.isfinite(h).all()and np.isfinite(p).all()
    L=km*1000
    n=max(1,round(L/200))
    m=len(p)-1
    chord=np.diff(p,axis=0)*111195.
    chord[:,0]*=np.cos(np.deg2rad(.5*(p[1:,1]+p[:-1,1])))
    assert np.max(np.linalg.norm(chord,axis=1))<21
    a,b=chord[:-1],chord[1:]
    dot=(a*b).sum(1)
    cross=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    theta=np.where((dot==0)&(cross==0),0.,np.degrees(np.arctan2(abs(cross),dot)))
    turn=np.r_[0.,theta,0.]
    phase=abs(np.remainder(p*3600.,1.)-.5)
    slope=np.linalg.norm(h[[5,7]]-h[[6,8]],axis=0)/90.
    station=np.column_stack((slope,turn,phase,texture(h)))
    v=edges((station[1:]+station[:-1])*.5,n)*n/m
    e=np.diff(h[0])
    return np.column_stack((abs(edges(e,n))*n/L,edges(abs(e),n)*n/L,v))


def tail(t):
    k=len(t)//4
    ix=np.argsort(t,kind="stable")
    a=ix[:k]
    b=ix[len(t)-k:]
    a=a[t[a]<t[ix[k]]]
    b=b[t[b]>t[ix[len(t)-k-1]]]
    return np.sort(a),np.sort(b)


def match(u):
    a,b=tail(u[:,-1])
    if not len(a) or not len(b):
        return a,b,[],0
    delta=abs(u[a,None,:-1]-u[None,b,:-1])/CAL
    ok=delta.max(2)<=1.
    # One extra genuine match always beats any total reduction in other matching costs.
    cost=np.where(ok,np.sum(delta**2,axis=2),7.*(1+min(len(a),len(b))))
    A,B=linear_sum_assignment(cost)
    pairs=[(int(a[i]),int(b[j]))for i,j in zip(A,B)if ok[i,j]]
    assert len(pairs)==len(set(i for i,j in pairs))==len(set(j for i,j in pairs))
    return a,b,pairs,int(ok.sum())


def tests():
    t=np.arange(101,dtype=float)
    radius=np.array([[0,0],[15,0],[-15,0],[0,15],[0,-15],[45,0],[-45,0],[0,45],[0,-45]])
    x=t[None,:]+radius[:,0,None]
    y=t[None,:]*2+radius[:,1,None]
    z=100+2*x-3*y+x*y+3*x*x+y*y
    assert max(texture(z))==0
    rng=np.random.default_rng(380)
    for m in [11,39,140]:
        a=rng.normal(size=m)
        n=m//9
        assert np.max(abs(edges(a,n)-edges(a[::-1],n)[::-1]))<1e-12
        assert abs(sum(edges(a,n))-a.sum())<1e-11
        assert abs(sum(edges(abs(a),n))-abs(a).sum())<1e-11
        h=rng.normal(size=(9,m))
        assert np.max(abs(texture(h)-texture(h[[0,3,4,2,1,7,8,6,5]])))<1e-12
    assert not len(match(np.zeros((16,7)))[2])
    w=np.zeros((8,7))
    w[:,-1]=np.arange(8)
    w[:,0]=[0.,.02,0.,0.,0.,0.,.01,-.015]
    assert set(match(w)[2])=={(0,7),(1,6)}


def quant(a):
    return np.round(np.percentile(a,[10,50,90]),6).tolist()if len(a)else []


def counts(a):
    q=[x["km"]for x in a]
    t=[x["medianT"]for x in a if "medianT"in x]
    return dict(n=count(a),km=quant(q),medianT=quant(t))


def aggregate(vectors,a,group="joint"):
    per=defaultdict(list)
    for v in a:
        per[v[group]].append(np.mean(vectors[v["i"]],axis=0))
    return np.stack([np.mean(per[k],axis=0)for k in sorted(per)])


def summary(rows,x,pairs,reverse,revpair,masked):
    groups=defaultdict(list)
    for r in rows.values():
        for key in panels(r):
            groups[key].append(r)
    results={}
    for k,r in groups.items():
        fr=[t for t in r if t["site"]!="none"]
        ok=[t for t in r if t["reason"]=="eligible"]
        paired=[t for t in ok if pairs[t["i"]]]
        no=[t for t in ok if not pairs[t["i"]]]
        a=sum(t["low"]for t in ok)
        b=sum(t["high"]for t in ok)
        n=sum(t["matched"]for t in ok)
        q=dict(total=counts(r),fr=counts(fr),eligible=counts(ok),matched=counts(paired),unmatched=counts(no),
            low=a,high=b,pairs=n,share=(2.*n/(a+b)if a+b else 0),pass_geometry=False)
        busy,unmatched=[[],[]],[[],[]]
        for t in ok:
            i=t["i"]
            for j,indices in enumerate(tail(x[i][:,-1])):
                used={v[j]for v in pairs[i]}
                busy[j].extend(x[i][l,-1]for l in indices if l in used)
                unmatched[j].extend(x[i][l,-1]for l in indices if l not in used)
        q["matched_T"]=[quant(t)for t in busy]
        q["unmatched_T"]=[quant(t)for t in unmatched]
        if n:
            v={t["i"]:x[t["i"]][np.array(pairs[t["i"]])]for t in paired}
            means=aggregate(v,paired).mean(axis=0)
            twice={i:(z-means)**2 for i,z in v.items()}
            sd=np.sqrt(aggregate(twice,paired).mean(axis=(0,1)))
            d=means[1]-means[0]
            assert all((sd>0)|(d==0))
            smd=d/np.where(sd==0,1.,sd)
            q.update(means=means.tolist(),smd=smd[:-1].tolist(),smd_T=smd[-1])
            q["pass_geometry"]=bool(count(paired)[2]>=10 and np.max(abs(smd[:-1]))<=.25)
        results[k]=q
        print(k,"fr",count(fr),"eligible",count(ok),"matched",count(paired),"pairs",n,"share",round(q["share"],3),
              "SMD",np.round(q.get("smd",[]),3),"pass",q["pass_geometry"],flush=True)
    return dict(order=KEY,plan=PLAN,panels=results,reverse=reverse,pair_reversal=revpair,ties=masked,
            allow=all(results[k]["pass_geometry"]for k in MAIN))


def run():
    tests()
    rows,meta,nine,*_=get()
    name="原位九列224.npz"
    off=0
    x={}
    pos={}
    pairs={}
    reverse=0.
    revpair=0
    masked=0
    with np.load(path(60,name,nine["files"][name]),allow_pickle=False)as a:
        assert set(map(int,a.files))==set(range(1672))-set(nine["missing"])
        for f,n in INPUTS:
            with np.load(path(15,f,meta[f]),allow_pickle=False)as d:
                for j in range(n):
                    i=off+j
                    r=rows[i]
                    if r["reason"]!="eligible":
                        continue
                    p=d["p"+str(j)].astype(float)
                    h=a[str(i)].astype(float)
                    u=matrix(h,p,r["km"])
                    v=matrix(h[:,::-1],p[::-1],r["km"])
                    err=float(np.max(abs(u-v[::-1])))
                    reverse=max(reverse,err)
                    assert err<1e-7
                    low,high,pairs[i],available=match(u)
                    b=match(v)[2]
                    rev={(len(u)-1-t,len(u)-1-k)for t,k in b}
                    revpair+=int(rev!=set(pairs[i]))
                    masked+=2*(len(u)//4)-len(low)-len(high)
                    r.update(blocks=len(u),low=len(low),high=len(high),matched=len(pairs[i]),available=available,medianT=float(np.median(u[:,-1])))
                    x[i]=u
                    pos[i]=[len(p),u.tolist()]
            off+=n
    assert off==1297
    report=summary(rows,x,pairs,reverse,revpair,masked)
    h=save("几何配对380.json",dict(design=PLAN,inputs=sha(OUT/"inputs380.py"),script=sha(Path(__file__).resolve()),
                 rows=[rows[i]for i in sorted(rows)if rows[i]["site"]!="none"],pairs=pairs,stats=pos,keys=KEY+["T"]))
    print("reversal",reverse,revpair,"tied",masked,"allow",report["allow"],"pairs",h,flush=True)
    report.update(geometry=h)
    print("support",save("配对封存380.json",report),flush=True)


if __name__=="__main__":
    run()
~~~~~

## 早期/并行诊断-04/terrain_net_agent/texture385/check385.py

同文位置 后期/terrain_net_agent/texture385/check385.py

原文 SHA-256 953be5a80b9175456a0f49b7f07a1fc9d595d649bc82c0145cda844af15368c8

~~~~~python
"""Audit only. Rebuild selected native 2-D stencils with explicit four-corner aggregation."""
from texture385 import *
from math import cos,pi,floor,hypot,sqrt
R="ba41b5f4d71bc61c732b94fb68a5379ef18db66bb042823e87d7b6c794b33c66"


def weights(p,a,offset):
    lon,lat=p
    if a==0:
        lon+=offset/(111195*cos(lat*pi/180))
    else:
        lat+=offset/111195
    u,v=lon*3600-.5,lat*3600-.5
    x,y=floor(u),floor(v)
    return {(j,k):(1-abs(j-u))*(1-abs(k-v)) for j in [x,x+1]for k in [y,y+1]if j-u<1 and k-v<1}


def scalar(p,a,h):
    parts=[weights(p,a,t)for t in [0,15,-15,45,-45]]
    short=set().union(*(set(x)for x in parts[:3]))
    full=sorted(set().union(*(set(x)for x in parts)))
    if len({k[a]for k in short})<3 or len({k[a]for k in full})<4:
        return None
    W=np.array([[c.get(k,0.)for k in full]for c in parts])
    F=W[1]+W[2]-2*W[0]
    G=W[3]+W[4]-2*W[0]
    x=np.array(full)
    l=x-x.min(axis=0)
    r=(l[:,a]**2)
    if abs(G@r)<1.e-9:
        return None
    beta=(F@r)/(G@r)
    d=F-G*beta
    n=float(sqrt(sum(v*v for v in d)))
    if n<.05:
        return None
    xx,yy=l.T
    assert max(abs(d@np.column_stack([xx*0+1,xx,yy,xx*xx,yy*yy,xx*yy])))/n<1e-6
    j=1+2*a
    return float(((h[j]+h[j+1]-2*h[0]-beta*(h[j+4]+h[j+5]-2*h[0]))/n)**2)


def run():
    A,orig,nine,meta=baseline()
    report=HERE/"纹理判定385.json"
    assert sha(report)==R
    b=json.loads(report.read_bytes())
    rawfile=HERE/"纹理封存385.json"
    assert sha(rawfile)==b["geometry"]
    raw=json.loads(rawfile.read_bytes())
    assert raw["code"]==sha(HERE/"texture385.py")
    history=raw["history"]
    result={}
    for tag in MAIN:
        active=[]
        for i,v in raw["rows"].items():
            entry=history[i]
            selected=entry["pairs"]
            if tag not in panels(v)or not selected:
                continue
            val=np.array(orig["stats"][i][1])
            for low,high in selected:
                assert low in entry["bins"]and high in entry["bins"]
                active.append((i,v["joint"],val[low,:6],val[high,:6]))
        per_family=Counter(f for i,f in set(x[:2]for x in active))
        per_line=Counter(q[0]for q in active)
        weights=np.array([1./len(per_family)/per_family[f]/per_line[i]for i,f,x,y in active])
        data=np.array([t[2:]for t in active])
        mean=np.einsum("i,ijk->jk",weights,data)
        sd=np.sqrt(np.einsum("i,ijk->k",weights,(data-mean)**2)/2)
        smd=np.diff(mean,axis=0)[0]/sd
        assert np.max(abs(smd-np.array(b["panels"][tag]["smd"])))<1e-11
        assert abs(smd[-1])>.25 and not b["compare"][tag]["pass"]
        result[tag]=dict(smd=smd.tolist(),lines=len(per_line),families=len(per_family),pairs=len(active))
    off=0
    cache="原位九列224.npz"
    maximum=0.
    checks=0
    missing=0
    with np.load(path(60,cache,nine["files"][cache]),allow_pickle=False)as m:
        for source,n in INPUTS:
            with np.load(path(15,source,meta[source]),allow_pickle=False)as d:
                for j in range(n):
                    key=str(j+off)
                    if key not in history:
                        continue
                    p=d["p"+str(j)].astype(float)[::149]
                    h=m[key].astype(float)[:,::149]
                    v,g,_=estimate(h,p)
                    for t,point in enumerate(p):
                        a=scalar(point,0,h[:,t])
                        c=scalar(point,1,h[:,t])
                        checks+=1
                        if a is None or c is None:
                            missing+=1
                            assert not g[t]and np.isnan(v[t])
                        else:
                            assert g[t]
                            maximum=max(maximum,float(abs(a+c-v[t])))
            off+=n
    assert maximum<1.e-5 and not b["pass_geometry"]
    rev=b["different"]
    assert all(v["n"]==v["back"] and v["gap"]<1e-10 for v in rev)
    o=dict(report=R,code=sha(Path(__file__).resolve()),audited=checks,missing=missing,max_power_error=maximum,
           reverse_diff=len(rev),highest_cost_delta=max(v["gap"]for v in rev),groups=result,pass_geometry=False)
    print(o)
    print(write("纹理复核385.json",o))


if __name__=="__main__":
    run()
~~~~~

## 早期/并行诊断-04/terrain_net_agent/texture385/texture385.py

同文位置 后期/terrain_net_agent/texture385/texture385.py

原文 SHA-256 43f6e5a531407c8111284e2f0e45f0e514ab30b2050aa99133de0b06d4584cc6

~~~~~python
"""Fixed quadratic orthogonal contrast of existing unshifted JAXA inputs. No ground access."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
S380=HERE.parent/"texture380"
sys.path.insert(0,str(S380))
from match380 import *

REGISTER="042697e679f0a9a70feb936121af61efbda2877f216f82cb6374ec836ec31456"
A_LOCK="b191cd2c0b1b7dcdb3a7021dc6b0ba9ca26521e842fc21d7ce69aaf34f625041"
G=np.arange(-4,6,dtype=float)


def write(name,data):
    f=HERE/name
    assert f.parent==HERE and f.resolve()==f and f.parent.name=="texture385"
    s=json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)
    if not f.exists():
        with f.open("x",encoding="utf8")as stream:
            stream.write(s)
    else:
        assert s==f.read_text("utf8")
    return sha(f)


def baseline():
    assert __debug__ and sha(HERE/"设计385.md")==REGISTER
    assert sha(S380/"配对封存380.json")==A_LOCK
    support=json.loads((S380/"配对封存380.json").read_bytes())
    assert not support["allow"] and sha(S380/"几何配对380.json")==support["geometry"]
    details=json.loads((S380/"几何配对380.json").read_bytes())
    assert details["inputs"]==sha(S380/"inputs380.py") and details["script"]==sha(S380/"match380.py")
    assert sha(ROOT/"1.5.0研究-01/候选rc1/single.py")=="02696666ef61b7ffa00f68057c3711d8604bd90030bf51a2499ec3c71c049b40"
    nine=obj(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")
    assert nine["script"]=="a3e22efa964dab158a97f9f073ff9197bcdea739b358354f66c3ce5624160194"
    meta=obj(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    return support,details,nine,meta


def kernel(p,ax):
    base=p*3600.-.5
    floor=np.floor(base)
    u=base[:,ax]-floor[:,ax]
    other=base[:,1-ax]-floor[:,1-ax]
    par=np.stack((1.-other,other),axis=1)
    scale=111195.*(np.cos(np.radians(p[:,1]))if ax==0 else np.ones(len(p)))
    def w(coord):
        return np.maximum(0.,1.-abs(coord[:,None]-G))
    def shifted(radius):
        return w((p[:,ax]+radius/scale)*3600.-.5-floor[:,ax])
    all_w=np.stack([w(u),shifted(15),shifted(-15),shifted(45),shifted(-45)],axis=1)
    assert np.max(abs(all_w.sum(2)-1))<1e-12
    n15=(all_w[:,:3].sum(1)>0.).sum(1)
    n45=(all_w.sum(1)>0.).sum(1)
    d15=all_w[:,1]+all_w[:,2]-2*all_w[:,0]
    d45=all_w[:,3]+all_w[:,4]-2*all_w[:,0]
    xx=(G-u[:,None])**2
    k15=(d15*xx).sum(1)
    k45=(d45*xx).sum(1)
    enough=abs(k45)>=1e-9
    ratio=np.full_like(k45,np.nan)
    ratio[enough]=k15[enough]/k45[enough]
    d=d15-ratio[:,None]*d45
    norm=np.linalg.norm(d,axis=1)*np.linalg.norm(par,axis=1)
    rank=(n15>=3)&(n45>=4)
    zero=~rank|~enough|(norm<=1e-9)
    small=~zero&(norm<.05)
    good=~zero&~small
    assert np.max(abs(d15[n15<3]),initial=0)<1e-8
    assert np.nanmax(norm[~rank&enough],initial=0)<1e-8
    assert np.all(np.isfinite(norm[good]))
    counts=dict(total=len(p),zero=int(zero.sum()),k45_zero=int((~enough).sum()),small=int(small.sum()),good=int(good.sum()))
    for label,q in [("n15",n15),("n45",n45)]:
        for n in np.unique(q):
            counts[label+"_"+str(n)]=int((q==n).sum())
    return good,ratio,norm,counts,d,par,all_w


def estimate(h,p):
    g=np.ones(len(p),bool)
    power=np.zeros(len(p))
    counts=[]
    for axis in range(2):
        ok,r,den,n,*_=kernel(p,axis)
        counts.append(n)
        a=1+2*axis
        f=h[a]-h[0]+h[a+1]-h[0]
        w=h[a+4]-h[0]+h[a+5]-h[0]
        value=(f[ok]-r[ok]*w[ok])/den[ok]
        power[ok]+=value**2
        g&=ok
    power[~g]=np.nan
    return power,g,counts


def binned(power,g,n):
    # The numerator and denominator are both integrated on the same trapezoidal support.
    weight=edges((g[1:].astype(float)+g[:-1])*.5,n)
    density=weight*n/(len(g)-1)
    use=density>=.75-1.e-12
    q=np.where(g,power,0.)
    total=edges((q[1:]+q[:-1])*.5,n)
    return total[use]/weight[use],np.flatnonzero(use),density


def simulate():
    rng=np.random.default_rng(385)
    n=48000
    p=np.column_stack([rng.uniform(-4.,7.,n),rng.uniform(42.,51.,n)])
    p[:3,:]=np.array([[2.,45.],[2.+.5/3600.,44.],[1.,50.]])
    report=[]
    score=np.zeros(n)
    valid=np.ones(n,dtype=bool)
    for ax in [0,1]:
        good,r,norm,cnt,d,b,w=kernel(p,ax)
        if ax==1:
            assert cnt.get("n15_2",0)>0 and not good[0]
        assert np.max(abs((np.linalg.norm(d[good],axis=1)*np.linalg.norm(b[good],axis=1))/norm[good]-1))<1e-12
        surf=(34.1+G[None,:,None]*.6+np.arange(2)*4.2+G[None,:,None]**2*1.8+
              np.arange(2)**2*1.9+3.1*G[None,:,None]*np.arange(2))
        def synthetic(field):
            tile=np.sum(field*b[:,None,:],axis=2)
            h=np.einsum("nij,nj->ni",w,tile)
            f=h[:,1]+h[:,2]-2*h[:,0]
            z=h[:,3]+h[:,4]-2*h[:,0]
            v=(f[good]-r[good]*z[good])/norm[good]
            direct=np.sum(d[good]*tile[good],axis=1)/norm[good]
            assert np.max(abs(v-direct))<1e-9
            return v
        residual=float(abs(synthetic(surf)).max())
        assert residual<1e-6 and np.max(abs(synthetic(np.ones_like(surf))))<1e-9
        v=synthetic(rng.normal(size=(n,len(G),2)))
        score[good]+=v**2
        valid&=good
        report.append(dict(contacts=cnt,quadratic=residual))
    mean=float(score[valid].mean())
    assert abs(mean-2)<.05
    # A narrow grid with 45 m spanning one native spacing at the exact cell centre.
    # Both symmetric differences then have the same three active grid centres.
    u=np.array([0.,15/45.,-15/45.,1.,-1.])
    ww=np.maximum(0.,1.-abs(G[None,:]-u[:,None]))
    inner=ww[1]+ww[2]-2*ww[0]
    outer=ww[3]+ww[4]-2*ww[0]
    assert (ww.sum(0)>0).sum()==3 and np.max(abs(inner-(inner@(G**2))/(outer@(G**2))*outer))<1e-12
    return dict(mean=mean,valid=int(valid.sum()),controls=report,three_centres="zero_rank")


def main():
    support,orig,nine,meta=baseline()
    tests()
    check=simulate()
    print("synthetic",check,flush=True)
    eligible={v["i"]:v for v in orig["rows"]if v["reason"]=="eligible"}
    assert len(eligible)==343 and not set(eligible)&set(nine["missing"])
    off=0
    rows={}
    stats={}
    histories={}
    pairs={}
    contacts=[Counter(),Counter()]
    counts=Counter()
    mask=0
    maxrev=0.
    alt=[]
    cache="原位九列224.npz"
    with np.load(path(60,cache,nine["files"][cache]),allow_pickle=False)as bank:
        for f,count_routes in INPUTS:
            with np.load(path(15,f,meta[f]),allow_pickle=False)as raw:
                for j in range(count_routes):
                    i=off+j
                    if i not in eligible:
                        continue
                    r=eligible[i]
                    p=raw["p"+str(j)].astype(float)
                    assert len(p)==orig["stats"][str(i)][0]
                    h=bank[str(i)].astype(float)
                    assert bank[str(i)].dtype==np.float64
                    power,good,cc=estimate(h,p)
                    rev,back,_=estimate(h[:,::-1],p[::-1])
                    assert np.array_equal(good,back[::-1])and np.all(power[good]==rev[::-1][good])
                    n=r["blocks"]
                    texture,bins,density=binned(power,good,n)
                    test,b_rev,other=binned(rev,back,n)
                    assert np.array_equal(bins,n-1-b_rev[::-1])
                    err=float(np.max(abs(texture-test[::-1]),initial=0.))
                    assert err<1.e-7
                    maxrev=max(maxrev,err)
                    for z,c in zip(contacts,cc):
                        z.update(c)
                    counts.update(stations=len(p),good=int(good.sum()),blocks=n,used=len(bins))
                    a=np.asarray(orig["stats"][str(i)][1])
                    assert np.max(abs(matrix(h,p,r["km"])-a))<1.e-8
                    assert len(bins)>0
                    v=np.column_stack([a[bins,:6],texture])
                    low,high,selected,candidates=match(v)
                    mask+=2*(len(v)//4)-len(low)-len(high)
                    vrev=np.column_stack([matrix(h[:,::-1],p[::-1],r["km"])[b_rev,:6],test])
                    q={(len(v)-1-jj,len(v)-1-kk)for jj,kk in match(vrev)[2]}
                    if q!=set(selected):
                        def cost(z):
                            return sum(float(np.sum(((v[jj,:6]-v[kk,:6])/CAL)**2))for jj,kk in sorted(z))
                        gap=abs(cost(q)-cost(selected))
                        alt.append(dict(i=i,n=len(selected),back=len(q),gap=gap))
                    rows[i]=dict(r,usable=len(bins),low=len(low),high=len(high),matched=len(selected),
                        available=candidates,medianT=float(np.median(texture)),stations=len(p),good=int(good.sum()))
                    pairs[i]=selected
                    stats[i]=v
                    histories[i]=dict(contacts=cc,bins=bins.tolist(),values=texture.tolist(),
                       support=density.tolist(),pairs=[[int(bins[jj]),int(bins[kk])]for jj,kk in selected])
            off+=count_routes
    assert off==1297 and len(rows)==343
    b=summary(rows,stats,pairs,maxrev,len(alt),mask)
    panels_b=b["panels"]
    for k,t in panels_b.items():
        assert t["total"]["n"]==support["panels"][k]["eligible"]["n"]
    compare={}
    for k in MAIN:
        t=panels_b[k]
        a=support["panels"][k]
        right=np.abs(t["smd"])
        left=np.abs(a["smd"])
        v=dict(matched=t["matched"]["n"][0]/a["matched"]["n"][0],pairs=t["pairs"]/a["pairs"],
           reduced=bool(np.all(right[-2:]<left[-2:])),balance=t["pass_geometry"])
        v["pass"]=v["balance"]and v["reduced"]and min(v["matched"],v["pairs"])>=.8
        compare[k]=v
    approved=all(v["pass"]for v in compare.values())
    seal=write("纹理封存385.json",dict(plan=REGISTER,baseline=A_LOCK,code=sha(Path(__file__).resolve()),rows=rows,history=histories))
    print("coverage",counts,"contacts",contacts,"reverse",maxrev,len(alt),"geometry",seal,flush=True)
    print("decision",compare,approved,flush=True)
    print("report",write("纹理判定385.json",dict(plan=REGISTER,baseline=A_LOCK,geometry=seal,
          contacts=contacts,coverage=counts,controls=check,reverse=maxrev,different=alt,ties=mask,
          panels=panels_b,scope="Only 343 routes passing the FR metadata checks in #380",
          compare=compare,pass_geometry=approved)),flush=True)


if __name__=="__main__":
    main()
~~~~~

## 早期/扩样-01/audit_a.py

原文 SHA-256 6b863284c3b396b35779d2d915e16e80dfea58a72a76c116b64ca1056b1a81bb

~~~~~python
"""Pair two fixed single-source predictions with the same 80 m reference. Read-only with respect to models."""
from progress_a import *
from statistics import mean,median
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit():
 p=w/'JAXA单源-04'/'replay.csv'
 assert digest(p)=='843c84745e6f209fdf27d6052f26b808a674a482c5021695cc4b52c94f67f004'
 assert digest(home/'预测增补.csv')=='4b3a9deeb3eaab0b20a7cc0d15d8ed6a870ce3dba310abec8b90bd08b6ed5501'
 db={(r['id'],r['source']):r for r in read(p)+read(home/'预测增补.csv') if r.get('status','OK')=='OK'}
 assert len(db)==1114
 from join_org import merge
 rows=merge(read(base/'A级总表.csv'),db)
 initial={r['id'] for r in read(base/'存量起点.csv') if r['group']=='A'}
 origin={r['id'] for r in read(base/'原版增补核验.csv')}
 out=[]
 for r in rows:
  k=r['编号'];tag='存量原有' if k in initial else '新增原件' if k in origin or k.startswith('vosges_') else '存量补测'
  for src in ['JAXA','NASA']:
   q=db[k,src]
   if src=='JAXA':assert max(abs(float(q['80'+a])-float(r['JAXA'+b])) for a,b in [('up','升'),('down','降')])<.00501
   for variant,ver in [('80','1.3.0'),('base','基线')]:
    u,v=[float(q[variant+key]) for key in ('up','down')]
    eu=u-float(r['地形升']);ed=v-float(r['地形降'])
    out.append(dict(编号=k,家族=r['线路家族'],地区=r['地区'],批次=tag,单源=src,版本=ver,公里=float(q['km']),估计升=u,估计降=v,参考升=r['地形升'],参考降=r['地形降'],升偏差=eu,降偏差=ed,较大绝对误差=max(abs(eu),abs(ed))))
 assert len(out)==len(rows)*4==len(set(r['编号'] for r in out))*4
 summary=[]
 areas=['全部','扩样合计','存量原有','存量补测','新增原件']+list(distribution(rows,'地区'))
 for area in areas:
  for src in ['JAXA','NASA']:
   for version in ['基线','1.3.0']:
    a=[r for r in out if r['单源']==src and r['版本']==version and (area=='全部' or area in (r['地区'],r['批次']) or (area=='扩样合计' and r['批次']!='存量原有'))]
    if not a:continue
    fam=set(r['家族'] for r in a);e=[r['较大绝对误差'] for r in a]
    fv=[mean(r['较大绝对误差'] for r in a if r['家族']==f) for f in fam]
    summary.append(dict(范围=area,单源=src,版本=version,条数=len(a),家族=len(fam),路线均值=round(mean(e),2),中位数=round(median(e),2),家族等权=round(mean(fv),2),每公里均值=round(mean(v/r['公里'] for r,v in zip(a,e)),3),升平均偏差=round(mean(r['升偏差'] for r in a),2),降平均偏差=round(mean(r['降偏差'] for r in a),2)))
 table('双单源逐条复核.csv',out,list(out[0]))
 table('单源分组汇总.csv',summary,list(summary[0]))
 stamp=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
 content=f"""# 扩样中的两套独立单源验证

{stamp} 快照，共 {len(rows)} 条。按 [全部有效路线](全部有效路线.csv) 的原件编号匹配，基线与固定 1.3.0 均独立跑 JAXA 和 NASA。原有 [两套预测](../JAXA单源-04/replay.csv) 校验封存哈希，[补录预测](预测增补.csv) 和官网预测分别处理。每条取升降两项中较大的绝对误差，单位为米。先对每一家族取均值，再对家族等权平均，可减少同一赛事多个组别对结果的影响。参考为约 80 米跨度的地形升降，保留两位小数。正偏差表示高估。

|范围|单源|版本|路线|家族|路线均值|中位数|家族等权|
|---|---|---|---:|---:|---:|---:|---:|
"""
 for r in summary:
  if r['范围'] not in ('全部','扩样合计','新增原件'):continue
  content+='|'+'|'.join(str(x) for x in list(r.values())[:8])+'|\n'
 content+="""
[逐线比较](双单源逐条复核.csv) · [全部地区与偏差](单源分组汇总.csv) · [计数规则](扩样总览.md)

扩样合计包括本次补到完整参考的原有路线和通过核验的新原件。旧路线、训练用过的地区和同一家族可出现，不能当成新的封闭测试。法国取数按家族轮换，短路线优先，完成前的均值容易低估长路线的绝对误差。两种 DEM 只作独立比较，无按线路择优、混合或重新拟合。官方数值不参加计算。

离线运行 python -B audit_a.py 更新报告，加 --watch 每两分钟复核至测绘任务结束或 12 小时。复算 9 条新增原件可将 extra_prediction.py 复制到空白目录，设置 TRACKS_DIR 指向 tracks 后执行，避免覆盖冻结结果。
"""
 save('扩样单源对照.md',content)
 print(stamp,len(rows),[(v['单源'],v['版本'],v['路线均值'],v['家族等权']) for v in summary if v['范围']=='扩样合计'],flush=True)
 return load(base/'扩样进度.json')['各队列完结'] and (base/'官网预测.csv').exists() and len(read(base/'官网预测.csv'))==12 and len(read(base/'官网测绘结果.csv'))==6
if __name__=='__main__':
 watch='--watch' in sys.argv
 for i in range(361 if watch else 1):
  if i:time.sleep(120)
  try:
   if audit():break
  except (PermissionError,FileNotFoundError,json.JSONDecodeError):
   if not watch:raise
   print('deferred',flush=True)
~~~~~

## 早期/扩样-01/calendar_tdt.py

原文 SHA-256 1848795ab82ef68db0c71a41d6af57d59c16c14984a6d4159e74e2f7a69a1e06

~~~~~python
from public_tdt import *
import os
def run():
 folder=P(__file__).resolve().parent/'months'
 assert folder.resolve()==folder and not folder.is_junction()
 folder.mkdir(exist_ok=True)
 s=requests.Session()
 for y in range(2026,2016,-1):
  for m in range(1,13):
   f=folder/f'{y}-{m:02d}.json'
   if f.exists():continue
   for t in range(3):
    try:
     v=calendar(s,y,m)
     with f.open('x',encoding='utf8') as h:json.dump(v,h,ensure_ascii=False)
     print(y,m,len(v),sum(int(r['orgaID'] or 0)>0 for r in v),flush=True)
     break
    except Exception as e:
     print('failed',y,m,type(e).__name__,flush=True)
     if isinstance(e,requests.HTTPError) and e.response.status_code in [401,403,429]:return
     time.sleep(4)
   time.sleep(.9)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/catalogue.py

原文 SHA-256 361cf06880574b7477809df19dd2022114d3ae838aebb7c966a25770e88023ba

~~~~~python
"""Index the public course listings and organizer pages. No private session."""
from pathlib import Path
import csv,hashlib,io,json,time,re,sys,os,requests,zipfile,threading
from urllib.parse import urlsplit
from datetime import datetime,timezone
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from lxml import html
base=Path(__file__).resolve().parent
prefix='https://tracedetrail.fr/fr/event/'
def sanitize(s):
 u=urlsplit(s)
 return u.scheme+'://'+u.netloc+u.path if u.scheme in ('https','http') and u.hostname and not u.username and not u.password else ''
def listing(page,evt):
 doc=html.fromstring(page.decode('utf8'))
 addr=prefix+evt['label'];year=evt['dateDeb'][:4]
 website=next((sanitize(a.get('href')) for a in doc.xpath('//a[@href]') if 'Site de la course' in a.text_content()),'')
 out=[]
 for node in doc.xpath('//div[@class="traceNom"]'):
  el=node.getparent().getparent()
  links={a.split('/')[-1] for a in el.xpath('.//a/@href') if a.startswith('https://tracedetrail.fr/fr/trace/')}
  if len(links)!=1:continue
  k=links.pop()
  if not k.isdigit() or k not in evt['traceIDs'].split('_'):continue
  def field(c):
   a=el.xpath('.//i[contains(@class,"'+c+'")]/..')
   return ' '.join(a[0].text_content().split()) if len(a)==1 else ''
  fields=[field(c) for c in ('fa-arrows-alt-h','fa-arrow-circle-up','fa-arrow-circle-down')]
  date=field('fa-calendar')
  if year not in date or not all(re.fullmatch(r'\d+(?:[.,]\d+)?\s*'+unit,x) for x,unit in zip(fields,['km','m','m'])):continue
  sport=el.xpath('.//img[@class="sportIcon"]/@src')
  if len(sport)!=1 or not re.search(r'sport_(randotrail|trailurbain|trailblanc|courseroute)\.',sport[0]):continue
  km,up,down=[float(x.split()[0].replace(',','.')) for x in fields]
  if km<3 or not up:continue
  name=' '.join(node.text_content().split())
  if re.search('rando|marche|nordique|kids|enfant|canicross|vtt',name,re.I):continue
  out.append(dict(赛道ID=k,国家=evt['country'],日期=date,赛事=evt['nom'],组别=name,公布公里=km,页面升=up,页面降=down,赛事页面=addr,赛道页面='https://tracedetrail.fr/fr/trace/'+k,赛事网站=website,页面摘要=hashlib.sha256(page).hexdigest(),状态='待取得并核验官方原件'))
 return out
def selection():
 with zipfile.ZipFile(base/'公开赛历.zip') as z:
  records={a['label']:a for f in sorted(z.namelist()) for a in json.loads(z.read(f)) if a.get('label') and 2017<=int(a['dateDeb'][:4])<=2026}
 known={r['数据出处'].split('/')[-1] for r in csv.DictReader((base.parents[1]/'index.csv').open(encoding='utf-8-sig')) if 'tracedetrail.fr' in r['数据出处']}
 groups=defaultdict(list)
 for key,r in records.items():
  if key in known or not re.fullmatch('[a-zA-Z0-9-]+',key) or not r.get('traceIDs') or int(r['orgaID'] or 0)>0:continue
  if not set((r['sports'] or '').split('_')).intersection(['randotrail','trailurbain','trailblanc','courseroute']):continue
  groups[r['country']].append(r)
 def sortkey(r):
  return (-int(r['dateDeb'][:4]),-len(r['traceIDs'].split('_')),r['label'])
 for group in groups.values():group.sort(key=sortkey)
 order=['CN','FR','US','ES','CH','IT','GB','PT','DE','AT','JP','PL','GR','BE']
 queues={c:groups[c][:n] for c,n in zip(order,[340,450,140,120,80,110,60,40,55,55,60,35,30,30])}
 return [q[i] for i in range(450) for q in queues.values() if i<len(q)]
def write(f,text):
 tmp=f.with_suffix(f.suffix+'.tmp')
 assert f.resolve()==f and tmp.resolve()==tmp and not f.is_symlink() and not tmp.is_symlink()
 tmp.write_text(text,encoding='utf8',newline='');tmp.replace(f)
def report(n,queue,items,fail):
 stats=dict(更新UTC=datetime.now(timezone.utc).isoformat(),已检查=n,计划=len(queue),页面失败=len(fail),附升降的候选=len(items),有赛事官网=sum(bool(r['赛事网站']) for r in items),国家=dict(Counter(r['国家'] for r in items)),说明='待取得并核验官方原件，均不计入 A。')
 if items:
  b=io.StringIO(newline='');w=csv.DictWriter(b,fieldnames=list(items[0]));w.writeheader()
  for r in items:
   w.writerow({k:"'"+v if type(v)==str and v.startswith(('=','+','-','@')) else v for k,v in r.items()})
  write(base/'赛历线索.csv','\ufeff'+b.getvalue())
 write(base/'赛历进度.json',json.dumps(stats,ensure_ascii=False,indent=1))
 write(base/'赛历缺页.json',json.dumps(fail,ensure_ascii=False,indent=1))
 print(n,len(queue),len(items),len(fail),flush=True)
def run():
 queue=selection();items=[];fail=[];seen=set()
 folder=base/'页面记录'
 assert folder.resolve()==folder and not folder.is_junction()
 folder.mkdir(exist_ok=True)
 s=requests.Session()
 for i,r in enumerate(queue,1):
  url=prefix+r['label'];f=folder/(hashlib.sha256(url.encode()).hexdigest()+'.json')
  if f.exists():a=json.loads(f.read_text(encoding='utf8'))
  else:
   try:
    time.sleep(1.1)
    response=s.get(url,timeout=(10,35),allow_redirects=False)
    if response.status_code in [401,403,429]:
     fail.append([url,response.status_code]);report(i,queue,items,fail);return
    response.raise_for_status()
    if response.status_code!=200 or not response.content:raise ValueError('no page')
    a=listing(response.content,r)
    write(f,json.dumps(a,ensure_ascii=False))
   except Exception as e:
    fail.append([url,type(e).__name__]);a=[]
  for v in a:
   if v['赛道ID'] not in seen:items.append(v);seen.add(v['赛道ID'])
  if i%10==0 or i==len(queue):report(i,queue,items,fail)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/classify_rest.py

原文 SHA-256 0be0d7329c07dc027c9b4506cdb03b6ff7ebdd6c2f067a2e50b51a4961baf79e

~~~~~python
from progress_a import *
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(w/'JAXA单源-04'/'JAXA'))
from single import segments,grid,dist
def sphere(xy):
 x,y=np.radians(xy.T)
 return 6371000*np.array([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]).T
def run():
 data=read(w/'JAXA单源'/'全量证据.csv')
 old=read(base/'存量起点.csv')
 lookup={r['编号']:r['复核'] for r in read(w/'清单'/'逐线审计.csv')}
 dup={r['key']:r['same_coordinates'] for r in read(w/'第二阶段'/'appendix.csv')}
 active={r['file'] for r in old+load(base/'原版增补.json')+load(base/'官网增补.json')}
 others={r['原件']:r for r in data if r['范围']!='core' and r['原件'].lower().endswith('.gpx')}
 md=(root/'赛事轨迹索引.md').read_text(encoding='utf8')
 for k in ['utmb_2026_montsaintmichel_tdm','MVA2026_Marathon','MVA2026_Semi-marathon','MVA2025_10km']:
  name='官方原版/'+k+'.gpx'
  line,=[line for line in md.splitlines() if name in line]
  cols=[a.strip() for a in line.split('|')]
  event,group=cols[3 if k.startswith('utmb') else 2].split(' · ',1)
  others[name]=dict(编号=k,赛事=event,组别=group,范围='待复核' if k.startswith('utmb') else '缺下降',原件哈希=hashlib.sha256((root/name).read_bytes()).hexdigest(),官方公里=cols[-6],官方升=cols[-5],官方降=cols[-4])
 assert set(others)=={p.relative_to(root).as_posix() for p in (root/'官方原版').glob('*.gpx') if not p.name.startswith(('grf_2026_', 'ftr_2026_', 'gap_2026_', 'fuji_2026_', 'cab_2026_', 'acc_2026_', 'mart_2026_', 'alpe_file2024_', 'lemko_2026_'))}-active
 trees=[];items=[]
 for name,r in others.items():
  file=root/name
  assert file.resolve()==file and hashlib.sha256(file.read_bytes()).hexdigest()==r['原件哈希']
  area=r['范围'];k=r['编号'];issue=area;km=gap=step=worst=score='';near=''
  if area=='other':issue=lookup[k]
  if area=='extra' and dup[k]:issue='与旧版同坐标';near=dup[k]
  if area=='utmb' or (area=='extra' and not dup[k]):
   xy,=segments(file);d=dist(xy);km=d[-1]/1000;gap=abs(km/float(r['官方公里'])-1)*100
   step=np.percentile(np.diff(d),95);worst=np.diff(d).max()
   q=cKDTree(sphere(grid(xy,50)));score=0.
   for key,t in trees:
    if (q.mins>t.maxes+55).any() or (t.mins>q.maxes+55).any():continue
    perc=min((q.query(t.data,distance_upper_bound=51)[0]<=50).mean(),(t.query(q.data,distance_upper_bound=51)[0]<=50).mean())
    if perc>score:score=perc;near=key
   trees.append((k,q))
   issue='本批近重复' if score>=.9 else '几何待核' if gap>3 or step>100 or worst>500 else '待跨批去重及地形复核'
  items.append(dict(原件=name,编号=k,赛事=r['赛事'],组别=r['组别'],范围=area,原因=issue,官方公里=r['官方公里'],公布升=r['官方升'],公布降=r['官方降'],公里=km,差百分比=gap,点距P95=step,最大点距=worst,关联编号=near,本批双向重合=score,哈希=r['原件哈希']))
 pending={r['编号']:r for r in items if r['原因']=='待跨批去重及地形复核'}
 for name in sorted(active):
  f=root/name;assert f.resolve()==f
  xy,=segments(f)
  points=sphere(xy);mn=points.min(0);mx=points.max(0)
  ref=None
  for k,t in trees:
   if k not in pending or (mn>t.maxes+100).any() or (mx<t.mins-100).any():continue
   if ref is None:ref=cKDTree(sphere(grid(xy,50)))
   frac=min((ref.query(t.data,distance_upper_bound=51)[0]<=50).mean(),(t.query(ref.data,distance_upper_bound=51)[0]<=50).mean())
   if frac>pending[k].get('跨批双向重合',0):
    pending[k].update(跨批关联=f.stem,跨批双向重合=frac)
 for item in items:
  item.setdefault('跨批关联','');item.setdefault('跨批双向重合','')
  if item['编号'] in pending:item['原因']='跨批近重复' if (item['跨批双向重合'] or 0)>=.9 else '待补地形和版本复核'
 n=distribution(items,'原因');print(len(items),n)
 table('批次外原件核查.csv',items,list(items[0]))
 save('批次外原件核查.md',f"""# 其余 {len(items)} 份 GPX 原件

2026-12-24 的 [逐件核查](批次外原件核查.csv) 以原件相对路径及 SHA256 为依据。按 GRF 增补前的快照逐件核对 665 份原件目录与已纳入扩样的 565 个文件的差集。

{show(n)}。

历史主表 40 条沿用[逐线审计](../清单/逐线审计.csv)的原因。对第二阶段中有同坐标记录的 13 条保留对照编号。余下 20 条及 UTMB 8 条按 50 米间距采样。每条与本批先出现的其他路线比较，双向 50 米内最近点覆盖率取小值，达到 90% 列待查。里程差超过 3%、95 分位点距超过 100 米或最大点距超过 500 米单列。先出现的路线未获优先入库资格。初筛得到的 21 条使用相同的双向 50 米判据再与本轮 565 条逐一比对。各地测绘及版本仍需逐项核对。另有四条 GPX 只在赛事轨迹索引中登记，按文件名从索引取值，哈希本次计算。历史证据表中的四份南京 KML 另存，不列入 GPX。此次核查不改变 A 的计数。
""")
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/expand_a.py

原文 SHA-256 a3d7198ff588156b20f7b0a54923bc08a56c8535b8f664d3b14052dc2aa6c8c7

~~~~~python
"""Inventory and collect new public IGN references, independently from Hong Kong."""
from pathlib import Path
import sys,os,json,csv,hashlib,time,threading,requests,io
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import numpy as np
BASE=Path(__file__).resolve().parent
W=BASE.parent if BASE.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'
ROOT=W.parent
sys.path.insert(0,str(W/'JAXA单源-04'/'JAXA'))
from single import segments,dist,smooth
def read(f):
 with Path(f).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def write(p,s):
 tmp=p.with_suffix(p.suffix+'.tmp')
 assert tmp.resolve()==tmp and p.resolve()==p and not tmp.is_symlink() and not p.is_symlink()
 tmp.write_text(s,encoding='utf8',newline='');tmp.replace(p)
def save(f,rows):
 if not rows:return
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(BASE/f,'\ufeff'+buf.getvalue())
def grade():
 a=read(W/'离线验证-01'/'split.csv')
 assert len(a)==548
 orig={r['编号']:r for r in read(ROOT/'index.csv')};v={r['id']:r for r in read(W/'JAXA单源-04'/'standalone.csv')}
 prior={};partial=set()
 def add(k,src,path,u,d):
  if not u or not d:partial.add(k);return
  if not np.isfinite([float(u),float(d)]).all():partial.add(k);return
  prior[k]=(src,path,u,d)
 for r in read(W/'JAXA单源'/'full_routes.csv'):
  if r['span']=='80':add(r['key'],r['source'],r['evidence'],r['up'],r['down'])
 f4={'X'+r['key']:r['id'] for r in read(W/'JAXA单源-04'/'complete.csv')}
 for r in read(W/'JAXA单源-04'/'reference.csv'):
  if r['span']=='80' and r['group']=='whole':add(f4[r['key']],'IGN RGE ALTI','JAXA单源-04/reference.csv',r['up'],r['down'])
 for r in read(W/'欧美验证'/'measures6.csv'):
  if r['area']=='new' or r['source']!='JAXA' or r['model']!='4' or r['span']!='80':continue
  add(r['id'],{'US':'USGS 3DEP','ES':'IGN España MDT','CH':'swissALTI3D','full':'IGN RGE ALTI'}[r['area']],'欧美验证/measures6.csv',r['ref_up'],r['ref_down'])
 for r in read(W/'中国赛道验证'/'激光验证'/'测绘升降.csv'):
  if r['span']=='80':add(r['id'],'CEDD DTM 2020','中国赛道验证/激光验证/测绘升降.csv',r['up'],r['down'])
 out=[];plans=[]
 for r in a:
  k=r['id'];q=orig[k];f=ROOT/q['文件']
  assert f.resolve()==f and sha(f)==r['hash']==q['sha256'] and v[k]['status']=='OK'
  assert q['官方累计爬升米'] and q['官方累计下降米']
  ref=prior.get(k,('','','',''));reason='已有全程参考' if k in prior else '已知参考不完整' if k in partial else '待补地形'
  item=dict(key=r['index'],id=k,group='A' if k in prior else 'B',family=r['family'],event=r['event'],region=r['region'],platform=r['platform'],km=v[k]['km'],file=q['文件'],sha256=r['hash'],up=q['官方累计爬升米'],down=q['官方累计下降米'],jaxaup=v[k]['up'],jaxadown=v[k]['down'],reference=ref[0],evidence=ref[1],refup=ref[2],refdown=ref[3],state=reason)
  if r['region']=='法国' and not k in prior and k not in partial:
   p,=segments(f)
   if -5.5<p[:,0].min() and p[:,0].max()<10 and 41<p[:,1].min() and p[:,1].max()<51.5:
    plans.append(item);item['state']='法国待取'
   else:item['state']='法国境外或跨区待核'
  out.append(item)
 plans.sort(key=lambda r:float(r['km']))
 families={};jobs=[]
 for r in plans:
  i=families.get(r['family'],0);families[r['family']]=i+1
  jobs.append((i,float(r['km']),r['key']))
 return out,[k for i,km,k in sorted(jobs)]
def points(r):
 xy,=segments(ROOT/r['file']);d=dist(xy);assert abs(d[-1]/1000-float(r['km']))<.001
 return np.column_stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,y) for y in xy.T])
def prepare():
 rows,ids=grade()
 data={r['key']:r for r in rows}
 pts={k:points(data[k]) for k in ids}
 assert not (BASE/'lock_A.json').exists()
 save('存量起点.csv',rows)
 np.savez_compressed(BASE/'points_A.npz',**pts)
 write(BASE/'lock_A.json',json.dumps({f:sha(BASE/f) for f in ['存量起点.csv','points_A.npz','扩样执行规则.md','expand_a.py']},ensure_ascii=False))
 print('initial',sum(r['group']=='A' for r in rows),'plans',len(ids),'points',sum(map(len,pts.values())),'jobs',sum((len(q)+189)//190 for q in pts.values()))
if __name__=='__main__':prepare()
~~~~~

## 早期/扩样-01/extra_prediction.py

原文 SHA-256 51fcb48dc575e8b7f29e2f6dfa995b543df710ed47abac07f46567ed0a405e39

~~~~~python
from pathlib import Path
import sys,os,json
HOME=Path(__file__).resolve().parent
A=HOME if HOME.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究'/'扩样-01'
d=A.parent/'JAXA单源-04'
sys.path.insert(0,str(d))
from replay4 import field,nsample,used,profile,baseline,tv,pair,segments,dist,sha,grid,read,save
def calc():
 os.chdir(HOME)
 results=[]
 for f,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/f)==h
 for r in read(A/'原版增补核验.csv'):
  if r['state'] not in ['A','B']:continue
  f=A.parents[1]/r['file'];assert f.resolve()==f and sha(f)==r['sha256']
  xy,=segments(f);p=grid(xy,20);km=dist(xy)[-1]/1000
  for src in ['JAXA','NASA']:
   h,m=field(p,nsample,(0,0)) if src=='NASA' else field(p)
   row=dict(id=r['id'],source=src,km=km,missing_ring=m)
   for s,y in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
    row[s+'up'],row[s+'down']=pair(y,tv(y))
   if src=='JAXA':assert all(abs(row['80'+k]-float(r['jaxa'+k]))<1.e-6 for k in ['up','down'])
   results.append(row)
 assert len(results)==18
 for f in ['预测增补.csv','增补NASA瓦片.csv']:assert not (HOME/f).exists()
 save('预测增补.csv',results)
 save('增补NASA瓦片.csv',list(used.values()))
 print(len(results),len(used))
if __name__=='__main__':calc()
~~~~~

## 早期/扩样-01/grf_predict.py

原文 SHA-256 ec8aa2c1943a95e37493ae8e5d2c7628be30c2a6406957facea117a40d77884f

~~~~~python
from extra_prediction import *
from progress_a import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(-5,48)]:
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
 data=json.loads((A/'GRF原件.json').read_text(encoding='utf8'))
 out=HOME/'GRF预测.csv'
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
    table('GRF预测.csv',list(old.values()),list(q))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/grf_reference.py

原文 SHA-256 cf0295b066545b303f89de8a8b2678233cb100a93d1a7ef644c4826300d6dc05

~~~~~python
from run_a import *
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'GRF测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'GRF原件.json').read_text(encoding='utf8')):
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['赛道ID'];p=points(dict(file=q['file'],km=q['actual']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='GRF测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('GRF参考请求.csv',logs);save('GRF测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-01/grf_tile.py

原文 SHA-256 261f4c787654005786efbaeadca5819102edf52919598199b927a961dfbb9176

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
 with fd.cf.ThreadPoolExecutor(2) as pool:list(pool.map(fd.task,[(s,-5,48) for s in (0,1)]))
 for s in (0,1):
  f=fd.out[s]/fd.tile(-5,48)
  assert f.is_file() and fd.sha(f)==fd.read(str(f)+'.sha256')
  print(s,fd.check(f,s,-5,48))
~~~~~

## 早期/扩样-01/join_org.py

原文 SHA-256 d045852aba7e471cb6be6cdadf5dedc834e9eb89125919611d67c28908ee0f68

~~~~~python
from progress_a import *
def merge(rows,db):
 current=load(base/'扩样进度.json')
 assert len(rows)==current['分布']['A']
 entries=load(base/'官网增补.json')
 if (base/'官网预测.csv').exists():
  db.update({(q['id'],q['source']):q for q in read(base/'官网预测.csv')})
 refs={r['id']:r for r in read(base/'官网测绘结果.csv')}
 pending=0; added=0; incomplete=0
 for r in entries:
  k=r['id'];ref=refs.get(k);j=db.get((k,'JAXA'))
  f=root/r['file'];assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  if ref and int(ref['missing']):incomplete+=1;continue
  if not ref or not j:pending+=1;continue
  u,d,t,v=map(float,[r['页面升'],r['页面降'],ref['up80'],ref['down80']])
  assert all(math.isfinite(a) and a>=0 for a in [u,d,t,v])
  note='、'.join(label for label,x,y in [('升',u,t),('降',d,v)] if abs(x-y)>max(50,.05*x))
  rows.append(dict(编号=k,地区='法国',赛事=r['赛事'],年份='2026',组别=r['组别'],平台='官网+TDT',线路家族=r['family'],官方升=u,官方降=d,JAXA升=round(float(j['80up']),2),JAXA降=round(float(j['80down']),2),地形升=round(t,2),地形降=round(v,2),官方减地形升=round(u-t,2),官方减地形降=round(d-v,2),复核方向=note,地形来源='IGN RGE ALTI',证据相对高程研究='扩样-01/官网测绘结果.csv',页面=r['官网'],文件相对tracks=r['file'],sha256=r['sha256']))
  added+=1
 n=len(rows);families=len(set(r['线路家族'] for r in rows))
 assert n==len(set(r['编号'] for r in rows))==len(set(r['sha256'] for r in rows))
 allpairs=[r for r in rows if (r['编号'],'NASA') in db]
 flags=[r for r in rows if r['复核方向']]
 flags.sort(key=lambda r:-max(abs(float(r['官方减地形升'])),abs(float(r['官方减地形降']))))
 table('全部有效路线.csv',rows,list(rows[0]))
 table('全部差异复核.csv',flags,list(rows[0]))
 limit=current['当前测绘队列上限']+added+pending
 files=len(list((root/'官方原版').glob('*.gpx')))
 time0=current['时间'];s=current['赛历'];hh=current['香港'];fr=current['法国']
 md=f"""# 累计高程研究扩样总览

存量统计时间为 {time0}。当前 **A 集 {n} 条，{families} 个线路家族**。共 {files} 个 GPX 文件，{current['分级']+len(entries)} 个进入本轮核验。其他 {files-current['分级']-len(entries)} 个含待查、重复和历史批次，不计入本轮。KML 和计时地图另存。对照统计仅使用两套独立预测都具备的 {len(allpairs)} 条，NASA 缺失不影响 A 的资格。

[全部有效路线](全部有效路线.csv) · [两套单源验证](扩样单源对照.md) · [差异复核 {len(flags)} 条](全部差异复核.csv) · [台账](../官方数据异常台账.md) · [原版索引](../../赛事轨迹索引.md)

|来源|本次核查|已入 A|说明|
|---|---:|---:|---|
|存量|548|{current['存量A']}|启动时已通过 120 条|
|赛事平台原件|11|{current['新增原件A']}|[分级和去重](原版增补核验.csv)|
|孚日官网原件|{len(entries)}|{added}|[官网凭据](官网增补.json)，待测 {pending} 条，缺值 {incomplete} 条|

地区分布为 {show(distribution(rows,'地区'))}。发布渠道为 {show(distribution(rows,'平台'))}。本轮有 {len(set(r['赛事'] for r in rows))} 个赛事名，独立组织方仍需核实。家族约束用于防止相似路线被重复当成独立测试。

|里程碑|尚缺合格路线|用途|
|---|---:|---|
|500|{max(0,500-n)}|工程与分组核验|
|1,000|{max(0,1000-n)}|训练选择器，检查平台偏好|
|2,000|{max(0,2000-n)}|跨地区与不同坡形验证|
|3,000|{max(0,3000-n)}|首轮完整研究，满足独立性后封闭测试|

**当前测绘队列的理论上限为 {limit} 条**，需从其他批次再补至少 {max(0,1000-limit)} 条才能达到 1,000。新赛事和测绘应同时扩展。官方升降仅用来追踪差异。监督和评价以地形为依据，JAXA 单源拟合，验证阶段 JAXA 与 NASA 各跑一次。重复家族和已看过的结果不能用作新的盲测。

- 法国存量已完成 {fr['法国复核']}/{fr['法国计划']} 条，失败请求 {fr['失败']} 批，缺测路线 {fr['缺测路线']} 条。[法国存量与香港记录](扩样进度.md)仅包含前两批。
- 香港已验 {hh['verified']}/{hh['target']} 幅，完整路线 {hh['full']}/16。孚日官网已取得 {len(refs)}/{len(entries)} 条[测绘结果](官网测绘结果.csv)。
- 公开赛历已检查 {s['已检查']}/{s['计划']} 页。[带升降的 {s['附升降的候选']} 条页面记录](赛历线索.csv)包含分段、不同年份和已核验记录，不计为新增原件。
- 官方与地形任一方向的差额同时超过 50 米、官方值的 5% 即列入复核。数值差异可能来自尺度、年份、桥隧和实际线路，需要证据才可判断官方有误。

本机任务有时限，最长跟踪 12 小时。重启后可按 [执行规则](扩样执行规则.md) 复算。各来源独立更新，有约 1 至 3 分钟差异。
"""
 save('扩样总览.md',md)
 return allpairs
~~~~~

## 早期/扩样-01/more_reference.py

原文 SHA-256 759ae818d605669e62be5bc4201ea8ba7068f0a24b0a820954f59d7e6588bb75

~~~~~python
"""Cross-batch reproduction pilot. Does not write to the locked ledgers."""
from run_a import *
import run_a
from PIL import Image
url='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
def tiles(p):
 x,y=(p*10800-.5).T;i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 for a in (0,1):
  for b in (0,1):
   yield i+a,j+b,(1-abs(x-i-a))*(1-abs(y-j-b))
def america(p,folder):
 logs=[];z=np.zeros(len(p));ws=np.zeros(len(p))
 keys=sorted({k for x,y,d in tiles(p) for k in zip(x//512,y//512)})
 print('USGS',len(keys),flush=True)
 for i,j in keys:
  file=folder/f'{i}_{j}.tif'
  assert file.resolve()==file
  box=np.array([i,j,i+1,j+1])*512/10800
  param=dict(bboxSR=4326,imageSR=4326,bbox=','.join('%.11f'%v for v in box),size='512,512',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',compression='LZ77',f='image')
  def decode(blob):
   with Image.open(io.BytesIO(blob)) as im:
    assert im.mode=='F' and im.size==(512,512)
    assert np.allclose(im.tag_v2[33550][:2],1/10800,rtol=0,atol=1.e-10)
    assert np.allclose(im.tag_v2[33922][3:5],box[[0,3]],rtol=0,atol=1.e-8)
    return np.array(im)
  if not file.exists():
   for attempt in range(3):
    time.sleep(1.25+attempt*3)
    try:
     r=requests.get(url,params=param,timeout=(12,60),allow_redirects=False)
     if r.status_code in [401,403,429]:raise PermissionError('provider denied')
     r.raise_for_status();decode(r.content)
     with file.open('xb') as a:a.write(r.content)
     break
    except (requests.RequestException,OSError) as exc:
     if isinstance(exc,PermissionError) or attempt==2:raise
  data=decode(file.read_bytes())
  for x,y,d in tiles(p):
   m=(x//512==i)&(y//512==j)&(d>0);q=data[511-y[m]%512,x[m]%512]
   z[m]+=np.where((q>-500)&(q<5000),q,np.nan)*d[m];ws[m]+=d[m]
  logs.append(dict(file=file.relative_to(BASE).as_posix(),sha256=sha(file),utc=datetime.fromtimestamp(file.stat().st_mtime,timezone.utc).isoformat(),source=requests.Request('GET',url,params=param).prepare().url))
  save('跨批美国来源.csv',logs)
 np.testing.assert_allclose(ws,1,rtol=0,atol=1e-9)
 return z
def run(mode):
 assert mode in ['us','fr']
 folder=BASE/('跨批美国' if mode=='us' else '跨批马提尼克')
 assert folder.resolve()==folder and not folder.is_junction()
 folder.mkdir(exist_ok=True)
 run_a.folder=folder
 assert sha(BASE/'跨批预测.csv')=='03531e809ae7b9642581949df6c5f53fd14d2820733a5e3ed9e361ca2b33d41b'
 v={(q['id'],q['source']):q for q in read(BASE/'跨批预测.csv')}
 out=[];logs=[]
 for r in sorted(read(BASE/'批次外原件核查.csv'),key=lambda r:float(r['公里'] or 0)):
  k=r['编号']
  if (k,'JAXA') not in v:continue
  if not ('chattanooga' in k if mode=='us' else 'TransMartinique' in r['赛事']):continue
  f=ROOT/r['原件'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==r['哈希']
  p=points(dict(file=r['原件'],km=r['公里']))
  if mode=='us':z=america(p,folder)
  else:
   a=[]
   for i in range(0,len(p),190):
    rec,q=task((k,i,p[i:i+190]));rec['path']=folder.name+'/'+Path(rec['path']).name
    logs.append(rec);a.extend(q)
    if len(logs)>=3 and all(e['error'] for e in logs[-3:]):raise RuntimeError('provider unavailable')
    if i==0 and not np.isfinite(q).any():break
   z=np.asarray(a);save('跨批法国来源.csv',logs)
  missing=len(p)-np.isfinite(z).sum()
  for span in [40,80,120]:
   item=dict(id=k,name=r['组别'],family='Chattanooga' if mode=='us' else 'TransMartinique',source='USGS 3DEP' if mode=='us' else 'IGN RGE Alti',samples=len(p),missing=int(missing),span=span,refup='',refdown='',officialup=r['公布升'],officialdown=r['公布降'],officialgap='',JAXAgap='',NASAgap='')
   if not missing:
    delta=np.diff(smooth(z,'tri',span//10+1));u=np.maximum(delta,0).sum();d=np.maximum(-delta,0).sum()
    item.update(refup=u,refdown=d,officialgap=max(abs(u-float(r['公布升'])),abs(d-float(r['公布降']))))
    for src in ('JAXA','NASA'):
     rec=v[k,src]
     item[src+'gap']=max(abs(u-float(rec[str(span)+'up'])),abs(d-float(rec[str(span)+'down'])))
   out.append(item)
  save('跨批测绘_'+mode+'.csv',out)
  print(utc(),k,len(p),missing,flush=True)
if __name__=='__main__':run(sys.argv[1])
~~~~~

## 早期/扩样-01/new_refs.py

原文 SHA-256 152e1645217ddb36c0173c01b1760997f194d95d0b48e4943d1422615e8feaec

~~~~~python
from run_a import *
from lxml import etree as ET
import run_a
from collections import Counter
def go():
 fresh=json.loads((BASE/'原版增补.json').read_text(encoding='utf8'))
 run_a.folder=BASE/'增补参考'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 records=[];logs=[]
 for rec in fresh:
  f=ROOT/rec['file']
  assert f.resolve()==f and sha(f)==rec['sha256']
  row={k:rec[k] for k in ['id','state','file','sha256','event','year','group','family','km','up','down','jaxaup','jaxadown','page','k','partner','overlap']}
  row.update(missing='',refup='',refdown='',flag='')
  records.append(row)
  if rec['state']!='B':continue
  rec['km']=rec['actual']
  p=points(rec);zz=[]
  for i in range(0,len(p),190):
   r,z=task((rec['k'],i,p[i:i+190]));r['path']='增补参考/'+Path(r['path']).name
   zz.extend(z);logs.append(r)
  z=np.array(zz)
  row['missing']=int(sum(~np.isfinite(z)))
  if not row['missing']:
   t=np.diff(smooth(z,'tri',9))
   row.update(state='A',refup=np.maximum(t,0).sum(),refdown=np.maximum(-t,0).sum())
   if any(abs(row['ref'+k]-row[k])>max(.05*row[k],50) for k in ['up','down']):row['flag']='需复核资料口径'
  print(row['id'],row['state'],row['missing'],flush=True)
  save('新增参考请求.csv',logs);save('原版增补核验.csv',records)
 save('原版增补核验.csv',records)
 print('complete',len(records))
if __name__=='__main__':go()
~~~~~

## 早期/扩样-01/org_predict.py

原文 SHA-256 6b0159ff8329cd54ec2fe64776fe2df6392d721266517568c4c0e20f7bf6fdc1

~~~~~python
from extra_prediction import *
from progress_a import table
import single,comparator,time
def prep():
 for name,h in json.loads((d/'manifest.json').read_text(encoding='utf8')).items():assert sha(d/name)==h
def register():
 local=A/'补充地形'
 for x,y in [(6,48),(6,47),(7,47)]:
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
 data=json.loads((A/'官网增补.json').read_text(encoding='utf8'))
 out=HOME/'官网预测.csv'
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
    table('官网预测.csv',list(old.values()),list(q))
  print(time.ctime(),len(old),len(data)*2,flush=True)
  if len(old)==len(data)*2 or '--watch' not in sys.argv:break
  time.sleep(60)
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/org_reference.py

原文 SHA-256 0bf8d979b0e33c9cb87f6e6ebb140d186b839ccf811609142680ffb36195feea

~~~~~python
from run_a import *
import run_a
def go():
 os.chdir(BASE)
 run_a.folder=BASE/'官网测绘'
 assert run_a.folder.resolve()==run_a.folder and not run_a.folder.is_junction()
 run_a.folder.mkdir(exist_ok=True)
 refs=[];logs=[]
 for q in json.loads((BASE/'官网增补.json').read_text(encoding='utf8')):
  f=ROOT/q['file'];assert f.resolve()==f and f.is_relative_to(ROOT/'官方原版') and sha(f)==q['sha256']
  k=q['赛道ID'];p=points(dict(file=q['file'],km=q['actual']));a=[]
  for i in range(0,len(p),190):
   r,z=task((k,i,p[i:i+190]))
   r['path']='官网测绘/'+Path(r['path']).name
   logs.append(r);a.extend(z)
   if len(logs)>=4 and all(v['error'] for v in logs[-4:]):raise RuntimeError('上游未响应')
  zz=np.asarray(a)
  missing=int(sum(~np.isfinite(zz)))
  row=dict(id=q['id'],n=len(zz),missing=missing)
  for span in [40,80,120]:
   delta=np.diff(smooth(zz,'tri',span//10+1))
   for key,sign in [('up',1),('down',-1)]:row[key+str(span)]=np.maximum(0,sign*delta).sum() if missing==0 else ''
  refs.append(row);save('官网参考请求.csv',logs);save('官网测绘结果.csv',refs)
  print(utc(),q['id'],len(logs),missing,flush=True)
if __name__=='__main__':go()
~~~~~

## 早期/扩样-01/partner_tdt.py

原文 SHA-256 ee31772ae70fe71a566641f3e4aac844652bef13104f576fa823c225e3e69698

~~~~~python
from public_tdt import *
from lxml import html,etree
import hashlib,re,csv,os,threading
from datetime import datetime,timezone
import numpy as np
cwd=P(__file__).resolve().parent
root=P(os.environ.get('TRACKS_DIR',cwd.parents[1]))
def parse(page,evt):
 doc=html.fromstring(page.decode('utf8'))
 for item in doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," toolGpx ")]'):
  k=item.get('data-id','')
  if not k.isdigit() or k not in evt['traceIDs'].split('_'):continue
  sec=doc.get_element_by_id('nav-parcours-'+k,None)
  if sec is None:continue
  def field(c):
   a=sec.xpath('.//i[contains(@class,"'+c+'")]/..')
   if len(a)!=1:return ''
   return ' '.join(a[0].text_content().split())
  fields=[field(c) for c in ('fa-arrows-alt-h','fa-arrow-circle-up','fa-arrow-circle-down')]
  date=field('fa-calendar')
  names=sec.xpath('.//*[@class="traceNom"]/text()')
  icons=sec.xpath('.//img[@class="sportIcon"]/@src')
  if len(names)!=1 or not icons or not any('sport_'+sport+'.' in icons[0] for sport in ['randotrail','trailurbain','trailblanc','courseroute']):continue
  if evt['dateDeb'][:4] not in date or not all(re.fullmatch(r'\d+(?:[.,]\d+)?\s*'+unit,x) for x,unit in zip(fields,['km','m','m'])):continue
  km,up,down=[float(x.split()[0].replace(',','.')) for x in fields]
  if km<3 or up<=0:continue
  yield dict(k=k,group=names[0].strip(),date=date,km=km,up=up,down=down,lines=fields,sport=icons[0].split('/')[-1],event=evt['nom'],country=evt['country'],year=int(evt['dateDeb'][:4]),page=base+'fr/event/'+evt['label'])
def geom(b):
 tree=etree.fromstring(b,parser=etree.XMLParser(resolve_entities=False,no_network=True))
 parts=tree.findall('.//{*}trkseg')+tree.findall('.//{*}rte')
 if len(parts)!=1:raise ValueError('segments')
 p=np.array([(float(t.get('lon')),float(t.get('lat'))) for t in parts[0] if t.tag.endswith(('trkpt','rtept'))])
 if len(p)<2 or not np.isfinite(p).all() or (abs(p)>[180,90]).any():raise ValueError('invalid')
 x,y=np.radians(p.T)
 d=12742000*np.arcsin(np.sqrt(np.sin(np.diff(y)/2)**2+np.cos(y[1:])*np.cos(y[:-1])*np.sin(np.diff(x)/2)**2))
 return dict(sha256=hashlib.sha256(b).hexdigest(),coord=hashlib.sha256(np.rint(p[:,::-1]*1e5).astype('<i4').tobytes()).hexdigest(),n=len(p),actual=d.sum()/1000,median=float(np.median(d)),p95=float(np.percentile(d,95)),maximum=float(d.max()),cx=float(p[0,0]),cy=float(p[0,1]))
def getevents():
 return {r['label']:r for p in sorted((cwd/'months').glob('*.json')) for r in json.loads(p.read_text(encoding='utf8')) if int(r['orgaID'] or 0)>0 and re.fullmatch('[a-z0-9-]+',r['label'])}
def run():
 store=cwd/'tdtnew';assert store.resolve()==store and not store.is_junction()
 store.mkdir(exist_ok=True)
 old=list(csv.DictReader((root/'index.csv').open(encoding='utf-8-sig')))
 known={r['编号'].split('_')[-1] for r in old if r['编号'].startswith('tdt_')}
 seen={r['坐标摘要'] for r in old if r['来源类型']=='原版'}
 lock=threading.Lock()
 for f in store.glob('*.json'):
  z=json.loads(f.read_text(encoding='utf8'));known.add(z['k']);seen.add(z['coord'])
 def handle(e):
  page=base+'fr/event/'+e['label']
  if not (set(e['traceIDs'].split('_'))-known):return
  s=requests.Session()
  try:
   time.sleep(.8)
   x=s.get(page,timeout=(10,45));x.raise_for_status()
   assert x.url==page
   for r in parse(x.content,e):
    k=r['k']
    with lock:
     if k in known:continue
     known.add(k)
    try:
     time.sleep(.6)
     b=gpx(s,page,k)
     r.update(geom(b))
     r['utc']=datetime.now(timezone.utc).isoformat()
     r['page_sha256']=hashlib.sha256(x.content).hexdigest()
     with lock:
      if r['coord'] in seen:continue
      seen.add(r['coord'])
      f=store/(k+'.gpx');meta=f.with_suffix('.json')
      if not f.exists():
       with f.open('xb') as h:h.write(b)
      assert f.read_bytes()==b
      with meta.open('x',encoding='utf8') as h:json.dump(r,h,ensure_ascii=False)
      print('new',k,r['event'],r['km'],flush=True)
    except Exception as exc:print('skip',k,type(exc).__name__,str(exc)[:55],flush=True)
  except Exception as exc:print('page',page,type(exc).__name__,flush=True)
 with ThreadPoolExecutor(2) as pool:list(pool.map(handle,getevents().values()))
 print('done',len(list(store.glob('*.json'))))
if __name__=='__main__':run()
~~~~~

## 早期/扩样-01/progress_a.py

原文 SHA-256 4023091b3a78c9053ee4cae00ac421c5c8c0b3a1f786d81f4440e319e6cfe7c0

~~~~~python
"""Local reconciliation of the two frozen batches. No web or account access."""
from pathlib import Path
import csv,io,os,sys,time,json,hashlib,math,re
from datetime import datetime,timezone,timedelta
from collections import Counter
home=Path(__file__).resolve().parent
live=home.parent.name=='高程研究'
base=home if live else Path(os.environ['TRACKS_DIR'])/'高程研究'/'扩样-01'
w=base.parent
root=w.parent
hk=w/'中国赛道验证'/'激光验证'
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,text):
 f=home/name
 tmp=f.with_suffix(f.suffix+'.writing')
 for p in (f,tmp):
  if p.resolve()!=p or p.is_symlink() or p.is_junction():raise RuntimeError(p)
 tmp.write_text(text,encoding='utf8',newline='')
 tmp.replace(f)
def table(name,rows,fields):
 out=io.StringIO(newline='')
 writer=csv.DictWriter(out,fieldnames=fields)
 writer.writeheader();writer.writerows(rows)
 save(name,'\ufeff'+out.getvalue())
def distribution(rows,k):return dict(Counter(r[k] for r in rows).most_common())
def show(d):return '、'.join(f'{k} {n}' for k,n in d.items())
def refresh():
 status=load(base/'存量进度.json'); news=load(base/'赛历进度.json'); hs=load(hk/'进度.json')
 old=read(base/'存量分级.csv')
 sources={r['编号']:r for r in read(root/'index.csv')}
 new=read(base/'原版增补核验.csv')
 add={x['id']:x for x in load(base/'原版增补.json')}
 assert len(old)==548 and len(new)==len(add)==11
 full={r['id']:r for r in read(hk/'测绘升降.csv') if r['span']=='80' and int(r['missing'])==0}
 byid={r['id']:r for r in old}
 for k,r in full.items():
  if k in byid:
   byid[k].update(group='A',reference='CEDD DTM 2020',evidence='中国赛道验证/激光验证/测绘升降.csv',refup=r['up'],refdown=r['down'])
 for r in old:
  evidence=sources[r['id']]
  assert r['sha256']==evidence['sha256'] and r['file']==evidence['文件']
  r.update(division=evidence['组别'],page=evidence['数据出处'],year=evidence['年份'])
 for r in new:
  raw=add[r['id']]
  assert r['sha256']==raw['sha256'] and raw['country']=='FR' and float(raw['up'])==float(r['up']) and float(raw['down'])==float(r['down'])
  r.update(division=r['group'],group=r['state'],platform='TDT',region='法国',evidence='扩样-01/原版增补核验.csv',reference='IGN RGE ALTI',page=r['page']+'#nav-parcours-'+r['k'])
 both=old+new
 assert len({x['id'] for x in both})==len(both)==len({x['sha256'] for x in both})
 a=[r for r in both if r['group']=='A']
 output=[]
 for r in a:
  assert (w/r['evidence']).is_file() and r['family'] and r['page']
  f=root/r['file'];assert f.resolve()==f and f.is_relative_to(root/'官方原版') and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  u,d,j,k,t,v=[float(r[x]) for x in ('up','down','jaxaup','jaxadown','refup','refdown')]
  assert all(math.isfinite(i) and i>=0 for i in (u,d,j,k,t,v))
  note='、'.join(label for label,x,y in [('升',u,t),('降',d,v)] if abs(x-y)>max(50,.05*x))
  output.append(dict(编号=r['id'],地区=r['region'],赛事=r['event'],年份=r['year'],组别=r['division'],平台=r['platform'],线路家族=r['family'],官方升=u,官方降=d,JAXA升=round(j,2),JAXA降=round(k,2),地形升=round(t,2),地形降=round(v,2),官方减地形升=round(u-t,2),官方减地形降=round(d-v,2),复核方向=note,地形来源=r['reference'],证据相对高程研究=r['evidence'],页面=r['page'],文件相对tracks=r['file'],sha256=r['sha256']))
 flags=[r for r in output if r['复核方向']]
 flags.sort(key=lambda r:-max(abs(r['官方减地形升']),abs(r['官方减地形降'])))
 groups=distribution(both,'group');n=len(a)
 cn={r['编号'] for r in read(hk/'覆盖.csv')}
 assert len(cn)==16
 pending=sum(r['group']=='B' and (r['state']=='法国待取' or r['id'] in cn) for r in old)
 ceiling=n+pending
 families=len(set(r['family'] for r in a))
 files=len(list((root/'官方原版').glob('*.gpx')))
 now=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
 countries=distribution(a,'region');platforms=distribution(a,'platform')
 done=(status['状态']!='运行中' and hs['verified']==hs['target'] and news['已检查']==news['计划'])
 result=dict(时间=now,目录GPX=files,分级=len(both),批次外=files-len(both),分布=groups,存量A=sum(r['group']=='A' for r in old),新增原件A=sum(r['group']=='A' for r in new),线路家族=families,赛事名称数=len(set(r['event'] for r in a)),地区=countries,平台=platforms,待复核差异=len(flags),当前测绘队列上限=ceiling,缺口={str(m):max(0,m-n) for m in (500,1000,2000,3000)},法国=status,香港=hs,赛历=news,各队列完结=done)
 md=f"""# 有效路线扩样进度

{now} 北京时间快照。分级仅覆盖 548 条存量和本次新增的 11 条。官方原版目录共有 {files} 个 GPX 文件，其中 {files-len(both)} 个未列入这两批。目录数包括待查及重复原件，KML 和计时地图另存。

**A 集 {n} 条，覆盖 {families} 个线路家族。** 启动前 120 条，存量补齐增加 {result['存量A']-120} 条，新原件通过 {result['新增原件A']} 条。[A级总表](A级总表.csv) · [存量](存量分级.csv) · [增补](原版增补核验.csv) · [统计](扩样进度.json)

|类别|条数|含义|
|---|---:|---|
|A|{n}|同版公布升降、原件几何、JAXA 与整程测绘参考均已核对|
|B|{groups.get('B',0)}|已算 JAXA，缺完整参考|
|Q|{groups.get('Q',0)}|近重复待核|
|C|{groups.get('C',0)}|非跑步组别|

按地区为 {show(countries)}。平台为 {show(platforms)}。共 {result['赛事名称数']} 个赛事名，未逐项核实组织方身份。家族内的组别及年份不能拆分到训练和封闭测试两侧。本文只计入库资格，不授予独立测试资格。

|有效路线目标|尚缺|用途|
|---|---:|---|
|500|{max(0,500-n)}|复验采集和分组流程|
|1,000|{max(0,1000-n)}|首批选择器和平台偏好检查|
|2,000|{max(0,2000-n)}|跨区、跨平台、坡形稳定性|
|3,000|{max(0,3000-n)}|首轮完整研究规划，另查封闭测试条件|

## 当前采集范围

- 法国 IGN 已处理 {status['法国复核']}/{status['法国计划']} 条，{status['下载批次']}/{status['总批次']} 批，缺测路线 {status['缺测路线']} 条，失败批次 {status['失败']}。香港 CEDD 已验 {hs['verified']}/{hs['target']} 幅，整程可用 {len(full)}/16 条。
- 即使这两条队列中其余 {pending} 条全部通过，也最多有 {ceiling} 条 A。到 1,000 至少还要从其他批次取得 {max(0,1000-ceiling)} 条合格路线。没有把下载速度外推为达标日期。
- 已检查 [公开赛历](赛历进度.json) {news['已检查']}/{news['计划']} 个赛事页面，有 {news['附升降的候选']} 条带升降的[赛道或分段线索](赛历线索.csv)。含备用线、分段、旧版及可能与存量重复的条目。取得同版原件并复核前计入 A 的数量为零。

## 差异复核

[逐条差异](复核差异.csv) 中有 {len(flags)} 条路线至少一个方向与 80 米跨度参考相差超过 50 米且超过官方值的 5%。仅用于安排人工核查。需检查年份、版本、桥隧、测绘年代、尺度及跨区缺口，不能仅凭差异认定官方有误。正差表示官方更高。保留[原有核查台账](../官方数据异常台账.md)。JAXA 单源拟合，NASA 单源另行验证，不用官方数值选参。

本机运行期间约每分钟汇总一次，数据源独立更新。以各来源时间为准。运行 python -B progress_a.py 可离线重算一次，加 --watch 可在本机跟踪至队列结束或 12 小时。重启后不会自启动。
"""
 table('A级总表.csv',output,list(output[0]))
 table('复核差异.csv',flags,list(output[0]))
 save('扩样进度.json',json.dumps(result,ensure_ascii=False,indent=1))
 save('扩样进度.md',md)
 print(now,groups,families,ceiling,len(flags),flush=True)
 return done
if __name__=='__main__':
 watch='--watch' in sys.argv
 for i in range(721 if watch else 1):
  if i:time.sleep(60)
  try:
   if refresh():break
  except (PermissionError,json.JSONDecodeError,FileNotFoundError) as exc:
   if not watch:raise
   print('deferred',type(exc).__name__,flush=True)
~~~~~

## 早期/扩样-01/public_tdt.py

原文 SHA-256 72a858534217f5d5191d8227c2242756525103735ef03b1fe9b127b9d4389e82

~~~~~python
import json,requests,sys,time
from pathlib import Path as P
from concurrent.futures import ThreadPoolExecutor
base='https://tracedetrail.fr/'
def calendar(s,y,m):
 r=s.post(base+'event/getEventsCalendar/all/all/all',data=dict(month=m,year=y),headers={'Referer':base+'fr/calendar','X-Requested-With':'XMLHttpRequest'},timeout=(12,50));r.raise_for_status()
 v=r.json();assert v['success'] and isinstance(v['data'],list)
 return v['data']
def gpx(s,page,k):
 addr=base+'download/getFile/tracedetrail';d=dict(traceID=k,format='gpx',trace=1,pi=0,waytypes=0,devneg=0,devpos=0,distance=0,dir=0)
 h={'Referer':page,'Origin':base[:-1]}
 r=s.post(addr,headers=dict(h,**{'X-Requested-With':'XMLHttpRequest'}),data=dict(d,check=1),timeout=(12,35));r.raise_for_status()
 v=r.json()
 if str(v.get('success'))!='1':raise ValueError('not public '+str(v.get('msg',''))[:50])
 time.sleep(.4)
 a=s.post(addr,headers=h,data=dict(d,download=1),timeout=(12,50));a.raise_for_status()
 if b'<gpx' not in a.content[:2000]:raise ValueError('not GPX')
 return a.content
if __name__=='__main__':
 s=requests.Session()
 page=base+'fr/event/beaujolais-villages-trail-2026'
 for mode in ['calendar','gpx']:
  try:
   if mode=='calendar':
    a=calendar(s,2026,9);print(len(a),list(a[0]),[(r.get('label'),r.get('orgaID'),r.get('dateDeb')) for r in a[:3]],flush=True)
    P('eventprobe.json').write_text(json.dumps(a,ensure_ascii=False),encoding='utf8')
   else:
    s.get(page,timeout=20).raise_for_status()
    b=gpx(s,page,327548);print('gpxtest',len(b),flush=True)
  except Exception as exc:print(mode,type(exc).__name__,str(exc)[:185],flush=True)
~~~~~

## 早期/扩样-01/rest_predict.py

原文 SHA-256 f562abf513bd2d2863b5a81dc114c5e49129a04be07d85b9ccceadd59067be3b

~~~~~python
from org_predict import *
from progress_a import table
import numpy as np
def run_all():
 prep()
 for f in (A.parent/'第二阶段'/'tiles'/'下载记录').glob('*.json'):
  rec=json.loads(f.read_text(encoding='utf8'));s,_,x,y=f.stem.split('_')
  if s=='1':
   tile=f.parent.parent/'nasadem-hgt-v001'/f.stem[2:]
   comparator.catalogue().setdefault((int(x),int(y.split(".")[0])),(tile,rec['sha256'],rec['nodata']))
 rows=[]
 for r in read(HOME/'批次外原件核查.csv'):
  if r['原因']!='待补地形和版本复核':continue
  f=A.parents[1]/r['原件'];assert f.resolve()==f and sha(f)==r['哈希']
  for src in ('JAXA','NASA'):
   try:v=predict(f,src,r['编号'])
   except single.MissingData:print('missing',r['编号'],src);continue
   rows.append(v)
  print(r['编号'],r['赛事'],len(rows),flush=True)
 table('跨批预测.csv',rows,list(rows[0]))
if __name__=='__main__':run_all()
~~~~~

## 早期/扩样-01/run_a.py

原文 SHA-256 9bb2b137fe56cec1f53c8726cd553f0d5949a2045461fe5debfb66172a76adef

~~~~~python
from expand_a import *
from collections import Counter
api='https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json'
local=threading.local()
folder=BASE/'ign'
def parse(p,b):
 a=json.loads(b)['elevations']
 if len(a)!=len(p) or np.max(abs(np.array([[q['lon'],q['lat']] for q in a])-p))>1.e-6:raise ValueError('coordinate mismatch')
 return np.array([q['z'] if q.get('measures') and q['measures'][0].get('source_name')=='RGE Alti IGN' and -500<q['z']<7000 else np.nan for q in a],float)
def task(item):
 k,start,p=item;f=folder/f'{k}_{start}.json'
 assert k.isdigit() and f.resolve()==f and not f.is_symlink()
 z=None;err=''
 if f.exists():z=parse(p,f.read_bytes())
 elif '--offline' not in sys.argv:
  if not hasattr(local,'s'):local.s=requests.Session()
  make=lambda s:'|'.join('%.7f'%v for v in s)
  args=dict(lon=make(p[:,0]),lat=make(p[:,1]),resource='ign_rge_alti_wld',measures='true',zonly='false')
  for trial in range(4):
   try:
    time.sleep(1.)
    r=local.s.get(api,params=args,timeout=(12,55),allow_redirects=False)
    if r.status_code in (401,403):raise PermissionError('provider denied')
    if r.status_code==429:time.sleep(60)
    r.raise_for_status();assert r.status_code==200
    z=parse(p,r.content)
    tmp=f.with_suffix('.part')
    assert tmp.resolve()==tmp and not tmp.is_symlink()
    tmp.write_bytes(r.content);tmp.rename(f)
    break
   except (requests.RequestException,ValueError,KeyError) as e:
    if trial==3:err=type(e).__name__
    else:time.sleep(4*2**trial)
 if z is None:z=np.full(len(p),np.nan);err=err or '未下载'
 rec=dict(key=k,start=start,n=len(p),source=api,path='ign/'+f.name,sha256=sha(f) if f.exists() else '',missing=int(sum(~np.isfinite(z))),error=err,download_utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat() if f.exists() else '')
 return rec,z
def summarize(data,logs,refs,plan,state):
 for r in read(W/'中国赛道验证'/'激光验证'/'测绘升降.csv'):
  if r['span']=='80' and r['id'] in data:data[r['id']].update(group='A',state='已有全程参考',reference='CEDD DTM 2020',evidence='中国赛道验证/激光验证/测绘升降.csv',refup=r['up'],refdown=r['down'])
 rows=list(data.values());core=[r for r in rows if r['group']=='A']
 status=dict(更新UTC=utc(),状态=state,原预审=len(rows),A=len(core),B=len(rows)-len(core),线路家族=len(set(r['family'] for r in core)),赛事名=len(set(r['event'] for r in core)),平台=dict(Counter(r['platform'] for r in core)),地区=dict(Counter(r['region'] for r in core)),法国复核=len(refs),法国计划=len(plan),下载批次=len(logs),总批次=sum((len(p)+189)//190 for p in plan.values()),失败=sum(bool(r['error']) for r in logs),缺测路线=sum(r['missing']>0 for r in refs),到1000还需=max(0,1000-len(core)))
 if '--offline' in sys.argv:print(status);return
 save('存量分级.csv',rows);save('法国测绘.csv',refs);save('请求清单.csv',logs)
 write(BASE/'存量进度.json',json.dumps(status,indent=1,ensure_ascii=False))
 print(utc(),len(core),len(refs),len(logs),status['失败'],flush=True)
def main():
 for f,h in json.loads((BASE/'lock_A.json').read_text(encoding='utf8')).items():assert sha(BASE/f)==h
 if '--offline' not in sys.argv:
  import msvcrt
  gate=(BASE/'ign-run.lock').open('a+b')
  gate.seek(0);msvcrt.locking(gate.fileno(),msvcrt.LK_NBLCK,1)
  assert folder.resolve()==folder and not folder.is_junction() and not folder.is_symlink()
  folder.mkdir(exist_ok=True)
 existing=BASE/'请求清单.csv'
 if existing.exists():
  for r in read(existing):
   if r['sha256']:assert sha(BASE/r['path'])==r['sha256']
 data={r['id']:r for r in read(BASE/'存量起点.csv')}
 lookup={r['key']:r for r in data.values()}
 plan=dict(np.load(BASE/'points_A.npz'))
 logs=[];refs=[]
 if '--offline' not in sys.argv:summarize(data,logs,refs,plan,'运行中')
 with ThreadPoolExecutor(3) as pool:
  for k,p in plan.items():
   row=lookup[k]
   assert sha(ROOT/row['file'])==row['sha256']
   arr=[];bad=0
   for r,z in pool.map(task,[(k,i,p[i:i+190]) for i in range(0,len(p),190)]):
    arr.extend(z);logs.append(r);bad+=int(bool(r['error']))
   z=np.array(arr);assert len(z)==len(p)
   missing=sum(~np.isfinite(z))
   q=dict(id=row['id'],key=k,n=len(p),missing=int(missing),failed=bad)
   for span in [0,40,80,120]:
    y=smooth(z,'tri',1+span//10)
    for label,d in [('up',1),('down',-1)]:
     q[label+str(span)]=np.maximum(0,d*np.diff(y)).sum() if not missing else ''
   if not missing:
    row.update(group='A',reference='IGN RGE ALTI',state='全程已复核',evidence='扩样-01/法国测绘.csv',refup=q['up80'],refdown=q['down80'])
   else:row['state']='请求未完成' if bad else '测绘缺值'
   refs.append(q)
   if '--offline' not in sys.argv:summarize(data,logs,refs,plan,'运行中')
   if bad>=4 and bad==len(arr[::190]) and '--offline' not in sys.argv:raise RuntimeError('upstream unavailable')
 summarize(data,logs,refs,plan,'完成' if not any(r['error'] for r in logs) else '存在缺批')
if __name__=='__main__':main()
~~~~~
