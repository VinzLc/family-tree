(function(){
// Leaflet est chargé avec `defer` (ne bloque plus le premier rendu) : on
// démarre donc sur DOMContentLoaded, qui se déclenche APRÈS les scripts différés.
function boot(){
  if (typeof L === "undefined" || !document.getElementById("famap")) return;
  var idx = {}; FAMAP.places.forEach(function(p){ idx[p.key] = p; });
  var famapEl = document.getElementById("famap"), home = famapEl.parentNode;
  var map = L.map("famap", {scrollWheelZoom:false, zoomControl:false});
  map.attributionControl.setPrefix("");
  L.control.zoom({zoomInTitle:"Zoomer", zoomOutTitle:"Dézoomer"}).addTo(map);
  L.tileLayer("https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png",
    {maxZoom:19, attribution:"© OpenStreetMap France · © les contributeurs OpenStreetMap"}).addTo(map);
  (FAMAP.migration||[]).forEach(function(seg){
    var a=idx[seg.from], b=idx[seg.to];
    if(!a||!b) return;
    L.polyline([[a.lat,a.lon],[b.lat,b.lon]],
      {color:"#33536b",weight:2,dashArray:"5,7",opacity:.85}).addTo(map)
      .bindTooltip(seg.label,{permanent:true,direction:"center",className:"dist-label"});
  });
  // Nom d'un secteur (region) → utilisé pour annoter les bulles de regroupement
  var regMeta={}; (FAMAP.regions||[]).forEach(function(r){ regMeta[r.key]=r; });
  // Bulle de cluster annotée du nom de secteur + nombre de lieux regroupés
  function clusterIcon(cluster){
    var kids=cluster.getAllChildMarkers(), reg=kids.length?kids[0].faRegion:"";
    var meta=regMeta[reg]||{name:"Lieux",detail:""}, n=cluster.getChildCount();
    var html='<div class="fc-in"><span class="fc-num">'+n+'</span><span>'+
      '<span class="fc-name">'+meta.name+'</span>'+
      (meta.detail?'<span class="fc-hint">'+meta.detail+'</span>':'')+'</span></div>';
    return L.divIcon({html:html,className:"fa-cluster",iconSize:null});
  }
  var useCluster=(typeof L.markerClusterGroup==="function");
  var group=useCluster?L.markerClusterGroup({
      showCoverageOnHover:false, spiderfyOnMaxZoom:true, zoomToBoundsOnClick:true,
      maxClusterRadius:48, disableClusteringAtZoom:11, iconCreateFunction:clusterIcon
    }):L.layerGroup();
  var pts=[], regPts={}, markers=[], labels=[];
  FAMAP.places.forEach(function(p){
    var head='<div class="pl-card"><span class="pl-name">'+p.name+'</span>'+
          '<span class="pl-detail">'+p.detail+'</span>';
    var full=head+'<ul>';
    p.events.forEach(function(e){ full+='<li>'+e+'</li>'; });
    full+='</ul></div>';
    var N=8, tip=head+'<ul>';
    p.events.slice(0,N).forEach(function(e){ tip+='<li>'+e+'</li>'; });
    if(p.events.length>N) tip+='<li class="pl-more">… et '+(p.events.length-N)+' autres événements</li>';
    tip+='</ul></div>';
    var r=Math.min(6+Math.round(p.events.length/3),12);
    var mk=L.circleMarker([p.lat,p.lon],
      {radius:r,color:"#f4ecda",weight:2,fillColor:"#8a3526",fillOpacity:1});
    mk.faRegion=p.region||"";
    mk.bindTooltip(tip,{direction:"auto",className:"place-tip",opacity:1});
    mk.bindPopup(full);
    group.addLayer(mk);
    // étiquette permanente affichée seulement quand le point reste isolé (hors bulle)
    var lbl=L.tooltip({permanent:true,direction:"top",offset:[0,-r-1],
      className:"pl-name-lbl",opacity:1}).setLatLng([p.lat,p.lon]).setContent(p.name);
    markers.push(mk); labels.push(lbl);
    pts.push([p.lat,p.lon]);
    if(p.region){ (regPts[p.region]=regPts[p.region]||[]).push([p.lat,p.lon]); }
  });
  map.addLayer(group);
  // --- route d'émigration (reconstitution historique) : trait ambré + étapes numérotées ---
  var routeLayer=null, routePts=[];
  if(FAMAP.route && FAMAP.route.waypoints){
    routeLayer=L.layerGroup();
    var wps=FAMAP.route.waypoints, latlngs=wps.map(function(w){return [w.lat,w.lon];});
    routePts=latlngs.slice();
    L.polyline(latlngs,{color:"#f4ecda",weight:6,opacity:.55}).addTo(routeLayer);
    L.polyline(latlngs,{color:"#c17d1a",weight:3,opacity:.95,dashArray:"1,9",lineCap:"round"}).addTo(routeLayer);
    (FAMAP.route.segments||[]).forEach(function(s){
      L.polyline([s.from,s.to],{opacity:0,weight:10}).addTo(routeLayer)
        .bindTooltip(s.label,{permanent:true,direction:"center",className:"route-label"});
    });
    wps.forEach(function(w){
      var badge=L.marker([w.lat,w.lon],{icon:L.divIcon({className:"route-wp",
        html:'<span class="rw-badge">'+w.step+'</span>',iconSize:[24,24],iconAnchor:[12,12]}),
        zIndexOffset:1500}).addTo(routeLayer);
      var tip='<div class="pl-card"><span class="pl-name">'+w.name+'</span>'+
        '<span class="pl-detail">'+(w.detail||"")+'</span><p class="rw-note">'+(w.note||"")+'</p></div>';
      badge.bindTooltip(tip,{direction:"top",className:"place-tip",opacity:1});
    });
    map.addLayer(routeLayer);
  }
  var routeBtn=document.getElementById("faRouteBtn");
  if(routeBtn && routeLayer){
    routeBtn.addEventListener("click",function(){
      if(map.hasLayer(routeLayer)){ map.removeLayer(routeLayer);
        routeBtn.textContent="＋ Route d’émigration 1929"; routeBtn.setAttribute("aria-pressed","false"); }
      else { map.addLayer(routeLayer);
        routeBtn.textContent="✕ Route d’émigration 1929"; routeBtn.setAttribute("aria-pressed","true"); }
    });
  }
  // Un point est « isolé » si markercluster ne l'a pas absorbé dans une bulle.
  // (getVisibleParent est inutilisable ici : il remonte via ._icon, absent des
  //  circleMarker ; on teste donc directement la présence du marqueur sur la carte.)
  function syncLabels(){
    markers.forEach(function(mk,i){
      var alone=!useCluster || map.hasLayer(mk);
      var lbl=labels[i];
      if(alone && !map.hasLayer(lbl)) lbl.addTo(map);
      else if(!alone && map.hasLayer(lbl)) map.removeLayer(lbl);
    });
  }
  if(useCluster){ group.on("animationend",syncLabels); }
  map.on("moveend zoomend",syncLabels);
  function fit(){ var all=pts.concat(routePts); if(all.length) map.fitBounds(all,{padding:[62,62]}); }
  fit();
  setTimeout(syncLabels,120); setTimeout(syncLabels,500);

  // --- raccourcis « Secteurs » : zoom sur un cluster nommé ---
  var chipBar=document.getElementById("faRegions");
  if(chipBar){
    chipBar.addEventListener("click",function(e){
      var b=e.target.closest(".fareg-chip"); if(!b) return;
      var k=b.getAttribute("data-reg");
      if(k==="_all"){ fit(); return; }
      var rp=regPts[k];
      if(rp&&rp.length) map.fitBounds(rp,{padding:[70,70],maxZoom:13});
    });
  }

  // --- plein écran ---
  var modal=document.getElementById("mapfull"), holder=document.getElementById("mapfull-holder");
  function refresh(){ setTimeout(function(){ map.invalidateSize(); fit(); syncLabels(); }, 80); }
  function openFull(){ if(modal){ holder.appendChild(famapEl); modal.classList.add("open"); refresh(); } }
  function closeFull(){ if(modal){ home.appendChild(famapEl); modal.classList.remove("open"); refresh(); } }
  var Full=L.Control.extend({options:{position:"topleft"}, onAdd:function(){
    var d=L.DomUtil.create("div","leaflet-bar leaflet-control");
    var a=L.DomUtil.create("a","",d);
    a.href="#"; a.title="Plein écran"; a.innerHTML="⛶"; a.style.fontWeight="700";
    L.DomEvent.on(a,"click",function(e){ L.DomEvent.stop(e); openFull(); });
    return d;
  }});
  map.addControl(new Full());
  if(modal){
    document.getElementById("mapfullClose").addEventListener("click",closeFull);
    modal.addEventListener("click",function(e){ if(e.target===modal) closeFull(); });
    document.addEventListener("keydown",function(e){ if(e.key==="Escape" && modal.classList.contains("open")) closeFull(); });
  }
}
if(document.readyState==="loading"){ document.addEventListener("DOMContentLoaded", boot); }
else { boot(); }
})();
