// Junta la web en un solo archivo que se abre con doble clic, sin internet ni servidor.
// node junta.mjs <salida.html>
import { readFileSync as lee, writeFileSync } from 'node:fs'; import { pathToFileURL } from 'node:url'; import { dirname, join } from 'node:path';
const aqui = dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, '$1').replaceAll('%20', ' ')), t = (f) => lee(join(aqui, f), 'utf8'), salida = process.argv[2];
const modulo = async (f) => { const n = Object.keys(await import(pathToFileURL(join(aqui, f)).href)); return `(() => {\n${t(f).replace(/^export default /gm, '').replace(/^export /gm, '')}\nreturn { ${n.join(', ')} };\n})()`; };
const guion = (s) => s.replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--'), json = (f) => JSON.stringify(JSON.parse(t(f))).replace(/</g, '\\u003c');
let panel = t('panel.js'); const usa = [...panel.matchAll(/^import (.+?) from '\.\/(.+?)';\s*$/gm)]; panel = panel.replace(/^import .+$/gm, '').replace(/^export /gm, '');
if (/^\s*import /m.test(panel)) throw new Error('queda una importación sin resolver');
const cab = []; for (const [, que, f] of usa) cab.push(`const ${que.replace(/^\* as /, '')} = ${await modulo(f)};`);
let html = t('panel.html');
const cambia = (a, b) => { if (!html.includes(a)) throw new Error('no encuentro ' + a); html = html.replace(a, () => b); };
cambia('<link rel="stylesheet" href="panel.css">', `<style>${t('panel.css')}</style>`);
cambia('<script src="datos/vega.min.js"></script>', `<script>${guion(t('datos/vega.min.js'))}</script><script type="application/json" id="datosPanel">${json('datos/panel.json')}</script><script type="application/json" id="datosEscena">${json('datos/escena.json')}</script>`);
const ini = html.indexOf('<script type="module">'), fin = html.indexOf('</script>', ini); if (ini < 0) throw new Error('no encuentro el arranque');
html = html.slice(0, ini) + `<script type="module">\n${guion(cab.join('\n') + '\n' + panel)}\nconst leeDatos = (id) => JSON.parse(document.getElementById(id).textContent); await arranca({ ...leeDatos('datosPanel'), escena: leeDatos('datosEscena') });\n` + html.slice(fin);
const fuera = [...html.matchAll(/(?:src|href)="(?!data:|#)([^"]+)"/g)].map((m) => m[1]).filter((u) => !u.startsWith('$')); if (fuera.length) console.log('OJO, enlaza fuera:', fuera.slice(0, 5));
writeFileSync(salida, html); console.log(salida, (html.length / 1048576).toFixed(2) + ' MB');
