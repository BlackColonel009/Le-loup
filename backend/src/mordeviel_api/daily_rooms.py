"""Three server-owned daily tables; gameplay and rewards stay authoritative."""
import asyncio
import logging
import os
import random
import sqlite3
import time
from datetime import UTC, datetime

from fastapi import HTTPException

MASTERS = {'classic': 'Le Veilleur', 'intense': 'Le Stratège', 'horror': 'Le Fossoyeur'}
LABELS = {'classic': 'Classique', 'intense': 'Intense', 'horror': 'Horreur'}
ROLES = ('villager', 'werewolf', 'seer', 'witch', 'hunter', 'little_girl',
         'metamorph', 'cupid', 'guardian', 'elder', 'scapegoat', 'alpha_wolf',
         'white_wolf', 'wolf_father', 'idiot', 'piper', 'angel', 'sisters', 'sulfuron')


def day_key(now=None):
    # Lomé is UTC year-round; no operating-system timezone dependency.
    return datetime.fromtimestamp(time.time() if now is None else now, UTC).date().isoformat()


def initialize(db):
    with db.db() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS daily_room_entries (
            user_id INTEGER NOT NULL, theme TEXT NOT NULL, day TEXT NOT NULL,
            match_id TEXT NOT NULL, state TEXT NOT NULL, created REAL NOT NULL,
            PRIMARY KEY(user_id,theme,day))''')
        # Workers do not survive API restart. Finished, paid games remain consumed.
        c.execute("""DELETE FROM daily_room_entries WHERE state!='completed'
            AND NOT EXISTS (SELECT 1 FROM coin_match_rewards r
                WHERE r.match_id=daily_room_entries.match_id AND r.user_id=daily_room_entries.user_id)""")


def random_deck(count, rng=None):
    rng = rng or random.SystemRandom()
    deck = dict.fromkeys(ROLES, 0)
    wolves = max(1, count // 4)
    deck['werewolf'] = wolves
    if count >= 8:
        for role in rng.sample(['alpha_wolf', 'wolf_father', 'white_wolf'], rng.randint(0, min(2, wolves - 1))):
            deck['werewolf'] -= 1
            deck[role] = 1
    specials = ['seer', 'witch', 'guardian', 'hunter', 'little_girl', 'idiot']
    if count >= 8:
        specials += ['elder', 'scapegoat', 'cupid', 'metamorph', 'piper', 'angel']
    if count >= 12:
        specials += ['sulfuron']
    special_count = rng.randint(1, min(len(specials), max(1, count // 2 - 1)))
    for role in rng.sample(specials, special_count):
        deck[role] = 1
    remaining = count - sum(deck.values())
    if count >= 10 and remaining >= 4 and rng.choice([True, False]):
        deck['sisters'] = 2
        remaining -= 2
    deck['villager'] = remaining
    return deck


def entry(db, uid, theme):
    with db.db() as c:
        return c.execute('SELECT * FROM daily_room_entries WHERE user_id=? AND theme=? AND day=?',
                         (uid, theme, day_key())).fetchone()


def reserve(engine, uid, *, resume=False):
    if uid is None:
        raise ValueError('Connecte-toi à ton compte pour jouer dans un salon quotidien.')
    with engine.db.db() as c:
        c.execute('BEGIN IMMEDIATE')
        row = c.execute('SELECT * FROM daily_room_entries WHERE user_id=? AND theme=? AND day=?',
                        (uid, engine.daily_theme, day_key())).fetchone()
        if resume:
            # Also allow a game begun before midnight, with its original session token.
            same = c.execute('SELECT 1 FROM daily_room_entries WHERE user_id=? AND match_id=?',
                             (uid, engine.social_id)).fetchone()
            if not same:
                raise ValueError('Cette participation ne correspond pas à ta session.')
            return
        if row and row['state'] in {'started', 'completed'}:
            raise ValueError('Tu as déjà joué ce thème aujourd’hui. Reviens après minuit à Lomé.')
        if row:
            raise ValueError('Tu as déjà une place dans ce salon. Reprends ta session ou quitte-la.')
        c.execute('INSERT INTO daily_room_entries VALUES(?,?,?,?,?,?)',
                  (uid, engine.daily_theme, day_key(), engine.social_id, 'waiting', time.time()))


def release_waiting(engine, uid):
    with engine.db.db() as c:
        c.execute("DELETE FROM daily_room_entries WHERE match_id=? AND user_id=? AND state='waiting'",
                  (engine.social_id, uid))


def close_entries(engine):
    if not engine.daily_theme or not engine.db:
        return
    with engine.db.db() as c:
        c.execute("DELETE FROM daily_room_entries WHERE match_id=? AND state!='completed'",
                  (engine.social_id,))


def mark_started(engine):
    humans = [p for p in engine.snapshot['players'] if not p.get('is_bot')]
    with engine.db.db() as c:
        c.execute('BEGIN IMMEDIATE')
        for player in humans:
            uid = engine.accounts.get(player['id'])
            if uid is None:
                raise ValueError('Compte humain non confirmé.')
            row = c.execute('SELECT * FROM daily_room_entries WHERE user_id=? AND theme=? AND day=?',
                            (uid, engine.daily_theme, day_key())).fetchone()
            if row and (row['match_id'] != engine.social_id or row['state'] != 'waiting'):
                raise ValueError('Participation quotidienne déjà utilisée.')
            c.execute('INSERT INTO daily_room_entries VALUES(?,?,?,?,?,?) ON CONFLICT(user_id,theme,day) '
                      "DO UPDATE SET state='started'",
                      (uid, engine.daily_theme, day_key(), engine.social_id, 'started', time.time()))
        # A waiting reservation made before midnight must not become a second entry.
        c.execute("DELETE FROM daily_room_entries WHERE match_id=? AND state='waiting'", (engine.social_id,))


def observe(engine):
    if not engine.daily_theme:
        return
    game = engine.snapshot.get('game', {})
    revision = game.get('phase_revision')
    if revision != getattr(engine, 'daily_phase_revision', None):
        engine.daily_phase_revision = revision
        engine.daily_phase_started = time.time()
        engine.daily_continue_ids = set()
    if engine.snapshot.get('phase') == 'ended':
        with engine.db.db() as c:
            c.execute("UPDATE daily_room_entries SET state='completed' WHERE match_id=?", (engine.social_id,))


def continuing_players(engine):
    alive = set(engine.snapshot.get('game', {}).get('alive_ids', []))
    return {p['id'] for p in engine.snapshot.get('players', [])
            if not p.get('is_bot') and p.get('connected') and p['id'] in alive}


def request_continue(engine, user_id, player_id, revision):
    game = engine.snapshot.get('game', {})
    if not engine.daily_theme or game.get('phase') != 'day' or game.get('paused') or game.get('closed'):
        raise ValueError('Le bouton Continuer est disponible pendant le débat des salons automatiques.')
    if type(revision) is not int or revision != game.get('phase_revision'):
        raise ValueError('Le conseil a changé. Consulte la phase actuelle.')
    if user_id is None or engine.accounts.get(player_id) != user_id or player_id not in continuing_players(engine):
        raise ValueError('Seuls les joueurs humains vivants et connectés peuvent passer le débat.')
    engine.daily_continue_ids = getattr(engine, 'daily_continue_ids', set()) | {player_id}


def metadata(engine):
    if not engine.daily_theme:
        return None
    ready_since = getattr(engine, 'daily_ready_since', {})
    humans = [p for p in engine.snapshot.get('players', []) if not p.get('is_bot')]
    game = engine.snapshot.get('game', {})
    phase = engine.snapshot.get('phase', 'lobby')
    now = time.time()
    entered = getattr(engine, 'daily_phase_started', None) or now
    ends = None
    if phase == 'day':
        ends = entered + 60
    elif phase in {'role_reveal', 'sleep', 'dawn', 'vote_result'}:
        ends = entered + {'role_reveal': 12, 'sleep': 3, 'dawn': 8, 'vote_result': 12}[phase]
    elif game.get('deadline'):
        ends = datetime.fromisoformat(game['deadline']).timestamp()
    eligible = continuing_players(engine) if phase == 'day' else set()
    confirmed = getattr(engine, 'daily_continue_ids', set()) & eligible
    return {'theme': engine.daily_theme, 'target': engine.daily_target,
            'starts_at': min(ready_since.values()) + 120 if ready_since else None,
            'server_time': now, 'phase_ends_at': ends,
            'continue_ready': len(confirmed), 'continue_total': len(eligible),
            'continued_player_ids': sorted(confirmed),
            'humans': len(humans),
            'ready_humans': sum(bool(p.get('ready') and p.get('connected')) for p in humans),
            'daily_limit': 1, 'reset_timezone': 'Africa/Lome'}


class DailyRooms:
    def __init__(self, rooms):
        self.rooms = rooms
        self.rng = random.SystemRandom()
        self.phases = {}
        self.finished = {}
        self.retry_at = {}

    async def publish(self, engine):
        # The worker broadcasts to player sockets as well as the host channel.
        await engine.command({'action': 'daily.state', 'state': metadata(engine)})

    async def create(self, theme):
        from .online import Engine
        async with self.rooms.lock:
            for _ in range(5):
                engine = await Engine.create(MASTERS[theme])
                if engine.snapshot['code'] not in self.rooms.engines:
                    break
                await engine.close()
            else:
                raise RuntimeError('Allocation du salon quotidien impossible.')
            engine.daily_theme = theme
            engine.daily_target = self.rng.randint(4, 20)
            engine.daily_ready_since = {}
            engine.owner_id = None
            engine.db = self.rooms.db
            engine.voice = self.rooms.voice
            engine.public_room = True
            engine.title = f'Quotidien · {LABELS[theme]}'
            try:
                await engine.command({'action': 'capacity', 'value': engine.daily_target})
                await engine.command({'action': 'configure', 'pack': theme, 'spirit_mode': True, 'camp_only': False,
                                      'deck': random_deck(engine.daily_target, self.rng)})
                await engine.command({'action': 'narration.configure',
                                      'profile': {'classic': 'classic_male', 'intense': 'intense_male', 'horror': 'old_wizard'}[theme],
                                      'automatic': True})
                self.rooms.engines[engine.snapshot['code']] = engine
            except BaseException:
                await engine.close()
                raise

    async def lobby(self, engine, now):
        players = engine.snapshot.get('players', [])
        ready = {p['id'] for p in players if not p.get('is_bot') and p.get('connected') and p.get('ready')}
        previous = engine.daily_ready_since
        engine.daily_ready_since = {pid: previous.get(pid, now) for pid in ready}
        if previous != engine.daily_ready_since:
            await self.publish(engine)
        if not ready:
            return
        if len(ready) < engine.daily_target and now < min(engine.daily_ready_since.values()) + 120:
            return
        if any(pid not in engine.accounts for pid in ready):
            return
        # Lock admission before removing unready seats and filling the table.
        await engine.command({'action': 'lock', 'locked': True})
        for player in players:
            if not player.get('is_bot') and player['id'] not in ready:
                await engine.command({'action': 'kick', 'player_id': player['id']})
        missing = engine.daily_target - len(engine.snapshot.get('players', []))
        if missing > 0:
            await engine.command({'action': 'bots.add', 'count': missing})
        for _ in range(100):
            players = engine.snapshot.get('players', [])
            humans = [p for p in players if not p.get('is_bot')]
            if not any(p.get('connected') and p.get('ready') for p in humans):
                raise ValueError('Aucun humain prêt au lancement.')
            if all(p.get('ready') and p.get('connected') for p in players):
                mark_started(engine)
                try:
                    await engine.command({'action': 'start'})
                except BaseException:
                    if engine.snapshot.get('phase') == 'lobby':
                        close_entries(engine)
                    raise
                return
            await asyncio.sleep(.05)
        raise ValueError('Préparation des bots incomplète.')

    async def play(self, engine, now):
        room = engine.snapshot
        game = room.get('game', {})
        phase = room['phase']
        key = (engine.social_id, game.get('phase_revision'))
        entered = self.phases.setdefault(key, now)
        age = now - entered
        # Keep the displayed deadline aligned with this phase's scheduler.
        engine.daily_phase_started = entered
        if phase == 'ended':
            from .social import sync_match
            sync_match(engine.db, engine)
            ended = self.finished.setdefault(engine.social_id, now)
            # Give result animations, receipts and slow devices time to finish.
            if now - ended >= 120:
                await self.rooms.remove(room['code'], engine)
            return
        if game.get('paused') or room.get('transition'):
            return
        action = None
        if phase == 'role_reveal' and age >= 12:
            action = {'action': 'night.start', 'seconds': 45}
        elif phase == 'sleep' and age >= 3:
            calls = room.get('game_host', {}).get('night_actions', [])
            call = next((c for c in calls if c.get('available')), None)
            action = {'action': 'night.call', 'call': call['action']} if call else {'action': 'night.finish'}
        elif phase == 'day':
            eligible = continuing_players(engine)
            agreed = eligible and eligible <= getattr(engine, 'daily_continue_ids', set())
            if age >= 60 or agreed:
                action = {'action': 'vote.start', 'seconds': 60}
        elif phase == 'vote_result':
            sentence = game.get('sentence')
            eliminated = (game.get('vote_result') or {}).get('eliminated')
            if not eliminated and age >= 8:
                action = {'action': 'night.start', 'seconds': 45}
            elif not sentence and age >= 5:
                action = {'action': 'sentence.spin'}
            elif sentence and sentence.get('remaining_ms', 0) <= 0 and age >= 12:
                action = {'action': 'night.start', 'seconds': 45}
        elif phase == 'dawn' and age >= 8:
            action = {'action': 'night.advance'}
        elif game.get('timed'):
            pending = room.get('game_host', {}).get('pending_action_ids', [])
            private_members = set(room.get('game_host', {}).get('lovers', {})) if phase == 'lovers' else {
                pid for pid, role in room.get('assignments', {}).items() if role == 'sisters'
            } if phase == 'sisters' else set()
            human_private_chat = any(p['id'] in private_members and not p.get('is_bot')
                                     for p in room.get('players', []))
            # Every human gets the full window while an action is outstanding.
            if age >= 65 or game.get('closed') or game.get('remaining_ms', 1) <= 0 or (age >= 8 and not pending and not human_private_chat):
                action = {'action': 'night.advance'}
        if action:
            await engine.command(action)

    async def tick(self):
        from .administration import status
        if not status(self.rooms.db)['online_enabled']:
            return
        for theme in MASTERS:
            if time.monotonic() < self.retry_at.get(theme, 0):
                continue
            engine = next((e for e in list(self.rooms.engines.values()) if e.daily_theme == theme), None)
            try:
                if engine is None:
                    await self.create(theme)
                elif engine.closed or engine.process.returncode is not None or engine.expiry <= time.monotonic():
                    await self.rooms.remove(engine.snapshot['code'], engine)
                elif engine.snapshot.get('phase') == 'lobby':
                    engine.expiry = time.monotonic() + 21600
                    await self.lobby(engine, time.time())
                else:
                    await self.play(engine, time.time())
                if engine and not engine.closed:
                    await self.publish(engine)
            except (RuntimeError, OSError, ValueError, TimeoutError, HTTPException, sqlite3.Error):
                self.retry_at[theme] = time.monotonic() + 30
                logging.getLogger(__name__).exception('Daily MDJ failed for %s', theme)
                if engine and engine.snapshot.get('phase') == 'lobby':
                    await self.rooms.remove(engine.snapshot['code'], engine)
        live = {e.social_id for e in self.rooms.engines.values()}
        self.phases = {k: v for k, v in self.phases.items() if k[0] in live}
        self.finished = {k: v for k, v in self.finished.items() if k in live}

    async def run(self):
        if os.getenv('MORDEVIEL_DAILY_ROOMS', '1') != '1':
            return
        while True:
            await self.tick()
            await asyncio.sleep(1 if any(e.daily_theme for e in self.rooms.engines.values()) else 30)
