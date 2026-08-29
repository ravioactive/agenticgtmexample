CSS = """
:root{
  --bg:#fbfaf8; --ink:#1a1a1a; --mute:#5c5a55; --line:#e2ded6; --card:#ffffff;
  --accent:#b8531f; --accent-soft:#f5e6dc; --ok:#2f6f4f; --warn:#8a6d1f; --defer:#6b6b6b;
  /* Bar fills are pinned in both colour schemes. White label ink sits on them, so the fill
     cannot follow the theme without dropping the label under 3:1 in dark mode. */
  --s-eaa:#6b4f99; --s-ca:#286b67; --s-dek:#a4471a; --s-evs:#1f527a; --s-awe:#853553; --s-pl:#4a4844;
  --measure:74ch; --fs:15px;
}
@media (prefers-color-scheme:dark){:root{
  --bg:#16171a; --ink:#e9e7e2; --mute:#a6a29a; --line:#2e3034; --card:#1d1f23;
  --accent:#e8875a; --accent-soft:#3a2a20; --ok:#7fc0a0; --warn:#d8b862; --defer:#8b8b8b;
  /* --s-* deliberately NOT redefined here: see the note above. */
}}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--ink);
  font:var(--fs)/1.62 ui-serif,Georgia,"Iowan Old Style",serif;-webkit-text-size-adjust:100%}
#wrap{display:flex;min-height:100vh}
nav{width:264px;flex:0 0 264px;border-right:1px solid var(--line);padding:22px 0 60px;
  position:sticky;top:0;height:100vh;overflow-y:auto;background:var(--card)}
nav h4{margin:0 20px 4px;font:600 12px/1.4 ui-sans-serif,system-ui;letter-spacing:.09em;
  text-transform:uppercase;color:var(--mute)}
nav .grp{margin:16px 0 4px}
nav a{display:block;padding:7px 20px;color:var(--ink);text-decoration:none;
  font:14px/1.35 ui-sans-serif,system-ui;border-left:3px solid transparent}
nav a:hover{background:var(--accent-soft)}
nav a.on{border-left-color:var(--accent);background:var(--accent-soft);font-weight:600}
nav a.def{color:var(--defer)}
main{flex:1;min-width:0;padding:34px 40px 120px;max-width:1500px}
.pg{display:none}.pg.on{display:block}
h1{font:600 30px/1.22 ui-sans-serif,system-ui;margin:0 0 6px;letter-spacing:-.012em}
h2{font:600 20px/1.3 ui-sans-serif,system-ui;margin:34px 0 8px;letter-spacing:-.008em}
h3{font:600 16px/1.35 ui-sans-serif,system-ui;margin:24px 0 6px}
p,li{max-width:var(--measure)}
p{margin:0 0 12px}
.lede{color:var(--mute);font-size:16px;max-width:var(--measure);margin-bottom:20px}
.kicker{font:600 11px/1.4 ui-sans-serif,system-ui;letter-spacing:.1em;text-transform:uppercase;
  color:var(--accent);margin:0 0 6px}
table{border-collapse:collapse;margin:14px 0 20px;font:13.5px/1.5 ui-sans-serif,system-ui;width:100%}
th,td{border-bottom:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}
th{font-weight:600;color:var(--mute);font-size:12px;letter-spacing:.03em;text-transform:uppercase;
  border-bottom:1.5px solid var(--line)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
tr.tot td{font-weight:700;border-top:1.5px solid var(--line);border-bottom:none}
tr.sub td{background:var(--accent-soft)}
.wide{max-width:none}
.box{border:1px solid var(--line);background:var(--card);border-radius:8px;padding:16px 18px;
  margin:16px 0;max-width:var(--measure)}
.box.wide{max-width:none}
.box h3{margin-top:0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px;max-width:none}
.chips.tight{margin:0}
.chip{display:inline-block;font:600 11.5px/1.5 ui-sans-serif,system-ui;padding:2px 8px;
  border-radius:11px;border:1px solid var(--line);color:var(--mute);white-space:nowrap}
.chip i{font-style:normal;font-weight:400;opacity:.75}
.chip.sec{border-color:var(--line)}
.chip.rtm{border-color:#cb5348;color:#cb5348}
.chip.t-foundation{border-color:#297fbc;color:#297fbc}
.chip.t-once{border-color:#47883a;color:#47883a}
.chip.t-pathfinder{border-color:#927620;color:#927620}
.chip.t-waves{border-color:#cb5348;color:#cb5348;background:color-mix(in srgb, currentColor 10%, transparent)}
.def-badge{display:inline-block;font:600 10px/1 ui-sans-serif,system-ui;letter-spacing:.08em;
  text-transform:uppercase;color:#fff;background:var(--defer);padding:4px 7px;border-radius:3px;
  vertical-align:2px;margin-left:8px}
.j{border-bottom:1px dotted var(--accent);cursor:help}
#pop{position:absolute;z-index:60;max-width:330px;background:var(--card);color:var(--ink);
  border:1px solid var(--line);border-radius:8px;padding:11px 13px;font:13px/1.5 ui-sans-serif,system-ui;
  box-shadow:0 8px 26px rgba(0,0,0,.20);display:none}
#pop b{display:block;margin-bottom:3px;font-size:12px;letter-spacing:.04em;text-transform:uppercase;
  color:var(--accent)}
.scroll{overflow-x:auto;margin:16px 0;padding-bottom:6px}
svg{display:block}
svg text{font-family:ui-sans-serif,system-ui;font-size:12.5px}
svg .ax{fill:#8a8880;font-size:12.5px}
svg .lb{fill:var(--ink);font-size:12.5px}
svg .lbm{fill:var(--mute);font-size:12.5px}
svg .ms{fill:var(--ink);font-size:13px;font-weight:600}
svg .grid{stroke:var(--line);stroke-width:1}
svg .lane{stroke:var(--line);stroke-width:1;fill:none}
svg .bar-eaa{fill:var(--s-eaa)} svg .bar-ca{fill:var(--s-ca)} svg .bar-dek{fill:var(--s-dek)}
svg .bar-evs{fill:var(--s-evs)} svg .bar-awe{fill:var(--s-awe)} svg .bar-pl{fill:var(--s-pl)}
svg .onbar{fill:#ffffff;font-size:12.5px;font-weight:600}
svg .msband{fill:var(--accent-soft)}

/* Flowchart. Layout and class names follow the roadmap chart in staffing-analysis.html.
   Milestone colours are pinned in both schemes and are used as strokes on a --card fill,
   so no label ever sits on top of one. */
svg.chart{margin:8px 0}
svg.chart .flow{stroke:var(--mute);stroke-width:1.4;fill:none;opacity:.75}
svg.chart .flowhead{fill:var(--mute)}
svg.chart .flow.crit{stroke:var(--accent);stroke-width:2.4;opacity:1}
svg.chart .flowhead.crit{fill:var(--accent)}
svg.chart .edgelab{font-size:12px;fill:var(--mute)}
svg.chart .edgelab.crit{fill:var(--accent);font-weight:600}
svg.chart .edgelabbg{fill:var(--bg);opacity:.92}
svg.chart .msbox{fill:var(--card);stroke-width:1.6}
svg.chart .msboxid{font-size:12.5px;font-weight:700;fill:var(--ink)}
svg.chart .msboxwk{font-size:12px;fill:var(--mute)}
svg.chart .msboxname{font-size:12.5px;fill:var(--ink)}
svg.chart .msboxmeta{font-size:12px;fill:var(--mute)}
/* Chosen numerically: each hue's lightness maximises the worse of its two contrasts,
   against the light card and the dark card. Minimum across all nine is 4.04:1. */
svg.chart .msbox.a1{stroke:#a65add}
svg.chart .msbox.a2{stroke:#1d8c88}
svg.chart .msbox.a3{stroke:#b96a31}
svg.chart .msbox.a4{stroke:#3283bd}
svg.chart .msbox.b0{stroke:#be6087}
svg.chart .msbox.b1{stroke:#488d3a}
svg.chart .msbox.b2{stroke:#987a1f}
svg.chart .msbox.b3{stroke:#6b79c2}
svg.chart .msbox.b4{stroke:#d0594e}
svg.chart rect.msbox{cursor:help}
svg.chart .leader{stroke-width:1;opacity:.55;fill:none;stroke-dasharray:2 2}
.scroll.mid{display:flex;justify-content:center}
.leg.blocks{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:8px 22px;
  max-width:none;margin:10px 0 6px}
.leg.blocks span{display:flex;align-items:flex-start;gap:8px}
.leg.blocks i{flex:0 0 13px;margin-top:4px}
.leg{display:flex;flex-wrap:wrap;gap:16px;margin:10px 0 4px;font:12.5px/1.4 ui-sans-serif,system-ui;
  color:var(--mute);max-width:none}
.leg i{display:inline-block;width:13px;height:13px;border-radius:3px;margin-right:6px;
  vertical-align:-2px;border:1px solid var(--line)}
.foot{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);color:var(--mute);
  font:12.5px/1.6 ui-sans-serif,system-ui;max-width:var(--measure)}
@media(max-width:900px){
  #wrap{flex-direction:column} nav{width:100%;flex:none;height:auto;position:static;
    border-right:none;border-bottom:1px solid var(--line);padding-bottom:10px}
  main{padding:22px 18px 90px} :root{--measure:100%}
}
"""

JS = """
(function(){
  var pages=[].slice.call(document.querySelectorAll('.pg'));
  var links=[].slice.call(document.querySelectorAll('nav a[data-p]'));
  function show(id,push){
    var found=false;
    pages.forEach(function(p){var on=p.id===id;p.classList.toggle('on',on);if(on)found=true;});
    if(!found&&pages.length){pages[0].classList.add('on');id=pages[0].id;}
    links.forEach(function(a){a.classList.toggle('on',a.getAttribute('data-p')===id);});
    window.scrollTo(0,0);
    if(push){try{history.replaceState(null,'','#'+id);}catch(e){}}
  }
  links.forEach(function(a){a.addEventListener('click',function(e){
    e.preventDefault();show(a.getAttribute('data-p'),true);});});
  var start=pages.length?pages[0].id:'';
  try{if(location.hash){var h=location.hash.slice(1);if(document.getElementById(h))start=h;}}catch(e){}
  show(start,false);
  document.addEventListener('keydown',function(e){
    if(e.target&&/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;
    if(e.key!=='ArrowDown'&&e.key!=='ArrowUp')return;
    var i=links.findIndex(function(a){return a.classList.contains('on');});
    if(i<0)return; var n=i+(e.key==='ArrowDown'?1:-1);
    if(n<0||n>=links.length)return; e.preventDefault();
    show(links[n].getAttribute('data-p'),true);
  });
  var pop=document.getElementById('pop');
  function hide(){pop.style.display='none';}
  document.addEventListener('click',function(e){
    var t=e.target.closest?e.target.closest('.j'):null;
    if(!t){hide();return;}
    e.stopPropagation();
    pop.innerHTML='<b>'+t.getAttribute('data-t')+'</b>'+t.getAttribute('data-d');
    pop.style.display='block';
    var r=t.getBoundingClientRect();
    var x=Math.min(r.left+window.scrollX, window.scrollX+document.documentElement.clientWidth-350);
    pop.style.left=Math.max(8,x)+'px';
    pop.style.top=(r.bottom+window.scrollY+7)+'px';
  });
  window.addEventListener('resize',hide);
})();
"""
