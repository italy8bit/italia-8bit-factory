// Libreria di texture fisse (assets/, generata da engine/library.py) per il mondo 3D low poly.
// matTex('sampietrini', [rx, ry]) -> texture ripetuta, texel nitidi; waterTex('fontana') -> {tex, set(tau)} animata.
import * as THREE from '../vendor/three/three.module.js';

const cache = {};
async function image(url) {
  if (!cache[url]) cache[url] = new Promise((ok, ko) => { const im = new Image(); im.onload = () => ok(im); im.onerror = ko; im.src = url; });
  return cache[url];
}
function canvasTex(cv, repeat) {
  const t = new THREE.CanvasTexture(cv);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapNearestFilter; t.generateMipmaps = true;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace;
  t.repeat.set(repeat[0], repeat[1]);
  return t;
}
export async function matTex(name, repeat = [1, 1]) {
  const im = await image(`/assets/materials/${name}.png`);
  const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height;
  cv.getContext('2d').drawImage(im, 0, 0);
  return canvasTex(cv, repeat);
}
// acqua: striscia di N fotogrammi -> una tela che si ridisegna col fotogramma giusto (loop di `cycle` secondi)
export async function waterTex(name, repeat = [1, 1], cycle = 1.25, frames = 12) {
  const im = await image(`/assets/water/${name}.png`);
  const fw = im.width / frames;
  const cv = document.createElement('canvas'); cv.width = fw; cv.height = im.height;
  const ctx = cv.getContext('2d');
  const tex = canvasTex(cv, repeat);
  let last = -1;
  const set = (tau) => {
    const i = Math.floor((((tau % cycle) + cycle) % cycle) / cycle * frames) % frames;
    if (i === last) return;
    ctx.clearRect(0, 0, fw, im.height); ctx.drawImage(im, i * fw, 0, fw, im.height, 0, 0, fw, im.height);
    tex.needsUpdate = true; last = i;
  };
  set(0);
  return { tex, set };
}
