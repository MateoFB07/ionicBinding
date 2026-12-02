/**
 * Captura real del codigo fuente del modelo y del servicio directamente desde
 * los ficheros del proyecto, renderizados en Chrome para la memoria.
 */
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = path.resolve(__dirname, '..', '..');
const OUT = path.join(BASE, 'entrega', 'recursos');

const files = [
  ['MODELO  ·  src/app/models/package.model.ts', 'src/app/models/package.model.ts'],
  ['SERVICIO  ·  src/app/services/package.service.ts', 'src/app/services/package.service.ts'],
];

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function panel(title, file) {
  const src = fs.readFileSync(path.join(BASE, file), 'utf8').replace(/\n$/, '');
  const lines = src.split('\n').map((line, i) =>
    `<div class="line"><span class="n">${String(i + 1).padStart(2, '0')}</span><span class="c">${esc(line) || '&nbsp;'}</span></div>`
  ).join('');
  return `<section><header>${title}</header><div class="code">${lines}</div></section>`;
}

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true });
  const page = await browser.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2 });
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; }
    body { margin: 0; background: #0f172a; color: #e2e8f0;
           font: 12px/1.45 'SFMono-Regular', Consolas, monospace; padding: 18px; }
    .wrap { display: grid; grid-template-columns: 0.9fr 1.1fr; gap: 16px; }
    section { background: #1e293b; border: 1px solid #334155; border-radius: 10px; overflow: hidden; }
    header { background: #334155; color: #7dd3fc; padding: 9px 12px; font-weight: 700; letter-spacing: .04em; }
    .code { padding: 10px 12px; }
    .line { display: flex; min-height: 17px; }
    .n { width: 28px; flex: none; color: #64748b; user-select: none; }
    .c { white-space: pre; }
  </style></head><body><div class="wrap">${files.map(([t, f]) => panel(t, f)).join('')}</div></body></html>`);
  await page.screenshot({ path: path.join(OUT, '09_modelo_servicio.png'), fullPage: true });
  console.log('Captura guardada: 09_modelo_servicio.png');
  await browser.close();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
