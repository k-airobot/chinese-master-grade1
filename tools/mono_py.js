// 앱 데이터(data*.js)에서 한 글자 낱말의 병음을 모아 가장 많이 쓰인 읽기를 JSON으로 출력한다 (tools/short_tts.py 가 쓴다).
const fs=require('fs'),path=require('path');const R=path.join(__dirname,'..');global.window={};const C={};
const HAS_TONE=/[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]/;
const add=(w,p)=>{w=(w||'').trim();p=(p||'').trim().toLowerCase();if(!/^[\u4e00-\u9fff]$/.test(w)||!/^[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]+$/.test(p))return;
  const c=C[w]=C[w]||{};c[p]=(c[p]||0)+(HAS_TONE.test(p)?2:1)};
const walk=o=>{if(typeof o==='string'){for(const s of o.split(';')){const f=s.split('=');if(f.length>=3)add(f[0],f[1])}}
  else if(Array.isArray(o)){if(typeof o[0]==='string'&&typeof o[1]==='string')add(o[0],o[1]);o.forEach(walk)}
  else if(o&&typeof o==='object')Object.values(o).forEach(walk)};
for(const f of fs.readdirSync(R).filter(f=>/^data.*\.js$/.test(f))){eval(fs.readFileSync(path.join(R,f),'utf8'));walk(window)}
const out={};for(const w in C)out[w]=Object.entries(C[w]).sort((a,b)=>b[1]-a[1])[0][0];
process.stdout.write(JSON.stringify(out));
