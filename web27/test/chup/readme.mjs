/* ảnh cho README: node doc.mjs vi|en */
import p from 'puppeteer-core';import fs from 'fs';
const LA=process.argv[2]||'vi',OUT=new URL('../../../_ui/doc/',import.meta.url).pathname+LA+'/';fs.mkdirSync(OUT,{recursive:true});const wait=ms=>new Promise(r=>setTimeout(r,ms));
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist','--hide-scrollbars']});
const only=(process.argv[3]||'').split(',').filter(Boolean);
async function shot(n,w,h,d,q,steps){if(only.length&&!only.includes(n))return;const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));await g.setViewport({width:w,height:h,deviceScaleFactor:d,isMobile:w<600,hasTouch:w<600});await g.evaluateOnNewDocument(l=>{try{localStorage.setItem('tedu_lang',l);localStorage.setItem('tedu_hint27','9');}catch(e){}},LA);await g.goto('http://localhost:8899/TEdu-27.html?preview='+(q==='&noel'?'noel':process.env.P||'newyear')+q,{waitUntil:'load'});await g.addStyleTag({content:'#holBar{display:none!important}html{scrollbar-gutter:auto!important}'});await g.evaluate(()=>document.body.classList.remove('preview-on'));await wait(4500);for(const s of steps){if(typeof s==='number')await wait(s);else await g.evaluate(s);}await g.screenshot({path:OUT+n+'.png'});console.log(LA,n,JSON.stringify(err));await g.close();}
const go=n=>`scrollTo(0,Show27.top($$27('.ld-s')[${n}])+40)`,D=1440,H=810;
await shot('landing',D,H,2,'&chao',[7500]);
await shot('attendance',D,H,2,'&chao',[go(1),5200]);await shot('calendar',D,H,2,'&chao',[go(2),5200]);await shot('fees',D,H,2,'&chao',[go(3),6300]);await shot('scores',D,H,2,'&chao',[go(4),5600]);await shot('ai',D,H,2,'&chao',[go(5),7600]);
await shot('dashboard',D,1000,2,'',[1500]);await shot('dark',D,1000,2,'',["applyDark(true,false)",2600]);await shot('profile',D,1000,2,'',["nav('students')",1500,"openProfile(DB.students[0].id)",1500]);await shot('timetable',D,900,2,'',["nav('tkb')",1500]);await shot('tuition',D,900,2,'',["nav('fees')",1500]);
await shot('noel',D,1000,2,'&noel',["Room27.S.T=8.4",700]);
await shot('m1',390,844,2,'&chao',[7500]);await shot('m2',390,844,2,'&chao',[go(3),6300]);await shot('m3',390,844,2,'',[1500]);await shot('m4',390,844,2,'',["gotoAtt(todayStr(),DB.classes[0].id)",1600]);
await b.close();console.log('XONG',LA);
