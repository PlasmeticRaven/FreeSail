const L=require('./lib.js');(async()=>{const{b,p}=await L.open();
const hint=()=>p.evaluate(()=>{const c=document.querySelector('#ship-gl').closest('section,div.panel,div');return document.body.innerText.split('INSTRUMENTS')[0].split('SHIP').pop()});
const order=async t=>{await p.fill('#command',t);await p.press('#command','Enter');await p.waitForTimeout(500)};
await p.goto('http://localhost:8011/');await p.waitForTimeout(4000);
await order('set plain sail');await p.click('text=60x');await p.click('#btn-go');await p.waitForTimeout(20000);await L.shot(p,'g2');console.log(await hint());
await p.click('#btn-view-deck');await p.waitForTimeout(3000);await L.shot(p,'g3');console.log('DECK',await hint());
const c=await p.locator('#ship-gl').boundingBox();await p.mouse.move(c.x+400,c.y+150);await p.mouse.down();await p.mouse.move(c.x+100,c.y+150,{steps:5});await p.mouse.up();await p.waitForTimeout(1500);await L.shot(p,'g4');await p.mouse.wheel(0,-600);await p.waitForTimeout(1500);await L.shot(p,'g5');console.log('DECK2',await hint());
console.log('btn',await p.evaluate(()=>[...document.querySelectorAll('[id^=btn-view]')].map(e=>e.id+':'+e.innerText+':'+e.className)));
await p.locator('#btn-view-deck').click();await p.waitForTimeout(2000);console.log('BACK',await hint());
await p.mouse.move(c.x+400,c.y+150);await p.mouse.down();await p.mouse.move(c.x+100,c.y+190,{steps:5});await p.mouse.up();await p.waitForTimeout(2000);await L.shot(p,'g6');console.log('ORBIT',await hint());
await p.click('#btn-hold');await b.close()})()
