"""One HTML file with a textured GLB to turn by finger, works offline: python turntable.py MODEL.glb OUT.html "Title" "Subtitle" NODE_FOLDER [texture size]
NODE_FOLDER holds node_modules with three and esbuild (npm install three esbuild). Textures become JPEG, so the page stays small."""
import base64, io, json, os, struct, subprocess, sys
from PIL import Image
SRC, OUT, TITLE, SUB, NODE = sys.argv[1:6]; SIZE = int(sys.argv[6]) if len(sys.argv) > 6 else 2048; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "turntable")
b = open(SRC, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; views = J["bufferViews"]; img = {i["bufferView"]: i for i in J.get("images", [])}; out = bytearray()
for k, v in enumerate(views):
    d = B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
    if k in img:
        im = Image.open(io.BytesIO(d)).convert("RGB"); im.thumbnail((SIZE, SIZE), Image.LANCZOS); f = io.BytesIO(); im.save(f, "JPEG", quality=88, subsampling=0); d = f.getvalue(); img[k]["mimeType"] = "image/jpeg"
    out += b"\0" * (-len(out) % 4); v["byteOffset"] = len(out); v["byteLength"] = len(d); out += d
out += b"\0" * (-len(out) % 4); J["buffers"][0]["byteLength"] = len(out); j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
glb = struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(out)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
js = subprocess.run([os.path.join(NODE, "node_modules/.bin/esbuild"), os.path.join(D, "page.js"), "--bundle", "--minify", "--format=iife"], capture_output=True, text=True, check=True, env={**os.environ, "NODE_PATH": os.path.join(os.path.abspath(NODE), "node_modules")}).stdout.replace("</script", "<\\/script")
t = open(os.path.join(D, "page.html"), encoding="utf8").read()
for a, c in (("__TITLE__", TITLE), ("__SUB__", SUB), ("__GLB__", base64.b64encode(glb).decode()), ("__JS__", js)): t = t.replace(a, c)
open(OUT, "w", encoding="utf8").write(t); print("OK", round(len(t) / 1e6, 1), "MB")
