// SonoSeg – kiến trúc mô hình dưới dạng 3D (đặc tả specs/003-giao-dien-3d, FR-37…FR-40, FR-46, NFR-13).
// Mỗi khối là đầu ra của một tầng thật: mặt trước vuông theo kích thước không gian, chiều sâu theo số kênh
// (thang logarit, số thật hiện khi trỏ vào khối). Dữ liệu lấy từ /api/arch, đọc bằng một lượt chạy thử mô hình.
import * as THREE from "three";
import { OrbitControls } from "/static/vendor/OrbitControls.js";

const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const NF = new Intl.NumberFormat("vi-VN");
export const KIND = {
  input: { color: "#9aa7b6", name: "Ảnh đầu vào" },
  enc: { color: "#3b82f6", name: "Khối mã hóa", what: "2 × (Conv 3×3 → BN → ReLU)" },
  bott: { color: "#6366f1", name: "Tầng đáy", what: "2 × (Conv 3×3 → BN → ReLU) + Dropout" },
  cbam: { color: "#a855f7", name: "CBAM", what: "chú ý kênh rồi chú ý không gian" },
  se: { color: "#a855f7", name: "SE", what: "chú ý kênh" },
  up: { color: "#94a3b8", name: "Nâng mẫu", what: "ConvTranspose 2×2, bước 2" },
  gate: { color: "#f97316", name: "Attention Gate", what: "α = σ(ψ(ReLU(Wₓ·x + W_g·g))), đầu ra α·x" },
  dec: { color: "#14b8a6", name: "Khối giải mã", what: "ghép nối tắt → 2 × (Conv 3×3 → BN → ReLU)" },
  head: { color: "#eab308", name: "Đầu ra", what: "Conv 1×1 → Sigmoid → bản đồ xác suất" },
  aux: { color: "#eab308", name: "Đầu ra phụ", what: "Conv 1×1, chỉ dùng khi huấn luyện (giám sát sâu)" },
};
const EDGE = { main: "#8b9bb0", pool: "#3b82f6", skip: "#f97316", gating: "#a855f7", aux: "#eab308" };

function webgl() {
  try { const c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch { return false; }
}

const face = (h) => 0.32 + 0.6 * Math.log2(Math.max(2, h)) / 7;
const thick = (c) => 0.05 + 0.075 * Math.log2(Math.max(1, c));
const dims = (n) => `${n.h} × ${n.w} × ${n.c}`;

// bố cục chữ U: mã hóa đi xuống bên trái, giải mã đi lên bên phải, tầng đáy ở giữa dưới cùng
function layout(a) {
  const D = a.depth, Y = (lv) => -lv * 1.2, xE = (lv) => -3.5 + lv * 0.66, xD = (lv) => 3.5 - lv * 0.66;
  const P = {};
  const has = (id) => a.nodes.some((n) => n.id === id);
  P.input = [xE(0) - 1.25, Y(0), 0];
  for (let i = 0; i < D; i++) P["enc" + i] = [xE(i), Y(i), 0];
  const deep = has("cbam") ? "cbam" : has("se") ? "se" : null;
  P.bott = deep ? [-0.55, Y(D), 0] : [0, Y(D), 0];
  if (deep) P[deep] = [0.55, Y(D), 0];
  for (let lv = D - 1; lv >= 0; lv--) {
    P["dec" + lv] = [xD(lv), Y(lv), 0];
    P["gate" + lv] = [(xE(lv) + xD(lv)) / 2, Y(lv), 0.15];
    const from = lv === D - 1 ? P[deep || "bott"] : P["dec" + (lv + 1)], to = P["dec" + lv];
    P["up" + lv] = [from[0] + (to[0] - from[0]) * 0.55, from[1] + (to[1] - from[1]) * 0.55, -0.55];
    P["aux" + lv] = [xD(lv) + 1.15, Y(lv), 0];
  }
  P.head = [xD(0) + 1.25, Y(0), 0];
  return P;
}

function fallback(el, a, why) {
  const rows = a.nodes.filter((n) => n.kind !== "input").map((n) => `<tr><td><i class="a3-sw" style="background:${KIND[n.kind].color}"></i>${n.label}</td><td>${dims(n)}</td><td>${NF.format(n.params)}</td></tr>`).join("");
  el.innerHTML = `<div class="a3-fallback"><p class="muted sm">${why}</p><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Tầng</th><th>Cao × rộng × kênh</th><th>Tham số</th></tr></thead><tbody>${rows}</tbody><tfoot><tr><th>Tổng</th><th></th><th>${NF.format(a.params)}</th></tr></tfoot></table></div></div>`;
  Object.assign(el.dataset, { ready: "1", mode: "fallback", motion: "off", model: a.model || "", nodes: String(a.nodes.length), gates: String(a.nodes.filter((n) => n.kind === "gate").length) });
  el.sono = { dispose() { el.innerHTML = ""; }, setTextures() { return 0; }, screenOf() { return null; } };
  return el.sono;
}

export function mount(el, a, opt = {}) {
  if (el.sono) el.sono.dispose();
  el.classList.add("a3");
  if (!webgl()) return fallback(el, a, "Máy này không vẽ được 3D (WebGL bị tắt), nên kiến trúc được trình bày dạng bảng với cùng số liệu.");
  const motion = !reduced() && opt.autoRotate !== false;
  const W = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
  W.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  el.innerHTML = "";
  el.appendChild(W.domElement);
  const cvs = W.domElement;
  cvs.tabIndex = 0;
  cvs.setAttribute("role", "img");
  const tip = document.createElement("div"); tip.className = "a3-tip"; tip.hidden = true; el.appendChild(tip);
  const help = document.createElement("div"); help.className = "a3-help";
  help.textContent = "Kéo để xoay · cuộn để phóng to · trỏ vào khối để xem số liệu · phím mũi tên xoay, Home đặt lại";
  el.appendChild(help);

  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(36, 1, 0.1, 80);
  scene.add(new THREE.HemisphereLight("#eef4ff", "#1a2433", 1.25));
  const key = new THREE.DirectionalLight("#ffffff", 1.4); key.position.set(-3, 5, 7); scene.add(key);
  const rim = new THREE.DirectionalLight("#9fe7dd", 0.5); rim.position.set(5, -2, -4); scene.add(rim);

  const P = layout(a), group = new THREE.Group(), meshes = [], byId = {};
  scene.add(group);
  for (const n of a.nodes) {
    const p = P[n.id]; if (!p) continue;
    const k = KIND[n.kind] || KIND.enc;
    let geo, mat;
    if (n.kind === "input") {
      geo = new THREE.BoxGeometry(face(n.h), face(n.h), 0.03);
      mat = new THREE.MeshStandardMaterial({ color: k.color, roughness: 0.8 });
    } else {
      geo = new THREE.BoxGeometry(face(n.h), face(n.h), thick(n.c));
      mat = new THREE.MeshStandardMaterial({ color: k.color, roughness: 0.55, metalness: 0.05, transparent: n.kind === "aux", opacity: n.kind === "aux" ? 0.35 : 1 });
    }
    const m = new THREE.Mesh(geo, mat);
    m.position.set(...p); m.userData = n;
    const ed = new THREE.LineSegments(new THREE.EdgesGeometry(geo), n.kind === "aux"
      ? new THREE.LineDashedMaterial({ color: k.color, dashSize: 0.06, gapSize: 0.05 })
      : new THREE.LineBasicMaterial({ color: new THREE.Color(k.color).multiplyScalar(0.62) }));
    if (n.kind === "aux") ed.computeLineDistances();
    m.add(ed);
    group.add(m); meshes.push(m); byId[n.id] = m;
  }
  for (const [from, to, kind] of a.edges) {
    const A = byId[from], B = byId[to]; if (!A || !B) continue;
    const pa = A.position, pb = B.position, pts = [];
    if (kind === "skip") pts.push(new THREE.Vector3(pa.x, pa.y, 0.02), new THREE.Vector3(pb.x, pb.y, 0.02));
    else pts.push(pa.clone(), pb.clone());
    const g = new THREE.BufferGeometry().setFromPoints(pts);
    const dashed = kind === "gating" || kind === "aux";
    const mat = dashed ? new THREE.LineDashedMaterial({ color: EDGE[kind], dashSize: 0.08, gapSize: 0.06 }) : new THREE.LineBasicMaterial({ color: EDGE[kind] || EDGE.main });
    const line = new THREE.Line(g, mat); if (dashed) line.computeLineDistances();
    group.add(line);
  }
  const box = new THREE.Box3().setFromObject(group), ctr = box.getCenter(new THREE.Vector3());
  group.position.sub(ctr);
  const size = box.getSize(new THREE.Vector3()), DIR = new THREE.Vector3(0.18, 0.2, 1).normalize();
  const HOME = new THREE.Vector3();
  let touched = false;
  // khoảng cách camera vừa đủ để cả mô hình nằm trong khung, theo cả góc nhìn dọc và ngang
  function fit() {
    const vf = THREE.MathUtils.degToRad(cam.fov) / 2, hf = Math.atan(Math.tan(vf) * cam.aspect);
    const d = Math.max(size.x / 2 / Math.tan(hf), size.y / 2 / Math.tan(vf)) + size.z / 2;
    HOME.copy(DIR).multiplyScalar(d * 1.1);
    if (!touched) cam.position.copy(HOME);
  }
  fit();

  const ctl = new OrbitControls(cam, cvs);
  ctl.enableDamping = true; ctl.dampingFactor = 0.08; ctl.enablePan = false;
  ctl.minDistance = 3; ctl.maxDistance = 24;
  ctl.autoRotate = motion; ctl.autoRotateSpeed = 0.45;
  const stopAuto = () => { ctl.autoRotate = false; touched = true; el.dataset.motion = "off"; };
  cvs.addEventListener("pointerdown", stopAuto);
  cvs.addEventListener("wheel", () => { touched = true; }, { passive: true });
  ctl.update();

  // nhãn khi trỏ / chạm (FR-38)
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  let hover = null, pinned = null;
  const sel = new THREE.Color("#ffffff");
  function highlight(m, on) {
    if (!m) return;
    const mt = Array.isArray(m.material) ? m.material[0] : m.material;
    mt.emissive = on ? sel : new THREE.Color("#000000"); mt.emissiveIntensity = on ? 0.28 : 0;
  }
  function tipFor(n) {
    const k = KIND[n.kind] || {};
    return `<b>${n.label}</b><span>${dims(n)}</span><span>${NF.format(n.params)} tham số</span>${k.what ? `<small>${k.what}</small>` : ""}`;
  }
  function pick(cx, cy) {
    const r = cvs.getBoundingClientRect();
    ndc.set(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, cam);
    const hit = ray.intersectObjects(meshes, false)[0];
    return hit ? hit.object : null;
  }
  function showTip(m, cx, cy) {
    if (hover !== m) { if (hover !== pinned) highlight(hover, false); hover = m; highlight(m, true); }
    if (!m) { tip.hidden = true; return; }
    const r = el.getBoundingClientRect();
    tip.innerHTML = tipFor(m.userData); tip.hidden = false;
    const x = Math.min(r.width - tip.offsetWidth - 8, cx - r.left + 14), y = Math.max(8, cy - r.top - tip.offsetHeight - 10);
    tip.style.transform = `translate(${Math.max(8, x)}px, ${y}px)`;
  }
  cvs.addEventListener("pointermove", (e) => { showTip(pick(e.clientX, e.clientY), e.clientX, e.clientY); dirty = true; });
  cvs.addEventListener("pointerleave", () => { if (hover !== pinned) highlight(hover, false); hover = null; tip.hidden = true; dirty = true; });
  cvs.addEventListener("click", (e) => { const m = pick(e.clientX, e.clientY); if (pinned) highlight(pinned, false); pinned = m; if (m) { highlight(m, true); showTip(m, e.clientX, e.clientY); } dirty = true; });

  // bàn phím (NFR-13)
  const rot = (dAz, dPol) => {
    const off = cam.position.clone().sub(ctl.target), s = new THREE.Spherical().setFromVector3(off);
    s.theta += dAz; s.phi = Math.min(Math.PI - 0.15, Math.max(0.15, s.phi + dPol));
    cam.position.copy(ctl.target).add(new THREE.Vector3().setFromSpherical(s)); ctl.update(); dirty = true;
  };
  cvs.addEventListener("keydown", (e) => {
    const step = Math.PI / 12;
    const act = { ArrowLeft: () => rot(-step, 0), ArrowRight: () => rot(step, 0), ArrowUp: () => rot(0, -step), ArrowDown: () => rot(0, step),
      Home: () => reset(), "+": () => zoomBy(0.88), "=": () => zoomBy(0.88), "-": () => zoomBy(1.14) }[e.key];
    if (!act) return;
    e.preventDefault(); stopAuto(); act();
  });
  function zoomBy(k) { const off = cam.position.clone().sub(ctl.target).multiplyScalar(k); if (off.length() > ctl.minDistance && off.length() < ctl.maxDistance) cam.position.copy(ctl.target).add(off); ctl.update(); dirty = true; }
  function reset() { fit(); cam.position.copy(HOME); ctl.target.set(0, 0, 0); ctl.update(); dirty = true; }

  const nGate = a.nodes.filter((n) => n.kind === "gate").length;
  cvs.setAttribute("aria-label", `Kiến trúc ${a.model || ""} dạng 3D: ${a.nodes.length - 1} tầng, ${NF.format(a.params)} tham số` +
    `${nGate ? `, ${nGate} Attention Gate` : ", không có Attention Gate"}${a.has.cbam ? ", có CBAM tầng đáy" : ""}${a.has.deep_sup ? ", có 3 đầu ra phụ giám sát sâu" : ""}.`);
  el.setAttribute("aria-label", cvs.getAttribute("aria-label"));

  function resize() {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    W.setSize(r.width, r.height, false); cvs.style.width = "100%"; cvs.style.height = "100%";
    cam.aspect = r.width / r.height;
    cam.updateProjectionMatrix(); fit(); ctl.update(); dirty = true;
  }
  let dirty = true, raf = 0, alive = true;
  ctl.addEventListener("change", () => { dirty = true; });
  const ro = new ResizeObserver(resize); ro.observe(el); resize();
  function loop() {
    if (!alive) return;
    const moving = ctl.update();
    if (dirty || moving || ctl.autoRotate) {
      W.render(scene, cam); dirty = false;
      el.dataset.yaw = ctl.getAzimuthalAngle().toFixed(4);
    }
    raf = requestAnimationFrame(loop);
  }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting && alive && !raf) raf = requestAnimationFrame(loop); else if (!e.isIntersecting) { cancelAnimationFrame(raf); raf = 0; } });
  io.observe(el);
  W.render(scene, cam);
  Object.assign(el.dataset, { ready: "1", mode: "webgl", motion: motion ? "on" : "off", model: a.model || "", nodes: String(a.nodes.length),
    gates: String(nGate), yaw: ctl.getAzimuthalAngle().toFixed(4), yawHome: ctl.getAzimuthalAngle().toFixed(4), textured: "0" });
  raf = requestAnimationFrame(loop);

  const loader = new THREE.TextureLoader(), textures = [];
  el.sono = {
    // dán bản đồ đặc trưng lên mặt trước của khối (FR-40): {enc0: url, gate0: url, head: url, …}
    setTextures(map) {
      let n = 0;
      const done = [];
      for (const [id, url] of Object.entries(map || {})) {
        const m = byId[id]; if (!m || !url) continue;
        const t = loader.load(url, () => { dirty = true; });
        t.colorSpace = THREE.SRGBColorSpace; textures.push(t);
        const base = Array.isArray(m.material) ? m.material[0] : m.material;
        const front = new THREE.MeshBasicMaterial({ map: t });
        m.material = [base, base, base, base, front, base];
        n++; done.push(id);
      }
      el.dataset.textured = String(n); el.dataset.texturedIds = done.join(",");
      dirty = true; return n;
    },
    screenOf(id) {
      const m = byId[id]; if (!m) return null;
      const v = m.getWorldPosition(new THREE.Vector3()).project(cam), r = cvs.getBoundingClientRect();
      return [r.left + (v.x + 1) / 2 * r.width, r.top + (1 - v.y) / 2 * r.height];
    },
    reset,
    dispose() {
      alive = false; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); ctl.dispose();
      textures.forEach((t) => t.dispose());
      group.traverse((o) => { if (o.geometry) o.geometry.dispose(); const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach((x) => x && x.dispose && x.dispose()); });
      W.dispose(); el.innerHTML = ""; delete el.sono;
    },
  };
  return el.sono;
}

// chú giải dùng chung cho trang Mô hình và trang Bên trong M4
export function legend(a) {
  const kinds = ["enc", "bott", a.has.cbam ? "cbam" : a.has.se ? "se" : null, "up", a.has.gate ? "gate" : null, "dec", "head", a.has.deep_sup ? "aux" : null].filter(Boolean);
  return kinds.map((k) => `<span><i class="a3-sw${k === "aux" ? " dash" : ""}" style="--c:${KIND[k].color}"></i>${KIND[k].name}</span>`).join("") +
    `<span><i class="a3-ln" style="--c:${EDGE.skip}"></i>Kết nối tắt</span>${a.has.gate ? `<span><i class="a3-ln dash" style="--c:${EDGE.gating}"></i>Tín hiệu cổng g</span>` : ""}`;
}

window.Arch3D = { mount, legend, KIND };
window.dispatchEvent(new Event("arch3d-ready"));
