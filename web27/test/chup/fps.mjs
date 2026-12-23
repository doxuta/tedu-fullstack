/* đo khung hình khi cuộn hết trang chào mừng */
import p from 'puppeteer-core';
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});const wait=ms=>new Promise(r=>setTimeout(r,ms));
for(const [w,h,d] of [[1512,860,2],[1920,1080,1],[390,844,3]]){const g=await b.newPage();await g.setViewport({width:w,height:h,deviceScaleFactor:d,isMobile:w<600,hasTouch:w<600});await g.goto('http://localhost:8899/TEdu-27.html?preview='+(process.env.P||'newyear')+'&chao',{waitUntil:'load'});await wait(6000);
 const r=await g.evaluate(async()=>{const out=[];const meas=(ms,f)=>new Promise(res=>{const t0=performance.now(),a=[];let l=t0;const k=t=>{a.push(t-l);l=t;if(f)f((t-t0)/ms);if(t-t0<ms)requestAnimationFrame(k);else{a.sort((x,y)=>x-y);res([a.length/(ms/1000),a[Math.floor(a.length*.95)],a[a.length-1]].map(v=>+v.toFixed(1)));}};requestAnimationFrame(k);});
  document.documentElement.style.scrollBehavior='auto';const T=$$27('.ld-s').map(s=>Show27.top(s));for(let n=0;n<6;n++){out.push(await meas(2200,u=>scrollTo(0,T[n]+(T[n+1]-T[n])*Math.min(1,u))));}return JSON.stringify({fps_p95_max:out,dk:Room27.S.dk||1,ema:+Room27.S.ema.toFixed(1)});});console.log(w+'x'+h+'@'+d,r);await g.close();}
await b.close();
