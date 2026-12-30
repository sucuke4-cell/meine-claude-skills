#!/usr/bin/env python3
"""Is our own text really in our own words? Lists every run of N or more words that our file shares with somebody else's pack.
  python3 -I copy_check.py <our file> <their folder> [N=8]
Run it before a note learned from a foreign pack goes into the public repo. Nothing listed = no shared run, it says nothing about copied ideas or code."""
import glob, os, re, sys
def w(s): return re.findall(r"[a-z0-9.%'äöüß]+", s.lower())
N = int(sys.argv[3]) if len(sys.argv) > 3 else 8; src = []
for f in glob.glob(os.path.join(sys.argv[2], '**/*'), recursive=True):
    if f.lower().endswith(('.md', '.txt')): src += w(open(f, errors='ignore').read()) + ['|']
S = {tuple(src[i:i + N]) for i in range(len(src) - N + 1)}; t = w(open(sys.argv[1]).read()); i = n = 0
while i <= len(t) - N:
    if tuple(t[i:i + N]) in S:
        j = i + N
        while j < len(t) and tuple(t[j - N + 1:j + 1]) in S: j += 1
        print('-', ' '.join(t[i:j])); i = j; n += 1
    else: i += 1
print(n, 'shared runs of', N, 'or more words')
