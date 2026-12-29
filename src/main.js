import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'meshoptimizer/meshopt_decoder.module.js';
const canvas = document.querySelector('canvas'),
  loading = document.querySelector('#loading');
const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.6));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.03;
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(34, 1, 0.07, 320);
const controls = new OrbitControls(camera, canvas);
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 1.65;
controls.maxDistance = 165;
controls.enableDamping = false;
const hemi = new T.HemisphereLight(0xfff6ef, 0xf9dcc1, 1.69);
const sun = new T.DirectionalLight(0xffedcd, 3.22);
sun.position.set(-37, 56, 32);
sun.castShadow = true;
Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 125 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.00017;
sun.shadow.normalBias = 0.035;
sun.shadow.mapSize.set(2048, 2048);
const fill = new T.DirectionalLight(0xffefd8, 0.81);
fill.position.set(14, 20, -19);
const ground = new T.Mesh(
  new T.PlaneGeometry(500, 500),
  new T.MeshStandardMaterial({ color: 0xb8b4aa, roughness: 1 }),
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.09;
ground.receiveShadow = true;
scene.background = new T.Color(0xe2ddd2);
scene.add(ground, sun, fill, hemi);
let ready = false,
  mats = new Set(),
  frameId = 0;
const draw = () => {
  if (!ready || frameId) return;
  frameId = requestAnimationFrame(() => {
    frameId = 0;
    renderer.render(scene, camera);
  });
};
controls.addEventListener('change', draw);
const points = [
  [[17, 72, 69], [0, 0.6, 0], 36],
  [[2, 3.56, 36], [0, 3.18, 21], 39],
  [[6.22, 7.56, 11.39], [0, 3.52, -0.72], 59],
  [[11.61, 4.78, 11.84], [14.22, 4.64, 0.13], 62],
  [[0, 105, 0.02], [0, 0.022, 0], 36],
];
let current = 0;
function preset(n, reposition = true) {
  current = n;
  document.body.classList.toggle('closeup', n !== 0 && n !== 4);
  let [p, t, f] = points[n];
  if (reposition) {
    camera.position.set(...p);
    controls.target.set(...t);
  }
  if (innerWidth < innerHeight) {
    f = (2 * Math.atan((Math.tan((f * Math.PI) / 360) * innerHeight) / innerWidth) * 180) / Math.PI;
  }
  camera.fov = f;
  camera.updateProjectionMatrix();
  controls.update();
  document.querySelectorAll('nav button').forEach((b, i) => b.classList.toggle('on', n === i));
  draw();
}

function resize() {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  preset(current, false);
}
addEventListener('resize', resize);
resize();
preset(0);
const nav = document.querySelectorAll('nav button');
nav.forEach((b, i) => (b.onclick = () => preset(i)));
function toggle(id, run) {
  const button = document.getElementById(id);
  button.setAttribute('aria-pressed', 'false');
  button.onclick = () => {
    const on = button.classList.toggle('on');
    button.setAttribute('aria-pressed', String(on));
    run(on);
    renderer.shadowMap.needsUpdate = true;
    draw();
  };
}
async function load() {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const { scene: model } = await loader.loadAsync('./Hean.glb', (e) => {
    if (e.total)
      loading.textContent = '正在载入禾安楼 · ' + Math.round((e.loaded * 100) / e.total) + '%';
  });
  const doors = [],
    roofs = [],
    leaves = [];
  model.traverse((o) => {
    if (o.name.includes('Great_roof')) roofs.push(o);
    if (o.name.startsWith('Door')) leaves.push(o);
    if (!o.isMesh) return;
    o.castShadow = true;
    o.receiveShadow = true;
    mats.add(o.material);
    if (o.material.map) o.material.map.anisotropy = 4;
  });
  // Meshopt quantization recenters the mesh. Restore the original hinge
  // as a parent, keeping the compressed mesh transform intact.
  for (const leaf of leaves) {
    const pivot = new T.Group();
    pivot.position.set(Math.sign(leaf.position.x) * 1.268, 0.134, 21.99);
    model.add(pivot);
    pivot.attach(leaf);
    doors.push(pivot);
  }
  scene.add(model);
  toggle('roof', (on) => roofs.forEach((o) => (o.visible = !on)));
  toggle('wire', (on) => mats.forEach((m) => (m.wireframe = on)));
  toggle('dusk', (on) => {
    document.body.classList.toggle('dusk', on);
    scene.background.set(on ? 0x344158 : 0xe2ddd2);
    sun.color.set(on ? 0xffa567 : 0xffedcd);
    sun.position.set(-37, on ? 12 : 56, 32);
    sun.intensity = on ? 2.05 : 3.22;
    hemi.color.set(on ? 0xaacbff : 0xfff6ef);
    hemi.intensity = on ? 0.64 : 1.69;
    fill.intensity = on ? 0.24 : 0.81;
    for (const m of mats)
      if (/silk|lantern/i.test(m.name) && m.emissive) m.emissive.set(on ? 0xc34a13 : 0);
  });
  let rotationFrame = 0;
  toggle('rotate', (on) => {
    controls.autoRotate = on;
    controls.autoRotateSpeed = 0.58;
    cancelAnimationFrame(rotationFrame);
    const turn = () => {
      controls.update();
      rotationFrame = requestAnimationFrame(turn);
    };
    if (on) turn();
  });
  let angle = 0,
    motion = 0;
  toggle('door', (on) => {
    cancelAnimationFrame(motion);
    const start = angle,
      end = on ? Math.PI / 2 : 0,
      time = performance.now();
    function step(now) {
      const t = Math.min(1, (now - time) / 720);
      angle = T.MathUtils.lerp(start, end, t * t * (3 - 2 * t));
      for (const o of doors) o.rotation.y = angle * Math.sign(o.position.x);
      renderer.shadowMap.needsUpdate = true;
      draw();
      if (t < 1) motion = requestAnimationFrame(step);
    }
    motion = requestAnimationFrame(step);
  });
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;
  ready = true;
  draw();
  loading.hidden = true;
}
load().catch((err) => {
  loading.textContent = '模型加载失败，请刷新或下载完整模型。';
  console.error(err);
});
