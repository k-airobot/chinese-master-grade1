// 한국어 과 데이터를 번역용 글로 뽑는다: node tools/en_export.js data2.js > ko2.txt
const fs=require('fs');global.window={};eval(fs.readFileSync(process.argv[2],'utf8'));
const o=[];for(const s of window.COURSE){o.push('# '+s.stage);for(const u of s.units){o.push('U '+u.name);for(const a of u.lessons){
 o.push(`@${a[0]} ${a[1]} | ${a[2]}`);if(/[가-힣]/.test(a[3]))o.push('S '+a[3]);
 a[4].forEach(x=>o.push(`L ${x[0]} | ${x[2]}`));
 a[5].split(';').forEach(w=>{const f=w.split('=');o.push(`W ${f[0]} ${f[1]}=${f[2]}`+(f[3]?' | '+f[3]:''))});
 (a[6]||[]).forEach(g=>o.push(`G ${g[0]} | ${g[1]}`))}}}
console.log(o.join('\n'));
