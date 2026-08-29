const pptxgen = require('pptxgenjs');
const fs = require('fs');
const D = JSON.parse(fs.readFileSync('deck_data.json','utf8'));

const INK='23211E', MUTE='6B6660', LINE='DFDAD2', PAPER='FFFFFF', DARK='23211E';
const ACC='B8531F';
const SEATC={EAA:'6B4F99',CA:'286B67',DEK:'A4471A',EVS:'1F527A',AWE:'853553',PL:'4A4844'};
const TIERC={foundation:'297FBC',once:'47883A',pathfinder:'927620',waves:'CB5348'};
const HEAD='Cambria', BODY='Calibri';
const W=13.333, Hh=7.5, M=0.55;

const p=new pptxgen(); p.layout='LAYOUT_WIDE';
p.defineSlideMaster({title:'BASE', background:{color:PAPER}});

function title(s, kicker, t, sub){
  if(kicker) s.addText(kicker.toUpperCase(),{x:M,y:0.30,w:W-2*M,h:0.22,fontSize:10,bold:true,
    color:ACC,charSpacing:1.4,fontFace:BODY,margin:0});
  s.addText(t,{x:M,y:0.52,w:W-2*M,h:0.52,fontSize:26,bold:true,color:INK,fontFace:HEAD,margin:0});
  if(sub) s.addText(sub,{x:M,y:1.04,w:W-2*M,h:0.24,fontSize:11,color:MUTE,fontFace:BODY,margin:0});
}
function chips(s, list, y){
  let x=M;
  list.forEach(c=>{
    const col=c.k==='sec'?MUTE:(c.k==='rtm'?TIERC.waves:TIERC[c.k]||MUTE);
    const w=Math.max(0.72, c.t.length*0.070+0.22);
    s.addShape(p.ShapeType.roundRect,{x,y,w,h:0.245,rectRadius:0.12,fill:{color:PAPER},
      line:{color:col,width:0.75}});
    s.addText(c.t,{x,y,w,h:0.245,fontSize:8,bold:true,color:col,align:'center',
      valign:'middle',fontFace:BODY,margin:0});
    x+=w+0.09;
  });
  return y+0.36;
}
function foot(s, txt){
  s.addText(txt,{x:M,y:Hh-0.42,w:W-2*M,h:0.28,fontSize:8.5,color:MUTE,italic:true,
    fontFace:BODY,margin:0});
}
const TH={fill:{color:'F3EFE9'},color:INK,bold:true,fontSize:8.5,fontFace:BODY};
function tbl(s,rows,opts){ s.addTable(rows,Object.assign({fontFace:BODY,fontSize:8.5,color:INK,
  border:{type:'solid',pt:0.5,color:LINE},autoPage:false,valign:'top'},opts)); }

/* ---------- 1 title ---------- */
{const s=p.addSlide(); s.background={color:DARK};
 s.addText('Deck-aligned resource allocation',{x:M,y:2.45,w:W-2*M,h:0.8,fontSize:40,bold:true,
   color:'FFFFFF',fontFace:HEAD,margin:0});
 s.addText('Chapters 1 and 2 · milestone by milestone · person-weeks and person-hours by seat',
   {x:M,y:3.30,w:W-2*M,h:0.4,fontSize:15,color:'C9C2B8',fontFace:BODY,margin:0});
 [['9','milestones'],['62','activity placements'],['176.17','person-weeks'],
  [D.flow.chainWeeks,'of strictly serial work']].forEach((v,i)=>{
   const x=M+i*3.05;
   s.addText(v[0],{x,y:4.35,w:2.8,h:0.6,fontSize:30,bold:true,color:ACC,fontFace:HEAD,margin:0});
   s.addText(v[1],{x,y:4.98,w:2.8,h:0.3,fontSize:10.5,color:'C9C2B8',fontFace:BODY,margin:0});
 });
 s.addText('Built from the staffing ledger, re-composed onto the milestone structure printed in '
   +'Adobe_Ch12Proposal_Consolidated_v22. Neither source asset is modified.',
   {x:M,y:6.55,w:W-2*M,h:0.4,fontSize:9.5,color:'9A938A',fontFace:BODY,margin:0});
}

/* ---------- allocation: sequence ---------- */
function seqSlide(ch){
  const C=D.chapters[ch], s=p.addSlide();
  title(s, `${C.human} allocation`, 'Milestone sequence',
    `Windows are the deck's own and they overlap. Milestone effort therefore sums to more than a flat crew held across the whole chapter — the overlap is where peak load sits.`);
  let y=1.36;
  s.addText('Scope tiers — how business-facing each milestone is',{x:M,y,w:W-2*M,h:0.24,
    fontSize:12,bold:true,color:INK,fontFace:HEAD,margin:0}); y+=0.30;
  const tr=[[{text:'Tier',options:TH},{text:'What it means',options:TH},{text:'Milestones',options:TH}]];
  C.tiers.forEach(t=>tr.push([{text:t.name,options:{bold:true,color:TIERC[t.key],fontSize:8.5}},
    {text:t.desc,options:{fontSize:8}},{text:t.ms.join(', '),options:{fontSize:8.5}}]));
  tbl(s,tr,{x:M,y,w:W-2*M,colW:[1.75,8.4,2.07],rowH:0.20});
  y+=0.26+C.tiers.length*0.30;
  const hr=[[{text:'Milestone',options:TH},{text:'Scope tier and BRD sections',options:TH},
    {text:'Where it comes from in the deck',options:TH},{text:'Window',options:TH},
    {text:'Activities',options:TH},{text:'Person-weeks',options:TH},{text:'Person-hours',options:TH}]];
  C.sequence.forEach(m=>{
    hr.push([
      {text:[{text:m.name+'\n',options:{bold:true,fontSize:8.5}},
             {text:m.id,options:{color:MUTE,fontSize:8}}]},
      {text:m.chips.map(c=>c.t).join('  ·  '),options:{fontSize:7.5,color:MUTE}},
      {text:m.refs.map(r=>`Slide ${r.n} — ${r.t}`).join('\n'),options:{fontSize:7.5,color:MUTE}},
      {text:m.window+'\n'+m.dur,options:{fontSize:8}},
      {text:String(m.n),options:{align:'right',fontSize:8.5}},
      {text:m.pw.toFixed(2),options:{align:'right',fontSize:8.5}},
      {text:m.hrs.toLocaleString(),options:{align:'right',fontSize:8.5}}]);
  });
  const tot=C.sequence.reduce((a,m)=>a+m.pw,0), th=C.sequence.reduce((a,m)=>a+m.hrs,0);
  hr.push([{text:'Chapter total, derived',options:{bold:true,fontSize:8.5}},{text:''},{text:''},
    {text:C.spanText,options:{fontSize:8}},
    {text:String(C.sequence.reduce((a,m)=>a+m.n,0)),options:{align:'right',bold:true,fontSize:8.5}},
    {text:tot.toFixed(2),options:{align:'right',bold:true,fontSize:8.5}},
    {text:th.toLocaleString(),options:{align:'right',bold:true,fontSize:8.5}}]);
  tbl(s,hr,{x:M,y,w:W-2*M,colW:[2.55,2.75,3.25,1.05,0.72,0.95,0.95],rowH:0.22});
  foot(s,'Only the milestones nearest rollout carry a named route to market. Everything before them is capability no single route can be charged for.');
}

/* ---------- allocation: one milestone ---------- */
function msSlide(ch,mi){
  const C=D.chapters[ch], m=C.milestones[mi], s=p.addSlide();
  title(s, `${C.human} · milestone ${m.id}`, m.name,
    `${m.window} · ${m.dur} · ${m.n} activities · ${m.pw.toFixed(2)} person-weeks · ${m.hrs.toLocaleString()} person-hours`);
  let y=chips(s,m.chips,1.34);
  s.addText(m.why,{x:M,y,w:W-2*M,h:0.34,fontSize:10,color:INK,fontFace:BODY,margin:0}); y+=0.38;
  s.addText([{text:'Scope tier. ',options:{bold:true}},{text:m.tierDesc+'  '},
             {text:'Effort by BRD section. ',options:{bold:true}},{text:m.mix}],
    {x:M,y,w:W-2*M,h:0.30,fontSize:8.5,color:MUTE,fontFace:BODY,margin:0}); y+=0.34;
  const seats=m.seats;
  const unit=c=>({text:[{text:'\n',options:{fontSize:2}},
                        {text:'(pw, hrs)',options:{fontSize:7,bold:false,color:MUTE}}]});
  const hcell=(label,col,u)=>({text:[{text:label,options:{bold:true,fontSize:8.5,color:col||INK}},
      {text:'\n'+u,options:{bold:false,fontSize:7,color:MUTE}}],
      options:{fill:{color:'F3EFE9'},valign:'bottom'}});
  const hdr=[hcell('Activity',INK,'name'),hcell('Ceiling',INK,'(people)')]
    .concat(seats.map(sk=>hcell(D.seatName[sk],SEATC[sk],'(pw, hrs)')))
    .concat([hcell('Activity total',INK,'(pw, hrs)')]);
  const rows=[hdr];
  m.rows.forEach(r=>{
    const line=[{text:r.name,options:{bold:true}},{text:String(r.conc),options:{align:'right'}}];
    seats.forEach(sk=>{const v=r.seats[sk];
      line.push(v&&v[0]>0?{text:[{text:v[0].toFixed(2)+'  ',options:{}},
        {text:v[1].toLocaleString()+' h',options:{color:MUTE,fontSize:6.5}}],options:{align:'right'}}
        :{text:'—',options:{align:'right',color:LINE}});});
    line.push({text:[{text:r.total[0].toFixed(2)+'  ',options:{bold:true}},
      {text:r.total[1].toLocaleString()+' h',options:{color:MUTE,fontSize:6.5}}],options:{align:'right'}});
    rows.push(line);
  });
  const tl=[{text:'Milestone total',options:{bold:true}},{text:''}];
  seats.forEach(sk=>tl.push({text:[{text:m.msTotal[sk].toFixed(2)+'  ',options:{bold:true}},
    {text:Math.round(m.msTotal[sk]*40).toLocaleString()+' h',options:{fontSize:6.5}}],options:{align:'right'}}));
  tl.push({text:[{text:m.msTotalAll.toFixed(2)+'  ',options:{bold:true}},
    {text:Math.round(m.msTotalAll*40).toLocaleString()+' h',options:{fontSize:6.5}}],options:{align:'right'}});
  rows.push(tl);
  const fl=[{text:'Full-time equivalents across the window',options:{color:MUTE}},{text:''}];
  seats.forEach(sk=>fl.push({text:m.fte[sk].toFixed(2),options:{align:'right',color:MUTE}}));
  fl.push({text:''}); rows.push(fl);
  const nseat=seats.length;
  const avail=W-2*M-3.30-0.62;
  // fit the table between the intro text and the footer: shrink type before overflowing
  const room=(Hh-0.60)-y, hdrH=0.30;
  const per=Math.max(0.155,Math.min(0.26,(room-hdrH)/(rows.length-1)));
  const fs=Math.max(6.2,Math.min(8.5,per*33));
  const rh=[hdrH].concat(rows.slice(1).map(()=>per));
  tbl(s,rows,{x:M,y,w:W-2*M,fontSize:fs,margin:[1,3,1,3],
    colW:[3.30,0.62].concat(seats.map(()=>avail/(nseat+1))).concat([avail/(nseat+1)]),rowH:rh});
  foot(s,'Finished when: '+m.exit+'   ·   '+m.refs.join('   ·   '));
}

/* ---------- allocation: chapter total ---------- */
function totSlide(ch){
  const C=D.chapters[ch], s=p.addSlide();
  title(s, `${C.human} allocation`, `${C.human} total by seat`,
    'Seat names are the deck’s own, from slides 40 and 41. Ledger role codes stay on every activity table so any figure walks back to the staffing analysis.');
  let y=1.42;
  const rows=[[{text:'Seat',options:TH},{text:'Person-weeks',options:TH},{text:'Person-hours',options:TH},
    {text:'Full-time equivalents over the chapter',options:TH},{text:'Deck states',options:TH},
    {text:'Deviation',options:TH}]];
  C.total.forEach(r=>{
    const dev=r.dev==='held';
    rows.push([{text:r.seat+(dev?'  (held)':''),options:{fontSize:9.5,bold:true}},
      {text:r.pw.toFixed(2),options:{align:'right',fontSize:9.5}},
      {text:r.hrs.toLocaleString(),options:{align:'right',fontSize:9.5}},
      {text:r.fte.toFixed(2),options:{align:'right',fontSize:9.5}},
      {text:r.deck?r.deck.toLocaleString():'—',options:{align:'right',fontSize:9.5}},
      {text:r.dev,options:{align:'right',bold:!dev,fontSize:9.5,color:dev?MUTE:ACC}}]);
  });
  const g=C.grand;
  rows.push([{text:'Total',options:{bold:true,fontSize:10}},
    {text:g.pw.toFixed(2),options:{align:'right',bold:true,fontSize:10}},
    {text:g.hrs.toLocaleString(),options:{align:'right',bold:true,fontSize:10}},
    {text:g.fte.toFixed(2),options:{align:'right',bold:true,fontSize:10}},
    {text:g.deck.toLocaleString(),options:{align:'right',bold:true,fontSize:10}},
    {text:g.dev,options:{align:'right',bold:true,fontSize:10,color:ACC}}]);
  tbl(s,rows,{x:M,y,w:W-2*M,colW:[3.6,1.7,1.7,2.6,1.5,1.13],rowH:0.30,fontSize:9.5});
  y+=0.42+rows.length*0.30;
  s.addShape(p.ShapeType.roundRect,{x:M,y,w:W-2*M,h:0.95,rectRadius:0.06,fill:{color:'F7F3ED'},
    line:{color:LINE,width:0.75}});
  s.addText([{text:'Program Lead is carried at the deck’s stated hours rather than derived. ',
      options:{bold:true}},
    {text:'The ledger models no management, steering or commercial overhead — its delivery-coordination '
      +'role is 2.3 person-weeks across the whole programme and is marked uncosted — so a derived '
      +'figure would understate the seat rather than measure it.'}],
    {x:M+0.16,y:y+0.10,w:W-2*M-0.32,h:0.75,fontSize:9.5,color:INK,fontFace:BODY,margin:0,valign:'middle'});
  foot(s,'Deviation compares this plan against the per-seat hours printed on deck slides 40 and 41.');
}

/* ---------- swimlane: how to read ---------- */
function swimIntro(ch){
  const C=D.chapters[ch], s=p.addSlide();
  title(s, `${C.human} swimlane`, 'How to read the swimlane',
    'One column per seat, so the chart shows who is working at the same moment and where a seat carries a stretch of the chapter alone.');
  let y=1.42;
  const bl=[
   ['Time runs down the page, earliest at the top.','The seats run across it. Each row is one activity, listed in the order it starts, grouped under its milestone.'],
   ['A bar means that seat works on that activity.','The bar spans the weeks the activity runs. The number on it is that seat’s person-weeks.'],
   ['Activity timings are derived, not carried.','The ledger times activities against the original eight-milestone structure, which this plan replaces. Each activity runs for its effort divided by its concurrency ceiling, placed as early as its predecessors allow, inside its deck window.'],
   ['The chart is sparse, and that is the work, not a drawing fault.',`It is not sequential — at the busiest point ${C.swim.peak} activities run at once, ${C.swim.mean} on average. Bars are short (${C.swim.meanDur} mean) against a ${C.spanText} axis, and each activity uses only a few seats.`]];
  bl.forEach(b=>{
    s.addShape(p.ShapeType.ellipse,{x:M,y:y+0.05,w:0.14,h:0.14,fill:{color:ACC},line:{color:ACC}});
    s.addText([{text:b[0]+'  ',options:{bold:true,color:INK}},{text:b[1],options:{color:MUTE}}],
      {x:M+0.28,y,w:7.1,h:0.62,fontSize:10,fontFace:BODY,margin:0,valign:'top'});
    y+=0.70;
  });
  // legend
  let ly=1.42;
  s.addText('Colour code — one per seat',{x:8.0,y:ly,w:4.8,h:0.26,fontSize:12,bold:true,
    color:INK,fontFace:HEAD,margin:0}); ly+=0.34;
  C.lanes.forEach(k=>{
    s.addShape(p.ShapeType.roundRect,{x:8.0,y:ly+0.02,w:0.30,h:0.17,rectRadius:0.04,
      fill:{color:SEATC[k]},line:{color:SEATC[k]}});
    s.addText(D.seatName[k],{x:8.42,y:ly-0.02,w:4.3,h:0.26,fontSize:10,bold:true,
      color:SEATC[k],fontFace:BODY,margin:0});
    ly+=0.30;
  });
  s.addShape(p.ShapeType.roundRect,{x:8.0,y:ly+0.02,w:0.30,h:0.17,rectRadius:0.04,
    fill:{color:'F5E6DC'},line:{color:LINE}});
  s.addText('Milestone band',{x:8.42,y:ly-0.02,w:4.3,h:0.26,fontSize:10,color:MUTE,fontFace:BODY,margin:0});
  ly+=0.44;
  s.addText('Program Lead has no lane — its hours are held from the deck rather than derived per activity, so there is nothing to place on a timeline.',
    {x:8.0,y:ly,w:4.8,h:0.6,fontSize:9,color:MUTE,italic:true,fontFace:BODY,margin:0});
  ly+=0.70;
  const lr=[[{text:'Seat',options:TH},{text:'Person-weeks',options:TH},{text:'Person-hours',options:TH},{text:'Average FTE',options:TH}]];
  C.swim.load.forEach(r=>lr.push([{text:r.seat,options:{fontSize:8.5}},
    {text:r.pw.toFixed(2),options:{align:'right',fontSize:8.5}},
    {text:r.hrs.toLocaleString(),options:{align:'right',fontSize:8.5}},
    {text:r.avg.toFixed(2),options:{align:'right',fontSize:8.5}}]));
  tbl(s,lr,{x:8.0,y:ly,w:4.8,colW:[2.0,1.0,1.0,0.8],rowH:0.20});
  foot(s,'Effort and roles are carried from the ledger unchanged. Only the start and finish of each activity are derived.');
}

/* ---------- swimlane chart ---------- */
function swimChart(ch){
  const C=D.chapters[ch], s=p.addSlide(), rows=C.swim.rows, lanes=C.lanes;
  title(s, `${C.human} swimlane`, `${C.human} · activity by seat, over ${C.spanText}`);
  const GUT=3.05, X0=M, TOP=1.30, BOT=Hh-0.52;
  const LW=(W-2*M-GUT)/lanes.length, RH=(BOT-TOP-0.22)/rows.length;
  const FS=Math.max(5.5, Math.min(8, RH*54));
  lanes.forEach((k,i)=>{
    const x=X0+GUT+i*LW;
    s.addText(D.seatName[k],{x,y:TOP-0.24,w:LW-0.06,h:0.20,fontSize:8.5,bold:true,
      color:SEATC[k],fontFace:BODY,margin:0});
    [0,0.5,1].forEach(f=>{
      s.addShape(p.ShapeType.line,{x:x+f*(LW-0.12),y:TOP,w:0,h:BOT-TOP,
        line:{color:LINE,width:0.5}});
    });
    s.addText('0',{x:x-0.09,y:BOT+0.02,w:0.3,h:0.16,fontSize:7,color:MUTE,align:'center',margin:0});
    s.addText(String(Math.round(C.span)),{x:x+(LW-0.12)-0.15,y:BOT+0.02,w:0.3,h:0.16,fontSize:7,
      color:MUTE,align:'center',margin:0});
  });
  s.addText('Activity, earliest first',{x:X0,y:TOP-0.24,w:GUT,h:0.20,fontSize:8.5,bold:true,
    color:INK,fontFace:BODY,margin:0});
  s.addText(`weeks from the start of ${C.human.toLowerCase()}`,{x:X0,y:BOT+0.02,w:GUT,h:0.16,
    fontSize:7,color:MUTE,margin:0});
  let y=TOP;
  rows.forEach(r=>{
    if(r.kind==='ms'){
      s.addShape(p.ShapeType.rect,{x:X0,y,w:W-2*M,h:RH,fill:{color:'F5E6DC'},line:{color:'F5E6DC'}});
      s.addText([{text:r.name,options:{bold:true,color:INK}},
                 {text:'   '+r.id+' · '+r.meta,options:{color:MUTE}}],
        {x:X0+0.05,y,w:W-2*M-0.1,h:RH,fontSize:Math.min(FS+0.5,8),fontFace:BODY,margin:0,valign:'middle'});
    } else {
      s.addText(r.name,{x:X0+0.05,y,w:GUT-0.12,h:RH,fontSize:FS,color:INK,fontFace:BODY,
        margin:0,valign:'middle'});
      lanes.forEach((k,i)=>{
        const v=r.bars[k]; if(!v) return;
        const x=X0+GUT+i*LW, aw=LW-0.12;
        const bx=x+(r.st/C.span)*aw, bw=Math.max(0.05,((r.fi-r.st)/C.span)*aw);
        s.addShape(p.ShapeType.roundRect,{x:bx,y:y+RH*0.18,w:bw,h:RH*0.64,rectRadius:0.02,
          fill:{color:SEATC[k]},line:{color:SEATC[k]}});
        if(bw>0.34) s.addText(v.toFixed(2),{x:bx+0.02,y:y+RH*0.10,w:bw-0.03,h:RH*0.80,
          fontSize:Math.max(5,FS-0.8),color:'FFFFFF',bold:true,fontFace:BODY,margin:0,valign:'middle'});
      });
    }
    y+=RH;
  });
}

/* ---------- flowchart, horizontal ---------- */
function flowSlide(){
  const s=p.addSlide(), F=D.flow;
  title(s,'chapters 1 and 2 combined','What must run in sequence, and what can run at the same time',
    `${F.tot-F.seq} of ${F.tot} activity placements sit off the critical path. The critical path holds ${F.chainWeeks} of strictly serial work against 176.17 person-weeks of total effort — the programme is limited by headcount, not by sequence.`);
  const BW=1.52, BH=1.02, X0=M, TOP=2.18, PITCH=(W-2*M-BW)/(F.rows.length-1);
  const pos={};
  F.rows.forEach(r=>{
    const x=X0+r.r*PITCH;
    r.ms.forEach((mid,i)=>{
      const y=r.ms.length===1?TOP+0.62:TOP+i*1.30;
      pos[mid]={x,y};
    });
  });
  // connectors, numbered
  const rankOf={}; F.rows.forEach(r=>r.ms.forEach(m=>rankOf[m]=r.r));
  const C6=c=>c.replace('#','').toUpperCase();
  // stagger the point each arrow leaves and enters a box, so parallel arrows never share a line
  const outN={}, inN={}, outI={}, inI={};
  F.edges.forEach(e=>{outN[e.a]=(outN[e.a]||0)+1; inN[e.b]=(inN[e.b]||0)+1;});
  const skips=F.edges.map((e,i)=>({e,i,span:rankOf[e.b]-rankOf[e.a]})).filter(x=>x.span>1)
                     .sort((a,b)=>b.span-a.span);
  const laneOf={}; skips.forEach((x,k)=>{laneOf[x.i]=1.36+k*0.113;});
  // adjacent-column arrows share the gap between two columns: give each its own elbow x
  const gapKey=e=>rankOf[e.a]; const gapN={}, gapI={};
  F.edges.forEach(e=>{if(rankOf[e.b]-rankOf[e.a]<=1) gapN[gapKey(e)]=(gapN[gapKey(e)]||0)+1;});
  const badges=[];
  const free=(x,y)=>{
    for(const b of badges) if(Math.abs(b.x-x)<0.26 && Math.abs(b.y-y)<0.24) return false;
    for(const k of Object.keys(pos)){const q=pos[k];
      if(x>q.x-0.14 && x<q.x+BW+0.14 && y>q.y-0.12 && y<q.y+BH+0.12) return false;}
    return true;
  };
  F.edges.forEach((e,i)=>{
    const a=pos[e.a], b=pos[e.b], col=C6(D.msCol[e.a]), wt=e.crit?2.25:1;
    outI[e.a]=(outI[e.a]||0)+1; inI[e.b]=(inI[e.b]||0)+1;
    const y1=a.y+BH*outI[e.a]/(outN[e.a]+1);
    const y2=b.y+BH*inI[e.b]/(inN[e.b]+1);
    let bx,by;
    if(rankOf[e.b]-rankOf[e.a]<=1){
      const g=gapKey(e); gapI[g]=(gapI[g]||0)+1;
      const gx0=a.x+BW, gap=PITCH-BW;
      const midx=gx0+gap*gapI[g]/(gapN[g]+1);
      s.addShape(p.ShapeType.line,{x:gx0,y:y1,w:midx-gx0,h:0,line:{color:col,width:wt}});
      if(Math.abs(y2-y1)>0.01)
        s.addShape(p.ShapeType.line,{x:midx,y:Math.min(y1,y2),w:0,h:Math.abs(y2-y1),
          line:{color:col,width:wt}});
      s.addShape(p.ShapeType.line,{x:midx,y:y2,w:b.x-midx,h:0,
        line:{color:col,width:wt,endArrowType:'triangle'}});
      // number goes on the longer straight run, never on the elbow
      const cands=[[gx0+(midx-gx0)/2,y1],[midx+(b.x-midx)/2,y2],
                   [gx0+(midx-gx0)*0.25,y1],[midx+(b.x-midx)*0.75,y2],
                   [midx,(y1+y2)/2]];
      const hit=cands.find(c=>free(c[0],c[1]))||cands[0]; bx=hit[0]; by=hit[1];
    } else {
      const lane=laneOf[i], x1=a.x+BW*0.5+((i%3)-1)*0.16, x2=b.x+BW*0.5+((i%3)-1)*0.16;
      s.addShape(p.ShapeType.line,{x:x1,y:lane,w:0,h:a.y-lane,line:{color:col,width:wt}});
      s.addShape(p.ShapeType.line,{x:Math.min(x1,x2),y:lane,w:Math.abs(x2-x1),h:0,
        line:{color:col,width:wt}});
      s.addShape(p.ShapeType.line,{x:x2,y:lane,w:0,h:b.y-lane,
        line:{color:col,width:wt,endArrowType:'triangle'}});
      const lo=Math.min(x1,x2), span=Math.abs(x2-x1);
      const cands=[0.5,0.35,0.65,0.22,0.78,0.12,0.88].map(f=>[lo+span*f,lane]);
      const hit=cands.find(c=>free(c[0],c[1]))||cands[0]; bx=hit[0]; by=hit[1];
    }
    badges.push({x:bx,y:by});
    s.addShape(p.ShapeType.ellipse,{x:bx-0.105,y:by-0.105,w:0.21,h:0.21,
      fill:{color:'FFFFFF'},line:{color:col,width:e.crit?1.5:0.75}});
    s.addText(String(i+1),{x:bx-0.105,y:by-0.105,w:0.21,h:0.21,fontSize:6.5,bold:true,
      color:col,align:'center',valign:'middle',fontFace:BODY,margin:0});
  });
  // boxes
  Object.keys(F.boxes).forEach(mid=>{
    const bx=F.boxes[mid], q=pos[mid], col=D.msCol[mid].replace('#','').toUpperCase();
    s.addShape(p.ShapeType.roundRect,{x:q.x,y:q.y,w:BW,h:BH,rectRadius:0.05,
      fill:{color:'FFFFFF'},line:{color:col,width:1.5}});
    s.addText([{text:mid+'  ',options:{bold:true,color:col,fontSize:8}},
               {text:bx.ch,options:{color:MUTE,fontSize:6.5}}],
      {x:q.x+0.07,y:q.y+0.04,w:BW-0.14,h:0.18,fontFace:BODY,margin:0});
    s.addText(bx.name,{x:q.x+0.07,y:q.y+0.22,w:BW-0.14,h:0.50,fontSize:7,color:INK,
      fontFace:BODY,margin:0,valign:'top'});
    s.addText(`${bx.n} activities · ${bx.pw.toFixed(1)} person-weeks\n${bx.seq} on critical path · ${bx.par} off critical path`,
      {x:q.x+0.07,y:q.y+BH-0.36,w:BW-0.14,h:0.34,fontSize:5.8,color:MUTE,fontFace:BODY,margin:0});
  });
  // legend + numbered edge list
  const LY=TOP+2.62;
  s.addShape(p.ShapeType.line,{x:M,y:LY-0.10,w:0.85,h:0,line:{color:'6B4F99',width:2.25}});
  s.addText('thick = on the critical path',{x:M+0.95,y:LY-0.22,w:2.2,h:0.22,fontSize:8,bold:true,
    color:INK,fontFace:BODY,margin:0});
  s.addShape(p.ShapeType.line,{x:M+3.25,y:LY-0.10,w:0.85,h:0,line:{color:'6B4F99',width:1}});
  s.addText('thin = off the critical path, has slack',{x:M+4.20,y:LY-0.22,w:2.9,h:0.22,fontSize:8,
    color:MUTE,fontFace:BODY,margin:0});
  s.addText('Arrow colour matches the box it leaves. Numbers key to the list below. Boxes in one column have no dependency between them.',
    {x:M+7.25,y:LY-0.22,w:5.4,h:0.22,fontSize:8,color:MUTE,italic:true,fontFace:BODY,margin:0});
  const half=Math.ceil(F.edges.length/2);
  [0,1].forEach(cI=>{
    const items=F.edges.slice(cI*half,(cI+1)*half);
    const rows=items.map((e,j)=>{const n=cI*half+j+1;
      const c=D.msCol[e.a].replace('#','').toUpperCase();
      return [{text:String(n),options:{align:'center',bold:true,fontSize:7,color:c}},
              {text:`${e.a} → ${e.b}`,options:{fontSize:7,color:c,bold:true}},
              {text:e.lab+(e.crit?'   (critical path)':''),
               options:{fontSize:7,bold:e.crit,color:e.crit?INK:MUTE}}];});
    tbl(s,rows,{x:M+cI*6.35,y:LY+0.10,w:6.1,colW:[0.32,0.85,4.93],rowH:0.155,
      border:{type:'none'},fontSize:7});
  });
  foot(s,'Arrow numbers key to the list above. The chart runs left to right here; the HTML version runs top to bottom.');
}

/* ---------- assemble ---------- */
seqSlide('CH1'); [0,1,2,3].forEach(i=>msSlide('CH1',i)); totSlide('CH1');
swimIntro('CH1'); swimChart('CH1');
seqSlide('CH2'); [0,1,2,3,4].forEach(i=>msSlide('CH2',i)); totSlide('CH2');
swimIntro('CH2'); swimChart('CH2');
flowSlide();
p.writeFile({fileName:'deck-aligned-allocation.pptx'}).then(f=>console.log('wrote',f));
