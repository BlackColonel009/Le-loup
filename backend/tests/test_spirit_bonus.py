from types import SimpleNamespace
from mordeviel_api import coins
from .test_challenges import api as api
from .test_social import account


def test_private_bonus_once(api):
    ids = [account(api, n)[0] for n in ('GhostOne', 'GhostTwo', 'AliveOne')]
    game = dict(phase='ended', history=[{'kind': 'deal'}], night=2,
                alive_ids=['c'], dealt_roles=dict.fromkeys('abc', 'villager'))
    engine = SimpleNamespace(social_id='spirit-test', snapshot=dict(
        game=game, game_host={'spirit_bonus': {'a': 10, 'b': 999, 'c': 5}}))
    with api.app.state.community.db() as c:
        before = [coins.bronze_balance_in(c, uid) for uid in ids]
        for _ in range(2):
            coins.record_match(c, engine, dict(zip('abc', ids)), False)
        row = c.execute('SELECT * FROM coin_match_rewards WHERE match_id=? AND user_id=?',
                        (engine.social_id, ids[0])).fetchone()
        assert coins.receipt(c, row)['spirit_bonus'] == 10
        assert [coins.bronze_balance_in(c, uid) - n for uid, n in zip(ids, before)] == [10, 0, 0]
