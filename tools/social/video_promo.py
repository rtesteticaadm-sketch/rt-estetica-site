# -*- coding: utf-8 -*-
"""Vídeo de fala (selfie 1080x1920) no padrão da RT: melhora imagem e áudio, coloca a marca
e uma faixa de aviso, e fecha com um card vinho. Visual editorial: vinho, creme e dourado chapados.

Uso: python3 tools/social/video_promo.py <entrada.mp4> <saida.mp4>
Os textos estão em FAIXA e FINAL abaixo.
"""
import os, sys, subprocess, tempfile, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
WINE = (62, 8, 20); CREAM = (243, 235, 225); GOLD = (190, 146, 84); SOFT_D = (214, 196, 184)
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
LOGO = Image.open(os.path.join(HERE, "logo-original.jpg")).convert("RGB")

FAIXA = ("BLACK FRIDAY PRORROGADA", "Valores mantidos", "até sábado, 05/12")
FINAL = ("BLACK FRIDAY PRORROGADA", "Valores mantidos", "até sábado, 05/12.",
         "Depilação a laser feminina e masculina", "com até 80% de desconto.")

def lora(s, it=False):
    f = ImageFont.truetype(LORA_I if it else LORA, s); f.set_variation_by_name("Italic" if it else "Regular"); return f
def inter(s, w="Regular"): return ImageFont.truetype(INTER.format(w), s)
def tracked(d, x, y, s, f, fill, sp, center=False):
    tw = sum(f.getlength(c) for c in s) + sp * (len(s) - 1)
    if center: x -= tw / 2
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor="ls"); x += f.getlength(c) + sp
def logo_round(size):
    k = 4; lg = LOGO.resize((size * k, size * k), Image.LANCZOS)
    m = Image.new("L", (size * k, size * k), 0); ImageDraw.Draw(m).ellipse([0, 0, size * k - 1, size * k - 1], fill=255)
    lg.putalpha(m); return lg.resize((size, size), Image.LANCZOS)

def marca():
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lg = logo_round(70); o.paste(lg, (56, 70), lg)
    tracked(d, 142, 116, "RT ESTÉTICA AVANÇADA", inter(24, "SemiBold"), CREAM, 4)
    return o

def faixa():
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    k, l1, l2 = FAIXA
    x0, x1, y0, y1 = 70, W - 70, 1210, 1478
    d.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=WINE + (240,))
    tracked(d, x0 + 48, y0 + 62, k, inter(24, "SemiBold"), GOLD, 5)
    d.text((x0 + 48, y0 + 140), l1, font=lora(64), fill=CREAM, anchor="ls")
    d.text((x0 + 44, y0 + 216), l2, font=lora(68, True), fill=GOLD, anchor="ls")
    d.line([(x0 + 48, y0 + 240), (x0 + 120, y0 + 240)], fill=GOLD, width=3)
    return o

def final(path):
    c = Image.new("RGB", (W, H), WINE); d = ImageDraw.Draw(c)
    lg = logo_round(220); c.paste(lg, ((W - 220) // 2, 360), lg)
    k, l1, l2, s1, s2 = FINAL
    tracked(d, W / 2, 700, k, inter(26, "SemiBold"), GOLD, 5, center=True)
    d.text((W / 2, 810), l1, font=lora(84), fill=CREAM, anchor="ms")
    d.text((W / 2, 910), l2, font=lora(92, True), fill=GOLD, anchor="ms")
    d.line([(W / 2 - 50, 960), (W / 2 + 50, 960)], fill=GOLD, width=3)
    d.text((W / 2, 1040), s1, font=inter(38), fill=SOFT_D, anchor="ms")
    d.text((W / 2, 1092), s2, font=inter(38), fill=SOFT_D, anchor="ms")
    d.rectangle([110, 1170, W - 110, 1280], fill=(84, 20, 32))
    tracked(d, 150, 1238, "WHATSAPP", inter(22, "SemiBold"), GOLD, 4)
    d.text((W - 150, 1240), "(64) 99272-4619", font=inter(48, "SemiBold"), fill=CREAM, anchor="rs")
    d.text((W / 2, 1360), "rtestetica.com.br", font=inter(36), fill=SOFT_D, anchor="ms")
    tracked(d, W / 2, 1430, "JARDIM SANTA FÉ · MORRINHOS - GO", inter(22, "SemiBold"), GOLD, 4, center=True)
    c.save(path)

tmp = tempfile.mkdtemp()
pm, pf, pe = (os.path.join(tmp, n) for n in ("marca.png", "faixa.png", "final.png"))
marca().save(pm); faixa().save(pf); final(pe)
dur = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", SRC]))["format"]["duration"])

# 1) vídeo principal: imagem (redução de ruído leve, contraste/cor, nitidez) + áudio (limpeza e volume padrão)
main = os.path.join(tmp, "main.mp4")
vf = ("[0:v]fps=30,scale=1080:1920:flags=lanczos,hqdn3d=1.5:1.5:4:4,"
      "eq=contrast=1.06:brightness=0.012:saturation=1.07:gamma=1.02,"
      "colorbalance=rs=0.02:bs=-0.025:rm=0.01:bm=-0.015,"
      "unsharp=5:5:0.55:5:5:0,format=yuv420p[v0];"
      "[1:v]format=rgba[m];[2:v]format=rgba,fade=t=in:st=0.8:d=0.5:alpha=1[f];"
      "[v0][m]overlay=0:0[v1];[v1][f]overlay=0:0,format=yuv420p[v]")
af = "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-loop", "1", "-i", pm, "-loop", "1", "-i", pf,
                "-filter_complex", vf + ";[0:a]" + af + "[a]", "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-ar", "44100", main], check=True)
# 2) card final (3,5 s) com silêncio
end = os.path.join(tmp, "end.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", pe, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-vf", "format=yuv420p,fade=t=in:st=0:d=0.4", "-t", "3.5", "-r", "30", "-c:v", "libx264", "-preset", "slow",
                "-crf", "18", "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-shortest", end], check=True)
# 3) junta
lst = os.path.join(tmp, "l.txt"); open(lst, "w").write(f"file '{main}'\nfile '{end}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT)
