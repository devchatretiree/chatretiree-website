// Every page opens in light (like the app). The sun/moon switch changes only the page you're on.
(function(){
  var root=document.documentElement, key="cr-theme";
  function mode(){return root.getAttribute("data-site")==="dark"?"dark":"light"}
  function paint(){var m=mode();root.setAttribute("data-mode",m);var b=document.querySelector(".theme");if(b){b.setAttribute("aria-label",m==="dark"?"Switch to light":"Switch to dark");b.setAttribute("aria-pressed",m==="dark"?"true":"false")}}
  root.classList.add("js");
  try{localStorage.removeItem(key)}catch(e){}
  paint();
  document.addEventListener("DOMContentLoaded",function(){
    paint();
    var b=document.querySelector(".theme");if(!b)return;b.hidden=false;
    b.addEventListener("click",function(){var n=mode()==="dark"?"light":"dark";root.setAttribute("data-site",n);paint()});
  });
})();
// Home page: the hero phones play their little conversation once they scroll into view.
// The app screenshots further down are shown straight away, with no reveal.
document.addEventListener("DOMContentLoaded",function(){
  if(!("IntersectionObserver" in window))return;
  try{if(window.matchMedia("(prefers-reduced-motion: reduce)").matches)return}catch(e){}
  // Only the scam-check demo plays; the phones at the top are simply there, like the app.
  [].forEach.call(document.querySelectorAll(".h-ph-demo .h-ph-screen.live"),function(screen){live(screen.parentNode,screen)});
});

// Hero phones: the question is typed in, the app thinks, then the answer types out.
function live(ph,screen){
  var front=!!screen.querySelector(".lv-front");
  var els=[].slice.call(screen.querySelectorAll("[data-type]"));
  var parts=[].slice.call(screen.querySelectorAll(".lv-a,.lv-dots,.lv-after"));

  function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}
  function type(el,byWord,speed){
    var full=el.getAttribute("data-type"),bits=byWord?full.split(/(\s+)/):full.split(""),i=0;
    el.classList.add("lv-caret");
    return new Promise(function(r){(function step(){
      if(i>=bits.length){el.classList.remove("lv-caret");return r()}
      el.textContent+=bits[i++];setTimeout(step,byWord&&/\s/.test(bits[i-1])?0:speed)})()});
  }
  function show(sel){var e=screen.querySelector(sel);if(e)e.classList.remove("lv-hide");return e}
  function hide(sel){var e=screen.querySelector(sel);if(e)e.classList.add("lv-hide")}
  function run(){
    els.forEach(function(e){e.textContent=""});
    parts.forEach(function(e){e.classList.add("lv-hide")});
    screen.classList.add("lv-run");
    var p=wait(front?2600:500);
    if(!front){
      p=p.then(function(){return type(screen.querySelector(".lv-q"),false,55)})
       .then(function(){show(".lv-dots");return wait(1300)})
       .then(function(){hide(".lv-dots");show(".lv-a");return type(screen.querySelector(".lv-a p"),true,70)})
       .then(function(){return wait(350)}).then(function(){[].forEach.call(screen.querySelectorAll(".lv-after"),function(e){e.classList.remove("lv-hide")})});
    }else{
      var cmp=screen.querySelector(".lv-front"),box=cmp.querySelector(".lv-in"),sent=screen.querySelector(".lv-sent");
      sent.classList.add("lv-hide");box.classList.add("lv-ph");box.textContent="Paste or type it here";
      p=p.then(function(){box.textContent="";box.classList.remove("lv-ph");cmp.classList.add("lv-typing");return type(box,false,22)})
       .then(function(){var b=screen.querySelector(".lv-btn");b.classList.add("lv-press");return wait(450)})
       .then(function(){screen.querySelector(".lv-btn").classList.remove("lv-press");cmp.classList.remove("lv-typing");box.textContent="Paste or type it here";box.classList.add("lv-ph");sent.classList.remove("lv-hide");return wait(350)})
       .then(function(){show(".lv-dots");return wait(1300)})
       .then(function(){hide(".lv-dots");show(".lv-verdict");return type(screen.querySelector(".lv-verdict b"),true,90)})
       .then(function(){return type(screen.querySelector(".lv-verdict p"),true,60)})
       .then(function(){show(".lv-next");return type(screen.querySelector(".lv-next p"),true,60)});
    }
  }
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.disconnect();run()}})},{threshold:.3});
  io.observe(ph);
}
// The sky follows the visitor's own clock, like the app: dawn, day, golden hour, dusk and night.
// It is worked out here, before the page is drawn, so the right sky is there from the first moment.
// The sun (or moon, in its real phase) sits on a low arc near the top. Nothing about the visitor is sent anywhere.
(function(){
  var now=new Date(),h=now.getHours()+now.getMinutes()/60;
  var sky=h>=6&&h<9?"dawn":h>=9&&h<16?"day":h>=16&&h<18?"golden":h>=18&&h<20.5?"dusk":"night";
  var dark=sky==="dusk"||sky==="night";
  document.documentElement.setAttribute("data-sky",sky);
  var t=dark?((((h-18)%24)+24)%24)/12:(h-6)/13;t=Math.min(1,Math.max(0,t));
  var x=.12+.76*t,y=.075-.045*Math.sin(Math.PI*t);
  // Moon phase: days since a known new moon, over the 29.53-day cycle.
  var f=((now.getTime()-Date.UTC(2000,0,6,18,14))/864e5/29.530588853)%1;if(f<0)f+=1;
  var r=16,k=Math.cos(2*Math.PI*f),wax=f<.5,rx=Math.max(.01,Math.abs(k)*r);
  var d=f<.02||f>.98?"":"M20 4A16 16 0 0 "+(wax?1:0)+" 20 36A"+rx.toFixed(2)+" 16 0 0 "+(wax?(k>0?0:1):(k>0?1:0))+" 20 4z";
  function fill(hero){
    var body=hero.querySelector(".sky-body");if(body){body.style.setProperty("--x",x.toFixed(3));body.style.setProperty("--y",y.toFixed(3))}
    var lit=hero.querySelector(".moon-lit");if(lit){if(d)lit.setAttribute("d",d);else lit.remove()}
    var stars=hero.querySelector(".sky-stars");
    if(stars&&dark&&!stars.childNodes.length){
      var seed=7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647}
      for(var i=0;i<46;i++){var s=document.createElement("i");s.style.left=(rnd()*100).toFixed(1)+"%";s.style.top=(rnd()*100).toFixed(1)+"%";
        var z=rnd()<.15?3:2;s.style.width=s.style.height=z+"px";s.style.animationDelay=(-rnd()*4).toFixed(2)+"s";s.style.animationDuration=(3+rnd()*4).toFixed(2)+"s";stars.appendChild(s)}
    }
  }
  window.crSky=function(){[].forEach.call(document.querySelectorAll(".h-hero"),fill)};
})();

// Contact forms (2026-11-29): the "Write to us" button opens a short form right there, instead of an email app.
// Sent to our server function, which emails the team and stores nothing. Without JavaScript, the button is still an email link.
document.addEventListener("DOMContentLoaded",function(){
  var MSG={
    name:"Please add your name.",organization:"Please add your organization’s name.",
    email:"Please add your email address, like name@example.com, so we can write back.",
    message:"Please write a few words, so we know how we can help."
  };
  var FAIL="Sorry, that didn’t go through. Please try again in a moment.";
  var LIMIT="You’ve sent a few messages today already. Please try again tomorrow.";
  [].forEach.call(document.querySelectorAll(".cf"),function(box){
    var kind=box.getAttribute("data-cf"),open=box.querySelector(".cf-open"),form=box.querySelector(".cf-form"),done=box.querySelector(".cf-done");
    var status=form.querySelector(".cf-status"),send=form.querySelector(".cf-send"),started=Date.now(),busy=false;
    function show(){open.hidden=true;open.setAttribute("aria-expanded","true");form.hidden=false}
    if(box.hasAttribute("data-open")){show()}
    else{open.setAttribute("role","button");open.addEventListener("click",function(e){e.preventDefault();show();var f=form.querySelector("input:not([name=website]),textarea");if(f)f.focus()})}
    function field(n){return form.querySelector("[name="+n+"]")}
    function setErr(el,text){var err=document.getElementById(el.id+"-err");if(text){el.setAttribute("aria-invalid","true");err.textContent=text;err.hidden=false}else{el.removeAttribute("aria-invalid");err.textContent="";err.hidden=true}}
    function check(){
      var first=null;
      [].forEach.call(form.querySelectorAll("input:not([name=website]),textarea"),function(el){
        var v=el.value.trim(),bad=false;
        if(el.name==="email")bad=!/^[^\s@<>,;:"()\[\]\\]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(v);
        else if(el.name==="message")bad=v.length<5;
        else if(el.required)bad=!v;
        setErr(el,bad?MSG[el.name]:"");
        if(bad&&!first)first=el;
      });
      if(first)first.focus();
      return !first;
    }
    form.addEventListener("input",function(e){if(e.target.getAttribute("aria-invalid"))setErr(e.target,"")});
    form.addEventListener("submit",function(e){
      e.preventDefault();
      if(busy||!check())return;
      busy=true;send.disabled=true;status.textContent="Sending…";
      var body={kind:kind,email:field("email").value.trim(),website:field("website").value};
      ["name","organization","message"].forEach(function(n){var f=field(n);if(f)body[n]=f.value});
      // The server ignores sends within a few seconds of the page opening (a bot check), so a quick sender waits out the rest.
      var wait=Math.max(0,3500-(Date.now()-started));
      new Promise(function(go){setTimeout(go,wait)}).then(function(){
        body.seconds=Math.round((Date.now()-started)/1000);
        return fetch(form.getAttribute("action"),{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(body),credentials:"omit",referrerPolicy:"no-referrer"})})
        .then(function(r){
          if(r.ok){form.hidden=true;done.hidden=false;done.focus();return}
          status.textContent=r.status===429?LIMIT:FAIL;
        })
        .catch(function(){status.textContent=FAIL})
        .then(function(){busy=false;send.disabled=false});
    });
  });
});

// Menu button in the top bar: opens and closes the big menu. Escape, a tap outside, or picking a page closes it.
document.addEventListener("DOMContentLoaded",function(){
  var btn=document.querySelector(".menu-btn"),menu=document.getElementById("site-menu");
  if(!btn||!menu)return;
  btn.hidden=false;
  function set(open){
    btn.setAttribute("aria-expanded",open?"true":"false");menu.hidden=!open;
    if(open){var a=menu.querySelector("a");if(a)a.focus()}
  }
  btn.addEventListener("click",function(){set(menu.hidden)});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!menu.hidden){set(false);btn.focus()}});
  document.addEventListener("click",function(e){if(!menu.hidden&&!menu.contains(e.target)&&!btn.contains(e.target))set(false)});
  menu.addEventListener("click",function(e){if(e.target.closest("a"))set(false)});
});
