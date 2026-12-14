#!/usr/bin/env python3
"""Cockpit 2 - monta as camadas a partir das imagens ORIGINAIS do Samuel (nada e redesenhado).
Saida: demos/mundo-aberto/img/cockpit2/*.png + cockpit2.json (coordenadas em px finais do jogo).
Tudo e recorte/escala das imagens dele; so o que ficou escondido atras do volante/pes/ponteiros no painel e preenchido (inpaint)."""
import sys, json, os, numpy as np, cv2
from scipy import ndimage as ndi
A = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/attachments/3bd38bbe-1729-52b0-82d8-d24319b677a8/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/racer-2d/demos/mundo-aberto/img/cockpit2/'
os.makedirs(OUT, exist_ok=True)
S = 0.26                                   # escala do quadro 1920x1280 do painel -> px do jogo (518x346)
def L(n): return cv2.cvtColor(cv2.imread(A + n + '-image.jpg'), cv2.COLOR_BGR2RGB)
def bgmask(im, th=232):                    # primeiro plano de imagem com fundo branco
    white = im.min(2) > th; lab, n = ndi.label(white)
    bd = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    fg = ~np.isin(lab, list(bd))
    inner = np.isin(lab, [i for i in range(1, n + 1) if i not in bd and (lab == i).sum() >= 2500])   # vazios grandes (dentro do volante) ficam transparentes
    fg &= ~inner
    return ndi.binary_erosion(fg, iterations=1)
def extend(rgb, mask, d, P=520):
    """prolonga o braco para fora do quadro: repete a faixa de corte da borda ao longo da direcao d (o braco continua reto)"""
    h, w = mask.shape; rgb2 = np.zeros((h + 2 * P, w + 2 * P, 3), np.uint8); m2 = np.zeros((h + 2 * P, w + 2 * P), bool)
    rgb2[P:P + h, P:P + w] = rgb; m2[P:P + h, P:P + w] = mask
    band = np.zeros_like(m2); b = np.zeros_like(mask); b[:, :9] = b[:, -9:] = b[-9:, :] = b[:9, :] = True
    band[P:P + h, P:P + w] = mask & b
    strip = (rgb2 * band[..., None]).astype(np.uint8)
    for k in range(5, P, 4):
        M = np.float32([[1, 0, d[0] * k], [0, 1, d[1] * k]])
        sr = cv2.warpAffine(strip, M, (w + 2 * P, h + 2 * P), flags=cv2.INTER_NEAREST); sm = cv2.warpAffine(band.astype(np.uint8), M, (w + 2 * P, h + 2 * P), flags=cv2.INTER_NEAREST) > 0
        put = sm & ~m2; rgb2[put] = sr[put]; m2 |= put
    return rgb2, m2, P
def save(name, rgb, mask, fx, fy, ext=None):
    """recorta pela caixa da mascara, escala (premultiplicado) e grava PNG; devolve (x0,y0) do recorte no original"""
    P = 0
    if ext is not None: rgb, mask, P = extend(rgb, mask, ext)
    ys, xs = np.where(mask); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    c = rgb[y0:y1, x0:x1].astype(np.float32); a = mask[y0:y1, x0:x1].astype(np.float32)
    w, h = max(1, round((x1 - x0) * fx)), max(1, round((y1 - y0) * fy))
    pm = cv2.resize(c * a[..., None], (w, h), interpolation=cv2.INTER_AREA); al = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    rgb2 = np.where(al[..., None] > .02, pm / np.maximum(al[..., None], .02), 0).clip(0, 255).astype(np.uint8)
    cv2.imwrite(OUT + name + '.png', cv2.cvtColor(np.dstack([rgb2, (al * 255).astype(np.uint8)]), cv2.COLOR_RGBA2BGRA))
    return dict(x0=int(x0) - P, y0=int(y0) - P, w=w, h=h, fx=fx, fy=fy)
J = {'S': S}
# ---------------- painel (base) ----------------
im = L('d872c2b8'); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
white = im.min(2) > 222; lab, n = ndi.label(white); sz = ndi.sum(white, lab, range(1, n + 1))
glass = np.isin(lab, [i + 1 for i in range(n) if sz[i] > 20000]); glass = ndi.binary_dilation(glass, iterations=2)
R, G, B = [im[..., i].astype(int) for i in range(3)]
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); sat, val = hsv[..., 1], hsv[..., 2]
HX, HY, RA, RB = 920, 892, 370, 352                      # centro e semi-eixos do aro do volante no painel
GAUGES = [(805, 745), (1032, 745)]
rem = np.zeros((H, W), bool)
for gx, gy in GAUGES:                                    # ponteiros pintados no painel (os ponteiros vivos sao desenhados pelo jogo)
    rem |= (((xx - gx) ** 2 + (yy - gy) ** 2) < 88 ** 2) & (R - B > 40) & (R > 90)
rem = ndi.binary_dilation(rem, iterations=3)
ng = np.ones((H, W), bool)
for gx, gy in GAUGES: ng &= ((xx - gx) ** 2 + (yy - gy) ** 2) > 112 ** 2
inr = ((xx - HX) / (RA - 70)) ** 2 + ((yy - HY) / (RB - 70)) ** 2 < 1
boxes = ((xx > 600) & (xx < 850) & (yy > 815) & (yy < 945)) | ((xx > 1000) & (xx < 1250) & (yy > 815) & (yy < 945)) | ((xx > 880) & (xx < 990) & (yy > 985) & (yy < 1240))
# raios e cubo do volante pintados no painel: a mesma arte do volante dele (4e8d0108) registrada sobre o aro -> mascara exata
_w4 = L('4e8d0108'); _m4 = bgmask(_w4)
_sx, _sy = (2 * RA) / 1094., (2 * RB) / 1108.
_Mw = np.float32([[_sx, 0, HX - 800 * _sx], [0, _sy, HY - 920 * _sy]])
_reg = cv2.warpAffine(_m4.astype(np.uint8) * 255, _Mw, (W, H), flags=cv2.INTER_LINEAR) > 127
spk = ndi.binary_dilation(_reg & inr, iterations=11)
spk |= ndi.binary_dilation((sat < 85) & (val > 80) & ng & inr & (((xx - HX) ** 2 + (yy - HY) ** 2) < 330 ** 2), iterations=6)
spk |= (((xx - HX) ** 2 + (yy - HY) ** 2) < 100 ** 2)
spk |= ((xx > 880) & (xx < 990) & (yy > 1120) & (yy < 1262))
# painel SEM volante (e39760e8, enviado depois): quase o mesmo enquadramento -> registra e usa os pixels REAIS atras do volante
_N = L('e39760e8'); _g1 = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); _g2 = cv2.cvtColor(_N, cv2.COLOR_RGB2GRAY)
_o = cv2.ORB_create(6000); _k1, _d1 = _o.detectAndCompute(_g1, None); _k2, _d2 = _o.detectAndCompute(_g2, None)
_mm = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(_d2, _d1), key=lambda m_: m_.distance)[:600]
_AF, _ = cv2.estimateAffinePartial2D(np.float32([_k2[m_.queryIdx].pt for m_ in _mm]), np.float32([_k1[m_.trainIdx].pt for m_ in _mm]), ransacReprojThreshold=3)
Nreg = cv2.warpAffine(_N, _AF, (W, H), flags=cv2.INTER_LINEAR)
_R, _G, _B = [Nreg[..., i].astype(int) for i in range(3)]
nhand = ((_R - _B > 45) & (_B < 150) & (_R > 110)) | ((_R > 150) & (_G > 100) & (_B > 80) & (_R - _B > 30))      # luvas e pele
nhand = ndi.binary_dilation(ndi.binary_opening(nhand, iterations=2), iterations=10) & (yy > 700)
nhand |= (yy > 1000)                                                       # pes/pedais baixos continuam tratados a parte
usable = spk & ~nhand & ~glass
need = rem.copy(); rem = spk.copy()
base = im.copy()
cv2.inpaint  # (so spokes/needles: Telea)
base = cv2.inpaint(base, (ndi.binary_dilation(need, iterations=1) & ~glass).astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA)   # ponteiros pintados
_a = ndi.gaussian_filter(usable.astype(np.float32), 1.0)[..., None]
base = (base * (1 - _a) + Nreg * _a).astype(np.uint8)
_msk = (ndi.binary_dilation(rem & ~usable, iterations=1) & ~glass & ~ndi.binary_erosion(usable, iterations=2))
_src = base.copy()
for gx, gy in GAUGES:                                    # o aro prateado dos mostradores nao pode "vazar" para o preenchimento
    _src[((xx - gx) ** 2 + (yy - gy) ** 2) < 118 ** 2] = (122, 78, 44)
_ip = cv2.inpaint(_src, _msk.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
_low = _msk & (yy > 862)
_dark = np.array([24, 26, 32], np.float32)
_grain = (1 + .07 * np.sin(yy * .9 + (xx * .013)) + .05 * np.sin(yy * 2.3 + 1.7))[..., None]
_ip = np.where(_low[..., None], 0.35 * _ip + 0.65 * _dark, _ip * _grain).clip(0, 255).astype(np.uint8)
base = np.where(_msk[..., None], _ip, base).astype(np.uint8)
# pes e pedais pintados no painel: pintados com o piso escuro (os novos pes e pedais sao desenhados por cima, moveis)
fl = np.zeros((H, W), bool)
bro = (R > G) & (G > B) & (R - B > 22) & (val > 40)
for x0, x1 in [(625, 790), (1050, 1215)]: fl |= bro & (xx > x0) & (xx < x1) & (yy > 1005)
fl = ndi.binary_dilation(fl, iterations=8)
pr = ((xx > 765) & (xx < 880) & (yy > 1030) & (yy < 1165)) | ((xx > 960) & (xx < 1075) & (yy > 1030) & (yy < 1165))
fl |= ((xx > 772) & (xx < 868) & (yy > 1074) & (yy < 1152)) | ((xx > 975) & (xx < 1053) & (yy > 1074) & (yy < 1152))
fl &= ~glass
rng = np.random.RandomState(3); nz = rng.randint(-3, 4, (H, W, 1))
fill = np.clip(np.array([22, 24, 29]) + nz, 0, 255).astype(np.uint8)
fl_s = ndi.gaussian_filter(fl.astype(float), 1.2)[..., None]
base = (base * (1 - fl_s) + fill * fl_s).astype(np.uint8)
alpha = np.where(glass, 0, 255).astype(np.uint8)
mir = np.isin(lab, [i + 1 for i in range(n) if 20000 < sz[i] < 30000]); ys, xs = np.where(mir)
J['mirror'] = [round(xs.min() * S, 1), round(ys.min() * S, 1), round((xs.max() - xs.min()) * S, 1), round((ys.max() - ys.min()) * S, 1)]
rgba = np.dstack([base, alpha]); bw, bh = round(W * S), round(H * S)
pm = cv2.resize((rgba[..., :3].astype(np.float32) * (alpha[..., None] / 255.)), (bw, bh), interpolation=cv2.INTER_AREA)
al = cv2.resize(alpha.astype(np.float32) / 255., (bw, bh), interpolation=cv2.INTER_AREA)
b2 = np.where(al[..., None] > .02, pm / np.maximum(al[..., None], .02), 0).clip(0, 255).astype(np.uint8)
cv2.imwrite(OUT + 'base.png', cv2.cvtColor(np.dstack([b2, (al * 255).astype(np.uint8)]), cv2.COLOR_RGBA2BGRA))
J['base'] = [bw, bh]; J['hub'] = [HX * S, HY * S]; J['ring'] = [RA * S, RB * S]
big = np.isin(lab, [i + 1 for i in range(n) if sz[i] > 400000]).astype(np.uint8)
cnt = max(cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
J['glass'] = [[round(float(p[0][0]) * S, 1), round(float(p[0][1]) * S, 1)] for p in cv2.approxPolyDP(cnt, 8, True)]
J['heat'] = [[406 * S, 771 * S], [466 * S, 771 * S], [525 * S, 771 * S]]; J['radio'] = [455 * S, 837 * S]
J['lamps'] = {'L': [670 * S, 745 * S], 'R': [1168 * S, 742 * S], 'red': [672 * S, 800 * S]}
J['gauge'] = [[(805 + 5) * S, 747 * S, 92 * S], [(1032 + 5) * S, 747 * S, 92 * S]]
# ---------------- volante (4e8d0108) ----------------
w4 = L('4e8d0108'); m4 = bgmask(w4)
sx, sy = (2 * RA * 1.012) / 1094., (2 * RB * 1.012) / 1108.      # um pouco maior que o aro do painel: cobre o aro pintado
inf = save('wheel', w4, m4, sx * S, sx * S)                       # o achatamento vertical (perspectiva) e aplicado em tempo real
J['wheel'] = dict(w=inf['w'], h=inf['h'], cx=(800 - inf['x0']) * sx * S, cy=(920 - inf['y0']) * sx * S, k=sy / sx)
# ---------------- maos no volante (e267795d = volante 4e8d0108 x1,10 + luvas) ----------------
w3 = L('e267795d'); s3 = 1.1; ox, oy = 579 - 600 * s3, 622 - 700 * s3
M = np.float32([[s3, 0, ox], [0, s3, oy]]); reg = cv2.warpAffine(w4, M, (1600, 1600), flags=cv2.INTER_AREA, borderValue=(255, 255, 255))
d = np.abs(w3.astype(int) - reg.astype(int)).max(2); m = ndi.binary_opening(d > 60, iterations=2)
lab3, n3 = ndi.label(m); sz3 = ndi.sum(m, lab3, range(1, n3 + 1))
comps = sorted([(int(sz3[i]), i + 1) for i in range(n3) if sz3[i] > 3000], reverse=True)
cs = {c: ndi.center_of_mass(lab3 == c) for _, c in comps}
big = [c for _, c in comps[:2]]; fing = [c for _, c in comps[2:4]]
def m3(c): return ndi.binary_fill_holes(ndi.binary_closing(lab3 == c, iterations=4))
mp = {}
for role, grp in (('palm', big), ('fing', fing)):
    for c in grp: mp[(role, 'L' if cs[c][1] < 800 else 'R')] = m3(c)
k3x, k3y = sx / s3 * S, sy / s3 * S                      # px do quadro e267795d -> px finais (mesma escala do aro)
def to_final(x3, y3): return ((x3 - ox) / s3 - 800) * sx * S + HX * S, ((y3 - oy) / s3 - 920) * sy * S + HY * S
J['grip'] = {}
for (role, side), mk in mp.items():
    inf = save(f'{role}{side}', w3, mk, k3x, k3y, ext=(0, 1) if role == 'palm' else None)
    fx0, fy0 = to_final(inf['x0'], inf['y0']); inf.update(X=fx0, Y=fy0)
    if role == 'palm':
        Rr, Gg, Bb = [w3[..., i].astype(int) for i in range(3)]; g = mk & (Rr - Bb > 70) & (Bb < 105) & (Gg < 150); gy3, gx3 = [v.mean() for v in np.where(g)]
        inf.update(gx=(gx3 - inf['x0']) * k3x, gy=(gy3 - inf['y0']) * k3y)
        bm = mk[-12:, :]; bx = np.where(bm.any(0))[0]; inf.update(tx=(bx.mean() - inf['x0']) * k3x, ty=(1599 - inf['y0']) * k3y)
    J['grip'][role + side] = inf
# ---------------- membros avulsos (punhos, mao aberta, indicador) ----------------
KH = 0.615 * 0.72 * S                                           # luvas avulsas na mesma escala das luvas no volante
def limbs(name, mask, tag, fx=KH):
    lab_, n_ = ndi.label(mask); out = {}
    for i in range(1, n_ + 1):
        mk = lab_ == i
        if mk.sum() < 5000: continue
        cx = ndi.center_of_mass(mk)[1]; side = 'L' if cx < 800 else 'R'
        out[side] = mk
    return out
def glove_c(rgb, mk):                                    # centro da luva (pixels marrom/couro, sem pele)
    Rr, Gg, Bb = [rgb[..., i].astype(int) for i in range(3)]
    g = mk & (Rr - Bb > 70) & (Bb < 105) & (Gg < 150)
    return ndi.center_of_mass(g)[::-1]
def border_c(mk):
    e = np.zeros_like(mk); e[:, :4] = e[:, -4:] = e[-4:, :] = True; e[:4, :] = True
    ys, xs = np.where(mk & e); return (xs.mean(), ys.mean())
for nm, key in (('f68ef4a2', 'pa'), ('d1760c46', 'pb'), ('5a794b9f', 'op')):
    rgb = L(nm); mk = bgmask(rgb); ls = limbs(nm, mk, key)
    for side, mm in ls.items():
        gx, gy = glove_c(rgb, mm); tx, ty = border_c(mm); dv = np.array([tx - gx, ty - gy]); dv = dv / np.hypot(*dv)
        inf = save(f'{key}{side}', rgb, mm, KH, KH, ext=tuple(dv))
        inf.update(gx=(gx - inf['x0']) * KH, gy=(gy - inf['y0']) * KH, tx=(tx - inf['x0']) * KH, ty=(ty - inf['y0']) * KH)
        J[key + side] = inf
pt = L('653def8c'); mk = bgmask(pt); inf = save('point', pt, mk, KH * 1.0, KH * 1.0, ext=(0, 1)); ys, xs = np.where(mk)
tip = (xs[ys.argmin()], ys.min()); tx, ty = border_c(mk)
inf.update(px=(tip[0] - inf['x0']) * KH, py=(tip[1] - inf['y0']) * KH, tx=(tx - inf['x0']) * KH, ty=(ty - inf['y0']) * KH); J['point'] = inf
# ---------------- cambio, pedais, pes ----------------
kn = L('dfb5ca0d'); mk = bgmask(kn); KS = 0.30 * S
inf = save('knob', kn, mk, KS, KS); inf.update(bx=(735 - inf['x0']) * KS, by=(1400 - inf['y0']) * KS, kx=(840 - inf['x0']) * KS, ky=(500 - inf['y0']) * KS); J['knob'] = inf
pd_ = L('c61e9528'); mk = bgmask(pd_); lp, np_ = ndi.label(mk); PS = 0.26 * S
order = sorted(range(1, np_ + 1), key=lambda i: ndi.center_of_mass(lp == i)[1])
for nm, i in zip(('pacc', 'pclu', 'pbrk'), [o for o in order if (lp == o).sum() > 20000][:3]):
    inf = save(nm, pd_, lp == i, PS, PS); J[nm] = inf
ft = L('3da8fc30'); fh, fw = ft.shape[:2]; yy5, xx5 = np.mgrid[0:fh, 0:fw]
R5, G5, B5 = [ft[..., i].astype(int) for i in range(3)]
brown = (R5 - B5 > 16) & (R5 >= G5) & (G5 >= B5 - 2) & (np.maximum.reduce([R5, G5, B5]) > 40)
brown = ndi.binary_closing(brown, iterations=6); lb, nb = ndi.label(brown); szb = ndi.sum(brown, lb, range(1, nb + 1))
sh = {}
for i in np.argsort(-szb)[:6]:
    cx = ndi.center_of_mass(lb == i + 1)[1]
    if szb[i] > 20000 and cx > 400 and cx < 1600: sh.setdefault('L' if cx < 960 else 'R', lb == i + 1)
FS = 0.40 * S
for side, mk in sh.items():
    mk = ndi.binary_dilation(ndi.binary_fill_holes(ndi.binary_closing(mk, iterations=8)), iterations=3); mk[720:] = False
    inf = save('shoe' + side, ft, mk, FS, FS); J['shoe' + side] = inf
json.dump(J, open(OUT + 'cockpit2.json', 'w'), indent=1)
print('ok', {k: (v if not isinstance(v, dict) else {a: round(b, 1) if isinstance(b, float) else b for a, b in v.items()}) for k, v in J.items() if k != 'grip'})
