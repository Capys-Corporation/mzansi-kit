// What the three examples share: the light, the sky and a loader for the models. Models: mzansi-kit by Capys Corporation, CC BY 4.0.
import * as THREE from '../lib/three.module.min.js';
import { GLTFLoader } from '../lib/GLTFLoader.js';
import { clone } from '../lib/SkeletonUtils.js';
export { THREE };

export function stage(canvas, { fov = 40, sky = ['#4080d0', '#9ec7eb', '#eecca0'], reach = 30, far = 400, soft = 2048 } = {}) {
  const paint = new THREE.WebGLRenderer({ canvas, antialias: true });
  paint.shadowMap.enabled = true; paint.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), eye = new THREE.PerspectiveCamera(fov, 1, 0.1, far);
  if (sky) {
    const c = document.createElement('canvas'); c.width = 4; c.height = 256;
    const g = c.getContext('2d'), f = g.createLinearGradient(0, 0, 0, 256); f.addColorStop(0, sky[0]); f.addColorStop(0.55, sky[0]); f.addColorStop(0.84, sky[1]); f.addColorStop(0.955, sky[2]); f.addColorStop(1, sky[2]);
    g.fillStyle = f; g.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const dome = new THREE.Mesh(new THREE.SphereGeometry(far * 0.9, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.52), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false, depthWrite: false }));
    dome.onBeforeRender = () => {}; scene.add(dome); scene.userData.dome = dome;
  }
  const sun = new THREE.DirectionalLight(0xffe6c4, 3.3); sun.castShadow = true;
  sun.shadow.mapSize.set(soft, soft); sun.shadow.normalBias = 0.03; sun.shadow.bias = -0.0004; sun.shadow.radius = 3;
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 160 });
  scene.add(sun, sun.target, new THREE.HemisphereLight(0xcfe2fb, 0xc79f6c, 1.55));
  const from = new THREE.Vector3(-0.42, 0.72, 0.62).normalize().multiplyScalar(70);
  const shine = (x, y, z) => { sun.target.position.set(x, y, z); sun.position.copy(sun.target.position).add(from); };
  shine(0, 0, 0);
  function fit() {
    const w = canvas.clientWidth, h = canvas.clientHeight, d = Math.min(devicePixelRatio, 2);
    if (canvas.width !== Math.round(w * d) || canvas.height !== Math.round(h * d)) { paint.setPixelRatio(d); paint.setSize(w, h, false); eye.aspect = w / h; eye.updateProjectionMatrix(); }
    if (scene.userData.dome) scene.userData.dome.position.set(eye.position.x, 0, eye.position.z);
  }
  return { scene, eye, shine, draw() { fit(); paint.render(scene, eye); }, get tall() { return canvas.clientHeight > canvas.clientWidth; } };
}

const loader = new GLTFLoader(), kept = new Map();
/** One model by its file name. Every call gives a new copy that shares its shape with the others. */
export async function model(name) {
  if (!kept.has(name)) kept.set(name, loader.loadAsync(new URL('../m/' + name + '.glb', import.meta.url).href));
  const g = await kept.get(name), body = clone(g.scene);
  body.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; } });
  const out = new THREE.Group(); out.add(body);
  if (g.animations.length) {
    const mixer = new THREE.AnimationMixer(body); let now = null; out.mixer = mixer;
    out.play = (clip, at = 0) => { const a = mixer.clipAction(g.animations.find((c) => c.name === clip)); if (now && now !== a) now.stop(); a.reset().play(); a.time = at; now = a; return out; };
  }
  return out;
}
export const slab = (scene, color, y = 0, w = 900, d = 900, x = 0, z = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color, roughness: 1 })); m.position.set(x, y, z); m.receiveShadow = true; scene.add(m); return m; };

/** Runs step(seconds) for every picture. With ?film the clock stands still until somebody calls window.film(seconds). */
export function run(step, ready) {
  if (new URLSearchParams(location.search).has('film')) { window.film = step; ready.then(() => { step(0); document.body.dataset.ready = '1'; }); return; }
  let last = 0; const tick = (now) => { step(Math.min(0.05, (now - last) / 1000 || 0)); last = now; requestAnimationFrame(tick); };
  ready.then(() => { document.body.dataset.ready = '1'; requestAnimationFrame(tick); });
}
export const spring = (d, a, k, w) => (d > 0 ? a * Math.exp(-k * d) * Math.cos(w * d) : 0);
