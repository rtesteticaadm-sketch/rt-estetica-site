"""Story promocional de oferta única no padrão RT (vinho, creme e dourado chapados, Lora + Inter).

Uso: python3 tools/social/story_promo.py <pasta_saida>
Edite o bloco PROMO no fim do arquivo para cada nova promoção.
"""
import sys
from PIL import Image, ImageDraw
import importlib.util

spec = importlib.util.spec_from_file_location("bf", __file__.rsplit("/", 1)[0] + "/stories_black_friday.py")
bf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bf)

W, H, M = bf.W, bf.H, bf.M
WINE, WINE_INK, CREAM, GOLD = bf.WINE, bf.WINE_INK, bf.CREAM, bf.GOLD
SOFT, SOFT_D, RING, LINE = bf.SOFT, bf.SOFT_D, bf.RING, bf.LINE
lora, inter, tracked = bf.lora, bf.inter, bf.tracked


def promo(out, kicker, head1, head2, sub, label, reais, conditions, features, closing, tagline):
    img = Image.new("RGB", (W, H), CREAM)
    TOP = 860
    ImageDraw.Draw(img).rectangle([0, 0, W, TOP], fill=WINE)
    bf.ring(img, W + 40, 300, 400, RING, (0, 0, W, TOP))
    bf.ring(img, W + 60, TOP + 980, 330, LINE, (0, TOP, W, H))
    d = ImageDraw.Draw(img)

    lg = bf.logo_round(78)
    img.paste(lg, (M, 196), lg)
    tracked(d, (M + 100, 246), "RT ESTÉTICA AVANÇADA", inter(24, "SemiBold"), CREAM, 4)
    tracked(d, (W - M, 246), "MORRINHOS · GO", inter(20, "SemiBold"), GOLD, 3, align="r")
    d.line([(M, 304), (W - M, 304)], fill=RING, width=2)

    tracked(d, (M, 392), kicker, inter(24, "SemiBold"), GOLD, 5)
    d.text((M, 528), head1, font=lora(132), fill=CREAM, anchor="ls")
    d.text((M - 4, 668), head2, font=lora(150, True), fill=GOLD, anchor="ls")
    y = 760
    for ln in sub:
        d.text((M, y), ln, font=inter(34), fill=SOFT_D, anchor="ls"); y += 48

    # preço em destaque
    y = TOP + 120
    tracked(d, (M, y), label, inter(24, "SemiBold"), GOLD, 5)
    base = y + 250
    rs, big, cents = inter(46, "SemiBold"), lora(260, weight="Medium"), lora(96, weight="Medium")
    d.text((M, base - 150), "R$", font=rs, fill=WINE_INK, anchor="ls")
    x = M + rs.getlength("R$") + 18
    d.text((x, base), reais, font=big, fill=WINE_INK, anchor="ls")
    x += big.getlength(reais) + 6
    d.text((x, base - 128), ",00", font=cents, fill=GOLD, anchor="ls")

    y = base + 70
    for ln in conditions:
        d.text((M, y), ln, font=inter(32, "Medium"), fill=WINE_INK, anchor="ls"); y += 46

    y += 26
    d.line([(M, y), (M + 60, y)], fill=GOLD, width=3)
    y += 56
    for ln in features:
        d.text((M, y), ln, font=inter(29), fill=SOFT, anchor="ls"); y += 42

    y += 50
    d.text((M, y), closing, font=lora(46, True), fill=WINE_INK, anchor="ls")
    d.rectangle([M, y + 34, W - M, y + 132], fill=WINE)
    tracked(d, (M + 40, y + 96), "WHATSAPP", inter(22, "SemiBold"), GOLD, 4)
    d.text((W - M - 40, y + 98), "(64) 99272-4619", font=inter(44, "SemiBold"), fill=CREAM, anchor="rs")
    tracked(d, (W / 2, y + 184), tagline, inter(20, "SemiBold"), GOLD, 4, align="c")
    print(out, "fim do conteúdo em y =", y + 184)
    img.save(out, quality=95, subsampling=0)


if __name__ == "__main__":
    dst = sys.argv[1]
    # Promoção 03/12/2026: remoção de estrias, pacote com 3 sessões, válido até sábado 05/12
    promo(f"{dst}/story_estrias_3sessoes.jpg",
          "PROMOÇÃO POR TEMPO LIMITADO",
          "Remoção", "de estrias.",
          ["Pacote promocional com 3 sessões,", "válido até sábado, 05/12."],
          "PACOTE COM 3 SESSÕES", "600",
          ["Valor sujeito a avaliação e à região", "do corpo a ser tratada."],
          ["Avaliação individual antes de iniciar, com", "atendimento cuidadoso e horário marcado."],
          "Garanta o seu até sábado.",
          "RTESTETICA.COM.BR")
