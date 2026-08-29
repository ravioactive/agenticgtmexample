require('./build4.js'); const B=require('./build1.js'); const {p,L,SUB,EST,N,DV}=B;
const {C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend}=L;
const RB=[C.eval,C.sec,C.obs,C.newb];

/* ---------- 25-28 · the rollout work ---------- */
DV.rollout.forEach((r,i)=>{
 const s=p.addSlide(), col=RB[i];
 T(s,'altitude 3 · rollout and post-deployment  ·  '+(i+1)+' of 4',r[0],
   r[1]+'. This is the work that does not stop when the build stops — it is what makes a route safe to open, and safe to open the next one behind it.');
 const n=r[2].length, bw=(W-2*M-(n-1)*0.36)/n;
 r[2].forEach((b,j)=>{const x=M+j*(bw+0.36);
  s.addShape('roundRect',{x,y:1.62,w:bw,h:1.52,rectRadius:0.05,fill:{color:'FFFFFF'},line:{color:col,width:1.25}});
  s.addShape('ellipse',{x:x+0.12,y:1.74,w:0.30,h:0.30,fill:{color:col},line:{color:col}});
  s.addText(String(j+1),{x:x+0.12,y:1.74,w:0.30,h:0.30,fontSize:9,bold:true,color:'FFFFFF',align:'center',valign:'middle',fontFace:BODY,margin:0});
  s.addText(b,{x:x+0.12,y:2.12,w:bw-0.24,h:0.94,fontSize:8.8,color:C.ink,fontFace:BODY,margin:0});
  if(j<n-1) conn(s,x+bw+0.02,2.38,x+bw+0.34,2.38,'','',col,{lw:0.8});});
 s.addShape('roundRect',{x:M,y:3.32,w:W-2*M,h:0.62,rectRadius:0.05,fill:{color:'FBF3EE'},line:{color:C.acc,width:1}});
 s.addText(r[3],{x:M+0.16,y:3.32,w:W-2*M-0.32,h:0.62,fontSize:10.5,bold:true,color:C.ink,fontFace:BODY,margin:0,valign:'middle'});
 // which components carry it
 s.addText('The components that carry this',{x:M,y:4.14,w:6,h:0.26,fontSize:12,bold:true,color:C.ink,fontFace:HEAD,margin:0});
 const carry=[['Evaluation harness · session tracer · route owners','Answer keys from Answer Key Authoring, versioned test sets, promoted traces'],
  ['Identity pass-through · access boundary suite · security evidence','Enforcement at the data; zero Access violations evidenced per release'],
  ['Registry · lifecycle policy · qualification gates','Version state, rollback, and who may see it next after Audience Release'],
  ['Observability · cost guardrail · routing quality','Accuracy, Response time, Unassisted success, Access violations, cost and routing precision']][i];
 node(s,M,4.46,6.05,0.86,carry[0],carry[1],col,{th:0.36,ts:9.5,ss:8.5});
 // adobe dependency
 const dep=[['Route owners confirm what the right answer was','Most defects at this layer are definition disputes, not code defects. Only the owner can settle one.'],
  ['Adobe IT Security approves each release','Publishing runs through this gate on every release. A standing slot turns a queue into a schedule.'],
  ['Adobe decides when an audience widens','The gate is evidence-based, but opening the next wave is a business call, not a technical one.'],
  ['Adobe AI Council permits capture','Until session-data retention is ruled on, tracing stays off and none of these numbers exist.']][i];
 s.addShape('roundRect',{x:M+6.35,y:4.46,w:6.43,h:0.86,rectRadius:0.05,fill:{color:'FCFAF7'},line:{color:C.exist,width:1.25,dashType:'dash'}});
 s.addText([{text:'ADOBE OWNS THIS DECISION\n',options:{bold:true,fontSize:6.8,color:C.exist,charSpacing:0.6}},
   {text:dep[0]+'  ',options:{bold:true,fontSize:9.5,color:C.ink}},{text:dep[1],options:{fontSize:8.5,color:C.mute}}],
   {x:M+6.51,y:4.52,w:6.11,h:0.76,fontFace:BODY,margin:0,valign:'top'});
 F(s,'Two of the four rollout tracks depend on an Adobe decision to proceed. Both are named here so they can be scheduled rather than discovered.');
});

/* ---------- 29 · whole lifecycle ---------- */
{const s=p.addSlide(); T(s,'the whole picture','From a component to a route to market that people trust',
  'The three altitudes on one page: what we build, what it plugs into, and the sequence that turns it into something live.');
 const lanes=[['WHAT WE BUILD','Ten subsystems: the front door routing, the governed tool surface, the meaning layer, Pipeline and Bookings, Retention Risk, Account Briefing and Analyst Operations on one scaffold, the hub template, the harness, tracing and cost, the registry, and access enforcement.',C.newb],
  ['WHAT IT PLUGS INTO','Adobe’s existing estate: conformed tables on Databricks, Unity Catalog and Entra for permissions, the SQL warehouse, Microsoft 365 and Copilot, Claude Projects, Azure Sentinel, and the reporting surfaces it relieves.',C.exist],
  ['HOW A ROUTE GOES LIVE','Eight named steps, repeated per route: Data Binding, Context Load, Capability Configuration, Hub Standup, Answer Key Authoring, Live-Bar Certification, Security Sign-off, then Audience Release.',C.ext],
  ['WHAT NEVER STOPS','The Evaluation Loop turning production defects into verified fixes, The Publishing Gate evidencing every release, The Rollout Harness gating each audience, and The Measurement Frame deciding whether the next wave opens.',C.sec]];
 lanes.forEach((q,i)=>{const y=1.52+i*1.06;
  s.addShape('roundRect',{x:M,y,w:W-2*M,h:0.92,rectRadius:0.05,fill:{color:'FFFFFF'},line:{color:q[2],width:1.25}});
  s.addText(q[0],{x:M+0.16,y:y+0.10,w:2.6,h:0.30,fontSize:10,bold:true,color:q[2],charSpacing:0.6,fontFace:BODY,margin:0});
  s.addText(q[1],{x:M+2.90,y:y+0.10,w:W-2*M-3.10,h:0.74,fontSize:9.5,color:C.ink,fontFace:BODY,margin:0});
  if(i<3) s.addShape('line',{x:W/2,y:y+0.94,w:0,h:0.11,line:{color:C.mute,width:1.25,endArrowType:'triangle'}});});
 s.addShape('roundRect',{x:M,y:5.86,w:W-2*M,h:0.88,rectRadius:0.06,fill:{color:'23211E'},line:{color:'23211E'}});
 s.addText([{text:'Four named capabilities, five routes, one pattern.  ',options:{bold:true,color:'FFFFFF',fontSize:13}},
   {text:'Pipeline and Bookings, Retention Risk, Account Briefing and Analyst Operations are built once. What repeats per route is the configuration and the proof against Accuracy, Response time, Unassisted success and Access violations.',options:{color:'C9C2B8',fontSize:11}}],
   {x:M+0.20,y:5.86,w:W-2*M-0.40,h:0.88,fontFace:BODY,margin:0,valign:'middle'});
 F(s,'');}

p.writeFile({fileName:'agent-architecture-and-build.pptx'}).then(f=>console.log('wrote',f));
