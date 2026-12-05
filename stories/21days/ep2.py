"""21 วันสู่สนามแห่งความฝัน — EP.2 พื้นฐานที่ไม่ง่าย (วันที่ 4–8)"""
import os
import sys
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
from film import Scene, Film, card_scene  # noqa: E402
from chars import hexc  # noqa: E402


def C(cid, z=4.4, off=0.0):
    return ('close', cid, z, off)


def M(ids, z=2.1, dy=0):
    return ('med', ids, z, dy)


def ease(to, dur=1.2):
    return dict(to=to, mode='ease', dur=dur)


ORDER = ['non', 'phum', 'james', 'boss', 'tae', 'mix']
scenes = []

# ------------------------------------------------------------------ title + recap
scenes.append(card_scene('21 วันสู่สนามแห่งความฝัน', 'ตอนที่ 2 : พื้นฐานที่ไม่ง่าย', dur=4.5, music='title'))

s = Scene('field', tod='evening', music='keep', amb='field_evening', fade_in=0.8)
for i, cid in enumerate(ORDER):
    s.add(cid, 1800 + i * 100, 0.2 + (i % 2) * 0.2, 1, 'stand', 'determined')
s.add('phop', 2500, 0.2, -1, 'crossed', 'smile')
s.wait(0.8, cam=(2150, -200, 0.75))
s.narr('ตอนที่แล้ว นนท์รวมเพื่อนได้ครบหกคน ทั้งที่ไม่มีใครเก่งเลยสักคน', cam=ease((2150, -170, 1.05), 8))
s.narr('ครูภพรับเป็นโค้ช พร้อมกฎสามข้อ และเวลาที่เหลืออยู่แค่สิบแปดวัน')
s.narr('แต่การฝึกพื้นฐานจริงๆ... เพิ่งจะเริ่มต้นขึ้น')
s.wait(1.0)
scenes.append(s)

scenes.append(card_scene('วันที่ 4', 'เหลือเวลาอีก 18 วัน', dur=2.8, music=None))

# ------------------------------------------------------------------ S1 shooting drill: 0/20
s = Scene('field', tod='afternoon', music='light', amb='field', fade_in=0.4)
s.add('phum', 3330, 0.2, 1, 'stand', 'determined')
s.add('phop', 3050, -0.6, 1, 'clipboard')
s.add('tae', 2880, 0.5, 1, 'stand', 'happy')
s.add('james', 2780, 0.2, 1)
s.add('boss', 2700, -0.3, 1, 'crossed')
s.add('non', 2950, 0.0, 1)
s.add('mix', 2620, 0.4, 1, 'hold_paper')
s.ball(3420, 0.2)
s.wait(1.0, cam=(3300, -180, 1.0))
s.say('phop', 'วันนี้ฝึกยิงประตู คนละยี่สิบลูก เริ่มจากภูมิ', cam=C('phop', 3.4))
s.say('phum', 'ได้ครับ! วันนี้ต้องเข้าสักลูกแหละ', expr='determined', cam=C('phum', 3.6))
SHOTS = [  # target x, d, peak h, end h, flight
    (4080, 0.2, 300, 240, 0.7),
    (4120, -2.2, 90, 20, 0.7),
    (4100, 2.2, 60, 0, 0.75),
    (4060, 0.2, 340, 260, 0.7),
]
for k, (tx, td, hh, h1, fd) in enumerate(SHOTS):
    s.wait(0.2, cam=(3650, -170, 1.25), act={'ball': ('place', 3420, 0.2),
                                             'phum': ('place', 3330, 0.2, 1, 'stand')})
    s.wait(1.9, act={'phum': ('kick', tx, td, hh, fd, dict(h1=h1, after=('roll', tx + 250, td, 0.8)))})
    s.caption(f'{0} / {k + 1}', 1.6, '#ff8a80')
    s.wait(0.4, act={'phum': ('expr', 'worried' if k < 3 else 'sad')})
s.narr('ลูกที่ห้า ลูกที่สิบ ลูกที่สิบห้า...', cam=C('phum', 3.0), act={'phum': ('pose', 'head_hands')})
s.caption('0 / 20', 3.5, '#ff5252')
s.wait(0.6, cam=(3300, -180, 1.0), act={'phum': ('pose', 'sad')})
s.wait(1.2, sfx=['laugh'], act={'boss': [('expr', 'smirk'), ('anim', 'laugh', 1.0, dict(base='crossed'))],
                                 'tae': [('expr', 'laugh'), ('anim', 'laugh', 1.0, dict(base='stand'))],
                                 'james': ('expr', 'laugh')})
s.say('boss', 'ยี่สิบลูก ไม่เข้าสักลูก นี่มันสถิติโลกแล้วมั้ง', expr='smirk', cam=C('boss', 3.4))
s.wait(1.4, cam=C('phum', 4.2), act={'phum': ('expr', 'sad')})
s.wait(0.2, cam=(3300, -180, 1.0), act={'phum': ('walk', 2000, -0.8, dict(speed=0.8))})
s.wait(1.4, act={'tae': ('expr', 'worried'), 'james': ('expr', 'worried')})
s.say('non', 'พวกมึง! ขำอะไรกัน ลืมกฎข้อสามแล้วเหรอ', expr='angry', cam=C('non', 3.4),
      act={'non': ('pose', 'point', -1)})
s.say('tae', 'กู... กูไม่ได้ตั้งใจ', expr='sad', cam=C('tae', 3.6))
s.say('tae', 'เดี๋ยวกูไปตามเอง', expr='determined', act={'tae': ('at', 0.4, ('jog', 1800, 0.0))})
scenes.append(s)

# ------------------------------------------------------------------ S2 bleachers: Tae & Phum
s = Scene('bleachers', tod='afternoon', music='warm', amb='bleachers', fade_in=0.4)
s.add('phum', 0, 0, 1, 'sit_sad', 'sad')
s.add('tae', 900, 0, -1, 'stand', 'worried')
s.wait(1.6, cam=(100, -230, 1.5))
s.wait(0.2, act={'tae': ('walk', 110, 0, dict(face=-1))})
s.wait(4.6, act={'tae': ('at', 4.2, ('pose', 'sit', -1))})
s.say('tae', 'ภูมิ... ขอโทษนะเว้ย ที่กูขำ', expr='sad', cam=M(['phum', 'tae'], 2.0))
s.say('phum', 'ไม่เป็นไรหรอก มันก็ตลกจริงๆ แหละ ยี่สิบลูกไม่เข้าสักลูก', expr='sad', cam=C('phum', 3.6))
s.say('tae', 'รู้ป่ะ ทุกครั้งที่บอลพุ่งมา กูหลับตาทุกที', expr='worried', cam=C('tae', 3.6))
s.say('tae', 'เมื่อคืนกูยังฝันเลยว่า โดนลูกบอลไล่ตามทั้งคืน', expr='scared')
s.wait(0.8, cam=C('phum', 3.6), act={'phum': ('expr', 'smile')})
s.say('tae', 'มึงยิงไม่เข้า กูรับไม่อยู่ เราสองคนนี่เหมาะกันจะตาย', expr='laugh', cam=M(['phum', 'tae'], 2.0))
s.wait(1.0, sfx=[(0.1, 'laugh', 0.5)], act={'phum': [('expr', 'laugh'), ('anim', 'laugh', 0.9, dict(base='sit_sad'))]})
s.say('phum', 'งั้นพรุ่งนี้ กูยิงให้มึงซ้อมรับไหม', expr='smile', act={'phum': ('pose', 'sit')})
s.say('tae', 'ได้! มึงยิงไม่แม่นอยู่แล้ว กูไม่ต้องกลัวโดนหน้า', expr='laugh', cam=C('tae', 3.6))
s.say('phum', 'ไอ้เต้!', expr='laugh', cam=M(['phum', 'tae'], 2.0), sfx=[(0.5, 'laugh', 0.6)])
s.wait(1.6, cam=ease((60, -300, 1.1), 2.5))
scenes.append(s)

scenes.append(card_scene('วันที่ 5', 'เหลือเวลาอีก 17 วัน', dur=2.8, music=None))


# ------------------------------------------------------------------ S3 dive mats
def mats(ctx, t):
    for x0, x1 in ((-175, -35), (35, 175)):
        ctx.set_source_rgba(*hexc('#2f64b8'))
        ctx.move_to(x0, -48); ctx.line_to(x1, -48); ctx.line_to(x1 + 15, 4); ctx.line_to(x0 - 15, 4)
        ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*hexc('#1f4a8e'))
        ctx.rectangle(x0 - 15, 4, x1 - x0 + 30, 9); ctx.fill()


s = Scene('goal_front', tod='morning', music='light', amb='field', fade_in=0.4, props=[('fn', mats)])
s.add('tae', 0, -0.6, 1, 'gk_ready', 'worried')
s.add('phop', 300, -0.3, -1, 'crossed')
s.ball(40, 6.5, 0)
s.wait(1.2, cam=(80, -150, 1.8))
s.say('phop', 'ครูยืมเบาะมาจากโรงยิม ล้มยังไงก็ไม่เจ็บ', cam=C('phop', 3.4))
s.say('phop', 'วันนี้ไม่ต้องรับบอลให้ได้นะเต้ แค่ลืมตาดูบอลให้ได้ก่อน', act={'phop': ('pose', 'point', -1)})
s.say('tae', 'แค่ลืมตา... โอเคครับ', expr='worried', cam=C('tae', 3.2))
s.wait(0.4, cam=(40, -150, 1.8), act={'phop': ('pose', 'crossed')})
# attempt 1: eyes shut, flop the wrong way
s.wait(1.6, act={'ball': ('fly', 110, -0.9, 90, 0.6, dict(result='goal', h1=40)), 'sfx': ('kick', 0.5),
                 'tae': ('at', 0.25, ('anim', 'dive', 0.9, dict(dx=-40)))})
s.wait(0.6, act={'tae': ('expr', 'tired'), 'ball': ('place', 110, -0.9, 0)})
s.say('phop', 'หลับตาอีกแล้ว แล้วพุ่งผิดฝั่งด้วย', expr='smile', cam=C('phop', 3.4), sfx=[(1.2, 'laugh', 0.5)])
s.wait(0.3, cam=(40, -150, 1.8), act={'tae': ('place', 0, -0.6, 1, 'gk_ready'), 'ball': ('place', 40, 6.5, 0)})
s.narr('ลูกแล้วลูกเล่า ภูมิยิงเบาๆ ให้ ส่วนเต้ก็ล้มลงบนเบาะ... ซ้ำแล้วซ้ำอีก')
s.wait(1.6, act={'ball': ('fly', 120, -0.9, 60, 0.7, dict(result='goal', h1=30)), 'sfx': ('kick', 0.4),
                 'tae': ('at', 0.3, ('anim', 'dive', 0.9, dict(dx=50)))})
s.wait(0.5, act={'tae': ('expr', 'surprised'), 'ball': ('place', 120, -0.9, 0)})
s.say('tae', 'เห็นแล้ว! กูเห็นบอล! กูลืมตาได้แล้ว!', expr='laugh', cam=C('tae', 3.0),
      act={'tae': [('anim', 'stand', 0.4), ('anim', 'jump', 0.9, dict(n=2))]})
s.say('phop', 'ยังไม่ได้รับ แต่เมื่อวานยังไม่กล้ามองด้วยซ้ำ', expr='smile', cam=C('phop', 3.4))
s.say('phop', 'นี่แหละ ก้าวแรก', expr='happy')
scenes.append(s)

# ------------------------------------------------------------------ S3b Mix's notebook (day 5, evening)
s = Scene('bleachers', tod='evening', music='warm', amb='bleachers', fade_in=0.4)
s.add('mix', 0, 0, 1, 'hold_paper', 'neutral')
s.add('non', 900, 0, -1, 'stand', 'worried')
s.wait(1.2, cam=(150, -240, 1.4))
s.say('mix', 'นนท์! มาดูนี่หน่อย', expr='smile', act={'mix': ('pose', 'stand')})
s.wait(0.2, act={'non': ('walk', 180, 0, dict(face=-1))})
s.wait(4.6)
s.say('mix', 'เราจดไว้ว่า เวลาบอสได้บอล เขาเลี้ยงคนเดียวประมาณห้าวิ แล้วก็เสียบอลทุกครั้ง', expr='neutral',
      cam=M(['mix', 'non'], 2.0), act={'mix': ('pose', 'hold_paper')})
s.say('mix', 'ถ้าเขาจ่ายให้เพื่อนภายในสองวิ เราน่าจะ...', expr='smile', cam=C('mix', 3.6))
s.say('non', 'ไว้ก่อนเถอะมิกซ์', expr='worried', cam=C('non', 3.6))
s.say('non', 'ตอนนี้กูต้องคิดว่า จะทำยังไงให้ทุกคนเก่งขึ้นให้ทัน', expr='sad')
s.wait(0.2, cam=(150, -240, 1.4), act={'non': ('walk', 1100, 0)})
s.wait(2.6, act={'mix': [('pose', 'sad'), ('expr', 'sad')]})
s.wait(1.8, cam=C('mix', 3.8))
s.narr('มิกซ์ปิดสมุดลงเงียบๆ เขาไม่รู้เลยว่า สิ่งที่เขาจดไว้ จะสำคัญแค่ไหนในวันข้างหน้า',
       cam=ease((150, -300, 1.0), 4))
s.wait(0.8)
scenes.append(s)

scenes.append(card_scene('วันที่ 6', 'เหลือเวลาอีก 16 วัน', dur=2.8, music=None))

# ------------------------------------------------------------------ S3c James and the wall (day 6, morning)
s = Scene('backyard', tod='morning', music='light', amb='field', fade_in=0.4)
s.add('james', -200, 0.4, 1, 'stand', 'determined')
s.ball(-140, 0.4)
s.wait(1.0, cam=(-110, -190, 1.65), label=None)
s.narr('เช้าวันที่หก ก่อนเข้าแถว เจมส์แอบมาซ้อมจ่ายบอลกับกำแพงหลังโรงยิม')
WALL = [(-60, -2.4, False), (-180, -2.4, True), (40, -2.4, False), (-150, -2.4, True), (-140, -2.4, True)]
hits = 0
for k, (wx, wd, good) in enumerate(WALL):
    s.wait(0.2, act={'ball': ('place', -140, 0.4), 'james': ('place', -200, 0.4, 1, 'look_up' if k >= 2 else 'stand')})
    back = ('roll', -150, 0.42, 0.9) if good else ('roll', wx + 260, 1.6, 1.2)
    s.wait(2.4, act={'james': ('kick', wx, wd, 0, 0.6, dict(power=0.6, after=back))}, sfx=[(0.85, 'bounce', 0.6)])
    hits += good
    s.caption(f'กลับมาที่เท้า {hits} / {k + 1}', 1.6, '#9be89b' if good else '#ff8a80')
    if k == 1:
        s.say('james', 'มองก่อน... แล้วค่อยเตะ', expr='determined', cam=C('james', 3.4))
        s.wait(0.2, cam=(-110, -190, 1.65))
s.say('james', 'สามจากห้า... เมื่อวานยังไม่ถึงครึ่งเลยนะเนี่ย', expr='happy', cam=C('james', 3.4),
      act={'james': ('anim', 'jump', 0.8, dict(n=1))})
scenes.append(s)

scenes.append(card_scene('วันที่ 6', 'สองทุ่ม', dur=2.6, music=None))

# ------------------------------------------------------------------ S4 night: Phum alone + Phop's lesson
s = Scene('field', tod='night', music='sad', amb='night', fade_in=0.6)
s.add('phum', 3330, 0.2, 1, 'stand', 'tired')
s.add('phop', 2200, -0.3, 1, 'stand')
s.ball(3420, 0.2)
s.wait(1.4, cam=(3600, -220, 0.9))
s.narr('คืนนั้น ทุกคนกลับบ้านกันหมดแล้ว ยกเว้นคนเดียว', cam=ease((3550, -180, 1.2), 5))
for k, (tx, td, hh, h1) in enumerate([(4110, -2.0, 80, 10), (4070, 0.2, 320, 250)]):
    s.wait(0.2, act={'ball': ('place', 3420, 0.2), 'phum': ('place', 3330, 0.2, 1, 'stand')})
    s.wait(1.9, act={'phum': ('kick', tx, td, hh, 0.7, dict(h1=h1, power=1.3, after=('roll', tx + 250, td, 0.8)))})
s.wait(1.2, cam=C('phum', 3.6), act={'phum': [('pose', 'tired'), ('expr', 'tired')]})
s.wait(0.2, cam=(3000, -180, 1.0), act={'phop': ('walk', 3080, -0.1, dict(face=1))})
s.wait(4.0, label=None)
s.say('phop', 'ดึกแล้วนะภูมิ ยังไม่กลับบ้านอีกเหรอ', cam=M(['phop', 'phum'], 1.8),
      act={'phum': [('pose', 'stand'), ('face', -1), ('expr', 'surprised')]})
s.say('phum', 'ครูภพ... ผมขอซ้อมอีกนิดครับ', expr='sad', cam=C('phum', 3.6))
s.say('phum', 'ผมไม่อยากเป็นตัวถ่วงของทีม', expr='sad')
s.say('phop', 'เธอยิงแรงทุกลูกเลยนะ รู้ตัวไหม', expr='neutral', cam=C('phop', 3.4))
s.say('phop', 'ยิงแรงแต่ไม่ตรง ก็ไม่เข้าประตูหรอก')
s.mus('hope')
s.say('phop', 'ลองใช้ข้างเท้า ยิงเบาๆ ให้ตรงก่อน แล้วมองมุมประตูก่อนเตะ', act={'phop': ('pose', 'point', 1)})
s.wait(0.2, cam=(3650, -170, 1.25), act={'ball': ('place', 3420, 0.2), 'phop': ('place', 3330, 0.2, 1, 'stand'),
                                         'phum': ('place', 3200, -0.4, 1, 'stand')})
s.say('phop', 'ดูนะ ไม่ต้องรีบ', expr='smile')
s.wait(2.4, act={'phop': ('kick', 4030, -0.6, 10, 1.1, dict(power=0.6, result='goal', h1=8))})
s.wait(0.6, act={'phum': ('expr', 'surprised')})
s.say('phum', 'เบาแค่นั้นก็เข้าเหรอครับ', expr='surprised', cam=C('phum', 3.6))
s.say('phop', 'บอลไม่ได้ต้องการความแรง มันต้องการทิศทาง', expr='smile', cam=C('phop', 3.4))
s.say('phop', 'ลองดู สิบลูก', act={'phop': ('walk', 3100, -0.5, dict(face=1))})
s.wait(0.2, cam=(3650, -170, 1.25), act={'ball': ('place', 3420, 0.2), 'phum': ('place', 3330, 0.2, 1, 'stand')})
NIGHT = [(4110, -2.0, 30, 0, False), (4030, 0.6, 10, 8, True), (4120, 2.0, 20, 0, False), (4030, -0.6, 10, 8, True),
         (4030, 0.0, 12, 8, True)]
made = 0
for k, (tx, td, hh, h1, goal) in enumerate(NIGHT):
    s.wait(0.2, act={'ball': ('place', 3420, 0.2), 'phum': ('place', 3330, 0.2, 1, 'stand')})
    opts = dict(power=0.6, h1=h1)
    if goal:
        opts['result'] = 'goal'
    else:
        opts['after'] = ('roll', tx + 200, td, 0.7)
    s.wait(2.0, act={'phum': ('kick', tx, td, hh, 1.0, opts)})
    made += goal
    shown = {0: 1, 1: 3, 2: 5, 3: 8, 4: 10}[k]
    s.caption(f'{made if k < 4 else 3} / {shown}', 1.8, '#9be89b' if goal else '#ff8a80')
    s.wait(0.4, act={'phum': ('expr', 'happy' if goal else 'worried')})
s.wait(0.6, cam=C('phum', 3.6))
s.say('phum', 'สามลูก... จากสิบ', expr='surprised')
s.say('phop', 'เมื่อวานศูนย์จากยี่สิบ วันนี้สามจากสิบ', expr='smile', cam=C('phop', 3.4))
s.say('phop', 'นี่แหละที่ครูเรียกว่า การพัฒนา', expr='happy')
s.say('phum', 'ครับ! พรุ่งนี้ผมจะซ้อมต่อครับ', expr='laugh', cam=C('phum', 3.6),
      act={'phum': ('anim', 'jump', 0.9, dict(n=1))})
s.wait(1.6, cam=ease((3550, -300, 0.8), 3))
scenes.append(s)

scenes.append(card_scene('วันที่ 7', 'เหลือเวลาอีก 15 วัน', dur=2.8, music=None))

# ------------------------------------------------------------------ S5 scrimmage, Boss won't pass
s = Scene('field', tod='afternoon', music='drive', amb='field', fade_in=0.4)
# team A (attacking right): boss, james, phum ; team B: non, mix, tae (gk at right goal)
s.add('boss', 2600, 0.2, 1, 'ready', 'determined')
s.add('james', 2700, 1.4, 1)
s.add('phum', 2900, -1.0, 1)
s.add('non', 3150, 0.3, -1, 'ready')
s.add('mix', 3400, 0.9, -1, 'ready')
s.add('tae', 3920, 0.1, -1, 'gk_ready')
s.add('phop', 2300, -1.3, 1, 'clipboard')
s.ball(2640, 0.2)
s.wait(0.6, cam=(3050, -180, 0.85), sfx=['whistle'])
s.narr('วันที่เจ็ด ครูภพแบ่งทีมเล่นกันเองสามต่อสาม')
s.wait(1.7, act={'boss': ('run', 3080, 0.25, dict(face=1)), 'ball': ('dribble', 'boss'),
                 'james': ('run', 3250, 1.5, dict(face=-1)), 'phum': ('jog', 3300, -1.0)})
s.wait(0.2, cam=(3100, -180, 1.1))
s.say('james', 'บอส! ว่าง! จ่ายมาเลย!', expr='determined', cam=C('james', 3.6))
s.wait(0.2, cam=(3100, -180, 1.1))
s.wait(1.4, act={'boss': ('run', 3300, 0.25, dict(face=1)), 'ball': ('dribble', 'boss'),
                 'non': ('at', 0.5, ('anim', 'tackle', 0.6, dict(dx=40, end='stand'))),
                 'mix': ('at', 0.7, ('walk', 3330, 0.4, dict(face=-1)))})
s.wait(1.2, act={'ball': ('roll', 3000, 0.5, 1.0), 'sfx': ('kick', 0.5),
                 'boss': ('anim', 'stumble', 0.8, dict(end='stand'))})
s.wait(0.6, sfx=['whistle_short'], act={'phop': ('pose', 'whistle')})
s.say('non', 'บอส! เจมส์ว่างอยู่ ทำไมไม่จ่าย!', expr='angry', cam=C('non', 3.4))
s.say('boss', 'จ่ายไปก็เสียบอล มันจ่ายไม่ตรง', expr='angry', cam=C('boss', 3.4))
s.wait(1.2, cam=C('james', 3.8), act={'james': [('expr', 'sad'), ('pose', 'sad')]})
s.say('non', 'แล้วมึงจะเลี้ยงคนเดียวไปทั้งทัวร์นาเมนต์เลยเหรอ', expr='angry', cam=M(['boss', 'non'], 1.9))
s.say('boss', 'อย่ามาสั่งกู มึงไม่ใช่โค้ช', expr='angry', cam=C('boss', 3.6), act={'boss': ('pose', 'push')})
s.say('non', 'แต่กูเป็นกัปตัน!', expr='angry', cam=C('non', 3.6))
s.wait(0.5, sfx=['whistle'], cam=(3100, -180, 1.0), act={'phop': ('walk', 2950, -0.6, dict(face=1, pose='whistle'))})
s.wait(2.4)
s.say('phop', 'พอแล้วทั้งคู่', expr='neutral', cam=C('phop', 3.4), act={'phop': ('pose', 'stand')})
s.say('phop', 'พรุ่งนี้ ครูนัดรุ่นพี่ ม.หก มาเตะกระชับมิตรกับเรา')
s.say('phop', 'แล้วเราจะได้รู้ ว่าทีมเราอยู่ตรงไหนจริงๆ')
s.wait(1.6, cam=(3100, -180, 1.0), act={'boss': ('walk', 4400, 0.25), 'non': ('expr', 'worried')})
scenes.append(s)

scenes.append(card_scene('วันที่ 8', 'กระชับมิตร vs รุ่นพี่ ม.6', dur=2.8, music=None))

# ------------------------------------------------------------------ S6 the friendly: 0-6
s = Scene('field', tod='afternoon', music='tense', amb='field', fade_in=0.4)
us = [('tae', 150, 0.1), ('boss', 700, 0.4), ('non', 1100, -0.2), ('james', 1300, 0.8), ('phum', 1700, 0.1)]
them = [('pete', 2250, 0.2), ('sr1', 2500, -0.4), ('sr2', 2600, 0.8), ('sr3', 2900, 0.1), ('sr4', 3850, 0.1)]
for cid, x, d in us:
    s.add(cid, x, d, 1, 'gk_ready' if cid == 'tae' else 'ready', 'determined')
for cid, x, d in them:
    s.add(cid, x, d, -1, 'gk_ready' if cid == 'sr4' else 'stand', 'smirk')
s.add('mix', -420, -1.6, 1, 'stand', 'worried')
s.add('phop', -260, -1.6, 1, 'crossed')
s.wait(0.8, cam=(2000, -200, 0.7), label=['pete'])
s.say('pete', 'น้องๆ เล่นสนุกๆ นะ ไม่ต้องเกร็ง พี่ไม่เล่นแรงหรอก', expr='smirk', cam=C('pete', 3.4))
s.say('non', 'ไม่ต้องออมมือครับพี่ เราอยากรู้ว่าตัวเองอยู่ตรงไหน', expr='determined', cam=C('non', 3.4))
s.wait(0.4, cam=(1500, -190, 0.8), sfx=['whistle'], act={'ball': ('place', 1900, 0.2)})
# goal 1: Boss dribbles alone, loses it, Pete scores past frozen Tae
s.wait(0.2, act={'boss': ('place', 1850, 0.2, 1, 'ready'), 'ball': ('dribble', 'boss')})
s.wait(1.4, act={'boss': ('run', 2150, 0.2, dict(face=1)), 'ball': ('dribble', 'boss')})
s.wait(0.6, act={'pete': ('anim', 'tackle', 0.5, dict(dx=30, end='ready')), 'ball': ('at', 0.2, ('roll', 1650, 0.3, 0.6)),
                 'boss': ('at', 0.2, ('anim', 'stumble', 0.6, dict(end='stand')))})
s.wait(1.6, act={'pete': ('run', 600, 0.3, dict(face=-1)), 'ball': ('at', 0.5, ('dribble', 'pete'))}, cam=(1000, -190, 0.8))
s.wait(1.4, act={'pete': ('kick', -30, 0.1, 120, 0.5, dict(result='goal', h1=70, end='cheer')),
                 'tae': ('at', 0.2, ('anim', 'duck', 0.6, dict(end='cover')))})
s.caption('ม.6   1 - 0   ทีมเรา', 2.6, '#ffe066')
s.wait(1.8, act={'tae': ('expr', 'scared'), 'boss': ('expr', 'angry')})
# goal 2: James' pass goes astray
s.wait(0.2, cam=(1700, -190, 0.85), act={'ball': ('place', 1340, 0.8), 'james': ('place', 1300, 0.8, 1, 'ready'),
                                         'pete': ('place', 1550, 1.4, -1, 'ready'), 'tae': ('place', 150, 0.1, 1, 'gk_ready'),
                                         'sr1': ('place', 1500, -0.3, -1, 'ready'), 'boss': ('place', 1000, 0.3, 1, 'ready')})
s.wait(1.5, act={'james': ('kick', 1700, 1.6, 0, 0.8, dict(power=0.6))})
s.wait(1.4, act={'pete': ('run', 1680, 1.6, dict(face=1)), 'james': ('expr', 'scared')})
s.wait(0.2, act={'pete': ('place', 900, 0.4, -1, 'stand'), 'ball': ('place', 860, 0.4)}, cam=(500, -190, 1.0))
s.wait(1.4, act={'pete': ('kick', -30, -0.2, 60, 0.5, dict(result='goal', h1=40, end='cheer')),
                 'tae': ('at', 0.3, ('anim', 'dive', 0.8, dict(dx=50)))})
s.caption('ม.6   2 - 0   ทีมเรา', 2.6, '#ffe066')
s.wait(1.8, act={'james': ('expr', 'sad')})
s.say('mix', 'ครูครับ... พี่ๆ เขาไม่ได้วิ่งเร็วกว่าเราเลยนะ', expr='worried', cam=C('mix', 3.6))
s.say('mix', 'แต่เขาจ่ายบอลสั้นๆ ต่อกันเป็นสามเหลี่ยม เราเลยวิ่งไล่บอลกันทั้งทีม', expr='neutral')
s.say('phop', 'เธอเห็นแบบนั้นเหรอ... จำสิ่งที่เห็นไว้ให้ดีนะมิกซ์', expr='neutral', cam=C('phop', 3.4))
s.mus('pressure')
s.narr('จากนั้น... ทุกอย่างก็ยิ่งแย่ลง', cam=(1500, -190, 0.75), act={'tae': ('place', 150, 0.1, 1, 'gk_ready'),
                                                                   'ball': ('place', 600, 0.3)})
for k, (who, tx, td) in enumerate([('sr1', -30, -0.3), ('sr3', -30, 0.5), ('pete', -30, 0.0), ('sr2', -30, 0.3)]):
    s.wait(0.15, act={who: ('place', 520, 0.2, -1, 'stand'), 'ball': ('place', 480, 0.2),
                      'tae': ('place', 150, 0.1, 1, 'gk_ready')}, cam=(400, -190, 1.0))
    s.wait(1.2, act={who: ('kick', tx, td, 70 + k * 20, 0.45, dict(result='goal', h1=50, end='cheer')),
                     'tae': ('at', 0.25, ('anim', 'dive' if k % 2 else 'duck', 0.7, dict(dx=40)))})
    s.caption(f'ม.6   {k + 3} - 0   ทีมเรา', 1.4, '#ffe066')
s.wait(0.6, cam=C('non', 3.4), act={'non': [('pose', 'head_hands'), ('expr', 'angry')]})
s.say('non', 'ทุกคนตั้งใจหน่อยดิวะ!', expr='angry')
s.wait(1.0, sfx=['whistle'], cam=(1500, -190, 0.8),
       act={'pete': ('place', 1500, 0.2, -1, 'stand'), 'tae': ('pose', 'sit_ground_sad')})
s.caption('จบเกม   ม.6   6 - 0   ทีมเรา', 3.5, '#ff5252')
s.wait(2.0)
s.wait(0.2, act={'pete': ('walk', 1350, 0.2, dict(face=-1)), 'non': ('place', 1250, 0.2, 1, 'stand')},
       cam=M(['non', 'pete'], 1.9))
s.wait(1.6)
s.say('pete', 'พื้นฐานยังไม่มีเลยนะน้อง', expr='neutral', cam=C('pete', 3.4))
s.say('pete', 'อีกสองอาทิตย์จะไปแข่งระดับจังหวัดจริงเหรอ', expr='smirk')
s.wait(1.8, cam=C('non', 4.4), act={'non': ('expr', 'sad')}, sfx=['heartbeat'])
scenes.append(s)

# ------------------------------------------------------------------ S7 rain on the bench
s = Scene('field', tod='rain', music='sad', amb='rain', fade_in=0.8, fade_out=1.2)
for i, cid in enumerate(ORDER):
    s.add(cid, 1750 + i * 95, 0.2 + (i % 2) * 0.25, 1, 'sit_ground_sad', 'sad')
s.add('phop', 2420, 0.0, -1, 'stand', 'sad')
s.wait(3.0, cam=(2100, -180, 0.9))
s.narr('หกต่อศูนย์', cam=ease((2050, -150, 1.3), 7))
s.narr('ไม่มีใครพูดอะไร มีแต่เสียงฝนที่เริ่มตกลงมา')
s.wait(2.0, cam=C('non', 3.4))
s.say('non', 'ขอโทษนะ... ที่กูพาพวกมึงมาขายหน้า', expr='sad')
s.wait(2.4, cam=(2100, -160, 1.15))
s.say('boss', 'ก็บอกแล้วไง ว่าทีมนี้ไปไม่รอด', expr='angry', cam=C('boss', 3.4),
      act={'boss': ('at', 1.5, ('pose', 'stand'))})
s.wait(0.6, act={'boss': ('walk', 3200, 0.45)}, cam=(2300, -170, 1.0))
s.wait(3.0, act={'james': ('expr', 'cry'), 'non': ('pose', 'head_hands')})
s.say('phop', 'วันนี้พอแค่นี้ กลับบ้านไปพักกันก่อน', expr='sad', cam=C('phop', 3.4))
s.narr('วันที่แปด... ทีมที่เพิ่งเริ่มก่อตัว กำลังจะแตกออกจากกัน', cam=ease((2100, -320, 0.6), 7))
s.wait(2.5)
scenes.append(s)

scenes.append(card_scene('ติดตามตอนต่อไป', 'EP.3 แตกร้าว', dur=4.5, music='hope', small='21 วันสู่สนามแห่งความฝัน'))

FILM = Film(scenes, 'ep2')

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', default='')
    ap.add_argument('--out', default='')
    ap.add_argument('--work', default='/tmp/ep2_work')
    a = ap.parse_args()
    FILM.compile()
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for i, sc in enumerate(FILM.scenes):
            for k, u in enumerate((0.15, 0.5, 0.85)):
                FILM.still(sc.t0 + (sc.t1 - sc.t0) * u, os.path.join(a.stills, f's{i:02d}_{k}.png'))
        print('stills done')
    if a.out:
        FILM.render(a.out, a.work)
