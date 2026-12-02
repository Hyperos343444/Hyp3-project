"""Character sheet: looks and voices stay identical in every scene."""

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


SKIN = hexc('#f3d2b3')
LIMB = hexc('#26232b')

# voice: (edge voice, pitch Hz offset, rate %)
CHARS = {
    'non': dict(name='นนท์', role='กัปตันทีม', shirt='#d63a3a', hair='spiky', scale=1.0,
                torso_w=1.0, armband=True, voice=('th-TH-NiwatNeural', 0, 4), color='#ff6b6b'),
    'phum': dict(name='ภูมิ', role='กองหน้า', shirt='#2f6fd6', hair='headband', scale=1.0,
                 torso_w=1.22, voice=('th-TH-NiwatNeural', 12, 0), color='#6aa8ff'),
    'james': dict(name='เจมส์', role='กองกลาง', shirt='#2fa35a', hair='messy', scale=0.86,
                  torso_w=0.92, voice=('th-TH-NiwatNeural', 34, 8), color='#5fe08a'),
    'boss': dict(name='บอส', role='กองหลัง', shirt='#4a4d55', hair='buzz', scale=1.1,
                 torso_w=1.3, voice=('th-TH-NiwatNeural', -22, -4), color='#c7cbd6'),
    'tae': dict(name='เต้', role='ผู้รักษาประตู', shirt='#f08a24', hair='fluffy', scale=0.97,
                torso_w=1.0, gloves=True, voice=('th-TH-NiwatNeural', 26, 14), color='#ffad5c'),
    'mix': dict(name='มิกซ์', role='กองกลาง / ตัวสำรอง', shirt='#8a4fd1', hair='sidepart', scale=1.0,
                torso_w=0.88, glasses=True, voice=('th-TH-NiwatNeural', 8, -8), color='#c39bff'),
    'phop': dict(name='ครูภพ', role='โค้ช / ครูพละ', shirt='#1f2f57', hair='cap', scale=1.1,
                 torso_w=1.08, tracksuit=True, whistle=True, voice=('th-TH-NiwatNeural', -14, -10),
                 color='#ffd76a'),
    # extras
    'detective': dict(name='นักสืบ', role='', shirt='#7a5a3c', hair='fedora', scale=1.0, torso_w=1.15,
                      tracksuit=True, voice=('th-TH-NiwatNeural', -10, 0), color='#e0b070'),
    'girl': dict(name='ฝน', role='', shirt='#e05a8a', hair='messy', scale=0.95, torso_w=0.95,
                 voice=('th-TH-NiwatNeural', 40, 0), color='#ff9ab8'),
    'student1': dict(name='นักเรียน', role='', shirt='#d9d9d9', hair='short', scale=0.98, torso_w=1.0,
                     voice=('th-TH-NiwatNeural', 10, 0), color='#dddddd'),
}

NARRATOR_VOICE = ('th-TH-NiwatNeural', -34, -12)


def get(cid):
    return CHARS[cid]
