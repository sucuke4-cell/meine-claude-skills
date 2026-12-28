--!strict
-- Clock: a scene is written in story time. Slow motion and stopped moments stretch it to screen time, and the camera keeps moving through them.
-- slow = { { at = 14.4 (story), speed = 0.05, last = 1.2 (seconds on the screen), back = 0.4 (seconds until normal speed) } }
local Clock = {}
Clock.__index = Clock
export type Slow = { at: number, speed: number, last: number, back: number? }
export type Clock = typeof(setmetatable({} :: { story: { number }, long: number, length: number }, Clock))
local STEP = 1 / 240

function Clock.new(length: number, slow: { Slow }?): Clock
	local list = table.clone(slow or {} :: { Slow })
	table.sort(list, function(a: Slow, b: Slow) return a.at < b.at end)
	local story, s, n, since = { 0 }, 0, 1, 0
	while s < length - 1e-6 do
		local speed = 1
		local m = list[n]
		if m and s >= m.at then
			assert(m.speed > 0.005, "time may crawl but never stand still: speed must be over 0.005")
			since += STEP
			local back = m.back or 0.3
			if since < m.last then
				speed = m.speed + (1 - m.speed) * math.max(0, 1 - since / 0.04) -- brakes within two pictures
			elseif since < m.last + back then
				local u = (since - m.last) / back
				speed = m.speed + (1 - m.speed) * u * u * (3 - 2 * u)
			else
				n += 1
				since = 0
			end
		end
		s = math.min(length, s + speed * STEP)
		table.insert(story, s)
	end
	return setmetatable({ story = story, length = length, long = (#story - 1) * STEP }, Clock)
end
function Clock.toStory(c: Clock, t: number): number -- screen seconds -> story seconds
	local x = math.clamp(t / STEP, 0, #c.story - 1.0001)
	local i = math.floor(x)
	return c.story[i + 1] + (c.story[i + 2] - c.story[i + 1]) * (x - i)
end
function Clock.toScreen(c: Clock, s: number): number -- story seconds -> screen seconds
	local list = c.story
	local a, b = 1, #list
	while b - a > 1 do
		local m = (a + b) // 2
		if list[m] <= s then a = m else b = m end
	end
	local gap = list[b] - list[a]
	return (a - 1 + (if gap > 0 then math.clamp((s - list[a]) / gap, 0, 1) else 0)) * STEP
end
function Clock.speed(c: Clock, t: number): number
	return (Clock.toStory(c, t + STEP) - Clock.toStory(c, t - STEP)) / (2 * STEP)
end
return Clock
