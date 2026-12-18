'use strict';
const KEY='ff_data_v1';
const LOCS=['fridge','freezer','pantry'];
const CATS=['produce','meat','dairy','grocery','frozen','drinks','hygiene','cleaning','other'];
const CUR={EUR:'€',USD:'$',BRL:'R$'};
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s||'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae').normalize('NFD').replace(/[̀-ͯ]/g,'');
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const today=()=>new Date().toISOString().slice(0,10);

function defaults(){const l=(navigator.language||'fr').slice(0,2);return{lang:['fr','en','pt'].includes(l)?l:'en',currency:l==='pt'?'BRL':l==='fr'?'EUR':'USD',budget:400,items:[],shop:[],expenses:[],gone:[],goneShop:[],cloud:null};}
let D=load(); let tab='fridge'; let loc='fridge'; let q=''; let rtab='cook';
let MEM='{}';
function load(){try{return Object.assign(defaults(),JSON.parse(localStorage.getItem(KEY)||'{}'));}catch(e){return defaults();}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(D));}catch(e){MEM=JSON.stringify(D);}}
const T=k=>(I18N[D.lang][k]??I18N.fr[k]??k);
const money=n=>(Number(n)||0).toFixed(2)+' '+CUR[D.currency];

function days(date){if(!date)return null;return Math.round((new Date(date+'T00:00:00')-new Date(today()+'T00:00:00'))/864e5);}
function badge(it){const d=days(it.date);
 if(d===null)return`<span class="badge na">?</span>`;
 if(d<0)return`<span class="badge bad">⚠ ${esc(T('d_expired'))}</span>`;
 if(d===0)return`<span class="badge warn">⚠ ${esc(T('d_today'))}</span>`;
 return`<span class="badge ${d<=3?'warn':'ok'}">${d<=3?'⚠ ':''}${esc(T('d_left').replace('{n}',d))}</span>`;}

const TABS=[['fridge','🧊','fridge'],['recipes','🍳','recipes'],['shopping','🛒','shopping'],['budget','💶','budget'],['profile','👤','profile']];
function render(){
 document.documentElement.lang=D.lang;
 $('#subtitle').textContent=D.items.length+' '+T('items');
 $('#nav').innerHTML=TABS.map(([id,ic,k])=>`<button data-tab="${id}" ${tab===id?'aria-current="page"':''}><span aria-hidden="true">${ic}</span>${esc(T(k))}</button>`).join('');
 const v=$('#view');
 v.innerHTML=({fridge:vInv,recipes:vRec,shopping:vShop,budget:vBud,profile:vProf})[tab]();
}
function vInv(){
 const list=D.items.filter(i=>i.loc===loc&&(!q||norm(i.name).includes(norm(q)))).sort((a,b)=>(a.date||'9999').localeCompare(b.date||'9999'));
 return`<div class="seg" role="group">${LOCS.map(l=>`<button data-loc="${l}" aria-pressed="${loc===l}">${esc(T(l))}</button>`).join('')}</div>
 <input id="q" type="search" placeholder="${esc(T('search'))}" value="${esc(q)}" aria-label="${esc(T('search'))}" style="margin-top:10px">
 ${list.length?list.map(i=>`<div class="card"><div class="row"><div><b>${esc(i.name)}</b><div class="small">${esc(i.qty)} ${esc(i.unit)}${i.date?' · '+esc(i.date):''}</div></div>${badge(i)}</div>
 <div class="row" style="margin-top:8px"><span class="q"><button data-act="dec" data-id="${i.id}" aria-label="−">−</button> <button data-act="inc" data-id="${i.id}" aria-label="+">+</button></span>
 <span><button class="btn alt" data-act="edit" data-id="${i.id}">${esc(T('edit'))}</button></span></div></div>`).join(''):`<div class="emptyx"><img src="img/vide-frigo.jpg" alt="" width="160" height="160"><p class="small">${esc(T('empty'))}</p></div>`}
 <div class="disc">${esc(T('safety'))}</div><button class="fab" data-act="new" aria-label="${esc(T('add'))}">+</button>`;
}
function itemForm(it){it=it||{name:'',qty:1,unit:'',loc,dtype:'useby',date:'',price:'',notes:''};
 $('#modal').hidden=false;$('#modal').innerHTML=`<form class="sheet" id="f"><h2>${esc(it.id?T('edit'):T('add'))}</h2>
 <label>${esc(T('name'))}<input name="name" required maxlength="80" value="${esc(it.name)}"></label>
 <div class="row"><label style="flex:1">${esc(T('qty'))}<input name="qty" type="number" step="any" min="0" value="${esc(it.qty)}"></label><label style="flex:1">${esc(T('unit'))}<input name="unit" maxlength="12" value="${esc(it.unit)}"></label></div>
 <label>${esc(T('location'))}<select name="loc">${LOCS.map(l=>`<option value="${l}" ${it.loc===l?'selected':''}>${esc(T(l))}</option>`).join('')}</select></label>
 <label>${esc(T('dtype'))}<select name="dtype"><option value="useby" ${it.dtype==='useby'?'selected':''}>${esc(T('useby'))}</option><option value="bestbefore" ${it.dtype==='bestbefore'?'selected':''}>${esc(T('bestbefore'))}</option><option value="unknown" ${it.dtype==='unknown'?'selected':''}>${esc(T('unknown'))}</option></select></label>
 <label>${esc(T('date'))}<input name="date" type="date" value="${esc(it.date)}"></label>
 <label>${esc(T('price'))}<input name="price" type="number" step="0.01" min="0" value="${esc(it.price)}"></label>
 <label>${esc(T('notes'))}<textarea name="notes" maxlength="300">${esc(it.notes)}</textarea></label>
 <div class="row"><button class="btn" type="submit">${esc(T('save'))}</button><button class="btn alt" type="button" data-act="close">${esc(T('cancel'))}</button>${it.id?`<button class="btn danger" type="button" data-act="del" data-id="${it.id}">${esc(T('del'))}</button>`:''}</div></form>`;
 $('#f').onsubmit=e=>{e.preventDefault();const f=Object.fromEntries(new FormData(e.target));
  const o={name:f.name.trim(),qty:Number(f.qty)||0,unit:f.unit.trim(),loc:f.loc,dtype:f.dtype,date:f.dtype==='unknown'?'':f.date,price:f.price===''?'':Number(f.price),notes:f.notes.trim()};
  if(it.id)Object.assign(D.items.find(x=>x.id===it.id),o,{updated:Date.now()});else D.items.push(Object.assign({id:uid(),created:Date.now(),updated:Date.now()},o));
  if(!it.id&&o.price!==''&&o.price>0)D.expenses.push({id:uid(),date:today(),amount:o.price,cat:'grocery',label:o.name});
  save();loc=o.loc;closeModal();render();};
}
function closeModal(){$('#modal').hidden=true;$('#modal').innerHTML='';}

const STOPW=new Set(['de','d','du','des','la','le','les','en','a','au','aux','et']);
const stemW=t=>t.length>3&&/[sx]$/.test(t)?t.slice(0,-1):t;
const toks=s=>new Set(String(s||'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae').normalize('NFD').replace(/[\u0300-\u036f]/g,'').split(/[^a-z0-9]+/).filter(t=>t&&!STOPW.has(t)).map(stemW));
const INGSETS=Object.keys(ING).map(k=>[k,['fr','en','pt'].map(l=>toks(ING[k][l]))]);
function matchKey(name){const it=toks(name);let best=null,size=0;INGSETS.forEach(([k,sets])=>sets.forEach(s=>{if(s.size&&s.size>size&&[...s].every(t=>it.has(t))){best=k;size=s.size;}}));return best?[best]:[];}
function stock(){const s=new Map();D.items.forEach(i=>{if(i.qty>0)matchKey(i.name).forEach(k=>s.set(k,Math.min(s.get(k)??9e9,days(i.date)??9e9)));});return s;}
const DIETS=[['all',0],['gf',1],['lf',2],['ef',4],['sf',16],['nf',32],['veg',64],['light',128]];
const SAMPLE=['carotte','pomme_de_terre','oignon','courgette','tomate','oeuf','riz','pomme','banane'];
let shown=40;
function recCard(x){const {r,have,miss,urg}=x;const L=D.lang,st=r.s[L]||r.s.fr,k=r.k;
 return`<div class="card"><div class="row"><b>${esc(r.n[L])}</b>${urg<=3?`<span class="badge warn">${esc(T('useSoon'))}</span>`:''}</div>
 <div class="small">${esc(RCAT[r.c]?RCAT[r.c][L]:r.c)} · ${r.serv} ${esc(T('servings'))} · ${r.min} ${esc(T('min'))} · ~${esc(money(r.cost*(D.currency==='EUR'?1:D.currency==='USD'?1.1:6)))} ${esc(T('perPortion'))}</div>
 <div class="small">🔥 ${k[0]} kcal · ${esc(T('fat'))} ${k[1]} g · ${esc(T('sugar'))} ${k[2]} g · ${esc(T('salt'))} ${k[3]} g · ${esc(T('lactose'))} ${k[4]} g <i>(${esc(T('perPortion'))})</i></div>
 ${have.length?`<p>✅ ${esc(have.map(i=>ING[i][L]).join(', '))}</p>`:''}${miss.length?`<p>❌ ${esc(T('missing'))} : ${esc(miss.map(i=>ING[i][L]).join(', '))}</p><button class="btn alt" data-act="addmiss" data-id="${r.id}">${esc(T('addMissing'))}</button>`:''}
 <details><summary>${esc(T('steps'))}</summary>${r.s[L]?'':`<p class="small">${esc(T('frOnly'))}</p>`}<ol>${st.map(s=>`<li>${esc(s)}</li>`).join('')}</ol></details></div>`;}
function vRec(){
 const st=stock(),diet=D.diet||'all',mk=(DIETS.find(d=>d[0]===diet)||[0,0])[1];
 let rows=RECIPES.filter(r=>(r.tg&mk)===mk).map(r=>{const have=r.ing.filter(k=>st.has(k)),miss=r.ing.filter(k=>!st.has(k));return{r,have,miss,urg:Math.min(...have.map(k=>st.get(k)),9e9)};});
 const cook=rows.filter(x=>x.have.length&&!x.miss.length).sort((a,b)=>a.urg-b.urg||b.have.length-a.have.length);
 const alm=rows.filter(x=>x.have.length&&x.miss.length&&x.miss.length<=2).sort((a,b)=>a.miss.length-b.miss.length||a.urg-b.urg);
 const all=rows.slice().sort((a,b)=>a.r.cost-b.r.cost);
 const sel=rtab==='cook'?cook:rtab==='almost'?alm:all;
 const q2=norm(q);const list=(rtab==='all'&&q2?sel.filter(x=>norm(x.r.n[D.lang]).includes(q2)):sel);
 const chips=DIETS.map(([id])=>`<button class="chip" data-diet="${id}" aria-pressed="${diet===id}">${esc(T('diet_'+id))}</button>`).join('');
 return`<div class="seg"><button data-rtab="cook" aria-pressed="${rtab==='cook'}">${esc(T('cookable'))} (${cook.length})</button><button data-rtab="almost" aria-pressed="${rtab==='almost'}">${esc(T('almost'))} (${alm.length})</button><button data-rtab="all" aria-pressed="${rtab==='all'}">${esc(T('allRec'))} (${all.length})</button></div>
 <div class="chips" role="group" aria-label="${esc(T('diet'))}">${chips}</div>
 ${rtab==='all'?`<input id="q" type="search" placeholder="${esc(T('search'))}" value="${esc(q)}" aria-label="${esc(T('search'))}" style="margin-top:8px">`:''}
 ${!D.items.length&&rtab!=='all'?`<div class="card"><p class="small">${esc(T('noRecipes'))}</p><button class="btn" data-act="sample">${esc(T('sample'))}</button> <button class="btn alt" data-rtab="all">${esc(T('seeAll'))}</button></div>`:
 list.length?list.slice(0,shown).map(recCard).join('')+(list.length>shown?`<button class="btn alt" data-act="more">${esc(T('more'))} (${list.length-shown})</button>`:''):`<div class="emptyx"><img src="img/vide-recettes.jpg" alt="" width="160" height="160"><p class="small">${esc(T('empty'))}</p></div>`}
 <div class="disc">${esc(T('allergen'))}<br>${esc(T('estNote2'))}</div>`;
}
function vShop(){
 const groups=CATS.map(c=>[c,D.shop.filter(s=>s.cat===c)]).filter(g=>g[1].length);
 return`<form id="sf" class="card"><div class="row"><input name="name" required maxlength="80" placeholder="${esc(T('quickAdd'))}" aria-label="${esc(T('quickAdd'))}" style="margin:0"><select name="cat" style="width:auto;margin:0" aria-label="${esc(T('category'))}">${CATS.map(c=>`<option value="${c}">${esc(T('cats')[c])}</option>`).join('')}</select><button class="btn" aria-label="${esc(T('add'))}">+</button></div></form>
 ${groups.map(([c,l])=>`<h3>${esc(T('cats')[c])}</h3>`+l.map(s=>`<div class="card chk ${s.done?'done':''}"><input type="checkbox" data-act="tick" data-id="${s.id}" ${s.done?'checked':''} aria-label="${esc(s.name)}"><span class="n" style="flex:1">${esc(s.name)}</span></div>`).join('')).join('')||`<div class="emptyx"><img src="img/vide-courses.jpg" alt="" width="160" height="160"><p class="small">${esc(T('empty'))}</p></div>`}
 ${D.shop.some(s=>s.done)?`<button class="btn" data-act="clear">${esc(T('clearBought'))}</button>`:''}`;
}
const monthKey=d=>d.slice(0,7);
function vBud(){
 const now=today(),mk=monthKey(now);const pd=new Date();pd.setMonth(pd.getMonth()-1);const pk=monthKey(pd.toISOString());
 const sum=k=>D.expenses.filter(e=>monthKey(e.date)===k).reduce((a,e)=>a+e.amount,0);
 const spent=sum(mk),prev=sum(pk),pct=Math.min(100,D.budget?spent/D.budget*100:0);
 const by={};D.expenses.filter(e=>monthKey(e.date)===mk).forEach(e=>by[e.cat]=(by[e.cat]||0)+e.amount);
 const R=70,C=2*Math.PI*R;
 return`<div class="card" style="text-align:center"><svg viewBox="0 0 180 180" width="180" role="img" aria-label="${esc(T('spent'))} ${esc(money(spent))}"><circle cx="90" cy="90" r="${R}" fill="none" stroke="#e6e0d2" stroke-width="18"/><circle cx="90" cy="90" r="${R}" fill="none" stroke="${spent>D.budget?'#B3261E':'#173F35'}" stroke-width="18" stroke-dasharray="${C*pct/100} ${C}" transform="rotate(-90 90 90)"/><text x="90" y="88" text-anchor="middle" font-size="12">${esc(T('spent'))}</text><text x="90" y="110" text-anchor="middle" font-size="20" font-weight="700">${esc(money(spent))}</text></svg>
 <div class="small">${esc(T('thisMonth'))} · ${esc(T('lastMonth'))} : ${esc(money(prev))}</div></div>
 <div class="card"><label>${esc(T('budgetMonth'))} (${CUR[D.currency]})<input id="bud" type="number" min="0" step="1" value="${D.budget}"></label></div>
 <div class="card"><b>${esc(T('byCat'))}</b>${Object.keys(by).map(c=>`<div class="row small"><span>${esc(T('cats')[c]||c)}</span><span>${esc(money(by[c]))}</span></div><div class="bar"><i style="width:${spent?by[c]/spent*100:0}%"></i></div>`).join('')||`<p class="small">${esc(T('empty'))}</p>`}</div>
 <form id="ef" class="card"><div class="row"><input name="amount" type="number" min="0.01" step="0.01" required placeholder="${esc(T('spent'))}" style="margin:0"><select name="cat" style="width:auto;margin:0">${CATS.map(c=>`<option value="${c}">${esc(T('cats')[c])}</option>`).join('')}</select><button class="btn">+</button></div></form>
 <div class="disc">${esc(T('estNote'))}</div>`;
}
function vCloud(){
 if(D.cloud)return`<div class="card"><b>☁️ ${esc(T('cloud'))}</b><p class="small">${esc(D.cloud.user)} · ${esc(D.cloud.base)}${D.cloud.last?'<br>'+esc(T('lastSync'))+' : '+esc(new Date(D.cloud.last).toLocaleString()):''}</p><p id="cmsg" class="small" role="status">${esc(cmsg)}</p><div class="row"><button class="btn" data-act="sync">${esc(T('syncNow'))}</button><button class="btn alt" data-act="disconnect">${esc(T('disconnect'))}</button></div></div>`;
 return`<form id="cf" class="card"><b>☁️ ${esc(T('cloud'))}</b><p class="small">${esc(T('cloudHelp'))}</p>
 <label>${esc(T('server'))}<input name="base" type="url" required placeholder="https://" autocomplete="url"></label>
 <label>E-mail<input name="email" type="email" required autocomplete="username"></label>
 <label>${esc(T('password'))}<input name="password" type="password" required autocomplete="current-password"></label>
 <p id="cmsg" class="small" role="status">${esc(cmsg)}</p><button class="btn">${esc(T('connect'))}</button></form>`;
}
let cmsg='';
function vProf(){
 return`<div class="card"><label>${esc(T('language'))}<select id="lang"><option value="fr" ${D.lang==='fr'?'selected':''}>Français</option><option value="en" ${D.lang==='en'?'selected':''}>English</option><option value="pt" ${D.lang==='pt'?'selected':''}>Português (BR)</option></select></label>
 <label>${esc(T('currency'))}<select id="cur">${Object.keys(CUR).map(c=>`<option ${D.currency===c?'selected':''}>${c}</option>`).join('')}</select></label></div>
 ${vCloud()}
 <div class="disc">${esc(T('privacy'))}</div>
 <p><button class="btn alt" data-act="export">${esc(T('export'))}</button></p><p><button class="btn danger" data-act="wipe">${esc(T('wipe'))}</button></p>
 <p class="small">${esc(T('slogan'))}<br>${esc(T('version'))} 0.1.0</p>`;
}

document.addEventListener('click',e=>{
 const t=e.target.closest('[data-tab],[data-loc],[data-rtab],[data-diet],[data-act]');if(!t)return;
 if(t.dataset.tab){tab=t.dataset.tab;return render();}
 if(t.dataset.loc){loc=t.dataset.loc;return render();}
 if(t.dataset.rtab){rtab=t.dataset.rtab;shown=40;return render();}
 if(t.dataset.diet){D.diet=t.dataset.diet;shown=40;save();return render();}
 const id=t.dataset.id,it=D.items.find(x=>x.id===id);
 switch(t.dataset.act){
  case'new':return itemForm();
  case'edit':return itemForm(it);
  case'close':return closeModal();
  case'del':if(it&&it.rid)D.gone.push(it.rid);D.items=D.items.filter(x=>x.id!==id);save();closeModal();return render();
  case'inc':it.qty=Math.round((it.qty+1)*100)/100;it.updated=Date.now();save();return render();
  case'dec':it.qty=Math.max(0,Math.round((it.qty-1)*100)/100);it.updated=Date.now();save();return render();
  case'more':shown+=40;return render();
  case'sample':{SAMPLE.forEach(n=>{const nm=ING[n][D.lang];if(!D.items.some(i=>norm(i.name)===norm(nm)))D.items.push({id:uid(),created:Date.now(),updated:Date.now(),name:nm,qty:1,unit:'',loc:'fridge',dtype:'unknown',date:'',price:'',notes:''});});save();return render();}
  case'addmiss':{const r=RECIPES.find(x=>x.id===id);const st=stock();r.ing.filter(k=>!st.has(k)).forEach(k=>{const n=ING[k][D.lang];if(!D.shop.some(s=>!s.done&&norm(s.name)===norm(n)))D.shop.push({id:uid(),name:n,cat:'other',done:false,updated:Date.now()});});save();tab='shopping';return render();}
  case'clear':D.shop.filter(s=>s.done&&s.rid).forEach(s=>D.goneShop.push(s.rid));D.shop=D.shop.filter(s=>!s.done);save();return render();
  case'sync':return doSync();
  case'disconnect':D.cloud=null;D.items.concat(D.shop).forEach(i=>{delete i.rid;delete i.sat;});D.gone=[];D.goneShop=[];save();return render();
  case'export':{const b=new Blob([JSON.stringify(Object.assign({},D,{cloud:D.cloud?{base:D.cloud.base,user:D.cloud.user}:null}),null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='frigo-fute-export.json';a.click();return;}
  case'wipe':if(confirm(T('wipeAsk'))){const l=D.lang,c=D.currency;D=defaults();D.lang=l;D.currency=c;save();render();}return;
 }});
document.addEventListener('change',e=>{
 if(e.target.dataset.act==='tick'){const s=D.shop.find(x=>x.id===e.target.dataset.id);s.done=e.target.checked;s.updated=Date.now();save();return render();}
 if(e.target.id==='lang'){D.lang=e.target.value;save();render();}
 if(e.target.id==='cur'){D.currency=e.target.value;save();render();}
 if(e.target.id==='bud'){D.budget=Math.max(0,Number(e.target.value)||0);save();render();}
});
document.addEventListener('input',e=>{if(e.target.id==='q'){q=e.target.value;const p=e.target.selectionStart;render();const n=$('#q');n.focus();n.setSelectionRange(p,p);}});
async function doSync(){
 cmsg=T('syncing');render();
 try{const st=await FFSync.run(D,{base:D.cloud.base,cred:{user:D.cloud.user,pass:D.cloud.pass},fetch:(u,o)=>fetch(u,o),currency:D.currency});
  D.cloud.last=Date.now();save();cmsg=T('syncOk').replace('{a}',st.pushed).replace('{b}',st.pulled);
 }catch(e){cmsg=e.code==='auth'?T('syncAuth'):T('syncFail');}
 render();
}
document.addEventListener('submit',async e=>{
 if(e.target.id==='cf'){e.preventDefault();const f=Object.fromEntries(new FormData(e.target));
  if(!/^https:\/\//i.test(f.base)){cmsg=T('httpsOnly');return render();}
  try{cmsg=T('syncing');const c=await FFSync.connect(f.base,f.email,f.password,'Android',(u,o)=>fetch(u,o));D.cloud={base:f.base.replace(/\/+$/,''),user:c.user,pass:c.pass,last:0};save();cmsg='';render();doSync();}
  catch(x){cmsg=x.code==='auth'?T('syncAuth'):x.code==='rate'?T('syncRate'):T('syncFail');render();}
  return;}
 if(e.target.id==='sf'){e.preventDefault();const f=Object.fromEntries(new FormData(e.target));D.shop.push({id:uid(),name:f.name.trim(),cat:f.cat,done:false,updated:Date.now()});save();render();}
 if(e.target.id==='ef'){e.preventDefault();const f=Object.fromEntries(new FormData(e.target));D.expenses.push({id:uid(),date:today(),amount:Number(f.amount),cat:f.cat,label:''});save();render();}
});
function welcome(){if(D.welcomed||D.items.length)return;const d=document.createElement('div');d.id='welcome';
 d.innerHTML=`<div class="wbox" style="background-image:linear-gradient(rgba(255,247,233,.55),rgba(255,247,233,.9) 55%),url(img/accueil.jpg)"><h1>${esc(T('wTitle'))}</h1><p>${esc(T('wText'))}</p><button class="btn" id="wgo">${esc(T('wGo'))}</button></div>`;
 document.body.appendChild(d);$('#wgo').onclick=()=>{D.welcomed=true;save();d.remove();};}
render();welcome();
