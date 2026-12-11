// Mappa d'Italia "dal satellite" in 3D (video "Made in Italy").
// Rilievo vero (Terrain Tiles z7, quota esagerata) con la texture dei colori approvati l'11/12/2026
// (tools/italia_mappa_3d.py). Unità: 1 = 1 pixel del mosaico z7 (x verso est, z verso sud, y in alto).
// spec.pass: 'colore' (texture a colori) oppure 'regioni' (numero della regione x 12 nel rosso, filtro nearest).
// spec.cams: per ogni fotogramma [cx, cy, ppn] = centro inquadrato (pixel del mosaico) e pixel del mosaico per pixel
// nativo (360x640). La camera guarda dall'alto con un'inclinazione di spec.tilt gradi (default 10) da sud.
export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1a33);
  const base = '/assets/geo/italia/';
  const load = (f) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = base + f; });
  const [imCol, imReg, imQ] = await Promise.all([load('tex_colore.png'), load('tex_regioni.png'), load('tex_quota.png')]);
  const TW = imQ.width, TH = imQ.height;

  // quote: R*256 + G - 11000 (metri), mare a 0
  const cv = document.createElement('canvas'); cv.width = TW; cv.height = TH;
  const cx2 = cv.getContext('2d', { willReadFrequently: true }); cx2.drawImage(imQ, 0, 0);
  const qd = cx2.getImageData(0, 0, TW, TH).data;
  const quota = (x, y) => { x = Math.max(0, Math.min(TW - 1, x | 0)); y = Math.max(0, Math.min(TH - 1, y | 0));
    const i = (y * TW + x) * 4; return Math.max(0, qd[i] * 256 + qd[i + 1] - 11000); };
  const HS = spec.hscale ?? 0.009;                     // unità per metro (circa 8 volte il vero)

  const step = spec.step || 3;
  const nx = Math.floor((TW - 1) / step) + 1, ny = Math.floor((TH - 1) / step) + 1;
  const pos = new Float32Array(nx * ny * 3), uv = new Float32Array(nx * ny * 2);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const k = j * nx + i, x = i * step, y = j * step;
    pos[k * 3] = x + 0.5; pos[k * 3 + 1] = quota(x, y) * HS; pos[k * 3 + 2] = y + 0.5;
    uv[k * 2] = (x + 0.5) / TW; uv[k * 2 + 1] = 1 - (y + 0.5) / TH;
  }
  const idx = new Uint32Array((nx - 1) * (ny - 1) * 6); let p = 0;
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1;
    idx[p++] = a; idx[p++] = c; idx[p++] = b; idx[p++] = b; idx[p++] = c; idx[p++] = d;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));

  const tex = (im, nearest) => {
    const t = new THREE.Texture(im); t.flipY = true; t.colorSpace = THREE.NoColorSpace;
    if (nearest) { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; }
    else { t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; }
    t.needsUpdate = true; return t;
  };
  const regioni = spec.pass === 'regioni';
  const mat = new THREE.MeshBasicMaterial({ map: regioni ? tex(imReg, true) : tex(imCol, false), side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(geo, mat);
  scene.add(mesh);
  if (regioni) scene.background = new THREE.Color(0x000000);

  const fov = spec.fov || 20, tilt = (spec.tilt ?? 10) * Math.PI / 180;
  const camera = new THREE.PerspectiveCamera(fov, W / H, 1, 20000);
  camera.up.set(0, 0, -1);
  const cams = spec.cams || [[TW / 2, TH / 2, 3]];
  const fps = spec.fps || 30;
  return {
    scene, camera, ownsLight: true,
    update(t) {
      const c = cams[Math.max(0, Math.min(cams.length - 1, Math.round(t * fps)))];
      const [cx, cy, ppn] = c;
      // centro dello schermo (y 320) = punto a terra; la regione sta a y 300 (20 px nativi sopra il centro)
      const tx = cx, tz = cy + 20 * ppn;
      const d = (H / (W / 360) * ppn / 2) / Math.tan(fov * Math.PI / 360);
      camera.position.set(tx, d * Math.cos(tilt), tz + d * Math.sin(tilt));
      camera.lookAt(tx, 0, tz);
    },
  };
}
