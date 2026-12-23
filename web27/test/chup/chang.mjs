/* từng chặng của trang chào mừng:  node chang.mjs 1440x810,390x844 0,1,2,3,4,5,6 vi     (P=<dịp>, P=thuong ngày thường, T=2027-02-06T09:00 giả ngày) */
import p from 'puppeteer-core';import {trang,giaNgay} from './chung.mjs';import fs from 'fs';
const OUT=new URL('../../../_ui/rd/',import.meta.url).pathname;(await import('fs')).mkdirSync(OUT,{recursive:true});const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});
const wait=ms=>new Promise(r=>setTimeout(r,ms));const V=(process.argv[2]||'1440x810').split(','),N=(process.argv[3]||'1,2,3,4,5').split(',').map(Number),LA=process.argv[4]||'vi',X=process.argv[5]||'';
for(const v of V){const [w,h]=v.split('x').map(Number);const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));g.on('console',m=>{if(['error','warning','warn'].includes(m.type()))err.push(m.text().slice(0,160));});
 await g.setViewport({width:w,height:h,deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600});await g.evaluateOnNewDocument(l=>{try{localStorage.setItem('tedu_lang',l);}catch(e){}},LA);await giaNgay(g);await g.goto(trang('&chao'+X),{waitUntil:'load'});await g.addStyleTag({content:'#holBar{display:none!important}'});await wait(3500);
 for(const n of N){await g.evaluate(n=>{scrollTo(0,Show27.top($$27('.ld-s')[n])+40);},n);await wait(n===5?7500:n===3?6200:n===0||n===6?6000:5200);await g.screenshot({path:OUT+(process.env.T?'T':'')+'st_'+v+'_'+LA+'_'+n+'.png'});}
 console.log(v,JSON.stringify(err.slice(0,5)));await g.close();}
await b.close();
