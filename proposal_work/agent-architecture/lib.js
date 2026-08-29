const pptxgen=require('pptxgenjs');
const C={ink:'23211E',mute:'6B6660',line:'DFDAD2',paper:'FFFFFF',dark:'23211E',acc:'B8531F',
 exist:'6B6660',newb:'1F527A',ext:'286B67',sec:'853553',eval:'A4471A',obs:'6B4F99',warn:'927620'};
const HEAD='Cambria',BODY='Calibri',W=13.333,Hh=7.5,M=0.5;
const TH={fill:{color:'F3EFE9'},color:C.ink,bold:true,fontSize:8.5,fontFace:BODY};
function T(s,k,t,sub){
 if(k)s.addText(k.toUpperCase(),{x:M,y:0.26,w:W-2*M,h:0.22,fontSize:9.5,bold:true,color:C.acc,charSpacing:1.4,fontFace:BODY,margin:0});
 s.addText(t,{x:M,y:0.46,w:W-2*M,h:0.5,fontSize:24,bold:true,color:C.ink,fontFace:HEAD,margin:0});
 if(sub)s.addText(sub,{x:M,y:0.98,w:W-2*M,h:0.42,fontSize:11,color:C.mute,fontFace:BODY,margin:0});}
function F(s,t){s.addText(t,{x:M,y:Hh-0.40,w:W-2*M,h:0.28,fontSize:8,color:C.mute,italic:true,fontFace:BODY,margin:0});}
function TB(s,rows,o){s.addTable(rows,Object.assign({fontFace:BODY,fontSize:8.5,color:C.ink,
 border:{type:'solid',pt:0.5,color:C.line},autoPage:false,valign:'top',margin:[2,4,2,4]},o));}
// a labelled node
function node(s,x,y,w,h,title,sub,col,opt){
 opt=opt||{};
 s.addShape('roundRect',{x,y,w,h,rectRadius:0.05,
   fill:{color:opt.fill||'FFFFFF'},line:{color:col,width:opt.wt||1.25,dashType:opt.dash||'solid'}});
 s.addText(title,{x:x+0.08,y:y+0.05,w:w-0.16,h:opt.th||0.30,fontSize:opt.ts||9.5,bold:true,
   color:col,fontFace:BODY,margin:0,valign:'top'});
 if(sub)s.addText(sub,{x:x+0.08,y:y+(opt.th||0.30)+0.02,w:w-0.16,h:h-(opt.th||0.30)-0.09,
   fontSize:opt.ss||7.5,color:C.mute,fontFace:BODY,margin:0,valign:'top'});}
// labelled connector: horizontal or vertical, with arrowhead, data label above, action below
function conn(s,x1,y1,x2,y2,dataLab,actionLab,col,opt){
 opt=opt||{}; col=col||C.mute;
 const horiz=Math.abs(y2-y1)<0.02;
 s.addShape('line',{x:Math.min(x1,x2),y:Math.min(y1,y2),
   w:Math.abs(x2-x1),h:Math.abs(y2-y1),
   line:{color:col,width:opt.wt||1.1,endArrowType:'triangle',dashType:opt.dash||'solid'}});
 const mx=(x1+x2)/2,my=(y1+y2)/2;
 if(dataLab){const lw=opt.lw||1.9;
  s.addText(dataLab,{x:mx-lw/2,y:horiz?my-0.30:my-0.16,w:lw,h:0.24,fontSize:6.8,bold:true,
    color:col,align:'center',fontFace:BODY,margin:0,fill:{color:'FFFFFF'}});}
 if(actionLab){const lw=opt.lw||1.9;
  s.addText(actionLab,{x:mx-lw/2,y:horiz?my+0.05:my+0.10,w:lw,h:0.24,fontSize:6.5,italic:true,
    color:C.mute,align:'center',fontFace:BODY,margin:0,fill:{color:'FFFFFF'}});}}
function tag(s,x,y,w,txt,src){
 const col=src==='ADOBE'?C.newb:C.acc;
 s.addShape('roundRect',{x,y,w,h:0.30,rectRadius:0.05,
   fill:{color:src==='ADOBE'?'EEF3F8':'FBF1EA'},line:{color:col,width:0.75}});
 s.addText([{text:(src==='ADOBE'?'ADOBE BAR  ':'PROPOSED  '),options:{bold:true,fontSize:5.8,color:col}},
   {text:txt,options:{fontSize:7,color:C.ink}}],
   {x:x+0.06,y,w:w-0.12,h:0.30,fontFace:BODY,margin:0,valign:'middle'});}
function legend(s,y,items){
 let x=M;
 items.forEach(it=>{
  s.addShape('roundRect',{x,y:y+0.03,w:0.26,h:0.16,rectRadius:0.03,
    fill:{color:'FFFFFF'},line:{color:it[1],width:1.25,dashType:it[2]||'solid'}});
  s.addText(it[0],{x:x+0.34,y,w:it[3]||2.3,h:0.22,fontSize:8,color:C.mute,fontFace:BODY,margin:0});
  x+=(it[3]||2.3)+0.5;});}
module.exports={pptxgen,C,HEAD,BODY,W,Hh,M,TH,T,F,TB,node,conn,tag,legend};
