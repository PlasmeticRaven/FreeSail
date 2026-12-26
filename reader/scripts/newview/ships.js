const L=require('./lib.js');(async()=>{const{b,p}=await L.open();const c=async()=>await p.locator('#ship-gl').boundingBox();
const order=async t=>{await p.fill('#command',t);await p.press('#command','Enter');await p.waitForTimeout(300)};
const drag=async(dx,dy=0)=>{const r=await c();await p.mouse.move(r.x+450,r.y+100);await p.mouse.down();await p.mouse.move(r.x+450+dx,r.y+100+dy,{steps:6});await p.mouse.up();await p.waitForTimeout(1200)};
await L.start(p,8011,'The convoy');await p.goto('http://localhost:8011/');await p.waitForTimeout(3500);await order('speed 60');await order('go');await p.waitForTimeout(4000);await order('hold');await order('a sail in sight');await p.waitForTimeout(500);await L.shot(p,'v0');await p.click('#btn-view-deck');await p.waitForTimeout(1500);
for(let i=1;i<=4;i++){await drag(-430);await L.shot(p,'v'+i);console.log((await p.innerText('body')).match(/.* · from her deck.*/)?.[0])}
await p.goto('http://localhost:8011/harbour');await L.start(p,8011,"The dispatches, Falmouth to Plymouth");await p.goto('http://localhost:8011/');await p.waitForTimeout(3500);await p.click('#btn-view-deck');await p.waitForTimeout(1000);for(let i=5;i<=6;i++){await drag(-430);await L.shot(p,'v'+i)}
await b.close()})()
