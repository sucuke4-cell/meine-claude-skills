# Self-check for long survival episodes: every day jump needs a reason; days move forward; ending asks YOU.
import sys,os,importlib.util
spec=importlib.util.spec_from_file_location("s",os.path.join(sys.argv[1],"script.py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);S=m.S
ok=True;prev=None
for row in S:
    sid,card,d0,d1,why,lines=row[:6]
    if sid=='cold': continue
    if prev is not None:
        jump=d0-prev
        if jump<0: print('[FIX]',sid,'goes back in time');ok=False
        if jump>1 and 'montage' not in why and 'days' not in why and 'week' not in why and 'countdown' not in why:
            print(f'[FIX] {sid}: jump of {jump} days without a montage/reason');ok=False
    if d1-d0>=2 and not any(('Day' in l and ('.' in l)) or 'every' in l.lower() for l in lines):
        print(f'[WARN] {sid}: multi-day scene should show the days passing (Day X. Day Y. / every morning)')
    prev=d1
# Real survival (user 2026-12-01): every scene must show a concrete survival task; 6-14 tip cards per episode
if getattr(m,'SURVIVAL',False):
    tips=0
    for row in S:
        sv=row[6] if len(row)>6 else {}
        if not sv.get('task'): print('[FIX]',row[0],'has no survival task (what does Rook DO to survive?)');ok=False
        for li,txt in sv.get('tips',[]):
            tips+=1
            if li>=len(row[5]): print('[FIX]',row[0],'tip points to missing line',li);ok=False
            if len(txt.split())>9: print('[WARN]',row[0],'tip card too long:',txt)
    print('survival tip cards:',tips)
    # Realism + how-to depth (user 2026-12-05): supplies need a believable source; >= 3 scenes with real step-by-step how-to
    import re
    SUP=re.compile(r"\b(cans|canned|tins|tin of|can of|supplies|rations?|storeroom|food store)\b",re.I);deep=0
    for row in S:
        sv=row[6] if len(row)>6 else {}
        hit=[l for l in row[5] if SUP.search(l)]
        if hit and not sv.get('realism'): print('[FIX]',row[0],'mentions supplies but has no survival["realism"] (where from? how old? still edible?):',hit[0][:60]);ok=False
        st=sv.get('steps',[])
        if st and isinstance(st[0],(tuple,list)): st=[x for pn in st for x in pn[3]]  # panels: (line_from, line_to, title, [steps]) -> howTo()
        if st and len(st)<3: print('[WARN]',row[0],'how-to with fewer than 3 steps')
        if len(st)>=3: deep+=1
    print('scenes with step-by-step how-to:',deep)
    if deep<3: print('[FIX] want >= 3 scenes with survival["steps"] (>= 3 concrete steps: materials + technique)');ok=False
    if not 6<=tips<=14: print('[FIX] want 6-14 SURVIVAL TIP cards per episode');ok=False
last=S[-1][5][-1]
if '?' not in last or 'you' not in last.lower(): print('[FIX] last line should be a question to YOU');ok=False
w=sum(len(l.split()) for s in S for l in s[5]);print('words',w,'≈ minutes at 150 wpm',round(w/150,1))
print('STORY OK' if ok else 'STORY NEEDS FIXES')
