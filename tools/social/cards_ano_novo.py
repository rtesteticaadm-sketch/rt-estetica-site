"""Cards de Ano Novo (mesmos valores e layout dos cards de Natal): story 1080x1920 e feed 1080x1350.

Uso: python3 tools/social/cards_ano_novo.py <pasta_saida>
"""
import math
import sys
import importlib.util
from PIL import Image, ImageDraw

_here = __file__.rsplit("/", 1)[0]
_spec = importlib.util.spec_from_file_location("natal", _here + "/cards_natal.py")
nt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nt)
bf = nt.bf


def fogos(img, cx, cy, r, raios):
    """Fogo de artifício em traço fino (flat, sem brilho)."""
    w, h = img.size; k = 3
    layer = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(layer)
    for i in range(raios):
        a = 2 * math.pi * i / raios - math.pi / 2
        fim = r if i % 2 == 0 else r * 0.72
        p = lambda q: ((cx + math.cos(a) * q) * k, (cy + math.sin(a) * q) * k)
        d.line([p(r * 0.3), p(fim)], fill=255, width=3 * k)
        if i % 2 == 0:
            x, y = p(r + 11); b = 3.5 * k
            d.ellipse([x - b, y - b, x + b, y + b], fill=255)
    layer = layer.resize((w, h), Image.LANCZOS)
    img.paste(Image.new("RGB", (w, h), nt.GOLD), (0, 0), layer)


STORY = dict(nt.STORY, orn=[(806, 424, 58, 16), (928, 506, 38, 12)])
FEED = dict(nt.FEED, orn=[(822, 242, 50, 16), (936, 312, 34, 12)])

if __name__ == "__main__":
    dst = sys.argv[1]
    for nome, L in (("story", STORY), ("feed", FEED)):
        nt.card(f"{dst}/{nome}_feminino_ano_novo.jpg", L,
                "DEPILAÇÃO A LASER · PARA ELAS",
                ["Os valores do Natal continuam no Ano", "Novo, com até 80% de desconto no laser."],
                bf.FEM,
                ["Depilação a laser, harmonização facial,", "tratamentos para a pele e muito mais."],
                "Comece 2027 cuidando de você.", True, "CUIDAR DE VOCÊ NUNCA FOI TÃO BOM",
                head=("Promoção", "de Ano Novo."), enfeite=fogos)
        nt.card(f"{dst}/{nome}_masculino_ano_novo.jpg", L,
                "DEPILAÇÃO A LASER · PARA ELES",
                ["Os valores do Natal continuam no Ano", "Novo, com até 80% de desconto."],
                bf.MASC,
                ["Pele mais lisa e livre de pelos, com", "atendimento discreto e horário marcado."],
                "Comece 2027 cuidando de você.", False, "RTESTETICA.COM.BR",
                head=("Promoção", "de Ano Novo."), enfeite=fogos)
