(function(){
  var FADOCS=__FADOCS__;
  var lb=document.getElementById("lb"),img=document.getElementById("lbImg"),
      cap=document.getElementById("lbCap"),dl=document.getElementById("lbDl"),
      thumbs=document.getElementById("lbThumbs"),
      stage=document.getElementById("lbStage"),tr=document.getElementById("lbTrans"),
      trDoc=document.getElementById("lbTransDoc"),trBody=document.getElementById("lbTransBody"),
      trNote=document.getElementById("lbTransNote"),
      trTabs=document.getElementById("lbTransTabs"),
      tabMod=document.getElementById("lbTabMod"),tabOrig=document.getElementById("lbTabOrig"),
      curDoc=null;
  function setTrans(orig){ if(!curDoc) return;
    trBody.textContent=orig?curDoc.o:curDoc.t;
    tabMod.classList.toggle("active",!orig); tabOrig.classList.toggle("active",!!orig);
    tr.scrollTop=0; }
  tabMod.addEventListener("click",function(){setTrans(false);});
  tabOrig.addEventListener("click",function(){setTrans(true);});
  function setImg(u,c){ img.src=u; img.alt=c||""; cap.innerHTML=c||""; dl.href=u; dl.setAttribute("download",""); }
  function show(src,alt,c){
    var d=FADOCS[src]||FADOCS[decodeURIComponent(src)];
    thumbs.innerHTML="";
    var imgs=d&&d.imgs;
    if(imgs&&imgs.length>1){
      imgs.forEach(function(im,i){ var t=document.createElement("img");
        t.src=im.u; t.alt=im.c||""; t.title=im.c||""; if(i===0)t.className="active";
        t.addEventListener("click",function(){ setImg(im.u,im.c);
          Array.prototype.forEach.call(thumbs.children,function(x){x.classList.remove("active");}); t.classList.add("active"); });
        thumbs.appendChild(t); });
      thumbs.hidden=false;
    } else { thumbs.hidden=true; }
    if(imgs&&imgs.length){ setImg(imgs[0].u, imgs[0].c); } else { setImg(src, c); }
    if(d&&d.t){ trDoc.textContent=d.d||""; curDoc=d;
      if(d.o){ trTabs.hidden=false; setTrans(false); }
      else { trTabs.hidden=true; trBody.textContent=d.t||""; }
      trNote.textContent=d.n||""; trNote.style.display=d.n?"":"none";
      tr.hidden=false; stage.classList.add("has-trans"); tr.scrollTop=0; }
    else { tr.hidden=true; stage.classList.remove("has-trans"); }
    lb.classList.add("open");lb.setAttribute("aria-hidden","false");}
  function hide(){lb.classList.remove("open");lb.setAttribute("aria-hidden","true");img.src="";}
  window.faShowImage=show;
  document.querySelectorAll(".gallery figure img").forEach(function(im){
    im.addEventListener("click",function(){show(im.getAttribute("data-full")||im.src, im.alt, im.getAttribute("data-cap"));});
  });
  document.querySelectorAll("a.doc-img").forEach(function(a){
    a.addEventListener("click",function(e){ e.preventDefault();
      show(a.getAttribute("href"), a.textContent, a.getAttribute("data-cap")); });
  });
  lb.addEventListener("click",function(e){ if(e.target===lb) hide(); });
  document.getElementById("lbClose").addEventListener("click",hide);
  document.addEventListener("keydown",function(e){ if(e.key==="Escape") hide(); });
})();
