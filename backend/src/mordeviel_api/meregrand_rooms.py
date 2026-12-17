"""Preparation rooms for the Unity game, separate from classic-game roles."""
import hashlib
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


class Command(BaseModel):
    checkpoint: str | None = Field(default=None, max_length=4096)
    command: int = Field(ge=0, le=30)
    value: int = 0
    data: list[float] = Field(default_factory=list, max_length=256)
    text: str | None = Field(default=None, max_length=240)


RESUME_SECONDS = 120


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


def _strike(room, wolf, kind, name, now):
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
    for p in room['seats'].values():
        if (not _eligible(p) or p['role'] != 1 or p.get('hidden') or duel.get('Rubine') == p['Name']
                or (not jump and p['Name'] != name)):
            continue
        dx, dy, dz = (a-b for a, b in zip(p['position'], wolf['position']))
        distance = math.hypot(dx, dz)
        if abs(dy) > 1.2 or distance > (5 if jump else 1.75):
            continue
        if not jump and dx*math.sin(yaw) + dz*math.cos(yaw) < .1*distance:
            continue
        p['hit_total'] = p.get('hit_total', 0) + (4 if jump else 2)
        p['hit_kind'] = kind
        if time.monotonic() - p['seen'] >= 5 and p['hit_total'] >= p.get('lethal_at', 6):
            p.update(eliminated=True, speed=0., hidden=False, hide_key=0)
            _record_event(room, 'Un joueur est éliminé', p['Name'] + ' a été éliminé.', actor=p['Name'], kind='elimination')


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


def _advance_phase(room):
    now = time.time()
    while room['phase'] in (4, 5):
        if room['phase'] == 4 and now >= room['day_ends']:
            room['phase'] = 5
            room['night_number'] = room.get('night_number', 0) + 1
            _record_event(room, f"Nuit {room['night_number']}", 'La nuit tombe sur la clairière.')
            room['night_ends'] = room['day_ends'] + room['night']
            room['lantern_fault_at'] = room['day_ends'] + 22 + secrets.randbelow(24)
        elif room['phase'] == 5 and now >= room['night_ends']:
            room['traps'] = [t for t in room.get('traps', ()) if not t['Victim']]
            room.update(phase=6, council_ends=room['night_ends']+5, condemned='', condemned_wolf=False,
                        council_number=room.get('council_number', 0)+1,
                        candidates=[token for token, seat in room['seats'].items() if _eligible(seat)])
            _record_event(room, f"Jour {room['night_number'] + 1}", 'L’aube arrive. Les joueurs rejoignent le conseil.')
            _record_event(room, 'Conseil de la clairière', f"Le conseil du jour {room['night_number'] + 1} commence.", kind='council_start')
            for seat in room['seats'].values():
                seat.update(council_seat=-1, vote=-2, speed=0.)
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
    elif phase == 8 and now >= room['council_ends']:
        room.update(phase=9, council_ends=now+room['council'])
        _record_event(room, 'Vote du conseil', 'Les joueurs choisissent un suspect.', kind='council_vote')
    elif phase == 9 and now >= room['council_ends']:
        present = [p for p in room['seats'].values() if _eligible(p)]
        needed = len(present)//2+1
        for index, token in enumerate(room['candidates']):
            target = room['seats'].get(token)
            if _eligible(target) and sum(p.get('vote', -2) == index for p in present) >= needed:
                target['eliminated'] = True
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
            for player in room['seats'].values():
                uid = player.get('account_id')
                if uid is None or player['Observer']:
                    continue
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


def _snapshot(code, room, seat, error='', request=None):
    _advance_phase(room)
    if request is not None:
        _persist_finished_match(request, room)
    now = time.time()
    _advance_grab_duel(room, now)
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
            actor = {'Name': player['Name'], 'Start': player['start'], 'Form': form, 'Offline': offline,
                     'X': x, 'Y': y, 'Z': z, 'Yaw': player['yaw'], 'Speed': 0 if offline else player['speed'],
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
    # A public seat is intentionally constructed without the secret role field.
    return {'Code': code, 'Phase': room['phase'], 'WolfCount': room['wolves'],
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
                'ServerTime': now, 'DayEndsAt': room.get('day_ends', 0), 'NightEndsAt': room.get('night_ends', 0),
                'RedMoonAuthor': room.get('malefic_name', '') if room['phase'] == 5 and room.get('malefic_night') == room.get('night_ends') else '',
                'PackHowlAuthor': room.get('howl_author', '') if room['phase'] == 5 and room.get('howl_night') == room.get('night_ends') else '',
                'PackHowlAt': room.get('howl_at', 0),
                'PackHowlX': room.get('howl_position', [0, 0, 0])[0],
                'PackHowlY': room.get('howl_position', [0, 0, 0])[1],
                'PackHowlZ': room.get('howl_position', [0, 0, 0])[2],
                'Actors': actors, 'BrokenLanterns': room.get('broken_lanterns', 0),
                'ChatChannel': _chat_channel(room, seat),
                'Chat': list(room.get('chats', {}).get(_chat_channel(room, seat), ())),
                'ChatAlternate': list(room.get('chats', {}).get(4, ())) if room['phase'] == 5 and seat.get('eliminated') else [],
                'ChatReadOnly': bool(seat.get('eliminated') or seat['Observer'] and room['phase'] != 0),
                'Eliminated': bool(seat.get('eliminated')), 'CouncilEndsAt': room.get('council_ends', 0),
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


class AccessTicketRequest(BaseModel):
    code: str = Field(pattern=r'^\d{6}$')
    ticket: str = Field(default='', max_length=128)


@router.get('/access')
def game_access(request: Request, authorization: str = Header(default='')):
    account = _account(request, authorization)
    return {'AccountRequired': account_required(), 'Authenticated': account is not None,
            'Nickname': account['nickname'] if account else ''}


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
        gold, bronze = balance_in(connection, account['id']), bronze_balance_in(connection, account['id'])
        _ensure_record_tables(connection)
        totals = connection.execute('SELECT COUNT(*) games,COALESCE(SUM(won),0) wins FROM meregrand_match_players WHERE user_id=?', (account['id'],)).fetchone()
        rows = connection.execute('''SELECT m.match_id,m.started,m.ended,m.winner,p.role,p.won,m.event_log,m.roster
          FROM meregrand_match_players p JOIN meregrand_matches m ON m.match_id=p.match_id
          WHERE p.user_id=? ORDER BY m.ended DESC LIMIT 10''', (account['id'],)).fetchall()
    recent = []
    wins = 0
    for row in rows:
        won = bool(row['won'])
        recent.append({'id': row['match_id'], 'startedAt': row['started'], 'endedAt': row['ended'],
                       'winner': row['winner'], 'role': row['role'], 'won': won,
                       'events': json.loads(row['event_log']), 'roster': json.loads(row['roster'])})
    return {'id': account['id'], 'nickname': account['nickname'],
            'avatar': {**avatar, **_border_definition(avatar.get('border_id'))},
            'borders': _border_catalog()['borders'],
            'portraitUrl': '/api/meregrand/rooms/profile/portrait', 'gold': gold, 'bronze': bronze,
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
        room = {'phase': 0, 'listed': data.listed, 'wolves': 1, 'day': 300, 'night': 210, 'council': 120,
                    'seats': {token: seat}, 'notice': '', 'active': time.monotonic(),
                    'match_id': uuid.uuid4().hex, 'started_at': time.time(), 'night_number': 0,
                    'event_log': [], 'recorded': False}
        _record_event(room, 'Le salon est ouvert', 'La partie se prépare dans la clairière.')
        _rooms[code] = room
        return {'token': token, 'state': _snapshot(code, room, seat, request=request)}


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
        return {'token': token, 'state': _snapshot(code, room, seat, request=request)}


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
                items.append({'Code': code, 'Host': host['Name'], 'Players': count, 'Capacity': 20})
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
        return {'token': seat['credential'], 'state': snapshot}


@router.get('/{code}')
def poll(code: str, request: Request, authorization: str | None = Header(default=None)):
    with _lock:
        room, seat, _ = _resolve(code, authorization)
        return _snapshot(code, room, seat, request=request)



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

@router.post('/{code}/command')
def command(code: str, data: Command, request: Request, authorization: str | None = Header(default=None)):
    with _lock:
        room, seat, token = _resolve(code, authorization)
        cmd, value, error = data.command, data.value, ''
        payload = data.data
        _advance_phase(room)
        waiting = room['phase'] == 0
        if cmd == 0:
            pass
        elif cmd == 18:
            if room['phase'] < 4 or seat['Observer']:
                error = 'Élimination indisponible.'
            else:
                seat['eliminated'], seat['speed'] = True, 0.
                _record_event(room, 'Un joueur est éliminé', f"{seat['Name']} a été éliminé.", actor=seat['Name'], kind='elimination')
        elif seat.get('eliminated') and cmd != 17:
            error = 'Action indisponible pour un fantôme.'
        elif cmd in (29, 30):
            error = _trap_command(room, seat, cmd, value, payload)
        elif cmd == 28:
            _strike(room, seat, value, data.text, time.time())
        elif cmd == 24:
            now = time.time()
            _advance_grab_duel(room, now)
            target_token, target = next(((t, p) for t, p in room['seats'].items() if p['Name'] == (data.text or '')), (None, None))
            if (room['phase'] != 5 or not _eligible(seat) or seat['role'] != 2
                    or room.get('malefic_night') != room.get('night_ends') or room.get('malefic_name') != seat['Name']
                    or not _eligible(target) or target['role'] != 1 or target.get('hidden')
                    or sum((seat['position'][i] - target['position'][i]) ** 2 for i in range(3)) > 2.0 ** 2
                    or room.get('grab_duel')):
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
        elif cmd == 20:
            candidates = room.get('candidates', ())
            if (room['phase'] != 9 or seat['Observer'] or seat.get('council_seat', -1) < 0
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
            seat['Ready'] = bool(value)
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
            now = time.monotonic()
            elapsed = min(2, max(0, now - seat['motion_at']))
            if (len(payload) not in (5, 6, 7, 8) or (len(payload) >= 6 and payload[5] not in (0, 1, 2)) or (len(payload) >= 7 and payload[6] not in (0, 1)) or any(not math.isfinite(n) for n in payload)
                    or (len(payload) == 8 and (not payload[7].is_integer() or abs(payload[7]) > 16777215))
                    or any(abs(n) > 10000 for n in payload[:3]) or not 0 <= payload[4] <= 7
                    or sum((payload[i] - seat['position'][i]) ** 2 for i in (0, 2)) > (7 * elapsed + .35) ** 2
                    or abs(payload[1] - seat['position'][1]) > 8 * elapsed + 1):
                error = 'Déplacement refusé.'
            else:
                seat['position'], seat['yaw'], seat['speed'], seat['motion_at'] = payload[:3], payload[3] % 360, payload[4], now
                # Opaque private inventory, never used to authorize a command or award currency.
                if data.checkpoint:
                    try:
                        saved = json.loads(data.checkpoint)
                    except (ValueError, RecursionError):
                        saved = None
                    if (isinstance(saved, dict) and type(saved.get('hp')) is int and 1 <= saved['hp'] <= 12
                            and type(saved.get('hits')) is int and 0 <= saved['hits'] <= seat.get('hit_total', 0)):
                        seat['checkpoint'] = data.checkpoint
                        seat['lethal_at'] = saved['hits'] + saved['hp']
                seat['step_surface'] = int(payload[5]) if len(payload) >= 6 else 0
                key = int(payload[7]) if len(payload) == 8 and payload[6] else 0
                busy = key and any(p is not seat and _eligible(p) and p.get('hide_key') == key
                                   for p in room['seats'].values())
                seat['denied_hide'], seat['hide_key'] = (key, 0) if busy else (0, key)
                seat['hidden'] = len(payload) >= 7 and payload[6] == 1 and not busy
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
            if (payload or route is None
                    or sum((seat['position'][i] - route['source'][i]) ** 2 for i in (0, 2)) > 16
                    or abs(seat['position'][1] - route['source'][1]) >= 5):
                error = 'Passage refusé.'
            else:
                point = _arrival(room, seat, route['target'])
                if point is None:
                    error = 'Passage occupé.'
                else:
                    seat.update(position=point, speed=0., motion_at=time.monotonic(), hide_key=0)
        else:
            error = 'Commande indisponible.'
        return _snapshot(code, room, seat, error, request=request)


@router.delete('/{code}')
def leave(code: str, authorization: str | None = Header(default=None)):
    with _lock:
        room, seat, token = _resolve(code, authorization)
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
