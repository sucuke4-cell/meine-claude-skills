"""One picture per move with its name and its sentence, ten on a page: python tools/gallery.py <films from tools/film.py all> <work folder>   -> docs/moves_1..4.jpg
SHOT: move -> second of the best moment, view. A view is eye and target (caster stands at 0,0,14 and looks to -Z, the victim at 0,-12)."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); kit = os.path.dirname(here)
SIDE = (17, 5.5, 3, 0, 4.2, -11, 56); WIDE = (25, 8, 8, 0, 6, -9, 58); SELF = (10, 5, -2, 0, 4, 13, 56); CLOSE = (9, 4.6, -1, 0, 3.6, -12, 52); FRONT = (8, 3, -30, 0, 6.5, 0, 60); BACK = (9, 7, 26, -1, 5, -10, 56)
SHOT = json.load(open(os.path.join(here, 'film/gallery.json')))
def main():
    films, work = sys.argv[1:3]; only = sys.argv[3].split(',') if len(sys.argv) > 3 else None; os.makedirs(work, exist_ok=True)
    src = open(os.path.join(kit, 'src/MoveKit/Moves.luau')).read(); say = {}
    for m in SHOT: k = re.search(r'\b' + m + r' = \{.*?say = "([^"]*)"', src, re.S); say[m] = k.group(1)
    def shoot(m):
        t, v = SHOT[m]; v = globals()[v] if isinstance(v, str) else v; plan = f'{work}/{m}.plan.json'; json.dump([{'t': t, 'v': [*v, 0, 0]}], open(plan, 'w'))
        subprocess.run(['node', f'{here}/film/render.mjs', f'{films}/{m}.json', f'{kit}/../vfx-kit/textures', f'{work}/{m}', plan, 'w=1280&h=720&look=film'], check=True, capture_output=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(shoot, only or SHOT))
    W, H, G = 900, 506, 6; f = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'; big, small = ImageFont.truetype(f % '-Bold', 32), ImageFont.truetype(f % '', 19)
    names = list(SHOT)
    for page in range(0, len(names), 10):
        ten = names[page:page + 10]; im = Image.new('RGB', (2 * W + G, (len(ten) + 1) // 2 * (H + G) - G), (12, 14, 26))
        for i, m in enumerate(ten):
            p = Image.open(f'{work}/{m}/f0000.jpg').convert('RGB').resize((W, H), Image.LANCZOS); shade = Image.new('L', (1, H), 0)
            for y in range(H): shade.putpixel((0, y), int(max(0, (y - H + 150) / 150) ** .8 * 215))
            p.paste((8, 10, 22), (0, 0, W, H), shade.resize((W, H))); d = ImageDraw.Draw(p); d.text((22, H - 82), re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', m), font=big, fill=(255, 255, 255)); d.text((22, H - 38), say[m], font=small, fill=(196, 208, 236))
            im.paste(p, (i % 2 * (W + G), i // 2 * (H + G)))
        im.save(f'{kit}/docs/moves_{page // 10 + 1}.jpg', quality=86, optimize=True)
if __name__ == '__main__': main()
