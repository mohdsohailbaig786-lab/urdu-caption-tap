'use strict';
importScripts('./version.js');
const CACHE='uct-shell-'+globalThis.UCT_VERSION+'-export-header', ROOT=self.registration.scope;
const SHELL=['./','index.html','style.css','version.js','app.js','NotoNastaliqUrdu.ttf'];
self.addEventListener('install', e=>e.waitUntil((async()=>{
  const cache=await caches.open(CACHE);
  await cache.addAll(SHELL.map(path=>new Request(new URL(path,ROOT),{cache:'reload'})));
  await self.skipWaiting();
})()));
self.addEventListener('activate', e=>e.waitUntil((async()=>{
  for(const name of await caches.keys()) if(name.startsWith('uct-shell-')&&name!==CACHE) await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||!u.href.startsWith(ROOT))return;
  const relative=u.href.slice(ROOT.length);
  const path=u.pathname.slice(new URL(ROOT).pathname.length);
  let key;
  if(e.request.mode==='navigate'&&(path===''||path==='index.html')) key='./';
  else if(SHELL.includes(relative)) key=relative;
  else return;
  e.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    const cached=await cache.match(new URL(key,ROOT));
    return cached||fetch(e.request);
  })());
});