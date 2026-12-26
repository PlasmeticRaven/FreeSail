// scene: scenario, orders, seconds at speed, shots, then a watch of 40 s at 1x new and plain
const L=require('./lib.js');(async()=>{const [,,scn,tag,run,sp,...ords]=process.argv;const{b,p}=await L.open();await L.start(p,8011,scn);await p.goto('http://localhost:8011/');await p.waitForTimeout(4000);
const order=async t=>{await p.fill('#command',t);await p.press('#command','Enter');await p.waitForTimeout(300)};const tk=async()=>+((await p.innerText('body')).match(/tick (\d+)\n/)||[])[1];
for(const o of ords)await order(o);const r=+run;await order('speed '+sp);await order('go');const T=Date.now();while(await tk()<r&&Date.now()-T<90000){await p.waitForTimeout(500);}await order('hold');await p.waitForTimeout(1500);await L.shot(p,tag+'1');
const box=await p.locator('#ship-gl').boundingBox();await p.click('#btn-view-deck');await p.waitForTimeout(2000);await L.shot(p,tag+'2');
console.log((await p.innerText('body')).split('INSTRUMENTS')[0].slice(-500));
await order('speed 1');await order('go');for(const v of ['deck','orbit']){if(v=='orbit')await p.click('#btn-view-deck');await p.waitForTimeout(1500);const a=await tk(),t=Date.now();await p.waitForTimeout(40000);console.log(tag,v,'game',await tk()-a,'s in',((Date.now()-t)/1000).toFixed(1))}
await L.shot(p,tag+'3');await order('hold');await b.close()})()
