// The view from the deck turned to the chase, by the eye and by the glass, and the map, from saves made by drawn.py.
// NODE_PATH=$(npm root -g) node picture.js PORT SHOTS SAVE:TURN_DEG ...   (the harbour started first, its saves folder holding them)
const { chromium } = require('playwright'); const [port, out, ...saves] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  p.on('dialog', d => d.accept()); p.on('pageerror', e => console.log('PAGE ERROR', e.message)); const at = '#ship-view, canvas';
  for (const sv of saves) {
    const [name, turn] = sv.split(':'); await p.goto(`http://localhost:${port}/harbour`); await p.waitForTimeout(4000);
    const pick = async (s, v) => { const o = await p.locator(s).evaluate((e, v) => { const x = [...e.options].find(o => o.text.includes(v)); return x ? x.value : null; }, v); if (o === null) console.log('no', v); else await p.locator(s).selectOption(o); await p.waitForTimeout(800); };
    if (!(await p.locator('#s-from').isVisible())) { await p.getByText('game', { exact: false }).locator('visible=true').first().click(); await p.waitForTimeout(1500); }
    await pick('#s-from', 'a saved game'); await pick('#s-load-pick', name); await p.locator('#btn-start').click(); await p.waitForTimeout(3000);
    const sure = p.locator('#btn-start-sure'); if (await sure.isVisible()) await sure.click(); await p.waitForTimeout(12000);
    await p.goto(`http://localhost:${port}/`); await p.waitForTimeout(9000); await p.locator('#btn-view-deck').click(); await p.waitForTimeout(2500);
    const words = async () => p.evaluate(() => { const t = document.body.innerText.match(/[^\n]*looking [^\n]*/); return t ? t[0] : ''; }); console.log(name, await words());
    // drag until she looks TURN degrees off the bow
    let way = 1; for (let i = 0; i < 30; i++) { const t = await words(); const m = t.match(/looking (?:(\d+)°[^·]*?(larboard|starboard)|[^\n]*)/); if (!i) console.log(t);
      const now = m && m[1] ? (m[2] === 'larboard' ? -m[1] : +m[1]) : 0, want = +turn; if (Math.abs(now - want) < 0.6) break;
      const dx = Math.max(-200, Math.min(200, (want - now) * 7)) * way; await p.mouse.move(1000, 250); await p.mouse.down(); await p.mouse.move(1000 - dx, 250, { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(500); }
    console.log('turned', await words()); await p.screenshot({ path: `${out}/${name}-eye.png` });
    await p.mouse.move(1000, 250); for (let g = 1; g < 3; g++) { await p.mouse.wheel(0, -120); await p.waitForTimeout(1500); await p.locator('#btn-view-deck').evaluate(() => 0); await p.screenshot({ path: `${out}/${name}-glass${g}.png`, clip: { x: 508, y: 70, width: 984, height: 495 } }); } console.log(await words()); await p.screenshot({ path: `${out}/${name}-glass.png` });
  }
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
