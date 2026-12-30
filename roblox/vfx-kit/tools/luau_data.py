#!/usr/bin/env python3
"""Runs ModuleScripts that hold only data and shows what the game would get: python3 luau_data.py <folder with luau> <file.lua> [more ...]
Real Luau (types allowed) with small stand-ins for Vector3, Color3, CFrame, Enum and the like. Says per file: runs or not, the keys, how many entries. No Studio test: files that build Instances or call services fail here, and that is said."""
import os, subprocess, sys, tempfile
PRE = '''local function kind(n) return setmetatable({}, { __index = function(_, f) return function(...) return setmetatable({ n = n, f = f, ... }, { __tostring = function(s) local t = {} for _, v in s do if type(v) ~= "string" then table.insert(t, tostring(v)) end end return n .. "(" .. table.concat(t, ", ") .. ")" end }) end end }) end
local E E = setmetatable({}, { __index = function() return E end, __tostring = function() return "Enum" end })
local env = setmetatable({ Enum = E }, { __index = getfenv() })
for _, n in { "Vector3", "Vector2", "Color3", "CFrame", "UDim2", "UDim", "NumberRange", "NumberSequence", "NumberSequenceKeypoint", "ColorSequence", "ColorSequenceKeypoint" } do env[n] = kind(n) end
local function show(v, d, name)
	if type(v) == "table" and not (getmetatable(v) and getmetatable(v).__tostring) then
		local n, some = 0, {} for k in v do n += 1 if #some < 12 then table.insert(some, k) end end
		print(string.rep("  ", d) .. name .. ": " .. n .. " entries")
		if d < 3 then table.sort(some, function(a, b) return tostring(a) < tostring(b) end) for i, k in some do if type(k) == "string" or i <= 3 then show(v[k], d + 1, tostring(k)) end end end
	else print(string.rep("  ", d) .. name .. " = " .. string.sub(tostring(v), 1, 90)) end
end
local f, e = loadstring(SRC, NAME) if not f then print("BROKEN " .. e) return end
setfenv(f, env) local ok, r = pcall(f) if not ok then print("DOES NOT RUN ALONE " .. tostring(r)) else show(r, 0, NAME) end'''
L, *F = sys.argv[1:]; bad = 0
for p in F:
    t = open(p, encoding='utf-8').read(); eq = '='
    while ']' + eq + ']' in t: eq += '='
    with tempfile.NamedTemporaryFile('w', suffix='.luau', delete=False, encoding='utf-8') as f: f.write(f'local NAME = "{os.path.basename(p)}"\nlocal SRC = [{eq}[\n{t}]{eq}]\n' + PRE)
    r = subprocess.run([L + '/luau', f.name], capture_output=True, text=True, timeout=30); os.unlink(f.name); o = (r.stdout + r.stderr).strip(); bad |= r.returncode != 0 or o.startswith(('BROKEN', 'DOES NOT')); print(o if not o.startswith(('BROKEN', 'DOES')) else f'{os.path.basename(p)}: {o}')
sys.exit(bad)
