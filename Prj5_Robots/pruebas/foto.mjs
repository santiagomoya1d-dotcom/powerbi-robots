// node foto.mjs <carpeta> <archivo.html[?consulta]> <ancho> <alto> <dpr> <salida.png> [espera ms] [x,y,w,h]  …  Captura páginas locales con Edge sin ventana.
import { createServer } from 'node:http'; import { readFileSync, existsSync } from 'node:fs'; import path from 'node:path'; import { abre } from '../web/navega.mjs';
const TI = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', css: 'text/css', webp: 'image/webp', png: 'image/png' };
export const sirve = (raiz) => new Promise((ok) => { const s = createServer((q, r) => { const f = path.join(raiz, decodeURIComponent(q.url.split('?')[0])); if (!existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TI[f.split('.').pop()] || 'application/octet-stream' }); r.end(readFileSync(f)); }); s.listen(0, '127.0.0.1', () => ok({ url: `http://127.0.0.1:${s.address().port}/`, cierra: () => s.close() })); });
if (process.argv[1]?.endsWith('foto.mjs')) {
  const [, , raiz, ...a] = process.argv, s = await sirve(raiz), n = await abre();
  try { for (let i = 0; i + 4 < a.length; i += 7) { const [u, w, h, k, f, ms = '900', rec = '-'] = a.slice(i, i + 7), p = await n.pagina(+w, +h, +k); await p.ve(s.url + u); await p.hasta('document.readyState==="complete"'); await new Promise((r) => setTimeout(r, +ms)); await p.foto(f, rec === '-' ? undefined : rec.split(',').map(Number)); console.log(f.split(/[\\/]/).pop(), p.consola.join(' | ') || 'sin avisos'); } } finally { await n.cierra(); s.cierra(); }
}
