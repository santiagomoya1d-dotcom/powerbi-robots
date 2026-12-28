// Cámara isométrica verdadera y luz acumulada: muchas tomas con la luz movida un poco dan sombras suaves y bordes limpios
import { THREE } from './kit.js';
export const COS = Math.SQRT1_2, ISO = 1 / Math.sqrt(3), ALTO = 2 / Math.sqrt(3); // x: (X−Z)·a · y: (X+Z)·a·0,577 − Y·a·1,155
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
export class Estudio {
  constructor() {
    const c = document.createElement('canvas'); this.r = new THREE.WebGLRenderer({ canvas: c, antialias: false, alpha: true, powerPreference: 'high-performance' });
    this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping; this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.setClearColor(0, 0);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { t: { value: null } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D t;varying vec2 u;void main(){gl_FragColor=texture2D(t,u);}', blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true }));
    this.q = new THREE.Scene(); this.q.add(this.quad); this.qc = new THREE.Camera();
  }
  acumula(esc, cam, w, h, n, radio, centro, mapa, sol) {
    const r = this.r, op = { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, a = new THREE.WebGLRenderTarget(w, h, op), b = new THREE.WebGLRenderTarget(w, h, { ...op, depthBuffer: false });
    const luces = [0, 1].map(() => { const l = new THREE.DirectionalLight(); l.castShadow = true; l.shadow.mapSize.set(mapa, mapa); const c = l.shadow.camera; c.left = c.bottom = -radio; c.right = c.top = radio; c.near = 0.1; c.far = radio * 4; l.shadow.bias = -0.0004; l.shadow.normalBias = (radio / mapa) * 2.2; esc.add(l, l.target); l.target.position.copy(centro); return l; });
    const amb = new THREE.HemisphereLight('#FFFFFF', '#F1EBDF', 1.0); esc.add(amb);
    luces[0].color.set('#FFF3E0'); luces[1].color.set('#EAF1FF');
    r.setRenderTarget(b); r.clear();
    const s = new THREE.Vector3(...sol).normalize(), u = new THREE.Vector3(0, 1, 0).cross(s).normalize(), v = s.clone().cross(u);
    for (let i = 0; i < n; i++) {
      const a1 = halton(i + 1, 2), a2 = halton(i + 1, 3), a3 = halton(i + 1, 5), a4 = halton(i + 1, 7), j1 = halton(i + 1, 11) - 0.5, j2 = halton(i + 1, 13) - 0.5;
      const q = 0.13 * Math.sqrt(a1), t = 6.28318 * a2, d = s.clone().addScaledVector(u, q * Math.cos(t)).addScaledVector(v, q * Math.sin(t)).normalize(); luces[0].position.copy(centro).addScaledVector(d, radio * 2); luces[0].intensity = 2.55;
      const z = Math.sqrt(1 - a3 * 0.985), p = Math.sqrt(1 - z * z), f = 6.28318 * a4; luces[1].position.copy(centro).add(new THREE.Vector3(p * Math.cos(f), z, p * Math.sin(f)).multiplyScalar(radio * 2)); luces[1].intensity = 1.5 / Math.max(z, 0.12) * Math.min(1, z / 0.12) ;
      cam.setViewOffset(w, h, j1, j2, w, h); r.setRenderTarget(a); r.clear(); r.render(esc, cam);
      this.quad.material.uniforms.t.value = a.texture; const ac = r.autoClear; r.autoClear = false; r.setRenderTarget(b); r.render(this.q, this.qc); r.autoClear = ac;
    }
    const px = new Float32Array(w * h * 4); r.readRenderTargetPixels(b, 0, 0, w, h, px); r.setRenderTarget(null); a.dispose(); b.dispose(); luces.forEach((l) => { l.shadow.map?.dispose(); esc.remove(l, l.target); }); esc.remove(amb);
    for (let i = 0; i < px.length; i++) px[i] /= n; return px;
  }
  // ver: lo que se dibuja · tapa: lo que solo da sombra · suelo: altura del plano que recoge la sombra (o null)
  foto({ ver, tapa = [], w, h, ppm, ancla, centro = [0, 0, 0], n = 200, radio = 1.6, mapa = 2048, suelo = null, sol = [-0.62, 1.05, 0.5], halo = null, fuerza = 0.82, expone = 1, orla = 0 }) {
    const s = ppm / COS, cam = new THREE.OrthographicCamera(-ancla[0] / s, (w - ancla[0]) / s, ancla[1] / s, -(h - ancla[1]) / s, 0.1, 400), c = new THREE.Vector3(...centro);
    cam.position.copy(c).add(new THREE.Vector3(1, 1, 1).multiplyScalar(100)); cam.lookAt(c); cam.updateProjectionMatrix();
    const esc = new THREE.Scene(), oculta = (o) => o.traverse((m) => { if (m.isMesh) { m.userData.m = m.material; m.material = m.material.clone(); m.material.colorWrite = false; m.material.depthWrite = false; } }), vuelve = (o) => o.traverse((m) => { if (m.isMesh && m.userData.m) { m.material.dispose(); m.material = m.userData.m; delete m.userData.m; } });
    ver.forEach((o) => esc.add(o)); tapa.forEach((o) => { esc.add(o); oculta(o); });
    const o = this.acumula(esc, cam, w, h, n, radio, c, mapa, sol); let f = null;
    if (suelo !== null) { ver.forEach(oculta); const p = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: '#ffffff' })); p.position.set(c.x, suelo, c.z); p.receiveShadow = true; esc.add(p); f = this.acumula(esc, cam, w, h, n, radio, c, mapa, sol); ver.forEach(vuelve); }
    tapa.forEach(vuelve); [...ver, ...tapa].forEach((q) => esc.remove(q));
    const im = new ImageData(w, h), D = im.data; let m = 0; if (f) for (let i = 0; i < f.length; i += 4) m = Math.max(m, f[i + 1]);
    const tono = (v) => { v *= 0.97 * expone; v = v < 0.72 ? v : 0.72 + 0.28 * (1 - Math.exp(-(v - 0.72) / 0.28)); return v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055; };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = ((h - 1 - y) * w + x) * 4, k = (y * w + x) * 4, A = Math.min(1, o[i + 3]); let S = 0, H = 0, R = 0, G = 0, B = 0, T = 0;
      if (f) { S = Math.max(0, Math.min(1, (1 - f[i + 1] / m - 0.035) / 0.965)) * fuerza; if (orla) { const b = Math.min(x, y, w - 1 - x, h - 1 - y) / orla; if (b < 1) S *= b * b * (3 - 2 * b); } }
      if (halo) { const e = (x + 0.5 - ancla[0]) / ppm, g = (y + 0.5 - ancla[1]) / (ppm * ISO), X = (e + g) / 2, Z = (g - e) / 2; H = halo.f(X, Z); }
      // capas: halo, sombra, objeto
      if (H > 0) { R = halo.c[0] * H; G = halo.c[1] * H; B = halo.c[2] * H; T = H; }
      if (S > 0) { const q = H > 0 ? S * 0.55 : S; R = R * (1 - q) + 0.08 * q; G = G * (1 - q) + 0.075 * q; B = B * (1 - q) + 0.09 * q; T = T + q * (1 - T); }
      if (A > 0) { R = R * (1 - A) + tono(o[i] / A) * A; G = G * (1 - A) + tono(o[i + 1] / A) * A; B = B * (1 - A) + tono(o[i + 2] / A) * A; T = T + A * (1 - T); }
      if (T > 0) { D[k] = Math.min(255, (R / T) * 255 + 0.5); D[k + 1] = Math.min(255, (G / T) * 255 + 0.5); D[k + 2] = Math.min(255, (B / T) * 255 + 0.5); D[k + 3] = T * 255 + 0.5; }
    }
    return im;
  }
}
export function aLienzo(im) { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').putImageData(im, 0, 0); return c; }
