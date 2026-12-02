"""Scene DSL -> compiled timeline -> audio mix + parallel frame render."""
import math
import os
import subprocess
import sys
import numpy as np
import cairo

import audio as A
import figure as F
import scenes as S
import text as T
from chars import CHARS, NARRATOR_VOICE, hexc

W, H, FPS = 1920, 1080, 24
DEPTH_Y = 55.0
LETTERBOX = 70

WALK_SPEED, JOG_SPEED, RUN_SPEED = 150.0, 300.0, 430.0
STRIDE = {'walk': 75.0, 'jog': 110.0, 'run': 140.0}


def depth_scale(d):
    return 1 + d * 0.12


# ============================================================ DSL
class Scene:
    def __init__(self, bg, tod='afternoon', music=None, amb=None, bg_kw=None, outfit='practice',
                 fade_in=0.0, fade_out=0.0, card=None, props=None, music_gain=1.0, grade=True):
        self.bg, self.tod, self.music, self.amb = bg, tod, music, amb
        self.bg_kw = bg_kw or {}
        self.outfit = outfit
        self.fade_in, self.fade_out = fade_in, fade_out
        self.card = card
        self.props = props or []
        self.actors = {}
        self.beats = []
        self.music_gain = music_gain
        self.grade = grade
        self.ball0 = None

    def add(self, cid, x, d=0.0, facing=1, pose='stand', expr='neutral', outfit=None):
        self.actors[cid] = dict(x=x, d=d, facing=facing, pose=pose, expr=expr,
                                outfit=outfit or self.outfit)
        return self

    def ball(self, x, d=0.0, h=0.0):
        self.ball0 = (x, d, h)
        return self

    def say(self, who, text, expr=None, cam=None, act=None, gap=0.35, sfx=None, label=None, look=None):
        self.beats.append(dict(kind='say', who=who, text=text, expr=expr, cam=cam, act=act or {},
                               gap=gap, sfx=sfx or [], label=label))
        return self

    def narr(self, text, cam=None, act=None, gap=0.4, sfx=None):
        self.beats.append(dict(kind='say', who='narrator', text=text, expr=None, cam=cam, act=act or {},
                               gap=gap, sfx=sfx or [], label=None))
        return self

    def mus(self, mood, gain=1.0):
        self.beats.append(dict(kind='music', mood=mood, gain=gain))
        return self

    def caption(self, text, dur=3.0, color='#f5c542'):
        self.beats.append(dict(kind='caption', text=text, dur=dur, color=color))
        return self

    def wait(self, dur, cam=None, act=None, sfx=None, label=None):
        self.beats.append(dict(kind='wait', dur=dur, cam=cam, act=act or {}, sfx=sfx or [], label=label))
        return self


def card_scene(title, sub=None, dur=3.0, music=None, small=None):
    s = Scene('black', music=music, card=(title, sub, small), fade_in=0.5, fade_out=0.5, grade=False)
    s.wait(dur)
    return s


# ============================================================ compile
class Film:
    def __init__(self, scenes, name, narrator=None):
        self.scenes = scenes
        self.name = name
        self.narrator = narrator or NARRATOR_VOICE

    # -------------------------------------------------- tts
    def prepare_tts(self):
        items = []
        for sc in self.scenes:
            for b in sc.beats:
                if b['kind'] == 'say':
                    items.append((self.voice(b['who']), b['text']))
        self.tts = A.tts_batch(items)

    def voice(self, who):
        return self.narrator if who == 'narrator' else CHARS[who]['voice']

    # -------------------------------------------------- compile
    def compile(self):
        self.prepare_tts()
        t = 0.0
        self.lines = []      # dict(t0,t1,who,text,env)
        self.sfx = []        # (t, name, gain, kwargs)
        self.labels = []     # (t, cid)
        self.music_segs = []  # (t0,t1,mood,gain)
        self.amb_segs = []
        self.sc_times = []
        self.mus_marks = []
        self.captions = []
        for si, sc in enumerate(self.scenes):
            sc.t0 = t
            if sc.music != 'keep':
                self.mus_marks.append((t, sc.music, sc.music_gain))
            sc.tracks = {cid: [] for cid in sc.actors}
            sc.exprs = {cid: [(t, a['expr'])] for cid, a in sc.actors.items()}
            sc.talk = {cid: [] for cid in sc.actors}
            sc.cams = []
            sc.ball_tr = []
            sc.events = []  # (t, 'netshake', side)
            for cid, a in sc.actors.items():
                sc.tracks[cid].append(dict(t0=t, kind='hold', x=a['x'], d=a['d'], facing=a['facing'],
                                           pose=a['pose']))
            if sc.ball0:
                x, d, h = sc.ball0
                sc.ball_tr.append(dict(t0=t, kind='place', x=x, d=d, h=h))
            for b in sc.beats:
                if b['kind'] == 'music':
                    self.mus_marks.append((t, b['mood'], b['gain']))
                    continue
                if b['kind'] == 'caption':
                    self.captions.append((t, b['text'], b['dur'], b['color']))
                    continue
                if b['kind'] == 'say':
                    wav = self.tts[(self.voice(b['who']), b['text'])]
                    dur = len(wav) / A.SR
                    total = dur + b['gap']
                    self.lines.append(dict(t0=t, t1=t + dur, who=b['who'], text=b['text'], wav=wav,
                                           env=A.envelope(wav, FPS)))
                    if b['who'] in sc.actors:
                        sc.talk[b['who']].append((t, t + dur, len(self.lines) - 1))
                        if b['expr']:
                            sc.exprs[b['who']].append((t, b['expr']))
                else:
                    total = b['dur']
                if b.get('label'):
                    labs = b['label'] if isinstance(b['label'], (list, tuple)) else [b['label']]
                    for k, cid in enumerate(labs):
                        self.labels.append((t + 0.2 + k * 0.15, cid, k))
                for name in b['sfx']:
                    if isinstance(name, tuple):
                        off, nm = name[0], name[1]
                        g = name[2] if len(name) > 2 else 1.0
                    else:
                        off, nm, g = 0, name, 1.0
                    self.sfx.append((t + off, nm, g))
                self._apply_acts(sc, t, b['act'])
                if b['cam'] is not None:
                    self._cam(sc, t, b['cam'])
                t += total
            sc.t1 = t
            if not sc.cams:
                self._cam(sc, sc.t0, ('wide',))
            if sc.amb:
                self.amb_segs.append((sc.t0, sc.t1, sc.amb))
            # footsteps
            for cid, tr in sc.tracks.items():
                for seg in tr:
                    if seg['kind'] == 'move':
                        self._footsteps(sc, seg)
        self.duration = t
        for i, (t0, mood, g) in enumerate(self.mus_marks):
            t1 = self.mus_marks[i + 1][0] if i + 1 < len(self.mus_marks) else t
            if mood and t1 > t0:
                self.music_segs.append((t0, t1, mood, g))
        print(f'[film] {self.name}: {len(self.scenes)} scenes, {t:.1f}s, {len(self.lines)} lines', flush=True)

    # -------------------------------------------------- actor state
    def state(self, sc, cid, t, blend=True):
        tr = sc.tracks[cid]
        i = 0
        for k, seg in enumerate(tr):
            if seg['t0'] <= t + 1e-9:
                i = k
        seg = tr[i]
        st = self._eval(seg, t)
        if blend and i > 0 and seg['kind'] in ('hold', 'anim', 'move'):
            bt = seg.get('blend', 0.25)
            if t - seg['t0'] < bt:
                prev = self._eval(tr[i - 1], seg['t0'])
                u = F.ease((t - seg['t0']) / bt)
                st['pose'] = F.blend(prev['pose'], st['pose'], u)
        return st

    def _eval(self, seg, t):
        k = seg['kind']
        if k == 'hold':
            return dict(x=seg['x'], d=seg['d'], facing=seg['facing'], pose=dict(F.POSES[seg['pose']]),
                        pose_name=seg['pose'])
        if k == 'move':
            dur = seg['t1'] - seg['t0']
            u = min(1.0, max(0.0, (t - seg['t0']) / dur)) if dur > 0 else 1
            x = F.lerp(seg['x0'], seg['x1'], u)
            d = F.lerp(seg['d0'], seg['d1'], u)
            if u >= 1:
                return dict(x=seg['x1'], d=seg['d1'], facing=seg['end_facing'],
                            pose=dict(F.POSES[seg['end_pose']]), pose_name=seg['end_pose'])
            dist = abs(x - seg['x0']) + abs(d - seg['d0']) * 60
            ph = dist / STRIDE[seg['gait']] * math.pi
            g = seg['gait']
            pose = F.walk_pose(ph) if g == 'walk' else F.run_pose(ph) if g == 'run' else F.jog_pose(ph)
            if seg.get('tired'):
                pose['lean'] += 10
                pose['head'] += 10
            return dict(x=x, d=d, facing=seg['facing'], pose=pose, pose_name=g)
        if k == 'anim':
            dur = seg['t1'] - seg['t0']
            u = min(1.0, max(0.0, (t - seg['t0']) / dur))
            name = seg['name']
            x = F.lerp(seg['x0'], seg['x1'], F.ease(u))
            d = seg['d']
            if u >= 1 and name not in ('dive',):
                return dict(x=seg['x1'], d=d, facing=seg['facing'], pose=dict(F.POSES[seg['end_pose']]),
                            pose_name=seg['end_pose'])
            if name == 'kick':
                pose = F.kick_pose(u, seg.get('power', 1.0))
            elif name == 'dive':
                pose = F.dive_pose(u)
                if u >= 1:
                    pose = dict(F.POSES['lie'])
            elif name == 'jump':
                pose = F.jump_pose(u * seg.get('n', 1) % 1.0)
            elif name == 'nod':
                pose = dict(F.POSES[seg['base']])
                pose['head'] += 14 * math.sin(u * math.pi * 2 * seg.get('n', 2)) ** 2
            elif name == 'shake':
                pose = dict(F.POSES[seg['base']])
                pose['head'] += 6 * math.sin(u * math.pi * 6)
            elif name == 'laugh':
                pose = dict(F.POSES[seg['base']])
                pose['lean'] += 10 * abs(math.sin(u * math.pi * 6))
                pose['lift'] += 3 * abs(math.sin(u * math.pi * 6))
            elif name == 'wave':
                pose = dict(F.POSES['wave'])
                pose['elR'] = 20 + 30 * math.sin(u * math.pi * 6)
            elif name == 'fall':
                pose = F.blend(F.POSES['stand'], F.POSES['lie'], F.ease(min(1, u * 1.6)))
            elif name == 'duck':
                pose = F.blend(F.POSES['gk_ready'], F.POSES['cover'], F.ease(min(1, u * 4)))
            elif name == 'stumble':
                pose = F.run_pose(u * 6)
                pose['lean'] += 30 * math.sin(u * math.pi)
            elif name == 'tackle':
                pose = F.blend(F.POSES['ready'], F.kick_pose(0.45, 0.6), math.sin(u * math.pi))
            else:
                pose = dict(F.POSES.get(name, F.POSES['stand']))
            return dict(x=x, d=d, facing=seg['facing'], pose=pose, pose_name=name)
        raise ValueError(k)

    def _cur(self, sc, cid, t):
        st = self.state(sc, cid, t, blend=False)
        # truncate a running move/anim at t so new segment starts from here
        return st

    def _apply_acts(self, sc, t, acts):
        for cid, spec in acts.items():
            specs = spec if isinstance(spec, list) else [spec]
            for sp in specs:
                at = t
                if sp[0] == 'at':
                    at = t + sp[1]
                    sp = sp[2]
                if cid == 'ball':
                    self._ball_act(sc, at, sp)
                elif cid == 'cam':
                    self._cam(sc, at, sp)
                elif cid == 'sfx':
                    self.sfx.append((at, sp[0], sp[1] if len(sp) > 1 else 1.0))
                elif cid == 'event':
                    sc.events.append((at,) + tuple(sp))
                elif cid == 'prop':
                    sc.events.append((at, 'prop', sp[0], sp[1]))
                else:
                    self._actor_act(sc, cid, at, sp)

    def _actor_act(self, sc, cid, t, sp):
        st = self._cur(sc, cid, t)
        tr = sc.tracks[cid]
        kind = sp[0]
        x, d, f, pn = st['x'], st['d'], st['facing'], st.get('pose_name', 'stand')
        if pn in ('walk', 'run', 'jog'):
            pn = 'stand'
        if kind in ('walk', 'run', 'jog'):
            x1 = sp[1]
            d1 = sp[2] if len(sp) > 2 and sp[2] is not None else d
            opts = sp[3] if len(sp) > 3 else {}
            spd = {'walk': WALK_SPEED, 'jog': JOG_SPEED, 'run': RUN_SPEED}[kind] * opts.get('speed', 1.0)
            dist = math.hypot(x1 - x, (d1 - d) * 60)
            dur = opts.get('dur', max(0.3, dist / spd))
            facing = 1 if x1 >= x else -1
            if abs(x1 - x) < 5:
                facing = f
            tr.append(dict(t0=t, t1=t + dur, kind='move', x0=x, d0=d, x1=x1, d1=d1, gait=kind, facing=facing,
                           end_facing=opts.get('face', facing), end_pose=opts.get('pose', 'stand'),
                           tired=opts.get('tired', False), blend=0.15))
        elif kind == 'pose':
            tr.append(dict(t0=t, kind='hold', x=x, d=d, facing=sp[2] if len(sp) > 2 else f, pose=sp[1]))
        elif kind == 'face':
            tr.append(dict(t0=t, kind='hold', x=x, d=d, facing=sp[1], pose=pn, blend=0.12))
        elif kind == 'place':
            tr.append(dict(t0=t, kind='hold', x=sp[1], d=sp[2] if len(sp) > 2 else d,
                           facing=sp[3] if len(sp) > 3 else f, pose=sp[4] if len(sp) > 4 else pn, blend=0.0))
        elif kind == 'expr':
            sc.exprs[cid].append((t, sp[1]))
        elif kind == 'anim':
            name = sp[1]
            dur = sp[2] if len(sp) > 2 else 0.8
            opts = sp[3] if len(sp) > 3 else {}
            end_pose = opts.get('end', pn if name not in ('fall', 'dive') else 'lie')
            dx = opts.get('dx', 0)
            tr.append(dict(t0=t, t1=t + dur, kind='anim', name=name, x0=x, x1=x + dx * f, d=d, facing=f,
                           end_pose=end_pose, base=opts.get('base', pn), n=opts.get('n', 2),
                           power=opts.get('power', 1.0), blend=0.12))
            if name == 'dive':
                self.sfx.append((t + dur * 0.6, 'thud', 0.8))
            if name == 'fall':
                self.sfx.append((t + dur * 0.55, 'thud', 0.7))
        elif kind == 'kick':
            # ('kick', x_target, d_target, height, flight_dur, opts)
            tx, td = sp[1], sp[2]
            hgt = sp[3] if len(sp) > 3 else 0
            fd = sp[4] if len(sp) > 4 else 0.7
            opts = sp[5] if len(sp) > 5 else {}
            kd = 0.6
            tr.append(dict(t0=t, t1=t + kd, kind='anim', name='kick', x0=x, x1=x, d=d, facing=f,
                           end_pose=opts.get('end', 'stand'), base=pn, power=opts.get('power', 1.0), blend=0.1))
            tc = t + kd * 0.42
            self.sfx.append((tc, 'kick', opts.get('vol', 1.0)))
            foot_x = x + f * 22 * CHARS[cid]['scale']
            self._ball_act(sc, tc, ('fly', tx, td, hgt, fd, dict(opts, x0=foot_x, d0=d)))
        else:
            raise ValueError(sp)

    def _ball_act(self, sc, t, sp):
        b = self.ball_state(sc, t)
        kind = sp[0]
        if kind == 'place':
            sc.ball_tr.append(dict(t0=t, kind='place', x=sp[1], d=sp[2] if len(sp) > 2 else 0,
                                   h=sp[3] if len(sp) > 3 else 0))
        elif kind == 'hide':
            sc.ball_tr.append(dict(t0=t, kind='hide'))
        elif kind in ('fly', 'roll'):
            tx, td = sp[1], sp[2]
            h = sp[3] if kind == 'fly' else 0
            dur = sp[4] if kind == 'fly' else (sp[3] if len(sp) > 3 else 1.0)
            opts = (sp[5] if len(sp) > 5 else {}) if kind == 'fly' else (sp[4] if len(sp) > 4 else {})
            x0 = opts.get('x0', b['x'])
            d0 = opts.get('d0', b['d'])
            sc.ball_tr.append(dict(t0=t, t1=t + dur, kind=kind, x0=x0, d0=d0, h0=b.get('h', 0) if kind == 'roll' else 4,
                                   x1=tx, d1=td, h=h, h1=opts.get('h1', 0)))
            res = opts.get('result')
            if res == 'goal':
                self.sfx.append((t + dur, 'net', 1.0))
                sc.events.append((t + dur, 'netshake'))
            if res == 'bounce' or (kind == 'fly' and opts.get('h1', 0) == 0 and h > 0):
                self.sfx.append((t + dur, 'bounce', 0.6))
            after = opts.get('after')
            if after:
                self._ball_act(sc, t + dur, after)
        elif kind == 'held':
            sc.ball_tr.append(dict(t0=t, kind='held', cid=sp[1]))
        elif kind == 'dribble':
            sc.ball_tr.append(dict(t0=t, kind='dribble', cid=sp[1]))

    def ball_state(self, sc, t):
        tr = sc.ball_tr
        if not tr:
            return dict(x=0, d=0, h=0, vis=False, rot=0)
        seg = None
        for s in tr:
            if s['t0'] <= t + 1e-9:
                seg = s
        if seg is None:
            return dict(x=0, d=0, h=0, vis=False, rot=0)
        k = seg['kind']
        if k == 'hide':
            return dict(x=0, d=0, h=0, vis=False, rot=0)
        if k == 'place':
            return dict(x=seg['x'], d=seg['d'], h=seg['h'], vis=True, rot=0)
        if k in ('fly', 'roll'):
            dur = seg['t1'] - seg['t0']
            u = min(1.0, (t - seg['t0']) / dur) if dur > 0 else 1
            if k == 'roll':
                v = 1 - (1 - u) ** 2
            else:
                v = u
            x = F.lerp(seg['x0'], seg['x1'], v)
            d = F.lerp(seg['d0'], seg['d1'], v)
            hh = F.lerp(seg['h0'], seg['h1'], v) + seg['h'] * 4 * u * (1 - u)
            return dict(x=x, d=d, h=hh, vis=True, rot=(x - seg['x0']) / 11.0)
        if k in ('held', 'dribble'):
            st = self.state(sc, seg['cid'], t)
            if k == 'held':
                J = F.skeleton(st['pose'], CHARS[seg['cid']]['scale'])
                hx = (J['handL'][0] + J['handR'][0]) / 2
                hy = (J['handL'][1] + J['handR'][1]) / 2
                return dict(x=st['x'] + st['facing'] * hx * depth_scale(st['d']), d=st['d'] + 0.01,
                            h=-hy * depth_scale(st['d']), vis=True, rot=0)
            return dict(x=st['x'] + st['facing'] * 30, d=st['d'] + 0.02, h=0, vis=True, rot=st['x'] / 11.0)
        return dict(x=0, d=0, h=0, vis=False, rot=0)

    # -------------------------------------------------- camera
    def _cam(self, sc, t, spec):
        mode = 'cut'
        dur = 0.0
        if isinstance(spec, dict):
            mode = spec.get('mode', 'ease')
            dur = spec.get('dur', 1.0)
            spec = spec['to']
        sc.cams.append(dict(t=t, spec=spec, mode=mode, dur=dur))

    def resolve_cam(self, sc, spec, t):
        if isinstance(spec, tuple) and len(spec) == 3 and all(isinstance(v, (int, float)) for v in spec):
            return spec
        kind = spec[0]
        if kind == 'wide':
            z = spec[2] if len(spec) > 2 else 0.9
            if len(spec) > 1 and spec[1] is not None:
                cx = spec[1]
            else:
                xs = [self.state(sc, c, t)['x'] for c in sc.actors] or [0]
                cx = (min(xs) + max(xs)) / 2
            cy = spec[3] if len(spec) > 3 else -170
            return (cx, cy, z)
        if kind == 'med':
            ids = spec[1]
            z = spec[2] if len(spec) > 2 else 2.2
            sts = [self.state(sc, c, t) for c in ids]
            cx = sum(s['x'] for s in sts) / len(sts)
            cy = sum(s['d'] * DEPTH_Y for s in sts) / len(sts) - 115 + (spec[3] if len(spec) > 3 else 0)
            return (cx, cy, z)
        if kind == 'close':
            cid = spec[1]
            z = spec[2] if len(spec) > 2 else 4.6
            st = self.state(sc, cid, t)
            if CHARS[cid].get('kind') == 'cat':
                k = CHARS[cid]['scale'] * depth_scale(st['d'])
                return (st['x'] + st['facing'] * 20 * k, st['d'] * DEPTH_Y - 40 * k, z)
            ds = depth_scale(st['d'])
            J = F.skeleton(st['pose'], CHARS[cid]['scale'])
            hx = st['x'] + st['facing'] * J['head'][0] * ds
            hy = st['d'] * DEPTH_Y + J['head'][1] * ds
            off = spec[3] if len(spec) > 3 else 0.0
            return (hx + st['facing'] * off, hy + 18, z)
        if kind == 'ots':
            a, b = spec[1], spec[2]
            z = spec[3] if len(spec) > 3 else 3.0
            sa, sb = self.state(sc, a, t), self.state(sc, b, t)
            cx = sa['x'] * 0.35 + sb['x'] * 0.65
            return (cx, -125 + sb['d'] * DEPTH_Y, z)
        if kind == 'follow':
            return spec
        raise ValueError(spec)

    def cam_at(self, sc, t):
        cams = sc.cams
        cur = None
        idx = 0
        for i, c in enumerate(cams):
            if c['t'] <= t + 1e-9:
                cur, idx = c, i
        if cur is None:
            cur, idx = cams[0], 0

        def val(c, tt):
            sp = c['spec']
            if sp[0] == 'follow':
                cid = sp[1]
                st = self.state(sc, cid, tt)
                z = sp[2] if len(sp) > 2 else 1.6
                return (st['x'] + st['facing'] * (sp[3] if len(sp) > 3 else 120), -120 + st['d'] * DEPTH_Y, z)
            return c.get('_v') or self.resolve_cam(sc, sp, c['t'])

        for c in cams:
            if '_v' not in c and c['spec'][0] != 'follow':
                c['_v'] = self.resolve_cam(sc, c['spec'], c['t'])
        v = val(cur, t)
        if cur['mode'] == 'ease' and idx > 0 and cur['dur'] > 0:
            u = (t - cur['t']) / cur['dur']
            if u < 1:
                pv = val(cams[idx - 1], t)
                e = F.ease(u)
                # zoom in log space
                z = math.exp(F.lerp(math.log(pv[2]), math.log(v[2]), e))
                return (F.lerp(pv[0], v[0], e), F.lerp(pv[1], v[1], e), z)
        return v

    # -------------------------------------------------- footsteps
    def _footsteps(self, sc, seg):
        dist = abs(seg['x1'] - seg['x0']) + abs(seg['d1'] - seg['d0']) * 60
        stride = STRIDE[seg['gait']]
        n = int(dist / stride)
        dur = seg['t1'] - seg['t0']
        for i in range(1, n + 1):
            tt = seg['t0'] + dur * (i * stride / dist)
            g = {'walk': 0.6, 'jog': 0.85, 'run': 1.0}[seg['gait']]
            self.sfx.append((tt, 'step', g))

    # ================================================== audio
    def render_audio(self, path):
        n = int((self.duration + 1) * A.SR)
        dia = np.zeros(n, np.float32)
        for ln in self.lines:
            A.put(dia, ln['wav'] * 0.9, ln['t0'])
        fx = np.zeros(n, np.float32)
        cache = {}
        for i, (t, name, g) in enumerate(self.sfx):
            if name == 'step':
                s = A.sfx_step('grass', i)
            else:
                if name not in cache:
                    cache[name] = A.SFX[name]()
                s = cache[name]
            A.put(fx, s * g, t)
        amb = np.zeros(n, np.float32)
        for t0, t1, kind in self.amb_segs:
            seg = A.ambience(kind, t1 - t0 + 1.0)
            fade = np.ones(len(seg), np.float32)
            k = int(0.5 * A.SR)
            fade[:k] = np.linspace(0, 1, k)
            fade[-k:] = np.linspace(1, 0, k)
            A.put(amb, seg * fade, t0)
        mus = np.zeros(n, np.float32)
        # merge consecutive same mood
        merged = []
        for t0, t1, mood, g in self.music_segs:
            if merged and merged[-1][2] == mood and abs(merged[-1][1] - t0) < 0.05 and merged[-1][3] == g:
                merged[-1][1] = t1
            else:
                merged.append([t0, t1, mood, g])
        for i, (t0, t1, mood, g) in enumerate(merged):
            seg = A.music(mood, t1 - t0 + 1.5, seed=i) * g
            k = int(1.0 * A.SR)
            fade = np.ones(len(seg), np.float32)
            fade[:k] = np.linspace(0, 1, k)
            fade[-int(1.5 * A.SR):] = np.linspace(1, 0, int(1.5 * A.SR))
            A.put(mus, seg * fade, t0 - 0.25)
        # ducking
        env = np.zeros(n, np.float32)
        for ln in self.lines:
            i0, i1 = int((ln['t0'] - 0.15) * A.SR), int((ln['t1'] + 0.25) * A.SR)
            env[max(0, i0):i1] = 1
        k = int(0.25 * A.SR)
        env = np.convolve(env, np.ones(k) / k, mode='same')
        duck = 1 - 0.55 * env
        mix = dia * 1.0 + fx * 0.55 + amb * 0.30 + mus * 0.16 * duck
        pk = np.abs(mix).max()
        if pk > 0.97:
            mix = np.tanh(mix / pk * 1.2) * 0.95
        raw = path + '.f32'
        mix.astype(np.float32).tofile(raw)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(A.SR), '-ac', '1', '-i', raw,
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'pcm_s16le', path],
                       check=True)
        os.remove(raw)

    # ================================================== video
    def scene_at(self, t):
        for sc in self.scenes:
            if sc.t0 <= t < sc.t1:
                return sc
        return self.scenes[-1]

    def draw_frame(self, ctx, t):
        sc = self.scene_at(t)
        ctx.identity_matrix()
        ctx.set_source_rgb(0, 0, 0)
        ctx.paint()
        cam = self.cam_at(sc, t)
        cx, cy, z = cam
        # handheld drift
        hz = 0.6 + z * 0.25
        cx += (math.sin(t * 0.9) * 2.0 + math.sin(t * 2.3) * 0.8) * hz / z
        cy += (math.sin(t * 1.1 + 1) * 1.6 + math.sin(t * 2.9) * 0.6) * hz / z
        ctx.translate(W / 2, H / 2)
        ctx.scale(z, z)
        ctx.translate(-cx, -cy)
        camv = (cx, cy, z)
        kw = dict(sc.bg_kw)
        if sc.bg not in ('black',):
            kw.setdefault('tod', sc.tod)
        # net shake
        shake = 0.0
        for ev in sc.events:
            if ev[1] == 'netshake' and 0 <= t - ev[0] < 0.8:
                shake = (1 - (t - ev[0]) / 0.8) * math.sin((t - ev[0]) * 40)
        if sc.bg == 'goal_front':
            kw['shake'] = shake
        S.BG[sc.bg](ctx, camv, t, **kw)
        if sc.bg == 'field' and shake:
            S.goal_side(ctx, 4000, -1, shake=shake)
        self._cur_scene = sc
        for pr in sc.props:
            self.draw_prop(ctx, pr, t)
        # actors & ball sorted by depth
        items = []
        for cid in sc.actors:
            st = self.state(sc, cid, t)
            items.append((st['d'], 'a', cid, st))
        b = self.ball_state(sc, t)
        if b['vis']:
            items.append((b['d'] + 0.001, 'b', None, b))
        items.sort(key=lambda it: it[0])
        for d, kind, cid, st in items:
            if kind == 'a':
                self.draw_actor(ctx, sc, cid, st, t)
            else:
                self.draw_ball(ctx, st)
        if sc.bg in S.FG:
            S.FG[sc.bg](ctx, camv, t)
        # ------------- screen space overlays
        ctx.identity_matrix()
        if sc.grade and sc.bg != 'black':
            tint = S.TOD.get(sc.tod, S.TOD['noon'])[3]
            if tint != (1.0, 1.0, 1.0):
                ctx.set_operator(cairo.OPERATOR_MULTIPLY)
                ctx.set_source_rgb(*tint)
                ctx.paint()
                ctx.set_operator(cairo.OPERATOR_OVER)
            vg = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
            vg.add_color_stop_rgba(0, 0, 0, 0, 0)
            vg.add_color_stop_rgba(1, 0, 0, 0, 0.45)
            ctx.set_source(vg)
            ctx.paint()
            if sc.tod == 'rain':
                self.draw_rain(ctx, t)
        if sc.card:
            self.draw_card(ctx, sc, t)
        # letterbox
        ctx.set_source_rgb(0, 0, 0)
        ctx.rectangle(0, 0, W, LETTERBOX); ctx.fill()
        ctx.rectangle(0, H - LETTERBOX, W, LETTERBOX); ctx.fill()
        self.draw_labels(ctx, t)
        self.draw_captions(ctx, t)
        self.draw_subs(ctx, t)
        # fades
        a = 0.0
        if sc.fade_in and t - sc.t0 < sc.fade_in:
            a = max(a, 1 - (t - sc.t0) / sc.fade_in)
        if sc.fade_out and sc.t1 - t < sc.fade_out:
            a = max(a, 1 - (sc.t1 - t) / sc.fade_out)
        if a > 0:
            ctx.set_source_rgba(0, 0, 0, a)
            ctx.paint()

    def draw_actor(self, ctx, sc, cid, st, t):
        ch = CHARS[cid]
        if ch.get('kind') == 'cat':
            expr = 'neutral'
            for (tt, e) in sc.exprs[cid]:
                if tt <= t:
                    expr = e
            F.draw_cat(ctx, st['x'], st['d'] * DEPTH_Y, depth_scale(st['d']) * ch['scale'], st['facing'], t,
                       st.get('pose_name') in ('walk', 'run', 'jog'), ch['cat_color'], expr, hash(cid) % 7)
            return
        pose = dict(st['pose'])
        # idle breathing / life
        ph = hash(cid) % 100 / 10.0
        if st.get('pose_name') not in ('walk', 'run', 'jog'):
            pose['shL'] += math.sin(t * 1.6 + ph) * 1.5
            pose['shR'] -= math.sin(t * 1.6 + ph) * 1.5
            pose['head'] += math.sin(t * 0.8 + ph) * 1.2
        expr = 'neutral'
        for (tt, e) in sc.exprs[cid]:
            if tt <= t:
                expr = e
        mouth = 0.0
        for (t0, t1, li) in sc.talk[cid]:
            if t0 <= t <= t1:
                env = self.lines[li]['env']
                i = int((t - t0) * FPS)
                if 0 <= i < len(env):
                    mouth = float(min(1.0, env[i] * 0.9))
                pose['head'] += math.sin(t * 7) * 2.0
                break
        blink = ((t + ph) % 3.9) < 0.11
        ds = depth_scale(st['d'])
        a = sc.actors[cid]
        F.draw_figure(ctx, cid, st['x'], st['d'] * DEPTH_Y, ds, st['facing'], pose, expr, mouth, blink,
                      outfit=a['outfit'], extra=st.get('pose_name'))

    def draw_ball(self, ctx, b):
        ds = depth_scale(b['d'])
        r = 11 * ds
        x = b['x']
        y = b['d'] * DEPTH_Y - b['h'] - r
        # shadow
        ctx.set_source_rgba(0, 0, 0, max(0.08, 0.3 - b['h'] / 800))
        ctx.save(); ctx.translate(x, b['d'] * DEPTH_Y - 1); ctx.scale(1, 0.28)
        ctx.arc(0, 0, r * 1.1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(b['rot'])
        ctx.set_source_rgb(0.98, 0.98, 0.98)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill_preserve()
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_line_width(1.6); ctx.stroke()
        for k in range(5):
            a = k * 2 * math.pi / 5
            ctx.arc(math.cos(a) * r * 0.78, math.sin(a) * r * 0.78, r * 0.2, 0, 2 * math.pi)
            ctx.fill()
        ctx.arc(0, 0, r * 0.3, 0, 2 * math.pi); ctx.fill()
        ctx.restore()

    def draw_prop(self, ctx, pr, t):
        kind = pr[0]
        if kind == 'state':
            # ('state', key, fn(ctx, t, value), default)
            val = pr[3]
            for ev in self._cur_scene.events:
                if ev[1] == 'prop' and ev[2] == pr[1] and ev[0] <= t:
                    val = ev[3]
            pr[2](ctx, t, val)
            return
        if kind == 'text':
            _, x, y, parts, size, sc_ = pr[:6]
            surf = T.text_surface(parts, size=size, outline=0, maxw=pr[6] if len(pr) > 6 else 2000)
            T.blit(ctx, surf, x - surf.get_width() * sc_ / 2, y, 1.0, sc_)
        elif kind == 'fn':
            pr[1](ctx, t)

    def draw_rain(self, ctx, t):
        ctx.set_source_rgba(0.8, 0.85, 0.95, 0.35)
        ctx.set_line_width(1.5)
        for i in range(220):
            x = (i * 137.3 + t * 300) % (W + 200) - 100
            y = (i * 71.7 + t * 1500) % (H + 100) - 50
            ctx.move_to(x, y); ctx.line_to(x - 8, y + 34)
        ctx.stroke()

    def draw_card(self, ctx, sc, t):
        title, sub, small = sc.card
        u = (t - sc.t0)
        s1 = T.text_surface([(title, '#ffffff')], size=96, weight='Bold', outline=0)
        a = min(1, u / 0.6)
        T.blit(ctx, s1, W / 2 - s1.get_width() / 2, H / 2 - 110 - (1 - a) * 10, a)
        if sub:
            s2 = T.text_surface([(sub, '#f5c542')], size=54, weight='SemiBold', outline=0)
            a2 = max(0, min(1, (u - 0.4) / 0.6))
            T.blit(ctx, s2, W / 2 - s2.get_width() / 2, H / 2 + 20, a2)
        if small:
            s3 = T.text_surface([(small, '#9aa3b5')], size=34, weight='Regular', outline=0)
            a3 = max(0, min(1, (u - 0.8) / 0.6))
            T.blit(ctx, s3, W / 2 - s3.get_width() / 2, H / 2 + 110, a3)

    def draw_subs(self, ctx, t):
        for ln in self.lines:
            if ln['t0'] - 0.05 <= t <= ln['t1'] + 0.25:
                if ln['who'] == 'narrator':
                    parts = [(ln['text'], '#fff3c4')]
                else:
                    ch = CHARS[ln['who']]
                    parts = [(ch['name'] + ': ', ch['color']), (ln['text'], '#ffffff')]
                surf = T.text_surface(parts, size=44, weight='SemiBold', outline=5, maxw=1560)
                y = H - LETTERBOX - surf.get_height() + 30
                T.blit(ctx, surf, W / 2 - surf.get_width() / 2, y)
                break

    def draw_captions(self, ctx, t):
        for (t0, text, dur, col) in self.captions:
            u = t - t0
            if 0 <= u <= dur:
                a = min(1, u / 0.3, (dur - u) / 0.4)
                surf = T.text_surface([(text, col)], size=58, weight='Bold', outline=6, maxw=1600)
                T.blit(ctx, surf, W / 2 - surf.get_width() / 2, LETTERBOX + 40, a)

    def draw_labels(self, ctx, t):
        for (t0, cid, k) in self.labels:
            u = t - t0
            if 0 <= u <= 3.4:
                a = min(1, u / 0.3, (3.4 - u) / 0.4)
                ch = CHARS[cid]
                s1 = T.text_surface([(ch['name'], ch['color'])], size=54, weight='Bold', outline=4)
                s2 = T.text_surface([(ch['role'], '#ffffff')], size=30, weight='Regular', outline=3)
                x = 70 + (1 - a) * -30
                y = LETTERBOX + 30 + k * 130
                ctx.set_source_rgba(0, 0, 0, 0.45 * a)
                ctx.rectangle(x - 20, y, 12, 112); ctx.fill()
                ctx.set_source_rgba(*hexc(ch['color'], a))
                ctx.rectangle(x - 20, y, 6, 112); ctx.fill()
                T.blit(ctx, s1, x, y - 4, a)
                T.blit(ctx, s2, x + 4, y + 66, a)

    # -------------------------------------------------- render
    def render_range(self, f0, f1, out):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        ctx = cairo.Context(surf)
        ctx.set_antialias(cairo.ANTIALIAS_GOOD)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                              '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fr in range(f0, f1):
            self.draw_frame(ctx, fr / FPS)
            surf.flush()
            p.stdin.write(bytes(surf.get_data()))
        p.stdin.close()
        p.wait()

    def still(self, t, path):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        ctx = cairo.Context(surf)
        self.draw_frame(ctx, t)
        surf.write_to_png(path)

    def render(self, out, workdir, procs=4):
        os.makedirs(workdir, exist_ok=True)
        wav = os.path.join(workdir, 'audio.wav')
        self.render_audio(wav)
        nf = int(self.duration * FPS)
        chunks = procs * 3
        bounds = [int(nf * i / chunks) for i in range(chunks + 1)]
        parts = [os.path.join(workdir, f'part{i:03d}.mp4') for i in range(chunks)]
        import multiprocessing as mp
        ctxm = mp.get_context('fork')
        global _FILM
        _FILM = self
        with ctxm.Pool(procs) as pool:
            pool.starmap(_render_part, [(bounds[i], bounds[i + 1], parts[i]) for i in range(chunks)])
        lst = os.path.join(workdir, 'list.txt')
        with open(lst, 'w') as fh:
            for pth in parts:
                fh.write(f"file '{pth}'\n")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                       check=True)
        print('[film] wrote', out, flush=True)


_FILM = None


def _render_part(f0, f1, out):
    _FILM.render_range(f0, f1, out)
    print(f'  part {f0}-{f1} done', flush=True)
