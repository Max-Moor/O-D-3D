(function(){
var D=window.DQ_DATA,P=D.params,root=document.getElementById("dq");if(!root)return;
var LANG=(document.documentElement.lang||"fr").slice(0,2),LOC={fr:"fr-BE",en:"en-GB",nl:"nl-BE",de:"de-DE"}[LANG]||"fr-BE";
var T={
s1:"Votre fichier",s2:"Matière et quantité",s3:"Votre demande",
drop:"Déposez votre fichier 3D ici",dropSub:"STL ou 3MF : prix immédiat. STEP accepté : réponse sous 24 h.",browse:"Choisir un fichier",
priv:"Votre fichier reste sur votre ordinateur tant que vous n'envoyez pas la demande.",
reading:"Lecture du fichier…",bad:"Ce fichier n'a pas pu être lu. Envoyez-le quand même avec le formulaire : nous l'analyserons.",
step:"Fichier STEP reçu. Le prix automatique fonctionne avec les fichiers STL et 3MF : envoyez-nous ce fichier avec le formulaire, nous vous répondons sous 24 h.",
dims:"Dimensions (mm)",vol:"Volume",surf:"Surface",tris:"Triangles",
unit:"Unité du fichier",unitHint:"La pièce semble minuscule : le fichier est peut-être en pouces.",
qty:"Quantité",change:"Changer de fichier",
mats:"Choisissez la matière",all:"Toutes",resin:"Résine",metal:"Métal",
from:"à partir de",each:"/ pièce",ask:"Prix sur demande",big:"Trop grande pour nos machines : découpe possible, sur demande",
noFile:"Déposez un fichier pour voir le prix",days:"jours ouvrés",
est:"Estimation",estSub:"Prix indicatif : il peut varier légèrement après contrôle du fichier par l'atelier.",
pick:"Choisissez une matière pour obtenir votre estimation.",
m_mat:"Matière",m_mach:"Machine",m_qty:"Quantité",m_unit:"Prix unitaire moyen",m_rem:"Remise quantité",m_delay:"Délai",m_tvac:"Soit TVAC",m_infill:"Remplissage",
infill:"Remplissage (FDM)",
express:"Option express (+25 %) : délai raccourci, confirmé par l'atelier",
over:"Au-delà de 100 pièces, nous préparons un devis sur mesure.",
askTxt:"Cette matière demande une validation technique : envoyez votre demande, nous vous répondons avec un prix sous 24 h.",
f_nom:"Nom *",f_prenom:"Prénom",f_soc:"Société",f_mail:"E-mail *",f_tel:"Téléphone *",f_msg:"Commentaire (usage, tolérances, couleur…)",
consent:"J'accepte d'être recontacté au sujet de cette demande (",privacy:"politique de confidentialité",
send:"Demander ce devis",sending:"Envoi…",
missing:"Merci d'indiquer votre nom, un e-mail valide, un numéro de téléphone et d'accepter d'être recontacté.",
fail:"L'envoi a échoué. Réessayez ou appelez-nous au 0471 68 66 53.",
noAuto:"Envoyer ma demande",
vat:"HTVA",vatInc:"TVAC",excl:"+ 21 % TVA",
heavy:"Fichier de plus de 15 Mo : il ne pourra pas être joint automatiquement, nous vous recontacterons pour le récupérer.",
quote:"Devis instantané",file:"Fichier",estim:"Estimation affichée",yes:"oui",no:"non",comment:"Commentaire",none:"aucun",
merci:"/merci",contact:"/contact",nomat:"Aucune matière ne correspond à ces filtres.",
filters:"Filtres",clear:"Effacer les filtres",f_cat:"Catégorie de matériaux",f_tech:"Technologie",f_prop:"Propriétés",f_col:"Couleurs",f_price:"Prix maximum",
sortBy:"Trier",sortCat:"Par catégorie",sortPrice:"Prix croissant",results:"matières",showAll:"Voir plus",showLess:"Voir moins",
c_std:"Plastiques standard",c_flex:"Plastiques flexibles",c_tech:"Plastiques techniques",c_hp:"Hautes performances",c_nylon:"Nylons SLS",c_resine:"Résines",c_metal:"Métaux",
p_chaleur:"Résistant à la chaleur",p_ext:"Extérieur et UV",p_chocs:"Résistant aux chocs",p_renforce:"Renforcé fibres",p_flexible:"Flexible",p_chimique:"Résistance chimique",p_alimentaire:"Contact alimentaire",p_esd:"Antistatique (ESD)",p_ignifuge:"Ignifugé",p_details:"Détails fins",p_conducteur:"Conducteur",p_frottement:"Faible frottement",
co_noir:"Noir",co_blanc:"Blanc",co_gris:"Gris",co_naturel:"Naturel et beige",co_translucide:"Translucide",co_rouge:"Rouge",co_bleu:"Bleu",co_vert:"Vert",co_jaune:"Jaune",co_orange:"Orange",co_violet:"Violet",co_rose:"Rose",co_marron:"Marron",co_metal:"Métallisé",co_special:"Pastel et fluo",
m_col:"Couleur",colHint:"Couleur brute du matériau, sans peinture ni teinture.",
t_fdm:"FDM (filament)",t_sls:"SLS (poudre)",t_sla:"Résine SLA",t_metal:"Métal (SLM)",t_cnc:"Usinage CNC",withPrice:"Déposez un fichier pour filtrer par prix."
};
var CD={noir:["Noir","#1f2326"],blanc:["Blanc","#f5f6f7"],blanccasse:["Blanc cassé","#eee8da"],gris:["Gris","#9aa4b2"],grisclair:["Gris clair","#c9ced6"],anthracite:["Anthracite","#3b4045"],graphite:["Graphite","#4a4f55"],argent:["Argent","#c0c4c8"],
rouge:["Rouge","#d32f2f"],bleu:["Bleu","#1e63c6"],turquoise:["Turquoise","#1fb5ad"],vert:["Vert","#2e8b4a"],vertclair:["Vert clair","#8bc34a"],jaune:["Jaune","#f4c20d"],orange:["Orange","#f57c00"],violet:["Violet","#7b3fa0"],lilas:["Lilas pastel","#c8a2e0"],
rose:["Rose","#f48fb1"],rosepastel:["Rose pastel","#f8c8d8"],marron:["Marron","#7b4a2a"],brunroux:["Brun-roux","#9c4a2a"],beige:["Beige","#d8c7a6"],sable:["Sable","#d9c79e"],ivoire:["Ivoire","#f3ecd8"],naturel:["Naturel","#e6dcc4"],ambre:["Ambré","#c98a2b"],peau:["Beige peau","#e8c4a8"],
or:["Or","#c9a227"],cuivre:["Cuivre","#b87333"],bronze:["Bronze","#a97142"],pastel:["Pastel","linear-gradient(135deg,#f8c8d8,#c8e6f8,#d8f8c8)"],fluo:["Fluo","linear-gradient(135deg,#c6ff00,#ff4fd8)"],translucide:["Translucide","linear-gradient(135deg,#ffffff,#cfe3f0)"],
anthrmet:["Anthracite métallisé","#4a4f55"],acier:["Gris acier","#b9bfc5"],alu:["Gris clair argenté","#d5d9dd"],laiton:["Jaune doré","#c9a74a"],cuivrem:["Orange-rouge métallisé","#c8643c"],bronzem:["Brun doré","#a97142"],titane:["Gris métallisé","#8f9499"]};
function hex(c){var v=(CD[c]||["","#9aa4b2"])[1];return v.charAt(0)==="#"?v:"#cfd5dc";}
function sw(c,cls){var d=CD[c]||[c,"#9aa4b2"];return '<i class="'+(cls||"dq-dot")+'" style="background:'+d[1]+'" title="'+esc(d[0])+'"></i>';}
function colorOf(m){var l=m.cl||[];if(S.color&&l.indexOf(S.color)>=0)return hex(S.color);return hex(l.indexOf("gris")>=0?"gris":(l[0]||"gris"));}
var CATS=["std","flex","tech","hp","nylon","resine","metal"],PROPS=["chaleur","ext","chocs","renforce","flexible","chimique","alimentaire","esd","ignifuge","details","conducteur","frottement"],COLS=["noir","blanc","gris","naturel","translucide","rouge","bleu","vert","jaune","orange","violet","rose","marron","metal","special"];
var TECHS=[["FDM",T.t_fdm],["SLS",T.t_sls],["Résine SLA",T.t_sla],["Métal",T.t_metal],["CNC",T.t_cnc]];
var FACETS=[["cat",T.f_cat,CATS.map(function(k){return [k,T["c_"+k]];}),function(m){return [m.cat];}],["tech",T.f_tech,TECHS,function(m){return [m.t];}],["prop",T.f_prop,PROPS.map(function(k){return [k,T["p_"+k]];}),function(m){return m.pr||[];}],["col",T.f_col,COLS.map(function(k){return [k,T["co_"+k]];}),function(m){return m.co||[];}]];
var MACH={};D.machines.forEach(function(m){MACH[m.n]=m;});
var S={geo:null,file:null,name:"",scale:1,qty:1,infill:P.infill,sel:-1,f:"",express:false,manual:false};
function $(s,e){return (e||root).querySelector(s);}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c];});}
function eur(v,d){return v.toLocaleString(LOC,{style:"currency",currency:"EUR",maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});}
function num(v,d){return v.toLocaleString(LOC,{maximumFractionDigits:d,minimumFractionDigits:d});}
root.innerHTML=
'<ol class="dq-steps"><li class="on" data-s="1"><b>1</b><span>'+T.s1+'</span></li><li data-s="2"><b>2</b><span>'+T.s2+'</span></li><li data-s="3"><b>3</b><span>'+T.s3+'</span></li></ol>'+
'<div class="dq-top"><div class="dq-view" id="dqView" tabindex="0" role="button"><div class="dq-drop"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 16V4m0 0l-4 4m4-4l4 4M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3"/></svg><strong>'+T.drop+'</strong><span>'+T.dropSub+'</span><span class="btn btn-p">'+T.browse+'</span><span style="margin-top:.9rem;font-size:.8rem">'+T.priv+'</span></div></div>'+
'<input type="file" id="dqFile" accept=".stl,.3mf,.step,.stp" hidden>'+
'<div class="panel dq-info" id="dqInfo"><div class="dq-warn">'+T.noFile+'</div><div><label class="dq-lbl" for="dqQty">'+T.qty+'</label><div class="dq-qty"><button type="button" data-q="-1" aria-label="-">−</button><input id="dqQty" type="number" min="1" value="1" inputmode="numeric"><button type="button" data-q="1" aria-label="+">+</button></div></div></div></div>'+
'<div class="dq-mwrap"><div class="dq-bar"><h2 class="h3">'+T.mats+'</h2><div class="dq-tools"><button type="button" class="dq-ftog" id="dqFtog" aria-expanded="false">'+T.filters+' <span id="dqFn"></span></button><label class="dq-sort">'+T.sortBy+' <select id="dqSort"><option value="cat">'+T.sortCat+'</option><option value="price">'+T.sortPrice+'</option></select></label></div></div><aside class="dq-side" id="dqSide" aria-label="'+T.filters+'"></aside><div class="dq-act" id="dqAct"></div><div id="dqGrid"></div></div>'+
'<div class="dq-sum" id="dqSum"><div class="panel dq-res" id="dqRes"></div><form class="panel dq-form" id="dqForm" novalidate>'+
'<p class="sr" aria-hidden="true"><label>bot <input name="bot" tabindex="-1" autocomplete="off"></label></p>'+
'<div><label class="dq-lbl" for="dqN">'+T.f_nom+'</label><input id="dqN" name="nom" autocomplete="family-name" required></div>'+
'<div><label class="dq-lbl" for="dqP">'+T.f_prenom+'</label><input id="dqP" name="prenom" autocomplete="given-name"></div>'+
'<div><label class="dq-lbl" for="dqE">'+T.f_mail+'</label><input id="dqE" name="email" type="email" autocomplete="email" required></div>'+
'<div><label class="dq-lbl" for="dqT">'+T.f_tel+'</label><input id="dqT" name="tel" type="tel" autocomplete="tel" required></div>'+
'<div class="full"><label class="dq-lbl" for="dqS">'+T.f_soc+'</label><input id="dqS" name="societe" autocomplete="organization"></div>'+
'<div class="full"><label class="dq-lbl" for="dqC">'+T.f_msg+'</label><textarea id="dqC" name="commentaire"></textarea></div>'+
'<label class="dq-chk full"><input type="checkbox" id="dqOk"><span>'+T.consent+'<a href="/politique-de-confidentialité" target="_blank">'+T.privacy+'</a>).</span></label>'+
'<div class="full"><button class="btn btn-p" id="dqGo" type="submit" style="width:100%">'+T.send+' <span class="a">→</span></button><p class="dq-msg" id="dqMsg" role="alert"></p></div></form></div>';
var view=$("#dqView"),inp=$("#dqFile"),qty=$("#dqQty");
view.onclick=function(){if(!S.geo)inp.click();};
view.onkeydown=function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();inp.click();}};
["dragenter","dragover"].forEach(function(ev){view.addEventListener(ev,function(e){e.preventDefault();view.classList.add("over");});});
["dragleave","drop"].forEach(function(ev){view.addEventListener(ev,function(e){e.preventDefault();view.classList.remove("over");});});
view.addEventListener("drop",function(e){if(e.dataTransfer.files[0])load(e.dataTransfer.files[0]);});
inp.onchange=function(){if(inp.files[0])load(inp.files[0]);};
root.addEventListener("click",function(e){var b=e.target.closest("[data-q]");if(b){S.qty=Math.max(1,(parseInt(qty.value)||1)+parseInt(b.dataset.q));qty.value=S.qty;render();}});
qty.addEventListener("input",function(){S.qty=Math.max(1,parseInt(qty.value)||1);render();});
S.fl={cat:[],tech:[],prop:[],col:[]};S.pmax=null;S.sort="cat";S.more={};
$("#dqSort").onchange=function(){S.sort=this.value;cards();};
$("#dqFtog").onclick=function(){var o=$("#dqSide").classList.toggle("open");this.setAttribute("aria-expanded",o);};
$("#dqSide").addEventListener("change",function(e){var x=e.target;if(x.dataset.fk){var a=S.fl[x.dataset.fk],v=x.value;if(x.checked){if(a.indexOf(v)<0)a.push(v);}else a.splice(a.indexOf(v),1);}else if(x.id==="dqPmax"){S.pmax=+x.value;}cards();});
$("#dqSide").addEventListener("input",function(e){if(e.target.id==="dqPmax"){S.pmax=+e.target.value;$("#dqPv").textContent=eur(S.pmax);cards(true);}});
root.addEventListener("click",function(e){var b=e.target.closest("[data-clear]");if(b){var k=b.dataset.clear;if(k==="all"){S.fl={cat:[],tech:[],prop:[],col:[]};S.pmax=null;}else if(k==="price")S.pmax=null;else{var q=k.split(":");S.fl[q[0]].splice(S.fl[q[0]].indexOf(q[1]),1);}cards();}var mo=e.target.closest("[data-more]");if(mo){S.more[mo.dataset.more]=!S.more[mo.dataset.more];side();}});
var V3=null;
function lib(){return V3||(V3=import("/static/js/vendor/devis3d.js"));}
function load(f){
  S.file=f;S.name=f.name;S.geo=null;S.manual=false;S.scale=1;
  var ext=f.name.toLowerCase().split(".").pop();
  if(ext==="step"||ext==="stp"){S.manual=true;info(T.step);render();return;}
  info(T.reading);
  Promise.all([lib(),f.arrayBuffer()]).then(function(r){
    var g=r[0].parse(f.name,r[1]);if(!(g.volume>0))throw 0;
    S.geo=g;view.classList.add("has");view.innerHTML='<span class="dq-badge">'+esc(f.name)+'</span>';
    r[0].show(view,g.geometry,cur()?colorOf(cur()):null);
    if(Math.max(g.x,g.y,g.z)<8)S.scale=25.4;
    info();render();
  }).catch(function(){S.manual=true;info(T.bad);render();});
}
function dims(){var g=S.geo,k=S.scale;return [g.x*k,g.y*k,g.z*k];}
function vol(){return S.geo.volume*Math.pow(S.scale,3);}
function area(){return S.geo.area*S.scale*S.scale;}
function info(msg){
  var h="";
  if(S.geo){var d=dims();h='<h3>'+esc(S.name)+'</h3><div class="dq-kv"><div><b>'+d.map(function(v){return num(v,1);}).join(" × ")+'</b><span>'+T.dims+'</span></div><div><b>'+num(vol(),1)+' cm³</b><span>'+T.vol+'</span></div><div><b>'+num(area(),0)+' cm²</b><span>'+T.surf+'</span></div><div><b>'+num(S.geo.tris,0)+'</b><span>'+T.tris+'</span></div></div>'+
    '<div><span class="dq-lbl">'+T.unit+'</span><div class="dq-seg" id="dqUnit"><button type="button" data-u="1" aria-pressed="'+(S.scale===1)+'">mm</button><button type="button" data-u="10" aria-pressed="'+(S.scale===10)+'">cm</button><button type="button" data-u="25.4" aria-pressed="'+(S.scale===25.4)+'">inch</button></div>'+(Math.max.apply(null,[S.geo.x,S.geo.y,S.geo.z])<8&&S.scale===25.4?'<p class="dq-note" style="margin-top:.4rem">'+T.unitHint+'</p>':'')+'</div>';}
  else if(msg)h='<h3>'+esc(S.name)+'</h3><div class="dq-warn">'+msg+'</div>';
  else h='<div class="dq-warn">'+T.noFile+'</div>';
  h+='<div><label class="dq-lbl" for="dqQty">'+T.qty+'</label><div class="dq-qty"><button type="button" data-q="-1" aria-label="-">−</button><input id="dqQty" type="number" min="1" value="'+S.qty+'" inputmode="numeric"><button type="button" data-q="1" aria-label="+">+</button></div></div>';
  if(S.name)h+='<button type="button" class="dq-link" id="dqChange">'+T.change+'</button>';
  $("#dqInfo").innerHTML=h;qty=$("#dqQty");
  qty.addEventListener("input",function(){S.qty=Math.max(1,parseInt(qty.value)||1);render();});
  var u=$("#dqUnit");if(u)u.onclick=function(e){var b=e.target.closest("button");if(!b)return;S.scale=parseFloat(b.dataset.u);info();render();};
  var c=$("#dqChange");if(c)c.onclick=function(){inp.value="";inp.click();};
}
function fits(m,d){var a=d.slice().sort(function(x,y){return y-x;}),b=[m.x,m.y,m.z].sort(function(x,y){return y-x;});return a[0]<=b[0]&&a[1]<=b[1]&&a[2]<=b[2];}
function remise(q){for(var i=0;i<D.remises.length;i++)if(q>=D.remises[i][0])return D.remises[i][1];return 0;}
function price(m){
  if(!S.geo)return null;var d=dims(),mc=null;
  for(var i=0;i<m.m.length;i++){var x=MACH[m.m[i]];if(x&&fits(x,d)){mc=x;break;}}
  if(!mc)return {big:true};
  var days=Math.max(P.delai,m.j||0);
  if(!m.auto)return {ask:true,mc:mc,days:days};
  var V=vol(),Ve=V,w,q=S.qty,r=remise(q),hours=0,cost;
  if(m.t==="FDM"){var sh=Math.min(V,area()*0.12);Ve=sh+(V-sh)*S.infill;w=Ve*m.d*P.supports;}else w=V*m.d;
  var mat=w*(1+m.p)/1000*m.kg;
  if(m.t==="FDM"){hours=Ve/mc.v*q;cost=(mat+Ve/mc.v*mc.h)*m.k*q+(P.hFDM||0)*q;}
  else if(mc.cm3){cost=(mat+V*mc.cm3)*m.k*q+(P.hSLS||0)*q;}
  else if(mc.vz){var s3=d.slice().sort(function(a,b){return b-a;}),fp=s3[0]*s3[2]*1.3,n=Math.max(1,Math.floor(mc.x*mc.y/fp));
    hours=Math.ceil(q/n)*s3[1]/mc.vz;cost=(mat*q+hours*mc.h)*m.k+(P.hSLA||0)*q;}
  else{hours=V/mc.v*q;cost=(mat+V/mc.v*mc.h)*m.k*q;}
  var tot=cost*(1-r)*(1+P.marge)+P.frais+mc.f;tot=Math.max(tot,P.min);if(S.express)tot*=1+P.express;
  if(!P.htva)tot*=1+P.tva;
  return {tot:tot,lo:Math.floor(tot*(1-P.fourchette)),hi:Math.ceil(tot*(1+P.fourchette)),unit:tot/q,r:r,mc:mc,days:days,hours:hours,w:w};
}
function cur(){return S.sel>=0?D.mats[S.sel]:null;}
function match(m,skip){for(var i=0;i<FACETS.length;i++){var f=FACETS[i],a=S.fl[f[0]];if(f[0]===skip||!a.length)continue;var v=f[3](m);if(!a.some(function(x){return v.indexOf(x)>=0;}))return false;}return true;}
function pval(o){return o.p&&o.p.tot?o.p.tot:null;}
function side(){
  var all=D.mats.map(function(m,i){return {m:m,i:i,p:price(m)};}),h="";
  FACETS.forEach(function(f){var opts=f[2].map(function(o){var n=all.filter(function(x){return match(x.m,f[0])&&f[3](x.m).indexOf(o[0])>=0&&okPrice(x);}).length;return [o[0],o[1],n];}).filter(function(o){return o[2]>0||S.fl[f[0]].indexOf(o[0])>=0;});
    var lim=(S.more[f[0]]||f[0]==="cat"||f[0]==="tech")?99:5;
    h+='<details class="dq-fac" open><summary>'+f[1]+'</summary><div class="dq-opts">'+opts.map(function(o,j){return '<label class="dq-opt'+(j>=lim?' hide':'')+'"><input type="checkbox" data-fk="'+f[0]+'" value="'+esc(o[0])+'"'+(S.fl[f[0]].indexOf(o[0])>=0?' checked':'')+'>'+(f[0]==="col"?'<i class="dq-dot" style="background:'+({noir:"#1f2326",blanc:"#f5f6f7",gris:"#9aa4b2",naturel:"#e6dcc4",translucide:"linear-gradient(135deg,#fff,#cfe3f0)",rouge:"#d32f2f",bleu:"#1e63c6",vert:"#2e8b4a",jaune:"#f4c20d",orange:"#f57c00",violet:"#7b3fa0",rose:"#f48fb1",marron:"#7b4a2a",metal:"linear-gradient(135deg,#e6e8ea,#9aa1a8,#c9a227)",special:"linear-gradient(135deg,#c6ff00,#ff4fd8,#c8e6f8)"}[o[0]])+'"></i>':'')+'<span>'+esc(o[1])+'</span><em>'+o[2]+'</em></label>';}).join("")+(opts.length>5&&f[0]!=="cat"&&f[0]!=="tech"?'<button type="button" class="dq-link" data-more="'+f[0]+'">'+(S.more[f[0]]?T.showLess:T.showAll)+'</button>':'')+'</div></details>';});
  var ps=all.map(pval).filter(function(v){return v!=null;});
  h+='<details class="dq-fac" open><summary>'+T.f_price+'</summary><div class="dq-opts">';
  if(ps.length){var lo=Math.floor(Math.min.apply(null,ps)),hi=Math.ceil(Math.max.apply(null,ps));if(S.pmax==null||S.pmax>hi)S.pmax=hi;if(S.pmax<lo)S.pmax=lo;
    h+='<input type="range" id="dqPmax" min="'+lo+'" max="'+hi+'" step="1" value="'+S.pmax+'"><div class="dq-prow"><span>'+eur(lo)+'</span><b id="dqPv">'+eur(S.pmax)+'</b></div>';}
  else h+='<p class="dq-note">'+T.withPrice+'</p>';
  h+='</div></details>';
  $("#dqSide").innerHTML=h;
}
function okPrice(o){var v=pval(o);return S.pmax==null||v==null||v<=S.pmax+0.5;}
function card(o){var m=o.m,p=o.p,pr;
    if(!S.geo)pr=m.auto?'<div class="p off">'+T.noFile+'</div>':'<div class="p ask">'+T.ask+'</div>';
    else if(p.big)pr='<div class="p off">'+T.big+'</div>';
    else if(p.ask)pr='<div class="p ask">'+T.ask+'</div>';
    else pr='<div class="p">'+eur(p.lo)+' – '+eur(p.hi)+'<small>'+(P.htva?T.vat:T.vatInc)+' · '+p.days+' '+T.days+'</small></div>';
    var tl=(TECHS.filter(function(t){return t[0]===m.t;})[0]||[0,m.t])[1];
    return '<button type="button" class="dq-card'+(p&&p.big?' dim':'')+'" data-i="'+o.i+'" aria-pressed="'+(o.i===S.sel)+'"><span class="t"><span>'+esc(tl)+'</span></span><span class="n">'+esc(m.n)+'</span><span class="u">'+esc(m.u||"")+'</span>'+((m.pr||[]).length?'<span class="tags">'+m.pr.slice(0,3).map(function(k){return '<i>'+T["p_"+k]+'</i>';}).join("")+'</span>':'')+'<span class="sw" title="'+esc((m.cl||[]).map(function(c){return (CD[c]||[c])[0];}).join(", "))+'">'+(m.cl||[]).slice(0,10).map(function(c){return sw(c);}).join("")+((m.cl||[]).length>10?'<em>+'+((m.cl||[]).length-10)+'</em>':'')+'</span>'+pr+'</button>';}
function cards(keepSide){
  var list=D.mats.map(function(m,i){return {m:m,i:i,p:price(m)};}).filter(function(o){return match(o.m)&&okPrice(o);});
  var key=function(o){return o.p&&o.p.tot?o.p.tot:(o.p&&o.p.ask?1e9:2e9);};
  if(S.geo)list.sort(function(a,b){return key(a)-key(b);});
  var h="";
  if(!list.length)h='<div class="dq-empty">'+T.nomat+'</div>';
  else if(S.sort==="price")h='<div class="dq-grid">'+list.map(card).join("")+'</div>';
  else CATS.forEach(function(c){var g=list.filter(function(o){return o.m.cat===c;});if(g.length)h+='<div class="dq-grp"><h3>'+T["c_"+c]+' <span>'+g.length+'</span></h3><div class="dq-grid">'+g.map(card).join("")+'</div></div>';});
  $("#dqGrid").innerHTML=h;
  var act=[],n=0;FACETS.forEach(function(f){S.fl[f[0]].forEach(function(v){n++;var o=f[2].filter(function(x){return x[0]===v;})[0];act.push('<button type="button" class="dq-chip" data-clear="'+f[0]+':'+esc(v)+'">'+esc(o?o[1]:v)+' ×</button>');});});
  var ps=D.mats.map(function(m){return price(m);}).filter(function(p){return p&&p.tot;}).map(function(p){return p.tot;});
  if(S.pmax!=null&&ps.length&&S.pmax<Math.ceil(Math.max.apply(null,ps))){n++;act.push('<button type="button" class="dq-chip" data-clear="price">≤ '+eur(S.pmax)+' ×</button>');}
  $("#dqAct").innerHTML=act.length?'<span class="dq-cnt">'+list.length+' '+T.results+'</span>'+act.join("")+'<button type="button" class="dq-link" data-clear="all">'+T.clear+'</button>':'<span class="dq-cnt">'+list.length+' '+T.results+'</span>';
  $("#dqFn").textContent=n?"("+n+")":"";
  if(!keepSide)side();
}
$("#dqGrid").onclick=function(e){var b=e.target.closest(".dq-card");if(!b)return;S.sel=+b.dataset.i;render();var nb=$('.dq-card[data-i="'+S.sel+'"]');if(nb)nb.classList.add("pop");if(V3&&S.geo)V3.then(function(l){l.tint(colorOf(cur()));});if(innerWidth<900)$("#dqSum").scrollIntoView({behavior:"smooth",block:"start"});};
function res(){
  var m=cur(),el=$("#dqRes"),h="";
  if(S.qty>P.qmax){h='<div class="hud">'+T.est+'</div><p>'+T.over+'</p>';}
  else if(S.manual&&!S.geo){h='<div class="hud">'+T.est+'</div><p>'+T.step+'</p>';}
  else if(!m||!S.geo){h='<div class="hud">'+T.est+'</div><p class="sub">'+(S.geo?T.pick:T.noFile)+'</p>';}
  else{var p=price(m);
    if(p.big)h='<div class="hud">'+esc(m.n)+'</div><p>'+T.big+'</p>';
    else if(p.ask)h='<div class="hud">'+esc(m.n)+'</div><p>'+T.askTxt+'</p><dl class="dq-lines"><div><dt>'+T.m_mach+'</dt><dd>'+esc(p.mc.n)+'</dd></div><div><dt>'+T.m_qty+'</dt><dd>'+S.qty+'</dd></div></dl>';
    else{h='<div class="hud">'+T.est+'</div><div class="big">'+eur(p.lo)+' – '+eur(p.hi)+'</div><div class="sub">'+(P.htva?T.vat+' · '+T.excl:T.vatInc)+'</div><dl class="dq-lines">'+
      '<div><dt>'+T.m_mat+'</dt><dd>'+esc(m.n)+'</dd></div><div><dt>'+T.m_mach+'</dt><dd>'+esc(p.mc.n)+'</dd></div><div><dt>'+T.m_qty+'</dt><dd>'+S.qty+'</dd></div>'+
      '<div><dt>'+T.m_unit+'</dt><dd>'+eur(p.unit,2)+'</dd></div>'+(p.r?'<div><dt>'+T.m_rem+'</dt><dd>−'+Math.round(p.r*100)+' %</dd></div>':'')+
      (P.htva?'<div><dt>'+T.m_tvac+'</dt><dd>'+eur(p.lo*(1+P.tva))+' – '+eur(p.hi*(1+P.tva))+'</dd></div>':'')+
      '<div><dt>'+T.m_delay+'</dt><dd>'+p.days+' '+T.days+'</dd></div></dl>';
      if(m.t==="FDM")h+='<div style="margin-top:1rem"><span class="dq-lbl">'+T.infill+'</span><div class="dq-seg" id="dqInf">'+[.1,.15,.2,.3,.5,1].map(function(v){return '<button type="button" data-v="'+v+'" aria-pressed="'+(Math.abs(v-S.infill)<1e-6)+'">'+Math.round(v*100)+' %</button>';}).join("")+'</div></div>';
      if(P.express)h+='<label class="dq-chk"><input type="checkbox" id="dqX"'+(S.express?' checked':'')+'><span>'+T.express+'</span></label>';
      h+='<p class="dq-note" style="margin-top:1rem">'+T.estSub+'</p>';}
  }
  if(m&&S.geo&&S.qty<=P.qmax&&(m.cl||[]).length){var pp=price(m);if(!pp.big){if((m.cl||[]).indexOf(S.color)<0)S.color=m.cl.indexOf("noir")>=0?"noir":m.cl[0];
    h+='<div style="margin-top:1rem"><span class="dq-lbl">'+T.m_col+' : <b id="dqColN">'+esc(CD[S.color][0])+'</b></span><div class="dq-cols" id="dqCols">'+m.cl.map(function(c){return '<button type="button" data-c="'+c+'" aria-pressed="'+(c===S.color)+'" aria-label="'+esc(CD[c][0])+'" title="'+esc(CD[c][0])+'">'+sw(c,"dq-sw")+'</button>';}).join("")+'</div><p class="dq-note" style="margin-top:.4rem">'+T.colHint+'</p></div>';}}
  el.innerHTML=h;
  var cc=$("#dqCols");if(cc)cc.onclick=function(e){var b=e.target.closest("button");if(!b)return;S.color=b.dataset.c;[].forEach.call(cc.children,function(x){x.setAttribute("aria-pressed",x===b);});$("#dqColN").textContent=CD[S.color][0];if(V3&&S.geo)V3.then(function(l){l.tint(colorOf(cur()));});};
  var f=$("#dqInf");if(f)f.onclick=function(e){var b=e.target.closest("button");if(!b)return;S.infill=parseFloat(b.dataset.v);render();};
  var x=$("#dqX");if(x)x.onchange=function(){S.express=x.checked;render();};
  var m2=cur(),p2=m2&&S.geo?price(m2):null;
  $("#dqGo").firstChild.nodeValue=(p2&&p2.tot&&S.qty<=P.qmax?T.send:T.noAuto)+" ";
}
function steps(){var n=S.geo||S.manual?(S.sel>=0||S.manual?3:2):1;[].forEach.call(root.querySelectorAll(".dq-steps li"),function(li){li.classList.toggle("on",+li.dataset.s<=n);});}
function render(){cards();res();steps();}
function summary(){
  var m=cur(),p=m&&S.geo?price(m):null,L=[T.quote];
  if(S.name)L.push(T.file+" : "+S.name+(S.geo?" ("+dims().map(function(v){return num(v,1);}).join(" × ")+" mm, "+num(vol(),1)+" cm³)":""));
  if(m)L.push(T.m_mat+" : "+m.n+" ("+m.t+")"+(p&&p.mc?" · "+T.m_mach+" : "+p.mc.n:""));
  if(m&&m.t==="FDM"&&p&&p.tot)L.push(T.m_infill+" : "+Math.round(S.infill*100)+" %");
  if(m&&S.color&&(m.cl||[]).indexOf(S.color)>=0)L.push(T.m_col+" : "+CD[S.color][0]);
  L.push(T.m_qty+" : "+S.qty);
  if(p&&p.tot)L.push(T.estim+" : "+eur(p.lo)+" – "+eur(p.hi)+" "+(P.htva?T.vat:T.vatInc));else if(p&&p.ask)L.push(T.estim+" : "+T.ask);
  if(P.express)L.push("Express : "+(S.express?T.yes:T.no));
  L.push(T.comment+" : "+($("#dqC").value.trim()||T.none));
  return L.join("\n");
}
$("#dqForm").onsubmit=function(e){
  e.preventDefault();var fm=this,msg=$("#dqMsg"),go=$("#dqGo");
  var nom=fm.nom.value.trim(),mail=fm.email.value.trim(),tel=fm.tel.value.trim();
  if(!nom||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(mail)||tel.replace(/\D/g,"").length<8||!$("#dqOk").checked){msg.textContent=T.missing;return;}
  msg.textContent=S.file&&S.file.size>15*1048576?T.heavy:"";
  var fd=new FormData(),m=cur(),p=m&&S.geo?price(m):null;
  ["nom","prenom","email","tel","societe","bot"].forEach(function(k){fd.append(k,fm[k].value.trim());});
  fd.append("message",summary());fd.append("quantite",String(S.qty));
  fd.append("delai",(S.express?"Express":"Standard")+(p&&p.days?" ("+p.days+" "+T.days+")":""));
  if(m)fd.append("techno",m.t);if(S.file)fd.append("fichier",S.file,S.name);
  go.disabled=true;go.classList.add("is-loading");go.firstChild.nodeValue=T.sending+" ";
  fetch("/api/devis",{method:"POST",body:fd,headers:{Accept:"application/json"}}).then(function(r){return r.json().catch(function(){return {ok:false};});}).then(function(j){
    if(!j.ok)throw 0;
    try{sessionStorage.setItem("od3d-demande",JSON.stringify({nom:[fm.prenom.value.trim(),nom].filter(Boolean).join(" "),email:mail,societe:fm.societe.value.trim(),techno:m?m.n+" ("+m.t+")":"",quantite:String(S.qty),delai:p&&p.days?p.days+" "+T.days:"",fichier:S.name,message:summary()}));}catch(x){}
    location.href=(LANG==="fr"?"":"/"+LANG)+T.merci;
  }).catch(function(){msg.textContent=T.fail;go.disabled=false;go.classList.remove("is-loading");render();});
};
info();render();
})();
