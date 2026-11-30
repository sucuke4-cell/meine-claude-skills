# Self-check for long survival episodes: every day jump needs a reason; days move forward; ending asks YOU.
import sys,os,importlib.util
spec=importlib.util.spec_from_file_location("s",os.path.join(sys.argv[1],"script.py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);S=m.S
ok=True;prev=None
for sid,card,d0,d1,why,lines in S:
    if sid=='cold': continue
    if prev is not None:
        jump=d0-prev
        if jump<0: print('[FIX]',sid,'goes back in time');ok=False
        if jump>1 and 'montage' not in why and 'days' not in why and 'week' not in why and 'countdown' not in why:
            print(f'[FIX] {sid}: jump of {jump} days without a montage/reason');ok=False
    if d1-d0>=2 and not any(('Day' in l and ('.' in l)) or 'every' in l.lower() for l in lines):
        print(f'[WARN] {sid}: multi-day scene should show the days passing (Day X. Day Y. / every morning)')
    prev=d1
last=S[-1][5][-1]
if '?' not in last or 'you' not in last.lower(): print('[FIX] last line should be a question to YOU');ok=False
w=sum(len(l.split()) for s in S for l in s[5]);print('words',w,'≈ minutes at 150 wpm',round(w/150,1))
print('STORY OK' if ok else 'STORY NEEDS FIXES')
