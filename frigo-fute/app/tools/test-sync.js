// node tools/test-sync.js — teste la synchronisation contre une fausse API qui respecte docs/api.md
const FFSync=require('../www/sync.js');let fail=0;
const ok=(l,c)=>{console.log((c?'OK   ':'FAIL ')+l);if(!c)fail++;};
function server(users){ // users: {login:{pass, items:Map}}
 let seq=1,clock=Date.parse('2026-12-10T10:00:00Z');const log=[];
 const fmt=t=>new Date(t).toISOString().slice(0,19).replace('T',' ');
 const f=async(url,o)=>{
  log.push(o.method+' '+url.split('/v1')[1]);
  const m=/^Basic (.+)$/.exec(o.headers.Authorization||'');const [u,p]=m?Buffer.from(m[1],'base64').toString().split(':'):[];
  const U=users[u];const res=(s,b)=>({status:s,ok:s<400,json:async()=>b});
  if(!U||U.pass!==p)return res(401,{code:'ff_not_logged_in'});
  const path=url.split('/v1')[1];const body=o.body?JSON.parse(o.body):null;clock+=1000;
  if(path.includes('shopping-items')){U.shop=U.shop||new Map();const q=path.split('?')[0];if(q==='/shopping-items'&&o.method==='GET'){}}
  if(path.startsWith('/shopping-items')){U.shop=U.shop||new Map();const sid=+path.split('?')[0].split('/')[2];
   if(o.method==='GET'){const all=[...U.shop.values()];return res(200,{data:all,meta:{total:all.length}});}
   if(o.method==='POST'){const id=seq++;const r=Object.assign({id,checked:false,category:'other'},body,{updated_at:fmt(clock)});U.shop.set(id,r);return res(201,{data:r});}
   if(!U.shop.has(sid))return res(404,{});
   if(o.method==='PUT'){return res(200,{data:Object.assign(U.shop.get(sid),body,{updated_at:fmt(clock)})});}
   if(o.method==='DELETE'){U.shop.delete(sid);return res(200,{data:{deleted:true}});}}
  if(path.startsWith('/items?')){const all=[...U.items.values()];return res(200,{data:all,meta:{total:all.length}});}
  if(path==='/items'&&o.method==='POST'){const id=seq++;const r=Object.assign({id,brand:'',barcode:''},body,{updated_at:fmt(clock)});U.items.set(id,r);return res(201,{data:r});}
  const id=+path.split('/')[2];
  if(!U.items.has(id))return res(404,{});
  if(o.method==='PUT'){const r=Object.assign(U.items.get(id),body,{updated_at:fmt(clock)});return res(200,{data:r});}
  if(o.method==='DELETE'){U.items.delete(id);return res(200,{data:{deleted:true}});}
 };
 return {f,log,tick:n=>clock+=n,clock:()=>clock};
}
(async()=>{
 const users={'a@b.fr':{pass:'pw-a',items:new Map()},'c@d.fr':{pass:'pw-c',items:new Map()}};
 const S=server(users);const mk=(u,p)=>({base:'https://x.test/',cred:{user:u,pass:p},fetch:S.f,currency:'EUR'});
 const now=()=>S.clock()+5000;
 const D={items:[{id:'l1',name:'Œufs',qty:6,unit:'',loc:'fridge',dtype:'useby',date:'2026-12-20',price:'',notes:'',updated:now()}],gone:[]};
 let st=await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('1re synchro : envoi de l’aliment local',st.pushed===1&&D.items[0].rid>0);
 ok('serveur : champs convertis (use_by, location)',[...users['a@b.fr'].items.values()][0].date_type==='use_by');
 st=await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('synchro sans changement : rien à faire',st.pushed===0&&st.pulled===0);
 // modif locale
 D.items[0].qty=4;D.items[0].updated=S.clock()+5000;
 st=await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('modification locale envoyée',st.pushed===1&&users['a@b.fr'].items.get(D.items[0].rid).quantity===4);
 // modif serveur (autre appareil)
 users['a@b.fr'].items.get(D.items[0].rid).quantity=2;users['a@b.fr'].items.get(D.items[0].rid).updated_at=new Date(S.clock()+60000).toISOString().slice(0,19).replace('T',' ');
 st=await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('modification serveur récupérée',st.pulled===1&&D.items[0].qty===2);
 // nouvel appareil
 const D2={items:[],gone:[]};await FFSync.run(D2,mk('a@b.fr','pw-a'));
 ok('2e appareil : récupère les aliments',D2.items.length===1&&D2.items[0].name==='Œufs'&&D2.items[0].dtype==='useby');
 // suppression locale
 D.gone.push(D.items[0].rid);D.items=[];
 st=await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('suppression locale propagée au serveur',users['a@b.fr'].items.size===0);
 await FFSync.run(D2,mk('a@b.fr','pw-a'));
 ok('suppression propagée au 2e appareil',D2.items.length===0);
 // isolation
 const D3={items:[],gone:[]};await FFSync.run(D3,mk('c@d.fr','pw-c'));
 ok('autre compte : liste vide',D3.items.length===0);
 // courses
 D.shop=[{id:'s1',name:'Lait',cat:'dairy',done:false,updated:S.clock()+5000}];
 await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('course envoyée au serveur',users['a@b.fr'].shop.size===1&&D.shop[0].rid>0);
 D.shop[0].done=true;D.shop[0].updated=S.clock()+5000;await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('case cochée synchronisée',[...users['a@b.fr'].shop.values()][0].checked===true);
 const D4={items:[],shop:[],gone:[],goneShop:[]};await FFSync.run(D4,mk('a@b.fr','pw-a'));
 ok('2e appareil reçoit la course cochée',D4.shop.length===1&&D4.shop[0].done===true&&D4.shop[0].cat==='dairy');
 D.goneShop.push(D.shop[0].rid);D.shop=[];await FFSync.run(D,mk('a@b.fr','pw-a'));
 ok('course supprimée côté serveur',users['a@b.fr'].shop.size===0);
 // erreurs
 let e;try{await FFSync.run({items:[],gone:[]},mk('a@b.fr','faux'));}catch(x){e=x;}
 ok('mauvais identifiants → erreur auth',e&&e.code==='auth');
 ok('en-tête Basic envoyé, jamais en clair dans l’URL',S.log.every(l=>!l.includes('pw-a')));
 // connect
 const c=await FFSync.connect('https://x.test','a@b.fr','pw','Pixel',async()=>({ok:true,status:201,json:async()=>({data:{username:'a@b.fr',app_password:'abcd efgh'}})}));
 ok('connect : renvoie identifiant + mot de passe d’application',c.user==='a@b.fr'&&c.pass==='abcd efgh');
 process.exit(fail?1:0);
})();
