from .test_social import account, api


def test_prestige_history(api):
    uid, headers, _ = account(api, 'OldWolf')
    def read():
        return api.get('/social/me', headers=headers).json()['prestige']

    def equip(tier):
        return api.post('/social/prestige', headers=headers, json={'tier': tier})

    assert read()['level'] == 1
    assert equip(5).status_code == 403
    with api.app.state.community.db() as c:
        c.execute("INSERT INTO social_match_stats VALUES('a',?,1,0,0,0)", (uid,))
        c.execute("INSERT INTO social_bot_match_stats VALUES('b',?,0,0,0,0)", (uid,))
        for match in ['a', 'c']:
            c.execute("INSERT INTO challenge_matches VALUES(?,?,'room',0,1,'','{}')", (match, uid))
        c.execute('''INSERT INTO coin_match_rewards
            (match_id,user_id,amount,won,theme,nights,eligible,reason,created,participant_role)
            VALUES('d',?,10,0,'classic',1,1,'',0,'mdj')''', (uid,))
    assert read()['xp'] == 400
    assert read()['tier'] == 5
    assert equip(1).status_code == 200
    assert read()['tier'] == 1
    assert equip(2).status_code == 403
    with api.app.state.community.db() as c:
        c.executemany("INSERT INTO social_match_stats VALUES(?,?,1,0,0,0)",
                      [(str(i), uid) for i in range(536)])
    assert read()['level'] == 100
    assert read()['tier'] == 1
    assert equip(0).json()['tier'] == 100
    assert read()['next_xp'] is None

def test_all_prestige_thresholds():
    from mordeviel_api.social import prestige, PRESTIGE_LEVELS

    class History:
        def execute(self, sql, params):
            self.row = (self.games,) if "COUNT(*)" in sql else None
            return self

        def fetchone(self):
            return self.row

    history = History()
    thresholds = [[1,0],[5,4],[10,9],[20,28],[30,57],[40,96],[50,145],[60,204],[75,312],[90,441],[100,540]]
    assert tuple(t for t, _ in thresholds) == PRESTIGE_LEVELS
    for level, games in thresholds:
        history.games = games
        result = prestige(history, 1)
        assert result['tier'] == result['level'] == level
        assert result['floor'] == games * 100
        if games:
            history.games -= 1
            assert prestige(history, 1)['tier'] < level

def test_event_consumed_once_for_owner(api):
    uid, headers, _ = account(api, 'SageWolf')
    _, other, _ = account(api, 'OtherWolf')
    with api.app.state.community.db() as c:
        c.execute("INSERT INTO prestige_events VALUES(?, 'final', 540)", (uid,))
    url = '/social/prestige/events/final'
    assert api.post(url, headers=other).json() == {}
    result = api.post(url, headers=headers).json()
    assert result['before']['level'] == 99
    assert result['after']['tier'] == 100
    assert api.post(url, headers=headers).json() == {}
