--!strict
-- Quality: one number (0..3) that every effect reads to scale particle counts, layers and lights.
-- 0 = minimal (phones in big fights), 1 = low, 2 = standard, 3 = high (PC showcase).
local UserInputService = game:GetService("UserInputService")

local Quality = {}
Quality.level = if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then 1 else 2

local MULT = { [0] = 0.25, [1] = 0.5, [2] = 1, [3] = 1.4 }

function Quality.set(level: number)
	Quality.level = math.clamp(math.floor(level), 0, 3)
end

-- Scale a particle count (never below `min`).
function Quality.count(n: number, min: number?): number
	return math.max(min or 1, math.floor(n * MULT[Quality.level] + 0.5))
end

-- true if an optional layer should be drawn at the current level.
function Quality.allows(minLevel: number): boolean
	return Quality.level >= minLevel
end

return Quality
