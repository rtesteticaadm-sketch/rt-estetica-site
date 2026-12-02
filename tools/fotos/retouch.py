"""Tratamento das fotos novas da RT: cor, luz, nitidez, ampliação e limpeza das poltronas.
Retoque fotográfico tradicional (separação de frequências), sem geração de imagem."""
import cv2, numpy as np, sys

def norm_blur(img, mask, sigma):
    m = mask.astype(np.float32)
    num = cv2.GaussianBlur(img * m, (0, 0), sigma)
    den = cv2.GaussianBlur(m, (0, 0), sigma) + 1e-6
    return num / den

def chair_mask(bgr, rect, iters=6, poly=None):
    mask = np.zeros(bgr.shape[:2], np.uint8)
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, mask, rect, bg, fg, iters, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 1, 0).astype(np.uint8)
    pm = None
    if poly is not None:
        pm = np.zeros_like(m); cv2.fillPoly(pm, [np.array(poly, np.int32)], 1); m &= pm
    # só estofado claro (exclui pés de madeira e tapete)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    light = (lab[..., 0] > 85) & (hsv[..., 1] < 60)
    Lf = lab[..., 0]
    mu = cv2.blur(Lf, (9, 9)); sd = np.sqrt(np.maximum(cv2.blur(Lf * Lf, (9, 9)) - mu * mu, 0))
    smooth = cv2.GaussianBlur(sd, (0, 0), 3) < 9
    m = (m.astype(bool) & light & smooth).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 4000:
            keep[lbl == i] = 1
    # preenche buracos internos (manchas escuras ficam fora do limiar)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
    if poly is not None:
        keep &= pm
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(keep); cv2.drawContours(filled, cnts, -1, 1, -1)
    return filled

def clean_upholstery(bgr, mask, strength=0.85, ks=31):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    # envelope claro do tecido: fechamento morfológico remove manchas escuras,
    # mantendo o sombreado amplo do estofado
    Lm = np.where(mask > 0, L, 0).astype(np.float32)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks))
    env = cv2.morphologyEx(cv2.GaussianBlur(L, (0, 0), 2), cv2.MORPH_CLOSE, k)
    env = norm_blur(env, mask, 9)
    mid = cv2.GaussianBlur(L, (0, 0), 2.5)
    fine = L - mid
    dev = mid - env
    lift = np.clip(-dev, 0, 40) * strength
    edges = cv2.Canny(cv2.GaussianBlur(bgr, (0, 0), 1.2), 25, 60)
    edges = cv2.GaussianBlur(cv2.dilate(edges, np.ones((3, 3))).astype(np.float32) / 255, (0, 0), 1.5)
    lift *= (1 - np.clip(edges * 1.0, 0, 0.5))
    newL = L + lift
    # cor: puxa manchas amareladas/acinzentadas para o tom médio do tecido
    a0 = np.median(A[mask > 0]); b0 = np.median(B[mask > 0])
    A2 = A + (a0 - A) * 0.6; B2 = B + (b0 - B) * 0.6
    # leve suavização de baixa frequência mantendo a textura
    smoothL = cv2.bilateralFilter(newL.astype(np.float32), 9, 6, 7) + fine * 0.15
    newL = newL * 0.7 + smoothL * 0.3
    soft = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2.5)[..., None]
    out = np.dstack([newL, A2, B2])
    res = lab * (1 - soft) + out * soft
    return cv2.cvtColor(np.clip(res, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def white_balance(bgr, wall_rect, target=(236, 236, 233)):
    x0, y0, x1, y1 = wall_rect
    ref = bgr[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32).mean(0)
    gains = np.array(target[::-1], np.float32) / ref  # target em RGB -> BGR
    gains = gains / gains.max() * min(1.12, gains.max())
    out = bgr.astype(np.float32) * gains
    return np.clip(out, 0, 255).astype(np.uint8)

def tone(bgr, gamma=0.95, contrast=1.06, sat=1.06):
    f = bgr.astype(np.float32) / 255
    f = f ** gamma
    f = (f - 0.5) * contrast + 0.5
    hsv = cv2.cvtColor(np.clip(f, 0, 1).astype(np.float32), cv2.COLOR_BGR2HSV)
    hsv[..., 1] *= sat
    # teto/sombras azuladas da câmera do celular -> branco neutro
    blue = (hsv[..., 0] > 180) & (hsv[..., 0] < 260) & (hsv[..., 1] < 0.25)
    hsv[..., 1] = np.where(blue, hsv[..., 1] * 0.35, hsv[..., 1])
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    return np.clip(f * 255, 0, 255).astype(np.uint8)

def upscale_sharpen(bgr, scale=2.0):
    d = cv2.fastNlMeansDenoisingColored(bgr, None, 3, 3, 7, 21)
    up = cv2.resize(d, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(up, (0, 0), 1.6)
    sharp = cv2.addWeighted(up, 1.55, blur, -0.55, 0)
    blur2 = cv2.GaussianBlur(sharp, (0, 0), 6)
    local = cv2.addWeighted(sharp, 1.12, blur2, -0.12, 0)  # micro-contraste
    return local

def deglare(bgr, rect, thr=235):
    x0, y0, x1, y1 = rect
    roi = bgr[y0:y1, x0:x1]
    g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    m = (g > thr).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((15, 15), np.uint8))
    roi2 = cv2.inpaint(roi, m, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 6)[..., None]
    out = bgr.copy()
    out[y0:y1, x0:x1] = (roi * (1 - soft) + roi2 * soft).astype(np.uint8)
    return out, m

def deglare_panel(bgr, rect, delta=18, poly=None):
    """Remove reflexo da lâmpada no painel brilhante (relativo ao tom do painel)."""
    x0, y0, x1, y1 = rect
    roi = bgr[y0:y1, x0:x1].copy()
    lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    base = np.median(L[L < 140])
    m = (L > base + delta).astype(np.uint8)
    if poly is not None:
        pm = np.zeros_like(m); cv2.fillPoly(pm, [np.array(poly, np.int32) - [x0, y0]], 1); m &= pm
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, np.ones((11, 11), np.uint8)) * 255
    fixed = cv2.inpaint(roi, m, 15, cv2.INPAINT_TELEA)
    fixed = cv2.GaussianBlur(fixed, (0, 0), 2)
    soft = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 5)[..., None]
    out = bgr.copy()
    out[y0:y1, x0:x1] = (roi * (1 - soft) + fixed * soft).astype(np.uint8)
    return out
