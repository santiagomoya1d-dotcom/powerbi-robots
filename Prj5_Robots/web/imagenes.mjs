// Imágenes del README, del enlace y del post, con la nave parada siempre en el mismo segundo. node imagenes.mjs [carpeta del post]
import { readFileSync, mkdirSync, rmSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { abre } from './navega.mjs'; import { sirve } from './mira.mjs';
const docs = fileURLToPath(new URL('../../docs/', import.meta.url)), post = process.argv[2] ? process.argv[2].replace(/[\\/]*$/, '/') : '', s = await sirve(), n = await abre(), SEG = 30.6;   // 30,6 s de la vuelta = las 18:02:33
if (post) mkdirSync(post, { recursive: true });
const pagina = async (que, w, h, dpr, movil) => { const p = await n.pagina(w, h, dpr, movil); await p.q('Page.addScriptToEvaluateOnNewDocument', { source: `Date.now = () => ${(27e6 * 64 + SEG) * 1000};` }); await p.ve(`${s.url}panel.html?${que}`); await p.hasta('window.listo===1'); await new Promise((r) => setTimeout(r, 1500)); return p; };
const escritorio = async (que, web, png) => { const p = await pagina(que, 1920, 1080, 1.5); if (web) await p.foto(`${docs}${web}.webp`, [0, 0, 1920, 1080, 1 / 1.2]); if (post && png) await p.foto(`${post}${png}.png`); return p.consola; };
const telefono = async (que) => { const p = await pagina(que, 390, 844, 2, true), f = `${docs}${que.slice(4)}-tmp.webp`; await p.foto(f); const b = readFileSync(f).toString('base64'); rmSync(f); return `data:image/webp;base64,${b}`; };
const enlace = async () => {
  const p = await pagina('pag=resumen', 1200, 627, 1);
  await p.di(`(async () => { const v = window.panel.vista, c = document.createElement('div'), h = document.createElement('div'), t = document.createElement('div'); c.style.cssText = 'position:fixed;inset:0;overflow:hidden;z-index:99;background:#C9CBCB'; h.style.cssText = 'position:absolute;left:-20px;top:-94px;width:1290px;height:790px'; h.append(document.getElementById('escena'));
    t.style.cssText = 'position:absolute;left:36px;bottom:36px;width:484px;padding:26px 30px 24px;background:#fff;border-radius:18px;border:1px solid var(--borde);box-shadow:0 18px 40px -22px rgba(21,33,30,.55);color:var(--tinta)';
    const fila = (a, b, d) => '<div style="display:flex;align-items:baseline;gap:10px;border-top:1px solid var(--borde);padding:10px 0 9px;font-size:19px"><b style="font-size:27px;font-weight:600;min-width:112px">' + a + '</b><span>' + b + '</span><span style="margin-left:auto;color:var(--tinta2);font-size:17px">' + d + '</span></div>';
    t.innerHTML = '<div style="font-size:35px;font-weight:600;line-height:1.12;letter-spacing:-.3px">20 robots en la nave</div><div style="font-size:20px;color:var(--tinta2);margin:5px 0 16px">El resultado a los seis meses. Nave ficticia</div>' + fila('414', 'pedidos por hora', 'antes 258') + fila('−31 %', 'horas de persona', '') + fila('jun 2029', 'se recupera', '836.000 €');
    c.append(h, t); document.body.append(c); v.signal('denebContainer', { width: 1290, height: 790 }); await v.runAsync(); })()`);
  await new Promise((r) => setTimeout(r, 600)); await p.foto(`${docs}og.jpg`); if (post) await p.foto(`${post}imagen-del-enlace.jpg`); return p.consola;
};
try {
  const [a, b, c, d, ...m] = await Promise.all([escritorio('pag=resumen', 'captura-resumen', ''), escritorio('pag=robots', 'captura-robots', 'robots-escritorio'), escritorio('pag=renta', 'captura-rentabilidad', 'rentabilidad-escritorio'), enlace(), ...['resumen', 'robots', 'renta'].map((q) => telefono(`pag=${q}`))]);
  const p = await n.pagina(1330, 940, 2), { frameTree } = await p.q('Page.getFrameTree');
  await p.q('Page.setDocumentContent', { frameId: frameTree.frame.id, html: `<body style="margin:0;height:940px;display:flex;gap:40px;align-items:center;justify-content:center;background:#DCE5E6">${m.map((i) => `<img src="${i}" style="width:390px;height:844px;border-radius:34px;box-shadow:0 0 0 1px #C4D0D2,0 26px 50px -30px rgba(21,33,30,.6)">`).join('')}</body>` });
  await p.hasta('[...document.images].length===3 && [...document.images].every((i) => i.complete)'); await p.foto(`${docs}captura-movil.webp`, [0, 0, 1330, 940, 0.6]); if (post) await p.foto(`${post}movil-3-pantallas.png`);
  console.log([...a, ...b, ...c, ...d].join(' | ') || 'sin avisos');
} finally { await n.cierra(); s.cierra(); }
