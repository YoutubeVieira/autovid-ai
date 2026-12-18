// node tools/build-page.js — régénère les deux aperçus de la page WordPress avec l'application actuelle (tout en un seul fichier).
const fs=require('fs'),path=require('path');
const W=path.resolve(__dirname,'../www'),P=path.resolve(__dirname,'../../page');
const rd=f=>fs.readFileSync(path.join(W,f),'utf8');
const uri=f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(path.join(W,f)).toString('base64');
let html=rd('index.html');
html=html.replace(/<link rel="manifest"[^>]*>\n?/,'').replace(/<link rel="apple-touch-icon"[^>]*>\n?/,'')
 .replace(/<script>if\('serviceWorker'[^\n]*<\/script>\n?/,'')
 .replace('<link rel="stylesheet" href="style.css">',()=>'<style>'+rd('style.css')+'</style>')
 .replace(/<script src="([^"]+)"><\/script>/g,(m,f)=>'<script>'+rd(f).replace(/<\/script/gi,'<\\/script')+'</script>');
html=html.replace("const l=(navigator.language||'fr').slice(0,2)","const l='fr'"); // la page démarre en français
html=html.replace(/img\/([\w-]+\.(?:jpg|png))/g,(m,f)=>uri('img/'+f));
html=html.replace('<html lang="fr">','<html lang="fr">');
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#x27;');
const srcdoc=esc(html);
for(const f of ['frigo-fute-page.html','apercu.html']){
 let s=fs.readFileSync(path.join(P,f),'utf8');let n=0;
 s=s.replace(/srcdoc="[^"]*"/g,()=>{n++;return 'srcdoc="'+srcdoc+'"';});
 fs.writeFileSync(path.join(P,f),s);console.log(f,n,'aperçus remplacés,',(s.length/1024|0)+' Ko');
}
