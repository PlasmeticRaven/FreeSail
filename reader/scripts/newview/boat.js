const L=require('./lib.js');(async()=>{const{b,p}=await L.open();const port=+process.argv[2],tag=process.argv[3];
if(process.argv[4]!='keep')await L.start(p,port,process.argv[4]||'The encounter');await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(3500);let i=0;
for(const o of process.argv.slice(5)){if(o.startsWith('!')){try{await p.locator(o.slice(1)).click({timeout:4000})}catch(e){console.log('no click',o)}await p.waitForTimeout(1200)}
else if(/^\d+$/.test(o)){await p.fill('#command','tick '+o);const g=async()=>+((await p.innerText('body')).match(/tick (\d+)\n/)||[])[1];const a=await g();await p.press('#command','Enter');const T=Date.now();while(await g()<a+ +o&&Date.now()-T<60000)await p.waitForTimeout(300);await p.waitForTimeout(800)}
else{await p.fill('#command',o);await p.press('#command','Enter');await p.waitForTimeout(1500)}
i++;const s=await p.evaluate(()=>{const vis=e=>e&&e.getClientRects().length>0;const t=document.body.innerText;return {head:t.split('\n')[1],cap:(t.split('INSTRUMENTS')[0].split('\nSHIP\n').pop()||t.split('INSTRUMENTS')[0].split('\nBOAT\n').pop()).trim().replace(/\n/g,' / ').slice(0,330),gl:vis(document.querySelector('#ship-gl')),btn:[...document.querySelectorAll('[id^=btn-view]')].filter(vis).map(e=>e.innerText).join(',')}});
const log=(await p.innerText('body')).split('\nSHIP')[0].split('\n').slice(-3).join(' ').slice(-200);console.log(`${i}. ${o}\n   head=${s.head} | gl=${s.gl} | btn=${s.btn}\n   view: ${s.cap}\n   log: ${log}`);await L.shot(p,tag+i)}
await b.close()})()
