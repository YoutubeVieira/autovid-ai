'use strict';
/* Synchronisation facultative avec le plugin WordPress (aliments uniquement).
   Stratégie : le plus récent gagne, élément par élément. Fonctionne dans le navigateur et sous Node (tests). */
const FFSync=(()=>{
 const DT={useby:'use_by',bestbefore:'best_before',unknown:'unknown'};
 const DTR={use_by:'useby',best_before:'bestbefore',unknown:'unknown'};
 const ts=s=>Date.parse(String(s).replace(' ','T')+'Z');
 const b64=s=>typeof btoa==='function'?btoa(unescape(encodeURIComponent(s))):Buffer.from(s,'utf8').toString('base64');
 const toRemote=(it,cur)=>({name:it.name,quantity:Number(it.qty)||0,unit:it.unit||'',location:it.loc,date_type:DT[it.dtype]||'unknown',date_value:it.date||null,price:it.price===''||it.price==null?null:Number(it.price),currency:cur,notes:it.notes||''});
 const fromRemote=r=>({name:r.name,qty:r.quantity,unit:r.unit||'',loc:['fridge','freezer','pantry'].includes(r.location)?r.location:'pantry',dtype:DTR[r.date_type]||'unknown',date:r.date_value||'',price:r.price==null?'':r.price,notes:r.notes||''});
 const authHeader=c=>'Basic '+b64(c.user+':'+c.pass);

 async function api(ctx,method,path,body){
  const res=await ctx.fetch(ctx.base.replace(/\/+$/,'')+'/wp-json/frigo-fute/v1'+path,{method,headers:Object.assign({'Authorization':authHeader(ctx.cred),'Accept':'application/json'},body?{'Content-Type':'application/json'}:{}),body:body?JSON.stringify(body):undefined});
  let json=null;try{json=await res.json();}catch(e){}
  if(res.status===401)throw Object.assign(new Error('auth'),{code:'auth'});
  if(!res.ok&&!(method==='DELETE'&&res.status===404))throw Object.assign(new Error('http '+res.status),{code:'http',status:res.status});
  return json;
 }
 async function connect(base,email,password,device,fetchFn){
  const res=await fetchFn(base.replace(/\/+$/,'')+'/wp-json/frigo-fute/v1/auth/app-token',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password,device})});
  const j=await res.json().catch(()=>null);
  if(!res.ok)throw Object.assign(new Error('connect'),{code:res.status===401?'auth':res.status===429?'rate':'http',status:res.status});
  return {user:j.data.username,pass:j.data.app_password};
 }
 /** D = données locales {items, gone:[rid]}, ctx = {base,cred,fetch}. Retourne des statistiques. */
 async function run(D,ctx){
  const st={pushed:0,pulled:0,deleted:0};
  D.gone=D.gone||[];
  const remote=new Map();
  for(let page=1;;page++){
   const j=await api(ctx,'GET','/items?per_page=100&page='+page);
   j.data.forEach(r=>remote.set(r.id,r));
   if(!j.data.length||remote.size>=j.meta.total)break;
  }
  for(const rid of D.gone.slice()){await api(ctx,'DELETE','/items/'+rid);st.deleted++;remote.delete(rid);}
  D.gone=[];
  const keep=[];
  for(const it of D.items){
   if(!it.rid){const j=await api(ctx,'POST','/items',toRemote(it,ctx.currency));it.rid=j.data.id;it.updated=it.sat=ts(j.data.updated_at);st.pushed++;keep.push(it);continue;}
   const r=remote.get(it.rid);
   if(!r){st.deleted++;continue;} // supprimé sur le serveur
   remote.delete(it.rid);
   const rt=ts(r.updated_at);
   if(it.updated>(it.sat||0)&&it.updated>=rt){const j=await api(ctx,'PUT','/items/'+it.rid,toRemote(it,ctx.currency));it.updated=it.sat=ts(j.data.updated_at);st.pushed++;}
   else if(rt>(it.sat||0)){Object.assign(it,fromRemote(r),{updated:rt,sat:rt});st.pulled++;}
   keep.push(it);
  }
  for(const r of remote.values()){const t=ts(r.updated_at);keep.push(Object.assign({id:'r'+r.id,rid:r.id,created:t,updated:t,sat:t},fromRemote(r)));st.pulled++;}
  D.items=keep;
  return st;
 }
 return {run,connect,toRemote,fromRemote,ts};
})();
if(typeof module!=='undefined')module.exports=FFSync;
