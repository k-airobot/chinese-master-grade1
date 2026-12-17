// en/enN.txt(영어 번역)를 검사하고 en/dataN.en.js 로 만든다: node tools/en_build.js data2.js en/en2.txt
const fs=require('fs');global.window={};eval(fs.readFileSync(process.argv[2],'utf8'));
const txt=fs.readFileSync(process.argv[3],'utf8').split('\n').map(s=>s.trim()).filter(s=>s&&!s.startsWith('#'));
const E={},U=[],err=[];let cur=null;
for(const s of txt){const k=s[0],v=s.slice(k==='@'?1:2).trim();
 if(k==='U')U.push(v);
 else if(k==='@'){const m=v.match(/^(\S+)\s+(.*)$/);cur=E[m[1]]={t:m[2],l:[],w:[],g:[],x:[]}}
 else if(!cur)err.push('no lesson: '+s);
 else if(k==='S')cur.s=v;
 else if(k==='L')cur.l.push(v);
 else if(k==='W'){const i=v.indexOf('=');const h=v.slice(0,i).trim(),r=v.slice(i+1);const [m,x]=r.split(' | ');cur.w.push({h,m:m.trim(),x:x&&x.trim()})}
 else if(k==='X'){const i=v.indexOf('=');const h=v.slice(0,i).trim(),r=v.slice(i+1);const [m,x]=r.split(' | ');cur.x.push({h,m:m.trim(),x:x&&x.trim()})}
 else if(k==='G'){const i=v.indexOf(' | ');if(i<0)err.push('G no |: '+s);cur.g.push([v.slice(0,i),v.slice(i+3)])}
 else err.push('bad line: '+s)}
const out={},units={};let ui=0;
for(const s of window.COURSE)for(const u of s.units){if(U[ui]==null)err.push('missing U for '+u.name);else units[u.name]=U[ui];ui++;
 for(const a of u.lessons){const e=E[a[0]];if(!e){err.push('missing lesson '+a[0]);continue}
  if(e.l.length!==a[4].length)err.push(a[0]+' L '+e.l.length+'/'+a[4].length);
  const ws=a[5].split(';').map(w=>w.split('='));
  if(e.w.length!==ws.length)err.push(a[0]+' W '+e.w.length+'/'+ws.length);
  ws.forEach((f,i)=>{const w=e.w[i];if(!w)return;if(w.h!==f[0])err.push(a[0]+' W#'+i+' '+w.h+'≠'+f[0]);if(!w.m)err.push(a[0]+' W empty '+f[0]);if(f[3]&&!w.x)err.push(a[0]+' X missing '+f[0])});
  const xs=a[7]?a[7].split(';').map(w=>w.split('=')):[];if(e.x.length!==xs.length)err.push(a[0]+' X '+e.x.length+'/'+xs.length);
  xs.forEach((f,i)=>{const w=e.x[i];if(w&&w.h!==f[0])err.push(a[0]+' X#'+i+' '+w.h+'≠'+f[0])});
  if(e.g.length!==(a[6]||[]).length)err.push(a[0]+' G '+e.g.length+'/'+(a[6]||[]).length);
  if(/[가-힣]/.test(a[3])&&!e.s)err.push(a[0]+' S missing');
  const all=JSON.stringify(e);if(/[가-힣]/.test(all))err.push(a[0]+' has Korean');
  out[a[0]]={t:e.t,l:e.l,w:e.w.map((w,i)=>w.x?[w.m,ws[i][3].replace(/\s*[가-힣(].*$/,'')+' '+w.x]:[w.m]),g:e.g};if(e.s)out[a[0]].s=e.s;if(xs.length)out[a[0]].x=e.x.map((w,i)=>w.x?[w.m,xs[i][3].replace(/\s*[가-힣(].*$/,'')+' '+w.x]:[w.m])}}
if(U.length!==ui)err.push('U count '+U.length+'/'+ui);
for(const id in E)if(!out[id]&&!err.some(x=>x.includes(id)))err.push('extra lesson '+id);
if(err.length){console.error(err.slice(0,60).join('\n'));console.error(err.length+' problems');process.exit(1)}
const name=process.argv[2].replace(/^.*\//,'').replace('.js','.en.js');
fs.writeFileSync('en/'+name,'/* English translation for '+process.argv[2]+' */\nwindow.EN=Object.assign(window.EN||{},'+JSON.stringify(out)+');\nwindow.EN_UNIT=Object.assign(window.EN_UNIT||{},'+JSON.stringify(units)+');\n');
console.log('ok',Object.keys(out).length,'lessons ->','en/'+name);
