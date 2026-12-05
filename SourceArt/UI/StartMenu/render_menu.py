"""Render the start screen's print layers for UMG. Run with Python and Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / 'Layers'
FONT = Path('C:/Windows/Fonts')
INK, PAPER, RED = '#101014', '#fff2d7', '#f42c32'
CJK, DISPLAY, LATIN = 'msyhbd.ttc', 'impact.ttf', 'arialbd.ttf'
W, H = 1600, 900
STRIP_SIZE = (1360, 118)


def lettering(s, face, size, color, stroke=0):
    f = ImageFont.truetype(str(FONT / face), size)
    x, y, r, b = f.getbbox(s, stroke_width=stroke)
    im = Image.new('RGBA', (r-x+4, b-y+4))
    ImageDraw.Draw(im).text((2-x, 2-y), s, font=f, fill=color, stroke_width=stroke, stroke_fill=color)
    return im


def put(im, s, xy, size, color=PAPER, face=LATIN, stroke=0, lean=0):
    tile = lettering(s, face, size, color, stroke)
    if lean:
        delta = round(tile.height * lean)
        tile = tile.transform((tile.width+delta, tile.height), Image.Transform.AFFINE,
                              (1, lean, -delta, 0, 1, 0), Image.Resampling.BICUBIC)
    im.alpha_composite(tile, xy)
    return tile.width


def star(draw,x,y,r,color):
    draw.polygon([(x,y-r),(x+3,y-5),(x+r*.68,y-2),(x+4,y+3),(x,y+r),
                  (x-4,y+5),(x-r*.70,y+2),(x-4,y-4)],fill=color)


def logo(im):
    # A hand-built two-glyph wordmark based on the game's illustrated title.
    glyphs=[[(12,15),(116,2),(109,25),(35,36),(24,110),(99,94),(96,117),(0,141)],
            [(52,42),(77,36),(92,72),(82,90)],[(99,30),(120,25),(58,100),(36,104)]]
    def points(poly, off, dx, dy):
        return [(round(47+1.33*(x+off)+dx),round(38+1.24*(y-off*.12)+dy)) for x,y in poly]
    d=ImageDraw.Draw(im)
    d.polygon([(17,105),(332,35),(318,69),(359,60),(297,112),(247,194),(28,231),(57,188),(8,202)],fill=RED)
    for dx,dy,c in [(7,10,INK),(0,0,PAPER)]:
        for offset in [0,105]:
            for poly in glyphs:
                pts=points(poly,offset,dx,dy)
                if dx: d.line(pts+[pts[0]],fill=INK,width=14,joint='curve')
                d.polygon(pts,fill=c)
    put(im,'M A I N   M E N U', (63,229),18,PAPER,LATIN)
    d.rectangle((63,261,114,264), fill=RED)


def portrait_layers():
    atlas = Image.open(HERE / 'Cast-Clean.webp').convert('RGBA')
    cell_width, cell_height = atlas.width // 2, atlas.height // 2
    # The ticket covers each collar. Equal center spacing keeps the faces
    # separate even while the next portrait is rising.
    lineup = [
        ('Boxer', 714, 42, 198),
        ('Mystic', 925, 26, 210),
        ('Manager', 1136, 19, 205),
        ('Teacher', 1347, 11, 190),
    ]
    for i, (name, center_x, top, height) in enumerate(lineup):
        x, y = (i % 2) * cell_width, (i // 2) * cell_height
        cell = atlas.crop((x, y, x + cell_width, y + cell_height))
        bounds = cell.getchannel('A').point(lambda alpha: 255 if alpha >= 24 else 0).getbbox()
        cutout = cell.crop(bounds)
        width = round(height * cutout.width / cutout.height)
        portrait = cutout.resize((width, height), Image.Resampling.LANCZOS)
        yield name, portrait, (center_x - width // 2, top)


def background():
    art=next((ROOT/'Docs/高台广场/最终效果参考_20261203').glob('01*'))
    view=ImageOps.fit(Image.open(art).convert('L'),(W,H))
    silhouettes = view.resize((400, 225), Image.Resampling.BOX).filter(ImageFilter.MedianFilter(5))
    silhouettes = silhouettes.filter(ImageFilter.GaussianBlur(.8)).point(lambda v: (v // 48) * 48)
    city = ImageOps.colorize(silhouettes, '#101015', '#303039')
    im = city.resize((W, H), Image.Resampling.BILINEAR).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.polygon([(0,660),(1130,450),(1600,448),(1600,900),(0,900)],fill=INK)
    # A quiet ink field separates the character silhouettes from the street.
    d.polygon([(590, 0), (W, 0), (W, 185), (450, 246)], fill='#18191f')
    title = Image.new('RGBA', (368, 273))
    logo(title)
    im.alpha_composite(title.resize((292, 217), Image.Resampling.LANCZOS), (10, 2))
    # Keyboard legend
    x=55
    for key,caption in [('↑ ↓','选择'),('ENTER','确认')]:
        span=62 if key=='↑ ↓' else 84
        d.rounded_rectangle((x,823,x+span,858),radius=3,fill=INK,outline='#d3c9b9',width=2)
        text=lettering(key,'arialbd.ttf',19,PAPER)
        im.alpha_composite(text,(x+(span-text.width)//2,823+(35-text.height)//2))
        put(im,caption,(x+span+9,826),21,PAPER,CJK)
        x+=span+83
    return im


def start(active=False):
    width, height = 1760, 620
    im = Image.new('RGBA', (width, height))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (width, 363), (width, height), (76, height)], fill=INK)
    d.polygon([(0, 0), (width, 363), (width, 367), (2, 5)], fill=PAPER)
    d.polygon([(4, 6), (width, 368), (width, height-4), (79, height-4)], fill='#ff413c' if active else RED)
    for y in range(44, height-20, 66):
        x = round(y * .123)
        d.polygon([(x, y), (x+24, y+1), (x+27, y+28), (x+2, y+28)], fill=INK)
    put(im, '01', (108, 152), 291, '#c01b2a', DISPLAY, lean=.12)
    d.polygon([(146, 510), (317, 510), (310, 546), (139, 546)], fill=INK)
    put(im, 'PLAY', (183, 514), 27, PAPER, DISPLAY, lean=.1)

    x = 514 if active else 498
    star(d, x-52, 375, 76, PAPER)
    for j, (char, size, dy) in enumerate(zip('开始游戏', [179, 166, 180, 172], [0, 11, -3, 4])):
        xx = x + j*177
        put(im, char, (xx+7, 288+dy), size, INK, CJK, 3, .16)
        put(im, char, (xx, 281+dy), size, PAPER, CJK, 3, .16)
    put(im, 'S T A R T    G A M E', (x+16, 483), 23, PAPER, LATIN)
    for j in range(3):
        xx = 1260 + j*32
        d.polygon([(xx, 406), (xx+15, 406), (xx+33, 425), (xx+11, 443),
                   (xx-4, 443), (xx+17, 424)], fill=INK if j == 0 else '#be1725')
    return im


def strip(index, cn, en, active=False):
    width, height = STRIP_SIZE
    im = Image.new('RGBA', STRIP_SIZE, INK)
    d = ImageDraw.Draw(im)
    paper_color = ['#ccc5bc', '#aaa6a2', '#979398'][index-2]
    d.rectangle((2, 0, width-2, height-5), fill=PAPER if active else paper_color)
    d.polygon([(14, 0), (126, 0), (113, height-5), (25, height-5)],
              fill=RED if active else INK)
    put(im, '0'+str(index), (41, 22), 51, PAPER, DISPLAY, lean=.09)
    x = (651, 487, 200)[index-2] + (12 if active else 0)
    w = put(im, cn, (x, 22), 58, INK, CJK, 1, .12)
    put(im, en, (x+w+19, 53), 21, '#5c5050', DISPLAY)
    d.line((136, 7, 125, height-12), fill=INK, width=2)
    return im


def subpage(name,title,eng):
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    d.polygon([(87,337),(1509,168),(1538,718),(166,833)], fill=INK)
    d.polygon([(101,348),(1493,188),(1509,710),(176,811)],fill=PAPER)
    d.polygon([(104,347),(1494,186),(1497,265),(112,435)],fill=RED)
    put(im,title,(249,364),73,INK,CJK,2,.13)
    put(im,eng,(253,459),21,'#9b202a',DISPLAY)
    if name=='Settings':
        put(im,'垂直同步',(575,425),36,INK,CJK)
        put(im,'帧率上限',(575,535),36,INK,CJK)
        d.line((571,501,1273,501),fill='#afa598',width=2)
    if name=='Credits':
        put(im,'项目贡献',(655,410),33,'#a11c29',CJK)
        put(im,'DHT56   /   Hiwon-T   /',(651,477),48,INK,LATIN)
        put(im,'萌白',(1202,474),45,INK,CJK)
    if name=='ExitConfirm':
        put(im,'确定退出游戏？',(680,425),54,INK,CJK,1)
    return im


def render():
    OUT.mkdir(exist_ok=True)
    layers={'Backdrop':background()}
    for name, cutout, _ in portrait_layers():
        layers['Cast' + name] = cutout
    for active in (False, True):
        state = 'Hot' if active else 'Idle'
        layers['Start' + state] = start(active)
        for i, (name, cn, en) in enumerate([
            ('Settings', '设置', 'SETTINGS'), ('Credits', '制作人员', 'CREDITS'),
            ('Exit', '退出', 'QUIT'),
        ], start=2):
            layers[name + state] = strip(i, cn, en, active)
    for args in [('Settings','设置','SETTINGS'),('Credits','制作人员','CREDITS'),('ExitConfirm','退出游戏','QUIT GAME')]:
        layers['Panel'+args[0]]=subpage(*args)
    for k,v in layers.items():
        v.save(OUT/('T_'+k+'.png'),optimize=True)
    return layers

if __name__=='__main__':
    render()
