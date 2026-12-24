/* ================================================================
   TEdu 2027 — phần hành vi của giao diện mới.
   Nguyên tắc: KHÔNG đổi dữ liệu, KHÔNG đổi các bước thao tác.
   Chỉ bọc quanh các hàm sẵn có để thay cách trình bày và chuyển động.
   ================================================================ */
const RM27=()=>!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
const $27=(s,r)=>(r||document).querySelector(s);
const $$27=(s,r)=>Array.prototype.slice.call((r||document).querySelectorAll(s));

/* ---------- 1. MÀU LỚP: mỗi lớp một cuốn sổ, một màu; màu đó đi theo lớp ở mọi trang ----------
   Dữ liệu vẫn giữ mã màu cũ; ở đây chỉ đổi cách hiển thị. */
const C27={
  '#2f5d50':['#10B585','#CDF35C'], '#33506b':['#2E7BFF','#8FE6FF'], '#9a3b2e':['#FF4B3E','#FFC3B0'], '#c8922a':['#FFB41F','#FFF3B8'],
  '#3e7c7b':['#0BB3CC','#C9FBE4'], '#6b8e23':['#7CC41C','#FFF17A'], '#8c5a3a':['#8B68FF','#FFA9DE'], '#b4552d':['#FF7F2A','#FFE0A8'],
  '#93392c':['#F0483A','#FFC3B0'], '#7a6f5c':['#7C869A','#DDE3EE']
};
function c27(hex){
  const k=String(hex||'').toLowerCase(); if(C27[k])return C27[k];
  const m=/^#([0-9a-f]{6})$/.exec(k); if(!m)return ['#7C869A','#DDE3EE'];
  const n=parseInt(m[1],16), l=v=>Math.round(v+(255-v)*.62);
  return [k,'#'+[n>>16&255,n>>8&255,n&255].map(l).map(v=>v.toString(16).padStart(2,'0')).join('')];
}
/* ---------- 2. LÀM ĐẸP PHẦN HTML SẴN CÓ ngay khi nó vừa được vẽ ra ---------- */
const CAPS27={'LẬP PHIẾU & IN':'Lập phiếu & in','CHÚ GIẢI Ô BUỔI:':'Chú giải ô buổi:'};
function hexIn27(el){
  const s=el.getAttribute('style')||''; const m=s.match(/#([0-9a-f]{6})/i);
  if(m)return '#'+m[1].toLowerCase();
  if(/--amb/.test(s))return '~#F6A40C'; if(/--rust|--red/.test(s))return '~#F04A3A'; if(/--grn/.test(s))return '~#0FA573';
  return '';
}
/* biểu tượng 3D: cùng một món đồ luôn mang cùng một nghĩa ở mọi nơi trong app */
const ICO27={dash:'house',ai:'laptop',students:'cork',classes:'books',tkb:'calendar',att:'notebook',fees:'piggy',scores:'paper',lessons:'binders',contact:'phone',settings:'gear',guide:'bulb',admin:'shield'};
const H3I27=[[/^Ca học hôm nay/,'calendar'],[/^(Chưa thu tiền|Thanh toán|Báo cáo thu nhập)/,'piggy'],[/^Buổi chờ dạy bù|^Buổi dạy bù/,'clock'],[/^Điểm kiểm tra/,'paper'],[/^(Buổi dạy|Lịch sử điểm danh|Điểm danh)/,'notebook'],[/^(Thống kê chuyên cần|Học sinh)/,'cork'],[/^(Thư viện tài liệu|Dữ liệu|Nhật ký|Giáo án)/,'binders'],[/^(Danh sách ca học|Tổng kết lớp|Sổ lớp)/,'books'],[/^(Thông tin chung|Cài đặt)/,'gear'],[/^Trợ lý AI/,'laptop'],[/^(Thời khoá biểu|[Tt]háng )/,'calendar'],[/^Học phí/,'piggy'],[/^Liên lạc/,'phone'],[/^Bắt đầu/,'house'],[/^Dành cho quản trị/,'shield'],[/^(Giáo viên|Tài khoản)/,'cork'],[/^(Kiểm soát|Hệ thống|Cấu hình)/,'gear']];
/* chữ gốc tiếng Việt của một phần tử, kể cả khi đang hiện tiếng Anh hay tiếng Hàn */
const viOf27=el=>{let s='';const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);while(w.nextNode()){const n=w.currentNode;s+=n.__vi!==undefined?n.__vi:n.nodeValue;}return s.trim();};
/* màu của từng món đồ: thẻ, hộp thoại, ô số liệu nói về món nào thì mang màu món đó */
const TONE_27={calendar:'#FF7A5C',piggy:'#FF7FA8',clock:'#A48BFF',paper:'#FFC02E',notebook:'#2FC48C',cork:'#FF9E4A',binders:'#4A86FF',books:'#18B3AB',gear:'#8C7BFF',laptop:'#7A5CF0',phone:'#3E8CF0',house:'#FF9E4A',shield:'#35C08B'};
/* dịp lễ có thể đổi vài màu cho hợp phòng (Noel không có xanh lam, tím) */
const TONE27=new Proxy(TONE_27,{get:(t,k)=>FEST27&&FEST27.tone&&FEST27.tone[k]||t[k]});
/* hồ sơ học sinh mang màu của con vật em ấy chọn */
const AVT27={cat:'#FFA63D',dog:'#E0935A',rabbit:'#FF9FC0',bear:'#D0925A',fox:'#FF8A4C',frog:'#5CC77E',pig:'#FF8FB0',mouse:'#9C90E8',chick:'#FFC93C',owl:'#CFA06C',lion:'#FFB23D',panda:'#8FA6DC'};
const MTONE27=[[/^(Sửa học sinh|Thêm học sinh|Gán |Nhập nhanh|Chọn avatar|Dán danh sách)/,'cork'],[/^(Lập phiếu|Phiếu học phí|Đặt đơn giá|Lịch sử thu)/,'piggy'],[/^(Sửa ca học|Thêm ca học|Tổng kết)/,'books'],[/^(Sửa điểm|Thêm điểm)/,'paper'],[/^(Sửa giáo án|Thêm giáo án|Sửa tài liệu)/,'binders'],[/^(Nhận xét|Soạn tin|Mẫu tin|Tin nhắn|💬)/,'phone'],[/điểm danh/i,'notebook']];
function tone27(m){
  const pf=$27('.pf-h',m); if(pf){m.style.setProperty('--k',pf.dataset.k); m.classList.add('toned'); return;}
  const t=$27('.m-head>.m-title',m); if(!t||m.classList.contains('toned'))return; const tx=viOf27(t), q=MTONE27.find(x=>x[0].test(tx)), tag=$27('.tag',t);
  if(!q&&!tag)return; m.style.setProperty('--k',q?TONE27[q[1]]:(getComputedStyle(tag).getPropertyValue('--c').trim()||TONE27.books)); m.classList.add('toned'); if(!$27('.av',t))t.insertAdjacentHTML('afterbegin',i3(q?q[1]:'books'));
}
const STAT27={'Đang học':['t-or','cork'],'Ca hôm nay':['t-co','calendar'],'Buổi đã dạy':['t-gr','notebook'],'Buổi chưa lập phiếu':['t-ye','paper'],'Chưa lập phiếu':['t-ye','paper'],'Phiếu chờ thu':['t-li','clock'],'Phiếu chờ thu tiền':['t-li','clock'],'Đã thu 30 ngày':['t-pi','piggy']};
const i3=(k,c)=>'<i class="i3'+(c?' '+c:'')+'" style="background-image:var(--i-'+k+')" aria-hidden="true"></i>';
function enh27(root){
  if(!root||!root.querySelectorAll)return;
  const all=(s,f)=>{ if(root.matches&&root.matches(s))f(root); $$27(s,root).forEach(f); };
  all('.tag,.ca-card,.mev,.sess-chip,.ext-badge,.swatch',el=>{
    if(el._e27)return; el._e27=1;
    const h=hexIn27(el); if(!h)return;
    if(h[0]==='~'){el.style.setProperty('--c',h.slice(1));return;}
    if(el.classList.contains('swatch')){el.style.background=c27(h)[0];return;}
    el.style.setProperty('--c',c27(h)[0]);
    if(el.classList.contains('tag')&&el.textContent.trim()==='●')el.classList.add('dot');
  });
  all('.card h3',h=>{ if(h._e27)return; h._e27=1; const t=viOf27(h).replace(/^\d+\.\s*/,''), m=H3I27.find(q=>q[0].test(t)), v=$27('svg',h); if(m&&v){v.insertAdjacentHTML('beforebegin',i3(m[1]));v.classList.add('l27');} const c=h.closest('.card'), f=c&&(h.parentNode===c||h.parentNode.classList.contains('pr-h')&&h.parentNode.parentNode===c)&&c.firstElementChild.contains(h); if(m&&f){c.dataset.tone=m[1];c.style.setProperty('--k',TONE27[m[1]]);} });
  all('span.muted',e=>{ const t=e.textContent; if(t==='▸'||t==='▾'){e.className='ch27'+(t==='▾'?' o':'');} });
  /* điểm số viết theo lối Việt Nam: 7,25 */
  if(LANG==='vi')all('.bd',e=>{ if(e._d27||e.children.length)return; e._d27=1; const t=e.textContent, v=t.replace(/(\d)\.(\d{1,2})(?!\d)/g,'$1,$2'); if(v!==t)e.textContent=v; });
  all('.stat',e=>{ if(e._e27)return; e._e27=1; const q=STAT27[viOf27($27('.l',e)||e)]; {const v=$27('.v',e);if(v&&v.textContent.trim().length>7)e.classList.add('long');} if(q){e.classList.add(q[0]);e.insertAdjacentHTML('beforeend',i3(q[1]));} });
  all('table.tbl',t=>{
    if(!t.tHead||!t.tHead.rows[0])return;
    const heads=Array.prototype.map.call(t.tHead.rows[0].cells,c=>c.textContent.trim());
    $$27('tbody tr',t).forEach(tr=>{
      if(tr._e27)return; tr._e27=1; let first=false;
      Array.prototype.forEach.call(tr.cells,(td,i)=>{
        if(td.querySelector('input[type=checkbox]')&&!td.textContent.trim()){td.classList.add('chk27');return;}
        if(!first){first=true;td.classList.add('first27');return;}
        if(!heads[i]&&td.querySelector('.btn')){td.classList.add('act27');return;}
        const tx=td.textContent.trim();
        if(!tx||tx==='—'||tx==='·'){td.classList.add('empty27');return;}
        if(heads[i]){td.setAttribute('data-l',heads[i]);td._h27=i;}
      });
    });
  });
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
  while((n=w.nextNode())){const k=(n.nodeValue||'').trim(); if(CAPS27[k])n.nodeValue=n.nodeValue.replace(k,CAPS27[k]);}
}
/* nhãn cột trên điện thoại phải đổi theo ngôn ngữ đang chọn */
function relabel27(){$$27('table.tbl').forEach(t=>{ if(!t.tHead)return; const c=t.tHead.rows[0].cells; $$27('td[data-l]',t).forEach(td=>{const h=c[td._h27]; if(h)td.setAttribute('data-l',h.textContent.trim());});});}

/* ---------- 3. ÁNH SÁNG NỀN TRANG: theo giờ thật, hoặc theo dịp lễ ---------- */
let FEST27=null; /* dịp lễ đang bật (mục 12) */
function partOfDay27(){const h=new Date().getHours();return h<4?'tối':h<11?'sáng':h<14?'trưa':h<18?'chiều':'tối';}
function room27(){ if(landOn27())return;
  const h=new Date().getHours()+new Date().getMinutes()/60, r=document.documentElement.style, dark=document.body.classList.contains('dark');
  const f=FEST27&&FEST27.amb, a=dark?['#2A2140','#14264A']:f?f:h<5.5||h>=18.6?['#C9C2FF','#6E97F2']:h<8?['#FFE9C8','#9CD2FF']:h>=16.3?['#FFD9BE','#8FB4FF']:['#E9F7FF','#92D0FF'];
  r.setProperty('--amb1',a[0]); r.setProperty('--amb2',a[1]);
  if(Room27.S.ok){const S=Room27.S,m=FEST27&&FEST27.mood;/* dịp lễ có giờ riêng: Noel thì trong phòng luôn là buổi tối */
    if(!S.stg&&!S.lapse){if(m){S.hour=dark&&m.hourN?m.hourN:m.hour;S.hourF=1;}else if(S.hourF){S.hour=null;S.hourF=0;}}
    /* ngày thường: trời tối dần thì phòng dịu xuống, đèn bàn và dây đèn ấm lên */const n=Math.max(0,Math.min(1,h<12?(6.4-h)/1.1:(h-17.3)/1.5));Room27.mood(m?{dark:dark?m.night:m.dark,lamp:dark||m.lamp===undefined?1:m.lamp}:{dark:dark?1:n*.34,lamp:dark?1:n?.5+n*.5:0});if(!S.lapse&&(S.hour===undefined||S.hour===null))S.partyG=party27();}
  bar27();
}

/* ---------- 4. TIẾN ĐỘ THÁNG: mỗi ô là một buổi, bấm vào là mở đúng buổi đó ---------- */
function monthOf27(c,m){
  const today=todayStr(), map=new Map();
  DB.attendance.forEach(a=>{ if(a.classId===c.id&&a.date.slice(0,7)===m)map.set(a.date,{date:a.date,st:'done',rec:a}); });
  const y=+m.slice(0,4), mo=+m.slice(5,7), last=new Date(y,mo,0).getDate();
  for(let i=1;i<=last;i++){
    const iso=m+'-'+pad(i);
    if(map.has(iso)||!(c.days||[]).includes(dowOf(iso))||!classActiveOn(c,iso))continue;
    map.set(iso,{date:iso,st:iso<today?'miss':(iso===today?'today':'next')});
  }
  return [...map.values()].sort((a,b)=>a.date.localeCompare(b.date));
}
const WORD27={miss:'chưa điểm danh',today:'hôm nay, chưa điểm danh',next:'sắp tới'};
const daysOf27=c=>(c.days||[]).slice().sort((a,b)=>(a||7)-(b||7)).map(d=>DAY_SHORT[d]).join(', ');
let prAll27=false;
function progressHTML27(m){
  let rows=DB.classes.map(c=>({c,list:monthOf27(c,m)})).filter(r=>r.list.length); const n=rows.length;
  if(!n)return '';
  const cnt={done:0,today:0,next:0,miss:0}; rows.forEach(r=>r.list.forEach(x=>cnt[x.st]++));
  if(n>6&&!prAll27){const near=r=>{const q=r.list.find(x=>x.st==='today')||r.list.find(x=>x.st==='miss')||r.list.find(x=>x.st==='next');return q?(q.st==='today'?'0':'1')+q.date:'9';};rows=rows.slice().sort((a,b)=>near(a).localeCompare(near(b))).slice(0,5);}
  let h='<div class="card pr27"><div class="pr-h"><h3>'+ic('check-circle')+' Buổi dạy '+monthLabel(m)+'</h3><div class="pr-lg"><span><i class="done"></i>Đã dạy <b>'+cnt.done+'</b></span>'+(cnt.today?'<span><i class="today"></i>Hôm nay <b>'+cnt.today+'</b></span>':'')
    +'<span><i class="next"></i>Sắp tới <b>'+cnt.next+'</b></span>'+(cnt.miss?'<span><i class="miss"></i>Chưa điểm danh <b>'+cnt.miss+'</b></span>':'')+'</div></div>';
  rows.forEach(r=>{
    const done=r.list.filter(x=>x.st==='done').length;
    h+='<div class="pr-r" style="--c:'+c27(r.c.color)[0]+'"><button type="button" class="pr-l" data-tip="Xem thông tin lớp" onclick="classDetail(\''+r.c.id+'\')"><i></i><span><b>'+H(r.c.name)+'</b><small>'+daysOf27(r.c)+' · '+H(r.c.start||'')+'</small></span></button><div class="pr-t">'
      +r.list.map(x=>{const rc=x.rec?(x.rec.records||[]):null, w=DAY_SHORT[dowOf(x.date)]+' '+fmtDShort(x.date)+' · '+(rc?'có mặt '+rc.filter(q=>q.status==='present'||q.status==='late').length+'/'+rc.length:WORD27[x.st]);
        return '<button type="button" class="'+x.st+'" data-tip="'+w+'" aria-label="'+w+'" onclick="gotoAtt(\''+x.date+'\',\''+r.c.id+'\')">'+(+x.date.slice(8))+'</button>';}).join('')
      +'</div><div class="pr-n"><b>'+done+'</b>/'+r.list.length+' buổi</div></div>';
  });
  if(n>6)h+='<div class="right"><button class="btn btn-sm btn-ghost" onclick="prAll27=!prAll27;rerender()">'+(prAll27?'Thu gọn':'Xem cả '+n+' lớp')+'</button></div>';
  return h+'</div>';
}

/* ---------- 4b. CĂN PHÒNG: đồ vật nào dẫn tới mục nào, và nó đang hiện số liệu gì ---------- */
const PICK27={
  board:{p:'att',t:'Điểm danh'}, notebook:{p:'att',t:'Điểm danh'}, calendar:{p:'tkb',t:'Thời khoá biểu'}, books:{p:'classes',t:'Sổ lớp'}, cork:{p:'students',t:'Học sinh'},
  piggy:{p:'fees',t:'Học phí'}, slip:{p:'fees',t:'Học phí chưa thu'}, paper:{p:'scores',t:'Điểm kiểm tra'}, binders:{p:'lessons',t:'Giáo án'}, laptop:{p:'ai',t:'Trợ lý AI'}, phone:{p:'contact',t:'Liên lạc'},
  popper:{t:'Pháo giấy'}, tree:{t:'Cây thông'}, flower:{t:'Hoa trạng nguyên'}, lamp:{t:'Đèn bàn'}, cat:{t:'Mèo Mướp'}, clock:{t:'Đồng hồ'},
  digits:{t:'Năm mới'}, disco:{t:'Quả cầu gương'}, scope:{t:'Kính thiên văn'}, cake:{t:'Bánh kem năm mới'},
  bongtim:{t:'Chùm bóng tim'}, gau:{t:'Gấu bông'}, hoahong:{t:'Bình hồng'}, socola:{t:'Sô cô la'}, thu:{t:'Thư tay'},
  mai:{t:'Cây mai'}, dao:{t:'Cành đào'}, de:{t:'Năm con Dê'}, mam:{t:'Mâm quả'}, banh:{t:'Bánh chưng, bánh tét'}, mut:{t:'Khay mứt'}, lixi:{t:'Bao lì xì'}, den:{t:'Đèn lồng'}, doi:{t:'Câu đối'}, phao:{t:'Dây pháo'}, cuc:{t:'Cúc mâm xôi'},
  hearth:{t:'Lò sưởi'}, candles:{t:'Nến'}, lantern:{t:'Đèn lồng'}, tea:{t:'Ca cao nóng'}
};
/* mấy cụm nến trong phòng đều là một thứ; ly trà sữa ngày thường thì không có nhãn */
const pk27=k=>/^candles\d$/.test(k||'')?'candles':/^digit\d+$/.test(k||'')?'digits':/^(den|doi|cuc)\d$/.test(k||'')?k.slice(0,3):k==='tea'&&!Room27.S.meta.steam&&!Room27.S.meta.fizz?'':k;
/* món đồ đại diện đứng ở đầu mỗi trang: đúng món vừa bấm trong phòng */
const HEAD27=Object.assign({},ICO27,{dash:null});
let purr27=0, be27=0, loc27=-1;
/* hái lộc đầu năm, mở bao lì xì: mỗi lần một lời chúc, không lặp lại câu vừa rồi */
const LOC27=['Học trò nào cũng tiến bộ thấy rõ','Lịch dạy kín mà vẫn ngủ đủ giấc','Học phí thu đủ, không phải nhắc ai','Năm nay có em đạt điểm mười','Phụ huynh quý, học trò thương','Giọng nói trong veo, cả năm không khản tiếng','Thêm lớp mới, bớt việc sổ sách','Mỗi buổi dạy là một buổi vui','Phấn không gãy, mực không lem, bài nào cũng hiểu','Đi dạy về vẫn còn sớm để ăn cơm nhà'];
const THU27=['Hôm nay dạy xong sớm, mình đi ăn nhé','Có người đang đợi bạn tan lớp','Giỏi nhất là lúc bạn giảng bài mà mắt sáng lên','Nhớ uống nước, giọng khàn là có người xót','Cảm ơn bạn vì đã kiên nhẫn với từng đứa nhỏ','Hoa thì tàn, còn bạn thì cứ thế mà rạng rỡ'];let thu27=-1;
function doc27(){let i;do{i=Math.random()*THU27.length|0;}while(i===thu27);thu27=i;toast('“'+tTxt(THU27[i])+'”');}
function hai27(){let i;do{i=Math.random()*LOC27.length|0;}while(i===loc27);loc27=i;toast(tTxt('Lộc đầu năm')+': '+tTxt(LOC27[i]));}
/* kho đồ 3D: cạnh trang web; mở tệp HTML rời thì lấy từ GitHub Pages */
const A27=['assets27/','https://doxuta.github.io/tedu/assets27/'];
/* từ 24 đến 26/12, trong sổ của Quỳnh, hộp quà cạnh chú mèo mở ra tấm thiệp */
const gift27=k=>/^gift\d$/.test(k||'')&&nlCardOn();
function roomLabel27(k,raw){
  if(gift27(k))return {t:'Quà của Quỳnh',s:'Bấm để mở thiệp'};
  k=pk27(k); const q=PICK27[k]; if(!q)return null; const today=todayStr(), T0=t=>tTxt(t); let t=T0(k==='tea'&&Room27.S.meta.fizz?'Nước táo sủi bọt':k==='tea'&&Room27.S.parts.mai?'Ấm trà':q.t), s='';
  if(k==='board'||k==='notebook'){const c=classesOnDay(new Date().getDay(),today),left=c.filter(x=>!findAtt(today,x.id)).length;s=c.length?(left?left+' ca hôm nay chưa điểm danh':'Hôm nay đã điểm danh đủ'):'Hôm nay không có ca dạy';}
  else if(k==='calendar')s=DAYS.find(d=>d.v===dowOf(today)).l+', '+fmtD(today);
  else if(k==='books'){const i=+String(raw).slice(4),c=roomCls27()[i];s=c?c.name:DB.classes.length+' lớp';}
  else if(k==='cork')s=DB.students.filter(x=>x.status==='active').length+' em đang học';
  else if(k==='piggy'){const a=paidRecently(30);s=a>0?'Đã thu '+fmtM(a)+' trong 30 ngày':'Chưa thu khoản nào gần đây';}
  else if(k==='slip'){const o=DB.students.map(x=>sessMoneyOf(outstandingOf(x.id),x)).filter(v=>v>0);s=o.length?fmtM(o.reduce((a,b)=>a+b,0))+' · '+T0(o.length+' em'):'Đã thu đủ';}
  else if(k==='paper'){const l=[...DB.scores].sort((a,b)=>b.date.localeCompare(a.date))[0],st=l&&studentById(l.studentId);s=st?'Mới nhất: '+st.name.split(' ').pop()+' '+String(l.score).replace('.',',')+' điểm':'Chưa có bài nào';}
  else if(k==='binders')s=DB.lessons.length+' bài ghi · '+DB.docs.length+' tài liệu';
  else if(k==='laptop')s='Hỏi hoặc ra lệnh bằng lời';
  else if(k==='phone')s='Danh bạ và mẫu tin nhắn';
  else if(k==='lamp')s=document.body.classList.contains('dark')?'Bấm để bật sáng cả phòng':'Bấm để chuyển sang chế độ tối';
  else if(k==='cat')s=performance.now()-purr27<2600?'Grừ… grừ…':Room27.S.meta.fire?'Nằm sưởi cạnh lò':'Đang ngủ';
  else if(k==='hearth')s='Bấm để thêm củi';
  else if(k==='candles'||k==='lantern')s='Bấm để thổi, lát sau nến tự cháy lại';
  else if(k==='thu')s='Bấm để đọc một lá';
  else if(k==='gau')s='Ôm một cái cho đỡ mệt';
  else if(k==='hoahong')s='Hai mươi mốt bông, bông nào cũng tươi';
  else if(k==='socola')s='Mời bạn một viên';
  else if(k==='bongtim')s='Bấm để thả tim';
  else if(k==='mai')s='Bấm để hái lộc';
  else if(k==='lixi')s='Bấm để mở một lời chúc';
  else if(k==='de'){s=performance.now()-be27<1800?'Be… be…':'Dê canh sổ sách cho bạn ăn Tết';}
  else if(k==='mam')s='Cầu, sung, vừa, đủ, xài';
  else if(k==='doi')s=DOI27[1]+' / '+DOI27[0];
  else if(k==='banh')s='Để dành đãi học trò tới chúc Tết';
  else if(k==='mut')s='Mời bạn một miếng';
  else if(k==='den')s='Tối đến là đèn sáng';
  else if(k==='phao')s='Pháo giấy thôi, bấm cho vui';
  else if(k==='dao')s='Chút xuân miền Bắc';
  else if(k==='cuc')s='Tròn đầy cả năm';
  else if(k==='tea'&&Room27.S.parts.mai)s='Mời khách ly trà đầu năm';
  else if(k==='tea')s=Room27.S.meta.fizz?'Cụng ly mừng một năm dạy tốt':'Giảng bài xong rồi uống';
  else if(k==='digits'){const y=newYear27(FEST27&&FEST27.date===today?null:FEST27&&FEST27.date),g=Math.floor((new Date(y,0,1)-new Date())/36e5),n=Math.floor(g/24);t=T0('Năm '+y);s=g<0?'Chúc một năm thật nhiều học trò ngoan':n?'Còn '+n+' ngày '+g%24+' giờ nữa':g?'Còn '+g+' giờ nữa':'Chỉ còn vài phút nữa';}
  else if(k==='disco')s='Bấm để đổi màu đèn';
  else if(k==='scope')s='Bấm để ngắm pháo hoa';
  else if(k==='cake')s='Bấm để đốt pháo bông';
  else if(k==='popper')s='Bấm để nổ';
  else if(k==='tree')s='Rung một cái cho tuyết rơi';
  else if(k==='flower')s='Chúc học trò nào cũng đỗ đầu';
  else if(k==='clock'){const d=new Date();s=pad(d.getHours())+':'+pad(d.getMinutes());}
  return {t:t,s:T0(s)};
}
const roomCls27=()=>DB.classes.filter(c=>classStatusInfo(c).k!=='ended').concat(DB.classes.filter(c=>classStatusInfo(c).k==='ended')).slice(0,10);
const AVI27={}; let avT27=0;
function avImg27(k){
  if(!k)return null; if(k in AVI27)return AVI27[k]; AVI27[k]=null;
  let v=avSVG(k); if(!/xmlns=/.test(v))v=v.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"'); if(!/<svg[^>]*\swidth=/.test(v))v=v.replace('<svg','<svg width="256" height="256"');
  const i=new Image(); i.onload=()=>{AVI27[k]=i;clearTimeout(avT27);avT27=setTimeout(roomSync27,60);}; i.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(v); return null;
}
function roomData27(){
  const today=todayStr(), dow=dowOf(today), dn=DAYS.find(d=>d.v===dow).l, T0=t=>tTxt(t), short=n=>String(n||'').trim().split(/\s+/).slice(-2).join(' ');
  const todays=classesOnDay(dow,today), l=lunarParts27(today), y=+today.slice(0,4), mo=+today.slice(5,7);
  const owed=DB.students.map(x=>sessMoneyOf(outstandingOf(x.id),x)).filter(v=>v>0), sum=owed.reduce((a,b)=>a+b,0);
  const rec=[...DB.attendance].filter(a=>classById(a.classId)).sort((a,b)=>b.date.localeCompare(a.date))[0], sc=[...DB.scores].filter(x=>studentById(x.studentId)).sort((a,b)=>b.date.localeCompare(a.date))[0];
  const tm=dAdd(today,1), tcl=classesOnDay(dowOf(tm),tm);
  return {
    board:{next:T0(tcl.length?'Ngày mai có '+tcl.length+' ca, bắt đầu '+(tcl[0].start||''):'Ngày mai không có ca dạy'),title:T0('Hôm nay, '+dn+' '+fmtDShort(today)),empty:T0('Hôm nay không có ca dạy'),rows:todays.map(c=>({time:c.start||'',name:c.name,c:c27(c.color)[0],done:!!findAtt(today,c.id)}))},
    cal:{month:T0('Tháng '+mo+' · '+y),day:String(+today.slice(8)),dow:T0(dow===0?'Chủ nhật':dn),sun:dow===0,l1:l?(LANG==='vi'?'Ngày '+l.day+' tháng '+LMON27[l.month-1]:l.day+'/'+l.month+(LANG==='en'?' lunar':' 음력')):'',l2:l&&LANG==='vi'?'Năm '+canChiOf(l.year):''},
    stu:DB.students.filter(x=>x.status!=='stopped').map(x=>({name:String(x.name||'').trim().split(/\s+/).pop(),ini:initials(x.name),img:avImg27(x.avatar)})), noStu:T0('Chưa có học sinh nào'),
    ai:[T0(todays.length?'Hôm nay có '+todays.length+' ca dạy':'Hôm nay không có ca dạy'),T0('Ai chưa đóng tiền?'),owed.length?T0(owed.length+' em')+' · '+fmtM(sum):T0('Đã thu đủ')],
    due:{head:T0('Học phí'),l:T0(owed.length?'Chưa thu':'Đã thu đủ'),v:sum>=1e6?(sum/1e6).toFixed(1).replace('.',LANG==='en'?'.':','):String(Math.round(sum/1e3)),u:T0(sum>=1e6?'triệu':'nghìn'),n:T0(owed.length+' em'),ok:!owed.length},
    note:{title:T0('Điểm danh'),sub:rec?classById(rec.classId).name+' · '+fmtDShort(rec.date):'',rows:rec?(rec.records||[]).filter(q=>studentById(q.studentId)).map(q=>({name:short(studentById(q.studentId).name),ok:q.status==='present'||q.status==='late'})):[]},
    paper:{name:sc?short(studentById(sc.studentId).name):'',title:sc?sc.title:'',score:sc?String(sc.score).replace('.',','):''},
    fest:FEST27?{flag:FEST27.flag?FEST27.flag[LANG==='en'?1:LANG==='ko'?2:0]:''}:null, phone:T0('Phụ huynh'), cls:roomCls27().map(c=>({name:c.name,c:c27(c.color)[0]})), lunarDay:l?l.day:15
  };
}
let rs27=0;
let icSig27='', icT27=0;
function roomSync27(){ clearTimeout(rs27); rs27=setTimeout(()=>{ if(!Room27.S.ok||!DB)return; const d=roomData27(); Room27.S.moonPhase=(d.lunarDay-1)/29.53*Math.PI*2; Room27.data(d); icons27(d); },30); }
/* chụp từng món thành ảnh nhỏ: lịch luôn đúng ngày, bài kiểm tra luôn đúng điểm mới nhất */
function icons27(d){
  const sig=JSON.stringify([d.cal,d.paper,d.note,d.cls,d.stu.map(x=>[x.name,!!x.img]),Room27.S.dress]); if(sig===icSig27)return; clearTimeout(icT27);
  icT27=setTimeout(()=>{ if(!Room27.S.ok||document.hidden)return; icSig27=sig; const o=Room27.icons([...new Set(Object.values(ICO27).concat(['glass','clock','cat','lamp'],Room27.S.parts.gift1?['gift1']:[]))],144), r=document.documentElement; for(const k in o)r.style.setProperty('--i-'+k,'url('+o[k]+')'); r.classList.add('ic27'); },icSig27?500:60);
}
/* dịp lễ có bộ đồ riêng thì chờ đồ vào chỗ rồi mới mở phòng (tối đa 1,8 giây), để không thấy cây thông hiện ra giữa chừng */
const festIn27=()=>!FEST27||!(FEST27.pack||FEST27.room)||!!Room27.S.fest;
function festReady27(f){const t0=performance.now(),k=()=>{if(festIn27()||performance.now()-t0>1800)f();else setTimeout(k,50);};k();}
/* đặt căn phòng (hoặc một món đồ) vào đúng chỗ của trang đang mở */
function placeRoom27(p){
  if(!Room27.S.ok||landOn27()||$27('#gateRoot .gate'))return; const pg=document.getElementById('page-'+p); if(!pg)return;
  if(p==='dash'){const h=$27('#rm27',pg); if(h){Room27.mount(h,'room');festReady27(()=>h.classList.add('live'));count27();}return;}
  const ph=$27('.ph',pg), o=HEAD27[p]; if(!ph||!o)return; let h=$27('.obj27',ph); if(!h){h=document.createElement('div');h.className='obj27';ph.prepend(h);} Room27.mount(h,o);
}
/* căn phòng đang đứng ở đâu: trang giới thiệu, cổng đăng nhập, hay trang đang mở */
const landOn27=()=>{const l=document.getElementById('landing');return !!l&&l.style.display!=='none';};
let gate27='';
/* thanh trên cùng của điện thoại cùng màu với mép trên của màn đang mở */
function bar27(){
  const m=$27('meta[name="theme-color"]');if(!m)return;const B=FEST27&&FEST27.bar||['#121A4B','#2A3972','#10163E','#BAC6F3'];let v=B[0];   /* lúc chờ, mở màn, giữa chừng, kết màn */
  if(ldOn27||$27('#gateRoot .gate.board27')){if($27('.ld.r3d,.gate.r3d'))v=B[!ldOn27||Show27.cur<1?1:Show27.cur<STOP27.length-1?2:3];}
  else{const c=cvs27(1,1).getContext('2d'),s=getComputedStyle(document.body);[['--bg',1],['--amb2',.6]].forEach(q=>{c.globalAlpha=q[1];c.fillStyle=s.getPropertyValue(q[0]).trim();c.fillRect(0,0,1,1);});const p=c.getImageData(0,0,1,1).data;v='rgb('+p[0]+','+p[1]+','+p[2]+')';}
  if(m.content!==v)m.content=v;
}
function stage27(){
  bar27(); if(!Room27.S.ok)return; const g=$27('#gateRoot .gate');
  if(landOn27()){landing27(true);return;} if(ldOn27)landing27(false);
  /* lúc chờ mở sổ thì giữ căn phòng sáng; còn lại đứng trước tấm bảng như trang chào mừng */
  if(g&&gate27==='loading'){if(Room27.S.stg)Show27.stop();Room27.mount(g,'room',{tall:true});return;} clearTimeout(Show27.wt);
  if(g){if(Room27.S.stg||Show27.ready())Show27.gate(g);else Show27.wt=setTimeout(stage27,80);return;} if(Room27.S.stg)Show27.stop(); placeRoom27(cur);
}
function pickRoom27(k){ if($27('#gateRoot .gate'))return; if(gift27(k)){setTimeout(nlOpenCard,420);return;}
  if(k==='lamp'){toggleDark();return;} if(k==='cat'){purr27=performance.now();Room27.act('purr',true);setTimeout(()=>Room27.wake(),2700);return;} if(k==='popper'){pop27(true);return;} if(k==='thu'){Room27.act('thu',true);setTimeout(doc27,320);return;} if(k==='bongtim'){Room27.act('bongtim',true);const c=[Room27.hexl('#E3264F'),Room27.hexl('#FF8FAB'),Room27.hexl('#FFFFFF')];Room27.F.burst(34,-3.62,1.9,1.1,c,2);return;}
  if(k==='mai'||k==='lixi'){Room27.act(k,true);setTimeout(hai27,k==='mai'?520:260);return;} if(k==='de'){be27=performance.now();Room27.act('de',true);setTimeout(()=>Room27.wake(),1900);return;} if(k==='phao'){Room27.act('phao',true);pop27(true);return;} if(/^(dao|mam|banh|mut|den\d|doi\d|cuc\d|gau|hoahong|socola)$/.test(k)){Room27.act(k,true);return;}
  if(k==='disco'){Room27.F.disco();return;} if(k==='scope'){Room27.act('scope',true);show27();return;} if(k==='cake'){Room27.act('cake',true);return;} if(pk27(k)==='digits'){Room27.F.digits();return;} if(k==='tree'||k==='flower'||k==='hearth'){Room27.act(k,true);return;} if(pk27(k)==='candles'||k==='lantern'){Room27.blow(k);return;} if(k==='clock')return; if(k==='tea'){Room27.act('tea',true);return;}
  const q=PICK27[k]; if(q&&q.p)Room27.fly(k,()=>go27(()=>nav(q.p),q.p));
}
function hint27(){
  let n=0; try{n=+localStorage.getItem('tedu_hint27')||0;localStorage.setItem('tedu_hint27',n+1);}catch(e){} if(n>=2||RM27())return;
  ['calendar','piggy','notebook'].forEach((k,i)=>setTimeout(()=>{const S=Room27.S;if(S.view!=='room'||S.ptr.in||ldOn27)return;S.hot=k;Room27.act(k);setTimeout(()=>{if(S.hot===k&&!S.ptr.in){S.hot=null;Room27.wake();}},1500);},2600+i*1750));
}
/* chữ viết tay tiếng Hàn chỉ tải khi cần */
let ko27=0;
function koFont27(){ if(LANG!=='ko'||ko27)return; ko27=1; const l=document.createElement('link'); l.rel='stylesheet'; l.href='https://fonts.googleapis.com/css2?family=Gaegu:wght@700&display=swap'; l.onload=()=>document.fonts.load('700 60px "Gaegu"','가르치기만 하세요 장부는 맡을게요').then(redo27).catch(()=>0); document.head.appendChild(l); }
/* Chữ trên đồ vật vẽ bằng canvas nên phải chờ phông. Phông về muộn thì vẽ lại mọi thứ, không để lẫn nét chữ của phông khác. */
const FT27='ĂÂĐÊÔƠƯăâđêôơưàáãèéìíòóùúýạảấầẩẫậắằẳẵặẹẻẽếềểễệỉĩịọỏốồổỗộớờởỡợụủũứừửữựỳỵỷỹ₫ ABCabc0123';
let fontV27=0, fontT27=0;
const fontOk27=()=>{const f=document.fonts;if(!f||!f.check)return true;let n=0;f.forEach(x=>{if(/Playpen Sans/.test(x.family))n++;});return n>0&&f.check('700 40px "Playpen Sans"',FT27);};
function redo27(){clearTimeout(fontT27);fontT27=setTimeout(()=>{fontV27++;icSig27='';roomSync27();Show27.drawn='';if(Room27.S.ok)Room27.wake();},40);}
function bootRoom27(){
  Room27.S.labels=roomLabel27; Room27.S.on={can:k=>!!PICK27[pk27(k)]||gift27(k),pick:pickRoom27};
  const f=document.fonts, lk=document.getElementById('ft27'); if(f&&f.load){const want=()=>Promise.all(['600 40px "Playpen Sans"','700 40px "Playpen Sans"','500 40px "Playpen Sans"','700 40px "Google Sans Flex"'].map(q=>f.load(q,FT27).catch(()=>0))).then(redo27);want();if(lk)lk.addEventListener('load',want);if(f.addEventListener)f.addEventListener('loadingdone',redo27);}
  koFont27(); Room27.load(A27,FEST27&&FEST27.room||'').then(ok=>{ if(!ok)return; room27(); Room27.S.mood.dark=Room27.S.moodG.dark; Room27.S.mood.lamp=Room27.S.moodG.lamp; roomSync27(); stage27(); if(FEST27)fest27(FEST27.key,FEST27.date); festReady27(()=>{if(!landOn27()&&!$27('#gateRoot .gate')){Room27.intro();if(cur==='dash')hint27();}}); });
}

/* ---------- 5. TRANG CHÍNH: cùng nội dung cũ, sắp lại cho dễ nhìn ---------- */
/* n ca dạy kế tiếp trong 7 ngày tới, lấp phần còn trống của thẻ "Ca học hôm nay" */
function soon27(n){
  const out=[]; for(let d=1;d<=7&&out.length<n;d++){const iso=addDaysISO(d); classesOnDay(dowOf(iso),iso).forEach(c=>{if(out.length<n)out.push({c:c,iso:iso,when:d===1?'Ngày mai':DAYS.find(x=>x.v===dowOf(iso)).l+', '+fmtDShort(iso)});});} return out;
}
const clsCell27=(c,n)=>'<div class="cls27"><span class="tag dot" style="background:'+c.color+'22;color:'+c.color+'">●</span><div><b>'+H(c.name)+'</b><div class="sub">'+H(c.start+'–'+c.end)+' · '+n+' HS</div></div></div>';
const sizeOf27=c=>(c.studentIds||[]).filter(id=>studentById(id)).length;
function renderDash27(){
  const m=curMonth(), today=todayStr(), dow=new Date().getDay(), dayName=DAYS.find(d=>d.v===dow).l;
  const active=DB.students.filter(s=>s.status==='active');
  const todayCls=classesOnDay(dow,today), openCls=DB.classes.filter(c=>classStatusInfo(c).k==='open').length;
  const taught=DB.attendance.filter(a=>a.date.startsWith(m)).length;
  const owedList=DB.students.map(s=>({s,list:outstandingOf(s.id)}))
    .map(x=>({...x,remain:sessMoneyOf(x.list,x.s),uninv:x.list.filter(q=>q.state==='none').length,await:x.list.filter(q=>q.state==='invoiced').length}))
    .filter(x=>x.list.length>0).sort((a,b)=>b.remain-a.remain);
  const uninvSess=owedList.reduce((t,x)=>t+x.uninv,0), awaitM=awaitingTotal(), paid30=paidRecently(30);
  let html='';
  if(FB.ann)html+='<div class="ann-banner">'+ic('alert')+'<div><b>Thông báo:</b> '+H(FB.ann)+'</div></div>';
  if(DEMO)html+='<div class="banner">'+ic('eye')+'<div>Bạn đang xem <b>bản demo</b> với dữ liệu ví dụ — thoải mái bấm thử mọi tính năng. Dữ liệu sẽ tự xoá khi <a onclick="exitDemo()">thoát demo</a>.</div></div>';
  else if(DB.meta.sample)html+='<div class="banner">'+ic('alert')+'<div>Đang hiển thị <b>dữ liệu mẫu</b> để bạn xem thử. Khi dùng thật, hãy xoá tại <a onclick="nav(\'settings\')">Cài đặt</a>.</div></div>';
  const lunar=lunarOf27(today);
  html+='<div class="ph dash27"><div><div class="pt">Chào buổi '+partOfDay27()+', '+H(DB.settings.name||'TEdu')+'</div><div class="psub">'+(FEST27?'<b class="hi27">'+H(tTxt(FEST27.hi(FEST27.date)))+'</b> · ':'')+dayName+', ngày '+fmtD(today)+(lunar?' · '+lunar:'')+'</div></div>'
    +'<div class="flex"><button class="btn btn-ghost btn-sm" data-tip="Thêm học sinh mới" onclick="openStudentForm()">'+ic('plus')+' Học sinh</button>'
    +'<button class="btn btn-ghost btn-sm" data-tip="Tạo ca học mới" onclick="openClassForm()">'+ic('plus')+' Ca học</button>'
    +'<button class="btn btn-ghost btn-sm" data-tip="Nhập điểm kiểm tra" onclick="openScoreForm()">'+ic('plus')+' Điểm KT</button>'
    +'<button class="btn btn-pri btn-sm" data-tip="Mở trang điểm danh" onclick="nav(\'att\')">'+ic('check-circle')+' Điểm danh</button></div></div>';
  html+=pnDashTile()+nlDashTile();
  if(FEST27&&FEST27.key==='bday')html+='<div class="banner bd27">'+ic('zap')+'<div>Hôm nay là <b>sinh nhật của bạn</b>. Có một tấm thiệp gửi '+H(HOL_PREVIEW==='bday'?'Diễm Quỳnh':bdayName())+'.</div><button class="btn btn-sm btn-pri" onclick="'+(HOL_PREVIEW==='bday'?'bdayPreviewCard()':'bdayOpenCard(\''+FEST27.date+'\',true)')+'">Mở thiệp</button></div>';
  html+='<section class="rm27" id="rm27" aria-label="Góc dạy học"><div class="rm-nav">'+Object.keys(PICK27).filter(k=>PICK27[k].p).map(k=>'<button type="button" data-k="'+k+'">'+PICK27[k].t+'</button>').join('')+'</div></section>';
  html+='<div class="stats">'
    +'<div class="stat"><div class="l">Đang học</div><div class="v">'+active.length+'</div><div class="s">/ '+DB.students.length+' học sinh</div></div>'
    +'<div class="stat"><div class="l">Ca hôm nay</div><div class="v">'+todayCls.length+'</div><div class="s">'+openCls+' ca đang mở</div></div>'
    +'<div class="stat"><div class="l">Buổi đã dạy</div><div class="v">'+taught+'</div><div class="s">trong '+monthLabel(m)+'</div></div>'
    +'<div class="stat"><div class="l">Buổi chưa lập phiếu</div><div class="v">'+uninvSess+'</div><div class="s">'+owedList.filter(x=>x.uninv>0).length+' học sinh</div></div>'
    +'<div class="stat"><div class="l">Phiếu chờ thu</div><div class="v">'+fmtM(awaitM)+'</div><div class="s">đã in, chưa nhận tiền</div></div>'
    +'<div class="stat"><div class="l">Đã thu 30 ngày</div><div class="v">'+fmtM(paid30)+'</div><div class="s">gần nhất</div></div></div>';
  if(!DB.classes.length)html+='<div class="card"><div class="empty"><div class="big">'+ic('calendar',34)+'</div>Chưa có ca học nào.<br>Tạo ca học đầu tiên để bắt đầu điểm danh.<button class="btn btn-pri mt" onclick="openClassForm()">'+ic('plus')+' Thêm ca học</button></div></div>';
  html+='<div class="grid2"><div class="card"><h3>'+ic('calendar')+' Ca học hôm nay ('+dayName+')</h3>';
  if(!todayCls.length)html+='<div class="empty"><div class="big">'+ic('calendar',34)+'</div>Hôm nay không có ca học nào.</div>';
  else todayCls.forEach(c=>{
    const rec=findAtt(today,c.id);
    html+='<div class="list-item">'+clsCell27(c,sizeOf27(c))
      +'<div class="flex">'+(rec?'<span class="bd bd-grn">✓ Đã điểm danh</span> ':'')
      +'<button class="btn btn-sm '+(rec?'btn-ghost':'btn-pri')+'" data-tip="'+(rec?'Xem / sửa điểm danh hôm nay':'Điểm danh ca này ngay')+'" onclick="gotoAtt(\''+today+'\',\''+c.id+'\')">'+(rec?'Xem lại':'Điểm danh')+'</button></div></div>';
  });
  const soon=soon27(Math.max(2,Math.min(6,owedList.length)-Math.max(todayCls.length,2)));
  if(soon.length)html+='<h4 class="soon27">Sắp tới</h4>'+soon.map(x=>'<div class="list-item">'+clsCell27(x.c,sizeOf27(x.c))+'<span class="when27">'+x.when+'</span></div>').join('');
  html+='</div><div class="card"><h3>'+ic('credit-card')+' Chưa thu tiền</h3>';
  if(!owedList.length)html+='<div class="empty"><div class="big">'+ic('check-circle',34)+'</div>Đã thu hết — không em nào còn nợ!</div>';
  else{
    owedList.slice(0,6).forEach(x=>{
      html+='<div class="list-item"><div class="stu-cell">'+avatar(x.s,'av-sm')+'<div><div class="nm" onclick="openProfile(\''+x.s.id+'\')">'+H(x.s.name)+'</div><div class="sub">'
        +(x.uninv?x.uninv+' buổi chưa lập phiếu':'')+(x.uninv&&x.await?' · ':'')+(x.await?x.await+' buổi chờ thu':'')+'</div></div></div>'
        +'<div class="flex"><b>'+fmtM(x.remain)+'</b><button class="btn btn-xs btn-ghost" data-tip="Mở lưới buổi của em này" onclick="feeOpen.add(\''+x.s.id+'\');nav(\'fees\')">Mở lưới</button></div></div>';
    });
    if(owedList.length>6)html+='<div class="right mt"><a onclick="nav(\'fees\')">Xem tất cả ('+owedList.length+') →</a></div>';
  }
  html+='</div></div>';
  html+=progressHTML27(m);
  const mkP=mkPending(), recent=[...DB.scores].sort((a,b)=>b.date.localeCompare(a.date)).filter(sc=>studentById(sc.studentId)).slice(0,5);
  let two='';
  if(mkP.length){
    two+='<div class="card"><h3>'+ic('clock')+' Buổi chờ dạy bù ('+mkP.length+')</h3>';
    mkP.slice(0,6).forEach(x=>{const sm=studentById(x.sid), cm=classById(x.classId);
      two+='<div class="list-item"><div class="stu-cell">'+avatar(sm,'av-sm')+'<div><div class="nm" onclick="openProfile(\''+sm.id+'\')">'+H(sm.name)+'</div><div class="sub">vắng '+fmtD(x.date)+(cm?' · '+H(cm.name):'')+'</div></div></div>'
        +'<button class="btn btn-xs btn-grn" data-tip="Đã dạy bù xong buổi này" onclick="mkDone(\''+x.id+'\',true)">✓ Đã bù</button></div>';});
    if(mkP.length>6)two+='<div class="muted small mt">… và '+(mkP.length-6)+' buổi nữa — xem trong hồ sơ từng em.</div>';
    two+='</div>';
  }
  if(recent.length){
    two+='<div class="card"><h3>'+ic('bar-chart')+' Điểm kiểm tra gần đây</h3>';
    recent.forEach(sc=>{const s=studentById(sc.studentId);
      two+='<div class="list-item"><div class="stu-cell">'+avatar(s,'av-sm')+'<div><div class="nm" onclick="openProfile(\''+s.id+'\')">'+H(s.name)+'</div><div class="sub">'+H(sc.title)+' · '+fmtD(sc.date)+'</div></div></div>'
        +'<span class="bd score-bd '+scoreBadge(sc.score)+'">'+H(sc.score)+'</span></div>';});
    two+='</div>';
  }
  if(two)html+=mkP.length&&recent.length?'<div class="grid2">'+two+'</div>':two;
  document.getElementById('page-dash').innerHTML=html;
}
/* ngày âm lịch: dùng lại đúng thuật toán đã có trong sổ */
function lunarParts27(iso){
  const y=+iso.slice(0,4); let best=null;
  for(const ly of [y-1,y])for(let lm=1;lm<=12;lm++){const d=lunarToISO(1,lm,ly);if(d&&d<=iso&&(!best||d>best.d))best={d:d,lm:lm,ly:ly};}
  if(!best)return null; const n=Math.round((new Date(iso+'T00:00:00')-new Date(best.d+'T00:00:00'))/864e5)+1;
  return n<1||n>30?null:{day:n,month:best.lm,year:best.ly};
}
const LMON27=['Giêng','Hai','Ba','Tư','Năm','Sáu','Bảy','Tám','Chín','Mười','Mười Một','Chạp'];
function lunarOf27(iso){try{const l=lunarParts27(iso);return l?l.day+' tháng '+LMON27[l.month-1]+' âm lịch':'';}catch(e){return '';}}

/* ---------- 6. CHÚ THÍCH KHI RÊ CHUỘT: một bộ duy nhất, không kẹt lại ---------- */
const Tip27={
  el:null,on:null,t:0,warm:0,
  init(){
    if(!matchMedia('(hover:hover) and (pointer:fine)').matches)return;
    this.el=document.createElement('div'); this.el.className='ui-tip t27'; document.body.appendChild(this.el);
    document.addEventListener('pointerover',e=>{
      const t=e.target&&e.target.closest?e.target.closest('[data-tip]'):null;
      if(t===this.on)return; this.on=t; clearTimeout(this.t);
      if(!t){this.hide();return;}
      this.t=setTimeout(()=>{if(this.on===t&&t.isConnected){const r=t.getBoundingClientRect();this.at(t.getAttribute('data-tip'),r.left+r.width/2,r.top,r.bottom);}},performance.now()-this.warm<400?0:420);
    });
    ['scroll','pointerdown','keydown','blur'].forEach(n=>addEventListener(n,()=>{this.on=null;clearTimeout(this.t);this.hide();},true));
    document.addEventListener('pointerleave',()=>this.hide());
    new MutationObserver(()=>{if(this.on&&!this.on.isConnected){this.on=null;clearTimeout(this.t);this.hide();}}).observe(document.body,{childList:true,subtree:true});
  },
  at(tx,x,y,below){
    if(!this.el||!tx)return; const e=this.el; e.textContent=tx; const w=e.offsetWidth,h=e.offsetHeight;
    const flip=y-h-10<6&&below; e.style.left=Math.max(w/2+8,Math.min(innerWidth-w/2-8,x))+'px'; e.style.top=(flip?below+h+18:Math.max(h+14,y))+'px';
    e.classList.add('show'); this.warm=performance.now();
  },
  hide(){if(this.el&&this.el.classList.contains('show')){this.el.classList.remove('show');this.warm=performance.now();}}
};

/* ---------- 7. KHUNG: menu có viên bi lăn, thanh dưới trên điện thoại, chuyển trang ---------- */
const NAV27=['dash','ai','students','classes','tkb','att','fees','scores','lessons','admin','contact','settings','guide'];
const TABS27=[['dash','Trang chính','grid','house'],['tkb','Lịch dạy','calendar','calendar'],['att','Điểm danh','check-circle','notebook'],['fees','Học phí','credit-card','piggy'],['menu','Thêm','menu','']];
ICONS.menu='<path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/>';
let glideY27=null;
function glide27(){
  const g=document.getElementById('glide27'), a=$27('.sidebar .nav-item.active'); if(!g)return;
  if(!a||a.offsetParent===null){g.style.opacity=0;return;}
  const y=a.offsetTop; g.style.opacity=1; g.style.height=a.offsetHeight+'px'; g.style.transform='translateY('+y+'px)';
  if(glideY27!==null)g.style.setProperty('--rot',((parseFloat(g.style.getPropertyValue('--rot'))||0)+(y-glideY27)*2.6)+'deg');
  glideY27=y;
}
function tabs27(){
  const t=document.getElementById('tab27'); if(!t)return; let i=TABS27.findIndex(x=>x[0]===cur); if(i<0||document.documentElement.classList.contains('menu27'))i=4;
  t.style.setProperty('--i',i); $$27('button',t).forEach((b,k)=>{b.classList.toggle('on',k===i);if(k===i)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
  const n=$27('#top27 b'); if(n)n.textContent=DB.settings.name||'TEdu';
}
function menu27(on){
  const h=document.documentElement; on=on===undefined?!h.classList.contains('menu27'):on; h.classList.toggle('menu27',on); tabs27();
}
function shell27(){
  const nv=$27('.sidebar nav'); const g=document.createElement('span'); g.id='glide27'; nv.prepend(g);
  $$27('.nav-item').forEach(b=>{b.setAttribute('type','button');const k=ICO27[b.dataset.page];if(k)b.insertAdjacentHTML('afterbegin',i3(k));});
  const mn=$27('#app main');
  const top=document.createElement('div'); top.id='top27';
  top.innerHTML='<span class="logo-badge"></span><b></b><button type="button" aria-label="Tìm nhanh" onclick="find27()">'+ic('search',19)+'</button>'; mn.prepend(top);
  const bar=document.createElement('nav'); bar.id='tab27'; bar.setAttribute('aria-label','Thanh chính');
  bar.innerHTML='<i></i>'+TABS27.map(t=>'<button type="button" data-t="'+t[0]+'">'+(t[3]?i3(t[3]):'')+ic(t[2],21)+'<span>'+t[1]+'</span></button>').join('');
  $27('#app').appendChild(bar);
  bar.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.t;if(k==='menu'){menu27();return;}menu27(false);if(k===cur){scrollTo({top:0,behavior:'smooth'});return;}go27(()=>nav(k),k);});
  const sc=document.createElement('div'); sc.id='scrim27'; sc.addEventListener('click',()=>menu27(false)); $27('#app').appendChild(sc);
  dragSheet27($27('.sidebar'),()=>menu27(false),()=>document.documentElement.classList.contains('menu27'));
  /* nút tìm nhanh trên máy tính */
  const f=document.createElement('button'); f.id='find27btn'; f.type='button'; f.innerHTML=ic('search',16)+'<span>Tìm nhanh</span><kbd>'+(/Mac|iPhone|iPad/.test(navigator.platform)?'⌘':'Ctrl ')+'K</kbd>'; f.onclick=()=>find27(); nv.before(f);
  addEventListener('resize',()=>{glide27();}); document.fonts&&document.fonts.ready.then(glide27);
  addEventListener('scroll',()=>document.documentElement.classList.toggle('cuon27',scrollY>10),{passive:true});
  /* mọi nút chuyển trang trong app đều đi qua cùng một kiểu chuyển cảnh */
  document.addEventListener('click',e=>{
    const el=e.target.closest&&e.target.closest('[onclick]'); if(!el||e.defaultPrevented)return;
    const c=el.getAttribute('onclick')||''; let m=/^(?:menu27\(\);)?nav\('(\w+)'\);?$/.exec(c); let k=m&&m[1];
    if(!k){m=/^(feeOpen\.add\('[^']+'\);)?nav\('(\w+)'\);?$/.exec(c);if(m){k=m[2];}}
    if(!k&&/^gotoAtt\(/.test(c))k='att';
    if(!k)return;
    e.preventDefault(); e.stopImmediatePropagation(); menu27(false);
    if(k===cur&&/^nav/.test(c)){scrollTo({top:0,behavior:'smooth'});return;}
    const f=el.onclick; go27(()=>f.call(el,e),k);
  },true);
}
/* chuyển trang có hoạt cảnh; hàm nav cũ vẫn chạy y nguyên bên trong */
let vt27=null, enterT27=0;
function enter27(){const h=document.documentElement;h.classList.add('enter27');clearTimeout(enterT27);enterT27=setTimeout(()=>h.classList.remove('enter27'),900);}
function go27(fn,to){
  const h=document.documentElement; if(vt27){try{vt27.skipTransition();}catch(e){}}
  if(!document.startViewTransition||RM27()||document.hidden||to===cur){fn();return;}
  h.dataset.dir=NAV27.indexOf(to)>=NAV27.indexOf(cur)?'f':'b'; h.classList.add('vt27'); h.classList.remove('enter27');
  const t=vt27=document.startViewTransition(()=>{fn();h.classList.remove('enter27');});
  t.finished.catch(()=>{}).then(()=>{if(vt27===t){vt27=null;h.classList.remove('vt27');}}); t.ready.catch(()=>{});
}
/* ---------- 8. HỘP THOẠI: bung từ chỗ vừa bấm, kéo xuống để đóng, trả lại tiêu điểm ---------- */
const ptr27={x:0,y:0}; let mClosed27=0, back27=null;
function dragSheet27(el,close,active){
  let y0=0,x0=0,dy=0,on=false,t0=0;
  el.addEventListener('touchstart',e=>{if(innerWidth>900||(active&&!active())||el.scrollTop>0||e.target.closest('input,textarea,select,.tbl-wrap,.bg-wrap'))return;on=true;dy=0;y0=e.touches[0].clientY;x0=e.touches[0].clientX;t0=performance.now();},{passive:true});
  el.addEventListener('touchmove',e=>{if(!on)return;dy=e.touches[0].clientY-y0;if(dy<0||Math.abs(e.touches[0].clientX-x0)>Math.abs(dy)){if(dy<-6)on=false;dy=Math.max(0,dy);}if(dy>4){el.style.transition='none';el.style.transform='translateY('+dy+'px)';}},{passive:true});
  const end=()=>{if(!on)return;on=false;el.style.transition='';const v=dy/Math.max(1,performance.now()-t0);if(dy>el.offsetHeight*.32||(v>.55&&dy>40)){el.style.transform='';close(dy);}else{el.style.transition='transform .45s var(--sp)';el.style.transform='';}dy=0;};
  el.addEventListener('touchend',end); el.addEventListener('touchcancel',end);
}
function ghost27(root,dy){
  const o=$27('.overlay,.overlay2',root); if(!o||RM27())return;
  const g=o.cloneNode(true); $$27('[id]',g).forEach(x=>x.removeAttribute('id')); g.classList.add('gone27'); g.setAttribute('inert',''); g.removeAttribute('onclick');
  if(dy)g.style.setProperty('--dy',dy+'px'); document.body.appendChild(g); const kill=()=>g.remove(); g.addEventListener('animationend',e=>{if(e.target===g)kill();}); setTimeout(kill,420);
}

/* ---------- 8b. HỒ SƠ HỌC SINH, CHI TIẾT LỚP: đủ thông tin trong một màn hình, không phải cuộn ----------
   Vẫn đúng những mục, những nút như trước, chỉ xếp lại hai cột. */
const kv27=(k,v)=>v?'<div class="f27"><span>'+k+'</span><div>'+v+'</div></div>':'';
function profile27(id){
  const s=studentById(id); if(!s)return;
  const m=curMonth(), cls=classesOfStudent(id), atts=attOfStudentMonth(id,m), outL=outstandingOf(id), owed=sessMoneyOf(outL,s);
  const uninvN=outL.filter(x=>x.state==='none').length, awaitN=outL.length-uninvN;
  const last=DB.payments.filter(p=>p.studentId===id).sort((a,b)=>(b.paidAt||'').localeCompare(a.paidAt||''))[0];
  const scores=DB.scores.filter(x=>x.studentId===id).sort((a,b)=>b.date.localeCompare(a.date));
  const cnt={present:0,late:0,excused:0,absent:0}; atts.forEach(a=>cnt[a.status]!==undefined&&cnt[a.status]++);
  const mks=(DB.makeups||[]).filter(x=>x.sid===id).sort((a,b)=>b.date.localeCompare(a.date));
  const ph=s.parentPhone?phoneDigits(s.parentPhone):'';
  let h='<div class="m-head pf-h" data-k="'+(AVT27[String(s.avatar||'').split('.')[0]]||TONE27.cork)+'">'+avatar(s)+'<div class="pf-n"><div class="m-title">'+H(s.name)+' <span class="bd '+STATUS_BD[s.status]+'">'+STATUS_LABEL[s.status]+'</span></div><div class="pf-s">'+[s.grade,s.subject].filter(Boolean).map(H).join(' · ')+'</div></div><button class="x-btn" data-tip="Đóng (Esc)" onclick="closeModal()">✕</button></div>';
  h+='<div class="pf-g"><div class="pf-c">'
    +kv27('Ca học',cls.length?cls.map(c=>'<span class="tag" style="background:'+c.color+'22;color:'+c.color+'">'+H(c.name)+'</span>').join(''):'—')
    +kv27('Đơn giá',fmtM(s.rate)+' / buổi')
    +kv27('Phụ huynh',H(s.parentName||'—')+(s.parentPhone?'<br><a href="tel:'+ph+'">'+H(s.parentPhone)+'</a> · <a href="https://zalo.me/'+ph+'" target="_blank" data-tip="Mở Zalo của số này">Zalo</a>':''))
    +kv27('SĐT HS',s.phone?'<a href="tel:'+phoneDigits(s.phone)+'">'+H(s.phone)+'</a>':'')
    +'<div class="f27x">'+kv27('Ngày sinh',s.dob?fmtD(s.dob):'')+kv27('Học từ',s.startDate?fmtD(s.startDate):'')+'</div>'
    +kv27('Địa chỉ',H(s.address||''))+kv27('Ghi chú',H(s.note||''))+'</div>';
  h+='<div class="pf-c"><div class="card"><h3>'+ic('calendar')+' '+monthLabel(m).replace('t','T')+'</h3><div class="pf-a">'
    +[['present','Có mặt','g'],['late','Muộn','y'],['excused','Vắng CP','b'],['absent','Vắng KP','r']].map(q=>'<div class="'+q[2]+(cnt[q[0]]?'':' z')+'"><b>'+cnt[q[0]]+'</b>'+q[1]+'</div>').join('')+'</div></div>'
    +'<div class="card pf-m"><h3>'+ic('credit-card')+' Học phí</h3><div class="spread"><div>'+(outL.length?'Chưa thu <b class="no">'+outL.length+' buổi · '+fmtM(owed)+'</b><div class="sub">'+(uninvN?uninvN+' chưa lập phiếu':'')+(uninvN&&awaitN?' · ':'')+(awaitN?awaitN+' chờ thu':'')+'</div>':'<b class="ok">Đã thu đủ</b>')+'</div>'
    +(outL.length?'<button class="btn btn-xs btn-grn" onclick="closeModal(true);feeOpen.add(\''+id+'\');nav(\'fees\')">'+ic('check')+' Mở lưới buổi</button>':'')+'</div>'
    +(last?'<div class="pf-l">Phiếu gần nhất '+fmtD(last.paidAt)+' · '+(last.sessions||(last.sessionKeys||[]).length)+' buổi · '+fmtM(last.amount)+' '+(last.paid?'<span class="bd bd-grn">Đã thu</span>':'<span class="bd bd-amb">Chờ thu</span>')+'</div>':'')+'</div></div></div>';
  if(scores.length)h+='<div class="card pf-sc"><h3>'+ic('bar-chart')+' Điểm kiểm tra gần đây</h3><div class="pf-q">'+scores.slice(0,4).map(sc=>'<div><span class="bd score-bd '+scoreBadge(sc.score)+'">'+H(sc.score)+'</span><span><b>'+H(sc.title)+'</b><small>'+fmtD(sc.date)+'</small></span></div>').join('')+'</div></div>';
  if(mks.length)h+='<div class="card pf-mk"><h3>'+ic('clock')+' Buổi dạy bù</h3><div class="pf-q">'+mks.slice(0,6).map(x=>{const cm=classById(x.classId);return '<div><span><b>Vắng '+fmtD(x.date)+'</b><small>'+(cm?H(cm.name):'')+'</small></span><span class="flex">'
      +(x.status==='done'?'<span class="bd bd-grn">Đã bù '+(x.doneDate?fmtDShort(x.doneDate):'')+'</span><button class="btn btn-xs btn-ghost" data-tip="Chuyển lại chờ bù" onclick="mkDone(\''+x.id+'\',false)">↺</button>':'<span class="bd bd-amb">Chờ bù</span><button class="btn btn-xs btn-grn" data-tip="Đã dạy bù xong" onclick="mkDone(\''+x.id+'\',true)">✓</button>')
      +'<button class="btn btn-xs btn-ghost" data-tip="Xoá ghi nhớ này" onclick="mkDel(\''+x.id+'\')">'+ic('trash')+'</button></span></div>';}).join('')+'</div></div>';
  h+='<div class="m-foot"><button class="btn btn-ghost" data-tip="Đổi avatar con vật — kho 192 chiếc, không em nào trùng em nào" onclick="closeModal(true);openAvatarPick(\''+id+'\')">'+ic('image')+' Đổi avatar</button>'
    +'<button class="btn btn-ghost" data-tip="Tổng hợp chuyên cần + điểm + học phí 30 ngày thành nhận xét gửi phụ huynh" onclick="openProgressReport(\''+id+'\')">'+ic('pencil')+' Nhận xét</button>'
    +'<button class="btn btn-ghost" data-tip="4 mẫu tin soạn sẵn: nhắc phí · báo cáo · nhận xét · báo nghỉ" onclick="openMsgTemplates(\''+id+'\')">'+ic('message')+' Mẫu tin nhắn</button>'
    +'<button class="btn btn-ghost" data-tip="Sửa hồ sơ học sinh" onclick="closeModal();openStudentForm(\''+id+'\')">'+ic('pencil')+' Sửa</button>'
    +'<button class="btn btn-pri" onclick="closeModal()">Đóng</button></div>';
  openModal(h,true);
}
function classDetail27(id){
  const c=classById(id); if(!c)return; const stus=(c.studentIds||[]).map(x=>studentById(x)).filter(Boolean), today=todayStr(), cst=classStatusInfo(c), meets=(c.days||[]).includes(new Date().getDay());
  let h=mHead('<span class="tag" style="background:'+c.color+'22;color:'+c.color+'">●</span> '+H(c.name)+' <span class="bd '+cst.bd+'">'+cst.label+'</span>');
  h+='<div class="cd27">'+kv27('Lịch học',daysOf27(c)+' · '+H(c.start)+'–'+H(c.end))+kv27('Môn',H(c.subject||''))+kv27('Kỳ học',(c.startDate?fmtD(c.startDate):'—')+' – '+(c.endDate?fmtD(c.endDate):'đang mở'))+kv27('Sĩ số',stus.length+' học sinh')+'</div>';
  h+='<div class="cls-sec-label">Danh sách học sinh</div>'+(stus.length?'<div class="cd-s">'+stus.map(s=>'<div class="stu-cell">'+avatar(s,'av-sm')+'<div><div class="nm" onclick="closeModal(true);openProfile(\''+s.id+'\')">'+H(s.name)+'</div><div class="sub">'+H(s.grade||'')+(s.status!=='active'?' · '+STATUS_LABEL[s.status]:'')+'</div></div></div>').join('')+'</div>':'<div class="muted small">Chưa có học sinh — bấm Sửa để thêm.</div>');
  h+='<div class="m-foot"><button class="btn btn-danger" data-tip="Xoá ca — lịch sử điểm danh vẫn được giữ" onclick="closeModal();delClass(\''+id+'\')">'+ic('trash')+' Xoá</button><button class="btn btn-ghost" onclick="closeModal();openClassForm(\''+id+'\')">'+ic('pencil')+' Sửa</button><button class="btn btn-pri" onclick="closeModal();gotoAtt(\''+today+'\',\''+id+'\')">'+ic('check-circle')+' Điểm danh'+(meets?' hôm nay':'')+'</button></div>';
  openModal(h,stus.length>3);
}
/* phiếu học phí: thu nhỏ vừa màn hình để thấy trọn tờ phiếu */
function fitSlip27(){
  const v=document.getElementById('slipPrev'), w=v&&$27('.slipwrap',v); if(!w||innerWidth<=900)return; w.style.zoom=1; const free=innerHeight-196; w.style.zoom=Math.max(.5,Math.min(1,free/w.offsetHeight)).toFixed(3);
}

/* ---------- 9. BIỂU ĐỒ ĐIỂM: đường cong mềm, chạm từng điểm để xem ---------- */
function scoreChart27(list){
  if(list.length<2)return '';
  const W=640,Hh=210,pL=34,pR=22,pT=30,pB=30,iw=W-pL-pR,ih=Hh-pT-pB,vals=list.map(x=>+x.score);
  let lo=Math.max(0,Math.floor(Math.min(...vals)-.8)),hi=Math.min(10,Math.ceil(Math.max(...vals)+.6)); if(hi-lo<2){hi=Math.min(10,lo+2);lo=Math.max(0,hi-2);}
  const x=i=>pL+i*(iw/(list.length-1)), y=v=>pT+ih-((v-lo)/(hi-lo))*ih;
  const colOf=v=>v>=8?'#0FA573':v>=6.5?'#2E7BFF':v>=5?'#F6A40C':'#F04A3A';
  CHART_PTS=list.map((sc,i)=>({v:+sc.score,l:sc.title,d:fmtD(sc.date),px:x(i),py:y(+sc.score),col:colOf(+sc.score)}));
  const P=CHART_PTS; let d='M'+P[0].px+' '+P[0].py;
  for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],m=(b.px-a.px)*.42;d+=' C'+(a.px+m)+' '+a.py+' '+(b.px-m)+' '+b.py+' '+b.px+' '+b.py;}
  let s='<div class="chart-wrap c27" onmouseleave="chartLeave()"><svg viewBox="0 0 '+W+' '+Hh+'" style="width:100%;display:block"><defs><linearGradient id="cg27" x1="0" x2="1" y1="0" y2="0">'
    +P.map((p,i)=>'<stop offset="'+(i/(P.length-1))+'" stop-color="'+p.col+'"/>').join('')+'</linearGradient><linearGradient id="cf27" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="cm27"><rect width="'+W+'" height="'+Hh+'" fill="url(#cf27)"/></mask></defs>';
  for(let g=lo;g<=hi;g++){const gy=y(g);s+='<line x1="'+pL+'" x2="'+(W-pR)+'" y1="'+gy+'" y2="'+gy+'" stroke="var(--line)"/><text x="'+(pL-10)+'" y="'+(gy+4)+'" font-size="11" fill="var(--ink3)" text-anchor="end">'+g+'</text>';}
  s+='<path class="ar" d="'+d+' L'+P[P.length-1].px+' '+(pT+ih)+' L'+P[0].px+' '+(pT+ih)+' Z" fill="url(#cg27)" mask="url(#cm27)"/>'
    +'<line id="cguide" x1="0" x2="0" y1="'+pT+'" y2="'+(pT+ih)+'" stroke="var(--line3)" stroke-width="1.5" style="display:none"/>'
    +'<path class="ln" pathLength="1" d="'+d+'" fill="none" stroke="url(#cg27)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>';
  P.forEach((p,i)=>{const an=i===0?'start':(i===P.length-1?'end':'middle');
    s+='<circle id="cdot'+i+'" class="dt" style="--k:'+i+'" cx="'+p.px+'" cy="'+p.py+'" r="4.5" fill="var(--s1)" stroke="'+p.col+'" stroke-width="3"/><text class="dt" style="--k:'+i+'" x="'+p.px+'" y="'+(p.py-13)+'" font-size="12.5" font-weight="650" fill="var(--ink)" text-anchor="'+an+'">'+String(p.v).replace('.',',')+'</text>'
      +'<text x="'+p.px+'" y="'+(Hh-8)+'" font-size="11" fill="var(--ink3)" text-anchor="'+an+'">'+fmtDShort(list[i].date)+'</text>';});
  const band=iw/(list.length-1);
  P.forEach((p,i)=>{const rx=Math.max(0,p.px-band/2);s+='<rect x="'+rx+'" y="0" width="'+(Math.min(W,p.px+band/2)-rx)+'" height="'+Hh+'" fill="transparent" style="cursor:pointer" onmouseenter="chartHover('+i+')" onclick="chartHover('+i+')"/>';});
  return s+'</svg><div class="chart-tip" id="chartTip"></div></div>';
}

/* ---------- 10. TÌM NHANH (⌘K): học sinh, lớp, trang — không bắt buộc phải dùng ---------- */
const bare27=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();
let findSel27=0, findList27=[];
function find27(){
  menu27(false); let d=document.getElementById('find27');
  if(!d){
    d=document.createElement('dialog'); d.id='find27';
    d.innerHTML='<div class="f-in">'+ic('search',19)+'<input id="find27in" placeholder="Tìm học sinh, lớp hoặc trang…" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div><div class="f-ls" id="find27ls" role="listbox"></div>';
    document.body.appendChild(d);
    d.addEventListener('click',e=>{if(e.target===d)d.close();const b=e.target.closest('[data-k]');if(b)findGo27(+b.dataset.k);});
    d.addEventListener('pointermove',e=>{const b=e.target.closest('[data-k]');if(b&&+b.dataset.k!==findSel27){findSel27=+b.dataset.k;findMark27();}});
    const i=$27('input',d); i.addEventListener('input',()=>{findSel27=0;findDraw27(i.value);});
    i.addEventListener('keydown',e=>{const n=findList27.length;if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(n){findSel27=(findSel27+(e.key==='ArrowDown'?1:n-1))%n;findMark27(true);}}else if(e.key==='Enter'){e.preventDefault();findGo27(findSel27);}});
  }
  const i=$27('input',d); i.value=''; findSel27=0; findDraw27(''); if(!d.open)d.showModal(); i.focus();
}
function findDraw27(q){
  const b=bare27(q.trim()), hit=t=>!b||b.split(/\s+/).every(w=>bare27(t).includes(w)), out=[];
  const pages=$$27('.sidebar .nav-item').filter(n=>n.style.display!=='none').map(n=>({g:'Trang',t:$27('span',n).textContent.trim(),h:i3(ICO27[n.dataset.page]||'house'),go:()=>go27(()=>nav(n.dataset.page),n.dataset.page)}));
  const stu=DB.students.map(s=>({g:'Học sinh',t:s.name,s:[s.grade,s.subject].filter(Boolean).join(' · '),h:avatar(s,'av-sm'),x:[s.parentName,s.phone,s.parentPhone].join(' '),go:()=>openProfile(s.id)}));
  const cls=DB.classes.map(c=>({g:'Lớp',t:c.name,s:(c.days||[]).slice().sort((a,b)=>(a||7)-(b||7)).map(d=>DAY_SHORT[d]).join(', ')+' · '+(c.start||''),h:'<span class="tag dot" style="background:'+c.color+'22">●</span>',go:()=>classDetail(c.id)}));
  const act=[['Thêm học sinh','plus',()=>openStudentForm()],['Thêm ca học','plus',()=>openClassForm()],['Thêm điểm kiểm tra','plus',()=>openScoreForm()],['Điểm danh hôm nay','check-circle',()=>go27(()=>nav('att'),'att')]].map(a=>({g:'Việc hay làm',t:a[0],h:ic(a[1],17),go:a[2]}));
  (b?[[stu,8],[cls,6],[pages,6],[act,4]]:[[act,4],[pages,20]]).forEach(p=>out.push(...p[0].filter(o=>hit(o.t+' '+(o.s||'')+' '+(o.x||''))).slice(0,p[1])));
  findList27=out; let g='',h='';
  out.forEach((o,i)=>{if(o.g!==g){g=o.g;h+='<div class="f-g">'+g+'</div>';}h+='<button type="button" role="option" data-k="'+i+'"><span class="f-i">'+o.h+'</span><span class="f-t">'+H(o.t)+'</span>'+(o.s?'<span class="f-s">'+H(o.s)+'</span>':'')+'</button>';});
  $27('#find27ls').innerHTML=h||'<div class="f-no">Không tìm thấy “'+H(q)+'”.</div>'; findMark27();
}
function findMark27(sc){$$27('#find27ls [data-k]').forEach(b=>{const on=+b.dataset.k===findSel27;b.classList.toggle('on',on);b.setAttribute('aria-selected',on);if(on&&sc)b.scrollIntoView({block:'nearest'});});}
function findGo27(i){const o=findList27[i];if(!o)return;document.getElementById('find27').close();o.go();}

/* ---------- 12. DỊP LỄ: trang trí lại căn phòng, không đổi cách dùng ----------
   amb: ánh sáng nền trang · acc: màu nhấn · pack: gói đồ 3D (assets27/<tên>.bin) · rain: thứ rơi trong phòng
   bulbs: màu dây đèn · fw: pháo hoa ngoài cửa sổ buổi tối · snow: tuyết ngoài cửa sổ · hi: lời chào */
const lin27=h=>Room27.hexl(h);
/* năm âm lịch theo cách gọi của từng tiếng: Đinh Mùi, Year of the Goat, 정미년 */
const tetHi27=y=>{const c=((y-4)%10+10)%10,k=((y-4)%12+12)%12;return LANG==='en'?'Happy Lunar New Year, Year of the '+['Rat','Ox','Tiger','Cat','Dragon','Snake','Horse','Goat','Monkey','Rooster','Dog','Pig'][k]:LANG==='ko'?'갑을병정무기경신임계'[c]+'자축인묘진사오미신유술해'[k]+'년 새해 복 많이 받으세요':'Chúc mừng năm mới '+canChiOf(y);};
const FESTS27={
  newyear:{room:'newyear',bunt:1,city:1,acc:'#D9921A',amb:['#3F5BD0','#2A3FA0'],bulbs:['#FFD37A','#FFE9B8','#FFC04D'],fw:1,pop:['#FFC531','#FFF2DC','#FF7A6B','#7FA8FF','#FFD98A'],rain:{c:['#FFC531','#FFE2A0','#FFF2DC'],k:5,s:.021,rate:.8},
    bar:['#0A1238','#1B2C80','#070C2A','#24379A'],mood:{hour:21.6,dark:.64,night:.90,grade:{amb:[.58,.64,.92],night:[.87,.95,1.34],lamp:[1.0,.93,.83],flash:1.3,disco:1.15,foil:1}},
    flagC:'#1E3190',flag:['CHÚC MỪNG NĂM MỚI','HAPPY NEW YEAR','새해 복 많이 받으세요'],hi:d=>'Chúc mừng năm mới '+newYear27(d)},
  tet:{room:'tet',bunt:1,acc:'#C8281C',amb:['#FFE595','#FFC94A'],bulbs:['#FF6A3D','#FFC531'],fw:1,pop:['#FFC51F','#FF5A3D','#FFE384','#D92B1D','#FF9DB4'],rain:{c:['#FFC51F','#FFD755','#FFE384'],k:1,s:.024,r:.8,rate:1.1},
    tone:{calendar:'#F0503A',piggy:'#F5708F',clock:'#E9973A',paper:'#F2B12A',notebook:'#2FA57E',cork:'#F08A3C',binders:'#2FA57E',books:'#1F9A8C',gear:'#D98A3C',laptop:'#E4574A',phone:'#2FA57E',house:'#F08A3C',shield:'#2FA57E'},
    bar:['#5E0F08','#A3231A','#3E0803','#C93423'],mood:{hour:8.8,hourN:20.8,dark:0,night:.90,lamp:.10,grade:{amb:[1.10,.72,.44],night:[.80,.84,1.05],lamp:1.30,pale:.045}},
    flagC:'#FFE08A',flag:['CHÚC MỪNG NĂM MỚI','HAPPY NEW YEAR','새해 복 많이 받으세요'],hi:d=>tetHi27(tetYearOf(d))},
  valentine:{room:'valentine',bunt:1,sky:['#7C78DC','#FF9DB4','#FFD29E','#8E4C7E'],acc:'#C81E4A',amb:['#FFD9C2','#FFB3C6'],bulbs:['#FFB08A','#FF9DB6'],rain:{c:['#E3264F','#FF8FAB','#FFC4D0'],k:1,s:.026,r:.9,rate:1.1},pop:['#E3264F','#FF9DB6','#FFFFFF','#F2B96A'],
    tone:{calendar:'#F0506E',piggy:'#F5708F',clock:'#C98AD0',paper:'#F2B14A',notebook:'#4FB58A',cork:'#F0905C',binders:'#D9608A',books:'#4FB58A',gear:'#C98AD0',laptop:'#B565C9',phone:'#D9608A',house:'#F0905C',shield:'#4FB58A'},
    bar:['#3B0718','#8A1638','#270410','#B02850'],mood:{hour:17.5,hourN:20.8,dark:.16,night:.90,lamp:.80,grade:{amb:[1.0,.66,.62],night:[.92,.74,1.06],lamp:1.18,pale:.07}},
    flag:['VALENTINE VUI VẺ','BE MY VALENTINE','해피 밸런타인데이'],hi:()=>'Valentine ngọt ngào'},
  phunu83:{acc:'#D6336C',bg:'#FFA3C0',paint:['#F4679A','#EC5C90','#FFF0DC','#FFC83A'],amb:['#FFF0D2','#FFC0D4'],bulbs:['#FF8FB1','#FFE08A'],rain:{c:['#FF9DBB','#FFC9D8','#FFFFFF'],k:1,s:.030,r:.9,rate:1.3},hi:()=>'Chúc mừng Quốc tế Phụ nữ 8/3'},
  phunu2010:{acc:'#C2418C',bg:'#F2A3CF',paint:['#C863C4','#BE59BA','#FFE3F0','#FF8FB8'],amb:['#FFE9D8','#F9C2E0'],bulbs:['#FF9DC4','#D9C2FF'],rain:{c:['#F7A8C9','#FFFFFF','#E7C4FF'],k:1,s:.030,r:.9,rate:1.3},hi:()=>'Chúc mừng Ngày Phụ nữ Việt Nam 20/10'},
  gioto:{acc:'#B4552D',bg:'#F0B27C',paint:['#D9783A','#D06F33','#8E2F1D','#FFC83A'],amb:['#FFF0CF','#F8CFA4'],hi:()=>'Giỗ Tổ Hùng Vương, mùng 10 tháng Ba'},
  thongnhat:{acc:'#D8341F',bg:'#FF9C78',paint:['#E5402F','#DB3828','#FFC83A','#FFF0DC'],amb:['#FFF0C0','#FFC0A2'],bulbs:['#FF4B3E','#FFD23F'],fw:1,rain:{c:['#FFD23F','#FF5A3D'],k:5,s:.030,rate:1.1},hi:()=>'Mừng ngày thống nhất 30/4 và Quốc tế Lao động 1/5'},
  thieunhi:{acc:'#1E88E5',bg:'#6CC2FF',paint:['#22B4DE','#1BABD5','#FF7A5C','#FFC83A'],amb:['#FFF3B5','#9AD8FF'],bulbs:['#FF6A4D','#FFC531','#35C08B','#4A86FF'],pop:['#FF7A5C','#FFC531','#35C08B','#4A86FF'],hi:()=>'Vui Tết Thiếu nhi 1/6'},
  giadinh:{acc:'#0E9F6E',bg:'#8AD6A6',paint:['#3DB57C','#35AB73','#FFF0DC','#FF8067'],amb:['#FFF1D2','#B4E8C6'],rain:{c:['#FF8FA3','#FFC2CC'],k:2,s:.026,rate:.8},hi:()=>'Ngày Gia đình Việt Nam 28/6'},
  hanthuc:{acc:'#3A9D6E',bg:'#A0D898',paint:['#6DBB55','#64B14C','#FFF6D8','#FF9DB0'],amb:['#FFF6D8','#C4EAB8'],hi:()=>'Tết Hàn thực, mùng 3 tháng Ba'},
  phatdan:{acc:'#C98A16',bg:'#FFCB62',paint:['#F2A21E','#E99916','#F58FB4','#F58FB4'],amb:['#FFF7DA','#FFDF98'],bulbs:['#FFD98A','#FFB3CF'],rain:{c:['#FFC4DB','#FFFFFF'],k:1,s:.032,r:1,rate:.9},hi:()=>'Mùa Phật đản an lành'},
  doanngo:{acc:'#C2410C',bg:'#F2B455',paint:['#E58F24','#DC861B','#3F9D5A','#E0452F'],amb:['#FFF3CF','#F8CF8C'],hi:()=>'Tết Đoan Ngọ, mùng 5 tháng Năm'},
  vulan:{acc:'#C2415D',bg:'#FFA2B2',paint:['#E8556F','#DF4B66','#FFF0E6','#FFC83A'],amb:['#FFF2DE','#FFC4CE'],rain:{c:['#E5506B','#FF9DAE','#FFFFFF'],k:1,s:.030,r:.95,rate:1.1},hi:()=>'Mùa Vu Lan báo hiếu'},
  quockhanh:{acc:'#D8341F',bg:'#FF9A74',paint:['#E5402F','#DB3828','#FFC83A','#FFF0DC'],amb:['#FFF0B8','#FFBE9E'],bulbs:['#FF4B3E','#FFD23F'],fw:1,rain:{c:['#FFD23F'],k:5,s:.032,rate:1.1},hi:()=>'Mừng Quốc khánh 2/9'},
  khaigiang:{acc:'#2E7BFF',bg:'#7ABBFF',amb:['#FFEFC6','#A2D2FF'],pop:['#FF7A5C','#FFC531','#4A86FF'],hi:()=>'Chào năm học mới'},
  trungthu:{acc:'#E07B12',bg:'#FFB252',paint:['#4A4FC4','#4247B8','#FF8A3D','#FFC83A'],amb:['#FFF0C0','#FFCD88'],bulbs:['#FF8A3D','#FFC531','#FF5A3D'],moon:true,hi:()=>'Trung thu trăng tròn, vui phá cỗ'},
  halloween:{acc:'#E8590C',bg:'#FF9C4C',paint:['#6F48BC','#663FB2','#FF8A2A','#3BB273'],amb:['#FFE6B8','#FFBE88'],bulbs:['#FF7A1F','#9B6BFF'],hi:()=>'Halloween vui vẻ'},
  nhagiao:{acc:'#0E8F63',bg:'#8AD6B2',paint:['#1FA37A','#199A72','#FFC83A','#FF8067'],amb:['#FFF0DC','#B2E6CC'],bulbs:['#FFD98A','#FF9DBB'],rain:{c:['#FF9DBB','#FFE08A','#FFFFFF'],k:1,s:.030,r:.9,rate:1.2},hi:()=>'Tri ân thầy cô 20/11'},
  noel:{room:'noel',bunt:1,acc:'#C62828',amb:['#FFD9B8','#FBE3CF'],bulbs:['#FFC873','#FFB45A'],snow:1,tone:{calendar:'#F0604F',piggy:'#EE7F88',clock:'#C98A4B',notebook:'#3DAA78',cork:'#E8A24E',binders:'#3DAA78',books:'#3DAA78',gear:'#C98A4B',laptop:'#E8655F',phone:'#E8A24E',house:'#E8A24E',shield:'#3DAA78'},bar:['#3A0B10','#5E1016','#260609','#7A161D'],mood:{hour:20.4,dark:.64,night:.90,grade:{amb:[.74,.54,.38],night:[.62,.68,.96],lamp:1.16,fire:1.45}},
    flag:['GIÁNG SINH AN LÀNH','MERRY CHRISTMAS','메리 크리스마스'],hi:()=>'Giáng sinh an lành'},
  bday:{acc:'#D6336C',bg:'#FFA3C6',paint:['#F571A8','#EE679F','#8FD3FF','#FFC83A'],amb:['#FFF1CC','#FFC2D8'],bulbs:['#FF8FB1','#FFC531','#8FD3FF'],pop:['#FF9FB6','#FFC531','#A48BFF','#8FE0BE'],hi:()=>'Chúc mừng sinh nhật'}
};
const newYear27=d=>{d=d||todayStr();return +d.slice(5,7)===12?+d.slice(0,4)+1:+d.slice(0,4);};
function fest27(key,dateOpt){
  const h=document.documentElement, f=key?FESTS27[key]:null, S=Room27.S; FEST27=f?Object.assign({key:key,date:dateOpt||todayStr()},f):null;
  if(f){h.dataset.fest=key;h.style.setProperty('--acc',f.acc);}else{delete h.dataset.fest;h.style.removeProperty('--acc');} if(f&&f.bg)h.style.setProperty('--bg',f.bg);else h.style.removeProperty('--bg');
  /* dịp nhỏ dùng phòng ngày thường sơn lại: màu trang, màu tường và sân khấu chào mừng cùng một tông */
  {const w=f&&f.paint?[1,3,5].map(i=>parseInt(f.paint[0].slice(i,i+2),16)):null,m=k=>w.map(v=>Math.round(v*k)).join(','),V=w?{'--tuong':f.paint[0],'--st0':'rgb('+m(.12)+')','--st1':'rgb('+m(.50)+')','--stv':m(.10),'--stb':m(.30),'--stp':'color-mix(in srgb,'+f.bg+' 26%,#fff)','--stq':'color-mix(in srgb,'+f.bg+' 14%,#fff)','--onacc':'color-mix(in oklab,'+f.acc+' 46%,#120A24)'}:{};
   ['--tuong','--st0','--st1','--stv','--stb','--stp','--stq','--onacc'].forEach(k=>V[k]?h.style.setProperty(k,V[k]):h.style.removeProperty(k));}
  /* logo đội mũ theo dịp: mũ Noel, nón tiệc, chùm mai, trái tim, bó hồng */
  {const k=({noel:'noel',newyear:'newyear',tet:'tet',valentine:'valentine',phunu83:'hoa',phunu2010:'hoa',nhagiao:'hoa',vulan:'hoa',bday:'newyear'})[f?key:'']; if(k){h.dataset.mu=k;h.style.setProperty('--mu','url('+(location.protocol==='file:'?A27[1]:A27[0])+'mu-'+k+'.webp'+VER27+')');}else{delete h.dataset.mu;h.style.removeProperty('--mu');}}
  if(f&&f.bunt){h.dataset.bunt='1';h.style.setProperty('--bunt','url('+(location.protocol==='file:'?A27[1]:A27[0])+'bunting-'+key+'.webp'+VER27+')');}else delete h.dataset.bunt;
  S.grade=f&&f.mood?f.mood.grade:null; S.fwOn=f&&f.fw?1:0; S.snow=f&&f.snow?1:0; S.city=f&&f.city?1:0; S.sky=f&&f.sky||null; S.flagC=f&&f.flagC||null; S.rain=f&&f.rain?Object.assign({},f.rain,{c:f.rain.c.map(lin27)}):null; if(!S.rain)S.bits.length=0;
  if(f&&f.bulbs){const B=f.bulbs.map(lin27);S.bulbC=i=>B[i%B.length];S.bulb=(i,t)=>.45+.75*Math.pow(.5+.5*Math.sin(t*1.7-i*1.26),2);}else S.bulbC=S.bulb=null;
  if(S.ok){ if(f&&f.fw)Room27.F.flashLayer(); Room27.fest(f&&f.pack||'',f&&f.room||'').then(()=>{Room27.F.paint(FEST27&&FEST27.paint);if(key==='newyear')Room27.F.year(newYear27(FEST27&&FEST27.date)); if(key==='tet'){const mui=/Mùi$/.test(canChiOf(tetYearOf(FEST27.date)));['de','dehead'].forEach(n=>Room27.show(n,mui));Room27.show('basket',false);}roomSync27();if(FEST27&&FEST27.pop&&!S.popped){S.popped=1;setTimeout(()=>pop27(),900);}}); }
  room27(); roomSync27(); count27();
}
/* pháo giấy: hai chùm từ hai góc bàn */
function pop27(one){ if(landOn27())return; const S=Room27.S, f=FEST27; if(!f||!f.pop||!S.ok||S.view!=='room')return; const c=f.pop.map(lin27); Room27.F.burst(one===true?90:70,-1.30,1.16,1.02,c); if(one!==true)Room27.F.burst(70,2.6,1.1,.8,c); Room27.act('popper',true); }
/* Năm mới: đếm ngược tới giao thừa; xem trước pháo hoa bất cứ giờ nào */
let ct27=0;
function count27(){
  clearInterval(ct27); const old=document.getElementById('ny27'); if(old)old.remove(); if(!FEST27||FEST27.key!=='newyear')return;
  const host=document.getElementById('rm27'); if(!host)return; const el=document.createElement('div'); el.id='ny27'; if(innerWidth<=900){el.className='out';host.after(el);}else host.appendChild(el);
  el.innerHTML='<div class="ny-t"></div><button type="button" class="btn btn-sm" aria-label="'+tTxt('Bắn pháo hoa')+'">'+ic('zap',15)+'<span>'+tTxt('Bắn pháo hoa')+'</span></button>'; $27('button',el).onclick=show27;
  const y=newYear27(FEST27.date===todayStr()?null:FEST27.date), t=$27('.ny-t',el); let last='';
  const draw=()=>{ if(!el.isConnected){clearInterval(ct27);return;} const left=new Date(y,0,1)-new Date(); let q;
    if(left>0){const s=Math.floor(left/1000),D=Math.floor(s/86400),p=v=>'<b>'+pad(v)+'</b>';q='<span>'+tTxt('Đón')+' '+y+' '+tTxt('sau')+'</span>'+(D?'<span class="d"><b>'+D+'</b> '+tTxt('ngày')+'</span>':'')+'<span class="c">'+p(Math.floor(s%86400/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60)+'</span>';if(s===0)setTimeout(()=>{dayTick27();show27();pop27();},1050);}
    else q='<span class="y">'+tTxt('Chào năm mới')+' '+y+'</span>'; if(q!==last){last=q;t.innerHTML=q;} };
  draw(); ct27=setInterval(draw,500);
}
/* qua nửa đêm khi app còn mở: ngày trên lịch, ca hôm nay và trang trí lễ đổi theo ngay */
let day27='';
function dayTick27(){ const t=todayStr(); if(!day27){day27=t;return;} if(t===day27)return; day27=t; if(!HOL_PREVIEW)applyFestive(); roomSync27(); if(cur==='dash'&&!$27('#modalRoot .modal')&&!landOn27()&&!$27('#gateRoot .gate'))rerender(); }
let shT27=0;
function show27(){
  const S=Room27.S,F=Room27.F; if(!S.ok||S.lapse)return; F.flashLayer(); clearTimeout(shT27);
  /* đang ban ngày thì tua nhanh tới tối rồi mới bắn, xong tua về giờ thật; đang đêm thì bắn luôn */
  const H=()=>{const d=new Date();return d.getHours()+d.getMinutes()/60;},day=!(FEST27&&FEST27.mood)&&H()>5.2&&H()<18.4; if(day&&(S.hour===undefined||S.hour===null))F.lapse(20.6,1.7); S.partyG=1; S.fwOn=2; pop27();
  shT27=setTimeout(()=>{S.fwOn=FEST27&&FEST27.fw?1:0;if(day)F.lapse(H(),1.7,()=>{S.hour=null;});S.partyG=party27();},13000); F.wake();
}
/* buổi tối dịp có pháo hoa: phòng tắt bớt đèn để thấy ánh sáng ngoài cửa sổ */
function party27(){const h=new Date().getHours();return FEST27&&FEST27.fw&&!FEST27.mood&&(h>=18||h<5)?.75:0;}

/* ---------- 11. NỐI VÀO APP ---------- */
(function(){
  /* phiếu học phí mới: xem trong app, in ra, và trang phụ huynh mở từ liên kết */
  const st27=document.createElement('style'); st27.textContent=SLIP27; document.head.appendChild(st27);
  printSlips=function(inner){
    const w=window.open('','_blank'); if(!w){toast('Trình duyệt chặn cửa sổ mới — hãy cho phép popup');return;}
    w.document.write('<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght,ROND@6..144,400..800,0..100&display=swap" rel="stylesheet"><title>Phiếu học phí – '+H(DB.settings.name||'TEdu')+'</title><style>body{background:#DCE5FF;margin:0;padding:20px;-webkit-print-color-adjust:exact;print-color-adjust:exact}@page{margin:10mm}@media print{body{background:#fff;padding:0}}'+SLIP_CSS+SLIP27+'.slip-stamp{animation:none!important;opacity:.94;transform:rotate(-11deg)}</style></head><body>'+inner+'<script>window.onload=function(){(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){setTimeout(function(){window.print();},350);});};<\/script></body></html>');
    w.document.close();
  };
  if(/^#pslip=/.test(location.hash||'')){document.getElementById('landing').remove();return;}
  const _render=render,_renderDash=renderDash,_open=openModal,_close=closeModal,_conf=openConfirm2,_closeC=closeConfirm2,_dark=applyDark,_tr=translateDOM,_set=setAttStatus,_all=attAll,_enter=enterApp,_ai=aiRepaint,_ccb=classCardToggle;
  renderDash=renderDash27; scoreChartSVG=scoreChart27; openProfile=profile27; classDetail=classDetail27;
  const _slip=openPaymentSlip,_note=payNoteInput;
  openPaymentSlip=function(id){ _slip(id);
    /* lời nhận xét dài phải đọc được hết, nên ô nhập cao ba dòng */
    const v=document.getElementById('slipPrev'), old=v&&$27('input.inp',v.closest('.modal')); if(old){const t=document.createElement('textarea');t.className='inp';t.rows=3;t.value=old.value;t.setAttribute('oninput',old.getAttribute('oninput'));t.placeholder='VD: Em tiến bộ nhiều ở phần hình học';t.addEventListener('keydown',e=>{if(e.key==='Enter')e.preventDefault();});old.replaceWith(t);}
    fitSlip27(); }; payNoteInput=function(a,b){_note(a,b);fitSlip27();}; addEventListener('resize',fitSlip27); countUp=function(){};
  /* nhãn cho trình đọc màn hình cũng đổi theo ngôn ngữ */
  const aria27=r=>$$27('[aria-label]',r||document.body).forEach(e=>{const c=e.getAttribute('aria-label');if(e.__viA===undefined||(c!==e.__enA&&c!==e.__viA))e.__viA=c;const v=LANG==='vi'?e.__viA:tTxt(e.__viA);e.__enA=v;if(v!==c)e.setAttribute('aria-label',v);});
  let lastPage='';
  render=function(p){ const same=p===lastPage; lastPage=p; if(!same)enter27(); _render(p); enh27(document.getElementById('page-'+p)); placeRoom27(p); roomSync27(); glide27(); tabs27(); };
  /* mở điểm danh từ một ca học: hàm cũ tự đổi trang, không qua render, nên món đồ 3D và thanh chọn phải được gọi theo */
  const _goto=gotoAtt; gotoAtt=function(d,c){ const same=cur==='att'; _goto(d,c); lastPage='att'; if(!same)enter27(); enh27(document.getElementById('page-att')); placeRoom27('att'); roomSync27(); glide27(); tabs27(); };
  /* điểm trong tin nhắn gửi phụ huynh cũng viết 7,25 */
  const dec=f=>function(){return f.apply(this,arguments).replace(/(\d)\.(\d{1,2})(?!\d)/g,'$1,$2');}; msgReport=dec(msgReport); msgProgress=dec(msgProgress);
  /* đổi trạng thái một em: nền màu trượt sang nút mới thay vì nhảy */
  const keep=(fn)=>{const a=document.activeElement, on=a&&a.getAttribute&&a.getAttribute('onclick'); fn(); if(on){const b=$$27('[onclick]').find(x=>x.getAttribute('onclick')===on); if(b)b.focus({preventScroll:true});}};
  const thumbs=()=>{const m={};$$27('#page-att .att-btns').forEach((w,i)=>{const o=$27('[class*=on-]',w);if(o)m[i]={l:o.offsetLeft,w:o.offsetWidth};});return m;};
  const slide=(m)=>{if(RM27())return;$$27('#page-att .att-btns').forEach((w,i)=>{const o=$27('[class*=on-]',w),a=m[i];if(!o||!a||a.l===o.offsetLeft)return;try{o.animate([{transform:'translateX('+(a.l-o.offsetLeft)+'px) scaleX('+(a.w/o.offsetWidth)+')'},{transform:'none'}],{duration:420,easing:getComputedStyle(document.documentElement).getPropertyValue('--sp').trim()||'ease-out',pseudoElement:'::before'});}catch(e){}});};
  setAttStatus=function(a,b){const m=thumbs();keep(()=>_set(a,b));slide(m);}; attAll=function(s){const m=thumbs();keep(()=>_all(s));slide(m);};
  /* hộp thoại */
  document.addEventListener('pointerdown',e=>{ptr27.x=e.clientX;ptr27.y=e.clientY;},true);
  openModal=function(h,z){
    const root=document.getElementById('modalRoot'), had=!!root.firstChild||performance.now()-mClosed27<80;
    if(!had)back27=document.activeElement; $$27('.gone27').forEach(x=>x.remove());
    _open(h,z); const o=$27('.overlay',root), m=$27('.modal',root); if(!m)return;
    enh27(root); tone27(m); m.setAttribute('role','dialog'); m.setAttribute('aria-modal','true');
    if(had)o.classList.add('swap27'); else if(ptr27.x||ptr27.y){const r=m.getBoundingClientRect();m.style.setProperty('--ox',(ptr27.x-r.left)+'px');m.style.setProperty('--oy',(ptr27.y-r.top)+'px');}
    if(innerWidth<=900){const f=document.activeElement;if(f&&f.closest('.modal'))f.blur();dragSheet27(m,dy=>{closeModal();});}
  };
  closeModal=function(f){
    const root=document.getElementById('modalRoot'), had=$27('.overlay',root), snap=had?root.cloneNode(true):null;
    _close(f); if(had&&!root.firstChild){mClosed27=performance.now(); setTimeout(()=>{if(!root.firstChild){ghost27(snap);if(back27&&back27.isConnected)back27.focus({preventScroll:true});back27=null;}},0);}
  };
  document.addEventListener('keydown',e=>{
    if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();const a=document.getElementById('app');if(a&&a.style.display!=='none'&&!$27('.gate'))find27();}
    if(e.key==='Escape')menu27(false);
    if(e.key==='Tab'){const m=$27('#confirm2 .confirm-box')||$27('#modalRoot .modal');if(!m)return;const f=$$27('a[href],button,input,select,textarea,[tabindex]',m).filter(x=>!x.disabled&&x.offsetParent!==null);if(!f.length)return;const a=f[0],z=f[f.length-1];if(!m.contains(document.activeElement)){e.preventDefault();a.focus();}else if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}}
  });
  translateDOM=function(r){_tr(r);aria27(r);relabel27();}; const _lang=setLang; setLang=function(l){_lang(l);koFont27();roomSync27();{const e=$27('.hi27');if(e&&FEST27)e.textContent=tTxt(FEST27.hi(FEST27.date));}if(ldOn27){Show27.drawn='';Room27.wake();}};
  applyDark=function(on,a){_dark(on,a);room27();};
  toggleDark=function(){const on=!document.body.classList.contains('dark');try{localStorage.setItem('tedu_dark',on?'1':'0');}catch(e){} const f=()=>applyDark(on,false);
    if(document.startViewTransition&&!RM27()){const h=document.documentElement;h.classList.add('dk27');h.style.setProperty('--dx',(ptr27.x||innerWidth/2)+'px');h.style.setProperty('--dyy',(ptr27.y||innerHeight/2)+'px');document.startViewTransition(f).finished.catch(()=>{}).then(()=>h.classList.remove('dk27'));}else f();
    toast(on?'Đã bật chế độ tối':'Đã về chế độ sáng');};
  classCardToggle=function(id){const el=document.getElementById('ccb_'+id);if(el&&!$27('.ccb-in',el)){const w=document.createElement('div');w.className='ccb-in';while(el.firstChild)w.appendChild(el.firstChild);el.appendChild(w);el.offsetHeight;}_ccb(id);};
  new MutationObserver(ms=>{let head=false;for(const m of ms)for(const n of m.addedNodes)if(n.nodeType===1&&!n.closest('.slipwrap,#slipPrev,#nlCard,#pnCard,#bdayCard')){enh27(n);if(n.classList.contains('ph'))head=true;}
    /* trang tự vẽ lại (không qua render): trả món đồ 3D về đầu trang ngay trong cùng khung hình */
    if(head&&Room27.S.ok&&!Room27.S.cv.isConnected){placeRoom27(cur);roomSync27();}}).observe(document.body,{childList:true,subtree:true});
  applyBirthday=function(d){const bd=bdayDateOf(),t=d||todayStr();if(!bd||t.slice(5)!==bd.slice(5))return false;fest27('bday',t);let seen=false;try{seen=!!localStorage.getItem('tedu_bday_'+t.slice(0,4));}catch(e){}if(!seen)bdayOpenCard(t,false);return true;};
  applyHolidayTheme=function(d){const q=activeHoliday(d);fest27(q?q.key:'',d);return q?q.key:null;};
  holPreview=function(k){HOL_PREVIEW=k||'';holClear();if(!k)applyFestive();else fest27(k,HOL_PREVIEW_DATE||'');if(cur==='dash')rerender();const e=document.getElementById('admThemeNow');if(e)e.textContent=k?'Đang xem: '+(HOL_NAMES[k]||k):'';};
  /* trang giới thiệu mới nhận luôn tên của trang cũ, nên mọi chỗ gọi tới nó vẫn chạy như trước */
  const newL=document.getElementById('landing');
  $$27('.ld .lang-btn').forEach(b=>b.classList.toggle('on',b.dataset.l===LANG));
  new MutationObserver(()=>{const v=newL.style.display!=='none';document.body.classList.toggle('at-land',v);if(v!==ldOn27){landing27(v);stage27();}}).observe(newL,{attributes:true,attributeFilter:['style']});
  ldOn27=newL.style.display!=='none'; document.body.classList.toggle('at-land',ldOn27); bar27();
  addEventListener('scroll',()=>{if(ldOn27){Show27.scroll();Room27.wake();}},{passive:true}); addEventListener('resize',()=>{if(ldOn27){Show27.scroll();Room27.wake();}}); $$27('.ld-nav button').forEach(b=>b.addEventListener('click',()=>Show27.go(+b.dataset.go)));
  const _gate=showGate; showGate=function(k,x){_gate(k,x);gate27=k||'';const g=$27('#gateRoot .gate');if(g&&k!=='loading')g.classList.add('board27');stage27();};
  {const g=$27('#gateRoot .gate');if(g&&!/gate-spin|Đang/.test(g.textContent+g.innerHTML))g.classList.add('board27');else if(g)gate27='loading';}
  const _demo=enterDemo; enterDemo=function(){if($27('#gateRoot .gate.r3d')&&!Show27.busy)Show27.leave(_demo);else _demo();};
  /* ?chao: mở thẳng trang chào mừng, kể cả khi đang xem trước một ngày lễ */
  if(/[?&]chao\b/.test(location.search))setTimeout(()=>{showGate(null);showLanding();},80);
  shell27(); Tip27.init(); room27(); setInterval(room27,300000); dayTick27(); setInterval(dayTick27,20000); setTimeout(bootRoom27);   /* chờ app đọc sổ xong mới biết hôm nay là dịp nào, tải đúng căn phòng của dịp đó */
  document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.rm-nav button');if(b)pickRoom27(b.dataset.k);});
})();
