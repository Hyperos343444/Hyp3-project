"""Stick-figure skeleton, pose library and drawing (pycairo)."""
import math
import cairo
from chars import CHARS, SKIN, LIMB, hexc

D = math.pi / 180

# base segment lengths (world units ~ cm)
THIGH, SHIN, TORSO, NECK, HEAD_R, UARM, FARM = 42, 42, 55, 5, 20, 30, 28

KEYS = ['lean', 'hipL', 'kneeL', 'hipR', 'kneeR', 'shL', 'elL', 'shR', 'elR', 'head', 'rot', 'lift']

def P(**kw):
    p = dict(lean=0, hipL=5, kneeL=3, hipR=-5, kneeR=3, shL=10, elL=15, shR=-8, elR=12,
             head=0, rot=0, lift=0)
    p.update(kw)
    return p

POSES = {
    'stand': P(),
    'stand2': P(hipL=3, hipR=-3, shL=-4, elL=10, shR=6, elR=14),
    'ready': P(lean=22, hipL=38, kneeL=55, hipR=18, kneeR=48, shL=45, elL=40, shR=58, elR=30, head=-18),
    'gk_ready': P(lean=18, hipL=30, kneeL=50, hipR=10, kneeR=42, shL=55, elL=20, shR=65, elR=15, head=-15),
    'tired': P(lean=50, hipL=28, kneeL=22, hipR=12, kneeR=16, shL=-38, elL=8, shR=-32, elR=4, head=-40),
    'crossed': P(shL=12, elL=88, shR=10, elR=84, head=-4),
    'hips': P(shL=-30, elL=95, shR=-28, elR=92),
    'point': P(shR=88, elR=4, shL=8, elL=12),
    'wave': P(shR=165, elR=20),
    'cheer': P(shL=165, elL=12, shR=172, elR=6, head=-12),
    'think': P(shR=35, elR=138, shL=25, elL=95, head=8),
    'sad': P(lean=10, head=28, shL=3, elL=6, shR=-2, elR=6),
    'head_hands': P(shL=150, elL=128, shR=158, elR=122, head=10),
    'shrug': P(shL=40, elL=-60, shR=45, elR=-55, head=-5),
    'cover': P(lean=30, hipL=40, kneeL=70, hipR=25, kneeR=65, shL=155, elL=140, shR=160, elR=135, head=30),
    'sit': P(lean=4, hipL=86, kneeL=90, hipR=80, kneeR=86, shL=38, elL=32, shR=32, elR=38),
    'sit_sad': P(lean=25, hipL=86, kneeL=90, hipR=80, kneeR=86, shL=55, elL=40, shR=50, elR=45, head=25),
    'sit_ground': P(lean=12, hipL=105, kneeL=145, hipR=100, kneeR=140, shL=48, elL=25, shR=52, elR=22),
    'sit_desk': P(lean=8, hipL=86, kneeL=90, hipR=80, kneeR=86, shL=62, elL=38, shR=70, elR=30),
    'hold_paper': P(shR=55, elR=60, shL=48, elL=65, head=12),
    'clipboard': P(shR=40, elR=80, shL=-6, elL=10, head=8),
    'whistle': P(shR=40, elR=140, head=-4),
    'fist': P(shR=60, elR=120, head=-6),
    'push': P(lean=12, shL=82, elL=6, shR=88, elR=4, hipL=18, hipR=-14),
    'look_up': P(head=-25),
    'lie': P(rot=-88, hipL=4, kneeL=6, hipR=-4, kneeR=4, shL=150, elL=10, shR=160, elR=8, head=-10),
    'dive_air': P(rot=-80, hipL=-10, kneeL=20, hipR=-20, kneeR=30, shL=175, elL=4, shR=178, elR=2, head=-10),
    'hold_ball': P(shL=60, elL=55, shR=65, elR=50, head=10),
    'bow': P(lean=40, head=10, shL=5, elL=5, shR=0, elR=5),
    'nod': P(head=14),
    'hold_box': P(shL=55, elL=50, shR=60, elR=45, head=8),
    'magnify': P(shR=70, elR=70, shL=10, elL=20, head=4, lean=8),
    'broom': P(shR=40, elR=40, shL=55, elL=30, lean=6),
    'cry': P(lean=12, shL=40, elL=135, shR=45, elR=130, head=22),
    'kneel': P(lean=10, hipL=12, kneeL=100, hipR=75, kneeR=78, shL=30, elL=20, shR=38, elR=15, head=24),
    'sit_ground_sad': P(lean=28, hipL=105, kneeL=145, hipR=100, kneeR=140, shL=55, elL=25, shR=58, elR=22, head=30),
    'shy': P(shL=20, elL=95, shR=25, elR=100, head=15),
}


def lerp(a, b, t):
    return a + (b - a) * t


def blend(p1, p2, t):
    return {k: lerp(p1.get(k, 0), p2.get(k, 0), t) for k in KEYS}


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def walk_pose(phase, speed=1.0):
    s = math.sin(phase)
    c = math.cos(phase)
    a = 24 * speed
    return P(lean=4 * speed, hipR=a * s, kneeR=8 + 26 * max(0, -c) * speed,
             hipL=-a * s, kneeL=8 + 26 * max(0, c) * speed,
             shR=-20 * s * speed, elR=18, shL=20 * s * speed, elL=18,
             lift=2.5 * abs(c))


def run_pose(phase, effort=1.0):
    s = math.sin(phase)
    c = math.cos(phase)
    return P(lean=16 * effort, hipR=48 * s, kneeR=20 + 70 * max(0, -c),
             hipL=-48 * s, kneeL=20 + 70 * max(0, c),
             shR=-50 * s, elR=85, shL=50 * s, elL=85,
             lift=10 * abs(s) * effort, head=-6)


def jog_pose(phase):
    p = run_pose(phase, 0.6)
    q = walk_pose(phase, 1.2)
    return blend(p, q, 0.4)


def kick_pose(t, power=1.0):
    """t in 0..1; contact at ~0.42"""
    plant = dict(hipL=12, kneeL=12)
    if t < 0.35:
        u = ease(t / 0.35)
        return P(lean=lerp(6, -2, u), hipR=lerp(10, -38, u), kneeR=lerp(10, 88, u), **plant,
                 shL=lerp(10, 55, u), elL=20, shR=lerp(-5, -35, u), elR=20)
    if t < 0.5:
        u = ease((t - 0.35) / 0.15)
        return P(lean=-6, hipR=lerp(-38, 62 * power, u), kneeR=lerp(88, 4, u), **plant,
                 shL=55, elL=20, shR=lerp(-35, 20, u), elR=20)
    u = ease((t - 0.5) / 0.5)
    return P(lean=lerp(-6, 2, u), hipR=lerp(62 * power, 4, u), kneeR=lerp(4, 4, u),
             hipL=lerp(12, 5, u), kneeL=lerp(12, 3, u), shL=lerp(55, 10, u), elL=15,
             shR=lerp(20, -8, u), elR=12)


def dive_pose(t):
    """keeper dive; returns pose, lateral offset fraction (0..1), lift"""
    if t < 0.18:
        u = ease(t / 0.18)
        return blend(POSES['gk_ready'], P(lean=30, hipL=50, kneeL=80, hipR=30, kneeR=75,
                                         shL=80, elL=10, shR=85, elR=10), u)
    if t < 0.55:
        u = ease((t - 0.18) / 0.37)
        p = blend(P(lean=30, hipL=50, kneeL=80, hipR=30, kneeR=75, shL=80, elL=10, shR=85, elR=10),
                  POSES['dive_air'], u)
        p['lift'] = 60 * math.sin(u * math.pi * 0.9)
        return p
    u = ease((t - 0.55) / 0.45)
    p = blend(POSES['dive_air'], POSES['lie'], u)
    p['lift'] = 60 * math.sin(math.pi * 0.9) * (1 - u)
    return p


def jump_pose(t):
    u = math.sin(min(1, t) * math.pi)
    p = blend(POSES['cheer'], P(shL=170, elL=5, shR=175, elR=5, hipL=20, kneeL=40, hipR=-10, kneeR=30), u)
    p['lift'] = 45 * u
    return p


# ---------------------------------------------------------------- geometry

def _v(a):
    return math.sin(a * D), math.cos(a * D)


def skeleton(p, s):
    """Return joints in local coords (facing right, y down), hip at (0,0) before grounding."""
    lean = p['lean']
    up = (math.sin(lean * D), -math.cos(lean * D))
    hip = (0.0, 0.0)
    sh = (up[0] * TORSO * s, up[1] * TORSO * s)
    neck = (sh[0] + up[0] * NECK * s, sh[1] + up[1] * NECK * s)
    head_ang = lean + p['head'] * 0.6
    hu = (math.sin(head_ang * D), -math.cos(head_ang * D))
    head = (neck[0] + hu[0] * HEAD_R * s, neck[1] + hu[1] * HEAD_R * s)
    J = dict(hip=hip, sh=sh, neck=neck, head=head, head_ang=head_ang + p['head'] * 0.4)
    for side in 'LR':
        a = p['hip' + side]
        k = a - p['knee' + side]
        v1 = _v(a); v2 = _v(k)
        knee = (v1[0] * THIGH * s, v1[1] * THIGH * s)
        foot = (knee[0] + v2[0] * SHIN * s, knee[1] + v2[1] * SHIN * s)
        J['knee' + side] = knee
        J['foot' + side] = foot
        J['shin' + side] = k
        u = p['sh' + side] + lean
        f = u + p['el' + side]
        w1 = _v(u); w2 = _v(f)
        elb = (sh[0] + w1[0] * UARM * s, sh[1] + w1[1] * UARM * s)
        hand = (elb[0] + w2[0] * FARM * s, elb[1] + w2[1] * FARM * s)
        J['elb' + side] = elb
        J['hand' + side] = hand
    # body rotation around hip
    r = p['rot'] * D
    if r:
        cr, sr = math.cos(r), math.sin(r)
        for key, val in list(J.items()):
            if isinstance(val, tuple):
                J[key] = (val[0] * cr - val[1] * sr, val[0] * sr + val[1] * cr)
        J['head_ang'] += p['rot']
    # grounding: lowest point to y=0
    pts = [J[k] for k in ('footL', 'footR', 'kneeL', 'kneeR', 'hip', 'handL', 'handR')]
    if abs(p['rot']) > 30:
        pts += [(J['head'][0], J['head'][1] + HEAD_R * s)]
    low = max(q[1] for q in pts)
    dy = -low - p['lift']
    for key, val in list(J.items()):
        if isinstance(val, tuple):
            J[key] = (val[0], val[1] + dy)
    return J


# ---------------------------------------------------------------- drawing

def _line(ctx, pts, width, rgba):
    ctx.set_source_rgba(*rgba)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _darken(c, f=0.78):
    return (c[0] * f, c[1] * f, c[2] * f, c[3])


def draw_figure(ctx, cid, x, y, scale, facing, pose, expr='neutral', mouth=0.0, blink=False,
                look=0.0, outfit='practice', extra=None):
    ch = CHARS[cid]
    s = ch['scale'] * scale
    J = skeleton(pose, ch['scale'])
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale * facing, scale)
    shirt = hexc(ch['shirt'])
    if outfit == 'match':
        shirt = hexc('#f4f4f4')
    limb_w = 6.5 * ch['scale'] * (1.12 if cid == 'boss' else 1.0)
    pants = hexc('#1f2f57') if ch.get('tracksuit') else hexc('#22252e')
    if outfit == 'match':
        pants = hexc('#1c2a52')
    sleeve = shirt if ch.get('tracksuit') else None
    sc = ch['scale']

    def leg(side, shade):
        col = _darken(LIMB, 1.0)
        hip = J['hip']; knee = J['knee' + side]; foot = J['foot' + side]
        if ch.get('tracksuit'):
            _line(ctx, [hip, knee, foot], limb_w * 1.5, _darken(pants, shade))
        else:
            _line(ctx, [hip, knee, foot], limb_w, _darken(col, shade))
            # shorts
            mx = (hip[0] + (knee[0] - hip[0]) * 0.55, hip[1] + (knee[1] - hip[1]) * 0.55)
            if not ch.get('skirt'):
                _line(ctx, [hip, mx], limb_w * 2.3, _darken(pants, shade))
            # socks
            sk = (knee[0] + (foot[0] - knee[0]) * 0.55, knee[1] + (foot[1] - knee[1]) * 0.55)
            sock = hexc(ch['shirt']) if outfit != 'match' else hexc(ch['color'])
            _line(ctx, [sk, foot], limb_w * 1.15, _darken(sock if outfit == 'match' else hexc('#e8e8e8'), shade))
        # shoe
        ang = J['shin' + side] * D
        ctx.save()
        ctx.translate(*foot)
        ctx.rotate(-ang * 0.15)
        ctx.set_source_rgba(*_darken(hexc('#111111'), shade))
        ctx.move_to(-4 * sc, -3 * sc)
        ctx.line_to(11 * sc, -2 * sc)
        ctx.curve_to(15 * sc, -1 * sc, 15 * sc, 4 * sc, 11 * sc, 4 * sc)
        ctx.line_to(-5 * sc, 4 * sc)
        ctx.close_path()
        ctx.fill()
        ctx.restore()

    def arm(side, shade):
        sh = J['sh']; elb = J['elb' + side]; hand = J['hand' + side]
        if ch.get('tracksuit'):
            _line(ctx, [sh, elb, hand], limb_w * 1.45, _darken(shirt, shade))
        else:
            _line(ctx, [sh, elb, hand], limb_w, _darken(LIMB, shade))
            mid = (sh[0] + (elb[0] - sh[0]) * 0.5, sh[1] + (elb[1] - sh[1]) * 0.5)
            _line(ctx, [sh, mid], limb_w * 2.0, _darken(shirt, shade))
            if ch.get('armband') and side == 'R':
                a1 = (sh[0] + (elb[0] - sh[0]) * 0.58, sh[1] + (elb[1] - sh[1]) * 0.58)
                a2 = (sh[0] + (elb[0] - sh[0]) * 0.75, sh[1] + (elb[1] - sh[1]) * 0.75)
                _line(ctx, [a1, a2], limb_w * 1.45, hexc('#ffd000'))
        hr = 4.6 * sc
        if ch.get('gloves'):
            ctx.set_source_rgba(*_darken(hexc('#ff7a00'), shade))
            ctx.arc(hand[0], hand[1], hr * 1.9, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*_darken(hexc('#ffffff'), shade))
            ctx.arc(hand[0], hand[1], hr * 0.8, 0, 2 * math.pi); ctx.fill()
        else:
            ctx.set_source_rgba(*_darken(SKIN, shade))
            ctx.arc(hand[0], hand[1], hr, 0, 2 * math.pi); ctx.fill()

    leg('L', 0.72)
    arm('L', 0.72)
    # torso (shirt)
    hip = J['hip']; sh = J['sh']
    tw = 13 * sc * ch['torso_w']
    dx, dy = sh[0] - hip[0], sh[1] - hip[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    ctx.set_source_rgba(*shirt)
    ctx.move_to(hip[0] + nx * tw * 0.95, hip[1] + ny * tw * 0.95)
    ctx.line_to(sh[0] + nx * tw, sh[1] + ny * tw)
    ctx.curve_to(sh[0] + nx * tw + dx / L * 8 * sc, sh[1] + ny * tw + dy / L * 8 * sc,
                 sh[0] - nx * tw + dx / L * 8 * sc, sh[1] - ny * tw + dy / L * 8 * sc,
                 sh[0] - nx * tw, sh[1] - ny * tw)
    ctx.line_to(hip[0] - nx * tw * 0.95, hip[1] - ny * tw * 0.95)
    ctx.close_path()
    ctx.fill_preserve()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.set_line_width(1.5)
    ctx.stroke()
    if ch.get('skirt'):
        sk = hexc(ch['skirt'])
        ctx.set_source_rgba(*sk)
        ctx.move_to(hip[0] + nx * tw * 0.95 + dx / L * 4, hip[1] + ny * tw * 0.95 + dy / L * 4)
        ctx.line_to(hip[0] - nx * tw * 0.95 + dx / L * 4, hip[1] - ny * tw * 0.95 + dy / L * 4)
        ctx.line_to(hip[0] - nx * tw * 1.5 - dx / L * 30 * sc, hip[1] - ny * tw * 1.5 - dy / L * 30 * sc)
        ctx.line_to(hip[0] + nx * tw * 1.5 - dx / L * 30 * sc, hip[1] + ny * tw * 1.5 - dy / L * 30 * sc)
        ctx.close_path(); ctx.fill()
    if outfit == 'match':
        # colour stripe + number in personal colour
        col = hexc(ch['color'])
        ctx.set_source_rgba(*col)
        ctx.set_line_width(4 * sc)
        ctx.move_to(sh[0] + nx * tw, sh[1] + ny * tw)
        ctx.line_to(hip[0] + nx * tw * 0.95, hip[1] + ny * tw * 0.95)
        ctx.stroke()
    if ch.get('whistle'):
        nk = J['neck']
        ctx.set_source_rgba(*hexc('#d0d0d0'))
        ctx.set_line_width(1.6)
        ctx.move_to(nk[0] - 6, nk[1] + 2)
        ctx.line_to(nk[0] + 8 * math.copysign(1, 1), nk[1] + 22)
        ctx.stroke()
        ctx.set_source_rgba(*hexc('#c0c4cc'))
        ctx.arc(nk[0] + 8, nk[1] + 24, 3.2, 0, 2 * math.pi)
        ctx.fill()
    # neck
    _line(ctx, [sh, J['neck']], limb_w * 0.9, SKIN)
    leg('R', 1.0)
    if extra == 'hold_box':
        hd = ((J['handL'][0] + J['handR'][0]) / 2, (J['handL'][1] + J['handR'][1]) / 2)
        ctx.set_source_rgba(*hexc('#ff7eb0')); ctx.rectangle(hd[0] - 6, hd[1] - 14, 26, 14); ctx.fill()
        ctx.set_source_rgba(*hexc('#e0558e')); ctx.rectangle(hd[0] - 7, hd[1] - 17, 28, 5); ctx.fill()
    if extra == 'broom':
        hd = J['handR']
        ctx.set_source_rgba(*hexc('#a87b4f')); ctx.set_line_width(3.5)
        ctx.move_to(hd[0] - 20, hd[1] - 30); ctx.line_to(hd[0] + 22, hd[1] + 70); ctx.stroke()
        ctx.set_source_rgba(*hexc('#d8b45a'))
        ctx.move_to(hd[0] + 14, hd[1] + 62); ctx.line_to(hd[0] + 38, hd[1] + 64)
        ctx.line_to(hd[0] + 46, hd[1] + 92); ctx.line_to(hd[0] + 10, hd[1] + 92); ctx.close_path(); ctx.fill()
    if extra in ('hold_paper', 'clipboard'):
        hd = J['handR'] if extra == 'clipboard' else ((J['handL'][0] + J['handR'][0]) / 2, (J['handL'][1] + J['handR'][1]) / 2)
        ctx.save(); ctx.translate(hd[0] + 4, hd[1] - 4); ctx.rotate(-0.25 if extra == 'clipboard' else -0.6)
        ctx.set_source_rgba(*hexc('#8a5a2b' if extra == 'clipboard' else '#2f5d9e'))
        ctx.rectangle(-4, -18, 18, 26); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.95); ctx.rectangle(-2, -15, 14, 20); ctx.fill()
        ctx.restore()
    arm('R', 1.0)
    if extra == 'magnify':
        hd = J['handR']
        ctx.set_source_rgba(*hexc('#c99a4a')); ctx.set_line_width(3)
        ctx.move_to(hd[0], hd[1]); ctx.line_to(hd[0] + 9, hd[1] - 9); ctx.stroke()
        ctx.arc(hd[0] + 16, hd[1] - 16, 10, 0, 2 * math.pi)
        ctx.set_source_rgba(0.6, 0.8, 1, 0.35); ctx.fill_preserve()
        ctx.set_source_rgba(*hexc('#c99a4a')); ctx.set_line_width(2.6); ctx.stroke()
    draw_head(ctx, ch, J['head'], J['head_ang'], sc, expr, mouth, blink, look)
    ctx.restore()
    return J


def draw_head(ctx, ch, c, ang, sc, expr, mouth, blink, look):
    r = HEAD_R * sc
    sc = sc * HEAD_R / 17.0
    ctx.save()
    ctx.translate(*c)
    ctx.rotate(ang * D)
    hair = ch['hair']
    hc = hexc('#1b1820')
    # back hair volume
    if hair in ('long', 'ponytail', 'bun'):
        ctx.set_source_rgba(*hc)
        if hair == 'long':
            ctx.move_to(-r * 0.2, -r * 1.0)
            ctx.curve_to(-r * 1.5, -r * 0.9, -r * 1.5, r * 1.2, -r * 1.1, r * 1.6)
            ctx.line_to(-r * 0.1, r * 1.1); ctx.close_path(); ctx.fill()
        elif hair == 'ponytail':
            ctx.move_to(-r * 0.8, -r * 0.6)
            ctx.curve_to(-r * 2.0, -r * 0.6, -r * 1.9, r * 0.8, -r * 1.5, r * 1.3)
            ctx.curve_to(-r * 1.4, r * 0.5, -r * 1.2, -r * 0.2, -r * 0.6, -r * 0.2)
            ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*hexc('#ff6fa0')); ctx.arc(-r * 0.95, -r * 0.45, r * 0.18, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*hc)
        else:
            ctx.arc(-r * 0.75, -r * 0.85, r * 0.45, 0, 2 * math.pi); ctx.fill()
    if hair == 'fluffy':
        ctx.set_source_rgba(*hc)
        for (hx, hy, rr) in [(-10, -10, 10), (-2, -15, 10), (8, -13, 9), (-14, -1, 8), (13, -6, 7)]:
            ctx.arc(hx * sc, hy * sc, rr * sc, 0, 2 * math.pi); ctx.fill()
    # face
    ctx.set_source_rgba(*SKIN)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgba(*LIMB)
    ctx.set_line_width(2.2 * sc)
    ctx.stroke()
    # ear
    ctx.set_source_rgba(*_darken(SKIN, 0.9))
    ctx.arc(-3 * sc, 1 * sc, 3.6 * sc, 0, 2 * math.pi); ctx.fill()
    # hair
    ctx.set_source_rgba(*hc)
    if hair == 'spiky':
        ctx.move_to(-r * 0.98, -1 * sc)
        pts = [(-17, -8), (-19, -20), (-9, -16), (-6, -27), (2, -18), (8, -26), (11, -16), (19, -19), (15, -9), (17, -6)]
        for (px, py) in pts:
            ctx.line_to(px * sc, py * sc)
        ctx.arc_negative(0, 0, r * 1.02, -0.35, math.pi)
        ctx.fill()
    elif hair in ('headband', 'short'):
        ctx.arc(0, -1 * sc, r * 1.04, math.pi * 0.96, math.pi * 2.08)
        ctx.line_to(r * 0.7, -r * 0.35)
        ctx.close_path(); ctx.fill()
        if hair == 'headband':
            ctx.set_source_rgba(*hexc('#ffffff'))
            ctx.set_line_width(4.5 * sc)
            ctx.arc(0, 0, r * 0.93, math.pi * 1.06, math.pi * 1.97)
            ctx.stroke()
            ctx.move_to(-r * 0.9, -r * 0.25)
            ctx.line_to(-r * 1.45, r * 0.25)
            ctx.move_to(-r * 0.9, -r * 0.2)
            ctx.line_to(-r * 1.35, r * 0.5)
            ctx.set_line_width(3 * sc)
            ctx.stroke()
    elif hair == 'messy':
        for (hx, hy, rr) in [(-12, -8, 7), (-6, -14, 7), (2, -16, 7), (10, -12, 6), (-15, 0, 5), (14, -7, 4)]:
            ctx.arc(hx * sc, hy * sc, rr * sc, 0, 2 * math.pi); ctx.fill()
    elif hair == 'buzz':
        ctx.set_source_rgba(0.12, 0.11, 0.13, 0.75)
        ctx.arc(0, 0, r * 1.03, math.pi * 0.98, math.pi * 1.92)
        ctx.arc_negative(0, r * 0.15, r * 0.9, math.pi * 1.85, math.pi * 1.02)
        ctx.close_path(); ctx.fill()
    elif hair == 'fluffy':
        for (hx, hy, rr) in [(-6, -14, 8), (4, -16, 8), (12, -11, 6), (-13, -7, 6)]:
            ctx.arc(hx * sc, hy * sc, rr * sc, 0, 2 * math.pi); ctx.fill()
    elif hair == 'sidepart':
        ctx.arc(0, -1 * sc, r * 1.05, math.pi * 0.95, math.pi * 2.0)
        ctx.curve_to(r * 1.1, -r * 0.1, r * 0.4, -r * 0.7, -r * 0.1, -r * 0.55)
        ctx.close_path(); ctx.fill()
    elif hair == 'fedora':
        ctx.set_source_rgba(*hexc('#3a2a1e'))
        ctx.save(); ctx.translate(0, -r * 0.72); ctx.scale(1, 0.22)
        ctx.arc(0, 0, r * 1.55, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.move_to(-r * 0.85, -r * 0.72); ctx.line_to(-r * 0.75, -r * 1.55)
        ctx.curve_to(-r * 0.2, -r * 1.75, r * 0.3, -r * 1.45, r * 0.8, -r * 1.6)
        ctx.line_to(r * 0.85, -r * 0.72); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*hexc('#9b2c2c'))
        ctx.rectangle(-r * 0.83, -r * 1.02, r * 1.66, r * 0.26); ctx.fill()
    elif hair in ('long', 'ponytail', 'bun'):
        ctx.arc(0, -1 * sc, r * 1.05, math.pi * 0.92, math.pi * 2.02)
        ctx.curve_to(r * 1.0, -r * 0.2, r * 0.5, -r * 0.6, r * 0.2, -r * 0.5)
        ctx.curve_to(-r * 0.2, -r * 0.4, -r * 0.6, -r * 0.2, -r * 0.95, r * 0.1)
        ctx.close_path(); ctx.fill()
    elif hair == 'bald':
        ctx.set_source_rgba(0.75, 0.75, 0.78, 1)
        ctx.arc(-r * 0.55, -r * 0.1, r * 0.42, math.pi * 0.6, math.pi * 1.5); ctx.fill()
    elif hair == 'cap':
        ctx.set_source_rgba(*hexc('#c23a2a'))
        ctx.arc(0, -7 * sc, r * 0.98, math.pi * 1.0, math.pi * 2.0)
        ctx.close_path(); ctx.fill()
        ctx.move_to(r * 0.6, -9 * sc)
        ctx.line_to(r * 1.7, -8 * sc)
        ctx.line_to(r * 1.65, -5.5 * sc)
        ctx.line_to(r * 0.5, -6 * sc)
        ctx.close_path(); ctx.fill()
    draw_face(ctx, ch, r, sc, expr, mouth, blink, look)
    ctx.restore()


def draw_face(ctx, ch, r, sc, expr, mouth, blink, look):
    ex1, ex2, ey = 4.5 * sc, 11.5 * sc, -1.5 * sc
    lx = look * 1.5 * sc
    ink = LIMB
    ctx.set_source_rgba(*ink)
    big = expr in ('surprised', 'scared')
    # eyes
    for i, ex in enumerate((ex1, ex2)):
        if blink or expr in ('laugh',):
            ctx.set_line_width(1.8 * sc)
            if expr == 'laugh':
                ctx.arc(ex, ey + 1 * sc, 2.4 * sc, math.pi * 1.1, math.pi * 1.9)
            else:
                ctx.move_to(ex - 2.3 * sc, ey); ctx.line_to(ex + 2.3 * sc, ey)
            ctx.stroke()
        elif expr == 'tired':
            ctx.set_line_width(1.8 * sc)
            ctx.move_to(ex - 2.3 * sc, ey + 0.5 * sc); ctx.line_to(ex + 2.3 * sc, ey + 0.5 * sc)
            ctx.stroke()
            ctx.arc(ex + lx, ey + 1.2 * sc, 1.2 * sc, 0, math.pi); ctx.fill()
        else:
            rr = (2.7 if big else 1.9) * sc
            if big:
                ctx.set_source_rgba(1, 1, 1, 1)
                ctx.arc(ex, ey, rr, 0, 2 * math.pi); ctx.fill_preserve()
                ctx.set_source_rgba(*ink); ctx.set_line_width(1.0 * sc); ctx.stroke()
                ctx.arc(ex + lx, ey, 1.2 * sc, 0, 2 * math.pi); ctx.fill()
            else:
                ctx.save(); ctx.translate(ex + lx, ey); ctx.scale(0.85, 1.15)
                ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # brows
    ctx.set_line_width(1.9 * sc)
    by = ey - 5.2 * sc
    brow = {
        'angry': ((-2.5, 2.2), (-2.6, 2.4)), 'determined': ((-1.2, 1.2), (-1.0, 1.0)),
        'sad': ((1.5, -1.8), (2.0, -1.2)), 'cry': ((1.8, -2.2), (2.4, -1.4)), 'worried': ((1.8, -2.2), (2.4, -1.4)),
        'scared': ((2.0, -2.6), (2.6, -1.8)), 'surprised': ((-1.8, -1.8), (-1.8, -1.8)),
    }.get(expr, ((0, 0), (0, 0)))
    for ex, (a, b) in zip((ex1, ex2), brow):
        # a: outer end dy, b: inner end dy  (inner = towards nose, i.e. +x for eye2 ... approx)
        ctx.move_to(ex - 2.6 * sc, by + a * sc * (1 if ex == ex2 else 1))
        ctx.line_to(ex + 2.6 * sc, by + b * sc * (-1 if ex == ex2 else 1))
        ctx.stroke()
    if ch.get('glasses'):
        ctx.set_line_width(1.4 * sc)
        ctx.set_source_rgba(0.1, 0.1, 0.15, 1)
        for ex in (ex1, ex2):
            ctx.arc(ex, ey, 3.6 * sc, 0, 2 * math.pi); ctx.stroke()
        ctx.move_to(ex1 + 3.6 * sc, ey); ctx.line_to(ex2 - 3.6 * sc, ey); ctx.stroke()
        ctx.move_to(ex1 - 3.6 * sc, ey); ctx.line_to(-6 * sc, ey - 1 * sc); ctx.stroke()
    # mouth
    mx, my = 8.5 * sc, 7.5 * sc
    ctx.set_source_rgba(*ink)
    ctx.set_line_width(1.9 * sc)
    if mouth > 0.08 or expr in ('laugh', 'surprised', 'tired', 'scared'):
        base = {'laugh': 0.8, 'surprised': 0.7, 'tired': 0.45, 'scared': 0.35}.get(expr, 0)
        o = max(mouth, base)
        h = 1.0 + 5.0 * o
        w = 4.2 + 1.2 * o
        ctx.save(); ctx.translate(mx, my + h * 0.3 * sc)
        ctx.scale(w * sc, h * sc / 2)
        if expr in ('happy', 'laugh'):
            ctx.move_to(-1, -0.6); ctx.curve_to(-0.8, 1.2, 0.8, 1.2, 1, -0.6); ctx.close_path()
        else:
            ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(0.35, 0.08, 0.1, 1); ctx.fill_preserve()
        ctx.set_source_rgba(*ink); ctx.set_line_width(1.4 * sc); ctx.stroke()
    else:
        if expr in ('happy', 'smile'):
            ctx.arc(mx, my - 2.5 * sc, 4.2 * sc, 0.25 * math.pi, 0.8 * math.pi); ctx.stroke()
        elif expr in ('sad', 'worried', 'cry'):
            ctx.arc(mx, my + 3.4 * sc, 3.6 * sc, 1.25 * math.pi, 1.78 * math.pi); ctx.stroke()
        elif expr == 'angry':
            ctx.move_to(mx - 3.5 * sc, my + 0.8 * sc); ctx.line_to(mx + 3.5 * sc, my - 0.3 * sc); ctx.stroke()
        elif expr == 'smirk':
            ctx.move_to(mx - 3 * sc, my); ctx.curve_to(mx, my + 1 * sc, mx + 3 * sc, my, mx + 4 * sc, my - 2.5 * sc); ctx.stroke()
        else:
            ctx.move_to(mx - 2.8 * sc, my); ctx.line_to(mx + 2.8 * sc, my); ctx.stroke()
    if expr == 'cry':
        ctx.set_source_rgba(0.45, 0.75, 1.0, 0.95)
        for ex in (ex1, ex2):
            ctx.move_to(ex - 1.2 * sc, ey + 2 * sc)
            ctx.curve_to(ex - 2.5 * sc, ey + 8 * sc, ex + 1.5 * sc, ey + 10 * sc, ex + 1.2 * sc, ey + 2 * sc)
            ctx.fill()
    if expr in ('scared', 'worried', 'tired') and expr != 'worried':
        ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
        ctx.move_to(-8 * sc, -10 * sc)
        ctx.curve_to(-11 * sc, -4 * sc, -5 * sc, -4 * sc, -8 * sc, -10 * sc)
        ctx.fill()
    if expr == 'laugh' or expr == 'happy':
        ctx.set_source_rgba(1, 0.45, 0.45, 0.35)
        ctx.arc(12 * sc, 4 * sc, 3.4 * sc, 0, 2 * math.pi); ctx.fill()


def draw_cat(ctx, x, y, scale, facing, t, moving, color='#f0a040', expr='neutral', phase=0.0):
    """Side-view cat. y = ground."""
    c = hexc(color)
    dark = _darken(c, 0.75)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale * facing, scale)
    bob = abs(math.sin(t * 9 + phase)) * 2 if moving else math.sin(t * 2 + phase) * 0.6
    # tail
    ctx.set_source_rgba(*c); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sw = math.sin(t * 3 + phase) * 6
    ctx.move_to(-26, -26 - bob); ctx.curve_to(-44, -30, -46 + sw, -52, -36 + sw, -62); ctx.stroke()
    # legs
    for i, lx in enumerate((-18, -10, 12, 20)):
        sh = (6 * math.sin(t * 9 + phase + i * 1.7)) if moving else 0
        ctx.set_source_rgba(*(dark if i % 2 == 0 else c)); ctx.set_line_width(4.5)
        ctx.move_to(lx, -20 - bob); ctx.line_to(lx + sh, -2); ctx.stroke()
    # body
    ctx.set_source_rgba(*c)
    ctx.save(); ctx.translate(0, -27 - bob); ctx.scale(1, 0.55); ctx.arc(0, 0, 29, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*dark); ctx.set_line_width(2.5)
    for k in range(3):
        ctx.move_to(-12 + k * 9, -40 - bob); ctx.line_to(-8 + k * 9, -30 - bob)
    ctx.stroke()
    # head
    hx, hy = 28, -44 - bob
    ctx.set_source_rgba(*c)
    ctx.arc(hx, hy, 13, 0, 2 * math.pi); ctx.fill()
    for ex in (-1, 1):
        ctx.move_to(hx + ex * 4 - 6, hy - 9); ctx.line_to(hx + ex * 4 - 2 + ex * 6, hy - 22); ctx.line_to(hx + ex * 8 + 2, hy - 8)
        ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.1, 1)
    if expr == 'hiss':
        ctx.set_line_width(1.6)
        ctx.move_to(hx + 2, hy - 5); ctx.line_to(hx + 7, hy - 2); ctx.stroke()
        ctx.arc(hx + 9, hy + 5, 3, 0, 2 * math.pi); ctx.fill()
    else:
        ctx.arc(hx + 5, hy - 2, 1.9, 0, 2 * math.pi); ctx.fill()
        ctx.arc(hx + 11, hy - 2, 1.9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 0.5, 0.55, 1); ctx.arc(hx + 12, hy + 3, 1.8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.2, 0.2, 0.2, 0.8); ctx.set_line_width(0.9)
    for k in (-2, 0, 2):
        ctx.move_to(hx + 12, hy + 4); ctx.line_to(hx + 24, hy + 3 + k * 2)
    ctx.stroke()
    ctx.restore()
