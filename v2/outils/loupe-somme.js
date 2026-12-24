/* Loupe pour les registres des Archives de la Somme (archives.somme.fr).
   À coller dans la page du site, avec l'outil JavaScript du navigateur : tout se perd au rechargement.

   await reg('Hautvillers', 1700, 1760)            registres d'une commune (à lancer d'abord : donne ark et nombre de vues)
   await gr(ark, R(1, 12))                         douze vues en vignettes, pour se repérer
   await mg(ark, R(2, 8), [2, 49], 22, 3, 94, 490) huit vues, marges seules : les « mar. » sautent aux yeux
   await vs([[ark, vue, x, y, l, h], …], 745)      découpes, en pourcentage de l'image, à la largeur voulue

   Conditions du site : citer et transcrire, jamais montrer l'image en public. */
window.PG={};window.CT={};window.szc={};
window.pages=async a=>{if(PG[a])return PG[a];const r=await fetch(`/visualizer/api?arkName=${a}&end=${(CT[a]||1)-1}&group=0&start=0`);const j=await r.json();return PG[a]=Object.values(j).map(x=>x.uuid)};
window.reg=async(q,y0,y1)=>{const u=`/search/results?formUuid=cebd4a00-25b1-4b1c-a31e-8ea66d58efa2&0-all=${encodeURIComponent(q)}`+(y0?`&3-date_begin=${y0}&3-date_end=${y1}`:'');const d=new DOMParser().parseFromString(await(await fetch(u)).text(),'text/html');const t=d.querySelector('main').textContent.replace(/\s+/g,' ');const L=[...new Map([...d.querySelectorAll('a[href*="/ark:/58483/"]')].map(a=>[a.getAttribute('href').match(/58483\/([a-z0-9]+)/)[1],a.textContent.trim()]).filter(x=>x[1])).entries()];const P=[...t.matchAll(/(\d+) medias?\s+(.{0,140}?) Date (\d{4}(?:-\d{4})?) Cote ([^ ]+)/g)].map(m=>[+m[1],m[2],m[3],m[4]]);P.forEach((p,i)=>{if(L[i])CT[L[i][0]]=p[0]});return P.map((p,i)=>[L[i]?.[0],...p].join(' | ')).join('\n')};
window.R=(a,n,s=1)=>{const o=[];for(let i=0;i<n;i++)o.push(a+i*s);return o};
window.dv=()=>{let d=document.getElementById('loupe');if(!d){d=document.createElement('div');d.id='loupe';document.body.appendChild(d)}d.style.cssText='position:fixed;inset:0;z-index:999999;background:#111;overflow:hidden;display:flex;flex-wrap:wrap;gap:4px;align-content:flex-start';return d};
window.sz=u=>szc[u]||(szc[u]=new Promise(r=>{const i=new Image();i.onload=()=>r([i.naturalWidth,i.naturalHeight]);i.onerror=()=>r([1,1]);i.src=u}));
window.vs=async(L,cw=748)=>{const d=dv();const U=await Promise.all(L.map(async l=>'/images/'+(await pages(l[0]))[l[1]-1]+'.jpg'));const Z=await Promise.all(U.map(sz));d.innerHTML=L.map((l,i)=>{const [a,n,x,y,w,h]=l,[W,H]=Z[i],k=cw/(W*w/100);return `<div style="position:relative;overflow:hidden;width:${cw}px;height:${Math.round(H*h/100*k)}px"><img src="${U[i]}" style="position:absolute;max-width:none;width:${W*k}px;left:${-W*x/100*k}px;top:${-H*y/100*k}px"><b style="position:absolute;top:0;left:0;background:#fe0;color:#000;font:700 13px sans-serif">${n}</b></div>`}).join('');await Promise.all([...d.querySelectorAll('img')].map(i=>i.complete?1:new Promise(r=>i.onload=i.onerror=r)));return Z.slice(0,2).join('/')};
window.gr=(a,L,w=370)=>vs(L.map(n=>[a,n,0,0,100,100]),w);
window.mg=(a,L,xs=[3,50],w=14,y=3,h=94,hp=545)=>{return (async()=>{const p=await pages(a);const [W,H]=await sz('/images/'+p[L[0]-1]+'.jpg');const cw=Math.round(hp*(W*w)/(H*h));return cw+' '+await vs(L.flatMap(n=>xs.map(x=>[a,n,x,y,w,h])),cw)})()};
