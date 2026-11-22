import asyncio
import os
import random
import time
from contextlib import ExitStack
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from mordeviel_api import coins, daily_rooms
from mordeviel_api.community import Store
from mordeviel_api.main import app

from .helpers import post_verified
from .test_online import receive


@pytest.fixture
def db(tmp_path):
    store = Store(tmp_path / 'daily.sqlite3')
    coins.initialize(store)
    daily_rooms.initialize(store)
    return store


def engine(db, theme='classic', match='one'):
    return SimpleNamespace(db=db, daily_theme=theme, social_id=match,
        accounts={'human': 1}, snapshot={'phase': 'lobby',
            'players': [{'id': 'human', 'ready': True, 'connected': True}]})


def test_compositions_are_valid_and_scaled():
    for count in range(4, 21):
        for seed in range(20):
            deck = daily_rooms.random_deck(count, random.Random(seed))
            assert sum(deck.values()) == count
            assert deck['villager'] >= 1 and deck['werewolf'] >= 1
            assert sum(deck[r] for r in ['werewolf', 'alpha_wolf', 'wolf_father', 'white_wolf']) < count / 2
            assert deck['sisters'] in {0, 2}
            assert all(n <= 1 for r, n in deck.items() if r not in {'werewolf', 'villager', 'sisters'})
            if count == 4:
                assert deck['villager'] == 2


def test_quota_reservation_start_resume_refund_and_completed_persistence(db):
    e = engine(db)
    with pytest.raises(ValueError):
        daily_rooms.reserve(e, None)
    daily_rooms.reserve(e, 1)
    assert daily_rooms.entry(db, 1, 'classic')['state'] == 'waiting'
    with pytest.raises(ValueError):
        daily_rooms.reserve(e, 1)
    daily_rooms.release_waiting(e, 1)
    assert daily_rooms.entry(db, 1, 'classic') is None
    daily_rooms.reserve(e, 1)
    daily_rooms.mark_started(e)
    daily_rooms.reserve(e, 1, resume=True)
    with pytest.raises(ValueError):
        daily_rooms.reserve(engine(db, match='other'), 1)
    daily_rooms.reserve(engine(db, theme='horror'), 1)
    daily_rooms.close_entries(e)
    assert daily_rooms.entry(db, 1, 'classic') is None
    daily_rooms.reserve(e, 1)
    daily_rooms.mark_started(e)
    e.snapshot['phase'] = 'ended'
    daily_rooms.observe(e)
    daily_rooms.close_entries(e)
    daily_rooms.initialize(db)
    assert daily_rooms.entry(db, 1, 'classic')['state'] == 'completed'
    assert daily_rooms.entry(db, 1, 'horror') is None


def test_reset_is_midnight_lome_and_start_consumes_actual_day(db, monkeypatch):
    now = datetime(2026, 11, 15, 23, 59, 59, tzinfo=UTC).timestamp()
    assert daily_rooms.day_key(now) == '2026-11-15'
    assert daily_rooms.day_key(now + 1) == '2026-11-16'
    monkeypatch.setattr(daily_rooms, 'day_key', lambda now=None: '2026-11-15')
    e = engine(db)
    daily_rooms.reserve(e, 1)
    monkeypatch.setattr(daily_rooms, 'day_key', lambda now=None: '2026-11-16')
    daily_rooms.mark_started(e)
    with db.db() as c:
        rows = c.execute('SELECT * FROM daily_room_entries').fetchall()
    assert len(rows) == 1 and rows[0]['day'] == '2026-11-16'
    assert datetime.fromtimestamp(now + 1, UTC).date().isoformat() == '2026-11-16'


def test_bot_mdj_never_starts_without_a_connected_ready_human(db):
    e = engine(db)
    e.daily_target = 4
    e.daily_ready_since = {}
    e.snapshot['players'][0]['ready'] = False
    e.command = lambda data: pytest.fail('No command should start the game')
    controller = daily_rooms.DailyRooms(SimpleNamespace(db=db))
    asyncio.run(controller.lobby(e, time.time()))
    assert not e.daily_ready_since
    e.snapshot['players'][0].update(ready=True, connected=False)
    asyncio.run(controller.lobby(e, time.time()))
    assert not e.daily_ready_since


def test_full_ready_human_table_starts_immediately_without_bots(db):
    e = engine(db)
    e.daily_target = 4
    e.daily_ready_since = {}
    e.snapshot['players'] = [{'id': f'p{i}', 'ready': True, 'connected': True} for i in range(4)]
    e.accounts = {f'p{i}': i + 1 for i in range(4)}
    commands = []
    async def command(data):
        commands.append(data['action'])
        if data['action'] == 'start':
            e.snapshot['phase'] = 'role_reveal'
    e.command = command
    asyncio.run(daily_rooms.DailyRooms(SimpleNamespace(db=db)).lobby(e, time.time()))
    assert commands == ['daily.state', 'lock', 'start']
    assert e.snapshot['phase'] == 'role_reveal'


@pytest.mark.parametrize('theme', daily_rooms.MASTERS)
def test_continue_requires_all_connected_living_humans_and_resets(db, theme):
    e = engine(db, theme)
    e.daily_target = 4
    e.snapshot.update(phase='day', game={'phase': 'day', 'phase_revision': 9, 'alive_ids': ['human', 'other', 'bot']})
    e.snapshot['players'] += [
        {'id': 'other', 'connected': True}, {'id': 'bot', 'connected': True, 'is_bot': True},
        {'id': 'dead', 'connected': True}, {'id': 'offline', 'connected': False}]
    e.accounts.update(other=2, dead=3, offline=4)
    daily_rooms.observe(e)
    commands = []
    async def command(data):
        commands.append(data)
    e.command = command
    controller = daily_rooms.DailyRooms(SimpleNamespace(db=db))
    daily_rooms.request_continue(e, 1, 'human', 9)
    daily_rooms.request_continue(e, 1, 'human', 9)  # idempotent
    meta = daily_rooms.metadata(e)
    assert meta['continue_ready'] == 1 and meta['continue_total'] == 2
    assert 59 <= meta['phase_ends_at'] - meta['server_time'] <= 60
    asyncio.run(controller.play(e, time.time()))
    assert commands == []
    for uid, pid, revision in [(1, 'other', 9), (3, 'dead', 9), (4, 'offline', 9), (1, 'human', 8), (None, 'human', 9)]:
        with pytest.raises(ValueError):
            daily_rooms.request_continue(e, uid, pid, revision)
    daily_rooms.request_continue(e, 2, 'other', 9)
    asyncio.run(controller.play(e, time.time()))
    assert commands == [{'action': 'vote.start', 'seconds': 60}]
    e.snapshot['game']['phase_revision'] = 10
    daily_rooms.observe(e)
    assert not e.daily_continue_ids
    e.snapshot['players'][1]['connected'] = False
    daily_rooms.request_continue(e, 1, 'human', 10)
    commands.clear()
    asyncio.run(controller.play(e, time.time()))
    assert commands == [{'action': 'vote.start', 'seconds': 60}]
    e.snapshot['game']['paused'] = True
    with pytest.raises(ValueError):
        daily_rooms.request_continue(e, 1, 'human', 10)


@pytest.mark.skipif(not os.getenv('MORDEVIEL_DART'), reason='Real Dart runtime required')
def test_real_daily_room_admission_countdown_launch_completion_coins_and_quota(tmp_path, monkeypatch):
    monkeypatch.setenv('MORDEVIEL_COMMUNITY_DB', str(tmp_path / 'real.sqlite3'))
    with TestClient(app) as api, ExitStack() as stack:
        account = post_verified(api, '/community/register', json={
            'nickname': 'Quotidien', 'password': 'password-12345'}).json()
        auth = {'Authorization': 'Bearer ' + account['token']}
        controller = api.app.state.rooms.daily
        for theme in daily_rooms.MASTERS:
            api.portal.call(controller.create, theme)
        listed = api.get('/social/rooms', headers=auth).json()['rooms']
        assert {r['host'] for r in listed} == set(daily_rooms.MASTERS.values())
        assert all(4 <= r['capacity'] <= 20 and r['auto_mdj']['available_today'] for r in listed)
        room = next(r for r in listed if r['theme'] == 'classic')
        e = api.app.state.rooms.get(room['code'])
        # A small deterministic table keeps this real-worker test short.
        async def configure():
            e.daily_target = 4
            await e.command({'action': 'capacity', 'value': 4})
            await e.command({'action': 'configure', 'camp_only': False,
                'deck': {**dict.fromkeys(daily_rooms.ROLES, 0), 'werewolf': 1, 'villager': 3}})
            await e.command({'action': 'bots.configure', 'paused': False, 'delay_ms': 250})
        api.portal.call(configure)
        guest = stack.enter_context(api.websocket_connect(f"/rooms/{room['code']}/ws"))
        guest.send_json({'version': 1, 'type': 'room.join', 'code': room['code'], 'nickname': 'Invité'})
        assert 'compte' in receive_error(guest)['message']
        player = stack.enter_context(api.websocket_connect(f"/rooms/{room['code']}/ws"))
        player.send_json({'version': 1, 'type': 'room.join', 'code': room['code'],
                         'nickname': 'Humain', 'account_token': account['token']})
        joined = receive(player, 'room.joined')
        pid = joined['id']
        unready_account = post_verified(api, '/community/register', json={
            'nickname': 'PasPret', 'password': 'password-12345'}).json()
        unready = stack.enter_context(api.websocket_connect(f"/rooms/{room['code']}/ws"))
        unready.send_json({'version': 1, 'type': 'room.join', 'code': room['code'],
            'nickname': 'PasPret', 'account_token': unready_account['token']})
        receive(unready, 'room.joined')
        player.send_json({'version': 1, 'type': 'player.ready', 'ready': True})
        wait_for(lambda: e.snapshot['players'][0]['ready'])
        api.portal.call(controller.lobby, e, time.time())
        assert e.snapshot['phase'] == 'lobby'
        for _ in range(30):
            visible = receive(player, 'room.snapshot')
            if visible['auto_mdj']['starts_at'] is not None:
                break
        else:
            raise AssertionError('The running countdown was not broadcast to the player')
        assert 118 <= visible['auto_mdj']['starts_at'] - visible['auto_mdj']['server_time'] <= 120
        assert daily_rooms.entry(e.db, account['user']['id'], 'classic')['state'] == 'waiting'
        e.daily_ready_since[pid] = time.time() - 121
        api.portal.call(controller.lobby, e, time.time())
        assert e.snapshot['phase'] == 'role_reveal' and e.snapshot['bot_count'] == 3
        assert daily_rooms.entry(e.db, unready_account['user']['id'], 'classic') is None
        assert not e.snapshot['test_mode']
        assert daily_rooms.entry(e.db, account['user']['id'], 'classic')['state'] == 'started'
        with pytest.raises(ValueError):
            daily_rooms.reserve(e, account['user']['id'])
        daily_rooms.reserve(e, account['user']['id'], resume=True)
        player.close()
        wait_for(lambda: next(p for p in e.snapshot['players'] if p['id'] == pid)['connected'] is False)
        resumed = stack.enter_context(api.websocket_connect(f"/rooms/{room['code']}/ws"))
        resumed.send_json({'version': 1, 'type': 'room.resume', 'code': room['code'],
            'token': joined['token'], 'account_token': account['token']})
        assert receive(resumed, 'room.joined')['id'] == pid
        # Advance scheduler time, retaining real bots, real engine and result synchronization.
        async def finish():
            for _ in range(120):
                if e.snapshot['phase'] == 'ended':
                    return
                await asyncio.sleep(.35)
                game = e.snapshot.get('game', {})
                controller.phases[(e.social_id, game.get('phase_revision'))] = time.time() - 100
                # A sentence has a real 4.5s display window enforced by Dart.
                if (game.get('sentence') or {}).get('remaining_ms', 0) > 0:
                    await asyncio.sleep(4.6)
                await controller.play(e, time.time())
            raise AssertionError('Automatic MDJ did not finish the match')
        api.portal.call(finish)
        reward = api.get('/coins/matches/' + e.social_id, headers=auth)
        assert reward.status_code == 200, reward.text
        assert reward.json()['eligible'] and reward.json()['amount'] > 0
        status = api.get('/social/rooms', headers=auth).json()['rooms']
        classic = next(r for r in status if r['theme'] == 'classic')
        assert not classic['auto_mdj']['available_today'] and not classic['joinable']
        assert all(r['auto_mdj']['available_today'] for r in status if r['theme'] != 'classic')


def wait_for(predicate):
    end = time.monotonic() + 8
    while not predicate():
        assert time.monotonic() < end
        time.sleep(.02)


def receive_error(socket):
    for _ in range(30):
        value = socket.receive_json()
        if value.get('type') == 'error':
            return value
    raise AssertionError('Expected server error')


@pytest.mark.skipif(not os.getenv('MORDEVIEL_DART'), reason='Real Dart runtime required')
def test_continue_over_authenticated_player_sockets(tmp_path, monkeypatch):
    monkeypatch.setenv('MORDEVIEL_COMMUNITY_DB', str(tmp_path / 'continue.sqlite3'))
    with TestClient(app) as api, ExitStack() as stack:
        controller = api.app.state.rooms.daily
        api.portal.call(controller.create, 'classic')
        e = next(iter(api.app.state.rooms.engines.values()))
        e.daily_target = 4
        code = e.snapshot['code']
        api.portal.call(e.command, {'action': 'capacity', 'value': 4})
        api.portal.call(e.command, {'action': 'configure', 'camp_only': False,
            'deck': {**dict.fromkeys(daily_rooms.ROLES, 0), 'werewolf': 1, 'villager': 3}})
        sockets = []
        for index in range(4):
            account = post_verified(api, '/community/register', json={
                'nickname': f'Debat{index}', 'password': 'password-12345'}).json()
            socket = stack.enter_context(api.websocket_connect(f'/rooms/{code}/ws'))
            socket.send_json({'version': 1, 'type': 'room.join', 'code': code,
                'nickname': f'Debat{index}', 'account_token': account['token']})
            receive(socket, 'room.joined')
            socket.send_json({'version': 1, 'type': 'player.ready', 'ready': True})
            sockets.append(socket)
        wait_for(lambda: all(p['ready'] for p in e.snapshot['players']))
        api.portal.call(controller.lobby, e, time.time())
        for command in [{'action': 'night.start', 'seconds': 45}, {'action': 'night.finish'}, {'action': 'night.advance'}]:
            api.portal.call(e.command, command)
        assert e.snapshot['phase'] == 'day'
        revision = e.snapshot['game']['phase_revision']
        intruder = stack.enter_context(api.websocket_connect(f'/rooms/{code}/ws'))
        intruder.send_json({'version': 1, 'type': 'game.action', 'action': 'day.continue', 'phase_revision': revision})
        assert 'vivants' in receive_error(intruder)['message']
        for index, socket in enumerate(sockets):
            socket.send_json({'version': 1, 'type': 'game.action', 'action': 'day.continue', 'phase_revision': revision})
            for _ in range(50):
                state = receive(socket, 'room.snapshot')
                if state['auto_mdj']['continue_ready'] == index + 1:
                    break
            else:
                raise AssertionError('Continue confirmation was not broadcast')
            api.portal.call(controller.play, e, time.time())
            if index < 3:
                assert e.snapshot['phase'] == 'day'
        assert e.snapshot['phase'] in {'mayor_election', 'voting'}
        sockets[0].send_json({'version': 1, 'type': 'game.action', 'action': 'day.continue', 'phase_revision': revision})
        assert 'débat' in receive_error(sockets[0])['message']
