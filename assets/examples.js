// Tappable examples: picking one shows its picture right away. Without JavaScript every example is simply shown.
(function(){
  document.documentElement.classList.add("js");
  document.addEventListener("DOMContentLoaded",function(){
    var exs=[].slice.call(document.querySelectorAll(".ex")), chips=document.querySelector(".chips");
    if(!exs.length)return;
    if(!chips){exs.forEach(function(ex){ex.classList.add("on")});return} // a single example needs no choices
    var reduce=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
    function show(i){
      exs.forEach(function(ex,j){ex.classList.toggle("on",i===j)});
      [].forEach.call(chips.children,function(c,j){c.setAttribute("aria-pressed",i===j?"true":"false")});
      var sc=exs[i].querySelector(".device-screen");if(sc)sc.scrollTop=0;
    }
    // On a phone the picture can sit below the screen, so a tap looks like it did nothing.
    // Bring the choices up under the top bar: the picture shows and the other choices stay in reach.
    function reveal(i){
      var d=exs[i].querySelector(".device");if(!d)return;
      var short=320-(window.innerHeight-d.getBoundingClientRect().top);
      if(short<=0)return;
      var bar=document.querySelector("header"),y=Math.max(short,chips.getBoundingClientRect().top-(bar?bar.offsetHeight:0)-12);
      if(y>0)window.scrollBy({top:y,behavior:reduce?"auto":"smooth"});
    }
    exs.forEach(function(ex,i){
      var b=document.createElement("button");b.type="button";b.className="chip";b.textContent=ex.getAttribute("data-chip");
      b.addEventListener("click",function(){show(i);reveal(i)});chips.appendChild(b);
    });
    show(0);
  });
})();
