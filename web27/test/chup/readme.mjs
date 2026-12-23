/* ảnh cho README, ra ở _ui/doc/<tiếng>/:   node readme.mjs vi|en [tên ảnh,...]
   Mỗi ảnh tự mang dịp và ngày của nó, nên lịch trên tường luôn đúng với cảnh đang chụp. */
import p from 'puppeteer-core';import fs from 'fs';import {trang,giaNgay} from './chung.mjs';
const LA=process.argv[2]||'vi',OUT=new URL('../../../_ui/doc/',import.meta.url).pathname+LA+'/';fs.mkdirSync(OUT,{recursive:true});const wait=ms=>new Promise(r=>setTimeout(r,ms));
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});
const only=(process.argv[3]||'').split(',').filter(Boolean);
/* dịp, ngày giờ giả */
const THUONG=['thuong','2027-01-15T09:30'],DEM=['thuong','2027-01-15T20:10'],NOEL=['noel','2026-12-24T19:00'],GIAOTHUA=['newyear','2026-12-31T20:00'],TET=['tet','2027-02-06T09:00'],TINH=['valentine','2027-02-14T17:00'];
async function shot(n,w,h,d,[P,T],q,steps){
  if(only.length&&!only.includes(n))return;process.env.P=P;process.env.T=T;
  const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));await g.setViewport({width:w,height:h,deviceScaleFactor:d,isMobile:w<600,hasTouch:w<600});
  await g.evaluateOnNewDocument(l=>{try{localStorage.setItem('tedu_lang',l);localStorage.setItem('tedu_hint27','9');}catch(e){}},LA);await giaNgay(g);
  await g.goto(trang(q),{waitUntil:'load'});await g.addStyleTag({content:'#holBar{display:none!important}html{scrollbar-gutter:auto!important}'});
  await g.evaluate(()=>document.body.classList.remove('preview-on'));
  await wait(4500);for(const s of steps){if(typeof s==='number')await wait(s);else await g.evaluate(s);}
  await g.screenshot({path:OUT+n+'.png'});console.log(LA,n,JSON.stringify(err));await g.close();
}
const go=n=>`scrollTo(0,Show27.top($$27('.ld-s')[${n}])+40)`,D=1440,H=810;
/* trang chào mừng */
await shot('landing',D,H,2,THUONG,'&chao',[7500]);
for(const [n,k,ms] of [['attendance',1,5200],['calendar',2,5200],['fees',3,6300],['scores',4,5600],['ai',5,7600]])await shot(n,D,H,2,THUONG,'&chao',[go(k),ms]);
/* trong app */
await shot('dashboard',D,1000,2,THUONG,'',[1500]);
await shot('dark',D,1000,2,DEM,'',["applyDark(true,false)",2600]);
await shot('profile',D,1000,2,THUONG,'',["nav('students')",1500,"openProfile(DB.students[0].id)",1500]);
await shot('timetable',D,900,2,THUONG,'',["nav('tkb')",1500]);
await shot('tuition',D,900,2,THUONG,'',["nav('fees')",1500]);
/* bốn mùa */
await shot('noel',D,1000,2,NOEL,'',["Room27.S.T=8.4",700]);
await shot('newyear',D,1000,2,GIAOTHUA,'',[1500]);
await shot('tet',D,1000,2,TET,'',[1500]);
await shot('valentine',D,1000,2,TINH,'',[1500]);
/* điện thoại */
await shot('m1',390,844,2,THUONG,'&chao',[7500]);await shot('m2',390,844,2,THUONG,'&chao',[go(3),6300]);await shot('m3',390,844,2,THUONG,'',[1500]);await shot('m4',390,844,2,THUONG,'',["gotoAtt(todayStr(),DB.classes[0].id)",1600]);
await b.close();console.log('XONG',LA);
