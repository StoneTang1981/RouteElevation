import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const mod = new WebAssembly.Module(readFileSync('web/route_elevation.wasm'));
console.log(WebAssembly.Module.imports(mod), WebAssembly.Module.exports(mod));
let missing = false;
const imports = {env:{re_sample:(x,y)=>missing ? NaN :
    200+3*Math.abs(x%34-17)+2*Math.abs(y%18-9)+(x+y)%5,
    emscripten_notify_memory_growth:()=>{}},wasi_snapshot_preview1:{
      environ_sizes_get(count,size) {
        const memory = new DataView(e.memory.buffer);
        memory.setUint32(count,0,true);
        memory.setUint32(size,0,true);
        return 0;
      },
      environ_get:()=>0,
      proc_exit:status=>{throw Error("exit "+status)}
    }};
const e = new WebAssembly.Instance(mod,imports).exports;
e._initialize();
assert.equal(e.re_abi(),1);
for (const b of [false,true]) {
  const bytes=readFileSync(b?'models/324B.e15':'models/324C.e15');
  const p=e.malloc(bytes.length),xy=e.malloc(42*8),s=e.malloc(48),h=e.malloc(278*8);
  new Uint8Array(e.memory.buffer,p,bytes.length).set(bytes);
  const model=e.re_load(p,bytes.length);
  assert.ok(model);
  new Uint8Array(e.memory.buffer,p,1)[0]^=1;
  assert.equal(e.re_load(p,bytes.length),0);
  e.free(p);
  const v=new Float64Array(e.memory.buffer,xy,42);
  for(let i=0;i<=20;i++){v[2*i]=(36900+9*i)/3600;v[2*i+1]=(72900+3*i)/3600;}
  assert.equal(e.re_run(model,xy,21,0,0,s,h,278),278);
  const stats=[...new Float64Array(e.memory.buffer,s,6),new Float64Array(e.memory.buffer,h,278)[139]];
  console.log(stats);
  const ref=[5535.28415569,b?218.54820489:205.95263174,b?244.94637675:232.35080360,b?5556.90462828:5554.88875356,1,278,b?249.79656836:248.55660739];
  assert.ok(stats.every((x,i)=>Math.abs(x-ref[i])<1e-5));
  missing=true;
  assert.equal(e.re_run(model,xy,21,0,0,s,h,278),-2);
  missing=false;
  e.re_release(model);
  for(const ptr of [xy,s,h]) e.free(ptr);
}
