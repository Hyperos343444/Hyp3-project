"""EP.2 thumbnail: beaten 0-6, sitting in the rain."""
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
    cam = (2120, -130, 2.3)
    ctx.translate(W / 2, H / 2); ctx.scale(cam[2], cam[2]); ctx.translate(-cam[0], -cam[1])
    S.field(ctx, cam, 0, tod='rain')
    F.draw_figure(ctx, 'phop', 2420, -0.6 * 55, 0.95, -1, F.POSES['sad'], 'sad')
    row = [('mix', 2330, 'sad'), ('tae', 2250, 'scared'), ('boss', 2170, 'angry'), ('james', 2090, 'cry'),
           ('phum', 2010, 'sad')]
    for cid, x, e in row:
        F.draw_figure(ctx, cid, x, 0.15 * 55, 1.0, 1, F.POSES['sit_ground_sad'], e)
    F.draw_figure(ctx, 'non', 2475, 1.3 * 55, 1.12, -1, F.POSES['sad'], 'cry')
    ctx.identity_matrix()
    ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.set_source_rgb(0.78, 0.82, 0.9); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source_rgba(0.8, 0.85, 0.95, 0.35); ctx.set_line_width(2)
    for i in range(260):
        x = (i * 137.3) % (W + 200) - 100
        y = (i * 71.7 * 3) % (H + 100) - 50
        ctx.move_to(x, y); ctx.line_to(x - 10, y + 40)
    ctx.stroke()
    g = cairo.LinearGradient(0, 0, W * 0.55, 0)
    g.add_color_stop_rgba(0, 0.03, 0.04, 0.08, 0.92)
    g.add_color_stop_rgba(0.7, 0.03, 0.04, 0.08, 0.55)
    g.add_color_stop_rgba(1, 0.03, 0.04, 0.08, 0.0)
    ctx.set_source(g); ctx.paint()

    def put(parts, size, x, y, outline=10):
        s = T.text_surface(parts, size=size, weight='Bold', outline=outline, maxw=1900, align='left')
        T.blit(ctx, s, x, y)

    put([('โดนถล่ม', '#ffffff')], 150, 60, 60)
    put([('0 - 6', '#ff4d4d')], 300, 50, 230)
    put([('ทีมนี้จะไปรอดไหม?', '#f5c542')], 92, 60, 620)
    ctx.set_source_rgba(0.84, 0.23, 0.23, 1)
    ctx.rectangle(70, 830, 720, 110); ctx.fill()
    put([('EP.2 พื้นฐานที่ไม่ง่าย', '#ffffff')], 66, 90, 834, outline=0)
    surf.write_to_png(path)
    Image.open(path).convert('RGB').resize((1280, 720), Image.LANCZOS).save(path.replace('.png', '.jpg'), quality=92)
    os.remove(path)


if __name__ == '__main__':
    render(sys.argv[1])
