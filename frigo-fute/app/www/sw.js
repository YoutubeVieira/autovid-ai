// Hors ligne : met en cache les fichiers de l'application (jamais les appels réseau vers un serveur).
const V='ff-v1';const FILES=['./','./index.html','./style.css','./app.js','./i18n.js','./recipes.js','./sync.js','./manifest.webmanifest','./img/icon-192.png','./img/icon-512.png','./img/accueil.jpg','./img/vide-frigo.jpg','./img/vide-recettes.jpg','./img/vide-courses.jpg','./img/vide-budget.jpg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));});
