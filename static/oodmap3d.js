// SonoSeg – bản đồ ảnh lạ 3D (đặc tả specs/003-giao-dien-3d, FR-41, FR-42, FR-46).
// Khoảng cách tới tâm = điểm khác lạ (đặc tả 002) đổi thang đơn điệu: mặt cầu bán kính 1 là ngưỡng lạ (p99),
// mặt cầu trong là ngưỡng hơi lạ (p95). Hướng chỉ để các nhóm ảnh tách nhau, không mang ý nghĩa.
import * as THREE from "three";
import { OrbitControls } from "/static/vendor/OrbitControls.js";

const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
export const COL = { ref: "#8796a8", g0: "#3b82f6", g1: "#e8590c", cur: "#facc15", r95: "#facc15", r99: "#f43f5e" };
const LV = { in: "bình thường", borderline: "hơi lạ", out: "lạ", unknown: "chưa xác định" };
const F = (v, d = 1) => (v == null ? "–" : Number(v).toFixed(d).replace(".", ","));

function webgl() {
  try { const c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch { return false; }
}

// thay thế tĩnh: thanh một chiều cùng thang bán kính, hai vạch ngưỡng
function strip(el, m, cur) {
  const x = (r) => `${(Math.min(r, m.r_max) / m.r_max) * 100}%`, rc = cur ? Math.hypot(...cur.pos) : null;
  const dots = (g, c) => g.pos.map((p) => `<i style="left:${x(Math.hypot(...p))};background:${c}"></i>`).join("");
  el.innerHTML = `<div class="om-strip" role="img" aria-label="Thang điểm khác lạ một chiều">
      <div class="om-track">${dots(m.ref, COL.ref)}${m.groups.map((g, i) => dots(g, COL["g" + i])).join("")}
        <b class="om-t95" style="left:${x(m.r95)}"></b><b class="om-t99" style="left:${x(1)}"></b>${rc != null ? `<em style="left:${x(rc)}"></em>` : ""}</div>
      <div class="om-scale"><span>tâm</span><span style="left:${x(m.r95)}">hơi lạ</span><span style="left:${x(1)}">lạ</span><span>rìa</span></div></div>`;
  Object.assign(el.dataset, { ready: "1", mode: "fallback", motion: "off", groups: String(m.groups.length) });
  el.sono = { dispose() { el.innerHTML = ""; delete el.sono; } };
  return el.sono;
}

export function mount(el, m, cur, opt = {}) {
  if (el.sono) el.sono.dispose();
  if (!webgl()) return strip(el, m, cur);
  const motion = !reduced() && opt.autoRotate !== false;
  const W = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
  W.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  el.innerHTML = ""; el.appendChild(W.domElement);
  const cvs = W.domElement; cvs.tabIndex = 0; cvs.setAttribute("role", "img");
  const tag = document.createElement("div"); tag.className = "om-tag"; el.appendChild(tag);

  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 0.05, 50);
  // khung nhìn vừa đủ chứa điểm xa nhất (kể cả ảnh hiện tại) và mặt cầu lạ
  const rad = (p) => Math.hypot(p[0], p[1], p[2]);
  const R = Math.max(1.15, ...m.ref.pos.map(rad), ...m.groups.flatMap((g) => g.pos.map(rad)), cur && cur.pos ? rad(cur.pos) : 0);
  const DIR = new THREE.Vector3(0.5, 0.36, 0.79).normalize(), HOME = new THREE.Vector3();
  let touched = false;
  const fit = () => { const vf = THREE.MathUtils.degToRad(cam.fov) / 2, hf = Math.atan(Math.tan(vf) * cam.aspect); HOME.copy(DIR).multiplyScalar((R * 1.08) / Math.sin(Math.min(vf, hf))); if (!touched) cam.position.copy(HOME); };
  scene.add(new THREE.AmbientLight("#ffffff", 0.9));
  const dl = new THREE.DirectionalLight("#ffffff", 1.2); dl.position.set(3, 4, 5); scene.add(dl);

  // hai mặt cầu ngưỡng
  const shell = (r, color, op, wire) => {
    const g = new THREE.SphereGeometry(r, 48, 32);
    const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide }));
    scene.add(mesh);
    if (wire) { const w = new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(r, 18, 9)), new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.13 })); scene.add(w); }
    return mesh;
  };
  shell(m.r95, COL.r95, 0.04, false);
  shell(1, COL.r99, 0.06, true);
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), new THREE.MeshBasicMaterial({ color: "#ffffff" })));

  // các nhóm điểm: tham chiếu nhỏ, nhóm đánh giá lớn hơn
  const dot = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"); x.beginPath(); x.arc(32, 32, 28, 0, Math.PI * 2); x.fillStyle = "#fff"; x.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const cloud = (pos, color, size) => {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos.flat(), 3));
    const p = new THREE.Points(g, new THREE.PointsMaterial({ color, size, map: dot, alphaTest: 0.5, sizeAttenuation: true }));
    scene.add(p); return p;
  };
  cloud(m.ref.pos, COL.ref, 0.15);
  m.groups.forEach((g, i) => cloud(g.pos, COL["g" + i] || COL.g1, 0.2));

  // ảnh hiện tại: quả cầu vàng, nối với tâm bằng đường thẳng để đọc khoảng cách
  let curMesh = null;
  if (cur && cur.pos) {
    const p = new THREE.Vector3(...cur.pos);
    curMesh = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), new THREE.MeshStandardMaterial({ color: COL.cur, emissive: COL.cur, emissiveIntensity: 0.45 }));
    curMesh.position.copy(p); scene.add(curMesh);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.012, 8, 40), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
    curMesh.add(ring);
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), p]), new THREE.LineDashedMaterial({ color: COL.cur, dashSize: 0.05, gapSize: 0.04 }));
    ln.computeLineDistances(); scene.add(ln);
    ring.lookAt(cam.position);
  }

  const ctl = new OrbitControls(cam, cvs);
  ctl.enableDamping = true; ctl.enablePan = false; ctl.minDistance = 1.2; ctl.maxDistance = 14;
  ctl.autoRotate = motion; ctl.autoRotateSpeed = 0.6;
  cvs.addEventListener("pointerdown", () => { ctl.autoRotate = false; touched = true; el.dataset.motion = "off"; });
  cvs.addEventListener("wheel", () => { touched = true; }, { passive: true });
  cvs.addEventListener("keydown", (e) => {
    const s = new THREE.Spherical().setFromVector3(cam.position.clone()), st = Math.PI / 12;
    const k = { ArrowLeft: [-st, 0], ArrowRight: [st, 0], ArrowUp: [0, -st], ArrowDown: [0, st] }[e.key];
    if (e.key === "Home") { fit(); cam.position.copy(HOME); } else if (k) { s.theta += k[0]; s.phi = Math.min(Math.PI - 0.1, Math.max(0.1, s.phi + k[1])); cam.position.setFromSpherical(s); } else return;
    e.preventDefault(); ctl.autoRotate = false; el.dataset.motion = "off"; ctl.update();
  });
  const lvTxt = cur ? (cur.edge ? "vượt rìa bản đồ" : LV[cur.level] || "") : "";
  cvs.setAttribute("aria-label", `Bản đồ ảnh lạ 3D: ${m.ref.pos.length} ảnh tham chiếu${m.groups.map((g) => `, ${g.label}`).join("")}.` +
    (cur ? ` Ảnh hiện tại có điểm khác lạ ${F(cur.score)}, ngưỡng lạ ${F(m.t99)}: mức ${lvTxt}.` : ""));
  el.setAttribute("aria-label", cvs.getAttribute("aria-label"));

  function resize() { const r = el.getBoundingClientRect(); if (!r.width || !r.height) return; W.setSize(r.width, r.height, false); cvs.style.width = "100%"; cvs.style.height = "100%"; cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); fit(); ctl.update(); }
  const ro = new ResizeObserver(resize); ro.observe(el); resize();
  let raf = 0, alive = true;
  const v = new THREE.Vector3();
  function loop() {
    if (!alive) return;
    ctl.update();
    if (curMesh) {
      curMesh.children[0].lookAt(cam.position);
      v.copy(curMesh.position).project(cam);
      const r = cvs.getBoundingClientRect();
      tag.style.transform = `translate(${(v.x + 1) / 2 * r.width + 12}px, ${(1 - v.y) / 2 * r.height - 12}px)`;
      tag.textContent = cur.edge ? "Ảnh này (vượt rìa)" : "Ảnh này";
    }
    W.render(scene, cam); raf = requestAnimationFrame(loop);
  }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting && alive && !raf) raf = requestAnimationFrame(loop); else if (!e.isIntersecting) { cancelAnimationFrame(raf); raf = 0; } });
  io.observe(el);
  ctl.update(); W.render(scene, cam);
  Object.assign(el.dataset, { ready: "1", mode: "webgl", motion: motion ? "on" : "off", groups: String(m.groups.length) });
  raf = requestAnimationFrame(loop);
  el.sono = {
    dispose() {
      alive = false; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); ctl.dispose();
      scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); dot.dispose();
      W.dispose(); el.innerHTML = ""; delete el.sono;
    },
  };
  return el.sono;
}

export function legend(m, cur) {
  const it = (c, t, cls = "") => `<span><i class="om-sw ${cls}" style="--c:${c}"></i>${t}</span>`;
  return it(COL.cur, `Ảnh này${cur ? ` · điểm ${F(cur.score)}` : ""}`, "big") + it(COL.ref, m.ref.label) +
    m.groups.map((g, i) => it(COL["g" + i] || COL.g1, `${g.label}: ${g.out} ảnh lạ`)).join("") +
    it(COL.r95, `Mặt cầu hơi lạ (p95 = ${F(m.t95)})`, "ring") + it(COL.r99, `Mặt cầu lạ (p99 = ${F(m.t99)})`, "ring");
}

window.OodMap3D = { mount, legend, COL };
window.dispatchEvent(new Event("oodmap3d-ready"));
