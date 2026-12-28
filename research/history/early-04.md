# 早期研究与原料接入 · 5

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 早期/1.5.0离线验证-01/native67.hpp

同文位置 后期/native67.hpp

原文 SHA-256 af83ea2db866a31f7a367942e4f00c22bbfe965d8f487e2419f0f1e68fa5a1f3

~~~~~cpp
// Research implementation of profile67.py, encoding the 4231 fold 0 end-to-end model.
#pragma once
#include "weights67.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <utility>
#include <vector>
namespace terrain {
using std::size_t;
constexpr double rad = 0.017453292519943295769;
struct Point {double lon,lat;};
using Route=std::vector<Point>;
using Heights=std::vector<double>;
using Observations=std::vector<std::array<double,9>>;
struct Total {double up=0,down=0,meters=0;};
struct Profile {Heights z; Total sum; bool limited=false;};
double distance(Point a,Point b) {
 const double dx=std::sin((b.lon*rad-a.lon*rad)*.5),dy=std::sin((b.lat*rad-a.lat*rad)*.5);
 return 12742000.*std::asin(std::sqrt(std::clamp(dy*dy+std::cos(a.lat*rad)*std::cos(b.lat*rad)*dx*dx,0.,1.)));
}
Point between(Point a,Point b,double t){return {a.lon+t*(b.lon-a.lon),a.lat+t*(b.lat-a.lat)};}
std::vector<double> arc(const Route& xy){
 if(xy.size()<2)throw std::runtime_error("short segment");
 std::vector<double>d(xy.size(),0.);
 for(size_t i=1;i<xy.size();++i)d[i]=d[i-1]+distance(xy[i-1],xy[i]);
 if(!std::isfinite(d.back())||d.back()<=0)throw std::runtime_error("empty segment");
 return d;
}
Route densify(const Route& raw) {
 if(raw.size()<2)throw std::runtime_error("short segment");
 for(auto p:raw)if(!std::isfinite(p.lon)||!std::isfinite(p.lat)||std::abs(p.lon)>180.||std::abs(p.lat)>90.)throw std::runtime_error("coordinates");
 Route xy;
 double length=0;
 for(size_t i=1;i<raw.size();++i) {
  auto a=raw[i-1],b=raw[i];
  auto prior=length;length+=distance(a,b);
  double step=length-prior;
  if(std::abs(a.lon-b.lon)>180.||step>500.)throw std::runtime_error("jump");
  auto n=std::max(1,int(std::ceil(step/10.)));
  for(int j=0;j<n;++j)xy.push_back(between(a,b,double(j)/n));
 }
 xy.push_back(raw.back());return xy;
}
Point interpolate(const Route& p,const Heights& d,double at) {
 if(at>=d.back())return p.back();
 if(at<=0.)return p.front();
 auto i=static_cast<size_t>(std::upper_bound(d.begin(),d.end(),at)-d.begin());
 return between(p[i-1],p[i],(at-d[i-1])/(d[i]-d[i-1]));
}
std::pair<Route,double> grid(const Route& p){
 auto d=arc(p);double length=d.back();
 size_t n=std::max<size_t>(1,static_cast<size_t>(std::nearbyint(length/20.)));
 Route q(n+1);double step=length/n;
 for(size_t i=0;i<=n;++i)q[i]=interpolate(p,d,i*step);
 q.back()=p.back();return {q,length};
}
double half(const Heights& y) {
 double sum=0;for(size_t j=1;j<y.size();++j)sum+=std::abs(y[j]-y[j-1]);return .5*sum;
}
double silu(double x){return x/(1+std::exp(std::clamp(-x,-80.,80.)));}
template<size_t N> using Vec=std::array<double,N>;
template<size_t Out,size_t In>
Vec<Out> applyLayer(const Vec<In>& v,const float* weight,const float* bias){
 Vec<Out> row={};
 for(size_t i=0;i<In;++i)for(size_t k=0;k<Out;++k)row[k]+=v[i]*weight[i*Out+k];
 for(size_t k=0;k<Out;++k)row[k]+=bias[k];
 return row;
}
using Windows=std::vector<std::array<float,81>>;
Vec<8> terrain67(const std::array<float,81>& tile) {
 using namespace params67;
 Vec<32> finalStage{};
 for(int cy=0;cy<2;++cy)for(int cx=0;cx<2;++cx) {
  Vec<32> combined{};
  for(int u=0;u<2;++u)for(int v=0;v<2;++v){
   Vec<9> nine{};
   const int y=4*cy+2*u,x=4*cx+2*v;
   for(int j=0;j<3;++j)for(int k=0;k<3;++k)nine[3*j+k]=tile[(y+j)*9+x+k];
   auto q=applyLayer<8>(nine,patch_0_weight,patch_0_bias);
   for(int k=0;k<8;++k)combined[8*(2*u+v)+k]=silu(q[k]);
  }
  auto q=applyLayer<8>(combined,patch_1_weight,patch_1_bias);
  for(int k=0;k<8;++k)finalStage[8*(2*cy+cx)+k]=silu(q[k]);
 }
 auto q=applyLayer<8>(finalStage,patch_2_weight,patch_2_bias);
 for(double &x:q)x=silu(x);
 return q;
}
Heights predict(const Route& p,const Observations& h,const Windows& tiles) {
 using namespace params67;
 const size_t n=p.size();if(n<2||h.size()!=n||tiles.size()!=n)throw std::runtime_error("dimensions");
 std::vector<Vec<24>> v(n),u(n);
 for(size_t i=0;i<n;++i){
  double x=h[i][0];auto a=p[i>3?i-3:0],b=p[std::min(n-1,i+3)];
  double vx=(b.lon-a.lon)*std::cos(p[i].lat*rad),vy=b.lat-a.lat;
  double m=std::max(std::hypot(vx,vy),1.e-10);
  Vec<24> f{};f[0]=std::asinh(x/1000.);
  for(int j=1;j<9;++j)f[j]=std::asinh((h[i][j]-x)/(j<=4?4.:10.));
  f[9]=std::asinh((h[i==0?0:i-1][0]-x)/3.);
  f[10]=std::asinh((h[std::min(i+1,n-1)][0]-x)/3.);
  f[11]=vx/m;f[12]=vy/m;
  for(double& val:f)val=static_cast<float>(val);
  const auto patch=terrain67(tiles[i]);
  std::copy(patch.begin(),patch.end(),f.begin()+16);
  auto r=f;std::swap(r[9],r[10]);r[11]*=-1.;r[12]*=-1.;
  auto l1=applyLayer<24>(f,stem_weight,stem_bias),l2=applyLayer<24>(r,stem_weight,stem_bias);
  for(int k=0;k<24;++k)v[i][k]=.5*(silu(l1[k])+silu(l2[k]));
 }
 const float* w[]={convs_0_weight,convs_1_weight,convs_2_weight,convs_3_weight,convs_4_weight};
 const float* b[]={convs_0_bias,convs_1_bias,convs_2_bias,convs_3_bias,convs_4_bias};
 for(size_t j=0;j<5;++j){
  const size_t d=1U<<j;
  for(size_t i=0;i<n;++i){
   Vec<48> input{};
   const auto& l=v[i<d?i:i-d];const auto& r=v[i+d>=n?i:i+d];
   for(int k=0;k<24;++k){input[k]=v[i][k];input[k+24]=(l[k]+r[k])*.5;}
   auto z=applyLayer<24>(input,w[j],b[j]);
   for(int k=0;k<24;++k)u[i][k]=v[i][k]+.7*silu(z[k]);
  }
  std::swap(u,v);
 }
 Heights s(n);
 for(size_t i=0;i<n;++i)s[i]=applyLayer<1>(v[i],out_weight,out_bias)[0];
 return s;
}
Profile run(const Route& p,const Observations& h,double length,const Windows& tiles) {
 auto s=predict(p,h,tiles);size_t n=p.size();Heights x(n),z(n);
 for(size_t i=0;i<n;++i)x[i]=h[i][0];
 bool fixed=n<52||std::is_sorted(x.begin(),x.end())||std::is_sorted(x.rbegin(),x.rend());
 for(size_t i=0;i<n;++i){
  auto mm=std::minmax_element(x.begin()+(i>3?i-3:0),x.begin()+std::min(i+4,n));
  double fade=fixed?0.:std::min(1.,std::min(i,n-1-i)/3.);
  z[i]=x[i]+std::clamp(8.*std::tanh(.25*s[i])*fade,*mm.first-x[i],*mm.second-x[i]);
 }
 double cap=half(x),tv=half(z);bool active=tv>cap+1.e-8;
 if(active) {
  double m=.5*std::abs(x.back()-x.front()),f=std::max(0.,(cap-m)/(tv-m));
  for(size_t i=0;i<n;++i){
   double y=x.front()+(x.back()-x.front())*(double(i)/(n-1));z[i]=y+(z[i]-y)*f;
  }
 }
 z.front()=x.front();z.back()=x.back();
 if(half(z)>cap+1.e-6)throw std::runtime_error("variation");
 Total a;
 for(size_t i=1;i<n;++i){
  double delta=z[i]-z[i-1];a.up+=std::max(0.,delta);a.down+=std::max(0.,-delta);a.meters+=std::hypot(length/(n-1),delta);
 }
 if(!std::isfinite(a.meters)||std::abs(a.up-a.down-z.back()+z.front())>1.e-6)throw std::runtime_error("inconsistent output");
 return {std::move(z),a,active};
}
}
~~~~~

## 早期/1.5.0离线验证-01/nodata66.py

同文位置 后期/nodata66.py

原文 SHA-256 6e4be649623f2ff979c68d1a39bb136f6eeb445110fb64cb45a7195d485223e8

~~~~~python
from testnative66 import *
import struct
def synthetic66(marker):
 # Test-only uncompressed integer grid. All pixels are 123 except a single missing center.
 n=3600;nc=11;start=8+2+nc*12+4
 head=struct.pack('<2sHIH',b'II',42,8,nc)
 for key,t,v in [(256,4,n),(257,4,n),(258,3,16),(259,3,1),(262,3,1),(273,4,start),(277,3,1),(278,4,n),(279,4,n*n*2),(284,3,1),(339,3,2)]:head+=struct.pack('<HHII',key,t,1,v)
 head+=bytes(4)
 data=np.full((n,n),123,dtype='<i2');data[1799,1800]=marker
 z=head+data.tobytes()
 f=H/('nodata-test-'+str(-marker)+'.tif');assert f.resolve()==f
 if not f.exists():
  with f.open('xb') as w:w.write(z)
 assert sha(f)==hashlib.sha256(z).hexdigest()
 return dict(x=0,y=0,path=str(f),nodata=marker,sha=sha(f))
def test():
 records=[]
 for marker in [-32768,-9999]:
  t=synthetic66(marker)
  def at(x,y):return ((1800.5+x)/3600+3./(111195.*np.cos(np.deg2rad((1800.5+y)/3600-6./111195.))),(1800.5+y)/3600-6./111195.)
  good=fixture('valid'+str(-marker),[[at(6,0),at(10,0)]])
  center=fixture('center'+str(-marker),[[at(0,0),at(2,0)]])
  adjacent=fixture('adjacent'+str(-marker),[[at(-1.2,0),at(-4.,0)]])
  a,b,c=native([t],[good,center,adjacent])['rows']
  assert all(abs(p-123)<1.e-6 for p in a['segments'][0]['z']) and a['fallback']==0
  assert b['error']=='missing center'
  assert c['fallback']>0 and max(abs(np.array(c['segments'][0]['z'])-123.))<1.e-6
  records.append(dict(marker=marker,dx=a['segments'][0]['m3'],error=b['error'],recover=c['fallback']))
 print(records);save('缺值检查66.csv',records)
if __name__=='__main__':test()
~~~~~

## 早期/1.5.0离线验证-01/rebuild69.py

同文位置 后期/rebuild69.py

原文 SHA-256 f4e40a772566f2f9e7287d71700689238259dc2d26089cdf79343f7bbbfca0d4

~~~~~python
from nodata66 import synthetic66,fixture
from testnative66 import alltiles,case,SDK
from base40 import *
import subprocess
from time import perf_counter
def app(n,tiles,cases,valid=True):
 exe=H/'build69'/f'native{n}.exe'
 assert exe.is_file() and exe.resolve()==exe
 env={k:v for k,v in os.environ.items()if k.upper()in ('SYSTEMROOT','WINDIR','TEMP','TMP')}
 env['PATH']=os.pathsep.join([str(SDK/'qt/bin'),str(SDK/'compiler/bin'),str(Path(os.environ['SystemRoot'])/'System32')])
 raw=json.dumps(dict(version='1.0.0' if valid else '0.0.0',tiles=tiles,cases=cases)).encode()+b'\n'
 r=subprocess.run([str(exe)],input=raw,cwd=exe.parent,env=env,timeout=180,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=0x08000000)
 if not valid:
  assert r.returncode!=0 and b'manifest version'in r.stderr
  return None
 assert r.returncode==0,r.stderr[:220]
 body=json.loads(r.stdout);assert body['weights']==load(H/f'原生验证{n}.json')['weights']
 assert len(body['rows'])==len(cases)
 return body
def generate(name,body):
 f=H/('synthetic69-'+name+'.gpx');assert f.resolve()==f
 if not f.exists():
  with f.open('xb')as w:w.write(body.encode())
 assert f.read_text('utf8')==body
 return dict(key=name,path=str(f),sha=sha(f))
def tests(n):
 report=[]
 app(n,[],[],False);views=[]
 for marker in (-32768,-9999):
  t=synthetic66(marker)
  def at(x,y):
   a=(1800.5+y)/3600-6./111195.
   return ((1800.5+x)/3600+3./(111195.*np.cos(np.deg2rad(a))),a)
  good=fixture('clean'+str(-marker),[[at(6,0),at(10,0)]])
  center=fixture('center'+str(-marker),[[at(0,0),at(2,0)]])
  edge=fixture('adjacent'+str(-marker),[[at(-1.2,0),at(-4.,0)]])
  off=fixture('lateral'+str(-marker),[[at(3.1,0),at(5.,0)]])
  r='<rte>'+''.join('<rtept lon="%s" lat="%s"><ele>-6000</ele></rtept>'%xy for xy in [at(6,0),at(10,0)])+'</rte>'
  cases=[good,center,edge,off,generate('rte','<gpx>'+r+'</gpx>'),generate('mix','<gpx>'+r+'<trk><trkseg/></trk></gpx>'),generate('dtd','<!DOCTYPE gpx><gpx>'+r+'</gpx>'),generate('empty','<gpx></gpx>'),generate('bad','<gpx>'+r),generate('range','<gpx><rte><rtept lon="900" lat="20"/><rtept lon="900" lat="20"/></rte></gpx>')]
  rows=app(n,[t],cases)['rows'];two='missing 2-D sample' if n==67 else None
  expected=[None,'missing center',two,two,None,'mixed geometry','DTD not supported','GPX parse failed','GPX parse failed','coordinates']
  assert [a.get('error')for a in rows]==expected,rows
  assert rows[0]['segments']==rows[4]['segments']
  if n==66:assert rows[2]['fallback']==3 and rows[3]['fallback']==0
  for q,row,expect in zip(cases,rows,expected):
   if expect is None:
    assert all(abs(p-123.)<1e-6 for p in row['segments'][0]['z'])
   report.append(dict(net=n,marker=marker,fixture=q['key'],expected=expect or 'ok',actual=row.get('error','ok'),recovered=row.get('fallback',0)))
 return report
def main():
 tiles,cases,assets=alltiles();out=[];special=[];bins={}
 for n in [66,67]:
  special.extend(tests(n));exe=H/'build69'/f'native{n}.exe';bins[n]=dict(size=exe.stat().st_size,hash=sha(exe))
  table={(r['key'],int(r['rev']),int(r['truncate'])):r for r in read(H/f'原生数值{n}.csv')}
  jobs=[dict(case(q),reverse=rev)for q in cases for rev in (False,True)]+[dict(case(q),truncate=True)for q in cases if q['km']>100]
  assert len(jobs)==len(table)==161
  for i in range(0,len(jobs),16):
   batch=jobs[i:i+16];records=app(n,tiles,batch)['rows']
   for r,v in zip(batch,records,strict=True):
    ix=r['key'],int(r.get('reverse',0)),int(r.get('truncate',0));q=table[ix]
    s,=v['segments'];assert len(s['z'])==int(q['steps'])+1 and v['fallback']==int(q['fallback'])
    err=max(abs(s[k]-float(q[j]))for k,j in [('up','upVal'),('down','downVal'),('m3','distVal')]);assert err<1.e-5
    g=np.diff(s['z'])
    assert max(abs(max0-value) for max0,value in [(np.maximum(g,0).sum(),s['up']),(np.maximum(-g,0).sum(),s['down'])])<1.e-6
    out.append(dict(net=n,key=ix[0],rev=ix[1],truncate=ix[2],error=err,up=s['up'],down=s['down'],m3=s['m3']))
  print(n,len(special),len(out),max(a['error'] for a in out),flush=True)
 save('重建69.csv',out);save('样例69.csv',special)
 write('重建69.json',dict(platform='Windows x64',compiler='Clang 22.1.7',bin=bins,files={f:sha(H/f)for f in ['CMakeLists.txt','build69.ps1','原生验证66.json','原生验证67.json','rebuild69.py','重建69.csv','样例69.csv']}))
if __name__=='__main__':main()
~~~~~

## 早期/1.5.0离线验证-01/smoke69.py

同文位置 后期/smoke69.py

原文 SHA-256 60b24988efeaf14cc72d58ce090be33f226dd0c318ad681c26d3e5a391f2839c

~~~~~python
"""Optional research self-test using only the Python standard library and two freshly built programs."""
import sys,subprocess,hashlib,json,struct,math,tempfile,os
from pathlib import Path
def digest(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def generated(folder):
 # A deterministic integer hill; no survey, network or training data used.
 n=3600;count=11;offset=8+2+12*count+4;fp=folder/'fixture.tif'
 with fp.open('xb') as w:
  w.write(struct.pack('<2sHIH',b'II',42,8,count))
  for key,t,val in [(256,4,n),(257,4,n),(258,3,16),(259,3,1),(262,3,1),(273,4,offset),(277,3,1),(278,4,n),(279,4,n*n*2),(284,3,1),(339,3,2)]:w.write(struct.pack('<HHII',key,t,1,val))
  w.write(bytes(4))
  row=struct.pack('<3600h',*(int(round(170+18*math.cos(i*.24)+2.*math.sin(i*1.2)))for i in range(n)))
  for j in range(n):w.write(row)
 raw=folder/'example.gpx'
 raw.write_text('<gpx version="1.1"><trk><trkseg>'+''.join('<trkpt lat="0.5" lon="%.10f"><ele>88888</ele></trkpt>'%(.47+j*.001)for j in range(61))+'</trkseg></trk></gpx>',encoding='ascii')
 job=dict(version='1.0.0',tiles=[dict(path=str(fp),sha=digest(fp),x=0,y=0,nodata=-32768)],cases=[dict(path=str(raw),sha=digest(raw),reverse=rev)for rev in [False,True]])
 return json.dumps(job).encode('utf8')+b'\n'
def check(build):
 base=Path(__file__).resolve().parent;opts={'creationflags':0x08000000}if os.name=='nt'else {}
 with tempfile.TemporaryDirectory(dir=build,prefix='smoke69_') as d:
  request=generated(Path(d))
  for n in (66,67):
   app=build/(f'native{n}'+('.exe'if os.name=='nt' else ''))
   tx=subprocess.run([app],input=request,capture_output=True,timeout=60,check=True,**opts)
   doc=json.loads(tx.stdout);ref=json.loads((base/f'原生验证{n}.json').read_bytes())
   assert doc['weights']==ref['weights'] and len(doc['rows'])==2
   a,b=[r['segments'][0]for r in doc['rows']];z=a['z'];dz=[q-p for p,q in zip(z,z[1:])]
   assert len(z)>300 and all(130<=q<=205 for q in z)
   assert max(abs(p-q)for p,q in zip(z,b['z'][::-1],strict=True))<1e-5
   assert abs(sum(max(v,0.) for v in dz)-a['up'])<1.e-6 and abs(sum(max(-v,0.)for v in dz)-a['down'])<1.e-6
   assert abs(a['up']-b['down'])<1e-5 and abs(a['m3']-b['m3'])<1.e-5 and a['m3']>=6650
   print(n,len(z),round(a['up'],5),round(a['down'],5),round(a['m3'],5))
if __name__=='__main__':
 check(Path(sys.argv[1]).resolve())
~~~~~

## 早期/1.5.0离线验证-01/testnative66.py

同文位置 后期/testnative66.py

原文 SHA-256 c42de834c11e492e1dd2b7c6e5a0e9165ee2b99a301fb91980e6937094441dc0

~~~~~python
from export66 import source66
from profile66 import *
from base40 import *
import subprocess
SDK=Path('<local-path>')
def native(tiles,cases):
 p=H/'native66.exe';assert p.resolve()==p
 # Provide only native Qt/Clang runtime libraries and the OS, without Python or training directories.
 env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','COMSPEC','TEMP','TMP')}
 env['PATH']=os.pathsep.join([str(SDK/'qt/bin'),str(SDK/'compiler/bin'),str(Path(os.environ['SystemRoot'])/'System32')])
 raw=dict(version='1.0.0',cases=cases,tiles=tiles)
 r=subprocess.run([str(p)],cwd=H,input=json.dumps(raw).encode()+b'\n',stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=150,creationflags=0x08000000)
 if r.returncode:raise RuntimeError(r.returncode,r.stderr[:250])
 doc=json.loads(r.stdout)
 assert doc['weights']==source66()[1] and len(doc['rows'])==len(cases)
 return doc
def alltiles():
 a=load(H/'工程样本63.json')
 def info(v):
  assert v['类别']=='JAXA' and v['无效值'] in (-32768,-9999) and v['坐标参考']=='EPSG:4326' and v['像元配准']=='PixelIsArea'
  return dict(path=str(lib.lib.locate(v['路径'])),x=v['西南角经度'],y=v['西南角纬度'],nodata=v['无效值'],sha=v['SHA256'])
 return [info(v)for v in a['assets'].values()],a['cases'],a['assets']
def ref66(row,d,m):
 path=Path(row['path']);assert sha(path)==row['sha']
 segments=lib.single.segments(path)
 if row.get('truncate'):
  xy,=segments;t=lib.single.dist(xy)
  segments=[np.vstack((xy[t<100000],np.array([np.interp(100000,t,x) for x in xy.T])))]
 if row.get('reverse'):segments=[t[::-1] for t in segments[::-1]]
 out=[]
 for xy in segments:
  km=lib.single.dist(xy)[-1]/1000;p=lib.single.grid(xy,20)
  h,g=lib.field(p,d);assert not g and not d.gaps
  z,folded=end66(p,h[:9],km,m)
  out.append((z,totals66(z,km*1000),folded))
 return out
def case(r):return dict(key=r['key'],path=str(lib.lib.locate(r['path'])),sha=r['sha'])
def compare(r,v,d,m):
 if 'error' in v:raise RuntimeError(r['key'],v['error'])
 refs=ref66(r,d,m);assert len(refs)==len(v['segments'])
 a=[]
 for (z,g,f),k in zip(refs,v['segments']):
  delta=np.max(abs(z-np.array(k['z'])));diff=abs(g-[k['up'],k['down'],k['m3']]);assert f==k['projection']
  a.append(dict(key=r['key'],rev=int(r.get('reverse',False)),profile=delta,up=diff[0],down=diff[1],dist=diff[2],steps=len(z)-1,upVal=k['up'],downVal=k['down'],distVal=k['m3'],fallback=v['fallback']))
 return a
def fixture(name,points):
 body='<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><trk>'
 for seg in points:
  body+='<trkseg>'+''.join('<trkpt lon="%s" lat="%s"><ele>88888</ele></trkpt>'%(x,y)for x,y in seg)+'</trkseg>'
 body+='</trk></gpx>';f=H/('fixture66'+name+'.gpx')
 if not f.exists():
  with f.open('xb')as w:w.write(body.encode())
 assert f.read_text('utf8')==body
 return dict(key=name,path=str(f),sha=sha(f))
def check():
 t,rows,assets=alltiles();d=lib.Reader(assets,'JAXA')
 m={k:v.astype(float) for k,v in source66()[0].items()}
 first=[(3+i*.001,44.5+i*.0001)for i in range(-9,10)]
 last=[(3.2+v*.0001,44.4+v*.001)for v in range(-8,10)]
 valid=[fixture('seam3',[first]),fixture('multiple3',[first,last]),fixture('duplicate3',[first[:8]+first[7:]]),case(rows[0])]
 bad=[fixture('jump',[[(2.,44.5),(2.1,44.5)]]),fixture('nan',[[(2.,44.5),('NaN',44.5)]]),fixture('zero',[[(2.,44.5),(2.,44.5)]]),dict(valid[0],sha='0'*64)]
 a=native(t,valid+bad)['rows'];print('path statuses',[i.get('error')for i in a],flush=True)
 assert [r['error']for r in a[len(valid):]]==['jump','coordinates','empty segment','digest mismatch']
 assert native([],valid[:1])['rows'][0]['error']=='missing center'
 assert native([r for r in t if (r['x'],r['y'])!=(2,44)],valid[:1])['rows'][0]['error']=='missing center'
 result=[]
 for p,v in zip(valid,a):result.extend(compare(p,v,d,m))
 assert len(result)==5
 np.testing.assert_allclose(a[0]['segments'][0]['z'],a[2]['segments'][0]['z'],rtol=0,atol=1.e-5)
 print('max',max(max(r[k] for k in ['profile','up','down','dist'])for r in result),flush=True)
 save('原生样例66.csv',result)
def bench():
 t,rows,assets=alltiles();d=lib.Reader(assets,'JAXA')
 m={k:v.astype(float)for k,v in source66()[0].items()}
 scores=[];speeds=[]
 for r in [v for v in rows if v['km']>100]:
  p=dict(case(r),repeat=10,truncate=True);a=native(t,[p])
  v=a['rows'][0];rec=compare(p,v,d,m)[0];assert rec['steps']==5000
  scores.append(dict(rec,truncate=1))
  for j,(s,n) in enumerate(zip(v['seconds'],v['network'],strict=True)):
   speeds.append(dict(key=p['key'],rep=j,systemSec=s,netSec=n,xmlSec=v['xml'],addedMiB=a['peakMiB']-a['startMiB'],peakMiB=a['peakMiB']))
  print(p['key'],np.median(v['seconds'][1:]),np.median(v['network'][1:]),speeds[-1]['addedMiB'],flush=True)
 save('原生热缓存66.csv',speeds)
 for i in range(0,len(rows),8):
  jobs=[dict(case(q),reverse=v)for q in rows[i:i+8]for v in (False,True)]
  a=native(t,jobs)
  for row,c in zip(jobs,a['rows']):scores.append(dict(compare(row,c,d,m)[0],truncate=0))
  print('count',len(scores),flush=True)
 assert len(scores)==161
 save('原生数值66.csv',scores)
 err={k:float(max(r[k]for r in scores))for k in ['profile','up','down','dist']}
 print('maximum',err,flush=True)
 write('原生验证66.json',dict(errors=err,weights=source66()[1],files={f:sha(H/f)for f in ['native66.cpp','native66.hpp','native66.exe','weights66.hpp','testnative66.py','工程样本63.json','原生样例66.csv','原生热缓存66.csv','原生数值66.csv']}))
 assert max(err.values())<1.e-5
if __name__=='__main__':
 check()
 if '--bench' in sys.argv:bench()
~~~~~

## 早期/1.5.0离线验证-01/testnative67.py

同文位置 后期/testnative67.py

原文 SHA-256 6cad141f0e28a41d2d850e4d6db01753d94ff559d607a1220830aa45d9ad2c13

~~~~~python
from export67 import source67
from profile67 import *
from tiles67 import direct67
from base40 import *
import subprocess
SDK=Path('<local-path>')
def native(tiles,cases):
 p=H/'native67.exe';assert p.resolve()==p
 # Provide only native Qt/Clang runtime libraries and the OS, without Python or training directories.
 env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','COMSPEC','TEMP','TMP')}
 env['PATH']=os.pathsep.join([str(SDK/'qt/bin'),str(SDK/'compiler/bin'),str(Path(os.environ['SystemRoot'])/'System32')])
 raw=dict(version='1.0.0',cases=cases,tiles=tiles)
 r=subprocess.run([str(p)],cwd=H,input=json.dumps(raw).encode()+b'\n',stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=150,creationflags=0x08000000)
 if r.returncode:raise RuntimeError(r.returncode,r.stderr[:250])
 doc=json.loads(r.stdout)
 assert doc['weights']==source67()[1] and len(doc['rows'])==len(cases)
 return doc
def alltiles():
 a=load(H/'工程样本63.json')
 def info(v):
  assert v['类别']=='JAXA' and v['无效值'] in (-32768,-9999) and v['坐标参考']=='EPSG:4326' and v['像元配准']=='PixelIsArea'
  return dict(path=str(lib.lib.locate(v['路径'])),x=v['西南角经度'],y=v['西南角纬度'],nodata=v['无效值'],sha=v['SHA256'])
 return [info(v)for v in a['assets'].values()],a['cases'],a['assets']
def ref67(row,d,m):
 path=Path(row['path']);assert sha(path)==row['sha']
 segments=lib.single.segments(path)
 if row.get('truncate'):
  xy,=segments;t=lib.single.dist(xy)
  segments=[np.vstack((xy[t<100000],np.array([np.interp(100000,t,x) for x in xy.T])))]
 if row.get('reverse'):segments=[t[::-1] for t in segments[::-1]]
 out=[]
 for xy in segments:
  km=lib.single.dist(xy)[-1]/1000;p=lib.single.grid(xy,20)
  h,g=lib.field(p,d);assert not g and not d.gaps
  z,folded=end67(p,h[:9],km,direct67(p,d,h[0]),m)
  out.append((z,totals66(z,km*1000),folded))
 return out
def case(r):return dict(key=r['key'],path=str(lib.lib.locate(r['path'])),sha=r['sha'])
def compare(r,v,d,m):
 if 'error' in v:raise RuntimeError(r['key'],v['error'])
 refs=ref67(r,d,m);assert len(refs)==len(v['segments'])
 a=[]
 for (z,g,f),k in zip(refs,v['segments']):
  delta=np.max(abs(z-np.array(k['z'])));diff=abs(g-[k['up'],k['down'],k['m3']]);assert f==k['projection']
  a.append(dict(key=r['key'],rev=int(r.get('reverse',False)),profile=delta,up=diff[0],down=diff[1],dist=diff[2],steps=len(z)-1,upVal=k['up'],downVal=k['down'],distVal=k['m3'],fallback=v['fallback']))
 return a
def fixture(name,points):
 body='<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><trk>'
 for seg in points:
  body+='<trkseg>'+''.join('<trkpt lon="%s" lat="%s"><ele>88888</ele></trkpt>'%(x,y)for x,y in seg)+'</trkseg>'
 body+='</trk></gpx>';f=H/('fixture67'+name+'.gpx')
 if not f.exists():
  with f.open('xb')as w:w.write(body.encode())
 assert f.read_text('utf8')==body
 return dict(key=name,path=str(f),sha=sha(f))
def check():
 t,rows,assets=alltiles();d=lib.Reader(assets,'JAXA')
 m={k:v.astype(float) for k,v in source67()[0].items()}
 first=[(3+i*.001,44.5+i*.0001)for i in range(-9,10)]
 last=[(3.2+v*.0001,44.4+v*.001)for v in range(-8,10)]
 valid=[fixture('seam3',[first]),fixture('multiple3',[first,last]),fixture('duplicate3',[first[:8]+first[7:]]),case(rows[0])]
 bad=[fixture('jump',[[(2.,44.5),(2.1,44.5)]]),fixture('nan',[[(2.,44.5),('NaN',44.5)]]),fixture('zero',[[(2.,44.5),(2.,44.5)]]),dict(valid[0],sha='0'*64)]
 a=native(t,valid+bad)['rows'];print('path statuses',[i.get('error')for i in a],flush=True)
 assert [r['error']for r in a[len(valid):]]==['jump','coordinates','empty segment','digest mismatch']
 assert native([],valid[:1])['rows'][0]['error']=='missing center'
 assert native([r for r in t if (r['x'],r['y'])!=(2,44)],valid[:1])['rows'][0]['error']=='missing center'
 result=[]
 for p,v in zip(valid,a):result.extend(compare(p,v,d,m))
 assert len(result)==5
 np.testing.assert_allclose(a[0]['segments'][0]['z'],a[2]['segments'][0]['z'],rtol=0,atol=1.e-5)
 print('max',max(max(r[k] for k in ['profile','up','down','dist'])for r in result),flush=True)
 save('原生样例67.csv',result)
def bench():
 t,rows,assets=alltiles();d=lib.Reader(assets,'JAXA')
 m={k:v.astype(float)for k,v in source67()[0].items()}
 scores=[];speeds=[]
 for r in [v for v in rows if v['km']>100]:
  p=dict(case(r),repeat=10,truncate=True);a=native(t,[p])
  v=a['rows'][0];rec=compare(p,v,d,m)[0];assert rec['steps']==5000
  scores.append(dict(rec,truncate=1))
  for j,(s,n) in enumerate(zip(v['seconds'],v['network'],strict=True)):
   speeds.append(dict(key=p['key'],rep=j,systemSec=s,netSec=n,xmlSec=v['xml'],addedMiB=a['peakMiB']-a['startMiB'],peakMiB=a['peakMiB']))
  print(p['key'],np.median(v['seconds'][1:]),np.median(v['network'][1:]),speeds[-1]['addedMiB'],flush=True)
 save('原生热缓存67.csv',speeds)
 for i in range(0,len(rows),8):
  jobs=[dict(case(q),reverse=v)for q in rows[i:i+8]for v in (False,True)]
  a=native(t,jobs)
  for row,c in zip(jobs,a['rows']):scores.append(dict(compare(row,c,d,m)[0],truncate=0))
  print('count',len(scores),flush=True)
 assert len(scores)==161
 save('原生数值67.csv',scores)
 err={k:float(max(r[k]for r in scores))for k in ['profile','up','down','dist']}
 print('maximum',err,flush=True)
 write('原生验证67.json',dict(errors=err,weights=source67()[1],files={f:sha(H/f)for f in ['native67.cpp','native67.hpp','native67.exe','weights67.hpp','testnative67.py','工程样本63.json','原生样例67.csv','原生热缓存67.csv','原生数值67.csv']}))
 assert max(err.values())<1.e-5
if __name__=='__main__':
 check()
 if '--bench' in sys.argv:bench()
~~~~~

## 早期/1.5.0离线验证-02/audit78.py

同文位置 后期/audit78.py

原文 SHA-256 af4eb779791c7c9dd1ad8ab10a6a72266d10647c2c265ae99f566b8617817ab8

~~~~~python
"""Offline replay tool for the research archive. Only the verifier requires NumPy and Python."""
from pathlib import Path
import sys,json,hashlib,subprocess,csv,os
import numpy as np
H=Path(__file__).resolve().parent
R=Path('<local-path>')if '--local'in sys.argv else H.parent
W=H if '--local'in sys.argv else R/'1.5.0研究-18'
U=R/'1.5.0研究-15'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(k,p=H):return json.loads((p/(k+'.json')).read_bytes())
def matches(k):
 for name,h in load(k)['files'].items():assert sha(H/name)==h,name
def read(k):
 with (H/(k+'.csv')).open(encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
def resources():
 data=load('离线样本78')
 assert sha(H/'离线样本78.json')=='73c12bb818fc1e5d8b261d6277e8050f09696cb87cca4c72466400b492ffb92b'
 assert data['data']==sha(H/'工程期望78.npz')and data['source']==sha(U/'工程样本63.json')
 root=R.parent/'路线原料库'
 staging=root/'待导入/暂存/e343b2365139d78429cae40db416e28824d5dcd017a8bcdb94776054d53052f1'
 roots=sorted(staging.glob('[0-9]*/变更'),reverse=True)+[root/'数据']
 paths={}
 for row in data['tiles']+data['cases']:
  rel=row['path']
  if rel not in paths:
   assert not Path(rel).is_absolute()and '..'not in Path(rel).parts
   for d in roots:
    f=d/rel
    if f.is_file():
     assert f.resolve()==f and f.is_relative_to(d)and sha(f)==row['sha'],rel
     paths[rel]=(str(f),row['sha']);break
  assert paths[rel][1]==row['sha']
  row['path']=paths[rel][0]
 assert len(paths)==269 and len(data['tiles'])==190 and len(data['cases'])==164
 print('offline',len(paths),len(data['cases']),flush=True)
 return data
def integrity():
 meta=load('嵌入全链78')
 assert meta['header']==sha(H/'weights78.hpp')and meta['freeze']==sha(W/'卷积权重冻结76.json')and meta['count']==39892
 assert load('嵌入历史78')['count']==33518 and load('嵌入历史78')['header']==sha(H/'legacy78.hpp')
 assert meta['inputs']['L']==sha(U/'工程权重63.json')
 for k in 'CS':assert meta['inputs'][k]==sha(W/f'工程卷积76{k}s4231_17.npz')
 for k in ('核对结果78','全程验收78','JAXA移植复核78','NASA移植复核78'):matches(k)
 proof=load('核对结果78');b=load('全程验收78');x=load('边界结果78')
 assert b['native']==proof['binary']==x['sha'] and b['summary']==x['source']==meta['summary']==proof['source']
 assert proof['count']==164 and proof['stations']==273850 and not proof['errors']
 assert max(proof['peak'].values())<1.e-5 and max(k for r in proof['rev'].values()for k in r.values())<1.e-5
 assert x['successCases']==16 and len(x['expectReject'])==16 and x['script']==sha(H/'smoke78.py')
 for col in ['实现逐条78','反向逐条78']:
  a=read(col);assert len(a)==(164 if col=='实现逐条78'else 328)
  assert all(float(v)<1.e-5 for r in a for k,v in r.items()if k not in ['method','key','index','km'])
 for dem in ['JAXA','NASA']:
  k=dem+'移植复核78';a=read(k);s=load(k)
  assert len(a)==102 and sum(int(v['n'])for v in a)==s['profiles']==11652
  assert s['lock']==sha(W/'两源总冻结76.json')and sum(int(v['stations'])for v in a)==s['stations']
  for col,peak in s['peaks'].items():assert max(float(v[col])for v in a)==peak<1.e-5
 a=read('全程计时78');q=read('全程基准78')
 assert len(a)==33 and len(q)==3
 for v in q:
  rows=[r for r in a if r['key']==v['key']and int(r['trial'])>0]
  assert len(rows)==10 and all(r['method']=='S'and not float(r['C'])for r in rows)
  for k in ['xml','dem','prior','L','S','compute','total']:
   val=np.median([float(r[k])*1000 for r in rows])
   assert abs(float(v[k+'_ms'])-val)<1.e-7
  ok=max(float(v['total_ms']),float(v['compute_ms']))<=2000 and 0<float(v['increase_mib'])<512
  assert str(ok)==v['passed']
 assert b['passed']==all(r['passed']=='True'for r in q)
 print('archive checks',meta['count'],len(q),b['passed'],flush=True)
def network(points,hh,local,km,m,arm):
 # Independent NumPy calculation. Reference slope basis and parameter order are recorded in design 76.
 x=hh[0].astype(float);side=hh[5:9].astype(float);idx=np.arange(len(x));features=[];basis=[]
 dist=np.minimum(idx,idx[::-1]);fac=np.minimum(dist/3.,1.)
 if len(x)<52 or np.diff(x).min()>=0 or np.diff(x).max()<=0:return local,False
 for radius in (1,3,8):
  d=np.minimum(dist,radius);i=idx-d;j=idx+d
  def second(v):return (v-v[...,i])+(v-v[...,j])
  a=second(x);b=second(local);s=second(side);sign=a/np.hypot(1.,a)
  avg=s.mean(0);e=np.mean(s*s,axis=0)
  width=np.hypot((points[i,0]-points[j,0])*np.cos((points[i,1]+points[j,1])*np.pi/360.),points[i,1]-points[j,1])
  features.extend(np.arcsinh(v/4)for v in (abs(a),abs(b),b*sign,abs(x[i]-x[j]),abs(local[i]-local[j]),sign*(x-local)))
  features.append(np.minimum(1.,111195.*width/np.maximum(1.e-8,2*d*(km*1000./(len(x)-1)))))
  features.extend((2*a*avg/(1+a*a+e),np.arcsinh(sign*avg/4.),np.arcsinh(np.sqrt(e)/4.))if arm=='S'else (0.*x,)*3)
  basis.append(np.tanh(a*.25))
 def fc(z,key):return z@m[key+'.weight'].T+m[key+'.bias']
 def act(z):return z/(1.+np.exp(-z))
 z=act(fc(np.stack(features,axis=1).astype('f4').astype(float),'stem'))
 for k in range(5):
  r=2**k;q=.5*(z[np.where(idx<r,idx,idx-r)]+z[np.where(idx+r>=len(x),idx,idx+r)])
  z+=.7*act(fc(np.concatenate((z,q),axis=1),'convs.'+str(k)))
 delta=8.*fac*np.tanh((np.tanh(fc(z,'out'))*np.stack(basis,axis=1).astype('f4')).sum(1)*.0875)
 # Use edge repetition.
 nb=np.stack([x[np.clip(idx+k,0,len(x)-1)]for k in range(-3,4)])
 y=np.clip(local+delta,np.minimum(nb.min(0),local),np.maximum(nb.max(0),local))
 slope=abs(x[-1]-x[0]);a,b=[abs(np.diff(v)).sum()for v in [x,y]];project=b>a+2.e-8
 if project:
  line=np.linspace(x[0],x[-1],len(x));y=line+(y-line)*max(0.,(a-slope)/(b-slope))
 y[[0,-1]]=x[[0,-1]]
 return y,project
def verify(exe,data):
 assert exe.is_file()
 out=subprocess.run([str(exe)],input=(json.dumps(dict(version=data['version'],cases=data['cases'],tiles=data['tiles']),ensure_ascii=False)+'\n').encode(),stdout=subprocess.PIPE,check=True,timeout=360)
 answer=json.loads(out.stdout);assert answer['weights']==load('嵌入全链78')['summary']
 frozen={}
 for arm in 'CS':
  with np.load(W/('工程卷积76'+arm+'s4231_17.npz'),allow_pickle=False)as f:frozen[arm]={k:f[k].astype(float)for k in f}
 with np.load(H/'工程期望78.npz',allow_pickle=False)as obs:
  peak=reverse=n=0
  for j,(r,b)in enumerate(zip(data['cases'],answer['rows'],strict=True)):
   rec,=b['segments'];idx=r['index'];length=r['meters'];x=obs['h'+idx];y=obs['L'+idx];p=obs['p'+idx]
   assert len(y)==r['n']==rec['n']and abs(length-rec['meters'])<1.e-5
   peak=max(peak,max(abs(x[0]-rec['x'])));n+=len(y)
   for mode in ['base','L','C','S']:
    if mode in frozen:truth,fold=network(p,x,y,length/1000.,frozen[mode],mode)
    else:truth,fold=obs[mode+idx],False
    real=rec[mode];prof=np.asarray(real['z']);assert real['projection']==bool(fold)and np.isfinite(prof).all()
    def totals(z):
     d=np.diff(z);return np.array([d[d>0].sum(),-d[d<0].sum(),np.sqrt((length/len(d))**2+d*d).sum()])
    actual=np.array([real[k]for k in ['up','down','m3']])
    peak=max(peak,np.max(abs(prof-truth)),np.max(abs(actual-totals(prof))),np.max(abs(actual-totals(truth))))
    if j%2:reverse=max(reverse,np.max(abs(prof[::-1]-previous[mode]['z'])))
   if not j%2:previous=rec
   assert max(peak,reverse)<1.e-5,(j,peak,reverse)
 assert n==273850
 print('native vs numerical audit',n,peak,reverse,flush=True)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 if '--local'not in sys.argv:
  assert sha(H/'离线清单78.json')==sys.argv[1]
  for k,h in load('离线清单78').items():assert (H/k).resolve().parent==H and sha(H/k)==h
 if '--raw'not in sys.argv:integrity()
 if '--replay'in sys.argv or '--raw'in sys.argv:
  data=resources()
  if '--replay'in sys.argv:verify(Path(sys.argv[sys.argv.index('--replay')+1]).resolve(),data)
~~~~~

## 早期/1.5.0离线验证-02/bench78.py

同文位置 后期/bench78.py

原文 SHA-256 590278bf559578c8cb1e12f07e4f4b6d013de39c3acbd3fba7716a18b1c333ce

~~~~~python
"""Single-threaded cold process and repeated warm-cache tests. Checks time, peak and result."""
from parity78 import *
import platform,os
def main(full):
 doc=prepare();summary,models=setup78(full);method='S'if full else'L'
 scores=[];timings=[]
 with np.load(H/'工程期望78.npz')as d:
  for r in doc['cases'][158::2]:
   idx=r['index'];meters=r['meters']
   assert r['n']==5001 and abs(meters-100000.)<.01 and r['truncate']and not r['reverse']
   y=d['L'+idx]
   if full:y=adjust76(d['p'+idx],d['h'+idx],y,meters/1000.,models['S'],'S')[0]
   reference=totals66(y,meters)
   for rep in [1,11]:
    job=dict(r,repeat=rep,detail=False)
    answer=run78(doc,[job],summary);record,=answer['rows']
    segment,=record['segments'];assert segment['n']==5001
    assert 'C'not in segment and 'z'not in segment[method]
    err=max(abs(reference-[segment[method][k]for k in ['up','down','m3']]))
    assert err<1.e-5
    raw=record['timings']
    assert len(raw)==rep and not any(s['C']for s in raw)
    if rep==1:
     cold=answer['wall'];first=raw[0]['total'];continue
    mem=answer['peakMiB'];added=mem-answer['startMiB']
    assert (0<added<=mem)if os.name=='nt'else mem<0
    for i,t in enumerate(raw):
     timings.append(dict(key=r['key'],trial=i,method=method,**t))
    no_init=raw[1:]
    q={k+'_ms':float(np.median([v[k]for v in no_init]))*1.e3 for k in no_init[0]}
    stats=dict(key=r['key'],method=method,peak_mib=mem,increase_mib=added,cold_wall_ms=1000*cold,first_ms=1000*first,**q,p95_ms=np.percentile([v['total']for v in no_init],95)*1000,max_err=err)
    stats['passed']=bool(q['compute_ms']<=2000. and q['total_ms']<=2000. and 0<added<512)
    print(r['key'],*[round(stats[k],3)for k in ['cold_wall_ms','total_ms','dem_ms','prior_ms','L_ms','S_ms','increase_mib']],stats['passed'],flush=True)
    scores.append(stats)
 assert len(scores)==3 and len(timings)==33
 if full:
  save('全程计时78.csv',timings);save('全程基准78.csv',scores)
  deps=['bench78.py','全程计时78.csv','全程基准78.csv','parity78.py','嵌入全链78.json','离线样本78.json']
  write('全程验收78.json',dict(summary=summary,native=sha(command()),bytes=command().stat().st_size,os=platform.system(),release=platform.version(),arch=platform.machine(),passed=all(r['passed']for r in scores),files={k:sha(H/k)for k in deps}))
if __name__=='__main__':main('--full'in sys.argv)
~~~~~

## 早期/1.5.0离线验证-02/build78.ps1

同文位置 后期/build78.ps1

原文 SHA-256 c4a5642b73ce51dd051aa16dd8f2bd7b11850dee6f1e45709a0b912463962f7c

~~~~~powershell
param(
    [Parameter(Mandatory)][string]$SdkRoot,
    [Parameter(Mandatory)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
$s = (Resolve-Path -LiteralPath $SdkRoot).Path
$src = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$out = [System.IO.Path]::GetFullPath($OutputDirectory)
if ($out -eq $src -or $out -eq $s -or $out.StartsWith($src + '\', [System.StringComparison]::OrdinalIgnoreCase) -or $out.StartsWith($s + '\', [System.StringComparison]::OrdinalIgnoreCase)) { throw 'Use a separate build directory outside SDK' }
if (!(Test-Path -LiteralPath $out)) { New-Item -ItemType Directory -Path $out | Out-Null }
if ((Get-Item -LiteralPath $out).LinkType) { throw 'Unexpected output link' }
$cmake = "$s/toolchain/cmake/data/bin/cmake.exe"
$env:PATH = "$s/compiler/bin;$s/qt/bin;$s/toolchain/bin;$env:PATH"
$env:TEMP = $env:TMP = $out
$prefix = $s.Replace('\','/')
& $cmake -S $src -B $out -G Ninja "-DCMAKE_MAKE_PROGRAM=$prefix/toolchain/bin/ninja.exe" "-DCMAKE_CXX_COMPILER=$prefix/compiler/bin/clang++.exe" "-DPROFILE_SDK=$prefix" "-DCMAKE_BUILD_TYPE=Release" "-DTERRAIN_FULL=ON"
if ($LASTEXITCODE) { throw 'Configure failed' }
& $cmake --build $out --config Release --parallel 2
if ($LASTEXITCODE) { throw 'Build failed' }
Get-FileHash -Algorithm SHA256 -LiteralPath "$out/native78.exe","$out/verify78.exe"
~~~~~

## 早期/1.5.0离线验证-02/cnn78.hpp

同文位置 后期/cnn78.hpp

原文 SHA-256 1800688fd9ebaa0f1d4eab7f3266ff9e9931cc58a7ad6c1ebcf4ca12cdf3c3f8

~~~~~cpp
#pragma once
#include "local78.hpp"
namespace terrain {
Profile report(V z,const V& x,double meters,bool limited=false){
 const size_t n=x.size();ensure(n==z.size()&&n>1,"profile length");
 ensure(std::abs(x.front()-z.front())<1.e-6&&std::abs(x.back()-z.back())<1.e-6,"endpoints");
 ensure(half(z)<=half(x)+1.e-6,"raw variation exceeded");
 Total t;
 for(size_t i=1;i<n;++i){
  double d=z[i]-z[i-1];t.up+=std::max(0.,d);t.down+=std::max(0.,-d);t.meters+=std::hypot(d,meters/(n-1));
 }
 ensure(std::isfinite(t.meters)&&std::abs(t.up-t.down-z.back()+z.front())<1.e-6,"bad sum");
 return {std::move(z),t,limited};
}
#if WITH_NETWORK78
template<int N> using Row=std::array<double,N>;
template<int Out,size_t In>
Row<Out> linear78(const std::array<double,In>& v,const params78::Net& m,int layer){
 Row<Out> r{};auto* w=m.w[layer];auto* b=m.b[layer];
 for(double t:v)for(int k=0;k<Out;++k)r[k]+=t*(*w++);
 for(int k=0;k<Out;++k)r[k]+=b[k];return r;
}
Profile apply78(const Route& p,const Matrix& h,const V& y,double meters,bool spatial,const params78::Net& net){
 const V& x=h[0];const int n=int(x.size());
 std::vector<Row<16>> v(n),u(n);
 std::vector<Row<3>> basis(n);
 for(int i=0;i<n;++i){
  Row<30> a{};int j=0,k=0;
  for(int lag:{1,3,8}){
   int d=std::min({lag,i,n-1-i});int l=i-d,r=i+d;
   auto bend=[&](const V& b){return (b[i]-b[l])+(b[i]-b[r]);};
   double c=bend(x),t=bend(y),q=c/std::hypot(c,1.),mean=0.,eng=0.;
   for(int s=5;s<9;++s){double w=bend(h[s]);mean+=w;eng+=w*w;}
   mean*=.25;eng*=.25;
   double chord=std::hypot((p[l].lon-p[r].lon)*std::cos(rad*(.5*(p[l].lat+p[r].lat))),p[l].lat-p[r].lat)*111195./std::max(1.e-8,2.*d*(meters/(n-1)));
   for(auto z:{std::abs(c),std::abs(t),q*t,std::abs(x[l]-x[r]),std::abs(y[l]-y[r]),q*(x[i]-y[i])})a[j++]=float(std::asinh(z/4.));
   a[j++]=float(clip(chord));a[j++]=spatial?float(2.*c*mean/(1.+c*c+eng)):0.;
   a[j++]=spatial?float(std::asinh(q*mean/4.)):0.;a[j++]=spatial?float(std::asinh(std::sqrt(eng)/4.)):0.;
   basis[i][k++]=float(std::tanh(c/4.));
  }
  auto v0=linear78<16>(a,net,0);for(int k=0;k<16;++k)v[i][k]=silu(v0[k]);
 }
 for(int j=0;j<5;++j){
  int d=1<<j;
  for(int i=0;i<n;++i){
   Row<32> input{};const auto& left=v[i>=d?i-d:i];const auto& right=v[i+d<n?i+d:i];
   for(int k=0;k<16;++k){input[k]=v[i][k];input[k+16]=(left[k]+right[k])*.5;}
   auto z=linear78<16>(input,net,j+1);for(int k=0;k<16;++k)u[i][k]=v[i][k]+.7*silu(z[k]);
  }
  v.swap(u);
 }
 V out(n);
 bool fixed=n<52||monotone(x);
 for(int i=0;i<n;++i){
  auto scores=linear78<3>(v[i],net,6);
  double sig=0.;for(int k=0;k<3;++k)sig+=std::tanh(scores[k])*basis[i][k];
  sig*=.35;ensure(std::abs(sig)<=1.05+1.e-8,"signal bounds");
  auto m=std::minmax_element(x.begin()+std::max(0,i-3),x.begin()+std::min(n,i+4));
  double w=fixed?0.:clip(std::min(i,n-1-i)/3.);
  out[i]=y[i]+clip(8.*std::tanh(.25*sig)*w,clip(*m.first-y[i],-8.,0.),clip(*m.second-y[i],0.,8.));
 }
 double cap=half(x),val=half(out),minimum=.5*std::abs(x.back()-x.front());
 bool limited=val>cap+1.e-8;
 if(limited){
  double f=std::max(0.,(cap-minimum)/(val-minimum));
  for(int i=0;i<n;++i){double l=x.front()+(x.back()-x.front())*(double(i)/(n-1));out[i]=l+(out[i]-l)*f;}
 }
 out.front()=x.front();out.back()=x.back();
 return report(std::move(out),x,meters,limited);
}
Profile residual78(const Route& p,const Matrix& h,const V& y,double meters,bool spatial){
 return apply78(p,h,y,meters,spatial,spatial?params78::netS:params78::netC);
}
#endif
} // terrain
~~~~~

## 早期/1.5.0离线验证-02/context78.hpp

同文位置 后期/context78.hpp

原文 SHA-256 c56c4d9971e1823c2df166b35a4f57cafee8c0da510607ae4f32e23ca6c5b5ec

~~~~~cpp
#pragma once
#include "math78.hpp"
namespace terrain {
using Patch=std::array<double,81>;
struct Surface {
 Matrix h;
 std::vector<Patch> raster;
 explicit Surface(int n):h(13,V(n)),raster(n){}
};
template<int N> struct Stats{
 double avg=0,sd=0,hi=0,lo=0,m3=0,ma=0;
 explicit Stats(const std::array<double,N>& a){
  hi=lo=a.front();
  for(auto x:a){avg+=x;ma+=std::abs(x);hi=std::max(x,hi);lo=std::min(x,lo);}
  ma/=N;avg/=N;
  for(auto x:a){double d=x-avg;sd+=d*d;m3+=d*d*d;}
  sd=std::sqrt(sd/N);m3/=N*(1.+sd)*(1.+sd)*(1.+sd);
 }
};
V mean4(const Matrix& h,int j){return .25*(h[j]+h[j+1]+h[j+2]+h[j+3]);}
// Retain separate near and far profiles even where the raster windows overlap.
Matrix first42(const Matrix& h){
 const V& y=h[0];V x=(h[1]-h[2])*.5,v=(h[3]-h[4])*.5,r=mean4(h,1)-y;
 V g=hypotV(x,v),s=absV(grad(y));
 Matrix f{x,v,g,r,s,blur(y,2)-y,blur(y,5)-y};
 for(double j:{2.,8.})blurAdd(f,j,{x,v,g,r,s,absV(r),absV(y-blur(y,1.3))});
 blurAdd(f,24,{g,absV(r),s});
 for(int j:{5,9}){
  V a=h[j]-y,b=h[j+1]-y,c=h[j+2]-y,d=h[j+3]-y;
  V z=hypotV(a-b,c-d)*.5,w=(a+b+c+d)*.25,t=absV(a+b-c-d);
  append(f,{a-b,c-d,w,z,t});blurAdd(f,5,{w,z,absV(w),t});
 }
 ensure(f.size()==42,"core input");return f;
}
void geometry78(const Surface& s,Matrix& f){
 const auto& h=s.h;const V& y=h.front();
 V x=h[1]-h[2],v=h[3]-h[4],gradY=grad(y),curv=grad(gradY),r=blur(y,1.05)-y;
 V rough=hypotV(x,v)-1.5*absV(gradY);
 append(f,{curv,r,absV(r),absV(curv),absV(x)+absV(v),rough,on(y,[](double a){return std::min(a,3200.);})});
 int n=int(y.size());
 for(int j:{1,5,9}){
  size_t start=f.size();f.resize(start+5,V(n));
  for(int i=0;i<n;++i){
   std::array<double,4> a{};for(int k=0;k<4;++k)a[k]=h[j+k][i]-y[i];
   Stats<4> t(a);
   f[start][i]=t.lo;f[start+1][i]=t.hi;f[start+2][i]=t.ma;
   f[start+3][i]=.25*(std::min(a[0],0.)+std::min(a[1],0.)+std::min(a[2],0.)+std::min(a[3],0.));f[start+4][i]=t.sd;
  }
 }
 for(double j:{3.,15.})blurAdd(f,j,{absV(curv),absV(r),rough,absV(x-blur(x,2)),absV(v-blur(v,2)),absV(y-blur(y,5)),absV(grad(blur(y,3)))});
 ensure(f.size()==78,"shape channels");
}
// 5 by 5 center, in the same east-major order used by the frozen model.
void patch78(const Surface& s,Matrix& f){
 int n=int(s.raster.size());f.resize(114,V(n));
 for(int i=0;i<n;++i){
  const auto& a=s.raster[i];
  std::array<double,25> v{},u{};double ax=0.,ay=0.;
  for(int j=0;j<25;++j){
   int x=j/5-2,y=j%5-2;v[j]=a[40+9*x+y]-a[40];
   ax+=x*v[j];ay+=y*v[j];
  }
  ax/=50.;ay/=50.;
  std::array<double,20> dx{},dy{};std::array<double,30> r{};
  for(int j=0;j<25;++j)u[j]=v[j]-(j/5-2)*ax-(j%5-2)*ay;
  for(int j=0;j<20;++j){
   int k=j/4*5+j%4;dx[j]=v[j+5]-v[j];dy[j]=v[k+1]-v[k];
  }
  for(int j=0;j<15;++j){
   int k=j/3*4+j%3;r[j]=dx[j+5]-dx[j];r[j+15]=dy[k+1]-dy[k];
  }
  Stats<25> q(u);Stats<30> t(r);
  int row=78;
  for(auto x:{q.lo,q.hi,q.avg,q.sd,q.ma,t.ma,t.sd,std::max(t.hi,-t.lo),std::hypot(ax,ay),Stats<20>(dx).sd,Stats<20>(dy).sd})f[row++][i]=x;
  row+=9;
  for(int k:{1,3,5,6,7,8,9,11,13,15,16,17,18,19,21,23})f[row++][i]=u[k];
 }
 for(int j=0;j<9;++j)f[89+j]=blur(f[78+j],6.);
}
// Quadratic least-squares residual, Laplacian, and shape statistics on
// the full 9 by 9 grid. The fixed pseudoinverse is exported as constants.
void texture78(const Surface& s,Matrix& f){
 int n=int(s.raster.size());f.resize(163,V(n));V signedW(n);
 for(int i=0;i<n;++i){
  const Patch& a=s.raster[i];Patch plane{},res{};
  std::array<double,6> c{};
  for(int k=0;k<6;++k)for(int j=0;j<81;++j)c[k]+=params78::reg[k*81+j]*(a[j]-a[40]);
  double pos=0.,neg=0.;
  for(int j=0;j<81;++j){
   int x=j/9-4,y=j%9-4;
   plane[j]=a[j]-a[40]-(c[1]*x+c[2]*y);
   res[j]=a[j]-a[40]-(c[0]+c[1]*x+c[2]*y+c[3]*x*y+c[4]*x*x+c[5]*y*y);
   pos+=(res[j]>2.);neg+=(res[j]<-2.);
  }
  std::array<double,49> lap{},mag{};double center=0.;
  for(int j=0;j<49;++j){
   int x=j/7+1,y=j%7+1,k=x*9+y;
   lap[j]=(plane[k+9]-plane[k])-(plane[k]-plane[k-9])+((plane[k+1]-plane[k])-(plane[k]-plane[k-1]));
   mag[j]=std::abs(lap[j]);
   if(x>=3&&x<=5&&y>=3&&y<=5)center+=mag[j];
  }
  Stats<81> t(res),p(plane);Stats<49> a1(lap),a2(mag);
  double amp=std::hypot(c[1],c[2]),curv=std::hypot(c[4]-c[5],c[3]),w=c[4]+c[5];
  int row=114;
  for(auto v:{c[0],amp,w,curv,c[1],c[2],std::abs(w),p.avg,p.sd})f[row++][i]=v;
  auto add=[&](const auto& b){for(auto x:{b.sd,b.hi,b.lo,b.m3})f[row++][i]=x;};
  add(t);add(p);add(a1);add(a2);
  for(auto x:{a2.avg,center/9.,a2.avg/(1.+amp),res[40]/(1.+t.sd),pos/81.,neg/81.})f[row++][i]=x;
  ensure(row==145,"texture channels");
 }
 int next=145;
 for(double width:{3.,14.}){
  for(int k:{0,2,1,3,6,9,25,21})f[next++]=blur(f[114+k],width);
  f[next++]=blur(absV(f[114]),width);
 }
 ensure(next==163,"wide channels");
}
template<size_t N> V regression(const Matrix& f,const params78::Tanh (&bundle)[N],double limit=5.){
 int n=int(f.front().size());V total(n),z(n);double v[22];
 for(const auto& net:bundle){
  ensure(net.ni==int(f.size())&&net.no<=22,"network shape");
  for(int i=0;i<n;++i){
   std::fill(v,v+net.no,0.);
   for(int j=0;j<net.ni;++j){
    double x=clip((f[j][i]-net.mu[j])/net.sd[j],-limit,limit);
    const double* row=net.w+j*net.no;
    for(int k=0;k<net.no;++k)v[k]+=x*row[k];
   }
   double b=0.;for(int k=0;k<net.no;++k)b+=std::tanh(v[k]+net.w[net.ni*net.no+k])*net.v[k];
   z[i]=b;
  }
  total=total+(net.blur>0.?blur(z,net.blur):z);
 }
 return total/double(N);
}
} // terrain
~~~~~

## 早期/1.5.0离线验证-02/export78.py

同文位置 后期/export78.py

原文 SHA-256 a4cedc84c292f0ea68ac53621d09ab0144ab2c4622e011b791a3989bf617b856

~~~~~python
"""Emit only frozen parameters. The engine has no file parser for arbitrary weights."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
D=Path(__file__).resolve().parent
R=Path('<local-path>')
src=R/'1.5.0研究-01/候选rc1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def record(p):return json.loads(p.read_bytes())
def metadata():
 lock=record(src/'lock.json')
 assert all(sha(src/f)==h for f,h in lock['hashes'].items())
 assert record(src/'config.json')['params']==[1.,.7,1.]and record(src/'cfg.json')['params']==[.25,.2,-.1]and record(src/'choice.json')['params']==[.5,.15,-.2]
 assert sha(D/'工程权重63.json')==record(D/'工程样本63.json')['model']=='edc9d53d750ac49ee2faec5abd7e8f9d98fd61556d7e321823ff8ef1fda9eed3'
 return lock
def export(lock76=None):
 lock=metadata()
 params={};items={};sources={}
 def register(k,a):
  x=np.asarray(a,np.float64)
  assert np.isfinite(x).all()and k not in params
  params[k]=x.ravel();return k
 def layer(name,node):
  mu=np.array(node['mu']);sd=np.array(node.get('sd',node.get('std')))
  w=np.array(node['w']);v=np.array(node['v'])
  if 'b'in node:w=np.vstack([w,node['b']])
  assert w.shape==(len(mu)+1,len(v))and sd.shape==mu.shape and (sd>0).all()
  fields=[register(name+key,m)for key,m in zip(['mu','sd','w','v'],[mu,sd,w,v])]
  return '{'+','.join(map(str,[len(mu),len(v),*fields,float(node.get('smooth',0))]))+'}'
 for tag,files,n in [('core',['models.json'],42),('patch',['patch_models.json'],114),('wide',['nets.json'],163),('shape',['shape_4.json','shape_5.json'],68)]:
  nets=[]
  for f in files:
   value=record(src/f);sources[f]=sha(src/f)
   nets+=value if isinstance(value,list)else[value]
  assert all(len(m['mu'])==n for m in nets)
  items[tag]=[layer(tag+str(i),node)for i,node in enumerate(nets)]
 x,y=np.mgrid[-4:5,-4:5].reshape(2,-1)
 register('reg',np.linalg.pinv(np.stack([np.ones_like(x),x,y,x*y,x*x,y*y],axis=1)))
 register('weight',lock['weights']);sources['lock.json']=sha(src/'lock.json')
 model=record(D/'工程权重63.json');sources['L']=sha(D/'工程权重63.json')
 register('meanL',model['mu']);register('sdL',model['scale'])
 assert len(model['mu'])==len(model['scale'])==200
 for k,((w,b),shape)in enumerate(zip(model['model'],[(200,32),(96,24),(24,2)],strict=True)):
  assert np.shape(w)==shape and np.shape(b)==(shape[1],)
  register('weightL'+str(k),w);register('biasL'+str(k),b)
 if lock76:
  frozen=record(D/'卷积权重冻结76.json')
  assert sha(D/'卷积权重冻结76.json')==lock76
  for mode in 'CS':
   stem='工程卷积76'+mode+'s4231_17'
   m=D/(stem+'.json');f=D/(stem+'.npz');meta=record(m)
   assert sha(m)==frozen['engineering'][m.name]and meta['plan']==frozen['plan']and meta['purpose']=='stress-only'and meta['case']==[mode,17,4231]and meta['hash']==sha(f)
   sources[mode]=sha(f)
   with np.load(f,allow_pickle=False)as w:
    for j,(key,ni,no)in enumerate([('stem',30,16)]+[('convs.'+str(i),32,16)for i in range(5)]+[('out',16,3)]):
     a,b=w[key+'.weight'].T,w[key+'.bias'];assert a.shape==(ni,no)and b.shape==(no,)
     register('weight'+mode+str(j),a);register('bias'+mode+str(j),b)
   assert sum(a.size for k,a in params.items()if k.startswith(('weight'+mode,'bias'+mode)))==3187
 def fmt(v):return repr(float(v))
 target=D/('weights78.hpp'if lock76 else'legacy78.hpp')
 title=hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest()
 lines=['// Generated from frozen research weights.',' #pragma once','#define WITH_NETWORK78 '+str(int(bool(lock76))),'namespace params78 {',f'inline constexpr char source[]="{title}";','struct Tanh {int ni,no; const double *mu,*sd,*w,*v; double blur;};']
 for k,v in params.items():
  lines.append('inline constexpr double '+k+'[]={')
  for j in range(0,len(v),8):lines.append(','.join(map(fmt,v[j:j+8]))+',')
  lines.append('};')
 for k,v in items.items():lines.append('inline constexpr Tanh '+k+'[]={'+','.join(v)+'};')
 lines.append('}')
 if lock76:
  lines+=['namespace params78 {','struct Net {const double* w[7];const double* b[7];};']
  for mode in 'CS':lines.append('inline constexpr Net net'+mode+'={{'+','.join('weight'+mode+str(j)for j in range(7))+'},{'+','.join('bias'+mode+str(j)for j in range(7))+'}};')
  lines+=['}']
 value=('\n'.join(lines)+'\n').encode('ascii')
 if target.is_file():assert value==target.read_bytes()
 else:
  with target.open('xb')as g:g.write(value)
 note=dict(summary=title,inputs=sources,count=sum(v.size for v in params.values()),header=sha(target),freeze=lock76)
 out=D/('嵌入全链78.json'if lock76 else'嵌入历史78.json')
 if out.is_file():assert record(out)==note
 else:
  with out.open('x',encoding='utf8')as g:json.dump(note,g,indent=1)
 print(target.name,note['summary'],note['count'],len(value))
if __name__=='__main__':export(*sys.argv[1:])
~~~~~

## 早期/1.5.0离线验证-02/local78.hpp

同文位置 后期/local78.hpp

原文 SHA-256 879f36a3e902256a95e15ad125dfc065c0fc993d135c36aed604f443adaf01c0

~~~~~cpp
#pragma once
#include "prior78.hpp"
namespace terrain {
// Local correction from engine63. Columns remain in the frozen 200-feature order.
Matrix pointFeatures(const Matrix& h,const V& y){
 const V& a=h[0];int n=int(y.size());
 Matrix r,spread;
 for(int j:{1,5}){
  V x=h[j]-a,w=h[j+1]-a,b=h[j+2]-a,s=h[j+3]-a;
  V e=hypotV(h[j]-h[j+1],h[j+2]-h[j+3]),skew=hypotV(x+w,b+s);
  V lo=values(n,[&](int i){return std::min({x[i],w[i],b[i],s[i]});});
  V hi=values(n,[&](int i){return std::max({x[i],w[i],b[i],s[i]});});
  append(spread,{e,skew,skew/(e+2.),hi-lo});
  append(r,{asinhV(.25*(x+w+b+s)),asinhV((lo+3.)/4.),asinhV((hi-3.)/4.),asinhV((skew-3.)/3.),asinhV((e-7.)/8.)});
 }
 for(auto xp:{&a,&y}){
  const V& x=*xp;V d=edges(x);
  append(r,{asinhV((d-2.)/2.),asinhV((x-blur(x,1.))/.75)});
  for(double j:{2.,6.,18.}){
   V m=blur(x,j),high=blur(d,j);
   append(r,{asinhV((x-m)/(j*.85)),asinhV((high-2.)/1.5),asinhV((high-edges(m))/.6)});
  }
 }
 V rough=absV(y-a);
 append(r,{asinhV(a-y),asinhV((edges(a)-edges(y))/.7)});
 append(spread,{absV(mean4(h,1)-a),absV(mean4(h,5)-a),absV(y-blur(y,2))});
 const double scale[]={5,2,.5,6,15,6,.5,16,.8,2,.6};
 for(double j:{2.,10.,30.}){
  append(r,{asinhV((blur(rough,j)-1.)/.8),asinhV(blur(a-y,j))});
  for(int i=0;i<11;++i)r.push_back(asinhV(blur(spread[i],j)/scale[i]-1.));
 }
 V b=grad(blur(a,1.));
 for(int j:{1,5}){
  V prod(n),mag(n),err(n);
  for(int k=0;k<4;++k){
   V g=grad(blur(h[j+k],1.));
   prod=prod+g*b;mag=mag+square(g);err=err+absV(g-b);
  }
  for(double width:{2.,10.}){
   V cross=2.*blur(.25*prod,width),den=blur(.25*mag+square(b),width);
   append(r,{cross/(den+.2),asinhV((blur(.25*err,width)-1.)/1.5)});
  }
 }
 ensure(r.size()==81,"point channels");
 // Python stores exactly these columns as float32 before edge averaging.
 for(auto& col:r)col=single(edgeMean(single(col)));
 return r;
}
struct Directions {V len,x,y;};
Directions directions(const Route& p,double eps){
 int n=int(p.size())-1;Directions dir{V(n),V(n),V(n)};
 for(int i=0;i<n;++i){
  double x=(p[i+1].lon-p[i].lon)*(111195.*std::cos(rad*((p[i+1].lat+p[i].lat)*.5)));
  double y=(p[i+1].lat-p[i].lat)*111195.;
  double d=std::sqrt(x*x+y*y);dir.len[i]=d;
  dir.x[i]=x/std::max(eps,d);dir.y[i]=y/std::max(eps,d);
 }
 return dir;
}
Matrix stack78(const Route& p,const Matrix& h,const V& y,double km){
 const V& a=h[0];Matrix cols=pointFeatures(h,y);
 auto d=directions(p,1.e-8);
 cols.push_back((d.len/(km*1000/(y.size()-1))-1.)*5.);
 for(double w:{1.,3.,9.})cols.push_back((hypotV(blur(d.x,w),blur(d.y,w))-1.)*5.);
 V g=diff(y),r=diff(a);
 for(int j:{1,5}){
  V avg=mean4(h,j);
  for(const V* z:std::array<const V*,5>{&avg,&h[j],&h[j+1],&h[j+2],&h[j+3]}){
   V t=diff(*z);append(cols,{absV(t)*.45,absV(t-r)*.5,absV(t-g)*.5});
  }
  double k=j==1?1.5:4.5;
  V x=edgeMean(h[j]-h[j+1])/k,v=edgeMean(h[j+2]-h[j+3])/k;
  V along=x*d.x+v*d.y,cross=x*d.y-v*d.x;
  append(cols,{absV(along)*.5,absV(cross)*.5,absV(along-g)*.5});
 }
 V m=blur(a,1.5),smoothY=blur(y,4.);
 for(const V* z:std::array<const V*,4>{&y,&a,&m,&smoothY}){
  V t=diff(*z);
  append(cols,{absV(t)*.5,absV(t-r),absV(t-g),absV(t)/(absV(g)+.5),absV(t)/(absV(r)+.5)});
  for(double k:{.9,4.,14.}){
   V high=blur(absV(t),k),low=absV(blur(t,k));
   append(cols,{high*.5,high-low,low/(high+.2)});
  }
 }
 ensure(cols.size()==177,"edge channels");
 for(int j=81;j<177;++j)cols[j]=asinhV(cols[j]);
 return cols;
}
Matrix extras78(const Route& p,const V& h,const V& y,double km){
 auto d=directions(p,1.e-5);
 double step=km*1000./(y.size()-1);
 V alt=edgeMean(h),dy=diff(y),da=diff(h);
 Matrix a{asinhV(alt/500.),on(alt,[](double v){return std::tanh((v-1500.)/450.);}),on(d.len,[&](double t){return clip(t/step);})};
 V high=absV(dy-blur(dy,2.));
 for(double k:{1.,4.,12.,40.}){
  append(a,{hypotV(blur(d.x,k),blur(d.y,k)),asinhV(absV(blur(da,k))),asinhV(blur(absV(da),k)-blur(absV(dy),k)),asinhV(blur(high,k)),asinhV((alt-blur(alt,k))/(k+.5))});
 }
 return a;
}
Matrix compressed78(const Matrix& cols,const Matrix& extra,bool rev){
 int n=int(cols.front().size()),m=(n+4)/5;
 Matrix rows(m,V(200));
 for(int j=0;j<200;++j){
  const auto& x=j<177?cols[j]:extra[j-177];
  ensure(int(x.size())==n,"compression length");
  for(int i=0;i<m;++i){
   int end=std::min(n,5*i+5);double sum=0.;
   for(int k=5*i;k<end;++k)sum+=x[rev&&j<177?n-1-k:k];
   rows[i][j]=double(float(sum/(end-5*i)));
  }
 }
 return rows;
}
V hidden(const V& a,const double* w,const double* b,int size){
 V layer(size);
 for(double x:a)for(int j=0;j<size;++j)layer[j]+=x*(*w++);
 for(int k=0;k<size;++k){double t=layer[k]+b[k];layer[k]=t/(1.+std::exp(-t));}
 return layer;
}
V forwardL(Matrix rows){
 using namespace params78;
 int n=int(rows.size());Matrix sum(n+1,V(32));
 for(int i=0;i<n;++i){
  auto& x=rows[i];
  for(int j=0;j<200;++j)x[j]=clip((x[j]-meanL[j])/sdL[j],-5.,5.);
  x=hidden(x,weightL0,biasL0,32);sum[i+1]=sum[i]+x;
 }
 V out(n);
 for(int i=0;i<n;++i){
  auto& x=rows[i];
  for(int r:{4,16}){
   int a=std::max(0,i-r),b=std::min(n,i+r+1);
   for(int k=0;k<32;++k)x.push_back((sum[b][k]-sum[a][k])/(b-a));
  }
  V z=hidden(x,weightL1,biasL1,24);double y=0.;
  for(int k=0;k<24;++k)y+=z[k]*weightL2[k*2];out[i]=10.*(y+biasL2[0]);
 }
 return out;
}
// The remaining descriptors in describe() are diagnostics. Only slope,
// global variation and the smoothed lower bound enter the inference path.
V lowerL(const V& y){
 V slope=blur(absV(grad(blur(y,10.))),10.)*50.;
 V v=y+fade(int(y.size()),10.)*(blur(y,5.)-y)/(1.+power4(slope/45.));
 return tv(v)<tv(y)?v:y;
}
V modifyL(const V& y,const V& x,const V& low,const V& high,const V& rate,double km,double factor){
 int n=int(y.size())-1,k=std::max(1,int(std::nearbyint(km)));
 double width=double(n)/k;V z=y;
 for(int i=0;i<k;++i){
  int a=int(std::nearbyint(i*width)),b=i+1==k?n:int(std::nearbyint((i+1)*width));
  if(b-a<4)continue;
  double sum=0.;for(int t=a;t<b;++t)sum+=rate[t/5];
  double amount=((b-a)*km/n*factor)*(sum/(b-a));if(std::abs(amount)<1.e-9)continue;
  V xx=sliceV(x,a,b+1);if(monotone(xx))continue;
  V yy=sliceV(y,a,b+1);
  V target=yy+fade(b-a+1,3.)*(sliceV(amount>0?low:high,a,b+1)-yy);
  double bound=half(target),old=half(yy);
  double goal=amount>0?std::max(bound,old-amount):std::min({bound,half(xx),old-amount});
  if(std::abs(goal-old)<1.e-8||(old-goal)*amount<0.)continue;
  if(goal!=bound)target=reach(yy,target,2.*goal);
  std::copy(target.begin(),target.end(),z.begin()+a);
 }
 return z;
}
V local78(const Route& p,const Matrix& h,const V& y,double km){
 const V& a=h.front();if(y.size()<52||monotone(a))return y;
 Matrix cols=stack78(p,h,y,km);
 V lower=lowerL(y),upper=2.*y-blur(y,3.);
 double factor=1./(1.+std::pow(half(y)/km/65.,8))/(1.+std::pow(km/80.,8));
 V rate=forwardL(compressed78(cols,extras78(p,a,y,km),false));
 V left=modifyL(y,a,lower,upper,rate,km,factor);
 V ry=reverse(y),ra=reverse(a);
 rate=forwardL(compressed78(cols,extras78(Route(p.rbegin(),p.rend()),ra,ry,km),true));
 V right=modifyL(ry,ra,reverse(lower),reverse(upper),rate,km,factor);
 V z=.5*(left+reverse(right));return half(z)>half(a)+1.e-6?y:z;
}
} // terrain
~~~~~

## 早期/1.5.0离线验证-02/math78.hpp

同文位置 后期/math78.hpp

原文 SHA-256 29b51f6ffb6662c829c75d5bd6b996aae494489c673e6a25b1d75dfc102d199b

~~~~~cpp
// Research-only native CPU geometry, constants and 1-D numerical kernels, v1.0.0.
#pragma once
#ifdef TERRAIN_FULL
#include "weights78.hpp"
#else
#include "legacy78.hpp"
#endif
#include <numeric>
#include <functional>
#include <limits>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <utility>
#include <vector>
namespace terrain {
using std::size_t;
constexpr double rad = 0.017453292519943295769;
struct Point {double lon,lat;};
using Route=std::vector<Point>;
using Heights=std::vector<double>;
using Observations=std::vector<std::array<double,9>>;
struct Total {double up=0,down=0,meters=0;};
struct Profile {Heights z; Total sum; bool limited=false;};
double distance(Point a,Point b) {
 const double dx=std::sin((b.lon*rad-a.lon*rad)*.5),dy=std::sin((b.lat*rad-a.lat*rad)*.5);
 return 12742000.*std::asin(std::sqrt(std::clamp(dy*dy+std::cos(a.lat*rad)*std::cos(b.lat*rad)*dx*dx,0.,1.)));
}
Point between(Point a,Point b,double t){return {a.lon+t*(b.lon-a.lon),a.lat+t*(b.lat-a.lat)};}
std::vector<double> arc(const Route& xy){
 if(xy.size()<2)throw std::runtime_error("short segment");
 std::vector<double>d(xy.size(),0.);
 for(size_t i=1;i<xy.size();++i)d[i]=d[i-1]+distance(xy[i-1],xy[i]);
 if(!std::isfinite(d.back())||d.back()<=0)throw std::runtime_error("empty segment");
 return d;
}
Route densify(const Route& raw) {
 if(raw.size()<2)throw std::runtime_error("short segment");
 for(auto p:raw)if(!std::isfinite(p.lon)||!std::isfinite(p.lat)||std::abs(p.lon)>180.||std::abs(p.lat)>90.)throw std::runtime_error("coordinates");
 Route xy;
 double length=0;
 for(size_t i=1;i<raw.size();++i) {
  auto a=raw[i-1],b=raw[i];
  auto prior=length;length+=distance(a,b);
  double step=length-prior;
  if(std::abs(a.lon-b.lon)>180.||step>500.)throw std::runtime_error("jump");
  auto n=std::max(1,int(std::ceil(step/10.)));
  for(int j=0;j<n;++j)xy.push_back(between(a,b,double(j)/n));
 }
 xy.push_back(raw.back());return xy;
}
Point interpolate(const Route& p,const Heights& d,double at) {
 if(at>=d.back())return p.back();
 if(at<=0.)return p.front();
 auto i=static_cast<size_t>(std::upper_bound(d.begin(),d.end(),at)-d.begin());
 return between(p[i-1],p[i],(at-d[i-1])/(d[i]-d[i-1]));
}
std::pair<Route,double> grid(const Route& p){
 auto d=arc(p);double length=d.back();
 size_t n=std::max<size_t>(1,static_cast<size_t>(std::nearbyint(length/20.)));
 Route q(n+1);double step=length/n;
 for(size_t i=0;i<=n;++i)q[i]=interpolate(p,d,i*step);
 q.back()=p.back();return {q,length};
}
double half(const Heights& y) {
 double sum=0;for(size_t j=1;j<y.size();++j)sum+=std::abs(y[j]-y[j-1]);return .5*sum;
}
double silu(double x){return x/(1+std::exp(std::clamp(-x,-80.,80.)));}

using V=Heights;
using Matrix=std::vector<V>; // series of channels, each with one value per station
constexpr double sq(double x){return x*x;}
double clip(double x,double lo=0.,double hi=1.){return std::min(hi,std::max(lo,x));}
static void ensure(bool x,const char* message){if(!x)throw std::runtime_error(message);}
template<class F> V values(int n,F f){
 V x(n);for(int i=0;i<n;++i)x[i]=f(i);return x;
}
template<class F> V on(const V& x,F f){return values(int(x.size()),[&](int i){return f(x[i]);});}
template<class F> V both(const V& x,const V& y,F f){
 ensure(x.size()==y.size(),"shape mismatch");
 return values(int(x.size()),[&](int i){return f(x[i],y[i]);});
}
inline V operator+(const V& a,const V& b){return both(a,b,[](double x,double y){return x+y;});}
inline V operator+(const V& a,double b){return on(a,[&](double x){return x+b;});}
inline V operator+(double a,const V& b){return on(b,[&](double y){return a+y;});}
inline V operator-(const V& a,const V& b){return both(a,b,[](double x,double y){return x-y;});}
inline V operator-(const V& a,double b){return on(a,[&](double x){return x-b;});}
inline V operator-(double a,const V& b){return on(b,[&](double y){return a-y;});}
inline V operator*(const V& a,const V& b){return both(a,b,[](double x,double y){return x*y;});}
inline V operator*(const V& a,double b){return on(a,[&](double x){return x*b;});}
inline V operator*(double a,const V& b){return on(b,[&](double y){return a*y;});}
inline V operator/(const V& a,const V& b){return both(a,b,[](double x,double y){return x/y;});}
inline V operator/(const V& a,double b){return on(a,[&](double x){return x/b;});}
inline V operator/(double a,const V& b){return on(b,[&](double y){return a/y;});}
V absV(const V& v){return on(v,[](double t){return std::abs(t);});}
V hypotV(const V& v,const V& w){return both(v,w,[](double a,double b){return std::hypot(a,b);});}
V square(const V& v){return on(v,sq);}
V power4(const V& v){return on(v,[](double t){return sq(sq(t));});}
V asinhV(const V& v){return on(v,[](double t){return std::asinh(t);});}
V single(const V& v){return on(v,[](double t){return double(float(t));});}
V reverse(const V& v){return V(v.rbegin(),v.rend());}
V sliceV(const V& v,int a,int b){return V(v.begin()+a,v.begin()+b);}
V edgeMean(const V& v){return values(int(v.size())-1,[&](int i){return (v[i]+v[i+1])*.5;});}
V diff(const V& v){return values(int(v.size())-1,[&](int i){return v[i+1]-v[i];});}
V grad(const V& v){
 int n=int(v.size());ensure(n>=2,"short gradient");
 return values(n,[&](int i){return i==0?v[1]-v[0]:i==n-1?v[n-1]-v[n-2]:.5*(v[i+1]-v[i-1]);});
}
V fade(int n,double width){return values(n,[&](int i){return std::min(1.,std::min(i,n-1-i)/width);});}
V lerp(int n,double a,double b){
 double w=(b-a)/(n-1);
 return values(n,[&](int i){return i==n-1?b:a+i*w;});
}
double mean(const V& v){return std::accumulate(v.begin(),v.end(),0.)/v.size();}
double median(V v){
 std::sort(v.begin(),v.end());return .5*(v[v.size()/2]+v[(v.size()-1)/2]);
}
bool monotone(const V& v){return std::is_sorted(v.begin(),v.end())||std::is_sorted(v.rbegin(),v.rend());}
double tv(const V& y){return 2.*half(y);}
V centerEnds(const V& v,int width){
 int n=int(v.size());
 return v-lerp(n,median(sliceV(v,0,width)),median(sliceV(v,n-width,n)));
}
// SciPy's reflect mode repeats the edge pixel. Triangular smoothing uses
// NumPy's odd reflection about the edge value, which is a different boundary.
V blur(const V& y,double sigma){
 int n=int(y.size()),r=int(4*sigma+.5);
 V w=values(r+1,[&](int i){return std::exp((-.5/(sigma*sigma))*i*i);});
 double sum=w[0];for(int i=1;i<=r;++i)sum+=2.*w[i];
 for(auto& t:w)t/=sum;
 V p(n+2*r);std::copy(y.begin(),y.end(),p.begin()+r);
 for(int i=0;i<r;++i){
  int k=i%(2*n);if(k>=n)k=2*n-1-k;
  p[r-1-i]=y[k];p[r+n+i]=y[n-1-k];
 }
 V out(n);
 for(int i=0;i<n;++i)out[i]=w[0]*p[r+i];
 for(int k=r;k>0;--k)for(int i=0;i<n;++i)out[i]+=w[k]*(p[r+i-k]+p[r+i+k]);
 return out;
}
double odd(const V& y,int i){
 int n=int(y.size());
 return i<0?2*y[0]-y[-i]:i>=n?2*y.back()-y[2*n-2-i]:y[i];
}
V triangle(const V& y,int width){
 int n=int(y.size());if(n<width)return y;int r=width/2;
 V z(n);
 for(int i=1;i<n-1;++i){
  double t=0.;
  for(int k=-r;k<=r;++k)t+=odd(y,i+k)*(r+1-std::abs(k));
  z[i]=t/sq(r+1.);
 }
 z.front()=y.front();z.back()=y.back();return z;
}
V edges(const V& y){
 V a=absV(diff(y));int n=int(y.size());
 return values(n,[&](int i){return .5*(a[std::max(0,i-1)]+a[std::min(n-2,i)]);});
}
V diffuse(V a,V t){
 int n=int(a.size());if(n<3)return a;
 t=t*.5;t.front()=t.back()=0.;
 // Two implicit diffusion passes with Dirichlet ends. The diagonally
 // dominant system needs no pivoting and reuses its triangular factors.
 V pivot(n),lower(n);
 pivot[0]=1.;
 for(int i=1;i<n;++i){
  lower[i]=-t[i]/pivot[i-1];pivot[i]=1+2*t[i]+lower[i]*t[i-1];
 }
 for(int j=0;j<2;++j){
  for(int i=1;i<n;++i)a[i]-=lower[i]*a[i-1];
  for(int i=n-2;i>=0;--i)a[i]=(a[i]+t[i]*a[i+1])/pivot[i];
 }
 return a;
}
// Total variation is convex along a line segment. A sign-changing bracket
// suffices, even when the target lies on an initially descending branch.
V reach(const V& a,const V& b,double target){
 double fa=tv(a)-target,fb=tv(b)-target;
 if(std::abs(fa)<1.e-10)return a;
 if(std::abs(fb)<1.e-10)return b;
 ensure(fa*fb<=0,"unbracketed variation");
 V d=b-a;double lo=0.,hi=1.;
 for(int k=0;k<53;++k){
  double t=.5*(lo+hi);double s=0.,last=a[0]+t*d[0];
  for(size_t i=1;i<a.size();++i){double v=a[i]+t*d[i];s+=std::abs(last-v);last=v;}
  if((s>target)==(fa>0))lo=t;else hi=t;
 }
 V z=a+d*(.5*(lo+hi));
 ensure(std::abs(tv(z)-target)<1.e-6,"unreachable variation");return z;
}
V restore(const V& raw,V z,double target){
 double err=tv(z)-target;if(std::abs(err)<1.e-8)return z;
 int n=int(z.size());V q=blur(z,6.);
 q=q+lerp(n,z[0]-q[0],z.back()-q.back());
 if(err<0)q=2*z-q;
 if(std::abs(tv(q)-target)<1.e-8)return q;
 if((tv(q)-target)*err>0){z=std::move(q);q=err>0?lerp(n,raw[0],raw.back()):raw;}
 if(std::abs(tv(q)-target)<1.e-8)return q;
 return reach(z,q,target);
}
V baseline(const V& raw,double km){
 int n=int(raw.size());
 V t9=triangle(raw,9),t21=triangle(raw,21);
 double d=tv(t9)/(2*km),u=n<21?0.:clip((30.-d)/25.);
 double broad=u*u*(3.-2.*u),fine=n<21?0.:.35*clip((d-30.)/15.);
 double goal=fine*tv(triangle(raw,7))+(1-fine-broad)*tv(t9)+broad*tv(t21);
 goal=std::max(goal,std::abs(raw.back()-raw.front()));
 V s=blur(5*edges(triangle(raw,11)),6.);
 V flat=1./(1.+power4(s/3.)),steep=1./(1.+power4(s/8.));
 V rates=4.*flat+(1.-flat)*(.5*(1.-steep));
 V y=.5*t9+.5*diffuse(triangle(raw,3),rates);
 if(std::abs(tv(y)-goal)<1.e-8)return y;
 V v;
 if(tv(y)>goal)v=tv(t21)>goal?lerp(n,raw[0],raw.back()):t21;
 else{v=triangle(raw,5);if(tv(v)<goal)v=raw;}
 if(std::abs(tv(v)-goal)<1.e-8)return v;
 return reach(y,v,goal);
}
std::pair<V,V> tangent(const Route& p,double eps){
 int n=int(p.size());
 V a=grad(values(n,[&](int i){return p[i].lon;})),b=grad(values(n,[&](int i){return p[i].lat;}));
 for(int i=0;i<n;++i){
  a[i]*=std::cos(rad*p[i].lat);a[i]*=111195.;b[i]*=111195.;
  double w=std::max(eps,std::hypot(a[i],b[i]));a[i]/=w;b[i]/=w;
 }
 return {a,b};
}
void append(Matrix& m,std::initializer_list<V> cols){m.insert(m.end(),cols);}
void blurAdd(Matrix& m,double w,std::initializer_list<V> cols){for(auto& a:cols)m.push_back(blur(a,w));}
} // terrain
~~~~~

## 早期/1.5.0离线验证-02/native78.cpp

同文位置 后期/native78.cpp

原文 SHA-256 b248077807e6c0830bd50f822882d8beb4c20254e6127df1fc5c6ad87de6b723

~~~~~cpp
// Standalone experiment. Not a PCS entry point. Only reads the benchmark and approved local inputs.
#include "cnn78.hpp"
#include <QByteArray>
#include <QCryptographicHash>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QXmlStreamReader>
#include <QString>
#include <tiffio.h>
#include <chrono>
#include <cstdio>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <tuple>
#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
#endif
using namespace terrain;
using Clock=std::chrono::steady_clock;
static void require(bool v,const char *message){if(!v)throw std::runtime_error(message);}
static double mem(bool peak){
#ifdef _WIN32
 PROCESS_MEMORY_COUNTERS a{};
 if(GetProcessMemoryInfo(GetCurrentProcess(),&a,sizeof(a)))return (peak?a.PeakWorkingSetSize:a.WorkingSetSize)/1048576.;
#else
 (void)peak;
#endif
 return -1.;
}
static void digest(QFile& f,QString expected) {
 require(f.open(QIODevice::ReadOnly),"file open");
 QCryptographicHash x(QCryptographicHash::Sha256);
 require(x.addData(&f)&&x.result().toHex()==expected.toLatin1()&&f.seek(0),"digest mismatch");
}
static std::vector<Route> source(const QJsonObject& q) {
 QFile f(q["path"].toString());digest(f,q["sha"].toString());
 QXmlStreamReader xml(&f);std::vector<Route> result;int kind=0,depth=0,segment=0;
 while(!xml.atEnd()){
  xml.readNext();require(xml.tokenType()!=QXmlStreamReader::DTD,"DTD not supported");
  if(xml.isStartElement()){
   ++depth;
   const auto name=xml.name();
   if(name==u"trkseg"||name==u"rte"){
    int type=name==u"rte"?2:1;
    require((kind==0||kind==type)&&!segment,"mixed geometry");
    kind=type;segment=depth;result.emplace_back();
   }else if(segment&&depth==segment+1&&((kind==1&&name==u"trkpt")||(kind==2&&name==u"rtept"))){
    bool x=false,y=false;const auto attr=xml.attributes();
    Point point{attr.value(u"lon").toDouble(&x),attr.value(u"lat").toDouble(&y)};
    require(x&&y,"bad coordinates");result.back().push_back(point);
   }
  }else if(xml.isEndElement()){
   if(segment==depth)segment=0;
   --depth;
  }
 }
 require(!xml.hasError()&&!result.empty(),"GPX parse failed");
 for(auto& r:result)r=densify(r);
 return result;
}
static int floorDiv(int i){return i>=0?i/3600:(i-3599)/3600;}
struct Map {
 struct File {QString path,sha;int nodata;std::shared_ptr<TIFF> image;};
 using Key=std::tuple<int,int,int>;
 struct Block {std::vector<std::int16_t> data;uint64_t stamp;};
 std::map<std::pair<int,int>,File> files;
 std::map<Key,Block> blocks;
 uint64_t clock=0;int faults=0;
 explicit Map(QJsonArray arr) {
  for(auto item:arr){
   auto t=item.toObject();
   auto k=std::make_pair(t["x"].toInt(),t["y"].toInt());
   require(!files.count(k),"duplicate tile");
   const int nodata=t["nodata"].toInt();
   require(nodata==-32768||nodata==-9999,"unsupported no-data label");
   files.emplace(k,File{t["path"].toString(),t["sha"].toString(),nodata,{}});
  }
 }
 double pixel(int i,int j){
  int tx=floorDiv(i),ty=floorDiv(j),x=i-tx*3600,y=3599-(j-ty*3600);
  auto it=files.find({tx,ty});
  if(it==files.end())return NAN;
  auto& tile=it->second;
  if(!tile.image){
   QFile f(tile.path);digest(f,tile.sha);f.close();
#ifdef _WIN32
   auto *handle=TIFFOpenW(tile.path.toStdWString().c_str(),"rm");
#else
   auto *handle=TIFFOpen(tile.path.toUtf8().constData(),"rm");
#endif
   require(handle!=nullptr,"TIFF open failed");
   tile.image.reset(handle,TIFFClose);
   uint32_t w=0,h=0;uint16_t bits=0,channels=0,type=0;
   TIFFGetField(handle,TIFFTAG_IMAGEWIDTH,&w);TIFFGetField(handle,TIFFTAG_IMAGELENGTH,&h);
   TIFFGetFieldDefaulted(handle,TIFFTAG_BITSPERSAMPLE,&bits);TIFFGetFieldDefaulted(handle,TIFFTAG_SAMPLESPERPIXEL,&channels);
   TIFFGetFieldDefaulted(handle,TIFFTAG_SAMPLEFORMAT,&type);
   require(w==3600&&h==3600&&bits==16&&channels==1&&type==SAMPLEFORMAT_INT,"unexpected raster");
  }
  TIFF* t=tile.image.get();bool tiled=TIFFIsTiled(t);
  uint32_t width=3600,height=0;
  if(tiled){TIFFGetField(t,TIFFTAG_TILEWIDTH,&width);TIFFGetField(t,TIFFTAG_TILELENGTH,&height);}
  else TIFFGetField(t,TIFFTAG_ROWSPERSTRIP,&height);
  require(width>0&&height>0&&width<=3600&&height<=3600,"bad TIFF block");
  int index=tiled?TIFFComputeTile(t,x,y,0,0):TIFFComputeStrip(t,y,0);
  const Key key{tx,ty,index};auto entry=blocks.find(key);
  if(entry==blocks.end()){
   if(blocks.size()>=128){
    auto victim=std::min_element(blocks.begin(),blocks.end(),[](const auto& a,const auto& b){return a.second.stamp<b.second.stamp;});
    blocks.erase(victim);
   }
   Block b;b.data.resize(size_t(width)*height);b.stamp=++clock;
   tmsize_t bytes=tiled?TIFFReadEncodedTile(t,index,b.data.data(),b.data.size()*2):TIFFReadEncodedStrip(t,index,b.data.data(),b.data.size()*2);
   require(bytes>0&&bytes%2==0&&static_cast<size_t>(bytes)<=2*b.data.size(),"short TIFF block");
   b.data.resize(bytes/2);entry=blocks.emplace(key,std::move(b)).first;
  }
  entry->second.stamp=++clock;
  auto v=entry->second.data.at((y%height)*width+(x%width));
  return v==tile.nodata?NAN:double(v);
 }
 double sample(Point p){
  const auto u=p.lon*3600.-.5,v=p.lat*3600.-.5;
  int x=static_cast<int>(std::floor(u)),y=static_cast<int>(std::floor(v));
  double a=0.;
  for(int j=0;j<2;++j)for(int i=0;i<2;++i){
   auto w=(1.-std::abs(u-x-i))*(1.-std::abs(v-y-j));
   if(w>1.e-10)a+=w*pixel(x+i,y+j);
  }
  return a;
 }
 static Point shift(Point p,double x,double y){return {p.lon+x/(111195.*std::cos(p.lat*rad)),p.lat+y/111195.};}

 Surface readSurface(const Route& p){
  Surface s(int(p.size()));
  for(size_t i=0;i<p.size();++i){
   require(std::abs(p[i].lat)<89.999,"invalid latitude");
   auto c=shift(p[i],-3.,6.);auto z=sample(c);
   require(std::isfinite(z),"missing center");s.h[0][i]=z;
   for(int j=0;j<3;++j){
    double r=j==0?15.:j==1?45.:90.;int k=1+4*j;
    s.h[k][i]=sample(shift(c,r,0.));s.h[k+1][i]=sample(shift(c,-r,0.));
    s.h[k+2][i]=sample(shift(c,0.,r));s.h[k+3][i]=sample(shift(c,0.,-r));
    for(int b=0;b<4;++b)if(!std::isfinite(s.h[k+b][i]))throw std::runtime_error("missing side");
   }
   for(int x=-4;x<=4;++x)for(int y=-4;y<=4;++y){
    auto& v=s.raster[i][40+x*9+y];
    v=(x==0&&y==0)?z:sample(shift(c,x*30.,y*30.));
    require(std::isfinite(v),"missing context");
   }
  }
  return s;
 }
};
static std::vector<Route> input78(const QJsonObject& item){
 auto data=source(item);

 const bool trunc=item["truncate"].toBool(),rev=item["reverse"].toBool();
 if(trunc){
  require(data.size()==1,"truncation only for a single path");
  auto& r=data[0];auto d=arc(r);require(d.back()>100000.,"under 100 km");
  auto p=interpolate(r,d,100000.);
  r.resize(std::lower_bound(d.begin(),d.end(),100000.)-d.begin());r.push_back(p);
 }
 if(rev){
  std::reverse(data.begin(),data.end());for(auto& route:data)std::reverse(route.begin(),route.end());
 }

 return data;
}
static QJsonArray toJson(const V& v){
 QJsonArray out;for(auto x:v){require(std::isfinite(x),"invalid value");out.append(x);}return out;
}
static QJsonObject profile78(const Profile& r,bool detail){
 QJsonObject q{{"up",r.sum.up},{"down",r.sum.down},{"m3",r.sum.meters},{"projection",r.limited}};
 if(detail)q["z"]=toJson(r.z);
 return q;
}
static double since(Clock::time_point start){return std::chrono::duration<double>(Clock::now()-start).count();}
static QJsonObject runCase(Map& dem,const QJsonObject& item){
 const int rep=item["repeat"].toInt(1);
 require(rep>0&&rep<=30,"repetition count");
 bool detail=item["detail"].toBool(true);
 QJsonArray times,segments;
 for(int j=0;j<rep;++j){
  auto begin=Clock::now();auto routes=input78(item);
  double xml=since(begin),demTime=0.,baseTime=0.,localTime=0.,cTime=0.,sTime=0.;
  for(auto& xy:routes){
   auto t0=Clock::now();auto [p,len]=grid(xy);auto s=dem.readSurface(p);
   demTime+=since(t0);
   const V& x=s.h.front();double km=len/1000.;
   auto t1=Clock::now();V risk;auto base=report(prior78(p,s,km,risk),x,len);baseTime+=since(t1);
   auto t2=Clock::now();auto local=report(local78(p,s.h,base.z,km),x,len);localTime+=since(t2);
#if WITH_NETWORK78
   Profile c;
   if(detail){auto t3=Clock::now();c=residual78(p,s.h,local.z,len,false);cTime+=since(t3);}
   auto t4=Clock::now();auto full=residual78(p,s.h,local.z,len,true);sTime+=since(t4);
#endif
   if(j+1==rep){
    QJsonObject rec{{"meters",len},{"n",int(p.size())},{"base",profile78(base,detail)},{"L",profile78(local,detail)},{"risk",toJson(risk)}};
    if(detail){rec["x"]=toJson(x);if(item["grid"].toBool(false)){QJsonArray ep;
     for(auto point:p)ep.append(QJsonArray{point.lon,point.lat});rec["p"]=ep;}}
#if WITH_NETWORK78
    if(detail)rec["C"]=profile78(c,true);
    rec["S"]=profile78(full,detail);
#endif
    segments.append(rec);
   }
  }
  times.append(QJsonObject{{"xml",xml},{"dem",demTime},{"prior",baseTime},{"L",localTime},{"C",cTime},{"S",sTime},{"compute",demTime+baseTime+localTime+sTime},{"total",since(begin)}});
 }
 return {{"timings",times},{"segments",segments}};
}
int main() {
 try{
  TIFFSetWarningHandler(nullptr);
  std::string input;std::getline(std::cin,input);auto root=QJsonDocument::fromJson(QByteArray::fromStdString(input)).object();
  require(root["version"].toString()==u"1.0.0","manifest version");
  Map dem(root["tiles"].toArray());double memory=mem(false);QJsonArray rows;
  for(const auto& item:root["cases"].toArray()){
   try{rows.append(runCase(dem,item.toObject()));}
   catch(const std::exception& e){rows.append(QJsonObject{{"error",e.what()}});}
  }
  require(!rows.isEmpty(),"no cases");
  QJsonObject result{{"weights",params78::source},{"startMiB",memory},{"peakMiB",mem(true)},{"rows",rows}};
  std::cout<<QJsonDocument(result).toJson(QJsonDocument::Compact).constData()<<'\n';
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
~~~~~

## 早期/1.5.0离线验证-02/nativecheck78.py

同文位置 后期/nativecheck78.py

原文 SHA-256 e43acbb433352d178c3799efe5692d00453402ed863af4db09b424dfd410e5e9

~~~~~python
"""Compare the separate native numerical checker with both locked development replays."""
from forward76 import *
import os,struct,subprocess,sys
def checker78():
 return H/'build78'/('verify78.exe'if os.name=='nt'else'verify78')
def run78(lock,lab):
 assert lab in ('JAXA','NASA')and sha(H/'两源总冻结76.json')==lock
 seal=load(H/'两源总冻结76.json')
 assert seal['plan']==sha(H/'回放方案76.json')and seal['code']==sha(H/'forward76.py')
 plan=load(H/'回放方案76.json');doc=verified76(plan['models']);tags=plan['tags']
 assert tags==tags76() and len(tags)==6
 input_names=load(H/'嵌入全链78.json');assert input_names['freeze']==plan['models']
 for f,h in seal['files'].items():
  assert sha(H/f)==h
  sub=load(H/f)
  if any(k.startswith(lab+'整线76_')for k in sub['files']):links=sub['files']
 assert len(links)==17
 rows,splits,fetch,rdr=input76(lab);summary=[]
 for j,b in enumerate(splits):
  name=lab+'整线76_'+str(j)
  assert links[name+'.json']==sha(H/(name+'.json'))
  sub=load(H/(name+'.json'))
  for fn,h in sub['files'].items():assert sha(H/fn)==h
  obs={(int(r['i']),r['tag']):r for r in read(H/(name+'.csv'))}
  assert len(obs)==len(b['test'])*6
  models={s:load76(doc,j,s)for s in SEEDS}
  assert sys.byteorder=='little'
  # The checker emits only six short numerical lines after it reaches EOF.
  with subprocess.Popen([str(checker78())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=1<<20)as native:
   def send(fmt,*vals):native.stdin.write(struct.pack('<'+fmt,*vals))
   def series(x):
    x=np.asarray(x,dtype='<f8',order='C');assert np.isfinite(x).all()
    native.stdin.write(x.tobytes())
   send('III',780100,j,len(b['test']))
   for tag in tags:
    weights=models[int(tag[-4:])][tag[2]]
    for prefix in ['stem']+['convs.'+str(k)for k in range(5)]+['out']:
     series(weights[prefix+'.weight'].T);series(weights[prefix+'.bias'])
   with np.load(H/(name+'.npz'),allow_pickle=False)as q:
    for i,p,km,h,_,prior in fetch(j,b):
     assert p.shape==(len(p),2)and h.shape==(9,len(p))
     send('IId',i,len(p),1000.*km);series(p);series(h)
     pred=q[str(i)];assert pred.shape==(6,len(p))
     for k,tag in enumerate(tags):
      if k%2==0:series(prior[int(tag[-4:])])
      v=obs[i,tag];assert v['key']==rows[i]['key']and int(v['points'])==len(p)
      series(pred[k]);send('dddI',float(v['up']),float(v['down']),float(v['km3'])*1000.,int(v['projected']))
   native.stdin.close();native.stdin=None
   stdout,stderr=native.communicate(timeout=100)
   assert native.returncode==0,(lab,j,native.returncode,stdout[:580],stderr[:130])
  lines=stdout.decode('ascii').splitlines();assert len(lines)==6
  for k,line in enumerate(lines):
   idx,model,n,stations,projected,profile,up,down,m3,wrong,first,which=line.split()
   assert (int(idx),int(model),int(n),int(wrong),int(first),int(which))==(j,k,len(b['test']),0,-1,-1)
   assert int(stations)==sum(int(obs[i,tags[k]]['points'])for i in b['test'])
   assert int(projected)==sum(int(obs[i,tags[k]]['projected'])for i in b['test'])
   summary.append(dict(source=lab,split=j,tag=tags[k],n=int(n),stations=int(stations),projected=int(projected),profile=float(profile),up=float(up),down=float(down),meters3=float(m3),failures=int(wrong)))
  if j%4==0:print(lab,j,len(b['test']),stations,flush=True)
 assert sum(r['n']for r in summary)==11652 and len(summary)==102
 if rdr is not None:assert not rdr.gaps
 peaks={k:max(r[k]for r in summary)for k in ('profile','up','down','meters3')}
 total=sum(r['stations']for r in summary)
 assert max(peaks.values())<1.e-5
 key=lab+'移植复核78';save(key+'.csv',summary)
 write(key+'.json',dict(lock=lock,source=lab,peaks=peaks,stations=total,profiles=11652,binary=sha(checker78()),files={n:sha(H/n)for n in [key+'.csv','nativecheck78.py','verify78.cpp','cnn78.hpp','math78.hpp','分折移植78.md']}))
 print(lab,len(summary),total,peaks,flush=True)
if __name__=='__main__':run78(*sys.argv[1:])
~~~~~

## 早期/1.5.0离线验证-02/parity78.py

同文位置 后期/parity78.py

原文 SHA-256 4c1858c884d13480c1a1abc788f522444e03370a316d79c9d66e33620920e9ac

~~~~~python
"""Read native outputs including meter totals. Only the Python harness sees test targets."""
from pathlib import Path
from base40 import H,lib,load,sha,save,write
from profile76 import totals66,adjust76
import json,sys,subprocess,time
import numpy as np
def prepare():
 assert sha(H/'离线样本78.json')=='73c12bb818fc1e5d8b261d6277e8050f09696cb87cca4c72466400b492ffb92b'
 doc=load(H/'离线样本78.json')
 for row in doc['cases']+doc['tiles']:
  f=lib.lib.locate(row['path'])
  assert f.resolve()==f
  row['path']=str(f)
 assert doc['data']==sha(H/'工程期望78.npz')
 return doc
def command():
 return H/'build78'/('native78.exe'if sys.platform=='win32'else'native78')
def run78(doc,rows,expected=None):
 payload=dict(version=doc['version'],tiles=doc['tiles'],cases=rows)
 data=(json.dumps(payload,ensure_ascii=False,allow_nan=False)+'\n').encode()
 begin=time.perf_counter()
 cp=subprocess.run([str(command())],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=240)
 wall=time.perf_counter()-begin
 if cp.returncode:raise RuntimeError(cp.returncode,cp.stderr[:500])
 result=json.loads(cp.stdout);result['wall']=wall
 if expected:assert result['weights']==expected
 assert len(result['rows'])==len(rows)
 return result
def setup78(full):
 name='嵌入全链78' if full else '嵌入历史78'
 q=load(H/(name+'.json'))
 assert q['header']==sha(H/('weights78.hpp'if full else'legacy78.hpp'))
 models={}
 if full:
  from model76 import verified76,load76
  models=load76(verified76(q['freeze']),17,4231)
 return q['summary'],models
def one(d,row,result,models):
 if 'error'in result:raise ValueError(row['index'],result['error'])
 rec,=result['segments'];i=row['index'];p=d['p'+i];h=d['h'+i];x=h[0];y=d['L'+i]
 assert rec['n']==len(y)==row['n']
 meters=row['meters']
 err=dict(length=abs(rec['meters']-meters),x=max(abs(x-rec['x'])),risk=max(abs(np.array(row['risk'])-rec['risk'])))
 if 'p'in rec:err['geo']=np.max(abs(p-rec['p']))*111195
 for key in ['base','L',*models]:
  z,flag=(d[key+i],False)if key in ('base','L')else adjust76(p,h,y,meters/1000.,models[key],key)
  u=rec[key];zh=np.array(u['z']);target=totals66(z,meters)
  val=np.array([u[k]for k in ['up','down','m3']])
  assert bool(flag)==u['projection']and abs(zh[-1]-zh[0]-val[0]+val[1])<1.e-6
  err[key+'_profile']=max(abs(z-zh))
  for metric,delta in zip(['up','down','m3'],abs(val-target),strict=True):err[key+'_'+metric]=delta
  err[key+'_same']=max(abs(val-totals66(zh,rec['meters'])))
  err[key+'_edge']=max(abs(zh[[0,-1]]-x[[0,-1]]))
  assert np.isfinite(zh).all()and abs(np.diff(zh)).sum()<=abs(np.diff(x)).sum()+2.e-6
 assert np.isfinite(list(err.values())).all()
 return err
def check(full,test):
 doc=prepare()
 summary,models=setup78(full)
 rows=doc['cases']
 if test:rows=[rows[i]for i in (0,1,85,156,158)]
 result=run78(doc,[dict(row,grid=test)for row in rows],summary)
 values=[];errors=[];peaks={};reverse=[]
 with np.load(H/'工程期望78.npz')as d:
  for j,(row,obs)in enumerate(zip(rows,result['rows'],strict=True)):
   err=one(d,row,obs,models)
   if test:print(row['index'],{k:float(f'{v:.4g}')for k,v in err.items()})
   for k,z in err.items():peaks[k]=max(peaks.get(k,0.),z)
   values.append(dict(index=row['index'],km=row['meters']/1000.,**err))
   if max(err.values())>=1.e-5:errors.append(row['index'])
   if j%2==1 and not test:
    previous=result['rows'][j-1]['segments'][0];cur=obs['segments'][0]
    assert rows[j-1]['key']==row['key']and not rows[j-1]['reverse']and row['reverse']
    for method in ['base','L',*models]:
     a=previous[method];b=cur[method]
     reverse.append(dict(index=j,key=row['key'],method=method,profile=np.max(abs(np.array(a['z'])-b['z'][::-1])),up=abs(a['up']-b['down']),down=abs(a['down']-b['up']),m3=abs(a['m3']-b['m3'])))
 print('peak',len(rows),len(errors),errors[:8],{k:float(f'{v:.3g}')for k,v in peaks.items()},result['wall'],flush=True)
 if test:return
 summary_rev={m:{k:max(row[k]for row in reverse if row['method']==m)for k in ['profile','up','down','m3']}for m in ['base','L',*models]}
 print('reverse',summary_rev)
 if not errors and full:
  save('实现逐条78.csv',values);save('反向逐条78.csv',reverse)
  write('核对结果78.json',dict(binary=sha(command()),source=summary,count=len(rows),stations=sum(r['n']for r in rows),peak=peaks,rev=summary_rev,errors=errors,files={v:sha(H/v)for v in ['实现逐条78.csv','反向逐条78.csv','parity78.py','离线样本78.json','嵌入全链78.json']}))
 if errors:raise AssertionError(errors[:10])
if __name__=='__main__':check('--full'in sys.argv,'--quick'in sys.argv)
~~~~~

## 早期/1.5.0离线验证-02/prior78.hpp

同文位置 后期/prior78.hpp

原文 SHA-256 1072f16289f18ff008281e345ab28750d99e707ef7d4b81cac8a52341f6b93d1

~~~~~cpp
#pragma once
#include "context78.hpp"
namespace terrain {
// The middle scale is identically the candidate in versions 1.1 and 1.2.
// The two nonzero scales matter in 1.3, where the profile risk is applied.
V firstStage(const Matrix& h,const V& d,const V& a,double taper){
 const auto& x=h[0];int n=int(x.size());
 V b=x+d,mask=1./(1.+square(blur(absV(grad(blur(b,2))),5)/.95));
 V z=blur(b,1.)*(1.-mask)+blur(b,2.6)*mask;
 V y=a+.7*fade(n,15)*centerEnds(z-a,12);
 V v=y-blur(y,3.);
 z=y+(v/(1.+square(v/2.5)))*fade(n,6);
 b=a+(z-a)*taper;
 return restore(x,b,std::min(tv(x),tv(b)));
}
V secondStage(const Matrix& h,const V& a,const V& c,const V& v,double taper){
 const V& x=h[0];int n=int(x.size());V y=c+.5*(v-c);
 V slope=blur(absV(grad(blur(y,2.5))),7);
 V t=1./(1.+on(slope/1.8,[](double x){return x*x*x;}));
 V dt=t*.15+(1.-t)*(-.2),delta=y-blur(y,2.8);
 V u=y+dt*delta/(1.+square(delta/3.));
 V b=a+taper*fade(n,10)*centerEnds(u-a,10);
 return restore(x,b,std::min(tv(x),tv(b)));
}
V thirdStage(const Matrix& h,const V& a,const V& b,const V& q,double taper){
 const V& raw=h[0];int n=int(raw.size());
 V z=a+fade(n,10)*centerEnds(q-a,10);
 V x=b-blur(b,2.8),v=z-blur(z,2.8);
 V agree=on((2.*x*v)/(square(x)+square(v)+1.),[](double x){return clip(x);});
 V rough=blur(absV(grad(blur(z,2.5))),7.);
 V gate=blur(agree,1.)/(1.+square(rough/3.));
 V y=b+.25*taper*(z-b);
 v=y-blur(y,2.8);
 V next=y+taper*fade(n,10)*(.2*gate-.1*(1.-gate))*v/(1.+square(v/3.));
 return restore(raw,next,std::min(tv(raw),tv(next)));
}
V shapeStage(const Route& p,const Matrix& h,const V& y){
 const V& x=h.front();int n=int(y.size());
 auto [ux,uy]=tangent(p,1.e-8);
 V bx=grad(ux),by=grad(uy),z=grad(x),s=grad(y);
 Matrix f{x-y,absV(x-y),absV(z),absV(s),z*s,ux*s,uy*s,bx,by,hypotV(bx,by)};
 for(int j:{1,5}){
  V a=h[j]-x,b=h[j+1]-x,c=h[j+2]-x,d=h[j+3]-x;
  V gx=(a-b)*.5,gy=(c-d)*.5,g=hypotV(gx,gy);
  V along=gx*ux+gy*uy,across=gx*uy-gy*ux,q=a+b+c+d;
  append(f,{gx,gy,g,absV(along),absV(across),q,absV(q),a+b-c-d,gx*bx+gy*by,grad(along),along*z,along*ux,along*uy});
  for(double r:{3.,15.})blurAdd(f,r,{g,q,absV(q),absV(across)});
 }
 for(double r:{1.25,3.,8.,20.}){f.push_back(blur(y,r)-y);blurAdd(f,r,{absV(x-y),absV(s),absV(z)});}
 V residual=regression(f,params78::shape,4.);
 V first=restore(x,y+.25*(residual-lerp(n,residual[0],residual.back()))*fade(n,12),tv(y));
 V bend=values(n,[&](int i){return odd(x,i-2)+odd(x,i+2)-2*x[i];});
 V lap=h[5]+h[6]+h[7]+h[8]-4.*x;
 auto power=[](const V& t){return on(blur(square(t),6.),[](double x){return std::sqrt(x+1.e-9);});};
 V a=power(bend),agreement=power(lap-bend)/(a+.01);
 V response=1./((1.+power4(agreement/.38))*(1.+power4(5./a)));
 V out=first+fade(n,6)*response*(blur(x,1.)-first);
 return restore(x,out,std::min(tv(x),tv(out)));
}
V prior78(const Route& p,const Surface& surface,double km,V& risk){
 const Matrix& h=surface.h;const V& raw=h.front();
 int n=int(raw.size());ensure(n>=2&&int(p.size())==n&&km>0.,"invalid segment");
 risk=V(2,0.);
 if(monotone(raw))return raw;
 V d=baseline(raw,km),a=d,b=d,c=d;
 if(n>=52){
  double taper=clip((n-51)/50.);
  Matrix f=first42(h);
  V c1=firstStage(h,regression(f,params78::core),d,taper);
  geometry78(surface,f);patch78(surface,f);
  V c2=secondStage(h,d,c1,blur(raw,1.05)+blur(regression(f,params78::patch),.85),taper);
  texture78(surface,f);
  b=thirdStage(h,d,c2,blur(raw,1.05)+blur(regression(f,params78::wide),.85),taper);
  V diff=b-triangle(b,5),up=b+1.5*diff,down=b-.8*diff;
  a=restore(raw,up,clip(tv(up),tv(b),tv(raw)));
  c=restore(raw,down,std::min(tv(b),tv(down)));
 }
 auto [ux,uy]=tangent(p,1.e-9);
 V cross=absV((h[5]-h[6])*uy-(h[7]-h[8])*ux)/90.;
 const double signal[]={mean(cross/(1.+square(grad(raw)/1.5))),mean(absV(raw-blur(raw,1.25)))/20.};
 const auto* w=params78::weight;
 for(int j=0;j<2;++j)risk[j]=clip(1.05*clip((signal[j]-w[2+j])/(w[4+j]-w[2+j])));
 double va=half(a),vb=half(b),vc=half(c),extra=vb-half(d);
 double step=clip(w[0]*extra+w[1]*(va-vc),.5*(vc-vb),.5*(va-vb));
 double product=risk[0]*risk[1];
 double amount=std::max(std::min(0.,step)+std::max(0.,step)*(1.-std::max(risk[0],risk[1]))-product*std::max(extra,0.),std::min({-extra,step,0.}));
 amount=clip(amount,std::min({vc-vb,-extra,0.}),std::max(0.,va-vb));
 amount=clip(amount,.5*std::abs(raw.back()-raw[0])-vb,half(raw)-vb);
 const V& edge=amount>0?a:(amount<vc-vb||(product>0.&&amount>=-extra))?d:c;
 double target=2.*(vb+amount);
 V z=std::abs(amount)<1.e-9?b:(std::abs(tv(edge)-target)<1.e-8?edge:reach(b,edge,target));
 ensure(std::abs(tv(z)-target)<1.e-6,"base variation");
 return n<52?z:shapeStage(p,h,z);
}
} // terrain
~~~~~

## 早期/1.5.0离线验证-02/smoke78.py

同文位置 后期/smoke78.py

原文 SHA-256 6039c491d839653a0b223270b4b3aa58a243c2ee144ec3aae26e46419f3f19d8

~~~~~python
"""Standalone native validation with deterministic local GeoTIFF-format height rasters."""
from pathlib import Path
import sys,os,hashlib,struct,tempfile,math,json,subprocess
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def grid(d,x,kind):
 f=d/f'{x}_{kind}.tif'
 n=3600;strips=36;size=n*n*2//strips
 offset=8+2+12*11+4
 with f.open('xb')as stream:
  stream.write(struct.pack('<2sHIH',b'II',42,8,11))
  for key,t,qty,val in [(256,4,1,n),(257,4,1,n),(258,3,1,16),(259,3,1,1),(262,3,1,1),(273,4,strips,offset),(277,3,1,1),(278,4,1,n//strips),(279,4,strips,offset+strips*4),(284,3,1,1),(339,3,1,2)]:
   stream.write(struct.pack('<HHII',key,t,qty,val))
  stream.write(bytes(4))
  for i in range(strips):stream.write(struct.pack('<I',offset+8*strips+i*size))
  stream.write(struct.pack('<I',size)*strips)
  a=[round(170.+20.*math.cos((i+n*x)*.23)+2.*math.sin((i+n*x)*1.2))for i in range(n)]
  if kind=='linear':a=list(range(n))
  elif kind=='flat':a=[11]*n
  elif kind=='zero':a=[0]*n
  elif kind=='void':a[1800]=-32768
  row=struct.pack('<3600h',*a)
  for i in range(n):stream.write(row)
 return dict(path=str(f),sha=sha(f),x=x,y=0,nodata=-32768)
def invoke(app,tiles,cases,version='1.0.0',err=''):
 data=json.dumps(dict(version=version,tiles=tiles,cases=cases),ensure_ascii=False).encode()+b'\n'
 opts={'creationflags':0x08000000}if os.name=='nt'else{}
 c=subprocess.run([str(app)],input=data,capture_output=True,timeout=90,**opts)
 if err:
  assert c.returncode==1 and err in c.stderr.decode(),(err,c.returncode,c.stderr[:120]);return
 assert c.returncode==0,c.stderr[:160]
 result=json.loads(c.stdout)
 assert len(result['rows'])==len(cases)
 return result
def check(app,full,out=None):
 app=app.resolve(strict=True)
 methods=['base','L']+(['C','S']if full else[])
 with tempfile.TemporaryDirectory(dir=app.parent,prefix='smoke78_')as t:
  d=Path(t)
  def gpx(name,value):
   f=d/(name+'.gpx')
   with f.open('x',encoding='utf8')as g:g.write(value)
   return dict(path=str(f),sha=sha(f))
  z=[(.47+j*.001,.5) for j in range(61)]
  def seg(pts,ele='',route=False):
   pt,s=('rtept','rte')if route else('trkpt','trkseg')
   return '<'+s+'>'+''.join(f'<{pt} lon="{x:.10f}" lat="{y:.10f}">{ele}</{pt}>'for x,y in pts)+'</'+s+'>'
  def track(name,pts=z,ele=''):return gpx(name,'<gpx><trk>'+seg(pts,ele)+'</trk></gpx>')
  tile=grid(d,0,'wave');next_=grid(d,1,'wave')
  a=track('常规',z,'<ele>90000</ele>');b=track('无高程')
  joint=[(.968+.001*i,.5)for i in range(61)]
  crossing=track('接缝',joint)
  multi=gpx('多段','<gpx><trk>'+seg(z)+seg(z[::-1])+'</trk></gpx>')
  seam=invoke(app,[tile,next_],[a,b,dict(b,reverse=True),track('重复',z[:21]+z[20:]),gpx('路线','<gpx>'+seg(z,route=True)+'</gpx>'),multi,crossing,dict(crossing,reverse=True),track('短',z[:7]),track('折返',z+z[-2::-1])])
  allrows=[r['segments']for r in seam['rows']]
  assert len(allrows[5])==2 and len(allrows[6])==1
  high=0.;reversal=0.
  for row in allrows:
   for s in row:
    assert all(140<v<200 for v in s['x'])
    for key in methods:
     rec=s[key];v=rec['z'];ds=s['meters']/(len(v)-1)
     assert len(v)==s['n']and abs(v[0]-s['x'][0])+abs(v[-1]-s['x'][-1])<1.e-6
     differences=[b-a for a,b in zip(v,v[1:])]
     sums=[sum(max(0,sign*x)for x in differences)for sign in [1,-1]]+[sum(math.hypot(x,ds)for x in differences)]
     high=max(high,*[abs(y-rec[k])for y,k in zip(sums,['up','down','m3'])])
  for i in [1,3,4,5]:assert allrows[0][0]==allrows[i][0],i
  for a0,b0 in [(allrows[0][0],allrows[2][0]),(allrows[0][0],allrows[5][1]),(allrows[6][0],allrows[7][0])]:
   for k in methods:
    reversal=max(reversal,*[abs(u-v)for u,v in zip(a0[k]['z'],b0[k]['z'][::-1],strict=True)],abs(a0[k]['up']-b0[k]['down']),abs(a0[k]['down']-b0[k]['up']),abs(a0[k]['m3']-b0[k]['m3']))
  assert high<1.e-5 and reversal<1.e-5,(high,reversal)
  short=allrows[8][0]
  for k in methods:assert short[k]==short['base']
  flat_max=0.
  for tag in ['flat','linear','zero']:
   result=invoke(app,[grid(d,0,tag)],[a,dict(a,reverse=True)])
   for row in result['rows']:
    s,=row['segments']
    for k in methods:
     if tag=='flat':
      # Four interpolated weights sum to 1 in exact arithmetic only.
      flat_max=max(flat_max,s[k]['up'],s[k]['down'],max(abs(x-11)for x in s[k]['z']),max(abs(x-11)for x in s['x']))
      assert flat_max<1.e-10
     else:assert s[k]['z']==s['x']
  failures=[]
  def reject(ts,q,why):
   row,=invoke(app,ts,[q])['rows']
   assert row.get('error')==why,(why,row.get('error'))
   failures.append(why)
  reject([],b,'missing center')
  reject([tile],crossing,'missing context')
  reject([grid(d,0,'void')],track('空值',[(.50017,.48+j*.001)for j in range(45)]),'missing center')
  reject([tile],dict(a,sha='0'*64),'digest mismatch')
  reject([dict(tile,sha='1'*64)],b,'digest mismatch')
  reject([tile],track('单点',z[:1]),'short segment')
  reject([tile],track('大间隔',[z[0],z[-1]]),'jump')
  reject([tile],track('跨日',[(179.999,.5),(-179.999,.5)]),'jump')
  reject([tile],track('异常',[(211.,.5),z[1]]),'coordinates')
  reject([tile],track('全重复',[z[0],z[0]]),'empty segment')
  reject([tile],gpx('混合','<gpx><trk>'+seg(z)+'</trk>'+seg(z,route=True)+'</gpx>'),'mixed geometry')
  reject([tile],gpx('无轨迹','<gpx/>'),'GPX parse failed')
  reject([tile],gpx('文档类型','<!DOCTYPE gpx><gpx/>'),'DTD not supported')
  reject([tile],dict(a,repeat=50),'repetition count')
  invoke(app,[tile,tile],[b],err='duplicate tile');failures.append('duplicate tile')
  invoke(app,[tile],[b],'2.0.0','manifest version');failures.append('manifest version')
  answer=dict(sha=sha(app),source=seam['weights'],script=sha(Path(__file__)),methods=methods,flat_max=flat_max,successCases=len(allrows)+6,expectReject=failures,sums=high,reverse=reversal)
  if out:
   with Path(out).open('x',encoding='utf8')as f:json.dump(answer,f,indent=1)
  print(json.dumps(answer))
if __name__=='__main__':
 check(Path(sys.argv[1]),'--legacy'not in sys.argv,sys.argv[sys.argv.index('--save')+1]if '--save'in sys.argv else None)
~~~~~

## 早期/1.5.0离线验证-02/truth78.py

同文位置 后期/truth78.py

原文 SHA-256 4b7c465f74ac3c563bfcd953ed300c4630efec82600a42a47a903ccea537582b

~~~~~python
"""Expected engineering outputs, generated separately. No accuracy evaluation here."""
from stress63 import *
from profile66 import totals66
def fixture78():
 cases,d,m=resources()
 assert len(cases)==79
 data={};rows=[];tiles=[];seen=set()
 for v in load(H/'工程样本63.json')['assets'].values():
  assert v['产品版本']=='aw3d30-v3.2'and v['类别']=='JAXA'
  key=(v['西南角经度'],v['西南角纬度']);assert key not in seen
  seen.add(key)
  tiles.append(dict(x=key[0],y=key[1],path=v['路径'],sha=v['SHA256'],nodata=v['无效值']))
 for j in list(range(len(cases)))+[j for j,r in enumerate(cases)if r['km']>100.]:
  r=cases[j];xy=getxy(r)
  trunc=len(rows)>=158
  if trunc:
   a=lib.single.dist(xy);end=np.array([np.interp(100000.,a,v)for v in xy.T]);xy=np.vstack([xy[a<100000.],end]);assert abs(lib.single.dist(xy)[-1]-100000.)<.01
  for rev in (False,True):
   row=dict(r,reverse=rev,truncate=trunc)
   pts=xy[::-1]if rev else xy
   meters=lib.single.dist(pts)[-1];km=meters/1000
   p=lib.single.grid(pts,20);h,gaps=lib.field(p,d)
   assert not gaps and not d.gaps and h.shape==(87,len(p))
   z,risk,delta=lib.rc.prior(p,h,km,lib.weights)
   y=correction63(p,h[:9],z,km,m)
   i=str(len(rows))
   for k,v in dict(p=p,h=h[:9],base=z,L=y).items():data[k+i]=v
   rows.append(dict(row,meters=meters,index=i,n=len(p),risk=risk.tolist(),delta=delta))
  if j%10==0:print(len(rows),len(d.used),flush=True)
 assert len(rows)==164 and len({r['key']for r in rows})==79
 with (H/'工程期望78.npz').open('xb')as out:np.savez_compressed(out,**data)
 write('离线样本78.json',dict(version='1.0.0',cases=rows,tiles=tiles,source=sha(H/'工程样本63.json'),data=sha(H/'工程期望78.npz'),script=sha(H/'truth78.py')))
 print(len(rows),sum(r['n']for r in rows),len(tiles),len(d.used),sha(H/'离线样本78.json'))
if __name__=='__main__':fixture78()
~~~~~

## 早期/1.5.0离线验证-02/verify78.cpp

同文位置 后期/verify78.cpp

原文 SHA-256 b4b694a92b1696c874a81b323a4338276602f11723f966f68879d190ef6c0199

~~~~~cpp
// Separate research-only checker. Reads a fixed-width stream produced by nativecheck78.py.
// The deployable benchmark accepts embedded parameters only and never opens this stream.
#include "cnn78.hpp"
#include <cstdio>
#include <iostream>
#include <iomanip>
#include <string>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
using namespace terrain;
static void take(void* p,size_t bytes){
 if(!std::cin.read(reinterpret_cast<char*>(p),static_cast<std::streamsize>(bytes)))throw std::runtime_error("truncated test stream");
}
template<class T> static T scalar(){T x{};take(&x,sizeof(x));return x;}
static V vec(int n){
 V v(n);take(v.data(),v.size()*sizeof(double));
 ensure(std::all_of(v.begin(),v.end(),[](double x){return std::isfinite(x);}),"nonfinite test data");
 return v;
}
struct TestNet {
 std::array<V,14> values;
 params78::Net model{};
 void load(){
  int count=0;
  for(int j=0;j<7;++j){
   int ni=j==0?30:j==6?16:32,no=j==6?3:16;
   values[2*j]=vec(ni*no);values[2*j+1]=vec(no);
   model.w[j]=values[2*j].data();model.b[j]=values[2*j+1].data();count+=no*(1+ni);
  }
  ensure(count==3187,"unexpected parameters");
 }
};
int main(){
 try{
#ifdef _WIN32
  _setmode(_fileno(stdin),_O_BINARY);
#endif
  using UInt=std::uint32_t;
  ensure(sizeof(double)==8&&std::numeric_limits<double>::is_iec559,"requires IEEE binary64");
  ensure(scalar<UInt>()==780100,"stream or architecture");
  UInt fold=scalar<UInt>(),routes=scalar<UInt>();
  ensure(fold<17&&routes>0&&routes<1500,"out-of-range fixture");
  TestNet nets[6];
  for(auto& z:nets)z.load();
  double err[6][4]={};int cap[6]={},first=-1,firstModel=-1,wrong=0;
  size_t length=0;std::vector<bool> seen(1297,false);
  for(UInt q=0;q<routes;++q){
   UInt id=scalar<UInt>();ensure(id<1297&&!seen[id],"case id");seen[id]=true;
   int n=int(scalar<UInt>());double meters=scalar<double>();
   ensure(n>=2&&n<=60000&&std::isfinite(meters)&&meters>0.,"invalid size");
   Route p(n);V coords=vec(2*n);
   for(int i=0;i<n;++i)p[i]={coords[2*i],coords[2*i+1]};
   Matrix h;for(int i=0;i<9;++i)h.push_back(vec(n));
   length+=n;
   for(int j=0;j<3;++j){
    V prior=vec(n);
    for(int stage=0;stage<2;++stage){
     int m=2*j+stage;
     V expected=vec(n),totals=vec(3);UInt flag=scalar<UInt>();ensure(flag<2,"bad projection flag");
     Profile r=apply78(p,h,prior,meters,stage==1,nets[m].model);
     double profile=0.;
     for(int i=0;i<n;++i)profile=std::max(profile,std::abs(r.z[i]-expected[i]));
     double delta[]={profile,std::abs(totals[0]-r.sum.up),std::abs(totals[1]-r.sum.down),std::abs(totals[2]-r.sum.meters)};
     bool bad=flag!=UInt(r.limited);cap[m]+=r.limited;
     for(int k=0;k<4;++k){err[m][k]=std::max(err[m][k],delta[k]);bad=bad||!std::isfinite(delta[k])||delta[k]>=1.e-5;}
     if(bad){++wrong;if(first<0){first=int(id);firstModel=m;}}
    }
   }
  }
  ensure(std::cin.peek()==std::char_traits<char>::eof(),"trailing bytes");
  std::cout<<std::setprecision(17);
  for(int k=0;k<6;++k){
   std::cout<<fold<<" "<<k<<" "<<routes<<" "<<length<<" "<<cap[k];
   for(double e:err[k])std::cout<<" "<<e;
   std::cout<<" "<<wrong<<" "<<first<<" "<<firstModel<<"\n";
  }
  return wrong?2:0;
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
~~~~~

## 早期/1.5.0离线验证-03/audit196.py

同文位置 后期/audit196.py

原文 SHA-256 4fe0df8720280c6e04544ae57e0aae9a601c9439101dfe802bba15fd92efa7f0

~~~~~python
"""Verify persisted timing observations and geometrical parity independently of the Qt binary."""
import hashlib, json, math, csv, statistics as stats
from pathlib import Path
root=Path(__file__).resolve().parent
def find(name,h):
 for home in [root]+[root.parent/n for n in ('1.5.0离线验证-02','1.5.0研究-45','1.5.0研究-49')]:
  f=home/name
  if f.exists():
   assert f.resolve()==f and hashlib.sha256(f.read_bytes()).hexdigest()==h,name
   return f
 raise FileNotFoundError(name)
def rows(f):
 with f.open(encoding='utf-8-sig')as stream:return list(csv.DictReader(stream))
def audit():
 b=json.loads(find('本机结论196.json','7e45977142e697743c768a9fb59b8b95df3bf3d7ab1c5f4f5eaa9b09004b5d18').read_bytes())
 assert __debug__ and b['seed']==4231 and b['passed']and b['size']==942080
 pkg={k:find(k,v)for k,v in (b['code']|b['files']).items()}
 eng=json.loads(pkg['工程复算186.json'].read_bytes())
 controls={(v['key'],v['method']):v for v in rows(find('工程倒序186.csv',eng['files']['工程倒序186.csv']))}
 lines=json.loads(pkg['离线样本78.json'].read_bytes())['cases']
 parity=rows(pkg['本机核对196.csv']);assert len(lines)==164 and len(parity)==328
 vals={};peak=0;err=0
 for n,v in enumerate(parity):
  tag='PI'[n%2];i=n//2;q=lines[i]
  assert v['mode']==tag and int(v['index'])==int(q['index'])==i and q['key']==v['key']
  assert int(v['reversed'])==int(q['reverse'])==i%2 and int(v['truncated'])==int(q['truncate'])==int(i>=158)
  assert int(v['stations'])==q['n']
  x,y,t=float(v['up']),float(v['down']),float(v['km3'])*1000.
  assert all(math.isfinite(u)and u>=0 for u in [x,y,t])and t+1.e-5>=q['meters']
  e=[float(v[k])for k in 'shape total net recalc reverse control horizontal'.split()]
  assert all(0<=u<1e-5 for u in e)
  peak=max(peak,*e)
  if i%2==1:
   a,c,f=vals[i-1,tag];assert v['key']==lines[i-1]['key']
   err=max(err,abs(a-y),abs(c-x),abs(f-t))
  elif i<158:
   ctrl=controls[v['key'],tag+'4231']
   err=max(err,abs(float(ctrl['up'])-x),abs(float(ctrl['down'])-y),abs(float(ctrl['meters'])-t))
  else:assert q['n']==5001 and abs(q['meters']-1.e5)<1.e-5
  vals[i,tag]=(x,y,t)
 assert err<1.e-5 and b['maximum']==peak
 samples=rows(pkg['本机计时196.csv']);bench=rows(pkg['本机实测196.csv'])
 assert len(samples)==66 and len(bench)==6
 assert {(r['key'],r['mode'])for r in bench}=={(q['key'],m)for q in lines[158::2]for m in 'PI'}
 for v in bench:
  a=[r for r in samples if (r['key'],r['mode'])==(v['key'],v['mode'])]
  assert [int(r['j'])for r in a]==list(range(11))
  for k in ('compute','network','prior','sample','total','xml'):
   series=sorted(float(t[k])for t in a[1:])
   assert all(0<u<1e6 for u in series)and abs(stats.median(series)-float(v[k]))<1.e-8
   if k=='total':assert abs(.45*series[8]+.55*series[9]-float(v['p95']))<1.e-8
  assert 0<float(v['added'])<512 and float(v['peak'])>float(v['added']) and float(v['cold_wall'])>0
  assert int(v['passed'])==1 and max(float(v[k])for k in ['compute','total'])<=2000
 print('196 PASS',len(parity),peak,err,len(samples),len(bench))
if __name__=='__main__':audit()
~~~~~

## 早期/1.5.0离线验证-03/bench196.py

同文位置 后期/bench196.py

原文 SHA-256 4f9bb601451c19d3f93d7c5c5d047a930bb4812331193c3b6373e92163480f0e

~~~~~python
"""Paired native benchmarks and comparison to the fixed engineering result. Run under the protected Windows test entry point."""
from parity78 import *
from stress186 import models186,profiles186,REF168
from common87 import read
import platform,statistics
NATIVE=H/'build196'/'interlace196.exe'
WEIGHT='3f17a80baf468a8b1287af8eeb76bdc1d7c081e46bf55559bfa89e17fce4a6ff'
ENG='4113e0015a6c6d0470457edcb1f86bffa0e8f2a9152e9b1c844a6c6cca8e94bc'
def launch(doc,rows,fail=False):
 assert NATIVE.resolve()==NATIVE and NATIVE.is_file()
 packet=dict(version='1.0.0',tiles=doc['tiles'],cases=[{k:r[k]for k in ('path','sha','truncate','reverse','detail','repeat','both')if k in r} for r in rows])
 b=(json.dumps(packet,ensure_ascii=False,allow_nan=False)+'\n').encode()
 t=time.perf_counter()
 cp=subprocess.run([str(NATIVE)],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
 dt=time.perf_counter()-t
 if fail:
  assert cp.returncode==1 and not cp.stdout and 'missing center'in cp.stderr.decode('utf8')
  return
 if cp.returncode:raise RuntimeError(cp.returncode,cp.stderr[:400])
 v=json.loads(cp.stdout);assert v['version']=='1.0.0'and v['weights']==WEIGHT and len(v['rows'])==len(rows)
 return v,dt*1000
def run():
 q=prepare();cases=q['cases'];assert len(cases)==164 and sha(H/'差值168Ps4231.json')==WEIGHT
 assert sha(H/'工程复算186.json')==ENG and load(H/'工程复算186.json')['advance']
 for n,v in load(H/'工程复算186.json')['files'].items():assert sha(H/n)==v
 assert sha(H/'weights196.hpp')=='9a4c3c084587c17a2492e89b4de540552538303ca34a9cdf78e94ba89ee72781'
 assert sha(NATIVE)=='2cb368131cbdb002dc268e3eca3138442033984421ac6b12be165c6007d9faf4'
 launch(dict(tiles=[]),[cases[0]],True)
 start=time.perf_counter()
 ctl={(r['key'],r['method']):r for r in read(H/'工程倒序186.csv')}
 m=models186(REF168);net={'P4231':m['P4231']};obs=lib.Reader(load(H/'工程样本63.json')['assets'],'JAXA')
 parity=[];refs={};results=[]
 for j in range(0,len(cases),16):
  v,_=launch(q,cases[j:j+16]);results+=v['rows']
 with np.load(H/'工程期望78.npz',allow_pickle=False)as d:
  for j,(r,v)in enumerate(zip(cases,results,strict=True)):
   k=r['index'];p=d['p'+k];assert len(p)==v['n']==r['n']
   km=r['meters']/1000;err=abs(v['meters']-r['meters']);assert err<1.e-5
   profiles=profiles186(p,obs,km,net)[0]
   for tag in 'PI':
    pred=v[tag];x=np.asarray(pred['z']);y,ud,m3=profiles[tag+'4231']
    reference=np.r_[ud,m3];values=np.array([pred[t]for t in ['up','down','m3']])
    refs[k,tag]=reference;recalc=totals66(x,v['meters'])
    back=results[j-1][tag]if j%2 else None
    same=0.
    if j<158 and not r['reverse']:
     a=ctl[r['key'],tag+'4231'];same=float(max(abs(values-np.array([float(a[t])for t in ['up','down','meters']]))))
    reverse=max(max(abs(x-back['z'][::-1])),max(abs(values-[back['down'],back['up'],back['m3']])))if back else 0.
    row=dict(shape=float(max(abs(x-y))),total=float(max(abs(values-reference))),net=abs(x[-1]-x[0]-values[0]+values[1]),recalc=float(max(abs(values-recalc))),reverse=reverse,control=same,horizontal=err)
    assert np.isfinite(x).all() and values[2]>=v['meters']-1.e-5 and max(row.values())<1.e-5,(j,tag,row)
    parity.append(dict(index=k,key=r['key'],mode=tag,reversed=int(r['reverse']),truncated=int(r['truncate']),stations=len(x),up=values[0],down=values[1],km3=values[2]/1000,**row))
   if j%40==0:print('parity',j,round(time.perf_counter()-start,2),flush=True)
 assert len(parity)==328 and not obs.gaps
 times=[];bench=[]
 for r in cases[158::2]:
  assert r['n']==5001 and r['truncate']and not r['reverse']
  for mode in 'PI':
   job=dict(r,both=mode=='I',detail=False)
   for rep in [1,11]:
    v,dt=launch(q,[dict(job,repeat=rep)])
    row=v['rows'][0];target=refs[r['index'],mode];delta=max(abs(target-np.array([row[mode][t]for t in ['up','down','m3']])))
    assert len(row['timings'])==rep and delta<1.e-5
    if rep==1:cold=dt;continue
    for i,t in enumerate(row['timings']):times.append(dict(key=r['key'],mode=mode,j=i,**t))
    hot=row['timings'][1:];stats={tag:statistics.median(t[tag]for t in hot)for tag in hot[0]}
    extra=v['peakMiB']-v['startMiB'];ok=stats['total']<=2000. and stats['compute']<=2000. and 0.<extra<512.
    bench.append(dict(key=r['key'],mode=mode,cold_wall=cold,peak=v['peakMiB'],added=extra,**stats,p95=np.percentile([t['total']for t in hot],95),passed=int(ok)))
    print(mode,r['key'],round(cold,1),round(stats['total'],1),round(extra,2),ok,flush=True)
 files={}
 for f,rows in [('本机核对196.csv',parity),('本机计时196.csv',times),('本机实测196.csv',bench)]:save(f,rows);files[f]=sha(H/f)
 names='设计196.md weights196.hpp build196.ps1 native196.cpp bench196.py export196.py 离线样本78.json 工程期望78.npz 工程复算186.json stress186.py 差值168Ps4231.json'.split()
 peak=max(max(r[k]for k in ['shape','total','net','recalc','reverse','control','horizontal'])for r in parity)
 write('本机结论196.json',dict(version='1.0.0',code={k:sha(H/k)for k in names},platform=platform.platform(),arch=platform.machine(),seed=4231,native=sha(NATIVE),size=NATIVE.stat().st_size,files=files,maximum=peak,passed=all(r['passed']for r in bench)))
 print(peak,sha(H/'本机结论196.json'))
if __name__=='__main__':run()
~~~~~

## 早期/1.5.0离线验证-03/build196.ps1

同文位置 后期/build196.ps1

原文 SHA-256 480444b9320d074d94f83011924ad54d0e9049fd641239fdc4160110fb39fb74

~~~~~powershell
param([Parameter(Mandatory)][string]$SdkRoot,[Parameter(Mandatory)][string]$Launcher)
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath $PSScriptRoot).Path
$sdk=(Resolve-Path -LiteralPath $SdkRoot).Path
$entry=(Resolve-Path -LiteralPath $Launcher).Path
$out=Join-Path $base 'build196'
foreach ($place in @($base,$sdk,$entry)) {if((Get-Item -LiteralPath $place).LinkType){throw 'link'}}
if (!(Test-Path -LiteralPath $out)){New-Item -ItemType Directory -Path $out | Out-Null}
if ((Get-Item -LiteralPath $out).LinkType -or (Resolve-Path -LiteralPath $out).Path -ne $out){throw 'output'}
$target=Join-Path $out 'interlace196.exe'
if(Test-Path -LiteralPath $target){throw 'reuse existing executable'}
$env:TEMP=$env:TMP=$out
$env:PATH="$sdk/compiler/bin;$sdk/qt/bin;$sdk/elevation/bin;$env:PATH"
python -B $entry -- "$sdk/compiler/bin/clang++.exe" -std=c++17 -O3 -DNDEBUG -DNOMINMAX -DQT_CORE_LIB -DQT_NO_DEBUG -DQT_NO_KEYWORDS -ffp-contract=off -fno-fast-math -ffunction-sections -fdata-sections "-Wl,--gc-sections" -isystem "$sdk/qt/include" -isystem "$sdk/qt/include/QtCore" -isystem "$sdk/elevation/include" "$base/native196.cpp" "-L$sdk/qt/lib" "-L$sdk/elevation/lib" -lQt6Core -ltiff -lzs -lpsapi -o $target
if ($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
Get-FileHash -LiteralPath $target
~~~~~

## 早期/1.5.0离线验证-03/bundle196.py

同文位置 后期/bundle196.py

原文 SHA-256 aa4a25d25901c3a7965b47e5e0850b60681fd2b92cc0423cd015ff63745f5631

~~~~~python
"""Archive only new lab inputs and measurements. Never duplicate source material or the executable."""
from audit196 import *
import sys
def run():
 audit()
 dst=Path('<local-path>')
 assert dst.resolve()==dst and not dst.exists()and dst.parent.is_dir()
 def h(f):
  assert f.resolve()==f and f.is_file()
  return hashlib.sha256(f.read_bytes()).hexdigest()
 legacy=dst.parent/'1.5.0离线验证-02'
 assert h(legacy/'离线清单78.json')=='5d12fa66b6b6a3e3b1b0960ae460ef92d7d7f013b51f67bdc3f9928d4c457246'
 for k,v in json.loads((legacy/'离线清单78.json').read_bytes()).items():
  if k.endswith('.hpp')or k=='native78.cpp':assert h(legacy/k)==v==h(root/k)
 items='设计196.md native196.cpp weights196.hpp build196.ps1 bench196.py export196.py 本机结论196.json 本机实测196.csv 本机计时196.csv 本机核对196.csv audit196.py bundle196.py 离线验证196.md'.split()
 a={k:h(root/k)for k in sorted(items)}
 body=json.dumps(a,ensure_ascii=False,indent=1).encode()
 key=hashlib.sha256(body).hexdigest()
 print(len(a),key)
 if len(sys.argv)==1:return
 assert sys.argv[1:]==[key]
 dst.mkdir()
 for k,v in a.items():
  assert (dst/k).resolve().parent==dst
  with (dst/k).open('xb')as out:out.write((root/k).read_bytes())
  assert h(dst/k)==v
 with (dst/'离线清单196.json').open('xb')as out:out.write(body)
 assert h(dst/'离线清单196.json')==key
if __name__=='__main__':run()
~~~~~

## 早期/1.5.0离线验证-03/export196.py

同文位置 后期/export196.py

原文 SHA-256 858d08e5c67c44f46d2863e3c4d0f43e06d9c94ee270668896bba6f4303e32c0

~~~~~python
"""Single engineering seed. Export only one new local network for the research executable."""
from pathlib import Path
import hashlib,json,math
H=Path(__file__).resolve().parent
D=Path('<local-path>')
def h(f):
 assert f==f.resolve()
 return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):return json.loads(f.read_bytes())
def run():
 s=D/'离线清单78.json';assert __debug__ and h(s)=='5d12fa66b6b6a3e3b1b0960ae460ef92d7d7f013b51f67bdc3f9928d4c457246'
 for k in 'native78.cpp cnn78.hpp legacy78.hpp local78.hpp math78.hpp prior78.hpp context78.hpp 离线样本78.json parity78.py'.split():assert h(H/k)==load(s)[k],k
 assert h(H/'工程复算186.json')=='4113e0015a6c6d0470457edcb1f86bffa0e8f2a9152e9b1c844a6c6cca8e94bc'
 a=load(H/'工程复算186.json')
 assert a['advance']and a['model']==h(H/'权重冻结168.json')
 k='差值168Ps4231.json';key=h(H/k);assert key==load(H/'权重冻结168.json')['files'][k]
 q=load(H/k);assert q['seed']==4231 and q['j']==27 and len(q['paired'])==745
 header=['#pragma once','namespace trained196 {','inline constexpr char source[]="'+key+'";']
 count=0
 def add(name,values):
  nonlocal count
  assert all(math.isfinite(x)for x in values)
  count+=len(values);header.append('inline constexpr double '+name+'[]={')
  for j in range(0,len(values),8):header.append(','.join(map(repr,values[j:j+8]))+',')
  header.append('};')
 add('meanL',q['mu']);add('sdL',q['scale'])
 for j,(x,y)in enumerate(q['model']):
  add('weightL'+str(j),sum(x,[]));add('biasL'+str(j),y)
 assert count==400+201*32+97*24+25*2
 header.append('}')
 b=('\n'.join(header)+'\n').encode('ascii');f=H/'weights196.hpp'
 if not f.exists():
  with f.open('xb')as v:v.write(b)
 assert f.read_bytes()==b
 print(count,count*8,key,h(f))
if __name__=='__main__':run()
~~~~~

## 早期/1.5.0离线验证-03/native196.cpp

同文位置 后期/native196.cpp

原文 SHA-256 4a013be6d1401abfe2f215d4da1f5b56f2348a44d8333b5deb1a68fb63b957da

~~~~~cpp
// Standalone bench 1.0.0. Reuse the frozen GPX, TIFF, and historical inference routines.
#define main unusedLegacyBenchmark78
#include "native78.cpp"
#undef main
#include "weights196.hpp"
namespace test196 {
V forward196(Matrix rows){
 using namespace trained196;
 int n=int(rows.size());Matrix sum(n+1,V(32));
 for(int i=0;i<n;++i){
  auto& x=rows[i];
  for(int j=0;j<200;++j)x[j]=clip((x[j]-meanL[j])/sdL[j],-5.,5.);
  x=hidden(x,weightL0,biasL0,32);sum[i+1]=sum[i]+x;
 }
 V out(n);
 for(int i=0;i<n;++i){
  auto& x=rows[i];
  for(int r:{4,16}){
   int a=std::max(0,i-r),b=std::min(n,i+r+1);
   for(int k=0;k<32;++k)x.push_back((sum[b][k]-sum[a][k])/(b-a));
  }
  V z=hidden(x,weightL1,biasL1,24);double y=0.;
  for(int k=0;k<24;++k)y+=z[k]*weightL2[k*2];out[i]=10.*(y+biasL2[0]);
 }
 return out;
}

using Density=std::array<V,2>;
Density density(const Route& p,const Matrix& h,const V& y,double km) {
 const int n=int(y.size())-1,k=std::max(1,int(std::nearbyint(km)));
 Matrix cols=stack78(p,h,y,km);
 Density out;
 for(int dir=0;dir<2;++dir){
  Route path=p;V x=h.front(),z=y;
  if(dir){std::reverse(path.begin(),path.end());x=reverse(x);z=reverse(z);}
  V rate=forward196(compressed78(cols,extras78(path,x,z,km),bool(dir)));
  const double width=double(n)/k;
  for(int i=0;i<k;++i){
   const int a=int(std::nearbyint(i*width)),b=i+1==k?n:int(std::nearbyint((i+1)*width));
   require(a<b&&b<=n,"empty bin");double sum=0.;
   for(int j=a;j<b;++j)sum+=rate.at(j/5);
   out[dir].push_back(sum/(b-a));
  }
 }
 return out;
}
V apply196(const V& y,const V& x,const V& low,const V& high,const V& rate,double km,double factor){
 int n=int(y.size())-1,k=std::max(1,int(std::nearbyint(km)));
 double width=double(n)/k;V z=y;
 for(int i=0;i<k;++i){
  int a=int(std::nearbyint(i*width)),b=i+1==k?n:int(std::nearbyint((i+1)*width));
  if(b-a<4)continue;
  double amount=((b-a)*km/n*factor)*rate.at(i);if(std::abs(amount)<1.e-9)continue;
  V xx=sliceV(x,a,b+1);if(monotone(xx))continue;
  V yy=sliceV(y,a,b+1);
  V target=yy+fade(b-a+1,3.)*(sliceV(amount>0?low:high,a,b+1)-yy);
  double bound=half(target),old=half(yy);
  double goal=amount>0?std::max(bound,old-amount):std::min({bound,half(xx),old-amount});
  if(std::abs(goal-old)<1.e-8||(old-goal)*amount<0.)continue;
  if(goal!=bound)target=reach(yy,target,2.*goal);
  std::copy(target.begin(),target.end(),z.begin()+a);
 }
 return z;
}

V solve(const V& x,const V& y,const Density& d,double km){
 if(y.size()<52||monotone(x))return y;
 const double factor=1./(1.+std::pow(half(y)/km/65.,8))/(1.+std::pow(km/80.,8));
 const V low=lowerL(y),high=2.*y-blur(y,3.);
 const V a=apply196(y,x,low,high,d[0],km,factor);
 const V b=apply196(reverse(y),reverse(x),reverse(low),reverse(high),d[1],km,factor);
 V z=.5*(a+reverse(b));return half(z)>half(x)+1.e-6?y:z;
}
QJsonObject measure(Map& dem,const QJsonObject& item){
 const bool detailed=item["detail"].toBool(true),interlace=item["both"].toBool(true);
 int repeat=item["repeat"].toInt(1);
 require(repeat>0&&repeat<=11&&(!detailed||interlace),"invalid mode");
 QJsonArray times;QJsonObject body;
 for(int rep=0;rep<repeat;++rep){
  auto start=Clock::now();const auto tracks=input78(item);require(tracks.size()==1,"single track required");
  const auto step=Clock::now();auto [p,len]=grid(tracks.front());
  const auto km=len/1000.;require(p.size()>=3&&km>0.,"route length");
  Route q;auto s=dem.readSurface(p);Surface aux(0);
  if(interlace){
   q.reserve(p.size()+1);q.push_back(p.front());
   for(size_t i=1;i<p.size();++i)q.push_back({(p[i-1].lon+p[i].lon)*.5,(p[i-1].lat+p[i].lat)*.5});
   q.push_back(p.back());aux=dem.readSurface(q);
  }
  const auto sampled=Clock::now();
  V risk,risk2;const auto& x=s.h.front();
  const auto y=prior78(p,s,km,risk);V b;
  if(interlace)b=prior78(q,aux,km,risk2);
  const auto net=Clock::now();Density rate;
  if(y.size()>=52&&!monotone(x))rate=density(p,s.h,y,km);
  if(detailed)body["P"]=profile78(report(solve(x,y,rate,km),x,len),true);
  if(interlace&&!rate[0].empty()&&b.size()>=52&&!monotone(aux.h.front())){
   auto add=density(q,aux.h,b,km);
   for(int i=0;i<2;++i)rate[i]=.5*(rate[i]+add[i]);
  }
  auto finish=report(solve(x,y,rate,km),x,len);
  const auto stop=Clock::now();
  if(rep==repeat-1){
   body[interlace?"I":"P"]=profile78(finish,detailed);
   body["n"]=int(p.size());body["meters"]=len;
  }
  auto ms=[](auto a,auto b){return std::chrono::duration<double,std::milli>(b-a).count();};
  times.append(QJsonObject{{"xml",ms(start,step)},{"sample",ms(step,sampled)},{"prior",ms(sampled,net)},{"network",ms(net,stop)},{"compute",ms(step,stop)},{"total",ms(start,stop)}});
 }
 body["timings"]=times;return body;
}
}
int main(){
 try{
  TIFFSetWarningHandler(nullptr);
  std::string input;std::getline(std::cin,input);
  auto root=QJsonDocument::fromJson(QByteArray::fromStdString(input)).object();
  require(root["version"].toString()==u"1.0.0","manifest");
  const double before=mem(false);
  Map dem(root["tiles"].toArray());QJsonArray rows;
  for(const auto& item:root["cases"].toArray())rows.append(test196::measure(dem,item.toObject()));
  require(!rows.isEmpty(),"no cases");
  QJsonObject out{{"version","1.0.0"},{"weights",trained196::source},{"startMiB",before},{"peakMiB",mem(true)},{"rows",rows}};
  std::cout<<QJsonDocument(out).toJson(QJsonDocument::Compact).constData()<<'\n';
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
 return 0;
}
~~~~~

## 早期/JAXA单源-02/audit.py

原文 SHA-256 d9264cb71a6b117d51b8e3d5cb71fbde64b2202295d8275d4250c3488873a09a

~~~~~python
"""Only compare complete references after scoring. Never used by the estimator."""
from study import *
def run():
 sources={r['编号']:r for r in read(ROOT/'index.csv')}
 prior=read(J/'官方异常台账.csv')
 refs={(r['key'],r['span']):r for r in read('reference.csv') if r['group']=='ES'}
 pred={(r['key'],r['source']):r for r in read('scores.csv') if r['group']=='ES' and r['method']=='main' and r['span']=='80'}
 out=[]
 for r in rows:
  k=r['index']
  if (k,'80') not in refs:continue
  q=sources[r['id']];assert sha(ROOT/q['文件'])==q['sha256']==r['hash']
  info={n:q[n] for n in ['编号','赛事','年份','组别','官方累计爬升米','官方累计下降米','数据出处','原表出处','下载','文件','sha256']}
  info.update(轨迹编号=k,地形证据='IGN España MDT · mdt.csv / reference.csv',缺测点=refs[k,'80']['void'])
  flags=[]
  for name,d in [('升','up'),('降','down')]:
   v=float(q['官方累计爬升米' if d=='up' else '官方累计下降米']);lim=max(50,.05*v)
   e=[]
   for span in ['0','40','80','120']:
    val=refs[k,span][d]
    info['测绘'+span+name]=val
    if val:e.append(v-float(val))
    info['官方减测绘'+span+name]=e[-1] if val else ''
   for s in ['JAXA','NASA']:info[s+name]=pred.get((k,s),{}).get(d,'')
   if len(e)!=4:flags.append(name+'缺全程参考');continue
   if abs(e[2])<=lim:continue
   x=np.array(e)*np.sign(e[2])>lim
   flags.append(name+('跨尺度偏差' if x.all() else '平滑后持续偏差' if x[1:].all() else '尺度敏感'))
  info.update(既有问题=' | '.join(u['问题ID'] for u in prior if u['编号']==q['编号']),问题ID='MDT-'+r['id'] if flags else '',核查='、'.join(flags) or '80 米未超限',状态='待核赛道版本及计算尺度' if flags else '保留原始证据')
  out.append(info)
 assert len(out)==8
 save('官方测绘复核.csv',out)
 for r in out:print(r['编号'],r['核查'],*[round(float(r[k]),1) if r[k] else '-' for k in ['官方累计爬升米','测绘0升','测绘80升','JAXA升','NASA升']])
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-02/balance.py

原文 SHA-256 84537f138fb713eeee3f008902217cf39f1bcc265b7213032a423f073d464d17

~~~~~python
from score import *
def run():
 db=np.load('predicted.npz');a=[];summary=[]
 for g,k,z in refs():
  ref=parts(smooth(z,'tri',9),50)
  if not np.isfinite(ref).all():continue
  for s in sources:
   d=parts(db[s+'_'+k+'_main'])-ref
   for i,label in enumerate(['up','down']):
    plus=np.maximum(d[:,i],0).sum();minus=np.maximum(-d[:,i],0).sum()
    total=plus+minus
    a.append(dict(group=g,key=k,source=s,direction=label,positive=plus,negative_magnitude=minus,absolute_sum=total,net=plus-minus,cancelled_fraction=1-abs(plus-minus)/total if total else 0))
 for g in ['FR','ES']:
  for s in sources:
   for label in ['up','down']:
    v=[r for r in a if r['source']==s and r['direction']==label and r['group']==g]
    summary.append(dict(group=g,source=s,direction=label,n=len(v),absolute_sum=np.mean([r['absolute_sum'] for r in v]),bias=np.mean([r['net'] for r in v]),route_mae=np.mean([abs(r['net']) for r in v]),cancelled_fraction=np.mean([r['cancelled_fraction'] for r in v])))
 save('balance.csv',a);save('balance_summary.csv',summary)
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-02/before.py

原文 SHA-256 cbf32ff1bb72c693fc13835052119595a71fa8ae15616c85ce2afca9f4fb7383

~~~~~python
"""NASADEM, evaluation only. Node-registered 3601 by 3601 HGT."""
from study import *
from engine import field
@lru_cache(1)
def catalogue():
 result={}
 for r in read(W/'清单'/'瓦片状态.csv'):
  if r['grid']=='3601':
   result[int(r['经度']),int(r['纬度'])]=(ROOT/r['文件'],r['sha256'],int(r['nodata']))
 for path in ['离线验证-01/timing_tiles','离线验证-02/tiles','离线验证-03/tiles']:
  for f in (W/path/'下载记录').glob('1_*.json'):
   s,_,x,y=f.stem.split('_');m=load(f)
   result.setdefault((int(x),int(y)),(f.parent.parent/'nasadem-hgt-v001'/f.stem[2:],m['sha256'],int(m['nodata'])))
 return result
used={}
@lru_cache(8)
def ntile(x,y):
 f,digest,null=catalogue()[x,y]
 if f.parent.name!='nasadem-hgt-v001' or not f.resolve().is_relative_to(ROOT.resolve()):raise ValueError('NASADEM 路径错误')
 if not f.exists():raise KeyError((x,y))
 assert sha(f)==digest
 with Image.open(f) as im:
  assert im.size==(3601,3601);a=np.asarray(im,dtype=np.int16)
 used[x,y]=dict(x=x,y=y,path=f.relative_to(ROOT).as_posix(),sha256=digest)
 return a,null
def nsample(xy):
 u,v=xy.T*3600
 i=np.floor(u).astype('int32');j=np.floor(v).astype('int32')
 out=np.zeros(len(u))
 for a,b in [(0,0),(1,0),(0,1),(1,1)]:
  w=(1-abs(u-i-a))*(1-abs(v-j-b))
  code=((i+a)//3600+180)*1000+((j+b)//3600+90)
  for c in np.unique(code):
   t=(code==c)&(w>1e-10)
   if not t.any():continue
   try:A,nodata=ntile(int(c//1000-180),int(c%1000-90))
   except KeyError:out[t]=np.nan;continue
   z=A[3600-(j[t]+b)%3600,(i[t]+a)%3600]
   out[t]+=np.where(z==nodata,np.nan,z*w[t])
 return out
~~~~~

## 早期/JAXA单源-02/comparator.py

原文 SHA-256 d1045dee58a9fcd3c68762a98a45db90256e2653daf66ee58bbda3607c47a9f6

~~~~~python
"""NASADEM, evaluation only. Node-registered 3601 by 3601 HGT."""
from study import *
from engine import field
@lru_cache(1)
def catalogue():
 result={}
 for r in read(W/'清单'/'瓦片状态.csv'):
  if r['grid']=='3601':
   result[int(r['经度']),int(r['纬度'])]=(ROOT/r['文件'],r['sha256'],int(r['nodata']))
 for path in ['离线验证-01/timing_tiles','离线验证-02/tiles','离线验证-03/tiles']:
  for f in (W/path/'下载记录').glob('1_*.json'):
   s,_,x,y=P(f.stem).stem.split('_');m=load(f)
   result.setdefault((int(x),int(y)),(f.parent.parent/'nasadem-hgt-v001'/f.stem[2:],m['sha256'],int(m['nodata'])))
 return result
used={}
@lru_cache(8)
def ntile(x,y):
 f,digest,null=catalogue()[x,y]
 if f.parent.name!='nasadem-hgt-v001' or not f.resolve().is_relative_to(ROOT.resolve()):raise ValueError('NASADEM 路径错误')
 if not f.exists():raise KeyError((x,y))
 assert sha(f)==digest
 with Image.open(f) as im:
  assert im.size==(3601,3601);a=np.asarray(im,dtype=np.int16)
 used[x,y]=dict(x=x,y=y,path=f.relative_to(ROOT).as_posix(),sha256=digest)
 return a,null
def nsample(xy):
 u,v=xy.T*3600
 i=np.floor(u).astype('int32');j=np.floor(v).astype('int32')
 out=np.zeros(len(u))
 for a,b in [(0,0),(1,0),(0,1),(1,1)]:
  w=(1-abs(u-i-a))*(1-abs(v-j-b))
  code=((i+a)//3600+180)*1000+((j+b)//3600+90)
  for c in np.unique(code):
   t=(code==c)&(w>1e-10)
   if not t.any():continue
   try:A,nodata=ntile(int(c//1000-180),int(c%1000-90))
   except KeyError:out[t]=np.nan;continue
   z=A[3600-(j[t]+b)%3600,(i[t]+a)%3600]
   out[t]+=np.where(z==nodata,np.nan,z*w[t])
 return out
~~~~~

## 早期/JAXA单源-02/diagnose.py

原文 SHA-256 7b349eefa82df817b3571cf046db00e44c601b839a4a6cd3969cbbaec3881637

~~~~~python
"""Post-lock controls only. Do not select models with these data."""
from freeze import *
from comparator import nsample
def controls():
 check('lock.json');check('fit_lock.json')
 db=np.load('predicted.npz');out={}
 for group,k,p in routes():
  rawJ=field(p[::2],sample,(0,0))[0]
  rawN=nsample(p[::2])
  out[k+'_native_J']=profile(rawJ,dist(p)[-1]/1000)[1]
  out[k+'_native_N']=db['NASA_'+k+'_main']
  out[k+'_shifted_J']=db['JAXA_'+k+'_main']
  out[k+'_tri9_J']=smooth(rawJ[0],'tri',9)
  out[k+'_tri9_N']=smooth(rawN,'tri',9)
 np.savez_compressed('controls.npz',**out)
def report():
 from score import refs
 data=np.load('controls.npz');out=[];summary=[]
 for g,k,z in refs():
  for m in ['native_J','native_N','shifted_J','tri9_J','tri9_N']:
   y=data[k+'_'+m];r=measure(z,y)
   if r['valid']<.9*r['n']:continue
   out.append(dict(group=g,key=k,method=m,mae=r['mae'],route=r['route']))
 for g in ['FR','ES']:
  for m in ['native_J','native_N','shifted_J','tri9_J','tri9_N']:
   a=[r for r in out if r['group']==g and r['method']==m]
   if a:summary.append(dict(group=g,method=m,n=len(a),mae=np.mean([r['mae'] for r in a]),route=np.nanmean([r['route'] for r in a])))
 save('controls.csv',out);save('control_summary.csv',summary)
if __name__=='__main__':controls() if 'predict' in sys.argv else report()
~~~~~

## 早期/JAXA单源-02/engine.py

原文 SHA-256 9b8406d372b19e4ce43ebca161c1615294e779a91bd2ba6d99ba38edcaeb924e

~~~~~python
"""Offline terrain-scale candidate 1.1.0, AW3D30-only default."""
from pathlib import Path
import sys,os
BASE=Path(__file__).resolve().parent
PREV=(BASE.parent if BASE.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源'
sys.path.insert(0,str(PREV))
from single import *
def field(p,sampler=sample,offset=(-3,6)):
 c=moved(p,*offset)
 pts=[c]+[moved(c,x,y) for r in [15,45,90] for x,y in [(r,0),(-r,0),(0,r),(0,-r)]]
 h=sampler(np.vstack(pts)).reshape(len(pts),len(p))
 if not np.isfinite(h[0]).all():raise MissingData('主采样缺失')
 missing=0
 for r in [1,5,9]:
  group=h[r:r+4];m=~np.isfinite(group).all(0)
  group[:,m]=h[0,m];missing+=int(m.sum())
 return h,missing
def features(h):
 y=h[0];f=[inputs(h[:5])]
 for i in [5,9]:
  a,b,c,d=h[i:i+4]-y
  g=np.hypot(a-b,c-d)/2;r=(a+b+c+d)/4
  f.append(np.stack([a-b,c-d,r,g,abs(a+b-c-d),blur(r,5),blur(g,5),blur(abs(r),5),blur(abs(a+b-c-d),5)],1))
 return np.hstack(f)
def residual(h,models):
 x=features(h)
 def run(m):
  z=np.clip((x-m['mu'])/m['std'],-5,5)
  return np.tanh(np.column_stack([z,np.ones(len(z))])@m['w'])@m['v']
 return np.mean([run(m) for m in models],0)
def candidate(h,a,d,width,alpha,detail):
 if len(a)<=51:return a
 y=local(h,a,d,width,alpha)
 v=y-blur(y,3)
 t=np.arange(len(y))
 z=y+detail*v/(1+(v/2.5)**2)*np.minimum(1,np.minimum(t,t[::-1])/6)
 b=a+(z-a)*min(1.,(len(a)-51)/50)
 return restore(h[0],b,min(tv(h[0]),tv(b)))
def scale(y,raw,factor):
 if len(y)<=51 or factor==0:return y
 delta=y-smooth(y,'tri',5)
 u=y+factor*delta
 if factor>0:return restore(raw,u,np.clip(tv(u),tv(y),tv(raw)))
 return restore(raw,u,min(tv(y),tv(u)))


@lru_cache(1)
def frozen():
 cfg=json.loads((BASE/'config.json').read_text())
 b=(BASE/'models.json').read_bytes()
 if hashlib.sha256(b).hexdigest()!=cfg['weights']:raise ValueError('参数校验失败')
 return cfg,json.loads(b)
def profile(h,km):
 cfg,models=frozen()
 a=baseline(h,km)
 y=candidate(h,a,residual(h,models),*cfg['params'])
 q=[scale(y,h[0],f) for f in cfg['factors']]
 if np.max(np.diff([tv(h[0])]+list(map(tv,q))))>1.e-6:raise ValueError('尺度错误')
 if not np.isfinite(q).all() or np.max(abs(np.array(q)[:,[0,-1]]-h[0,[0,-1]]))>1e-6:raise ValueError('端点错误')
 return q
~~~~~

## 早期/JAXA单源-02/fetch.py

原文 SHA-256 408aac504d511547ec83fff8bebf573e5c0d21fa164b71cd50130e9c57c62a66

~~~~~python
from freeze import *
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import requests,threading,io
endpoint='https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json'
src=P('ign')

local=threading.local()
def task(arg):
 k,i,p=arg;name=src/(k+'_'+str(i)+'.json')
 make=lambda z:'|'.join('%.7f'%v for v in z)
 m=dict(lon=make(p[:,0]),lat=make(p[:,1]),resource='ign_rge_alti_wld',measures='true',zonly='false')
 if not name.exists():
  if not hasattr(local,'ss'):local.ss=requests.Session()
  for trial in range(4):
   try:
    time.sleep(.4)
    r=local.ss.get(endpoint,params=m,timeout=40);r.raise_for_status()
    obj=r.json()
    assert len(obj['elevations'])==len(p)
    name.write_bytes(r.content);break
   except Exception as e:
    if trial==3:print('failed',name,type(e).__name__,flush=True);return None
    time.sleep(3+trial**2)
 return dict(index=k,start=i,n=len(p),path=name.as_posix(),source=endpoint,product=m['resource'],utc=datetime.fromtimestamp(name.stat().st_mtime,timezone.utc).isoformat(),sha256=sha(name))

def needed(p):return set(map(tuple,np.floor(p/.04).astype(int)))
def url(key):
 x,y=np.array(key)*.04
 return f'<source-url>
def read_tile(b):
 with Image.open(io.BytesIO(b)) as im:
  t=im.tag_v2;dx,dy,_=t[33550];x,y=t[33922][3:5]
  assert abs(dx-.000045)<1e-6 and abs(dy-.000045)<1e-6
  return x,y,dx,dy,np.array(im).astype(float)

def fetch(key):
 f=P('mdt')/('%d_%d.tif'%key);u=url(key)
 if not hasattr(local,'session'):local.session=requests.Session()
 for i in range(4):
  try:
   if not f.exists():
    r=local.session.get(u,timeout=(10,60));r.raise_for_status()
    x,y,dx,dy,a=read_tile(r.content);f.write_bytes(r.content)
   x,y,dx,dy,a=read_tile(f.read_bytes());assert np.allclose([x,y],np.array(key)*.04+[-.0002,.0402],rtol=0,atol=1e-6)
   return dict(i=key[0],j=key[1],file=f.as_posix(),url=u,sha256=sha(f),utc=f.stat().st_mtime)
  except Exception as e:
   print(key,type(e).__name__,str(e)[:45],flush=True);time.sleep(2**i)

def work():
 check('fit_lock.json');check('lock.json')
 jobs=[];tiles=set()
 for group,k,p in routes():
  if group=='FR':jobs.extend((k,i,p[i:i+190]) for i in range(0,len(p),190))
  else:tiles.update(needed(p))
 prior={(int(r['i']),int(r['j'])):r for r in read(stage(10)/'mdt.csv')}
 extra=sorted(tiles-prior.keys());print('FR',len(jobs),'ES',len(extra),'reuse',len(tiles)-len(extra),flush=True)
 if 'preview' in sys.argv:return
 src.mkdir(exist_ok=True);P('mdt').mkdir(exist_ok=True)
 with ThreadPoolExecutor(5) as fr, ThreadPoolExecutor(3) as es:
  m=es.map(fetch,extra);log=[r for r in fr.map(task,jobs) if r]
  if log:save('ign.csv',log)
  print('FR',len(log),flush=True)
  meta=[r for r in m if r]
  for key in sorted(tiles&prior.keys()):
   r=prior[key];meta.append(dict(r,file='../离线验证-10/'+r['file']))
  if meta:save('mdt.csv',meta)
  print('ES',len(meta),len(tiles),flush=True)
  assert len(meta)==len(tiles) and len(log)==len(jobs)
if __name__=='__main__':work()
~~~~~

## 早期/JAXA单源-02/fit.py

原文 SHA-256 7fae03c980a6f00c24cf413f71b7ce017abbf3e1b80cd81d98f9ace3e4f39b01

~~~~~python
from engine import *
from scipy.optimize import minimize
def fit(records,seed=402,dim=12,iters=120,size=22000):
 x=[];target=[];pos=[];prior=[];offset=0
 rng=np.random.default_rng(seed)
 for key,h,km,z,g in records:
  a=h[0];t=smooth(z,'tri',9)[::2]-a;d=len(t)
  x.append(features(h));target.append(t)
  # Train differences and ground level, both with robust loss.
  for s in [0,2,6,15,25,50]:
   i=np.arange(d-s);valid=np.isfinite(t[i]+t[i+s]);i=i[valid]
   pos.append(np.array([i+offset,i+offset+s]).T)
   prior.extend([1/(d+500)]*len(i))
  offset+=d
 X=np.vstack(x);Y=np.hstack(target)
 u=X.mean(0);s=X.std(0)+1e-4
 X=np.column_stack([np.clip((X-u)/s,-5,5),np.ones(len(X))])
 pairs=np.vstack(pos);prior=np.array(prior)
 L,R=pairs[rng.choice(len(pairs),size=size,replace=False,p=prior/prior.sum())].T
 Q,index=np.unique(np.r_[L,R],return_inverse=True);a,b=np.split(index,2)
 Z=X[Q];y=Y[Q];diff=(a!=b).astype(float)
 def loss(p):
  w=p[:-dim].reshape(-1,dim);v=p[-dim:]
  h=np.tanh(Z@w);e=h@v-y
  d=e[a]-e[b]*diff;norm=np.hypot(d,1.5)
  g=d/norm
  r=np.bincount(a,g,minlength=len(Q))-np.bincount(b,g*diff,minlength=len(Q))
  dw=Z.T@((1-h*h)*r[:,None]*v)
  return norm.mean()+.0002*(p@p),np.r_[dw.ravel(),r@h]/len(d)+.0004*p
 p=rng.normal(size=(X.shape[1]+1,dim))*.07;p[-2]=.3;p[-1]=-1.
 result=minimize(loss,p.ravel(),method='L-BFGS-B',jac=True,options={'maxiter':iters,'maxcor':8})
 print('fit',result.fun,result.nit,flush=True)
 p=result.x
 return dict(mu=u.tolist(),std=s.tolist(),w=p[:-dim].reshape(-1,dim).tolist(),v=p[-dim:].tolist())
~~~~~

## 早期/JAXA单源-02/fix_path.py

原文 SHA-256 63d2d24fcbf34ac3a398da8a20467f58569b865955f637bcc38bd7e2ce168b9d

~~~~~python
from freeze import *
if __name__=='__main__':
 assert not P('lock.json').exists()
 a=load('original_lock.json')
 assert sha('before.py')==a['hashes']['comparator.py']
 assert P('before.py').read_text().replace("f.stem.split('_')","P(f.stem).stem.split('_')").strip()==P('comparator.py').read_text().strip()
 assert all(sha(n)==h for n,h in a['hashes'].items() if n!='comparator.py')
 dump('fit_lock.json',dict(utc=time.time(),hashes={n:sha(n) for n in list(a['hashes'])+['before.py','original_lock.json','fix_path.py']}))
 pre()
~~~~~

## 早期/JAXA单源-02/freeze.py

原文 SHA-256 266b64c0a7533a86b7023e0d9b3d1bdd6aeaae45fc384745fa4788a8838549eb

~~~~~python
from study import *
from engine import field,profile
import time
def check(file):
 for k,h in load(file)['hashes'].items():assert sha(k)==h,k
def seal(file,names):
 with open(file,'x',encoding='utf8') as f:json.dump(dict(utc=time.time(),hashes={n:sha(n) for n in names}),f,indent=1,ensure_ascii=False)
def routes():
 yield from (('FR',k,p) for k,p in np.load('holdout.npz').items())
 yield from (('ES',k,p) for k,p in np.load('spain.npz').items())
def lock():
 validate();assert not P('fit_lock.json').exists()
 co=np.load(W/'清单'/'coords.npz');sp={}
 for k in ['240','242','244','245','314','316','337','338']:
  xy=co[k];d=dist(xy);t=np.linspace(0,d[-1],round(d[-1]/20)*2+1)
  sp[k]=np.array([np.interp(t,d,v) for v in xy.T]).T
 np.savez_compressed('spain.npz',**sp)
 seal('fit_lock.json','试验设计.md study.py select_new.py train.py engine.py fit.py tune.py freeze.py comparator.py config.json models.json search.csv scales.csv development.csv development.npz holdout.csv holdout.npz spain.npz'.split())
def predict():
 check('fit_lock.json')
 from comparator import nsample,used
 v={};log=[]
 for source in ['JAXA','NASA']:
  for group,k,p in routes():
   km=dist(p)[-1]/1000;rec=dict(source=source,group=group,key=k,km=km)
   try:h,missing=field(p[::2]) if source=='JAXA' else field(p[::2],nsample,(0,0))
   except MissingData:
    log.append(dict(**rec,missing_ring='',status='NoData'));continue
   u,y,w=profile(h,km);a,b,_=jaxa.alternatives(h[:5],km)
   for method,val in zip(['base','prior','main','s40','s120'],[a,b,y,u,w]):v[source+'_'+k+'_'+method]=val
   log.append(dict(**rec,missing_ring=missing,status='OK'))
 return v,log,list(used.values())
def pre():
 assert not any(P(f).exists() for f in ['ign','mdt','lock.json'])
 v,log,m=predict();save('coverage.csv',log);save('nasa_files.csv',m)
 print(len(v),[r for r in log if r['status']!='OK'])
 np.savez_compressed('predicted.npz',**v)
 seal('lock.json',['fit_lock.json','predicted.npz','coverage.csv','nasa_files.csv'])
if __name__=='__main__':
 if not P('fit_lock.json').exists():lock()
 pre()
~~~~~

## 早期/JAXA单源-02/profile_cli.py

原文 SHA-256 fc2274347c03dc89fe68d7d1a9d2cebc045cea11b550fd1b8cabf2b3a142a31b

~~~~~python
"""Offline AW3D30 candidate, with a separate NASAdem validation mode."""
from engine import *
import argparse,csv
VERSION='1.1.0'
def run(lines,mode='main',source='JAXA'):
 if mode not in ('main','baseline','40','120') or source not in ('JAXA','NASA'):raise ValueError('无效模式')
 if source=='NASA':
  from comparator import nsample
 result=[];log=[];km=up=down=0.
 for i,line in enumerate(lines):
  p=grid(line,20);length=dist(line)[-1]/1000
  h,missing=field(p,sample) if source=='JAXA' else field(p,nsample,(0,0))
  z=baseline(h,length) if mode=='baseline' else profile(h,length)[('40','main','120').index(mode)]
  steps=np.r_[0,np.diff(z)];u=np.maximum(0,steps).cumsum();d=np.maximum(0,-steps).cumsum()
  if abs(u[-1]-d[-1]-(h[0,-1]-h[0,0]))>1e-6 or not np.isfinite(z).all():raise ValueError('高程剖面不一致')
  for j,(lon,lat) in enumerate(p):
   result.append(dict(segment=i,km=km+length*j/(len(p)-1),lon=lon,lat=lat,dem_m=h[0,j],profile_m=z[j],up_m=up+u[j],down_m=down+d[j]))
  log.append(dict(segment=i,samples=len(z),missing_ring=missing,up_m=u[-1],down_m=d[-1],net_m=z[-1]-z[0]))
  up+=u[-1];down+=d[-1];km+=length
 return dict(version=VERSION,source=source,mode=mode,km=km,up_m=up,down_m=down,segments=log),result
def run_file(path,mode='main',source='JAXA'):return run(segments(path),mode,source)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('gpx',type=Path)
 ap.add_argument('--mode',choices=['main','baseline','40','120'],default='main')
 ap.add_argument('--csv',type=Path);ap.add_argument('--source',choices=['JAXA','NASA'],default='JAXA')
 args=ap.parse_args()
 try:
  r,p=run_file(args.gpx,args.mode,args.source)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(p[0]));w.writeheader();w.writerows(p)
  print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,OSError,TypeError,ET.XMLSyntaxError) as exc:ap.error(str(exc))
~~~~~

## 早期/JAXA单源-02/recheck.py

原文 SHA-256 4ddfad99f9d9eb2ac0ead915a48aa672418bddf998401811b509798f705e5128

~~~~~python
from comparator import nsample,used
from study import *
from engine import field,profile
from freeze import check
def replay():
 check('fit_lock.json');check('lock.json')
 co=np.load(W/'清单'/'coords.npz')
 results=[]
 for source in ['NASA','JAXA']:
  for r in rows:
   xy=co[r['index']];p=grid(xy,20);km=dist(xy)[-1]/1000
   info=dict(id=r['id'],key=r['index'],region=r['region'],family=r['family'],source=source,km=km)
   vals={str(span)+suffix:'' for span in ['base','40','80','120'] for suffix in ['up','down']}
   try:h,m=field(p,nsample,(0,0)) if source=='NASA' else field(p)
   except MissingData:
    results.append(dict(**info,status='NoData',missing_ring='',**vals));continue
   for span,y in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
    vals[span+'up'],vals[span+'down']=pair(y,tv(y))
   results.append(dict(**info,status='OK',missing_ring=m,**vals))
  print(source,len(results),flush=True)
 save('replay.csv',results);save('nasa_replay.csv',list(used.values()))
def historic():
 db={(r['id'],r['source']):r for r in read('replay.csv') if r['status']=='OK'}
 evidence=[];summary=[]
 for r in read(J/'full_routes.csv'):
  if r['role']!='未用于本次训练' or r['span']=='0':continue
  if not all((r['key'],s) in db for s in ['JAXA','NASA']):continue
  for s in ['JAXA','NASA']:
   v=db[r['key'],s]
   for m,k in [('base','base'),('main','80'),('matched',r['span'])]:
    up,down=[float(v[k+d])-float(r[d]) for d in ['up','down']]
    evidence.append(dict(id=r['key'],ref=r['source'],span=r['span'],source=s,method=m,up_error=up,down_error=down,worst=max(abs(up),abs(down))))
 for span in ['40','80','120']:
  for src in ['JAXA','NASA']:
   for m in ['base','main','matched']:
    a=[r for r in evidence if r['span']==span and r['source']==src and r['method']==m]
    summary.append(dict(span=span,source=src,method=m,n=len(a),error=np.mean([r['worst'] for r in a]),bias=np.mean([(r['up_error']+r['down_error'])/2 for r in a])))
 save('history.csv',evidence);save('history_summary.csv',summary)
if __name__=='__main__':replay();historic()
~~~~~

## 早期/JAXA单源-02/score.py

原文 SHA-256 785c0dfbce0cabf000b3ca9a611b166f9ce8fa93f7ca86cf39a39e0ad39ce9ec

~~~~~python
from freeze import *
from fetch import read_tile,needed
from datetime import datetime
def refs():
 check('fit_lock.json');check('lock.json')
 t=load('lock.json')['utc'];tiles={};meta=read('ign.csv')
 for r in read('mdt.csv'):
  f=P(r['file']);f=W/P(*f.parts[1:]) if f.parts[0]=='..' else f;assert sha(f)==r['sha256']
  if f.parts[0]=='mdt':assert float(r['utc'])>t
  key=int(r['i']),int(r['j']);x,y,dx,dy,a=read_tile(f.read_bytes())
  assert np.allclose([x,y],np.array(key)*.04+[-.0002,.0402],rtol=0,atol=1e-6)
  a[(a<=-500)|(a>=8000)]=np.nan;tiles[key]=(x,y,dx,dy,a)
 for group,k,p in routes():
  if group=='FR':
   arr=[]
   for r in meta:
    if r['index']!=k:continue
    assert len(arr)==int(r['start']) and sha(r['path'])==r['sha256']
    assert datetime.fromisoformat(r['utc']).timestamp()>t
    a=load(r['path'])['elevations'];assert len(a)==int(r['n'])
    for u in a:
     assert max(abs(p[len(arr)]-[u['lon'],u['lat']]))<1e-6
     arr.append(u['z'] if u.get('measures') and u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
   z=np.array(arr)
  else:
   z=np.full(len(p),np.nan)
   for key in needed(p):
    if key not in tiles:continue
    x,y,dx,dy,a=tiles[key];m=(np.floor(p/.04).astype(int)==key).all(1)
    u=(p[m,0]-x)/dx-.5;v=(y-p[m,1])/dy-.5
    i=np.floor(u).astype(int);j=np.floor(v).astype(int)
    assert min(i)>=0 and min(j)>=0 and max(i)+1<a.shape[1] and max(j)+1<a.shape[0]
    z[m]=sum(a[j+b,i+c]*(1-abs(u-i-c))*(1-abs(v-j-b)) for b in [0,1] for c in [0,1])
  assert len(z)==len(p)
  yield group,k,z
sources=['JAXA','NASA']
def evaluate(db):
 results=[];refout=[]
 for group,k,z in refs():
  nmiss=int(sum(~np.isfinite(z)))
  for span in [0,40,80,120]:
   ref=smooth(z,'tri',1+span//10);u,d=pair(ref,tv(ref)) if nmiss==0 else ('','')
   refout.append(dict(group=group,key=k,span=span,up=u,down=d,void=nmiss,samples=len(z)))
   if not span:continue
   for s in sources:
    for m in ['base','prior','main','matched']:
     tag=m if m!='matched' else {40:'s40',80:'main',120:'s120'}[span]
     if s+'_'+k+'_'+tag not in db:continue
     y=db[s+'_'+k+'_'+tag];a,b=pair(y,tv(y))
     result=measure(z,y,n=1+span//10)
     results.append(dict(group=group,key=k,span=span,source=s,method=m,up=a,down=b,up_error=a-u if not nmiss else '',down_error=b-d if not nmiss else '',**result))
 return results,refout
def summaries(results):
 for group in ['FR','ES']:
  for span in [40,80,120]:
   raw=[r for r in results if r['group']==group and r['span']==span and r['valid']>=.9*r['n']]
   common=set.intersection(*[{r['key'] for r in raw if r['source']==s} for s in sources])
   if not common:continue
   def get(s,m):return sorted([r for r in raw if r['key'] in common and r['source']==s and r['method']==m],key=lambda r:r['key'])
   def err(v):return np.array([r['mae'] for r in v])
   for s in sources:
    for m in ['base','prior','main','matched']:
     a=get(s,m);e=err(a);b=err(get(s,'base'));d=e-b
     lo,hi=np.percentile(np.random.default_rng(243).choice(d,size=(10000,len(d))).mean(1),[2.5,97.5])
     rel=e-err(get('JAXA',m));cl,ch=np.percentile(np.random.default_rng(243).choice(rel,size=(10000,len(rel))).mean(1),[2.5,97.5])
     full=[r for r in a if np.isfinite(r['route'])]
     yield dict(group=group,span=span,source=s,method=m,n=len(a),mae=e.mean(),gain_pct=100*(1-e.mean()/b.mean()),lo=lo,hi=hi,wins=sum(d<0),versus_J=rel.mean(),vs_J_low=cl,vs_J_high=ch,full=len(full),route=np.mean([r['route'] for r in full]) if full else '',**{f:sum(r[f] for r in full) for f in ['true','predicted','hits','short','short_hits']})
if __name__=='__main__':
 results,refout=evaluate(np.load('predicted.npz'))
 save('scores.csv',results);save('reference.csv',refout);save('summary.csv',list(summaries(results)))
 print('incomplete',[(r['key'],r['void']) for r in refout if r['span']==80 and r['void']])
~~~~~

## 早期/JAXA单源-02/select_new.py

原文 SHA-256 dba4543551391fec58e816869911b41c27951076093594f1586938c2679c1b43

~~~~~python
from study import *
from scipy.spatial import cKDTree
from collections import defaultdict
def xyz(p):
 u,v=np.deg2rad(p.T)
 return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
def select():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for file in ['new_sections.npz','reserved.npz']:
  db0=np.load(P2/file);past.extend(db0[k] for k in db0.files)
 for f in ['new.npz','confirm.npz']:
  db1=np.load(P3/f);past.extend(db1[k] for k in db1.files)
 for f in [J/'holdout.npz',P('development.npz')]:
  db=np.load(f);past.extend(db[k] for k in db.files if f.parent==J or k.endswith('_p'))
 past.extend(co[k] for k in ['168','169'])
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(425,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):

   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('holdout.csv',picks);np.savez('holdout.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/JAXA单源-02/stability.py

原文 SHA-256 adb06503463292a1a4a1954353d5f105549d4bac1b3beb1343e2a4a2e6015752

~~~~~python
from study import *
from engine import field,profile
from concurrent.futures import ProcessPoolExecutor
def cases(xy):
 p=grid(xy,20)
 def normal(sc):
  t=np.gradient(p,axis=0)*sc
  return np.column_stack([-t[:,1],t[:,0]])/np.maximum(1e-9,np.linalg.norm(t,axis=1)[:,None])/sc
 n=normal(np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195)
 w=normal(np.array([np.cos(np.deg2rad(p[:,1].mean())),1])*111195)
 return [p]+[grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+w*(3*np.sin(dist(p)*2*np.pi/300))[:,None]]+[grid(grid(xy,i),20) for i in (10,20)]
def chunk(n):
 co=np.load(W/'清单'/'coords.npz');out=[]
 for r in rows[n::3]:
  xy=co[r['index']];p=cases(xy)
  lengths=[dist(xy)[-1]/1000]*4+[dist(u)[-1]/1000 for u in p[4:7]]+[dist(grid(xy,i))[-1]/1000 for i in (10,20)]
  h=np.split(field(np.vstack(p))[0],np.cumsum(list(map(len,p)))[:-1],axis=1)
  for j,(v,km) in enumerate(zip(h,lengths)):
   a=baseline(v,km);u,b,c=profile(v,km)
   q=np.array([pair(y,tv(y)) for y in [a,b]])
   if j==0:
    ref=q;rev=profile(v[:,::-1],km)[1]
    assert max(abs(rev[::-1]-b))<1e-5
   w=estimate_profile(v[0],km)['weights']
   assert abs(tv(b)-q[1].sum())<1e-5 and max(abs(b[[0,-1]]-v[0,[0,-1]]))<1e-6
   out.append(dict(id=r['id'],case=j,up40=pair(u,tv(u))[0],up120=pair(c,tv(c))[0],up=q[1,0],down=q[1,1],baseline=q[0,0],drift=max(abs(q[1]-ref[1])),old_drift=max(abs(q[0]-ref[0])),w7=w[0],w21=w[2]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:out=[r for a in ex.map(chunk,range(3)) for r in a]
 assert len(out)==4932
 save('stress.csv',out);log=[]
 for name in ['old_drift','drift']:
  for label,cols in [('phase',[1,2,3]),('lateral',[4,5,6]),('density',[7,8])]:
   z=np.array([r[name] for r in out]).reshape(548,9)[:,cols].max(1)
   log.append(dict(method=name,scenario=label,p90=np.percentile(z,90),maximum=max(z),worst=out[np.argmax(z)*9]['id']))
 save('sensitivity.csv',log)
~~~~~

## 早期/JAXA单源-02/study.py

原文 SHA-256 105560d657136b39f372fd4554557d16e30b896d382ddd4292fa4d7ac5a30596

~~~~~python
from pathlib import Path as P
import sys,os
HERE=P(__file__).resolve().parent
J=(HERE.parent if HERE.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源'
sys.path.insert(0,str(J))
from evaluate import *
import jaxa
def validate():
 for file,h in load(J/'manifest.json').items():assert sha(J/file)==h,file
def summarize():
 v=read(J/'full_routes.csv');out=[]
 for span in [0,40,80,120]:
  a=[x for x in v if x['role']=='未用于本次训练' and x['span']==str(span)]
  for m in ['baseline','terrain']:
   d=np.array([[float(x[m+'_'+k+'_error']) for k in ['up','down']] for x in a])
   out.append(dict(span=span,method=m,n=len(a),signed=d.mean(),low=sum(d.mean(1)<0),mae=abs(d).max(1).mean(),net=abs(d[:,0]-d[:,1]).mean()/2,variation=abs(d.mean(1)).mean()))
 save('scale_cause.csv',out)
def sample_set():
 validate();summarize();data={};meta=[]
 for k,p,km,z,g in prior():
  data[k+'_p']=p;data[k+'_z']=z
  meta.append(dict(key=k,km=km,group=g,train=int(g not in ['dev','US','alpine','road'])))
 # Earlier spatially separate French test segments are development data this round.
 for npz,mfile,folder,fname in [('new.npz','new.csv','ign','ign.csv'),('confirm.npz','confirm.csv','follow','follow.csv')]:
  db=np.load(P3/npz);files=read(P3/fname)
  for r in read(P3/mfile):
   k=r['key'];name=folder+'_'+k;arr=[]
   for f in files:
    if f['index']!=k:continue
    assert sha(P3/f['path'])==f['sha256'] and int(f['start'])==len(arr)
    for u in load(P3/f['path'])['elevations']:
     arr.append(u['z'] if u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
   assert len(arr)==len(db[k]);data[name+'_z']=np.array(arr);data[name+'_p']=db[k][::2]
   meta.append(dict(key=name,km=float(r['km']),group=folder,train=1))
 save('development.csv',meta);np.savez_compressed('development.npz',**data)
 print('profiles',len(meta))
if __name__=='__main__':sample_set()
~~~~~

## 早期/JAXA单源-02/table.py

原文 SHA-256 bba9a675ff582cdc5866c53a1e7ee16832b7967af0df20d04ed8dd30c6973aa7

~~~~~python
from study import *
def run():
 v=read('scores.csv')
 rec={r['index']:r for r in rows}
 rec.update({'L'+r['index']:r for r in read(stage(1)/'timing_plus.csv')})
 refs={r['key']:r for r in read('reference.csv') if r['span']=='80'}
 km={r['key']:float(r['km']) for r in read('coverage.csv')}
 out=[]
 for k,r in refs.items():
  a=rec[k];entry=dict(范围='法国新段' if r['group']=='FR' else '西班牙全程',编号=k,赛事=a['event'],样段公里=round(km[k],3),参考升=round(float(r['up']),2),参考降=round(float(r['down']),2))
  for s in ['JAXA','NASA']:
   b=next(q for q in v if q['key']==k and q['source']==s and q['span']=='80' and q['method']=='main')
   for name,n in [('升','up'),('降','down'),('升偏差','up_error'),('降偏差','down_error'),('分块误差','mae'),('全段误差','route')]:entry[s+name]=round(float(b[n]),3)
  out.append(entry)
 save('两源独立验证.csv',out)
 v=read('replay.csv');out=[]
 for r in rows:
  entry=dict(编号=r['id'],地区=r['region'],赛事=r['event'],公里=r['km'])
  for s in ['JAXA','NASA']:
   b=next(q for q in v if q['id']==r['id'] and q['source']==s)
   for name,n in [('升','80up'),('降','80down')]:entry[s+name]=round(float(b[n]),2)
  out.append(entry)
 save('主样本两源独立结果.csv',out)
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-02/test_profile.py

原文 SHA-256 e67609760f0319f51b481ab7d2aaed93c4cdc7fdbc8305412d2692fd8a5e45ef

~~~~~python
import unittest,sys
from unittest.mock import patch
import profile_cli as j
from single import np,ROOT,HOME
class Tests(unittest.TestCase):
 def setUp(self):
  self.xy=np.column_stack([np.linspace(0,.12,300),np.zeros(300)])
 def test_flat_and_monotone(self):
  for speed in [0,200,-200,2000]:
   with patch('profile_cli.sample',side_effect=lambda p:speed*p[:,0]-40):
    r,pts=j.run([self.xy,self.xy])
    self.assertAlmostEqual(r['up_m']+r['down_m'],.24*abs(speed),places=5)
 def test_reverse(self):
  with patch('profile_cli.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   r,a=j.run([self.xy]);q,b=j.run([self.xy[::-1]])
   self.assertAlmostEqual(r['up_m'],q['down_m'],places=6)
   np.testing.assert_allclose([u['profile_m'] for u in a],[u['profile_m'] for u in b[::-1]],rtol=0,atol=1.e-5)
 def test_missing(self):
  with patch('profile_cli.sample',side_effect=lambda p:np.full(len(p),np.nan)):
   with self.assertRaises(j.MissingData):j.run([self.xy])
  with patch('profile_cli.sample',side_effect=lambda p:np.where(abs(p[:,1])<.00008,5,np.nan)):
   r,_=j.run([self.xy])
   self.assertGreater(r['segments'][0]['missing_ring'],0)
 def test_gpx(self):
  def result(h):
   doc=j.ET.fromstring(('<gpx><trk><trkseg>'+''.join(f'<trkpt lat="0" lon="{i/500}"><ele>{i*h}</ele></trkpt>' for i in range(30))+'</trkseg></trk></gpx>').encode())
   with patch.object(j.ET,'parse',return_value=doc),patch('profile_cli.sample',side_effect=lambda p:np.sin(320*p[:,0])):
    return j.run_file('unused')
  self.assertEqual(result(123),result(-50))
 def test_only_jaxa(self):
  self.assertTrue(all('aw3d30-v3.2' in m['file'] for m in j.manifest.values()))
  self.assertEqual([len(m['mu']) for m in j.frozen()[1]],[42]*3)
  self.assertFalse(any(k in sys.modules for k in ('elevation','elevation11','phase','engine3','requests')))
  r,p=j.run_file(ROOT/'官方原版'/'mount-yun_100k-2026.gpx')
  self.assertEqual(r['source'],'JAXA')
  self.assertAlmostEqual(r['up_m'],4432.718509,places=4)
 def test_short(self):
  with patch('profile_cli.sample',side_effect=lambda p:p[:,0]*130):
   a,_=j.run([self.xy[:2]]);b,_=j.run([self.xy[:2]],'baseline')
   self.assertEqual(a['up_m'],b['up_m'])

 def test_independent(self):
  gpx=ROOT/'官方原版'/'mount-yun_100k-2026.gpx'
  with patch('single.tile',side_effect=AssertionError):
   r,p=j.run_file(gpx,source='NASA')
   self.assertAlmostEqual(r['up_m'],4480.072831,places=4)
  with patch('comparator.ntile',side_effect=AssertionError):
   r,p=j.run_file(gpx)
   self.assertAlmostEqual(r['up_m'],4432.718509,places=4)
 def test_scales(self):
  with patch('profile_cli.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   vals=[]
   for m in ['40','main','120']:
    r,a=j.run([self.xy],m);q,b=j.run([self.xy[::-1]],m)
    self.assertAlmostEqual(q['down_m'],r['up_m'],places=5)
    vals.append(r['up_m'])
   self.assertTrue(all(np.diff(vals)<=1e-6))
 def test_gaps(self):
  with patch('profile_cli.sample',side_effect=lambda p:p[:,0]*200):
   r,_=j.run([self.xy,self.xy+[1,0]])
   self.assertAlmostEqual(r['up_m'],48,places=5)
 def test_node_registration(self):
  import comparator as c
  a=np.zeros((3601,3601),dtype='int16');a[3600,0]=20;a[3599,1]=12
  with patch.object(c,'ntile',return_value=(a,-32768)):
   np.testing.assert_allclose(c.nsample(np.array([[0,0],[.5,.5],[1,1]])/3600),[20,8,12])
if __name__=='__main__':unittest.main()
~~~~~

## 早期/JAXA单源-02/train.py

原文 SHA-256 d7bc3ea9ce6441b030dcbd4a1002fffb4f5d43ce5cae2a6c77d7d34f74decaff

~~~~~python
from study import *
from fit import fit
from engine import field
if __name__=='__main__':
 data=np.load('development.npz');train=[];dev={}
 for r in read('development.csv'):
  k=r['key'];p=data[k+'_p'];z=data[k+'_z'];h,m=field(p)
  assert len(z)==2*len(p)-1 and np.array_equal(h[:5],terrain(p)[0])
  if r['train']=='1':train.append((k,h,float(r['km']),z,r['group']))
  else:dev[k]=h
 print('fit,dev',len(train),len(dev),flush=True)
 np.savez_compressed('dev.npz',**dev)
 dump('models.json',[fit(train,seed=s,dim=18,iters=160,size=44000) for s in [927,3012,4451]])
~~~~~

## 早期/JAXA单源-02/tune.py

原文 SHA-256 f6cf38a6a91770a124bb6efbd1755866db2b487fc4da3e5daa03dbebcd849cf8

~~~~~python
from study import *
from engine import candidate,residual,scale
from itertools import product
def err(ref,y):
 d=abs(parts(y)-ref).max(1)
 return np.nanmean(d)
if __name__=='__main__':
 from collections import defaultdict
 models=load('models.json');dev=np.load('dev.npz');data=np.load('development.npz')
 scores=defaultdict(list);records=[]
 for r in read('development.csv'):
  if r['train']=='1':continue
  k=r['key'];h=dev[k];km=float(r['km']);z=data[k+'_z']
  refs=[parts(smooth(z,'tri',n),50) for n in [5,9,13]]
  a,b,_=jaxa.alternatives(h[:5],km);d=residual(h,models)
  records.append((h,a,d,refs))
  for params in ['baseline','previous']+list(product([.7,1.,1.3,1.6,2.],[.4,.7,1.],[0,.5,1.,1.5])):
   y=a if params=='baseline' else b if params=='previous' else candidate(h,a,d,*params)
   scores[params].append([err(u,y) for u in refs])
 summary=[]
 for k,v in scores.items():
  x=np.nanmean(v,0);summary.append(dict(name=k,e40=x[0],e80=x[1],e120=x[2]))
 summary.sort(key=lambda r:r['e80'])
 save('search.csv',summary);print(summary[:2], [r for r in summary if isinstance(r['name'],str)])
 pars=next(r['name'] for r in summary if not isinstance(r['name'],str))
 data=[(h[0],candidate(h,a,d,*pars),refs) for h,a,d,refs in records]
 diag=[];factors=[0.,0.,0.]
 for i in [0,2]:
  for f in np.arange(0,1.51 if i==0 else 1.01,.1):
   w=round(float(f if i==0 else -f),1)
   diag.append(dict(span=[40,80,120][i],factor=w,mae=np.nanmean([err(refs[i],scale(y,j,w)) for j,y,refs in data])))
  factors[i]=min([r for r in diag if r['span']==[40,80,120][i]],key=lambda r:r['mae'])['factor']
 save('scales.csv',diag);print(pars,factors)
 dump('config.json',dict(params=pars,factors=factors,weights=sha('models.json')))
~~~~~

## 早期/JAXA单源-02/verify.py

原文 SHA-256 6393a9fb5ec6615ad3c764eeb9239b09fd7be92809c764a2c99b9dbb08a58282

~~~~~python
from score import *
def verify():
 os.chdir(HERE)
 if P('manifest.json').exists():check_manifest()
 validate();check('fit_lock.json');check('lock.json')
 original=load('original_lock.json')
 assert original['utc']<=load('fit_lock.json')['utc']<=load('lock.json')['utc']
 for f,h in original['hashes'].items():assert sha('before.py' if f=='comparator.py' else f)==h
 v,log,m=predict();db=np.load('predicted.npz')
 assert set(v)==set(db.files) and len(v)==370 and all(np.allclose(v[k],db[k],rtol=0,atol=1e-6) for k in v)
 assert all(r['status']=='OK' for r in log)
 results,refout=evaluate(db)
 def same(file,rows):
  old=read(file)
  assert len(old)==len(rows)
  for a,b in zip(old,rows):
   for k,val in b.items():
    if a[k]!=str(val):assert np.isclose(float(a[k]),float(val),equal_nan=True,rtol=0,atol=1e-6),(k,a[k],val)
 same('scores.csv',results);same('reference.csv',refout);same('summary.csv',list(summaries(results)))
 db2=read('replay.csv');s=read('stress.csv')
 assert len(s)==548*9 and len(db2)==1096
 j={r['id']:r for r in db2 if r['source']=='JAXA'}
 for r in s[::9]:
  assert r['case']=='0' and abs(float(r['up'])-float(j[r['id']]['80up']))<1e-6
 for r in db2:
  assert r['status']=='OK'
  for d in ['up','down']:assert max(np.diff([float(r[str(span)+d]) for span in [40,80,120]]))<1e-6
 for r in read('nasa_replay.csv'):assert sha(ROOT/r['path'])==r['sha256']
 for r in read('官方测绘复核.csv'):assert sha(ROOT/r['文件'])==r['sha256']
 print('PASS',len(log),'runs',len(v),'profiles',len(results),'scores',len(db2),'replays',len(s),'perturbation cases')
def check_manifest():
 for name,h in load('manifest.json').items():assert sha(name)==h,name
if __name__=='__main__':verify()
~~~~~

## 早期/JAXA单源-03/assess.py

原文 SHA-256 c4dbf0fe957b4475bb9091ec28fe183e0dc9b55f9c9a0d6dac8d206f027d1a12

~~~~~python
from ign3 import *
def score():
 v=np.load('predicted.npz')
 a=[];rec=[];names={r['key']:r['event'] for r in read('holdout.csv')}
 for k,z in ref():
  for span in [40,80,120]:
   n=span//10+1;zz=smooth(z,'tri',n)
   up,down=pair(zz,tv(zz)) if np.isfinite(z).all() else ('','')
   note=dict(编号=k,赛事=names[k],参考尺度=span,参考升=up,参考降=down)
   for s in ['JAXA','NASA']:
    for m in ['base','prev','main']:
     key=s+'_'+k+'_'+m
     if key not in v:continue
     y=v[key];u,d=pair(y,tv(y));q=measure(z,y,n)
     a.append(dict(key=k,event=names[k],source=s,method=m,span=span,up=u,down=d,ref_up=up,ref_down=down,**q))
     if m=='main':
      for field,val in zip(['升','降','分块误差','全段误差'],[u,d,q['mae'],q['route']]):note[s+field]=val
   if span==80:rec.append(note)
 out=[]
 for span in [40,80,120]:
  ok=[r for r in a if r['span']==span and r['valid']>=.9*r['n']]
  common=set.intersection(*[{r['key'] for r in ok if r['source']==s} for s in ['JAXA','NASA']])
  for s in ['JAXA','NASA']:
   for m in ['base','prev','main']:
    x=sorted([r for r in ok if r['key'] in common and r['source']==s and r['method']==m],key=lambda r:r['key'])
    err=np.array([r['mae'] for r in x])
    if m=='base':b=err
    delta=np.random.default_rng(243).choice(err-b,(10000,len(x))).mean(1)
    lo,hi=np.percentile(delta,[2.5,97.5])
    out.append(dict(span=span,source=s,method=m,n=len(x),mae=err.mean(),gain=100*(1-err.mean()/b.mean()),wins=sum(err<b),low=lo,high=hi,route=np.nanmean([r['route'] for r in x]),**{field:sum(r[field] for r in x) for field in ['true','predicted','hits','short','short_hits']}))
 return a,rec,out
if __name__=='__main__':
 a,r,q=score();save('scores.csv',a);save('法国新段.csv',r);save('summary.csv',q)
 for x in q:
  if x['span']==80 or x['method']=='main':print(*[v if isinstance(v,str) else round(v,3) for v in x.values()])
~~~~~

## 早期/JAXA单源-03/choose.py

原文 SHA-256 16a846377eba5b09ea835b196b341147b9e1e908daeb8c0470216c0a4cd5a61b

~~~~~python
from lib3 import *
from scipy.spatial import cKDTree
from collections import defaultdict
def xyz(p):
 u,v=np.deg2rad(p.T)
 return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
def select():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for file in ['new_sections.npz','reserved.npz']:
  db0=np.load(P2/file);past.extend(db0[k] for k in db0.files)
 for f in ['new.npz','confirm.npz']:
  db1=np.load(P3/f);past.extend(db1[k] for k in db1.files)
 for f in [J/'holdout.npz', B/'holdout.npz', B/'spain.npz',B/'development.npz']:
  db=np.load(f);past.extend(db[k] for k in db.files if f.name!='development.npz' or k.endswith('_p'))
 past.extend(co[k] for k in ['168','169'])
 tree=cKDTree(xyz(np.vstack(past)))
 cand=defaultdict(list)
 for r in rows+[dict(r,index='L'+r['index']) for r in read(stage(1)/'timing_plus.csv')]:
  if r['region']!='法国' or float(r['km'])<6:continue
  k=r['index'];raw=co[k] if k.isdigit() else mp[k[1:]]
  if not (-5<raw[0,0]<9.7 and 42<raw[0,1]<51.2):continue
  # cut only pre-existing 10m grid subsets, no official labels or altitudes.
  p=grid(raw,10);m=tree.query(xyz(p),distance_upper_bound=150)[0]>=150
  a=np.flatnonzero(np.diff(np.r_[False,m,False]))
  for start,end in a.reshape(-1,2):
   if end-start<501:continue
   n=min(425,(end-start-1)//2);start=(start+end-1)//2-n
   cand[r['event']].append((n,k,start,p[start:start+2*n+1]))
 picks=[];db={};trees=[]
 for ev,items in sorted(cand.items(),key=lambda z:len(z[1])):
  for n,k,i,p in sorted(items,key=lambda a:(-a[0],a[1],a[2])):

   a=xyz(p)
   if any(t.query(a,distance_upper_bound=150)[0].min()<150 for t in trees):continue
   trees.append(cKDTree(a));db[k]=p
   picks.append(dict(key=k,event=ev,start_index=i,n=len(p),km=dist(p)[-1]/1000,nearest_prev=tree.query(a)[0].min()))
   break
 save('holdout.csv',picks);np.savez('holdout.npz',**db);print(len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':select()
~~~~~

## 早期/JAXA单源-03/combine.py

原文 SHA-256 26ce8c086018b2f2e39c6903d8f7905afc2f3c1d6bc869b8245b207631ada2e3

~~~~~python
from patch3 import *
def blend(h,a,c,q,weight,fine,rough):
 # Apply a small detail correction with separate response on steep and gentle terrain.
 v=c+weight*(q-c)
 s=blur(abs(np.gradient(blur(v,2.5))),7)
 t=1/(1+(s/1.8)**3)
 dt=t*fine+(1-t)*rough
 y=adjust(h,a,v,dt,1.)
 return y
def preset():
 import itertools
 from lib3 import read,save,parts
 from collections import defaultdict
 curves=np.load('curves_patch.npz');db=np.load('blocks.npz')
 scores=defaultdict(list)
 for row in read('blocks.csv'):
  if row['train']=='1':continue
  k=row['key'];a,b,c,q=curves[k][:4];h=db[k]
  z=db[k+'_z'];ref=parts(smooth(z,'tri',9),50)
  for wt in [.35,.5,.65,.8,1.]:
   v=c+wt*(q-c);s=blur(abs(np.gradient(blur(v,2.5))),7)
   t=1/(1+(s/1.8)**3)
   for l,r in itertools.product([-.35,-.15,0,.15,.3,.5],[-.2,0,.2,.35,.5,.75]):
    y=adjust(h,a,v,l*t+(1-t)*r,1.)
    d=parts(y)-ref
    scores[wt,l,r].append([np.nanmean(abs(d).max(1)),max(abs(d.sum(0))),d.mean(1).sum(),float(row['km']),row['group'] in ['FR','old']])
 out=[]
 for (wt,l,r),vals in scores.items():
  m,e,b,k,fr=np.array(vals).T;long=k>=40
  a=dict(weight=wt,fine=l,rough=r,mae=m.mean(),fr=m[fr>0].mean(),full=np.nanmean(e),long=np.nanmean(e[long]),bias=np.nanmean(b[long]))
  a['objective']=a['mae']+.004*a['full']+.001*a['long']+.0008*abs(a['bias'])
  out.append(a)
 out.sort(key=lambda x:x['objective']);save('parameter.csv',out)
 for r in out[:6]+[min(out,key=lambda x:x['mae'])]:print(*[round(x,3) for x in r.values()])
if __name__=='__main__':preset()
~~~~~

## 早期/JAXA单源-03/engine3a.py

原文 SHA-256 43a77c83708835711331edf8e8c117a218b2d84461df4a5ccf6bdded7b866460

~~~~~python
"""Independent terrain candidates. Version 1.2.0"""
from combine import *
def field(p,sampler=sample,offset=(-3,6)):
 h,missing=E.field(p,sampler,offset)
 a=patch(p,sampler,offset)
 return np.vstack([h,a]),missing
@lru_cache(None)
def weights3():
 blob=(LOCAL/'patch_models.json').read_bytes()
 cfg=json.loads((LOCAL/'choice.json').read_text())
 if hashlib.sha256(blob).hexdigest()!=cfg['sha256']:raise ValueError('模型校验失败')
 return json.loads(blob),cfg
def profile(h,km):
 models,cfg=weights3()
 a=baseline(h,km)
 if len(a)<=51:return [a,a,a]
 c=E.profile(h[:13],km)[1]
 x=features2(h);r=[]
 for m in models:
  z=np.clip((x-m['mu'])/m['sd'],-5,5)
  r.append(np.tanh(np.column_stack([z,np.ones(len(z))])@m['w'])@m['v'])
 q=blur(h[0],1.05)+blur(np.mean(r,0),.85)
 y=blend(h,a,c,q,*cfg['params'])
 v=[E.scale(y,h[0],t) for t in [1.5,0.,-.8]]
 if not np.isfinite(v).all() or np.max(np.diff([tv(h[0])]+list(map(tv,v))))>1.e-6:raise ValueError('尺度异常')
 if np.max(abs(np.array(v)[:,[0,-1]]-h[0,[0,-1]]))>1.e-6:raise ValueError('端点异常')
 return v
~~~~~

## 早期/JAXA单源-03/fit3.py

原文 SHA-256 1f0c5a13ec3fd55879a65e69e62f828d51cc50dd3d977330c0dc5a865c77e4d9

~~~~~python
from lib3 import *
from relief3 import design
from scipy.optimize import minimize
def dataset(seed):
 db=np.load('blocks.npz')
 rng=np.random.default_rng(seed);xx=[];ref=[];z0=[];pairs=[];step=0
 for r in read('blocks.csv'):
  if r['train']!='1':continue
  k=r['key'];h=db[k];z=smooth(db[k+'_z'],'tri',9)
  a=blur(h[0],1.05);n=len(a)
  count=min(n,530);start=rng.integers(n-count+1)
  sl=slice(start,start+count);t=z[2*start:2*(start+count)-1]
  xx.append(design(h)[sl]);ref.append(t[::2]);z0.append(a[sl])
  for s,skip,weight in [(3,3,.4),(10,6,.65),(25,7,1.0),(75,25,1.1),(200,80,1.2)]:
   l=np.arange(5+rng.integers(skip),count-s-5,skip);j=l+s
   bad=np.r_[0,np.cumsum(~np.isfinite(t))]
   valid=(bad[2*j+1]-bad[2*l])==0;l=l[valid];j=j[valid]
   v=np.r_[0,np.cumsum(np.nan_to_num(abs(np.diff(t))))]
   pairs.extend(zip(l+step,j+step,v[j*2]-v[l*2],np.full(len(l),weight)))
  step+=count
 X=np.vstack(xx);mu=X.mean(0);sd=X.std(0)+.0001
 X=np.column_stack([np.clip((X-mu)/sd,-5,5),np.ones(len(X))])
 return X,mu,sd,np.hstack(ref),np.hstack(z0),np.array(pairs).T
def fit(seed,beta,dim=18,iterations=150):
 X,mu,sd,ref,z0,ps=dataset(seed);l,r=ps[:2].astype(int);tvref,w=ps[2:]
 w=w/w.sum();truth=ref[r]-ref[l];n=len(X);print('training',seed,n,len(l),flush=True)
 def loss(params):
  a=params[:-dim].reshape(-1,dim);b=params[-dim:]
  u=np.tanh(X@a)
  y=z0+blur(u@b,.85)
  d=np.diff(y);v=np.r_[0,np.cumsum(abs(d))]
  net=y[r]-y[l]-truth;total=v[r]-v[l]-tvref
  e0=np.nan_to_num(y-ref)
  n1=np.hypot(net,1.4);n2=np.hypot(total,1.2);n0=np.hypot(e0,2)
  def grad(g):return np.bincount(r,g,minlength=n)-np.bincount(l,g,minlength=n)
  dv=grad(w*total/n2);dd=-np.cumsum(dv)[:-1]*np.sign(d)
  g=grad(w*net/n1)+beta*(np.r_[0,dd]-np.r_[dd,0])+.18*e0/n0/n
  g=blur(g,.85)
  da=X.T@((1-u*u)*g[:,None]*b)
  return w@(n1+beta*n2)+.18*n0.mean()+.00035*(params@params),np.r_[da.ravel(),g@u]+.0007*params
 p=np.random.default_rng(seed).normal(0,.055,(X.shape[1]+1,dim));p[-2]=.3;p[-1]=-1
 p=p.ravel();v=np.random.default_rng(42).normal(size=len(p));eps=1e-7
 assert abs((loss(p+eps*v)[0]-loss(p-eps*v)[0])/(2*eps)-loss(p)[1]@v)<1e-4
 res=minimize(loss,p,method='L-BFGS-B',jac=True,options={'maxiter':iterations,'maxcor':8})
 print(seed,res.fun,res.nit,res.message,flush=True)
 p=res.x
 return dict(mu=mu.tolist(),sd=sd.tolist(),w=p[:-dim].reshape(-1,dim).tolist(),v=p[-dim:].tolist(),beta=beta,seed=seed)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:models=list(pool.map(fit,[700,812,1114],[.25,.85,1.65]))
 dump('models.json',models)
~~~~~

## 早期/JAXA单源-03/fit_patch.py

原文 SHA-256 5165aab8d3523a22ac773a7007d9e6255138a06d9b160996a2551afbda01068d

~~~~~python
from lib3 import *
from patch3 import features2 as design
from scipy.optimize import minimize
def dataset(seed):
 db=np.load('blocks.npz');pdb=np.load('patches.npz')
 rng=np.random.default_rng(seed);xx=[];ref=[];z0=[];pairs=[];step=0
 for r in read('blocks.csv'):
  if r['train']!='1':continue
  k=r['key'];h=np.vstack([db[k],pdb[k]]);z=smooth(db[k+'_z'],'tri',9)
  a=blur(h[0],1.05);n=len(a)
  count=min(n,530);start=rng.integers(n-count+1)
  sl=slice(start,start+count);t=z[2*start:2*(start+count)-1]
  xx.append(design(h)[sl]);ref.append(t[::2]);z0.append(a[sl])
  for s,skip,weight in [(3,3,.4),(10,6,.65),(25,7,1.0),(75,25,1.1),(200,80,1.2)]:
   l=np.arange(5+rng.integers(skip),count-s-5,skip);j=l+s
   bad=np.r_[0,np.cumsum(~np.isfinite(t))]
   valid=(bad[2*j+1]-bad[2*l])==0;l=l[valid];j=j[valid]
   v=np.r_[0,np.cumsum(np.nan_to_num(abs(np.diff(t))))]
   pairs.extend(zip(l+step,j+step,v[j*2]-v[l*2],np.full(len(l),weight)))
  step+=count
 X=np.vstack(xx);mu=X.mean(0);sd=X.std(0)+.0001
 X=np.column_stack([np.clip((X-mu)/sd,-5,5),np.ones(len(X))])
 return X,mu,sd,np.hstack(ref),np.hstack(z0),np.array(pairs).T
def fit(seed,beta,dim=18,iterations=150):
 X,mu,sd,ref,z0,ps=dataset(seed);l,r=ps[:2].astype(int);tvref,w=ps[2:]
 w=w/w.sum();truth=ref[r]-ref[l];n=len(X);print('training',seed,n,len(l),flush=True)
 def loss(params):
  a=params[:-dim].reshape(-1,dim);b=params[-dim:]
  u=np.tanh(X@a)
  y=z0+blur(u@b,.85)
  d=np.diff(y);v=np.r_[0,np.cumsum(abs(d))]
  net=y[r]-y[l]-truth;total=v[r]-v[l]-tvref
  e0=np.nan_to_num(y-ref)
  n1=np.hypot(net,1.4);n2=np.hypot(total,1.2);n0=np.hypot(e0,2)
  def grad(g):return np.bincount(r,g,minlength=n)-np.bincount(l,g,minlength=n)
  dv=grad(w*total/n2);dd=-np.cumsum(dv)[:-1]*np.sign(d)
  g=grad(w*net/n1)+beta*(np.r_[0,dd]-np.r_[dd,0])+.18*e0/n0/n
  g=blur(g,.85)
  da=X.T@((1-u*u)*g[:,None]*b)
  return w@(n1+beta*n2)+.18*n0.mean()+.00035*(params@params),np.r_[da.ravel(),g@u]+.0007*params
 p=np.random.default_rng(seed).normal(0,.055,(X.shape[1]+1,dim));p[-2]=.3;p[-1]=-1
 p=p.ravel();v=np.random.default_rng(42).normal(size=len(p));eps=1e-7
 assert abs((loss(p+eps*v)[0]-loss(p-eps*v)[0])/(2*eps)-loss(p)[1]@v)<1e-4
 res=minimize(loss,p,method='L-BFGS-B',jac=True,options={'maxiter':iterations,'maxcor':8})
 print(seed,res.fun,res.nit,res.message,flush=True)
 p=res.x
 return dict(mu=mu.tolist(),sd=sd.tolist(),w=p[:-dim].reshape(-1,dim).tolist(),v=p[-dim:].tolist(),beta=beta,seed=seed)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:models=list(pool.map(fit,[219,416,514],[.25,.85,1.65]))
 dump('patch_models.json',models)
~~~~~

## 早期/JAXA单源-03/freeze3.py

原文 SHA-256 7f80f473e51f3fc0a7d09858d18b9251753dcb45ce9afaebf706b78960efaeae

~~~~~python
from lib3 import *
from engine3a import field,profile
from freeze import seal,check
def validate3():
 for folder in [B,J]:
  for file,h in load(folder/'manifest.json').items():assert sha(folder/file)==h,file
def fitlock():
 assert not P('fit_lock.json').exists()
 validate3()
 r=read('parameter.csv')[0]
 dump('choice.json',dict(sha256=sha('patch_models.json'),params=[float(r[q]) for q in ['weight','fine','rough']]))
 seal('fit_lock.json','lib3.py fit3.py fit_patch.py search3.py search_patch.py relief3.py patch3.py combine.py engine3a.py choose.py parameter.csv choice.json blocks.csv patch_models.json 设计.md holdout.csv holdout.npz freeze3.py'.split())
def predict3():
 check('fit_lock.json')
 from comparator import nsample,used
 out={};log=[]
 for s in ['JAXA','NASA']:
  for k,p in np.load('holdout.npz').items():
   km=dist(p)[-1]/1000
   try:h,m=field(p[::2]) if s=='JAXA' else field(p[::2],nsample,(0,0))
   except MissingData:
    log.append(dict(key=k,source=s,km=km,status='missing',incomplete=''));continue
   for name,y in zip(['base','prev','main'],[baseline(h,km),E.profile(h[:13],km)[1],profile(h,km)[1]]):
    out[s+'_'+k+'_'+name]=y
   log.append(dict(key=k,source=s,km=km,status='ok',incomplete=m))
 return out,log
if __name__=='__main__':
 assert not P('lock.json').exists() and not P('ign').exists()
 fitlock();v,log=predict3();save('coverage.csv',log)
 np.savez_compressed('predicted.npz',**v)
 seal('lock.json',['fit_lock.json','coverage.csv','predicted.npz'])
 print(len(v),[r for r in log if r['status']!='ok'])
~~~~~

## 早期/JAXA单源-03/grind.py

原文 SHA-256 d4dccb5ccd59ee57457ca963597a2957d406b055d54ca8ec02515fed52ef7e93

~~~~~python
from lib3 import *
from trust import usgs
import time,requests,io,concurrent.futures as cf
u='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer'
def catalog(p):
 f=P('us5/catalog.json')
 for fields in ['Name,MinPS,MaxPS,LowPS,HighPS,DEM_Type,Source,VerticalDatum,AcquisitionDate,Resolution_X,Resolution_Y,title','*']:
  try:
   if f.exists():return
   args=dict(f='json',geometryType='esriGeometryEnvelope',geometry=','.join('%.6f'%x for x in np.r_[p.min(0),p.max(0)]),inSR='4326',returnGeometry='false',outFields=fields,spatialRel='esriSpatialRelIntersects')
   r=requests.get(u+'/query',params=args,timeout=35);r.raise_for_status()
   if not r.json().get('features'):print(r.text[:130]);continue
   f.write_bytes(r.content);dump('cat_url.json',dict(url=r.url,sha256=sha(f)));return
  except Exception as e:print(type(e).__name__,flush=True)
def pixels(p):
 x,y=(p*21600-.5).T
 for a in [0,1]:
  for b in [0,1]:
   i=np.floor(x).astype(int)+a;j=np.floor(y).astype(int)+b
   yield i,j,(1-abs(x-i))*(1-abs(y-j))
def needed(p):
 keys=set()
 for i,j,w in pixels(p):keys.update(zip(i//1024,j//1024))
 return sorted(keys)
def decode(b,x,y):
 with Image.open(io.BytesIO(b)) as im:
  assert im.size==(1024,1024) and im.mode=='F'
  assert np.allclose(im.tag_v2[33550][:2],1/21600,rtol=0,atol=1.e-10)
  assert np.allclose(im.tag_v2[33922][3:5],np.array([x,y+1])*512/10800,rtol=0,atol=1.e-8)
  return np.array(im)
def get(k):
 x,y=map(int,k);f=P('us5')/f'{x}_{y}.tif';log=f.with_suffix('.json')
 if log.exists():
  q=load(log);assert sha(f)==q['sha256'];return q
 for prec in [11,12,10]:
  bounds=np.array([x,y,x+1,y+1])*512/10800
  args=dict(bboxSR=4326,imageSR=4326,bbox=','.join(format(v,'.%df'%prec) for v in bounds),size='1024,1024',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',compression='LZ77',f='image')
  try:
   r=requests.get(u+'/exportImage',params=args,timeout=(10,40));r.raise_for_status()
   decode(r.content,x,y)
   with f.open('xb') as file:file.write(r.content)
   rec=dict(x=x,y=y,file=f.as_posix(),url=r.url,sha256=sha(f),utc=f.stat().st_mtime)
   dump(log,rec);return rec
  except Exception as e:print(x,y,type(e).__name__,flush=True);time.sleep(2)
def run(p):
 P('us5').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(4) as ex:
  future=ex.submit(catalog,p)
  v=[r for r in ex.map(get,needed(p)) if r];future.result()
 print(len(v),len(needed(p)));assert len(v)==len(needed(p));save('us5.csv',v)
def compare(p):
 tiles={}
 for r in read('us5.csv'):
  x,y=int(r['x']),int(r['y']);f=P(r['file']);assert sha(f)==r['sha256']
  tiles[x,y]=decode(f.read_bytes(),x,y)
 z=np.zeros(len(p))
 for i,j,w in pixels(p):
  a=np.array([tiles[x//1024,y//1024][1023-y%1024,x%1024] for x,y in zip(i,j)])
  assert np.all((a>-500)&(a<8000));z+=w*a
 co=usgs()(p)
 print('absolute differences',np.percentile(abs(z-co),[50,90,99,100]))
 out=[]
 for span in [0,40,80,120]:
  for resolution,y in [('1/3',co),('1/6',z)]:
   t=smooth(y,'tri',1+span//10);up,down=pair(t,tv(t))
   out.append(dict(arcsec=resolution,span=span,up=up,down=down))
   print(resolution,span,up,down)
 return out
if __name__=='__main__':
 p=np.load(P3/'america.npz')['62']
 if 'get' in sys.argv:run(p)
 else:save('grindstone.csv',compare(p))
~~~~~

## 早期/JAXA单源-03/ign3.py

原文 SHA-256 1fc51662e3da0a3314430888b2076cfbdec808584d39f5ebd8dfbc88b4d689ec

~~~~~python
from freeze3 import *
import fetch
from datetime import datetime
def download():
 check('lock.json');check('fit_lock.json')
 P('ign').mkdir(exist_ok=True)
 jobs=[(k,i,p[i:i+190]) for k,p in np.load('holdout.npz').items() for i in range(0,len(p),190)]
 print(len(jobs),flush=True)
 with fetch.ThreadPoolExecutor(5) as pool:out=[r for r in pool.map(fetch.task,jobs) if r]
 print(len(out));assert len(out)==len(jobs)
 save('ign.csv',out)
def ref():
 check('lock.json');check('fit_lock.json');meta=read('ign.csv')
 for k,p in np.load('holdout.npz').items():
  z=[]
  for r in meta:
   if r['index']!=k:continue
   assert sha(r['path'])==r['sha256'] and len(z)==int(r['start'])
   assert datetime.fromisoformat(r['utc']).timestamp()>load('lock.json')['utc']
   for u in load(r['path'])['elevations']:
    assert max(abs([u['lon'],u['lat']]-p[len(z)]))<1e-6
    z.append(u['z'] if u.get('measures') and u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
  assert len(z)==len(p)
  yield k,np.array(z)
if __name__=='__main__':download()
~~~~~

## 早期/JAXA单源-03/lib3.py

原文 SHA-256 eec5cfd40f1a6059db5f35e6ed19727c16da663b0324c62b516faa2916a4ee30

~~~~~python
from pathlib import Path as P
import sys,os
HERE=P(__file__).resolve().parent
B=(HERE.parent if HERE.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-02'
sys.path.insert(0,str(B))
import engine as E
from study import *
HERE=P(__file__).resolve().parent
def prep():
 for folder in [B,J]:
  for file,h in load(folder/'manifest.json').items():assert sha(folder/file)==h
 data=np.load(B/'development.npz');vals={};meta=[]
 def add(k,p,z,km,g,tr):
  h,missing=E.field(p)
  assert len(p)*2-1==len(z)
  vals[k]=h;vals[k+'_z']=z
  meta.append(dict(key=k,km=km,group=g,train=tr,samples=len(p),void=sum(~np.isfinite(z)),missing=missing))
 for r in read(B/'development.csv'):
  k=r['key'];add(k,data[k+'_p'],data[k+'_z'],float(r['km']),r['group'],int(r['train']))
 print('source',len(meta),flush=True)
 from score import refs
 os.chdir(B)
 try:
  for g,k,z in refs():
   p=np.load('holdout.npz' if g=='FR' else 'spain.npz')[k]
   add(g+k,p[::2],z,dist(p)[-1]/1000,g,0)
 finally:os.chdir(HERE)
 for k,p in np.load(J/'holdout.npz').items():
  z=[]
  for r in read(J/'ign.csv'):
   if r['index']==k:
    assert len(z)==int(r['start'])
    for u in load(J/r['path'])['elevations']:
     z.append(u['z'] if u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
  add('old'+k,p[::2],np.array(z),dist(p)[-1]/1000,'old',0)
 assert P.cwd()==HERE and HERE!=B;np.savez_compressed(HERE/'blocks.npz',**vals);save('blocks.csv',meta);print(len(meta))
if __name__=='__main__':prep()
~~~~~

## 早期/JAXA单源-03/metadata.py

原文 SHA-256 b1863a2c55fdf2717e8eb51f259010716744f1495cf365ec67310388152fbc1a

~~~~~python
from lib3 import *
from concurrent.futures import ThreadPoolExecutor
import requests
from datetime import datetime,timezone
urls={
 'usgs':'<source-url>
 'france':'https://geoservices.ign.fr/rgealti',
 'france2':'https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/getCapabilities',
 'spain':'https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign',
 'usgsfaq':'https://www.usgs.gov/faqs/what-vertical-accuracy-3d-elevation-program-3dep-dems',
 'spain2':'https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05',
}
def get(item):
 k,url=item;f=P('metadata')/(k+'.txt')
 try:
  if not f.exists():
   r=requests.get(url,timeout=18);r.raise_for_status()
   if len(r.content)>4000000:raise ValueError('size')
   f.write_bytes(r.content)
  print(k,f.stat().st_size,flush=True)
  return dict(id=k,url=url,path=f.as_posix(),sha256=sha(f),utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat())
 except Exception as e:print(k,str(e)[:120],flush=True)
if __name__=='__main__':
 P('metadata').mkdir(exist_ok=True)
 with ThreadPoolExecutor(4) as ex:out=[a for a in ex.map(get,urls.items()) if a]
 if out:save('metadata.csv',out)
~~~~~

## 早期/JAXA单源-03/patch3.py

原文 SHA-256 43c37688eff484285767a27ccc20c3755cb75a6f2899d39ecb5f803c710638ea

~~~~~python
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relief3 import *
def patch(p,sampler=sample,offset=(-3,6)):
 c=moved(p,*offset)
 q=[moved(c,x,y) for x in range(-60,61,30) for y in range(-60,61,30)]
 v=sampler(np.vstack(q)).reshape(25,len(p));bad=~np.isfinite(v).all(0)
 if not np.isfinite(v[12]).all():raise MissingData('中心缺失')
 v[:,bad]=v[12,bad]
 return v
def features2(h):
 v=h[13:]-h[0];g=v.reshape(5,5,-1)
 x,y=np.mgrid[-2:3,-2:3]
 a=(x.ravel()@v)/50;b=(y.ravel()@v)/50
 u=v-x.reshape(-1,1)*a-y.reshape(-1,1)*b
 dx=np.diff(g,axis=0);dy=np.diff(g,axis=1)
 r=np.r_[np.diff(dx,axis=0).reshape(15,-1),np.diff(dy,axis=1).reshape(15,-1)]
 f=[u.min(0),u.max(0),u.mean(0),u.std(0),np.abs(u).mean(0),abs(r).mean(0),r.std(0),np.abs(r).max(0),np.hypot(a,b),dx.std((0,1)),dy.std((0,1))]
 f.extend([blur(t,6) for t in f[:9]])
 return np.hstack([design(h[:13]),np.stack(f,1),u[[1,3,5,6,7,8,9,11,13,15,16,17,18,19,21,23]].T])
def build():
 from lib3 import read,B,J,save
 pts={}
 data=np.load(B/'development.npz')
 for r in read(B/'development.csv'):pts[r['key']]=data[r['key']+'_p']
 for prefix,f in [('old',J/'holdout.npz'),('FR',B/'holdout.npz'),('ES',B/'spain.npz')]:
  for k,p in np.load(f).items():pts[prefix+k]=p[::2]
 db=np.load('blocks.npz');v={}
 for k,p in sorted(pts.items(),key=lambda t:tuple(np.floor(t[1][0]))):
  v[k]=patch(p)
  assert np.max(abs(v[k][12]-db[k][0]))<1e-7
 np.savez_compressed('patches.npz',**v)
if __name__=='__main__':build()
~~~~~

## 早期/JAXA单源-03/rank.py

原文 SHA-256 a111f049fa1708e3b2618d38a20d53144894f8fe6d3f60ffe2c42e7b0e7a85b5

~~~~~python
from lib3 import *
def ranks():
 db=read('trust.csv');pred={(r['id'],r['source']):r for r in read('replay.csv')}
 out=[]
 for reg in ['US','ES']:
  for c in ['line','left5','right5','half']:
   for span in ([40,80,120] if c=='line' else [80]):
    a=[r for r in db if r['region']==reg and r['case']==c and int(r['span'])==span]
    def error(s,m):
     return np.array([max(abs(float(pred[r['id'],s][m+d])-float(r[d])) for d in ['up','down']) for r in a])
    b=error('JAXA','base');j=error('JAXA','80');n=error('NASA','80')
    out.append(dict(region=reg,case=c,span=span,n=len(j),base=b.mean(),JAXA=j.mean(),NASA=n.mean(),wins=sum(j<n),better=sum(j<b)))
 save('rank.csv',out)
 for r in out:print(*[round(v,2) if not isinstance(v,str) else v for v in r.values()])
def audit():
 prior={r['编号']:r for r in read(J/'全量证据.csv')}
 results=[]
 for r in read('trust.csv'):
  if r['span']!='80' or r['case']!='line':continue
  k=r['id'];q=prior[k]
  vals=[t for t in read('trust.csv') if t['id']==k and t['span']=='80']
  info=dict(编号=k,赛事=q['赛事'],组别=q['组别'],来源=q['主出处'],官方升=q['官方升'],官方降=q['官方降'])
  if not q['官方升'] or not q['官方降']:continue
  state=[]
  for label,d in [('升','up'),('降','down')]:
   v=float(q['官方'+label]);lim=max(.05*v,50)
   diff=np.array([v-float(t[d]) for t in vals]);info['原线差'+label]=diff[0]
   info['最小差'+label]=min(diff);info['最大差'+label]=max(diff)
   if len(set(abs(diff)>lim))>1:state.append(label+'对位置敏感')
  info['判断']='、'.join(state) or '本项试验不改变核查门槛判断'
  results.append(info)
 save('位置复核.csv',results)
 print([r['编号'] for r in results if '敏感' in r['判断']])
if __name__=='__main__':ranks();audit()
~~~~~

## 早期/JAXA单源-03/relief3.py

原文 SHA-256 b3c62a137dcb0f10bbaca22b537537e551cf2f06f547edbc6792688b9b45aad8

~~~~~python
"""AW3D30 relief model. Absolute heights never identify a route."""
import sys,os
from pathlib import Path
LOCAL=Path(__file__).resolve().parent
PREVIOUS=(LOCAL.parent if LOCAL.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-02'
sys.path.insert(0,str(PREVIOUS))
import engine as E
from single import *
def design(h):
 y=h[0];a,b,c,d=h[1:5];x=a-b;v=c-d
 g=np.hypot(x,v)
 slope=np.gradient(y);curv=np.gradient(slope)
 z=blur(y,1.05);r=z-y
 f=[E.features(h),np.stack([curv,r,abs(r),abs(curv),abs(x)+abs(v),g-1.5*abs(slope),np.minimum(y,3200)],1)]
 for i in [1,5,9]:
  u=h[i:i+4]-y
  f.append(np.stack([u.min(0),u.max(0),abs(u).mean(0),np.minimum(u,0).mean(0),u.std(0)],1))
 for width in [3,15]:
  f.append(np.stack([blur(w,width) for w in [abs(curv),abs(r),g-1.5*abs(slope),abs(x-blur(x,2)),abs(v-blur(v,2)),abs(y-blur(y,5)),np.abs(np.gradient(blur(y,3))) ]],1))
 return np.hstack(f)
def predict(h,models):
 x=design(h);z=blur(h[0],1.05);out=[]
 for m in models:
  a=np.clip((x-m['mu'])/m['sd'],-5,5)
  p=np.tanh(np.column_stack([a,np.ones(len(a))])@m['w'])@m['v']
  out.append(z+blur(p,.85))
 return out
def anchor(a,q):
 t=np.arange(len(a));w=np.minimum(1,np.minimum(t,t[::-1])/10)
 d=q-a
 # Align the slowly varying vertical datum at both ends, never add a step.
 return a+w*(d-np.linspace(np.median(d[:10]),np.median(d[-10:]),len(d)))
def adjust(h,a,q,detail,amount):
 y=q;v=y-blur(y,2.8)
 u=y+detail*v/(1+(v/3)**2)
 b=a+amount*(anchor(a,u)-a)*np.clip((len(a)-51)/50,0,1)
 return restore(h[0],b,min(tv(h[0]),tv(b)))
~~~~~

## 早期/JAXA单源-03/replay3.py

原文 SHA-256 86ff0318c5cc977cb9b823683f441f256513e0cd8b80fcf352c1653a47902201

~~~~~python
from lib3 import *
from comparator import nsample,used
from study import *
from engine3a import field,profile
from freeze import check
def replay():
 check('fit_lock.json');check('lock.json')
 co=np.load(W/'清单'/'coords.npz')
 results=[]
 for source in ['NASA','JAXA']:
  for r in rows:
   xy=co[r['index']];p=grid(xy,20);km=dist(xy)[-1]/1000
   info=dict(id=r['id'],key=r['index'],region=r['region'],family=r['family'],source=source,km=km)
   vals={str(span)+suffix:'' for span in ['base','40','80','120'] for suffix in ['up','down']}
   try:h,m=field(p,nsample,(0,0)) if source=='NASA' else field(p)
   except MissingData:
    results.append(dict(**info,status='NoData',missing_ring='',**vals));continue
   for span,y in zip(['base','40','80','120'],[baseline(h,km),*profile(h,km)]):
    vals[span+'up'],vals[span+'down']=pair(y,tv(y))
   results.append(dict(**info,status='OK',missing_ring=m,**vals))
  print(source,len(results),flush=True)
 save('replay.csv',results);save('nasa_replay.csv',list(used.values()))
def historic():
 db={(r['id'],r['source']):r for r in read('replay.csv') if r['status']=='OK'}
 evidence=[];summary=[]
 for r in read(J/'full_routes.csv'):
  if r['role']!='未用于本次训练' or r['span']=='0':continue
  if not all((r['key'],s) in db for s in ['JAXA','NASA']):continue
  for s in ['JAXA','NASA']:
   v=db[r['key'],s]
   for m,k in [('base','base'),('main','80'),('matched',r['span'])]:
    up,down=[float(v[k+d])-float(r[d]) for d in ['up','down']]
    evidence.append(dict(id=r['key'],ref=r['source'],span=r['span'],source=s,method=m,up_error=up,down_error=down,worst=max(abs(up),abs(down))))
 for span in ['40','80','120']:
  for src in ['JAXA','NASA']:
   for m in ['base','main','matched']:
    a=[r for r in evidence if r['span']==span and r['source']==src and r['method']==m]
    summary.append(dict(span=span,source=src,method=m,n=len(a),error=np.mean([r['worst'] for r in a]),bias=np.mean([(r['up_error']+r['down_error'])/2 for r in a])))
 save('history.csv',evidence);save('history_summary.csv',summary)
if __name__=='__main__':replay();historic()
~~~~~

## 早期/JAXA单源-03/route.py

原文 SHA-256 c7dbb0ab686fc2ed2ae21bebbfa1c90f6d7e52539fcccb6680c5a33a6823911e

~~~~~python
"""Offline AW3D30 candidate, with a separate NASAdem validation mode."""
from engine3a import *
import argparse,csv
VERSION='1.2.0'
def run(lines,mode='main',source='JAXA'):
 if mode not in ('main','baseline','40','120') or source not in ('JAXA','NASA'):raise ValueError('无效模式')
 if source=='NASA':
  from comparator import nsample
 result=[];log=[];km=up=down=0.
 for i,line in enumerate(lines):
  p=grid(line,20);length=dist(line)[-1]/1000
  h,missing=field(p,sample) if source=='JAXA' else field(p,nsample,(0,0))
  z=baseline(h,length) if mode=='baseline' else profile(h,length)[('40','main','120').index(mode)]
  steps=np.r_[0,np.diff(z)];u=np.maximum(0,steps).cumsum();d=np.maximum(0,-steps).cumsum()
  if abs(u[-1]-d[-1]-(h[0,-1]-h[0,0]))>1e-6 or not np.isfinite(z).all():raise ValueError('高程剖面不一致')
  for j,(lon,lat) in enumerate(p):
   result.append(dict(segment=i,km=km+length*j/(len(p)-1),lon=lon,lat=lat,dem_m=h[0,j],profile_m=z[j],up_m=up+u[j],down_m=down+d[j]))
  log.append(dict(segment=i,samples=len(z),missing_ring=missing,up_m=u[-1],down_m=d[-1],net_m=z[-1]-z[0]))
  up+=u[-1];down+=d[-1];km+=length
 return dict(version=VERSION,source=source,mode=mode,km=km,up_m=up,down_m=down,segments=log),result
def run_file(path,mode='main',source='JAXA'):return run(segments(path),mode,source)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('gpx',type=Path)
 ap.add_argument('--mode',choices=['main','baseline','40','120'],default='main')
 ap.add_argument('--csv',type=Path);ap.add_argument('--source',choices=['JAXA','NASA'],default='JAXA')
 args=ap.parse_args()
 try:
  r,p=run_file(args.gpx,args.mode,args.source)
  if args.csv:
   with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(p[0]));w.writeheader();w.writerows(p)
  print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
 except (ValueError,OSError,TypeError,ET.XMLSyntaxError) as exc:ap.error(str(exc))
~~~~~

## 早期/JAXA单源-03/search3.py

原文 SHA-256 2d0c3176caf836ad7c5ed41e95d577272f14e56b8097b1616c2cc30366e6d098

~~~~~python
from lib3 import *
from relief3 import predict,adjust
from collections import defaultdict
from itertools import product
def series():
 db=np.load('blocks.npz');models=load('models.json')
 for r in read('blocks.csv'):
  if r['train']=='1':continue
  k=r['key'];h=db[k];z=db[k+'_z'];km=float(r['km'])
  a,b,_=jaxa.alternatives(h[:5],km);c=E.profile(h,km)[1]
  v=predict(h,models)
  Q=[np.mean(v,0),*v,.5*(np.mean(v,0)+c),.5*(np.mean(v,0)+b)]
  yield k,r['group'],km,h,z,a,b,c,Q
def run():
 scores=defaultdict(list);savep={}
 for k,g,km,h,z,a,b,c,Q in series():
  ref=parts(smooth(z,'tri',9),50)
  savep[k]=np.stack([a,b,c]+Q)
  def add(m,y):
   d=parts(y)-ref
   e=np.nanmean(abs(d).max(1));net=np.nanmean(abs(d[:,0]-d[:,1]))/2;variation=np.nanmean(abs(d.mean(1)))
   scores[m].append((g,km,e,max(abs(d.sum(0))),net,variation,d.mean(1).sum()))
  for m,y in [('base',a),('v1',b),('v2',c)]:add(m,y)
  for i,dt,w in product(range(len(Q)),[-.3,0,.25,.5,.75,1.,1.25],[.65,.85,1.]):
   add((i,dt,w),adjust(h,a,Q[i],dt,w))
 summary=[]
 for m,rr in scores.items():
  g=np.array([u[0] for u in rr]);km,e,full,net,tv,bias=np.array([u[1:] for u in rr]).T
  fr=np.isin(g,['FR','old']);long=km>=40
  summary.append(dict(name=m,mae=e.mean(),fr=e[fr].mean(),es=e[g=='ES'].mean(),dev=e[~np.isin(g,['FR','old','ES'])].mean(),net=net.mean(),tv=tv.mean(),route=np.nanmean(full),long=np.nanmean(full[long]),bias=np.nanmean(bias[long]),bias_short=np.nanmean(bias[~long])))
 save('search.csv',summary)
 for r in summary[:3]+sorted(summary,key=lambda r:r['mae'])[:6]+sorted(summary,key=lambda r:r['long'])[:2]:print(r['name'],*[round(q,3) for q in list(r.values())[1:]])
 np.savez_compressed('curves.npz',**savep)
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-03/search_patch.py

原文 SHA-256 90fff20067001814fa8111f0b26e72edfc9c2e75f317df53adedd7256774f577

~~~~~python
from lib3 import *
import relief3, patch3
relief3.design=patch3.features2
from relief3 import predict,adjust
from collections import defaultdict
from itertools import product
def series():
 db=np.load('blocks.npz');models=load('patch_models.json');pdb=np.load('patches.npz')
 for r in read('blocks.csv'):
  if r['train']=='1':continue
  k=r['key'];h=db[k];z=db[k+'_z'];km=float(r['km'])
  a,b,_=jaxa.alternatives(h[:5],km);c=E.profile(h,km)[1]
  v=predict(np.vstack([h,pdb[k]]),models)
  Q=[np.mean(v,0),*v,.5*(np.mean(v,0)+c),.5*(np.mean(v,0)+b)]
  yield k,r['group'],km,h,z,a,b,c,Q
def run():
 scores=defaultdict(list);savep={}
 for k,g,km,h,z,a,b,c,Q in series():
  ref=parts(smooth(z,'tri',9),50)
  savep[k]=np.stack([a,b,c]+Q)
  def add(m,y):
   d=parts(y)-ref
   e=np.nanmean(abs(d).max(1));net=np.nanmean(abs(d[:,0]-d[:,1]))/2;variation=np.nanmean(abs(d.mean(1)))
   scores[m].append((g,km,e,max(abs(d.sum(0))),net,variation,d.mean(1).sum()))
  for m,y in [('base',a),('v1',b),('v2',c)]:add(m,y)
  for i,dt,w in product(range(len(Q)),[-.3,0,.25,.5,.75,1.,1.25],[.65,.85,1.]):
   add((i,dt,w),adjust(h,a,Q[i],dt,w))
 summary=[]
 for m,rr in scores.items():
  g=np.array([u[0] for u in rr]);km,e,full,net,tv,bias=np.array([u[1:] for u in rr]).T
  fr=np.isin(g,['FR','old']);long=km>=40
  summary.append(dict(name=m,mae=e.mean(),fr=e[fr].mean(),es=e[g=='ES'].mean(),dev=e[~np.isin(g,['FR','old','ES'])].mean(),net=net.mean(),tv=tv.mean(),route=np.nanmean(full),long=np.nanmean(full[long]),bias=np.nanmean(bias[long]),bias_short=np.nanmean(bias[~long])))
 save('search_patch.csv',summary)
 for r in summary[:3]+sorted(summary,key=lambda r:r['mae'])[:6]+sorted(summary,key=lambda r:r['long'])[:2]:print(r['name'],*[round(q,3) for q in list(r.values())[1:]])
 np.savez_compressed('curves_patch.npz',**savep)
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-03/stable3.py

原文 SHA-256 bf1a15ef832a1f4db08624fe8180b4180cfa203ab93e17ce4d94c8f3d7fbba52

~~~~~python
from lib3 import *
from engine3a import field,profile
from concurrent.futures import ProcessPoolExecutor
def cases(xy):
 p=grid(xy,20)
 def normal(sc):
  t=np.gradient(p,axis=0)*sc
  return np.column_stack([-t[:,1],t[:,0]])/np.maximum(1e-9,np.linalg.norm(t,axis=1)[:,None])/sc
 n=normal(np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*111195)
 w=normal(np.array([np.cos(np.deg2rad(p[:,1].mean())),1])*111195)
 return [p]+[grid(xy,20,i/4) for i in (1,2,3)]+[p+n*3,p-n*3,p+w*(3*np.sin(dist(p)*2*np.pi/300))[:,None]]+[grid(grid(xy,i),20) for i in (10,20)]
def chunk(n):
 co=np.load(W/'清单'/'coords.npz');out=[]
 for r in rows[n::3]:
  xy=co[r['index']];p=cases(xy)
  lengths=[dist(xy)[-1]/1000]*4+[dist(u)[-1]/1000 for u in p[4:7]]+[dist(grid(xy,i))[-1]/1000 for i in (10,20)]
  h=np.split(field(np.vstack(p))[0],np.cumsum(list(map(len,p)))[:-1],axis=1)
  for j,(v,km) in enumerate(zip(h,lengths)):
   a=baseline(v,km);u,b,c=profile(v,km)
   q=np.array([pair(y,tv(y)) for y in [a,b]])
   if j==0:
    ref=q;rev=profile(v[:,::-1],km)[1]
    assert max(abs(rev[::-1]-b))<1e-5
   w=estimate_profile(v[0],km)['weights']
   assert abs(tv(b)-q[1].sum())<1e-5 and max(abs(b[[0,-1]]-v[0,[0,-1]]))<1e-6
   out.append(dict(id=r['id'],case=j,up40=pair(u,tv(u))[0],up120=pair(c,tv(c))[0],up=q[1,0],down=q[1,1],baseline=q[0,0],drift=max(abs(q[1]-ref[1])),old_drift=max(abs(q[0]-ref[0])),w7=w[0],w21=w[2]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as ex:out=[r for a in ex.map(chunk,range(3)) for r in a]
 assert len(out)==4932
 save('stress.csv',out);log=[]
 for name in ['old_drift','drift']:
  for label,cols in [('phase',[1,2,3]),('lateral',[4,5,6]),('density',[7,8])]:
   z=np.array([r[name] for r in out]).reshape(548,9)[:,cols].max(1)
   log.append(dict(method=name,scenario=label,p90=np.percentile(z,90),maximum=max(z),worst=out[np.argmax(z)*9]['id']))
 save('sensitivity.csv',log)
~~~~~

## 早期/JAXA单源-03/test3.py

原文 SHA-256 d6bf4bb56216ec70e874d32141c61dec3cc3979fe9a2ed83b386acff98a4d762

~~~~~python
import unittest,sys
from unittest.mock import patch
import route as j
from single import np,ROOT,HOME
class Tests(unittest.TestCase):
 def setUp(self):
  self.xy=np.column_stack([np.linspace(0,.12,300),np.zeros(300)])
 def test_flat_and_monotone(self):
  for speed in [0,200,-200,2000]:
   with patch('route.sample',side_effect=lambda p:speed*p[:,0]-40):
    r,pts=j.run([self.xy,self.xy])
    self.assertAlmostEqual(r['up_m']+r['down_m'],.24*abs(speed),places=5)
 def test_reverse(self):
  with patch('route.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   r,a=j.run([self.xy]);q,b=j.run([self.xy[::-1]])
   self.assertAlmostEqual(r['up_m'],q['down_m'],places=6)
   np.testing.assert_allclose([u['profile_m'] for u in a],[u['profile_m'] for u in b[::-1]],rtol=0,atol=1.e-5)
 def test_missing(self):
  with patch('route.sample',side_effect=lambda p:np.full(len(p),np.nan)):
   with self.assertRaises(j.MissingData):j.run([self.xy])
  with patch('route.sample',side_effect=lambda p:np.where(abs(p[:,1])<.00008,5,np.nan)):
   r,_=j.run([self.xy])
   self.assertGreater(r['segments'][0]['missing_ring'],0)
 def test_gpx(self):
  def result(h):
   doc=j.ET.fromstring(('<gpx><trk><trkseg>'+''.join(f'<trkpt lat="0" lon="{i/500}"><ele>{i*h}</ele></trkpt>' for i in range(30))+'</trkseg></trk></gpx>').encode())
   with patch.object(j.ET,'parse',return_value=doc),patch('route.sample',side_effect=lambda p:np.sin(320*p[:,0])):
    return j.run_file('unused')
  self.assertEqual(result(123),result(-50))
 def test_only_jaxa(self):
  self.assertTrue(all('aw3d30-v3.2' in m['file'] for m in j.manifest.values()))
  self.assertEqual([len(m['mu']) for m in j.weights3()[0]],[114]*3)
  self.assertFalse(any(k in sys.modules for k in ('elevation','elevation11','phase','engine3','requests')))
  r,p=j.run_file(ROOT/'官方原版'/'mount-yun_100k-2026.gpx')
  self.assertEqual(r['source'],'JAXA')
  self.assertAlmostEqual(r['up_m'],4490.413147,places=4)
 def test_short(self):
  with patch('route.sample',side_effect=lambda p:p[:,0]*130):
   a,_=j.run([self.xy[:2]]);b,_=j.run([self.xy[:2]],'baseline')
   self.assertEqual(a['up_m'],b['up_m'])

 def test_independent(self):
  gpx=ROOT/'官方原版'/'mount-yun_100k-2026.gpx'
  with patch('single.tile',side_effect=AssertionError):
   r,p=j.run_file(gpx,source='NASA')
   self.assertAlmostEqual(r['up_m'],4591.067715,places=4)
  with patch('comparator.ntile',side_effect=AssertionError):
   r,p=j.run_file(gpx)
   self.assertAlmostEqual(r['up_m'],4490.413147,places=4)
 def test_scales(self):
  with patch('route.sample',side_effect=lambda p:60*np.sin(230*p[:,0])+10*np.cos(p[:,0]*1021)):
   vals=[]
   for m in ['40','main','120']:
    r,a=j.run([self.xy],m);q,b=j.run([self.xy[::-1]],m)
    self.assertAlmostEqual(q['down_m'],r['up_m'],places=5)
    vals.append(r['up_m'])
   self.assertTrue(all(np.diff(vals)<=1e-6))
 def test_gaps(self):
  with patch('route.sample',side_effect=lambda p:p[:,0]*200):
   r,_=j.run([self.xy,self.xy+[1,0]])
   self.assertAlmostEqual(r['up_m'],48,places=5)
 def test_node_registration(self):
  import comparator as c
  a=np.zeros((3601,3601),dtype='int16');a[3600,0]=20;a[3599,1]=12
  with patch.object(c,'ntile',return_value=(a,-32768)):
   np.testing.assert_allclose(c.nsample(np.array([[0,0],[.5,.5],[1,1]])/3600),[20,8,12])
if __name__=='__main__':unittest.main()
~~~~~

## 早期/JAXA单源-03/trust.py

原文 SHA-256 4c899dccdbb4bfd535c3ddc6f7880ab5c184156110a5c5f091099fc53f15dd98

~~~~~python
from lib3 import *
from collections import Counter
def usgs():
 tiles={}
 for folder in [stage(6),P3]:
  for r in read(folder/'usgs.csv'):
   x,y=int(r['x']),int(r['y']);f=folder/r['file'];assert sha(f)==r['sha256']
   with Image.open(f) as im:
    assert im.size==(512,512) and im.mode=='F'
    assert np.allclose(im.tag_v2[33550][:2],1/10800,rtol=0,atol=1e-10)
    assert np.allclose(im.tag_v2[33922][3:5],np.array([x,y+1])*512/10800,rtol=0,atol=1e-8)
    tiles[x,y]=np.array(im)
 def sample(p):
  u,v=(p*10800-.5).T;z=np.zeros(len(u))
  for a in [0,1]:
   for b in [0,1]:
    i=np.floor(u).astype(int)+a;j=np.floor(v).astype(int)+b
    h=np.array([tiles[x//512,y//512][511-y%512,x%512] if (x//512,y//512) in tiles else np.nan for x,y in zip(i,j)])
    z+=np.where((h>-500)&(h<8000),h,np.nan)*(1-abs(u-i))*(1-abs(v-j))
  return z
 return sample
def es():
 tiles={}
 for r in read(B/'mdt.csv'):
  f=B/r['file'];assert sha(f)==r['sha256']
  with Image.open(f) as im:
   tiles[int(r['i']),int(r['j'])]=(*im.tag_v2[33922][3:5],*im.tag_v2[33550][:2],np.array(im).astype(float))
 def sample(p):
  z=np.full(len(p),np.nan);keys=np.floor(p/.04).astype(int)
  for key in set(map(tuple,keys)):
   if key not in tiles:continue
   x,y,dx,dy,h=tiles[key];m=(keys==key).all(1)
   u=(p[m,0]-x)/dx-.5;v=(y-p[m,1])/dy-.5
   i=np.floor(u).astype(int);j=np.floor(v).astype(int)
   assert i.min()>=0 and j.min()>=0 and i.max()+1<h.shape[1] and j.max()+1<h.shape[0]
   z[m]=sum(h[j+b,i+a]*(1-abs(u-i-a))*(1-abs(v-j-b)) for a in [0,1] for b in [0,1])
  return z
 return sample
def process():
 points=Counter();out=[]
 for r in read(B/'ign.csv'):
  assert sha(B/r['path'])==r['sha256']
  for a in load(B/r['path'])['elevations']:points[(a['measures'][0]['source_name'],a['acc'])]+=1
 print('France',points,flush=True)
 save('ign_quality.csv',[dict(product=k[0],accuracy=k[1],points=v) for k,v in points.items()])
 ids={r['index']:r['id'] for r in rows}
 for label,db,f in [('US',P3/'america.npz',usgs),('ES',B/'spain.npz',es)]:
  source=f()
  for k,p in np.load(db).items():
   if label=='US':
    u=next(r for r in read(P3/'us_results.csv') if r['key']==k and r['span']=='80')
    expected=np.array([u['usgs_up'],u['usgs_down']],float)
   else:
    u=next(r for r in read(B/'reference.csv') if r['group']=='ES' and r['key']==k and r['span']=='80')
    expected=np.array([u['up'],u['down']],float)
   sc=np.column_stack([111195*np.cos(np.radians(p[:,1])),np.full(len(p),111195.)])
   t=np.gradient(p,axis=0)*sc;unit=np.column_stack([-t[:,1],t[:,0]])/np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-10)/sc
   unit[[0,-1]]=0
   for tag,q in [('line',p),('left5',p+5*unit),('right5',p-5*unit),('half',np.vstack([p[0],(p[1:]+p[:-1])/2,p[-1]]))]:
    z=source(q);miss=int(sum(~np.isfinite(z)))
    for span in ([0,40,80,120] if tag=='line' else [80]):
     y=smooth(z,'tri',span//10+1)
     if not miss:
      v=np.array(pair(y,tv(y)));delta=max(abs(v-expected))
      if tag=='line' and span==80:assert delta<1e-4,(k,v,expected)
     else:v=['',''];delta=''
     out.append(dict(region=label,key=k,id=ids[k],case=tag,span=span,up=v[0],down=v[1],delta=delta,missing=miss))
 save('trust.csv',out)
 for reg in ['US','ES']:
  for tests in [['left5','right5'],['half']]:
   a={}
   for r in out:
    if r['region']==reg and r['case'] in tests and not r['missing']:a.setdefault(r['key'],[]).append(r['delta'])
   v=[max(q) for q in a.values() if len(q)==len(tests)]
   print(reg,tests,len(v),np.percentile(v,[50,90,100]))
 for r in out:
  if r['key']=='62':print(r['case'],r['span'],r['up'],r['down'])
if __name__=='__main__':process()
~~~~~

## 早期/JAXA单源-03/verify3.py

原文 SHA-256 758dc4f2f6d0522a42d9787efccde63070a599708a193595a76dbc33e5e6d9ca

~~~~~python
from assess import *
def run():
 os.chdir(P(__file__).resolve().parent)
 if P('manifest.json').exists():
  for file,d in load('manifest.json').items():assert sha(file)==d,file
 validate3();check('fit_lock.json');check('lock.json')
 assert load('fit_lock.json')['utc']<=load('lock.json')['utc']
 assert len(set(r['event'] for r in read('holdout.csv')))==24
 assert min(float(r['nearest_prev']) for r in read('holdout.csv'))>=150
 from choose import xyz,cKDTree
 pools=[]
 for p in np.load('holdout.npz').values():
  q=xyz(p)
  for tree in pools:assert tree.query(q)[0].min()>=150
  pools.append(cKDTree(q))
 v,log=predict3();db=np.load('predicted.npz')
 assert len(log)==48 and all(r['status']=='ok' for r in log)
 assert len(v)==144 and set(v)==set(db.files)
 for k,y in v.items():np.testing.assert_allclose(y,db[k],rtol=0,atol=1e-6)
 def same(name,vals):
  rec=read(name)
  assert len(rec)==len(vals)
  for r,t in zip(rec,vals):
   for k,u in t.items():
    if r[k]!=str(u):assert np.isclose(float(r[k]),float(u),rtol=0,atol=1e-6,equal_nan=True),(name,k,u,r[k])
 for file,q in zip(['scores.csv','法国新段.csv','summary.csv'],score()):same(file,q)
 full=read('replay.csv');stress=read('stress.csv')
 assert len(stress)==4932 and len(full)==1096 and all(r['status']=='OK' for r in full)
 q={r['id']:r for r in full if r['source']=='JAXA'}
 for v in stress[::9]:
  assert v['case']=='0' and max(abs(float(q[v['id']]['80'+d])-float(v[d])) for d in ['up','down'])<1e-5
 assert len(read('trust.csv'))==29*7 and all(r['missing']=='0' for r in read('trust.csv'))
 for r in read('nasa_replay.csv'):assert sha(ROOT/r['path'])==r['sha256']
 if P('us5.csv').exists():
  from grind import compare
  same('grindstone.csv',compare(np.load(P3/'america.npz')['62']))
 print('PASS 144 new profiles, 432 scores, 1096 replay rows, 4932 stability rows, 203 reference checks.')
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/JAXA/review.py

同文位置 早期/坡段复核/review.py

原文 SHA-256 404f011a3e6f47528301ed137cb96cfeef9765bc958dae6f7b1cadbbca1740cd

~~~~~python
"""Single-source diagnostics. Report sensitivity, never an asserted error bound."""
import argparse,csv,json
import numpy as np
import run4 as r
from pathlib import Path
def offsets(p):
 sc=np.column_stack([111195*np.cos(np.deg2rad(p[:,1])),np.full(len(p),111195.)])
 t=np.gradient(p,axis=0)*sc
 norm=np.column_stack([-t[:,1],t[:,0]])/np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-10)/sc
 norm[[0,-1]]=0
 return p+3*norm,p-3*norm
def calculate(p,length,source,version):
 if source!='JAXA' or version!=4:raise ValueError('仅支持 JAXA 1.3.0')
 h,missing=r.field(p)
 return r.profile(h,length),missing
def block(y):
 d=np.diff(y);return np.stack([np.add.reduceat(np.maximum(0,d*s),np.arange(0,len(d),25)) for s in [1,-1]],axis=1)
def review(lines,source='JAXA',version=4):
 allrows=[];km=0.;gaps=[];log=[]
 for seg,xy in enumerate(lines):
  p=r.grid(xy,20);length=r.dist(xy)[-1]/1000
  ys,missing=calculate(p,length,source,version)
  parts={a:block(y) for a,y in zip(['s40','main','s120'],ys)}
  for name,pp in zip(['left','right'],offsets(p)):
   try:parts[name]=block(calculate(pp,length,source,version)[0][1])
   except r.MissingData:gaps.append(dict(segment=seg,side=name))
  err=parts['main'].sum(0)
  if abs(err[0]-err[1]-(ys[1][-1]-ys[1][0]))>1e-6:raise ValueError('分段净高差不符')
  log.append(dict(segment=seg,km=length,up=err[0],down=err[1],missing_neighbourhoods=missing))
  for i,values in enumerate(parts['main']):
   start=25*i;end=min(start+25,len(p)-1)
   j=(start+end)//2
   row=dict(segment=seg,start_km=km+length*start/(len(p)-1),end_km=km+length*end/(len(p)-1),lon=p[j,0],lat=p[j,1])
   for name in ['main','left','right','s40','s120']:
    row[name+'_up_m'],row[name+'_down_m']=parts[name][i] if name in parts else (None,None)
   row['shift_m']=float(max(np.max(abs(parts[k][i]-values)) for k in ['left','right'])) if len(parts)==5 else None
   allrows.append(row)
  km+=length
 if not allrows:raise ValueError('无有效路段')
 def total(name):
  if any(row[name+'_up_m'] is None for row in allrows):return None
  return {d+'_m':sum(row[name+'_'+d+'_m'] for row in allrows) for d in ['up','down']}
 totals={k:total(k) for k in ['main','left','right','s40','s120']}
 valid=[row for row in allrows if row['shift_m'] is not None]
 result=dict(source=source,round=version,km=km,totals=totals,segments=log,missing_sides=gaps,block_count=len(allrows),most_sensitive=sorted(valid,key=lambda row:-row['shift_m'])[:3])
 return result,allrows
def export(path,rows):
 with Path(path).open('x',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
~~~~~

## 早期/JAXA单源-04/JAXA/run4.py

同文位置 早期/坡段复核/run4.py

原文 SHA-256 f6049531023fa1eb4798ad3e2b85f9d6dc9a69778c8b8550a1f541915e529ea1

~~~~~python
from model4 import *
import argparse,csv
VERSION='1.3.0'
def run(lines,mode='main',source='JAXA'):
 if mode not in ('main','baseline','40','120') or source!='JAXA':raise ValueError('无效模式')
 result=[];log=[];km=up=down=0.
 for i,line in enumerate(lines):
  p=grid(line,20);length=dist(line)[-1]/1000
  h,missing=field(p,sample)
  z=baseline(h,length) if mode=='baseline' else profile(h,length)[('40','main','120').index(mode)]
  steps=np.r_[0,np.diff(z)];u=np.maximum(0,steps).cumsum();d=np.maximum(0,-steps).cumsum()
  if abs(u[-1]-d[-1]-(h[0,-1]-h[0,0]))>1e-6 or not np.isfinite(z).all():raise ValueError('高程剖面不一致')
  for j,(lon,lat) in enumerate(p):
   result.append(dict(segment=i,km=km+length*j/(len(p)-1),lon=lon,lat=lat,dem_m=h[0,j],profile_m=z[j],up_m=up+u[j],down_m=down+d[j]))
  log.append(dict(segment=i,samples=len(z),missing_ring=missing,up_m=u[-1],down_m=d[-1],net_m=z[-1]-z[0]))
  up+=u[-1];down+=d[-1];km+=length
 return dict(version=VERSION,source=source,mode=mode,km=km,up_m=up,down_m=down,segments=log),result
def run_file(path,mode='main',source='JAXA'):return run(segments(path),mode,source)
~~~~~

## 早期/JAXA单源-04/JAXA/terrain.py

同文位置 早期/坡段复核/terrain.py

原文 SHA-256 4eb5f866c61bef4527ed48f302b375683af948649536eb0a382a60774094f18b

~~~~~python
"""AW3D30 离线累计升降计算，版本 1.3.0。"""
import argparse,hashlib,json,sys
from pathlib import Path
def entry():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('gpx',type=Path,help='原版轨迹文件')
 p.add_argument('--tiles',type=Path,help='原始 AW3D30 瓦片目录，文件名和校验值需与清单一致')
 opt=p.add_mutually_exclusive_group()
 opt.add_argument('--profile',type=Path,help='原线剖面 CSV，新文件')
 opt.add_argument('--check',action='store_true',help='对照平滑尺度及左右 3 米偏移')
 opt.add_argument('--blocks',type=Path,help='逐块复核 CSV，新文件，含尺度及偏移对照')
 args=p.parse_args()
 try:
  for file,expected in {'aw3d30.json': '873914356e84641630b823141f56765dafb28572b69fb4199745183429b9844e', 'models.json': 'e656a82981f9b082c41603d41222dcd4cd32fb67333c556d8ea42e32f5303829', 'config.json': 'f0f231c226900d77cb9a1dde5cfcd4c045898cfeb256c21e4c639ea356e841bd', 'choice.json': '0571b2e4f9cf48d4b3162440a4705d173e62036462b1e03501aab74879ddaff0', 'patch_models.json': '0fab64f0c29ac1396865755d65449c12f2a9e945617097326ca8fccc33e11dde', 'nets.json': '805895bb23ad1385b5420b864c2da19bab3f5d1d5f8ac84d316fbdca45524339', 'cfg.json': '08106bcb898127c822bdf2d0d735a12a7f5f1b03d83271a07ecf1ac9ec69db38'}.items():
   if hashlib.sha256((Path(__file__).resolve().parent/file).read_bytes()).hexdigest()!=expected:raise ValueError('模型文件校验失败 '+file)
  import single,run4,review
  from lxml.etree import XMLSyntaxError
  if args.tiles:single.use_tiles(args.tiles)
  try:lines=single.segments(args.gpx)
  except XMLSyntaxError as e:raise ValueError('GPX 无法解析') from e
  if args.check or args.blocks:
   result,rows=review.review(lines)
   result['version']=run4.VERSION
   if args.blocks:review.export(args.blocks,rows)
  else:
   result,rows=run4.run(lines)
   if args.profile:review.export(args.profile,rows)
  print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
 except (ValueError,OSError,TypeError,KeyError) as e:p.error(str(e))
if __name__=='__main__':entry()
~~~~~

## 早期/JAXA单源-04/audit4.py

原文 SHA-256 bac0d5f10b28a1986716c3ef0925659709261d100e90dfd1a6f3b9eb7c9d48f7

~~~~~python
from lab4 import *
def audit():
 summaries=read('scores.csv');refs=read('reference.csv')
 q={r['编号']:r for r in read(ROOT/'index.csv')};prior=read(J/'官方异常台账.csv')
 status={r['key']:r for r in read('reference_status.csv')}
 out=[]
 for r in read('complete.csv'):
  info=q[r['id']];k='X'+r['key'];stat=status[k]
  assert sha(ROOT/info['文件'])==info['sha256']
  item={n:info[n] for n in ['编号','赛事','年份','组别','文件','sha256','官方累计爬升米','官方累计下降米','升降依据','数据出处','原表出处','下载']}
  item.update(有效点数=int(stat['n'])-int(stat['missing']),缺测点=stat['missing'],既有疑点=' | '.join(t['问题ID'] for t in prior if t['编号']==r['id']))
  flags=[]
  for d,label,f in [('up','升','官方累计爬升米'),('down','降','官方累计下降米')]:
   v=float(info[f]);lim=max(50,v*.05);diff=[]
   for span in ['0','40','80','120']:
    z=next(t for t in refs if t['key']==k and t['span']==span)[d]
    item['参考'+span+label]=z;item['官方减参考'+span+label]=v-float(z) if z else ''
    if z:diff.append(v-float(z))
   for s in ['JAXA','NASA']:
    item[s+label]=next(t[d] for t in summaries if t['key']==k and t['source']==s and t['span']=='80' and t['model']=='4')
   if len(diff)!=4:continue
   if abs(diff[2])>lim:
    m=np.array(diff)*np.sign(diff[2])>lim
    flags.append(label+('跨尺度偏差' if m.all() else '平滑后持续偏差' if m[1:].all() else '尺度敏感'))
  item['问题ID']='IGN4-'+r['id'] if flags else ''
  item['判断']='、'.join(flags) if flags else '无全程参考，不判断' if stat['complete']=='0' else '80 米未超限'
  out.append(item)
 return out
def joined():
 v=read('replay.csv');lookup={r['id']:r for r in rows};out=[]
 for key,r in lookup.items():
  q=dict(编号=key,赛事=r['event'],地区=r['region'],公里=r['km'])
  for src in ['JAXA','NASA']:
   t=next(r for r in v if r['id']==key and r['source']==src)
   for k,label in [('80','主尺度'),('40','细尺度'),('120','宽尺度')]:
    q[src+label+'升']=t[k+'up'];q[src+label+'降']=t[k+'down']
  out.append(q)
 return out
if __name__=='__main__':
 out=audit();save('全程核查.csv',out)
 if P('replay.csv').exists():save('主样本两源.csv',joined())
 for q in out:print(q['编号'],q['判断'],q['缺测点'],q['官方累计爬升米'],q['参考80升'],q['JAXA升'])
~~~~~

## 早期/JAXA单源-04/data4.py

原文 SHA-256 1a100bd1a228ef9386b1bebb46ad76404f40a37966c4c0a322f34a1960a431de

~~~~~python
from lab4 import *
from features4 import context
def run():
 oldcheck()
 db=np.load(C/'blocks.npz');patch=np.load(C/'patches.npz')
 info={r['key']:r for r in read(C/'blocks.csv')}
 more=read(C/'ign.csv');meta=[];data={}
 for k,p in sorted(lines(),key=lambda v:tuple(np.floor(v[1][0]))):
  if k.startswith('third'):
   h,m=V3.field(p);z=[]
   for f in more:
    if f['index']!=k[5:]:continue
    assert int(f['start'])==len(z)
    for a in load(C/f['path'])['elevations']:
     assert a['measures'][0]['source_name']=='RGE Alti IGN'
     z.append(a['z'] if -500<a['z']<7000 else np.nan)
   z=np.array(z);g='third';km=dist(np.load(C/'holdout.npz')[k[5:]])[-1]/1000;tr=False
  else:
   r=info[k];h=np.vstack([db[k],patch[k]]);z=db[k+'_z'];g=r['group'];km=float(r['km'])
   tr=r['train']=='1' or g=='old'
  assert len(z)==2*len(p)-1
  a,bad=context(p,h)
  data[k]=np.vstack([h,a]);data[k+'_z']=z
  meta.append(dict(key=k,group=g,train=int(tr),km=km,n=len(p),missing=bad))
 save('data.csv',meta);np.savez_compressed('validated.npz',**data)
 print('records',len(meta),sum(r['train'] for r in meta))
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/features4.py

原文 SHA-256 b472864aae2397688899a80d90ebdc50b0f9db44eae2ead18a84f3659532a884

~~~~~python
"""Continuous terrain descriptors from the local DEM; no labels or spatial IDs."""
from pathlib import Path
import sys,os
D4=Path(__file__).resolve().parent
Third=(D4.parent if D4.parent.name=='高程研究' else Path(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-03'
sys.path.insert(0,str(Third))
import engine3a as V3
from single import *
from scipy.ndimage import gaussian_filter1d
x,y=np.mgrid[-4:5,-4:5].reshape(2,-1)
offsets=np.array([(i,j) for i,j in zip(x,y) if max(abs(i),abs(j))>2])
design=np.stack([np.ones_like(x),x,y,x*y,x*x,y*y],axis=1)
reg=np.linalg.pinv(design)
def context(p,h,sampler=sample,offset=(-3,6)):
 center=moved(p,*offset)
 scale=np.column_stack([111195*np.cos(np.deg2rad(center[:,1])),np.full(len(p),111195.)])
 pts=center[None]+offsets[:,None,:]*30/scale[None]
 outer=sampler(pts.reshape(-1,2)).reshape(len(offsets),len(p))
 v=np.empty((81,len(p)));mask=(np.maximum(abs(x),abs(y))>2)
 v[mask]=outer;v[~mask]=h[13:]
 bad=~np.isfinite(v).all(0)
 v[:,bad]=h[0,bad]
 return texture(v),int(bad.sum())
def texture(v):
 v=v-v[40]
 co=reg@v;res=v-design@co
 plane=v-design[:,1:3]@co[1:3];g=plane.reshape(9,9,-1)
 gx,gy=np.diff(g,axis=0),np.diff(g,axis=1)
 ax=np.diff(gx,axis=0);ay=np.diff(gy,axis=1)
 lap=ax[:,1:-1]+ay[1:-1];mag=abs(lap)
 amp=np.hypot(co[1],co[2]);curv=np.hypot(co[4]-co[5],co[3])
 w=co[4]+co[5]
 out=[co[0],amp,w,curv,co[1],co[2],abs(w),plane.mean(0),plane.std(0)]
 for a in [res,plane,lap.reshape(49,-1),mag.reshape(49,-1)]:
  s=a.std(0)
  out.extend([s,a.max(0),a.min(0),np.mean(((a-a.mean(0))/(1+s))**3,0)])
 out.extend([mag.mean((0,1)),mag[2:5,2:5].mean((0,1)),mag.mean((0,1))/(1+amp),res[40]/(1+res.std(0)),(res>2).mean(0),(res< -2).mean(0)])
 for width in [3,14]:
  out.extend([blur(z,width) for z in [co[0],w,amp,curv,abs(w),res.std(0),mag.mean((0,1)),mag.std((0,1)),abs(co[0])]])
 return np.stack(out)
def features(h):
 return np.column_stack([V3.features2(h[:38]),h[38:].T])
def field(p,sampler=sample,offset=(-3,6)):
 h,missing=V3.field(p,sampler,offset)
 desc,extra=context(p,h,sampler,offset)
 return np.vstack([h,desc]),missing+extra
~~~~~

## 早期/JAXA单源-04/fit4.py

原文 SHA-256 19514222a502b63593ee8f5ca25983d87838ef668f9764ed2f797490c371671d

~~~~~python
from lab4 import *
from features4 import features as design
from scipy.optimize import minimize
def dataset(seed):
 db=np.load('validated.npz');lens=[]
 rng=np.random.default_rng(seed);xx=[];ref=[];z0=[];pairs=[];step=0
 for r in read('data.csv'):
  if r['train']!='1':continue
  k=r['key'];h=db[k];z=smooth(db[k+'_z'],'tri',9)
  a=blur(h[0],1.05);n=len(a)
  count=min(n,520);start=rng.integers(n-count+1)
  sl=slice(start,start+count);t=z[2*start:2*(start+count)-1]
  xx.append(design(h)[sl]);ref.append(t[::2]);z0.append(a[sl])
  for s,skip,weight in [(3,3,.4),(10,6,.65),(25,7,1.0),(75,25,1.1),(200,80,1.2)]:
   l=np.arange(5+rng.integers(skip),count-s-5,skip);j=l+s
   bad=np.r_[0,np.cumsum(~np.isfinite(t))]
   valid=(bad[2*j+1]-bad[2*l])==0;l=l[valid];j=j[valid]
   v=np.r_[0,np.cumsum(np.nan_to_num(abs(np.diff(t))))]
   pairs.extend(zip(l+step,j+step,v[j*2]-v[l*2],np.full(len(l),weight)))
  step+=count;lens.append(count)
 X=np.vstack(xx);mu=X.mean(0);sd=X.std(0)+.0001
 X=np.column_stack([np.clip((X-mu)/sd,-5,5),np.ones(len(X))])
 return X,mu,sd,np.hstack(ref),np.hstack(z0),np.array(pairs).T,lens
def fit(seed,beta,dim=22,iterations=190):
 X,mu,sd,ref,z0,ps,lens=dataset(seed);l,r=ps[:2].astype(int);tvref,w=ps[2:]
 w=w/w.sum();truth=ref[r]-ref[l];n=len(X);print('training',seed,n,len(l),flush=True)
 from scipy.sparse import csr_matrix
 # Block diagonal convolution with reflected edges, plus its adjoint for the gradient.
 i=np.arange(n);start=np.repeat(np.cumsum(lens)-lens,lens);size=np.repeat(lens,lens)
 k=np.arange(-3,4);q=np.exp(-.5*(k/.85)**2);q/=q.sum()
 j=i[:,None]-start[:,None]+k[None];j=np.where(j<0,-j-1,j)
 j=np.where(j>=size[:,None],2*size[:,None]-j-1,j)+start[:,None]
 S=csr_matrix((np.tile(q,n),(np.repeat(i,7),j.ravel())),shape=(n,n))
 test=np.random.default_rng(2).normal(size=n)
 assert np.max(abs(S@test-np.concatenate([blur(v,.85) for v in np.split(test,np.cumsum(lens)[:-1])])))<1e-10
 def loss(params):
  a=params[:-dim].reshape(-1,dim);b=params[-dim:]
  u=np.tanh(X@a)
  y=z0+S@(u@b)
  d=np.diff(y);v=np.r_[0,np.cumsum(abs(d))]
  net=y[r]-y[l]-truth;total=v[r]-v[l]-tvref
  e0=np.nan_to_num(y-ref)
  n1=np.hypot(net,1.4);n2=np.hypot(total,1.2);n0=np.hypot(e0,2)
  def grad(g):return np.bincount(r,g,minlength=n)-np.bincount(l,g,minlength=n)
  dv=grad(w*total/n2);dd=-np.cumsum(dv)[:-1]*np.sign(d)
  g=grad(w*net/n1)+beta*(np.r_[0,dd]-np.r_[dd,0])+.18*e0/n0/n
  g=S.T@g
  da=X.T@((1-u*u)*g[:,None]*b)
  return w@(n1+beta*n2)+.18*n0.mean()+.00035*(params@params),np.r_[da.ravel(),g@u]+.0007*params
 p=np.random.default_rng(seed).normal(0,.055,(X.shape[1]+1,dim));p[-2]=.3;p[-1]=-1
 p=p.ravel();v=np.random.default_rng(42).normal(size=len(p));eps=1e-7
 assert abs((loss(p+eps*v)[0]-loss(p-eps*v)[0])/(2*eps)-loss(p)[1]@v)<1e-4
 res=minimize(loss,p,method='L-BFGS-B',jac=True,options={'maxiter':iterations,'maxcor':8})
 print(seed,res.fun,res.nit,res.message,flush=True)
 p=res.x
 return dict(mu=mu.tolist(),sd=sd.tolist(),w=p[:-dim].reshape(-1,dim).tolist(),v=p[-dim:].tolist(),beta=beta,seed=seed)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:models=list(pool.map(fit,[619,739,861],[.25,.75,1.2]))
 dump('nets.json',models)
~~~~~

## 早期/JAXA单源-04/freeze4.py

原文 SHA-256 7c690ae99991ccd13bfe27bda72061cd4245f904d95d9bfa8ec2c2a17a58a08c

~~~~~python
from lab4 import *
import model4 as M
import ast
def routes():
 for name in ('holdout','complete'):
  yield from np.load(name+'.npz').items()
def lock():
 assert not P('fit_lock.json').exists()
 oldcheck()
 r=read('selection.csv')[0]
 dump('cfg.json',dict(digest=sha('nets.json'),params=ast.literal_eval(r['params'])))
 seal('fit_lock.json','设计.md lab4.py model4.py features4.py freeze4.py fit4.py data4.py screen4.py data.csv validated.npz grid.csv selection.csv sample4.py full4.py holdout.npz holdout.csv complete.csv complete.npz nets.json cfg.json'.split())
def predictions():
 check('fit_lock.json')
 from comparator import nsample
 log=[];curves={}
 for s in ['JAXA','NASA']:
  for k,p in routes():
   km=dist(p)[-1]/1000 if not k.startswith('X') else float(next(r for r in read('complete.csv') if r['key']==k[1:])['km'])
   try:h,miss=M.field(p[::2]) if s=='JAXA' else M.field(p[::2],nsample,(0,0))
   except MissingData:
    log.append(dict(key=k,source=s,km=km,status='NoData',missing=''));continue
   levels=[baseline(h,km),jaxa.alternatives(h[:5],km)[1],E.profile(h[:13],km)[1],V3.profile(h[:38],km)[1],M.profile(h,km)[1]]
   for i,t in enumerate(levels):curves[s+'_'+k+'_'+str(i)]=t
   log.append(dict(key=k,source=s,km=km,status='ok',missing=miss))
 return curves,log
if __name__=='__main__':
 assert not any(P(f).exists() for f in ['ign','lock.json'])
 lock();v,a=predictions()
 np.savez_compressed('predictions.npz',**v)
 save('coverage.csv',a)
 seal('lock.json',['fit_lock.json','predictions.npz','coverage.csv'])
 print(len(v),[r for r in a if r['status']!='ok'])
~~~~~

## 早期/JAXA单源-04/full4.py

原文 SHA-256 e7a183ba66ea37740e971e5f27ee61666cd463773aa5c26674ed0d5ac34bb15a

~~~~~python
from lab4 import *
from scipy.spatial import cKDTree
from collections import defaultdict
def xyz(p):
 u,v=np.deg2rad(p.T)
 return 6371000*np.column_stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)])
def choose():
 co=np.load(W/'清单'/'coords.npz');mp=np.load(stage(1)/'timing_points.npz')
 past=[co[r['key']] for r in read(stage(2)/'regions.csv')+read(stage(3)/'routes.csv') if r['key'].isdigit()]
 past.extend(mp[r['key']] for r in read(stage(4)/'selected.csv'))
 past.extend(co[k] if k.isdigit() else mp[k[1:]] for k in [r['key'] for r in read(stage(10)/'holdout.csv')])
 q=np.load(stage(3)/'sampled.npz')
 past.extend(q[k+'_points'] for k in ['L137','L313','L636','AL10','AL21','AL42'])
 for file in ['new_sections.npz','reserved.npz']:
  db0=np.load(P2/file);past.extend(db0[k] for k in db0.files)
 for f in ['new.npz','confirm.npz']:
  db1=np.load(P3/f);past.extend(db1[k] for k in db1.files)
 for f in [C/'holdout.npz',J/'holdout.npz', B/'holdout.npz', B/'spain.npz',B/'development.npz']:
  db=np.load(f);past.extend(db[k] for k in db.files if f.name!='development.npz' or k.endswith('_p'))
 past.extend(co[k] for k in ['168','169'])
 tree=cKDTree(xyz(np.vstack(past)))

 db=np.load('holdout.npz');new=cKDTree(xyz(np.vstack(list(db.values()))))
 exclude={a['key'] for a in read(J/'references.csv')}
 cand=[];raw={}
 for r in rows:
  if r['region']!='法国' or not 40<=float(r['km'])<=80 or r['id'] in exclude:continue
  k=r['index'];q=co[k]
  if not (-5<q[:,0].min() and q[:,0].max()<9.7 and 42<q[:,1].min() and q[:,1].max()<51.2):continue
  d=dist(q);p=np.column_stack([np.interp(np.linspace(0,d[-1],2*round(d[-1]/20)+1),d,z) for z in q.T])
  if new.query(xyz(p),distance_upper_bound=150)[0].min()<150:continue
  frac=np.mean(tree.query(xyz(p),distance_upper_bound=150)[0]>=150)
  raw[k]=p;cand.append(dict(key=k,id=r['id'],event=r['event'],km=d[-1]/1000,fresh=frac))
 picks=[];trees=[]
 for a in sorted(cand,key=lambda z:(-z['fresh'],abs(z['km']-50))):
  if any(q['event']==a['event'] for q in picks):continue
  p=raw[a['key']]
  if any(t.query(xyz(p),distance_upper_bound=150)[0].min()<150 for t in trees):continue
  picks.append(a);trees.append(cKDTree(xyz(p)))
  if len(picks)==6:break
 save('complete.csv',picks);np.savez_compressed('complete.npz',**{'X'+a['key']:raw[a['key']] for a in picks})
 print(len(cand),len(picks),sum(r['km'] for r in picks))
if __name__=='__main__':choose()
~~~~~

## 早期/JAXA单源-04/ign4.py

原文 SHA-256 c464e76a256d16eb5597e1d4001d9f8a58e8adefe1c3e80e4987aa753bb4dd86

~~~~~python
from freeze4 import *
import fetch
from datetime import datetime
def download():
 check('lock.json');check('fit_lock.json')
 P('ign').mkdir(exist_ok=True)
 jobs=[(k,i,p[i:i+190]) for k,p in routes() for i in range(0,len(p),190)]
 print(len(jobs),flush=True)
 with fetch.ThreadPoolExecutor(5) as pool:out=[r for r in pool.map(fetch.task,jobs) if r]
 print(len(out));assert len(out)==len(jobs)
 save('ign.csv',out)
def ref():
 check('lock.json');check('fit_lock.json');meta=read('ign.csv')
 for k,p in routes():
  z=[]
  for r in meta:
   if r['index']!=k:continue
   assert sha(r['path'])==r['sha256'] and len(z)==int(r['start'])
   assert datetime.fromisoformat(r['utc']).timestamp()>load('lock.json')['utc']
   for u in load(r['path'])['elevations']:
    assert max(abs([u['lon'],u['lat']]-p[len(z)]))<1e-6
    z.append(u['z'] if u.get('measures') and u['measures'][0]['source_name']=='RGE Alti IGN' and -500<u['z']<7000 else np.nan)
  assert len(z)==len(p)
  yield k,np.array(z)
if __name__=='__main__':download()
~~~~~

## 早期/JAXA单源-04/kit_test.py

原文 SHA-256 995c5abe82fd461de384d6add66e0b195e58de4153a615f16bc7e23d49e61476

~~~~~python
from pathlib import Path as P
import json,os,subprocess,sys,shutil,tempfile,csv
def run():
 here=P(__file__).resolve().parent
 root=here.parents[1] if here.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])
 with tempfile.TemporaryDirectory() as td:
  tmp=P(td);kit=tmp/'JAXA';shutil.copytree(here/'JAXA',kit)
  tiles=kit/'tiles';tiles.mkdir()
  shutil.copyfile(root/'官方原版/mount-yun_100k-2026.gpx',tmp/'demo.gpx')
  env=os.environ.copy()
  for k in ['TRACKS_DIR','PYTHONPATH','PYTHONHOME']:env.pop(k,None)
  def invoke(*args,ok=True):
   a=subprocess.run([sys.executable,'-B','JAXA/terrain.py','demo.gpx',*args],capture_output=True,cwd=tmp,env=env,encoding='utf8')
   assert (a.returncode==0)==ok,a.stderr
   return json.loads(a.stdout) if ok else a.stderr
  assert '缺失' in invoke(ok=False)
  f=[]
  for key,r in json.loads((kit/'aw3d30.json').read_text(encoding='utf8')).items():
   x,y=map(int,key.split(','))
   if x in (110,111) and y==35:
    file=root/r['file'];shutil.copyfile(file,tiles/file.name);f.append(file.name)
  a=invoke('--profile','curve.csv');b=invoke('--blocks','review.csv')
  assert abs(a['up_m']-4515.118321)<1e-5 and abs(a['up_m']-b['totals']['main']['up_m'])<1e-6
  assert not b['missing_sides'] and b['block_count']==192
  initial=(tmp/'curve.csv').read_bytes()
  invoke('--profile','curve.csv',ok=False)
  assert initial==(tmp/'curve.csv').read_bytes()
  (kit/'nets.json').write_bytes(b'{}')
  assert '校验失败' in invoke(ok=False)
  print('PASS isolated GPX',f,a['up_m'],a['down_m'],b['block_count'])
if __name__=='__main__':run()
~~~~~

## 早期/JAXA单源-04/lab4.py

原文 SHA-256 7dd0ab4eba823fb469cb677376da7cd3e7844a794abf0bb3df42156e4e705e1e

~~~~~python
from pathlib import Path as P
import sys,os
WORK=P(__file__).resolve().parent
C=(WORK.parent if WORK.parent.name=='高程研究' else P(os.environ['TRACKS_DIR'])/'高程研究')/'JAXA单源-03'
sys.path.insert(0,str(C))
from lib3 import *
import engine3a as V3
from freeze import check,seal
def oldcheck():
 for folder in [C,B,J]:
  for f,d in load(folder/'manifest.json').items():assert sha(folder/f)==d,f
def lines():
 data=np.load(B/'development.npz')
 for r in read(B/'development.csv'):yield r['key'],data[r['key']+'_p']
 for prefix,f in [('old',J/'holdout.npz'),('FR',B/'holdout.npz'),('ES',B/'spain.npz'),('third',C/'holdout.npz')]:
  for k,p in np.load(f).items():yield prefix+k,p[::2]
~~~~~

## 早期/JAXA单源-04/model4.py

原文 SHA-256 d6ed1bfa2f4f09d28a38f01d84128c49e46da489efb2108bf42d7b750b3ab679

~~~~~python
"""Terrain experiment 1.3.0. Single-DEM profile estimator."""
from features4 import *
def prediction(h,models):
 x=features(h);v=[]
 for m in models:
  z=np.clip((x-m['mu'])/m['sd'],-5,5)
  v.append(np.tanh(np.column_stack([z,np.ones(len(z))])@m['w'])@m['v'])
 return blur(h[0],1.05)+blur(np.mean(v,0),.85)
def basis(h,km,nets):
 a=baseline(h,km);b=V3.profile(h[:38],km)[1]
 if len(a)<=51:return a,b,a,np.zeros(len(a))
 q=prediction(h,nets)
 z=V3.anchor(a,q)
 # Infer whether both profiles contain a turning point at the same scale.
 x=b-blur(b,2.8);v=z-blur(z,2.8)
 same=np.clip(2*x*v/(x*x+v*v+1),0,1)
 rough=blur(abs(np.gradient(blur(z,2.5))),7)
 gate=blur(same,1)/(1+(rough/3.)**2)
 return a,b,z,gate
def mix(h,components,wt,boost,control):
 a,b,z,gate=components
 if len(a)<=51:return a
 fade=np.clip((len(a)-51)/50,0,1);y=b+wt*fade*(z-b)
 v=y-blur(y,2.8)
 t=np.arange(len(a));edge=np.minimum(1,np.minimum(t,t[::-1])/10)
 new=y+fade*edge*(boost*gate+control*(1-gate))*v/(1+(v/3.)**2)
 return restore(h[0],new,min(tv(h[0]),tv(new)))
@lru_cache(None)
def settings():
 f=(D4/'nets.json').read_bytes()
 cfg=json.loads((D4/'cfg.json').read_text())
 if cfg['digest']!=hashlib.sha256(f).hexdigest():raise ValueError('网络权重不匹配')
 return json.loads(f),cfg['params']
def profile(h,km):
 nets,params=settings();parts=basis(h,km,nets)
 y=mix(h,parts,*params)
 out=[V3.E.scale(y,h[0],s) for s in [1.5,0.,-.8]]
 if not np.isfinite(out).all() or np.max(np.diff([tv(h[0])]+[tv(v) for v in out]))>1.e-6:raise ValueError('尺度检查失败')
 if np.max(abs(np.array(out)[:,[0,-1]]-h[0,[0,-1]]))>1.e-6:raise ValueError('端点检查失败')
 return out
~~~~~

## 早期/JAXA单源-04/pack4.py

原文 SHA-256 323c8880458db0bf5a0e42fab9258007566a00c2b800694d073ffbc40821df43

~~~~~python
"""Build the read-only AW3D30 calculation kit inside the research copy."""
from lab4 import *
def build():
 target=WORK/'JAXA'
 assert not target.exists();target.mkdir()
 def emit(name,s):
  with (target/name).open('x',encoding='utf8') as f:f.write(s)
 def code(p):return p.read_text(encoding='utf-8-sig')
 assets=[J/'aw3d30.json',B/'models.json',B/'config.json',C/'choice.json',C/'patch_models.json',WORK/'nets.json',WORK/'cfg.json']
 for p in assets:
  with (target/p.name).open('xb') as f:f.write(p.read_bytes())
 s=code(J/'single.py')
 s=s[:s.index('ROOT=')]+'''ROOT=next((p.parent for p in HOME.parents if p.name=="高程研究"),HOME)
TILES=(HOME/"tiles").resolve() if (HOME/"tiles").is_dir() else None
def use_tiles(folder):
 global TILES
 p=Path(folder).resolve(strict=True)
 if not p.is_dir():raise ValueError("无效的地形瓦片目录")
 tile.cache_clear();checked.cache_clear();TILES=p
'''+s[s.index('manifest='):]
 a=s.index(' file=(ROOT');b=s.index(' try:checked',a)
 s=s[:a]+''' if TILES is not None:
  file=(TILES/Path(r["file"]).name).resolve()
  if file.parent!=TILES:raise ValueError("无效地形路径")
 else:
  file=(ROOT/r["file"]).resolve()
  if not file.is_relative_to(ROOT.resolve()) or file.parent.name!="aw3d30-v3.2":raise ValueError("无效的 AW3D30 路径")
'''+s[b:]
 emit('single.py',s)
 for f in [B/'engine.py',C/'relief3.py',C/'patch3.py',C/'combine.py',C/'engine3a.py',WORK/'features4.py',WORK/'model4.py']:
  s='\n'.join(line for line in code(f).splitlines() if not line.startswith(('sys.path.','PREV=','PREVIOUS=','Third=')))+'\n'
  s=s.split('def build():')[0].split('def preset():')[0]
  emit(f.name,s)
 s=code(WORK/'run4.py');s=s[s.index('from model4'):s.index("if __name__")]
 s=s.replace(" or source not in ('JAXA','NASA')"," or source!='JAXA'").replace(" if source=='NASA':\n  from comparator import nsample\n","").replace(" if source=='JAXA' else field(p,nsample,(0,0))","")
 emit('run4.py',s)
 s=code(WORK/'review.py');s=s[:s.index("if __name__")]
 s=s[:s.index(" if source not")] + """ if source!='JAXA' or version!=4:raise ValueError('仅支持 JAXA 1.3.0')
 h,missing=r.field(p)
 return r.profile(h,length),missing
""" +s[s.index('def block('):]
 emit('review.py',s)
 cli=code(WORK/'portable_cli.py').replace('ASSET_MAP',repr({p.name:sha(p) for p in assets}))
 emit('terrain.py',cli)
 emit('requirements.txt',''.join(s+'\n' for s in code(W/'工具/requirements.txt').splitlines() if s and not s.startswith('requests')))
if __name__=='__main__':build()
~~~~~
