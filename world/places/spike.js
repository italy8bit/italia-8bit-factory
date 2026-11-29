// Spike di fattibilità: cubo low poly con texture pixel, luce a bande, cielo al tramonto.
import { TEX, toon, skyDome } from '../lib/pixel.js';

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 1000);
  const sunDir = new THREE.Vector3(-0.4, 0.15, -1);
  const sky = skyDome('cielo', { sunDir }); sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xffd9b0, 0x5c1f2e, 1.2));
  const sun = new THREE.DirectionalLight(0xffc888, 3.0); sun.position.set(-4, 3, 6); scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), toon({ map: TEX.grass() }));
  ground.material.map.repeat.set(20, 20); ground.rotation.x = -Math.PI / 2; scene.add(ground);
  const cube = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), toon({ map: TEX.brick() }));
  cube.position.y = 1.2; scene.add(cube);
  const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 3, 8), toon({ map: TEX.travertine() }));
  pillar.position.set(2.6, 1.5, -1.5); scene.add(pillar);
  return {
    scene, camera,
    update(t) {
      cube.rotation.y = t * 1.2;
      const a = 0.6 + t * 0.4;
      camera.position.set(Math.sin(a) * 7, 3.2, Math.cos(a) * 7);
      camera.lookAt(0, 1.2, 0);
    },
  };
}
