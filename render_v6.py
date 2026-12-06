#!/usr/bin/env python3
"""Shines: a code-made film after Mariko Mori.  v5
v6: v5 plus a brief local flare on the pillar (66.5-70.5s).
Lights on a dark sea follow one rule (the swarmalator rule: each light moves and pulses;
lights in step attract, any two repel up close, and they pull each other's pulse).
Four numbers of that rule change over the film. Everything else is read off the lights:
the waves on the sea are their pulses spreading, the sheen is thin-film colour of those waves,
the music is each light's own tempo as a pitch. Every frame is a pure function of time.
usage:
  render.py stats
  render.py still T W H out.png
  render.py sheet W H out.png t1 t2 ...      (COLS env sets columns)
  render.py video START END W H out.mp4
  render.py audio out.wav
"""
import numpy as np, sys, os, math, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 2 * math.pi
FPS = 30
DUR = 75.0
N = 24
SEED = 11
OMEGA = TAU * 0.42          # the shared pulse once they agree: one breath every 2.4 s
SDT = 1 / 120.0
S = 2.6                     # world units per sim unit
CZ = 17.0                   # where the swarm sits on the sea
CH = 2.4                    # camera height
HL = 0.4                    # lights float this high over the water
KW = TAU / 1.1              # wavenumber of the ripples
MW = 3.0                    # ripples per pulse

def smooth(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)
def ramp(t, a, b): return smooth((np.asarray(t, dtype=float) - a) / (b - a))

def rule(t):
    """the only things that change: the numbers of one rule"""
    J = 1.0 * ramp(t, 22, 32)            # lights in step attract more: they sort themselves by phase
    K = 1.6 * ramp(t, 42, 48)            # they pull each other into step
    A = 1.0 + 4.0 * ramp(t, 51, 57)      # plain attraction: they gather
    spread = 1.0 - ramp(t, 14, 24)       # each light's own tempo, cooling toward one
    pace = 0.35 + 0.95 * ramp(t, 6, 20)  # how fast they move
    return J, K, A, spread, pace

def simulate():
    rng = np.random.default_rng(SEED)
    ang = rng.uniform(0, TAU, N); rad = 2.4 * np.sqrt(rng.uniform(0.04, 1, N))
    x = np.stack([rad * np.cos(ang), rad * np.sin(ang)], 1)
    th = rng.uniform(0, TAU, N)
    sig = rng.normal(0, 0.22 * OMEGA, N)
    steps = int(DUR / SDT) + 4
    X = np.zeros((steps, N, 2)); TH = np.zeros((steps, N)); WW = np.zeros((steps, N))
    B = 1.0; eye = np.eye(N, dtype=bool)
    for s in range(steps):
        t = s * SDT
        J, K, A, spread, pace = rule(t)
        d = x[None, :, :] - x[:, None, :]
        r = np.sqrt((d ** 2).sum(-1)); r[eye] = 1.0; r = np.maximum(r, 0.05)
        dth = th[None, :] - th[:, None]
        att = (A + J * np.cos(dth)) / r - B / r ** 2; att[eye] = 0
        v = (d * att[:, :, None]).sum(1) / N
        cp = np.sin(dth) / r; cp[eye] = 0
        w = OMEGA + spread * sig + K * cp.sum(1) / N
        X[s] = x; TH[s] = th; WW[s] = w
        x = x + SDT * pace * v
        th = th + SDT * w
    return X, TH, WW

_SIM = None
def sim():
    global _SIM
    if _SIM is None:
        p = os.path.join(HERE, 'sim.npz')
        if os.path.exists(p):
            z = np.load(p); _SIM = (z['X'], z['TH'], z['WW'])
        else:
            _SIM = simulate(); np.savez(p, X=_SIM[0], TH=_SIM[1], WW=_SIM[2])
    return _SIM

rng0 = np.random.default_rng(SEED + 1)
TAPP = np.sort(rng0.uniform(1.5, 15.0, N))[rng0.permutation(N)]

def cam_z(t): return 6.5 * smooth(t / DUR)
def parting(t): return ramp(t, 61, 74) ** 1.4
def soft(t): return float(ramp(t, 55, 60))
FL_A = float(os.environ.get('FL_A', 0.32)); FL_H = float(os.environ.get('FL_H', 1.2)); FL_R = float(os.environ.get('FL_R', 0.35)); FL_W = float(os.environ.get('FL_W', 2.4))
def flare(t):
    """v6: a brief swell of the pillar's own light: up from 66.5s, peak 68.5s, back by 70.5s"""
    return float(ramp(t, 66.5, 68.5) * (1 - ramp(t, 68.5, 70.5)))

def pillar_spot():
    X, TH, WW = sim()
    s = int(round(57.0 / SDT)); c = X[s].mean(0)
    return S * c[0], CZ + S * c[1]

def film(d):
    lam = np.array([0.62, 0.53, 0.46], np.float32)
    return 0.5 - 0.5 * np.cos(4 * np.pi * 1.33 * d[..., None] / lam)

TOP = np.array([0.004, 0.008, 0.035], np.float32)
HOR = np.array([0.17, 0.12, 0.26], np.float32)
DEEP = np.array([0.003, 0.012, 0.045], np.float32)
PINK = np.array([1.0, 0.80, 0.90], np.float32)
CYAN = np.array([0.55, 0.90, 1.0], np.float32)
PEARL = np.array([1.0, 0.95, 0.97], np.float32)
LAV = np.array([0.78, 0.66, 1.0], np.float32)
GLOW_A = float(os.environ.get('GLOW_A', 0.22)); GLOW_B = float(os.environ.get('GLOW_B', 0.14)); VB = float(os.environ.get('VB', 0.45)); GF = float(os.environ.get('GF', 1.0)); WG = float(os.environ.get('WG', 0.35)); FR = float(os.environ.get('FR', 0.03))

def sky_at(up, Xs, W, H, t, op):
    e = np.clip(up / (0.37 * H), 0, 2)
    k = np.exp(-e * 3.2)[..., None]
    col = TOP + (HOR - TOP) * k
    col = col + np.exp(-up / (0.025 * H))[..., None] * np.array([0.05, 0.12, 0.15], np.float32)
    gl = (np.exp(-((Xs - W / 2) / (0.45 * W)) ** 2) * np.exp(-up / (0.10 * H)))[..., None]
    col = col + gl * np.array([0.30, 0.16, 0.22], np.float32) * (0.35 + 0.5 * op)
    return col * (0.8 + 0.3 * op)

_G = {}
_PL = {}
def grid(W, H):
    if (W, H) not in _G:
        Y, Xs = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
        _G[(W, H)] = (Y, Xs)
    return _G[(W, H)]

def state(t):
    X, TH, WW = sim()
    s = min(int(round(t / SDT)), len(X) - 1)
    P = X[s]; th = TH[s]
    px = S * P[:, 0]; pz = CZ + S * P[:, 1]
    app = smooth((t - TAPP) / 2.5)
    return px, pz, th, app

def frame(t, W, H):
    px, pz, th, app = state(t)
    Y, Xs = grid(W, H)
    f = 1.15 * H; yh = 0.37 * H
    cz = cam_z(t)
    op = float(ramp(t, 55, 73))
    g = 0.11 * H * parting(t)
    fade = 1 - float(ramp(t, 57, 62))
    pulse = 0.5 + 0.5 * np.cos(th)
    bright = app * fade * (0.15 + 0.85 * pulse ** 2)
    psi = math.atan2(np.sin(th).mean(), np.cos(th).mean())
    img = np.zeros((H, W, 3), np.float32)

    # sky, pushed up by the parting
    ys = min(H, int(math.ceil(yh - g + 2)))
    if ys > 0:
        up = np.maximum((yh - g) - Y[:ys], 0)
        wsky = np.clip((yh - g) - Y[:ys] + 0.5, 0, 1)[..., None]
        img[:ys] += wsky * sky_at(up, Xs[:ys], W, H, t, op)

    # sea, pushed down by the parting
    ye = max(0, int(math.floor(yh + g - 2)))
    Ys = Y[ye:]; Xr = Xs[ye:]
    dy = np.maximum(Ys - (yh + g), 0.02)
    z = CH * f / dy
    xw = (Xr - W / 2) * z / f; zw = z + cz
    h = np.zeros_like(z); near = np.zeros_like(z)
    live = z < 90
    for i in range(N):
        if app[i] <= 0: continue
        r = np.hypot(xw - px[i], zw - pz[i])
        h += app[i] * np.cos(KW * r - MW * th[i]) / (1 + 0.35 * r)
        near += app[i] * np.exp(-0.45 * r)
    fp = z * z / (f * CH)
    damp = np.exp(-(KW * fp * 0.8) ** 2) * live
    calm = 1 - 0.65 * float(ramp(t, 56, 68))
    hn = np.tanh(0.8 * h * damp) * calm
    sv = soft(t)
    if sv > 0:
        qx0, qz0 = pillar_spot()
        rp0 = np.hypot(xw - qx0, zw - qz0)
        fall = np.exp(-rp0 / 7.0)
        hs = 0.55 * np.tanh(0.45 * h * damp) * calm * (0.35 + 0.65 * fall)
        hn = hn * (1 - sv) + hs * sv
    sa = dy / np.sqrt(dy * dy + f * f)
    R = (0.02 + 0.98 * (1 - sa) ** 5)[..., None]
    refl = sky_at(np.maximum(dy * (1 + 0.07 * hn), 0), Xr, W, H, t, op)
    sea = DEEP * (1 - R) + R * refl * 0.85
    amb = 0.25 + float(bright.mean()) + 1.2 * op
    sh = (0.10 + 0.25 * float(ramp(t, 20, 50))) * amb
    pearl = 0.35 * film(0.40 + 0.10 * hn) + 0.65 * (PEARL * 0.5 + PINK * 0.3 + CYAN * 0.2)
    sea = sea + (sh * (0.10 + 0.30 * hn * hn + 0.12 * hn) * np.clip(near, 0, 1.2))[..., None] * pearl * 0.30
    # light from the opening, glittering on the water
    if op > 0:
        sp = np.exp(-(Ys - (yh + g)) / (0.10 * H)) * (1 + 1.2 * hn) * (1 - np.exp(-(Ys - (yh + g)) / (0.025 * H)))  # v5: eases in from the water's edge instead of peaking on it
        sea = sea + (0.45 * op * sp * np.exp(-((Xr - W / 2) / (0.7 * W)) ** 2))[..., None] * PEARL
    wsea = np.clip(Ys - (yh + g) + 0.5, 0, 1)[..., None]
    img[ye:] += wsea * sea
    HNfull = np.zeros((H, W), np.float32); HNfull[ye:] = hn

    # the band of light between the parted halves
    q = np.abs(Y[:, :1] - yh)
    wband = np.clip(1 - np.clip((yh - g) - Y[:, :1] + 0.5, 0, 1) - np.clip(Y[:, :1] - (yh + g) + 0.5, 0, 1), 0, 1)
    xprof = (0.75 + 0.25 * np.exp(-((Xs[:1] - W / 2) / (0.6 * W)) ** 2))
    if g > 0.5:
        # v5: the gap holds the horizon's own colour, and the light is a soft lavender glow, not a flat white bar
        hc = sky_at(np.zeros((1, 1), np.float32), np.full((1, 1), W / 2, np.float32), W, H, t, op)[0, 0]
        img += (wband[..., None] * hc * GF) * xprof[..., None]
        wg = WG * g + 0.012 * H
        amp = float(smooth(g / (0.03 * H)))
        core = GLOW_A * np.exp(-(q / wg) ** 2) + GLOW_B * np.exp(-(q / (2.5 * g + 0.03 * H)) ** 2)
        cc = PEARL * 0.40 + PINK * 0.35 + LAV * 0.25
        fr = film(0.30 + 0.5 * np.clip(q[:, 0] / wg, 0, 1))[:, None, :] * np.exp(-((q - g) / (0.9 * wg)) ** 2)[..., None] * FR
        img += amp * (core[..., None] * cc + fr) * xprof[..., None]
    hair = 2.2 * float(ramp(t, 54, 62)) * np.exp(-q / (0.004 * H)) * (1 - min(g / 4, 1))
    sv = soft(t)
    hair = hair * (1 - 0.6 * sv)
    img += (hair * xprof)[..., None] * PEARL
    if sv > 0:
        haze = sv * (0.28 * np.exp(-q / (0.020 * H)) + 0.10 * np.exp(-q / (0.08 * H))) * (1 - 0.7 * min(g / (0.05 * H), 1))
        img += (haze * xprof)[..., None] * (PEARL * 0.6 + PINK * 0.25 + CYAN * 0.15)

    # the lights and their reflections
    for i in range(N):
        zr = pz[i] - cz
        if bright[i] <= 1e-3 or zr < 0.6: continue
        sx = W / 2 + px[i] * f / zr
        sy = yh + (CH - HL) * f / zr + g
        ry = yh + (CH + HL) * f / zr + g
        rp = max(0.10 * f / zr, 0.7)
        c = PINK + (CYAN - PINK) * (0.5 + 0.5 * math.sin(th[i]))
        b = int(10 * rp) + 3
        x0, x1 = max(0, int(sx) - b), min(W, int(sx) + b)
        y0, y1 = max(0, int(sy) - b), min(H, int(sy) + b)
        if x1 > x0 and y1 > y0:
            d2 = (Xs[y0:y1, x0:x1] - sx) ** 2 + (Y[y0:y1, x0:x1] - sy) ** 2
            v = 2.6 * np.exp(-d2 / (rp * rp)) + 0.35 * np.exp(-d2 / (9 * rp * rp))
            img[y0:y1, x0:x1] += (bright[i] * v)[..., None] * c
        bx = int(6 * rp) + 3; by = int(16 * rp) + 3
        x0, x1 = max(0, int(sx) - bx), min(W, int(sx) + bx)
        y0, y1 = max(0, int(ry) - by // 3), min(H, int(ry) + by)
        if x1 > x0 and y1 > y0:
            dx = 3 * rp * HNfull[y0:y1, x0:x1]
            v = np.exp(-((Xs[y0:y1, x0:x1] - sx - dx) / (1.4 * rp)) ** 2) * np.exp(-((Y[y0:y1, x0:x1] - ry) / (6 * rp)) ** 2)
            img[y0:y1, x0:x1] += (0.55 * bright[i] * v * (Y[y0:y1, x0:x1] > yh + g))[..., None] * c

    # the pillar, rising where they gathered
    if t > 54.5:
        qx, qz = pillar_spot()
        zr = qz - cz
        hp = 3.4 * float(ramp(t, 55.5, 63))
        ip = (0.35 + 0.65 * float(ramp(t, 55.5, 60))) * (0.85 + 0.15 * math.cos(psi))
        if hp > 0.01 and zr > 1:
            cx = W / 2 + qx * f / zr
            base = yh + CH * f / zr + g
            top = yh + (CH - hp) * f / zr + g
            hw = 0.38 * f / zr
            x0, x1 = max(0, int(cx - 4 * hw)), min(W, int(cx + 4 * hw) + 1)
            y0, y1 = max(0, int(top - 3 * hw)), min(H, int(base + (base - top) * 1.2) + 2)
            if soft(t) > 0: x0, x1, y0, y1 = 0, W, 0, H
            Yp = Y[y0:y1, x0:x1]; Xp = Xs[y0:y1, x0:x1]
            u = (Xp - cx) / hw
            ht = max(base - top, 1.0)
            v = (Yp - top) / ht
            sv = soft(t)
            edge = smooth((1.0 + 0.25 * sv - np.abs(u)) / (0.25 + 0.6 * sv))
            capv = smooth((Yp - top) / (0.35 * hw + 1))
            dis = smooth((base - Yp) / (0.30 * ht * sv + 1e-3)) if sv > 0 else 1.0
            a = edge * capv * (Yp <= base) * dis
            irid = film(0.42 + 0.08 * np.sin(v * 9 - t * 0.5) + 0.04 * u)
            emit = (0.35 + 0.65 * np.exp(-u * u * 1.5)) * (0.55 + 0.45 * v) * (0.85 + 0.15 * np.sin(v * 40 + 0.0 * t) ** 2)
            col = PINK * 0.6 + PEARL * 0.4
            col = col * (0.7 + 0.3 * irid)
            P = (a * emit * ip)[..., None] * col * 1.1
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - 0.55 * a[..., None]) + P * (1 - 0.15 * sv)
            if sv > 0:
                GL = np.zeros_like(img); GL[y0:y1, x0:x1] = P
                xb0, xb1 = max(0, int(cx - 10 * hw)), min(W, int(cx + 10 * hw) + 1)
                yb0, yb1 = max(0, int(base - 0.6 * ht)), min(H, int(base + 0.6 * ht) + 1)
                Yq = Y[yb0:yb1, xb0:xb1]; Xq = Xs[yb0:yb1, xb0:xb1]
                mist = np.exp(-((Xq - cx) / (2.6 * hw)) ** 2) * np.exp(-((Yq - base) / (0.16 * ht + 1)) ** 2)
                GL[yb0:yb1, xb0:xb1] += (0.5 * ip * mist)[..., None] * (PEARL * 0.6 + PINK * 0.4)
                _PL['layer'] = GL; _PL['sg'] = max(0.5, 0.6 * hw); _PL['sv'] = sv
            # v5: no hole with a hard edge at |u|=1, and it fades out into the base like the pillar does (the old one cut off flat there)
            halo = np.exp(-np.clip(np.abs(u) - 1, 0, None) * 1.2) * smooth(np.abs(u)) * capv * dis * (Yp <= base)
            img[y0:y1, x0:x1] += (0.18 * ip * (1 + FL_H * flare(t)) * halo)[..., None] * col
            fl = flare(t)
            if fl > 0:
                # v6: a local flare, a soft bloom around the pillar's body only; it fades into the base like the pillar, so the horizon is not lit
                mid = top + 0.45 * ht
                bloom = np.exp(-(u / FL_W) ** 2) * np.exp(-((Yp - mid) / (0.75 * ht)) ** 2) * dis * smooth((base - Yp) / (0.15 * ht + 1)) * smooth((Yp - top + 0.25 * ht) / (0.35 * ht + 1))  # pass 2: kept off the sky above the pillar's top
                img[y0:y1, x0:x1] += (FL_A * fl * ip * bloom)[..., None] * (PEARL * 0.5 + PINK * 0.3 + LAV * 0.2)
            # reflection, broken by the ripples
            hrf = HNfull[y0:y1, x0:x1]
            ur = (Xp - cx - 0.6 * hw * hrf) / (1.3 * hw)
            vr = (Yp - base) / ht
            ar = smooth((1 - np.abs(ur)) / 0.4) * np.clip(1 - vr, 0, 1) ** 1.5 * (Yp > base) * (vr < 1)
            if sv > 0:
                ars = np.exp(-2.2 * ur * ur) * np.clip(1 - vr, 0, 1) ** 1.5 * smooth((Yp - base) / (0.12 * ht + 1))
                ar = ar * (1 - sv) + ars * sv
            img[y0:y1, x0:x1] += (0.5 * ip * (1 + FL_R * flare(t - 0.8)) * ar * (0.7 + 0.3 * hrf))[..., None] * col  # v6: the reflection answers the flare a beat later, so the eye goes back down to it
    if _PL.get('layer') is not None:
        from scipy.ndimage import gaussian_filter, zoom
        GL = _PL.pop('layer'); sg = _PL['sg']; svp = _PL['sv']
        k = 4 if H >= 720 else 2
        sm = GL[::k, ::k]
        G1 = np.stack([gaussian_filter(sm[..., c], sg / k) for c in range(3)], -1)
        G2 = np.stack([gaussian_filter(sm[..., c], 2.5 * sg / k) for c in range(3)], -1)
        Gb = zoom(0.8 * G1 + 0.6 * G2, (H / sm.shape[0], W / sm.shape[1], 1), order=1)[:H, :W]
        img = img + svp * Gb + (GL - np.clip(GL, 0, 0)) * 0 
        # mist itself (unblurred part of layer minus pillar core) is soft already
    sv = soft(t)
    if sv > 0:
        from scipy.ndimage import gaussian_filter
        qx0, qz0 = pillar_spot()
        yb = yh + CH * f / max(qz0 - cz, 1) + g
        sg = 0.006 * H * sv
        B = np.stack([gaussian_filter(img[..., c], sg) for c in range(3)], -1)
        B2 = np.stack([gaussian_filter(img[..., c], 2.5 * sg) for c in range(3)], -1)
        qv = np.abs(Y[:, :1] - yh)
        wv = (sv * np.exp(-(qv / (1.8 * g + 0.05 * H)) ** 2))[..., None]
        from scipy.ndimage import gaussian_filter1d
        V = gaussian_filter1d(img, 0.018 * H + VB * g, axis=0)  # v5: the soften grows with the opening, so its edges never read as a hard band
        img = img * (1 - wv) + V * wv
        dd = np.abs(Y[:, :1] - yb) / (0.12 * H)
        w1 = np.clip(dd, 0, 1)[..., None]; w2 = np.clip(dd - 1, 0, 1)[..., None]
        img = img * (1 - w1) + (B * (1 - w2) + B2 * w2) * w1
    return img

def finish(img, t, W, H):
    from scipy.ndimage import gaussian_filter, zoom
    sv = soft(t)
    b = np.maximum(img - (0.55 - 0.08 * sv), 0)
    sm = b[::4, ::4]
    s1 = np.stack([gaussian_filter(sm[..., c], 2.0 * H / 1080 * 2 + 0.5) for c in range(3)], -1)
    s2 = np.stack([gaussian_filter(sm[..., c], 12.0 * H / 1080 * 2 + 1) for c in range(3)], -1)
    bl = 0.55 * s1 + 0.45 * s2
    bl = zoom(bl, (H / bl.shape[0], W / bl.shape[1], 1), order=1)[:H, :W]
    img = img + (0.8 + 0.25 * sv) * bl
    L = img.max(-1, keepdims=True) + 1e-6
    Lt = 1 - np.exp(-L * 1.25)
    out = img * (Lt / L)
    wmix = smooth((L - 1.4) / 3.0)
    out = out * (1 - wmix) + Lt * wmix
    out = np.clip(out, 0, 1) ** (1 / 2.2)
    rng = np.random.default_rng(int(t * 1000) + 7)
    out = out + rng.normal(0, 0.006, out.shape).astype(np.float32)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)

def render(t, W, H): return finish(frame(t, W, H), t, W, H)

def ffmpeg():
    for p in [os.path.expanduser('~/.local/bin/ffmpeg'), 'ffmpeg']:
        if os.path.exists(p) or p == 'ffmpeg': return p

def save_png(a, path):
    from PIL import Image; Image.fromarray(a).save(path)

def stats():
    X, TH, WW = sim()
    for t in range(0, 76, 3):
        s = min(int(t / SDT), len(X) - 1); P = X[s]; th = TH[s]
        c = P.mean(0); rr = np.hypot(*(P - c).T)
        R = abs(np.exp(1j * th).mean())
        ang = np.arctan2(*(P - c).T[::-1])
        pw = abs(np.exp(1j * (ang - th)).mean()); pw2 = abs(np.exp(1j * (ang + th)).mean())
        print(f"t={t:3d} sync={R:.2f} phasewave={max(pw,pw2):.2f} radius mean={rr.mean():.2f} min={rr.min():.2f} max={rr.max():.2f} centre=({c[0]:.2f},{c[1]:.2f})")

def audio(out):
    from scipy.io import wavfile
    from scipy.signal import fftconvolve, lfilter
    sr = 44100; n = int(DUR * sr)
    X, TH, WW = sim()
    ts = np.arange(n) / sr; st = np.arange(len(TH)) * SDT
    L = np.zeros(n); Rr = np.zeros(n)
    HN = [1, 2, 3, 4, 5, 6, 8, 10, 12, 3, 4, 5, 6, 8, 2, 3, 4, 6, 9, 10, 12, 15, 16, 5]
    F0 = 73.42
    fadev = 1 - 0.75 * ramp(ts, 58, 64)
    rng = np.random.default_rng(5)
    for i in range(N):
        w = np.interp(ts, st, WW[:, i]); th = np.interp(ts, st, TH[:, i])
        ratio = np.clip(w / OMEGA, 0.5, 2.0)
        fr = F0 * HN[i] * ratio ** 0.3
        ph = TAU * np.cumsum(fr) / sr
        voice = np.sin(ph) + 0.22 * np.sin(2 * ph + 0.3)
        app = smooth((ts - TAPP[i]) / 2.5)
        env = app * (0.12 + 0.88 * (0.5 + 0.5 * np.cos(th)) ** 2) * fadev
        a = 0.45 / math.sqrt(HN[i]) * voice * env
        pan = np.clip(np.interp(ts, st, X[:, i, 0]) / 2.2, -1, 1)
        L += a * np.sqrt(0.5 * (1 - pan)); Rr += a * np.sqrt(0.5 * (1 + pan))
        # a small bell the moment each light arrives
        fb = min(F0 * HN[i] * 4, 2600); tb = ts - TAPP[i]
        bell = np.where(tb > 0, np.sin(TAU * fb * tb) * np.exp(-np.maximum(tb, 0) / 1.4) * (1 - np.exp(-np.maximum(tb, 0) * 80)), 0) * 0.10
        L += bell * np.sqrt(0.5 * (1 - pan[0] if False else 1 - 0)) * 0.7; Rr += bell * 0.7
    # sea: soft noise that thins out as the lights agree
    sync = np.abs(np.exp(1j * TH).mean(1)); syn = np.interp(ts, st, sync)
    nz = lfilter([0.02], [1, -0.98], rng.normal(0, 1, (2, n)), axis=1)
    sea = nz * (0.20 * (0.35 + 0.65 * (1 - syn))) * smooth(ts / 4)
    L += sea[0]; Rr += sea[1]
    # pillar: a low tone breathing with the shared pulse
    psi = np.interp(ts, st, np.unwrap(np.angle(np.exp(1j * TH).mean(1))))
    pl = ramp(ts, 55, 62)
    drone = (np.sin(TAU * F0 / 2 * ts) + 0.5 * np.sin(TAU * F0 * ts) + 0.25 * np.sin(TAU * F0 * 1.5 * ts)) * pl * (0.75 + 0.25 * np.cos(psi)) * 0.20
    L += drone; Rr += drone
    # the opening: high partials of the same series, and air
    opn = ramp(ts, 61, 73)
    for k, hk in enumerate([16, 20, 24, 30, 32]):
        tone = np.sin(TAU * F0 * hk * ts + k) * (0.6 + 0.4 * np.sin(TAU * 0.13 * (k + 1) * ts)) * 0.035 * opn
        L += tone * (1 if k % 2 else 0.6); Rr += tone * (0.6 if k % 2 else 1)
    air = lfilter([1, -1], [1], rng.normal(0, 1, (2, n)), axis=1) * 0.010 * opn
    L += air[0]; Rr += air[1]
    m = np.stack([L, Rr])
    m *= smooth(ts / 2.0) * (1 - ramp(ts, 72.0, 75.0) * 0.85)
    irn = int(4.0 * sr); ti = np.arange(irn) / sr
    ir = rng.normal(0, 1, (2, irn)) * np.exp(-ti / 0.9)
    ir = lfilter([0.3], [1, -0.7], ir, axis=1); ir /= np.abs(ir).sum(1, keepdims=True) ** 0.5 * 12
    wet = np.stack([fftconvolve(m[c], ir[c])[:n] for c in range(2)])
    mix = 0.72 * m + 0.45 * wet
    mix = np.tanh(mix * 1.2) / 1.2
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
    wavfile.write(out, sr, (mix.T * 32767).astype(np.int16))
    print('AUDIO_DONE', out)

def video(a, b, W, H, out):
    p = subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    fa, fb = int(round(a * FPS)), int(round(b * FPS))
    for k in range(fa, fb):
        p.stdin.write(render(k / FPS, W, H).tobytes())
        if k % 30 == 0: print('frame', k, flush=True)
    p.stdin.close(); p.wait(); print('CHUNK_DONE', out)

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'stats': stats()
    elif m == 'still':
        save_png(render(float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])), sys.argv[5])
    elif m == 'sheet':
        W, H, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ts = [float(x) for x in sys.argv[5:]]; cols = int(os.environ.get('COLS', 3))
        rows = (len(ts) + cols - 1) // cols
        sheet = np.zeros((rows * (H + 4), cols * (W + 4), 3), np.uint8)
        for k, t in enumerate(ts):
            r, c = divmod(k, cols)
            sheet[r * (H + 4):r * (H + 4) + H, c * (W + 4):c * (W + 4) + W] = render(t, W, H)
        save_png(sheet, out)
    elif m == 'video': video(float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif m == 'audio': audio(sys.argv[2])
