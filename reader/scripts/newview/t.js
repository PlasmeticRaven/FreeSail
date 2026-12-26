const L=require('./lib.js');(async()=>{const port=process.argv[2];const vs=process.argv[3].split(',');const sp=(process.argv[4]||'1').split(',').map(Number);const secs=+(process.argv[5]||60);const w=+(process.argv[6]||1366),h=+(process.argv[7]||768);
for(const v of vs){const{b,p}=await L.open();await p.setViewportSize({width:w,height:h});await p.goto(`http://localhost:${port}/${v=='none'?'':'?view='+v}`);await p.waitForTimeout(5000);
const order=async t=>{await p.fill('#command',t);await p.press('#command','Enter')};
for(const deck of (process.env.DECK?[0,1]:[0])){ if(deck){await p.click('#btn-view-deck');await p.waitForTimeout(1500)}
for(const s of sp){await order('speed '+s);await order('go');await p.waitForTimeout(1500);
const g=()=>p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r([+(document.body.innerText.match(/tick (\d+)\n/)||[])[1],performance.now()]))));
await p.evaluate(()=>{window.__f=0;const t=()=>{window.__f++;requestAnimationFrame(t)};t()});
const a=await g();const f0=await p.evaluate(()=>window.__f);await p.waitForTimeout(secs*1000);const c=await g();const f1=await p.evaluate(()=>window.__f);
const t0=Date.now();await p.evaluate(()=>1);console.log(v,w+'x'+h,deck?'deck':'orbit','speed',s,': game',c[0]-a[0],'s in',((c[1]-a[1])/1000).toFixed(1),'s of the watch; page frames/s',((f1-f0)/((c[1]-a[1])/1000)).toFixed(1));await order('hold');}}
await b.close()}})()
