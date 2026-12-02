"""Channel banner 2560x1440 for the channel 'หนังสั้นตัวก้าง'.
Text stays inside YouTube's mobile safe area (1546x423 centred)."""
import os
import sys
import math
import random
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
import figure as F  # noqa: E402
import text as T  # noqa: E402
from chars import hexc  # noqa: E402

W, H = 2560, 1440
FLOOR = 1080


def curtain(ctx, x0, x1, side):
    for i in range(9):
        f = i / 8
        x = x0 + (x1 - x0) * f
        g = cairo.LinearGradient(x - 40, 0, x + 40, 0)
        g.add_color_stop_rgba(0, 0.35, 0.04, 0.07, 1)
        g.add_color_stop_rgba(0.5, 0.62, 0.1, 0.13, 1)
        g.add_color_stop_rgba(1, 0.3, 0.03, 0.06, 1)
        ctx.set_source(g)
        ctx.move_to(x - 42, 0)
        ctx.line_to(x + 42, 0)
        sway = 30 * side * (1 - f)
        ctx.curve_to(x + 42, 500, x + 42 + sway, 900, x + 46 + sway * 1.4, H)
        ctx.line_to(x - 46 + sway * 1.4, H)
        ctx.curve_to(x - 42 + sway, 900, x - 42, 500, x - 42, 0)
        ctx.fill()


def magnifier(ctx, x, y, s, d=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(d, 1); ctx.translate(-x, -y)
    _mag(ctx, x, y, s)
    ctx.restore()


def _mag(ctx, x, y, s):
    ctx.set_source_rgba(*hexc('#c99a4a'))
    ctx.set_line_width(7 * s)
    ctx.move_to(x, y); ctx.line_to(x + 22 * s, y - 22 * s); ctx.stroke()
    ctx.arc(x + 38 * s, y - 38 * s, 22 * s, 0, 2 * math.pi)
    ctx.set_source_rgba(0.6, 0.8, 1, 0.35); ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#c99a4a')); ctx.set_line_width(6 * s); ctx.stroke()


def ball(ctx, x, y, r):
    ctx.set_source_rgb(0.98, 0.98, 0.98)
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_line_width(r * 0.12); ctx.stroke()
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        ctx.arc(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, r * 0.2, 0, 2 * math.pi); ctx.fill()
    ctx.arc(x, y, r * 0.28, 0, 2 * math.pi); ctx.fill()


def render(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc('#120d24')[:3])
    g.add_color_stop_rgb(0.65, *hexc('#2a1838')[:3])
    g.add_color_stop_rgb(1, *hexc('#3b2030')[:3])
    ctx.set_source(g); ctx.paint()
    # back wall glow behind title
    rg = cairo.RadialGradient(W / 2, 690, 50, W / 2, 690, 900)
    rg.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.35)
    rg.add_color_stop_rgba(1, 1, 0.75, 0.4, 0)
    ctx.set_source(rg); ctx.paint()
    # spotlights
    for sx, tx in ((700, 450), (1860, 2120), (1280, 1280)):
        lg = cairo.LinearGradient(0, 0, 0, FLOOR)
        lg.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.22)
        lg.add_color_stop_rgba(1, 1, 0.95, 0.8, 0.04)
        ctx.set_source(lg)
        ctx.move_to(sx - 30, 0); ctx.line_to(sx + 30, 0)
        ctx.line_to(tx + 300, FLOOR); ctx.line_to(tx - 300, FLOOR); ctx.close_path(); ctx.fill()
    # dust
    rnd = random.Random(4)
    for _ in range(160):
        ctx.set_source_rgba(1, 0.95, 0.8, rnd.random() * 0.35)
        ctx.arc(rnd.random() * W, rnd.random() * FLOOR, rnd.random() * 2.4, 0, 2 * math.pi); ctx.fill()
    # stage floor
    fg = cairo.LinearGradient(0, FLOOR, 0, H)
    fg.add_color_stop_rgb(0, *hexc('#5a3a28')[:3])
    fg.add_color_stop_rgb(1, *hexc('#24160f')[:3])
    ctx.set_source(fg); ctx.rectangle(0, FLOOR, W, H - FLOOR); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.set_line_width(3)
    for i in range(-20, 40):
        ctx.move_to(W / 2 + i * 90, FLOOR); ctx.line_to(W / 2 + i * 260, H)
    ctx.stroke()
    ctx.set_source_rgba(1, 0.85, 0.6, 0.5); ctx.rectangle(0, FLOOR - 3, W, 5); ctx.fill()
    for cx in (450, 2120):
        ctx.save(); ctx.translate(cx, FLOOR + 14); ctx.scale(1, 0.16)
        pg = cairo.RadialGradient(0, 0, 0, 0, 0, 420)
        pg.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.45); pg.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
        ctx.set_source(pg); ctx.arc(0, 0, 420, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    # curtains
    curtain(ctx, -40, 230, 1)
    ctx.save(); ctx.translate(W, 0); ctx.scale(-1, 1); curtain(ctx, -40, 230, 1); ctx.restore()
    ctx.set_source_rgba(*hexc('#7a1018')); ctx.rectangle(0, 0, W, 70); ctx.fill()
    for i in range(0, W, 120):
        ctx.arc(i + 60, 70, 60, 0, math.pi); ctx.fill()

    # --- characters: sports on the left, mystery/comedy on the right
    S = 1.75
    F.draw_figure(ctx, 'phum', 330, FLOOR, S * 0.95, 1, F.jump_pose(0.5), 'laugh')
    F.draw_figure(ctx, 'non', 560, FLOOR, S, 1, F.kick_pose(0.5), 'determined')
    ball(ctx, 690, FLOOR - 200, 20)
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(5)
    for k in range(3):
        ctx.move_to(655 - k * 8, FLOOR - 180 + k * 16); ctx.line_to(615 - k * 22, FLOOR - 160 + k * 22)
    ctx.stroke()
    F.draw_figure(ctx, 'girl', 2000, FLOOR, S * 0.95, 1, F.POSES['head_hands'], 'surprised')
    J = F.draw_figure(ctx, 'detective', 2240, FLOOR, S, -1, F.POSES['point'], 'smirk')
    hand = (2240 - J['handR'][0] * S, FLOOR + J['handR'][1] * S)
    magnifier(ctx, hand[0], hand[1], S * 0.9, -1)

    # --- title block (safe area: x 507-2053, y 508-931)
    title = T.text_surface([('หนังสั้น', '#ffffff'), ('ตัวก้าง', '#f5c542')], size=230, weight='Bold',
                           outline=12, maxw=2000)
    T.blit(ctx, title, W / 2 - title.get_width() / 2, 470)
    ctx.set_source_rgba(*hexc('#f5c542')); ctx.rectangle(W / 2 - 420, 790, 840, 6); ctx.fill()
    tag = T.text_surface([('แอนิเมชันเรื่องสั้น · ดราม่า · ตลก · ลึกลับ', '#f3e6d0')], size=64,
                         weight='SemiBold', outline=6, maxw=1500)
    T.blit(ctx, tag, W / 2 - tag.get_width() / 2, 815)
    surf.write_to_png(path)


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else 'banner.png')
