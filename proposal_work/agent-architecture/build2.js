const B=require('./build1.js'); const {p,L,SUB,EST,N,DV}=B;
const {C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend}=L;

/* ---------- 4 · HLD, the whole system ---------- */

// one segment, with the arrowhead at the true end regardless of direction
function seg(s,x1,y1,x2,y2,col,wt,head){
 const o={x:Math.min(x1,x2),y:Math.min(y1,y2),w:Math.abs(x2-x1),h:Math.abs(y2-y1),
   line:{color:col,width:wt}};
 if(x2<x1) o.flipH=true;
 if(y2<y1) o.flipV=true;
 if(head) o.line.endArrowType='triangle';
 s.addShape('line',o);
}
// a route through waypoints; head only on the final leg
function route(s,pts,col,wt){
 for(let k=0;k<pts.length-1;k++)
  seg(s,pts[k][0],pts[k][1],pts[k+1][0],pts[k+1][1],col,wt,k===pts.length-2);
}
function hld(s,withNFR){
 T(s,'altitude 1 · the whole system',withNFR?'The same picture, with every acceptance bar marked where it is enforced':'One governed path, drawn end to end',
   withNFR?'Blue marks a bar Adobe set in the BRD. Orange marks one we propose and are happy to be challenged on.'
          :'Numbered arrows carry the data that passes and the action taken — listed beneath the diagram. Dashed outlines are Adobe systems that already exist.');
 const GAP=0.44, BW=(W-2*M-3*GAP)/4;
 // the acceptance-bar page carries a tag row above each band, so its bands sit lower
 const PAD3=withNFR?0.56:0.24, PAD2=withNFR?0.56:0.24;
 const B3=withNFR?1.90:1.60, H3=1.02, HH=0.46;
 const B2=withNFR?3.80:3.02, H2=0.74;
 const B1=withNFR?5.14:4.16, H1=withNFR?0.72:0.76;
 const X=k=>M+k*(BW+GAP);
 const bandbg=(y,h,t,sub,col,pad)=>{
  s.addShape('rect',{x:M,y:y-pad,w:W-2*M,h:h,fill:{color:'FCFAF7'},line:{color:C.line,width:0.75}});
  s.addText(t,{x:M+0.09,y:y-pad+0.02,w:4.0,h:0.20,fontSize:7,bold:true,color:col,charSpacing:0.8,fontFace:BODY,margin:0});
  s.addText(sub,{x:W-M-4.3,y:y-pad+0.02,w:4.2,h:0.20,fontSize:7,color:C.mute,italic:true,align:'right',fontFace:BODY,margin:0});};
 bandbg(B3,H3+PAD3+0.10,'3 · AGENTS AND SURFACES','new, or an extension of what Adobe has',C.newb,PAD3);
 bandbg(B2,H2+PAD2+0.10,'2 · GOVERNED ACCESS','new — one permission-checked tool surface',C.ext,PAD2);
 bandbg(B1,H1+0.34,'1 · ADOBE FOUNDATION','exists today · we validate and build on it',C.exist,0.24);
 node(s,X(0),B3,BW,H3,'Microsoft 365 Copilot','The single front door, inside Teams and M365. Answers land in Teams, Outlook and PowerPoint.',C.newb,{th:0.26,ts:9,ss:7.2});
 node(s,X(1),B3,BW,H3,'Intent router','Works out what was asked, then picks the capability that answers it — or hands off.',C.newb,{th:0.26,ts:9,ss:7.2});
 node(s,X(2),B3,BW,HH,'Four capability skills','Pipeline · retention · accounts · analyst ops',C.newb,{th:0.24,ts:8.6,ss:6.8});
 node(s,X(2),B3+HH+0.10,BW,HH,'Knowledge hubs','Claude Projects, one governed template',C.ext,{th:0.24,ts:8.6,ss:6.8});
 node(s,X(3),B3,BW,H3,'Artifacts and answer surfaces','Deck, dashboard or email — each figure stamped with source, freshness and confidence.',C.newb,{th:0.26,ts:9,ss:7.2});
 const AV=W-2*M-2*0.50;                     // three boxes, two 0.50 gaps
 const b2w=[AV*0.375,AV*0.310,AV*0.315];
 const b2x=[M, M+b2w[0]+0.50, M+b2w[0]+b2w[1]+1.00];
 node(s,b2x[0],B2,b2w[0],H2,'Governed access surface','Approved query library and governed functions as one tool surface. No free-form SQL.',C.ext,{th:0.26,ts:9,ss:7});
 node(s,b2x[1],B2,b2w[1],H2,'Business context repository','Dictionary, KPI lineage and approved concepts — the meaning layer.',C.ext,{th:0.26,ts:9,ss:7});
 node(s,b2x[2],B2,b2w[2],H2,'Identity and access enforcement','Caller identity bound per request; filters applied inside the warehouse.',C.sec,{th:0.26,ts:9,ss:7});
 const b1=[['Unity Catalog','row/column security, lineage'],['Entra ID','caller identity'],
   ['Serverless SQL Warehouse','executes the approved query'],['L2 / L3 governed views','425 conformed tables'],
   ['Source systems','Dynamics · Chorus · Anaplan · VIPMP'],['Power BI · 52 dashboards','the estate this relieves']];
 const b1w=(W-2*M-5*0.16)/6, b1x=k=>M+k*(b1w+0.16);
 b1.forEach((q,i)=>node(s,b1x(i),B1,b1w,H1,q[0],q[1],C.exist,{th:0.24,ts:7.6,ss:6.5,dash:'dash'}));
 const TR3=B3-0.30, TR2=B2-0.30;
 const TOP2=withNFR?TR2:B2;              // a tag sits above the band-2 boxes on the bar page
 const yS=B3+HH/2, yH=B3+HH+0.10+HH/2, yC=B3+H3/2;
 const L1=B3+H3+0.16, L2=B3+H3+0.26;      // lanes in the gap under band 3
 const L3=B2+H2+0.12, L5=B2+H2+0.22, L4=B2+H2+0.32;   // three lanes under band 2
 const EDGES=[
  ['Copilot','Router','the user question and caller identity','classify the intent',
   [[X(0)+BW,yC],[X(1),yC]],C.newb],
  ['Router','Capability skills','intent, persona and route','invoke one skill',
   [[X(1)+BW,yS],[X(2),yS]],C.newb],
  ['Router','Knowledge hubs','the question, when it outgrows the front door','hand off, governed',
   [[X(1)+BW,yH],[X(2),yH]],C.ext],
  ['Capability skills','Artifacts','the answer and its figures','render the artifact',
   [[X(2)+BW,yS],[X(3),yS]],C.newb],
  ['Knowledge hubs','Artifacts','the reasoned result, via the front door','render the artifact',
   [[X(2)+BW,yH],[X(3),yH]],C.ext],
  ['Skills and hubs','Access surface','the query identifier and its parameters','call an approved query',
   [[X(2)+BW*0.32,B3+H3],[X(2)+BW*0.32,L1],[b2x[0]+b2w[0]*0.46,L1],[b2x[0]+b2w[0]*0.46,TOP2]],C.ext],
  ['Context repository','Skills and hubs','the approved definition of each metric','name which metric it is',
   [[b2x[1]+b2w[1]*0.45,TOP2],[b2x[1]+b2w[1]*0.45,L2],[X(2)+BW*0.70,L2],[X(2)+BW*0.70,B3+H3]],C.ext],
  ['Access surface','SQL warehouse','governed SQL with the identity bound','apply permissions',
   [[b2x[0]+b2w[0]*0.30,B2+H2],[b2x[0]+b2w[0]*0.30,L3],[b1x(2)+b1w*0.35,L3],[b1x(2)+b1w*0.35,B1]],C.ext],
  ['SQL warehouse','Access surface','the result, rows withheld at source','never serialised',
   [[b1x(2)+b1w*0.72,B1],[b1x(2)+b1w*0.72,L4],[b2x[0]+b2w[0]*0.72,L4],[b2x[0]+b2w[0]*0.72,B2+H2]],C.exist],
  ['Entra ID','Access enforcement','the caller identity assertion','on-behalf-of exchange',
   [[b1x(1)+b1w*0.5,B1],[b1x(1)+b1w*0.5,L5],[b2x[2]+b2w[2]*0.5,L5],[b2x[2]+b2w[2]*0.5,B2+H2]],C.sec]];
 // every segment of every edge, so a badge can be tested against all of them
 const ALLSEG=[];
 EDGES.forEach((e,i)=>{const pts=e[4];
  for(let k=0;k<pts.length-1;k++) ALLSEG.push({e:i,a:pts[k],b:pts[k+1]});});
 const distToSeg=(px,py,s0)=>{
  const [ax,ay]=s0.a,[bx2,by2]=s0.b, dx=bx2-ax, dy=by2-ay, L=dx*dx+dy*dy;
  let t=L?((px-ax)*dx+(py-ay)*dy)/L:0; t=Math.max(0,Math.min(1,t));
  return Math.hypot(px-(ax+t*dx),py-(ay+t*dy));};
 const BADGES=[];
 const clear=(px,py,self)=>{
  for(const b of BADGES) if(Math.hypot(b[0]-px,b[1]-py)<0.30) return false;
  for(const sg of ALLSEG) if(sg.e!==self && distToSeg(px,py,sg)<0.17) return false;
  return true;};
 EDGES.forEach((e,i)=>{
  const pts=e[4], col=e[5];
  route(s,pts,col,1.2);
  // badge on the longest leg, at the first position clear of every other arrow
  let best=0,bi=0;
  for(let k=0;k<pts.length-1;k++){
   const d=Math.abs(pts[k+1][0]-pts[k][0])+Math.abs(pts[k+1][1]-pts[k][1]);
   if(d>best){best=d;bi=k;}}
  const A=pts[bi],Bp=pts[bi+1];
  let bx=(A[0]+Bp[0])/2, by=(A[1]+Bp[1])/2;
  for(const t of [0.5,0.35,0.65,0.25,0.75,0.15,0.85,0.45,0.55]){
   const cx=A[0]+(Bp[0]-A[0])*t, cy=A[1]+(Bp[1]-A[1])*t;
   if(clear(cx,cy,i)){bx=cx;by=cy;break;}}
  BADGES.push([bx,by]);
  if(withNFR) return;
  s.addShape('ellipse',{x:bx-0.10,y:by-0.10,w:0.20,h:0.20,fill:{color:'FFFFFF'},line:{color:col,width:1}});
  s.addText(String(i+1),{x:bx-0.10,y:by-0.10,w:0.20,h:0.20,fontSize:6.5,bold:true,color:col,align:'center',valign:'middle',fontFace:BODY,margin:0});});
 s.addShape('roundRect',{x:M,y:B1+H1+0.24,w:W-2*M,h:0.44,rectRadius:0.05,fill:{color:'F6F3F9'},line:{color:C.obs,width:1}});
 s.addText([{text:'UNDER EVERYTHING   ',options:{bold:true,fontSize:7,color:C.obs,charSpacing:0.8}},
  {text:'every turn and tool call traced  ·  every claim resolved to a governed source  ·  permissions enforced at the data  ·  cost metered and capped per query  ·  nothing invocable that is not in the skill registry  ·  telemetry streamed to Azure Sentinel',options:{fontSize:8,color:C.ink}}],
  {x:M+0.14,y:B1+H1+0.24,w:W-2*M-0.28,h:0.44,fontFace:BODY,margin:0,valign:'middle'});
 if(!withNFR){
  s.addText('What travels along each arrow',{x:M,y:B1+H1+0.72,w:6,h:0.24,fontSize:11,bold:true,color:C.ink,fontFace:HEAD,margin:0});
  const half=Math.ceil(EDGES.length/2);
  [0,1].forEach(cI=>{
   const rows=EDGES.slice(cI*half,(cI+1)*half).map((e,j)=>{const n=cI*half+j+1;
    return [{text:String(n),options:{align:'center',bold:true,fontSize:7,color:e[5]}},
      {text:e[0]+'  →  '+e[1],options:{fontSize:7,bold:true,color:C.ink}},
      {text:e[2],options:{fontSize:7,color:C.ink}},
      {text:e[3],options:{fontSize:7,italic:true,color:C.mute}}];});
   TB(s,rows,{x:M+cI*6.28,y:B1+H1+0.98,w:6.05,colW:[0.26,1.88,2.62,1.29],rowH:0.222,fontSize:6.8,border:{type:'none'}});});
 } else {
  // one tag row per band, inside the band and above its boxes — clear of every routing lane
  [[X(0),TR3,BW,0],[X(1),TR3,BW,1],[X(2),TR3,BW,5],[X(3),TR3,BW,6],
   [b2x[0],TR2,b2w[0],2],[b2x[1],TR2,b2w[1],4]]
   .forEach(q=>{const n=N.nfr_at[q[3]]; tag(s,q[0],q[1],q[2],n[1],n[2]);});
  const SY=B1+H1+0.70, TW=(W-2*M-3.55-2*0.15)/3;
  s.addText('ENFORCED ACROSS THE PLATFORM,\nNOT AT ONE COMPONENT',{x:M,y:SY-0.02,w:3.45,h:0.34,
    fontSize:7,bold:true,color:C.mute,charSpacing:0.8,fontFace:BODY,margin:0});
  [[M+3.55,SY,TW,3],[M+3.55+TW+0.15,SY,TW,7],[M+3.55+2*(TW+0.15),SY,TW,8]]
   .forEach(q=>{const n=N.nfr_at[q[3]]; tag(s,q[0],q[1],q[2],n[1],n[2]);});
 }
 F(s,withNFR?'Six bars are Adobe’s, from the BRD. Six are ours, offered so they can be argued with rather than assumed.'
   :'Withheld rows are removed inside the warehouse by a Unity Catalog filter on the caller’s identity — they never enter the payload and never reach the agent.');
}
hld(p.addSlide(),false);
hld(p.addSlide(),true);

/* ---------- 6 · capacity ---------- */
{const s=p.addSlide(); T(s,'altitude 1 · scale','What the platform has to carry',
  'Adobe’s own figures where they exist. Ours are marked, and are estimates we expect to revise once the environment is walked.');
 const groups=['Data','Compute','Network','Reliability'];
 let x=M;
 groups.forEach((g,gi)=>{
  const items=N.capacity.filter(r=>r[0]===g);
  const cw=(W-2*M-0.45)/4;
  node(s,x,1.50,cw,0.42,g.toUpperCase(),'',[C.ext,C.newb,C.obs,C.sec][gi],{th:0.30,ts:11});
  const rows=items.map(r=>[{text:r[1],options:{fontSize:7.8}},
    {text:r[2],options:{fontSize:7.8,bold:true,align:'right'}},
    {text:r[3]==='ADOBE'?'A':(r[3]==='RUVU'?'R':'A/R'),options:{fontSize:6.5,align:'center',
      color:r[3]==='ADOBE'?C.newb:C.acc,bold:true}}]);
  TB(s,rows,{x,y:2.00,w:cw,colW:[cw*0.50,cw*0.38,cw*0.12],rowH:0.30,fontSize:7.8,border:{type:'solid',pt:0.5,color:C.line}});
  x+=cw+0.15;});
 s.addShape('roundRect',{x:M,y:5.95,w:W-2*M,h:0.72,rectRadius:0.05,fill:{color:'FBF3EE'},line:{color:C.acc,width:1}});
 s.addText([{text:'A = Adobe’s figure, from the BRD or the current estate.   R = our estimate.   ',options:{bold:true,color:C.acc}},
  {text:'The estimates that matter most are request volume and concurrency, because they size the warehouse and the cost ceiling. Both are deliberately conservative: 400 users at three questions a day is a realistic first year, not a ceiling.',options:{color:C.ink}}],
  {x:M+0.16,y:5.95,w:W-2*M-0.32,h:0.72,fontSize:9.5,fontFace:BODY,margin:0,valign:'middle'});
 F(s,'The single largest compute item is the SQL step: 4.71 seconds of a 6.40-second request. Everything else is milliseconds.');}

/* ---------- 7 · SLA register ---------- */
{const s=p.addSlide(); T(s,'altitude 1 · the bars','Every criterion, what it is measured by, and who set it',
  'Six criteria are Adobe’s and are contractual. Six are ours, proposed because a system with only four measured properties is under-instrumented.');
 const rows=[[{text:'Criterion',options:TH},{text:'Target',options:TH},{text:'Set by',options:TH},
   {text:'Why this number',options:TH},{text:'How it is measured',options:TH}]];
 N.sla.forEach(r=>rows.push([{text:r[0],options:{bold:true,fontSize:8.2}},
   {text:r[1],options:{fontSize:8.2}},
   {text:r[2]==='ADOBE'?'Adobe':'Ruvu, proposed',options:{fontSize:7.6,bold:true,color:r[2]==='ADOBE'?C.newb:C.acc}},
   {text:r[3],options:{fontSize:7.6,color:C.mute}},
   {text:r[4],options:{fontSize:7.6,color:C.mute}}]));
 TB(s,rows,{x:M,y:1.52,w:W-2*M,colW:[1.55,3.15,1.25,3.5,2.88],rowH:[0.24].concat(N.sla.map(()=>0.36)),fontSize:8.2});
 F(s,'A criterion with no measurement attached is an aspiration. Each row names the component that produces the number.');}
module.exports={};
