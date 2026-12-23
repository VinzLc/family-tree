var FAPEOPLE=__FAPEOPLE__;
(function(){
  var bk=document.getElementById("pcard"),box=document.getElementById("pcardBox"),
      body=document.getElementById("pcBody"),nameEl=document.getElementById("pcName"),
      roleEl=document.getElementById("pcRole"),confEl=document.getElementById("pcConf");
  function sec(title,inner){ return inner ? '<div class="pcard-sec"><h4>'+title+'</h4>'+inner+'</div>' : ""; }
  function open(pid){ var d=FAPEOPLE[pid]; if(!d) return;
    box.className="pcard "+(d.cls||"");
    nameEl.innerHTML=d.name+(d.sub?'<small>'+d.sub+'</small>':"");
    roleEl.innerHTML=d.role||""; confEl.textContent=d.conf||"";
    var photo=d.portrait ? '<img class="pcard-photo" src="'+d.portrait+'" alt="'+(d.photoAlt||("Photo de "+d.given))+'">'+(d.photoAlt?'<span class="pcard-photo-cap">'+d.photoAlt+'</span>':"") : "";
    var vie=(d.events||[]).map(function(e){ return '<div class="pd-ev"><span class="pd-l">'+e.l+'</span><span class="pd-v">'+e.v+(e.n?'<span class="pd-n">'+e.n+'</span>':"")+'</span></div>'; }).join("");
    var fam=""; if(d.parents) fam+='<div class="pcard-fam">Enfant de <b>'+d.parents+'</b></div>';
    (d.unions||[]).forEach(function(u){ fam+='<div class="pcard-fam" style="margin-top:7px;">'+u+'</div>'; });
    var src=(d.sources||[]).map(function(s){ var mk=s.img?'⌕':'↗';
      if(!s.href) return '<span class="pd-src-off">'+s.label+'</span>';
      return '<a href="'+s.href+'" data-img="'+(s.img?1:0)+'">'+s.label+' <span class="mk">'+mk+'</span></a>'; }).join("");
    body.innerHTML=sec("Photo de "+d.given,photo)+sec("Repères de vie",vie)+sec("Famille",fam)+sec("Descendance",d.desc)+sec("Notes",d.notes?'<p class="pcard-notes">'+d.notes+'</p>':"")+sec("Sources",src?'<div class="pcard-src">'+src+'</div>':"");
    var ph=body.querySelector(".pcard-photo"); if(ph&&window.faShowImage){ ph.addEventListener("click",function(){ window.faShowImage(d.portrait, "Photo de "+d.given, d.photoAlt||("Photo de "+d.given)); }); }
    body.querySelectorAll(".pcard-src a").forEach(function(a){ a.addEventListener("click",function(e){ e.preventDefault();
      if(a.getAttribute("data-img")==="1" && window.faShowImage){ window.faShowImage(a.getAttribute("href"), a.textContent, a.textContent); }
      else { window.open(a.getAttribute("href"),"_blank","noopener"); } }); });
    bk.classList.add("open"); bk.setAttribute("aria-hidden","false"); box.scrollTop=0; }
  function close(){ bk.classList.remove("open"); bk.setAttribute("aria-hidden","true"); }
  document.addEventListener("click",function(e){ var c=e.target.closest&&e.target.closest(".person"); 
    if(c && c.getAttribute("data-pid")){ open(c.getAttribute("data-pid")); } });
  document.addEventListener("keydown",function(e){ var c=document.activeElement;
    if(e.key==="Enter" && c && c.classList && c.classList.contains("person")){ open(c.getAttribute("data-pid")); }
    if(e.key==="Escape" && bk.classList.contains("open")) close(); });
  document.getElementById("pcardClose").addEventListener("click",close);
  bk.addEventListener("click",function(e){ if(e.target===bk) close(); });
})();
