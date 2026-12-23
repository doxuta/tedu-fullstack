/* phông về muộn hoặc không về: trang chào mừng và trang chính có vẽ lại đúng nét không */
import p from 'puppeteer-core';
const OUT=new URL('../../../_ui/rd/',import.meta.url).pathname;(await import('fs')).mkdirSync(OUT,{recursive:true});const wait=ms=>new Promise(r=>setTimeout(r,ms));
for(const [n,css,ft] of [['nhanh',0,0],['css_cham',2500,300],['font_cham',0,5200],['ca_hai',2500,4500],['khong_mang',-1,-1]]){
 const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});
 const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));await g.setCacheEnabled(false);await g.setRequestInterception(true);g.on('request',async r=>{const u=r.url(),d=/fonts\.googleapis\.com/.test(u)?css:/fonts\.gstatic\.com/.test(u)?ft:0;if(d<0){r.abort();return;}if(d)await wait(d);r.continue().catch(()=>0);});
 await g.setViewport({width:1200,height:700,deviceScaleFactor:1});await g.goto('http://localhost:8899/TEdu-27.html?preview='+(process.env.P||'newyear')+'&chao',{waitUntil:'domcontentloaded'});
 await wait(4200);await g.screenshot({path:OUT+'ft_'+n+'_1.png'});await wait(7000);await g.screenshot({path:OUT+'ft_'+n+'_2.png'});const v=await g.evaluate(()=>fontV27+' ok='+fontOk27()+' hold='+Show27.hold.toFixed(2));
 await g.evaluate(()=>{document.getElementById('landing').style.display='none';nav('dash');});await wait(2500);await g.screenshot({path:OUT+'ft_'+n+'_3.png'});console.log(n,v,JSON.stringify(err));await b.close();}
