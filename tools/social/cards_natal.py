"""Cards de Natal (mesmos valores da Black Friday) no padrão RT: story 1080x1920 e feed 1080x1350.

Uso: python3 tools/social/cards_natal.py <pasta_saida>
Gera story_feminino_natal.jpg, story_masculino_natal.jpg, feed_feminino_natal.jpg, feed_masculino_natal.jpg
"""
import sys
import importlib.util
from PIL import Image, ImageDraw, ImageChops

_here = __file__.rsplit("/", 1)[0]
_spec = importlib.util.spec_from_file_location("bf", _here + "/stories_black_friday.py")
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)

W = 1080
WINE, WINE_INK, CREAM, GOLD = bf.WINE, bf.WINE_INK, bf.CREAM, bf.GOLD
SOFT, SOFT_D, RING, LINE = bf.SOFT, bf.SOFT_D, bf.RING, bf.LINE
lora, inter, tracked = bf.lora, bf.inter, bf.tracked


def ring(img, cx, cy, r, color, box, width=2):
    w, h = img.size; k = 2
    layer = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(layer).ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], outline=255, width=width * k)
    layer = layer.resize((w, h), Image.LANCZOS)
    clip = Image.new("L", (w, h), 0); ImageDraw.Draw(clip).rectangle(box, fill=255)
    img.paste(Image.new("RGB", (w, h), color), (0, 0), ImageChops.multiply(layer, clip))


def ornament(img, x, y_top, y_ball, r, color=GOLD):
    """Bola de Natal em traço fino, pendurada por um fio (flat, sem brilho)."""
    w, h = img.size; k = 3
    layer = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(layer)
    cap_h = max(10, r // 3)
    d.line([(x * k, y_top * k), (x * k, (y_ball - r - cap_h) * k)], fill=255, width=2 * k)
    d.rectangle([(x - r * 0.28) * k, (y_ball - r - cap_h) * k, (x + r * 0.28) * k, (y_ball - r + 2) * k], fill=255)
    d.ellipse([(x - r) * k, (y_ball - r) * k, (x + r) * k, (y_ball + r) * k], outline=255, width=3 * k)
    d.arc([(x - r * 0.62) * k, (y_ball - r * 0.62) * k, (x + r * 0.62) * k, (y_ball + r * 0.62) * k],
          200, 250, fill=255, width=3 * k)
    layer = layer.resize((w, h), Image.LANCZOS)
    img.paste(Image.new("RGB", (w, h), color), (0, 0), layer)


def price(d, xr, ybase, reais, s, apenas):
    big = lora(int(84 * s), weight="Medium"); cents = lora(int(40 * s), weight="Medium"); rs = inter(int(28 * s), "SemiBold")
    cw = cents.getlength(",00")
    d.text((xr, ybase - 34 * s), ",00", font=cents, fill=GOLD, anchor="rs")
    bw = big.getlength(reais)
    d.text((xr - cw - 2, ybase), reais, font=big, fill=WINE_INK, anchor="rs")
    rw = rs.getlength("R$")
    d.text((xr - cw - bw - 14 * s, ybase - 40 * s), "R$", font=rs, fill=WINE_INK, anchor="rs")
    if apenas:
        tracked(d, (xr - cw - bw - 14 * s - rw - 14 * s, ybase - 40 * s), "APENAS", inter(int(20 * s), "SemiBold"), GOLD, 3, align="r")


STORY = dict(H=1920, M=96, top=800, logo=(78, 196), brand_y=246, rule_y=304, kicker_y=392, h1=(520, 124),
             h2=(650, 140), sub_y=728, sub_sz=34, sub_lh=48, rows_y=840, rowh4=124, rowh5=112, s=1.0, ps=1.0, base_off=44, gap=0,
             features=True, orn=[(860, 304, 452, 44), (956, 304, 560, 32)], ring_hi=(W + 40, 300, 400),
             ring_lo=(W + 80, 1800, 330))
FEED = dict(H=1350, M=80, top=570, logo=(64, 56), brand_y=98, rule_y=146, kicker_y=212, h1=(322, 104),
            h2=(434, 116), sub_y=498, sub_sz=29, sub_lh=42, rows_y=584, rowh4=100, rowh5=88, s=0.84, ps=0.78, base_off=30, gap=-12,
            features=False, orn=[(880, 146, 262, 38), (962, 146, 350, 28)], ring_hi=(W + 40, 180, 330),
            ring_lo=(W + 100, 1320, 280))


def card(path, L, kicker, sub, rows, features, closing, apenas, tagline,
         head=("Promoção", "de Natal."), enfeite=None):
    H, M, TOP, s = L["H"], L["M"], L["top"], L["s"]
    img = Image.new("RGB", (W, H), CREAM)
    ImageDraw.Draw(img).rectangle([0, 0, W, TOP], fill=WINE)
    cx, cy, r = L["ring_hi"]; ring(img, cx, cy, r, RING, (0, 0, W, TOP))
    cx, cy, r = L["ring_lo"]; ring(img, cx, cy, r, LINE, (0, TOP, W, H))
    for o in L["orn"]:
        (enfeite or ornament)(img, *o)
    d = ImageDraw.Draw(img)

    sz, ly = L["logo"]
    lg = bf.logo_round(sz)
    img.paste(lg, (M, ly), lg)
    tracked(d, (M + sz + 22, L["brand_y"]), "RT ESTÉTICA AVANÇADA", inter(int(24 * s + 2), "SemiBold"), CREAM, 4)
    tracked(d, (W - M, L["brand_y"]), "MORRINHOS · GO", inter(int(20 * s + 2), "SemiBold"), GOLD, 3, align="r")
    d.line([(M, L["rule_y"]), (W - M, L["rule_y"])], fill=RING, width=2)

    tracked(d, (M, L["kicker_y"]), kicker, inter(int(24 * s + 1), "SemiBold"), GOLD, 5)
    y1, s1 = L["h1"]; y2, s2 = L["h2"]
    d.text((M, y1), head[0], font=lora(s1), fill=CREAM, anchor="ls")
    d.text((M - 4, y2), head[1], font=lora(s2, True), fill=GOLD, anchor="ls")
    y = L["sub_y"]
    for ln in sub:
        d.text((M, y), ln, font=inter(L["sub_sz"]), fill=SOFT_D, anchor="ls"); y += L["sub_lh"]

    y = L["rows_y"]
    rowh = L["rowh4"] if len(rows) == 4 else L["rowh5"]
    for i, ((nm, val), note) in enumerate(rows):
        ybase = y + rowh - L["base_off"]
        d.text((M, ybase - (18 * s if note else 0)), nm, font=lora(int(54 * s), weight="Medium"), fill=WINE_INK, anchor="ls")
        if note:
            tracked(d, (M, ybase + 26 * s), note, inter(int(20 * s), "SemiBold"), GOLD, 3)
        price(d, W - M, ybase, val, L["ps"], apenas)
        y += rowh
        if i < len(rows) - 1:
            d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    y += 34 * s
    d.line([(M, y), (M + 60, y)], fill=GOLD, width=3)
    if L["features"]:
        y += 50
        for ln in features:
            d.text((M, y), ln, font=inter(29), fill=SOFT, anchor="ls"); y += 42
        y += 46
    else:
        y += 70 + L["gap"]
    d.text((M, y), closing, font=lora(int(46 * s + 2), True), fill=WINE_INK, anchor="ls")
    bh = int(98 * s + 6)
    d.rectangle([M, y + 30, W - M, y + 30 + bh], fill=WINE)
    tracked(d, (M + 36, y + 30 + bh * 0.63), "WHATSAPP", inter(int(22 * s + 1), "SemiBold"), GOLD, 4)
    d.text((W - M - 36, y + 30 + bh * 0.65), "(64) 99272-4619", font=inter(int(44 * s + 2), "SemiBold"), fill=CREAM, anchor="rs")
    tracked(d, (W / 2, y + 30 + bh + 52 * s), tagline, inter(int(20 * s + 1), "SemiBold"), GOLD, 4, align="c")
    print(path, "fim em y =", int(y + 30 + bh + 52 * s), "de", H)
    img.save(path, quality=95, subsampling=0)


if __name__ == "__main__":
    dst = sys.argv[1]
    for nome, L in (("story", STORY), ("feed", FEED)):
        card(f"{dst}/{nome}_feminino_natal.jpg", L,
             "DEPILAÇÃO A LASER · PARA ELAS",
             ["Os valores da Black Friday continuam no", "Natal, com até 80% de desconto no laser."],
             bf.FEM,
             ["Depilação a laser, harmonização facial,", "tratamentos para a pele e muito mais."],
             "Presenteie-se neste Natal.", True, "CUIDAR DE VOCÊ NUNCA FOI TÃO BOM")
        card(f"{dst}/{nome}_masculino_natal.jpg", L,
             "DEPILAÇÃO A LASER · PARA ELES",
             ["Os valores da Black Friday continuam no", "Natal, com até 80% de desconto."],
             bf.MASC,
             ["Pele mais lisa e livre de pelos, com", "atendimento discreto e horário marcado."],
             "Presenteie-se neste Natal.", False, "RTESTETICA.COM.BR")
