# -*- coding: utf-8 -*-
"""Capas e fotos de perfil das redes (dez/2026) — visual editorial RT, fotos reais do espaço novo.
Uso: python3 tools/social/perfis.py <pasta_fotos_tratadas> <pasta_saida>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LOGO = Image.open(os.path.join(HERE, "logo-original.jpg")).convert("RGB")
WINE = (62, 8, 20); CREAM = (243, 235, 225); GOLD = (190, 146, 84); SOFT_D = (214, 196, 184)
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"

def lora(s, w="Regular", it=False):
    f = ImageFont.truetype(LORA_I if it else LORA, s); f.set_variation_by_name(("Italic" if w == "Regular" else w + " Italic") if it else w); return f
def inter(s, w="Regular"): return ImageFont.truetype(INTER.format(w), s)
def tracked(d, x, y, s, f, fill, sp, anchor="l"):
    tw = sum(f.getlength(c) for c in s) + sp * (len(s) - 1)
    if anchor == "m": x -= tw / 2
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor="ls"); x += f.getlength(c) + sp
def logo_round(size):
    k = 4; lg = LOGO.resize((size * k, size * k), Image.LANCZOS)
    m = Image.new("L", (size * k, size * k), 0); ImageDraw.Draw(m).ellipse([0, 0, size * k - 1, size * k - 1], fill=255)
    lg.putalpha(m); return lg.resize((size, size), Image.LANCZOS)
def photo(name, box, size):
    im = Image.open(os.path.join(SRC, name)).convert("RGB").crop(box)
    return im.resize(size, Image.LANCZOS)

# ---------- Facebook: capa 1640x624 (texto dentro da área segura do celular) ----------
W, H = 1640, 624
c = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(c)
c.paste(photo("p3_recepcao.jpg", (0, 700, 1800, 2070), (820, 624)), (W - 820, 0))
d.line([(W - 820, 0), (W - 820, H)], fill=GOLD, width=3)
x = 300
tracked(d, x, 190, "ESPAÇO RENOVADO · MORRINHOS - GO", inter(19, "SemiBold"), GOLD, 4.2)
d.text((x, 270), "Cuidar de você", font=lora(66), fill=CREAM, anchor="ls")
d.text((x, 350), "é o nosso ofício.", font=lora(66, it=True), fill=CREAM, anchor="ls")
d.line([(x, 392), (x + 70, 392)], fill=GOLD, width=2)
d.text((x, 438), "Depilação a laser · Estética · Bem-estar", font=inter(24), fill=SOFT_D, anchor="ls")
d.text((x, 478), "Agende: (64) 99272-4619", font=inter(24, "SemiBold"), fill=CREAM, anchor="ls")
c.save(os.path.join(OUT, "facebook-capa.jpg"), quality=95)

# ---------- YouTube: banner 2560x1440 (área segura 1546x423 no centro) ----------
W, H = 2560, 1440
y = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(y)
# laterais (aparecem só na TV): fotos reais do espaço
y.paste(photo("p4_balcao.jpg", (560, 0, 1671, 3200), (500, 1440)), (0, 0))
y.paste(photo("p2_sala.jpg", (60, 0, 1171, 3200), (500, 1440)), (W - 500, 0))
d.line([(500, 0), (500, H)], fill=GOLD, width=3); d.line([(W - 500, 0), (W - 500, H)], fill=GOLD, width=3)
lg = logo_round(300); y.paste(lg, (560, 570), lg)
x = 920
tracked(d, x, 640, "LASER E BEM-ESTAR · MORRINHOS - GO", inter(26, "SemiBold"), GOLD, 6)
d.text((x, 745), "RT Estética Avançada", font=lora(92), fill=CREAM, anchor="ls")
d.line([(x, 790), (x + 90, 790)], fill=GOLD, width=3)
d.text((x, 850), "Depilação a laser, estética facial e corporal, massagens.", font=inter(32), fill=SOFT_D, anchor="ls")
y.save(os.path.join(OUT, "youtube-banner.jpg"), quality=94)

# ---------- Foto de perfil 800x800 (logo original) ----------
p = Image.new("RGB", (800, 800), WINE); lg = logo_round(800); p.paste(lg, (0, 0), lg)
p.save(os.path.join(OUT, "perfil-800.png"))
print("ok")
