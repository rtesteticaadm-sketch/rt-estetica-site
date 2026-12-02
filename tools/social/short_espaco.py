# -*- coding: utf-8 -*-
"""Short/Reel "Espaço renovado" (1080x1920) com as fotos reais tratadas do espaço novo.
Visual editorial da RT: vinho, creme e dourado chapados, Lora + Inter, sem brilho/degradê.
Uso: python3 tools/social/short_espaco.py <pasta_fotos_tratadas> <saida.mp4>"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
WINE = (62, 8, 20); CREAM = (243, 235, 225); GOLD = (190, 146, 84); SOFT_D = (214, 196, 184)
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
LOGO = Image.open(os.path.join(HERE, "logo-original.jpg")).convert("RGB")

def lora(s, it=False):
    f = ImageFont.truetype(LORA_I if it else LORA, s); f.set_variation_by_name("Italic" if it else "Regular"); return f
def inter(s, w="Regular"): return ImageFont.truetype(INTER.format(w), s)
def logo_round(size):
    k = 4; lg = LOGO.resize((size * k, size * k), Image.LANCZOS)
    m = Image.new("L", (size * k, size * k), 0); ImageDraw.Draw(m).ellipse([0, 0, size * k - 1, size * k - 1], fill=255)
    lg.putalpha(m); return lg.resize((size, size), Image.LANCZOS)
def tracked(d, x, y, s, f, fill, sp):
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor="ls"); x += f.getlength(c) + sp

CENAS = [  # foto, recorte (x0,y0,x1,y1) em 1800x3200, linha 1, destaque (dourado)
  ("p3_recepcao.jpg", (0, 0, 1800, 3200), "A RT mudou.", "Vem ver por dentro"),
  ("p4_balcao.jpg", (0, 0, 1800, 3200), "Recepção nova pra você", "chegar e respirar"),
  ("p5_espera.jpg", (0, 0, 1800, 3200), "Sala de espera com", "cafezinho"),
  ("p2_sala.jpg", (0, 0, 1800, 3200), "Salas reservadas e", "climatizadas"),
  ("p1_espelho.jpg", (0, 0, 1800, 3200), "Cada detalhe pensado", "pra cuidar de você"),
]

def overlay(l1, l2):
    """Faixa de legenda no padrão dos reels da RT (vinho chapado, texto creme, destaque dourado)."""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lg = logo_round(64); o.paste(lg, (56, 64), lg)
    tracked(d, 136, 106, "RT ESTÉTICA AVANÇADA", inter(24, "SemiBold"), CREAM, 4)
    f1, f2 = lora(62), lora(62, True)
    w = max(f1.getlength(l1), f2.getlength(l2)) + 96
    x0 = (W - w) / 2; y0 = 1330
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 200], radius=22, fill=WINE + (236,))
    d.text((W / 2, y0 + 86), l1, font=f1, fill=CREAM, anchor="ms")
    d.text((W / 2, y0 + 166), l2, font=f2, fill=GOLD, anchor="ms")
    return o

def end_card(path):
    c = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(c)
    lg = logo_round(360); c.paste(lg, ((W - 360) // 2, 470), lg)
    d.text((W / 2, 1010), "Agende sua avaliação", font=lora(72), fill=CREAM, anchor="ms")
    d.line([(W / 2 - 50, 1060), (W / 2 + 50, 1060)], fill=GOLD, width=3)
    d.text((W / 2, 1140), "WhatsApp (64) 99272-4619", font=inter(44, "SemiBold"), fill=CREAM, anchor="ms")
    d.text((W / 2, 1210), "rtestetica.com.br", font=inter(40), fill=SOFT_D, anchor="ms")
    d.text((W / 2, 1330), "Jardim Santa Fé · Morrinhos - GO", font=inter(34), fill=GOLD, anchor="ms")
    c.save(path)

tmp = tempfile.mkdtemp()
clips = []
DUR = 3.2
for i, (f, box, l1, l2) in enumerate(CENAS):
    im = Image.open(os.path.join(SRC, f)).convert("RGB").crop(box)
    im = im.resize((1215, 2160), Image.LANCZOS)  # margem para o movimento lento
    bg = os.path.join(tmp, f"bg{i}.png"); im.save(bg)
    ov = os.path.join(tmp, f"ov{i}.png"); overlay(l1, l2).save(ov)
    out = os.path.join(tmp, f"c{i}.mp4")
    n = int(DUR * FPS)
    # zoom lento (1.0 -> 1.06) centrado, sem efeitos chamativos
    zp = f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", bg, "-loop", "1", "-i", ov, "-filter_complex",
                    f"[0:v]{zp},format=yuv420p[b];[1:v]format=rgba,fade=t=in:st=0.25:d=0.35:alpha=1[o];[b][o]overlay=0:0,format=yuv420p",
                    "-t", str(DUR), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], check=True)
    clips.append(out)
ec = os.path.join(tmp, "end.png"); end_card(ec)
out = os.path.join(tmp, "end.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", ec, "-vf", "format=yuv420p", "-t", "3", "-r", str(FPS),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out], check=True)
clips.append(out)
# junta com fusões curtas
inputs = sum([["-i", c] for c in clips], [])
X = 0.4; fc = []; prev = "[0:v]"; t = DUR - X
for k in range(1, len(clips)):
    lab = f"[v{k}]"
    fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={X}:offset={t:.2f}{lab}")
    prev = lab; t += (DUR if k < len(clips) - 1 else 3) - X
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", ";".join(fc), "-map", prev, "-map", f"{len(clips)}:a", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
