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
merci:"/merci",contact:"/contact",nomat:"Aucune matière dans cette catégorie."
};
var COL={"Noir":"#2b2f33","Gris":"#9aa4b2","Blanc":"#e9ecef","Naturel":"#d8ccb0","Ambre":"#c98a2b","Acier":"#b9bfc5","Brut":"#c3c7cb"};
var METAL={"Aluminium":"#c9cdd1","Laiton":"#c9a74a","Cuivre":"#b87333","Bronze":"#a97142","Titane":"#8f9499","Inox 316L":"#b9bfc5"};
function colorOf(m){if(METAL[m.n])return METAL[m.n];if(/gris|grey|grau|grijs/i.test(m.c||""))return COL.Gris;var w=(m.c||"").split(/[ ,/]+/);for(var i=0;i<w.length;i++){var k=w[i].charAt(0).toUpperCase()+w[i].slice(1);if(COL[k])return COL[k];}return "#9aa4b2";}
var TECH=[["",T.all],["FDM","FDM"],["SLS","SLS"],["Résine SLA",T.resin],["Métal",T.metal],["CNC","CNC"]];
var MACH={};D.machines.forEach(function(m){MACH[m.n]=m;});
var S={geo:null,file:null,name:"",scale:1,qty:1,infill:P.infill,sel:-1,f:"",express:false,manual:false};
function $(s,e){return (e||root).querySelector(s);}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c];});}
function eur(v,d){return v.toLocaleString(LOC,{style:"currency",currency:"EUR",maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});}
function num(v,d){return v.toLocaleString(LOC,{maximumFractionDigits:d,minimumFractionDigits:d});}
root.innerHTML=
'<ol class="dq-steps"><li class="on" data-s="1"><b>1</b><span>'+T.s1+'</span></li><li data-s="2"><b>2</b><span>'+T.s2+'</span></li><li data-s="3"><b>3</b><span>'+T.s3+'</span></li></ol>'+
'<div class="dq-top"><div class="dq-view" id="dqView" tabindex="0" role="button" aria-label="'+T.browse+'"><div class="dq-drop"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 16V4m0 0l-4 4m4-4l4 4M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3"/></svg><strong>'+T.drop+'</strong><span>'+T.dropSub+'</span><span class="btn btn-p">'+T.browse+'</span><span style="margin-top:.9rem;font-size:.8rem">'+T.priv+'</span></div></div>'+
'<input type="file" id="dqFile" accept=".stl,.3mf,.step,.stp" hidden>'+
'<div class="panel dq-info" id="dqInfo"><div class="dq-warn">'+T.noFile+'</div><div><span class="dq-lbl">'+T.qty+'</span><div class="dq-qty"><button type="button" data-q="-1" aria-label="-">−</button><input id="dqQty" type="number" min="1" value="1" inputmode="numeric"><button type="button" data-q="1" aria-label="+">+</button></div></div></div></div>'+
'<div><div class="dq-bar"><h2 class="h3">'+T.mats+'</h2><div class="dq-filters" id="dqFilt">'+TECH.map(function(t){return '<button type="button" data-f="'+t[0]+'" aria-pressed="'+(t[0]===""?"true":"false")+'">'+t[1]+'</button>';}).join("")+'</div></div><div class="dq-grid" id="dqGrid" style="margin-top:14px"></div></div>'+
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
$("#dqFilt").onclick=function(e){var b=e.target.closest("button");if(!b)return;S.f=b.dataset.f;[].forEach.call(this.children,function(x){x.setAttribute("aria-pressed",x===b);});cards();};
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
  h+='<div><span class="dq-lbl">'+T.qty+'</span><div class="dq-qty"><button type="button" data-q="-1" aria-label="-">−</button><input id="dqQty" type="number" min="1" value="'+S.qty+'" inputmode="numeric"><button type="button" data-q="1" aria-label="+">+</button></div></div>';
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
function cards(){
  var list=D.mats.map(function(m,i){return {m:m,i:i,p:price(m)};}).filter(function(o){return !S.f||o.m.t===S.f;});
  if(S.geo)list.sort(function(a,b){var ka=a.p&&a.p.tot?a.p.tot:(a.p&&a.p.ask?1e9:2e9),kb=b.p&&b.p.tot?b.p.tot:(b.p&&b.p.ask?1e9:2e9);return ka-kb;});
  $("#dqGrid").innerHTML=list.length?list.map(function(o){var m=o.m,p=o.p,pr;
    if(!S.geo)pr=m.auto?'<div class="p off">'+T.noFile+'</div>':'<div class="p ask">'+T.ask+'</div>';
    else if(p.big)pr='<div class="p off">'+T.big+'</div>';
    else if(p.ask)pr='<div class="p ask">'+T.ask+'</div>';
    else pr='<div class="p">'+eur(p.lo)+' – '+eur(p.hi)+'<small>'+(P.htva?T.vat:T.vatInc)+' · '+p.days+' '+T.days+'</small></div>';
    return '<button type="button" class="dq-card'+(p&&p.big?' dim':'')+'" data-i="'+o.i+'" aria-pressed="'+(o.i===S.sel)+'"><span class="t"><span>'+esc(m.t)+'</span></span><span class="n">'+esc(m.n)+'</span><span class="c"><i class="dq-dot" style="background:'+colorOf(m)+'"></i>'+esc(m.c)+'</span>'+pr+'</button>';}).join(""):'<div class="dq-empty">'+T.nomat+'</div>';
}
$("#dqGrid").onclick=function(e){var b=e.target.closest(".dq-card");if(!b)return;S.sel=+b.dataset.i;if(V3&&S.geo)V3.then(function(l){l.tint(colorOf(cur()));});render();if(innerWidth<900)$("#dqSum").scrollIntoView({behavior:"smooth",block:"start"});};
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
  el.innerHTML=h;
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
  go.disabled=true;go.firstChild.nodeValue=T.sending+" ";
  fetch("/api/devis",{method:"POST",body:fd,headers:{Accept:"application/json"}}).then(function(r){return r.json().catch(function(){return {ok:false};});}).then(function(j){
    if(!j.ok)throw 0;
    try{sessionStorage.setItem("od3d-demande",JSON.stringify({nom:[fm.prenom.value.trim(),nom].filter(Boolean).join(" "),email:mail,societe:fm.societe.value.trim(),techno:m?m.n+" ("+m.t+")":"",quantite:String(S.qty),delai:p&&p.days?p.days+" "+T.days:"",fichier:S.name,message:summary()}));}catch(x){}
    location.href=(LANG==="fr"?"":"/"+LANG)+T.merci;
  }).catch(function(){msg.textContent=T.fail;go.disabled=false;render();});
};
info();render();
})();
