/* ================================================================
   TRANG CHÀO MỪNG 2027 — sân khấu đèn rọi
   Phòng tối, bảng xanh viết phấn. Cuộn tới tính năng nào thì chùm đèn quét sang đúng món đồ đó,
   máy quay bay theo, rồi chính món đồ diễn việc của nó: sổ tự tích tên, lịch bóc tới hôm nay,
   phiếu đóng dấu, đường điểm chạy lên, máy tính trả lời. Cuối trang trời sáng, đèn tắt.
   Mọi chữ trên đồ vật đều có bản HTML đi kèm để trình đọc màn hình và máy tìm kiếm đọc được.
   ================================================================ */
let ldOn27=false;
const LD27={
 vi:{hero:['Bạn chỉ việc dạy.','Sổ sách để *TEdu lo.*'],sub:['Điểm danh, lịch dạy, học phí, điểm số và tin nhắn','phụ huynh, gọn trong một cuốn sổ.'],end:['Dạy xong là','*xong sổ sách.*'],
  cls:{'Toán 9 – Nhóm tối':'Toán 9, nhóm tối','Lý 12 – Luyện thi':'Lý 12, luyện thi','Văn 9 – Cuối tuần':'Văn 9, cuối tuần'},today:'Hôm nay',late:'Muộn',exc:'Phép',sum:'3 có mặt, 1 muộn, 1 vắng phép',saved:'Đã lưu',
  slip:'Phiếu học phí',rows:['Học sinh','Đã học','Mỗi buổi'],n:n=>n+' buổi',total:'Tổng cộng',scan:['Quét mã','để chuyển khoản'],paid:'ĐÃ THU',
  test:'Kiểm tra Toán 9',note:'Tiến bộ đều, giữ phong độ nhé!',me:'Minh Anh vắng hôm nay',ai:['Ghi Minh Anh vắng,','lớp Toán 9 lúc 18:00 nhé?'],yes:'Đúng rồi',no:'Sửa lại',done:'Đã ghi vào sổ'},
 en:{hero:['You just teach.','*TEdu* keeps the books.'],sub:['Attendance, schedule, tuition, scores and messages','to parents, all in one notebook.'],end:['When class ends,','*the books are done.*'],
  cls:{'Toán 9 – Nhóm tối':'Maths 9, evening','Lý 12 – Luyện thi':'Physics 12, exam prep','Văn 9 – Cuối tuần':'Literature 9, weekend'},today:'Today',late:'Late',exc:'Excused',sum:'3 present, 1 late, 1 excused',saved:'Saved',
  slip:'Tuition slip',rows:['Student','Attended','Per session'],n:n=>n+' sessions',total:'Total',scan:['Scan to pay','by bank transfer'],paid:'PAID',
  test:'Maths 9 test',note:'Steady progress, keep it up!',me:'Minh Anh is absent today',ai:['Mark Minh Anh absent,','Maths 9 at 18:00?'],yes:'Yes',no:'Edit',done:'Saved to the notebook'},
 ko:{hero:['가르치기만 하세요.','장부는 *TEdu*가 맡을게요.'],sub:['출석, 시간표, 수업료, 성적, 학부모 메시지까지','수첩 하나에.'],end:['수업이 끝나면','*장부도 끝.*'],
  cls:{'Toán 9 – Nhóm tối':'수학 9, 저녁반','Lý 12 – Luyện thi':'물리 12, 시험 대비','Văn 9 – Cuối tuần':'문학 9, 주말반'},today:'오늘',late:'지각',exc:'사유',sum:'출석 3, 지각 1, 사유 결석 1',saved:'저장됨',
  slip:'수업료 영수증',rows:['학생','수업','1회당'],n:n=>n+'회',total:'합계',scan:['QR을 스캔해','이체하세요'],paid:'수금 완료',
  test:'수학 9 시험',note:'꾸준히 늘고 있어요!',me:'Minh Anh 오늘 결석이에요',ai:['18:00 수학 9 수업,','Minh Anh 결석으로 기록할까요?'],yes:'네',no:'수정',done:'수첩에 기록했어요'}
};
const L27=()=>LD27[LANG]||LD27.vi;
/* Trang chào mừng mở đúng cuốn sổ mẫu của bản demo: bấm "thử" là gặp lại đúng lớp, đúng em, đúng số tiền vừa xem. */
let book27=null;
function demo27(){
  const today=todayStr();if(book27&&book27.day===today)return book27;
  const d=fixup(makeSampleData()),c=d.classes[0],of=id=>d.students.find(s=>s.id===id),short=s=>s.name.trim().split(/\s+/).slice(-2).join(' '),stu=c.studentIds.slice(0,5).map(of),past=[],bill=d.payments.find(p=>!p.paid);
  for(let k=1;past.length<3&&k<60;k++){const iso=dAdd(today,-k);if(c.days.includes(dowOf(iso))){const a=d.attendance.find(q=>q.date===iso&&q.classId===c.id);past.unshift({iso:iso,st:stu.map(s=>((a?a.records:[]).find(q=>q.studentId===s.id)||{}).status)});}}
  book27={day:today,c:c,cls:d.classes.filter(q=>q.days.includes(dowOf(today))&&classActiveOn(q,today)).sort((a,b)=>a.start.localeCompare(b.start)).slice(0,3),stu:stu.map(s=>({name:short(s),av:s.avatar})),past:past,
    bill:{name:short(of(bill.studentId)),n:bill.sessions,rate:bill.rate,sum:bill.amount},marks:d.scores.filter(q=>q.studentId===stu[0].id).sort((a,b)=>a.date.localeCompare(b.date)).slice(-5).map(q=>q.score)};
  book27.stu.forEach(s=>avImg27(s.av));return book27;
}
/* mỗi chặng: món đồ, góc máy, chỗ đèn đứng và chỗ đèn rọi (hệ trục của phòng: x phải, y lên, z ra trước)
   tw, hh: bề ngang và bề cao cần lọt khung trên màn hình dọc */
const STOP27=[
 {k:'board',at:[-.62,2.42,.05],span:2.46,yaw:0,el:3,side:0,from:[-2.7,4.4,4.5],to:[-.62,2.30,.04],r:1.62,dim:.40,pw:1.35},
 {k:'notebook',tw:.70,hh:.38,at:[-.25,1.0,.84],span:.90,yaw:-7,el:52,side:1,from:[-1.5,3.7,3.0],to:[-.24,1.0,.84],r:.45,dim:.72,pw:1.28},
 {k:'calendar',tw:.78,hh:1.02,at:[1.30,1.92,.08],span:1.22,yaw:9,el:3,side:-1,from:[-.1,4.1,3.9],to:[1.30,1.90,.06],r:.60,dim:.72,pw:1.28},
 {k:'slip',tw:1.30,hh:.72,at:[2.47,1.15,.34],span:1.24,yaw:-9,el:8,side:1,from:[1.0,3.9,3.7],to:[2.46,1.13,.34],r:.70,dim:.72,pw:1.28},
 {k:'paper',tw:.56,hh:.40,at:[.37,.985,.66],span:.72,yaw:-9,el:56,side:-1,from:[-.9,3.8,2.9],to:[.37,.985,.66],r:.34,dim:.72,pw:1.28},
 {k:'laptop',tw:.80,hh:.58,at:[-1.05,1.17,.44],span:.84,yaw:-6,el:14,side:1,from:[.35,3.9,3.6],to:[-1.05,1.16,.44],r:.50,dim:.72,pw:1.15},
 {k:'board',at:[-.62,2.28,.05],span:2.86,yaw:0,el:4,side:0,day:1,from:[-2.7,4.4,4.5],to:[-.62,2.30,.04],r:1.62,dim:0,pw:0}
];
const mix27=(a,b,t)=>a+(b-a)*t;
const sst27=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
/* bật ra có nhún nhẹ: 0, vượt 1 một chút, rồi về 1 */
const pop27u=(t,a,d)=>{const u=(t-a)/(d||.42);if(u<=0)return 0;if(u>=1)return 1;return 1-Math.pow(2,-9*u)*Math.cos(u*8.4);};
const cvs27=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
const rr27=(x,a,b,w,h,r,f)=>{x.beginPath();x.roundRect(a,b,w,h,r);if(f){x.fillStyle=f;x.fill();}};
/* phấn: nhiễu hạt ăn mòn nét chữ */
let grain27=null;
function chalk27(x,w,h,k){
  if(!grain27){const c=grain27=cvs27(256,256),g=c.getContext('2d'),d=g.createImageData(256,256);let s=7;for(let i=0;i<65536;i++){s=(s*16807)%2147483647;const v=s/2147483647;d.data[i*4+3]=v>.83?140+(v-.83)*600:v>.5?34:0;}g.putImageData(d,0,0);}
  x.save();x.globalCompositeOperation='destination-out';x.globalAlpha=k;x.scale(1.9,1.9);x.fillStyle=x.createPattern(grain27,'repeat');x.fillRect(0,0,w,h);x.restore();
}
/* nét gạch tay, vẽ dần theo p (0..1) */
function stroke27(x,pts,p,w,c){
  if(p<=0)return;const L=[0];for(let i=1;i<pts.length;i++)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));const T=L[L.length-1]*Math.min(1,p);
  x.strokeStyle=c;x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(pts[0][0],pts[0][1]);
  for(let i=1;i<pts.length;i++){if(L[i]<=T){x.lineTo(pts[i][0],pts[i][1]);continue;}const u=(T-L[i-1])/(L[i]-L[i-1]);if(u>0)x.lineTo(mix27(pts[i-1][0],pts[i][0],u),mix27(pts[i-1][1],pts[i][1],u));break;}x.stroke();
}
/* đường cong mềm qua các điểm */
const curve27=(p,n)=>{const o=[];for(let i=0;i<p.length-1;i++){const a=p[Math.max(i-1,0)],b=p[i],c=p[i+1],d=p[Math.min(i+2,p.length-1)];for(let k=0;k<n;k++){const t=k/n,f=j=>.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t*t*t);o.push([f(0),f(1)]);}}o.push(p[p.length-1]);return o;};
/* một dòng chữ co vừa bề ngang; cỡ chữ tự chọn đã nằm trong x.font sau khi gọi */
const say27=(x,t,px,py,max,size,wt,fam,min)=>{x.fillText(fitText27(x,t,max,size,wt,fam,min),px,py);};

/* ---------- câu viết phấn trên bảng: vẽ sẵn từng dòng, rồi hé dần theo tay viết ---------- */
const Chalk27={
  key:'',rows:[],bg:null,
  build(kind){
    const tall=Show27.tall,k=[kind,LANG,tall,kind==='gate'?Show27.title:'',fontV27].join();if(k===this.key)return;this.old=this.key&&this.key.split(',')[0]!==kind?this.rows:null;this.key=k;
    const w=2096,h=1136,T=L27(),src=(kind==='gate'?[Show27.title]:T[kind]).map(l=>l.split('*').map((t,i)=>({t:t,hi:i%2===1})).filter(q=>q.t)),mx=cvs27(8,8).getContext('2d'),ft=n=>'700 '+n+'px '+HAND27,wid=n=>{mx.font=ft(n);return src.map(l=>l.reduce((a,q)=>a+mx.measureText(q.t).width,0));};
    let s=kind==='hero'?264:kind==='gate'?218:232;while(Math.max(...wid(s))>w-230&&s>96)s-=4;
    const ws=wid(s),lh=s*1.22,sub=kind==='hero'&&!tall,y0=(tall?(h-lh*src.length)/2-s*.10:sub?52:kind==='gate'?58:84)+s*.95;this.rows=[];
    src.forEach((l,i)=>{const c=cvs27(w,h),x=c.getContext('2d'),y=y0+i*lh;let px=(w-ws[i])/2;x.font=ft(s);l.forEach(q=>{x.fillStyle=q.hi?'#FFD84D':'#F8FAF4';x.fillText(q.t,px,y);q.x=px;q.w=x.measureText(q.t).width;px+=q.w;});
      chalk27(x,w,h,.62);this.rows.push({c:c,x:(w-ws[i])/2-14,w:ws[i]+28,y:y-s*.36,d:.30+ws[i]/2300*.95});
      const hi=l.find(q=>q.hi);if(hi){const u=cvs27(w,h),z=u.getContext('2d');stroke27(z,curve27([[hi.x-6,y+s*.30],[hi.x+hi.w*.35,y+s*.255],[hi.x+hi.w*.7,y+s*.30],[hi.x+hi.w+10,y+s*.245]],12),1,s*.055,'#FFD84D');chalk27(z,w,h,.6);this.rows.push({c:u,x:hi.x-24,w:hi.w+52,y:y+s*.28,d:.34});}});
    if(sub){const c=cvs27(w,h),x=c.getContext('2d');x.textAlign='center';x.fillStyle='rgba(240,247,242,.94)';T.sub.forEach((t,i)=>say27(x,t,w/2,y0+lh*(src.length-1)+s*.30+118+i*84,w-300,62,600,HAND27,40));chalk27(x,w,h,.45);this.rows.push({c:c,x:0,w:w,y:0,d:.55,fade:1});}
    /* góc bảng còn sót bài giảng hôm trước; câu kết thì bảng đã lau sạch */
    const c=cvs27(w,h),x=c.getContext('2d'),cl='#EAF4EC',sn=[];for(let i=0;i<9;i++){x.save();x.translate(160+i*230,170+((i*97)%5)*180);x.rotate(-.35);x.scale(1,.24);const g=x.createRadialGradient(0,0,30,0,0,420);g.addColorStop(0,'rgba(255,255,255,.040)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.beginPath();x.arc(0,0,420,0,7);x.fill();x.restore();}
    if(tall||kind==='end'){this.bg=c;return;}
    x.globalAlpha=.34;stroke27(x,[[96,1010],[96,820],[330,1010],[96,1010]],1,7,cl);stroke27(x,[[96,980],[126,980],[126,1010]],1,5,cl);x.fillStyle=cl;x.font='600 44px '+HAND27;x.fillText('a',52,930);x.fillText('b',196,1066);x.fillText('c',226,892);x.fillText('a² + b² = c²',96,780);
    for(let i=0;i<=60;i++)sn.push([1740+i*4.6,935-Math.sin(i/60*Math.PI*3)*62]);stroke27(x,[[1716,1030],[1716,830]],1,6,cl);stroke27(x,[[1690,935],[2040,935]],1,6,cl);stroke27(x,sn,1,7,'#FFE07A');x.fillText('y = sin x',1790,800);x.globalAlpha=1;chalk27(x,w,h,.6);this.bg=c;
  },
  /* t: số giây từ lúc phấn chạm bảng. Trả về vị trí đầu phấn (để rơi bụi) và còn viết hay đã xong */
  draw(S,F,D,kind,t){
    this.build(kind);const x=F.canvas('ld-board',2096,1136);x.drawImage(this.bg,0,0);let a=0,tip=null,run=false;
    /* bảng còn câu cũ: lau từ trái sang phải trước khi viết câu mới */
    if(this.old&&t<90){if(t<.62){const e=sst27(0,.58,t)*2300-60;x.save();x.beginPath();x.moveTo(e+50,0);x.lineTo(2096,0);x.lineTo(2096,1136);x.lineTo(e-50,1136);x.clip();this.old.forEach(r=>x.drawImage(r.c,0,0));x.restore();x.save();x.globalAlpha=.10*(1-sst27(.4,.62,t));x.fillStyle='#fff';x.fillRect(e-420,0,430,1136);x.restore();F.put('board',0,D.board,'ld-board');return {tip:null,run:true};}t-=.62;}
    this.rows.forEach(r=>{const u=(t-a)/r.d;a+=r.d+.10;if(u<=0){run=true;return;}if(u>=1){x.drawImage(r.c,0,0);return;}run=true;
      if(r.fade){x.globalAlpha=sst27(0,1,u);x.drawImage(r.c,0,0);x.globalAlpha=1;return;}
      const px=r.x+r.w*(u*u*(3-2*u)*.35+u*.65);x.save();x.beginPath();x.moveTo(r.x-60,0);x.lineTo(px+34,0);x.lineTo(px-34,1136);x.lineTo(r.x-60,1136);x.clip();x.drawImage(r.c,0,0);x.restore();tip=[px/2096,(r.y+Math.sin(t*31)*46)/1136];});
    F.put('board',0,D.board,'ld-board');return {tip:tip,run:run};
  }
};

/* ---------- nội dung diễn trên từng món ----------
   Mỗi hàm đọc số giây kể từ lúc đèn rọi tới món đó (Show27.T), vẽ đúng khung hình của thời điểm ấy,
   và trả về true nếu còn đang diễn. */
const SCENE27={
 board(S,F,D){return Chalk27.draw(S,F,D,Show27.kind,Show27.T.board).run;},

 /* sổ điểm danh: cây bút đi từng dòng ở cột hôm nay */
 notebook(S,F,D){
  const t=Show27.T.notebook,L=L27(),w=1440,h=960,x=F.canvas('ld-note',w,h),ink='#262D55',Y=i=>286+i*118,cx=i=>842+i*156,st=[0,0,1,0,2],B=demo27(),dn=B.c.days.map(v=>tTxt(DAYS.find(d=>d.v===v).l)).join(', ');x.textAlign='left';
  rr27(x,cx(3)-74,34,148,Y(4)+26,30,'#FFE48F');
  x.strokeStyle='rgba(74,108,214,.26)';x.lineWidth=2.5;for(let i=0;i<6;i++){const y=Y(i)-88;x.beginPath();x.moveTo(40,y);x.lineTo(690,y);x.moveTo(752,y);x.lineTo(1404,y);x.stroke();}
  x.fillStyle=ink;say27(x,L.cls[B.c.name]||B.c.name,46,104,600,70,700,HAND27);x.fillStyle='#69729A';say27(x,dn+', '+B.c.start,48,162,600,42,500,HAND27);
  x.textAlign='center';B.past.map(q=>q.iso).concat(B.day).forEach((n,i)=>{x.fillStyle=i===3?'#5A3E00':'#69729A';x.font=(i===3?700:600)+' 38px '+HAND27;x.fillText(fmtDShort(n),cx(i),150);});x.fillStyle='#5A3E00';say27(x,L.today,cx(3),96,140,34,700,HAND27,22);
  const tick=(px,py,k,p,c,lw)=>stroke27(x,[[px-26*k,py],[px-6*k,py+20*k],[px+32*k,py-26*k]],p,lw,c);
  B.stu.forEach((q,i)=>{const n=q.name,y=Y(i),im=avImg27(q.av);x.fillStyle='#FFF1D6';x.beginPath();x.arc(88,y-26,43,0,7);x.fill();if(im)x.drawImage(im,48,y-66,80,80);x.fillStyle=ink;x.textAlign='left';say27(x,n,156,y-6,520,56,600,HAND27);
   for(let k=0;k<3;k++){const v=B.past[k].st[i];if(v==='present'||v==='late')tick(cx(k),y-28,.8,1,v==='late'?'#E9B44A':'#A9C8BA',8);else stroke27(x,[[cx(k)-17,y-28],[cx(k)+17,y-28]],1,8,v==='excused'?'#9DB8F2':'#EDA79B');}
   const p=(t-.70-i*.46)/.26;if(p<=0)return;if(st[i]===0){tick(cx(3),y-28,1.12,p,'#12935F',13);return;}
   const s=pop27u(t,.70+i*.46,.34),c=st[i]===1?['#E8720C',L.late]:['#2F6BFF',L.exc];x.save();x.translate(cx(3),y-28);x.scale(s,s);rr27(x,-66,-32,132,64,24,c[0]);x.fillStyle='#FFFFFF';x.textAlign='center';say27(x,c[1],0,13,112,38,700,HAND27,24);x.restore();});
  const e=sst27(3.0,3.35,t);if(e>0){x.globalAlpha=e;x.fillStyle='#4A5378';x.textAlign='left';say27(x,L.sum,46,Y(4)+88,640,42,600,HAND27,28);
   const s=pop27u(t,3.10,.36);x.save();x.translate(980,Y(4)+76);x.rotate(-.09);x.scale(2-s,2-s);x.globalAlpha=Math.min(1,s*1.4);x.strokeStyle='#12935F';x.lineWidth=7;rr27(x,-128,-44,256,88,22);x.stroke();x.fillStyle='#12935F';x.textAlign='center';say27(x,L.saved,0,18,220,52,700,HAND27,30);x.restore();x.globalAlpha=1;}
  F.put('notebook',0,D.notebook,'ld-note');
  /* cây bút bám theo nét đang viết, nhấc lên khi sang dòng */
  const i=Math.max(0,Math.min(4,Math.floor((t-.70)/.46))),u=Math.max(0,Math.min(1,(t-.70-i*.46)/.26)),v=sst27(.26,.46,t-.70-i*.46),k=sst27(.12,.66,t)*(1-sst27(3.0,3.5,t)),q=[cx(3)-20+u*50,mix27(Y(i)-28+Math.sin(u*Math.PI)*16,Y(Math.min(4,i+1))-28,v)];
  if(k>0){const f=D.notebook,a=q[0]/w,b=1-q[1]/h,p=[0,1,2].map(j=>f[0][j]+f[1][j]*a+f[2][j]*b);p[1]+=.004+.030*Math.sin(v*Math.PI);S.pose=S.pose||{};S.pose.pencil=pen27(S,p,k);}else if(S.pose)delete S.pose.pencil;
  return t<3.6;},

 /* lịch bloc: bóc từng tờ cho tới hôm nay, rồi dán nhãn ca dạy */
 calendar(S,F,D){
  const t=Show27.T.calendar,L=L27(),w=1000,h=1150,x=F.canvas('ld-cal',w,h),to=+todayStr().slice(8),n=t>0&&t<1.45?Math.max(1,Math.round(1+(to-1)*(1-Math.pow(1-Math.max(0,Math.min(1,(t-.25)/1.1)),2.2)))):to,iso=todayStr().slice(0,8)+pad(n),dw=dowOf(iso),l=lunarParts27(iso),dn=dw===0?'Chủ nhật':DAYS.find(d=>d.v===dw).l;x.textAlign='center';
  if(t>0&&t<90&&n!==Show27.leaf){if(Show27.leaf>0&&n>Show27.leaf&&(n===to||n-Show27.lf>=Math.max(4,to/2.4))){Show27.lf=n;Room27.act('calendar',true);S.bits.push({x:1.30,y:1.80,z:.17,vx:-.55-Math.random()*.5,vy:.55,vz:.62,a:0,b:0,va:1.0+Math.random()*.6,vb:2.2,s:.25,r:1.15,c:[1.75,1.70,1.58],k:0,f:1.5,g:3.4});}Show27.leaf=n;}
  x.fillStyle=dw===0?'#DE3B2A':'#17614B';say27(x,tTxt('Tháng '+(+iso.slice(5,7))+' · '+iso.slice(0,4)),w/2,116,w-120,66,650,SANS27);x.font='780 430px '+SANS27;x.fillText(String(+iso.slice(8)),w/2,488);
  x.fillStyle='#3D4568';say27(x,tTxt(dn)+(l&&LANG==='vi'?', '+l.day+' tháng '+LMON27[l.month-1]+' âm lịch':''),w/2,584,w-90,50,600,SANS27,34);
  const Q=demo27().cls,m=Q.length,rh=m>2?124:176,gap=m>2?14:32,fs=m>2?.80:1;Q.forEach((q,i)=>{const s=pop27u(t,1.55+i*.28,.46),bg=c27(q.color)[0],dark=bg==='#FFB41F';if(s<=0)return;x.save();x.translate(w/2,864+(i-(m-1)/2)*(rh+gap));x.rotate(i%2?.012:-.014);x.scale(s,s);x.shadowColor='rgba(40,30,60,.30)';x.shadowBlur=22;x.shadowOffsetY=12;rr27(x,-440,-rh/2,880,rh,rh*.26,bg==='#10B585'?'#0FA873':bg==='#FF4B3E'?'#F0463A':bg);x.shadowColor='transparent';x.fillStyle=dark?'#3A2500':'#FFFFFF';x.textAlign='left';x.font='760 '+Math.round(78*fs)+'px '+SANS27;x.fillText(q.start,-396,28*fs);say27(x,L.cls[q.name]||q.name,-160,21*fs,580,Math.round(58*fs),640,SANS27,34);x.restore();});
  F.put('calendar',0,D.calendar,'ld-cal');return t<2.6;},

 /* phiếu học phí: in từng dòng, số tiền chạy, đồng xu nhảy, dấu đóng xuống */
 slip(S,F,D){
  const t=Show27.T.slip,L=L27(),B=demo27().bill,w=1020,h=1365,x=F.canvas('ld-slip',w,h),ink='#1B2140',T0=2.05;x.textAlign='left';rr27(x,0,0,w,250,0,'#FFC531');x.fillStyle='#2B1A00';say27(x,L.slip,60,142,w-120,98,780,SANS27);x.fillStyle='#6A4700';say27(x,(q=>q[0].toUpperCase()+q.slice(1))(tTxt(monthLabel(curMonth()))),62,208,w-120,48,600,SANS27);
  [B.name,L.n(B.n),fmtM(B.rate)].map((v,i)=>[L.rows[i],v]).forEach((q,i)=>{const e=sst27(.25+i*.16,.55+i*.16,t),y=352+i*92;if(e<=0)return;x.globalAlpha=e;x.fillStyle='#68708F';x.textAlign='left';x.font='560 50px '+SANS27;x.fillText(q[0],60+(1-e)*40,y);x.fillStyle=ink;x.textAlign='right';x.font='700 54px '+SANS27;x.fillText(q[1],w-60,y);x.globalAlpha=1;});x.textAlign='left';
  rr27(x,44,592,w-88,262,44,'#FFF0BD');x.fillStyle='#7A5A10';x.font='620 48px '+SANS27;x.fillText(L.total,88,668);const v=Math.round(B.sum*(1-Math.pow(1-sst27(.55,1.45,t),2))/1000)*1000;x.fillStyle='#2B1A00';fitText27(x,fmtM(B.sum),w-180,128,800,SANS27);x.fillText(fmtM(v),84,806);
  /* mã QR chỉ để minh hoạ */
  const qx=60,qy=910,m=15.2,N=25,fd=(a,b)=>{rr27(x,qx+a*m,qy+b*m,7*m,7*m,18,ink);rr27(x,qx+(a+1)*m,qy+(b+1)*m,5*m,5*m,12,'#fff');rr27(x,qx+(a+2)*m,qy+(b+2)*m,3*m,3*m,8,ink);},qe=sst27(.8,1.3,t);
  x.save();x.beginPath();x.rect(0,qy-10,w,(N*m+20)*qe);x.clip();x.fillStyle=ink;for(let a=0;a<N;a++)for(let b=0;b<N;b++){if((a<8&&b<8)||(a>16&&b<8)||(a<8&&b>16))continue;const r=Math.sin(a*12.9898+b*78.233)*43758.5453;if(r-Math.floor(r)>.53){x.beginPath();x.roundRect(qx+a*m+.8,qy+b*m+.8,m-1.6,m-1.6,4.5);x.fill();}}fd(0,0);fd(18,0);fd(0,18);x.restore();
  x.globalAlpha=qe;x.fillStyle='#4A5378';L.scan.forEach((s,i)=>say27(x,s,500,1130+i*66,w-560,50,620,SANS27,30));x.globalAlpha=1;
  const s=(t-T0)/.16;if(s>0){const k=s<1?2.1-1.1*s*s:1+.05*Math.exp(-(t-T0-.16)*14);x.save();x.translate(w*.66,955);x.rotate(-.17);x.scale(k,k);x.globalAlpha=Math.min(1,s*1.3);rr27(x,-250,-88,500,176,34,'rgba(255,240,236,.95)');x.strokeStyle='#DB2B1B';x.lineWidth=17;x.stroke();x.fillStyle='#DB2B1B';x.textAlign='center';x.textBaseline='middle';say27(x,L.paid,0,6,430,112,820,SANS27,60);x.restore();x.textBaseline='alphabetic';}
  if(t<90){if(t>1.20&&!Show27.once.coin){Show27.once.coin=1;Room27.act('piggy',true);}
   if(t>T0+.12&&!Show27.once.stamp){Show27.once.stamp=1;Room27.act('slip',true);for(let i=0;i<34;i++){const a=Math.random()*6.283,u=.5+Math.random()*1.3;S.bits.push({x:2.76,y:1.10,z:.44,vx:Math.cos(a)*u,vy:.5+Math.sin(a)*u,vz:.4+Math.random()*.5,a:a,b:0,va:4,vb:6,s:.009+Math.random()*.010,r:1,c:[1.2,.80,.20],k:5,f:2.6});}}}
  F.put('slip',0,D.slip,'ld-slip');return t<2.8;},

 /* bài kiểm tra: đường điểm vẽ bằng bút đỏ trên giấy ô li */
 paper(S,F,D){
  const t=Show27.T.paper,L=L27(),w=1080,h=1512,x=F.canvas('ld-paper',w,h),red='#E5301F',X=i=>170+i*186,Yv=v=>1246-(v-6)*224,B=demo27(),vs=B.marks,N=vs.length-1,pt=vs.map((v,i)=>[X(i),Yv(v)]);
  x.lineWidth=2;for(let i=1;i<18;i++){x.strokeStyle='rgba(86,120,220,.30)';x.beginPath();x.moveTo(i*60,430);x.lineTo(i*60,1330);x.stroke();}for(let i=0;i<=15;i++){x.strokeStyle=i%2?'rgba(86,120,220,.26)':'rgba(86,120,220,.46)';x.beginPath();x.moveTo(40,430+i*60);x.lineTo(w-40,430+i*60);x.stroke();}
  x.textAlign='left';x.fillStyle='#262D55';say27(x,B.stu[0].name,64,142,560,84,700,HAND27);x.fillStyle='#5F6890';say27(x,L.test,66,224,560,56,500,HAND27);
  stroke27(x,curve27(pt,14),sst27(.35,1.65,t),17,red);pt.forEach((q,i)=>{const s=pop27u(t,.35+[0,.40,.62,.84,1.18][i],.34);if(s<=0)return;x.save();x.translate(q[0],q[1]);x.scale(s,s);x.fillStyle='#FFFDF8';x.beginPath();x.arc(0,0,25,0,7);x.fill();x.strokeStyle=red;x.lineWidth=11;x.stroke();if(i<N){x.fillStyle='#262D55';x.textAlign='center';x.font='700 58px '+HAND27;x.fillText(LANG==='vi'?String(vs[i]).replace('.',','):String(vs[i]),0,-52);}x.restore();});
  const s=pop27u(t,1.70,.5);if(s>0){x.save();x.translate(850,170);x.rotate(-.10);x.fillStyle=red;x.textAlign='center';x.globalAlpha=Math.min(1,s*1.5);x.scale(s,s);x.font='700 210px '+HAND27;x.fillText(String(vs[N]).replace('.',LANG==='en'?'.':','),0,74);x.restore();const c=[];for(let i=0;i<=40;i++){const a=-1.1+i/40*6.75;c.push([850+Math.cos(a)*(158+i*.35),160+Math.sin(a)*(132+i*.25)]);}stroke27(x,c,(t-1.85)/.42,15,red);}
  const e=(t-2.25)/.8;if(e>0){x.save();x.beginPath();x.rect(0,1336,Math.min(1,e)*w,176);x.clip();x.fillStyle=red;x.textAlign='left';x.translate(66,1442);x.rotate(-.02);say27(x,L.note,0,0,w-130,66,600,HAND27,40);x.restore();}
  F.put('paper',0,D.paper,'ld-paper');return t<3.2;},

 /* máy tính: nói một câu, trợ lý hỏi lại, bấm đồng ý, ghi vào sổ */
 laptop(S,F,D){
  const t=Show27.T.laptop,L=L27(),w=1488,h=924,x=F.canvas('ld-lap',w,h),g=x.createLinearGradient(0,0,w,h);g.addColorStop(0,'#1F2C9E');g.addColorStop(.5,'#5140D6');g.addColorStop(1,'#B04FCB');x.fillStyle=g;x.fillRect(0,0,w,h);
  const f=(s,z,wt)=>{x.font=(wt||600)+' '+z+'px '+SANS27;return x.measureText(s).width;};x.textAlign='left';
  /* câu nói hiện dần theo giọng, sóng âm nhấp nhô */
  const m=L.me.slice(0,Math.floor(sst27(.25,1.25,t)*L.me.length+.001)),mw=f(L.me,62);if(t>.1){const s=pop27u(t,.1,.4),bw=mw+250;x.save();x.translate(w-60,70);x.scale(s,s);x.translate(-bw,0);rr27(x,0,0,bw,132,62,'rgba(255,255,255,.20)');for(let i=0;i<5;i++){const a=mix27(.35+.65*Math.abs(Math.sin(t*9+i*1.3)),[.42,.82,.56,1,.46][i],sst27(1.2,1.5,t));rr27(x,50+i*22,66-34*a,12,68*a,6,'#FFD84D');}f(m,62);x.fillStyle='#FFFFFF';x.fillText(m,190,88);x.restore();}
  if(t>1.45&&t<2.0){rr27(x,60,250,210,120,58,'#FFFFFF');for(let i=0;i<3;i++){x.fillStyle='#8A90B8';x.beginPath();x.arc(120+i*46,310-10*Math.max(0,Math.sin(t*11-i*.9)),13,0,7);x.fill();}}
  const s=pop27u(t,2.0,.44);if(s>0){const bw=Math.max(...L.ai.map(q=>f(q,62)),620)+120;x.save();x.translate(60,250);x.scale(s,s);rr27(x,0,0,bw,392,60,'#FFFFFF');x.fillStyle='#1F2650';L.ai.forEach((q,i)=>{f(q,62);x.fillText(q,56,96+i*78);});
   const b=t>3.05&&t<3.2?.94:1,ok=sst27(3.15,3.35,t);x.save();x.translate(221,296);x.scale(b,b);rr27(x,-165,-50,330,100,36,ok>.5?'#0FA873':'#FFC531');x.fillStyle=ok>.5?'#FFFFFF':'#2B1A00';x.textAlign='center';f(L.yes,50,700);x.fillText(L.yes,0,18);x.restore();x.save();x.globalAlpha*=1-ok;rr27(x,416,246,270,100,36,'#E6EBFA');x.fillStyle='#39406A';x.textAlign='center';f(L.no,50,650);x.fillText(L.no,551,314);x.restore();x.restore();}
  const e=pop27u(t,3.35,.46);if(e>0){x.save();x.translate(60,694);x.scale(e,e);rr27(x,0,0,f(L.done,62,700)+230,136,62,'#B7F5D6');x.fillStyle='#0FA873';x.beginPath();x.arc(76,68,38,0,7);x.fill();stroke27(x,[[58,68],[72,82],[96,54]],(t-3.5)/.22,10,'#FFFFFF');x.fillStyle='#04452F';f(L.done,62,700);x.fillText(L.done,140,90);x.restore();}
  F.put('laptoplid',0,D.laptoplid,'ld-lap',{alb:.35,em:.80});if(!S.dec.laptop)Paint27.laptop(S,F,D,S.data);return t<4.3;}
};
/* tư thế cây bút: đầu bút chạm điểm p, thân nghiêng như người thuận tay phải đang viết; k = 0 nằm yên, 1 đang viết */
function pen27(S,p,k){
  const q=S.parts.pencil;if(!q)return null;const pv=q.pv,tip=[.041,.992,1.110],d0=[.407,0,-.914],l0=Math.hypot(.50,.74,.45),d1=[.50/l0,.74/l0,.45/l0],cr=[d0[1]*d1[2]-d0[2]*d1[1],d0[2]*d1[0]-d0[0]*d1[2],d0[0]*d1[1]-d0[1]*d1[0]],l=Math.hypot(cr[0],cr[1],cr[2]),ax=cr.map(v=>v/l),an=Math.acos(d0[0]*d1[0]+d0[1]*d1[1]+d0[2]*d1[2])*k;
  const v=tip.map((a,i)=>a-pv[i]),c=Math.cos(an),s=Math.sin(an),dt=ax[0]*v[0]+ax[1]*v[1]+ax[2]*v[2],xv=[ax[1]*v[2]-ax[2]*v[1],ax[2]*v[0]-ax[0]*v[2],ax[0]*v[1]-ax[1]*v[0]],r=v.map((a,i)=>a*c+xv[i]*s+ax[i]*dt*(1-c)),g=tip.map((a,i)=>mix27(a,p[i],k)+(i===1?.10*Math.sin(k*Math.PI):0));
  return {ax:ax,an:an,x:g[0]-pv[0]-r[0],y:g[1]-pv[1]-r[1],z:g[2]-pv[2]-r[2]};
}

/* ---------- đạo diễn ---------- */
const Show27={
  T:{},once:{},leaf:-1,kind:'hero',cur:-1,i:0,e:0,tall:false,in:-1,w0:0,wt:0,fv:0,dirty:true,out:0,busy:0,lp:0,drawn:'',
  L(){return document.getElementById('landing');},
  /* phòng 3D, đồ trang trí của dịp lễ và phông phấn đã vào chỗ chưa; mạng quá chậm thì chờ tối đa 3,5 giây */
  ready(){const t=performance.now();if(!this.w0)this.w0=t;return t-this.w0>3500||(festIn27()&&fontOk27());},
  top(s){return s.getBoundingClientRect().top+scrollY;},
  /* từ vị trí cuộn suy ra đang ở giữa chặng nào */
  scroll(){
    const L=this.L();if(!ldOn27||!L||L.style.display==='none')return;const vh=innerHeight,y=scrollY,sec=$$27('.ld-s',L),P=sec.map(s=>{const t=this.top(s);return [t,t+s.offsetHeight-vh];}),N=STOP27.length;P[0][0]=-1e6;
    let i=0;while(i<P.length-1&&y>=P[i+1][0])i++;let e=0;if(i<P.length-1&&y>P[i][1])e=sst27(.10,.90,(y-P[i][1])/Math.max(1,P[i+1][0]-P[i][1]));this.i=i;this.e=e;
    const on=e>.52?i+1:i;if(on!==this.cur){const first=this.cur<0,was=first?'':STOP27[this.cur].k;this.cur=on;const q=STOP27[on];if(was&&was!==q.k){this.T[was]=99;this.settle=was;}if(q.k==='board')this.kind=q.day?'end':'hero';if(!(first&&this.in>=0)){this.T[q.k]=0;this.once={};this.leaf=0;this.lf=0;this.drawn='';}
      $$27('.ld-nav button',L).forEach(b=>b.classList.toggle('on',+b.dataset.go===on));L.dataset.side=q.side;this.veil();L.classList.toggle('mid',on>0&&on<N-1);bar27();}
    sec.forEach((s,k)=>s.classList.toggle('on',y>P[k][0]-vh*.42&&y<P[k][1]+vh*.34));$27('.ld-top',L).classList.toggle('solid',y>vh*.5);L.classList.toggle('moved',y>vh*.06);L.classList.toggle('day',i+e>N-1.45);this.dirty=true;
  },
  /* màn hình dọc: đo chỗ trống thật giữa thanh trên cùng và khối chữ của từng chặng, món đồ nằm lọt vào đó */
  gaps(){
    const S=Room27.S,L=this.L(),now=performance.now(),k=S.W+'x'+S.H+LANG;if(this.gk===k&&now-this.gt<700)return this.gp;this.gk=k;this.gt=now;const H=Math.max(1,S.H),a=$27('.ld-top',L).getBoundingClientRect().bottom/H+.022;
    this.gp=$$27('.ld-s',L).map(s=>{const c=$27('.ld-c',s);return c?[a,(c.getBoundingClientRect().top-c.parentNode.getBoundingClientRect().top)/H-.03]:null;});this.veil();return this.gp;
  },
  /* màn tối bắt đầu ngay trên khối chữ của chặng đang xem */
  veil(){const g=this.gp&&this.gp[this.cur];if(g)this.L().style.setProperty(STOP27[this.cur].side>0?'--va':'--vb',((.97-g[1])*100).toFixed(1)+'%');},
  /* khung hình của một chặng; màn hình dọc thì món đồ nằm nửa trên, chữ nằm nửa dưới */
  frame(f){
    const S=Room27.S,a=S.W&&S.H?S.W/S.H:innerWidth/innerHeight,w=this.tall=a<.95,D=Math.PI/180,fov=21*D,yw=f.yaw*D,el=f.el*D;
    const gp=w?(f.side?this.gaps()[STOP27.indexOf(f)]:this.gg):null,sp=f.side===0?Math.max(f.span,3.04/a,gp?1.75/Math.max(.2,gp[1]-gp[0]):0):(w?Math.max(f.span*.8,f.tw/a,f.hh/Math.max(.2,gp[1]-gp[0])):f.span*Math.max(1,1.86/a));
    const R=[Math.cos(yw),0,-Math.sin(yw)],U=[-Math.sin(yw)*Math.sin(el),Math.cos(el),-Math.cos(yw)*Math.sin(el)],h=w?0:-f.side*sp*a*(innerWidth>1180?.196:.215),v=w?(gp?(gp[0]+gp[1])/2-.5:f.day?-.02:-.115)*sp-(gp&&!f.side?.2:0):S.H<520?.055*sp:(f.day?-.02*sp:0);
    return {t:[0,1,2].map(i=>f.at[i]+R[i]*h+U[i]*v),d:sp/2/Math.tan(fov/2),yaw:yw,el:el,f:fov};
  },
  /* mỗi khung hình: máy quay, đèn, tiết mục */
  tick(S,dt){
    const L=this.L(),st=RM27(),F=Room27.F,N=STOP27.length,A=STOP27[this.i],B=STOP27[Math.min(this.i+1,N-1)],e=this.e,m=(p,q)=>p+(q-p)*e,fa=this.frame(A),fb=this.frame(B),px=S.ptr.in?S.ptr.x-.5:0,py=S.ptr.in?S.ptr.y-.5:0;let busy=this.dirty;this.dirty=false;
    /* mở màn: chỉ có dây đèn; đèn bàn chớp hai nhịp rồi sáng; đèn rọi bật; máy quay tiến vào; phấn bắt đầu viết */
    let dolly=0,lamp=.72,open=1;if(this.in>=0){this.in+=dt;const t=this.in;dolly=Math.pow(1-Math.min(1,t/3.1),3);lamp=t<.40?0:t<.47?.6:t<.56?.08:.72;open=t<1.0?0:1;busy=true;if(t>1.55)this.T.board+=dt;if(t>.45)L.classList.add('lit');if(t>5||scrollY>innerHeight*.4){this.in=-1;this.T.board=99;this.drawn='';L.classList.add('lit');}}
    S.tour={t:fa.t.map((v,k)=>m(v,fb.t[k])),d:m(fa.d,fb.d)*(1+dolly*.34)+Math.sin(Math.PI*e)*.95,yaw:m(fa.yaw,fb.yaw)+px*.075-dolly*.16,el:m(fa.el,fb.el)-py*.04+dolly*.05,f:fa.f};S.camK=dolly>0?14:6;
    /* cuối trang: đêm tua nhanh thành sáng, mọi ngọn đèn tắt. Dịp có giờ riêng (Noel) thì vẫn là đêm, cả phòng lên đèn và nến */
    const mo=FEST27&&FEST27.mood,g=STOP27[this.cur],day=sst27(N-1.70,N-1,this.i+e),D=Math.hypot(g.to[0]-g.from[0],g.to[1]-g.from[1],g.to[2]-g.from[2]);
    S.hour=mo?mo.hour:mix27(20.6,31.6,day);if(S.hour>=24)S.hour-=24;Room27.mood(mo?{dark:mix27(1,mo.dark,day),lamp:mix27(lamp,1,day)}:{dark:1-day,lamp:lamp*(1-day)});S.dim=mix27(m(A.dim,B.dim),0,day)*(1-this.out);
    S.spotG={at:g.to,from:g.from,ang:Math.atan(g.r/D),k:g.pw*open*(1-day)*(1-this.out),col:[1,.925,.78]};S.spotK=5.2;S.beamK=1+Math.sin(Math.PI*e)*.7;
    if(this.out>0){this.out=Math.min(1,this.out+dt/.34);Room27.mood(mo?{dark:mix27(1,mo.dark,this.out),lamp:1}:{dark:1-this.out,lamp:0});busy=true;}
    if(this.settle){const w=this.settle;this.settle='';try{SCENE27[w](S,F,S.meta.decal);}catch(x){}}if(S.parts.popper)S.parts.popper.show=false;
    /* tiết mục của món đang được rọi */
    const k=g.k;if(this.in<0&&(this.T[k]||0)<90)this.T[k]=st?99:(this.T[k]||0)+dt;
    const sig=k+LANG+this.kind+fontV27,now=performance.now();if((this.T[k]<90||this.drawn!==sig)&&(now-this.lp>22||st)){this.lp=now;const M=S.meta.decal;let r=false;
      try{if(k==='board'){const q=Chalk27.draw(S,F,M,this.kind,this.T.board);r=q.run;if(q.tip&&!st){const f=M.board,p=[0,1,2].map(j=>f[0][j]+f[1][j]*q.tip[0]+f[2][j]*(1-q.tip[1]));S.bits.push({x:p[0],y:p[1],z:p[2]+.02,vx:(Math.random()-.5)*.16,vy:-.10,vz:.05+Math.random()*.06,a:0,b:0,va:0,vb:0,s:.003+Math.random()*.004,r:1,c:[.95,.97,.92],k:3,f:2.2});}}else r=SCENE27[k](S,F,M);}catch(x){console.warn('tiết mục',k,x);}
      if(!r&&this.T[k]>.05){this.T[k]=99;this.drawn=sig;}busy=true;}
    if(k!=='notebook'&&S.pose)S.pose=null;
    /* nút bấm nằm đúng chỗ trống dưới câu viết trên bảng */
    const at=this.i===0?'.ld-hero':this.i+e>N-1.8?'.ld-end':'';if(at&&S.VP&&!this.tall){const q=F.project([-.62,at==='.ld-end'?1.86:1.80,.06]),b=$27(at+' .ld-act',L);if(b)b.style.transform='translate('+(q[0]*S.W).toFixed(1)+'px,'+(q[1]*S.H).toFixed(1)+'px) translate(-50%,-50%)';}
    return busy||(e>0&&e<1)||(this.T[k]<90&&this.T[k]>0);
  },
  /* cổng đăng nhập: cùng tấm bảng, cùng ngọn đèn; bảng được lau và viết tiêu đề của cổng */
  gate(g){
    const S=Room27.S,F=Room27.F,t=$27('.gate-title',g);this.title=(t?tTxt(viOf27(t)):'TEdu').replace('TEdu','*TEdu*');this.T.board=RM27()?99:0;this.drawn='';this.in=-1;this.out=0;g.classList.add('r3d');
    S.scene={board:()=>Chalk27.draw(S,F,S.meta.decal,'gate',this.T.board).run};S.pose=null;S.stg=(s,dt)=>this.gateTick(s,dt,g);
    /* tới từ trang chào mừng thì máy quay bay tiếp sang bảng; mở thẳng cổng thì đứng sẵn trước bảng ngay khung hình đầu */
    const fly=S.view==='tour'&&S.cam;this.gk='';g.style.setProperty('--gd',fly?'.5s':'.1s');if(!S.cv.isConnected){S.mood.dark=1;S.mood.lamp=.72;}Room27.mount(g,'tour');this.gateTick(S,.001,g);if(!fly){S.camG=F.goal();S.cam=JSON.parse(JSON.stringify(S.camG));}F.wake();
  },
  gateTick(S,dt,g){
    /* màn dọc: tấm bảng nằm giữa khoảng trống phía trên khối nút bấm */
    const F=Room27.F,q=STOP27[0],now=performance.now(),k=S.W+'x'+S.H+LANG;if(S.W>=S.H*.95)this.gg=null;else if(this.gk!==k||now-this.gt>500){const y=$27('.gate-card',g).getBoundingClientRect().top/S.H;this.gk=k;this.gt=now;this.gg=[.025,y-.03];g.style.setProperty('--gc',((1-y)*100+1.5).toFixed(1)+'%');}
    const f=this.frame(q),px=S.ptr.in?S.ptr.x-.5:0,py=S.ptr.in?S.ptr.y-.5:0,D=Math.hypot(q.to[0]-q.from[0],q.to[1]-q.from[1],q.to[2]-q.from[2]);if(this.out>0)this.out=Math.min(1,this.out+dt/.34);
    S.tour=Object.assign(f,{yaw:f.yaw+px*.075,el:f.el-py*.04});S.camK=5;{const mo=FEST27&&FEST27.mood;S.hour=mo?mo.hour:20.6;Room27.mood(mo?{dark:mix27(1,mo.dark,this.out),lamp:mix27(.72,1,this.out)}:{dark:1-this.out,lamp:.72*(1-this.out)});}S.dim=q.dim*(1-this.out);S.spotG={at:q.to,from:q.from,ang:Math.atan(q.r/D),k:q.pw*(1-this.out),col:[1,.925,.78]};S.beamK=1;
    let run=false;if(this.T.board<90||this.fv!==fontV27){this.fv=fontV27;if(this.T.board<90)this.T.board+=dt;run=Chalk27.draw(S,F,S.meta.decal,'gate',this.T.board).run;if(!run)this.T.board=99;}
    const c=$27('.gate-card',g);if(c&&S.VP&&!this.tall){const a=F.project([-.62,2.13,.06]),w=(F.project([.55,2.1,.06])[0]-F.project([-1.79,2.1,.06])[0])*S.W;c.style.width=Math.round(w)+'px';c.style.transform='translate('+(a[0]*S.W).toFixed(1)+'px,'+(a[1]*S.H).toFixed(1)+'px) translate(-50%,-50%)';}else if(c)c.style.width='';
    return run||this.out>0;
  },
  go(n){const s=$$27('.ld-s',this.L())[n];if(s)scrollTo({top:this.top(s)+Math.min(40,Math.max(0,(s.offsetHeight-innerHeight)/2)),behavior:RM27()?'auto':'smooth'});},
  /* rời trang chào mừng: đèn rọi tắt, phòng sáng lên, rồi vào app */
  leave(fn){const S=Room27.S;if(this.busy)return;/* chưa đăng nhập thì sang cổng đăng nhập: vẫn tấm bảng đó, khỏi bật sáng phòng */if(fn===enterApp&&cloudEnabled()&&!FB.user){fn();return;}if(RM27()||!S.ok){fn();return;}this.busy=1;this.out=.01;Room27.wake();setTimeout(()=>{this.busy=0;this.out=0;const f=()=>{fn();scrollTo(0,0);};if(document.startViewTransition)document.startViewTransition(f);else f();},300);},
  /* "thử" thì vào thẳng món vừa xem: sổ điểm danh mở sẵn đúng lớp trong cuốn sổ trên bàn */
  demo(p){this.leave(()=>{enterDemo();if(p==='att')gotoAtt(todayStr(),DB.classes[0].id);else nav(p);});},
  /* mở/đóng sân khấu */
  start(){
    const S=Room27.S,L=this.L();this.gg=null;this.gk='';demo27();S.scene=SCENE27;S.stg=(s,dt)=>Show27.tick(s,dt);this.cur=-1;this.once={};this.leaf=-1;this.drawn='';this.kind='hero';['board','notebook','calendar','slip','paper','laptop'].forEach(k=>{this.T[k]=0;});
    const first=!RM27()&&scrollY<40;this.in=first?0:-1;L.classList.add('r3d');L.classList.toggle('lit',!first);this.scroll();S.bits.length=0;S.spot=null;S.mood.dark=1;S.mood.lamp=0;Room27.mount(document.getElementById('ldCv'),'tour');this.tick(S,.001);S.camG=Room27.F.goal();S.cam=JSON.parse(JSON.stringify(S.camG));Room27.F.applyData();if(window.mo27)mo27();
  },
  stop(){const S=Room27.S;if(S.parts.popper)S.parts.popper.show=true;Object.assign(S,{hour:null,camK:7,tour:null,scene:null,stg:null,spotG:null,dim:0,pose:null});S.bits.length=0;if(S.ok)Room27.F.applyData();room27();}
};
/* Chỉ kéo màn khi mọi thứ đã vào chỗ. Trong lúc chờ, trang vẫn là tiêu đề và hai nút bấm bình thường,
   không ai phải đứng trước sân khấu tối. */
function landing27(on){
  const L=document.getElementById('landing'),S=Room27.S,W=Show27;if(!L)return;$27('.nam27',L).textContent=todayStr().slice(0,4);const was=ldOn27;ldOn27=on;clearTimeout(W.wt);
  if(!on){if(was&&S.stg)W.stop();return;}
  if(!S.ok||S.stg){W.scroll();return;}
  if(W.ready())W.start();else{W.scroll();W.wt=setTimeout(()=>{if(ldOn27)landing27(true);},80);}
}
