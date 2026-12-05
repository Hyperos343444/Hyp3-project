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
    # ---- EP.2 seniors (ม.6) — yellow shirts
    'pete': dict(name='พี่พีท', role='กัปตันทีม ม.6', shirt='#e8c330', hair='spiky', scale=1.12, torso_w=1.15,
                 voice=('th-TH-NiwatNeural', -8, 6), color='#ffe066'),
    'sr1': dict(name='รุ่นพี่', role='', shirt='#e8c330', hair='buzz', scale=1.1, torso_w=1.2,
                voice=('th-TH-NiwatNeural', -4, 4), color='#ffe066'),
    'sr2': dict(name='รุ่นพี่', role='', shirt='#e8c330', hair='short', scale=1.08, torso_w=1.0,
                voice=('th-TH-NiwatNeural', -4, 4), color='#ffe066'),
    'sr3': dict(name='รุ่นพี่', role='', shirt='#e8c330', hair='messy', scale=1.1, torso_w=1.05,
                voice=('th-TH-NiwatNeural', -4, 4), color='#ffe066'),
    'sr4': dict(name='รุ่นพี่', role='', shirt='#e8c330', hair='short', scale=1.13, torso_w=1.25, gloves=True,
                voice=('th-TH-NiwatNeural', -4, 4), color='#ffe066'),
    # ---- story 2: ใครกินข้าวกล่องของฝน?
    'ton': dict(name='ต้น', role='นักสืบประจำห้อง (ที่ไม่มีใครแต่งตั้ง)', shirt='#8a6a46', hair='fedora', scale=0.92,
                torso_w=1.0, voice=('en-US-BrianMultilingualNeural', 0, -2), color='#e8c07a'),
    'fon': dict(name='ฝน', role='เจ้าของข้าวกล่อง', shirt='#e05a8a', hair='long', scale=0.9, torso_w=0.92,
                skirt='#2d3a6b', voice=('en-US-AvaMultilingualNeural', 0, -6), color='#ff9ab8'),
    'bank': dict(name='แบงค์', role='ผู้ต้องสงสัยหมายเลขหนึ่ง', shirt='#6aa83a', hair='short', scale=0.98, torso_w=1.4,
                 voice=('en-US-AndrewMultilingualNeural', -6, -4), color='#a6e07a'),
    'ploy': dict(name='พลอย', role='หัวหน้าห้อง', shirt='#3b7dd8', hair='ponytail', scale=0.92, torso_w=0.9,
                 glasses=True, skirt='#2d3a6b', voice=('pt-BR-ThalitaMultilingualNeural', 12, -2), color='#7fb4ff'),
    'ann': dict(name='ครูแอน', role='ครูประจำชั้น', shirt='#f2f2f2', hair='bun', scale=1.05, torso_w=1.0,
                skirt='#4a3a6a', voice=('en-US-AvaMultilingualNeural', -14, -10), color='#d9b3ff'),
    'chai': dict(name='ลุงชัย', role='ภารโรง', shirt='#9c8a5a', hair='bald', scale=1.02, torso_w=1.15,
                 voice=('it-IT-GiuseppeMultilingualNeural', -4, -10), color='#e0cf94'),
    'cat': dict(name='แม่ส้ม', role='', kind='cat', cat_color='#f0a040', scale=1.0, voice=None, color='#f0a040'),
    'kit1': dict(name='', role='', kind='cat', cat_color='#f2b860', scale=0.5, voice=None, color='#f0a040'),
    'kit2': dict(name='', role='', kind='cat', cat_color='#e9e2d6', scale=0.48, voice=None, color='#f0a040'),
    'kit3': dict(name='', role='', kind='cat', cat_color='#5a5a5a', scale=0.46, voice=None, color='#f0a040'),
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
