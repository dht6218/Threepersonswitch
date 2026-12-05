"""Render the squad-defeat poster and interactive print layers for Unreal UMG."""
import importlib.util
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
LAYERS = HERE / "Layers"
SIZE = (1600, 900)
INK = "#081326"
PAPER = "#f3f5ec"
MIST = "#bcd8e9"
ICE = "#7ce8ff"
BLUE = "#295bec"
CHINESE = "msyhbd.ttc"
CONDENSED = "impact.ttf"
FONTS = Path("C:/Windows/Fonts")


def lettering(text, size, color, face=CHINESE, stroke=0):
    font = ImageFont.truetype(str(FONTS / face), size)
    x, y, r, b = font.getbbox(text, stroke_width=stroke)
    tile = Image.new("RGBA", (r-x+4, b-y+4))
    ImageDraw.Draw(tile).text((2-x, 2-y), text, font=font, fill=color,
                              stroke_width=stroke, stroke_fill=color)
    return tile


def place(image, text, xy, size, color, face=CHINESE, stroke=0, tilt=0):
    tile = lettering(text, size, color, face, stroke)
    if tilt:
        tile = tile.rotate(tilt, Image.Resampling.BICUBIC, expand=True)
    image.alpha_composite(tile, xy)


def cross(draw, x, y, r, color, w):
    draw.line((x-r, y-r, x+r, y+r), fill=color, width=w)
    draw.line((x+r, y-r, x-r, y+r), fill=color, width=w)


def backdrop():
    im = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(im)
    for y in range(SIZE[1]):
        t = y/(SIZE[1]-1)
        d.line((0,y,1600,y),fill=(int(20-13*t),int(45-26*t),int(89-51*t),255))
    d.polygon([(0,115),(456,0),(739,0),(0,433)],fill="#203d63")
    d.polygon([(0,784),(727,16),(852,0),(0,900)],fill="#2d5194")
    d.polygon([(643,900),(908,0),(1600,0),(1600,900)],fill="#142c64")
    d.polygon([(749,900),(884,317),(1600,102),(1600,900)],fill="#224dc1")
    d.polygon([(823,900),(1600,595),(1600,900)],fill="#183587")
    d.polygon([(974,900),(1600,688),(1600,699),(1011,900)],fill="#3159bd")
    d.line([(785,303),(1600,60)],fill="#385a95",width=2)
    with Image.open(HERE / "BoxerDown.webp") as source:
        scene = ImageOps.fit(source, (832, 900), Image.Resampling.LANCZOS, centering=(0.5, 0.6))
    # The diagonal follows the coat's outside edge and leaves the foreground glove visible.
    mask = Image.new("L", scene.size)
    ImageDraw.Draw(mask).polygon([(0, 0), (832, 0), (665, 900), (0, 900)], fill=255)
    im.paste(scene, (0, 0), mask)
    # Use the game's two-glyph signature without its main-menu caption.
    spec = importlib.util.spec_from_file_location("start_art", HERE.parent / "StartMenu/render_menu.py")
    start_art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(start_art)
    stamp = Image.new("RGBA",(365,268))
    start_art.logo(stamp)
    stamp = stamp.crop((0,0,364,228))
    toned = ImageOps.colorize(ImageOps.grayscale(stamp), INK, PAPER, mid=BLUE, midpoint=95).convert("RGBA")
    toned.putalpha(stamp.getchannel("A"))
    toned.thumbnail((197,124), Image.Resampling.LANCZOS)
    im.alpha_composite(toned,(836,44))
    place(im,"S Q U A D   D O W N",(1061,86),22,MIST,"arialbd.ttf",tilt=4)
    title = Image.new("RGBA",(790,213))
    place(title,"战斗失败",(10,13),152,INK,stroke=3)
    place(title,"战斗失败",(0,0),152,PAPER,stroke=3)
    title = title.crop(title.getbbox()).rotate(5,Image.Resampling.BICUBIC,expand=True)
    im.alpha_composite(title,(823,133))
    d.polygon([(903,375),(1448,327),(1438,335),(898,383)],fill=ICE)
    place(im,"全员倒下",(1194,356),29,PAPER,stroke=1,tilt=5)
    for i in range(3):
        cross(d,1364+i*32,365-i*3,8,ICE,4)
    return im


def action(label, english, icon, hot):
    im = Image.new("RGBA",(561,115))
    d = ImageDraw.Draw(im)
    d.polygon([(8,34),(543,3),(524,92),(0,114)],fill=INK)
    d.polygon([(20,30),(552,0),(527,80),(4,107)],fill=ICE if hot else "#172c50")
    d.polygon([(22,32),(544,3),(521,75),(9,100)],fill=PAPER if hot else "#223d67")
    d.polygon([(20,30),(91,26),(65,99),(4,106)],fill=BLUE if hot else "#102344")
    fg = INK if hot else PAPER
    ic = PAPER if hot else ICE
    if icon=="retry":
        d.arc((29,52,58,80),37,305,fill=ic,width=5)
        d.polygon([(49,47),(62,53),(51,62)],fill=ic)
    elif icon=="settings":
        for y,x in [(54,45),(65,35),(76,50)]:
            d.line((28,y,60,y-1),fill=ic,width=3)
            d.rectangle((x-2,y-5,x+3,y+3),fill=ic)
    else:
        d.line([(32,77),(27,77),(30,51),(45,50)],fill=ic,width=4)
        d.line([(39,64),(59,62),(51,56)],fill=ic,width=4)
        d.line((59,62,49,72),fill=ic,width=4)
    place(im,label,(103,28),51,fg,stroke=1,tilt=3)
    place(im,english,(359,34),21,"#294b75" if hot else "#b2cce3",CONDENSED,tilt=3)
    if hot:
        d.polygon([(485,22),(511,33),(478,49),(490,35)],fill=BLUE)
    return im


def dialog(title):
    im = Image.new("RGBA",SIZE,(6,14,32,224))
    d = ImageDraw.Draw(im)
    d.polygon([(349,170),(1303,105),(1250,748),(283,790)],fill=INK)
    d.polygon([(335,153),(1288,90),(1234,729),(267,771)],fill="#244bb0")
    d.polygon([(343,161),(1275,102),(1227,720),(282,760)],fill="#192d50")
    place(im,title,(404,204),80,PAPER,stroke=2,tilt=3)
    if title=="设置":
        place(im,"垂直同步",(435,380),38,MIST)
        place(im,"帧率上限",(435,502),38,MIST)
        place(im,"FPS   /   0 为不限",(842,567),21,MIST)
    else:
        place(im,"确定要退出游戏吗？",(430,397),45,MIST)
    return im


if __name__ == "__main__":
    LAYERS.mkdir(exist_ok=True)
    backdrop().convert("RGB").save(LAYERS/"T_DefeatBackdrop.png",optimize=True)
    layout = {}
    for key, label, en, icon, x, y in [
        ("Retry","重新开始","RETRY","retry",874,416),
        ("Settings","设置","SETTINGS","settings",930,532),
        ("Quit","退出","QUIT","quit",866,652),
    ]:
        for hot in (False,True):
            tile = action(label,en,icon,hot)
            tile.save(LAYERS/f"T_{key}{'Hot' if hot else 'Idle'}.png",optimize=True)
        layout[key] = [x,y,*tile.size]
    for key,title in [("Options","设置"),("Confirm","退出游戏")]:
        dialog(title).save(LAYERS/f"T_{key}.png",optimize=True)
    (HERE/"layout.json").write_text(json.dumps(layout,indent=2)+"\n",encoding="utf8")
