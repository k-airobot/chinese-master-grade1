"""앱 아이콘과 시작 화면 그림을 만든다: 빨간 바탕, 흰 田字格, 가운데 「中」.
사용: python3 tools/make_icons.py <중국어 글꼴.ttf>  (예: Noto Serif SC Black)"""
import sys
from PIL import Image, ImageDraw, ImageFont

RED = (200, 16, 46)
W = (255, 255, 255)
FONT = sys.argv[1]
D = __file__.rsplit('/tools/', 1)[0] + '/'


def glyph(box_frac, bg=True):
    S = 1024
    im = Image.new('RGBA', (S, S), RED + (255,) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    b = int(S * box_frac)
    x0 = (S - b) // 2
    x1 = x0 + b
    lw = max(6, int(b * 0.035))
    d.rectangle([x0, x0, x1, x1], outline=W + (255,), width=lw)
    step = int(b / 14)
    for i in range(x0, x1, step):
        e = min(i + step // 2, x1)
        d.line([(i, S // 2), (e, S // 2)], fill=W + (140,), width=max(3, lw // 3))
        d.line([(S // 2, i), (S // 2, e)], fill=W + (140,), width=max(3, lw // 3))
    ff = ImageFont.truetype(FONT, int(b * 0.66))
    bb = d.textbbox((0, 0), '中', font=ff)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((S - w) / 2 - bb[0], (S - h) / 2 - bb[1]), '中', font=ff, fill=W + (255,))
    return im


glyph(0.62).convert('RGB').save(D + 'app/assets/icon-only.png')
glyph(0.46, bg=False).save(D + 'app/assets/icon-foreground.png')
Image.new('RGB', (1024, 1024), RED).save(D + 'app/assets/icon-background.png')
for s, n, frac in [(192, 'icon-192.png', 0.62), (512, 'icon-512.png', 0.62), (512, 'icon-maskable-512.png', 0.5)]:
    glyph(frac).convert('RGB').resize((s, s), Image.LANCZOS).save(D + n)
sp = Image.new('RGB', (2732, 2732), (251, 246, 236))
g = glyph(0.62).resize((600, 600), Image.LANCZOS)
m = Image.new('L', (600, 600), 0)
ImageDraw.Draw(m).rounded_rectangle([0, 0, 599, 599], radius=130, fill=255)
sp.paste(g, (1066, 1066), m)
sp.save(D + 'app/assets/splash.png')
sp.save(D + 'app/assets/splash-dark.png')
