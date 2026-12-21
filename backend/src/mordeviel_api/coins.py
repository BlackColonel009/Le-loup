"""Account-bound virtual coins awarded once from authoritative game results."""
import calendar
import math
from datetime import UTC, datetime
import secrets
import time
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from .community import Store, authenticated, store

router = APIRouter(prefix='/coins', tags=['coins'])
DB = Annotated[Store, Depends(store)]
User = Annotated[dict, Depends(authenticated)]
CURRENCY = {'id': 'gold_moons', 'name': 'Lunes d’or'}
RANGES = {'classic': (20, 40), 'intense': (50, 75), 'horror': (55, 100)}


def initialize(db):
    with db.db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS meregrand_settlements (
            match_id TEXT NOT NULL,user_id INTEGER NOT NULL,summary TEXT NOT NULL,created REAL NOT NULL,
            PRIMARY KEY(match_id,user_id));
        CREATE TABLE IF NOT EXISTS meregrand_item_changes (
            match_id TEXT NOT NULL,user_id INTEGER NOT NULL,product TEXT NOT NULL,delta INTEGER NOT NULL,
            PRIMARY KEY(match_id,user_id,product));
        CREATE TABLE IF NOT EXISTS meregrand_purchases (
            user_id INTEGER NOT NULL, receipt TEXT NOT NULL, product TEXT NOT NULL,
            currency TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0), created REAL NOT NULL,
            PRIMARY KEY(user_id,receipt));
        CREATE TABLE IF NOT EXISTS coin_wallets (
            user_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL DEFAULT 0 CHECK(balance>=0));
        CREATE TABLE IF NOT EXISTS bronze_wallets (
            user_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL DEFAULT 0 CHECK(balance>=0));
        CREATE TABLE IF NOT EXISTS coin_match_rewards (
            match_id TEXT NOT NULL, user_id INTEGER NOT NULL, amount INTEGER NOT NULL,
            won INTEGER NOT NULL, theme TEXT NOT NULL, nights INTEGER NOT NULL,
            eligible INTEGER NOT NULL, reason TEXT NOT NULL, created REAL NOT NULL, claimed_at REAL,
            PRIMARY KEY(match_id,user_id));
        CREATE INDEX IF NOT EXISTS coin_reward_user ON coin_match_rewards(user_id,created);
        CREATE TABLE IF NOT EXISTS coin_purchases (
            user_id INTEGER NOT NULL, product_id TEXT NOT NULL, amount INTEGER NOT NULL,
            day TEXT NOT NULL, created REAL NOT NULL, PRIMARY KEY(user_id,product_id));
        CREATE TABLE IF NOT EXISTS creator_blessings (
            user_id INTEGER PRIMARY KEY, started REAL NOT NULL, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS coin_gifts (
            user_id INTEGER NOT NULL, gift_id TEXT NOT NULL, amount INTEGER NOT NULL,
            created REAL NOT NULL, PRIMARY KEY(user_id,gift_id));
        ''')
        if 'participant_role' not in {row['name'] for row in c.execute('PRAGMA table_info(coin_match_rewards)')}:
            c.execute("ALTER TABLE coin_match_rewards ADD COLUMN participant_role TEXT NOT NULL DEFAULT 'player'")
        if 'spirit_bonus' not in {row['name'] for row in c.execute('PRAGMA table_info(coin_match_rewards)')}:
            c.execute("ALTER TABLE coin_match_rewards ADD COLUMN spirit_bonus INTEGER NOT NULL DEFAULT 0")
        c.execute('INSERT OR IGNORE INTO bronze_wallets(user_id) SELECT id FROM users')


def balance_in(c, uid):
    row = c.execute('SELECT balance FROM coin_wallets WHERE user_id=?', (uid,)).fetchone()
    return row['balance'] if row else 0


def bronze_balance_in(c, uid):
    # New accounts receive the same zero balance at their first wallet/profile read.
    c.execute('INSERT OR IGNORE INTO bronze_wallets(user_id) VALUES(?)', (uid,))
    return c.execute('SELECT balance FROM bronze_wallets WHERE user_id=?', (uid,)).fetchone()['balance']


def amount_for(theme, nights, won):
    nights = max(0, int(nights))
    if not won:
        return min(5, max(1, nights))
    low, high = RANGES.get(theme, RANGES['classic'])
    return low + (high - low) * min(5, max(0, nights - 1)) // 5


def mdj_amount_for(theme, nights):
    # Hosting has no losing camp. No night played means no hosting payment.
    return amount_for(theme, nights, True) if int(nights) > 0 else 0


def record_match(c, engine, accounts, practice, *, host_id=None):
    game = engine.snapshot.get('game') or {}
    if game.get('phase') != 'ended' or not game.get('history'):
        return
    theme = engine.snapshot.get('visual_pack', 'classic')
    if theme not in RANGES:
        theme = 'classic'
    nights = max(0, int(game.get('night', 0)))
    winners = set(game.get('winner_ids', []))
    roles = game.get('revealed_roles') or game.get('dealt_roles') or {}
    for player, uid in accounts.items():
        if not c.execute('SELECT 1 FROM users WHERE id=? AND email_verified=1 AND banned=0', (uid,)).fetchone():
            continue
        eligible = player in roles
        reason = 'Résultat de partie indisponible pour ce joueur.' if not eligible else ''
        won = player in winners
        amount = amount_for(theme, nights, won) if eligible else 0
        created = c.execute('''INSERT OR IGNORE INTO coin_match_rewards
            (match_id,user_id,amount,won,theme,nights,eligible,reason,created)
            VALUES(?,?,?,?,?,?,?,?,?)''',
            (engine.social_id, uid, amount, int(won), theme, nights, int(eligible), reason, time.time())).rowcount
        if created and eligible and player not in game.get('alive_ids', []):
            bonus = (engine.snapshot.get('game_host') or {}).get('spirit_bonus', {}).get(player)
            if type(bonus) is int and bonus in (5, 10):
                c.execute('UPDATE coin_match_rewards SET spirit_bonus=? WHERE match_id=? AND user_id=?',
                          (bonus, engine.social_id, uid))
                c.execute('''INSERT INTO bronze_wallets(user_id,balance) VALUES(?,?)
                    ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance''', (uid, bonus))
        if created and amount:
            c.execute('''INSERT INTO coin_wallets VALUES(?,?)
                ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance''', (uid, amount))
    if host_id is not None and host_id not in accounts.values() and c.execute(
        'SELECT 1 FROM users WHERE id=? AND email_verified=1 AND banned=0', (host_id,)
    ).fetchone():
        amount = mdj_amount_for(theme, nights)
        created = c.execute('''INSERT OR IGNORE INTO coin_match_rewards
            (match_id,user_id,amount,won,theme,nights,eligible,reason,created,participant_role)
            VALUES(?,?,?,0,?,?,?,?,?,'mdj')''',
            (engine.social_id, host_id, amount, theme, nights, int(amount > 0),
             '' if amount > 0 else 'Aucune nuit jouée : aucune rémunération du MDJ.', time.time())).rowcount
        if created and amount:
            c.execute('''INSERT INTO coin_wallets VALUES(?,?)
                ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance''', (host_id, amount))


def receipt(c, row):
    return {**dict(row), 'won': bool(row['won']), 'eligible': bool(row['eligible']),
            'balance': balance_in(c, row['user_id']), 'currency': CURRENCY}


@router.get('/me')
def wallet(*, user: User, db: DB):
    with db.db() as c:
        rows = c.execute('SELECT * FROM coin_match_rewards WHERE user_id=? AND amount>0 ORDER BY created DESC LIMIT 50', (user['id'],)).fetchall()
        return {'user_id': user['id'], 'balance': balance_in(c, user['id']), 'currency': CURRENCY,
                'bronze_balance': bronze_balance_in(c, user['id']),
                'rewards': [receipt(c, row) for row in rows],
                'gifts': [dict(r, bronze=WELCOME_BRONZE, stickers=welcome_stickers(c,user['id']))
                          if r['gift_id']=='welcome' else dict(r) for r in c.execute('SELECT * FROM coin_gifts WHERE user_id=? ORDER BY created DESC', (user['id'],))],
                'welcome_chest': welcome_chest(c, user['id']),
                'creator_gift': creator_gift(c, user['id']),
                'purchases': [dict(r) for r in c.execute('SELECT cp.*,p.title FROM coin_purchases cp JOIN collection_products p ON p.id=cp.product_id WHERE cp.user_id=? ORDER BY cp.created DESC LIMIT 50', (user['id'],))]}


WELCOME_AMOUNT = 1800
WELCOME_BRONZE = 2500


def welcome_stickers(c, uid):
    return [r[0].removeprefix('sticker-') for r in c.execute(
        "SELECT product_id FROM collection_owned WHERE user_id=? AND source='welcome-chest' ORDER BY product_id",
        (uid,))]


def draw_welcome_stickers(c, uid):
    from .stickers import STICKERS
    from .challenges import CATALOG
    reserved = {reward['id'] for challenge in CATALOG if challenge['metric']=='verified'
                for reward in challenge['rewards'] if reward['kind']=='sticker'}
    owned = {r[0] for r in c.execute('SELECT product_id FROM collection_owned WHERE user_id=?', (uid,))}
    available = [sid for sid, item in STICKERS.items() if item.get('pack')=='rewards'
                 and item.get('unlock')=='challenge_or_shop' and sid not in reserved
                 and f'sticker-{sid}' not in owned]
    for sid in secrets.SystemRandom().sample(available, min(3, len(available))):
        c.execute("INSERT INTO collection_owned VALUES(?,?,'welcome-chest',?)",
                  (uid, f'sticker-{sid}', time.time()))



def two_months(start):
    dt = datetime.fromtimestamp(start, UTC)
    year, month = divmod(dt.year * 12 + dt.month + 1, 12)
    month += 1
    return dt.replace(year=year, month=month,
                      day=min(dt.day, calendar.monthrange(year, month)[1])).timestamp()


def blessing(c, uid):
    if not uid:
        return None
    row = c.execute('SELECT expires FROM creator_blessings WHERE user_id=?', (uid,)).fetchone()
    if not row:
        return None
    left = row[0] - time.time()
    return dict(expires_at=datetime.fromtimestamp(row[0], UTC).isoformat(),
                active=left > 0, days=max(0, math.ceil(round(left, 5) / 86400)))


def welcome_chest(c, uid):
    row = c.execute("""SELECT nickname,welcome_chest FROM users WHERE id=?
        AND NOT EXISTS (SELECT 1 FROM creator_blessings WHERE user_id=?)""",
        (uid, uid)).fetchone()
    if not row:
        return None
    paid = bool(c.execute("SELECT 1 FROM coin_gifts WHERE user_id=? AND gift_id='welcome'", (uid,)).fetchone())
    return dict(user_id=uid, nickname=row['nickname'], loyalty=paid or not row['welcome_chest'],
                months=2, access_only=paid, amount=0 if paid else WELCOME_AMOUNT,
                bronze=0 if paid else WELCOME_BRONZE)


@router.post('/gifts/welcome/claim')
def open_welcome_chest(*, user: User, db: DB):
    uid = user['id']
    with db.db() as c:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('SELECT 1 FROM users WHERE id=?', (uid,)).fetchone():
            raise HTTPException(403, 'welcome_unavailable')
        now = time.time()
        granted = c.execute("INSERT OR IGNORE INTO creator_blessings VALUES(?,?,?)",
                            (uid, now, two_months(now))).rowcount
        inserted = c.execute("INSERT OR IGNORE INTO coin_gifts VALUES(?,'welcome',?,?)",
                             (uid, WELCOME_AMOUNT, time.time())).rowcount
        if inserted:
            c.execute("""INSERT INTO coin_wallets VALUES(?,?)
                ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance""",
                (uid, WELCOME_AMOUNT))
            c.execute("""INSERT INTO bronze_wallets VALUES(?,?)
                ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance""",
                (uid, WELCOME_BRONZE))
            draw_welcome_stickers(c, uid)
        return dict(user_id=uid, balance=balance_in(c, uid), bronze_balance=bronze_balance_in(c, uid),
                    stickers=welcome_stickers(c, uid), bronze_credited=WELCOME_BRONZE if inserted else 0,
                    blessing=blessing(c, uid), blessing_granted=bool(granted),
                    amount_credited=WELCOME_AMOUNT if inserted else 0)


def creator_gift(c, uid):
    row = c.execute("SELECT * FROM coin_gifts WHERE user_id=? AND gift_id='creator-0.3.5'", (uid,)).fetchone()
    return {'id': 'creator-0.3.5', 'version': '0.3.5', 'amount': 100,
            'title': 'Un cadeau du Créateur',
            'minimum_version': '0.3.5',
            'message': 'Merci de faire vivre Mordeviel ! À partir de la version 0.3.5 et dans les suivantes, le Créateur t’offre 100 Lunes d’or, une seule fois par compte. — Logan R.D',
            'claimed': row is not None, 'user_id': uid, 'balance': balance_in(c, uid)}


@router.get('/gifts/0.3.5')
@router.get('/gifts/creator')
def gift_status(*, user: User, db: DB):
    with db.db() as c:
        return {**creator_gift(c, user['id']), 'blessing': blessing(c, user['id']), 'welcome_chest': welcome_chest(c, user['id'])}


@router.post('/gifts/0.3.5/claim')
@router.post('/gifts/creator/claim')
def claim_creator_gift(*, user: User, db: DB):
    with db.db() as c:
        c.execute('BEGIN IMMEDIATE')
        inserted = c.execute("INSERT OR IGNORE INTO coin_gifts VALUES(?,'creator-0.3.5',100,?)", (user['id'], time.time())).rowcount
        if inserted:
            c.execute('INSERT INTO coin_wallets VALUES(?,100) ON CONFLICT(user_id) DO UPDATE SET balance=balance+100', (user['id'],))
        return {**creator_gift(c, user['id']), 'amount_credited': 100 if inserted else 0}


@router.get('/matches/{match_id}')
def match_reward(match_id: str, *, user: User, db: DB):
    with db.db() as c:
        row = c.execute('SELECT * FROM coin_match_rewards WHERE match_id=? AND user_id=?', (match_id, user['id'])).fetchone()
        if not row:
            raise HTTPException(404, 'Le coffre de cette partie n’est pas encore disponible.')
        return receipt(c, row)


@router.post('/matches/{match_id}/claim')
def claim_reward(match_id: str, *, user: User, db: DB):
    # Coins are already credited atomically when the match ends. Opening or
    # skipping the video only acknowledges its presentation, never adds money.
    with db.db() as c:
        c.execute('BEGIN IMMEDIATE')
        row = c.execute('SELECT * FROM coin_match_rewards WHERE match_id=? AND user_id=?', (match_id, user['id'])).fetchone()
        if not row:
            raise HTTPException(404, 'Ce coffre est introuvable pour ton compte.')
        if not row['eligible']:
            raise HTTPException(409, row['reason'])
        c.execute('UPDATE coin_match_rewards SET claimed_at=COALESCE(claimed_at,?) WHERE match_id=? AND user_id=?', (time.time(), match_id, user['id']))
        return receipt(c, c.execute('SELECT * FROM coin_match_rewards WHERE match_id=? AND user_id=?', (match_id, user['id'])).fetchone())
