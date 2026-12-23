from types import SimpleNamespace
import pytest
from .test_challenges import api as api
from .test_social import account
from mordeviel_api import meregrand_rooms as rooms, meregrand_economy as eco
from mordeviel_api.coins import bronze_balance_in


def test_bronze_and_loot(api):
    accounts = [account(api,n) for n in ('Rubine','Pelerine','Edgard')]
    ids = [entry[0] for entry in accounts]
    db = api.app.state.community
    with db.db() as c:
        for i, key in enumerate(('pomme_rouge','canne')):
            c.execute('INSERT INTO meregrand_purchases VALUES(?,?,?,?,?,?)',
                      (ids[0], str(i), key, 'bronze', 2, 0))
        v = eco.prepare(c, ids[0], [0]*4+[1]+[0]*5)
        with pytest.raises(ValueError):
            eco.prepare(c, ids[0], [0]*4+[2]+[0]*5)
    a, b = eco.Bag(), eco.Bag()
    assert v.earn('coffre1', 109)
    assert not v.earn('coffre1', 109)
    assert v.spend(8)
    assert v.claim('victime', a, 'A') == (25,'pomme_rouge')
    assert v.claim('victime', a, 'A') is None
    assert v.claim('victime', b, 'B') == (25,'pomme_rouge')
    seats = {str(uid):dict(Name=str(uid),account_id=uid,Observer=False,role=1,
                           eliminated=bag is v,bag=bag) for uid,bag in zip(ids,(v,a,b))}
    room = dict(match_id='test',started_at=0,phase=11,winner=1,seats=seats)
    for _ in range(2):
        room['recorded']=False
        rooms._persist_finished_match(SimpleNamespace(app=api.app),room)
        assert room['recorded']
    with db.db() as c:
        assert [bronze_balance_in(c,uid) for uid in ids] == [76,25,0]
        assert eco.owned(c, ids[0]) == [dict(product='canne', quantity=1)]
        assert eco.owned(c, ids[1]) == [dict(product='pomme_rouge', quantity=1)]
        assert not eco.owned(c, ids[2])
    for i, expected in enumerate([(76,0),(0,25),(0,0)]):
        data = api.get("/api/meregrand/rooms/profile", headers=accounts[i][1]).json()
        summary = data["recent"][0]["settlement"]
        assert (summary["earned"],summary["loot"]) == expected
        assert data["bronze"] == sum(expected)


def test_second_death_and_copies():
    v, a, b, c = (eco.Bag() for _ in range(4))
    v.items.append(('canne','profile'))
    v.earn('test', 160)
    v.claim('V', a, 'A')
    v.claim('V', b, 'B')
    assert a.claim('A', c, 'C') == (10,'canne')
    assert not a.result(False)['won'] and not a.result(False)['loot']
    assert c.result(True)['won']==['canne']
    assert c.result(True)['loot']==10
    assert b.claim('B', c, 'C') == (0,'canne')
    assert c.result(True)['won']==['canne']


def test_personal_bronze_without_pillage():
    bag = eco.Bag()
    bag.earn('a', 40)
    bag.items.append(('pomme_verte','profile'))
    assert bag.result(False)['earned']==40
    assert not bag.result(False)['lost']
    assert bag.consume('pomme_verte')
    assert bag.result(True)['consumed']==['pomme_verte']




def test_live_room_bags(api):
    import time
    from .test_meregrand_rooms import command, headers
    rooms._rooms.clear()
    rooms._attempts.clear()
    users = [account(api, name) for name in ('Lilas', 'Roman', 'Edgard')]
    base = '/api/meregrand/rooms'
    with api.app.state.community.db() as c:
        c.execute('INSERT INTO meregrand_purchases VALUES(?,?,?,?,?,?)',
                  (users[0][0], 'ready-fruit', 'pomme_rouge', 'bronze', 2, 0))
        initial = [bronze_balance_in(c, u[0]) for u in users]
    host = api.post(base, headers=users[0][1], json={}).json()
    code = host['state']['Code']
    a, b = [api.post(base+'/'+code+'/join', headers=u[1], json={}).json() for u in users[1:]]
    def send(player, cmd, value=0, data=None):
        return command(api, code, player, cmd, value, data)
    counts = [0]*4+[1]+[0]*5
    assert not send(a, 1, 1, counts)['Ready']
    assert send(host, 1, 1, counts)['BagCounts'] == counts
    assert send(a, 1, 1)['Ready'] and send(b, 1, 1)['Ready']
    assert send(host, 3)['Phase'] == 2
    room = rooms._rooms[code]
    room.update(phase=4, day_ends=time.time()+120)
    for p in room['seats'].values():
        p.update(role=1, position=[0,0,0])
    assert send(host, 32, 1)['Error']
    assert send(host,31,1,[0,0,1])['Error']
    chest=rooms._chest(room['match_id'], 2, 0)
    for p in room['seats'].values():
        p['position']=[chest[k] for k in 'xyz']
    assert send(host, 32, 2)['BagBronze'] == 10
    assert send(host, 32, 1)['Error']
    def buy(cmd, product, nonce):
        return api.post(base+'/'+code+'/command', headers=headers(host),
                        json=dict(command=cmd,value=product,text=nonce*32)).json()
    assert buy(34, 5, 'a')['BagBronze'] == 8
    assert buy(34, 5, 'a')['BagBronze'] == 8
    assert buy(33, 5, 'b')['BagCounts'] == counts
    assert send(host, 18, -1)['Drops']
    assert send(host,32,2)['Error']
    assert send(a, 27, 1, [0])['Error']
    assert send(a, 27, 1, [-1])['BagBronze'] == 2
    assert send(a, 27, 1, [-1])['Error']
    assert send(b, 27, 1, [-1])['BagBronze'] == 2
    assert send(host, 0)['BagBronze'] == 6
    room.update(phase=11, winner=1)
    assert send(a, 0)['Phase'] == 11
    send(b, 0)
    assert room['recorded']
    with api.app.state.community.db() as c:
        assert [bronze_balance_in(c,u[0])-n for u,n in zip(users,initial)] == [6,2,0]
        assert [eco.owned(c,u[0]) for u in users] == [[],[dict(product='pomme_rouge', quantity=1)],[]]
    assert api.get(base+'/profile',headers=users[1][1]).json()['recent'][0]['settlement']['loot']==2
    rooms._rooms.clear()




def test_wifi_requires_consensus_and_replays_events(api):
    rooms._rooms.clear()
    rooms._lan_rounds.clear()
    one, two = [account(api, n) for n in ('Rouge','Gris')]
    endpoint = '/api/meregrand/rooms/access/wifi-bag'
    with api.app.state.community.db() as c:
        c.execute('INSERT INTO meregrand_purchases VALUES(?,?,?,?,?,?)',
                  (one[0], 'wifi-fruit', 'pomme_rouge', 'bronze', 2, 0))
        start = [bronze_balance_in(c,u[0]) for u in (one,two)]
    def send(who, winner=0, log=None):
        return api.post(endpoint, headers=who[1], json=dict(match='wifi-'+'a'*32, users=[one[0],two[0]],
            role=1 if who==one else 2,counts=[0]*4+[int(who==one)]+[0]*5,winner=winner,log=log or []))
    for player in (one,two):
        assert send(player).json()=={'confirmed':False}
    log = [32,one[0],2,0,0,18,one[0],0,0,2,27,two[0],one[0],4,3]
    assert send(one,2,log).json()=={'confirmed':False}
    assert send(two,2,log[:-5]).status_code==409
    with api.app.state.community.db() as c:
        assert [bronze_balance_in(c,u[0]) for u in (one,two)] == start
    assert send(two,2,log).json()=={'confirmed':True}
    assert send(one,2,log).json()=={'confirmed':True}
    with api.app.state.community.db() as c:
        assert [bronze_balance_in(c,u[0])-old for u,old in zip((one,two),start)] == [8,2]
        assert not eco.owned(c,one[0])
        assert eco.owned(c,two[0]) == [dict(product='pomme_rouge',quantity=1)]




def test_account_match_via_lobby_until_verdict(api, monkeypatch):
    from .test_meregrand_rooms import command
    rooms._rooms.clear()
    rooms._attempts.clear()
    base='/api/meregrand/rooms'
    first, second = account(api,'Clara'),account(api,'Armel')
    host=api.post(base,headers=first[1],json={}).json()
    code=host['state']['Code']
    other=api.post(base+'/'+code+'/join',headers=second[1],json={}).json()
    def send(who,cmd,value=0,items=None):
        state=command(api,code,who,cmd,value,items)
        assert not state['Error'],state['Error']
        return state
    with api.app.state.community.db() as c:
        before=bronze_balance_in(c,first[0])
        c.execute('INSERT INTO meregrand_purchases VALUES(?,?,?,?,?,?)',
                  (first[0],'basket','pomme_verte','bronze',2,0))
    send(host,1,1,[0]*5+[1]+[0]*4)
    send(other,1,1)
    send(host,3)
    chest=rooms._chest(rooms._rooms[code]['match_id'],2,0)
    send(host,9,0,[chest[k] for k in 'xyz']+[1,0,0,2,0,0])
    send(host,4)
    send(other,4,1)
    send(host,10)
    game=send(other,10)
    assert game['Phase']==4
    assert command(api,code,host,31,0,[0,0,1])["Error"]
    assert send(host,32,2)['BagBronze']==10
    assert api.post(base+'/'+code+'/command',headers={'Authorization':'Bearer '+host['token']},
                    json=dict(command=33,value=5,text='d'*32)).json()['BagCounts']==[0]*10
    host=api.post(base+'/'+code+'/resume',headers=first[1],json={'match':game['MatchId']}).json()
    assert host['state']['BagBronze']==10 and not any(host['state']['BagCounts'])
    assert command(api,code,host,32,2)['Error']
    assert send(other,18,-1)['Phase']==11
    state=send(host,0)
    assert state['Phase']==11 and state['Winner']==state['OwnRole']
    assert send(host,0)['Winner']==state['Winner']
    with api.app.state.community.db() as c:
        assert bronze_balance_in(c,first[0])==before+10
        assert not eco.owned(c,first[0])
    rooms._rooms.clear()



@pytest.mark.parametrize('role,looter,age,valid', [
    (1,1,90,True), (2,1,90,True), (2,2,5,False),
    (1,2,59.99,True), (1,2,60,False)])
def test_oppo3_drop_access(monkeypatch,role,looter,age,valid):
    def seat(name,camp,height):
        return dict(Name=name,role=camp,Observer=False,position=[10,height,10],
                    level=-1,bag=eco.Bag(),yaw=0.)
    victim=seat('victim',role,2.4)
    victim.update(eliminated=True,death_level=-1)
    victim['bag'].own=20
    victim['bag'].items.append(('pomme_rouge','found'))
    a,b=seat('a',looter,0),seat('b',1,0)
    room=dict(phase=5,seats={'v':victim,'a':a,'b':b})
    monkeypatch.setattr(rooms.time,'time',lambda:1000.)
    rooms._capture_drops(room)
    victim['spirit']=(2000.,[700,1,500,0])
    rooms._capture_drops(room)
    assert len(room['drops'])==1
    monkeypatch.setattr(rooms.time,'time',lambda:1000.+age)
    def loot(p):
        return rooms._loot_command(room,p,27,1,[-1],None)
    a['position'][0]=12
    assert loot(a)
    a['position'][0]=10
    a['level']=0
    assert loot(a)
    a['level']=-1
    result=loot(a)
    assert (result=='')==valid, result
    if valid:
        assert loot(a)
        assert rooms._private_loot(room,a)['Drops'][0]['Claimed']
        assert a['bag'].stolen==5
    assert not rooms._private_loot(room,b)['Drops'][0]['Claimed']
    assert loot(b)==''
    assert b['bag'].stolen+b['bag'].temporary==5 and victim['bag'].own==15
    assert not victim['bag'].items and b['bag'].items[0][0]=='pomme_rouge'
