// node tools/test-bots.js [actions=150] — robots testeurs sur téléphones virtuels (Chromium émulé, pas un vrai Android).
// Téléphones : Pixel 7, Galaxy S9+, Pixel 5 en paysage, petit écran 320x568. Langues : fr, en, pt.
const {chromium,devices}=require('playwright');const path=require('path');const fs=require('fs');
const URL='file://'+path.resolve(__dirname,'../www/index.html');
const N=Number(process.argv[2]||150);
const OUT=process.env.BOT_SHOTS||'/tmp/ff-bots';fs.mkdirSync(OUT,{recursive:true});
let fail=0;const ok=(l,c,x='')=>{console.log((c?'OK   ':'FAIL ')+l+(c?'':' '+x));if(!c)fail++;};
// Générateur pseudo-aléatoire reproductible (même graine = même parcours).
const rng=seed=>()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
const WILD=['','a','Œufs','<script>window.__x=1</script>','"; DROP TABLE ff_items;--','😀🍅'.repeat(5),'x'.repeat(300),'  espace  ','0','-5','1e9','Ça été àéîôü','‮RTL'];
const PHONES=[
 ['Pixel 7',devices['Pixel 7'],'fr-FR'],
 ['Galaxy S9+',devices['Galaxy S9+'],'en-US'],
 ['Pixel 5 paysage',devices['Pixel 5 landscape'],'pt-BR'],
 ['Petit écran 320x568',{viewport:{width:320,height:568},deviceScaleFactor:2,isMobile:true,hasTouch:true,userAgent:'Mozilla/5.0 (Linux; Android 9; Small) Chrome/120 Mobile'},'fr-FR'],
];
(async()=>{const b=await chromium.launch();
 for(const [name,dev,locale] of PHONES){
  console.log('\n== '+name+' ('+locale+') ==');
  const ctx=await b.newContext({...dev,locale});const p=await ctx.newPage();
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
  await p.goto(URL);await p.evaluate(()=>localStorage.clear());await p.reload();
  ok('bienvenue visible au 1er lancement',await p.isVisible('#welcome'));
  await p.screenshot({path:`${OUT}/${name.replace(/\W+/g,'_')}-bienvenue.png`});
  await p.tap('#wgo');
  ok('départ sans aucune donnée',await p.evaluate(()=>{const d=JSON.parse(localStorage.getItem('ff_data_v1'));return !d.items.length&&!d.shop.length&&!d.expenses.length;}));
  // Robot : actions aléatoires (touches, saisies hostiles, onglets, formulaires)
  const R=rng(42+name.length);const pick=a=>a[Math.floor(R()*a.length)];
  let done=0,miss=0;
  for(let i=0;i<N;i++){
   try{
    const r=R();
    if(r<.25){await p.tap('.tabs button,nav button,[data-tab]>>nth='+Math.floor(R()*5),{timeout:800,force:true}).catch(()=>{});}
    else if(r<.45&&await p.isVisible('.fab')){await p.tap('.fab',{timeout:800});
      for(const sel of ['[name=name]','[name=qty]','[name=date]'])if(await p.locator(sel).count()){const v=pick(WILD);await p.fill(sel,sel==='[name=date]'?pick(['2030-01-01','','2000-01-01']):v).catch(()=>{});}
      if(await p.locator('[name=loc]').count())await p.selectOption('[name=loc]',pick(['fridge','freezer','pantry'])).catch(()=>{});
      await p.locator('#f [type=submit]').tap({timeout:800}).catch(()=>{});}
    else if(r<.6){const t=p.locator('button:visible,[data-act]:visible,input[type=checkbox]:visible');const c=await t.count();if(c)await t.nth(Math.floor(R()*c)).tap({timeout:600,force:true}).catch(()=>{});}
    else if(r<.7&&await p.locator('input[type=search],#q').count()){await p.fill('input[type=search],#q',pick(WILD)).catch(()=>{});}
    else if(r<.8&&await p.locator('#sf [name=name]').count()){await p.fill('#sf [name=name]',pick(WILD));await p.locator('#sf [type=submit]').tap({timeout:600}).catch(()=>{});}
    else if(r<.9&&await p.locator('#ef [name=amount]').count()){await p.fill('#ef [name=amount]',pick(['12.5','0','-3','abc','1e9','']));await p.locator('#ef [type=submit]').tap({timeout:600}).catch(()=>{});}
    else {await p.keyboard.press(pick(['Escape','Tab','Enter'])).catch(()=>{});}
    done++;
   }catch(e){miss++;}
  }
  const d=await p.evaluate(()=>localStorage.getItem('ff_data_v1'));
  let st=null;try{st=JSON.parse(d)}catch(e){}
  ok(`${done} actions jouées sur ${N} (${miss} ratées par le robot : bouton masqué ou champ numérique)`,done>=N*0.5);
  ok('aucune erreur JavaScript',!errs.length,errs.slice(0,3).join(' | '));
  ok('données toujours valides (JSON)',!!st&&Array.isArray(st.items)&&Array.isArray(st.shop)&&Array.isArray(st.expenses));
  ok('aucun script injecté exécuté',!(await p.evaluate(()=>window.__x)));
  ok('pas de débordement horizontal',await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
  ok('aucun montant NaN/Infinity affiché',!/NaN|Infinity|undefined/.test(await p.textContent('body')));
  await p.screenshot({path:`${OUT}/${name.replace(/\W+/g,'_')}-apres-robot.png`});
  // Hors ligne : l'application doit continuer à marcher (données locales)
  await ctx.setOffline(true);await p.reload();ok('fonctionne hors ligne',await p.isVisible('#view'));
  await ctx.close();
 }
 await b.close();console.log(fail?`\n${fail} ÉCHEC(S)`:'\nTous les robots OK');console.log('Captures : '+OUT);process.exit(fail?1:0);})();
