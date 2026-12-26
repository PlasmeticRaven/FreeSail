const L=require('./lib.js');(async()=>{const step=process.argv[2];const{b,p}=await L.open();
const set=async v=>{await p.goto('http://localhost:8011/harbour');await p.waitForTimeout(1500);await p.getByText('settings',{exact:true}).first().click();await p.waitForTimeout(800);const c=p.locator('[data-set="view.new_view"]');console.log('box was',await c.isChecked());if(v!==null&&await c.isChecked()!==v){await c.click();await p.waitForTimeout(500);await L.shot(p,'set'+v)}
if(v!==null){const k=p.locator('#btn-settings-save');if(await k.count()){await k.click();await p.waitForTimeout(1200)}await L.shot(p,'set'+v+'2');console.log('said:',(await p.innerText('body')).split('\n').filter(l=>/kept|written|saved/i.test(l)).slice(-4))}};
const look=async u=>{await p.goto('http://localhost:8011/'+u);await p.waitForTimeout(3500);console.log(u||'/','| new view drawn:',await p.evaluate(()=>{const c=document.querySelector('#ship-gl');return !!c&&c.getClientRects().length>0&&getComputedStyle(c).display}),'| buttons',await p.evaluate(()=>[...document.querySelectorAll('[id^=btn-view]')].filter(e=>e.getClientRects().length).length))};
if(step=='off'){await set(false);await look('');await look('?view=webgl');await look('?view=plain');await p.locator('body').click({position:{x:600,y:60}});}
if(step=='check'){await set(null);await look('')}
if(step=='on'){await set(true);await look('');await look('?view=plain');await look('')}
await b.close()})()
