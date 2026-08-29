require('./build3.js'); const B=require('./build1.js'); const {p,L,SUB,EST,N,DV}=B;
const {C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend}=L;
const RC=[C.eval,C.newb,C.ext,C.obs,C.sec];

/* ---------- 18 · chapter 2 build sequence ---------- */
{const s=p.addSlide(); T(s,'altitude 3 · the build sequence','Chapter 2, in the order it happens',
  'Chapter 1 is analysis and foundation. Chapter 2 is where the build happens, and it is deliberately front-loaded: the pattern is finished before any route scales.');
 const w=(W-2*M-0.60)/5;
 DV.stages.forEach((st,i)=>{const x=M+i*(w+0.15);
  node(s,x,1.55,w,2.75,st.name,'',RC[i],{th:0.62,ts:10.5,fill:'FFFFFF'});
  s.addText(st.window+'  ·  '+st.pw.toFixed(1)+' person-weeks',{x:x+0.12,y:2.20,w:w-0.24,h:0.22,fontSize:7.5,bold:true,color:RC[i],fontFace:BODY,margin:0});
  st.acts.slice(0,7).forEach((a,j)=>s.addText('·  '+a.name,{x:x+0.12,y:2.46+j*0.26,w:w-0.24,h:0.26,fontSize:7,color:C.mute,fontFace:BODY,margin:0}));
  if(st.acts.length>7) s.addText('   + '+(st.acts.length-7)+' more',{x:x+0.12,y:2.46+7*0.26,w:w-0.24,h:0.24,fontSize:7,italic:true,color:C.mute,fontFace:BODY,margin:0});
  if(i<4) s.addShape('line',{x:x+w+0.02,y:2.90,w:0.11,h:0,line:{color:C.mute,width:1.25,endArrowType:'triangle'}});});
 s.addText('Why this order',{x:M,y:4.55,w:6,h:0.28,fontSize:13,bold:true,color:C.ink,fontFace:HEAD,margin:0});
 const why=[['The front door lands first','because the capability pilots stand on its routing. Nothing can be piloted until a question can be routed and answered under the asking user\'s permissions.'],
  ['The pattern is built once','four capabilities, the hub template and the artifact generators. Building per route would be twenty builds and twenty acceptance cycles.'],
  ['One route proves it end to end','the pathfinder carries the full acceptance bar. A defect found there changes the pattern; a defect found later changes a configuration.'],
  ['Governance and rollout run behind','tracing, cost control and the registry come up alongside the pilot so the scale waves have something to be measured by.']];
 why.forEach((q,i)=>{const x=M+(i%2)*6.35,y=4.88+Math.floor(i/2)*0.85;
  s.addText([{text:q[0]+'.  ',options:{bold:true,color:C.ink}},{text:q[1],options:{color:C.mute}}],
   {x,y,w:6.05,h:0.78,fontSize:9,fontFace:BODY,margin:0});});
 F(s,'Person-week figures come from the work breakdown. The sequence is set by what depends on what, not by preference.');}

/* ---------- 19 · the repeatable pattern ---------- */
{const s=p.addSlide(); T(s,'altitude 3 · the repeatable pattern','Eight named steps that turn the platform into a live route to market',
  'Every route runs these eight, in this order. The step names below are used on every route page that follows.');
 const rows=[[{text:'',options:Object.assign({},TH,{fontSize:7})},{text:'Step name',options:TH},
   {text:'What happens',options:TH},{text:'Which components',options:TH},{text:'Done when',options:TH}]];
 DV.pattern.forEach(q=>rows.push([
   {text:q[0],options:{align:'center',bold:true,color:C.acc,fontSize:9}},
   {text:[{text:q[1]+'\n',options:{bold:true,fontSize:9,color:C.ink}},
          {text:q[2],options:{fontSize:7.4,color:C.mute}}]},
   {text:q[3],options:{fontSize:8,color:C.mute}},
   {text:q[4],options:{fontSize:7.6,color:C.ext,bold:true}},
   {text:q[5],options:{fontSize:8,color:C.ink,italic:true}}]));
 TB(s,rows,{x:M,y:1.46,w:W-2*M,colW:[0.35,2.62,3.95,2.72,2.69],rowH:[0.22].concat(DV.pattern.map(()=>0.505)),fontSize:8});
 s.addShape('roundRect',{x:M,y:5.72,w:W-2*M,h:0.92,rectRadius:0.05,fill:{color:'FCFAF7'},line:{color:C.line,width:0.75}});
 s.addText('THE FOUR CAPABILITIES',{x:M+0.16,y:5.80,w:2.6,h:0.20,fontSize:7,bold:true,color:C.newb,charSpacing:0.8,fontFace:BODY,margin:0});
 s.addText(DV.caps.map(c=>c[0]).join('  ·  '),{x:M+0.16,y:6.00,w:6.0,h:0.24,fontSize:9.5,bold:true,color:C.ink,fontFace:BODY,margin:0});
 s.addText('Configured for every route at Capability Configuration; certified at Live-Bar Certification.',{x:M+0.16,y:6.22,w:6.0,h:0.24,fontSize:8,color:C.mute,fontFace:BODY,margin:0});
 s.addText('THE FOUR ACCEPTANCE CRITERIA',{x:M+6.45,y:5.80,w:3.0,h:0.20,fontSize:7,bold:true,color:C.eval,charSpacing:0.8,fontFace:BODY,margin:0});
 s.addText(DV.bars.map(b=>b[0]+' ('+b[1]+')').join('  ·  '),{x:M+6.45,y:6.00,w:6.2,h:0.46,fontSize:8.6,color:C.ink,fontFace:BODY,margin:0});
 F(s,'Data Binding through Hub Standup is configuration. Answer Key Authoring through Audience Release is proof, evidence and controlled exposure — and that is where the time goes.');}

/* ---------- 20-24 · one per route ---------- */
DV.rtm.forEach((r,i)=>{
 const s=p.addSlide(), col=RC[i];
 T(s,'altitude 3 · deliverable '+(i+1)+' of 5  ·  '+r[1],r[0]+' — a live route to market',r[5]);
 // readiness strip
 const strip=[['Layer 2 readiness today',r[2]],['Tables in scope',r[3]],['Tables Adobe must build',r[4]],['Rollout position',r[1]]];
 strip.forEach((q,j)=>{const x=M+j*3.15;
  s.addShape('roundRect',{x,y:1.50,w:3.0,h:0.62,rectRadius:0.05,fill:{color:'FCFAF7'},line:{color:C.line,width:0.75}});
  s.addText(q[0].toUpperCase(),{x:x+0.12,y:1.55,w:2.8,h:0.20,fontSize:6.5,bold:true,color:C.mute,charSpacing:0.6,fontFace:BODY,margin:0});
  s.addText(q[1],{x:x+0.12,y:1.74,w:2.8,h:0.32,fontSize:10.5,bold:true,color:col,fontFace:BODY,margin:0});});
 // the eight steps as a chain, with this route's behaviour
 s.addText('The eight named steps, for this route',{x:M,y:2.28,w:6,h:0.26,fontSize:12,bold:true,color:C.ink,fontFace:HEAD,margin:0});
 const bw=(W-2*M-0.70)/8;
 DV.pattern.forEach((q,j)=>{const x=M+j*(bw+0.10);
  s.addShape('roundRect',{x,y:2.62,w:bw,h:1.02,rectRadius:0.04,fill:{color:'FFFFFF'},line:{color:col,width:1}});
  s.addShape('ellipse',{x:x+0.06,y:2.68,w:0.22,h:0.22,fill:{color:col},line:{color:col}});
  s.addText(q[0],{x:x+0.06,y:2.68,w:0.22,h:0.22,fontSize:7,bold:true,color:'FFFFFF',align:'center',valign:'middle',fontFace:BODY,margin:0});
  s.addText([{text:q[1]+'\n',options:{bold:true,fontSize:7.2,color:C.ink}},
             {text:q[2],options:{fontSize:6.2,color:C.mute}}],
    {x:x+0.06,y:2.92,w:bw-0.12,h:0.68,fontFace:BODY,margin:0});
  if(j<7) s.addShape('line',{x:x+bw+0.005,y:3.13,w:0.09,h:0,line:{color:C.mute,width:1,endArrowType:'triangle'}});});
 // the bar this route is held to
 s.addText('Certified against',{x:M,y:3.80,w:2.2,h:0.22,fontSize:8,bold:true,color:C.mute,charSpacing:0.6,fontFace:BODY,margin:0});
 DV.bars.forEach((b,k)=>{const bx2=M+1.55+k*2.72;
  s.addShape('roundRect',{x:bx2,y:3.74,w:2.60,h:0.32,rectRadius:0.05,fill:{color:'FFFFFF'},line:{color:C.eval,width:0.9}});
  s.addText([{text:b[0]+'  ',options:{bold:true,fontSize:7.6,color:C.eval}},
             {text:b[1],options:{fontSize:6.6,color:C.mute}}],
    {x:bx2+0.08,y:3.74,w:2.44,h:0.32,fontFace:BODY,margin:0,valign:'middle'});});
 // what differs
 s.addText('What is different about this route',{x:M,y:4.20,w:6.2,h:0.26,fontSize:12,bold:true,color:C.ink,fontFace:HEAD,margin:0});
 r[6].forEach((b,j)=>s.addText('·  '+b,{x:M,y:4.52+j*0.40,w:7.6,h:0.38,fontSize:9.2,color:C.ink,fontFace:BODY,margin:0}));
 // the risk callout
 s.addShape('roundRect',{x:M+7.95,y:4.20,w:4.83,h:1.72,rectRadius:0.06,fill:{color:'FCFAF7'},line:{color:col,width:1.25}});
 s.addText('THE THING TO WATCH',{x:M+8.13,y:4.32,w:4.5,h:0.22,fontSize:7,bold:true,color:col,charSpacing:0.8,fontFace:BODY,margin:0});
 s.addText(r[7],{x:M+8.13,y:4.56,w:4.5,h:1.28,fontSize:10,color:C.ink,fontFace:BODY,margin:0});
 F(s,'Every route delivers Pipeline and Bookings, Retention Risk, Account Briefing and Analyst Operations, plus one knowledge hub, through the same eight named steps. The configuration, the definitions and the evidence are what differ.');
});
module.exports={};
