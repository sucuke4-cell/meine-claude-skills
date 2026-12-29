-- A player who does anything in any order. People press buttons in moments nobody planned: out of the arena in the middle of a scene, death with an open window, two starts at once.
-- He knows a list of ACTIONS (with a weight) and a list of RULES that must be true after every single action. The same seed makes the same choices again,
-- so a break can be played again: run(seed) and look at the last lines. ModuleScript while testing, used on the client of a play session (delete it before saving).
--   local P = require(game.ReplicatedStorage.RandomPlayer)
--   print(P.run({ seed = 7, seconds = 120, actions = { { "jump", 3, function(rng) ... end } }, rules = { { "coins are a number", function() return ok, "what I saw" end } } }))
local P = {}
type Action = { [number]: any } -- { name, weight, function(rng: Random) }
type Rule = { [number]: any } -- { name, function(): (boolean, string?) }
type Job = { seed: number, seconds: number, actions: { Action }, rules: { Rule }, pause: number?, keep: number? }

function P.run(job: Job): string
	local rng, t0 = Random.new(job.seed), os.clock()
	local errors, last, breaks, count, told = {}, {}, {}, {}, {}
	local heard = game:GetService("LogService").MessageOut:Connect(function(text, kind)
		if kind == Enum.MessageType.MessageError then table.insert(errors, text) end
	end)
	local sum, step = 0, 0
	for _, a in job.actions do sum += a[2] end
	while os.clock() - t0 < job.seconds do
		step += 1
		local pick, action = rng:NextNumber() * sum, job.actions[1]
		for _, a in job.actions do
			pick -= a[2]
			if pick <= 0 then action = a break end
		end
		count[action[1]] = (count[action[1]] or 0) + 1
		table.insert(last, ("%d %s"):format(step, action[1]))
		if #last > (job.keep or 8) then table.remove(last, 1) end
		local fine, why = pcall(action[3], rng)
		if not fine then table.insert(errors, "test action " .. action[1] .. ": " .. tostring(why)) end
		task.wait(rng:NextNumber() * (job.pause or 0.8))
		for _, r in job.rules do
			local ok, held, what = pcall(r[2])
			if (not ok or not held) and not told[r[1]] then -- (each rule is told once: the first time shows the reason)
				told[r[1]] = true
				table.insert(breaks, ("RULE BROKEN after %.0f s: %s (%s)\n   the way there: %s"):format(os.clock() - t0, r[1], tostring(if ok then what else held), table.concat(last, " > ")))
			end
		end
	end
	heard:Disconnect()
	local n = {}
	for k, v in count do table.insert(n, k .. " " .. v) end
	table.sort(n)
	return ("seed %d, %d actions in %.0f s (%s)\n%s\nerrors %d: %s"):format(job.seed, step, os.clock() - t0, table.concat(n, ", "), if #breaks == 0 then "every rule held" else table.concat(breaks, "\n"), #errors, table.concat(errors, " / "):sub(1, 1500))
end

-- junk for one RemoteEvent: what a cheater may send. Afterwards look into the SERVER console (no error may come up) and at the money (nothing may change)
function P.junk(): { { any } }
	local long, deep = string.rep("x", 5000), {}
	local d: any = deep
	for _ = 1, 40 do d.a = {} d = d.a end
	return { {}, { 0 / 0 }, { math.huge }, { -math.huge }, { -1 }, { 1e300 }, { "" }, { long }, { "nope", 0 / 0 }, { true, true, true }, { {} }, { deep }, { workspace }, { Players = 1 } :: any, { Vector3.new(0 / 0, 0, 0) },
		{ "begin", "nope", 99 }, { "begin", {}, {} }, { "buy", -5 }, { "buy", 0 / 0 }, { CFrame.new(1e9, 1e9, 1e9) }, { Enum.KeyCode.A } }
end
return P
