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
    assert commands == ['snapshot', 'lock', 'start']
    assert e.snapshot['phase'] == 'role_reveal'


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
