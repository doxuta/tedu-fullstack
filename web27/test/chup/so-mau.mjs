/* sổ mẫu của bản demo vào nhiều ngày khác nhau: có ca hôm nay, không trùng giờ, số tiền khớp trang chào mừng */
import p from 'puppeteer-core';
const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new',args:['--use-angle=metal','--ignore-gpu-blocklist']});const wait=ms=>new Promise(r=>setTimeout(r,ms));
for(const t of ['2026-12-27T08:00','2026-12-28T17:00','2026-12-29T20:00','2026-12-30T22:30','2026-12-31T10:00','2027-01-01T09:00','2027-01-02T12:00','2027-03-01T07:00']){
 const g=await b.newPage(),err=[];g.on('pageerror',e=>err.push(e.message));await g.evaluateOnNewDocument(t=>{const R=Date,off=new R(t)-new R();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;},t);
 await g.goto('http://localhost:8899/TEdu-27.html?preview='+(process.env.P||'newyear')+'',{waitUntil:'load'});await wait(900);
 const r=await g.evaluate(()=>{const today=todayStr(),B=demo27(),ov=[];for(let d=0;d<7;d++){const c=classesOnDay(d,today);for(let i=1;i<c.length;i++)if(c[i].start<c[i-1].end)ov.push(d+':'+c[i-1].name+'×'+c[i].name);}
  const att=DB.attendance,ma=DB.students[0],cnt={};att.forEach(a=>a.records.forEach(q=>{if(q.studentId===ma.id)cnt[q.status]=(cnt[q.status]||0)+1;}));
  const owed=DB.students.map(x=>sessMoneyOf(outstandingOf(x.id),x)).filter(v=>v>0);const les=DB.lessons.every(l=>{const c=classById(l.classId);return c.days.includes(dowOf(l.date));});
  return JSON.stringify({day:today+' T'+(dowOf(today)||8),homnay:B.cls.map(c=>c.start+' '+c.name+(findAtt(today,c.id)?' ✓':'')),truoc:B.past.map(q=>q.iso.slice(5)+':'+q.st.map(v=>(v||'?')[0]).join('')),phieu:B.bill,diem:B.marks,MA:cnt,no:owed.length+' em '+Math.round(owed.reduce((a,b)=>a+b,0)/1e5)/10,trung:ov,giaoan:les});});console.log(r,err.join('|'));await g.close();}
await b.close();
