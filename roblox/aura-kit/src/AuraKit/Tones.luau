-- Made by tools/sounds.py. One file holds every sound of the aura: { starts at second, length, volume, loop? }. Put the id of the uploaded AuraKit.ogg into `id`; empty = silent.
-- Recordings: BigSoundBank.com by Joseph Sardin, CC0.
local list: { [string]: { any } } = {
	charge1 = { 0.100, 0.640, 0.398 },
	charge2 = { 0.990, 1.040, 0.562 },
	charge3 = { 2.280, 1.440, 0.709 },
	burst1 = { 3.970, 1.700, 0.949 },
	burst2 = { 5.920, 2.500, 1.334 },
	burst3 = { 8.670, 3.900, 1.683 },
	core1 = { 12.820, 5.333, 0.159, true },
	core2 = { 18.403, 6.316, 0.200, true },
	core3 = { 24.969, 7.273, 0.224, true },
	air = { 32.492, 4.000, 0.282, true },
	void = { 36.742, 6.500, 0.178, true },
	flare1 = { 43.492, 1.100, 0.355 },
	zap1 = { 44.842, 0.450, 0.314 },
	flare2 = { 45.542, 1.100, 0.355 },
	zap2 = { 46.892, 0.600, 0.301 },
	flare3 = { 47.742, 1.100, 0.355 },
	zap3 = { 49.092, 0.400, 0.310 },
	flare4 = { 49.742, 1.100, 0.355 },
	zap4 = { 51.092, 0.700, 0.268 },
	go = { 52.042, 1.300, 0.447 },
	jump = { 53.592, 1.100, 0.503 },
	land1 = { 54.942, 1.000, 0.447 },
	land2 = { 56.192, 2.000, 1.128 },
	off = { 58.442, 1.800, 0.355 },
}
return { id = "", list = list }
