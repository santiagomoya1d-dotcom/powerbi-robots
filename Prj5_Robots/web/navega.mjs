// Edge sin ventana por CDP: abre páginas del servidor local, hace capturas y mide. Cierra solo lo que abre.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find((f) => fs.existsSync(f));
export async function abre({ extra = [] } = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'edge-robots-')), pr = spawn(EDGE, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', '--disable-extensions', '--enable-precise-memory-info', ...extra, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const ws = await new Promise((ok, mal) => { let s = ''; const t = setTimeout(() => mal(new Error('Edge no arranca')), 15000); pr.stderr.on('data', (d) => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) { clearTimeout(t); ok(m[0]); } }); });
  const k = new WebSocket(ws); await new Promise((r) => (k.onopen = r)); let id = 0; const esp = new Map(), oye = [];
  k.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && esp.has(m.id)) { const [ok, mal] = esp.get(m.id); esp.delete(m.id); m.error ? mal(new Error(m.error.message)) : ok(m.result); } else oye.forEach((f) => f(m)); };
  const pide = (method, params = {}, sessionId) => new Promise((ok, mal) => { const n = ++id; esp.set(n, [ok, mal]); k.send(JSON.stringify({ id: n, method, params, sessionId })); });
  const pagina = async (w, h, dpr = 1, movil = false) => {
    const { targetId } = await pide('Target.createTarget', { url: 'about:blank' }), { sessionId } = await pide('Target.attachToTarget', { targetId, flatten: true }), q = (m, a) => pide(m, a, sessionId), consola = [];
    oye.push((m) => { if (m.sessionId !== sessionId) return; if (m.method === 'Runtime.exceptionThrown') consola.push('EXC ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text)); if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) consola.push(m.params.type + ' ' + m.params.args.map((a) => a.value ?? a.description).join(' ')); });
    await q('Page.enable'); await q('Runtime.enable'); await q('Performance.enable'); await q('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile: movil }); if (movil) await q('Emulation.setTouchEmulationEnabled', { enabled: true });
    const pg = { q, consola, ve: async (u) => { await q('Page.navigate', { url: u }); }, di: async (e) => { const r = await q('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; },
      hasta: async (e, ms = 20000) => { const t = Date.now(); for (;;) { try { if (await pg.di(e)) return; } catch { /* aún cargando */ } if (Date.now() - t > ms) throw new Error('no llega: ' + e + ' · ' + consola.join(' | ')); await new Promise((r) => setTimeout(r, 60)); } },
      foto: async (f, clip) => { const r = await q('Page.captureScreenshot', { format: f.endsWith('.png') ? 'png' : f.endsWith('.webp') ? 'webp' : 'jpeg', ...(f.endsWith('.png') ? {} : { quality: 88 }), ...(clip ? { clip: { x: clip[0], y: clip[1], width: clip[2], height: clip[3], scale: clip[4] || 1 } } : {}) }); fs.writeFileSync(f, Buffer.from(r.data, 'base64')); },
      mide: async () => Object.fromEntries((await q('Performance.getMetrics')).metrics.map((m) => [m.name, m.value])) };
    return pg;
  };
  return { pagina, pr, pide, cierra: async () => { try { await pide('Browser.close'); } catch { /* ya cerrado */ } await new Promise((r) => setTimeout(r, 400)); if (pr.exitCode === null) pr.kill(); try { fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* temporal */ } } };
}
