/**
 * Genera la captura 10_ia_gemini.png a partir del texto exacto que devolvio
 * Gemini. Si el estudiante aporta despues la captura original de la pantalla,
 * basta con sustituir ese fichero: la memoria la incluye automaticamente.
 */
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE = path.resolve(__dirname, '..', '..');
const REC = path.join(BASE, 'entrega', 'recursos');
const src = fs.readFileSync(path.join(REC, 'respuesta_gemini.txt'), 'utf8').replace(/\n$/, '');

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function wrapLong(text, limit = 92) {
  const out = [];
  for (const line of text.split('\n')) {
    let rest = line;
    while (rest.length > limit) {
      let cut = rest.lastIndexOf(', ', limit);
      if (cut < 0) cut = rest.lastIndexOf(' ', limit);
      if (cut < 0) cut = limit;
      out.push(rest.slice(0, cut + 1));
      rest = '  ' + rest.slice(cut + 1).replace(/^\s+/, '');
    }
    out.push(rest);
  }
  return out.join('\n');
}

const lines = wrapLong(src).split('\n').map((line, i) =>
  `<div class="line"><span class="n">${String(i + 1).padStart(2, '0')}</span><span class="c">${esc(line) || '&nbsp;'}</span></div>`
).join('');

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true });
  const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; }
    body { margin: 0; background: #0f172a; color: #e2e8f0;
           font: 13px/1.5 'SFMono-Regular', Consolas, monospace; padding: 24px; }
    .panel { background: #1e293b; border: 1px solid #334155; border-radius: 12px; overflow: hidden; }
    header { background: #334155; color: #7dd3fc; padding: 12px 16px;
             font-weight: 700; letter-spacing: .04em; font-size: 14px; }
    .code { padding: 14px 16px; }
    .line { display: flex; min-height: 20px; }
    .n { width: 34px; flex: none; color: #64748b; user-select: none; }
    .c { white-space: pre; }
  </style></head><body><div class="panel">
    <header>GEMINI  ·  respuesta al prompt de la pagina 18 (lineas largas partidas)</header>
    <div class="code">${lines}</div>
  </div></body></html>`);
  await page.screenshot({ path: path.join(REC, '10_ia_gemini.png'), fullPage: true });
  console.log('Captura guardada: 10_ia_gemini.png');
  await browser.close();
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
