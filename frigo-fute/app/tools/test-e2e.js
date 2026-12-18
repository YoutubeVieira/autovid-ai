// node tools/test-e2e.js — teste l'application dans Chromium au format téléphone (390x800).
const {chromium}=require('playwright');const path=require('path');
const URL='file://'+path.resolve(__dirname,'../www/index.html');
let fail=0;const ok=(l,c)=>{console.log((c?'OK   ':'FAIL ')+l);if(!c)fail++;};
const dt=n=>new Date(Date.now()+n*864e5).toISOString().slice(0,10);
(async()=>{
 const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:390,height:800},locale:'fr-FR'});const p=await ctx.newPage();
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
 const st=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('ff_data_v1')||'{}'));
 const add=async(n,q,l,d,t)=>{await p.click('.fab');await p.fill('[name=name]',n);await p.fill('[name=qty]',String(q));await p.selectOption('[name=loc]',l);if(t)await p.selectOption('[name=dtype]',t);if(d)await p.fill('[name=date]',d);await p.click('#f [type=submit]');};
 await p.goto(URL);await p.evaluate(()=>localStorage.clear());await p.reload();
 ok('écran de bienvenue au premier lancement',await p.isVisible('#welcome'));await p.click('#wgo');ok('bienvenue fermé et mémorisé',!(await p.isVisible('#welcome'))&&(await st()).welcomed===true);
 ok('langue du téléphone (fr) détectée',(await p.textContent('.tabs'))?.includes('Recettes'));
 ok('écran vide au départ',(await p.textContent('#view')).includes('Rien ici'));
 // Inventaire
 await add('Œufs',6,'fridge',dt(2));await add('Tomates',4,'fridge',dt(6));await add('Oignon',2,'pantry');await add('Riz',500,'pantry');await add('Fromage',1,'fridge',dt(-1));await add('Glace',1,'freezer',dt(40),'bestbefore');
 ok('6 aliments enregistrés',(await st()).items.length===6);
 ok('compteur dans l’en-tête',(await p.textContent('#subtitle')).startsWith('6'));
 await p.click('[data-loc=fridge]');const v=await p.textContent('#view');
 ok('badge date dépassée',v.includes('Date dépassée'));ok('badge jours restants avec alerte',/⚠ 2 j/.test(v));
 ok('avertissement sécurité alimentaire affiché',v.includes('pas une garantie'));
 ok('tri : date dépassée en premier',(await p.locator('.card b').first().textContent())==='Fromage');
 await p.click('[data-loc=freezer]');ok('onglet congélateur',(await p.textContent('#view')).includes('Glace'));
 await p.click('[data-loc=fridge]');
 await p.fill('#q','tom');ok('recherche',(await p.locator('.card b').count())===1);await p.fill('#q','');
 // quantités / modif / déplacer
 const idx=(await p.locator('.card',{hasText:'Tomates'}).locator('[data-act=inc]').first()).click();await idx;
 ok('quantité +1',(await st()).items.find(i=>i.name==='Tomates').qty===5);
 await p.locator('.card',{hasText:'Tomates'}).locator('[data-act=dec]').click();
 await p.locator('.card',{hasText:'Tomates'}).locator('[data-act=edit]').click();await p.selectOption('[name=loc]','pantry');await p.click('#f [type=submit]');
 ok('déplacement frigo → placard',(await st()).items.find(i=>i.name==='Tomates').loc==='pantry');
 await p.click('[data-loc=fridge]');await p.locator('.card',{hasText:'Fromage'}).locator('[data-act=edit]').click();await p.click('[data-act=del]');
 ok('suppression',!(await st()).items.some(i=>i.name==='Fromage'));
 // sécurité XSS
 await add('<img src=x onerror=window.__x=1>',1,'fridge');
 ok('XSS : balise affichée comme texte, non exécutée',(await p.evaluate(()=>window.__x))===undefined);
 // Recettes
 await p.click('[data-tab=recipes]');
 const rv=await p.textContent('#view');
 ok('recette réalisable : riz à la tomate',rv.includes('Riz à la tomate'));
 ok('mise en avant des aliments à utiliser',rv.includes('À utiliser en priorité'));
 await p.click('[data-rtab=almost]');ok('recettes « presque » avec manquants',(await p.textContent('#view')).includes('Manque'));
 await p.locator('[data-act=addmiss]').first().click();
 ok('ingrédients manquants ajoutés aux courses',(await st()).shop.length>=1);
 // Courses
 ok('onglet courses affiché',(await p.textContent('#view')).includes('Autres')||(await p.textContent('#view')).includes('Épicerie'));
 await p.fill('#sf [name=name]','Bananes');await p.selectOption('#sf [name=cat]','produce');await p.click('#sf button');
 ok('ajout manuel par rayon',(await p.textContent('#view')).includes('Fruits et légumes'));
 await p.locator('.chk',{hasText:'Bananes'}).locator('input').check();
 ok('case cochée',(await st()).shop.find(s=>s.name==='Bananes').done===true);
 await p.click('[data-act=clear]');ok('retrait des achats cochés',!(await st()).shop.some(s=>s.name==='Bananes'));
 // Budget
 await p.click('[data-tab=budget]');await p.fill('#ef [name=amount]','42.5');await p.click('#ef button');
 ok('dépense saisie visible',(await p.textContent('#view')).includes('42.50 €'));
 await p.fill('#bud','100');await p.dispatchEvent('#bud','change');ok('budget mensuel modifié',(await st()).budget===100);
 ok('aucune « économie » inventée',!/économie réalisée|vous avez économisé/i.test(await p.textContent('#view')));
 // Profil / langues
 await p.click('[data-tab=profile]');await p.selectOption('#lang','pt');
 ok('passage en portugais',(await p.textContent('.tabs')).includes('Receitas')&&(await p.textContent('#subtitle')).includes('alimentos'));
 await p.selectOption('#lang','en');ok('passage en anglais',(await p.textContent('.tabs')).includes('Recipes'));
 await p.selectOption('#cur','USD');await p.click('[data-tab=budget]');ok('devise USD',(await p.textContent('#view')).includes('$'));
 await p.click('[data-tab=profile]');
 const [dl]=await Promise.all([p.waitForEvent('download'),p.click('[data-act=export]')]);ok('export des données (fichier JSON)',dl.suggestedFilename()==='frigo-fute-export.json');
 ok('compte facultatif présenté, aucun envoi par défaut',(await p.textContent('#view')).includes('facultatif')||(await p.textContent('#view')).includes('optional'));
 // Persistance
 await p.reload();ok('données conservées après rechargement',(await st()).items.length>=5);
 // Accessibilité de base
 const small=await p.evaluate(()=>[...document.querySelectorAll('button,select,input:not([type=checkbox])')].filter(e=>e.offsetParent&&(e.getBoundingClientRect().height<36)).map(e=>e.outerHTML.slice(0,60)));
 ok('zones tactiles ≥ 36 px'+(small.length?' '+JSON.stringify(small):''),small.length===0);
 ok('html lang mis à jour',(await p.getAttribute('html','lang'))==='en');
 // Effacement
 p.on('dialog',d=>d.accept());await p.click('[data-tab=profile]');await p.click('[data-act=wipe]');
 ok('suppression de toutes les données',(await st()).items.length===0);
 ok('aucune erreur JavaScript',errs.length===0);if(errs.length)console.log(errs);
 await b.close();process.exit(fail?1:0);
})();
