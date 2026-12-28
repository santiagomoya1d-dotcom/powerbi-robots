// Junta lo que necesita la web: calendario, repetición, mapa de atascos y opciones. → datos/panel.json
import { readFileSync, writeFileSync } from 'node:fs';
const j = (n) => JSON.parse(readFileSync(new URL(`../motor/datos/${n}.json`, import.meta.url))), d = j('implantacion'), r = j('repeticion'), s = j('suelo'), op = j('opciones'), ALF = r.alfabeto;
const top = Math.max(...s.suelo), suelo = Array.from({ length: 8 }, (_, z) => ({ z, base: +s.suelo.reduce((a, v, c) => a + (s.zona[c] === z ? v : 0), 0).toFixed(2), ruta: s.suelo.map((v, c) => [v, c]).filter(([v, c]) => s.zona[c] === z && v / top > 0.04).map(([v, c]) => ALF[c >> 6] + ALF[c & 63] + ALF[Math.round((v / top) * 63)]).join('') }));
const sal = { ...d, opciones: op, suelo, rep: { antes: r.antes, ahora: r.ahora, filas: r.filas } }; writeFileSync(new URL('./datos/panel.json', import.meta.url), JSON.stringify(sal)); console.log('panel.json', (JSON.stringify(sal).length / 1024) | 0, 'KB');
