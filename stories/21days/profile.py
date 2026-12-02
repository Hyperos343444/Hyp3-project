"""Channel profile picture 800x800 for 'หนังสั้นตัวก้าง' (shown cropped to a circle)."""
import os
import sys
import math
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
import figure as F  # noqa: E402
from chars import CHARS, hexc  # noqa: E402

N = 800
CHARS['mascot'] = dict(name='', role='', shirt='#f5c542', hair='spiky', scale=1.0, torso_w=1.1,
                       voice=None, color='#f5c542')


def clapper(ctx, x, y, s, ang):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.rectangle(-60, -10, 120, 80); ctx.fill()
    ctx.set_source_rgb(0.95, 0.95, 0.95)
    for k in range(3):
        ctx.rectangle(-50, 12 + k * 18, 100, 4); ctx.fill()
    # hinged top bar, opened
    ctx.save(); ctx.translate(-60, -10); ctx.rotate(-0.45)
    ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.rectangle(0, -22, 122, 22); ctx.fill()
    ctx.set_source_rgb(0.95, 0.95, 0.95)
    for k in range(4):
        ctx.move_to(10 + k * 30, -22); ctx.line_to(26 + k * 30, -22); ctx.line_to(16 + k * 30, 0); ctx.line_to(0 + k * 30, 0)
        ctx.fill()
    ctx.restore()
    ctx.restore()


def render(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, N, N)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, N)
    g.add_color_stop_rgb(0, *hexc('#1b1233')[:3])
    g.add_color_stop_rgb(1, *hexc('#3b1d33')[:3])
    ctx.set_source(g); ctx.paint()
    # spotlight cone
    lg = cairo.LinearGradient(0, 0, 0, N)
    lg.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.35); lg.add_color_stop_rgba(1, 1, 0.92, 0.7, 0.05)
    ctx.set_source(lg)
    ctx.move_to(360, 0); ctx.line_to(440, 0); ctx.line_to(720, N); ctx.line_to(80, N); ctx.close_path(); ctx.fill()
    # yellow ring accent
    ctx.set_source_rgba(*hexc('#f5c542')); ctx.set_line_width(14)
    ctx.arc(400, 400, 372, 0, 2 * math.pi); ctx.stroke()
    # mascot: front-facing stick-figure close-up holding a clapperboard
    ink = (0.13, 0.12, 0.16)
    skin = hexc('#f3d2b3')
    # body / shoulders (yellow shirt) + stick neck
    ctx.set_source_rgba(*hexc('#f5c542'))
    ctx.move_to(250, 800); ctx.curve_to(260, 640, 300, 600, 400, 600)
    ctx.curve_to(500, 600, 540, 640, 550, 800); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*ink); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(400, 560); ctx.line_to(400, 610); ctx.stroke()
    # right arm (viewer's right) raised holding the clapper
    ctx.set_line_width(22)
    ctx.move_to(520, 650); ctx.line_to(610, 560); ctx.line_to(620, 430); ctx.stroke()
    clapper(ctx, 640, 360, 1.35, 0.25)
    ctx.set_source_rgba(*skin); ctx.arc(620, 425, 20, 0, 2 * math.pi); ctx.fill()
    # head
    ctx.set_source_rgba(*skin); ctx.arc(390, 380, 175, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(*ink); ctx.set_line_width(12); ctx.stroke()
    # beret (director)
    ctx.set_source_rgba(*hexc('#c23a2a'))
    ctx.save(); ctx.translate(375, 228); ctx.rotate(-0.18); ctx.scale(1, 0.45)
    ctx.arc(0, 0, 165, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(*ink); ctx.set_line_width(5)
    ctx.move_to(390, 165); ctx.line_to(398, 140); ctx.stroke()
    # eyes (happy arcs), brows, cheeks, big smile
    ctx.set_line_width(13)
    for ex in (320, 460):
        ctx.arc(ex, 375, 28, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
    ctx.set_line_width(10)
    ctx.move_to(285, 318); ctx.line_to(345, 310); ctx.stroke()
    ctx.move_to(435, 310); ctx.line_to(495, 318); ctx.stroke()
    ctx.set_source_rgba(1, 0.45, 0.45, 0.45)
    for ex in (280, 500):
        ctx.arc(ex, 425, 30, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.4, 0.08, 0.12)
    ctx.move_to(320, 430); ctx.curve_to(330, 520, 450, 520, 460, 430); ctx.close_path(); ctx.fill_preserve()
    ctx.set_source_rgb(*ink); ctx.set_line_width(10); ctx.stroke()
    ctx.set_source_rgba(1, 0.55, 0.6, 1)
    ctx.save(); ctx.translate(390, 485); ctx.scale(1, 0.45); ctx.arc(0, 0, 38, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # vignette inside circle
    vg = cairo.RadialGradient(400, 400, 250, 400, 400, 420)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(vg); ctx.paint()
    surf.write_to_png(path)


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else 'profile.png')
