(function(){var d=document,h=d.documentElement;try{if(/a11y-(motion|simple)/.test(h.className)||sessionStorage.getItem("odIntro")||matchMedia("(prefers-reduced-motion: reduce)").matches||(d.referrer&&d.referrer.indexOf(location.origin)===0))return;sessionStorage.setItem("odIntro","1")}catch(e){return}
var T={fr:"Impression 3D · Usinage CNC · Scan 3D",en:"3D printing · CNC machining · 3D scanning",nl:"3D-printen · CNC-frezen · 3D-scannen",de:"3D-Druck · CNC-Fräsen · 3D-Scan"}[h.lang];if(!T)return;
var o=d.createElement("div");o.className="od-intro v-open";o.setAttribute("aria-hidden","true");
o.innerHTML='<div class="intro-c"><div class="intro-logo"><span class="lg lg-t"><i></i></span><span class="lg lg-l"><i></i></span><span class="lg lg-b"><i></i></span></div><p class="intro-tag">'+T+'</p></div>';
h.classList.add("is-intro");d.body.appendChild(o);var done=0;
function at(ms,c){setTimeout(function(){if(!done)o.classList.add(c)},ms)}
function end(){if(done)return;done=1;o.classList.add("out");h.classList.remove("is-intro");setTimeout(function(){o.remove()},1100)}
requestAnimationFrame(function(){o.classList.add("in")});
at(150,"open");at(1650,"set");setTimeout(end,2250);
o.addEventListener("click",end);addEventListener("keydown",end,{once:true})})();
