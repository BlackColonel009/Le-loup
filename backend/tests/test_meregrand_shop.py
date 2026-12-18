from .test_challenges import api as api
from .test_social import account


def test_meregrand_shop(api):
    uid, headers, _ = account(api, 'Rubine')
    other = account(api, 'Edgard')[1]
    with api.app.state.community.db() as c:
        for table, amount in [('coin_wallets', 50), ('bronze_wallets', 4)]:
            c.execute(f'INSERT OR REPLACE INTO {table} VALUES(?,?)', (uid, amount))
    path = '/api/meregrand/rooms/'
    order = dict(product='cape_invisibilite', currency='gold', price=50, receipt='a'*32)
    def buy(**changes):
        return api.post(path+'shop', headers=headers, json={**order, **changes})
    assert api.post(path+'shop', json=order).status_code == 401
    assert buy(product='malediction_du_loup').status_code == 400
    assert buy(price=1).status_code == 400
    assert buy().json()['gold'] == 0
    assert buy().json()['purchases'] == [dict(product='cape_invisibilite', quantity=1)]
    assert buy(receipt='b'*32).status_code == 402
    order.update(product='avocat', currency='bronze', price=2)
    assert buy().status_code == 409
    assert buy(receipt='c'*32).json()['bronze'] == 2
    assert buy(receipt='d'*32).json()['bronze'] == 0
    profile = api.get(path+'profile', headers=headers).json()
    assert {p['product']:p['quantity'] for p in profile['purchases']} == {'avocat':2,'cape_invisibilite':1}
    assert not api.get(path+'profile', headers=other).json()['purchases']


def test_cane_before_pelerine(api):
    uid, headers, _ = account(api, 'CanneTest')
    with api.app.state.community.db() as c:
        for table, amount in [('coin_wallets', 200), ('bronze_wallets', 2000)]:
            c.execute(f'INSERT OR REPLACE INTO {table} VALUES(?,?)', (uid, amount))
    path = '/api/meregrand/rooms/'
    for currency, price in [('gold', 200), ('bronze', 2000)]:
        order = dict(product='canne', currency=currency, price=price, receipt=str(price).zfill(32))
        for _ in range(2):
            assert api.post(path+'shop', headers=headers, json=order).json()[currency] == 0
    assert api.get(path+'profile', headers=headers).json()['purchases'] == [dict(product='canne', quantity=2)]
