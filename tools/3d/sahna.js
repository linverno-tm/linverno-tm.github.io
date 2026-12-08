/**
 * Portfolio 3D yadrosi (three.js, bitta fayl). Yig'ish: cd tools/3d && npm run build → /js/sahna3d.js
 *
 *  stol(host)    — bosh ekran: noutbuk va telefon koddan yasaladi (GLB yo'q). Avval ko'k qalam chiziqlari
 *                  chiziladi, keyin korpus to'ladi va ekranga sahifadagi haqiqiy skrinshot «skanlanadi».
 *                  Kursorga qarab ozgina buriladi, sahifa pastga ketsa qopqoq yopiladi.
 *  vitrina(root) — hamkorsavdo.uz modellari (meshopt GLB), surib aylantiriladi.
 *
 * Qotmaslik qoidalari (hamkorsavdo.uz tajribasi):
 *  - Muhit yorug'ligi (PMREM) yo'q: Windows'da 1,2–1,5 s qotiradi. Uchta oddiy chiroq.
 *  - Shaderlar compileAsync bilan oldindan; birinchi kadr tayyor bo'lgach ko'rsatiladi.
 *  - Faqat ko'rinib turganda va harakat bo'lsa chiziladi; jim turganda kadr chizilmaydi.
 *  - Barmoq bilan faqat gorizontal aylantirish: sahifani tik surish bloklanmaydi (touch-action: pan-y).
 */
import {
  WebGLRenderer, Scene, BoxGeometry, PerspectiveCamera, Group, Mesh, PlaneGeometry, EdgesGeometry, LineSegments,
  LineBasicMaterial, MeshStandardMaterial, MeshBasicMaterial, HemisphereLight, DirectionalLight, Texture,
  CanvasTexture, SRGBColorSpace, ACESFilmicToneMapping, MathUtils, Box3, Vector3,
} from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

const KAM = matchMedia("(prefers-reduced-motion: reduce)").matches;
const QALAM = 0x2442d0;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => 1 - Math.pow(1 - clamp01(x), 3);

function renderer(maxDpr) {
  const r = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, maxDpr));
  r.outputColorSpace = SRGBColorSpace;
  r.toneMapping = ACESFilmicToneMapping;
  r.domElement.setAttribute("aria-hidden", "true");
  return r;
}

function chiroqlar(scene) {
  scene.add(new HemisphereLight(0xf4f6f2, 0x4a5160, 1.7));
  const a = new DirectionalLight(0xffffff, 2.1);
  a.position.set(-4, 7, 8);
  scene.add(a);
  const b = new DirectionalLight(0xdfe6ff, 0.9);
  b.position.set(6, 2, 4);
  scene.add(b);
  const c = new DirectionalLight(0xe2e7ff, 0.8);
  c.position.set(2, 4, -8);
  scene.add(c);
}

/** Pol soyasi — radial gradient (hisoblanadigan soya o'rniga). */
function soya(alfa = 0.32) {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d");
  const r = g.createRadialGradient(64, 64, 2, 64, 64, 64);
  r.addColorStop(0, `rgba(22,25,30,${alfa})`);
  r.addColorStop(1, "rgba(22,25,30,0)");
  g.fillStyle = r;
  g.fillRect(0, 0, 128, 128);
  const m = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ map: new CanvasTexture(c), transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  return m;
}

/** Ekran ustidagi chizma: kalka katakchasi (CSS dagi .chizma foni bilan bir xil). */
function kalka() {
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const g = c.getContext("2d");
  g.fillStyle = "#fbfcfa";
  g.fillRect(0, 0, 64, 64);
  g.strokeStyle = "rgba(36,66,208,.22)";
  g.lineWidth = 2;
  g.strokeRect(0, 0, 64, 64);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.wrapS = t.wrapT = 1000; // RepeatWrapping
  return t;
}

/** Faqat ko'rinib turganda va `kadr()` true qaytarguncha chizadi. */
function sikl(host, kadr) {
  let yur = false, kor = false;
  const tick = (t) => {
    if (!yur) return;
    if (kadr(t) === false) { yur = false; return; }
    requestAnimationFrame(tick);
  };
  const uygot = () => {
    if (yur || !kor || document.hidden) return;
    yur = true;
    requestAnimationFrame(tick);
  };
  new IntersectionObserver(([x]) => { kor = x.isIntersecting; kor ? uygot() : (yur = false); }).observe(host);
  document.addEventListener("visibilitychange", () => (document.hidden ? (yur = false) : uygot()));
  return uygot;
}

/** Sahifadagi tayyor <img> dan tekstura: rasm qayta yuklanmaydi. */
async function teks(img, r) {
  // Rasm hali kelmagan yoki srcset boshqa faylga o'tayotgan bo'lishi mumkin: o'lchami aniq bo'lguncha kutamiz.
  for (let i = 0; i < 4 && !(img.complete && img.naturalWidth); i++) {
    try { await img.decode(); } catch {
      await new Promise((ok) => { img.addEventListener("load", ok, { once: true }); setTimeout(ok, 2500); });
    }
  }
  if (!img.naturalWidth) throw new Error("rasm yo'q");
  // <picture> keyinroq boshqa o'lchamdagi faylga o'tishi mumkin — qotib qolgan nusxa (canvas) olamiz.
  const c = document.createElement("canvas");
  c.width = img.naturalWidth; c.height = img.naturalHeight;
  c.getContext("2d").drawImage(img, 0, 0);
  const t = new Texture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = r.capabilities.getMaxAnisotropy();
  t.needsUpdate = true;
  return t;
}

/** Bitta qism: korpus (to'ladi) + uning ko'k qirralari (chiziladi). */
function qism([w, h, d, seg, rad], rang, guruh, tartib) {
  const mat = new MeshStandardMaterial({ color: rang, roughness: 0.55, metalness: 0.15, transparent: true, opacity: 0 });
  const m = new Mesh(new RoundedBoxGeometry(w, h, d, seg, rad), mat);
  // Yumaloq qutida qirra burchagi kichik — chizma uchun tekis quti qirralari olinadi (texnik chizmadagidek).
  const chiz = new LineSegments(new EdgesGeometry(new BoxGeometry(w, h, d)), new LineBasicMaterial({ color: QALAM, transparent: true }));
  chiz.geometry.setDrawRange(0, 0);
  guruh.add(m, chiz);
  return { m, chiz, n: chiz.geometry.attributes.position.count, tartib };
}

/** Ekran: skrinshot + ustida chapdan o'ngga ketadigan kalka qatlami va ko'k skaner chizig'i. */
function ekran(w, h, tex, guruh) {
  const g = new Group();
  const rasm = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ map: tex, toneMapped: false, transparent: true, opacity: 0 }));
  const kt = kalka();
  kt.repeat.set(w * 5, h * 5);
  const qop = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ map: kt, toneMapped: false, transparent: true, opacity: 0 }));
  qop.position.z = 0.002;
  const chiz = new Mesh(new PlaneGeometry(0.018, h), new MeshBasicMaterial({ color: QALAM, toneMapped: false, transparent: true, opacity: 0 }));
  chiz.position.z = 0.004;
  g.add(rasm, qop, chiz);
  guruh.add(g);
  return {
    g,
    /** p: 0 — kalka, 1 — haqiqiy ekran; k — ko'rinish (0…1). */
    holat(p, k) {
      rasm.material.opacity = k;
      const q = 1 - p;
      qop.visible = q > 0.001;
      qop.scale.set(w * q, h, 1);
      qop.position.x = w / 2 - (w * q) / 2;
      qop.material.opacity = k;
      chiz.position.x = -w / 2 + w * p;
      chiz.material.opacity = p > 0 && p < 1 ? k : 0;
    },
  };
}

// ======================================================================= bosh ekran

export async function stol(host, { kom, tel, intro = true }) {
  const r = renderer(2);
  r.domElement.className = "stol__3d";
  const scene = new Scene();
  chiroqlar(scene);
  const kamera = new PerspectiveCamera(24, 1, 0.1, 100);
  const dunyo = new Group();
  scene.add(dunyo);

  const [tk, tt] = await Promise.all([teks(kom, r), teks(tel, r)]);
  const qismlar = [];

  // --- noutbuk: asos + qopqoq (orqa qirrasidan ochiladi)
  const W = 3.6, ek = tk.image.height / tk.image.width; // skrinshot nisbati
  const ew = W - 0.14, eh = ew * ek, QH = eh + 0.16, chuq = 2.35;
  const nout = new Group();
  dunyo.add(nout);
  qismlar.push(qism([W + 0.1, 0.1, chuq, 3, 0.04], 0xd7dbd4, nout, 0));
  qismlar[0].m.position.y = qismlar[0].chiz.position.y = 0.05;
  const tachpad = qism([1.1, 0.012, 0.66, 2, 0.005], 0xc4c9c1, nout, 0.15);
  tachpad.m.position.set(0, 0.104, 0.68); tachpad.chiz.position.copy(tachpad.m.position);
  qismlar.push(tachpad);
  const klav = qism([W - 0.5, 0.01, 1.05, 2, 0.004], 0x3b3f46, nout, 0.1);
  klav.m.position.set(0, 0.103, -0.35); klav.chiz.position.copy(klav.m.position);
  qismlar.push(klav);
  const qopqoq = new Group();
  qopqoq.position.set(0, 0.1, -chuq / 2 + 0.04);
  nout.add(qopqoq);
  const lid = qism([W, QH, 0.07, 3, 0.03], 0x1c2026, qopqoq, 0.05);
  lid.m.position.set(0, QH / 2, 0); lid.chiz.position.copy(lid.m.position);
  qismlar.push(lid);
  const ekN = ekran(ew, eh, tk, qopqoq);
  ekN.g.position.set(0, QH / 2 + 0.02, 0.0365);

  // --- telefon: noutbukning o'ng-oldida tik turadi
  const tn = tt.image.height / tt.image.width;
  const tw = 0.96, tew = tw - 0.08, teh = tew * tn, th = teh + 0.1;
  const telG = new Group();
  telG.position.set(W / 2 + 0.3, th / 2 + 0.02, 0.35);
  telG.rotation.set(-0.06, -0.38, 0);
  dunyo.add(telG);
  qismlar.push(qism([tw, th, 0.09, 4, 0.1], 0x16191e, telG, 0.35));
  const ekT = ekran(tew, teh, tt, telG);
  ekT.g.position.z = 0.0465;

  const sy = soya();
  sy.scale.set(W * 2.1, chuq * 1.9, 1);
  sy.position.set(0.5, 0.001, 0.2);
  dunyo.add(sy);

  // --- kamera: hammasi sig'adigan qilib
  const qut = new Box3().setFromObject(dunyo);
  const markaz = qut.getCenter(new Vector3());
  markaz.y = 1.1;
  function olcham() {
    const w = host.clientWidth || 1, h = host.clientHeight || 1;
    r.setSize(w, h, false);
    kamera.aspect = w / h;
    const kerak = Math.max(3.1 / Math.tan(MathUtils.degToRad(12)), (W + 2.1) / 2 / Math.tan(MathUtils.degToRad(12)) / kamera.aspect);
    kamera.userData.d = kerak * 0.74;
    // Old ko'rinish (orb=0) HTML ekran bilan bir xil o'lchamda: noutbuk stol enining ~74% ini egallaydi, chapda turadi.
    const tg = Math.tan(MathUtils.degToRad(12));
    kamera.userData.d0 = Math.max(ew / (0.79 * 2 * tg * kamera.aspect), QH / (2 * tg)); // 0.79: skrinshotda o'lchab moslangan
    kamera.userData.x0 = 0.125 * 2 * kamera.userData.d0 * tg * kamera.aspect; // noutbuk markazi kadr markazidan chaproqda
    kamera.updateProjectionMatrix();
    uygot();
  }

  // --- boshqaruv: kursor (sichqoncha), surish (barmoq), skroll (qopqoq yopiladi)
  let mx = 0, my = 0, tx = 0, ty = 0, burilish = 0, tezlik = 0, ushlash = null;
  const nozik = matchMedia("(pointer: fine)").matches;
  if (nozik && !KAM) {
    addEventListener("pointermove", (e) => {
      tx = (e.clientX / innerWidth) * 2 - 1; ty = (e.clientY / innerHeight) * 2 - 1; uygot();
    }, { passive: true });
  }
  const cv = r.domElement;
  cv.addEventListener("pointerdown", (e) => { ushlash = { x: e.clientX, b: burilish }; tezlik = 0; });
  addEventListener("pointermove", (e) => {
    if (!ushlash) return;
    const yangi = ushlash.b + (e.clientX - ushlash.x) * 0.006;
    tezlik = yangi - burilish; burilish = yangi; uygot();
  }, { passive: true });
  addEventListener("pointerup", () => (ushlash = null));
  addEventListener("pointercancel", () => (ushlash = null));
  addEventListener("scroll", () => uygot(), { passive: true });

  let t0 = 0, oxirgi = -1, tayyor = false;
  const uygot = sikl(host, (now) => {
    if (!tayyor) return false;
    if (!t0) t0 = now;
    // intro=false: CSS ochilish sahnasi chizmani allaqachon ko'rsatgan — 3D to'liq holatda, old tomondan kirib,
    // so'ng kamera yon tomonga aylanadi (orb).
    const t = KAM ? 99 : (now - t0) / 1000 + (intro ? 0 : 2.45);
    // 1) qalam chiziqlari (0–1,1 s) 2) korpus to'ladi 3) ekran skanlanadi 4) kamera yon tomonga o'tadi
    for (const q of qismlar) {
      const p = ease((t - q.tartib) / 1.0);
      q.chiz.geometry.setDrawRange(0, Math.floor((q.n * p) / 2) * 2);
      const f = ease((t - 0.8 - q.tartib * 0.5) / 0.6);
      q.m.material.opacity = f;
      q.m.material.transparent = f < 1;
      q.m.material.depthWrite = f >= 1; // ko'rinmas korpus qalam chiziqlarini to'sib qo'ymasin
      q.chiz.material.opacity = 1 - f * 0.95;
    }
    sy.material.opacity = qismlar[0].m.material.opacity;
    ekN.holat(ease((t - 1.35) / 0.9), ease((t - 1.1) / 0.3));
    ekT.holat(ease((t - 1.6) / 0.8), ease((t - 1.35) / 0.3));
    const orb = ease((t - 2.5) / 1.5);

    mx += (tx - mx) * 0.06; my += (ty - my) * 0.06;
    if (!ushlash) { tezlik *= 0.92; burilish += tezlik; burilish *= 0.97; }
    const rect = host.getBoundingClientRect();
    const ket = clamp01((-rect.top / Math.max(rect.height, 1) - 0.15) / 0.6);
    qopqoq.rotation.x = -0.16 + ease(ket) * (Math.PI / 2 + 0.11);

    const yaw = MathUtils.lerp(0, -0.42, orb) + mx * 0.14 + burilish;
    const pitch = MathUtils.lerp(0.06, 0.2, orb) - my * 0.05;
    const d = MathUtils.lerp(kamera.userData.d0, kamera.userData.d, orb);
    const nx = MathUtils.lerp(kamera.userData.x0, markaz.x, orb), ny = MathUtils.lerp(QH / 2 + 0.12, markaz.y, orb);
    kamera.position.set(nx + Math.sin(yaw) * d * Math.cos(pitch), ny + Math.sin(pitch) * d, markaz.z + Math.cos(yaw) * d * Math.cos(pitch));
    kamera.lookAt(nx, ny - 0.05, markaz.z);
    r.render(scene, kamera);

    const tinch = Math.abs(tx - mx) + Math.abs(ty - my) + Math.abs(tezlik) + Math.abs(burilish) < 0.002;
    const holat = Math.round(ket * 500);
    const davom = t < 4.1 || !tinch || ushlash || holat !== oxirgi;
    oxirgi = holat;
    return !!davom;
  });

  new ResizeObserver(olcham).observe(host);
  olcham();
  // Shader va teksturalarni oldindan tayyorlab, keyin ko'rsatamiz — birinchi kadrda qotish bo'lmasin.
  await r.compileAsync(scene, kamera);
  r.initTexture(tk); r.initTexture(tt);
  host.appendChild(cv);
  tayyor = true;
  uygot();
  return cv;
}

// ======================================================================= vitrina

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const kesh = new Map();
function model(id) {
  if (!kesh.has(id)) {
    kesh.set(id, fetch(`/3d/${id}-m.glb`)
      .then((x) => (x.ok ? x.arrayBuffer() : Promise.reject(x.status)))
      .then((buf) => new Promise((ok, no) => loader.parse(buf, "/3d/", (g) => ok(g.scene), no))));
  }
  return kesh.get(id).then((s) => tekis(s.clone(true), id === "kir-mashina" ? -1.0 : 0));
}

/** Markazga olib, eng katta tomonini 1 ga keltiradi; metallarni xiralashtiradi (muhit aksi yo'q). */
function tekis(root, yuz) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    for (const m of [].concat(o.material)) {
      if ("metalness" in m) { m.metalness = Math.min(m.metalness, 0.35); m.roughness = Math.max(m.roughness, 0.38); }
    }
  });
  root.rotation.y = yuz;
  root.updateMatrixWorld(true);
  const b = new Box3().setFromObject(root), s = b.getSize(new Vector3());
  root.position.sub(b.getCenter(new Vector3()));
  const max = Math.max(s.x, s.y, s.z) || 1;
  const g = new Group();
  g.add(root);
  g.scale.setScalar(1 / max);
  g.userData.s = s.divideScalar(max);
  return g;
}

export function vitrina(root) {
  const sahna = root.querySelector(".vitrina__sahna");
  const r = renderer(1.75);
  r.domElement.className = "vitrina__canvas";
  const scene = new Scene();
  chiroqlar(scene);
  const kamera = new PerspectiveCamera(28, 1, 0.1, 50);
  kamera.position.set(0, 0.55, 4.2);
  kamera.lookAt(0, -0.05, 0);
  const sy = soya(0.45);
  scene.add(sy);
  let joriy = null, kerak = null, yaw = 0.5, tez = 0, ush = null, paydo = 1, t0 = 0;

  function olcham() {
    const w = sahna.clientWidth || 1, h = sahna.clientHeight || 1;
    r.setSize(w, h, false);
    kamera.aspect = w / h;
    kamera.position.z = kamera.aspect < 1 ? 4.2 / kamera.aspect ** 0.6 : 4.2;
    kamera.updateProjectionMatrix();
    uygot();
  }

  async function kor(id) {
    kerak = id;
    if (joriy && joriy.id === id) return;
    root.dataset.holat = "yuklanmoqda";
    const n = await model(id).catch(() => null);
    if (!n || kerak !== id) { if (!n) root.dataset.holat = "xato"; return; }
    const s = n.userData.s, k = 1.55 / Math.max(s.y * 1.25, s.x, s.z);
    n.scale.multiplyScalar(k);
    n.position.y = -0.75 + (s.y * k) / 2;
    const ss = Math.max(s.x, s.z) * k * 1.7;
    sy.scale.set(ss, ss, 1);
    sy.position.y = -0.749;
    n.visible = false;
    scene.add(n);
    await r.compileAsync(scene, kamera);
    if (kerak !== id) { scene.remove(n); return; }
    if (joriy) scene.remove(joriy.n);
    n.visible = true;
    joriy = { id, n };
    paydo = 0;
    root.dataset.holat = "tayyor";
    uygot();
  }

  r.domElement.addEventListener("pointerdown", (e) => { ush = { x: e.clientX, y: yaw }; tez = 0; uygot(); });
  addEventListener("pointermove", (e) => {
    if (!ush) return;
    const y = ush.y + (e.clientX - ush.x) * 0.01;
    tez = y - yaw; yaw = y; uygot();
  }, { passive: true });
  addEventListener("pointerup", () => (ush = null));
  addEventListener("pointercancel", () => (ush = null));

  const uygot = sikl(sahna, (now) => {
    if (!t0) t0 = now;
    if (!ush) { if (Math.abs(tez) > 0.0005) { yaw += tez; tez *= 0.94; } else if (!KAM) yaw += 0.0035; }
    paydo = Math.min(1, paydo + 0.06);
    if (joriy) {
      joriy.n.rotation.y = yaw;
      joriy.n.children[0].scale.setScalar(0.92 + 0.08 * ease(paydo));
    }
    r.render(scene, kamera);
    return !KAM || !!ush || Math.abs(tez) > 0.0005 || paydo < 1;
  });

  sahna.appendChild(r.domElement);
  new ResizeObserver(olcham).observe(sahna);
  olcham();
  root.querySelectorAll("[data-model]").forEach((b) => b.addEventListener("click", () => kor(b.dataset.model)));
  const tanlangan = root.querySelector('[data-model][aria-pressed="true"]') || root.querySelector("[data-model]");
  return kor(tanlangan.dataset.model);
}
