const CACHE='zh-master-1-v21';
const FILES=['./','./index.html','./data.js','./data2.js','./data3.js','./data4.js','./data5.js','./data6.js','./data7.js','./data8.js','./data9.js','./data10.js','./data11.js','./data12.js','./dataK1.js','./dataK2.js','./dataK3.js','./dataK4.js','./dataK5.js','./dataK6.js','./en/data.en.js','./en/data2.en.js','./en/data3.en.js','./en/data4.en.js','./en/data5.en.js','./en/data6.en.js','./en/data7.en.js','./en/data8.en.js','./en/data9.en.js','./en/data10.en.js','./en/data11.en.js','./en/data12.en.js','./en/dataK1.en.js','./en/dataK2.en.js','./en/dataK3.en.js','./en/dataK4.en.js','./en/dataK5.en.js','./en/dataK6.en.js','./privacy.html','./manifest.json','./icon-192.png','./icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const put=(req,res)=>{if(res&&res.ok){const cp=res.clone();caches.open(CACHE).then(c=>c.put(req,cp))}return res};
self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;const url=new URL(req.url);
 if(url.origin===location.origin&&url.pathname.includes('/audio/')&&url.pathname.endsWith('.mp3')){
  e.respondWith(caches.match(req).then(r=>r||fetch(req).then(res=>put(req,res))));return}
 if(url.origin===location.origin||url.hostname.startsWith('fonts.')){
  e.respondWith(fetch(req).then(res=>put(req,res)).catch(()=>caches.match(req).then(r=>r||caches.match('./index.html'))))}});
