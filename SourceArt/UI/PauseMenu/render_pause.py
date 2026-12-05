"""Draw the 1600 × 900 pause poster and transparent menu lettering for UMG."""
from pathlib import Path
from math import cos, radians, sin
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
LAYERS = HERE / 'Layers'
INK, IVORY, RED = '#17151b', '#fff1d6', '#ff3e39'
SIZE = (1600, 900)
FONTS = Path('C:/Windows/Fonts')
# Chinese label, English label, centre, clockwise angle and type size.
CHOICES = [
    ('Resume', '继续游戏', 'RESUME', (610, 152), 14, 97),
    ('Title', '回到开始', 'MAIN MENU', (490, 291), 9, 83),
    ('Sound', '音量设置', 'AUDIO', (425, 411), 3, 83),
    ('Display', '画面设置', 'DISPLAY', (443, 530), -4, 79),
    ('Other', '其他设置', 'OPTIONS', (481, 646), -11, 79),
    ('Quit', '退出游戏', 'QUIT', (573, 755), -17, 76),
]

def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)

def label(draw, text, xy, size, fill, face='impact.ttf', stroke=0):
    draw.text(xy, text, font=font(face, size), fill=fill, anchor='lt',
              stroke_width=stroke, stroke_fill=fill)

def portrait():
    im = Image.open(HERE / 'Teacher.webp').convert('RGBA')
    # Trim the edge of the original canvas before bleeding the coat off-frame.
    return im.crop((12, 3, im.width - 12, im.height - 12))

def background():
    im = Image.new('RGBA', SIZE, '#702933')
    d = ImageDraw.Draw(im)
    d.polygon([(0,0),(1120,0),(835,900),(0,900)], fill='#ad424a')
    # A two-ink enlargement of the same teacher runs under the type.
    boss = portrait()
    echo = boss.resize((1240,1570), Image.Resampling.LANCZOS)
    blocks = ImageOps.grayscale(echo).resize((310,392),Image.Resampling.BOX).filter(ImageFilter.MedianFilter(5))
    blocks = blocks.filter(ImageFilter.GaussianBlur(1)).resize(echo.size,Image.Resampling.BICUBIC)
    blocks = blocks.point(lambda v: max(0,min(255,(v-115)*24)))
    plate = ImageOps.colorize(blocks,
                              '#77333e','#ab434a').convert('RGBA')
    plate.putalpha(echo.getchannel('A'))
    im.alpha_composite(plate,(-453,-182))
    # Fade the two-tone print to charcoal under the menu while keeping the
    # foreground portrait and lettering at their original contrast.
    fade_width = 1020
    left = im.crop((0, 0, fade_width, im.height)).convert('L')
    charcoal = ImageOps.colorize(left, '#0d0e13', '#302d34', blackpoint=60, whitepoint=110)
    fade = Image.linear_gradient('L').transpose(Image.Transpose.ROTATE_270)
    fade = fade.point(lambda v: round(255 * (v / 255) ** 2 * (3 - 2 * v / 255)))
    im.paste(charcoal.convert('RGBA'), (0, 0), fade.resize(left.size, Image.Resampling.BILINEAR))
    d = ImageDraw.Draw(im)
    d.polygon([(1050,0),(1600,0),(1600,900),(859,900)],fill=INK)
    d.polygon([(1374,0),(1551,0),(998,900),(927,900)],fill='#342329')
    d.polygon([(957,0),(996,0),(731,900),(702,900)],fill='#652c38')
    # A sharply offset ink silhouette gives the white coat a printed edge.
    hero = boss.resize((887,1120),Image.Resampling.LANCZOS)
    shadow = Image.new('RGBA',hero.size,INK);shadow.putalpha(hero.getchannel('A'))
    im.alpha_composite(shadow,(755,21))
    im.alpha_composite(hero,(772,9))
    d = ImageDraw.Draw(im)
    # Corner masthead and key legend.
    d.polygon([(0,0),(345,0),(305,101),(0,124)],fill=INK)
    d.polygon([(0,121),(303,98),(298,104),(0,130)],fill=IVORY)
    for x in (39,64):
        d.polygon([(x+12,29),(x+29,26),(x+9,81),(x-7,84)],fill=RED)
    label(d,'暂停',(105,23),55,IVORY,'msyhbd.ttc',1)
    label(d,'PAUSE',(240,55),22,IVORY)
    d.polygon([(0,842),(471,820),(430,900),(0,900)],fill=INK)
    for x,w,key,desc in [(24,60,'↑↓','选择'),(153,86,'ENTER','确认'),(315,56,'P','继续')]:
        d.rounded_rectangle((x,853,x+w,881),radius=2,outline='#e6d4bc',width=1)
        label(d,key,(x+(w-int(d.textlength(key,font=font('arialbd.ttf',17))))//2,859),17,IVORY,'arialbd.ttf')
        label(d,desc,(x+w+7,854),19,IVORY,'msyhbd.ttc')
    return im

def word_tile(cn, en, size, active):
    tile = Image.new('RGBA',(535,131))
    mask = Image.new('L',tile.size)
    d = ImageDraw.Draw(mask)
    sizes = (size+6, size-2, size, size-4)
    offsets = (0,10,3,10)
    x = 54
    for char, pt, y in zip(cn,sizes,offsets):
        label(d,char,(x,9+y),pt,255,'msyhbd.ttc')
        x += round(pt*.96)
    # Join the glyph shadows into one angular cutout, leaving the outer corners free.
    outline = mask.filter(ImageFilter.MaxFilter(17))
    d = ImageDraw.Draw(outline)
    d.polygon([(55,47),(x-11,37),(x-19,89),(60,103)],fill=255)
    caption_font = font('arialbd.ttf',18)
    end = x + 8 + round(d.textlength(en,font=caption_font))
    baseline = round(size*.67)
    d.polygon([(x-12,baseline-8),(end+10,baseline-8),(end+3,baseline+24),(x-14,baseline+24)],fill=255)
    def ink_layer(m,color,dx=0,dy=0):
        layer=Image.new('RGBA',tile.size,color);layer.putalpha(m);tile.alpha_composite(layer,(dx,dy))
    ink_layer(outline,'#911d28' if active else '#871e29',7,9)
    if active:
        ink_layer(outline.filter(ImageFilter.MaxFilter(7)), IVORY,-1,-1)
    ink_layer(outline, INK,1,1)
    ink_layer(mask, IVORY if not active else '#ff5245')
    d = ImageDraw.Draw(tile)
    label(d,en,(x+1,baseline),18,IVORY if active else '#e2ac97','arialbd.ttf')
    if active:
        d.polygon([(3,42),(22,42),(49,59),(17,80),(0,79),(26,60)],fill=IVORY)
    return tile

def panel():
    im = Image.new('RGBA',(804,450))
    d = ImageDraw.Draw(im)
    d.polygon([(0,35),(783,0),(804,413),(35,450)],fill='#6d1721')
    d.polygon([(0,25),(772,0),(788,402),(24,436)],fill=IVORY)
    d.polygon([(7,31),(765,7),(780,396),(31,425)],fill=INK)
    d.polygon([(7,31),(765,7),(763,15),(10,45)],fill=RED)
    d.polygon([(523,408),(780,385),(780,396)],fill=RED)
    return im

def hud_pause_key():
    # Draw at four times the 70 × 60 HUD slot size to keep the slanted edges smooth.
    key = Image.new('RGBA',(280,240))
    d = ImageDraw.Draw(key)
    d.rounded_rectangle((0,1,228,235),radius=22,fill='#090e15')
    d.rounded_rectangle((15,15,214,218),radius=12,fill='#d9dde1')
    for x in (69,122):
        d.rounded_rectangle((x,48,x+30,184),radius=3,fill='#0d141d')
    return key.transform(key.size,Image.Transform.AFFINE,(1,.21,-50,0,1,0),Image.Resampling.BICUBIC)

def render():
    LAYERS.mkdir(exist_ok=True)
    bg=background();bg.save(LAYERS/'T_PausePoster.png',optimize=True)
    panel().save(LAYERS/'T_PausePanel.png',optimize=True)
    hud_pause_key().save(LAYERS/'T_HudPauseKey.png',optimize=True)
    for key,cn,en,center,angle,size in CHOICES:
        for state in ('Idle','Hot'):
            im=word_tile(cn,en,size,state=='Hot')
            im.save(LAYERS/f'T_{key}{state}.png',optimize=True)
    return bg

if __name__=='__main__':
    render()
