#!/usr/bin/env python3
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import model as M, sched as SC, flow as FL, build_html as B
H = M.HOURS_PER_PW
SCH = SC.schedule(); COMP = M.composition()
CHM = {'CH1':[m for m in M.MILESTONES if m[2]=='CH1'], 'CH2':[m for m in M.MILESTONES if m[2]=='CH2']}
def nm(w): return M.NEW[w][2] if w in M.NEW else M.NAME[w]
def wht(w): return M.NEW[w][3] if w in M.NEW else M.WHAT_OVERRIDE.get(w, M.WHAT[w])

out = {'seatName': M.SEATNAME, 'seatOrder': M.SEAT_ORDER, 'tier': M.TIER,
       'secName': M.SECNAME, 'routeWave': M.ROUTE_WAVE, 'msCol': FL.MSCOL, 'chapters': {}}

for ch, human, span in (('CH1','Chapter 1',16.0), ('CH2','Chapter 2',SC.chapter_span('CH2'))):
    used, chtot = B.seats_used(ch)
    lanes = [s for s in used if s != 'PL']
    deck = M.DECK_SEAT_HOURS[ch]
    C = {'human': human, 'span': span, 'spanText': M.fmt_weeks(span), 'lanes': lanes,
         'tiers': [], 'sequence': [], 'milestones': [], 'total': [], 'swim': {}}
    for tk,(tn,td) in M.TIER.items():
        mine=[x[0] for x in CHM[ch] if M.SCOPE[x[0]][0]==tk]
        if mine: C['tiers'].append({'key':tk,'name':tn,'desc':td,'ms':mine})
    for m in CHM[ch]:
        mid=m[0]; a,b,dur=M.window_weeks(m)
        e=sum(M.pw_of(w)*f for w,f in COMP[mid])
        wl=(f'weeks {int(m[3])}–{int(m[4])}' if ch=='CH1' else f'months {m[3]:g}–{m[4]:g}')
        tier,secs,routes=M.SCOPE[mid]
        mix=M.section_mix(mid,COMP,M.pw_of); tot=sum(mix.values())
        chips=([{'t':M.TIER[tier][0],'k':tier}]
               + [{'t':f'{s} {M.SECNAME[s]}','k':'sec'} for s in secs]
               + [{'t':f'2.1 · {r} ({M.ROUTE_WAVE[r]})','k':'rtm'} for r in routes])
        msu=[s for s in used if any(B.seat_split(w,f).get(s,0)>0.001 for w,f,*_ in SCH[mid])]
        rows=[]
        for wp,sh,st,fi in SCH[mid]:
            sp=B.seat_split(wp,sh); t=sum(sp.values())
            rows.append({'name':nm(wp)+('' if sh==1.0 else f' ({sh:.0%} of it)'),
                         'roles':', '.join(f'{r} {v*sh:.2f}' for r,v in sorted(M.roles_of(wp).items())),
                         'conc':SC.conc_of(wp),
                         'seats':{s:[round(sp.get(s,0),2), round(sp.get(s,0)*H)] for s in msu},
                         'total':[round(t,2), round(t*H)]})
        mt={s:round(sum(B.seat_split(w,f).get(s,0) for w,f,*_ in SCH[mid]),2) for s in msu}
        C['sequence'].append({'id':mid,'name':M.ms_name(mid),'chips':chips,'window':wl,
                              'dur':M.fmt_weeks(dur),'n':len(SCH[mid]),'pw':round(e,2),
                              'hrs':round(e*H),'refs':[{'n':n,'t':t,'e':el} for n,t,el in M.DECKREF[mid]]})
        C['milestones'].append({'id':mid,'name':M.ms_name(mid),'chips':chips,'window':wl,
            'dur':M.fmt_weeks(dur),'n':len(SCH[mid]),'pw':round(e,2),'hrs':round(e*H),
            'why':m[5],'exit':m[7],'refShort':M.deckref_short(mid),
            'refs':[f'Slide {n} — {t}. {el}.' for n,t,el in M.DECKREF[mid]],
            'mix':', '.join(f'{M.SECNAME.get(k,k.title())} {v/tot*100:.0f}%' for k,v in mix.items()),
            'tierDesc':M.TIER[tier][1],'seats':msu,'rows':rows,'msTotal':mt,
            'msTotalAll':round(sum(mt.values()),2),
            'fte':{s:round(mt[s]/dur,2) for s in msu}})
    grand=0.0
    for s in M.SEAT_ORDER:
        dh=deck.get(s)
        if s in M.DECK_HELD and dh:
            v=dh/H; grand+=v
            C['total'].append({'seat':M.SEATNAME[s],'pw':round(v,2),'hrs':dh,'fte':round(v/span,2),
                               'deck':dh,'dev':'held'}); continue
        v=chtot.get(s,0)
        if v<0.001 and not dh: continue
        grand+=v
        C['total'].append({'seat':M.SEATNAME[s],'pw':round(v,2),'hrs':round(v*H),
                           'fte':round(v/span,2),'deck':dh or 0,
                           'dev':(f'{(v*H/dh-1)*100:+.1f}%' if dh else '—')})
    dtot=sum(deck.values())
    C['grand']={'pw':round(grand,2),'hrs':round(grand*H),'fte':round(grand/span,2),
                'deck':dtot,'dev':f'{(grand*H/dtot-1)*100:+.1f}%'}
    # swimlane
    acts=[]
    for m in CHM[ch]:
        mid=m[0]; a,b,dur=M.window_weeks(m)
        wl=(f'wk {int(m[3])}–{int(m[4])}' if ch=='CH1' else f'M{m[3]:g}–{m[4]:g}')
        acts.append({'kind':'ms','id':mid,'name':M.ms_name(mid),
                     'meta':f'{wl} · {M.fmt_weeks(dur)} · {len(SCH[mid])} activities'})
        for wp,sh,st,fi in SCH[mid]:
            sp=B.seat_split(wp,sh)
            acts.append({'kind':'act','name':nm(wp)+('' if sh==1.0 else f' ({sh:.0%})'),
                         'st':round(st,3),'fi':round(fi,3),
                         'bars':{s:round(sp[s],2) for s in lanes if sp.get(s,0)>0.001}})
    durs=[x['fi']-x['st'] for x in acts if x['kind']=='act']
    conc=[sum(1 for x in acts if x['kind']=='act' and x['st']<=q/4<x['fi']) for q in range(int(span*4))]
    C['swim']={'rows':acts,'peak':max(conc),'mean':round(sum(conc)/len(conc),1),
               'meanDur':M.fmt_weeks(sum(durs)/len(durs)),
               'load':[{'seat':M.SEATNAME[s],'pw':round(chtot.get(s,0),2),
                        'hrs':round(chtot.get(s,0)*H),'avg':round(chtot.get(s,0)/span,2)} for s in lanes]}
    out['chapters'][ch]=C

# flowchart
pos, meta, byr = FL.layout()
out['flow']={'rows':[{'r':r,'ms':byr[r]} for r in sorted(byr)],
  'edges':[{'a':a,'b':b,'lab':FL.EDGE_LABEL.get((a,b),''),
            'crit':(a,b) in {(FL.LOC[FL.CHAIN[i]],FL.LOC[FL.CHAIN[i+1]])
                             for i in range(len(FL.CHAIN)-1) if FL.LOC[FL.CHAIN[i]]!=FL.LOC[FL.CHAIN[i+1]]}}
           for a,b in sorted(FL.EDGES,key=lambda e:(FL.ORD.index(e[0]),FL.ORD.index(e[1])))],
  'boxes':{mid:{'name':M.ms_name(mid),'ch':'Chapter 1' if mid[0]=='A' else 'Chapter 2',
                'n':len(COMP[mid]),'pw':round(sum(M.pw_of(w)*f for w,f in COMP[mid]),2),
                'seq':sum(1 for w,_f in COMP[mid] if w in FL.ONCHAIN),
                'par':len(COMP[mid])-sum(1 for w,_f in COMP[mid] if w in FL.ONCHAIN)}
           for mid in FL.ORD},
  'chain':[{'n':nm(w),'ms':FL.LOC[w],'dur':M.fmt_weeks(FL.DUR[w])} for w in FL.CHAIN],
  'chainWeeks':M.fmt_weeks(FL.CHAIN_WEEKS),
  'tot':sum(len(COMP[x]) for x in FL.ORD),
  'seq':sum(1 for x in FL.ORD for w,_f in COMP[x] if w in FL.ONCHAIN)}
pathlib.Path('deck_data.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('exported', len(json.dumps(out)), 'chars')
