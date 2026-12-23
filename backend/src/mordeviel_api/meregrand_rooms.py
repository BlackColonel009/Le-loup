"""Preparation rooms for the Unity game, separate from classic-game roles."""
import gzip
import base64
import hmac
import socket
import struct
from time import perf_counter
import hashlib
from . import meregrand_economy as economy
from collections import Counter
import os
import math
import secrets
import threading
import time
import json
import uuid
import unicodedata
from pathlib import Path
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from . import community


def _private_response(response: Response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Vary'] = 'Authorization'


router = APIRouter(prefix='/api/meregrand/rooms', tags=['meregrand'], dependencies=[Depends(_private_response)])
_lock = threading.RLock()
_rooms = {}
_attempts = defaultdict(deque)
_tickets = {}
_council_file = Path(__file__).with_name('meregrand_council_seats.json')
_council_places = json.loads(_council_file.read_text(encoding='utf-8'))['seats'] if _council_file.is_file() else []
COUNCIL_VERDICT_SECONDS = 42


class Entrance(BaseModel):
    nickname: str = Field(default="", max_length=24)
    hostPlays: bool = True
    listed: bool = False
    roomName: str = Field(default='', max_length=20, pattern=r'^[^<>|\x00-\x1f\x7f]*$')


class Command(BaseModel):
    checkpoint: str | None = Field(default=None, max_length=4096)
    command: int = Field(ge=0, le=35)
    value: int = 0
    data: list[float] = Field(default_factory=list, max_length=256)
    text: str | None = Field(default=None, max_length=240)


RESUME_SECONDS = 120


def _depart(room, seat):
    if seat.get('bag') is not None and not seat['Observer']:
        seat['eliminated'] = True
        room.setdefault('departed', []).append(seat)


def _expire():
    now = time.monotonic()
    for code in list(_rooms):
        room = _rooms[code]
        playing = 3 <= room['phase'] <= 10
        expired = [token for token, seat in room['seats'].items()
                   if now - seat['seen'] >= (RESUME_SECONDS if playing else 20)]
        if (len(expired) == len(room['seats']) or now - room['active'] > 3600
                or (not playing and any(room['seats'][t]['IsHost'] for t in expired))):
            del _rooms[code]
            continue
        for token in expired:
            if playing:
                _depart(room, room['seats'][token])
            del room['seats'][token]
            if playing:
                continue
            if room['phase'] >= 4:
                continue
            room['phase'] = 0
            room.pop('starts', None)
            room.pop('day_ends', None)
            room.pop('night_ends', None)
            room['notice'] = 'Connexion perdue. Confirmez à nouveau.'
            for seat in room['seats'].values():
                seat['Ready'], seat['role'], seat['start'], seat['HasStart'] = False, 0, -1, False
        if playing and expired:
            if not any(p['IsHost'] for p in room['seats'].values()):
                max(room['seats'].values(), key=lambda p: p['seen'])['IsHost'] = True
            if room['phase'] == 3 and all(p['loaded'] or p['Observer'] for p in room['seats'].values()):
                room['phase'], room['day_ends'] = 4, time.time() + room['day']
                for p in room['seats'].values():
                    p['motion_at'] = now
    for key in list(_attempts):
        if not _attempts[key] or now - _attempts[key][-1] > 60:
            del _attempts[key]


def _limit(request):
    _expire()
    key = request.client.host if request.client else 'unknown'
    queue = _attempts[key]
    now = time.monotonic()
    while queue and now - queue[0] > 60:
        queue.popleft()
    if len(queue) >= 20:
        raise HTTPException(429, 'Trop de tentatives. Réessayez dans une minute.')
    queue.append(now)


def _seat(data, host=False, account=None):
    name = account["nickname"] if account else data.nickname.strip()
    if len(name) < 2 or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise HTTPException(400, 'Pseudo invalide.')
    return {'account_id': account['id'] if account else None, 'avatar': {}, 'Name': name, 'IsHost': host, 'Observer': host and not data.hostPlays,
                'Ready': False, 'HasStart': False, 'start': -1, 'loaded': False, 'position': [0., 0., 0.], 'yaw': 0., 'speed': 0., 'motion_at': 0., 'role': 0, 'seen': time.monotonic()}


def _attach_account_avatar(request, seat, account):
    if not account:
        return
    db = getattr(request.app.state, 'community', None)
    if db is None:
        return
    from .avatars import avatar_in
    with db.db() as connection:
        avatar = avatar_in(connection, account['id'])
    border = _border_definition(avatar.get('border_id'))
    seat['avatar'] = {key: avatar.get(key) for key in ('id', 'kind', 'photo_url')}
    seat['avatar'].update(border)
    seat['avatar']['user_id'] = account['id']


def _border_definition(border_id, pack_catalog=None):
    from .avatar_styles import BORDERS
    from . import content_packs
    if pack_catalog is None:
        pack_catalog = content_packs.catalog()
    entry = next((item for item in BORDERS if item.get('id') == border_id), None)
    if not entry:
        return {'border_id': 'none', 'border_title': 'Sans bordure', 'border_effect': 'none',
                'border_colors': [], 'border_asset_url': '', 'border_opening': []}
    result = {'border_id': entry['id'], 'border_title': entry.get('title', ''),
              'border_effect': entry.get('effect', 'none'), 'border_colors': entry.get('colors', []),
              'border_asset': entry.get('asset', ''), 'border_opening': entry.get('opening', []),
              'border_asset_url': ''}
    if entry.get('asset'):
        pack = next((item for item in pack_catalog.get('packs', [])
                     if item.get('id') == entry.get('pack_id')), None)
        file = next((item for item in (pack or {}).get('files', [])
                     if item.get('asset') == entry.get('asset')), None)
        if file:
            result['border_asset_url'] = file.get('url', '')
    return result


def _border_catalog():
    from .avatar_styles import BORDERS
    from . import content_packs
    pack_catalog = content_packs.catalog()
    return {'borders': [_border_definition(item.get('id'), pack_catalog) for item in BORDERS]}


def _eligible(seat):
    return bool(seat and not seat['Observer'] and not seat.get('eliminated'))


def _arrival(room, seat, target, *, placed=None):
    occupied = ([p['position'] for p in room['seats'].values() if p is not seat and _eligible(p)]
                if placed is None else placed)
    for i in range(17 if placed is None else 1 + 8 * len(placed)):
        angle = i * math.pi / 4
        radius = ((i + 7) // 8) * .95
        point = [target[0] + radius * math.cos(angle), target[1], target[2] + radius * math.sin(angle)]
        if all(math.dist(point, other) >= .85 for other in occupied):
            return point
    return None


def _finish_combat(room):
    if room['phase'] not in (4, 5):
        return
    roster = [p for p in room['seats'].values() if not p['Observer']]
    if not {1, 2}.issubset({p['role'] for p in roster}):
        return
    alive = {p['role'] for p in roster if _eligible(p)}
    if alive not in ({1}, {2}):
        return
    _capture_drops(room)
    room.update(phase=11, winner=next(iter(alive)), grab_duel=None)
    _record_event(room, 'Fin de partie', 'Les Rubines ont gagné.' if room['winner']==1 else 'Les Loups ont gagné.')


def _combat_death(room, player, level):
    if not _eligible(player):
        return
    player.update(eliminated=True, speed=0., hidden=False, hide_key=0, death_level=level)
    _record_event(room, 'Un joueur est éliminé', player['Name'] + ' a été éliminé.',
                  actor=player['Name'], kind='elimination')


def _impact(room, source, kind, now, victim=None):
    room['impact_id'] = room.get('impact_id', 0) + 1
    x, y, z = (victim or source)['position']
    entries = room.setdefault('impacts', [])
    entries.append(dict(Id=room['impact_id'], At=now, Source=source['Name'], Kind=kind,
                        Victim=victim['Name'] if victim else '', Total=victim['hit_total'] if victim else 0,
                        X=x, Y=y, Z=z))
    del entries[:-64]


def _advance_jaws(room, now):
    active = []
    for jaw in room.get('jaws', ()):
        w, r = (room['seats'].get(jaw[k]) for k in ('w', 'r'))
        if (room['phase'] == 5 and now < min(jaw['EndAt'], room['night_ends'])
                and _eligible(w) and _eligible(r) and not w.get('offline') and not r.get('offline')):
            active.append(jaw)
    room['jaws'] = active


def _jaw_start(room, token, name, now):
    w = room['seats'][token]
    key, r = next(((k,p) for k,p in room['seats'].items() if p['Name']==name), (None,None))
    denied = 'Saisie indisponible.'
    if (room['phase'] != 5 or now >= room['night_ends'] or not _eligible(w) or w['role'] != 2
            or w.get('hidden') or now < w.get('next_hit', 0)
            or (room.get('malefic_night') == room['night_ends'] and room.get('malefic_name') == w['Name'])
            or not _eligible(r) or r['role'] != 1 or r.get('hidden') or not r.get('crouched')
            or time.monotonic()-r['motion_at'] > 1.5 or w.get('level',-1)!=r.get('level',-1)
            or (room.get('grab_duel') or {}).get('Rubine') == name
            or any(j['r']==key or j['w']==token for j in room['jaws'])):
        return denied
    dx,dy,dz = (x-y for x,y in zip(r['position'],w['position']))
    d = math.hypot(dx,dz)
    yaw = math.radians(w['yaw'])
    if d < .01 or d*d+dy*dy >= 2.25 or dx*math.sin(yaw)+dz*math.cos(yaw) < .35*d:
        return denied
    alpha = w.get('alpha_until',0)>now
    w.update(next_hit=now+3.5, speed=0.)
    r.update(speed=0., crouched=False, hit_kind=2 if alpha else 1,
             hit_total=r.get('hit_total',0)+(4 if alpha else 2))
    room['jaws'].append(dict(w=token,r=key,Wolf=w['Name'],Rubine=name,StartAt=now,EndAt=now+2.35))
    _impact(room,w,r['hit_kind'],now,r)
    return ''


def _checkpoint(seat, checkpoint):
    # Opaque private inventory, never used to authorize a command or award currency.
    if checkpoint:
        try:
            saved = json.loads(checkpoint)
        except (ValueError, RecursionError):
            saved = None
        if (isinstance(saved, dict) and type(saved.get('hp')) is int and 1 <= saved['hp'] <= 12
                and type(saved.get('hits')) is int and 0 <= saved['hits'] <= seat.get('hit_total', 0)):
            seat['checkpoint'] = checkpoint
            seat['lethal_at'] = saved['hits'] + saved['hp']


def _move(room,seat,value,payload):
    now = time.monotonic()
    elapsed = min(2, max(0, now - seat['motion_at']))
    if (len(payload) not in (5, 6, 7, 8, 9) or (len(payload)==9 and not 0 <= payload[8] <= 1) or (len(payload) >= 6 and payload[5] not in (0, 1, 2)) or (len(payload) >= 7 and payload[6] not in (0, 1)) or any(not math.isfinite(n) for n in payload)
            or (len(payload) >= 8 and (not payload[7].is_integer() or abs(payload[7]) > 16777215))
            or any(abs(n) > 10000 for n in payload[:3]) or not 0 <= payload[4] <= 7
            or sum((payload[i] - seat['position'][i]) ** 2 for i in (0, 2)) > (7 * elapsed + .35) ** 2
            or abs(payload[1] - seat['position'][1]) > 8 * elapsed + 1):
        return 'Déplacement refusé.'
    else:
        # A sprint may lower the budget. Only server time in safety can refill it.
        if len(payload)==9 and 'mist_charge' in seat:
            seat['mist_charge']=min(seat['mist_charge'],payload[8])
        # Two accepted inputs can share a coarse monotonic clock tick.
        # Keep their playback order without granting extra movement time.
        seat['crouched']=len(payload)==9 and value==2 and seat['role']==1 and payload[6]==0
        # Cosmetic only. The server still owns faction and malefic status.
        if len(payload)==9:
            seat['alpha_visual']=room['phase']==5 and seat['role']==2 and value==1
        stamp = max(now, seat['motion_at'] + 0.0001)
        seat['position'], seat['yaw'], seat['speed'], seat['motion_at'] = payload[:3], payload[3] % 360, payload[4], stamp
        seat['step_surface'] = int(payload[5]) if len(payload) >= 6 else 0
        key = int(payload[7]) if len(payload) >= 8 and payload[6] else 0
        busy = key and any(p is not seat and _eligible(p) and p.get('hide_key') == key
                           for p in room['seats'].values())
        seat['denied_hide'], seat['hide_key'] = (key, 0) if busy else (0, key)
        seat['hidden'] = len(payload) >= 7 and payload[6] == 1 and not busy
        history=seat.setdefault('movement_history',deque(maxlen=16))
        history.append((now,seat.get('level',-1),*payload[:3]))
    return ''


# The HTTP session remains the authority. UDP conveys short-lived motion only.
_motion_socket = None
_motion_peers = {}
_motion_input = struct.Struct('<QIBB9f')
_motion_actor = struct.Struct('<Qd5fB')


def _motion_packet(packet):
    if len(packet)!=_motion_input.size+32:
        return
    key,seq,mode,appearance,*values=_motion_input.unpack_from(packet)
    with _lock:
        link=_motion_peers.get(key)
        if link is None:
            return
        code,token,secret=link
        room=_rooms.get(code)
        seat=room and room['seats'].get(token)
        if not seat or seat.get('motion_id')!=key:
            _motion_peers.pop(key,None)
            return
        now=time.monotonic()
        if (seq<=seat.get('motion_seq',0) or now-seat.get('udp_at',-1)<.022
                or now-seat['seen']>8 or mode>1 or appearance>2
                or not secrets.compare_digest(packet[-32:],hmac.digest(secret,packet[:-32],'sha256'))):
            return
        seat.update(motion_seq=seq,udp_at=now)
        if room['phase'] not in (4,5) or not _eligible(seat):
            return
        _advance_jaws(room,time.time())
        held=any(token in (j['w'],j['r']) for j in room['jaws'])
        denied=mode==1 and not held and bool(_move(room,seat,appearance,values))
        rows=bytearray()
        for p in room['seats'].values():
            if not _eligible(p) or now-p['seen']>=5 or (p is not seat and p.get('hidden')):
                continue
            identity=p.get('motion_name')
            if identity is None:
                identity=int.from_bytes(hashlib.sha256(p['Name'].encode()).digest()[:8],'little')
                p['motion_name']=identity
            flags=p.get('step_surface',0) | (4 if p.get('alpha_visual') else 0) | (8 if p.get('crouched') else 0)
            rows.extend(_motion_actor.pack(identity,p['motion_at'],*p['position'],p['yaw'],p['speed'],flags))
        result=struct.pack('<IBB',seq,int(denied),len(rows)//_motion_actor.size)+rows
    return result+hmac.digest(secret,result,'sha256')


def _motion_loop(sock):
    while True:
        try:
            packet,address=sock.recvfrom(128)
            reply=_motion_packet(packet)
            if reply:
                sock.sendto(reply,address)
        except OSError:
            if sock.fileno()<0:
                return
        except (KeyError,TypeError,ValueError,OverflowError,struct.error):
            continue


def _enrollment(request,code,seat,token,state):
    global _motion_socket
    result={'token':token,'state':state}
    old=seat.pop('motion_id',None)
    if old is not None:
        _motion_peers.pop(old,None)
    if request.headers.get('x-mg-motion')!='1' or seat['Observer']:
        return result
    try:
        port=int(os.getenv('MORDEVIEL_MG_UDP_PORT','0'))
        if not 1<=port<=65535:
            return result
        if _motion_socket is None:
            sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            try:
                sock.bind(('0.0.0.0',port))
                threading.Thread(target=_motion_loop,args=(sock,),daemon=True,name='MG-motion').start()
            except (OSError,RuntimeError):
                sock.close()
                return result
            _motion_socket=sock
    except (OSError,ValueError):
        return result
    for k,(c,t,_) in list(_motion_peers.items()):
        if c not in _rooms or t not in _rooms[c]['seats']:
            del _motion_peers[k]
    raw=secrets.token_bytes(40)
    key=int.from_bytes(raw[:8],'little')
    ref=next(t for t,p in _rooms[code]['seats'].items() if p is seat)
    _motion_peers[key]=(code,ref,raw[8:])
    seat.update(motion_id=key,motion_seq=0,udp_at=-1)
    result.update(motionPort=_motion_socket.getsockname()[1],motionTicket=base64.b64encode(raw).decode())
    return result


def _past_position(p, rewind):
    if rewind>0:
        at=time.monotonic()-min(.25,rewind)
        for stamp,level,x,y,z in reversed(p.get('movement_history',())):
            if stamp<=at and at-stamp<=.12 and level==p.get('level',-1) and math.dist((x,y,z),p['position'])<=2:
                return x,y,z
    return p['position']


def _strike(room, wolf, kind, name, now, rewind=0):
    if (room['phase'] != 5 or not _eligible(wolf) or wolf['role'] != 2
            or kind not in (1, 2, 3) or now < wolf.get('next_hit', 0)
            or now >= room['night_ends']):
        return
    duel = room.get('grab_duel') or {}
    if duel.get('Wolf') == wolf['Name']:
        return
    jump = kind == 3
    if jump and (room.get('malefic_name') != wolf['Name'] or room.get('malefic_night') != room['night_ends']
                 or now < wolf.get('next_jump', 0)):
        return
    if jump:
        wolf['next_jump'] = now + 30
    yaw = math.radians(wolf.get('yaw', 0))
    wolf['next_hit'] = now + (.6 if kind == 1 else 1.1)
    _impact(room, wolf, kind, now)
    for p in room['seats'].values():
        if (not _eligible(p) or p['role'] != 1 or p.get('hidden') or duel.get('Rubine') == p['Name'] or any(j['Rubine']==p['Name'] for j in room.get('jaws',()))
                or (not jump and p['Name'] != name)):
            continue
        dx, dy, dz = (a-b for a, b in zip(_past_position(p,0 if jump else rewind), wolf['position']))
        distance = math.hypot(dx, dz)
        if abs(dy) > 1.2 or distance > (5 if jump else 1.75):
            continue
        if not jump and dx*math.sin(yaw) + dz*math.cos(yaw) < .1*distance:
            continue
        p['hit_total'] = p.get('hit_total', 0) + (4 if jump else 2)
        p['hit_kind'] = kind
        _impact(room, wolf, kind, now, p)
        if time.monotonic() - p['seen'] >= 5 and p['hit_total'] >= p.get('lethal_at', 6):
            _combat_death(room, p, p.get('level', -1))
    _finish_combat(room)


def _council_seat(room, token):
    if token not in room.get('candidates', ()) or not _eligible(room['seats'].get(token)):
        return False
    index = room['candidates'].index(token)
    if index >= len(_council_places):
        return False
    point, seat = _council_places[index], room['seats'][token]
    seat.update(council_seat=index, position=[point['x'], point['y'], point['z']], yaw=point['yaw'], speed=0.)
    return True


def _resume_day(room, now):
    roles = {p['role'] for p in room['seats'].values() if _eligible(p)}
    room['winner'] = 1 if roles == {1} else 2 if roles == {2} else 0
    if room['winner']:
        _record_event(room, 'Fin de partie', 'Les Rubines ont gagné.' if room['winner'] == 1 else 'Les Loups ont gagné.')
    room.update(phase=11 if room['winner'] else 4, day_ends=now+room['day'])
    for seat in room['seats'].values():
        seat['motion_at'] = time.monotonic()


def _council_progress(room):
    if room['phase'] not in (8, 9):
        return 0, 0
    now = time.monotonic()
    done = total = 0
    for token in room.get('candidates', ()):
        seat = room['seats'].get(token)
        if not _eligible(seat) or seat.get('council_seat', -1) < 0:
            continue
        answered = seat.get('continued', False) if room['phase'] == 8 else seat.get('vote', -2) >= -1
        if answered or now - seat['seen'] < 5:
            total += 1
            done += int(answered)
    return done, total


def _council_complete(room):
    done, total = _council_progress(room)
    return total > 0 and done == total


def _advance_phase(room):
    now = time.time()
    _advance_mist(room,now)
    if room['phase'] == 5:
        for player in room['seats'].values():
            if (_eligible(player) and player['role'] == 1 and time.monotonic()-player['seen'] >= 5
                    and player.get('hit_total', 0) >= player.get('lethal_at', 6)):
                _combat_death(room, player, player.get('level', -1))
                _finish_combat(room)
    while room['phase'] in (4, 5):
        if room['phase'] == 4 and now >= room['day_ends']:
            room['phase'] = 5
            room['night_number'] = room.get('night_number', 0) + 1
            _record_event(room, f"Nuit {room['night_number']}", 'La nuit tombe sur la clairière.')
            room['night_ends'] = room['day_ends'] + room['night']
            room['lantern_fault_at'] = room['day_ends'] + 22 + secrets.randbelow(24)
        elif room['phase'] == 5 and now >= room['night_ends']:
            room['traps'] = [t for t in room.get('traps', ()) if not t['Victim']]
            room.pop('drops', None)
            room.update(phase=6, council_ends=room['night_ends']+5, condemned='', condemned_wolf=False,
                        council_number=room.get('council_number', 0)+1,
                        candidates=[token for token, seat in room['seats'].items() if _eligible(seat)])
            _record_event(room, f"Jour {room['night_number'] + 1}", 'L’aube arrive. Les joueurs rejoignent le conseil.')
            _record_event(room, 'Conseil de la clairière', f"Le conseil du jour {room['night_number'] + 1} commence.", kind='council_start')
            for seat in room['seats'].values():
                seat.update(council_seat=-1, vote=-2, continued=False, speed=0.)
        else:
            break
    if room['phase'] == 5 and now >= room.get('lantern_fault_at', float('inf')):
        room.pop('lantern_fault_at', None)
        if secrets.randbelow(100) < 45:
            room['broken_lanterns'] = room.get('broken_lanterns', 0) | (1 << secrets.randbelow(44))
    elif room['phase'] == 0:
        room.pop('broken_lanterns', None)
    phase = room['phase']
    if phase == 6 and now >= room['council_ends']:
        room.update(phase=7, council_ends=now+25)
    elif phase == 7:
        present = [t for t in room['candidates'] if _eligible(room['seats'].get(t))]
        if now >= room['council_ends'] or all(room['seats'][t]['council_seat'] >= 0 for t in present):
            if len(_council_places) < len(room['candidates']):
                _resume_day(room, now)
            else:
                for token in present:
                    _council_seat(room, token)
                room.update(phase=8, council_ends=now+90)
                _record_event(room, 'Délibérations', 'Les joueurs discutent avant le vote.', kind='council_debate')
    elif phase == 8 and (now >= room['council_ends'] or _council_complete(room)):
        room.update(phase=9, council_ends=now+room['council'])
        _record_event(room, 'Vote du conseil', 'Les joueurs choisissent un suspect.', kind='council_vote')
    elif phase == 9 and (now >= room['council_ends'] or _council_complete(room)):
        present = [p for p in room['seats'].values() if _eligible(p)]
        needed = len(present)//2+1
        for index, token in enumerate(room['candidates']):
            target = room['seats'].get(token)
            if _eligible(target) and sum(p.get('vote', -2) == index for p in present) >= needed:
                target['eliminated'] = True
                target['drop_created'] = True  # A council verdict must not spawn a new body after dawn.
                room.update(phase=10, council_ends=now+COUNCIL_VERDICT_SECONDS,
                            condemned=target['Name'], condemned_wolf=target['role'] == 2)
                _record_event(room, 'Verdict du conseil', f"{target['Name']} a été condamné. " +
                              ('Le Cobra confirme qu’il s’agissait d’un Loup.' if target['role'] == 2 else
                               'Le Cobra confirme qu’il ne s’agissait pas du Loup.'),
                              actor=target['Name'], kind='vote_elimination')
                return
        _record_event(room, 'Aucune majorité', 'Aucun joueur n’a obtenu la majorité. La partie continue.', kind='no_majority')
        _resume_day(room, now)
    elif phase == 10 and now >= room['council_ends']:
        _resume_day(room, now)


def _chat_channel(room, seat):
    if room['phase'] == 0:
        return 1
    if room['phase'] in (4, 8, 9):
        return 2
    if room['phase'] == 5 and not seat['Observer']:
        return 4 if seat['role'] == 2 and not seat.get('eliminated') else 3
    return 0


def _record_event(room, title, text, *, actor='', kind='story'):
    events = room.setdefault('event_log', [])
    events.append({'day': max(1, int(room.get('night_number', 0)) + 1),
                   'night': int(room.get('night_number', 0)), 'kind': kind,
                   'title': str(title)[:80], 'text': str(text)[:240], 'actor': str(actor)[:24]})
    if len(events) > 400:
        del events[:len(events) - 400]


def _ensure_record_tables(connection):
    connection.executescript('''
    CREATE TABLE IF NOT EXISTS meregrand_matches(
      match_id TEXT PRIMARY KEY, started REAL NOT NULL, ended REAL NOT NULL,
      winner INTEGER NOT NULL, event_log TEXT NOT NULL, roster TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS meregrand_match_players(
      match_id TEXT NOT NULL, user_id INTEGER NOT NULL, nickname TEXT NOT NULL,
      role INTEGER NOT NULL, won INTEGER NOT NULL, avatar TEXT NOT NULL,
      PRIMARY KEY(match_id,user_id));
    CREATE INDEX IF NOT EXISTS meregrand_match_user ON meregrand_match_players(user_id,match_id);
    ''')


def _persist_finished_match(request, room):
    if room.get('phase') != 11 or room.get('winner') not in (1, 2) or room.get('recorded'):
        return
    db = getattr(request.app.state, 'community', None)
    if db is None:
        return
    roster = [{'nickname': p['Name'], 'role': int(p['role']), 'observer': bool(p['Observer']),
               'avatar': p.get('avatar') or {}} for p in room['seats'].values()]
    try:
        with db.db() as connection:
            _ensure_record_tables(connection)
            connection.execute('INSERT OR IGNORE INTO meregrand_matches VALUES(?,?,?,?,?,?)',
                               (room['match_id'], room['started_at'], time.time(), room['winner'],
                                json.dumps(room.get('event_log', []), ensure_ascii=False),
                                json.dumps(roster, ensure_ascii=False)))
            for player in list(room['seats'].values()) + room.get('departed', []):
                uid = player.get('account_id')
                if uid is None or player['Observer']:
                    continue
                if player.get("bag") is not None:
                    economy.settle(connection, room["match_id"], uid, player["bag"], not player.get("eliminated"))
                won = int((room['winner'] == 1 and player['role'] == 1) or
                          (room['winner'] == 2 and player['role'] == 2))
                connection.execute('INSERT OR IGNORE INTO meregrand_match_players VALUES(?,?,?,?,?,?)',
                                   (room['match_id'], uid, player['Name'], int(player['role']), won,
                                    json.dumps(player.get('avatar') or {}, ensure_ascii=False)))
        room['recorded'] = True
    except Exception:
        # A transient DB error must not break the live match; a later poll retries.
        return


def _trap_command(room, seat, cmd, value, data):
    if not _eligible(seat) or any(not math.isfinite(v) or abs(v) > 10000 for v in data):
        return 'Piège indisponible.'
    traps = room.setdefault('traps', [])
    if cmd == 29:
        if (room['phase'] != 4 or seat['role'] != 1 or not 0 <= value <= 3 or len(data) != 3
                or math.dist(data, seat['position']) > (4 if value == 3 else 2)
                or len(traps) >= 120):
            return 'Pose refusée.'
        if any(not t['Victim'] and abs(t['Y']-data[1]) < .8
               and math.hypot(t['X']-data[0], t['Z']-data[2]) < 1.5 for t in traps):
            return 'Emplacement occupé.'
        room['trap_seq'] = room.get('trap_seq', 0) + 1
        traps.append(dict(Id=room['trap_seq'], Kind=value, Owner=seat['Name'], Victim='',
                          X=data[0], Y=data[1], Z=data[2]))
        return ''
    trap = next((t for t in traps if t['Id'] == value), None)
    if (room['phase'] != 5 or seat['role'] != 2 or seat.get('hidden') or not trap or trap['Victim']
            or len(data) != 3 or math.dist(data, seat['position']) > 2.5):
        return 'Déclenchement refusé.'
    fridge = trap['Kind'] == 3
    if (abs(data[1]-trap['Y']) > (1.2 if fridge else .65)
            or math.hypot(data[0]-trap['X'], data[2]-trap['Z']) > (2.35 if fridge else .66)):
        return 'Piège hors de portée.'
    trap['Victim'] = seat['Name']
    return ''


def _ready_bag(request, room, seat, counts):
    uid = seat.get('account_id')
    if uid is None:
        if any(counts):
            return 'Connecte ton compte pour importer des objets.'
        seat['bag'] = economy.Bag()
        return ''
    if _lan_reserved(uid):
        return "Sacoche réservée en Wi-Fi."
    for other in _rooms.values():
        if other is room or other.get('recorded'):
            continue
        for member in list(other['seats'].values()) + other.get('departed', []):
            if member.get('account_id') == uid and (member.get('Ready') or other['phase'] >= 2):
                return 'Une autre partie réserve déjà ta sacoche.'
    try:
        with request.app.state.community.db() as connection:
            seat['bag'] = economy.prepare(connection, uid, counts or [0]*10)
    except ValueError as exc:
        return str(exc)
    return ''


def _capture_drops(room):
    if room['phase'] not in (4, 5):
        return
    for victim in room['seats'].values():
        if not victim.get('eliminated') or victim['Observer'] or victim.get('drop_created'):
            continue
        victim['drop_created'] = True
        room['drop_seq'] = room.get('drop_seq', 0) + 1
        room.setdefault('drops', {})[room['drop_seq']] = dict(
            victim=victim, position=list(victim['position']), at=time.time(), yaw=victim['yaw'],
            level=victim.get('death_level', -1), rewards={})


def _private_loot(room, seat):
    bag = seat.get('bag')
    if bag is None or seat['Observer']:
        return {}
    drops = []
    for number, d in room.get('drops', {}).items():
        v = d['victim']
        reward = d['rewards'].get(seat['Name'])
        x, y, z = d['position']
        drops.append(dict(Id=number, Name=v['Name'], X=x, Y=y, Z=z, Yaw=d['yaw'], Level=d['level'],
                          Wolf=v['role']==2, DiedAt=d['at'], Claimed=reward is not None, Reward=reward or ''))
    counts = Counter(k for k, _ in bag.items)
    return dict(DropsEnabled=True, Drops=drops, ChestGrants=seat.get('opened_chests', []), BagCounts=[counts[k] for k in economy.PRODUCTS],
                BagBronze=bag.own+bag.stolen+bag.temporary, BagRevision=seat.get('bag_revision', 0))


_layouts = json.loads(Path(__file__).with_name('meregrand_chests.json').read_text(encoding='utf-8'))['points']


def _chest(match, slot, phase):
    if not (0 <= slot < 16 or 16+4*phase <= slot < 20+4*phase):
        return None
    index = slot if slot < 16 else 16+slot%4
    options = [p for p in _layouts if p['slot']==index]
    if not options:
        return None
    seed = int(match[-4:],16)
    return options[(seed+(phase if slot>=16 else 0))%len(options)]


def _reward(rare, wolf, roll, phase):
    # Day 1 = 0. 4000 outcomes preserve the 7:3 and 4:3:1 splits exactly.
    if not rare:
        return 0
    chance = (40 if wolf else 50) + 5 * min(7, max(0, phase - 8))
    item = roll - (100 - chance) * 40
    if item < 0:
        return 0
    if wolf:
        return 3 if item < chance * 20 else 6 if item < chance * 35 else 5
    return 1 if item < chance * 28 else 2


def _award_chest(bag, slot, reward):
    event = ('chest',slot)
    if event in bag.events:
        return False
    if reward==0:
        return bag.earn(event,10)
    bag.events.add(event)
    if reward in (1,2,3,6):
        bag.items.append((economy.PRODUCTS[{1:0,2:1,3:2,6:3}[reward]], 'found'))
    return True


def _loot_command(room, seat, cmd, value, payload, nonce):
    bag = seat.get('bag')
    if room['phase'] not in (4, 5) or seat['Observer'] or seat.get('eliminated') or bag is None:
        return 'Action de sacoche indisponible.'
    now = time.time()
    if cmd == 27:
        d = room.get('drops', {}).get(value)
        if not d or payload != [d['level']] or seat.get('level',-1) != d['level']:
            return 'Dépouille inaccessible.'
        # The last accepted position may be mid-jump. Never accept a new
        # position from the claimant or increase the horizontal reach.
        dx,dy,dz=(v-p for v,p in zip(d['position'],seat['position']))
        if dx*dx+dz*dz > 1.8**2 or not -1.8 <= dy <= 3.0:
            return 'Dépouille inaccessible.'
        victim = d['victim']
        if bool(victim.get('account_id')) != bool(seat.get('account_id')):
            return 'Pillage entre comptes et invités indisponible.'
        if victim is seat or not victim.get('bag') or (seat['role']==2 and
                (victim['role']==2 or not 0 <= now-d['at'] < 60)):
            return 'Pillage interdit.'
        result = victim['bag'].claim(victim['Name'], bag, seat['Name'])
        if result is None:
            return 'Déjà examinée.'
        amount, product = result
        d['rewards'][seat['Name']] = json.dumps(dict(bronze=amount, gold=0, fruit=[], product=product or ''))
        victim['bag_revision'] = victim.get('bag_revision', 0)+1
    elif cmd == 31:
        return 'Les positions des coffres sont fixées par le serveur.'
    elif cmd == 32:
        phase = 2*room.get('night_number', 0) - int(room['phase']==5)
        chest = _chest(room['match_id'],value,phase)
        if (payload or not chest or seat.get('hidden') or now<seat.get('next_chest',0)
                or math.dist([chest[k] for k in 'xyz'],seat['position'])>2.5):
            return 'Coffre inaccessible.'
        kind = _reward(chest['rare'],seat['role']==2 and room['phase']==5,secrets.randbelow(4000),phase)
        if not _award_chest(bag,value,kind):
            return 'Coffre déjà ouvert.'
        seat.setdefault('opened_chests',[]).append(value*10+kind)
        seat['next_chest']=now+1
    else:
        if not nonce or len(nonce)!=32 or not all(c in '0123456789abcdef' for c in nonce):
            return 'Action invalide.'
        if nonce in bag.events:
            return ''
        if cmd == 33:
            if not 0 <= value < len(economy.PRODUCTS) or not bag.consume(economy.PRODUCTS[value]):
                return 'Objet indisponible.'
            if value in (2,3) and room['phase']==5 and seat['role']==2:
                seat['alpha_until']=min(room['night_ends'],time.time()+(15 if value==2 else 20))
            if 4<=value<10:
                received=seat.get('mist_hits',0)+seat.get('hit_total',0)
                seat['mist_food']=min(received+6,seat.get('mist_food',0)+1)
        elif cmd == 34:
            if not 0 <= value <= 10 or not bag.spend(economy.PRICES[value]):
                return 'Solde insuffisant.'
            if value < 10:
                bag.items.append((economy.PRODUCTS[value], 'found'))
        bag.events.add(nonce)
    seat['bag_revision'] = seat.get('bag_revision', 0)+1
    return ''


def _mist(room):
    cycle = room.get('council_number', 0)
    match = room.get('match_id', '')
    if not cycle or not match or 'day_ends' not in room:
        return None
    centres = ((205,135.53), (5,134.53), (203.43,247.5), (9,231.39))
    radii = (430,110,80,55,35,22,15)
    age = time.time() - room['day_ends'] + room['day'] - 15
    t = min(1, max(0, age / 60))
    radius = radii[min(cycle-1,6)]*(1-t) + radii[min(cycle,6)]*t
    return centres[max(0,'0123456789abcdef'.find(match[-1])) % 4], radius


def _advance_mist(room, now):
    """Integrate the last accepted position before handling the next command."""
    zone = _mist(room)
    if not zone or room['phase'] not in (4, 5):
        return
    cycle = room['council_number']
    start = room['day_ends'] - room['day']
    end = min(now, room.get('night_ends', now)) if room['phase'] == 5 else min(now,room['day_ends']+room['night'])
    cx,cz = zone[0]
    limits=(430,110,80,55,35,22,15)
    before,after=limits[min(6,cycle-1)],limits[min(6,cycle)]
    for p in room['seats'].values():
        if not _eligible(p) or p.get('role') not in (1,2) or 'position' not in p:
            continue
        if p.get('mist_cycle') != cycle:
            p.update(mist_cycle=cycle,mist_at=start,mist_delay=0.,mist_charge=1.)
        last=p['mist_at']
        if end<=last:
            continue
        p['mist_at']=end
        x,_,z=p['position']
        distance=math.hypot(x-cx,z-cz)
        inside_house=p.get('level',-1)>=0 and x>400
        if inside_house:
            distance=math.hypot(203.43-cx,247.5-cz)-12
        crossing=end
        if distance>before:
            crossing=last
        elif distance>after and before>after:
            crossing=max(last,min(end,start+15+60*(before-distance)/(before-after)))
        if crossing>last:
            p['mist_delay']=0.
            p['mist_charge']=min(1.,p['mist_charge']+(crossing-last)/5)
        duration=75 if p['role']==2 and room['phase']==5 else 60
        seconds=p['mist_charge']*duration
        dt=end-crossing
        p['mist_charge']=max(0.,seconds-dt)/duration
        p['mist_delay']+=max(0.,dt-seconds)
        ticks=int((p['mist_delay']+1e-7)/10)
        if not ticks:
            continue
        p['mist_delay']=max(0.,p['mist_delay']-ticks*10)
        p['mist_hits']=p.get('mist_hits',0)+ticks
        if p['mist_hits']+p.get('hit_total',0)>=6+p.get('mist_food',0):
            _combat_death(room,p,p.get('level',-1))
            _finish_combat(room)
            if room['phase']==11:
                return


def _snapshot(code, room, seat, error='', request=None):
    _advance_phase(room)
    done, total = _council_progress(room)
    if request is not None:
        _persist_finished_match(request, room)
    now = time.time()
    _advance_grab_duel(room, now)
    _advance_jaws(room, now)
    _capture_drops(room)
    duel = room.get('grab_duel')
    actors = []
    if room['phase'] >= 3:
        for player in room['seats'].values():
            if player['Observer'] or player.get('eliminated'):
                continue
            x, y, z = player['position']
            form = 0
            if room['phase'] == 5 and player['role'] == 2:
                form = 2 if (room.get('malefic_night') == room.get('night_ends')
                             and room.get('malefic_name') == player['Name']) else 1
            offline = time.monotonic() - player['seen'] >= 5
            actor = {'Name': player['Name'], 'Start': player['start'], 'Form': form, 'Crouched': player.get('crouched',False), 'Alpha': form==1 and player.get('alpha_visual',False), 'Offline': offline,
                     'X': x, 'Y': y, 'Z': z, 'Yaw': player['yaw'], 'MotionAt': player['motion_at'], 'Speed': 0 if offline else player['speed'],
                     'StepSurface': player.get('step_surface', 0) if time.monotonic() - player['motion_at'] < .8 and player['speed'] > .18 else 0,
                     'Hidden': player.get('hidden', False), 'HitTotal': player.get('hit_total', 0),
                     'HitKind': player.get('hit_kind', 0), 'DeniedHide': player.get('denied_hide', 0)}
            quick_at = player.get('quick_at', 0)
            if room['phase'] in (4, 5) and now - quick_at < 3 and seat['Name'] in player.get('quick_recipients', ()):
                actor.update(QuickAt=quick_at, QuickIndex=player['quick_index'])
            alert_at = player.get('alert_at', 0)
            if now - alert_at < 2 and seat['Name'] in player.get('alert_recipients', ()):
                ax, ay, az = player['alert_position']
                actor.update(AlertAt=alert_at, AlertX=ax, AlertY=ay, AlertZ=az)
            actors.append(actor)
        if seat.get('eliminated') and room['phase']==5:
            for other in room['seats'].values():
                if other is seat or not other.get('eliminated') or not other.get('spirit'):
                    continue
                at, (x,y,z,yaw) = other['spirit']
                if time.monotonic()-at < 2:
                    actors.append(dict(Name=other['Name'], Form=4 if other['role']==2 else 3, Hidden=True,
                                       X=x,Y=y,Z=z,Yaw=yaw,MotionAt=at,Speed=0))
    # A public seat is intentionally constructed without the secret role field.
    return {**_private_loot(room, seat), 'Code': code, 'RoomName': room.get('name', ''), 'Phase': room['phase'], 'WolfCount': room['wolves'],
                'Jaws': [{k:j[k] for k in ('Wolf','Rubine','StartAt','EndAt')} for j in room['jaws']],
                'GrabDuel': ({k: duel[k] for k in ('Id', 'Wolf', 'Rubine', 'StartAt', 'EndAt', 'WolfPresses', 'RubinePresses', 'Result')} if duel else None),
                'Traps': room.get('traps', []),
                'Seats': [{'Name': p['Name'], 'IsHost': p['IsHost'], 'Observer': p['Observer'],
                           'Ready': p['Ready'], 'HasStart': p['HasStart'],
                           **({'Role': int(p['role'])} if room['phase'] == 11 else {}),
                           **({'Avatar': p['avatar']} if p.get('avatar') else {})}
                       for p in room['seats'].values()],
                'IsHost': seat['IsHost'], 'Observer': seat['Observer'], 'Ready': seat['Ready'],
                'OwnName': seat['Name'], 'OwnStart': seat.get('start', -1), 'OwnRole': seat['role'], 'ReminderCount': 0, 'Error': error,
                'RoomNotice': room['notice'], 'DaySeconds': room['day'],
                'NightSeconds': room['night'], 'CouncilSeconds': room['council'],
                'FurnitureResistance': room.get('furniture_resistance', 2),
                'MistHits': seat.get('mist_hits',0), 'MistCharge': seat.get('mist_charge',1.),
                'ServerTime': now, 'DayEndsAt': room.get('day_ends', 0), 'NightEndsAt': room.get('night_ends', 0),
                'RedMoonAuthor': room.get('malefic_name', '') if room['phase'] == 5 and room.get('malefic_night') == room.get('night_ends') else '',
                'PackHowlAuthor': room.get('howl_author', '') if room['phase'] == 5 and room.get('howl_night') == room.get('night_ends') else '',
                'PackHowlAt': room.get('howl_at', 0),
                'PackHowlX': room.get('howl_position', [0, 0, 0])[0],
                'PackHowlY': room.get('howl_position', [0, 0, 0])[1],
                'PackHowlZ': room.get('howl_position', [0, 0, 0])[2],
                'Impacts': [e for e in room.get('impacts', ()) if now-e['At'] <= 1.5 and room['phase'] in (5,11)],
                'Actors': actors, 'BrokenLanterns': room.get('broken_lanterns', 0),
                'ChatChannel': _chat_channel(room, seat),
                'Chat': list(room.get('chats', {}).get(_chat_channel(room, seat), ())),
                'ChatAlternate': list(room.get('chats', {}).get(4, ())) if room['phase'] == 5 and seat.get('eliminated') else [],
                'ChatReadOnly': bool(seat.get('eliminated') or seat['Observer'] and room['phase'] != 0),
                'Eliminated': bool(seat.get('eliminated')), 'CouncilEndsAt': room.get('council_ends', 0),
                'CouncilDone': done, 'CouncilTotal': total, 'Continued': seat.get('continued', False),
                'CouncilSeat': seat.get('council_seat', -1), 'OwnVote': seat.get('vote', -2),
                'CouncilNumber': room.get('council_number', 0), 'Winner': room.get('winner', 0),
                'MatchId': room.get('match_id', ''), 'MatchHistory': room.get('event_log', []),
                'Candidates': [(room['seats'][t]['Name'] if _eligible(room['seats'].get(t)) else '')
                               for t in room.get('candidates', ())] if room['phase'] == 9 else [],
                'Condemned': room.get('condemned', '') if room['phase'] == 10 else '',
                'CondemnedWolf': room['phase'] == 10 and room.get('condemned_wolf', False)}


def _advance_grab_duel(room, now):
    duel = room.get('grab_duel')
    if not duel:
        return
    if duel['Result'] == 0:
        wolf = room['seats'].get(duel['wolf_token'])
        rubine = room['seats'].get(duel['rubine_token'])
        if room['phase'] != 5 or not _eligible(wolf) or not _eligible(rubine):
            duel['Result'], duel['finished_at'] = 4, now
        elif now >= duel['EndAt']:
            duel['Result'] = 1 if duel['WolfPresses'] > duel['RubinePresses'] else 2 if duel['RubinePresses'] > duel['WolfPresses'] else 3
            duel['finished_at'] = now
    elif now - duel.get('finished_at', now) >= 6:
        room.pop('grab_duel', None)


def _resolve(code, authorization):
    _expire()
    room = _rooms.get(code)
    token = (authorization or '').removeprefix('Bearer ')
    seat = None
    if room and authorization and authorization.startswith('Bearer '):
        for key, player in room['seats'].items():
            if secrets.compare_digest(player.get('credential', key), token):
                token, seat = key, player
                break
    if not seat:
        raise HTTPException(403, 'Session de salon indisponible.')
    room['active'] = time.monotonic()
    seat['seen'] = room['active']
    return room, seat, token



def account_required():
    # Explicit free-testing mode until the account launch flow is enabled.
    return os.getenv('MORDEVIEL_MEREGRAND_REQUIRE_ACCOUNT', '0') == '1'


def _account(request, authorization):
    if authorization:
        db = getattr(request.app.state, 'community', None)
        if db is None:
            raise HTTPException(503, 'Comptes Mordeviel indisponibles.')
        return community.identity(authorization=authorization, db=db)
    if account_required():
        raise HTTPException(401, 'Connecte-toi à ton compte Mordeviel avant d’ouvrir La Soirée de Mère-grand.')
    return None


# LAN transport is local. Account settlement requires independent acknowledgements
# from every authenticated participant. Replay operations, never accept balances.
_lan_rounds = {}


class LanProof(BaseModel):
    match: str = Field(pattern=r'^wifi-[a-f0-9]{32}$')
    users: list[int] = Field(min_length=2, max_length=20)
    role: int = Field(ge=1, le=2)
    counts: list[int] = Field(min_length=10, max_length=10)
    winner: int = Field(default=0, ge=0, le=2)
    log: list[int] = Field(default_factory=list, max_length=10240)


def _lan_reserved(uid, exclude=None):
    now = time.time()
    for match, record in list(_lan_rounds.items()):
        if now-record['start'] > 43200 or now-record.get('last',record['start']) > 150:
            del _lan_rounds[match]
        elif match != exclude and uid in record['members']:
            return True
    return False


def _replay_wifi(request, proof, record):
    players = {}
    with request.app.state.community.db() as c:
        for uid, (name, role, stock) in record['members'].items():
            players[uid] = dict(Name=name, role=role, account_id=uid, Observer=False,
                                bag=economy.prepare(c, uid, stock), eliminated=False)
    if len({p['role'] for p in players.values()}) != 2 or len(proof.log)%5:
        raise ValueError()
    last = 0
    for i in range(0,len(proof.log),5):
        cmd, uid, value, extra, tick = proof.log[i:i+5]
        p = players.get(uid)
        if not p or p['eliminated'] or not last <= tick <= time.time()-record['start']+120:
            raise ValueError()
        last = tick
        bag = p['bag']
        if cmd == 18:
            p.update(eliminated=True, death=tick, council=bool(extra))
        elif cmd == 32:
            if extra < p.get('phase',0) or extra>tick//10 or tick<=p.get('last_chest',-1):
                raise ValueError()
            chest=_chest(proof.match,value,extra)
            if not chest:
                raise ValueError()
            roll=int.from_bytes(hashlib.sha256(f'{proof.match}:{value}'.encode()).digest()[:4],'big')%4000
            kind=_reward(chest['rare'],p['role']==2 and extra%2==1,roll,extra)
            if not _award_chest(bag,value,kind):
                raise ValueError()
            p.update(phase=extra,last_chest=tick)
        elif cmd == 33 and 0 <= value < 10:
            if not bag.consume(economy.PRODUCTS[value]):
                raise ValueError()
        elif cmd == 34 and 0 <= value <= 10:
            if not bag.spend(economy.PRICES[value]):
                raise ValueError()
            if value < 10:
                bag.items.append((economy.PRODUCTS[value], 'found'))
        elif cmd == 27:
            victim = players.get(value)
            if (not victim or not victim['eliminated'] or victim['council'] or
                    p['role']==2 and (victim['role']==2 or tick-victim['death']>=60)):
                raise ValueError()
            if not -1 <= extra < 10:
                raise ValueError()
            key = economy.PRODUCTS[extra] if extra>=0 else None
            if not victim['bag'].claim(victim['Name'],bag,p['Name'],selected=key):
                raise ValueError()
        else:
            raise ValueError()
    if {p['role'] for p in players.values() if not p['eliminated']} != {proof.winner}:
        raise ValueError()
    room = dict(match_id=proof.match, phase=11, winner=proof.winner, started_at=record['start'], seats=players)
    _persist_finished_match(request, room)
    if not room.get('recorded'):
        raise HTTPException(503, 'Règlement Wi-Fi en attente.')


@router.post('/access/wifi-bag')
def wifi_bag(proof: LanProof, request: Request, authorization: str = Header(default='')):
    user = _account(request, authorization)
    if not user:
        raise HTTPException(401, 'Compte requis.')
    uid = user['id']
    users = sorted(set(proof.users))
    if uid not in users or len(users)!=len(proof.users) or users[0]<=0:
        raise HTTPException(400, 'Participants invalides.')
    with _lock:
        _expire()
        with request.app.state.community.db() as c:
            _ensure_record_tables(c)
            if c.execute('SELECT 1 FROM meregrand_settlements WHERE match_id=? AND user_id=?',
                         (proof.match,uid)).fetchone():
                return {'confirmed': True}
            if c.execute('SELECT 1 FROM meregrand_matches WHERE match_id=?',(proof.match,)).fetchone():
                raise HTTPException(409, 'Partie terminée.')
            try:
                economy.prepare(c,uid,proof.counts)
            except ValueError as exc:
                raise HTTPException(409,str(exc)) from exc
        if _lan_reserved(uid,proof.match) or any(not r.get('recorded') and any(
                p.get('account_id')==uid and (p['Ready'] or r['phase']>=2)
                for p in list(r['seats'].values())+r.get('departed',[])) for r in _rooms.values()):
            raise HTTPException(409,'Sacoche réservée.')
        if proof.match not in _lan_rounds and (proof.winner or len(_lan_rounds)>=512):
            raise HTTPException(409,'Partie non enregistrée.')
        record = _lan_rounds.setdefault(proof.match,dict(users=users,start=time.time(),members={},votes={}))
        member = (user['nickname'],proof.role,proof.counts)
        if record['users']!=users or record['members'].get(uid,member)!=member:
            raise HTTPException(409,'Réservation différente.')
        if not proof.winner:
            record['members'][uid]=member
            record['last']=time.time()
            return {'confirmed': False}
        if uid not in record['members']:
            raise HTTPException(409,'Réservation absente.')
        digest=hashlib.sha256(json.dumps([proof.winner,proof.log]).encode()).digest()
        record['votes'][uid]=digest
        record['last']=time.time()
        if len(record['votes'])<len(users):
            return {'confirmed': False}
        if len(set(record['votes'].values()))!=1:
            raise HTTPException(409,'Journaux différents.')
        try:
            _replay_wifi(request,proof,record)
        except ValueError as exc:
            raise HTTPException(400,'Journal invalide.') from exc
        del _lan_rounds[proof.match]
        return {'confirmed': True}


class AccessTicketRequest(BaseModel):
    code: str = Field(pattern=r'^\d{6}$')
    ticket: str = Field(default='', max_length=128)


@router.get('/access')
def game_access(request: Request, authorization: str = Header(default='')):
    account = _account(request, authorization)
    return {'AccountRequired': account_required(), 'Authenticated': account is not None,
            'Nickname': account['nickname'] if account else ''}


_SHOP_PRICES = {
    'cape_invisibilite': (800, 50), 'canne': (2000, 200),
    'coeur_noir': (1000, 100), 'pierre_alpha': (1200, 120),
    **{name: (2, None) for name in ('pomme_rouge', 'pomme_verte', 'avocat',
                                     'demi_avocat', 'pasteque', 'tranche_pasteque')},
}


def _shop_items(c, uid):
    return economy.owned(c, uid)


class ShopOrder(BaseModel):
    product: str = Field(min_length=1, max_length=40)
    currency: str = Field(pattern='^(bronze|gold)$')
    receipt: str = Field(pattern='^[a-f0-9]{32}$')
    price: int = Field(gt=0)


@router.post('/shop')
def shop_purchase(order: ShopOrder, request: Request, authorization: str = Header(default='')):
    from .coins import balance_in, bronze_balance_in
    if not authorization:
        raise HTTPException(401, 'Compte requis.')
    uid = _account(request, authorization)['id']
    gold = order.currency == 'gold'
    price = _SHOP_PRICES.get(order.product, (None, None))[int(gold)]
    if not price or price != order.price:
        raise HTTPException(400, 'Article, devise ou tarif invalide.')
    with request.app.state.community.db() as c:
        c.execute('BEGIN IMMEDIATE')
        prior = c.execute('SELECT product,currency FROM meregrand_purchases WHERE user_id=? AND receipt=?',
                          (uid, order.receipt)).fetchone()
        if prior:
            if prior['product'] != order.product or prior['currency'] != order.currency:
                raise HTTPException(409, 'Référence déjà utilisée.')
        else:
            table = 'coin_wallets' if gold else 'bronze_wallets'
            if not c.execute(f'UPDATE {table} SET balance=balance-? WHERE user_id=? AND balance>=?',
                             (price, uid, price)).rowcount:
                raise HTTPException(402, 'Solde insuffisant.')
            c.execute('INSERT INTO meregrand_purchases VALUES(?,?,?,?,?,?)',
                      (uid, order.receipt, order.product, order.currency, price, time.time()))
        return {'id': uid, 'gold': balance_in(c, uid), 'bronze': bronze_balance_in(c, uid),
                'purchases': _shop_items(c, uid)}


@router.get('/profile')
def game_profile(request: Request, authorization: str = Header(default='')):
    """Read-only Mordeviel wallet and Soirée match history for the signed-in account."""
    if not authorization:
        raise HTTPException(401, 'Compte Mordeviel requis.')
    account = _account(request, authorization)
    db = getattr(request.app.state, 'community', None)
    from .avatars import avatar_in
    from .coins import balance_in, bronze_balance_in
    with db.db() as connection:
        avatar = avatar_in(connection, account['id'])
        purchases = _shop_items(connection, account["id"])
        gold, bronze = balance_in(connection, account['id']), bronze_balance_in(connection, account['id'])
        _ensure_record_tables(connection)
        totals = connection.execute('SELECT COUNT(*) games,COALESCE(SUM(won),0) wins FROM meregrand_match_players WHERE user_id=?', (account['id'],)).fetchone()
        rows = connection.execute('''SELECT m.match_id,m.started,m.ended,m.winner,p.role,p.won,m.event_log,m.roster,s.summary
          FROM meregrand_match_players p JOIN meregrand_matches m ON m.match_id=p.match_id
          LEFT JOIN meregrand_settlements s ON s.match_id=p.match_id AND s.user_id=p.user_id
          WHERE p.user_id=? ORDER BY m.ended DESC LIMIT 10''', (account['id'],)).fetchall()
    recent = []
    wins = 0
    for row in rows:
        won = bool(row['won'])
        recent.append({'id': row['match_id'], 'startedAt': row['started'], 'endedAt': row['ended'],
                       'winner': row['winner'], 'role': row['role'], 'won': won,
                       'settlement': json.loads(row['summary']) if row['summary'] else None,
                       'events': json.loads(row['event_log']), 'roster': json.loads(row['roster'])})
    return {'id': account['id'], 'nickname': account['nickname'],
            'avatar': {**avatar, **_border_definition(avatar.get('border_id'))},
            'borders': _border_catalog()['borders'],
            'purchases': purchases, 'portraitUrl': '/api/meregrand/rooms/profile/portrait', 'gold': gold, 'bronze': bronze,
            'games': totals['games'], 'wins': totals['wins'], 'losses': totals['games']-totals['wins'], 'recent': recent,
            'combatStatsAvailable': False}


@router.get('/profile/portrait')
def game_profile_portrait(request: Request, authorization: str = Header(default='')):
    """Resolve the signed-in account's selected Mordeviel portrait without accepting a client path."""
    if not authorization:
        raise HTTPException(401, 'Compte Mordeviel requis.')
    account = _account(request, authorization)
    from .avatars import CATALOG, directory, avatar_in
    from . import content_packs
    db = getattr(request.app.state, 'community', None)
    with db.db() as connection:
        avatar = avatar_in(connection, account['id'])
    if avatar.get('kind') == 'photo':
        photo_name = str(avatar.get('photo_url') or '').rsplit('/', 1)[-1]
        if len(photo_name) != 37 or not photo_name.endswith('.webp') or any(c not in '0123456789abcdef' for c in photo_name[:-5]):
            raise HTTPException(404, 'Portrait indisponible.')
        path = directory(db) / photo_name
        if path.is_file():
            return FileResponse(path, media_type='image/webp', headers={'Cache-Control':'private,max-age=300'})
    entry = next((item for item in CATALOG if item['id'] == avatar.get('id')), None)
    if not entry:
        raise HTTPException(404, 'Portrait indisponible.')
    pack = next((item for item in content_packs.catalog().get('packs', []) if item.get('id') == entry.get('pack_id')), None)
    file = next((item for item in (pack or {}).get('files', []) if item.get('asset') == entry.get('asset')), None)
    if not pack or not file:
        raise HTTPException(404, 'Portrait indisponible.')
    path = content_packs.root() / pack['id'] / pack['version'] / file['sha256']
    if not path.is_file():
        raise HTTPException(404, 'Portrait indisponible.')
    media = 'image/png' if entry['asset'].lower().endswith('.png') else 'image/jpeg'
    return FileResponse(path, media_type=media, headers={'Cache-Control':'private,max-age=300'})


def _unity_portrait(path):
    from io import BytesIO
    from PIL import Image
    from fastapi.responses import Response
    with Image.open(path) as image:
        image.thumbnail((384, 384))
        output = BytesIO()
        image.convert('RGBA').save(output, 'PNG')
    return Response(output.getvalue(), media_type='image/png', headers={'Cache-Control': 'private,max-age=300'})


@router.get('/account-portrait/{target_id}')
def game_account_portrait(target_id: int, request: Request, authorization: str = Header(default='')):
    """Serve a lobby member's selected avatar to authenticated Mordeviel players only."""
    if not authorization:
        raise HTTPException(401, 'Compte Mordeviel requis.')
    viewer = _account(request, authorization)
    db = getattr(request.app.state, 'community', None)
    from .avatars import CATALOG, directory, avatar_in
    from . import content_packs
    with db.db() as connection:
        target = connection.execute('SELECT banned,email_verified FROM users WHERE id=?', (target_id,)).fetchone()
        blocked = connection.execute('SELECT 1 FROM social_blocks WHERE (user_id=? AND target_id=?) OR (user_id=? AND target_id=?)',
                                     (viewer['id'], target_id, target_id, viewer['id'])).fetchone()
        if not target or target['banned'] or not target['email_verified'] or blocked:
            raise HTTPException(404, 'Portrait indisponible.')
        avatar = avatar_in(connection, target_id)
    if avatar.get('kind') == 'photo':
        name = str(avatar.get('photo_url') or '').rsplit('/', 1)[-1]
        if len(name) == 37 and name.endswith('.webp') and all(c in '0123456789abcdef' for c in name[:-5]):
            path = directory(db) / name
            if path.is_file(): return _unity_portrait(path)
    entry = next((item for item in CATALOG if item['id'] == avatar.get('id')), None)
    pack = next((item for item in content_packs.catalog().get('packs', []) if item.get('id') == (entry or {}).get('pack_id')), None)
    file = next((item for item in (pack or {}).get('files', []) if item.get('asset') == (entry or {}).get('asset')), None)
    if not pack or not file: raise HTTPException(404, 'Portrait indisponible.')
    path = content_packs.root() / pack['id'] / pack['version'] / file['sha256']
    if not path.is_file(): raise HTTPException(404, 'Portrait indisponible.')
    if entry['asset'].lower().endswith('.webp'):
        return _unity_portrait(path)
    media = 'image/png' if entry['asset'].lower().endswith('.png') else 'image/jpeg'
    return FileResponse(path, media_type=media, headers={'Cache-Control':'private,max-age=300'})


@router.post('/access/ticket')
def game_ticket(data: AccessTicketRequest, request: Request, authorization: str = Header(default='')):
    if not authorization:
        raise HTTPException(401, 'Compte Mordeviel requis.')
    account = _account(request, authorization)
    with _lock:
        now = time.monotonic()
        for key in list(_tickets):
            if _tickets[key][1] <= now:
                del _tickets[key]
        if len(_tickets) >= 512:
            raise HTTPException(429, 'Réessaie dans quelques instants.')
        ticket = secrets.token_urlsafe(32)
        _tickets[hashlib.sha256(ticket.encode()).hexdigest()] = (account['id'], now + 90, data.code)
    return {'Ticket': ticket}


@router.post('/access/verify')
def verify_game_ticket(data: AccessTicketRequest, request: Request):
    with _lock:
        record = _tickets.pop(hashlib.sha256(data.ticket.encode()).hexdigest(), None)
    if not record or record[1] <= time.monotonic() or record[2] != data.code:
        raise HTTPException(401, 'Accès de jeu expiré ou déjà utilisé.')
    db = getattr(request.app.state, 'community', None)
    if db is None:
        raise HTTPException(503, 'Comptes Mordeviel indisponibles.')
    with db.db() as c:
        user = c.execute('SELECT nickname,banned FROM users WHERE id=?', (record[0],)).fetchone()
    if user is None or user['banned']:
        raise HTTPException(403, 'Compte Mordeviel indisponible.')
    return {'Nickname': user['nickname'], 'AccountId': record[0]}

@router.post('')
def create(data: Entrance, request: Request, authorization: str = Header(default="")):
    account = _account(request, authorization)
    with _lock:
        _limit(request)
        if len(_rooms) >= 64:
            raise HTTPException(503, 'Les salons sont occupés.')
        seat = _seat(data, True, account)
        _attach_account_avatar(request, seat, account)
        code = f'{secrets.randbelow(1000000):06d}'
        while code in _rooms:
            code = f'{secrets.randbelow(1000000):06d}'
        token = secrets.token_urlsafe(32)
        room = {'phase': 0, 'listed': data.listed, 'name': ' '.join(data.roomName.split()) or 'Salon de ' + seat['Name'], 'wolves': 1, 'day': 300, 'night': 210, 'council': 120,
                    'seats': {token: seat}, 'notice': '', 'active': time.monotonic(),
                    'match_id': uuid.uuid4().hex, 'started_at': time.time(), 'night_number': 0,
                    'event_log': [], 'recorded': False}
        _record_event(room, 'Le salon est ouvert', 'La partie se prépare dans la clairière.')
        _rooms[code] = room
        return _enrollment(request,code,seat,token,_snapshot(code, room, seat, request=request))


@router.post('/{code}/join')
def join(code: str, data: Entrance, request: Request, authorization: str = Header(default="")):
    account = _account(request, authorization)
    with _lock:
        _limit(request)
        room = _rooms.get(code)
        if not room or room['phase'] != 0:
            raise HTTPException(404, 'Salon indisponible.')
        seat = _seat(data, account=account)
        _attach_account_avatar(request, seat, account)
        if sum(not p['Observer'] for p in room['seats'].values()) >= 20:
            raise HTTPException(409, 'Salon complet.')
        if any(p['Name'].casefold() == seat['Name'].casefold() for p in room['seats'].values()):
            raise HTTPException(409, 'Pseudo déjà utilisé.')
        if account and any(p.get('account_id') == account['id'] for p in room['seats'].values()):
            raise HTTPException(409, 'Ce compte est déjà dans le salon.')
        token = secrets.token_urlsafe(32)
        room['seats'][token] = seat
        room['active'] = time.monotonic()
        return _enrollment(request,code,seat,token,_snapshot(code, room, seat, request=request))


@router.get('/access/open')
def open_rooms(request: Request, authorization: str = Header(default='')):
    account = _account(request, authorization)
    with _lock:
        _expire()
        items = []
        for code, room in _rooms.items():
            if room['phase'] != 0 or not room.get('listed'):
                continue
            seats = room['seats'].values()
            host = next((p for p in seats if p['IsHost']), None)
            if not host or time.monotonic() - host['seen'] >= 5:
                continue
            if account and any(p['account_id'] == account['id'] for p in seats):
                continue
            count = sum(not p['Observer'] for p in seats)
            if count < 20:
                items.append({'Code': code, 'RoomName': room.get('name', ''), 'Host': host['Name'], 'Players': count, 'Capacity': 20})
        return {'Rooms': items}


@router.get('/access/resume')
def resume_offer(request: Request, authorization: str = Header(default='')):
    account = _account(request, authorization)
    if not account:
        raise HTTPException(401, 'Compte requis.')
    with _lock:
        _expire()
        matches = [(p['seen'], code, r['match_id']) for code, r in _rooms.items()
                   if 3 <= r['phase'] <= 10 for p in r['seats'].values()
                   if p['account_id'] == account['id']]
        if not matches:
            return {'Code': ''}
        seen, code, match = max(matches)
        return {'Code': code, 'MatchId': match, 'Seconds': max(0, math.ceil(RESUME_SECONDS - (time.monotonic() - seen)))}


@router.post('/{code}/resume')
def resume(code: str, data: dict, request: Request, authorization: str = Header(default='')):
    account = _account(request, authorization)
    if not account:
        raise HTTPException(401, 'Compte requis.')
    with _lock:
        _expire()
        room = _rooms.get(code)
        if not room or room['match_id'] != data.get('match') or not 3 <= room['phase'] <= 10:
            raise HTTPException(410, 'Partie terminée ou délai de reprise dépassé.')
        seat = next((p for p in room['seats'].values() if p['account_id'] == account['id']), None)
        if not seat:
            raise HTTPException(403, 'Place indisponible.')
        # Council votes and duels keep the original seat key. Rotate only the bearer.
        seat['credential'] = secrets.token_urlsafe(32)
        seat['seen'] = room['active'] = time.monotonic()
        seat['speed'] = 0.
        snapshot = _snapshot(code, room, seat, request=request)
        snapshot['Checkpoint'] = seat.get('checkpoint', '')
        snapshot['ResumePosition'] = seat['position']
        snapshot['ResumeHideKey'] = seat.get('hide_key', 0) if seat.get('hidden') else 0
        return _enrollment(request,code,seat,seat['credential'],snapshot)


def _wire_snapshot(request, state):
    if request.headers.get('x-mg-compact') != '1':
        return state
    # Freeze mutable lists under the room lock. Compress after releasing it.
    return json.dumps(state, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()


def _send_snapshot(request, data, started):
    if not isinstance(data,bytes):
        return data
    headers={'Cache-Control':'no-store', 'Vary':'Authorization, Accept-Encoding, X-MG-Compact'}
    if len(data)>=1024 and 'gzip' in request.headers.get('accept-encoding','').lower().replace(' ','').split(','):
        data=gzip.compress(data,compresslevel=1)
        headers['Content-Encoding']='gzip'
    headers['X-MG-Room-ms']=str(round(1000*(perf_counter()-started)))
    return Response(data,media_type='application/json',headers=headers)


@router.get('/{code}')
def poll(code: str, request: Request, authorization: str | None = Header(default=None)):
    started=perf_counter()
    with _lock:
        room, seat, _ = _resolve(code, authorization)
        data_out=_wire_snapshot(request,_snapshot(code, room, seat, request=request))
    return _send_snapshot(request,data_out,started)



def _try_load(room):
    if room['phase'] != 2 or 'starts' not in room or any(not p['HasStart'] for p in room['seats'].values() if not p['Observer']):
        return
    placed = []
    for p in room['seats'].values():
        p['loaded'] = False
        if not p['Observer']:
            target = room['starts'][p['start'] * 3:p['start'] * 3 + 3]
            p['position'] = _arrival(room, p, target, placed=placed)
            placed.append(p['position'])
            p['yaw'], p['speed'] = 0., 0.
    room['phase'] = 3
    _record_event(room, 'La partie commence', 'Les joueurs arrivent dans la clairière.', kind='match_start')
    _record_event(room, 'La Brume rose', 'Lorsque le mal approche de sa demeure, le sort de Pèlerine éveille la Brume rose. À chaque aube, elle resserre son cercle pour attirer l’ennemi dans le piège où Pèlerine l’attend. Mais la brume épuise quiconque s’y attarde, ami comme ennemi.', kind='mist')

@router.post('/{code}/command')
def command(code: str, data: Command, request: Request, authorization: str | None = Header(default=None)):
    started=perf_counter()
    with _lock:
        room, seat, token = _resolve(code, authorization)
        cmd, value, error = data.command, data.value, ''
        payload = data.data
        _advance_phase(room)
        waiting = room['phase'] == 0
        _advance_jaws(room,time.time())
        held=any(token in (j['w'],j['r']) for j in room['jaws'])
        if held and cmd not in (0,17,18,23):
            if cmd!=11:
                error='Saisie en cours.'
        elif cmd == 0:
            _checkpoint(seat,data.checkpoint)
        elif cmd == 18:
            if room['phase'] not in (4, 5) or seat['Observer'] or seat.get('eliminated'):
                error = 'Élimination indisponible.'
            else:
                _combat_death(room, seat, seat.get('level', -1))
                _finish_combat(room)
        elif (seat.get('eliminated') and cmd == 11 and room['phase'] == 5 and len(payload)==5
              and all(math.isfinite(x) and abs(x)<=10000 for x in payload)):
            seat['spirit'] = (time.monotonic(), payload[:4])
        elif seat.get('eliminated') and cmd != 17:
            error = 'Action indisponible pour un fantôme.'
        elif cmd in (27, 31, 32, 33, 34):
            error = _loot_command(room, seat, cmd, value, payload, data.text)
        elif cmd in (29, 30):
            error = _trap_command(room, seat, cmd, value, payload)
        elif cmd == 28:
            _strike(room, seat, value, data.text, time.time(), payload[0] if len(payload)==1 and math.isfinite(payload[0]) else 0)
        elif cmd == 24 and value == 1:
            error = _jaw_start(room,token,data.text,time.time())
        elif cmd == 24:
            now = time.time()
            _advance_grab_duel(room, now)
            target_token, target = next(((t, p) for t, p in room['seats'].items() if p['Name'] == (data.text or '')), (None, None))
            if (room['phase'] != 5 or not _eligible(seat) or seat['role'] != 2
                    or room.get('malefic_night') != room.get('night_ends') or room.get('malefic_name') != seat['Name']
                    or not _eligible(target) or target['role'] != 1 or target.get('hidden')
                    or sum((seat['position'][i] - target['position'][i]) ** 2 for i in range(3)) > 2.0 ** 2
                    or room.get('grab_duel') or any(j['r']==target_token for j in room['jaws'])):
                error = 'Saisie indisponible.'
            else:
                duel_id = room.get('grab_duel_sequence', 0) + 1
                room['grab_duel_sequence'] = duel_id
                room['grab_duel'] = {'Id': duel_id, 'Wolf': seat['Name'], 'Rubine': target['Name'],
                                     'wolf_token': token, 'rubine_token': target_token,
                                     'StartAt': now + 4, 'EndAt': now + 7,
                                     'WolfPresses': 0, 'RubinePresses': 0, 'Result': 0,
                                     'wolf_seq': 0, 'rubine_seq': 0, 'rubine_origin': target['position'][:]}
        elif cmd == 25:
            now = time.time()
            _advance_grab_duel(room, now)
            duel = room.get('grab_duel')
            if (not duel or duel['Result'] or not duel['StartAt'] <= now < duel['EndAt']
                    or len(payload) != 1 or not math.isfinite(payload[0]) or payload[0] != duel['Id'] or value <= 0
                    or token not in (duel['wolf_token'], duel['rubine_token'])):
                error = 'Pression de saisie indisponible.'
            else:
                seq, score = ('wolf_seq', 'WolfPresses') if token == duel['wolf_token'] else ('rubine_seq', 'RubinePresses')
                if value <= duel[seq]:
                    error = 'Pression déjà reçue.'
                else:
                    duel[seq] = value
                    duel[score] += 1
        elif cmd == 26:
            _advance_grab_duel(room, time.time())
            duel = room.get('grab_duel')
            if (not duel or duel['Result'] not in (1, 2) or duel.get('completed') or token != duel['rubine_token']
                    or value != duel['Id'] or len(payload) != 3 or any(not math.isfinite(n) or abs(n) > 10000 for n in payload)
                    or sum((payload[i] - duel['rubine_origin'][i]) ** 2 for i in (0, 2)) > 36
                    or abs(payload[1] - duel['rubine_origin'][1]) > 2):
                error = 'Fin de saisie refusée.'
            else:
                seat['position'], seat['speed'], seat['motion_at'] = payload[:], 0., time.monotonic()
                duel['completed'] = True
        elif cmd == 19:
            if room['phase'] != 7 or not _council_seat(room, token):
                error = 'Le conseil est indisponible.'
        elif cmd == 35:
            if (room['phase'] != 8 or not _eligible(seat) or seat.get('council_seat', -1) < 0
                    or seat.get('continued') or value != room.get('council_number')):
                error = 'Confirmation indisponible.'
            else:
                seat['continued'] = True
        elif cmd == 20:
            candidates = room.get('candidates', ())
            if (room['phase'] != 9 or seat.get('vote', -2) != -2 or seat['Observer'] or seat.get('council_seat', -1) < 0
                    or value < -1 or value >= len(candidates)
                    or value >= 0 and not _eligible(room['seats'].get(candidates[value]))):
                error = 'Ce vote est indisponible.'
            else:
                seat['vote'] = value
        elif cmd == 17:
            message = (data.text or '').strip()
            now = time.monotonic()
            channel = _chat_channel(room, seat)
            if (not channel or seat.get('eliminated') or seat['Observer'] and not waiting
                    or value != channel and not (waiting and value == 0)):
                error = 'Ce canal est indisponible en écriture.'
            elif (not message or any(unicodedata.category(c) in ('Cc', 'Cs') for c in message)
                    or len(message.encode('utf-8')) > 240):
                error = 'Message vide, trop long ou invalide.'
            elif now - seat.get('chat_at', -1e9) < .65:
                error = 'Attends avant d’envoyer un autre message.'
            else:
                seat['chat_at'] = now
                sequence = room.get('chat_sequence', 0) + 1
                room['chat_sequence'] = sequence
                room.setdefault('chats', {}).setdefault(channel, deque(maxlen=24)).append(
                    {'Id': sequence, 'Author': seat['Name'], 'Text': message})
        elif cmd == 1 and waiting and not seat['Observer'] and value in (0, 1):
            if value:
                if not seat['Ready']:
                    error = _ready_bag(request, room, seat, payload)
                    seat['Ready'] = not error
            else:
                seat['Ready'] = False
                seat.pop('bag', None)
        elif cmd == 21:
            if not waiting or not seat['IsHost'] or not 1 <= value <= 3:
                error = 'Résistance du mobilier indisponible.'
            elif room.get('furniture_resistance', 2) != value:
                room['furniture_resistance'] = value
                for participant in room['seats'].values():
                    participant['Ready'] = False
                room['notice'] = 'Résistance du mobilier modifiée. Confirmez à nouveau.'
        elif cmd in (2, 6, 7, 8) and waiting and seat['IsHost']:
            key = {2: 'wolves', 6: 'day', 7: 'night', 8: 'council'}[cmd]
            if (cmd == 2 and not 1 <= value < 20) or (cmd != 2 and not 10 <= value <= 7200):
                error = 'Réglage invalide.'
            elif room[key] != value:
                room[key] = value
                for p in room['seats'].values():
                    p['Ready'] = False
                room['notice'] = 'Réglages modifiés. Confirmez à nouveau.'
        elif cmd == 3 and waiting and seat['IsHost']:
            players = [p for p in room['seats'].values() if not p['Observer']]
            if len(players) < 2 or room['wolves'] >= len(players):
                error = 'Il faut au moins deux joueurs et une Rubine.'
            elif any(not p['Ready'] for p in players):
                error = 'On attend les joueurs non prêts.'
            else:
                secrets.SystemRandom().shuffle(players)
                for i, p in enumerate(players):
                    p['role'] = 2 if i < room['wolves'] else 1
                _record_event(room, 'Les rôles sont tirés', f"{room['wolves']} Loup(s) et {len(players)-room['wolves']} Rubine(s) ont été attribués.", kind='roles_drawn')
                room['phase'] = 2
                room['notice'] = ''
        elif cmd == 4 and room['phase'] == 2 and not seat['Observer'] and 0 <= value < 3:
            seat['start'], seat['HasStart'] = value, True
            _try_load(room)
        elif cmd == 9 and room['phase'] == 2 and seat['IsHost'] and 'starts' not in room:
            if len(payload) != 9 or any(not math.isfinite(n) or abs(n) > 10000 for n in payload):
                error = 'Carte indisponible.'
            else:
                room['starts'] = payload[:]
                _try_load(room)
        elif cmd == 10 and room['phase'] == 3 and not seat['Observer']:
            seat['loaded'] = True
            if all(p['loaded'] for p in room['seats'].values() if not p['Observer']):
                room['phase'], room['day_ends'] = 4, time.time() + room['day']
                _record_event(room, 'Jour 1', 'Les joueurs arrivent dans la clairière. La première journée commence.', kind='day_start')
                for p in room['seats'].values():
                    p['motion_at'] = time.monotonic()
        elif cmd == 11 and room['phase'] in (4, 5) and not seat['Observer']:
            error = _move(room,seat,value,payload)
            if not error:
                _checkpoint(seat,data.checkpoint)
        elif cmd == 13 and room['phase'] == 5 and not seat['Observer'] and seat['role'] == 2 and time.time() < room.get('night_ends', 0):
            if room.get('malefic_night') != room['night_ends']:
                room['malefic_night'] = room['night_ends']
                room['malefic_name'] = seat['Name']
                _record_event(room, 'Lune rouge', 'Le bras maudit a été activé.', actor=seat['Name'], kind='red_moon')
            elif room.get('malefic_name') != seat['Name']:
                error = 'Le bras maudit est déjà actif.'
        elif cmd == 22:
            now = time.time()
            if (room['phase'] != 5 or seat['Observer'] or seat['role'] != 2
                    or now >= room.get('night_ends', 0)
                    or room.get('malefic_night') != room['night_ends']
                    or room.get('malefic_name') != seat['Name']
                    or (room.get('howl_night') == room['night_ends'] and now - room.get('howl_at', 0) < 30)):
                error = 'Appel de la meute indisponible.'
            else:
                room.update(howl_author=seat['Name'], howl_night=room['night_ends'],
                            howl_at=now, howl_position=seat['position'][:])
                _record_event(room, 'Appel de la meute', 'Le Loup maléfique a appelé les autres Loups.', actor=seat['Name'], kind='pack_howl')
        elif cmd == 23:
            now = time.time()
            wolf_message = room['phase'] == 5 and seat['role'] == 2
            if (room['phase'] not in (4, 5) or seat['Observer']
                    or not 0 <= value < (6 if wolf_message else 7)
                    or now - seat.get('quick_at', 0) < 2.5):
                error = 'Message rapide indisponible.'
            else:
                position = seat['position']
                seat.update(quick_at=now, quick_index=value + (7 if wolf_message else 0),
                            quick_recipients={p['Name'] for p in room['seats'].values()
                                              if not p['Observer'] and not p.get('eliminated')
                                              and sum((a - b) ** 2 for a, b in zip(position, p['position'])) <= 25})
        elif cmd in (15, 16):
            if (not 0 <= value < 44 or seat['Observer']
                    or (cmd == 15 and (room['phase'] != 5 or seat['role'] != 2))
                    or (cmd == 16 and room['phase'] != 4)):
                error = 'Action de lanterne indisponible.'
            else:
                broken = room.get('broken_lanterns', 0)
                room['broken_lanterns'] = broken | (1 << value) if cmd == 15 else broken & ~(1 << value)
                if cmd == 15 and not (broken & (1 << value)):
                    _record_event(room, 'Lanterne en panne', f"Une lanterne ({value + 1}) est tombée en panne.", actor=seat['Name'], kind='lantern_broken')
                elif cmd == 16 and (broken & (1 << value)):
                    _record_event(room, 'Lanterne réparée', f"Une lanterne ({value + 1}) a été réparée.", actor=seat['Name'], kind='lantern_repaired')
        elif cmd == 14 and room['phase'] in (4, 5) and not seat['Observer'] and seat['role'] == 1:
            now = time.time()
            if now - seat.get('alert_at', 0) < 15:
                error = 'Cri d’alerte indisponible.'
            else:
                position = seat['position'][:]
                seat['alert_at'] = now
                seat['alert_position'] = position
                seat['alert_recipients'] = {
                    player['Name'] for player in room['seats'].values()
                    if player is not seat and not player['Observer'] and player['role'] == 1
                    and sum((a - b) ** 2 for a, b in zip(position, player['position'])) <= 2500
                }
        elif cmd == 12 and room['phase'] in (4, 5) and not seat['Observer']:
            routes_file = Path(__file__).with_name('meregrand_house_routes.json')
            routes = json.loads(routes_file.read_text(encoding='utf-8'))['routes'] if routes_file.exists() else []
            route = next((r for r in routes if r['id'] == value), None)
            zone = _mist(room)
            outside = zone and math.dist(zone[0], (203.43,247.5)) > zone[1]+12
            evacuate = outside and seat['position'][0] > 400 and route and route['level'] < 0
            if (payload or route is None or (outside and seat['position'][0] < 400 and route['level'] >= 0)
                    or (not evacuate and (sum((seat['position'][i] - route['source'][i]) ** 2 for i in (0, 2)) > 16
                    or abs(seat['position'][1] - route['source'][1]) >= 5))):
                error = 'Passage refusé.'
            else:
                point = _arrival(room, seat, route['target'])
                if point is None:
                    error = 'Passage occupé.'
                else:
                    seat.pop('movement_history',None)
                    seat.update(position=point, speed=0., motion_at=time.monotonic(), hide_key=0, level=route['level'])
        else:
            error = 'Commande indisponible.'
        data_out=_wire_snapshot(request,_snapshot(code, room, seat, error, request=request))
    return _send_snapshot(request,data_out,started)


@router.delete('/{code}')
def leave(code: str, authorization: str | None = Header(default=None)):
    with _lock:
        room, seat, token = _resolve(code, authorization)
        if room['phase'] == 11 and room.get('recorded'):
            # Let the other clients receive the verdict even if the host exits first.
            del room['seats'][token]
            if not room['seats']:
                del _rooms[code]
            elif seat['IsHost']:
                next(iter(room['seats'].values()))['IsHost'] = True
            return {'ok': True}
        if 3 <= room['phase'] <= 10 and len(room['seats']) > 1:
            _depart(room, seat)
            del room['seats'][token]
            if seat['IsHost']:
                max(room['seats'].values(), key=lambda p: p['seen'])['IsHost'] = True
            return {'ok': True}
        if seat['IsHost']:
            del _rooms[code]
        else:
            del room['seats'][token]
            if room['phase'] >= 4:
                return {'ok': True}
            room['phase'] = 0
            room.pop('starts', None)
            room.pop('day_ends', None)
            room.pop('night_ends', None)
            for p in room['seats'].values():
                p['Ready'], p['role'], p['start'], p['HasStart'] = False, 0, -1, False
            room['notice'] = 'Un participant est parti. Confirmez à nouveau.'
        return {'ok': True}
