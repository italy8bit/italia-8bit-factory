// Prova di three.quarks: zampillo d'acqua, fumo da un comignolo, fiamma con scintille, polvere dorata.
// Particelle quadrate (texture 1 pixel bianco, colore per particella): il post-filtro le riporta alla tavolozza.
import * as THREE from '../vendor/three/three.module.js';
import { toon } from '../lib/pixel.js';
import { color } from '../lib/kit.js';
import { matTex } from '../lib/library.js';
import { particles } from '../lib/particles.js';

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 500);
  camera.position.set(0, 3.4, 13); camera.lookAt(0, 2.4, 0); scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x806050, 1.3));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2); sun.position.set(-5, 10, 6); scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), toon({ map: await matTex('sampietrini', [30, 30]) }));
  ground.rotation.x = -Math.PI / 2; scene.add(ground);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 14), toon({ map: await matTex('intonaco_ocra', [30, 11]) }));
  wall.position.set(0, 7, -4); scene.add(wall);
  const basin = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.6, 8), toon({ map: await matTex('travertino', [3, 1]) }));
  basin.position.set(-2.2, 0.3, 0); scene.add(basin);
  const chimney = new THREE.Mesh(new THREE.BoxGeometry(0.7, 3, 0.7), toon({ map: await matTex('mattoni', [1, 3]) }));
  chimney.position.set(2.4, 1.5, -1.5); scene.add(chimney);
  const brazier = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.35, 0.5, 8), color('#202755'));
  brazier.position.set(0.3, 0.25, 1); scene.add(brazier);

  const px = (() => { const c = document.createElement('canvas'); c.width = c.height = 2; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 2, 2); const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; return t; })();
  const mat = (blend = THREE.NormalBlending) => new THREE.MeshBasicMaterial({ map: px, transparent: true, blending: blend, depthWrite: false });
  const fx = particles(scene, (Q, br) => {
    const V4 = (h, a = 1) => { const c = new THREE.Color(h); return new Q.Vector4(c.r, c.g, c.b, a); };
    const sys = (o, pos, rot) => {
      const ps = new Q.ParticleSystem({ material: mat(o.blend), renderMode: Q.RenderMode.BillBoard, ...o });
      ps.emitter.position.set(...pos); if (rot) ps.emitter.rotation.set(...rot);
      br.addSystem(ps); scene.add(ps.emitter); return ps;
    };
    return [
      // zampillo: cono stretto verso l'alto, gravità, gocce azzurre
      sys({ duration: 1, looping: true, startLife: new Q.IntervalValue(0.8, 1.1), startSpeed: new Q.IntervalValue(4.2, 5.0),
        startSize: new Q.IntervalValue(0.07, 0.11), startColor: new Q.RandomColor(V4('#7bbbdc'), V4('#fff6ec')),
        emissionOverTime: new Q.ConstantValue(90), shape: new Q.ConeEmitter({ radius: 0.05, angle: 0.12 }),
        behaviors: [new Q.ApplyForce(new THREE.Vector3(0, -1, 0), new Q.ConstantValue(9.8))] }, [-2.2, 0.62, 0], [-Math.PI / 2, 0, 0]),
      // fumo: sbuffi grigi che salgono, crescono e si dissolvono
      sys({ duration: 1, looping: true, startLife: new Q.IntervalValue(2.5, 3.2), startSpeed: new Q.IntervalValue(0.5, 0.8),
        startSize: new Q.IntervalValue(0.25, 0.4), startColor: new Q.RandomColor(V4('#817788', 0.9), V4('#aba1ac', 0.9)),
        emissionOverTime: new Q.ConstantValue(10), shape: new Q.ConeEmitter({ radius: 0.2, angle: 0.25 }),
        behaviors: [new Q.SizeOverLife(new Q.PiecewiseBezier([[new Q.Bezier(1, 2, 3, 4), 0]])),
          new Q.ColorOverLife(new Q.Gradient([[new THREE.Vector3(1, 1, 1), 0], [new THREE.Vector3(1, 1, 1), 1]], [[0.9, 0], [0, 1]])),
          new Q.ApplyForce(new THREE.Vector3(1, 0, 0), new Q.ConstantValue(0.35))] }, [2.4, 3.05, -1.5], [-Math.PI / 2, 0, 0]),
      // fiamma: lingue arancio che salgono veloci e rimpiccioliscono
      sys({ duration: 1, looping: true, startLife: new Q.IntervalValue(0.35, 0.6), startSpeed: new Q.IntervalValue(1.2, 2.0),
        startSize: new Q.IntervalValue(0.16, 0.26), startColor: new Q.RandomColor(V4('#e95631'), V4('#f4d13c')),
        emissionOverTime: new Q.ConstantValue(70), shape: new Q.ConeEmitter({ radius: 0.3, angle: 0.15 }), blend: THREE.AdditiveBlending,
        behaviors: [new Q.SizeOverLife(new Q.PiecewiseBezier([[new Q.Bezier(1, 0.8, 0.5, 0.1), 0]]))] }, [0.3, 0.5, 1], [-Math.PI / 2, 0, 0]),
      // scintille: pochi punti gialli che volano più in alto
      sys({ duration: 1, looping: true, startLife: new Q.IntervalValue(0.8, 1.4), startSpeed: new Q.IntervalValue(2, 3.5),
        startSize: new Q.ConstantValue(0.05), startColor: new Q.ConstantColor(V4('#fceb7d')),
        emissionOverTime: new Q.ConstantValue(8), shape: new Q.ConeEmitter({ radius: 0.2, angle: 0.4 }),
        behaviors: [new Q.ApplyForce(new THREE.Vector3(0, -1, 0), new Q.ConstantValue(2))] }, [0.3, 0.6, 1], [-Math.PI / 2, 0, 0]),
    ];
  }, { warm: 3 });
  return {
    scene, camera,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 60, fogFar: 300, fogMax: 0.3, sat: 1.1, ditherBias: 0.55 },
    update(t, tau) { fx.at(tau); },
  };
}
