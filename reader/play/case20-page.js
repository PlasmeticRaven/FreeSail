// Case 20 from the start page: starts the games by the harbour's own buttons and types at the page's
// own order line. Start the harbour first:
//   timeout 3600 python3 -m freesail --no-browser --port 8123 --saves SOME_FOLDER
//   NODE_PATH=$(npm root -g) timeout 900 node reader/play/case20-page.js
// A number is so many real seconds of waiting. The clock is the page's, so times differ a little.
const { chromium } = require('playwright');
const HOME = 'http://localhost:8123/harbour';
const games = [
  ['begin: A first passage', ['help', 'go', 'make sail', '10x', 'speed 10', 20, 'tack', 'sail north', 'where am I',
    'what can I do', 10, 'tack ship', 25, 'the boats', 'lower the boat', 'the port', 'save first']],
  ['Pilot water, Black Head to Falmouth road', ['go', 'speed 60', 8, 'lower a boat', 'get in the boat', 'launch the boat',
    'stop the ship', 'heave to', 6, 'take the boat', 'go to the boat', 3, 'row', 'look', 'row to the ship',
    'come back to the ship', 'where am I', 'come aboard', 'pull for the ship', 'come alongside', 12, 'where am I',
    'fill away', 'shape a course for Falmouth', 'speed 300', 12, 'the port', 'save evening', 10]],
  // here the harbour is asked for another game while this one has run on past its save
  ['begin: A first passage', ['where am I']],
  ['take up: evening', ['where am I', 'the port']],
];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  p.on('dialog', async d => { console.log('DIALOG', d.message()); await d.accept(); });
  for (const [button, lines] of games) {
    await p.goto(HOME); await p.waitForTimeout(5000);
    console.log('=== ' + button); await p.getByText(button).first().click(); await p.waitForTimeout(8000);
    const count = () => p.evaluate(() => document.querySelector('#log-list').children.length);
    for (const l of lines) {
      const n = await count();
      if (typeof l === 'number') await p.waitForTimeout(l * 1000);
      else { const i = p.locator('#command'); await i.fill(l); await i.press('Escape'); await i.press('Enter'); await p.waitForTimeout(1500); }
      console.log('> ' + l);
      console.log(await p.evaluate(n => [...document.querySelector('#log-list').children].slice(n)
        .map(e => e.innerText.replace(/\s*\n\s*/g, ' ')).join('\n'), n));
    }
  }
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
