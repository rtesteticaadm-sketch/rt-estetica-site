# -*- coding: utf-8 -*-
"""Refaz capa (1.jpg) e lâmina final (7.jpg) dos carrosséis já programados com as FOTOS NOVAS
do espaço (dez/2026), mantendo as lâminas de texto (2..6) iguais. Visual editorial da RT.

Uso: python3 tools/social/capas_fotos_novas.py <pasta_origem> <pasta_destino> <fotos_tratadas> slug[=foto,y0] ...
  fotos_tratadas: pasta com p1_espelho.jpg ... p5_espera.jpg (1800x3200) ou social/fotos-espaco-2026-12
"""
import os, sys, shutil
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import POSTS, WHATS, SITE

SRC, DST, FOTOS = sys.argv[1], sys.argv[2], sys.argv[3]
JOBS = sys.argv[4:]
W, H, M = 1080, 1350, 96
WINE = (62, 8, 20); CREAM = (243, 235, 225); GOLD = (190, 146, 84); SOFT_D = (214, 196, 184)
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
LOGO = Image.open(os.path.join(HERE, "logo-original.jpg")).convert("RGB")
ALIAS = {"espelho": "espelho", "sala": "sala-atendimento", "recepcao": "recepcao", "balcao": "balcao-janela", "espera": "sala-de-espera"}

def lora(s, it=False):
    f = ImageFont.truetype(LORA_I if it else LORA, s); f.set_variation_by_name("Italic" if it else "Regular"); return f
def inter(s, w="Regular"): return ImageFont.truetype(INTER.format(w), s)
def tracked(d, x, y, s, f, fill, sp, anchor="l"):
    tw = sum(f.getlength(c) for c in s) + sp * (len(s) - 1)
    if anchor == "r": x -= tw
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor="ls"); x += f.getlength(c) + sp
    return tw
def logo_round(size):
    k = 4; lg = LOGO.resize((size * k, size * k), Image.LANCZOS)
    m = Image.new("L", (size * k, size * k), 0); ImageDraw.Draw(m).ellipse([0, 0, size * k - 1, size * k - 1], fill=255)
    lg.putalpha(m); return lg.resize((size, size), Image.LANCZOS)
def foto(nome, y0, w, h):
    p = os.path.join(FOTOS, ALIAS[nome] + ".jpg")
    im = Image.open(p).convert("RGB")
    ch = round(im.width * h / w)
    y0 = max(0, min(y0, im.height - ch))
    return im.crop((0, y0, im.width, y0 + ch)).resize((w, h), Image.LANCZOS)

def cover(p, nome, y0):
    img = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(img)
    PH = 760
    img.paste(foto(nome, y0, W, PH), (0, 0))
    lg = logo_round(96); img.paste(lg, (W - M - 96 + 40, 40), lg)
    l1, l2, l3, _ = p["cover"]
    tracked(d, M, 836, p["tema"].upper(), inter(21, "SemiBold"), GOLD, 3.2)
    d.text((M, 918), l1, font=lora(62), fill=CREAM, anchor="ls")
    d.text((M - 2, 996), l2, font=lora(78, True), fill=GOLD, anchor="ls")
    d.text((M, 1086), l3, font=lora(56), fill=CREAM, anchor="ls")
    d.line([(M, H - 140), (W - M, H - 140)], fill=GOLD, width=1)
    tw = tracked(d, M, H - 96, "DESLIZE PARA O LADO", inter(21, "SemiBold"), CREAM, 3)
    ax = M + tw + 26
    d.line([(ax, H - 104), (ax + 46, H - 104)], fill=GOLD, width=3)
    d.polygon([(ax + 56, H - 104), (ax + 40, H - 113), (ax + 40, H - 95)], fill=GOLD)
    tracked(d, W - M, H - 96, "MORRINHOS · GO", inter(21, "SemiBold"), SOFT_D, 3, anchor="r")
    return img

def cta(total):
    img = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(img)
    img.paste(foto("recepcao", 430, W, 600), (0, 0))
    f1, f2 = lora(74), lora(74, True)
    d.text((M, 712), "Agende sua ", font=f1, fill=CREAM, anchor="ls")
    d.text((M + f1.getlength("Agende sua "), 712), "avaliação.", font=f2, fill=GOLD, anchor="ls")
    d.line([(M, 774), (M + 90, 774)], fill=GOLD, width=3)
    tracked(d, M, 852, "WHATSAPP", inter(20, "SemiBold"), GOLD, 3)
    d.text((M, 916), WHATS, font=inter(58, "SemiBold"), fill=CREAM, anchor="ls")
    sx = M + inter(58, "SemiBold").getlength(WHATS) + 28
    tracked(d, sx, 852, "SITE", inter(20, "SemiBold"), GOLD, 3)
    d.text((sx, 914), SITE, font=inter(42), fill=CREAM, anchor="ls")
    tracked(d, M, 1000, "ENDEREÇO", inter(20, "SemiBold"), GOLD, 3)
    af = inter(32, "Light")
    d.text((M, 1050), "Rua Gumercindo Inocêncio de Oliveira, 408 · Jardim Santa Fé", font=af, fill=SOFT_D, anchor="ls")
    d.text((M, 1096), "Morrinhos - GO · Seg a sex, 9h às 19h, com horário marcado", font=af, fill=SOFT_D, anchor="ls")
    d.line([(M, H - 140), (W - M, H - 140)], fill=GOLD, width=1)
    tracked(d, M, H - 96, "RT ESTÉTICA AVANÇADA", inter(21, "SemiBold"), CREAM, 3)
    tracked(d, W - M, H - 96, f"{total:02d} / {total:02d}", inter(21, "SemiBold"), SOFT_D, 3, anchor="r")
    return img

by = {p["slug"]: p for p in POSTS}
for job in JOBS:
    slug, spec = job.split("=")
    nome, y0 = spec.split(",")
    p = by[slug]; total = len(p["slides"]) + 2
    out = os.path.join(DST, slug); os.makedirs(out, exist_ok=True)
    for i in range(2, total):
        shutil.copy(os.path.join(SRC, slug, f"{i}.jpg"), os.path.join(out, f"{i}.jpg"))
    cover(p, nome, int(y0)).save(os.path.join(out, "1.jpg"), quality=93, subsampling=0)
    cta(total).save(os.path.join(out, f"{total}.jpg"), quality=93, subsampling=0)
    print(slug)
