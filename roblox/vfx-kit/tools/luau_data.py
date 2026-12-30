#!/usr/bin/env python3
"""Runs ModuleScripts that hold only data and shows what the game would get: python3 luau_data.py <folder with luau> <file.lua> [more ...]
With --compare old.lua new.lua: every value that was added, taken away or changed (before an old file of a game is replaced). --all shows everything instead of the first entries.
Warns about numbers that are no numbers (nan, inf), empty tables, lists with a hole and a list mixed with names: the game does not complain about them, it just goes wrong.
Real Luau (types allowed) with small stand-ins for Vector3, Color3, CFrame, Enum and the like. Says per file: runs or not, the keys, how many entries. No Studio test: files that build Instances or call services fail here, and that is said."""
import os, subprocess, sys, tempfile
PRE = '''local function kind(n) return setmetatable({}, { __index = function(_, f) return function(...) return setmetatable({ n = n, f = f, ... }, { __tostring = function(s) local t = {} for i = 1, #s do table.insert(t, tostring(s[i])) end return n .. (f ~= "new" and "." .. f or "") .. "(" .. table.concat(t, ", ") .. ")" end }) end end }) end
local function enum(p) return setmetatable({}, { __index = function(_, k) return enum(p .. "." .. k) end, __tostring = function() return p end }) end
local env = setmetatable({ Enum = enum("Enum") }, { __index = getfenv() })
for _, n in { "Vector3", "Vector2", "Color3", "CFrame", "UDim2", "UDim", "NumberRange", "NumberSequence", "NumberSequenceKeypoint", "ColorSequence", "ColorSequenceKeypoint", "PhysicalProperties", "TweenInfo", "Rect", "BrickColor" } do env[n] = kind(n) end
local function esc(s) return (string.gsub(tostring(s), "[%c]", " ")) end
local seen = {}
local function out(v, path)
	local mt = type(v) == "table" and getmetatable(v)
	if type(v) == "number" and (v ~= v or math.abs(v) == math.huge) then print("W\t" .. path .. "\tis " .. tostring(v)) end
	if mt and mt.__tostring then local s = tostring(v) if string.find(s, "nan") or string.find(s, "inf") then print("W\t" .. path .. "\tis " .. s) end print("V\t" .. path .. "\t" .. esc(s)) return end
	if type(v) ~= "table" then print("V\t" .. path .. "\t" .. (type(v) == "string" and '"' .. esc(v) .. '"' or type(v) == "function" and "function" or esc(v))) return end
	if seen[v] then print("V\t" .. path .. "\t(points back to " .. (seen[v] == "" and "the whole table" or string.sub(seen[v], 2)) .. ")") return end seen[v] = path
	local n, num, max, keys = 0, 0, 0, {} for k in v do n += 1 table.insert(keys, k) if type(k) == "number" then num += 1 max = math.max(max, k) end end
	print("T\t" .. path .. "\t" .. n) if n == 0 then print("W\t" .. path .. "\tis empty") end
	if num > 0 and num < n then print("W\t" .. path .. "\tmixes a list with names: # and ipairs only see the list") elseif num > 0 and max > num and max < num * 3 then print("W\t" .. path .. "\tis a list with a hole (" .. num .. " entries, highest number " .. max .. ")") end
	table.sort(keys, function(a, b) if type(a) == type(b) and type(a) == "number" then return a < b end return tostring(a) < tostring(b) end) for _, k in keys do out(v[k], path .. "." .. esc(k)) end seen[v] = nil
end
local f, e = loadstring(SRC, NAME) if not f then print("X\t\tBROKEN " .. e) return end
setfenv(f, env) local ok, r = pcall(f) if not ok then print("X\t\tDOES NOT RUN ALONE " .. tostring(r)) else out(r, "") end'''
def read(p):   # -> (values, tables, warnings, error)
    t = open(p, encoding='utf-8').read(); eq = '='
    while ']' + eq + ']' in t: eq += '='
    with tempfile.NamedTemporaryFile('w', suffix='.luau', delete=False, encoding='utf-8') as f: f.write(f'local NAME = "{os.path.basename(p)}"\nlocal SRC = [{eq}[\n{t}]{eq}]\n' + PRE)
    try: r = subprocess.run([L + '/luau', f.name], capture_output=True, text=True, timeout=30)
    finally: os.unlink(f.name)
    V, T, W, X = {}, {}, [], r.stderr.strip() or None
    for l in r.stdout.split('\n'):
        q = l.split('\t', 2)
        if len(q) == 3: k, a, v = q; V.update({a: v}) if k == 'V' else T.update({a: int(v)}) if k == 'T' else W.append(f'{a[1:] or "the table"} {v}') if k == 'W' else None; X = v if k == 'X' else X
    return V, T, W, X
if __name__ == '__main__':
    A = sys.argv[1:]; full = '--all' in A; cmp = '--compare' in A; L, *F = [a for a in A if not a.startswith('--')]; bad = 0
    if cmp:
        (a, ta, _, x), (b, tb, w, y) = read(F[0]), read(F[1])
        if x or y: sys.exit(f'{F[0]}: {x or "fine"}\n{F[1]}: {y or "fine"}')
        D = [f'- {k[1:]} = {a[k]}' for k in a if k not in b] + [f'+ {k[1:]} = {b[k]}' for k in b if k not in a] + [f'~ {k[1:]}: {a[k]} -> {b[k]}' for k in a if k in b and a[k] != b[k]]
        print(*(D if full else D[:60]), *(['   .. %d more, --all shows them' % (len(D) - 60)] if len(D) > 60 and not full else []), sep='\n'); print(f'{len(a)} values before, {len(b)} now, {len(D)} different'); [print('  WATCH OUT', q) for q in w]; sys.exit()
    for p in F:
        V, T, W, X = read(p); n = os.path.basename(p)
        if X: print(f'{n}: {X}'); bad = 1; continue
        print(f'{n}: runs, {T.get("", 0) if "" in T else "one value"} entries, {len(V)} values in {len(T)} tables'); left = {}
        for k, v in sorted({**V, **{k: f'{c} entries' for k, c in T.items() if k}}.items(), key=lambda q: [(0, int(x), '') if x.isdigit() else (1, 0, x) for x in q[0].split('.')]):
            q = k.split('.')[1:]
            if full or len(q) <= 3 and not any(x.isdigit() and int(x) > 2 for x in q): print('  ' * len(q) + f'{q[-1] if q else "value"} = {v}')
        for w in W: print('  WATCH OUT', w); bad = 1
    sys.exit(bad)
