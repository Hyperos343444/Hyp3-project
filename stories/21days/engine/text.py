"""Thai text rendering with Pillow (raqm shaping) -> cairo surfaces."""
import os
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont

FD = os.path.join(os.path.dirname(__file__), 'fonts')
_fonts = {}
_cache = {}
_bufs = []


def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FD, f'Kanit-{weight}.ttf'), size,
                                       layout_engine=ImageFont.Layout.RAQM)
    return _fonts[k]


def pil_to_surface(im):
    im = im.convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3:4] / 255.0
    rgb = a[..., :3] * al
    out = np.empty(a.shape, np.uint8)
    out[..., 0] = rgb[..., 2]
    out[..., 1] = rgb[..., 1]
    out[..., 2] = rgb[..., 0]
    out[..., 3] = a[..., 3]
    h, w = out.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride), np.uint8)
    buf[:, :w * 4] = out.reshape(h, w * 4)
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _bufs.append(buf)
    return surf


def wrap(text, fnt, maxw):
    """Thai has no spaces between words; break on spaces first, then by characters."""
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if fnt.getlength(t) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            while fnt.getlength(cur) > maxw:
                # hard break
                i = len(cur)
                while i > 1 and fnt.getlength(cur[:i]) > maxw:
                    i -= 1
                lines.append(cur[:i])
                cur = cur[i:]
    if cur:
        lines.append(cur)
    return lines


def text_surface(parts, size=46, weight='SemiBold', outline=5, maxw=1500, align='center',
                 line_gap=1.25, shadow=True):
    """parts: list of (text, hexcolor) on one logical line; wraps as a whole."""
    key = (tuple(parts), size, weight, outline, maxw, align)
    if key in _cache:
        return _cache[key]
    f = font(size, weight)
    # build runs -> simple approach: join with colour spans per line
    full = ''.join(t for t, _ in parts)
    lines = wrap(full, f, maxw)
    # map characters to colours
    cols = []
    for t, c in parts:
        cols += [c] * len(t)
    lh = int(size * line_gap)
    widths = [int(f.getlength(l)) for l in lines]
    W = max(widths) + outline * 2 + 20
    H = lh * len(lines) + outline * 2 + int(size * 0.5)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    idx = 0
    # locate each line in full text sequentially
    pos = 0
    for li, l in enumerate(lines):
        start = full.find(l, pos)
        if start < 0:
            start = pos
        pos = start + len(l)
        x0 = (W - widths[li]) // 2 if align == 'center' else outline + 10
        y0 = outline + li * lh
        # split line into colour runs
        runs = []
        for k, ch in enumerate(l):
            c = cols[start + k] if start + k < len(cols) else '#ffffff'
            if runs and runs[-1][1] == c:
                runs[-1][0] += ch
            else:
                runs.append([ch, c])
        x = x0
        for txt, c in runs:
            d.text((x, y0), txt, font=f, fill=c, stroke_width=outline, stroke_fill=(0, 0, 0, 235))
            x += f.getlength(txt)
    surf = pil_to_surface(im)
    _cache[key] = surf
    return surf


def blit(ctx, surf, x, y, alpha=1.0, scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
