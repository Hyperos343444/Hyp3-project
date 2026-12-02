"""Backgrounds. Each bg draws in world coordinates (camera transform already applied).
Sky / far layers handle their own parallax using the camera passed in."""
import math
import random
import cairo
from chars import hexc

W, H = 1920, 1080

TOD = {
    #            sky top     sky bottom   grass       tint (multiply)      sun
    'dawn':     ('#1c2350', '#c98a8a', '#3f6e46', (0.78, 0.80, 0.98), None),
    'morning':  ('#5aa2e6', '#cfe7f7', '#5f9e4f', (1.0, 1.0, 1.0), (0.2, 0.25)),
    'noon':     ('#4b95e3', '#bfe0f6', '#62a552', (1.0, 1.0, 1.0), None),
    'afternoon': ('#5b9ad8', '#e8dcc0', '#5e9a4c', (1.0, 0.98, 0.94), None),
    'evening':  ('#3e5fa4', '#f4a35c', '#557f3e', (1.0, 0.90, 0.78), (0.78, 0.62)),
    'dusk':     ('#26285a', '#c0607a', '#3b5c38', (0.80, 0.74, 0.86), None),
    'night':    ('#070b1c', '#1b2445', '#2c4a2e', (0.55, 0.60, 0.80), None),
    'indoor':   ('#5aa2e6', '#cfe7f7', '#5f9e4f', (1.0, 0.98, 0.95), None),
    'rain':     ('#4c5563', '#8a93a0', '#476a45', (0.78, 0.82, 0.88), None),
}


def sky(ctx, tod, t):
    ctx.save()
    ctx.identity_matrix()
    _sky(ctx, tod, t)
    ctx.restore()


def _sky(ctx, tod, t):
    top, bot, *_ = TOD[tod]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bot))
    ctx.set_source(g)
    ctx.paint()
    if tod in ('night', 'dawn', 'dusk'):
        rnd = random.Random(7)
        for i in range(120):
            x, y = rnd.random() * W, rnd.random() * H * 0.55
            a = (0.35 if tod == 'night' else 0.15) * (0.5 + 0.5 * math.sin(t * 2 + i))
            ctx.set_source_rgba(1, 1, 1, a)
            ctx.arc(x, y, 1.3, 0, 2 * math.pi)
            ctx.fill()
    sun = TOD[tod][4]
    if sun:
        sx, sy = sun[0] * W, sun[1] * H
        rg = cairo.RadialGradient(sx, sy, 10, sx, sy, 420)
        c = (1, 0.85, 0.5) if tod == 'evening' else (1, 1, 0.9)
        rg.add_color_stop_rgba(0, *c, 0.9)
        rg.add_color_stop_rgba(0.12, *c, 0.5)
        rg.add_color_stop_rgba(1, *c, 0)
        ctx.set_source(rg)
        ctx.paint()


def with_parallax(ctx, cam, pf, fn):
    """Draw fn in a layer whose camera moves pf as much as the real camera."""
    cx, cy, z = cam
    zf = 1 + (z - 1) * pf
    ctx.save()
    ctx.identity_matrix()
    ctx.translate(W / 2, H / 2)
    ctx.scale(zf, zf)
    ctx.translate(-cx * pf, -cy * pf - (1 - pf) * 60)
    fn(ctx)
    ctx.restore()


def rect(ctx, x, y, w, h, col):
    ctx.set_source_rgba(*col)
    ctx.rectangle(x, y, w, h)
    ctx.fill()


# ------------------------------------------------------------------ field

def _school_far(ctx, tod):
    night = tod in ('night', 'dawn')
    # trees
    rnd = random.Random(3)
    for i in range(60):
        x = -3000 + i * 170 + rnd.random() * 80
        r = 70 + rnd.random() * 60
        ctx.set_source_rgba(*hexc('#2c5a34' if not night else '#132418'))
        ctx.arc(x, -330 - rnd.random() * 40, r, 0, 2 * math.pi)
        ctx.fill()
    # school buildings
    for bx, bw, bh in [(-1800, 1500, 330), (300, 1300, 300), (2600, 1600, 360)]:
        rect(ctx, bx, -280 - bh, bw, bh, hexc('#e8dcc4' if not night else '#3a3d52'))
        rect(ctx, bx - 20, -280 - bh - 30, bw + 40, 34, hexc('#a8473c' if not night else '#3b2830'))
        for row in range(3):
            for col in range(int(bw / 110)):
                lit = night and ((col * 7 + row * 3) % 5 == 0)
                c = hexc('#ffe9a6') if lit else hexc('#8fb3c9' if not night else '#232842')
                rect(ctx, bx + 30 + col * 110, -280 - bh + 30 + row * 100, 60, 55, c)


def field(ctx, cam, t, tod='afternoon', goals=(True, True), bleachers=True, lamps=True, rust=False):
    sky(ctx, tod, t)
    with_parallax(ctx, cam, 0.35, lambda c: _school_far(c, tod))
    grass = hexc(TOD[tod][2])
    night = tod in ('night',)
    # ground base
    rect(ctx, -8000, -200, 16000, 3000, grass)
    # running track / dirt beyond far touchline
    rect(ctx, -8000, -210, 16000, 60, hexc('#a8594a' if not night else '#4a2b28'))
    rect(ctx, -8000, -150, 16000, 3000, grass)
    # mowing stripes
    for i in range(-20, 40):
        if i % 2 == 0:
            ctx.set_source_rgba(1, 1, 1, 0.045)
            ctx.rectangle(i * 250, -150, 250, 3000)
            ctx.fill()
    # fence
    if bleachers:
        for i in range(8):
            y = -250 - i * 14
            rect(ctx, 1450 + i * 18, y, 1100 - i * 36, 14, hexc('#9a9a9a' if not night else '#3a3a44'))
            rect(ctx, 1450 + i * 18, y, 1100 - i * 36, 3, hexc('#c4c4c4' if not night else '#555566'))
    ctx.set_source_rgba(0.3, 0.3, 0.32, 0.55)
    ctx.set_line_width(1.2)
    for i in range(-80, 160):
        x = i * 40
        ctx.move_to(x, -210); ctx.line_to(x + 40, -330)
        ctx.move_to(x + 40, -210); ctx.line_to(x, -330)
    ctx.stroke()
    rect(ctx, -8000, -334, 16000, 5, hexc('#666a70'))
    for i in range(-20, 40):
        rect(ctx, i * 400, -334, 6, 124, hexc('#5a5e66'))
    # lamps
    if lamps:
        for lx in (-200, 1000, 3000, 4200):
            rect(ctx, lx, -720, 10, 520, hexc('#55585f'))
            rect(ctx, lx - 40, -740, 90, 26, hexc('#3d4046'))
            if night or tod == 'dawn':
                rg = cairo.RadialGradient(lx + 5, -720, 5, lx + 5, -720, 700)
                rg.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.55)
                rg.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
                ctx.set_source(rg)
                ctx.paint()
    # pitch lines
    ctx.set_source_rgba(1, 1, 1, 0.75)
    ctx.set_line_width(5)
    ctx.move_to(-100, -120); ctx.line_to(4100, -120)
    ctx.move_to(-100, 170); ctx.line_to(4100, 170)
    ctx.move_to(2000, -120); ctx.line_to(2000, 170)
    ctx.stroke()
    ctx.save(); ctx.translate(2000, 25); ctx.scale(1, 0.28)
    ctx.arc(0, 0, 350, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
    for gx, d in ((0, 1), (4000, -1)):
        ctx.save(); ctx.translate(gx, 25); ctx.scale(1, 0.28)
        if d == 1:
            ctx.arc_negative(0, 0, 600, math.pi / 2, -math.pi / 2)
        else:
            ctx.arc(0, 0, 600, math.pi / 2, math.pi * 1.5)
        ctx.restore(); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.arc(gx + d * 600, 25, 6, 0, 2 * math.pi); ctx.fill()
    if goals[0]:
        goal_side(ctx, 0, 1, rust)
    if goals[1]:
        goal_side(ctx, 4000, -1, rust)


def goal_side(ctx, x, d, rust=False, shake=0.0):
    """side view goal; mouth at x, opening towards direction d."""
    post = hexc('#e9e9e9') if not rust else hexc('#b9a48a')
    back = x - d * 110
    y0 = 10
    # net
    ctx.set_source_rgba(1, 1, 1, 0.45)
    ctx.set_line_width(1.3)
    for i in range(12):
        f = i / 11
        xx = x + (back - x) * f
        top = y0 - 200 + 40 * f
        ctx.move_to(xx + shake * math.sin(i) * 4, top)
        ctx.line_to(xx + shake * math.sin(i) * 6, y0)
    for j in range(10):
        f = j / 9
        ctx.move_to(x, y0 - 200 + 200 * f)
        ctx.line_to(back + shake * 5, y0 - 160 + 160 * f)
    ctx.stroke()
    ctx.set_source_rgba(*post)
    ctx.set_line_width(8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.line_to(x, y0 - 200); ctx.line_to(back, y0 - 160); ctx.line_to(back, y0)
    ctx.stroke()
    if rust:
        ctx.set_source_rgba(0.55, 0.3, 0.15, 0.7)
        for k in range(6):
            ctx.arc(x + (k % 2) * 2, y0 - 30 - k * 30, 4, 0, 2 * math.pi)
            ctx.fill()


def goal_front(ctx, cam, t, tod='afternoon', shake=0.0):
    sky(ctx, tod, t)
    with_parallax(ctx, cam, 0.35, lambda c: _school_far(c, tod))
    grass = hexc(TOD[tod][2])
    rect(ctx, -6000, -330, 12000, 5, hexc('#666a70'))
    ctx.set_source_rgba(0.3, 0.3, 0.32, 0.5); ctx.set_line_width(1.2)
    for i in range(-150, 150):
        x = i * 40
        ctx.move_to(x, -210); ctx.line_to(x + 40, -330)
        ctx.move_to(x + 40, -210); ctx.line_to(x, -330)
    ctx.stroke()
    rect(ctx, -6000, -210, 12000, 3000, grass)
    for i in range(-30, 30):
        if i % 2 == 0:
            ctx.set_source_rgba(1, 1, 1, 0.04)
            ctx.rectangle(-6000, -210 + i * 90 + 1500 * 0 if i >= 0 else -9999, 0, 0)
    for k in range(8):
        ctx.set_source_rgba(1, 1, 1, 0.035 if k % 2 else 0)
        ctx.rectangle(-6000, -200 + k * 60 * (1 + k * 0.3), 12000, 60 * (1 + k * 0.3))
        ctx.fill()
    # goal line
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(5)
    ctx.move_to(-2000, -40); ctx.line_to(2000, -40); ctx.stroke()
    # net (back)
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(1.4)
    for i in range(31):
        x = -170 + i * 340 / 30
        ctx.move_to(x + shake * 6 * math.sin(i + t * 40), -230 - 10)
        ctx.line_to(x * 0.92, -90)
    for j in range(13):
        y = -240 + j * 12.5
        ctx.move_to(-165, y); ctx.line_to(165, y + shake * 4 * math.sin(j + t * 40))
    ctx.stroke()
    # posts
    ctx.set_source_rgba(*hexc('#f0f0f0')); ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-160, -40); ctx.line_to(-160, -250); ctx.line_to(160, -250); ctx.line_to(160, -40)
    ctx.stroke()


# ------------------------------------------------------------------ indoor

def corridor(ctx, cam, t, tod='morning', notice=True):
    rect(ctx, -4000, -1200, 8000, 1200, hexc('#efe4cf'))
    rect(ctx, -4000, -150, 8000, 150, hexc('#c9b99a'))
    rect(ctx, -4000, -160, 8000, 12, hexc('#8b6f4e'))
    # windows with sky
    for wx in (-1500, -900, 900, 1500):
        g = cairo.LinearGradient(0, -620, 0, -260)
        g.add_color_stop_rgba(0, *hexc('#8cc4ee')); g.add_color_stop_rgba(1, *hexc('#e3f2fb'))
        ctx.set_source(g); ctx.rectangle(wx - 200, -620, 400, 360); ctx.fill()
        ctx.set_source_rgba(*hexc('#7a5a3a')); ctx.set_line_width(12)
        ctx.rectangle(wx - 200, -620, 400, 360); ctx.stroke()
        ctx.move_to(wx, -620); ctx.line_to(wx, -260); ctx.stroke()
        # light patch on floor
        ctx.set_source_rgba(1, 1, 0.85, 0.12)
        ctx.move_to(wx - 200, 0); ctx.line_to(wx + 200, 0); ctx.line_to(wx + 320, 200); ctx.line_to(wx - 80, 200)
        ctx.fill()
    # floor
    rect(ctx, -4000, 0, 8000, 1500, hexc('#b6a68a'))
    ctx.set_source_rgba(0, 0, 0, 0.07); ctx.set_line_width(2)
    for i in range(-40, 40):
        ctx.move_to(i * 120, 0); ctx.line_to(i * 160, 600)
    ctx.stroke()
    if notice:
        notice_board(ctx, 0, -560)


def notice_board(ctx, x, y):
    rect(ctx, x - 300, y, 600, 380, hexc('#6b4a2e'))
    rect(ctx, x - 285, y + 15, 570, 350, hexc('#b88a5a'))
    # small old papers
    for (px, py, w, h, c) in [(-260, 40, 120, 150, '#f4f0e6'), (-250, 210, 140, 120, '#dfe9f5'),
                              (150, 30, 110, 140, '#f5e3e3'), (160, 190, 100, 150, '#f4f0e6')]:
        rect(ctx, x + px, y + py, w, h, hexc(c))
        ctx.set_source_rgba(0.4, 0.4, 0.45, 0.6); ctx.set_line_width(2)
        for k in range(5):
            ctx.move_to(x + px + 12, y + py + 20 + k * 18); ctx.line_to(x + px + w - 12, y + py + 20 + k * 18)
        ctx.stroke()
    # the poster (text drawn by overlay layer) - placeholder region
    rect(ctx, x - 115, y + 30, 245, 320, hexc('#fffdf5'))
    rect(ctx, x - 115, y + 30, 245, 60, hexc('#d63a3a'))
    ctx.set_source_rgba(*hexc('#d63a3a'))
    ctx.arc(x + 5, y + 30, 7, 0, 2 * math.pi); ctx.fill()
    # football icon
    ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(x + 5, y + 200, 45, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.1, 1); ctx.set_line_width(3)
    ctx.arc(x + 5, y + 200, 45, 0, 2 * math.pi); ctx.stroke()
    ctx.arc(x + 5, y + 200, 14, 0, 2 * math.pi); ctx.fill()


def office(ctx, cam, t, tod='morning'):
    rect(ctx, -4000, -1200, 8000, 1200, hexc('#dfe8d6'))
    rect(ctx, -4000, -140, 8000, 140, hexc('#c4cfba'))
    rect(ctx, -4000, 0, 8000, 1500, hexc('#9c8468'))
    # window
    g = cairo.LinearGradient(0, -650, 0, -300)
    g.add_color_stop_rgba(0, *hexc('#8cc4ee')); g.add_color_stop_rgba(1, *hexc('#d7ecc9'))
    ctx.set_source(g); ctx.rectangle(-700, -650, 520, 350); ctx.fill()
    # far field through window
    rect(ctx, -700, -420, 520, 120, hexc('#6aa354'))
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(4)
    ctx.move_to(-620, -330); ctx.line_to(-620, -380); ctx.line_to(-560, -380); ctx.line_to(-560, -330); ctx.stroke()
    ctx.set_source_rgba(*hexc('#6a5038')); ctx.set_line_width(14)
    ctx.rectangle(-700, -650, 520, 350); ctx.stroke()
    ctx.move_to(-440, -650); ctx.line_to(-440, -300); ctx.stroke()
    # shelf with trophies
    rect(ctx, 250, -560, 520, 16, hexc('#6a5038'))
    rect(ctx, 250, -380, 520, 16, hexc('#6a5038'))
    for i, (tx, h) in enumerate([(300, 90), (420, 120), (560, 80), (680, 100)]):
        c = hexc('#d4af37') if i != 1 else hexc('#c9b37a')
        trophy(ctx, tx, -560, h, c)
    for i in range(6):
        rect(ctx, 300 + i * 70, -470, 40, 90, hexc(['#a83c3c', '#3c6aa8', '#3ca86a', '#a8a03c', '#7a3ca8', '#555555'][i]))
    # dust on old trophy
    ctx.set_source_rgba(0.6, 0.6, 0.6, 0.5)
    ctx.rectangle(400, -690, 40, 6); ctx.fill()
    # framed old team photo
    rect(ctx, -60, -640, 220, 160, hexc('#4b3a2a'))
    rect(ctx, -48, -628, 196, 136, hexc('#c8b892'))
    for k in range(6):
        ctx.set_source_rgba(0.3, 0.25, 0.2, 0.8)
        ctx.arc(-25 + k * 35, -580, 9, 0, 2 * math.pi); ctx.fill()
        rect(ctx, -33 + k * 35, -571, 16, 40, (0.6, 0.2, 0.2, 0.8))


def trophy(ctx, x, base, h, col):
    ctx.set_source_rgba(*col)
    rect(ctx, x - 22, base - 14, 44, 14, hexc('#5a4630'))
    rect(ctx, x - 5, base - h * 0.55, 10, h * 0.45, col)
    ctx.set_source_rgba(*col)
    ctx.move_to(x - 28, base - h)
    ctx.curve_to(x - 26, base - h * 0.4, x + 26, base - h * 0.4, x + 28, base - h)
    ctx.close_path(); ctx.fill()


def office_fg(ctx, cam, t):
    # desk in foreground
    rect(ctx, -380, -80, 620, 20, hexc('#7a5a3a'))
    rect(ctx, -360, -60, 580, 62, hexc('#6a4c30'))
    # papers / registration form on desk
    rect(ctx, -250, -86, 110, 8, hexc('#ffffff'))
    rect(ctx, 80, -92, 70, 14, hexc('#3a3a3a'))


def canteen(ctx, cam, t, tod='noon'):
    rect(ctx, -5000, -1200, 10000, 1200, hexc('#f1e6c8'))
    # pillars / open side showing courtyard
    for px in range(-3000, 3001, 700):
        g = cairo.LinearGradient(0, -700, 0, -150)
        g.add_color_stop_rgba(0, *hexc('#9fd0f2')); g.add_color_stop_rgba(1, *hexc('#d6eec8'))
        ctx.set_source(g); ctx.rectangle(px + 60, -700, 580, 520); ctx.fill()
        rect(ctx, px + 60, -260, 580, 80, hexc('#7bb069'))
        rect(ctx, px, -760, 60, 760, hexc('#d8c8a2'))
    rect(ctx, -5000, -800, 10000, 60, hexc('#b44a3c'))
    # food stalls sign
    rect(ctx, -2600, -560, 600, 300, hexc('#e9d9b0'))
    rect(ctx, -2600, -600, 600, 60, hexc('#d65a3a'))
    rect(ctx, 2000, -560, 600, 300, hexc('#e9d9b0'))
    rect(ctx, 2000, -600, 600, 60, hexc('#3a8ad6'))
    rect(ctx, -5000, 0, 10000, 1500, hexc('#c7b8a0'))
    ctx.set_source_rgba(0, 0, 0, 0.06); ctx.set_line_width(2)
    for i in range(-50, 50):
        ctx.move_to(i * 140, 0); ctx.line_to(i * 190, 700)
    ctx.stroke()
    # background tables with silhouettes
    for tx in (-1700, -1100, 900, 1600):
        rect(ctx, tx - 160, -150, 320, 14, hexc('#8a6a4a'))
        rect(ctx, tx - 140, -136, 12, 100, hexc('#6a4c30'))
        rect(ctx, tx + 128, -136, 12, 100, hexc('#6a4c30'))
        for k, dx in enumerate((-90, 0, 90)):
            ctx.set_source_rgba(0.45, 0.45, 0.5, 0.55)
            ctx.arc(tx + dx, -230, 16, 0, 2 * math.pi); ctx.fill()
            rect(ctx, tx + dx - 14, -214, 28, 64, (0.5, 0.5, 0.58, 0.55))


def canteen_fg(ctx, cam, t):
    rect(ctx, -520, -78, 1040, 18, hexc('#9a7a56'))
    rect(ctx, -500, -60, 16, 70, hexc('#6a4c30'))
    rect(ctx, 484, -60, 16, 70, hexc('#6a4c30'))
    # lunch plates
    for px in (-330, -60, 220):
        ctx.set_source_rgba(1, 1, 1, 1)
        ctx.save(); ctx.translate(px, -82); ctx.scale(1, 0.3); ctx.arc(0, 0, 36, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.95, 0.85, 0.6, 1)
        ctx.save(); ctx.translate(px, -88); ctx.scale(1, 0.35); ctx.arc(0, 0, 20, 0, 2 * math.pi); ctx.restore(); ctx.fill()


def bleachers(ctx, cam, t, tod='evening'):
    sky(ctx, tod, t)
    with_parallax(ctx, cam, 0.3, lambda c: _school_far(c, tod))
    rect(ctx, -6000, -260, 12000, 3000, hexc(TOD[tod][2]))
    # concrete steps: rows at y = 0 (seat row 0 where actors sit) and behind
    for i in range(5, -1, -1):
        y = -i * 70
        rect(ctx, -2500, y - 70 + 0, 5000, 70, hexc('#a7a39a' if i % 2 else '#b8b4aa'))
        rect(ctx, -2500, y - 70, 5000, 8, hexc('#d6d2c8'))
    rect(ctx, -2500, 0, 5000, 1500, hexc('#8f8b83'))
    # railing posts
    ctx.set_source_rgba(0.4, 0.42, 0.46, 1); ctx.set_line_width(6)
    for k in range(-12, 13):
        ctx.move_to(k * 200, -420); ctx.line_to(k * 200, -490)
    ctx.move_to(-2500, -490); ctx.line_to(2500, -490)
    ctx.stroke()


def classroom(ctx, cam, t, tod='morning', window_open=True):
    rect(ctx, -5000, -1200, 10000, 1200, hexc('#f3ead2'))
    rect(ctx, -5000, -130, 10000, 130, hexc('#d9c9a4'))
    rect(ctx, -5000, -138, 10000, 10, hexc('#9b7a52'))
    # blackboard
    rect(ctx, -980, -600, 1100, 360, hexc('#5b4630'))
    rect(ctx, -960, -585, 1060, 330, hexc('#2f5640'))
    rect(ctx, -980, -248, 1100, 14, hexc('#7b6040'))
    for k, (bx, by, bw) in enumerate([(-900, -540, 420), (-900, -490, 300), (-400, -420, 380)]):
        ctx.set_source_rgba(1, 1, 1, 0.22); ctx.set_line_width(4)
        ctx.move_to(bx, by); ctx.line_to(bx + bw, by + (k % 2) * 4); ctx.stroke()
    # clock
    ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(300, -560, 40, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgba(0.2, 0.2, 0.2, 1); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(300, -560); ctx.line_to(300, -588); ctx.move_to(300, -560); ctx.line_to(320, -555); ctx.stroke()
    # door (left)
    rect(ctx, -1720, -560, 230, 560, hexc('#8a5f3a'))
    rect(ctx, -1700, -540, 190, 230, hexc('#9fcbe6'))
    ctx.set_source_rgba(0.9, 0.8, 0.3, 1); ctx.arc(-1530, -270, 9, 0, 2 * math.pi); ctx.fill()
    # windows (right)
    for wx in (620, 1180):
        g = cairo.LinearGradient(0, -620, 0, -260)
        g.add_color_stop_rgba(0, *hexc('#8cc4ee')); g.add_color_stop_rgba(1, *hexc('#dff0d0'))
        ctx.set_source(g); ctx.rectangle(wx, -620, 440, 360); ctx.fill()
        rect(ctx, wx, -340, 440, 80, hexc('#7fb36a'))
        ctx.set_source_rgba(0.28, 0.5, 0.3, 1)
        for k in range(4):
            ctx.arc(wx + 50 + k * 110, -350, 45, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*hexc('#6a5038')); ctx.set_line_width(12)
        ctx.rectangle(wx, -620, 440, 360); ctx.stroke()
        if window_open and wx == 620:
            # open pane swung inward
            ctx.set_source_rgba(0.75, 0.88, 0.95, 0.55)
            ctx.move_to(wx + 220, -620); ctx.line_to(wx + 330, -600); ctx.line_to(wx + 330, -280); ctx.line_to(wx + 220, -260)
            ctx.close_path(); ctx.fill_preserve()
            ctx.set_source_rgba(*hexc('#6a5038')); ctx.set_line_width(6); ctx.stroke()
        else:
            ctx.set_source_rgba(*hexc('#6a5038')); ctx.set_line_width(8)
            ctx.move_to(wx + 220, -620); ctx.line_to(wx + 220, -260); ctx.stroke()
        rect(ctx, wx - 20, -262, 480, 16, hexc('#c8b48e'))
        # curtain
        sway = math.sin(t * 1.3 + wx) * 10 if (window_open and wx == 620) else 0
        ctx.set_source_rgba(*hexc('#e9b04a'))
        ctx.move_to(wx - 30, -650); ctx.line_to(wx + 60, -650)
        ctx.curve_to(wx + 40 + sway, -480, wx + 70 + sway, -380, wx + 40 + sway * 1.5, -250)
        ctx.line_to(wx - 30, -250); ctx.close_path(); ctx.fill()
    rect(ctx, -5000, 0, 10000, 1500, hexc('#b99c74'))
    ctx.set_source_rgba(0, 0, 0, 0.06); ctx.set_line_width(2)
    for i in range(-50, 50):
        ctx.move_to(i * 120, 0); ctx.line_to(i * 170, 700)
    ctx.stroke()
    # back row desks
    for dx in (-1150, -650, -150, 350, 880, 1400):
        desk(ctx, dx, -0.9)


def desk(ctx, x, d):
    y = d * 55
    rect(ctx, x - 70, y - 82, 140, 12, hexc('#c08a50'))
    rect(ctx, x - 62, y - 70, 8, 70, hexc('#5a5a5a'))
    rect(ctx, x + 54, y - 70, 8, 70, hexc('#5a5a5a'))
    rect(ctx, x - 58, y - 70, 116, 26, hexc('#a77442'))


def backyard(ctx, cam, t, tod='evening'):
    sky(ctx, tod, t)
    with_parallax(ctx, cam, 0.35, lambda c: _school_far(c, tod))
    # gym wall
    rect(ctx, -4000, -760, 8000, 620, hexc('#c9b9a0'))
    for i in range(-60, 60):
        rect(ctx, i * 70, -760, 3, 620, (0, 0, 0, 0.06))
    rect(ctx, -4000, -790, 8000, 40, hexc('#8a5a4a'))
    # high windows of gym
    for wx in range(-3600, 3600, 600):
        rect(ctx, wx, -700, 260, 90, hexc('#5c6f86'))
    # pipes & bin
    rect(ctx, -900, -760, 18, 620, hexc('#7d7d84'))
    rect(ctx, 1500, -260, 140, 120, hexc('#3f6a4a'))
    rect(ctx, 1490, -270, 160, 16, hexc('#2f5039'))
    # ground
    rect(ctx, -4000, -140, 8000, 3000, hexc(TOD[tod][2]))
    rect(ctx, -4000, -150, 8000, 14, hexc('#9b9488'))
    rnd = random.Random(11)
    for i in range(60):
        x = -3000 + rnd.random() * 6000
        ctx.set_source_rgba(0.2, 0.42, 0.22, 0.9)
        ctx.arc(x, -140, 40 + rnd.random() * 50, math.pi, 2 * math.pi); ctx.fill()
    # cardboard box (back part)
    rect(ctx, 520, -95, 210, 95, hexc('#a77a48'))
    ctx.set_source_rgba(*hexc('#8a6238'))
    ctx.move_to(520, -95); ctx.line_to(470, -135); ctx.line_to(560, -120); ctx.close_path(); ctx.fill()
    ctx.move_to(730, -95); ctx.line_to(790, -130); ctx.line_to(700, -118); ctx.close_path(); ctx.fill()


def backyard_fg(ctx, cam, t):
    rect(ctx, 510, -48, 230, 52, hexc('#c4925a'))
    ctx.set_source_rgba(0.3, 0.2, 0.1, 0.6); ctx.set_line_width(2)
    ctx.move_to(520, -40); ctx.line_to(730, -40); ctx.stroke()


def black(ctx, cam, t, **k):
    ctx.save(); ctx.identity_matrix()
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.restore()


BG = dict(classroom=classroom, backyard=backyard, field=field, goal_front=goal_front, corridor=corridor, office=office, canteen=canteen,
          bleachers=bleachers, black=black)
FG = dict(office=office_fg, canteen=canteen_fg, backyard=backyard_fg)
