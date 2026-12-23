import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from mordeviel_api import meregrand_rooms as rooms


@pytest.fixture
def client():
    rooms._rooms.clear()
    rooms._attempts.clear()
    app = FastAPI()
    app.include_router(rooms.router)
    with TestClient(app) as c:
        yield c


def enter(c, observer=False):
    host = c.post('/api/meregrand/rooms', json={'nickname': 'Logan', 'hostPlays': not observer}).json()
    code = host['state']['Code']
    guest = c.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Rubine'}).json()
    return code, host, guest


def headers(seat):
    return {'Authorization': 'Bearer ' + seat['token']}


def command(c, code, seat, cmd, value=0, data=None):
    return c.post(f'/api/meregrand/rooms/{code}/command', headers=headers(seat), json={'command': cmd, 'value': value, 'data': data or []}).json()


@pytest.mark.parametrize('kind', range(4))
def test_oppo_trap_across_clients(client, kind):
    code, rubine, wolf = enter(client)
    rival = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Alpha'}).json()
    room = rooms._rooms[code]
    room.update(phase=4, day_ends=rooms.time.time()+60)
    for player in (rubine, wolf, rival):
        room['seats'][player['token']].update(role=1 if player is rubine else 2, position=[0., 0., 0.])
    at = [0., 0., .85]
    assert command(client, code, wolf, 29, kind, at)['Error']
    assert not command(client, code, rubine, 29, kind, at)['Error']
    assert command(client, code, rubine, 29, kind, at)['Error']
    trap, = command(client, code, wolf, 0)['Traps']
    assert trap['Kind'] == kind and not trap['Victim']
    assert command(client, code, wolf, 30, trap['Id'], at)['Error']
    room.update(phase=5, night_ends=rooms.time.time()+60)
    assert command(client, code, rubine, 30, trap['Id'], at)['Error']
    assert command(client, code, wolf, 30, trap['Id'], [0, 5, .85])['Error']
    assert command(client, code, wolf, 30, trap['Id'], [10, 0, .85])['Error']
    assert not command(client, code, wolf, 30, trap['Id'], at)['Error']
    assert command(client, code, rival, 30, trap['Id'], at)['Error']
    assert command(client, code, wolf, 30, trap['Id'], at)['Error']
    assert command(client, code, rubine, 0)['Traps'][0]['Victim'] == 'Rubine'
    room['night_ends'] = rooms.time.time()-1
    assert not command(client, code, rubine, 0)['Traps']


def test_oppo_remote_hits(client, monkeypatch):
    code, wolf, rubine = enter(client)
    room = rooms._rooms[code]
    w, r = room['seats'][wolf['token']], room['seats'][rubine['token']]
    w.update(role=2, position=[0., 0., 0.])
    r.update(role=1, position=[0., 0., 1.])
    now = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: now[0])
    room.update(phase=5, night_ends=now[0]+60)

    def hit(kind):
        response = client.post(f'/api/meregrand/rooms/{code}/command', headers=headers(wolf),
                               json={'command': 28, 'value': kind, 'text': r['Name']})
        assert response.status_code == 200
        return next(a for a in command(client, code, rubine, 0)['Actors'] if a['Name'] == r['Name'])['HitTotal']

    assert hit(1) == hit(1) == 2
    now[0] += 2
    w['yaw'] = 180
    assert hit(2) == 2
    now[0] += 2
    w['yaw'] = 0
    assert hit(2) == 4
    now[0] += 2
    assert hit(3) == 4
    room.update(malefic_name=w['Name'], malefic_night=room['night_ends'])
    assert hit(3) == 8
    now[0] += 2
    assert hit(3) == 8
    r['hidden'] = True
    assert hit(1) == 8


@pytest.mark.parametrize('victim, winner', [(0, 2), (1, 1)])
def test_combat_verdict_is_immediate_and_unique(client, monkeypatch, victim, winner):
    code, rubine, wolf = enter(client)
    room = rooms._rooms[code]
    clock = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    room.update(phase=5, night_ends=clock[0]+90)
    r, w = room['seats'].values()
    r.update(role=1, position=[0., 0., 1.])
    w.update(role=2, position=[0., 0., 0.])
    if victim == 0:
        for i in range(3):
            clock[0] += 1
            for _ in range(2):
                client.post(
                    f'/api/meregrand/rooms/{code}/command', headers=headers(wolf),
                    json={'command': 28, 'value': 1, 'text': r['Name']}).raise_for_status()
            seen = command(client, code, rubine, 0)
            assert seen['Actors'][0]['HitTotal'] == 2*(i+1)
            assert seen['Impacts'][-1]['Total'] == 2*(i+1)
    dead = (rubine, wolf)[victim]
    ended = command(client, code, dead, 18, -1)
    assert ended['Phase'] == 11 and ended['Winner'] == winner and ended['Eliminated']
    assert command(client, code, dead, 18, -1)['Error']
    for client_seat in (wolf, rubine):
        state = command(client, code, client_seat, 0)
        assert state['Winner'] == winner and len(state['Actors']) == 1
        assert [s['Role'] for s in state['Seats']] == [1, 2]
        if victim == 0:
            assert state['Impacts'][-1]['Total'] == 6
    assert sum(e['title']=='Fin de partie' for e in room['event_log']) == 1


def test_oppo_reservations(client):
    code, first, second = enter(client)
    room = rooms._rooms[code]
    room.update(phase=4, day_ends=rooms.time.time()+60)
    for p in room['seats'].values():
        p.update(role=1, position=[0., 0., 0.])
    def hide(player, key):
        return command(client, code, player, 11, data=[0, 0, 0, 0, 0, 0, int(bool(key)), key])
    assert not hide(first, 42)['Error']
    assert next(a for a in hide(second, 42)['Actors'] if a['Name']=='Rubine')['DeniedHide'] == 42
    hide(first, 0)
    assert next(a for a in hide(second, 42)['Actors'] if a['Name']=='Rubine')['Hidden']
    point = rooms._arrival(room, room['seats'][second['token']], [0., 0., 0.])
    assert rooms.math.dist(point, [0., 0., 0.]) >= .85
    room.update(phase=2, starts=[0., 0., 0.] * 3)
    for seat in room['seats'].values():
        seat.update(HasStart=True, start=0)
    rooms._try_load(room)
    assert rooms.math.dist(*(p['position'] for p in room['seats'].values())) >= .85


def test_oppo_portrait():
    from io import BytesIO
    from PIL import Image
    raw = BytesIO()
    Image.new('RGB', (8, 8)).save(raw, 'WEBP')
    assert rooms._unity_portrait(raw).body.startswith(b'\x89PNG')


def test_malefic_grab_duel_is_timed_server_side_and_counts_each_player(client, monkeypatch):
    code, wolf, rubine = enter(client)
    room = rooms._rooms[code]
    wolf_seat, rubine_seat = room['seats'][wolf['token']], room['seats'][rubine['token']]
    wolf_seat.update(role=2, position=[0., 0., 0.])
    rubine_seat.update(role=1, position=[0., 0., 1.])
    now = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: now[0])
    room.update(phase=5, night_ends=now[0]+60, malefic_night=now[0]+60, malefic_name=wolf_seat['Name'])
    url = f'/api/meregrand/rooms/{code}/command'
    def send(player, cmd, value=0, data=None, text=None):
        return client.post(url, headers=headers(player), json={'command': cmd, 'value': value, 'data': data or [], 'text': text}).json()
    assert send(rubine, 24, text=wolf_seat['Name'])['Error']
    started = send(wolf, 24, text=rubine_seat['Name'])
    duel = started['GrabDuel']
    assert not started['Error'] and duel['Wolf'] == wolf_seat['Name'] and duel['Rubine'] == rubine_seat['Name']
    assert duel['StartAt'] == now[0]+4 and duel['EndAt'] == now[0]+7
    assert send(wolf, 25, 1, [duel['Id']])['Error']
    now[0] += 4
    assert not send(wolf, 25, 1, [duel['Id']])['Error']
    assert send(wolf, 25, 1, [duel['Id']])['Error']
    assert not send(rubine, 25, 1, [duel['Id']])['Error']
    assert not send(wolf, 25, 2, [duel['Id']])['Error']
    assert send(rubine, 25, 2, [duel['Id']+1])['Error']
    now[0] += 3
    outcome = send(rubine, 25, 2, [duel['Id']])
    assert outcome['Error'] and outcome['GrabDuel']['Result'] == 1
    assert outcome['GrabDuel']['WolfPresses'] == 2 and outcome['GrabDuel']['RubinePresses'] == 1
    assert send(wolf, 26, duel['Id'], [1., 0., 1.])['Error']
    assert send(rubine, 26, duel['Id'], [100., 0., 1.])['Error']
    landed = send(rubine, 26, duel['Id'], [1., 0., 1.])
    assert not landed['Error'] and rubine_seat['position'] == [1., 0., 1.]
    assert send(rubine, 26, duel['Id'], [1., 0., 1.])['Error']


def test_malefic_grab_duel_requires_range_and_cancels_after_disconnect(client, monkeypatch):
    code, wolf, rubine = enter(client)
    room = rooms._rooms[code]
    wolf_seat, rubine_seat = room['seats'][wolf['token']], room['seats'][rubine['token']]
    wolf_seat.update(role=2, position=[0., 0., 0.])
    rubine_seat.update(role=1, position=[0., 0., 5.])
    now = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: now[0])
    room.update(phase=5, night_ends=now[0]+60, malefic_night=now[0]+60, malefic_name=wolf_seat['Name'])
    url = f'/api/meregrand/rooms/{code}/command'
    def start():
        return client.post(url, headers=headers(wolf), json={'command': 24, 'text': rubine_seat['Name']}).json()
    assert start()['Error']
    rubine_seat['position'] = [0., 0., 1.]
    assert not start()['Error']
    del room['seats'][rubine['token']]
    assert command(client, code, wolf, 0)['GrabDuel']['Result'] == 4


def test_malefic_grab_duel_rubine_wins(client, monkeypatch):
    code, wolf, rubine = enter(client)
    room = rooms._rooms[code]
    w, r = room['seats'][wolf['token']], room['seats'][rubine['token']]
    w.update(role=2, position=[0., 0., 0.]); r.update(role=1, position=[0., 0., 1.])
    now = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: now[0])
    room.update(phase=5, night_ends=now[0]+60, malefic_night=now[0]+60, malefic_name=w['Name'])
    endpoint = f'/api/meregrand/rooms/{code}/command'
    started = client.post(endpoint, headers=headers(wolf), json={'command': 24, 'text': r['Name']}).json()
    duel_id = started['GrabDuel']['Id']
    now[0] += 4
    assert not command(client, code, rubine, 25, 1, [duel_id])['Error']
    assert not command(client, code, rubine, 25, 2, [duel_id])['Error']
    assert not command(client, code, wolf, 25, 1, [duel_id])['Error']
    now[0] += 3
    assert command(client, code, wolf, 0)['GrabDuel']['Result'] == 2
    assert command(client, code, rubine, 0)['GrabDuel']['Result'] == 2


def test_host_sets_furniture_resistance_before_launch(client):
    code, host, guest = enter(client)
    assert host['state']['FurnitureResistance'] == guest['state']['FurnitureResistance'] == 2
    assert command(client, code, guest, 21, 1)['Error']
    assert command(client, code, host, 21, 4)['Error']
    command(client, code, guest, 1, 1)
    assert command(client, code, host, 21, 1)['FurnitureResistance'] == 1
    assert command(client, code, host, 21, 3)['FurnitureResistance'] == 3
    guest_state = command(client, code, guest, 0)
    assert guest_state['FurnitureResistance'] == 3 and not guest_state['Ready']
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    started = command(client, code, host, 3)
    assert not started['Error'] and started['OwnRole'] in (1, 2)
    rejected = command(client, code, host, 21, 2)
    assert rejected['Error'] and rejected['FurnitureResistance'] == 3


def test_lobby_chat_uses_authenticated_author_and_stays_in_waiting_room(client):
    code, host, guest = enter(client)
    endpoint = f'/api/meregrand/rooms/{code}'

    def write(seat, text):
        return client.post(endpoint + '/command', headers=headers(seat),
                           json={'command': 17, 'text': text, 'Author': 'Imposteur'})

    assert write(guest, ' ').json()['Error']
    assert write(guest, 'é' * 121).json()['Error']
    assert not write(guest, 'On se retrouve dans la clairière !').json()['Error']
    assert write(guest, 'Trop vite').json()['Error']
    assert client.get(endpoint, headers=headers(host)).json()['Chat'] == [
        {'Id': 1, 'Author': 'Rubine', 'Text': 'On se retrouve dans la clairière !'}]
    other_code, _other_host, other_guest = enter(client)
    assert client.get(endpoint, headers=headers(other_guest)).status_code == 403
    assert client.get(f'/api/meregrand/rooms/{other_code}', headers=headers(other_guest)).json()['Chat'] == []
    assert client.post(endpoint + '/command', json={'command': 17, 'text': 'Sans jeton'}).status_code == 403
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    assert command(client, code, host, 3)['Chat'] == []
    assert write(guest, 'Salon déjà lancé').json()['Error']


def test_match_chat_filters_night_rooms_and_allows_read_only_ghosts(client, monkeypatch):
    code, rubine, wolf = enter(client)
    survivor = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Survivante'}).json()
    rooms._rooms[code]['seats'][survivor['token']]['role'] = 1
    endpoint = f'/api/meregrand/rooms/{code}'
    room = rooms._rooms[code]
    room['seats'][rubine['token']]['role'] = 1
    room['seats'][wolf['token']]['role'] = 2
    clock = [rooms.time.monotonic()]
    monkeypatch.setattr(rooms.time, 'monotonic', lambda: clock[0])

    def send(seat, channel, text):
        return client.post(endpoint + '/command', headers=headers(seat),
                           json={'command': 17, 'value': channel, 'text': text}).json()

    room.update(phase=4, day_ends=rooms.time.time()+60)
    assert not send(wolf, 2, 'Bonjour à tous')['Error']
    assert client.get(endpoint, headers=headers(rubine)).json()['Chat'][0]['Text'] == 'Bonjour à tous'
    room.update(phase=5, night_ends=rooms.time.time()+60)
    clock[0] += 2
    assert send(rubine, 2, 'Brouillon de jour')['Error']
    assert send(rubine, 4, 'Mauvais camp')['Error']
    assert not send(rubine, 3, 'Message Rubines')['Error']
    assert not send(wolf, 4, 'Message Loups')['Error']
    state = client.get(endpoint, headers=headers(rubine)).json()
    assert [m['Text'] for m in state['Chat']] == ['Message Rubines'] and state['ChatAlternate'] == []
    state = command(client, code, rubine, 18)
    assert state['ChatReadOnly'] and [m['Text'] for m in state['ChatAlternate']] == ['Message Loups']
    assert send(rubine, 3, 'Message fantôme')['Error']


@pytest.mark.parametrize("verdict", ["none", "wolf", "rubine"])
def test_council_gathers_at_well_and_resolves_strict_majority(client, monkeypatch, verdict):
    code, rubine, wolf = enter(client)
    endpoint = f'/api/meregrand/rooms/{code}'
    extra, ghost = [client.post(endpoint + '/join', json={'nickname': name}).json()
                    for name in ('Aveline', 'Fantôme')]
    players = [rubine, wolf, extra]
    room = rooms._rooms[code]
    for player, role in zip(players + [ghost], [1, 2, 1, 1]):
        room['seats'][player['token']]['role'] = role
    clock = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    room.update(phase=5, night_ends=clock[0]+1)

    def poll(player=rubine):
        return client.get(endpoint, headers=headers(player)).json()

    assert command(client, code, ghost, 18)['Eliminated']
    clock[0] += 1
    dawn = poll(wolf)
    assert dawn['Phase'] == 6 and all(actor['Form'] == 0 for actor in dawn['Actors'])
    assert command(client, code, rubine, 19)['Error']
    clock[0] += 5
    assert poll()['Phase'] == 7 and command(client, code, ghost, 19)['Error']
    assert command(client, code, rubine, 19)['CouncilSeat'] == 0
    assert command(client, code, wolf, 19)['CouncilSeat'] == 1
    clock[0] += 25
    debate = poll(extra)
    assert debate['Phase'] == 8 and debate['CouncilSeat'] == 2
    assert debate['CouncilEndsAt'] - clock[0] == 90
    assert len(rooms._council_places) == 20
    coords = [(actor['X'], actor['Y'], actor['Z']) for actor in debate['Actors']]
    assert len(set(coords)) == 3 and all(260 < z < 286 for _, _, z in coords)
    assert poll(ghost)['ChatReadOnly']
    assert command(client, code, rubine, 20, 1)['Error']
    assert command(client, code, ghost, 35, 1)['Error']
    assert command(client, code, wolf, 35, 0)['Error']
    first = command(client, code, rubine, 35, 1)
    assert first['Continued'] and first['CouncilDone'] == 1 and first['CouncilTotal'] == 3
    assert command(client, code, rubine, 35, 1)['Error']
    assert command(client, code, wolf, 35, 1)['Phase'] == 8
    if verdict == 'none':
        clock[0] += 90
    elif verdict == 'wolf':
        assert command(client, code, extra, 35, 1)['Phase'] == 9
    else:
        room['seats'][extra['token']]['seen'] -= 6
    ballot = poll()
    assert ballot['Phase'] == 9 and len(ballot['Candidates']) == 3
    assert command(client, code, ghost, 20, 1)['Error']
    target = 1 if verdict == 'wolf' else 0
    assert command(client, code, ghost, 17, 2)['Error']
    assert command(client, code, rubine, 20, target)['OwnVote'] == target
    assert command(client, code, rubine, 20, -1)['Error']
    assert poll(extra)['OwnVote'] == -2
    blank = command(client, code, wolf, 20, -1)
    assert blank['OwnVote'] == -1 and blank['CouncilDone'] == 2
    if verdict != 'none':
        assert command(client, code, extra, 20, target)['OwnVote'] == target
        assert poll()['Phase'] == 10
    else:
        clock[0] += room['council']
    result = poll()
    if verdict == 'none':
        assert result['Phase'] == 4 and len(result['Actors']) == 3
    else:
        assert result['Phase'] == 10 and result['Condemned'] == ballot['Candidates'][target]
        assert result['CondemnedWolf'] == (verdict == 'wolf')
        assert poll(players[target])['Eliminated']
        assert result['CouncilEndsAt'] - clock[0] == 42
        clock[0] += rooms.COUNCIL_VERDICT_SECONDS
        end = poll()
        assert end['Phase'] == (11 if verdict == 'wolf' else 4)
        assert end['Winner'] == (1 if verdict == 'wolf' else 0)
    if verdict != 'wolf':
        assert poll()['DayEndsAt'] - clock[0] == room['day']


def test_rubine_alert_filters_role_range_and_cooldown(client, monkeypatch):
    code, sender, nearby = enter(client)
    others = [client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': name}).json()
              for name in ('Lointaine', 'Loup')]
    receiver, wolf = others
    room = rooms._rooms[code]
    now = rooms.time.time()
    clock = [now]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    room.update(phase=4, day_ends=now + 120)
    for name, role, distance in [('Logan', 1, 0), ('Rubine', 1, 50),
                                 ('Lointaine', 1, 50.1), ('Loup', 2, 1)]:
        player = next(p for p in room['seats'].values() if p['Name'] == name)
        player.update(role=role, position=[distance, 0., 0.])

    def received(seat):
        state = client.get(f'/api/meregrand/rooms/{code}', headers=headers(seat)).json()
        return next(actor for actor in state['Actors'] if actor['Name'] == 'Logan')

    assert not command(client, code, sender, 14)['Error']
    assert received(nearby)['AlertAt'] == now
    assert 'AlertAt' not in received(receiver)
    assert 'AlertAt' not in received(wolf)
    assert command(client, code, wolf, 14)['Error']
    clock[0] += 14
    assert 'AlertAt' not in received(nearby)
    assert command(client, code, sender, 14)['Error']
    clock[0] += 1
    assert not command(client, code, sender, 14)['Error']
    assert received(nearby)['AlertAt'] == now + 15


def test_launch_requires_readiness_and_returns_only_own_role(client):
    code, host, guest = enter(client)
    assert command(client, code, host, 3)['Phase'] == 0
    command(client, code, host, 1, 1)
    assert command(client, code, host, 3)['Error']
    command(client, code, guest, 1, 1)
    a = command(client, code, host, 3)
    response = client.get(f'/api/meregrand/rooms/{code}', headers=headers(guest))
    assert response.headers['cache-control'] == 'no-store'
    b = response.json()
    assert a['Phase'] == b['Phase'] == 2
    assert sorted([a['OwnRole'], b['OwnRole']]) == [1, 2]
    assert all(set(p) == {'Name', 'IsHost', 'Observer', 'Ready', 'HasStart'} for p in a['Seats'])
    assert 'token' not in json.dumps(a) and guest['token'] not in json.dumps(a)
    assert command(client, code, host, 3)['Error']  # cannot reroll identities


def test_host_only_settings_bounds_and_new_confirmation(client):
    code, host, guest = enter(client)
    assert (host['state']['DaySeconds'], host['state']['NightSeconds']) == (300, 210)
    assert guest['state']['NightSeconds'] == 210
    assert command(client, code, guest, 6, 600)['Error']
    assert command(client, code, guest, 7, 180)['Error']
    assert command(client, code, host, 6, 0)['Error']
    command(client, code, guest, 1, 1)
    changed = command(client, code, host, 6, 600)
    assert changed['DaySeconds'] == 600 and changed['NightSeconds'] == 210 and changed['CouncilSeconds'] == 120
    assert not any(p['Ready'] for p in changed['Seats'])
    assert command(client, code, host, 7, 180)['NightSeconds'] == 180
    assert command(client, code, guest, 3)['Phase'] == 0
    command(client, code, host, 2, 2)
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    assert command(client, code, host, 3)['Error']  # must retain one village player


def test_join_validation_and_private_sessions(client):
    code, _host, _guest = enter(client)
    assert client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'rubine'}).status_code == 409
    assert client.get(f'/api/meregrand/rooms/{code}').status_code == 403
    assert client.get(f'/api/meregrand/rooms/{code}', headers={'Authorization': 'Bearer fake'}).status_code == 403
    assert client.post('/api/meregrand/rooms/invalid/join', json={'nickname': 'Autre'}).status_code == 404


def test_departure_invalidates_roles_and_host_closes_room(client):
    code, host, guest = enter(client)
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    command(client, code, host, 3)
    assert client.delete(f'/api/meregrand/rooms/{code}', headers=headers(guest)).status_code == 200
    state = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert state['Phase'] == 0 and state['OwnRole'] == 0 and not state['Ready']
    client.delete(f'/api/meregrand/rooms/{code}', headers=headers(host))
    assert client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).status_code == 403


def test_expired_guest_and_observer_host(client):
    code, host, guest = enter(client, observer=True)
    assert host['state']['Observer'] and host['state']['OwnRole'] == 0
    assert command(client, code, host, 1, 1)['Error']
    third = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Loup'}).json()
    command(client, code, guest, 1, 1)
    command(client, code, third, 1, 1)
    assert command(client, code, host, 3)['Phase'] == 2
    rooms._rooms[code]['seats'][guest['token']]['seen'] -= 21
    state = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert state['Phase'] == 0 and len(state['Seats']) == 2


def test_rate_limit(client):
    for _ in range(20):
        assert client.post('/api/meregrand/rooms/invalid/join', json={'nickname': 'Rubine'}).status_code == 404
    assert client.post('/api/meregrand/rooms/invalid/join', json={'nickname': 'Rubine'}).status_code == 429


def test_departure_selection_after_roles_is_private_and_does_not_reroll(client):
    code, host, guest = enter(client)
    assert command(client, code, host, 4, 0)['Error']
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    launched = command(client, code, host, 3)
    role = launched['OwnRole']
    assert command(client, code, host, 4, -1)['Error']
    assert command(client, code, host, 4, 3)['Error']
    state = command(client, code, host, 4, 2)
    assert not state['Error'] and state['OwnStart'] == 2 and state['OwnRole'] == role
    other = command(client, code, guest, 4, 2)
    assert other['OwnStart'] == 2 and all(p['HasStart'] for p in other['Seats'])
    assert all('start' not in p and 'role' not in p for p in other['Seats'])
    assert command(client, code, host, 4, 0)['OwnStart'] == 0
    client.delete(f'/api/meregrand/rooms/{code}', headers=headers(guest))
    reset = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert reset['OwnStart'] == -1 and not reset['Seats'][0]['HasStart']


def test_observer_cannot_choose_departure(client):
    code, host, guest = enter(client, observer=True)
    third = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Troisieme'}).json()
    command(client, code, guest, 1, 1)
    command(client, code, third, 1, 1)
    command(client, code, host, 3)
    assert command(client, code, host, 4, 0)['Error']


def test_motion_crosses_both_ways_under_irregular_delivery(client, monkeypatch):
    from types import SimpleNamespace

    code, rubine, wolf = enter(client)
    room = rooms._rooms[code]
    room.update(phase=5, night_ends=rooms.time.time() + 90)
    tm = rooms.time
    clock = [tm.monotonic()]
    monkeypatch.setattr(rooms, 'time', SimpleNamespace(monotonic=lambda: clock[0], time=tm.time))
    start = clock[0]
    for who, role in ((rubine, 1), (wolf, 2)):
        room['seats'][who['token']].update(role=role, motion_at=start, position=[0., 0., 0.])
    last = [start, start]
    for i, delay in enumerate([.067, .055, .092, .155, .24, .071] * 5):
        clock[0] += delay
        t = clock[0] - start
        for index, (who, other) in enumerate(((rubine, wolf), (wolf, rubine))):
            if index == 1 and i in (7, 8):
                continue
            x = t * (5 if index == 0 else -6)
            move = command(client, code, who, 11, data=[x, 0., 0., 359 if i % 2 else 1, 5+index])
            assert not move['Error']
            remote = client.get(f'/api/meregrand/rooms/{code}', headers=headers(other)).json()['Actors'][index]
            assert remote['X'] == x and remote['Form'] == index
            assert remote['MotionAt'] == move['Actors'][index]['MotionAt'] > last[index]
            last[index] = remote['MotionAt']
    assert command(client, code, wolf, 11, data=[900., 0., 0., 0., 6.])['Error']
    final = client.get(f'/api/meregrand/rooms/{code}', headers=headers(rubine)).json()['Actors'][1]
    assert final['MotionAt'] == last[1] and final['X'] == -6*t


def test_first_day_waits_for_every_loaded_player_and_shares_clock(client):
    code, host, guest = enter(client)
    command(client, code, host, 6, 60)
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    launched = command(client, code, host, 3)
    role = launched['OwnRole']
    starts = [10., 0., 20., 30., 0., 40., 50., 0., 60.]
    assert command(client, code, guest, 9, data=starts)['Error']
    assert command(client, code, host, 9, data=[0.])['Error']
    assert not command(client, code, host, 9, data=starts)['Error']
    command(client, code, host, 4, 0)
    assert command(client, code, host, 10)['Error']
    assert command(client, code, guest, 4, 2)['Phase'] == 3
    assert command(client, code, host, 10)['Phase'] == 3
    assert command(client, code, host, 11, data=[10., 0., 20., 0., 0.])['Error']
    begin = command(client, code, guest, 10)
    assert begin['Phase'] == 4 and 59 < begin['DayEndsAt'] - begin['ServerTime'] <= 60
    own = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert own['DayEndsAt'] == begin['DayEndsAt'] and own['OwnRole'] == role
    assert own['OwnName'] == 'Logan' and len(own['Actors']) == 2
    assert all('role' not in actor and 'Role' not in actor for actor in own['Actors'])
    assert own['Actors'][0]['X'] == 10 and own['Actors'][1]['Z'] == 60
    assert command(client, code, host, 4, 1)['Error']
    assert command(client, code, host, 11, data=[1000., 0., 1000., 0., 1.])['Error']
    moved = command(client, code, host, 11, data=[10.1, 0., 20., 45., 1.])
    assert not moved['Error'] and moved['Actors'][0]['X'] == 10.1
    observed = client.get(f'/api/meregrand/rooms/{code}', headers=headers(guest)).json()
    assert observed['Actors'][0]['X'] == 10.1 and observed['Actors'][1]['X'] == 50
    stamp = observed['Actors'][0]['MotionAt']
    assert stamp == moved['Actors'][0]['MotionAt'] > own['Actors'][0]['MotionAt']
    rejected = command(client, code, host, 11, data=[999., 0., 888., 0., 1.])
    assert rejected['Error'] and rejected['Actors'][0]['MotionAt'] == stamp
    assert rejected['Actors'][0]['X'] == 10.1
    assert command(client, code, host, 10)['Error']
    assert command(client, code, host, 9, data=starts)['Error']


def account_session(client, tmp_path, nickname='CompteOfficiel'):
    import hashlib
    import time
    from mordeviel_api import community
    db = community.Store(tmp_path / 'accounts.sqlite3')
    client.app.state.community = db
    token = 'account-session-for-test'
    with db.db() as c:
        c.execute('INSERT INTO users(nickname,name_key,salt,password) VALUES(?,?,?,?)', (nickname, nickname.casefold(), 'unused', 'unused'))
        uid = c.execute('SELECT id FROM users WHERE nickname=?', (nickname,)).fetchone()['id']
        c.execute('INSERT INTO sessions VALUES(?,?,?)', (hashlib.sha256(token.encode()).hexdigest(), uid, time.time() + 60))
    return db, {'Authorization': 'Bearer ' + token}


def test_account_gate_rejects_guests_and_uses_database_nickname(client, tmp_path, monkeypatch):
    db, auth = account_session(client, tmp_path)
    monkeypatch.setenv('MORDEVIEL_MEREGRAND_REQUIRE_ACCOUNT', '1')
    assert client.get('/api/meregrand/rooms/access').status_code == 401
    assert client.post('/api/meregrand/rooms', json={'nickname': 'FauxCompte'}).status_code == 401
    access = client.get('/api/meregrand/rooms/access', headers=auth).json()
    assert access == {'AccountRequired': True, 'Authenticated': True, 'Nickname': 'CompteOfficiel'}
    room = client.post('/api/meregrand/rooms', headers=auth, json={'nickname': 'PseudoUsurpe'}).json()
    assert room['state']['OwnName'] == 'CompteOfficiel'
    assert all(p['Name'] == 'CompteOfficiel' for p in room['state']['Seats'])
    code = room['state']['Code']
    assert client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Autre'}).status_code == 401
    assert client.post(f'/api/meregrand/rooms/{code}/join', headers=auth, json={}).status_code == 409
    assert 'account-session-for-test' not in json.dumps(room)


def test_account_ticket_is_short_lived_room_scoped_and_single_use(client, tmp_path):
    import hashlib
    import time
    db, auth = account_session(client, tmp_path)
    def ticket():
        return client.post('/api/meregrand/rooms/access/ticket', headers=auth, json={'code': '123456'}).json()['Ticket']
    first = ticket()
    assert client.post('/api/meregrand/rooms/access/verify', json={'code': '654321', 'ticket': first}).status_code == 401
    second = ticket()
    verified = client.post('/api/meregrand/rooms/access/verify', json={'code': '123456', 'ticket': second})
    with db.db() as c:
        uid = c.execute('SELECT id FROM users WHERE nickname=?', ('CompteOfficiel',)).fetchone()['id']
    assert verified.json() == {'Nickname': 'CompteOfficiel', 'AccountId': uid}
    assert client.post('/api/meregrand/rooms/access/verify', json={'code': '123456', 'ticket': second}).status_code == 401
    expired = ticket()
    key = hashlib.sha256(expired.encode()).hexdigest()
    uid, _, code = rooms._tickets[key]
    rooms._tickets[key] = uid, time.monotonic() - 1, code
    assert client.post('/api/meregrand/rooms/access/verify', json={'code': '123456', 'ticket': expired}).status_code == 401
    banned = ticket()
    with db.db() as c:
        c.execute('UPDATE users SET banned=1')
    assert client.post('/api/meregrand/rooms/access/verify', json={'code': '123456', 'ticket': banned}).status_code == 403


def test_invalid_account_never_falls_back_to_guest_even_in_free_mode(client, tmp_path):
    db, auth = account_session(client, tmp_path)
    assert client.get('/api/meregrand/rooms/access').json()['Authenticated'] is False
    assert client.get('/api/meregrand/rooms/access', headers={'Authorization': 'Bearer invalid'}).status_code == 401
    with db.db() as c:
        c.execute('DELETE FROM sessions')
    assert client.post('/api/meregrand/rooms', headers=auth, json={'nickname': 'GuestFallback'}).status_code == 401


def test_night_uses_one_server_deadline_and_reveals_only_current_forms(client, monkeypatch):
    import time
    now = time.time()
    clock = [now]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    code, host, guest = enter(client)
    command(client, code, host, 6, 40)
    command(client, code, host, 7, 20)
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    command(client, code, host, 3)
    command(client, code, host, 9, data=[10., 0., 20., 30., 0., 40., 50., 0., 60.])
    command(client, code, host, 4, 0)
    command(client, code, guest, 4, 1)
    command(client, code, host, 10)
    day = command(client, code, guest, 10)
    end = day['DayEndsAt']
    before = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    roles = {before['OwnName']: before['OwnRole'], day['OwnName']: day['OwnRole']}
    assert all(p['Form'] == 0 for p in day['Actors'])
    clock[0] = end - 30
    warning = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert warning['Phase'] == 4 and warning['DayEndsAt'] - warning['ServerTime'] == 30
    assert all(p['Form'] == 0 for p in warning['Actors'])
    assert warning['RoomNotice'] == ''  # warning is private UI, never a room announcement
    clock[0] = end
    a = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    b = client.get(f'/api/meregrand/rooms/{code}', headers=headers(guest)).json()
    assert a['Phase'] == b['Phase'] == 5
    assert a['NightEndsAt'] == b['NightEndsAt'] == end + 20
    assert a['OwnRole'] == roles[a['OwnName']] and b['OwnRole'] == roles[b['OwnName']]
    assert all(p['Form'] == (1 if roles[p['Name']] == 2 else 0) for p in a['Actors'])
    moved = command(client, code, host, 11, data=[10.1, 0., 20., 30., 1.])
    assert not moved['Error'] and moved['Phase'] == 5
    clock[0] = end + 5
    again = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert again['NightEndsAt'] == end + 20
    assert command(client, code, host, 10)['Error']  # cannot restart the round clock
    clock[0] = end + 20
    morning = client.get(f'/api/meregrand/rooms/{code}', headers=headers(host)).json()
    assert morning['Phase'] == 6
    assert morning['CouncilEndsAt'] == end + 25
    assert all(actor['Form'] == 0 for actor in morning['Actors'])


def test_lantern_state_is_shared_until_daytime_repair(client):
    code, wolf, rubine = enter(client)
    room = rooms._rooms[code]
    next(p for p in room['seats'].values() if p['Name'] == 'Logan')['role'] = 2
    next(p for p in room['seats'].values() if p['Name'] == 'Rubine')['role'] = 1
    now = rooms.time.time()
    room.update(phase=5, night_ends=now + 60)
    assert command(client, code, rubine, 15, 4)['Error']
    assert command(client, code, wolf, 15, 44)['Error']
    assert command(client, code, wolf, 15, 4)['BrokenLanterns'] == 16
    assert command(client, code, rubine, 0)['BrokenLanterns'] == 16
    assert command(client, code, rubine, 16, 4)['Error']
    room.update(phase=4, day_ends=now + 60)
    assert command(client, code, rubine, 16, 4)['BrokenLanterns'] == 0
    assert command(client, code, wolf, 0)['BrokenLanterns'] == 0


def test_house_passages_require_the_real_source_and_never_accept_client_coordinates(client):
    import json
    from pathlib import Path
    routes = json.loads(Path(rooms.__file__).with_name('meregrand_house_routes.json').read_text())['routes']
    entrance = next(r for r in routes if r['level'] == 0 and r['source'][0] < 300)
    code, host, guest = enter(client)
    command(client, code, host, 1, 1)
    command(client, code, guest, 1, 1)
    command(client, code, host, 3)
    command(client, code, host, 9, data=entrance['source'] + [10., 0., 20., 30., 0., 40.])
    command(client, code, host, 4, 0)
    command(client, code, guest, 4, 1)
    command(client, code, host, 10)
    command(client, code, guest, 10)
    assert command(client, code, guest, 12, entrance['id'])['Error'] == 'Passage refusé.'
    assert command(client, code, host, 12, entrance['id'], data=[0, 0, 0])['Error'] == 'Passage refusé.'
    arrived = command(client, code, host, 12, entrance['id'])
    assert not arrived['Error']
    actor = next(a for a in arrived['Actors'] if a['Name'] == arrived['OwnName'])
    assert [actor[k] for k in ('X', 'Y', 'Z')] == entrance['target']
    assert command(client, code, host, 12, entrance['id'])['Error'] == 'Passage refusé.'
    assert command(client, code, host, 12, 9999)['Error'] == 'Passage refusé.'


def test_red_moon_and_pack_howl_are_scoped_to_the_match(client, monkeypatch):
    code, rubine, wolf = enter(client)
    other_code, other_host, _ = enter(client)
    room = rooms._rooms[code]
    clock = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    room.update(phase=5, night_ends=clock[0] + 65)
    room['seats'][rubine['token']]['role'] = 1
    room['seats'][wolf['token']].update(role=2, position=[2., 0., 4.], motion_at=rooms.time.monotonic())

    assert command(client, code, wolf, 22)['Error']
    assert not command(client, code, wolf, 13)['Error']
    assert command(client, code, rubine, 0)['RedMoonAuthor'] == 'Rubine'
    assert command(client, code, rubine, 22)['Error']
    movement = command(client, code, wolf, 11, data=[2., 0., 4., 90., 1., 2])
    assert next(actor for actor in movement['Actors'] if actor['Name'] == 'Rubine')['StepSurface'] == 2

    sent = command(client, code, wolf, 22)
    received = command(client, code, rubine, 0)
    assert not sent['Error']
    assert received['PackHowlAuthor'] == 'Rubine'
    assert received['PackHowlAt'] == sent['PackHowlAt']
    assert [received[key] for key in ('PackHowlX', 'PackHowlY', 'PackHowlZ')] == [2., 0., 4.]
    assert not command(client, other_code, other_host, 0)['PackHowlAuthor']
    assert command(client, code, wolf, 22)['Error']
    clock[0] += 30
    assert not command(client, code, wolf, 22)['Error']
    room.update(phase=4, day_ends=clock[0] + 300)
    daylight = command(client, code, rubine, 0)
    assert not daylight['RedMoonAuthor'] and not daylight['PackHowlAuthor']


def test_quick_messages_cross_camps_only_within_five_metres(client, monkeypatch):
    code, rubine, wolf = enter(client)
    distant = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Ailleurs'}).json()
    room = rooms._rooms[code]
    clock = [rooms.time.time()]
    monkeypatch.setattr(rooms.time, 'time', lambda: clock[0])
    room.update(phase=5, night_ends=clock[0] + 120)
    room['seats'][rubine['token']].update(role=1, position=[0., 0., 5.])
    room['seats'][wolf['token']].update(role=2, position=[0., 0., 0.])
    room['seats'][distant['token']].update(role=1, position=[0., 0., 5.01])

    def sender(state):
        return next(actor for actor in state['Actors'] if actor['Name'] == 'Rubine')

    assert command(client, code, wolf, 23, 6)['Error']
    assert sender(command(client, code, wolf, 23, 5))['QuickIndex'] == 12
    assert sender(command(client, code, rubine, 0))['QuickIndex'] == 12
    assert 'QuickAt' not in sender(command(client, code, distant, 0))
    assert command(client, code, wolf, 23, 2)['Error']
    clock[0] += 3
    assert 'QuickAt' not in sender(command(client, code, rubine, 0))
    room.update(phase=4, day_ends=clock[0] + 120)
    assert sender(command(client, code, wolf, 23, 6))['QuickIndex'] == 6


def test_restore_account_rotates_session_and_keeps_seat(client, monkeypatch):
    code, host, guest = enter(client)
    room = rooms._rooms[code]
    p = room['seats'][host['token']]
    room.update(phase=5, night_ends=rooms.time.time() + 80)
    p.update(account_id=31, role=1, position=[2., 3., 4.], seen=rooms.time.monotonic()-60, speed=3.)
    base = '/api/meregrand/rooms/'
    url = base + code
    state = client.get(url, headers=headers(guest)).json()
    assert state['Actors'][0]['Offline'] and state['Actors'][0]['Speed'] == 0
    monkeypatch.setattr(rooms, '_account', lambda *_: {'id': 42})
    assert client.get(base+'access/resume').json()['Code'] == ''
    assert client.post(url+'/resume', json={'match': room['match_id']}).status_code == 403
    monkeypatch.setattr(rooms, '_account', lambda *_: {'id': 31})
    offer = client.get(base+'access/resume').json()
    assert offer['Code'] == code and 0 < offer['Seconds'] <= 60
    assert client.post(url+'/resume', json={'match': 'old'}).status_code == 410
    resumed = client.post(url+'/resume', json={'match': offer['MatchId']}).json()
    assert resumed['state']['Actors'][0]['Z'] == 4 and resumed['state']['OwnRole'] == 1
    assert client.delete(url, headers=headers(host)).status_code == 403
    assert client.get(url, headers=headers(resumed)).status_code == 200
    p['seen'] -= 121
    assert client.get(url, headers=headers(guest)).json()['IsHost']
    assert client.get(url, headers=headers(resumed)).status_code == 403


def test_resume_private_inventory_and_death_while_offline(client, monkeypatch):
    code, host, guest = enter(client)
    third = client.post(f'/api/meregrand/rooms/{code}/join', json={'nickname': 'Survivante'}).json()
    rooms._rooms[code]['seats'][third['token']]['role'] = 1
    room = rooms._rooms[code]
    room.update(phase=5, night_ends=rooms.time.time()+100)
    wolf, rubine = room['seats'][host['token']], room['seats'][guest['token']]
    wolf.update(role=2, position=[0., 0., 0.])
    rubine.update(role=1, account_id=92, position=[0., 0., 1.])
    url = '/api/meregrand/rooms/' + code
    save = json.dumps({'hp': 2, 'hits': 0, 'wood': 17})
    moved = client.post(url+'/command', headers=headers(guest),
                        json={'command': 11, 'data': [0, 0, 1, 0, 0], 'checkpoint': save})
    assert moved.status_code == 200 and rubine['checkpoint'] == save
    assert save not in client.get(url, headers=headers(host)).text
    rubine['seen'] -= 12
    rooms._strike(room, wolf, 1, rubine['Name'], rooms.time.time())
    monkeypatch.setattr(rooms, '_account', lambda *_: {'id': 92})
    data = client.post(url+'/resume', json={'match': room['match_id']}).json()['state']
    assert data['Eliminated'] and data['Checkpoint'] == save
    assert data['ResumePosition'] == [0, 0, 1]
    assert 'Checkpoint' not in client.get(url, headers=headers(host)).json()


def test_open_rooms_only_lists_available_public_rooms(client):
    base = '/api/meregrand/rooms'
    enter(client)
    empty = client.post(base, json={"nickname": "Logan", "roomName": "   "}).json()
    assert empty["state"]["RoomName"] == "Salon de Logan"
    public = client.post(base, json={'nickname': 'Alice', 'listed': True, 'roomName': '  La Clairière  '}).json()
    code = public['state']['Code']
    room = rooms._rooms[code]
    def listing():
        return client.get(base + '/access/open').json()['Rooms']
    assert public['state']['RoomName'] == 'La Clairière'
    assert listing() == [{'RoomName': 'La Clairière', 'Host': 'Alice', 'Code': code, 'Players': 1, 'Capacity': 20}]
    guest = client.post(base+'/'+code+'/join', json={'nickname': 'Marie'})
    assert guest.status_code == 200 and listing()[0]['Players'] == 2
    assert guest.json()['state']['RoomName'] == 'La Clairière'
    room['phase'] = 4
    assert listing() == []
    room['phase'] = 0
    room['seats'][public['token']]['seen'] -= 6
    assert listing() == []
    room['seats'][public['token']]['seen'] = rooms.time.monotonic()
    for i in range(18):
        room['seats'][str(i)] = rooms._seat(rooms.Entrance(nickname='Test'+str(i)))
    assert listing() == []


def test_oppo3_mist_cycle_and_return(monkeypatch):
    monkeypatch.setattr(rooms.time,'time',lambda:1000)
    for index,centre in enumerate(((205,135.53),(5,134.53),(203.43,247.5),(9,231.39))):
        room=dict(council_number=0, day_ends=1225, day=300, match_id=str(index))
        assert rooms._mist(room) is None
        for cycle,radius in enumerate((110,80,55,35,22,15,15),1):
            room['council_number']=cycle
            assert rooms._mist(room)==(centre,radius)
        room.update(day_ends=1290, council_number=1)
        assert rooms._mist(room)==(centre,430)


def test_oppo3_spirit_private_at_night(client):
    code, live, wolf = enter(client)
    room=rooms._rooms[code]
    spirits=[client.post(f'/api/meregrand/rooms/{code}/join',json={'nickname':name}).json() for name in ('Aurore','Nocturne')]
    for member,role in zip(room['seats'].values(),(1,2,1,2)):
        member.update(role=role,position=[0.,0.,0.])
    for item in spirits:
        room['seats'][item['token']]['eliminated']=True
    room.update(phase=5,night_ends=rooms.time.time()+80)
    assert not command(client,code,spirits[1],11,data=[12,0,34,90,0])['Error']
    assert len(command(client,code,live,0)['Actors'])==2
    assert command(client,code,spirits[0],0)['Actors'][-1]['Form']==4
    assert room['seats'][spirits[1]['token']]['position']==[0,0,0]
    room.update(phase=4,day_ends=rooms.time.time()+50)
    assert len(command(client,code,spirits[0],0)['Actors'])==2


def test_oppo3_all_house_routes_and_mist_exit(client):
    import json
    from pathlib import Path
    routes=json.loads(Path(rooms.__file__).with_name('meregrand_house_routes.json').read_text())['routes']
    code, host, guest=enter(client)
    room=rooms._rooms[code]
    room.update(phase=4, day_ends=rooms.time.time()+240,day=300,match_id='0',council_number=0)
    player, other=room['seats'].values()
    player.update(role=1)
    other.update(role=2,position=[0.,0.,0.])
    assert len(routes)==13
    for route in routes:
        player.update(position=route['source'][:])
        assert not command(client,code,host,12,route['id'])['Error']
        assert player['position']==pytest.approx(route['target'])
    room['council_number']=6
    player.update(position=[794.,0.,494.])
    exit_route=next(r for r in routes if r['level']==-1)
    assert not command(client,code,host,12,exit_route['id'])['Error']
    assert player['position']==pytest.approx(exit_route['target'])
    entrance=next(r for r in routes if r['level']==0 and r['source'][0]<300)
    player.update(position=entrance['source'][:])
    assert command(client,code,host,12,entrance['id'])['Error']


@pytest.mark.parametrize('appearance,role,phase,seconds', [
    ('rubine',1,4,60), ('pelerine',1,5,60), ('arisa',1,4,60),
    ('rubine_camouflee',1,5,60), ('loup_jour',2,4,60),
    ('loup',2,5,75), ('alpha',2,5,75), ('malefique',2,5,75)])
def test_mist_authority(client,monkeypatch,appearance,role,phase,seconds):
    code, victim, survivor=enter(client)
    room=rooms._rooms[code]
    t=[1000.]
    monkeypatch.setattr(rooms.time,'time',lambda:t[0])
    room.update(phase=phase,match_id='0',council_number=7,day=300,night=300,
                day_ends=1300 if phase==4 else 1000,night_ends=1300)
    p,q=room['seats'].values()
    p.update(position=[240,0,135],role=role,hidden=True,appearance=appearance,
             mist_cycle=7,mist_at=1000.,mist_delay=0.,mist_charge=1.,lethal_at=10000)
    q.update(position=[205,0,135],role=3-role)
    t[0]+=seconds+9.95
    first=command(client,code,victim,0)
    assert first['MistCharge']==0 and first['MistHits']==0
    t[0]+=.05
    for _ in range(2):
        assert command(client,code,victim,0)['MistHits']==1
    assert command(client,code,survivor,0)['MistHits']==0
    t[0]+=50
    # Only the other client polls. A forged health checkpoint must not avert death.
    state=command(client,code,survivor,0)
    assert p['eliminated'] and state['Winner']==3-role and state['Phase']==11
    assert sum(e['title']=='Fin de partie' for e in room['event_log'])==1


def test_mist_reentry_council_and_observer():
    p=dict(position=[240,0,135],role=1,Observer=False)
    watcher=dict(position=[240,0,135],role=1,Observer=True)
    room=dict(phase=4,match_id='0',council_number=7,day=300,night=300,
              day_ends=1300,seats=dict(p=p,s=watcher))
    rooms._advance_mist(room,1069)
    assert p['mist_delay']==9 and 'mist_charge' not in watcher
    p['position'][0]=205
    rooms._advance_mist(room,1074)
    assert p['mist_delay']==0 and p['mist_charge']==1
    room['phase']=8
    p['position'][0]=240
    rooms._advance_mist(room,1200)
    assert p.get('mist_hits',0)==0


def test_sprint_cannot_refill_mist(client,monkeypatch):
    code, victim, _=enter(client)
    room=rooms._rooms[code]
    t=[1000.]
    monkeypatch.setattr(rooms.time,'time',lambda:t[0])
    room.update(phase=4,match_id='0',council_number=7,day=300,night=300,day_ends=1300)
    p,q=room['seats'].values()
    p.update(position=[240,0,135],role=1,mist_cycle=7,mist_at=1000.,mist_delay=0.,mist_charge=1.)
    q.update(position=[205,0,135],role=2)
    for budget in (.25,1.):
        state=command(client,code,victim,11,data=[240,0,135,0,0,0,0,0,budget])
        assert state['MistCharge']==.25
    t[0]+=25
    assert command(client,code,victim,0)['MistHits']==1


def test_compact_room_snapshots(client):
    code, player, other=enter(client)
    path='/api/meregrand/rooms/'+code
    auth=headers(player)
    room=rooms._rooms[code]
    room.update(phase=4,day_ends=rooms.time.time()+120)
    for seat in room['seats'].values():
        seat.update(role=1,position=[0.,0.,0.])
    plain=client.get(path,headers=auth).json()
    compact={**auth,'X-MG-Compact':'1','Accept-Encoding':'gzip'}
    for r in (client.get(path,headers=compact),client.post(path+'/command',headers=compact,json={'command':11,'data':[0,0,0,90,4.2,0,0,0,1]})):
        assert r.status_code==200 and r.headers['cache-control']=='no-store'
        assert r.headers['content-encoding']=='gzip' and int(r.headers['x-mg-room-ms'])>=0
        assert int(r.headers['content-length']) < len(r.content)
        assert r.json().keys()==plain.keys() and r.json()['OwnName']==plain['OwnName']
        assert not r.json()['Error'] and len(r.json()['Actors'])==2
        print('MG_WIRE',len(r.content),r.headers['content-length'])
    uncompressed=client.get(path,headers={**compact,'Accept-Encoding':'identity'})
    assert 'content-encoding' not in uncompressed.headers and uncompressed.json()['Seats']==plain['Seats']


def test_visual_alpha_move(client):
    code, wolf, rubine=enter(client)
    room=rooms._rooms[code]
    now=rooms.time.time()
    room.update(phase=5,night_ends=now+120,day_ends=now-10)
    w,r=room['seats'].values()
    w.update(role=2,position=[0.,0.,0.])
    r.update(role=1,position=[0.,0.,0.])
    move=[0.,0.,0.,90.,5.,0.,0.,0.,1.]
    for value in (1,0,1):
        assert not command(client,code,wolf,11,value,move)['Error']
        actors=command(client,code,rubine,11,1,move)['Actors']
        assert actors[0]['Alpha']==bool(value) and actors[0]['Form']==1
        assert not actors[1]['Alpha'] and actors[1]['Form']==0
    room.update(malefic_night=room['night_ends'],malefic_name=w['Name'])
    actor=command(client,code,rubine,0)['Actors'][0]
    assert actor['Form']==2 and not actor['Alpha']


@pytest.mark.parametrize("artifact", [None,2,3])
def test_jaw_hold(client,monkeypatch,artifact):
    code, wolf, rubine=enter(client)
    room=rooms._rooms[code]
    w,r=room['seats'].values()
    now=[rooms.time.time()]
    monkeypatch.setattr(rooms.time,'time',lambda:now[0])
    room.update(phase=5,night_ends=now[0]+90,day_ends=now[0]-5)
    alpha=artifact is not None
    w.update(role=2,position=[0.,0.,0.],alpha_visual=True,bag=rooms.economy.Bag())
    if alpha:
        w['bag'].items.append((rooms.economy.PRODUCTS[artifact],'found'))
        use=client.post(f'/api/meregrand/rooms/{code}/command',headers=headers(wolf),
            json={'command':33,'value':artifact,'text':'a'*32}).json()
        assert not use['Error'] and w['alpha_until']==now[0]+(15 if artifact==2 else 20)
    r.update(role=1,position=[0.,0.,1.])
    def grab():
        return client.post(f'/api/meregrand/rooms/{code}/command',headers=headers(wolf),
            json={'command':24,'value':1,'text':r['Name']}).json()
    assert grab()['Error']
    move=[0.,0.,1.,0.,0.,0.,0.,0.,1.]
    assert command(client,code,rubine,11,2,move)['Actors'][1]['Crouched']
    r['position'][2]=2
    assert grab()['Error']
    r['position'][2]=1
    w['yaw']=180
    assert grab()['Error']
    w['yaw']=0
    r['hidden']=True
    assert grab()['Error']
    r['hidden']=False
    r['level']=1
    assert grab()['Error']
    r['level']=-1
    state=grab()
    assert not state['Error'] and len(state['Jaws'])==1
    assert set(state['Jaws'][0])=={'Wolf','Rubine','StartAt','EndAt'}
    assert grab()['Error']
    move[2]=1.2
    other=command(client,code,rubine,11,2,move)
    assert other['Jaws']==state['Jaws'] and other['Actors'][1]['Z']==1
    assert r['hit_total']==(4 if alpha else 2)
    assert command(client,code,wolf,28,1)['Error']
    if artifact==2:
        w['eliminated']=True
    elif artifact==3:
        room.update(phase=4,day_ends=now[0]+100)
    else:
        now[0]+=2.4
    assert not command(client,code,rubine,0)['Jaws']
    assert next(x for x in command(client,code,rubine,11,2,move)['Actors'] if x['Name']==r['Name'])['Z']==1.2


def test_fast_motion_transport(client,monkeypatch):
    import socket,struct,hmac,base64
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
        probe.bind(('127.0.0.1',0))
        port=probe.getsockname()[1]
    monkeypatch.setenv('MORDEVIEL_MG_UDP_PORT',str(port))
    monkeypatch.setattr(rooms,'_motion_socket',None)
    host=client.post('/api/meregrand/rooms',headers={'x-mg-motion':'1'},json={'nickname':'Logan','hostPlays':True}).json()
    code=host['state']['Code']
    guest=client.post(f'/api/meregrand/rooms/{code}/join',json={'nickname':'Rubine'}).json()
    assert 'motionTicket' not in guest
    room=rooms._rooms[code]
    w,r=room['seats'].values()
    room.update(phase=5,night_ends=rooms.time.time()+60,day_ends=rooms.time.time()-10)
    w.update(role=2,position=[0.,0.,0.]);r.update(role=1,position=[0.,0.,1.])
    key=base64.b64decode(host['motionTicket'])
    def packet(seq,x):
        raw=key[:8]+struct.pack('<IBB9f',seq,1,1,x,0,0,30,3,1,0,0,1)
        return raw+hmac.digest(key[8:],raw,'sha256')
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
            sock.settimeout(2)
            sock.sendto(packet(1,.2),('127.0.0.1',port))
            reply=sock.recv(1024)
            assert len(reply)==112 and reply[:6]==struct.pack('<IBB',1,0,2)
            assert reply[-32:]==hmac.digest(key[8:],reply[:-32],'sha256')
            assert w['position'][0]==pytest.approx(.2)
            w['udp_at']=0
            assert rooms._motion_packet(packet(1,.1)) is None
            assert rooms._motion_packet(packet(2,.1)[:-1]+bytes([packet(2,.1)[-1]^1])) is None
            assert rooms._motion_packet(packet(3,900))[4]==1
            assert w['position'][0]==pytest.approx(.2)
            assert command(client,code,guest,0)['Actors'][0]['Alpha']
            w['udp_at']=0
            w['eliminated']=True
            assert rooms._motion_packet(packet(4,.1)) is None
    finally:
        rooms._motion_socket.close()


def test_melee_bounded_rewind(client):
    code,wolf,rubine=enter(client)
    room=rooms._rooms[code]
    now=rooms.time.time()
    room.update(phase=5,night_ends=now+80,day_ends=now-5)
    w,r=room['seats'].values()
    w.update(role=2,position=[0.,0.,0.],yaw=0.)
    r.update(role=1,position=[0.,0.,2.3],level=-1)
    r['movement_history']=[(rooms.time.monotonic()-.17,-1,0.,0.,1.6)]
    rooms._strike(room,w,1,r['Name'],now,.14)
    assert r['hit_total']==2
    r['movement_history']=[(rooms.time.monotonic()-.7,-1,0.,0.,1.6)]
    rooms._strike(room,w,1,r['Name'],now+1,.7)
    assert r['hit_total']==2


def test_motion_fallback_and_checkpoint(client,monkeypatch):
    monkeypatch.setenv('MORDEVIEL_MG_UDP_PORT','0')
    host=client.post('/api/meregrand/rooms',headers={'x-mg-motion':'1'},
                     json={'nickname':'Logan','hostPlays':True}).json()
    assert 'motionTicket' not in host
    code=host['state']['Code']
    room=rooms._rooms[code]
    room.update(phase=4,day_ends=rooms.time.time()+90)
    seat=room['seats'][host['token']]
    seat.update(role=1,position=[0.,0.,0.])
    assert not command(client,code,host,11,0,[.1,0,0,90,2,0,0,0,1])['Error']
    save=json.dumps({'hp':5,'hits':0})
    result=client.post(f'/api/meregrand/rooms/{code}/command',headers=headers(host),
                       json={'command':0,'checkpoint':save}).json()
    assert not result['Error'] and seat['checkpoint']==save
    assert seat['position']==[.1,0,0]
