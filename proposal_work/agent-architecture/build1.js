const L=require('./lib.js'); const {pptxgen,C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend}=L;
const fs=require('fs');
const SUB=JSON.parse(fs.readFileSync('arch_sub.json','utf8'));
const EST=JSON.parse(fs.readFileSync('arch_estate.json','utf8'));
const N=JSON.parse(fs.readFileSync('nfr.json','utf8'));
const DV=JSON.parse(fs.readFileSync('deliver.json','utf8'));
const p=new pptxgen(); p.layout='LAYOUT_WIDE';
module.exports={p,L,SUB,EST,N,DV};

/* 1 · title */
{const s=p.addSlide(); s.background={color:C.dark};
 s.addText('the agent platform · architecture and build'.toUpperCase(),{x:M,y:1.95,w:W-2*M,h:0.24,fontSize:10.5,bold:true,color:C.acc,charSpacing:1.6,fontFace:BODY,margin:0});
 s.addText('What we are building,\nwhat it plugs into,\nand how each route goes live.',{x:M,y:2.30,w:W-2*M,h:1.75,fontSize:33,bold:true,color:'FFFFFF',fontFace:HEAD,margin:0,lineSpacingMultiple:1.06});
 s.addText('Three altitudes: the whole system, each subsystem in detail, then the sequence that turns them into a delivered route to market',{x:M,y:4.20,w:11.2,h:0.4,fontSize:13,color:'C9C2B8',fontFace:BODY,margin:0});
 [['10','subsystems we build or extend'],['12','Adobe systems they plug into'],['5','routes to market, each its own delivery'],['4','acceptance criteria, every release']].forEach((v,i)=>{
  const x=M+i*3.06; s.addText(v[0],{x,y:5.05,w:2.9,h:0.55,fontSize:27,bold:true,color:C.acc,fontFace:HEAD,margin:0});
  s.addText(v[1],{x,y:5.62,w:2.9,h:0.42,fontSize:10,color:'C9C2B8',fontFace:BODY,margin:0});});
 s.addText('Architecture per BRD chapters 1 and 2. Existing Adobe systems shown as they are; new work shown as what it adds.',{x:M,y:6.62,w:W-2*M,h:0.3,fontSize:9,color:'9A938A',fontFace:BODY,margin:0});}

/* 2 · how to read */
{const s=p.addSlide(); T(s,'how to read this','Three altitudes, and what each one answers',
  'Each section answers a different question. Read the first for the shape, the second for the detail, the third for the sequence.');
 const alt=[['Altitude 1 · the whole system','What are we building, what does it plug into, and what flows between them?',
   'Every component at one level, with each connector labelled with the data that passes and the action taken. Then the same picture with the acceptance bars marked where they are enforced.','4 pages',C.newb],
  ['Altitude 2 · each subsystem','What is inside each box, what feeds it, and what it feeds?',
   'One page per subsystem: what happens inside, the technology behind each part, and the upstream and downstream systems including Adobe’s existing estate.','10 pages',C.ext],
  ['Altitude 3 · the delivery sequence','How do these components become a route to market that is live and trusted?',
   'The repeatable pattern, then one page per route, then the rollout work — evaluation, security, gates and measurement.','13 pages',C.sec]];
 alt.forEach((a,i)=>{const y=1.62+i*1.72;
  node(s,M,y,W-2*M,1.52,a[0],'',a[4],{th:0.32,ts:14});
  s.addText(a[1],{x:M+0.18,y:y+0.38,w:W-2*M-1.7,h:0.30,fontSize:11,bold:true,italic:true,color:C.ink,fontFace:BODY,margin:0});
  s.addText(a[2],{x:M+0.18,y:y+0.70,w:W-2*M-1.7,h:0.72,fontSize:10,color:C.mute,fontFace:BODY,margin:0});
  s.addText(a[3],{x:W-M-1.45,y:y+0.42,w:1.25,h:0.4,fontSize:15,bold:true,color:a[4],align:'right',fontFace:HEAD,margin:0});});
 F(s,'Adobe systems that already exist are drawn with a dashed outline throughout. Everything solid is new work or an extension of something Adobe has.');}

/* 3 · context */
{const s=p.addSlide(); T(s,'altitude 1 · context','Who uses it, and what it reaches',
  'The platform sits between the people asking GTM questions and the governed data that answers them. Nothing else changes.');
 const people=[['GTM operations','forecast, coverage, variance'],['Sellers and renewals','accounts, risk, call prep'],
   ['Analysts','RTB reviews, QBR packs, drift'],['Leadership','the answer, with its source']];
 people.forEach((q,i)=>node(s,M,1.60+i*0.86,2.55,0.72,q[0],q[1],C.warn,{th:0.26,ts:9.5,ss:7.2}));
 node(s,4.55,1.60,4.15,3.30,'THE AGENT PLATFORM','',C.newb,{th:0.34,ts:13,fill:'FBFCFD'});
 ['One front door inside Teams and M365','A router that picks the right capability',
  'Four capabilities and a hub per route','One governed tool surface, no free-form SQL',
  'The meaning layer that makes answers correct','Tracing, evaluation, cost and access control'].forEach((t,i)=>
  s.addText('·  '+t,{x:4.72,y:2.02+i*0.44,w:3.8,h:0.40,fontSize:9.5,color:C.ink,fontFace:BODY,margin:0}));
 const sysR=[['Governed data on Databricks','L2 and L3 views, never raw sources'],
  ['Unity Catalog and Entra','row and column security, identity'],
  ['Microsoft 365 and Copilot','front door and delivery surfaces'],
  ['Claude Projects','specialist reasoning hubs']];
 sysR.forEach((q,i)=>node(s,10.25,1.60+i*0.86,2.55,0.72,q[0],q[1],C.exist,{th:0.26,ts:9.5,ss:7.2,dash:'dash'}));
 conn(s,3.10,1.96,4.52,1.96,'questions','asked in Teams',C.warn,{lw:1.35});
 conn(s,3.10,3.68,4.52,3.68,'questions','asked in Teams',C.warn,{lw:1.35});
 conn(s,8.72,1.96,10.22,1.96,'approved query','permissions applied',C.exist,{lw:1.45});
 conn(s,10.22,3.68,8.72,3.68,'result + provenance','rows withheld at source',C.exist,{lw:1.45});
 s.addText('Answers land back in Teams, Outlook and PowerPoint as drafts — stamped with source, freshness and confidence, and unable to send themselves.',
  {x:M,y:5.20,w:W-2*M,h:0.34,fontSize:10,color:C.ink,fontFace:BODY,margin:0});
 legend(s,5.70,[['New or extended by this build',C.newb,'solid',3.0],['Adobe systems that already exist',C.exist,'dash',3.2],['People asking the questions',C.warn,'solid',2.6]]);
 F(s,'The platform adds one governed path. It does not replace the reporting estate, re-platform the data, or introduce a second front door.');}
