// Draws the small pictures of the ready sets and hands them to the file server. Only for whoever builds the page:
//   node street/serve.mjs out/street 8847 --take     then open http://localhost:8847/?test and run in the page:
//   (await import('./sets.js')).default()
export default async function pictures() {
  const { THREE, scene, renderer, floor, lay, bodies } = window;
  const book = await (await fetch('things.json')).json();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 500), size = renderer.getSize(new THREE.Vector2()), sharp = renderer.getPixelRatio();
  const done = [];
  for (const [key, set] of Object.entries(book.sets)) {
    lay({ ground: 'sand', light: 'day', items: set.items.map(([n, x, z, r, y]) => ({ n, x, z, r, y })) });
    await new Promise((ok) => setTimeout(ok, 1500));
    const box = new THREE.Box3();
    for (const body of bodies.values()) box.expandByObject(body);
    const mid = box.getCenter(new THREE.Vector3()), way = new THREE.Vector3(0.62, /road/.test(key) ? 1.1 : 0.42, 1).normalize();
    const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => new THREE.Vector3(i & 1 ? box.min.x : box.max.x, i & 2 ? box.min.y : box.max.y, i & 4 ? box.min.z : box.max.z));
    for (let far = 3; far < 200; far *= 1.03) {
      camera.position.copy(mid).addScaledVector(way, far);
      camera.lookAt(mid);
      camera.updateMatrixWorld();
      if (corners.every((p) => { const q = p.clone().project(camera); return Math.max(Math.abs(q.x), Math.abs(q.y)) < 0.97; })) break;
    }
    const back = scene.background, fog = scene.fog;
    scene.background = new THREE.Color('#ece6da'); scene.fog = null; floor.visible = false;
    renderer.setPixelRatio(1); renderer.setSize(450, 450, false);
    renderer.render(scene, camera);
    const small = document.createElement('canvas');
    small.width = small.height = 180;
    small.getContext('2d').drawImage(renderer.domElement, 0, 0, 180, 180);
    scene.background = back; scene.fog = fog; floor.visible = true;
    renderer.setPixelRatio(sharp); renderer.setSize(size.x, size.y, false);
    const blob = await new Promise((ok) => small.toBlob(ok, 'image/webp', 0.86));
    done.push(key, blob.size, (await fetch('sets/' + key + '.webp', { method: 'PUT', body: blob })).status);
  }
  return done;
}
