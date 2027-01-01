// An evening by the page's own roads. Start the harbour first, from the tree to be played:
//   timeout 3600 python3 -m freesail --no-browser --port PORT --saves FOLDER
//   NODE_PATH=$(npm root -g) node reader/play/evening-page.js PORT PLAYFILE SHOTS_FOLDER
// A play file's lines: 'goto /path'; 'press TEXT' (a button or link by its words); 'pick SELECTOR = words' (a list);
// 'shot NAME'; 'show SELECTOR'; 'wait SECONDS'; 'until TEXT' (two minutes at most, in the log); anything else is typed at the page's order line.
const { chromium } = require('playwright'); const fs = require('fs');
const [port, file, shots] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  p.on('dialog', async d => { console.log('DIALOG', d.message()); await d.accept(); });
  p.on('pageerror', e => console.log('PAGE ERROR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text().slice(0, 300)); });
  const log = () => p.evaluate(() => { const l = document.querySelector('#log-list'); return l ? [...l.children].map(e => e.innerText.replace(/\s*\n\s*/g, ' ')) : []; });
  let seen = 0; const news = async () => { const L = await log(); if (L.length < seen) seen = 0; const out = L.slice(seen).join('\n'); seen = L.length; if (out) console.log(out); };
  for (let l of fs.readFileSync(file, 'utf8').split('\n')) {
    l = l.trim(); if (!l || l.startsWith('#')) continue; console.log('> ' + l); const [w, ...r] = l.split(' '); const rest = r.join(' ');
    try {
      if (w === 'goto') { await p.goto('http://localhost:' + port + rest); await p.waitForTimeout(3000); seen = 0; }
      else if (w === 'press') { await p.getByText(rest, { exact: false }).locator('visible=true').first().click({ timeout: 8000 }); await p.waitForTimeout(1500); }
      else if (w === 'click') { await p.locator(rest).first().click({ timeout: 8000 }); await p.waitForTimeout(1500); }
      else if (w === 'pick') { const [s, v] = rest.split(' = '); const o = await p.locator(s).evaluate((e, v) => { const x = [...e.options].find(o => o.text.includes(v)); return x ? x.value : null; }, v); if (o === null) console.log('NO SUCH CHOICE', await p.locator(s).evaluate(e => [...e.options].map(o => o.text).join(' | '))); else await p.locator(s).selectOption(o); await p.waitForTimeout(800); }
      else if (w === 'shot') await p.screenshot({ path: shots + '/' + rest + '.png' });
      else if (w === 'show') console.log((await p.locator(rest).first().innerText()).slice(0, 3000));
      else if (w === 'wait') await p.waitForTimeout(+rest * 1000);
      else if (w === 'until') { let ok = false; for (let i = 0; i < 240 && !ok; i++) { ok = (await log()).slice(seen).some(x => x.includes(rest)); if (!ok) await p.waitForTimeout(500); } if (!ok) console.log('NOT SEEN: ' + rest); }
      else { const i = p.locator('#command'); await i.fill(l); await i.press('Escape'); await i.press('Enter'); await p.waitForTimeout(1200); }
    } catch (e) { console.log('FAILED: ' + e.message.split('\n')[0]); }
    await news();
  }
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
