import sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
W, H = 1080, 1920
M = 96
WINE = (62, 8, 20); WINE_INK = (74, 12, 28); CREAM = (243, 235, 225); CREAM2 = (236, 225, 212)
GOLD = (190, 146, 84); SOFT = (110, 74, 80); SOFT_D = (214, 196, 184); RING = (96, 26, 38)
LINE = (214, 198, 182)
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
LOGO = Image.open("/home/claude/rt-estetica-site/tools/social/logo-original.jpg").convert("RGB")


def lora(size, italic=False, weight="Regular"):
    f = ImageFont.truetype(LORA_I if italic else LORA, size)
    f.set_variation_by_name(("Italic" if weight == "Regular" else weight + " Italic") if italic else weight)
    return f


def inter(size, w="Regular"):
    return ImageFont.truetype(INTER.format(w), size)


def tracked(d, xy, s, font, fill, sp, align="l"):
    tw = sum(font.getlength(c) for c in s) + sp * (len(s) - 1)
    x, y = xy
    if align == "c": x -= tw / 2
    if align == "r": x -= tw
    for c in s:
        d.text((x, y), c, font=font, fill=fill, anchor="ls"); x += font.getlength(c) + sp
    return tw


def logo_round(size):
    lg = LOGO.resize((size * 2, size * 2), Image.LANCZOS)
    m = Image.new("L", (size * 8, size * 8), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size * 8 - 1, size * 8 - 1], fill=255)
    lg.putalpha(m.resize((size * 2, size * 2), Image.LANCZOS))
    return lg.resize((size, size), Image.LANCZOS)


def ring(img, cx, cy, r, color, box, width=2):
    k = 2
    layer = Image.new("L", (W * k, H * k), 0)
    ImageDraw.Draw(layer).ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], outline=255, width=width * k)
    layer = layer.resize((W, H), Image.LANCZOS)
    clip = Image.new("L", (W, H), 0); ImageDraw.Draw(clip).rectangle(box, fill=255)
    from PIL import ImageChops
    img.paste(Image.new("RGB", (W, H), color), (0, 0), ImageChops.multiply(layer, clip))


def price(d, xr, ybase, reais, small_label=None):
    big = lora(84, weight="Medium"); cents = lora(40, weight="Medium"); rs = inter(28, "SemiBold")
    cw = cents.getlength(",00")
    d.text((xr, ybase - 34), ",00", font=cents, fill=GOLD, anchor="rs")
    bw = big.getlength(reais)
    d.text((xr - cw - 2, ybase), reais, font=big, fill=WINE_INK, anchor="rs")
    rw = rs.getlength("R$")
    d.text((xr - cw - bw - 14, ybase - 40), "R$", font=rs, fill=WINE_INK, anchor="rs")
    if small_label:
        tracked(d, (xr - cw - bw - 14 - rw - 14, ybase - 40), small_label, inter(20, "SemiBold"), GOLD, 3, align="r")


def card(fname, kicker, sub, rows, features, closing, show_apenas, tagline=None, head2="último dia."):
    img = Image.new("RGB", (W, H), CREAM)
    TOP = 800
    ImageDraw.Draw(img).rectangle([0, 0, W, TOP], fill=WINE)
    ring(img, W + 40, 300, 400, RING, (0, 0, W, TOP))
    ring(img, W - 40, TOP + 980, 330, LINE, (0, TOP, W, H))
    d = ImageDraw.Draw(img)

    # cabeçalho (abaixo da área do perfil nos Stories)
    lg = logo_round(78)
    img.paste(lg, (M, 196), lg)
    tracked(d, (M + 100, 246), "RT ESTÉTICA AVANÇADA", inter(24, "SemiBold"), CREAM, 4)
    tracked(d, (W - M, 246), "MORRINHOS · GO", inter(20, "SemiBold"), GOLD, 3, align="r")
    d.line([(M, 304), (W - M, 304)], fill=RING, width=2)

    tracked(d, (M, 392), kicker, inter(24, "SemiBold"), GOLD, 5)
    d.text((M, 520), "Black Friday", font=lora(124), fill=CREAM, anchor="ls")
    d.text((M - 4, 650), head2, font=lora(140, True), fill=GOLD, anchor="ls")
    y = 728
    for ln in sub:
        d.text((M, y), ln, font=inter(34, "Regular"), fill=SOFT_D, anchor="ls"); y += 48

    # lista de valores
    y = TOP + 40
    rowh = 124 if len(rows) == 4 else 112
    for i, (name, note) in enumerate(rows):
        nm, val = name
        ybase = y + rowh - 44
        d.text((M, ybase - (18 if note else 0)), nm, font=lora(54, weight="Medium"), fill=WINE_INK, anchor="ls")
        if note:
            tracked(d, (M, ybase + 26), note, inter(20, "SemiBold"), GOLD, 3)
        price(d, W - M, ybase, val, "APENAS" if show_apenas else None)
        y += rowh
        if i < len(rows) - 1:
            d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    # destaques
    y += 34
    d.line([(M, y), (M + 60, y)], fill=GOLD, width=3)
    y += 50
    for ln in features:
        d.text((M, y), ln, font=inter(29, "Regular"), fill=SOFT, anchor="ls"); y += 42

    # fechamento + WhatsApp
    y += 46
    d.text((M, y), closing, font=lora(46, True), fill=WINE_INK, anchor="ls")
    d.rectangle([M, y + 34, W - M, y + 132], fill=WINE)
    tracked(d, (M + 40, y + 96), "WHATSAPP", inter(22, "SemiBold"), GOLD, 4)
    d.text((W - M - 40, y + 98), "(64) 99272-4619", font=inter(44, "SemiBold"), fill=CREAM, anchor="rs")
    if tagline:
        tracked(d, (W / 2, y + 184), tagline, inter(20, "SemiBold"), GOLD, 4, align="c")
    print(fname, "bar ends", y + 132)
    img.save(f"{OUT}/{fname}", quality=95, subsampling=0)


if __name__ == "__main__":
    FEM = [(("Virilha completa", "499"), "PACOTE COM 8 SESSÕES"), (("Axilas", "99"), None),
           (("Meia perna", "599"), None), (("Pernas completas", "899"), None)]
    MASC = [(("Virilha completa", "599"), None), (("Costas completas", "599"), None), (("Tórax", "399"), None),
            (("Abdômen", "399"), None), (("Faixa de barba", "99"), None)]

    if len(sys.argv) > 2 and sys.argv[2] == "prorrogada":
        # Black Friday prorrogada até sábado, 05/12/2026
        card("story_feminino_prorrogada.jpg",
             "PRORROGADA · DEPILAÇÃO A LASER",
             ["Valores mantidos até sábado, 05/12, com até", "80% de desconto nos procedimentos a laser."],
             FEM,
             ["Depilação a laser, harmonização facial,", "tratamentos para a pele e muito mais."],
             "Últimos dias para garantir o seu.", True, "VÁLIDO ATÉ SÁBADO, 05/12", head2="até sábado.")
        card("story_masculino_prorrogada.jpg",
             "PRORROGADA · CUIDADO E ESTÉTICA MASCULINA",
             ["Valores mantidos até sábado, 05/12, com até", "80% de desconto nos procedimentos."],
             MASC,
             ["Pele mais lisa e livre de pelos, com", "atendimento discreto e horário marcado."],
             "Últimos dias para garantir o seu.", False, "VÁLIDO ATÉ SÁBADO, 05/12", head2="até sábado.")
        print("ok"); sys.exit()

    card("story_feminino_v2.jpg",
         "SÓ ATÉ HOJE · DEPILAÇÃO A LASER",
         ["Com até 80% de desconto em todos os", "procedimentos a laser."],
         [(("Virilha completa", "499"), "PACOTE COM 8 SESSÕES"), (("Axilas", "99"), None),
          (("Meia perna", "599"), None), (("Pernas completas", "899"), None)],
         ["Depilação a laser, harmonização facial,", "tratamentos para a pele e muito mais."],
         "Não perca essa oportunidade.", True, "CUIDAR DE VOCÊ NUNCA FOI TÃO BOM")

    card("story_masculino_v2.jpg",
         "SÓ ATÉ HOJE · CUIDADO E ESTÉTICA MASCULINA",
         ["Com até 80% de desconto em todos os", "procedimentos."],
         [(("Virilha completa", "599"), None), (("Costas completas", "599"), None), (("Tórax", "399"), None),
          (("Abdômen", "399"), None), (("Faixa de barba", "99"), None)],
         ["Pele mais lisa e livre de pelos, procedimento", "seguro e resultados duradouros."],
         "Não perca essa oportunidade.", False, "RTESTETICA.COM.BR")
    print("ok")
