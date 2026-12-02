"""Recortes das fotos tratadas para o site (webp 720/1400) e og.jpg.
Uso: python3 tools/fotos/web.py <pasta_fotos_tratadas_1800x3200>"""
import sys
from PIL import Image
S = sys.argv[1].rstrip('/') + '/'
CROPS = {
 'novo-recepcao': ('p3_recepcao.jpg', (0, 330, 1800, 2580)),
 'novo-sala': ('p2_sala.jpg', (0, 750, 1800, 3000)),
 'novo-balcao': ('p4_balcao.jpg', (0, 520, 1800, 2770)),
 'novo-espera': ('p5_espera.jpg', (0, 420, 1800, 2670)),
 'novo-espelho': ('p1_espelho.jpg', (0, 380, 1800, 2630)),
 'novo-detalhe': ('p4_balcao.jpg', (1000, 900, 1800, 1900)),
}
for name, (f, box) in CROPS.items():
    im = Image.open(S + f).convert('RGB').crop(box)
    for w in ((720,) if name == 'novo-detalhe' else (720, 1400)):
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(f'assets/img/fotos/{name}-{w}.webp', quality=84, method=6)
Image.open(S + 'p3_recepcao.jpg').crop((0, 900, 1800, 1845)).resize((1200, 630), Image.LANCZOS).save('assets/img/og.jpg', quality=88)
print('ok')
