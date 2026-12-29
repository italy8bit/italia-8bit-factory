// Gli attrezzi in comune fra il monta-stanze (_stanza.js) e il monta-esterni (_fuori.js): mettere le cose, ricordarsi le lampade, segnare gli ingombri per la camera, sedersi sui mobili.
import * as E from '/js/elementi/tutti.js';
import { T } from '/js/forme.js';
const G = Math.PI / 180;
export const ingombro = m => { m.radice.updateMatrixWorld(true); const B = new T.Box3(), q = new T.Box3(), va = x => { for (const s of x.pezzi) { if (!s.fam) continue; s.g.computeBoundingBox(); q.copy(s.g.boundingBox).applyMatrix4(x.nodi[s.su].matrixWorld); B.union(q); } x.figli.forEach(va); }; va(m); return B; };
/** Aggiunge a S: S.c, S.piu, S.pezzo, S.siede. S deve avere mobili, lumi, vive, pezzi; m = il modello dove finiscono i pezzi disegnati sul posto. Restituisce registra(modello, opzioni). */
export function attrezzi(p, S, m) {
  const registra = (x, o = {}) => { x.separato = o.unito ? false : true; if (x.muovi) S.vive.push(x); if (o.nome) S.pezzi[o.nome] = x; x.radice.updateMatrixWorld(true); if (o.lume && typeof o.lume !== 'number') throw new Error("lume: un numero (quanto e' forte) oppure false"); if (x.lume && o.lume !== false) { const v = x.radice.localToWorld(new T.Vector3(...x.lume)); S.lumi.push({ pos: v.toArray(), k: o.lume || 1, fuoco: !!x.fuoco, fase: S.lumi.length * 1.7, spento: o.spento }); } if (o.mobile !== false) { const B = ingombro(x); if (B.min.y < .4 && B.max.y > .42 && B.max.x - B.min.x > .22) S.mobili.push([B.min.x - .04, B.max.x + .04, B.min.z - .04, B.max.z + .04, B.max.y]); } return x; };
  /** Una cosa del catalogo delle cose: S.c('divano', { colore }, x, z, gira, y, s, { nome, lume: false }). */
  S.c = (tipo, o = {}, x = 0, zz = 0, gira = 0, y = 0, s = 1, k = {}) => S.piu(E.cosa({ tipo, ...o }), x, zz, gira, y, s, k);
  /** Qualunque elemento gia' fatto (E.tavolo({}), E.arredo({...})). */
  S.piu = (mo, x = 0, zz = 0, gira = 0, y = 0, s = 1, k = {}) => registra(p.metti(mo, { x, z: zz, y, ry: gira * G, s, rx: (k.rx || 0) * G, rz: (k.rz || 0) * G }), k);
  /** Un pezzo disegnato li' per li', dentro al modello del luogo. */
  S.pezzo = (parte, colore, geo, o = {}) => { m.p(parte, colore, geo, { alfa: 1, ...o }); return S; };
  /** Il segno di chi si siede su un mobile appena messo: S.siede(mobile, quale posto, { tavola }). Guarda dove guarda il mobile. */
  S.siede = (mo, i = 0, o = {}) => { mo.radice.updateMatrixWorld(true); const c = (mo.posti || [])[i] || [0, .47, 0], v = mo.radice.localToWorld(new T.Vector3(...c)), e = new T.Euler().setFromQuaternion(mo.radice.getWorldQuaternion(new T.Quaternion()), 'YXZ'); return { x: v.x, z: v.z, gira: e.y / G + (o.gira || 0), siedi: o.siedi ?? v.y, ...(o.tavola ? { tavola: o.tavola } : {}) }; };
  return registra;
}
