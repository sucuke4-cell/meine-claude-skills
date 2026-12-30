#!/bin/bash
# glb_validate.sh a.glb [b.glb ...] : official Khronos glTF check (errors, warnings) before a model goes to Roblox. Fetches the npm package once into ~/.cache.
set -e; D=$HOME/.cache/gltf-validator; [ -d $D/node_modules/gltf-validator ] || npm install --silent --no-fund --no-audit --prefix $D gltf-validator@2.0.0-dev.3.10 >/dev/null
NODE_PATH=$D/node_modules node -e '
const v=require("gltf-validator"),fs=require("fs");(async()=>{let bad=0;for(const f of process.argv.slice(1)){const r=await v.validateBytes(new Uint8Array(fs.readFileSync(f)),{maxIssues:200}),i=r.issues,n={};
bad+=i.numErrors;for(const m of i.messages){const k=["ERROR","WARN","INFO","HINT"][m.severity]+" "+m.code;(n[k]=n[k]||[0,m.message,m.pointer])[0]++}
const o=r.info||{};console.log(f.split("/").pop(),i.numErrors,"errors",i.numWarnings,"warnings | triangles",o.totalTriangleCount,"materials",o.materialCount,"animations",o.animationCount);for(const k in n)console.log("  ",n[k][0]+"x",k,"-",n[k][1].slice(0,120),n[k][2]||"")}process.exit(bad?1:0)})()' "$@"
