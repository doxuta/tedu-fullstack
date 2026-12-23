/* Phần dùng chung của các kịch bản:
   P=noel   xem trước một dịp lễ (mặc định newyear), P=thuong là phòng ngày thường
   T=2027-01-15T10:00   giả ngày giờ */
export const trang=(q='')=>'http://localhost:8899/TEdu-27.html?preview='+(process.env.P||'newyear')+q;
export async function giaNgay(g){
  if(process.env.T)await g.evaluateOnNewDocument(t=>{const R=Date,off=new R(t)-new R();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;},process.env.T);
}
