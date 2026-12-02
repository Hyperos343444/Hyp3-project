"""21 วันสู่สนามแห่งความฝัน — EP.1 รวมทีม (วันที่ 1–3)"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
from film import Scene, Film, card_scene  # noqa: E402


def W(x, cx=None, z=0.9, cy=-170):
    return ('wide', x if cx is None else cx, z, cy)


def C(cid, z=4.6, off=0.0):
    return ('close', cid, z, off)


def M(ids, z=2.2, dy=0):
    return ('med', ids, z, dy)


def ease(to, dur=1.2):
    return dict(to=to, mode='ease', dur=dur)


POSTER = [
    ('text', 7, -522, [('รับสมัครนักกีฬา', '#ffffff')], 60, 0.3),
    ('text', 7, -462, [('ฟุตบอล 5 คน', '#d63a3a')], 60, 0.36),
    ('text', 7, -432, [('เยาวชนระดับจังหวัด', '#333333')], 60, 0.27),
    ('text', 7, -302, [('แข่งขันในอีก 21 วัน!', '#d63a3a')], 60, 0.3),
    ('text', 7, -268, [('ติดต่อ ครูภพ ห้องพละ', '#333333')], 60, 0.25),
]

scenes = []

# ------------------------------------------------------------------ title
scenes.append(card_scene('21 วันสู่สนามแห่งความฝัน', 'ตอนที่ 1 : รวมทีม', dur=5.0, music='title'))

# ------------------------------------------------------------------ S1 empty field
s = Scene('field', tod='evening', music='keep', amb='field_evening', bg_kw=dict(rust=True), fade_in=1.0)
s.ball(420, 0.6)
s.wait(1.5, cam=(900, -260, 0.62))
s.narr('โรงเรียนเล็กๆ แห่งหนึ่งในต่างจังหวัด เคยมีทีมฟุตบอลที่ทุกคนภูมิใจ', cam=ease((1500, -260, 0.5), 9))
s.narr('แต่หลังจากรุ่นพี่ชุดสุดท้ายเรียนจบ สนามแห่งนี้ก็เงียบมาเกือบสองปี')
s.narr('ประตูเริ่มขึ้นสนิม ตาข่ายเริ่มขาด และไม่มีใครคิดจะลงแข่งอีกเลย', cam=(120, -110, 2.3))
s.narr('จนกระทั่งเช้าวันหนึ่ง...', cam=ease((360, -40, 3.2), 3))
s.wait(1.2)
scenes.append(s)

scenes.append(card_scene('วันที่ 1', 'เหลือเวลาอีก 21 วัน', dur=3.0, music='pressure'))

# ------------------------------------------------------------------ S2 corridor / notice board
s = Scene('corridor', tod='morning', music='keep', amb='indoor', props=POSTER, fade_in=0.4)
s.add('non', -1150, 0.3, 1)
s.wait(0.3, cam=(-350, -260, 1.15), act={'non': ('walk', -175, 0.3, dict(face=1))})
s.wait(5.4, label='non')
s.wait(1.0, act={'non': [('pose', 'look_up'), ('expr', 'surprised')]})
s.narr('ประกาศรับสมัครการแข่งขันฟุตบอลห้าคน ระดับเยาวชนจังหวัด', cam=ease((7, -390, 3.0), 1.4))
s.narr('ฟุตบอลห้าคน หมายถึงลงสนามทีมละห้าคน และมีตัวสำรองเปลี่ยนเข้าออกได้ไม่จำกัด')
s.narr('และการแข่งขัน จะเริ่มขึ้นในอีกยี่สิบเอ็ดวัน', cam=ease((7, -300, 4.0), 2))
s.say('non', 'ยี่สิบเอ็ดวัน...', expr='worried', cam=C('non', 4.2, -10))
s.say('non', 'ทีมก็ไม่มี โค้ชก็ไม่มี...', expr='sad')
s.say('non', 'แต่ถ้าไม่ลองตอนนี้ ก็คงไม่มีโอกาสอีกแล้ว', expr='determined', cam=ease(C('non', 5.2, -10), 2.5))
s.wait(0.6, cam=(-300, -260, 1.15), act={'non': ('jog', 800, 0.3)})
s.wait(2.2)
scenes.append(s)

# ------------------------------------------------------------------ S3 PE office
s = Scene('office', tod='morning', music='warm', amb='indoor', fade_in=0.3)
s.add('phop', 90, -0.3, -1, 'sit_desk')

s.add('non', -1150, 0.25, 1)
s.wait(0.4, cam=(-250, -230, 1.25), sfx=['door'], act={'non': ('walk', -520, 0.25, dict(face=1))})
s.wait(3.8, label='phop')
s.say('non', 'ครูภพครับ ผมอยากส่งทีมฟุตบอลไปแข่งรายการจังหวัดครับ', expr='determined', cam=M(['non', 'phop'], 1.9))
s.say('phop', 'ทีมฟุตบอลเหรอ... แล้วตอนนี้ทีมเรามีใครเหลือบ้างล่ะ', cam=C('phop', 3.8))
s.say('non', 'ผมคนเดียวครับ', expr='worried', cam=C('non', 3.8))
s.say('phop', 'ฟุตบอลห้าคน แต่เธอมีอยู่หนึ่ง', expr='smirk', cam=C('phop', 3.8))
s.wait(0.6, act={'phop': ('pose', 'stand')}, cam=M(['non', 'phop'], 1.7))
s.say('phop', 'นนท์ ครูเห็นเธอซ้อมคนเดียวมาตลอด เธอเป็นคนจริงจัง', expr='neutral')
s.say('phop', 'แต่ฟุตบอล ไม่ใช่กีฬาที่ชนะได้ด้วยคนคนเดียว', cam=C('phop', 3.6))
s.say('phop', 'ไปหาเพื่อนมาให้ได้อย่างน้อยห้าคน ภายในเย็นนี้', act={'phop': ('pose', 'point')})
s.say('phop', 'ถ้าทำได้ ครูจะคุมทีมให้เอง', expr='smile', act={'phop': ('pose', 'stand')})
s.say('non', 'ได้ครับ! เย็นนี้ผมพามาครบแน่นอนครับ', expr='happy', cam=C('non', 3.6),
      act={'non': ('anim', 'bow', 0.9, dict(end='stand'))})
s.wait(1.6, cam=(-250, -230, 1.25), act={'non': ('jog', -1300, 0.25)})
s.wait(0.6, act={'phop': ('face', 1)})
s.wait(1.5, cam=ease((420, -500, 1.9), 2.5), act={'phop': ('expr', 'sad')})
s.say('phop', 'หวังว่าคราวนี้... จะไม่จบแบบครั้งก่อนนะ', expr='sad', cam=ease((380, -460, 2.4), 4))
s.wait(1.0)
scenes.append(s)

# ------------------------------------------------------------------ S4 canteen recruiting
s = Scene('canteen', tod='noon', music='light', amb='canteen', fade_in=0.3)
s.add('james', -330, -0.25, 1, 'sit', 'neutral')
s.add('phum', -60, -0.25, 1, 'sit', 'happy')
s.add('tae', 220, -0.25, -1, 'sit', 'laugh')
s.add('non', 1400, 0.3, -1)
s.wait(0.5, cam=(200, -200, 1.35), act={'non': ('walk', 600, 0.3, dict(face=-1))})
s.wait(3.8)
s.say('non', 'ฟังนะทุกคน โรงเรียนเราจะส่งทีมฟุตบอลไปแข่งระดับจังหวัด', expr='determined')
s.say('non', 'กูต้องการคนอีกสี่คน', cam=C('non', 3.4))
s.wait(0.2, act={'phum': [('pose', 'stand'), ('anim', 'jump', 0.7, dict(end='stand'))]}, cam=(250, -220, 1.0))
s.say('phum', 'กูเอา! กูเล่นด้วย!', expr='happy', label='phum', cam=C('phum', 3.6))
s.say('non', 'ภูมิ... มึงยิงเข้าประตูได้ป่าววะ', expr='worried', cam=C('non', 3.6))
s.say('phum', 'เคยเข้า... ครั้งนึง ตอน ป.หก', expr='smile', cam=C('phum', 3.6))
s.wait(1.3, cam=M(['james', 'phum', 'tae'], 1.7), sfx=['laugh'],
      act={'tae': [('expr', 'laugh'), ('anim', 'laugh', 1.2, dict(base='sit'))],
           'james': [('expr', 'laugh'), ('anim', 'laugh', 1.2, dict(base='sit'))]})
s.say('phum', 'แต่กูซ้อมได้ทุกวันนะเว้ย จริงๆ', expr='determined', cam=C('phum', 3.6),
      act={'tae': ('expr', 'happy'), 'james': ('expr', 'neutral')})
s.say('james', 'นนท์ไปไหน กูก็ไปด้วย', expr='smile', label='james', cam=C('james', 3.8))
s.say('james', 'แต่บอกไว้ก่อนนะ กูจ่ายบอลไม่ค่อยตรง', expr='worried')
s.say('non', 'ไม่เป็นไร เดี๋ยวเราซ้อมกัน', expr='happy', cam=C('non', 3.6))
s.say('tae', 'แล้วขาดโกลป่าว? ยืนเฉยๆ อยู่ในประตู กูทำได้สบาย', expr='happy', label='tae', cam=C('tae', 3.6))
s.say('non', 'ไม่ใช่ยืนเฉยๆ เว้ยเต้ ต้องรับบอลด้วย', expr='worried', cam=C('non', 3.6))
s.say('tae', 'อ้าว... ต้องรับด้วยเหรอ', expr='surprised', cam=C('tae', 3.6))
s.say('tae', 'เอาก็ได้! ล้มก็ลุกได้อยู่แล้ว', expr='laugh', sfx=[(0.8, 'laugh', 0.8)], cam=M(['james', 'phum', 'tae'], 1.7))
s.narr('สี่คนแล้ว... แต่ยังขาดอีกหนึ่ง และทีมนี้ ยังไม่มีกองหลังที่แข็งแรงเลย', cam=(200, -200, 1.35))
s.say('non', 'เหลืออีกคนเดียว... กูรู้แล้วว่าต้องไปหาใคร', expr='determined', cam=ease(C('non', 4.0), 2))
s.wait(0.8)
scenes.append(s)

# ------------------------------------------------------------------ S5 Boss
s = Scene('field', tod='afternoon', music='tense', amb='field', fade_in=0.3)
s.add('boss', 3480, 0.2, 1, 'stand', 'determined')
s.add('non', 2300, 0.3, 1)
s.add('phum', 2180, -0.2, 1)
s.add('james', 2120, 0.6, 1)
s.add('tae', 2050, 0.0, 1)
s.ball(3520, 0.2)
s.wait(1.0, cam=(3700, -150, 1.5), label='boss')
s.wait(1.6, act={'boss': ('kick', 4040, 0.2, 130, 0.45, dict(result='goal', h1=60, end='stand', power=1.3,
                                                             after=('roll', 4060, 0.4, 0.4)))})
s.wait(1.2, act={'ball': ('at', 0.9, ('place', 3440, 0.2))})
s.wait(0.3, cam=(2900, -170, 0.95), act={
    'non': ('walk', 3200, 0.3, dict(face=1)), 'phum': ('walk', 3080, -0.2, dict(face=1)),
    'james': ('walk', 3010, 0.6, dict(face=1)), 'tae': ('walk', 2930, 0.0, dict(face=1)),
    'boss': ('face', -1)})
s.wait(6.0)
s.say('non', 'บอส มาเข้าทีมฟุตบอลกันป่ะ เราจะไปแข่งระดับจังหวัด', expr='determined', cam=M(['non', 'boss'], 1.8))
s.wait(0.4, act={'boss': [('pose', 'crossed'), ('expr', 'smirk')]})
s.say('boss', 'กับพวกมึงเนี่ยนะ', cam=C('boss', 3.6))
s.say('boss', 'ภูมิยิงไม่เข้า เจมส์ตัวเท่าลูกบอล เต้ก็กลัวบอล')
s.say('boss', 'เล่นกับพวกมึง ก็แพ้ตั้งแต่นัดแรกแล้ว', expr='smirk')
s.wait(1.0, cam=M(['phum', 'james', 'tae'], 1.8),
      act={'phum': ('expr', 'sad'), 'james': ('expr', 'angry'), 'tae': ('expr', 'surprised')})
s.say('tae', 'เฮ้ย กูไม่ได้กลัวนะ กูแค่... ระวังตัว', expr='worried')
s.say('non', 'งั้นมาแย่งบอลกัน ถ้ากูแย่งได้ มึงเข้าทีม', expr='determined', cam=C('non', 3.6))
s.say('boss', 'ได้ ถ้าแย่งไม่ได้ ก็อย่ามายุ่งกับกูอีก', expr='angry', cam=C('boss', 3.6),
      act={'boss': ('pose', 'stand')})
# the challenge
s.wait(0.8, cam=(3280, -150, 1.4), act={'boss': [('place', 3480, 0.2, -1, 'ready')], 'non': ('pose', 'ready')})
s.wait(1.6, act={'boss': ('jog', 3290, 0.25, dict(face=-1)), 'ball': ('dribble', 'boss')})
s.wait(0.9, act={'non': ('anim', 'tackle', 0.6, dict(dx=30, end='stand')),
                 'ball': ('at', 0.25, ('roll', 3110, 0.35, 0.9)), 'sfx': ('at', 0.25, ('kick', 0.6)),
                 'boss': ('at', 0.2, ('anim', 'stumble', 0.6, dict(end='stand')))})
s.wait(1.4, act={'non': ('jog', 3140, 0.35, dict(face=1))})
s.wait(1.6, cam=(3000, -170, 0.95), sfx=['laugh'],
      act={'phum': [('expr', 'laugh'), ('anim', 'jump', 1.0, dict(n=2))],
           'tae': [('expr', 'laugh'), ('anim', 'jump', 1.0, dict(n=2))],
           'james': ('expr', 'happy'), 'boss': ('expr', 'angry'), 'non': ('expr', 'smile')})
s.say('boss', 'ฟลุ๊ค! ตะกี้กูก้มดูบอลเอง', expr='angry', cam=C('boss', 3.4))
s.say('non', 'นั่นแหละปัญหา มึงเลี้ยงบอลก้มหน้าตลอด ไม่มองใครเลย', expr='determined', cam=C('non', 3.4))
s.say('non', 'ถ้ามึงเงยหน้ามองเพื่อนบ้าง มึงจะเก่งกว่านี้อีกเยอะ')
s.wait(1.6, cam=C('boss', 4.2), act={'boss': ('expr', 'neutral')})
s.say('boss', 'เออ เข้าก็ได้... แต่กูเล่นแบบของกูนะ', expr='neutral')
s.wait(0.4, act={'boss': ('walk', 4300, 0.2)}, cam=(3200, -170, 1.0))
s.say('non', 'ห้าคนแล้ว', expr='smile', cam=M(['non', 'phum'], 1.8))
s.say('phum', 'แต่ถ้ามีคนเจ็บล่ะ เราไม่มีตัวสำรองเลยนะ', expr='worried')
s.wait(0.5, act={'non': ('face', -1)})
s.say('non', 'เดี๋ยวนะ... กูรู้จักอยู่คนนึง', expr='determined', cam=C('non', 4.0))
scenes.append(s)

# ------------------------------------------------------------------ S6 Mix on bleachers
s = Scene('bleachers', tod='evening', music='warm', amb='bleachers', fade_in=0.4)
s.add('mix', 0, 0, 1, 'hold_paper', 'neutral')
s.add('non', 900, 0, -1)
s.wait(2.5, cam=(80, -250, 1.5), act={'mix': ('expr', 'neutral')}, label='mix')
s.narr('มิกซ์ มานั่งดูคนอื่นเล่นบอลที่อัฒจันทร์นี้ทุกเย็น', cam=ease(C('mix', 3.2), 4))
s.narr('ในสมุดของเขา เต็มไปด้วยรูปวาดตำแหน่งผู้เล่น ที่ไม่เคยให้ใครดู', sfx=['pencil'])
s.wait(0.3, cam=(300, -250, 1.4), act={'non': ('walk', 260, 0, dict(face=-1))})
s.wait(3.6)
s.say('non', 'มิกซ์ นายมาดูบอลทุกวันเลยนี่ มาเล่นด้วยกันไหม', expr='smile', cam=M(['mix', 'non'], 2.0))
s.wait(0.3, act={'mix': [('pose', 'stand'), ('pose', 'sit')]})
s.say('mix', 'เราเหรอ... ไม่ดีกว่า เราไม่เก่งหรอก', expr='worried', cam=C('mix', 3.6))
s.say('mix', 'วิ่งก็ไม่ทันใคร เตะก็ไม่แรง', expr='sad')
s.wait(0.2, act={'non': ('walk', 95, 0, dict(face=-1))}, cam=M(['mix', 'non'], 2.0))
s.wait(1.6, act={'non': ('at', 0.7, ('pose', 'sit', -1))})
s.say('non', 'ในทีมนี้ไม่มีใครเก่งสักคนหรอก', expr='neutral')
s.say('non', 'ภูมิยิงไม่เข้า เต้ไม่เคยเป็นโกล บอสก็ไม่ยอมจ่ายบอลให้ใคร', expr='smile')
s.say('non', 'งั้น... มาไม่เก่งด้วยกันไหมล่ะ', expr='happy', cam=C('non', 3.4))
s.wait(1.2, cam=C('mix', 3.6), act={'mix': ('expr', 'smile')})
s.say('mix', 'ก็ได้... แต่เราขอเป็นตัวสำรองนะ', expr='happy')
s.say('non', 'ตกลง! ทีมเราครบหกคนแล้ว', expr='laugh', cam=M(['mix', 'non'], 1.8))
s.wait(1.5, cam=ease((60, -300, 1.1), 2.5))
scenes.append(s)

# ------------------------------------------------------------------ S7 first practice (comedy of errors)
s = Scene('field', tod='evening', music='light', amb='field_evening', fade_in=0.4)
xs = dict(non=1850, phum=1950, james=2050, boss=2150, tae=2250, mix=2350)
for cid, x in xs.items():
    s.add(cid, x, 0.15, 1)
s.add('phop', 2700, 0.2, -1, 'clipboard')
s.wait(1.2, cam=(2250, -180, 1.0), sfx=['whistle'], act={'phop': ('pose', 'whistle')})
s.say('phop', 'จากนี้ไปอีกยี่สิบเอ็ดวัน ครูจะเป็นโค้ชของพวกเธอ', act={'phop': ('pose', 'stand')}, cam=C('phop', 3.0))
s.say('phop', 'วันนี้ครูขอดูก่อนว่าแต่ละคนเล่นได้แค่ไหน', cam=(2250, -180, 1.0))
s.say('phop', 'ภูมิ ยิงประตูว่างให้ครูดูหน่อย', act={'phop': ('pose', 'point', -1)})
# Phum shoots and misses
s.wait(0.2, act={'ball': ('place', 3380, 0.15), 'phum': ('jog', 3300, 0.15, dict(speed=0.8)),
                 'phop': ('pose', 'clipboard')}, cam={'to': ('follow', 'phum', 1.3, 200), 'mode': 'cut'})
s.wait(4.6)
s.wait(0.3, cam=(3600, -170, 1.25))
s.wait(2.2, act={'phum': ('kick', 4120, -2.3, 160, 0.8, dict(end='stand', after=('roll', 4400, -2.4, 1.0)))})
s.wait(0.6, act={'phum': ('expr', 'surprised')})
s.say('tae', 'ภูมิ! ประตูมันอยู่ตรงนั้น ไม่ใช่ข้างหลังนะเว้ย!', expr='laugh', sfx=[(0.6, 'laugh', 0.7)],
      cam=C('phum', 3.4))
s.say('phum', 'กู... กูเล็งแล้วนะ', expr='sad')
# James passes to nobody
s.wait(0.2, cam=(2400, -170, 1.05), act={
    'phum': ('place', 2600, -0.5, 1, 'stand'), 'ball': ('place', 2030, 0.15), 'james': ('place', 1990, 0.15, 1),
    'boss': ('place', 2560, 0.15, -1), 'non': ('place', 1700, -0.4, 1), 'tae': ('place', 1600, 0.4, 1),
    'mix': ('place', 2900, 0.6, -1), 'phop': ('place', 1400, -0.3, 1, 'clipboard')})
s.wait(1.0)
s.wait(2.2, act={'james': ('kick', 2380, 1.9, 0, 1.4, dict(end='stand', power=0.8))},
      sfx=[(1.6, 'bounce', 0.3)])
s.wait(0.5, act={'james': ('expr', 'worried'), 'boss': [('pose', 'hips'), ('expr', 'angry')]})
s.say('james', 'อ้าว... ขอโทษๆ', cam=C('james', 3.6))
s.say('boss', 'จ่ายให้ใครวะนั่น ให้ผีเหรอ', expr='angry', cam=C('boss', 3.6))
# Boss dribbles alone, Mix nicks it
s.wait(0.3, cam=(2650, -170, 1.0), act={'ball': ('place', 2520, 0.15), 'boss': ('place', 2480, 0.15, 1, 'ready'),
                                       'mix': ('place', 3080, 0.15, -1, 'stand'), 'non': ('place', 2750, -0.5, -1),
                                       'phum': ('place', 2850, 0.6, -1), 'james': ('expr', 'neutral')})
s.wait(1.6, act={'boss': ('run', 2980, 0.15, dict(face=1)), 'ball': ('dribble', 'boss'),
                 'non': ('at', 0.5, ('anim', 'tackle', 0.5, dict(end='stand'))),
                 'phum': ('at', 0.8, ('anim', 'fall', 0.8, dict()))})
s.wait(1.0, act={'mix': ('walk', 3030, 0.15, dict(face=-1)), 'ball': ('at', 0.05, ('roll', 3250, 0.3, 1.0)),
                 'boss': ('anim', 'stumble', 0.9, dict(end='stand', dx=30)), 'sfx': ('kick', 0.5)})
s.wait(1.0, act={'phum': ('anim', 'stand', 0.3)})
s.say('boss', 'ใครให้มาแย่งวะ!', expr='angry', cam=C('boss', 3.4))
s.say('mix', 'เอ่อ... ก็เรากำลังเล่นกันอยู่ไม่ใช่เหรอ', expr='worried', cam=C('mix', 3.6))
s.wait(1.2, cam=(2700, -170, 1.0), sfx=['laugh'], act={'phum': ('expr', 'laugh'), 'non': ('expr', 'smile')})
scenes.append(s)

# Tae in goal (front view)
s = Scene('goal_front', tod='evening', music='keep', amb='field_evening')
s.add('tae', 0, -0.6, 1, 'gk_ready', 'worried')
s.ball(60, 6.5, 0)
s.wait(1.6, cam=(0, -150, 1.9), label=None)
s.say('tae', 'มาเลย! กูพร้อมแล้ว!', expr='determined')
s.wait(1.6, act={'ball': ('fly', -70, -0.85, 140, 0.55, dict(result='goal', h1=60)),
                 'sfx': ('kick', 0.6),
                 'tae': ('at', 0.2, ('anim', 'duck', 0.6, dict(end='cover'))),
                 'event': ('at', 0, ('noop',))})
s.wait(0.4, act={'tae': ('expr', 'scared'), 'ball': ('place', -70, -0.9, 0)})
s.say('tae', 'มันมาเร็วอ่ะ! ใครจะไปกล้ารับวะ!', expr='scared', cam=C('tae', 3.0))
scenes.append(s)

s = Scene('field', tod='evening', music='tense', amb='field_evening')
for cid, x, d, f in [('non', 3100, 0.2, 1), ('phum', 2950, -0.3, 1), ('james', 2850, 0.5, 1),
                     ('boss', 3250, -0.4, 1), ('mix', 3350, 0.6, -1), ('tae', 3800, 0.0, -1)]:
    s.add(cid, x, d, f, 'stand', 'laugh' if cid in ('phum', 'james', 'boss') else 'neutral')
s.add('phop', 2500, -0.6, 1, 'clipboard')
s.wait(1.4, cam=(3150, -170, 1.0), sfx=['laugh'],
      act={'phum': ('anim', 'laugh', 1.2, dict(base='stand')), 'boss': ('anim', 'laugh', 1.2, dict(base='stand'))})
s.wait(0.6, act={'non': [('pose', 'head_hands'), ('expr', 'worried')]}, cam=C('non', 3.2))
s.say('non', 'แบบนี้... จะไปแข่งได้ไงวะ', expr='sad')
s.wait(1.6, cam=(3150, -170, 1.0), act={c: ('expr', 'neutral') for c in ('phum', 'james', 'boss', 'mix', 'tae')})
s.wait(0.8, sfx=['whistle_short'], act={'phop': ('pose', 'whistle')})
s.say('phop', 'มารวมกันตรงนี้ทุกคน', cam=C('phop', 3.0), act={'phop': ('pose', 'point')})
scenes.append(s)

# ------------------------------------------------------------------ S8 the three rules (dusk)
s = Scene('field', tod='dusk', music='warm', amb='field_evening', fade_in=0.6)
order = ['non', 'phum', 'james', 'boss', 'tae', 'mix']
for i, cid in enumerate(order):
    s.add(cid, 1750 + i * 95, 0.2 + (i % 2) * 0.25, 1, 'sit_ground', 'sad' if cid != 'boss' else 'neutral')
s.add('phop', 2440, 0.25, -1, 'stand')
s.wait(1.5, cam=(2150, -160, 1.15))
s.say('phop', 'วันนี้ทุกคนเห็นแล้วใช่ไหม ว่าเรายังไม่พร้อม', cam=C('phop', 3.0))
s.say('phop', 'ภูมิ ยิงยังไม่ตรง', cam=C('phum', 3.6))
s.say('phop', 'เจมส์ ยังจ่ายบอลไม่แม่น', cam=C('james', 3.6))
s.say('phop', 'บอส ยังเล่นคนเดียว', cam=C('boss', 3.6), act={'boss': ('expr', 'angry')})
s.say('phop', 'เต้ ยังกลัวบอล', cam=C('tae', 3.6), act={'tae': ('expr', 'worried')})
s.say('phop', 'มิกซ์ ยังไม่กล้าพูดสิ่งที่ตัวเองเห็น', cam=C('mix', 3.6))
s.say('phop', 'ส่วนนนท์... กดดันตัวเองมากเกินไป', cam=C('non', 3.6), act={'non': ('expr', 'surprised')})
s.say('phop', 'แต่ครูไม่ได้ขอให้พวกเธอเก่งที่สุดภายในยี่สิบเอ็ดวัน', cam=M(['tae', 'mix', 'phop'], 1.6),
      act={'non': ('expr', 'neutral')})
s.say('phop', 'ครูขอแค่อย่างเดียว คือให้พวกเธอเล่นด้วยกันให้เป็น', cam=C('phop', 3.0))
s.say('phop', 'และครูมีกฎสามข้อ', act={'phop': ('pose', 'fist')})
s.caption('กฎข้อ 1 : มาซ้อมหกโมงเช้าทุกวัน', 5.5)
s.say('phop', 'ข้อหนึ่ง มาซ้อมหกโมงเช้าทุกวัน ห้ามสาย', act={'phop': ('pose', 'point')}, cam=(2150, -160, 1.15))
s.wait(0.6)
s.caption('กฎข้อ 2 : ทำผิด ต้องพูด', 5.0)
s.say('phop', 'ข้อสอง ทำผิดแล้วต้องพูดออกมา ไม่ต้องอาย')
s.wait(0.6)
s.caption('กฎข้อ 3 : ห้ามโทษกัน', 7.0, '#ff8a80')
s.say('phop', 'ข้อสาม...', cam=ease(C('phop', 3.4), 1.5), act={'phop': ('pose', 'stand')})
s.say('phop', 'ห้ามโทษกัน ไม่ว่าจะแพ้หรือชนะ', gap=0.9)
s.say('tae', 'แล้วถ้าโดนบอลอัดหน้า โทษบอลได้ป่าวครับ', expr='smile', cam=C('tae', 3.6))
s.say('phop', 'โทษบอลได้', expr='smile', cam=C('phop', 3.4), sfx=[(1.0, 'laugh', 0.9)])
s.wait(1.4, cam=(2150, -160, 1.15), act={c: ('expr', 'laugh') for c in order})
s.say('phop', 'พรุ่งนี้หกโมงเช้า เจอกันที่นี่', expr='smile')
s.say('non', 'ครับ!', expr='determined', cam=C('non', 3.4),
      act={c: ('expr', 'determined') for c in order})
s.narr('นั่นคือวันแรก ของเวลายี่สิบเอ็ดวัน', cam=ease((2150, -300, 0.55), 6))
s.wait(1.0)
scenes.append(s)

scenes.append(card_scene('วันที่ 2', 'เหลือเวลาอีก 20 วัน', dur=2.8, music=None))

# ------------------------------------------------------------------ S9 dawn run
s = Scene('field', tod='dawn', music='tense', amb='dawn', fade_in=0.5)
runners = [('boss', 900, 0.5), ('non', 820, 0.1), ('james', 740, 0.6), ('tae', 650, 0.2), ('mix', 560, 0.5),
           ('phum', 470, 0.1)]
for cid, x, d in runners:
    s.add(cid, x, d, 1, 'stand', 'tired' if cid == 'tae' else 'neutral')
s.add('phop', 1250, -0.9, -1, 'clipboard')
s.wait(1.0, cam=(1100, -190, 0.85))
s.narr('ห้าโมงห้าสิบนาที ฟ้ายังไม่สว่าง แต่ทุกคนมาครบ', sfx=[(0.3, 'whistle')],
       act={**{cid: ('jog', x + 2600, d) for cid, x, d in runners if cid != 'phum'},
            'phum': ('jog', 1800, 0.1, dict(speed=0.55, pose='tired', tired=True))},
       cam=ease((2200, -190, 0.6), 6))
s.narr('ถึงบางคน จะยังลืมตาได้ไม่เต็มที่ก็ตาม')
s.wait(1.5, act={'phum': ('expr', 'tired')}, cam=C('phum', 2.8))
s.wait(0.2, act={'non': ('place', 2600, 0.1, -1, 'stand')}, cam=(2200, -190, 1.0))
s.wait(1.2, act={'non': ('run', 1960, 0.1, dict(face=-1))})
s.wait(1.0)
s.say('non', 'ภูมิ! เร็วดิ! รอบแรกเองนะ', expr='angry', cam=M(['phum', 'non'], 2.0))
s.say('non', 'ช้าแบบนี้ จะไปแข่งได้ยังไง', expr='angry', cam=C('non', 3.4))
s.say('phum', 'กู... กูพยายามอยู่...', expr='tired', cam=C('phum', 3.4))
s.say('non', 'พยายามแค่นี้มันไม่พอหรอก', expr='angry', cam=C('non', 3.4))
s.wait(1.4, cam=C('phum', 3.8), act={'phum': ('expr', 'sad')})
s.mus('warm')
s.wait(0.2, act={'mix': ('place', 2900, 0.4, -1, 'stand')}, cam=(2200, -190, 1.0))
s.wait(2.6, act={'mix': ('jog', 1950, 0.4, dict(face=-1))})
s.say('mix', 'ภูมิ วิ่งไปกับเราไหม ไม่ต้องเร็วก็ได้', expr='smile', cam=M(['phum', 'mix'], 2.0),
      act={'mix': ('face', -1)})
s.say('mix', 'ขอแค่อย่าหยุด ก็พอ', expr='happy')
s.wait(1.2, act={'phum': [('pose', 'stand'), ('expr', 'determined'), ('anim', 'nod', 0.8, dict(base='stand'))],
                 'mix': ('face', 1)})
s.wait(3.0, cam=(2400, -190, 0.95), act={'phum': ('jog', 3300, 0.1, dict(speed=0.5, tired=True)),
                                         'mix': ('jog', 3400, 0.4, dict(speed=0.5))})
s.wait(1.6, act={'non': ('expr', 'worried')}, cam=C('non', 3.6))
s.wait(0.1, act={'phop': ('place', 2000, -1.0, 1, 'clipboard')})
s.wait(1.8, cam=C('phop', 3.4), act={'phop': [('expr', 'smile'), ('anim', 'nod', 1.0, dict(base='clipboard'))]})
s.narr('เช้าวันนั้น ภูมิวิ่งช้าที่สุด... แต่เขาวิ่งจนครบทุกรอบ', cam=ease((2400, -250, 0.6), 5))
s.wait(1.0)
scenes.append(s)

scenes.append(card_scene('วันที่ 3', 'เหลือเวลาอีก 19 วัน', dur=2.8, music=None))

# ------------------------------------------------------------------ S10 passing drill
s = Scene('field', tod='morning', music='light', amb='field', fade_in=0.5)
s.add('james', 1600, 0.2, 1)
s.add('mix', 2000, 0.2, -1)
s.add('boss', 2400, 0.2, 1)
s.add('phum', 2800, 0.2, -1)
s.add('non', 3250, -0.6, -1)
s.add('tae', 3400, -0.6, -1, 'stand', 'happy')
s.add('phop', 1250, -0.7, 1, 'clipboard')
s.ball(1640, 0.2)
s.wait(1.0, cam=(2100, -180, 0.85))
s.say('phop', 'วันนี้ฝึกจ่ายบอลเป็นคู่', cam=C('phop', 3.0))
s.say('phop', 'จ่ายให้ถึงเท้าเพื่อน ไม่ใช่แค่เตะออกไปเฉยๆ')
s.wait(0.3, cam=(1800, -170, 1.3))
s.wait(1.8, act={'james': ('kick', 1960, 1.8, 0, 1.0, dict(power=0.7))})
s.wait(1.6, act={'mix': ('walk', 1960, 1.6, dict(face=-1)), 'james': ('expr', 'worried')})
s.wait(1.6, act={'mix': ('kick', 1640, 0.2, 0, 1.2, dict(power=0.6))})
s.wait(0.6, act={'mix': ('walk', 2000, 0.2, dict(face=-1))})
s.wait(1.8, act={'james': ('kick', 2030, -1.6, 0, 1.0, dict(power=0.7))})
s.say('james', 'โธ่เว้ย! ทำไมมันไม่ไปตรงๆ วะ', expr='angry', cam=C('james', 3.6),
      act={'james': ('pose', 'head_hands')})
s.wait(0.2, act={'ball': ('place', 1660, 0.2), 'mix': ('walk', 1720, 0.2, dict(face=-1)),
                 'james': ('pose', 'stand')}, cam=M(['james', 'mix'], 2.1))
s.wait(2.0)
s.say('mix', 'เจมส์ เราสังเกตว่าตอนเตะ นายมองแต่บอลอย่างเดียวเลย', expr='neutral')
s.say('mix', 'ลองเงยหน้ามองเราก่อนที่บอลจะมาถึง', cam=C('mix', 3.6))
s.say('mix', 'แล้วค่อยเตะ ตอนที่รู้แล้วว่าจะส่งไปตรงไหน', expr='smile')
s.say('james', 'มองก่อน... แล้วค่อยเตะ... โอเค ลองดู', expr='determined', cam=C('james', 3.6))
s.wait(2.6, cam=(1800, -170, 1.3), act={'mix': ('walk', 2000, 0.2, dict(face=-1)),
                                        'ball': ('place', 1960, 0.2)})
s.wait(1.4, act={'mix': ('kick', 1645, 0.2, 0, 1.0, dict(power=0.6))})
s.wait(0.5, act={'james': ('pose', 'look_up')})
s.wait(0.7, cam=C('james', 3.0), act={'james': ('expr', 'determined')})
s.wait(1.6, cam=(1800, -170, 1.3), act={'james': ('kick', 1975, 0.2, 0, 1.1, dict(power=0.7))})
s.wait(0.4, act={'mix': ('pose', 'ready')})
s.say('james', 'เฮ้ย! ได้ว่ะ! ตรงเท้าเลย!', expr='laugh', cam=C('james', 3.4),
      act={'james': ('anim', 'jump', 0.9, dict(n=1))})
s.say('mix', 'เห็นไหม นายทำได้', expr='happy', cam=C('mix', 3.4), act={'mix': ('pose', 'stand')})
# Boss & Phum comedy
s.wait(0.3, cam=(2600, -170, 1.3), act={'ball': ('place', 2440, 0.2)})
s.wait(1.8, act={'boss': ('kick', 3300, 0.25, 0, 0.7, dict(power=1.3, vol=1.3)),
                 'phum': ('at', 0.5, ('anim', 'stumble', 0.6, dict(end='stand')))})
s.wait(1.0, act={'phum': ('run', 3150, 0.2, dict(speed=0.6))})
s.say('boss', 'รับดีๆ ดิวะ!', expr='angry', cam=C('boss', 3.4))
s.say('phum', 'ก็มึงเตะแรงอย่างกับจะยิงประตูอ่ะ!', expr='worried', cam=C('phum', 3.4), sfx=[(1.6, 'laugh', 0.7)])
s.wait(1.2, cam=C('non', 3.4), act={'non': ('expr', 'neutral')})
s.say('non', 'มิกซ์... มองเกมเก่งกว่าที่คิดแฮะ', expr='smile')
scenes.append(s)

# ------------------------------------------------------------------ S11 the draw (dusk)
s = Scene('field', tod='evening', music='tense', amb='field_evening', fade_in=0.5, fade_out=1.0)
for i, cid in enumerate(order):
    s.add(cid, 1750 + i * 95, 0.2 + (i % 2) * 0.25, 1, 'sit_ground')
s.add('phop', 2440, 0.25, -1, 'clipboard')
s.wait(1.4, cam=(2150, -160, 1.15))
s.say('phop', 'ครูได้โปรแกรมการแข่งขันมาแล้ว', sfx=['paper'], cam=C('phop', 3.0))
s.say('phop', 'นัดแรก เราเจอโรงเรียนบ้านนา')
s.say('phop', 'ถ้าชนะ รอบต่อไป จะเจอสิงห์ทองวิทยา')
s.wait(0.9, cam=(2150, -160, 1.15), act={'james': ('expr', 'surprised'), 'tae': ('expr', 'surprised'),
                                         'boss': ('expr', 'worried')}, sfx=['heartbeat'])
s.say('james', 'สิงห์ทอง... แชมป์จังหวัดสามปีซ้อนนั่นอ่ะนะ', expr='worried', cam=C('james', 3.6))
s.say('tae', 'ชื่อก็น่ากลัวละ เราเปลี่ยนชื่อทีมเป็นเสือได้ป่ะ จะได้สู้ไหว', expr='smile', cam=C('tae', 3.6))
s.wait(1.8, cam=(2150, -160, 1.15), act={'tae': ('expr', 'worried')})
s.say('phum', 'เรายังยิงประตูว่างไม่เข้าเลย...', expr='sad', cam=C('phum', 3.6))
s.mus('hope')
s.wait(1.0, act={'non': [('pose', 'stand'), ('expr', 'determined')]}, cam=(2150, -160, 1.15))
s.say('non', 'ยังเหลืออีกสิบแปดวัน', cam=C('non', 3.4))
s.say('non', 'เราไม่ต้องชนะใครตอนนี้หรอก', expr='determined')
s.say('non', 'แค่พรุ่งนี้ ต้องเก่งกว่าวันนี้... ก็พอแล้ว', expr='smile', cam=ease(C('non', 4.4), 3))
s.wait(1.6, cam=C('phop', 3.2), act={'phop': [('expr', 'smile'), ('anim', 'nod', 1.0, dict(base='clipboard'))]})
s.narr('แต่สิบแปดวันที่เหลือ จะไม่ง่ายเลย', cam=ease((2150, -320, 0.55), 8),
       act={c: ('expr', 'determined') for c in order})
s.narr('เพราะบททดสอบที่แท้จริงของทีมนี้ ยังไม่ได้เริ่มต้นขึ้นเลยด้วยซ้ำ')
s.wait(2.0)
scenes.append(s)

scenes.append(card_scene('ติดตามตอนต่อไป', 'EP.2 พื้นฐานที่ไม่ง่าย', dur=4.5, music='hope',
                         small='21 วันสู่สนามแห่งความฝัน'))

FILM = Film(scenes, 'ep1')

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', type=str, default='')
    ap.add_argument('--out', type=str, default='')
    ap.add_argument('--work', type=str, default='/tmp/ep1_work')
    a = ap.parse_args()
    FILM.compile()
    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for i, sc in enumerate(FILM.scenes):
            for k, u in enumerate((0.15, 0.5, 0.85)):
                t = sc.t0 + (sc.t1 - sc.t0) * u
                FILM.still(t, os.path.join(a.stills, f's{i:02d}_{k}.png'))
        print('stills done')
    if a.out:
        FILM.render(a.out, a.work)
