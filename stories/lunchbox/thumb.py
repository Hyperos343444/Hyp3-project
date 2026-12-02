"""YouTube thumbnail 1280x720 for ใครกินข้าวกล่องของฝน?"""
import os
import sys
import math
import cairo
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '21days', 'engine'))
import figure as F  # noqa: E402
import scenes as S  # noqa: E402
import text as T  # noqa: E402
from chars import hexc  # noqa: E402

W, H = 1920, 1080


def render(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    cam = (440, -140, 2.85)
    ctx.translate(W / 2, H / 2); ctx.scale(cam[2], cam[2]); ctx.translate(-cam[0], -cam[1])
    S.classroom(ctx, cam, 0, tod='morning')
    # characters (right side): Bank shocked, Fon crying with empty box, Ton investigating
    F.draw_figure(ctx, 'bank', 598, 0.2 * 55, 1.0, 1, F.POSES['shrug'], 'scared')
    pose = F.P(shL=55, elL=50, shR=60, elR=45, head=18)
    J = F.draw_figure(ctx, 'fon', 712, 0.6 * 55, 1.06, -1, pose, 'cry', extra=None)
    hx = 712 - (J['handL'][0] + J['handR'][0]) / 2 * 1.06
    hy = 0.6 * 55 + (J['handL'][1] + J['handR'][1]) / 2 * 1.06
    S.rect(ctx, hx - 20, hy - 14, 40, 14, hexc('#ff7eb0'))
    S.rect(ctx, hx - 17, hy - 12, 34, 4, hexc('#fff4f8'))
    F.draw_figure(ctx, 'ton', 470, 1.2 * 55, 1.14, 1, F.POSES['magnify'], 'determined', extra='magnify')
    ctx.identity_matrix()
    g = cairo.LinearGradient(0, 0, W * 0.6, 0)
    g.add_color_stop_rgba(0, 0.05, 0.03, 0.1, 0.93)
    g.add_color_stop_rgba(0.7, 0.05, 0.03, 0.1, 0.6)
    g.add_color_stop_rgba(1, 0.05, 0.03, 0.1, 0.0)
    ctx.set_source(g); ctx.paint()
    vg = cairo.RadialGradient(W * 0.65, H / 2, H * 0.3, W * 0.65, H / 2, H * 1.1)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    ctx.set_source(vg); ctx.paint()

    def put(parts, size, x, y, outline=9):
        s = T.text_surface(parts, size=size, weight='Bold', outline=outline, maxw=1800, align='left')
        T.blit(ctx, s, x, y)

    put([('ใครกิน', '#ffffff')], 200, 60, 60)
    put([('ข้าวกล่อง', '#ff7eb0')], 175, 60, 300)
    put([('ของฝน?', '#f5c542')], 175, 60, 520)
    # big question mark
    q = T.text_surface([('?', '#ff4d4d')], size=330, weight='Bold', outline=12)
    T.blit(ctx, q, 1380, 20)
    ctx.set_source_rgba(0.84, 0.23, 0.23, 1)
    ctx.rectangle(70, 830, 610, 110); ctx.fill()
    put([('ห้องล็อก แต่ข้าวหาย!', '#ffffff')], 62, 90, 836, outline=0)
    surf.write_to_png(path)
    Image.open(path).convert('RGB').resize((1280, 720), Image.LANCZOS).save(path.replace('.png', '.jpg'), quality=92)
    os.remove(path)


if __name__ == '__main__':
    render(sys.argv[1])
