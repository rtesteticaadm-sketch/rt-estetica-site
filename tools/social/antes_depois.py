"""Story/status de antes e depois no padrão RT (vinho, creme e dourado chapados, Lora + Inter).

As fotos do cliente entram só recortadas e redimensionadas: nada de retoque na pele,
para o resultado mostrado ser o resultado real.

Uso: python3 tools/social/antes_depois.py <antes.jpg> <depois.jpg> <saida.jpg>
     [--antes-box x0,y0,x1,y1] [--depois-box x0,y0,x1,y1]
"""
import sys
import importlib.util
from PIL import Image, ImageDraw, ImageOps

_here = __file__.rsplit("/", 1)[0]
_spec = importlib.util.spec_from_file_location("bf", _here + "/stories_black_friday.py")
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)

W, H = 1080, 1920
WINE, WINE_INK, CREAM, GOLD = bf.WINE, bf.WINE_INK, bf.CREAM, bf.GOLD
SOFT, SOFT_D, RING, LINE = bf.SOFT, bf.SOFT_D, bf.RING, bf.LINE
lora, inter, tracked = bf.lora, bf.inter, bf.tracked

PW, PH, GAP, PM = 456, 612, 24, 72  # fotos lado a lado


def crop_to(im, box, w, h):
    """Recorta a caixa pedida (ajustada à proporção w:h, centrada) e redimensiona."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bw, bh = x1 - x0, y1 - y0
    if bw / bh > w / h:
        bw = bh * w / h
    else:
        bh = bw * h / w
    x0, x1 = max(0, cx - bw / 2), min(im.width, cx + bw / 2)
    y0, y1 = max(0, cy - bh / 2), min(im.height, cy + bh / 2)
    return im.crop((round(x0), round(y0), round(x1), round(y1))).resize((w, h), Image.LANCZOS)


def tag(d, x, y, text, bg, fg):
    f = inter(22, "SemiBold")
    tw = sum(f.getlength(c) for c in text) + 4 * (len(text) - 1)
    d.rectangle([x, y - 46, x + tw + 40, y], fill=bg)
    tracked(d, (x + 20, y - 15), text, f, fg, 4)


def build(antes, depois, out, box_a, box_d, nota=None):
    img = Image.new("RGB", (W, H), CREAM)
    TOP = 780
    ImageDraw.Draw(img).rectangle([0, 0, W, TOP], fill=WINE)
    bf.ring(img, W + 40, 300, 400, RING, (0, 0, W, TOP))
    d = ImageDraw.Draw(img)
    M = 96

    lg = bf.logo_round(78)
    img.paste(lg, (M, 196), lg)
    tracked(d, (M + 100, 246), "RT ESTÉTICA AVANÇADA", inter(24, "SemiBold"), CREAM, 4)
    tracked(d, (W - M, 246), "MORRINHOS · GO", inter(20, "SemiBold"), GOLD, 3, align="r")
    d.line([(M, 304), (W - M, 304)], fill=RING, width=2)

    tracked(d, (M, 392), "RESULTADO REAL · FAIXA DE BARBA", inter(24, "SemiBold"), GOLD, 5)
    d.text((M, 506), "Sem pelos,", font=lora(116), fill=CREAM, anchor="ls")
    d.text((M - 4, 628), "sem foliculite.", font=lora(116, True), fill=GOLD, anchor="ls")
    d.text((M, 704), "Cliente finalizou o pacote de 8 sessões de", font=inter(32), fill=SOFT_D, anchor="ls")
    d.text((M, 748), "depilação a laser na faixa de barba.", font=inter(32), fill=SOFT_D, anchor="ls")

    y0 = TOP + 44
    a = crop_to(ImageOps.exif_transpose(Image.open(antes)).convert("RGB"), box_a, PW, PH)
    b = crop_to(ImageOps.exif_transpose(Image.open(depois)).convert("RGB"), box_d, PW, PH)
    img.paste(a, (PM, y0))
    img.paste(b, (PM + PW + GAP, y0))
    d = ImageDraw.Draw(img)
    tag(d, PM, y0 + PH, "ANTES", WINE, CREAM)
    tag(d, PM + PW + GAP, y0 + PH, "DEPOIS · 8 SESSÕES", GOLD, WINE)

    y = y0 + PH + 92
    if nota:
        d.text((PM, y0 + PH + 40), nota, font=inter(23), fill=SOFT, anchor="ls")
        y += 20
    d.text((M, y), "Cliente satisfeito.", font=lora(54, True), fill=WINE_INK, anchor="ls")
    y += 56
    d.text((M, y), "Pele lisa, sem pelos encravados, com atendimento", font=inter(29), fill=SOFT, anchor="ls")
    d.text((M, y + 42), "discreto e horário marcado.", font=inter(29), fill=SOFT, anchor="ls")

    y += 84
    d.rectangle([M, y, W - M, y + 98], fill=WINE)
    tracked(d, (M + 40, y + 62), "WHATSAPP", inter(22, "SemiBold"), GOLD, 4)
    d.text((W - M - 40, y + 64), "(64) 99272-4619", font=inter(44, "SemiBold"), fill=CREAM, anchor="rs")
    tracked(d, (W / 2, y + 150), "RESULTADOS PODEM VARIAR DE PESSOA PARA PESSOA", inter(19, "SemiBold"), GOLD, 3, align="c")
    print(out, "fim em y =", y + 150)
    img.save(out, quality=95, subsampling=0)


NOTA = "Foto do depois tirada logo após a última sessão; a vermelhidão é passageira."

if __name__ == "__main__":
    args = sys.argv[1:]
    opts = {}
    while args and args[-2:-1] and args[-2].startswith("--"):
        opts[args[-2]] = tuple(int(v) for v in args[-1].split(","))
        args = args[:-2]
    antes, depois, out = args
    ia, idp = Image.open(antes), Image.open(depois)
    build(antes, depois, out,
          opts.get("--antes-box", (0, 0, ia.width, ia.height)),
          opts.get("--depois-box", (0, 0, idp.width, idp.height)),
          NOTA)
