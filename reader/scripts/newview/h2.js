const {chromium}=require('playwright');(async()=>{const S=process.env.S;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:768}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8011/harbour');await p.waitForTimeout(1500);
for(const t of ['settings','game']){await p.getByText(t,{exact:true}).first().click();await p.waitForTimeout(1200);await p.screenshot({path:S+'/vw/h2-'+t+'.png'});console.log('=====',t,p.url());console.log((await p.innerText('body')).slice(0,t=='game'?3500:6500));}
console.log(await p.evaluate(()=>[...document.querySelectorAll('button,a[href],input,select')].filter(e=>e.offsetParent).map(e=>e.tagName+'#'+e.id+'|'+(e.innerText||e.name||e.type).slice(0,50)).join('\n')));await b.close()})()
