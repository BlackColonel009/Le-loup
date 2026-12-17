"""Account-bound social graph, private profiles and authoritative match results."""

import hashlib
import secrets
import time
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from .community import Store, authenticated, store

router = APIRouter(prefix="/social", tags=["social"])
User = Annotated[dict, Depends(authenticated)]
Database = Annotated[Store, Depends(store)]


def initialize(db):
    with db.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS social_preferences (
            user_id INTEGER PRIMARY KEY, stats_visibility TEXT NOT NULL DEFAULT 'public',
            invite_emails INTEGER NOT NULL DEFAULT 1, phone_notifications INTEGER NOT NULL DEFAULT 0,
            auto_invite INTEGER NOT NULL DEFAULT 1, last_seen REAL NOT NULL DEFAULT 0,
            game_notification_sound TEXT NOT NULL DEFAULT 'game',
            optout TEXT NOT NULL UNIQUE);
        CREATE TABLE IF NOT EXISTS social_friends (
            low_id INTEGER NOT NULL, high_id INTEGER NOT NULL, sender_id INTEGER NOT NULL,
            status TEXT NOT NULL, created REAL NOT NULL, updated REAL NOT NULL,
            PRIMARY KEY(low_id,high_id));
        CREATE TABLE IF NOT EXISTS social_blocks (
            user_id INTEGER NOT NULL, target_id INTEGER NOT NULL, created REAL NOT NULL,
            PRIMARY KEY(user_id,target_id));
        CREATE TABLE IF NOT EXISTS social_recent (
            user_id INTEGER NOT NULL, target_id INTEGER NOT NULL, played_at REAL NOT NULL,
            games INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(user_id,target_id));
        CREATE TABLE IF NOT EXISTS social_matches (
            match_id TEXT PRIMARY KEY, finished REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS social_match_stats (
            match_id TEXT NOT NULL, user_id INTEGER NOT NULL, wins INTEGER NOT NULL,
            wolf_victims INTEGER NOT NULL, devoured INTEGER NOT NULL, executed INTEGER NOT NULL,
            PRIMARY KEY(match_id,user_id));
        CREATE TABLE IF NOT EXISTS social_bot_match_stats (
            match_id TEXT NOT NULL, user_id INTEGER NOT NULL, wins INTEGER NOT NULL,
            wolf_victims INTEGER NOT NULL, devoured INTEGER NOT NULL, executed INTEGER NOT NULL,
            PRIMARY KEY(match_id,user_id));
        CREATE INDEX IF NOT EXISTS prestige_human ON social_match_stats(user_id,match_id);
        CREATE INDEX IF NOT EXISTS prestige_bot ON social_bot_match_stats(user_id,match_id);
        CREATE TABLE IF NOT EXISTS village_news(
            id INTEGER PRIMARY KEY, winner TEXT NOT NULL, finished REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS prestige_events(
            user_id INTEGER NOT NULL, match_id TEXT NOT NULL, games INTEGER NOT NULL,
            PRIMARY KEY(user_id,match_id));
        CREATE TABLE IF NOT EXISTS prestige_choice(user_id INTEGER PRIMARY KEY, tier INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS social_invitations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, room_id TEXT NOT NULL, code TEXT NOT NULL,
            sender_id INTEGER NOT NULL, target_id INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'active',
            seen INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL, expires REAL NOT NULL,
            UNIQUE(room_id,sender_id,target_id));
        CREATE TABLE IF NOT EXISTS social_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, kind TEXT NOT NULL,
            source_id INTEGER NOT NULL, actor_id INTEGER NOT NULL, created REAL NOT NULL,
            seen INTEGER NOT NULL DEFAULT 0, mail_state TEXT NOT NULL DEFAULT 'none',
            UNIQUE(user_id,kind,source_id,created));
        CREATE TABLE IF NOT EXISTS social_receipts (
            notification_id INTEGER NOT NULL, device_id TEXT NOT NULL,
            PRIMARY KEY(notification_id,device_id));
        CREATE TABLE IF NOT EXISTS social_devices (
            digest TEXT PRIMARY KEY,user_id INTEGER NOT NULL,device_id TEXT NOT NULL,
            expires REAL NOT NULL,UNIQUE(user_id,device_id));
        CREATE INDEX IF NOT EXISTS social_invite_target ON social_invitations(target_id,status);
        CREATE INDEX IF NOT EXISTS social_notification_target ON social_notifications(user_id,seen);
        """)
        # Game engines live only in this process. Old invitations cannot survive restart.
        columns = {r["name"] for r in c.execute("PRAGMA table_info(social_preferences)")}
        if "game_notification_sound" not in columns:
            c.execute("ALTER TABLE social_preferences ADD COLUMN game_notification_sound TEXT NOT NULL DEFAULT 'game'")
        c.execute("UPDATE social_invitations SET status='closed' WHERE status='active'")
        c.execute(
            "UPDATE social_notifications SET mail_state='cancelled' WHERE mail_state='pending'"
        )


def preference(c, uid):
    c.execute(
        "INSERT OR IGNORE INTO social_preferences(user_id,optout) VALUES(?,?)",
        (uid, secrets.token_urlsafe(32)),
    )
    return dict(
        c.execute("SELECT * FROM social_preferences WHERE user_id=?", (uid,)).fetchone()
    )


def blocked(c, a, b):
    return bool(
        c.execute(
            "SELECT 1 FROM social_blocks WHERE (user_id=? AND target_id=?) OR (user_id=? AND target_id=?)",
            (a, b, b, a),
        ).fetchone()
    )


def friends(c, a, b):
    return bool(
        c.execute(
            "SELECT 1 FROM social_friends WHERE low_id=? AND high_id=? AND status='accepted'",
            (min(a, b), max(a, b)),
        ).fetchone()
    ) and not blocked(c, a, b)


def require_target(c, uid):
    if not 0 < uid < 2**63:
        raise HTTPException(404, "Joueur introuvable.")
    row = c.execute(
        "SELECT id,nickname,role,email_verified,banned FROM users WHERE id=?", (uid,)
    ).fetchone()
    if not row or row["banned"] or not row["email_verified"]:
        raise HTTPException(404, "Joueur introuvable.")
    return row


PRESTIGE_LEVELS = (1, 5, 10, 20, 30, 40, 50, 60, 75, 90, 100)


def prestige(c, uid):
    # UNION reconciles old records and makes retries and dual participation idempotent.
    games = c.execute("""
        SELECT COUNT(*) FROM (
            SELECT match_id FROM social_match_stats WHERE user_id=:uid
            UNION SELECT match_id FROM social_bot_match_stats WHERE user_id=:uid
            UNION SELECT match_id FROM challenge_matches WHERE user_id=:uid AND eligible=1
            UNION SELECT match_id FROM coin_match_rewards WHERE user_id=:uid
                AND (eligible=1 OR participant_role='mdj')
        ) WHERE match_id IS NOT NULL AND match_id!=''
    """, {"uid": uid}).fetchone()[0]
    result = progression(games)
    level = result["level"]
    choice = c.execute("SELECT tier FROM prestige_choice WHERE user_id=?", (uid,)).fetchone()
    if choice and choice[0] in PRESTIGE_LEVELS and choice[0] <= level:
        result.update(tier=choice[0], automatic=False)
    return result


def progression(games):
    xp = games * 100
    # Each next level costs 100 XP plus 100 extra per completed decade.
    level, floor = 1, 0
    while level < 100:
        limit = floor + 100 * (1 + (level - 1) // 10)
        if xp < limit:
            break
        level, floor = level + 1, limit
    return dict(xp=xp, level=level, floor=floor, next_xp=limit if level < 100 else None,
                tier=max(t for t in PRESTIGE_LEVELS if t <= level), automatic=True)


@router.post("/prestige/events/{match_id}")
def consume_prestige_event(match_id: str, *, user: User, db: Database):
    with db.db() as c:
        row = c.execute("DELETE FROM prestige_events WHERE user_id=? AND match_id=? RETURNING games",
                        (user["id"], match_id)).fetchone()
        if not row:
            return {}
        return {"before": progression(row[0]-1), "after": progression(row[0])}


class PrestigeChoice(BaseModel):
    tier: int = Field(strict=True, ge=0, le=100)


@router.post("/prestige")
def choose_prestige(body: PrestigeChoice, *, user: User, db: Database):
    uid = user["id"]
    with db.db() as c:
        if body.tier == 0:
            c.execute("DELETE FROM prestige_choice WHERE user_id=?", (uid,))
        elif body.tier in PRESTIGE_LEVELS and body.tier <= prestige(c, uid)["level"]:
            c.execute("INSERT OR REPLACE INTO prestige_choice VALUES(?,?)", (uid, body.tier))
        else:
            raise HTTPException(403, "prestige_locked")
        return prestige(c, uid)


def profile_data(c, viewer, target):
    from .avatars import avatar_in
    person = require_target(c, target)
    pref = preference(c, target)
    is_friend = friends(c, viewer, target)
    mine = viewer == target
    visible = (
        mine
        or not blocked(c, viewer, target)
        and (pref["stats_visibility"] == "public" or is_friend)
    )
    relationship = c.execute(
        "SELECT * FROM social_friends WHERE low_id=? AND high_id=?",
        (min(viewer, target), max(viewer, target)),
    ).fetchone()
    result = {
        "avatar": None if blocked(c, viewer, target) else avatar_in(c, target),
        "id": target,
        "nickname": person["nickname"],
        "verified": person["role"] == "admin",
        "is_self": mine,
        "is_friend": is_friend,
        "stats_visible": visible,
        "blocked_by_me": bool(
            c.execute(
                "SELECT 1 FROM social_blocks WHERE user_id=? AND target_id=?",
                (viewer, target),
            ).fetchone()
        ),
        "relationship": relationship["status"] if relationship else "none",
        "request_incoming": bool(
            relationship
            and relationship["status"] == "pending"
            and relationship["sender_id"] != viewer
        ),
    }
    if visible:
        if is_friend:
            from .presence import status
            result.update(status(c, target))
        result["prestige"] = prestige(c, target)
        result["stats"] = dict(
            c.execute(
                """SELECT COUNT(*) AS games,COALESCE(SUM(wins),0) AS wins,
            COALESCE(SUM(wolf_victims),0) AS wolf_victims,COALESCE(SUM(devoured),0) AS devoured,
            COALESCE(SUM(executed),0) AS executed FROM social_match_stats WHERE user_id=?""",
                (target,),
            ).fetchone()
        )
    if mine:
        from .challenges import pending_count
        from .coins import balance_in, bronze_balance_in
        result['coin_balance'] = balance_in(c, target)
        result['bronze_balance'] = bronze_balance_in(c, target)
        result['challenge_rewards'] = pending_count(c, target)
        result["practice_stats"] = dict(c.execute(
            "SELECT COUNT(*) AS games,COALESCE(SUM(wins),0) AS wins,COALESCE(SUM(wolf_victims),0) AS wolf_victims,COALESCE(SUM(devoured),0) AS devoured,COALESCE(SUM(executed),0) AS executed FROM social_bot_match_stats WHERE user_id=?",
            (target,),
        ).fetchone())
        result["preferences"] = {
            k: pref[k]
            for k in [
                "stats_visibility",
                "invite_emails",
                "phone_notifications",
                "auto_invite",
                "game_notification_sound",
            ]
        }
    return result


@router.get("/profiles/{target}")
def profile(target: int, *, user: User, db: Database):
    with db.db() as c:
        return profile_data(c, user["id"], target)


@router.get("/me")
def my_profile(*, user: User, db: Database):
    with db.db() as c:
        return profile_data(c, user["id"], user["id"])


class Preferences(BaseModel):
    stats_visibility: Literal["public", "friends"] = "public"
    invite_emails: bool = True
    phone_notifications: bool = False
    auto_invite: bool = True
    game_notification_sound: Literal["game", "phone"] | None = None


@router.put("/preferences")
def preferences(data: Preferences, *, user: User, db: Database):
    with db.db() as c:
        previous = preference(c, user["id"])
        c.execute(
            "UPDATE social_preferences SET stats_visibility=?,invite_emails=?,phone_notifications=?,auto_invite=?,game_notification_sound=? WHERE user_id=?",
            (
                data.stats_visibility,
                int(data.invite_emails),
                int(data.phone_notifications),
                int(data.auto_invite),
                data.game_notification_sound or previous["game_notification_sound"],
                user["id"],
            ),
        )
    return {"ok": True}


def public_invitation(c, engine, viewer):
    if not engine or not engine.public_room or not engine.owner_id or getattr(engine, 'daily_theme', None):
        return None
    if engine.owner_id == viewer or viewer in engine.accounts.values():
        return None
    room = room_summary(engine)
    if not room['joinable'] or blocked(c, viewer, engine.owner_id):
        return None
    host = c.execute("""SELECT nickname FROM users JOIN social_preferences ON users.id=user_id
                        WHERE users.id=? AND optout=? AND banned=0 AND email_verified=1""",
                     (engine.owner_id, engine.owner_stamp)).fetchone()
    if not host:
        return None
    return dict(kind='seats', seats=room['capacity']-room['players'], theme=room['environment'],
                room_id=engine.social_id, host=host['nickname'], created=engine.opened_at)


@router.get('/village/{room_id}')
def resolve_village_room(room_id: str, request: Request, *, user: User, db: Database):
    rooms = request.app.state.rooms
    with db.db() as c:
        for code in list(rooms.engines):
            engine = rooms.get(code)
            if engine and engine.social_id == room_id and public_invitation(c, engine, user['id']):
                return {'code': code}
    raise HTTPException(404, 'room_unavailable')


def village_news(c, rooms, viewer):
    news = []
    for code in reversed(list(rooms.engines)):
        invitation = public_invitation(c, rooms.get(code), viewer)
        if invitation:
            news.append(invitation)
        if len(news) >= 3:
            break
    for row in c.execute("SELECT id,winner,finished FROM village_news WHERE finished>? ORDER BY id DESC LIMIT 3",
                         (time.time()-600,)):
        kind = row['winner']
        item = dict(kind=kind,created=row['finished'],event_id=row['id'])
        if kind.startswith('title-'):
            item.update(kind='title',level=int(kind[6:]))
        news.append(item)
    return news


@router.get("/summary")
def summary(request: Request, *, user: User, db: Database):
    from .coins import balance_in
    expire_invitations(db, request.app.state.rooms)
    with db.db() as c:
        from .avatars import avatar_in
        from .challenges import pending_count
        preference(c, user["id"])
        pending = sum(
            1
            for r in c.execute(
                "SELECT f.sender_id FROM social_friends f JOIN users u ON u.id=f.sender_id WHERE f.status='pending' AND f.sender_id!=? AND (f.low_id=? OR f.high_id=?) AND u.banned=0 AND u.email_verified=1",
                (user["id"], user["id"], user["id"]),
            ).fetchall()
            if not blocked(c, user["id"], r["sender_id"])
        )
        invitations = c.execute(
            "SELECT COUNT(*) FROM social_invitations WHERE target_id=? AND status='active'",
            (user["id"],),
        ).fetchone()[0]
        return {
            "user_id": user["id"],
            "nickname": user["nickname"],
            "avatar": avatar_in(c, user["id"]),
            "prestige": prestige(c, user["id"]),
            "village_news": village_news(c, request.app.state.rooms, user["id"]),
            "friend_requests": pending,
            "challenge_rewards": pending_count(c, user['id']),
            "coin_balance": balance_in(c, user['id']),
            "invitations": invitations,
            "phone_notifications": bool(
                preference(c, user["id"])["phone_notifications"]
            ),
            "game_notification_sound": preference(c, user["id"])["game_notification_sound"],
        }


@router.get('/players/search')
def search_players(*, user: User, db: Database, q: str = Query(min_length=2, max_length=24)):
    from .avatars import avatar_in
    query = q.strip().casefold()
    if len(query) < 2:
        return {'players': []}
    uid = user['id']
    db.limit(('friend-search', uid), 60, 60)
    with db.db() as c:
        rows = c.execute('''SELECT u.id,u.nickname,u.role,f.status,f.sender_id FROM users u
            LEFT JOIN social_friends f ON f.low_id=MIN(u.id,?) AND f.high_id=MAX(u.id,?)
            WHERE u.id!=? AND u.banned=0 AND u.email_verified=1 AND INSTR(u.name_key,?)>0
            AND NOT EXISTS (SELECT 1 FROM social_blocks b
                WHERE (b.user_id=? AND b.target_id=u.id) OR (b.user_id=u.id AND b.target_id=?))
            ORDER BY CASE WHEN u.name_key=? THEN 0 WHEN INSTR(u.name_key,?)=1 THEN 1 ELSE 2 END,
                u.name_key,u.id LIMIT 20''', (uid, uid, uid, query, uid, uid, query, query)).fetchall()
        return {'players': [{
            'id': row['id'], 'nickname': row['nickname'], 'avatar': avatar_in(c, row['id']),
            'verified': row['role'] == 'admin', 'is_friend': row['status'] == 'accepted',
            'relationship': row['status'] or 'none',
            'request_incoming': row['status'] == 'pending' and row['sender_id'] != uid,
        } for row in rows]}


@router.get("/friends")
def friend_list(*, user: User, db: Database):
    from .presence import status
    with db.db() as c:
        rows = c.execute(
            """SELECT f.*,u.id,u.nickname,u.role,p.last_seen FROM social_friends f
            JOIN users u ON u.id=CASE WHEN f.low_id=? THEN f.high_id ELSE f.low_id END
            LEFT JOIN social_preferences p ON p.user_id=u.id
            WHERE (f.low_id=? OR f.high_id=?) AND f.status IN ('accepted','pending') AND u.banned=0 ORDER BY f.updated DESC LIMIT 200""",
            (user["id"], user["id"], user["id"]),
        ).fetchall()
        return {
            "friends": [
                {
                    "id": r["id"],
                    "nickname": r["nickname"],
                    "verified": r["role"] == "admin",
                    "status": r["status"],
                    "incoming": r["sender_id"] != user["id"],
                    **(status(c, r["id"]) if r["status"] == "accepted" else {}),
                }
                for r in rows
                if not blocked(c, user["id"], r["id"])
            ]
        }


@router.get("/recent")
def recent(*, user: User, db: Database):
    with db.db() as c:
        rows = c.execute(
            "SELECT r.*,u.nickname FROM social_recent r JOIN users u ON u.id=r.target_id WHERE r.user_id=? AND u.banned=0 ORDER BY r.played_at DESC LIMIT 100",
            (user["id"],),
        ).fetchall()
        return {
            "players": [
                {
                    "id": r["target_id"],
                    "nickname": r["nickname"],
                    "played_at": r["played_at"],
                    "games": r["games"],
                    "is_friend": friends(c, user["id"], r["target_id"]),
                }
                for r in rows
                if not blocked(c, user["id"], r["target_id"])
            ]
        }


class FriendAction(BaseModel):
    action: Literal["request", "accept", "decline", "cancel", "remove"]


@router.post("/friends/{target}")
def friend_action(target: int, data: FriendAction, *, user: User, db: Database):
    uid = user["id"]
    if uid == target:
        raise HTTPException(422, "Tu ne peux pas t’ajouter toi-même.")
    now = time.time()
    with db.db() as c:
        c.execute("BEGIN IMMEDIATE")
        require_target(c, target)
        if blocked(c, uid, target):
            raise HTTPException(403, "Cette relation est indisponible.")
        low, high = min(uid, target), max(uid, target)
        row = c.execute(
            "SELECT * FROM social_friends WHERE low_id=? AND high_id=?", (low, high)
        ).fetchone()
        if data.action == "request":
            db.limit(("friend-request", uid), 20, 86400)
            if row and row["status"] in ["pending", "accepted"]:
                raise HTTPException(409, "Une demande ou une amitié existe déjà.")
            if row and now - row["updated"] < 86400:
                raise HTTPException(429, "Attends avant de renouveler cette demande.")
            c.execute(
                "INSERT OR REPLACE INTO social_friends VALUES(?,?,?,'pending',?,?)",
                (low, high, uid, now, now),
            )
            c.execute(
                "INSERT INTO social_notifications(user_id,kind,source_id,actor_id,created) VALUES(?,'friend',?,?,?)",
                (target, uid, uid, now),
            )
        elif data.action == "accept":
            if not row or row["status"] != "pending" or row["sender_id"] == uid:
                raise HTTPException(409, "Aucune demande reçue à accepter.")
            c.execute(
                "UPDATE social_friends SET status='accepted',updated=? WHERE low_id=? AND high_id=?",
                (now, low, high),
            )
        elif data.action in ["decline", "cancel"]:
            if (
                not row
                or row["status"] != "pending"
                or (data.action == "cancel") != (row["sender_id"] == uid)
            ):
                raise HTTPException(409, "Demande indisponible.")
            c.execute(
                "UPDATE social_friends SET status='declined',updated=? WHERE low_id=? AND high_id=?",
                (now, low, high),
            )
        else:
            c.execute(
                "UPDATE social_friends SET status='removed',updated=? WHERE low_id=? AND high_id=?",
                (now, low, high),
            )
        if data.action != "request":
            c.execute(
                "UPDATE social_notifications SET seen=1 WHERE kind='friend' AND ((user_id=? AND actor_id=?) OR (user_id=? AND actor_id=?))",
                (uid, target, target, uid),
            )
    return {"ok": True}


class BlockAction(BaseModel):
    blocked: bool


@router.put("/blocks/{target}")
def block(target: int, data: BlockAction, *, user: User, db: Database):
    if target == user["id"]:
        raise HTTPException(422, "Action impossible sur ton compte.")
    with db.db() as c:
        require_target(c, target)
        if data.blocked:
            c.execute(
                "INSERT OR IGNORE INTO social_blocks VALUES(?,?,?)",
                (user["id"], target, time.time()),
            )
            c.execute(
                "UPDATE social_friends SET status='removed',updated=? WHERE low_id=? AND high_id=?",
                (time.time(), min(target, user["id"]), max(target, user["id"])),
            )
            c.execute(
                "UPDATE social_invitations SET status='cancelled' WHERE status='active' AND ((sender_id=? AND target_id=?) OR (sender_id=? AND target_id=?))",
                (user["id"], target, target, user["id"]),
            )
        else:
            c.execute(
                "DELETE FROM social_blocks WHERE user_id=? AND target_id=?",
                (user["id"], target),
            )
    return {"ok": True}


def room_summary(engine):
    snapshot = engine.snapshot
    phase = snapshot.get("phase", "lobby")
    count = len(snapshot.get("players", []))
    return {
        "code": snapshot["code"],
        "room_id": engine.social_id,
        "title": engine.title,
        "host": snapshot.get("host", "MDJ"),
        "owner_id": engine.owner_id,
        "theme": snapshot.get("pack_label", snapshot.get("visual_pack", "classic")),
        "environment": snapshot.get("visual_pack", "classic"),
        "players": count,
        "capacity": snapshot.get('capacity', 20),
        "phase": phase,
        "joinable": phase == "lobby"
        and not snapshot.get("locked", False)
        and count < snapshot.get('capacity', 20),
        "public": engine.public_room,
    }


@router.get("/rooms")
def public_rooms(request: Request, *, user: User, db: Database):
    result = []
    with db.db() as c:
        for code in list(request.app.state.rooms.engines):
            engine = request.app.state.rooms.get(code)
            if (
                engine
                and engine.public_room
                and (not engine.owner_id or not blocked(c, user["id"], engine.owner_id))
            ):
                result.append(room_summary(engine))
                if getattr(engine, 'daily_theme', None):
                    from .daily_rooms import entry, metadata
                    daily = metadata(engine)
                    used = entry(db, user['id'], engine.daily_theme)
                    daily['available_today'] = not used or used['state'] == 'waiting'
                    result[-1]['auto_mdj'] = daily
                    if not daily['available_today']:
                        result[-1]['joinable'] = False
    return {"rooms": result[:100]}


def invite(db, engine, sender, target):
    now = time.time()
    if engine.closed or engine.snapshot.get("phase") != "lobby":
        raise HTTPException(409, "Le salon ne reçoit plus d’invitations.")
    with db.db() as c:
        c.execute("BEGIN IMMEDIATE")
        require_target(c, target)
        if not friends(c, sender, target):
            raise HTTPException(403, "Invitations réservées aux amis.")
        if c.execute(
            "SELECT 1 FROM social_invitations WHERE room_id=? AND sender_id=? AND target_id=?",
            (engine.social_id, sender, target),
        ).fetchone():
            return
        # One invitation per pair per half-hour, including newly recreated rooms.
        if c.execute(
            "SELECT 1 FROM social_invitations WHERE sender_id=? AND target_id=? AND created>?",
            (sender, target, now - 1800),
        ).fetchone():
            raise HTTPException(429, "Cet ami a déjà été invité récemment.")
        row = c.execute(
            "INSERT INTO social_invitations(room_id,code,sender_id,target_id,created,expires) VALUES(?,?,?,?,?,?)",
            (
                engine.social_id,
                engine.snapshot["code"],
                sender,
                target,
                now,
                now + 7200,
            ),
        )
        preference(c, target)
        c.execute(
            "INSERT INTO social_notifications(user_id,kind,source_id,actor_id,created,mail_state) VALUES(?,'invitation',?,?,?,'pending')",
            (target, row.lastrowid, sender, now),
        )


def invite_friends(db, engine):
    if not engine.owner_id:
        return
    with db.db() as c:
        pref = preference(c, engine.owner_id)
        targets = [
            r[0]
            for r in c.execute(
                "SELECT CASE WHEN low_id=? THEN high_id ELSE low_id END FROM social_friends WHERE status='accepted' AND (low_id=? OR high_id=?) LIMIT 200",
                (engine.owner_id, engine.owner_id, engine.owner_id),
            )
        ]
    if pref["auto_invite"]:
        for target in targets:
            try:
                invite(db, engine, engine.owner_id, target)
            except HTTPException:
                pass


class InviteAction(BaseModel):
    target_id: int = Field(gt=0)


@router.post("/rooms/{code}/invitations")
def send_invite(
    code: str, data: InviteAction, request: Request, *, user: User, db: Database
):
    engine = request.app.state.rooms.get(code)
    if not engine or engine.owner_id != user["id"]:
        raise HTTPException(403, "Seul le MDJ peut inviter dans ce salon.")
    with db.db() as c:
        if preference(c, user["id"])["optout"] != engine.owner_stamp:
            raise HTTPException(403, "Ce salon appartient à un ancien compte.")
    db.limit(("invite", user["id"]), 200, 3600)
    invite(db, engine, user["id"], data.target_id)
    return {"ok": True}


def expire_invitations(db, rooms):
    with db.db() as c:
        c.execute(
            "UPDATE social_invitations SET status='cancelled' WHERE status='active' AND sender_id IN (SELECT id FROM users WHERE banned=1)"
        )
        for row in c.execute(
            "SELECT DISTINCT room_id,code FROM social_invitations WHERE status='active'"
        ).fetchall():
            engine = rooms.get(row["code"])
            status = (
                "closed"
                if not engine or engine.social_id != row["room_id"]
                else "started"
                if engine.snapshot.get("phase") != "lobby"
                else None
            )
            if status:
                c.execute(
                    "UPDATE social_invitations SET status=? WHERE room_id=? AND status='active'",
                    (status, row["room_id"]),
                )
        c.execute(
            "UPDATE social_invitations SET status='expired' WHERE status='active' AND expires<?",
            (time.time(),),
        )


@router.get("/invitations")
def invitations(request: Request, *, user: User, db: Database):
    expire_invitations(db, request.app.state.rooms)
    with db.db() as c:
        rows = c.execute(
            "SELECT i.*,u.nickname FROM social_invitations i JOIN users u ON u.id=i.sender_id WHERE target_id=? ORDER BY created DESC LIMIT 100",
            (user["id"],),
        ).fetchall()
        result = []
        for r in rows:
            engine = request.app.state.rooms.get(r["code"])
            entry = {
                k: r[k]
                for k in ["id", "nickname", "status", "seen", "created", "expires"]
            }
            if r["status"] == "active" and engine and engine.social_id == r["room_id"]:
                entry["room"] = room_summary(engine)
            result.append(entry)
    return {"invitations": result}


@router.post("/invitations/{invite_id}/seen")
def invitation_seen(invite_id: int, *, user: User, db: Database):
    with db.db() as c:
        c.execute(
            "UPDATE social_invitations SET seen=1 WHERE id=? AND target_id=?",
            (invite_id, user["id"]),
        )
        c.execute(
            "UPDATE social_notifications SET seen=1 WHERE user_id=? AND kind='invitation' AND source_id=?",
            (user["id"], invite_id),
        )
    return {"ok": True}


@router.post("/invitations/{invite_id}/decline")
def decline_invitation(invite_id: int, *, user: User, db: Database):
    with db.db() as c:
        c.execute(
            "UPDATE social_invitations SET status='declined',seen=1 WHERE id=? AND target_id=? AND status='active'",
            (invite_id, user["id"]),
        )
        c.execute(
            "UPDATE social_notifications SET seen=1 WHERE user_id=? AND kind='invitation' AND source_id=?",
            (user["id"], invite_id),
        )
    return {"ok": True}


def notification_active(c, n):
    actor = c.execute(
        "SELECT banned,email_verified FROM users WHERE id=?", (n["actor_id"],)
    ).fetchone()
    if not actor or actor["banned"] or not actor["email_verified"]:
        return False
    if n["seen"] or blocked(c, n["user_id"], n["actor_id"]):
        return False
    if n["kind"] == "invitation":
        return bool(
            c.execute(
                "SELECT 1 FROM social_invitations WHERE id=? AND target_id=? AND status='active' AND expires>?",
                (n["source_id"], n["user_id"], time.time()),
            ).fetchone()
        )
    if n["kind"] == "presence":
        from .presence import alert_active
        return alert_active(c, n)
    if n['kind'] == 'message':
        return friends(c, n['user_id'], n['actor_id']) and bool(c.execute('''
            SELECT 1 FROM friend_chat_messages m JOIN friend_chat_windows w
                ON w.low_id=m.low_id AND w.high_id=m.high_id
            WHERE m.id=? AND m.sender_id=? AND (m.low_id=? OR m.high_id=?) AND w.expires>?
                AND m.id>COALESCE((SELECT last_id FROM friend_chat_reads WHERE user_id=? AND friend_id=?),0)
            ''', (n['source_id'], n['actor_id'], n['user_id'], n['user_id'], time.time(), n['user_id'], n['actor_id'])).fetchone())
    return bool(
        c.execute(
            "SELECT 1 FROM social_friends WHERE low_id=? AND high_id=? AND status='pending' AND sender_id=?",
            (
                min(n["user_id"], n["actor_id"]),
                max(n["user_id"], n["actor_id"]),
                n["actor_id"],
            ),
        ).fetchone()
    )


@router.get("/notifications/pending")
def notifications(request: Request, device_id: str, *, user: User, db: Database):
    if len(device_id) != 32 or any(ch not in "0123456789abcdef" for ch in device_id):
        raise HTTPException(422, "Appareil invalide.")
    expire_invitations(db, request.app.state.rooms)
    with db.db() as c:
        pref = preference(c, user["id"])
        rows = c.execute(
            "SELECT n.*,u.nickname FROM social_notifications n JOIN users u ON u.id=n.actor_id WHERE n.user_id=? ORDER BY n.id DESC LIMIT 200",
            (user["id"],),
        ).fetchall()
        pending = []
        cancelled = []
        for n in rows:
            if not notification_active(c, n):
                cancelled.append(n["id"])
                continue
            if (
                pref["phone_notifications"]
                and not c.execute(
                    "SELECT 1 FROM social_receipts WHERE notification_id=? AND device_id=?",
                    (n["id"], device_id),
                ).fetchone()
            ):
                message = c.execute('SELECT text FROM friend_chat_messages WHERE id=?', (n['source_id'],)).fetchone() if n['kind'] == 'message' else None
                pending.append(
                    {
                        "id": n["id"],
                        "kind": n["kind"],
                        'friend_id': n['actor_id'] if n['kind'] == 'message' else None,
                        'payload': f"chat:{n['actor_id']}" if n['kind'] == 'message' else n['kind'],
                        "title": {
                            "presence": "Un ami a rejoint le village",
                            "invitation": "Le village vous attend",
                            'message': f"Message de {n['nickname']}",
                        }.get(n["kind"], "Une nouvelle amitié ?"),
                        "body": {
                            "presence": f"{n['nickname']} s’est connecté à Mordeviel.",
                            "invitation": f"{n['nickname']} vous invite à jouer.",
                            'message': 'Un sticker vous attend.' if message and message['text'].startswith('[[sticker:') else message['text'] if message else '',
                        }.get(n["kind"], f"{n['nickname']} souhaite devenir votre ami."),
                    }
                )
        return {
            "notifications": pending[:30],
            "cancelled_ids": cancelled,
            "enabled": bool(pref["phone_notifications"]),
        }


class Receipt(BaseModel):
    device_id: str = Field(pattern=r"^[a-f0-9]{32}$")


@router.post("/devices")
def register_device(data: Receipt, *, user: User, db: Database):
    db.limit(("social-device", user["id"]), 30, 3600)
    token = secrets.token_urlsafe(32)
    with db.db() as c:
        c.execute("DELETE FROM social_devices WHERE expires<?", (time.time(),))
        count = c.execute(
            "SELECT COUNT(*) FROM social_devices WHERE user_id=?", (user["id"],)
        ).fetchone()[0]
        existing = c.execute(
            "SELECT 1 FROM social_devices WHERE user_id=? AND device_id=?",
            (user["id"], data.device_id),
        ).fetchone()
        if count >= 10 and not existing:
            raise HTTPException(429, "Trop d’appareils associés.")
        c.execute(
            "DELETE FROM social_devices WHERE user_id=? AND device_id=?",
            (user["id"], data.device_id),
        )
        c.execute(
            "INSERT INTO social_devices VALUES(?,?,?,?)",
            (
                hashlib.sha256(token.encode()).hexdigest(),
                user["id"],
                data.device_id,
                time.time() + 30 * 86400,
            ),
        )
    return {
        "background_token": token,
        "expires_at": time.time() + 30 * 86400,
        "user_id": user["id"],
    }


def device_identity(request: Request, db):
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    with db.db() as c:
        device = c.execute(
            "SELECT d.*,u.banned,u.email_verified FROM social_devices d JOIN users u ON u.id=d.user_id WHERE digest=? AND expires>?",
            (hashlib.sha256(token.encode()).hexdigest(), time.time()),
        ).fetchone()
    if not device or device["banned"] or not device["email_verified"]:
        raise HTTPException(401, "Appareil déconnecté.")
    return device


@router.get("/device/notifications")
def device_notifications(request: Request, *, db: Database):
    device = device_identity(request, db)
    return notifications(
        request, device["device_id"], user={"id": device["user_id"]}, db=db
    )


@router.delete("/device")
def revoke_background_device(request: Request, *, db: Database):
    device = device_identity(request, db)
    with db.db() as c:
        c.execute("DELETE FROM social_devices WHERE digest=?", (device["digest"],))
    return {"ok": True}


@router.post("/device/notifications/{notification_id}/delivered")
def device_delivered(notification_id: int, request: Request, *, db: Database):
    device = device_identity(request, db)
    return notification_delivered(
        notification_id,
        Receipt(device_id=device["device_id"]),
        user={"id": device["user_id"]},
        db=db,
    )


@router.delete("/devices/{device_id}")
def revoke_device(device_id: str, *, user: User, db: Database):
    with db.db() as c:
        c.execute(
            "DELETE FROM social_devices WHERE user_id=? AND device_id=?",
            (user["id"], device_id),
        )
    return {"ok": True}


@router.post("/notifications/{notification_id}/delivered")
def notification_delivered(
    notification_id: int, data: Receipt, *, user: User, db: Database
):
    with db.db() as c:
        if c.execute(
            "SELECT 1 FROM social_notifications WHERE id=? AND user_id=?",
            (notification_id, user["id"]),
        ).fetchone():
            c.execute(
                "INSERT OR IGNORE INTO social_receipts VALUES(?,?)",
                (notification_id, data.device_id),
            )
    return {"ok": True}


def claim_player(db, engine, player_id, user_id):
    existing = engine.accounts.get(player_id)
    if existing is not None and existing != user_id:
        raise ValueError("Reconnecte-toi avec le compte associé à cette place.")
    if user_id is not None:
        with db.db() as c:
            stamp = preference(c, user_id)["optout"]
        if (
            player_id in engine.account_stamps
            and engine.account_stamps[player_id] != stamp
        ):
            raise ValueError("Compte associé indisponible.")
        if user_id in engine.accounts.values() and existing != user_id:
            raise ValueError("Ce compte occupe déjà une place dans ce salon.")
        if engine.owner_id == user_id:
            raise ValueError("Le MDJ ne peut pas occuper une place de joueur.")
        engine.accounts[player_id] = user_id
        engine.account_stamps[player_id] = stamp
        with db.db() as c:
            c.execute(
                "UPDATE social_invitations SET status='accepted',seen=1 WHERE room_id=? AND target_id=? AND status='active'",
                (engine.social_id, user_id),
            )


def sync_match(db, engine):
    game = engine.snapshot.get("game") or {}
    if engine.snapshot.get("phase") == "lobby":
        return
    with db.db() as c:
        from . import challenges
        challenges.capture_events(c, engine)
        valid_accounts = {}
        for player, uid in engine.accounts.items():
            current = c.execute(
                "SELECT optout FROM social_preferences WHERE user_id=?", (uid,)
            ).fetchone()
            if current and current["optout"] == engine.account_stamps.get(player):
                valid_accounts[player] = uid
        participants = set(valid_accounts.values())
        owner = (
            c.execute(
                "SELECT optout FROM social_preferences WHERE user_id=?",
                (engine.owner_id,),
            ).fetchone()
            if engine.owner_id
            else None
        )
        if owner and owner["optout"] == engine.owner_stamp:
            participants.add(engine.owner_id)
        if not engine.recent_saved:
            for uid in participants:
                for other in participants - {uid}:
                    c.execute(
                        "INSERT INTO social_recent VALUES(?,?,?,1) ON CONFLICT(user_id,target_id) DO UPDATE SET played_at=excluded.played_at,games=games+1",
                        (uid, other, time.time()),
                    )
            engine.recent_saved = True
        practice = engine.snapshot.get("has_bots") or engine.snapshot.get("test_mode")
        if game.get("phase") != "ended" or not game.get("history"):
            return
        c.execute("BEGIN IMMEDIATE" if not c.in_transaction else "SELECT 1")
        if c.execute(
            "SELECT 1 FROM social_matches WHERE match_id=?", (engine.social_id,)
        ).fetchone():
            return
        c.execute(
            "INSERT INTO social_matches VALUES(?,?)", (engine.social_id, time.time())
        )
        if getattr(engine, 'public_room', False) and not practice and game.get('winner') in ('village','wolves'):
            c.execute("DELETE FROM village_news WHERE finished<?", (time.time()-600,))
            c.execute("INSERT INTO village_news(winner,finished) VALUES(?,?)", (game['winner'],time.time()))
        history = game["history"]
        winners = set(game.get("winner_ids", []))
        wolf_roles = {"werewolf", "alpha_wolf", "white_wolf", "wolf_father"}
        for player, uid in valid_accounts.items():
            if not c.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone():
                continue
            challenges.ensure_user(c, uid)
            deaths = [
                e
                for e in history
                if e.get("kind") == "death" and e.get("target") == player
            ]
            kills = set()
            for death in (
                e
                for e in history
                if e.get("kind") == "death"
                and e.get("source_cause", e.get("cause")) in ["night", "white_wolf"]
            ):
                actions = [
                    e
                    for e in history
                    if e.get("kind") == "action"
                    and e.get("actor") == player
                    and e.get("night") == death.get("night")
                    and e.get("action")
                    in ["wolves.choose", "alpha.choose", "white_wolf.choose"]
                    and (e.get("camp") == "wolves" or e.get("role") in wolf_roles)
                ]
                last = {}
                for action in actions:
                    last[action["action"]] = action
                if any(
                    death.get("redirected_from", death["target"]) == a.get("target")
                    or death.get("redirected_from", death["target"])
                    in a.get("targets", [])
                    for a in last.values()
                ):
                    kills.add((death.get("night"), death["target"]))
            table = "social_bot_match_stats" if practice else "social_match_stats"
            c.execute(
                f"INSERT INTO {table} VALUES(?,?,?,?,?,?)",
                (
                    engine.social_id,
                    uid,
                    int(player in winners),
                    len(kills),
                    int(
                        any(
                            e.get("source_cause", e.get("cause"))
                            in ["night", "white_wolf"]
                            for e in deaths
                        )
                    ),
                    int(any(e.get("cause") == "vote" for e in deaths)),
                ),
            )
        challenges.record_match(c, engine, valid_accounts, practice,
                                host_id=engine.owner_id if owner and owner['optout'] == engine.owner_stamp else None)
        from . import coins
        coins.record_match(c, engine, valid_accounts, practice,
                           host_id=engine.owner_id if owner and owner['optout'] == engine.owner_stamp else None)
        # Save the earned milestone independently of the currently equipped title.
        for uid in set(valid_accounts.values()) | {engine.owner_id}:
            if uid is None:
                continue
            if not c.execute("""SELECT 1 FROM coin_match_rewards WHERE match_id=? AND user_id=?
                    AND (eligible=1 OR participant_role='mdj')""", (engine.social_id, uid)).fetchone():
                continue
            games = prestige(c, uid)["xp"] // 100
            if games:
                after = progression(games)
                if (getattr(engine, 'public_room', False) and not practice
                        and after['tier'] != progression(games-1)['tier']
                        and preference(c, uid)['stats_visibility']=='public'):
                    c.execute("INSERT INTO village_news(winner,finished) VALUES(?,?)",
                              (f"title-{after['tier']}",time.time()))
                c.execute("INSERT OR IGNORE INTO prestige_events VALUES(?,?,?)",
                          (uid, engine.social_id, games))


def close_room(db, engine):
    with db.db() as c:
        c.execute(
            "UPDATE social_invitations SET status='closed' WHERE room_id=? AND status='active'",
            (engine.social_id,),
        )
