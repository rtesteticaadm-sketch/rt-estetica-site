import cv2, numpy as np, os
from retouch import *

P3 = [(0,1150),(250,1150),(262,1236),(302,1246),(342,1300),(364,1470),(340,1548),(0,1592)]
JOBS = {
    'p1_espelho.jpg':  dict(wall=(40,150,200,520), chairs=[]),
    'p2_sala.jpg':     dict(wall=(80,120,360,480), chairs=[]),
    'p3_recepcao.jpg': dict(wall=(40,420,260,800), chairs=[((0,1150,370,450),P3)], glare=(304,262,556,470)),
    'p4_balcao.jpg':   dict(wall=(440,330,600,600), chairs=[((612,825,270,340),None)]),
    'p5_espera.jpg':   dict(wall=(440,250,660,600), chairs=[((565,790,300,380),None),((650,1255,250,345),None),((0,810,110,290),None)]),
}
os.makedirs('out', exist_ok=True)
for f, j in JOBS.items():
    im = cv2.imread(f)
    for rect, poly in j['chairs']:
        m = chair_mask(im, rect, poly=poly)
        im = clean_upholstery(im, m, 0.9, 31)
        im = clean_upholstery(im, m, 0.8, 61)
    if 'glare' in j:
        im = deglare_panel(im, j['glare'], poly=[(303,269),(551,298),(551,470),(304,470)])
    im = white_balance(im, j['wall'], (238, 236, 232))
    im = tone(im, gamma=0.94, contrast=1.07, sat=1.08)
    im = upscale_sharpen(im, 2.0)
    cv2.imwrite('out/' + f, im, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(f, im.shape)
