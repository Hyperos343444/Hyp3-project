"""ใครกินข้าวกล่องของฝน? — หนังสั้นตัวก้าง (comedy-mystery, ~10 min)"""
import os
import sys
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '21days', 'engine'))
from film import Scene, Film, card_scene  # noqa: E402
from scenes import desk, rect  # noqa: E402
from chars import hexc  # noqa: E402


def C(cid, z=4.4, off=0.0):
    return ('close', cid, z, off)


def M(ids, z=2.1, dy=0):
    return ('med', ids, z, dy)


def ease(to, dur=1.2):
    return dict(to=to, mode='ease', dur=dur)


FON_DESK = 800          # Fon's desk, front row under the open window
DESK_D = 0.1
TOP = DESK_D * 55 - 82  # desk top y


def draw_fon_desk(ctx, t, state):
    desk(ctx, FON_DESK, DESK_D)
    if state == 'closed':
        rect(ctx, FON_DESK - 22, TOP - 16, 44, 16, hexc('#ff7eb0'))
        rect(ctx, FON_DESK - 24, TOP - 20, 48, 6, hexc('#e0558e'))
    elif state == 'open':
        rect(ctx, FON_DESK - 30, TOP - 14, 40, 14, hexc('#ff7eb0'))
        rect(ctx, FON_DESK - 28, TOP - 12, 36, 4, hexc('#fff4f8'))
        ctx.save(); ctx.translate(FON_DESK + 22, TOP - 4); ctx.rotate(-0.5)
        rect(ctx, -2, -18, 44, 6, hexc('#e0558e')); ctx.restore()
        ctx.set_source_rgba(1, 0.97, 0.85, 1)
        for k in range(7):
            ctx.arc(FON_DESK - 26 + k * 9, TOP - 1 - (k % 2), 1.6, 0, 2 * math.pi); ctx.fill()


def draw_rice_trail(ctx, t, on):
    if not on:
        return
    ctx.set_source_rgba(1, 0.97, 0.85, 1)
    for k in range(22):
        x = FON_DESK + 20 + k * 7 + (k % 3) * 3
        y = TOP - 2 if k < 6 else -262 + 0 if k > 16 else TOP - 2 - (k - 6) * 17
        ctx.arc(x, y - (k % 2), 1.7, 0, 2 * math.pi); ctx.fill()


def draw_paws(ctx, t, on):
    if not on:
        return
    ctx.set_source_rgba(0.35, 0.25, 0.18, 0.85)
    for k in range(5):
        x, y = 700 + k * 26, -258 - (k % 2) * 4
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.5)
        ctx.arc(0, 0, 4, 0, 2 * math.pi); ctx.fill()
        for j in range(3):
            ctx.arc(-4 + j * 4, -6, 1.6, 0, 2 * math.pi); ctx.fill()
        ctx.restore()


def draw_fish(ctx, t, x):
    if x is None:
        return
    ctx.set_source_rgba(0.75, 0.8, 0.85, 1)
    ctx.save(); ctx.translate(x, -4); ctx.scale(1, 0.4); ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.move_to(x - 16, -4); ctx.line_to(x - 28, -10); ctx.line_to(x - 28, 2); ctx.close_path(); ctx.fill()


def classroom_props(box='closed', trail=False, paws=False):
    return [('state', 'box', draw_fon_desk, box), ('state', 'trail', draw_rice_trail, trail),
            ('state', 'paws', draw_paws, paws)]


WIDE = (250, -230, 0.85)
scenes = []

# ------------------------------------------------------------------ title
scenes.append(card_scene('ใครกินข้าวกล่องของฝน?', 'หนังสั้นตัวก้าง', dur=4.5, music='sneaky'))

# ------------------------------------------------------------------ S1 morning
s = Scene('classroom', tod='morning', music='light', amb='classroom', fade_in=0.8,
          props=classroom_props('none'))
s.add('ploy', -350, 0.3, 1, 'clipboard')
s.add('bank', 250, 0.5, 1, 'stand', 'happy')
s.add('fon', -1650, 0.2, 1, 'hold_box', 'happy')
s.wait(1.0, cam=WIDE)
s.narr('โรงเรียนเล็กๆ ริมทุ่งนา เช้าวันพฤหัสบดีที่ดูเหมือนจะธรรมดา', cam=ease((200, -230, 0.95), 6))
s.narr('แต่ก่อนเที่ยงวันนี้ จะเกิดคดีปริศนาขึ้นในห้อง ม.หนึ่งทับสอง')
s.wait(0.3, sfx=['door'], act={'fon': ('walk', -650, 0.2, dict(pose='hold_box', face=1))})
s.wait(4.0, label='fon')
s.say('ploy', 'ฝน มาเช้าจัง ถืออะไรมาน่ะ', expr='smile', label='ploy', cam=M(['ploy', 'fon'], 1.9),
      act={'ploy': ('face', -1)})
s.say('fon', 'ข้าวผัดกุ้งฝีมือยาย วันนี้วันเกิดเรา', expr='happy', cam=C('fon'))
s.say('fon', 'ยายตื่นตีห้ามาทำให้เลยนะ')
s.wait(0.2, cam=WIDE, act={'bank': ('walk', -480, 0.5, dict(face=-1))})
s.wait(3.6)
s.say('bank', 'หอมมาก... ฝน ขอชิมคำเดียวได้ป่ะ', expr='happy', label='bank', cam=C('bank'))
s.say('fon', 'ไม่ได้! ไว้ตอนเที่ยงค่อยแบ่งกัน เรากินไม่หมดหรอก', expr='smile', cam=C('fon'))
s.say('bank', 'สัญญานะ! เที่ยงนี้เราจะรอเลย', expr='laugh', cam=C('bank'),
      act={'bank': ('anim', 'jump', 0.8, dict(n=1))})
s.wait(0.3, cam=WIDE, act={'fon': ('walk', FON_DESK - 60, 0.25, dict(pose='hold_box', face=1))})
s.wait(4.6)
s.wait(1.0, act={'fon': ('pose', 'stand'), 'prop': ('box', 'closed')}, sfx=[(0.3, 'bounce', 0.3)])
s.mus('sneaky')
s.add('ton', -1650, 0.4, 1, 'magnify', 'smirk')
s.wait(0.3, sfx=['door'], cam=(-1300, -200, 1.5),
      act={'ton': ('walk', -1100, 0.4, dict(pose='magnify', face=1, speed=0.6))})
s.wait(3.2, label='ton')
s.say('ton', 'อรุณสวัสดิ์... ทุกคน', expr='smirk', cam=C('ton', 4.0))
s.wait(0.2, cam=WIDE, act={'ploy': ('face', -1)})
s.say('ploy', 'ต้น ถอดหมวกเดี๋ยวนี้ ในห้องเรียนห้ามใส่หมวก', expr='angry', cam=C('ploy'),
      act={'ploy': ('pose', 'hips')})
s.say('ton', 'นี่ไม่ใช่หมวกธรรมดานะ นี่คือหมวกนักสืบของคุณปู่', expr='determined', cam=C('ton'),
      act={'ton': ('pose', 'stand')})
s.say('ploy', 'หมวกของใครก็ต้องถอด', expr='angry', cam=C('ploy'))
s.say('ton', '...งั้นถอดตอนครูมาก็ได้', expr='sad', cam=C('ton'), sfx=[(1.4, 'laugh', 0.7)])
scenes.append(s)

s = Scene('classroom', tod='morning', music='keep', amb='classroom', props=classroom_props('closed'))
s.add('ploy', -350, 0.3, -1, 'stand')
s.add('bank', -480, 0.5, -1, 'stand', 'laugh')
s.add('fon', FON_DESK - 60, 0.25, -1, 'stand', 'laugh')
s.add('ton', -1100, 0.4, 1, 'stand', 'sad')
s.add('ann', -1900, 0.2, 1, 'stand', 'smile')
s.wait(1.2, cam=WIDE, sfx=['bell'])
s.wait(0.2, act={'ann': ('walk', -1450, 0.2, dict(face=1))}, sfx=['door'])
s.wait(3.0, label='ann')
s.say('ann', 'ทุกคน เช้านี้ซ้อมกีฬาสีทั้งเช้านะ ไปรวมกันที่สนามได้เลยจ้ะ', cam=C('ann', 3.8))
s.say('ann', 'พลอย ล็อกห้องด้วยนะ')
s.say('ploy', 'ได้เลยค่ะ คุณครู', expr='smile', cam=C('ploy'))
s.wait(0.2, cam=WIDE, act={'ann': ('walk', -2300, 0.2), 'ton': ('walk', -2300, 0.4),
                           'bank': ('walk', -2300, 0.5), 'fon': ('walk', -2300, 0.25)})
s.wait(1.8, act={'fon': ('at', 0.9, ('face', 1))})
s.wait(1.4, cam=(FON_DESK, -110, 3.4), act={'fon': ('place', -900, 0.25, 1)})
s.wait(1.0, cam=WIDE, act={'fon': ('walk', -2300, 0.25), 'ploy': ('walk', -2300, 0.3)})
s.wait(4.0, sfx=[(3.6, 'door')])
s.narr('ห้องเรียนถูกล็อกไว้ตลอดช่วงเช้า', cam=ease((300, -260, 0.75), 4))
s.narr('กุญแจมีแค่สองดอก ดอกหนึ่งอยู่กับพลอย อีกดอกอยู่กับลุงชัยภารโรง')
s.narr('และหน้าต่างบานหนึ่ง... ถูกเปิดทิ้งไว้', cam=ease((840, -440, 2.2), 3))
s.wait(1.8, sfx=[(1.0, 'kitten', 0.25)])
scenes.append(s)

scenes.append(card_scene('เที่ยงตรง', None, dur=2.2, music=None))

# ------------------------------------------------------------------ S2 discovery
s = Scene('classroom', tod='noon', music='light', amb='classroom', fade_in=0.4,
          props=classroom_props('closed', paws=True))
for cid, x, d in [('ploy', -2100, 0.3), ('bank', -2250, 0.5), ('fon', -1900, 0.25), ('ton', -2400, 0.4)]:
    s.add(cid, x, d, 1, 'stand', 'happy')
s.wait(0.3, cam=WIDE, sfx=['door'], act={
    'fon': ('jog', FON_DESK - 60, 0.25, dict(face=1)), 'ploy': ('walk', -200, 0.3, dict(face=1)),
    'bank': ('walk', 250, 0.5, dict(face=1)), 'ton': ('walk', -700, 0.4, dict(face=1))})
s.say('bank', 'เที่ยงแล้ว! ฝน ไหนบอกจะแบ่งไง', expr='laugh')
s.wait(4.2)
s.wait(1.0, act={'prop': ('box', 'open'), 'fon': ('pose', 'kneel')}, sfx=[(0.2, 'paper', 0.6)],
      cam=(FON_DESK, -110, 3.2))
s.mus('sad')
s.wait(1.4, act={'fon': ('expr', 'surprised')}, cam=C('fon', 4.0), sfx=['heartbeat'])
s.say('fon', 'ไม่จริง... ข้าวของยาย หายไปหมดเลย', expr='cry', act={'fon': ('pose', 'cry')})
s.wait(0.6, cam=WIDE, act={'ploy': ('walk', 320, 0.3, dict(face=1)), 'ton': ('walk', 0, 0.4, dict(face=1))})
s.say('ploy', 'ห้องล็อกไว้ตลอดเลยนะ ใครจะเข้ามาได้', expr='worried', cam=C('ploy'))
s.wait(1.6, cam=WIDE, act={'ploy': [('face', 1), ('expr', 'worried')], 'fon': ('face', -1),
                           'ton': ('face', 1), 'bank': [('face', -1), ('expr', 'neutral')]})
s.say('bank', 'อะไร... มองเราทำไม', expr='surprised', cam=C('bank'))
s.say('ploy', 'ก็เมื่อเช้า นายขอชิมอยู่คนเดียวนี่', expr='angry', cam=C('ploy'), act={'ploy': ('pose', 'point')})
s.say('bank', 'ไม่ใช่เรานะ! เราไม่ได้กินจริงๆ', expr='scared', cam=C('bank'))
s.say('fon', 'แบงค์... ถ้าอยากกินขนาดนั้น ทำไมไม่รอถึงเที่ยงล่ะ', expr='cry', cam=C('fon'))
s.wait(1.6, cam=C('bank', 4.6), act={'bank': [('pose', 'sad'), ('expr', 'sad')]})
s.mus('sneaky')
s.wait(0.2, cam=WIDE, act={'ton': ('walk', 150, 0.6, dict(face=1))})
s.say('ton', 'หยุดก่อน!', expr='determined', act={'ton': ('pose', 'point')}, cam=M(['ton', 'ploy'], 1.9))
s.say('ton', 'ห้ามตัดสินใคร ถ้ายังไม่มีหลักฐาน', cam=C('ton'))
s.say('ploy', 'แล้วนายจะทำอะไรได้ล่ะ', expr='angry', cam=C('ploy'))
s.say('ton', 'ให้เวลาเราถึงเลิกเรียน', expr='determined', cam=C('ton'), act={'ton': ('pose', 'magnify')})
s.say('ton', 'เราจะหาตัวคนร้ายตัวจริงให้ได้', cam=ease(C('ton', 5.2), 2.5))
s.say('fon', '...ได้ ถ้านายหาเจอจริงๆ นะ', expr='sad', cam=C('fon'), act={'fon': ('pose', 'stand')})
scenes.append(s)

# ------------------------------------------------------------------ S3 the three clues
s = Scene('classroom', tod='noon', music='sneaky', amb='classroom', props=classroom_props('open', True, True))
s.add('ton', 620, 0.6, 1, 'magnify', 'determined')
s.add('fon', 380, 0.3, 1, 'sad', 'sad')
s.add('bank', 200, 0.5, 1, 'stand', 'worried')
s.add('ploy', 30, 0.3, 1, 'crossed', 'neutral')
s.wait(1.0, cam=(600, -200, 1.4))
s.caption('หลักฐานชิ้นที่ 1', 3.0)
s.wait(0.6, act={'ton': ('pose', 'kneel')})
s.say('ton', 'เม็ดข้าวหกเป็นทาง จากโต๊ะ... ไปจนถึงหน้าต่าง', cam=ease((860, -170, 3.0), 2))
s.wait(0.4, act={'ton': ('pose', 'magnify')}, cam=(600, -200, 1.4))
s.caption('หลักฐานชิ้นที่ 2', 3.0)
s.say('ton', 'เปลือกกุ้งก็หายไปด้วย', cam=C('ton'))
s.say('ton', 'ใครกันที่กินข้าวผัดกุ้ง แล้วกินเปลือกไปด้วย', expr='smirk')
s.say('bank', 'ไม่ใช่เราแน่นอน เรายังไม่กินเปลือกเลย', expr='worried', cam=C('bank'), sfx=[(1.8, 'laugh', 0.5)])
s.caption('หลักฐานชิ้นที่ 3', 3.0)
s.say('ton', 'แล้วก็นี่... รอยเล็กๆ กลมๆ บนขอบหน้าต่าง', cam=ease((790, -290, 3.2), 1.5),
      act={'ton': ('pose', 'magnify')})
s.say('ton', 'เล็กกว่าเท้าแบงค์ตั้งหลายเท่า', cam=(600, -200, 1.4))
s.wait(0.2, act={'bank': ('anim', 'kick', 1.2, dict(power=0.4))})
s.say('bank', 'นั่นไง เท้าเราใหญ่ขนาดนี้ ปีนหน้าต่างไม่ได้หรอก', expr='happy', cam=C('bank'))
s.say('ton', 'แต่ยังสรุปไม่ได้ ต้องสอบปากคำทุกคนก่อน', expr='determined', cam=C('ton'))
scenes.append(s)

# ------------------------------------------------------------------ S4 interrogations (corridor)
s = Scene('corridor', tod='noon', music='sneaky', amb='indoor', bg_kw=dict(notice=True), fade_in=0.3)
s.add('ton', -450, 0.3, 1, 'magnify', 'determined')
s.add('ploy', -180, 0.3, -1, 'crossed', 'neutral')
s.add('bank', 700, 0.5, -1, 'hold_box', 'happy')
s.wait(0.8, cam=M(['ton', 'ploy'], 1.8))
s.say('ton', 'พลอย เธอถือกุญแจ เช้านี้เธอกลับเข้าห้องบ้างหรือเปล่า')
s.say('ploy', 'นี่สงสัยเราเหรอ!', expr='angry', cam=C('ploy'), act={'ploy': ('pose', 'hips')})
s.say('ploy', 'เราอยู่ที่สนามกับทุกคนตลอดเช้า ครูแอนก็เห็น')
s.say('ploy', 'กุญแจก็อยู่ในกระเป๋าเรา ไม่เคยห่างตัวเลย', expr='determined')
s.say('ton', 'อืม... พลอย มีพยานยืนยัน', expr='neutral', cam=C('ton'), act={'ton': ('pose', 'clipboard')},
      sfx=['pencil'])
s.wait(0.2, cam=(0, -220, 1.3), act={'bank': ('walk', 60, 0.5, dict(pose='hold_box', face=-1))})
s.wait(3.8)
s.say('bank', 'แล้วก็นี่ไง เราจะไปกินข้าวฝนทำไม', expr='happy', cam=C('bank'))
s.say('bank', 'แม่เราห่อข้าวมาให้ตั้งสามกล่อง ยังกินไม่หมดเลย', expr='laugh')
s.wait(1.2, sfx=['laugh'], cam=(0, -220, 1.3), act={'ploy': ('expr', 'laugh')})
s.say('ton', 'นี่คือหลักฐานที่น่าเชื่อถือที่สุด เท่าที่เราเคยเห็นมาเลย', expr='smile', cam=C('ton'),
      act={'ton': ('pose', 'stand')})
s.say('ton', 'งั้นเหลืออีกคนเดียว ที่มีกุญแจห้องเรา', expr='determined', cam=ease(C('ton', 5.0), 2))
s.say('ploy', 'ลุงชัย ภารโรง', expr='surprised', cam=C('ploy'))
scenes.append(s)

# ------------------------------------------------------------------ S5 uncle Chai
s = Scene('canteen', tod='afternoon', music='light', amb='canteen', fade_in=0.3)
s.add('chai', 1250, 0.5, -1, 'broom', 'neutral')
s.add('ton', 0, 0.4, 1, 'stand', 'determined')
s.add('fon', -150, 0.3, 1, 'stand', 'sad')
s.wait(1.4, cam=(1050, -200, 1.3), label='chai',
      act={'chai': ('anim', 'nod', 1.4, dict(base='broom', n=3))})
s.wait(0.2, act={'ton': ('walk', 950, 0.4, dict(face=1)), 'fon': ('walk', 780, 0.3, dict(face=1))})
s.wait(4.4)
s.say('ton', 'ลุงชัยครับ เช้านี้ลุงเข้าไปในห้องผมบ้างไหมครับ', cam=M(['ton', 'chai'], 1.9))
s.say('chai', 'เข้าไปถูพื้นตอนสิบโมงนั่นแหละหลาน แต่ลุงไม่ได้แตะของใครนะ', cam=C('chai', 4.0))
s.say('chai', 'ลุงเป็นเบาหวาน หมอห้ามกินข้าวผัดมันๆ', expr='laugh', sfx=[(1.6, 'laugh', 0.5)])
s.say('chai', 'แต่แปลกอยู่อย่างนะ ตอนลุงเข้าไป ได้ยินเสียงกุกกักแถวหน้าต่าง', expr='worried')
s.say('chai', 'ลุงนึกว่าหนู เลยไม่ได้สนใจ')
s.say('chai', 'แล้วช่วงนี้ทุกเย็น ลุงได้ยินเสียงร้องเหมียวๆ อยู่หลังโรงยิมด้วย', expr='neutral',
      sfx=[(2.8, 'meow', 0.25)])
s.wait(0.6, cam=C('ton', 4.4), sfx=['whoosh'], act={'ton': ('expr', 'surprised')})
s.say('ton', 'เสียงเหมียว... รอยเท้ากลมๆ... เปลือกกุ้งหายไปด้วย...', expr='surprised',
      act={'ton': ('pose', 'think')})
s.say('ton', 'คนร้ายของเรา... อาจจะไม่ใช่คน!', expr='determined', cam=ease(C('ton', 5.6), 2),
      act={'ton': ('pose', 'magnify')})
s.say('fon', 'หมายความว่ายังไง', expr='surprised', cam=C('fon'))
s.say('ton', 'เลิกเรียนแล้วตามมา เราจะพาไปพบตัวคนร้าย', expr='smirk', cam=C('ton'))
scenes.append(s)

scenes.append(card_scene('หลังเลิกเรียน', None, dur=2.2, music=None))

# ------------------------------------------------------------------ S6 behind the gym
s = Scene('backyard', tod='evening', music='tense', amb='field_evening', fade_in=0.5,
          props=[('state', 'fish', draw_fish, None)])
for cid, x, d in [('ton', -1500, 0.4), ('fon', -1650, 0.2), ('bank', -1800, 0.5), ('ploy', -1950, 0.3)]:
    s.add(cid, x, d, 1, 'stand', 'worried')
s.add('cat', 600, -1.0, -1)
s.add('kit1', 575, -0.95, 1)
s.add('kit2', 650, -1.05, -1)
s.add('kit3', 705, -1.0, -1)
s.wait(0.3, cam=(-500, -220, 0.95), act={
    'ton': ('walk', -100, 0.4, dict(pose='magnify', face=1, speed=0.8)), 'fon': ('walk', -260, 0.2, dict(face=1, speed=0.8)),
    'bank': ('walk', -420, 0.5, dict(face=1, speed=0.8)), 'ploy': ('walk', -560, 0.3, dict(face=1, speed=0.8))})
s.narr('หลังเลิกเรียน ทั้งสี่คนเดินตามเสียงที่ลุงชัยบอก ไปจนถึงหลังโรงยิม')
s.wait(5.0, cam=ease((0, -220, 1.0), 4))
s.wait(1.2, sfx=['kitten', (0.6, 'kitten', 0.8)], act={c: ('expr', 'surprised') for c in ('ton', 'fon', 'bank', 'ploy')})
s.say('fon', 'ได้ยินเสียงอะไรไหม', expr='worried', cam=C('fon'))
s.wait(0.2, cam=(300, -180, 1.4), act={'cat': ('walk', 330, 0.0, dict(face=-1))})
s.wait(2.4, act={'cat': ('expr', 'hiss')}, sfx=[(1.5, 'hiss', 1.0)])
s.wait(1.5, act={'bank': [('expr', 'scared'), ('walk', -640, 0.25, dict(face=1))],
                 'ploy': ('expr', 'scared'), 'ton': ('expr', 'surprised')}, cam=(0, -200, 1.1))
s.say('bank', 'แมว! แมวดุ!', expr='scared', cam=C('bank'))
s.wait(1.6, cam=(640, -70, 3.2), sfx=['kitten', (0.7, 'kitten', 0.7)])
s.mus('warm')
s.say('ton', 'เจอตัวคนร้ายแล้ว', expr='smile', cam=C('ton'), act={'ton': ('pose', 'stand')})
s.say('ton', 'แม่แมว... กับลูกอีกสามตัว')
s.wait(0.3, act={'fon': ('walk', 140, 0.2, dict(face=1, speed=0.5))}, cam=(240, -170, 1.6))
s.wait(2.8, act={'fon': ('at', 2.0, ('pose', 'kneel'))})
s.say('fon', 'มันผอมมากเลย... ลูกมันก็ยังเล็กอยู่เลย', expr='sad', cam=C('fon', 4.0))
s.say('ploy', 'คงหิวจนต้องปีนหน้าต่าง เข้าไปหาอะไรกิน', expr='sad', cam=C('ploy'))
s.wait(0.3, act={'cat': [('expr', 'neutral'), ('walk', 215, 0.0, dict(face=-1, speed=0.5))]},
      cam=(240, -120, 2.2), sfx=[(1.4, 'meow', 0.5)])
s.wait(3.0)
s.say('fon', 'ยายเคยบอกเราว่า... ถ้ามีใครหิว ให้แบ่งกันกิน', expr='smile', cam=C('fon', 4.4))
s.wait(0.4, act={'fon': ('pose', 'stand')}, cam=(0, -200, 1.15))
s.wait(0.4, act={'fon': ('face', -1)})
s.say('fon', 'แบงค์... ขอโทษนะ ที่เราคิดว่าเป็นนาย', expr='sad', cam=M(['bank', 'fon'], 1.7))
s.say('bank', 'ไม่เป็นไรหรอก เราก็ดูน่าสงสัยจริงๆ แหละ', expr='laugh', cam=C('bank'),
      act={'bank': [('pose', 'stand'), ('face', 1)]})
s.say('bank', 'เรายังเหลือปลาทูอยู่ครึ่งตัว ให้แม่แมวละกัน', expr='happy', act={'bank': ('pose', 'hold_box')})
s.wait(0.2, cam=(0, -200, 1.15), act={'bank': ('walk', 60, 0.25, dict(pose='kneel', face=1, speed=0.6))})
s.wait(3.6, act={'prop': ('at', 3.2, ('fish', 120))})
s.wait(0.3, act={'cat': ('walk', 150, 0.0, dict(face=-1, speed=0.5)), 'bank': ('at', 0.5, ('walk', -120, 0.25, dict(face=1)))})
s.wait(2.2, sfx=[(0.8, 'meow', 0.5)], act={c: ('expr', 'laugh') for c in ('ton', 'fon', 'bank', 'ploy')})
s.add('ann', -1800, 0.0, 1, 'stand', 'surprised')
s.wait(0.2, act={'ann': ('walk', -520, 0.0, dict(face=1))}, cam=(-250, -220, 0.95))
s.say('ann', 'อ้าว พวกเธอมาทำอะไรกันตรงนี้', expr='surprised')
s.wait(1.4)
s.wait(0.3, act={'ploy': ('face', -1)})
s.say('ploy', 'ครูคะ เราขอรับเลี้ยงแมวพวกนี้ เป็นแมวประจำห้องได้ไหมคะ', expr='smile', cam=M(['ann', 'ploy'], 1.8))
s.wait(1.4, cam=C('ann', 3.8), act={'ann': [('pose', 'think'), ('expr', 'neutral')]})
s.say('ann', 'ได้จ้ะ แต่ทุกคนต้องช่วยกันดูแลนะ', expr='smile', act={'ann': ('pose', 'stand')})
s.say('ann', 'แล้วห้ามให้มันเข้าไปในห้องเรียนอีกล่ะ', expr='happy')
s.wait(2.0, cam=(-100, -220, 1.0), sfx=['laugh'],
      act={'ton': ('anim', 'jump', 1.4, dict(n=2)), 'bank': ('anim', 'jump', 1.4, dict(n=2)),
           'ploy': ('expr', 'happy'), 'fon': ('expr', 'laugh')})
scenes.append(s)

scenes.append(card_scene('เช้าวันต่อมา', None, dur=2.2, music=None))

# ------------------------------------------------------------------ S7 epilogue
s = Scene('classroom', tod='morning', music='hope', amb='classroom', fade_in=0.4, fade_out=1.2,
          props=classroom_props('none'))
s.add('bank', 250, 0.5, 1, 'stand', 'neutral')
s.add('ploy', -350, 0.3, 1, 'clipboard', 'smile')
s.add('ton', -60, 0.4, 1, 'stand', 'smile')
s.add('fon', -1650, 0.2, 1, 'hold_box', 'happy')
s.add('cat', 3000, -4.75, -1)
s.wait(0.3, cam=WIDE, sfx=['door'], act={'fon': ('walk', 120, 0.2, dict(pose='hold_box', face=1))})
s.wait(5.0)
s.say('fon', 'แบงค์ นี่ของนาย ยายห่อมาให้', expr='happy', cam=M(['fon', 'bank'], 1.9))
s.say('fon', 'ยายบอกว่า ขอบคุณที่แบ่งปลาให้แมวนะ')
s.say('bank', 'ข้าวผัดกุ้งของยาย! ในที่สุด!', expr='laugh', cam=C('bank'),
      act={'bank': ('anim', 'jump', 1.0, dict(n=2))})
s.wait(0.6, cam=C('ton', 3.6), act={'ton': ('pose', 'magnify')})
s.say('ton', 'คดีนี้... ปิดแล้ว', expr='smirk')
s.say('ton', 'คนร้ายตัวจริงไม่ใช่ใครหรอก มันคือความหิว', expr='smile')
s.say('ton', 'และบางที วิธีจับคนร้ายที่ดีที่สุด ก็ไม่ใช่การจับ', expr='neutral', cam=ease(C('ton', 4.6), 3))
s.say('ton', 'แต่คือการแบ่งกัน', expr='happy')
s.say('ploy', 'ต้น ถอดหมวกได้แล้ว', expr='angry', cam=C('ploy'))
s.say('ton', 'ครับ...', expr='sad', cam=C('ton'), sfx=[(0.8, 'laugh', 0.8)])
s.wait(0.3, cam=WIDE, act={'cat': ('place', 1000, -4.75, -1)}, sfx=[(0.6, 'meow', 0.6)])
s.wait(0.6, act={'cat': ('walk', 820, -4.75, dict(face=-1, speed=0.4))})
s.wait(1.6, cam=(820, -330, 2.4))
s.wait(0.8, cam=WIDE, act={c: [('face', 1), ('expr', 'surprised')] for c in ('bank', 'ploy', 'ton', 'fon')})
s.say('fon', 'ไม่ได้นะแม่ส้ม! ครูห้ามเข้าห้อง!', expr='laugh', sfx=[(1.2, 'laugh', 0.9)],
      act={c: ('expr', 'laugh') for c in ('bank', 'ploy', 'ton')})
s.narr('ตั้งแต่วันนั้น ห้อง ม.หนึ่งทับสอง ก็มีเพื่อนร่วมห้องเพิ่มขึ้นอีกสี่ตัว', cam=ease((300, -260, 0.7), 6))
s.wait(2.5)
scenes.append(s)

scenes.append(card_scene('จบ', 'ใครกินข้าวกล่องของฝน?', dur=5.0, music='hope',
                         small='ฝากกดติดตามช่อง หนังสั้นตัวก้าง'))

FILM = Film(scenes, 'lunchbox', narrator=('th-TH-NiwatNeural', 0, -14))

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', default='')
    ap.add_argument('--out', default='')
    ap.add_argument('--work', default='/tmp/lunch_work')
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
