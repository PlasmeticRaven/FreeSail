const L=require('./lib.js');(async()=>{const{b,p}=await L.open();await L.start(p,+process.argv[2],process.argv[3]);await b.close()})()
