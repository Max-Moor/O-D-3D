(function(){var d=document,h=d.documentElement;try{if(sessionStorage.getItem("odIntro")||matchMedia("(prefers-reduced-motion: reduce)").matches||(d.referrer&&d.referrer.indexOf(location.origin)===0))return;sessionStorage.setItem("odIntro","1")}catch(e){return}
var L={fr:["Atelier de fabrication","Welkenraedt","Belgique","Chargement"],en:["Manufacturing workshop","Welkenraedt","Belgium","Loading"],nl:["Productieatelier","Welkenraedt","België","Laden"],de:["Fertigungswerkstatt","Welkenraedt","Belgien","Laden"]}[h.lang]||0;if(!L)return;
function g(){var C=7,R=[0,66,100],s="";for(var r=0;r<2;r++)for(var c=0;c<C;c++){var x=100/C*c,y=R[r],hh=R[r+1]-R[r];s+='<span class="ip" style="left:'+x+'%;top:'+y+'%;width:'+(100/C+.4)+'%;height:'+hh+'%;--d:'+(c*55+r*120)+'ms"><i style="width:'+(C*100)+'%;height:'+(10000/hh)+'%;left:-'+(c*100)+'%;top:-'+(y/hh*100)+'%"></i></span>'}return s}
var o=d.createElement("div");o.className="intro";o.setAttribute("aria-hidden","true");
o.innerHTML='<div class="intro-meta"><span>O&amp;D Impression 3D<br>'+L[0]+'</span><span>'+L[1]+'<br>'+L[2]+'</span><span>'+L[3]+'<br><b class="intro-n">0%</b></span></div><div class="intro-logo">'+g()+'</div><div class="intro-foot">Impression 3D · CNC · Scan 3D</div>';
h.classList.add("is-intro");d.body.appendChild(o);
var n=o.querySelector(".intro-n"),t0=performance.now(),loaded=d.readyState==="complete",done=0;addEventListener("load",function(){loaded=1});
function end(){if(done)return;done=1;o.classList.add("out");h.classList.remove("is-intro");setTimeout(function(){o.remove()},1000)}
function go(){o.classList.add("in");setTimeout(function(){o.classList.add("set")},1250);setTimeout(end,1750)}
(function tick(now){var e=now-t0,p=Math.min(100,Math.round(e/5));if(!loaded&&e<1400)p=Math.min(p,92);n.textContent=p+"%";if(p<100)requestAnimationFrame(tick);else go()})(t0);
o.addEventListener("click",end);addEventListener("keydown",end,{once:true})})();
