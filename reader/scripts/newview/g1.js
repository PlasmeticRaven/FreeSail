const L=require('./lib.js');(async()=>{const{b,p}=await L.open();await L.start(p,8011,'A first passage');await L.shot(p,'g0');console.log((await p.innerText('body')).slice(0,2500));
if(!/localhost:8011\/($|\?)/.test(p.url())){await p.goto('http://localhost:8011/');}
await p.waitForTimeout(5000);await L.shot(p,'g1');console.log('=====PAGE',p.url());console.log((await p.innerText('body')).slice(0,4500));
console.log(await p.evaluate(()=>[...document.querySelectorAll('button,a[href],input,select,canvas,svg')].filter(e=>e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect();return e.tagName+'#'+e.id+'|'+(e.innerText||e.placeholder||e.type||'').slice(0,40)+'|'+(e.title||'').slice(0,120)+'|'+[r.x,r.y,r.width,r.height].map(Math.round)}).join('\n')));await b.close()})()
