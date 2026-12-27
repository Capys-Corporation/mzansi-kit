// Turn one model round. Loaded only when somebody opens a model.
import * as THREE from './lib/three.module.min.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { OrbitControls } from './lib/OrbitControls.js';

export function start(canvas, calm) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(28, 1, 0.01, 50);
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.9);
  sun.position.set(-1.3, 2.1, 1.7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.normalBias = 0.006;
  sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -0.95, right: 0.95, top: 0.95, bottom: -0.95, near: 0.1, far: 6 });
  const floor = new THREE.Mesh(new THREE.CircleGeometry(4, 40).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.24 }));
  floor.receiveShadow = true;
  scene.add(new THREE.HemisphereLight(0xdfeefc, 0xb9a58a, 1.75), sun, floor);
  const eye = new OrbitControls(camera, canvas);
  Object.assign(eye, { enableDamping: !calm, enablePan: false, minDistance: 0.7, maxDistance: 5, maxPolarAngle: 1.62, autoRotateSpeed: 1.6 });
  const loader = new GLTFLoader(), clock = new THREE.Clock();
  let body = null, mixer = null, clips = [], on = false, still = 0, ask = 0, newest = '';

  function fit() {
    const w = canvas.clientWidth, h = canvas.clientHeight, dots = Math.min(devicePixelRatio, 2);
    if (!w || !h) return;
    if (canvas.width !== Math.round(w * dots) || canvas.height !== Math.round(h * dots)) {
      renderer.setPixelRatio(dots); renderer.setSize(w, h, false);
      camera.aspect = w / h; camera.updateProjectionMatrix();
    }
  }
  function draw() {
    ask = 0;
    if (!on) return;
    fit();
    const past = Math.min(clock.getDelta(), 0.1);
    if (mixer) mixer.update(past);
    const moved = eye.update(past);
    renderer.render(scene, camera);
    still = moved || mixer || eye.autoRotate ? 0 : still + 1;
    if (still < 4) next();                                     // nothing moves: stop drawing, the battery is not ours
  }
  const next = () => { if (!ask) ask = requestAnimationFrame(draw); };
  const wake = () => { still = 0; next(); };
  eye.addEventListener('change', wake);
  eye.addEventListener('start', () => { eye.autoRotate = false; wake(); });
  new ResizeObserver(wake).observe(canvas);
  document.addEventListener('visibilitychange', () => { clock.getDelta(); if (!document.hidden) wake(); });
  canvas.addEventListener('keydown', (e) => {
    const at = new THREE.Spherical().setFromVector3(camera.position.clone().sub(eye.target));
    const key = e.key;
    if (key === 'ArrowLeft') at.theta -= 0.2; else if (key === 'ArrowRight') at.theta += 0.2;
    else if (key === 'ArrowUp') at.phi = Math.max(0.1, at.phi - 0.12); else if (key === 'ArrowDown') at.phi = Math.min(1.62, at.phi + 0.12);
    else if (key === '+' || key === '=') at.radius = Math.max(0.7, at.radius * 0.88); else if (key === '-') at.radius = Math.min(5, at.radius * 1.14);
    else return;
    e.preventDefault();
    eye.autoRotate = false;
    camera.position.setFromSpherical(at).add(eye.target);
    wake();
  });
  function clear() {
    if (!body) return;
    scene.remove(body);
    body.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const m of [o.material].flat()) { m.map?.dispose(); m.dispose(); } } });
    body = mixer = null; clips = [];
  }
  function move(name) {
    if (!mixer) return;
    mixer.stopAllAction();
    const clip = clips.find((c) => c.name === name);
    if (clip) mixer.clipAction(clip).play();
    if (calm) { mixer.update(0.3); mixer.timeScale = 0; }
    wake();
  }
  return {
    async show(file, pose) {
      newest = file;
      const g = await loader.loadAsync(file);
      if (newest !== file) return;
      clear();
      body = new THREE.Group();
      body.add(g.scene);
      g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material.transparent; o.receiveShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; } });
      const box = new THREE.Box3().setFromObject(g.scene), wide = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
      const k = 1 / Math.max(wide.length(), 0.001);            // every thing as large as the stage, a bee as well as a lighthouse
      body.scale.setScalar(k);
      body.position.set(-mid.x * k, -box.min.y * k, -mid.z * k);
      scene.add(body);
      clips = g.animations;
      if (pose && clips.length) { mixer = new THREE.AnimationMixer(g.scene); move(pose); }
      on = true;
      fit();
      const narrow = Math.max(1, 1.05 / camera.aspect);
      eye.target.set(0, (wide.y * k) / 2, 0);
      camera.position.set(1.18, (wide.y * k) / 2 + 0.62, 1.85).sub(eye.target).normalize().multiplyScalar(2.25 * narrow).add(eye.target);
      eye.maxDistance = 5 * narrow;
      eye.autoRotate = !calm;
      eye.update();
      clock.getDelta();
      wake();
    },
    move,
    stop() { newest = ''; on = false; clear(); },
  };
}
