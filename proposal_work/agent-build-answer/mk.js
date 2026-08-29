const pptxgen=require('pptxgenjs'); const D=JSON.parse(require('fs').readFileSync('data.json','utf8'));
const INK='23211E',MUTE='6B6660',LINE='DFDAD2',PAPER='FFFFFF',DARK='23211E',ACC='B8531F';
const CB='1F527A',CG='A4471A',CP='286B67',CR='853553',CF='6B4F99';
const HEAD='Cambria',BODY='Calibri',W=13.333,Hh=7.5,M=0.55;
const p=new pptxgen(); p.layout='LAYOUT_WIDE';
const TH={fill:{color:'F3EFE9'},color:INK,bold:true,fontSize:9,fontFace:BODY};
function T(s,k,t,sub){ if(k) s.addText(k.toUpperCase(),{x:M,y:0.30,w:W-2*M,h:0.22,fontSize:10,bold:true,color:ACC,charSpacing:1.4,fontFace:BODY,margin:0});
  s.addText(t,{x:M,y:0.52,w:W-2*M,h:0.54,fontSize:26,bold:true,color:INK,fontFace:HEAD,margin:0});
  if(sub) s.addText(sub,{x:M,y:1.06,w:W-2*M,h:0.46,fontSize:11.5,color:MUTE,fontFace:BODY,margin:0}); }
function F(s,t){ s.addText(t,{x:M,y:Hh-0.44,w:W-2*M,h:0.30,fontSize:8.5,color:MUTE,italic:true,fontFace:BODY,margin:0}); }
function TB(s,rows,o){ s.addTable(rows,Object.assign({fontFace:BODY,fontSize:9,color:INK,border:{type:'solid',pt:0.5,color:LINE},autoPage:false,valign:'top',margin:[2,4,2,4]},o)); }
function compTable(s,items,y,col,room){
  const rows=[[{text:'Component',options:TH},{text:'What it is',options:TH},
    {text:'Person-weeks',options:TH},{text:'Hours',options:TH}]];
  items.forEach(x=>rows.push([{text:x.name,options:{bold:true,color:col}},{text:x.what},
    {text:x.pw.toFixed(2),options:{align:'right'}},{text:x.hrs.toLocaleString(),options:{align:'right'}}]));
  const per=Math.max(0.155,Math.min(0.30,(room-0.24)/(rows.length-1)));
  TB(s,rows,{x:M,y,w:W-2*M,colW:[3.05,6.83,1.30,1.05],rowH:[0.24].concat(rows.slice(1).map(()=>per)),
    fontSize:Math.max(7,Math.min(9,per*33))});
}
/* 1 title */
{const s=p.addSlide(); s.background={color:DARK};
 s.addText('what building an agent actually requires'.toUpperCase(),{x:M,y:2.05,w:W-2*M,h:0.24,fontSize:11,bold:true,color:ACC,charSpacing:1.6,fontFace:BODY,margin:0});
 s.addText('The build is a quarter of the work.\nThe bar you set is the rest.',{x:M,y:2.45,w:W-2*M,h:1.3,fontSize:36,bold:true,color:'FFFFFF',fontFace:HEAD,margin:0,lineSpacingMultiple:1.05});
 s.addText('Everything that goes into a governed GTM agent, from first component to five routes to market in production',{x:M,y:3.90,w:10.6,h:0.4,fontSize:14,color:'C9C2B8',fontFace:BODY,margin:0});
 [[D.build_pw.toFixed(0)+' pw','to build the agent'],[(D.build_pw/D.total_pw*100).toFixed(0)+'%','of the programme is build'],
  [D.nonhappy_pw.toFixed(0)+' pw','to govern, prove and roll out'],[D.gate_weeks+' weeks','of Adobe-owned approvals']].forEach((v,i)=>{
   const x=M+i*3.05; s.addText(v[0],{x,y:4.72,w:2.9,h:0.55,fontSize:27,bold:true,color:ACC,fontFace:HEAD,margin:0});
   s.addText(v[1],{x,y:5.30,w:2.9,h:0.42,fontSize:10.5,color:'C9C2B8',fontFace:BODY,margin:0});});
 s.addText('Follow-up to the review session · in response to the question on what comprises the agent build',{x:M,y:6.60,w:W-2*M,h:0.3,fontSize:9.5,color:'9A938A',fontFace:BODY,margin:0});}

/* 2 the question */
{const s=p.addSlide(); T(s,'the question','Two questions were asked, and the second is the one that matters',
  'The deck answers the agent as a runtime artifact. The question was about the agent as a delivered capability inside a governed enterprise.');
 const cards=[['What comprises the agent build?','Answered on the next two pages. Twelve components, '+D.build_pw.toFixed(2)+' person-weeks, '+D.build_hrs.toLocaleString()+' hours. Real engineering, and the smaller half of the story.',CB],
  ['If you are comfortable building them, why months?','Because building is not the constraint. Proving the agent meets your acceptance bar, under your governance, across five routes to market, is '+(D.nonhappy_pw/D.build_pw).toFixed(1)+' times the build effort.',CG]];
 cards.forEach((c,i)=>{const x=M+i*6.35;
  s.addShape(p.ShapeType.roundRect,{x,y:1.90,w:6.1,h:1.75,rectRadius:0.07,fill:{color:'FBF8F4'},line:{color:c[2],width:1.25}});
  s.addText(c[0],{x:x+0.22,y:2.05,w:5.66,h:0.4,fontSize:14,bold:true,color:c[2],fontFace:HEAD,margin:0});
  s.addText(c[1],{x:x+0.22,y:2.48,w:5.66,h:1.05,fontSize:10.5,color:INK,fontFace:BODY,margin:0});});
 s.addText('What the existing deck already covers, and what it does not',{x:M,y:3.95,w:W-2*M,h:0.3,fontSize:13,bold:true,color:INK,fontFace:HEAD,margin:0});
 const rows=[[{text:'Already in the deck',options:TH},{text:'Where',options:TH},{text:'Not yet anywhere',options:TH}],
  [{text:'One request traced end to end, seven steps, with latencies'},{text:'Slide 19'},{text:'What it takes to get that request answerable in production at all'}],
  [{text:'How the context layer feeds an agent, and how permissions are enforced'},{text:'Slide 15'},{text:'Proving the enforcement holds, and evidencing it to Security'}],
  [{text:'Four capabilities, five routes, built once and configured'},{text:'Slides 21, 30'},{text:'The qualification cycle each route repeats before its audience grows'}],
  [{text:'The live bar and the harness that measures it'},{text:'Slides 15, 34'},{text:'The loop that turns a wrong answer in production into a verified fix'}]];
 TB(s,rows,{x:M,y:4.30,w:W-2*M,colW:[4.9,1.2,6.13],rowH:0.24});
 F(s,'The distance between “the code works” and “hundreds of users across five routes trust the answer, and Security has signed the release” is the subject of this deck.');}

/* 3-4 build */
{const s=p.addSlide(); T(s,'the build · part one of two','What an agent is actually made of',
  'Twelve components, '+D.build_pw.toFixed(2)+' person-weeks, '+D.build_hrs.toLocaleString()+' hours. Four are the capabilities themselves. The other eight are built once and reused by all of them.');
 compTable(s,D.build.slice(0,6),1.75,CB,2.35);
 s.addText('The shared machinery — built once, reused by every capability and every route',{x:M,y:4.30,w:W-2*M,h:0.3,fontSize:13,bold:true,color:INK,fontFace:HEAD,margin:0});
 compTable(s,D.build.slice(6),4.66,CB,2.25);
 F(s,'This is the anti-multiplication position: four capabilities across five routes is twenty builds done the wrong way, and one pattern plus twenty configurations done properly.');}

/* 5 lifecycle */
{const s=p.addSlide(); T(s,'the lifecycle','Build is one of four stages, and the shortest of them',
  'An agent becomes a delivered capability by passing through all four. The three after the build are the ones that hold velocity.');
 const st=[['1 · BUILD','The twelve components','What it takes','Scaffold, four skills, generators, surfaces, router, connector, hub template',D.build_pw,CB],
   ['2 · GOVERN','Access, permissions, enforcement','Non-happy path (a)','Prove enforcement holds under agent access, and evidence it well enough for Security to sign a release',D.govern_pw,CG],
   ['3 · PROVE','The evaluation loop','Non-happy path (b)','Find the wrong answer in production, turn it into an eval, fix it, verify the fix survives redeploy',D.prove_pw,CP],
   ['4 · ROLL OUT','Five routes, hundreds of users','Non-happy path (c)','Sequence the waves, qualify each audience before it grows, keep observability ahead of the rollout',D.roll_pw,CR]];
 const bw=2.94;
 st.forEach((x,i)=>{const bx=M+i*(bw+0.19);
  s.addShape(p.ShapeType.roundRect,{x:bx,y:1.95,w:bw,h:2.75,rectRadius:0.07,fill:{color:'FFFFFF'},line:{color:x[5],width:1.5}});
  s.addText(x[0],{x:bx+0.18,y:2.08,w:bw-0.36,h:0.26,fontSize:10.5,bold:true,color:x[5],fontFace:BODY,margin:0,charSpacing:0.8});
  s.addText(x[1],{x:bx+0.18,y:2.38,w:bw-0.36,h:0.5,fontSize:13,bold:true,color:INK,fontFace:HEAD,margin:0});
  s.addText(x[2],{x:bx+0.18,y:2.92,w:bw-0.36,h:0.22,fontSize:9,bold:true,color:x[5],italic:true,fontFace:BODY,margin:0});
  s.addText(x[3],{x:bx+0.18,y:3.20,w:bw-0.36,h:1.0,fontSize:9.5,color:MUTE,fontFace:BODY,margin:0});
  s.addText(x[4].toFixed(2)+' person-weeks',{x:bx+0.18,y:4.32,w:bw-0.36,h:0.26,fontSize:10.5,bold:true,color:x[5],fontFace:BODY,margin:0});
  if(i<3) s.addShape(p.ShapeType.line,{x:bx+bw+0.02,y:3.32,w:0.15,h:0,line:{color:MUTE,width:1.25,endArrowType:'triangle'}});});
 s.addText('Where the effort goes',{x:M,y:4.95,w:W-2*M,h:0.3,fontSize:13,bold:true,color:INK,fontFace:HEAD,margin:0});
 let bx0=M; const tot=D.total_pw;
 [['Build',D.build_pw,CB],['Govern',D.govern_pw,CG],['Prove',D.prove_pw,CP],['Roll out',D.roll_pw,CR],
  ['Foundation beneath it all',D.found_pw,CF]].forEach(seg=>{
   const bwid=(W-2*M)*seg[1]/tot;
   s.addShape(p.ShapeType.rect,{x:bx0,y:5.32,w:bwid,h:0.42,fill:{color:seg[2]},line:{color:seg[2]}});
   s.addText(Math.round(seg[1]/tot*100)+'%',{x:bx0,y:5.32,w:bwid,h:0.42,fontSize:11,bold:true,color:'FFFFFF',align:'center',valign:'middle',fontFace:BODY,margin:0});
   s.addText(seg[0],{x:bx0,y:5.80,w:Math.max(bwid,1.4),h:0.24,fontSize:9,color:seg[2],bold:true,fontFace:BODY,margin:0});
   s.addText(seg[1].toFixed(2)+' pw',{x:bx0,y:6.02,w:Math.max(bwid,1.4),h:0.24,fontSize:8.5,color:MUTE,fontFace:BODY,margin:0});
   bx0+=bwid;});
 F(s,'Build is '+(D.build_pw/D.total_pw*100).toFixed(0)+'% of the programme. The three paths after it total '+D.nonhappy_pw.toFixed(2)+' person-weeks, '+(D.nonhappy_pw/D.build_pw).toFixed(2)+' times the build.');}

/* 6 govern */
{const s=p.addSlide(); T(s,'non-happy path (a) · govern','Access is not requested, it is proved and evidenced',
  'The work is not asking for permissions. It is demonstrating that enforcement holds under agent access, and producing the pack that lets Security sign a release — every release.');
 compTable(s,D.govern,1.80,CG,3.05);
 s.addShape(p.ShapeType.roundRect,{x:M,y:5.05,w:W-2*M,h:1.10,rectRadius:0.06,fill:{color:'FBF3EE'},line:{color:CG,width:1}});
 s.addText([{text:'Why this holds velocity.  ',options:{bold:true,color:CG}},
  {text:'Four separate Adobe bodies each own a decision on this path — IT for provisioning, Privacy for the redaction policy, IT Security for publishing, the AI Council for session-data retention. Three of them gate work that cannot begin without them. Identity pass-through and RBAC enforcement are also the mechanism behind the zero-access-violation criterion, so this path is not overhead: it is how one of the four acceptance tests is passed.',options:{color:INK}}],
  {x:M+0.18,y:5.18,w:W-2*M-0.36,h:0.90,fontSize:10,fontFace:BODY,margin:0,valign:'middle'});
 F(s,'Adobe owns the definition of what is sensitive and what may be retained. Ruvu builds the detection, the filtering, the tests and the evidence.');}

/* 7 prove - the loop */
{const s=p.addSlide(); T(s,'non-happy path (b) · prove','A wrong answer in production is the start of a seven-step loop',
  'This looks like testing and is not. It is a round trip through live behaviour, and every hop needs an Adobe counterpart who knows the platform.');
 const rows=[[{text:'Step',options:TH},{text:'Who does it',options:TH},{text:'Why it is not instant',options:TH}]];
 D.loop.forEach((l,i)=>rows.push([{text:(i+1)+'.  '+l[0],options:{bold:i===4?false:true,color:i===4?MUTE:INK}},
   {text:l[1],options:{color:l[1].indexOf('Adobe')>=0?CP:MUTE,bold:l[1].indexOf('Adobe')>=0}},{text:l[2],options:{color:MUTE}}]));
 TB(s,rows,{x:M,y:1.86,w:W-2*M,colW:[5.0,3.0,4.23],rowH:[0.24].concat(D.loop.map(()=>0.315)),fontSize:9.5});
 s.addShape(p.ShapeType.roundRect,{x:M,y:4.42,w:6.05,h:1.30,rectRadius:0.06,fill:{color:'F0F5F4'},line:{color:CP,width:1}});
 s.addText([{text:'One of seven steps is pure build work.  ',options:{bold:true,color:CP}},
   {text:'Step five. The other six are finding the behaviour, agreeing what the right answer was, getting it approved as an evaluation case, and proving the fix survives redeployment.',options:{color:INK}}],
   {x:M+0.18,y:4.55,w:5.69,h:1.05,fontSize:10,fontFace:BODY,margin:0,valign:'middle'});
 s.addShape(p.ShapeType.roundRect,{x:M+6.35,y:4.42,w:6.05,h:1.30,rectRadius:0.06,fill:{color:'F0F5F4'},line:{color:CP,width:1}});
 s.addText([{text:'The loop cannot run faster than Adobe can confirm the right answer.  ',options:{bold:true,color:CP}},
   {text:'A defect found on Monday that waits nine days for a route owner to confirm what the metric should have said is a nine-day defect, however fast the fix is.',options:{color:INK}}],
   {x:M+6.53,y:4.55,w:5.69,h:1.05,fontSize:10,fontFace:BODY,margin:0,valign:'middle'});
 s.addText(D.prove_pw.toFixed(2)+' person-weeks · '+D.prove_hrs.toLocaleString()+' hours across nine components: the harness, versioned test sets, answer keys, scoring, session tracing, citation validation, routing-quality measurement, baseline intake and the facilitated user panel.',
   {x:M,y:5.90,w:W-2*M,h:0.4,fontSize:10,color:MUTE,fontFace:BODY,margin:0});
 F(s,'Tracing is the input to this entire loop, and tracing cannot be switched on until the AI Council rules on session-data retention.');}

/* 8 roll out */
{const s=p.addSlide(); T(s,'non-happy path (c) · roll out','Reaching hundreds of users is a sequence, not a switch',
  'The pattern is never rebuilt. The proof is redone for every route, and each audience has to qualify before it grows.');
 const wr=[[{text:'Wave',options:TH},{text:'Routes to market',options:TH},{text:'What happens in it',options:TH}]];
 D.waves.forEach(x=>wr.push([{text:x[0],options:{bold:true,color:CR}},{text:x[1],options:{bold:true}},{text:x[2],options:{color:MUTE}}]));
 TB(s,wr,{x:M,y:1.86,w:W-2*M,colW:[1.35,2.45,8.43],rowH:0.30,fontSize:9.5});
 s.addText('The cycle each wave repeats',{x:M,y:3.35,w:W-2*M,h:0.3,fontSize:13,bold:true,color:INK,fontFace:HEAD,margin:0});
 const cyc=['Configure context, personas and routing weights for that route','Run the versioned test set against the route',
   'Clear the live bar — accuracy, latency, usability, access','Widen the audience','Watch observability before the next wave starts'];
 cyc.forEach((c,i)=>{const x=M+i*2.53;
   s.addShape(p.ShapeType.ellipse,{x,y:3.75,w:0.30,h:0.30,fill:{color:CR},line:{color:CR}});
   s.addText(String(i+1),{x,y:3.75,w:0.30,h:0.30,fontSize:9,bold:true,color:'FFFFFF',align:'center',valign:'middle',fontFace:BODY,margin:0});
   s.addText(c,{x,y:4.14,w:2.34,h:0.75,fontSize:9.5,color:INK,fontFace:BODY,margin:0});
   if(i<4) s.addShape(p.ShapeType.line,{x:x+0.36,y:3.90,w:2.10,h:0,line:{color:LINE,width:1.25,endArrowType:'triangle'}});});
 compTable(s,D.roll,4.95,CR,1.85);
 F(s,'Broad production rollout to every seat, and running the platform afterwards, sit outside this engagement — this is the work of getting each route qualified and live.');}

/* 9 joint operating model */
{const s=p.addSlide(); T(s,'the joint operating model','Two of the three paths depend on Adobe responding',
  'These turnarounds are what make the timeline achievable. They belong in the plan, not in a risk register.');
 const rows=[[{text:'Adobe owner',options:TH},{text:'The decision they own',options:TH},{text:'Assumed turnaround',options:TH},{text:'What stalls without it',options:TH}]];
 D.gates.forEach(g=>rows.push([{text:g[0],options:{bold:true,color:CG}},
   {text:[{text:g[1]+'\n',options:{bold:true}},{text:g[3],options:{color:MUTE,fontSize:8.5}}]},
   {text:g[2]?g[2]+' weeks':'throughput-bound',options:{align:'center',bold:true,color:g[2]?INK:ACC}},
   {text:g[4],options:{color:MUTE}}]));
 TB(s,rows,{x:M,y:1.90,w:W-2*M,colW:[1.75,5.55,1.55,3.38],rowH:[0.24].concat(D.gates.map(()=>0.52)),fontSize:9.5});
 s.addShape(p.ShapeType.roundRect,{x:M,y:5.35,w:W-2*M,h:0.92,rectRadius:0.06,fill:{color:'FBF3EE'},line:{color:ACC,width:1}});
 s.addText([{text:D.gate_weeks+' weeks of fixed approval time, plus one queue that has no fixed duration.  ',options:{bold:true,color:ACC}},
   {text:'Route-owner approvals are paced by reviewer capacity rather than by a clock, and they are the only Adobe dependency that grows as rollout widens. Named reviewers per route, with an agreed response window, is the single largest lever either side has on velocity.',options:{color:INK}}],
   {x:M+0.18,y:5.46,w:W-2*M-0.36,h:0.72,fontSize:10,fontFace:BODY,margin:0,valign:'middle'});
 F(s,'Stated as a shared obligation, not a caveat. Every one of these is a decision only Adobe can make.');}

/* 10 close */
{const s=p.addSlide(); s.background={color:DARK};
 s.addText('what we would like agreed'.toUpperCase(),{x:M,y:0.85,w:W-2*M,h:0.24,fontSize:11,bold:true,color:ACC,charSpacing:1.6,fontFace:BODY,margin:0});
 s.addText('Three asks, all small, all specific',{x:M,y:1.20,w:W-2*M,h:0.6,fontSize:30,bold:true,color:'FFFFFF',fontFace:HEAD,margin:0});
 const asks=[['Named counterparts per route to market','with an agreed turnaround for definition and answer-key approvals. This is the largest single lever on velocity, and the only Adobe dependency that grows as rollout widens.'],
  ['The AI Council decision on session-data retention, brought forward','Tracing is the input to the entire evaluation loop. Every week it is deferred is a week the loop cannot learn from live behaviour.'],
  ['A standing security review slot','rather than a per-release submission, so publishing becomes a scheduled event rather than a queue.']];
 asks.forEach((a,i)=>{const y=2.15+i*1.30;
  s.addShape(p.ShapeType.ellipse,{x:M,y:y+0.02,w:0.42,h:0.42,fill:{color:ACC},line:{color:ACC}});
  s.addText(String(i+1),{x:M,y:y+0.02,w:0.42,h:0.42,fontSize:15,bold:true,color:'FFFFFF',align:'center',valign:'middle',fontFace:HEAD,margin:0});
  s.addText(a[0],{x:M+0.66,y,w:11.4,h:0.36,fontSize:16,bold:true,color:'FFFFFF',fontFace:HEAD,margin:0});
  s.addText(a[1],{x:M+0.66,y:y+0.40,w:11.4,h:0.68,fontSize:11.5,color:'C9C2B8',fontFace:BODY,margin:0});});
 s.addText('We could build the four capability skills in about six weeks. Proving they meet your bar, on your data, under your governance, across five routes to market, is the other nine tenths.',
  {x:M,y:6.20,w:11.6,h:0.7,fontSize:13,italic:true,color:'FFFFFF',fontFace:HEAD,margin:0});}

p.writeFile({fileName:'what-building-an-agent-requires.pptx'}).then(f=>console.log('wrote',f));
