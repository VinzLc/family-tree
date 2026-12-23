(function(){
  var scroll=document.getElementById("treeScroll"),
      tree=document.getElementById("tree"),
      svg=document.getElementById("treeLinks");
  if(!tree||!svg) return;
  var links=(window.FATREE&&FATREE.links)||[];
  var pN=svg.querySelector("path:not([class])"),
      p0=svg.querySelector(".branch-s0"), p1=svg.querySelector(".branch-s1");
  function anchor(uid){
    // cible normale : un couple (union-core) ; exception treeCousin : la carte
    // d'une personne (parent collatéral), identifiée par son préfixe p_
    return uid.indexOf("p_")===0
      ? tree.querySelector('.person[data-pid="'+uid+'"]')
      : tree.querySelector('.union-core[data-uid="'+uid+'"]');
  }
  function draw(){
    var base=tree.getBoundingClientRect(), W=tree.scrollWidth, H=tree.scrollHeight;
    svg.setAttribute("width",W); svg.setAttribute("height",H);
    svg.setAttribute("viewBox","0 0 "+W+" "+H);
    var dN="", d0="", d1="";
    function add(cls,seg){ if(cls==="s0") d0+=seg; else if(cls==="s1") d1+=seg; else dN+=seg; }
    // Regroupe les liens par union parente : un SEUL palier par fratrie, et les
    // collatéraux empilés (.sib) partagent une épine latérale (un taquet par carte)
    // au lieu d'un coude chacun — sinon les paliers superposés font un quadrillage.
    var groups={}, order=[];
    links.forEach(function(l){
      var childEl=tree.querySelector('.person[data-pid="'+l[0]+'"]'), parEl=anchor(l[1]);
      if(!childEl||!parEl) return;
      var cr=childEl.getBoundingClientRect(), pr=parEl.getBoundingClientRect();
      if(!cr.width||!pr.width) return;                  // masqué (allié replié)
      if(!groups[l[1]]){ groups[l[1]]={pr:pr,cls:l[2],items:[],person:l[1].indexOf("p_")===0}; order.push(l[1]); }
      groups[l[1]].items.push({el:childEl,r:cr});
    });
    order.forEach(function(uid){
      var g=groups[uid];
      var px=Math.round(g.pr.left-base.left+g.pr.width/2), pyBot=Math.round(g.pr.bottom-base.top);
      var minTop=Infinity;
      g.items.forEach(function(it){ minTop=Math.min(minTop,it.r.top-base.top); });
      // Palier juste AU-DESSUS des cartes enfants (et jamais au-dessus du couple
      // parent) : un palier à mi-hauteur peut traverser la pile de frères/sœurs
      // de la génération du dessus quand elle descend bas (ex. les 9 enfants de
      // Noël Félix vs le couple Pierre Martin × Devillers) — les segments
      // ressortaient sous les cartes et semblaient relier des homonymes.
      var midY=Math.round(Math.max(pyBot+10, minTop-22));
      var stacks=[];                                    // une épine par .sib-group
      g.items.forEach(function(it){
        if(!it.el.classList.contains("sib")){
          // enfant direct : remonte de sa carte → palier commun → couple parent
          var cx=Math.round(it.r.left-base.left+it.r.width/2), cyTop=Math.round(it.r.top-base.top);
          add(g.cls,"M"+cx+" "+cyTop+"V"+midY+"H"+px+"V"+pyBot);
          return;
        }
        var box=it.el.closest(".sib-group"), st=null;
        for(var i=0;i<stacks.length;i++) if(stacks[i].box===box){ st=stacks[i]; break; }
        if(!st){ st={box:box,cards:[]}; stacks.push(st); }
        st.cards.push(it.r);
      });
      stacks.forEach(function(st){
        var left=!(st.box&&st.box.classList.contains("right")); // épine côté extérieur
        var spineX=null, lowY=-Infinity, seg="";
        st.cards.forEach(function(r){
          var x=Math.round((left?r.left:r.right)-base.left)+(left?-12:12);
          spineX=spineX===null?x:(left?Math.min(spineX,x):Math.max(spineX,x));
        });
        st.cards.forEach(function(r){
          var y=Math.round(r.top-base.top+r.height/2), ex=Math.round((left?r.left:r.right)-base.left);
          seg+="M"+ex+" "+y+"H"+spineX; lowY=Math.max(lowY,y);
        });
        if(g.person){
          // cible = carte d'une personne (treeCousin) : on reste dans le couloir
          // latéral et on entre par le CÔTÉ de la carte, jamais par en dessous
          // (le bas est masqué par la pile de frères/sœurs)
          var py=Math.round(g.pr.top-base.top+g.pr.height/2);
          var side=spineX<Math.round(g.pr.left-base.left)?g.pr.left:g.pr.right;
          seg+="M"+spineX+" "+lowY+"V"+py+"H"+Math.round(side-base.left);
        } else {
          seg+="M"+spineX+" "+lowY+"V"+midY+"H"+px+"V"+pyBot;
        }
        add(g.cls,seg);
      });
    });
    pN.setAttribute("d",dN); p0.setAttribute("d",d0); p1.setAttribute("d",d1);
  }
  function scrollable(){ scroll.classList.toggle("is-scrollable", tree.scrollWidth>scroll.clientWidth+1); }
  function center(){ scroll.scrollLeft=Math.max(0,(tree.scrollWidth-scroll.clientWidth)/2); }
  // place chaque étiquette (hors scroll) en face de sa rangée : centrée verticalement, et
  // — quand l'arbre tient sans défilement — collée juste à gauche de la carte la plus à
  // gauche de sa rangée (les rangées étroites sont centrées, l'étiquette les suit au lieu de
  // rester au bord de l'écran). Si l'arbre défile, l'étiquette reste dans la gouttière fixe.
  var wrap=document.getElementById("treeWrap"), labelBox=document.getElementById("genLabels");
  function placeLabels(){
    if(!wrap||!labelBox) return;
    var wy=wrap.getBoundingClientRect().top;
    var lbLeft=labelBox.getBoundingClientRect().left;   // origine horizontale des .gen-side
    var fits=tree.scrollWidth<=scroll.clientWidth+1;     // l'arbre tient sans défiler
    labelBox.querySelectorAll(".gen-side").forEach(function(side){
      var row=tree.querySelector('.gen-row[data-gen="'+side.dataset.gen+'"]');
      if(!row) return;
      var r=row.getBoundingClientRect();
      side.style.top=((r.top+r.bottom)/2 - wy)+"px";
      if(!fits){ side.style.left=""; return; }            // défilement : gouttière fixe (CSS)
      var minLeft=Infinity;
      row.querySelectorAll(".person").forEach(function(c){
        var cr=c.getBoundingClientRect(); if(cr.width) minLeft=Math.min(minLeft,cr.left);
      });
      if(minLeft===Infinity){ side.style.left=""; return; }
      // bord droit de l'étiquette aligné sur le bord gauche de la carte (padding = l'écart)
      side.style.left=Math.max(0, minLeft - side.offsetWidth - lbLeft)+"px";
    });
  }
  function refresh(){ draw(); scrollable(); placeLabels(); }
  function extBtns(){ return labelBox?labelBox.querySelectorAll(".gen-ext-btn"):[]; }
  extBtns().forEach(function(gb){
    var row=tree.querySelector('.gen-row[data-gen="'+gb.dataset.gen+'"]');
    gb.addEventListener("click",function(){
      var on=row.classList.toggle("show-ext");
      gb.setAttribute("aria-expanded",on?"true":"false");
      gb.textContent=on?"− masquer cette génération":("＋ "+gb.dataset.n+" allié"+(gb.dataset.n>1?"s":""));
      refresh(); center();
    });
  });
  var b=document.getElementById("showAllBtn");
  if(b){
    var sMore='<span class="tg-ic">⊕</span> Afficher toutes les familles alliées (Lesire, Léonard, Dufour…)';
    var sLess='<span class="tg-ic">⊖</span> Masquer toutes les familles alliées';
    b.addEventListener("click",function(){
      var on=tree.classList.toggle("show-all");
      b.innerHTML=on?sLess:sMore; b.setAttribute("aria-expanded",on?"true":"false");
      extBtns().forEach(function(gb){
        gb.setAttribute("aria-expanded",on?"true":"false");
        gb.textContent=on?"− masquer cette génération":("＋ "+gb.dataset.n+" allié"+(gb.dataset.n>1?"s":""));
      });
      refresh(); center();
    });
  }
  refresh(); center();
  window.addEventListener("resize",function(){ refresh(); center(); });
  window.addEventListener("load",function(){ refresh(); center(); });
  if(document.fonts&&document.fonts.ready){ document.fonts.ready.then(function(){ refresh(); center(); }); }
})();
