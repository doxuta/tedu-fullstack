/* mạng chậm: chụp liên tiếp từ lúc bấm vào link để xem người dùng thấy gì trong khi tải
   node mang-cham.mjs            người mới, vào trang chào mừng
   CU=1 node mang-cham.mjs       người đang dùng, đã từng mở sổ      (TOI=1 thêm chế độ tối) */
import p from 'puppeteer-core';
const OUT=new URL('../../../_ui/rd/',import.meta.url).pathname;(await import('fs')).mkdirSync(OUT,{recursive:true});const wait=ms=>new Promise(r=>setTimeout(r,ms));
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']}),cu=process.env.CU?1:0,toi=process.env.TOI?1:0,Q=process.env.Q!==undefined?process.env.Q:cu?'':'preview='+(process.env.P||'newyear')+'&chao';
const CHI=(process.env.CHI||'mdf');for(const [n,mbps,w,h,gap] of [['m',6,390,844,620],['d',12,1200,700,620],['f',60,1440,810,250]]){
 if(!CHI.includes(n))continue;const x=await b.createBrowserContext(),g=await x.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));await g.setCacheEnabled(false);await g.setViewport({width:w,height:h,deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600});
 await g.evaluateOnNewDocument((s,d)=>{try{if(s)localStorage.setItem('tedu_landing_v1','1');if(d)localStorage.setItem('tedu_dark','1');}catch(e){}},cu,toi);
 const c=await g.createCDPSession();await c.send('Network.enable');await c.send('Network.emulateNetworkConditions',{offline:false,latency:n==='f'?25:90,downloadThroughput:mbps*125000,uploadThroughput:200000});
 const t0=Date.now(),L=[];g.goto('http://localhost:8899/TEdu-27.html?'+Q,{waitUntil:'load',timeout:90000}).catch(()=>0);
 for(let k=0;k<16;k++){await wait(gap);try{const s=await g.evaluate(()=>document.readyState+' mở màn='+document.documentElement.classList.contains('ok27')+' 3D='+!!document.querySelector('.r3d')+' màu thanh trên='+document.querySelector('meta[name="theme-color"]').content),t=((Date.now()-t0)/1000).toFixed(1);await g.screenshot({path:OUT+'sl_'+n+String(k).padStart(2,'0')+'.jpg',type:'jpeg',quality:70});L.push(t+'s '+s);}catch(e){L.push('chưa có trang');}}
 console.log(w+'x'+h+', '+mbps+' Mbps\n'+L.join('\n'),err.length?'\n!! '+JSON.stringify(err):'');await x.close();}
await b.close();
