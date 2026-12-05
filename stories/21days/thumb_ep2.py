"""EP.2 thumbnail (spoiler-free): our team squares up to the ม.6 seniors before kick-off."""
import os
import sys
import cairo
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
import figure as F  # noqa: E402
import scenes as S  # noqa: E402
import text as T  # noqa: E402

W, H = 1920, 1080


def render(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    cam = (1957, -195, 1.6)
    ctx.translate(W / 2, H / 2); ctx.scale(cam[2], cam[2]); ctx.translate(-cam[0], -cam[1])
    S.field(ctx, cam, 0, tod='afternoon')
    # seniors (right, yellow) — bigger, confident
    for cid, x, d, pose, e in [('sr3', 2470, -0.6, 'crossed', 'smirk'), ('sr1', 2390, -0.2, 'crossed', 'smirk'),
                               ('sr2', 2550, 0.0, 'hips', 'smirk')]:
        F.draw_figure(ctx, cid, x, d * 55, 1.0, -1, F.POSES[pose], e)
    F.draw_figure(ctx, 'pete', 2310, 0.5 * 55, 1.08, -1, F.POSES['crossed'], 'smirk')
    # our team (left) — smaller, nervous but determined
    for cid, x, d, pose, e in [('tae', 1920, -0.5, 'stand', 'scared'), ('james', 2000, -0.1, 'stand', 'worried'),
                               ('phum', 1870, 0.2, 'stand', 'worried'), ('boss', 2060, -0.6, 'crossed', 'angry')]:
        F.draw_figure(ctx, cid, x, d * 55, 1.0, 1, F.POSES[pose], e)
    F.draw_figure(ctx, 'non', 2160, 0.6 * 55, 1.06, 1, F.POSES['fist'], 'determined')
    ctx.identity_matrix()
    # versus spark between the captains
    ctx.set_source_rgba(1, 0.85, 0.2, 0.9)
    cx, cy = 1405, 560
    for k in range(10):
        import math
        a = k * math.pi / 5
        ctx.move_to(cx, cy)
        ctx.line_to(cx + math.cos(a) * 60, cy + math.sin(a) * 60)
    ctx.set_line_width(6); ctx.stroke()
    g = cairo.LinearGradient(0, 0, W * 0.52, 0)
    g.add_color_stop_rgba(0, 0.03, 0.04, 0.1, 0.93)
    g.add_color_stop_rgba(0.7, 0.03, 0.04, 0.1, 0.55)
    g.add_color_stop_rgba(1, 0.03, 0.04, 0.1, 0.0)
    ctx.set_source(g); ctx.paint()

    def put(parts, size, x, y, outline=10):
        s = T.text_surface(parts, size=size, weight='Bold', outline=outline, maxw=1900, align='left')
        T.blit(ctx, s, x, y)

    put([('เจอรุ่นพี่', '#ffffff')], 150, 60, 70)
    put([('ม.6', '#ffe066')], 270, 50, 250)
    put([('ไหวเหรอ?', '#ff6b6b')], 150, 60, 590)
    ctx.set_source_rgba(0.84, 0.23, 0.23, 1)
    ctx.rectangle(70, 860, 720, 100); ctx.fill()
    put([('EP.2 พื้นฐานที่ไม่ง่าย', '#ffffff')], 62, 90, 862, outline=0)
    surf.write_to_png(path)
    Image.open(path).convert('RGB').resize((1280, 720), Image.LANCZOS).save(path.replace('.png', '.jpg'), quality=92)
    os.remove(path)


if __name__ == '__main__':
    render(sys.argv[1])
