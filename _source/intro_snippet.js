(function(){var d=document,h=d.documentElement;try{if(sessionStorage.getItem("odIntro")||matchMedia("(prefers-reduced-motion: reduce)").matches||(d.referrer&&d.referrer.indexOf(location.origin)===0))return;sessionStorage.setItem("odIntro","1")}catch(e){return}
var T={fr:"Impression 3D · Usinage CNC · Scan 3D",en:"3D printing · CNC machining · 3D scanning",nl:"3D-printen · CNC-frezen · 3D-scannen",de:"3D-Druck · CNC-Fräsen · 3D-Scan"}[h.lang];if(!T)return;
var o=d.createElement("div");o.className="intro";o.setAttribute("aria-hidden","true");
o.innerHTML='<div class="intro-c"><div class="intro-logo"><span class="lg lg-t"><i></i></span><span class="lg lg-l"><i></i></span><span class="lg lg-b"><i></i></span></div><p class="intro-tag">'+T+'</p></div>';
h.classList.add("is-intro");d.body.appendChild(o);var done=0;
function end(){if(done)return;done=1;o.classList.add("out");h.classList.remove("is-intro");setTimeout(function(){o.remove()},1100)}
requestAnimationFrame(function(){requestAnimationFrame(function(){o.classList.add("in")})});
setTimeout(function(){o.classList.add("set")},1500);setTimeout(end,2100);
o.addEventListener("click",end);addEventListener("keydown",end,{once:true})})();
