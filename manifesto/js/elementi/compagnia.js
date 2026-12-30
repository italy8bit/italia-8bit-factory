// La compagnia larga: i personaggi scritti in ../compagnia.json (una scheda a testa) diventano attori veri, come Fiamma e la Nonna.
//   E.attore('carmela')                         col suo vestito di sempre
//   E.attore('nando', { vestito: 'toga' })      lo stesso volto in un altro secolo
//   E.comparsa(12, 'oggi')                      un passante inventato dal numero 12: sempre lo stesso, mai uguale agli altri
// Per aggiungere un personaggio non serve toccare il codice: si aggiunge una scheda in compagnia.json (guida in manifesto/COMPAGNIA.md).
import SCHEDE from '../compagnia.json' with { type: 'json' };
import { VOLTI, VESTITI, attore } from './cast.js';
import { COSTUMI, alloro, diadema, coroncina } from './costumi.js';
import { CHIOME, BARBE, LENTI, COPRICAPI } from './acconciature.js';
import { TESTE, NASI, plasma } from './corpi.js';
import { caso } from '../forme.js';

export const COMPAGNIA = SCHEDE; CHIOME.coroncina = coroncina;
const LUNGHI = new Set(['coda', 'treccia', 'trecce', 'onda', 'mossi', 'capelloni', 'ricciLunghi', 'bob', 'sottoLunghi']), prova = (D, n, che) => { if (!D[n]) throw new Error(`${che} sconosciuto: ${n}. Ci sono: ${Object.keys(D).join(', ')}`); return D[n]; };

/** Da un aspetto (i campi "aspetto" di una scheda) a un volto per VOLTI. */
export function volto(a, voce) {
  const [stile, tinta, ...altro] = a.capelli || ['corti2', 'blu'], c = tinta || 'blu', donna = !!a.donna;
  return {
    base: { seme: a.seme, capelli: [a.chiomaBase || 'nessuno', c], ...(a.alto ? { alto: a.alto } : {}), ...(a.bambino ? { bambino: true } : {}), ...(a.orecchini ? { orecchini: a.orecchini } : {}), ...(a.carnagione ? { carnagione: a.carnagione } : {}) },
    capelli: c, ciglia: a.ciglia ?? donna, rossetto: a.rossetto || (donna ? 'rosso' : undefined), vestito: a.vestito, voce, k: a.k || 1,
    in: (m, W) => {
      const coperto = W.sottoCappello || (a.cappello && !W.senzaCapelli), giu = stile === 'nessuno' ? null : a.sempreCosi ? stile : LUNGHI.has(stile) ? 'sottoLunghi' : 'sotto';
      if (!W.senzaCapelli && !a.chiomaBase && stile !== 'nessuno') { if (coperto && !(a.cappello && a.cappello[0] === 'cuffie' && !W.sottoCappello)) prova(CHIOME, giu, 'capelli')(m, c); else prova(CHIOME, stile, 'capelli')(m, c, ...altro); }
      if (a.barba) prova(BARBE, a.barba[0], 'barba')(m, ...a.barba.slice(1)); if (a.lenti) prova(LENTI, a.lenti[0], 'occhiali')(m, ...a.lenti.slice(1));
      if (a.cappello && !W.sottoCappello && !W.senzaCapelli) prova(COPRICAPI, a.cappello[0], 'cappello')(m, ...a.cappello.slice(1)); if (a.corona === 'alloro' && !W.sottoCappello) alloro(m); if (a.corona === 'diadema' && !W.sottoCappello) diadema(m, 'rosso', 1);
    },
    dopo: m => plasma(m, a.forma || {}),
  };
}
for (const [n, s] of Object.entries(SCHEDE)) VOLTI[n] = volto(s.aspetto, n);

// ------------------------------------------------------------------ comparse: gente inventata da un numero
const F_U = ['corti2', 'riga', 'rasati', 'riporto', 'coroncina', 'leccati', 'mossi', 'frangetta2', 'ciuffiLati'], F_D = ['bob', 'coda', 'codaAlta', 'treccia', 'cipollotto', 'onda', 'mossi', 'ricciLunghi', 'frangetta2'];
/** I vestiti delle comparse, per epoca: [uomini], [donne], [bambini]. */
export const EPOCHE = {
  oggi: [['felpa', 'jeans', 'polo', 'camiciaRossa', 'giacca', 'piumone', 'gilettino', 'tuta', 'dolcevita', 'gessato', 'pensionato'], ['cardigan', 'trench', 'leopardata', 'tuta', 'anni50', 'polo', 'giornalista', 'piumone', 'verdeC'], ['studente', 'grembiulino', 'felpa']],
  estate: [['polo', 'vacanziere', 'canotta', 'jeans', 'costumeRighe'], ['anni50', 'polo', 'verdeC', 'mondina'], ['vacanziere', 'jeans']],
  lavoro: [['mezzemaniche', 'gessato', 'giacca', 'meccanico', 'postina'], ['cardigan', 'giornalista', 'postina', 'commessa'], ['studente']],
  inverno: [['piumone', 'sciatore', 'dolcevita', 'giacca', 'alpino'], ['piumone', 'trench', 'sciura', 'cardigan'], ['piumone', 'studente']],
  roma: [['toga', 'cittadino', 'servo', 'oste', 'cittadino', 'servo'], ['matrona', 'vestale', 'greca', 'matrona'], ['servo']],
  medioevo: [['popolano', 'contadinoMed', 'mercante', 'frate', 'giullare', 'dante'], ['popolana', 'greca', 'dama'], ['contadinoMed']],
  rinascimento: [['nobile', 'pittore', 'studioso', 'popolano', 'mercante', 'cardinale'], ['dama', 'popolana', 'dama'], ['popolano']],
  venezia: [['veneziano', 'cicisbeo', 'medicoPeste', 'pantalone'], ['damaVeneziana', 'colombina', 'damaBarocca'], ['giullare']],
  ottocento: [['gentiluomo', 'ottocento', 'brigante', 'gilettino', 'garzone', 'bersagliere'], ['popolana', 'nobildonna', 'popolana'], ['scugnizzo']],
  novecento: [['dopoguerra', 'gilettino', 'garzone', 'emigrante', 'giacca'], ['anni50', 'noir', 'mondina', 'cardigan'], ['scugnizzo', 'grembiulino']],
  anni70: [['capellone', 'discoteca', 'motociclista', 'dolcevita'], ['anni60', 'anni50', 'leopardata'], ['felpa']],
};
/** Una persona qualunque ma sempre la stessa per quel numero. o.chi = 'uomo' | 'donna' | 'bimbo'; il resto di o va all'attore (vestito, carnagione...). */
export function comparsa(n, epoca = 'oggi', o = {}) {
  const q = caso(n * 97 + 13), pesca = l => l[Math.floor(q() * l.length) % l.length], E = EPOCHE[epoca]; if (!E) throw new Error(`epoca sconosciuta: ${epoca}. Ci sono: ${Object.keys(EPOCHE).join(', ')}`); const { chi: genere, ...resto } = o, g = genere || (q() < .1 ? 'bimbo' : q() < .5 ? 'uomo' : 'donna'), donna = g === 'donna' || (g === 'bimbo' && q() < .5), eta = q(), c = eta > .68 ? 'bianco' : pesca(['blu', 'blu', 'rosso']), piccolo = g === 'bimbo';
  const nome = `comparsa_${n}_${g}`; VOLTI[nome] = volto({      // sempre da capo: se la seconda volta si salta, il vestito qui sotto pesca un altro numero e la comparsa cambia abito
    seme: 200 + n, donna, bambino: piccolo, carnagione: pesca([undefined, undefined, undefined, 1, 3]), alto: piccolo ? undefined : .93 + .13 * q(), capelli: piccolo ? [pesca(donna ? ['trecce', 'bob', 'coda', 'codaAlta', 'ricciLunghi', 'frangetta2'] : ['frangetta2', 'corti2', 'mossi', 'riga', 'ciuffiLati']), pesca(['blu', 'rosso'])] : [pesca(donna ? F_D : F_U), c],
    ...(!donna && !piccolo && q() < .42 ? { barba: [pesca(['corta', 'piena', 'baffoni', 'baffetti', 'pizzetto', 'tricheco']), c] } : {}), ...(q() < .22 && epoca !== 'roma' && epoca !== 'medioevo' ? { lenti: [pesca(['quadri', 'gatto', 'mezzaluna'])] } : {}),
    forma: { testa: pesca(Object.keys(TESTE)), naso: pesca(Object.keys(NASI)), corpo: piccolo ? { braccia: .85 } : pesca(donna ? ['snella', 'donna', 'donna', 'morbida', 'matrona'] : ['base', 'magro', 'robusto', 'panciuto', 'atletico', 'secco', 'vecchio']), occhi: .92 + .14 * q(), segni: eta > .72 ? ['rughe'] : q() < .25 ? ['lentiggini'] : [] },
    vestito: pesca(E[piccolo ? 2 : donna ? 1 : 0]),
  }); return attore(nome, { vestito: pesca(E[piccolo ? 2 : donna ? 1 : 0]), ...resto });
}
/** Controllo: ogni scheda ha volto e vestito che esistono davvero. Lo chiama il foglio della compagnia. */
export const vestitoEsiste = n => !!(VESTITI[n] || COSTUMI[n]);
