require('./build2.js'); const B=require('./build1.js'); const {p,L,SUB,EST,N,DV}=B;
const {C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend}=L;
const COL={access:C.ext,router:C.newb,context:C.ext,skills:C.newb,artifacts:C.newb,
 hubs:C.ext,harness:C.eval,observe:C.obs,registry:C.obs,security:C.sec};

/* ---------- altitude 2 · one page per subsystem ---------- */
SUB.forEach((sub,idx)=>{
 const s=p.addSlide(), col=COL[sub.key];
 T(s,'altitude 2 · subsystem '+(idx+1)+' of '+SUB.length,sub.name,sub.line);
 // upstream column
 s.addText('WHAT FEEDS IT',{x:M,y:1.48,w:2.9,h:0.20,fontSize:7.5,bold:true,color:C.mute,charSpacing:0.8,fontFace:BODY,margin:0});
 sub.up.forEach((u,i)=>{
  const ex=EST.some(e=>u[0].indexOf(e[1])>=0||e[1].indexOf(u[0])>=0)||/Adobe|Entra|Unity|SharePoint|Copilot/.test(u[0]);
  node(s,M,1.72+i*1.02,2.9,0.62,u[0],'',ex?C.exist:col,{th:0.28,ts:8.5,dash:ex?'dash':'solid'});
  s.addText('→ '+u[1],{x:M+0.10,y:1.72+i*1.02+0.30,w:2.7,h:0.30,fontSize:7,italic:true,color:C.mute,fontFace:BODY,margin:0});
  conn(s,M+2.92,1.72+i*1.02+0.31,M+3.28,1.72+i*1.02+0.31,'','',col,{lw:0.9});});
 // the subsystem
 node(s,M+3.30,1.72,6.05,3.55,sub.name,'',col,{th:0.34,ts:12,fill:'FCFCFB'});
 s.addText('WHAT HAPPENS INSIDE',{x:M+3.46,y:2.10,w:5.7,h:0.20,fontSize:7,bold:true,color:col,charSpacing:0.8,fontFace:BODY,margin:0});
 sub.inside.forEach((b,i)=>s.addText('·  '+b,{x:M+3.46,y:2.32+i*0.47,w:5.75,h:0.46,fontSize:8.8,color:C.ink,fontFace:BODY,margin:0}));
 // downstream
 s.addText('WHAT IT FEEDS',{x:M+9.75,y:1.48,w:2.9,h:0.20,fontSize:7.5,bold:true,color:C.mute,charSpacing:0.8,fontFace:BODY,margin:0});
 sub.down.forEach((d,i)=>{
  const ex=/Adobe|Sentinel|Teams|Outlook|PowerPoint|Copilot|Entra|Unity/.test(d[0]);
  node(s,M+9.75,1.72+i*1.02,2.83,0.62,d[0],'',ex?C.exist:col,{th:0.28,ts:8.5,dash:ex?'dash':'solid'});
  s.addText('→ '+d[1],{x:M+9.85,y:1.72+i*1.02+0.30,w:2.65,h:0.30,fontSize:7,italic:true,color:C.mute,fontFace:BODY,margin:0});
  conn(s,M+9.39,1.72+i*1.02+0.31,M+9.73,1.72+i*1.02+0.31,'','',col,{lw:0.9});});
 // tech stack
 s.addText('TECHNOLOGY BEHIND EACH PART',{x:M,y:5.42,w:6,h:0.22,fontSize:7.5,bold:true,color:C.mute,charSpacing:0.8,fontFace:BODY,margin:0});
 const rows=[sub.stack.map(t=>({text:t[0].toUpperCase(),options:Object.assign({},TH,{fontSize:7,color:col})})),
             sub.stack.map(t=>({text:t[1],options:{fontSize:7.8}}))];
 TB(s,rows,{x:M,y:5.66,w:W-2*M,colW:sub.stack.map(()=>(W-2*M)/sub.stack.length),rowH:[0.22,0.46],fontSize:7.8});
 F(s,'Dashed boxes are Adobe systems that already exist. Solid boxes are built or extended by this programme. Every arrow names the data that passes and the action taken.');
});
module.exports={};
