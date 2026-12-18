// Génère icônes Android, splash et visuels Play Store avec Playwright. Usage : node tools/make-assets.js
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'..');const RES=path.join(ROOT,'android/app/src/main/res');const STORE=path.resolve(ROOT,'../store');
const FL=path.join(STORE,'flow');const du=f=>'data:image/jpeg;base64,'+fs.readFileSync(path.join(FL,f)).toString('base64');
const IB='#172F21';
const G='#173F35',S='#C9E8B8',C='#FFF7E9',Y='#F4B942',K='#29343A';
// Frigo stylisé + feuille (aucun logo tiers). viewBox 0 0 512 512, zone de sécurité adaptative ~ 66%.
const mark=(s=1)=>`<g transform="translate(256 256) scale(${s}) translate(-256 -256)">
 <rect x="150" y="70" width="212" height="372" rx="44" fill="${C}"/><rect x="150" y="70" width="212" height="372" rx="44" fill="none" stroke="${S}" stroke-width="8"/>
 <rect x="170" y="238" width="172" height="8" rx="4" fill="${S}"/><rect x="316" y="120" width="12" height="84" rx="6" fill="${Y}"/><rect x="316" y="276" width="12" height="100" rx="6" fill="${Y}"/>
 <path d="M200 200 C200 140 250 112 290 112 C290 172 250 208 200 200Z" fill="#2E8B57"/><path d="M204 196 C230 168 252 146 280 124" stroke="${C}" stroke-width="6" fill="none" stroke-linecap="round"/>
 <path d="M200 340 l26 28 l54 -62" stroke="${G}" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>`;
const svg=(inner,bg,w=512,h=512)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 512 512">${bg?`<rect width="512" height="512" fill="${bg}"/>`:''}${inner}</svg>`;
async function png(page,html,w,h,out,transparent){await page.setViewportSize({width:w,height:h});await page.setContent(`<style>html,body{margin:0;background:${transparent?'transparent':'#fff'}}svg{display:block}</style>${html}`);fs.mkdirSync(path.dirname(out),{recursive:true});await page.screenshot({path:out,omitBackground:!!transparent});}
(async()=>{const b=await chromium.launch();const p=await b.newPage();
 // Play Store 512
 const ic=du('icone-1x1.jpg');const im=(sz,sc=1)=>`<div style="width:${sz}px;height:${sz}px;background:${IB};overflow:hidden"><img src="${ic}" style="width:${sz*sc}px;height:${sz*sc}px;margin:${sz*(1-sc)/2}px;display:block"></div>`;
 await png(p,im(512),512,512,path.join(STORE,'icon-512.png'));
 // Android launcher
 const dens={mdpi:1,hdpi:1.5,xhdpi:2,xxhdpi:3,xxxhdpi:4};
 for(const [d,m] of Object.entries(dens)){const dir=path.join(RES,'mipmap-'+d);
  const sq=Math.round(48*m),fg=Math.round(108*m);
  await png(p,im(sq,1.1),sq,sq,path.join(dir,'ic_launcher.png'));
  await png(p,`<div style="width:${sq}px;height:${sq}px;border-radius:50%;overflow:hidden">${im(sq,1.1)}</div>`,sq,sq,path.join(dir,'ic_launcher_round.png'),true);
  await png(p,`<div style="width:${fg}px;height:${fg}px;position:relative"><img src="${ic}" style="position:absolute;left:${fg*0.19}px;top:${fg*0.19}px;width:${fg*0.62}px;height:${fg*0.62}px;border-radius:${fg*0.08}px"></div>`,fg,fg,path.join(dir,'ic_launcher_foreground.png'),true);}
 // Feature graphic 1024x500
 const feat=`<div style="width:1024px;height:500px;position:relative;overflow:hidden;font-family:system-ui,sans-serif;color:#fff"><img src="${du('banniere-16x9.jpg')}" style="position:absolute;left:0;top:-${(1024*1530/2720-500)/2}px;width:1024px">
  <div style="position:absolute;left:60px;top:120px;max-width:520px"><div style="font-size:82px;font-weight:800;line-height:1">Frigo Futé</div><div style="font-size:30px;color:${S};margin-top:16px">Mangez mieux. Gaspillez moins.<br>Économisez plus.</div>
  <div style="margin-top:22px;display:inline-block;background:${Y};color:${K};padding:10px 22px;border-radius:30px;font-size:22px;font-weight:700">Frigo · Recettes · Courses · Budget</div></div></div>`;
 await png(p,feat,1024,500,path.join(STORE,'feature-graphic-1024x500.png'));
 // Splash : supprime les anciens splash.png (conflit avec splash.xml)
 (function rm(d){for(const f of fs.readdirSync(d,{withFileTypes:true})){const q=path.join(d,f.name);if(f.isDirectory())rm(q);else if(f.name==='splash.png')fs.unlinkSync(q);}})(RES);
 fs.writeFileSync(path.join(RES,'drawable/splash.xml'),`<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n  <item android:drawable="@color/ic_launcher_background"/>\n  <item android:gravity="center" android:width="160dp" android:height="160dp"><bitmap android:src="@mipmap/ic_launcher_foreground" android:gravity="fill"/></item>\n</layer-list>\n`);
 fs.writeFileSync(path.join(RES,'values/ic_launcher_background.xml'),`<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">${IB}</color>\n</resources>\n`);
 for(const n of ['ic_launcher','ic_launcher_round'])fs.writeFileSync(path.join(RES,`mipmap-anydpi-v26/${n}.xml`),`<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n  <background android:drawable="@color/ic_launcher_background"/>\n  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n`);
 // Captures d'écran Play Store (1080x1920) : app réelle + titre
 const lang={fr:{t:['Tout votre frigo, d’un coup d’œil','Des recettes avec ce que vous avez','Courses intelligentes, par rayon','Gardez le cap sur votre budget'],l:'fr-FR'},en:{t:['Your whole fridge at a glance','Recipes from what you have','Smart shopping, by aisle','Stay on top of your budget'],l:'en-US'},pt:{t:['Sua geladeira num relance','Receitas com o que você tem','Compras inteligentes, por seção','Controle seu orçamento'],l:'pt-BR'}};
 const dt=n=>new Date(Date.now()+n*864e5).toISOString().slice(0,10);
 for(const [lg,cfg] of Object.entries(lang)){
  const ctx=await b.newContext({viewport:{width:360,height:640},deviceScaleFactor:3,locale:cfg.l});const a=await ctx.newPage();
  await a.goto('file://'+path.join(ROOT,'www/index.html'));await a.evaluate(()=>localStorage.clear());await a.reload();if(await a.isVisible('#wgo'))await a.click('#wgo');
  const add=async(n,q,l,d)=>{await a.click('.fab');await a.fill('[name=name]',n);await a.fill('[name=qty]',q);await a.selectOption('[name=loc]',l);if(d)await a.fill('[name=date]',d);await a.click('#f [type=submit]');};
  const N={fr:['Œufs','Tomates','Oignon','Riz','Fromage','Yaourt grec','Épinards'],en:['Eggs','Tomatoes','Onion','Rice','Cheese','Greek yogurt','Spinach'],pt:['Ovos','Tomates','Cebola','Arroz','Queijo','Iogurte grego','Espinafre']}[lg];
  await add(N[0],'6','fridge',dt(2));await add(N[5],'1','fridge',dt(3));await add(N[1],'4','fridge',dt(6));await add(N[6],'1','fridge',dt(1));await add(N[4],'1','fridge',dt(12));await add(N[2],'2','pantry','');await add(N[3],'500','pantry','');
  await a.click('[data-loc=fridge]');const shots=[];
  const grab=async(name)=>{const f=path.join('/tmp',`ff-${lg}-${name}.png`);await a.screenshot({path:f});shots.push(f);};
  await grab('inv');await a.click('[data-tab=recipes]');await grab('rec');
  await a.click('[data-tab=shopping]');for(const x of [{n:N[0],c:'produce'}]){}
  await a.evaluate(()=>{const D=JSON.parse(localStorage.getItem('ff_data_v1'));D.shop=[{id:'1',name:'Bananes',cat:'produce',done:false},{id:'2',name:'Poulet',cat:'meat',done:false},{id:'3',name:'Lait',cat:'dairy',done:true},{id:'4',name:'Pâtes',cat:'grocery',done:false},{id:'5',name:'Café',cat:'drinks',done:false}];D.expenses=[{id:'a',date:new Date().toISOString().slice(0,10),amount:84.5,cat:'produce'},{id:'b',date:new Date().toISOString().slice(0,10),amount:62,cat:'meat'},{id:'c',date:new Date().toISOString().slice(0,10),amount:48.3,cat:'dairy'},{id:'d',date:new Date().toISOString().slice(0,10),amount:71.2,cat:'grocery'}];localStorage.setItem('ff_data_v1',JSON.stringify(D));});
  await a.reload();await a.click('[data-tab=shopping]');await grab('shop');await a.click('[data-tab=budget]');await grab('bud');
  const bgf=['bg-frigo-9x16.jpg','bg-recettes-9x16.jpg','bg-courses-9x16.jpg','bg-budget-9x16.jpg'];const fg=[G,G,G,'#fff'];
  for(let i=0;i<4;i++){const img='data:image/png;base64,'+fs.readFileSync(shots[i]).toString('base64');
   const html=`<div style="width:1080px;height:1920px;position:relative;overflow:hidden;font-family:system-ui,sans-serif"><img src="${du(bgf[i])}" style="position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover">
   <div style="position:absolute;left:0;right:0;top:0;height:420px;background:linear-gradient(${i==3?'rgba(23,47,33,.85)':'rgba(255,247,233,.82)'},transparent)"></div>
   <div style="position:relative;padding:100px 70px 0;color:${fg[i]};font-size:80px;font-weight:800;line-height:1.05;text-align:center">${cfg.t[i]}</div>
   <div style="position:absolute;left:210px;top:400px;width:660px;height:900px;border-radius:64px 64px 0 0;background:#111;padding:16px 16px 0;box-shadow:0 30px 80px #0006"><img src="${img}" style="width:628px;height:884px;object-fit:cover;object-position:top;border-radius:50px 50px 0 0;display:block"></div></div>`;
   await png(p,html,1080,1920,path.join(STORE,`screenshots/${lg}/${i+1}.png`));}
  await ctx.close();}
 await b.close();console.log('assets ok');})();
