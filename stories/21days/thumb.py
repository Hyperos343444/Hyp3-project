"""YouTube thumbnail (1280x720) for 21 วันสู่สนามแห่งความฝัน."""
import os
import sys
import math
import cairo
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
import figure as F  # noqa: E402
import scenes as S  # noqa: E402
import text as T  # noqa: E402

W, H = 1920, 1080


def render_scene(path, ep_label):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    cam = (2860, -150, 1.75)
    ctx.translate(W / 2, H / 2)
    ctx.scale(cam[2], cam[2])
    ctx.translate(-cam[0], -cam[1])
    S.field(ctx, cam, 0.0, tod='evening')
    # coach behind, team in a determined line (right half of frame)
    F.draw_figure(ctx, 'phop', 3250, -1.3 * 55, 0.88, -1, F.POSES['crossed'], 'smile')
    team = [('mix', 2810, 'smile', 'stand'), ('james', 2900, 'determined', 'fist'),
            ('boss', 3000, 'smirk', 'crossed'), ('tae', 3105, 'happy', 'gk_ready'),
            ('phum', 3205, 'determined', 'fist')]
    for cid, x, e, p in team:
        F.draw_figure(ctx, cid, x, 0.35 * 55, 1.04, -1, F.POSES[p], e)
    # captain in front, close to camera, ball at his foot
    F.draw_figure(ctx, 'non', 2990, 1.5 * 55, 1.2, -1, F.POSES['point'], 'determined')
    ctx.set_source_rgb(0.98, 0.98, 0.98)
    ctx.arc(2958, 1.5 * 55 - 13, 13, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_line_width(2); ctx.stroke()
    for k in range(5):
        a = k * 2 * math.pi / 5
        ctx.arc(2958 + math.cos(a) * 10, 1.5 * 55 - 13 + math.sin(a) * 10, 2.6, 0, 2 * math.pi); ctx.fill()
    ctx.identity_matrix()
    # warm grade + left darkening for text
    ctx.set_operator(cairo.OPERATOR_MULTIPLY)
    ctx.set_source_rgb(1.0, 0.9, 0.78); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    g = cairo.LinearGradient(0, 0, W * 0.55, 0)
    g.add_color_stop_rgba(0, 0.02, 0.03, 0.08, 0.92)
    g.add_color_stop_rgba(0.75, 0.02, 0.03, 0.08, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.03, 0.08, 0.0)
    ctx.set_source(g); ctx.paint()
    vg = cairo.RadialGradient(W * 0.6, H / 2, H * 0.3, W * 0.6, H / 2, H * 1.1)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    ctx.set_source(vg); ctx.paint()

    def put(parts, size, x, y, weight='Bold', outline=8):
        s = T.text_surface(parts, size=size, weight=weight, outline=outline, maxw=1800, align='left')
        T.blit(ctx, s, x, y)
        return s

    put([('21', '#f5c542')], 330, 50, 20)
    put([('วัน', '#ffffff')], 200, 470, 120)
    put([('สู่สนาม', '#ffffff')], 150, 60, 400)
    put([('แห่งความฝัน', '#ffffff')], 150, 60, 580)
    # episode badge
    ctx.set_source_rgba(0.84, 0.23, 0.23, 1)
    ctx.rectangle(80, 830, 560, 120); ctx.fill()
    put([(ep_label, '#ffffff')], 72, 100, 832, outline=0)
    surf.write_to_png(path)
    im = Image.open(path).convert('RGB').resize((1280, 720), Image.LANCZOS)
    im.save(path.replace('.png', '.jpg'), quality=92)
    os.remove(path)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'thumb_ep1.png'
    render_scene(out, sys.argv[2] if len(sys.argv) > 2 else 'EP.1 รวมทีม')
