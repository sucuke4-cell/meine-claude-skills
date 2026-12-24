// Pack make-anim exports (out/<Name>.json, one pose per joint and frame) into small Luau data modules.
//   node tools/pack_anims.js <folder with VFX_*.json>   -> src/VfxAnims/<Effect>.luau
// Each joint keeps only the frames it needs: linear interpolation stays within TOL degrees (POS studs) of the original.
// Track format: "frame x y z" per key, whole degrees in CFrame.Angles order; LowerTorso adds px py pz in 1/100 stud.
const fs = require("fs"), path = require("path");
const SRC = process.argv[2], TOL = 2.0, POS = 0.03;
const MAP = { VFX_SwordCombo: ["SwordCombo", 12], VFX_FrostUppercut: ["FrostSpecial", 0], VFX_StormAscension: ["Transformation", 0], VFX_IceSlam: ["IceSlam", 0] };
const D = Math.PI / 180;
const euler = (m) => { // CFrame components -> x, y, z of Rx*Ry*Rz
	const [, , , r00, r01, r02, , , r12, , , r22] = m;
	return [Math.atan2(-r12, r22), Math.asin(Math.max(-1, Math.min(1, r02))), Math.atan2(-r01, r00)].map((a) => a / D);
};
const mul = (a, b) => [a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
	a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]];
const quat = ([x, y, z]) => { const h = (a) => [Math.cos(a*D/2), Math.sin(a*D/2)];
	const [cx, sx] = h(x), [cy, sy] = h(y), [cz, sz] = h(z); return mul(mul([cx, sx, 0, 0], [cy, 0, sy, 0]), [cz, 0, 0, sz]); };
const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);
const angle = (a, b) => 2 * Math.acos(Math.min(1, Math.abs(dot(a, b)))) / D;
const slerp = (a, b, t) => { let d = dot(a, b); if (d < 0) { b = b.map((v) => -v); d = -d; }
	if (d > 0.9999) { const q = a.map((v, i) => v + (b[i] - v) * t), l = Math.hypot(...q); return q.map((v) => v / l); }
	const w = Math.acos(d), s = Math.sin(w); return a.map((v, i) => (Math.sin((1-t)*w)*v + Math.sin(t*w)*b[i]) / s); };
fs.mkdirSync("src/VfxAnims", { recursive: true });
for (const [file, [effect, vfx]] of Object.entries(MAP)) {
	if (!fs.existsSync(path.join(SRC, file + ".json"))) continue; // only repack what was built
	const a = JSON.parse(fs.readFileSync(path.join(SRC, file + ".json")));
	const joints = Object.keys(a.parents).filter((j) => j !== "Handle"), lines = [];
	let keys = 0, worst = 0;
	for (const j of joints) {
		const root = j === "LowerTorso";
		const f = a.keyframes.map((k) => k.poses[j].cf), exact = f.map((m) => quat(euler(m)));
		const e = f.map((m) => euler(m).map(Math.round)), q = e.map(quat), p = f.map((m) => m.slice(0, 3).map((v) => Math.round(v * 100)));
		const keep = new Set([0, f.length - 1]);
		const split = (i, k) => {
			let bad = -1, max = 0;
			for (let n = i + 1; n < k; n++) {
				const t = (n - i) / (k - i);
				let err = angle(slerp(q[i], q[k], t), exact[n]) / TOL;
				if (root) for (let c = 0; c < 3; c++) err = Math.max(err, Math.abs(p[i][c] + (p[k][c] - p[i][c]) * t - f[n][c] * 100) / 100 / POS);
				if (err > max) { max = err; bad = n; }
			}
			if (max > 1) { keep.add(bad); split(i, bad); split(bad, k); } else worst = Math.max(worst, max * TOL);
		};
		split(0, f.length - 1);
		const list = [...keep].sort((x, y) => x - y);
		keys += list.length;
		lines.push(`\t\t${j} = "${list.map((n) => [n, ...e[n], ...(root ? p[n] : [])].join(" ")).join(",")}",`);
	}
	const marks = a.markers ? a.markers : [];
	fs.writeFileSync(`src/VfxAnims/${effect}.luau`, `-- ${effect} animation (R15), packed by tools/pack_anims.js from anims/${file}.py. Made with the make-anim kit by fwjelaa.
-- Per joint: "frame x y z" keys (degrees, CFrame.Angles order), LowerTorso also px py pz in 1/100 stud. Do not edit by hand.
return {
	length = ${a.length}, -- frames at 60 fps
	vfx = ${vfx}, -- frame on which the effect starts
	tracks = {
${lines.join("\n")}
	},
}
`);
	console.log(effect, "keys", keys, "worst", worst.toFixed(2) + " deg", "bytes", fs.statSync(`src/VfxAnims/${effect}.luau`).size);
}
