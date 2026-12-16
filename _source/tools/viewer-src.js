// Visionneuse 3D O&D (moteur Bristol animé avec vue en coupe, pièces simples) — chargée à la demande.
import { WebGLRenderer, Scene, PerspectiveCamera, AmbientLight, DirectionalLight, Group, Mesh, LineSegments, EdgesGeometry,
  BufferGeometry, BufferAttribute, MeshStandardMaterial, LineBasicMaterial, Vector3, Plane, DoubleSide } from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";

const pad = n => (n + 3) & ~3;
function parse(buf) {
  // format OD3B : bornes, puis pour chaque partie sommets uint16 quantifiés + indices ; normales lissées avec arêtes vives conservées
  const h = new Float32Array(buf, 4, 6), cnt = new Uint32Array(buf, 28, 8); let off = 60; const parts = [];
  for (let g = 0; g < 4; g++) {
    const nv = cnt[g * 2], ni = cnt[g * 2 + 1]; if (!nv) continue;
    const q = new Uint16Array(buf, off, nv * 3), p = new Float32Array(nv * 3); off += pad(nv * 6);
    for (let i = 0; i < nv * 3; i++) { const k = i % 3; p[i] = h[k] + q[i] / 65535 * (h[k + 3] - h[k]); }
    const idx = nv < 65536 ? new Uint16Array(buf, off, ni) : new Uint32Array(buf, off, ni); off += pad(ni * (nv < 65536 ? 2 : 4));
    const geo = new BufferGeometry(); geo.setAttribute("position", new BufferAttribute(p, 3)); geo.setIndex(new BufferAttribute(idx.slice(), 1));
    const smooth = toCreasedNormals(geo, Math.PI / 5); smooth.userData.edges = new EdgesGeometry(geo, 30); parts.push(smooth);
  }
  return parts;
}
const C = { face: 0xf1f4f6, edge: 0x1b2730, hot: 0x00c1ea };
const mats = () => ({
  M: new MeshStandardMaterial({ color: C.face, roughness: .85, metalness: .05, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
  L: new LineBasicMaterial({ color: C.edge, transparent: true, opacity: .62 }),
  H: new MeshStandardMaterial({ color: C.hot, roughness: .55, emissive: 0x003a47, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
  LH: new LineBasicMaterial({ color: 0x00617a })
});

function engine(parts) {
  const m = mats(), PL = new Plane();
  const MC = m.M.clone(); MC.side = DoubleSide; MC.clippingPlanes = [PL];
  const LC = m.L.clone(); LC.opacity = .35; LC.clippingPlanes = [PL];
  const mk = g => { const o = new Group(); o.add(new Mesh(g, m.M), new LineSegments(g.userData.edges, m.L)); return o; };
  const P0 = new Vector3(0, 2.6, 14.8), PIN = new Vector3(0, 0, 80.7), RL = P0.distanceTo(PIN);
  parts[2].translate(0, -P0.y, -P0.z); parts[2].userData.edges.translate(0, -P0.y, -P0.z);
  const inner = new Group(), fix = mk(parts[0]), crank = mk(parts[1]), rod = mk(parts[2]), pis = mk(parts[3]); inner.add(fix, crank, rod, pis);
  parts[0].computeBoundingBox(); const c = parts[0].boundingBox.getCenter(new Vector3()); inner.position.sub(c);
  const W = new Group(); W.rotation.x = -Math.PI / 2; W.add(inner); W.userData.R = parts[0].boundingBox.getSize(new Vector3()).length() / 2;
  const ang = (y, z) => Math.atan2(z, y), a0 = ang(PIN.y - P0.y, PIN.z - P0.z), zp0 = P0.z + Math.sqrt(RL * RL - P0.y * P0.y);
  W.userData.set = phi => {
    crank.rotation.x = phi; const cy = Math.cos(phi), sy = Math.sin(phi), py = P0.y * cy - P0.z * sy, pz = P0.y * sy + P0.z * cy;
    const zp = pz + Math.sqrt(RL * RL - py * py); pis.position.z = zp - zp0; rod.position.set(0, py, pz); rod.rotation.x = ang(-py, zp - pz) - a0;
  };
  let cut = false;
  W.userData.cut = v => {
    cut = v; fix.children[0].material = v ? MC : m.M; fix.children[1].material = v ? LC : m.L;
    [crank, rod, pis].forEach(o => { o.children[0].material = v ? m.H : m.M; o.children[1].material = v ? m.LH : m.L; });
  };
  W.userData.plane = () => { if (!cut) return; inner.updateMatrixWorld(); PL.setFromNormalAndCoplanarPoint(new Vector3(1, 0, 0).transformDirection(inner.matrixWorld), new Vector3().applyMatrix4(inner.matrixWorld)); };
  W.userData.set(0); return W;
}
function single(parts) {
  const m = mats(), g = parts[0]; g.computeBoundingBox(); const ce = g.boundingBox.getCenter(new Vector3()).negate(); g.translate(ce.x, ce.y, ce.z); g.userData.edges.translate(ce.x, ce.y, ce.z); g.computeBoundingSphere();
  const W = new Group(); W.rotation.x = -Math.PI / 2; W.add(new Mesh(g, m.M), new LineSegments(g.userData.edges, m.L)); W.userData.R = g.boundingSphere.radius; return W;
}

export function mount(el, buf) {
  let r; try { r = new WebGLRenderer({ antialias: true, alpha: true }); } catch (e) { return false; }
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.localClippingEnabled = true; el.querySelector(".v3d-stage").appendChild(r.domElement);
  const parts = parse(buf), isEngine = parts.length === 4, obj = isEngine ? engine(parts) : single(parts), R = obj.userData.R;
  const sc = new Scene(); sc.add(obj, new AmbientLight(0xffffff, 1.6)); const dl = new DirectionalLight(0xffffff, 1.6); sc.add(dl);
  const cam = new PerspectiveCamera(28, 1, R * .1, R * 20); const fk = isEngine ? 1 : .98; const home = new Vector3(R * 2.05 * fk, R * 1.1 * fk, R * 2.05 * fk); cam.position.copy(home);
  const ct = new OrbitControls(cam, r.domElement); ct.enableDamping = true; ct.enablePan = false; ct.enableZoom = false; ct.autoRotate = !reduce; ct.autoRotateSpeed = 1.6; ct.rotateSpeed = .8;
  ct.addEventListener("start", () => { ct.autoRotate = false; });
  let vis = true; new IntersectionObserver(es => { vis = es[0].isIntersecting; }).observe(el);
  const size = () => { const w = el.clientWidth, h = el.querySelector(".v3d-stage").clientHeight; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
  size(); addEventListener("resize", size); if (cam.aspect > 1.3) { home.multiplyScalar(isEngine ? 1.3 : 1.05); cam.position.copy(home); }
  let phi = 0, on = isEngine && !reduce, lt = performance.now();
  const runB = el.querySelector(".v3d-run"), cutB = el.querySelector(".v3d-cut");
  if (isEngine && runB) { runB.hidden = false; runB.setAttribute("aria-pressed", String(on)); runB.addEventListener("click", () => { on = !on; runB.setAttribute("aria-pressed", String(on)); }); }
  if (isEngine && cutB) {
    cutB.hidden = false; let c = false;
    cutB.addEventListener("click", () => { c = !c; obj.userData.cut(c); cutB.setAttribute("aria-pressed", String(c)); ct.autoRotate = false;
      cam.position.copy(c ? new Vector3(-R * 3.0, R * .35, R * .45) : home); if (c && !on && !reduce) { on = true; runB && runB.setAttribute("aria-pressed", "true"); } });
  }
  (function loop(t) {
    requestAnimationFrame(loop); const dt = Math.min(.05, ((t || lt) - lt) / 1000); lt = t || lt; if (!vis) return;
    if (isEngine && on) { phi += dt * Math.PI * 2 * .9; obj.userData.set(phi); }
    if (isEngine) obj.userData.plane(); ct.update(); dl.position.copy(cam.position).add(new Vector3(0, R, 0)); r.render(sc, cam);
  })();
  el.classList.add("live"); return true;
}
