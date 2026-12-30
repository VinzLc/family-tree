// Lire vite un registre des archives de Lviv (archium.tsdial.archives.gov.ua) dans le navigateur intégré.
// Ouvrir https://archium.tsdial.archives.gov.ua/file-viewer/NUMERO, puis coller ce fichier avec javascript_tool.
//   await liste(141196)          → nombre d'images du dossier, rangées dans IDS
//   file(0, 20)                  → charge les images 0 à 20, quatre à la fois (environ quatre par minute)
//   deux(3, 4)                   → les quatre pages des images 3 et 4, pour repérer un nom ou une maison
//   coupe([[3, .5, .3, .36, .08]]) → agrandit des bandes [image, gauche, haut, largeur, hauteur], en fractions
// Une ligne vue à la hauteur py (sur 645) dans deux() se trouve à 0.07 + 0.84 * py / 645 dans l'image.
// Citer une vue : https://archium.tsdial.archives.gov.ua/file-viewer/NUMERO#file-IDS[i]. Ne rien publier de ces images.
window.IMS = {};
window.liste = async n => {
  const h = await fetch("/file-viewer/" + n).then(r => r.text());
  IMS = {}; IDS = [...new Set([...h.matchAll(/files\/132\/(\d+)\.jpg/g)].map(m => m[1]))];
  return IDS.length;
};
window.prend = i => IMS[i] ? null : new Promise(r => {
  const m = new Image(); m.onload = () => { IMS[i] = m; r(); }; m.onerror = r; m.src = "/static/files/132/" + IDS[i] + ".jpg";
});
window.file = async (a, b) => {
  const q = []; for (let i = a; i <= b; i++) q.push(i);
  const un = async () => { while (q.length) await prend(q.shift()); };
  await Promise.all([un(), un(), un(), un()]);
};
const fond = css => {
  let v = document.getElementById("vv"); if (!v) { v = document.createElement("div"); v.id = "vv"; document.body.append(v); }
  v.innerHTML = ""; v.style.cssText = "position:fixed;inset:0;z-index:99999;background:#fff;overflow:hidden;" + css; return v;
};
const morceau = (m, x, y, w, h, l) => {
  const c = document.createElement("canvas"), W = m.naturalWidth, H = m.naturalHeight;
  c.width = l * 2; c.height = c.width * h * H / (w * W); c.style.cssText = "display:block;width:" + l + "px";
  c.getContext("2d").drawImage(m, x * W, y * H, w * W, h * H, 0, 0, c.width, c.height); return c;
};
window.deux = (a, b) => {
  const v = fond("display:grid;grid-template-columns:1fr 1fr;align-content:start"), h = Math.floor(innerHeight / 2) - 2;
  for (const i of [a, b]) for (const x of [.13, .5]) {
    const d = document.createElement("div"), m = IMS[i]; d.style.cssText = "height:" + h + "px;overflow:hidden";
    d.append(m ? morceau(m, x, .07, .36, .84, Math.min(innerWidth / 2 - 1, h * .36 * m.naturalWidth / (.84 * m.naturalHeight))) : "image " + i + " pas encore chargée"); v.append(d);
  }
  return "ok";
};
window.coupe = L => {
  const v = fond(""); for (const [i, x, y, w, h] of L) { const c = morceau(IMS[i], x, y, w, h, innerWidth); c.style.borderBottom = "3px solid red"; v.append(c); }
  return L.map(l => IDS[l[0]]);
};
