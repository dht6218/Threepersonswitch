"""Split the approved ending poster into a backdrop and UMG button states."""
from pathlib import Path
import importlib.util
import json
import math

from PIL import Image, ImageDraw, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("pause_art", HERE.parent / "PauseMenu/render_pause.py")
pause = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pause)
layers = HERE / "Layers"
layers.mkdir(exist_ok=True)
approved = Image.open(ROOT / "Docs/UI/结束界面_委托完成_P5红黑_v3.png").convert("RGBA")
background = approved.copy()
underprint = Image.new("RGBA", approved.size, "#ef343b")
ImageDraw.Draw(underprint).polygon([(0,840),(755,545),(0,936)], fill="#d62c37")
actions = [
    ("Title", "回到开始", "MAIN MENU", 83, True, 63, 580, 6),
    ("Credits", "制作名单", "CREDITS", 74, False, 106, 708, 4),
    ("Quit", "退出", "QUIT", 71, False, 155, 829, 2),
]
layout = {}
default_tiles = []
for key, cn, en, size, selected, x, y, degrees in actions:
    tiles = {}
    centers = {}
    for hot in (False, True):
        raw = pause.word_tile(cn, en, size, hot)
        bounds = raw.getbbox()
        centers[hot] = ((bounds[0]+bounds[2])/2, (bounds[1]+bounds[3])/2)
        tiles[hot] = raw.crop(bounds).rotate(degrees, Image.Resampling.BICUBIC, expand=True)
    ref = tiles[selected]
    positions = {}
    r = math.radians(degrees)
    for hot, tile in tiles.items():
        dx = centers[hot][0] - centers[selected][0]
        dy = centers[hot][1] - centers[selected][1]
        positions[hot] = (round(x + (ref.width-tile.width)/2 + dx*math.cos(r)+dy*math.sin(r)),
                          round(y + (ref.height-tile.height)/2 - dx*math.sin(r)+dy*math.cos(r)))
    x0,y0 = map(min, zip(*positions.values()))
    w = max(positions[h][0]+t.width for h,t in tiles.items()) - x0
    hgt = max(positions[h][1]+t.height for h,t in tiles.items()) - y0
    for hot,tile in tiles.items():
        out = Image.new("RGBA",(w,hgt))
        px,py = positions[hot]
        out.alpha_composite(tile,(px-x0,py-y0))
        out.save(layers / f"T_{key}{'Hot' if hot else 'Idle'}.png")
    layout[key] = [x0,y0,w,hgt]
    # Restore only painted pixels so neighbouring art inside the tile rectangle survives.
    box=(x,y,x+ref.width,y+ref.height)
    background.paste(underprint.crop(box),(x,y),ref.getchannel("A").point(lambda a: 255 if a else 0))
    default_tiles.append((ref,(x,y)))
proof = background.copy()
for tile, xy in default_tiles:
    proof.alpha_composite(tile,xy)
assert ImageChops.difference(approved.convert("RGB"),proof.convert("RGB")).getbbox() is None, "Poster and layers diverge"
background.convert("RGB").save(layers / "T_EndBackdrop.png", optimize=True)
(HERE / "layout.json").write_text(json.dumps(layout,indent=2)+"\n",encoding="utf-8")
