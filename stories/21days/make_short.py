"""Vertical YouTube Short (1080x1920) teaser cut from the full episode, pointing viewers to the channel."""
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'engine', 'fonts')


def font(sz, w='Bold'):
    return ImageFont.truetype(os.path.join(FD, f'Kanit-{w}.ttf'), sz, layout_engine=ImageFont.Layout.RAQM)


def centered(d, y, text, f, fill, stroke=8):
    w = d.textlength(text, font=f)
    d.text(((1080 - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def overlay(path, hook, series):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    centered(d, 250, hook, font(78), '#ffffff')
    centered(d, 360, series, font(46, 'SemiBold'), '#f5c542', 6)
    # CTA pill
    d.rounded_rectangle((170, 1330, 910, 1440), 55, fill=(214, 58, 58, 240))
    centered(d, 1343, '▶ ดูคลิปเต็มในช่อง', font(60), '#ffffff', 0)
    im.save(path)


def endcard(path, thumb, series, question='อยากรู้ว่าทีมนี้จะไปถึงไหน?'):
    im = Image.new('RGB', (1080, 1920), (16, 12, 30))
    d = ImageDraw.Draw(im)
    centered(d, 430, question, font(64), '#ffffff')
    t = Image.open(thumb).convert('RGB').resize((960, 540))
    im.paste(t, (60, 600))
    centered(d, 1200, 'ดูคลิปเต็มได้ที่ช่อง', font(66), '#ffffff')
    centered(d, 1295, 'หนังสั้นตัวก้าง', font(110), '#f5c542', 10)
    centered(d, 1460, series, font(44, 'SemiBold'), '#c9c2dd', 4)
    im.save(path)


def main(src, thumb, out, work, segs, hook, series, end_audio, question='อยากรู้ว่าทีมนี้จะไปถึงไหน?'):
    os.makedirs(work, exist_ok=True)
    ov = os.path.join(work, 'overlay.png')
    ec = os.path.join(work, 'endcard.png')
    overlay(ov, hook, series)
    endcard(ec, thumb, series, question)
    parts = []
    for i, (a, b) in enumerate(segs):
        p = os.path.join(work, f'seg{i}.mp4')
        # 16:9 frame -> centre crop 1600x1080 -> 1080x729, over a blurred fill background
        vf = ('[0:v]split[a][b];'
              '[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,'
              'eq=brightness=-0.18[bg];'
              '[b]crop=1600:1080,scale=1080:729[fg];'
              '[bg][fg]overlay=0:(1920-729)/2-40[v0];'
              '[v0][1:v]overlay=0:0,format=yuv420p,'
              f'fade=t=in:st=0:d=0.15,fade=t=out:st={b - a - 0.15:.2f}:d=0.15[v]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', src, '-i', ov,
                        '-filter_complex', vf, '-map', '[v]', '-map', '0:a',
                        '-af', f'afade=t=in:st=0:d=0.08,afade=t=out:st={b - a - 0.12:.2f}:d=0.12',
                        '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                        '-c:a', 'aac', '-ar', '48000', '-ac', '2', p], check=True)
        parts.append(p)
    p = os.path.join(work, 'end.mp4')
    a, b = end_audio
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(b - a), '-i', ec,
                    '-ss', str(a), '-t', str(b - a), '-i', src, '-map', '0:v', '-map', '1:a',
                    '-vf', f'format=yuv420p,fade=t=in:st=0:d=0.3', '-r', '24',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-ar', '48000', '-ac', '2',
                    '-shortest', p], check=True)
    parts.append(p)
    lst = os.path.join(work, 'list.txt')
    with open(lst, 'w') as fh:
        for q in parts:
            fh.write(f"file '{q}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', '-movflags', '+faststart', out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(HERE, '..', '..'))
    main(src=os.path.join(root, 'videos', '21days_ep1.mp4'),
         thumb=os.path.join(root, 'branding', '21days_ep1_thumbnail.jpg'),
         out=os.path.join(root, 'videos', '21days_ep1_short.mp4'),
         work=sys.argv[1] if len(sys.argv) > 1 else '/tmp/short_work',
         segs=[(45.6, 52.0), (147.0, 153.8), (156.9, 170.2), (237.5, 246.4), (263.8, 269.5), (271.0, 273.6)],
         hook='ทีมที่ไม่มีใครเก่งสักคน',
         series='21 วันสู่สนามแห่งความฝัน · EP.1',
         end_audio=(454.7, 459.7))
