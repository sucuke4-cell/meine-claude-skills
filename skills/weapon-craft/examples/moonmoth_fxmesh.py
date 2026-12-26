"""The effect pictures as four small meshes for Roblox: python moonmoth_fxmesh.py FXART SMALLMOTH.png OUT   -> MoonmothFX.glb (Wave, Dial, MothL, MothR). Imported like the sword, so no picture has to be uploaded by hand."""
import bpy, math, os, sys, numpy as np
from PIL import Image
ART, SMALL, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name, rgba, lit):
    for k, im in (("Color", rgba), ("Light", lit)): Image.fromarray(im).save(f"{OUT}/FX_{name}_{k}.png")
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; T = []
    for k in ("Color", "Light"): t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{OUT}/FX_{name}_{k}.png"); T.append(t)
    L = m.node_tree.links; L.new(T[0].outputs["Color"], b.inputs["Base Color"]); L.new(T[0].outputs["Alpha"], b.inputs["Alpha"]); L.new(T[1].outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; m.blend_method = "BLEND"; return m
def sheet(name, nu, nv, f, mat):                            # f(u, v) = place in glTF axes (x, y up, z back). Both sides are real faces, Roblox shows only fronts
    V, F, U = [], [], []
    for side in (0, 1):
        o = len(V)
        for i in range(nu + 1):
            for j in range(nv + 1): x, y, z = f(i / nu, j / nv); V.append((x, -z, y))
        for i in range(nu):
            for j in range(nv): a = o + i * (nv + 1) + j; q = (a, a + nv + 1, a + nv + 2, a + 1); F.append(q if side else q[::-1])
        U += [(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); uv = m.uv_layers.new(name="UV"); [setattr(uv.data[l.index], "uv", U[l.vertex_index]) for l in m.loops]; m.materials.append(mat); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def fill(im):                                               # colour under see-through pixels, so no dark seam appears at the rim
    a = im[..., 3:4] / 255.; out = im.copy(); mean = (im[..., :3] * a).sum((0, 1)) / a.sum(); out[..., :3] = np.where(a > .02, im[..., :3], mean); return out
w = np.asarray(Image.open(f"{ART}/wave.png").convert("RGBA").resize((1024, 256), Image.LANCZOS)).astype(float); wl = np.asarray(Image.open(f"{ART}/wave_lit.png").convert("RGB").resize((1024, 256), Image.LANCZOS)).astype(float); u = np.linspace(0, 1, 1024)[None, :]; ends = np.clip(u / .16, 0, 1) * np.clip((1 - u) / .16, 0, 1); w[..., 3] *= ends; w[..., :3] = np.minimum(255, w[..., :3] + wl * .6); wl *= ends[..., None]
d = np.asarray(Image.open(f"{ART}/dial.png").convert("RGB").resize((1024, 1024), Image.LANCZOS)).astype(float); k = d.max(2, keepdims=True); dc = np.dstack([d / np.maximum(k, 1) * 255, np.minimum(255, k * 1.25)])
s = np.asarray(Image.open(SMALL).convert("RGBA").resize((512, 256), Image.LANCZOS)).astype(float); u8 = lambda x: np.clip(x, 0, 255).astype("u1")
W, DI, M = material("Wave", u8(fill(w)), u8(wl)), material("Dial", u8(fill(dc)), u8(d)), material("Moth", u8(fill(s)), u8(s[..., :3] * s[..., 3:] / 255 * .5))
A = math.radians(200); sheet("Wave", 40, 5, lambda u, v: ((1.6 + 2.6 * v) * math.sin((u - .5) * A), (1.6 + 2.6 * v) * math.cos((u - .5) * A), .9 * v * v), W)      # bent like a bowl: the bright rim hangs back
sheet("Dial", 1, 1, lambda u, v: (0, (v * 2 - 1) * 2.95, (1 - u * 2) * 2.95), DI)
for n, x in (("MothL", -1), ("MothR", 1)): sheet(n, 4, 2, lambda u, v: (x * 2.1 * v, .12 * math.sin(math.pi * v), -(u * 4 - 2)), M)      # front = -z, hinge at x = 0
bpy.ops.export_scene.gltf(filepath=f"{OUT}/MoonmothFX.glb", export_yup=True, export_apply=True); print("OK", {o.name: [round(v, 2) for v in o.dimensions] for o in bpy.data.objects}, sum(len(o.data.polygons) * 2 for o in bpy.data.objects), "triangles")
