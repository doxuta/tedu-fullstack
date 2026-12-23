/* bấm nút "thử" ở trang chào mừng rồi chụp trang demo mở ra */
import p from 'puppeteer-core';
const OUT=new URL('../../../_ui/rd/',import.meta.url).pathname;(await import('fs')).mkdirSync(OUT,{recursive:true});const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});const wait=ms=>new Promise(r=>setTimeout(r,ms));
for(const [w,h,k] of [[1440,860,'d'],[390,844,'m']])for(const n of [1,3,4,5]){const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));g.on('console',m=>{if(['error','warning','warn'].includes(m.type()))err.push(m.text().slice(0,160));});await g.setViewport({width:w,height:h,deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600});
 await g.goto('http://localhost:8899/TEdu-27.html?preview='+(process.env.P||'newyear')+'&chao',{waitUntil:'load'});await g.addStyleTag({content:'#holBar{display:none!important}'});await wait(3500);await g.evaluate(n=>scrollTo(0,Show27.top($$27('.ld-s')[n])+40),n);await wait(2600);const t=(await g.$$('.ld-try'))[n-1];await t.click();await wait(2600);
 await g.screenshot({path:OUT+'flow_'+k+n+'.png'});console.log(k,n,await g.evaluate(()=>cur+' cuon='+Math.round(scrollY)+' dai='+document.documentElement.scrollHeight),JSON.stringify(err));await g.close();}
await b.close();
