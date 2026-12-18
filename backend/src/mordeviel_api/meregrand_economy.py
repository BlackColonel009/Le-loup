"""Match economy. Only the game authority can originate a permanent reward."""
from collections import Counter
from dataclasses import dataclass, field
import json
import secrets
import time

ARTIFACTS = ('cape_invisibilite', 'canne', 'coeur_noir', 'pierre_alpha')
FRUITS = ('pomme_rouge', 'pomme_verte', 'avocat', 'demi_avocat', 'pasteque', 'tranche_pasteque')
PRODUCTS = ARTIFACTS + FRUITS
PRICES = (800,2000,1000,1200,2,2,2,2,2,2,5)


@dataclass
class Bag:
    own: int = 0
    stolen: int = 0
    temporary: int = 0
    # (product, origin) where origin distinguishes items even when names coincide.
    items: list = field(default_factory=list)
    lost: list = field(default_factory=list)
    spent: list = field(default_factory=list)
    examined: list = field(default_factory=list)
    claims: set = field(default_factory=set)
    share: tuple | None = None
    events: set = field(default_factory=set)

    def earn(self, event, amount):
        if type(amount) is not int or amount <= 0 or not event or event in self.events:
            return False
        self.events.add(event)
        self.own += amount
        return True

    def spend(self, amount):
        if type(amount) is not int or amount <= 0 or amount > self.own + self.stolen + self.temporary:
            return False
        for key in ('temporary', 'stolen', 'own'):
            used = min(amount, getattr(self, key))
            setattr(self, key, getattr(self, key) - used)
            amount -= used
        return True

    def consume(self, product):
        for origin in ('temporary', 'found', 'stolen', 'profile'):
            if (product, origin) in self.items:
                self.items.remove((product, origin))
                if origin == 'profile':
                    self.spent.append(product)
                return True
        return False

    def claim(self, victim, recipient, name, *, selected=...):
        """Called after checking distance, role, lifetime, eligibility and identity."""
        if self is recipient or name in self.claims:
            return None
        first = self.share is None
        if first:
            own = self.own // 4
            stolen = (self.own + self.stolen) // 4 - own
            self.own -= own
            self.stolen -= stolen
            if selected is ...:
                item, origin = self.items.pop(secrets.randbelow(len(self.items))) if self.items else (None, None)
            elif self.items:
                index = next((i for i, (key, _) in enumerate(self.items) if key == selected), None)
                if index is None:
                    raise ValueError('Objet absent.')
                item, origin = self.items.pop(index)
            elif selected is not None:
                raise ValueError('Sacoche vide.')
            else:
                item, origin = None, None
            if origin == 'profile':
                self.lost.append(item)
            self.share = (own + stolen, item, origin)
        amount, item, origin = self.share
        if selected is not ... and selected != item:
            raise ValueError('Part différente.')
        self.claims.add(name)
        recipient.examined.append(victim)
        if first:
            recipient.stolen += amount
        else:
            recipient.temporary += amount
        if item:
            recipient.items.append((item, 'stolen' if first and origin != 'temporary' else 'temporary'))
        return amount, item

    def result(self, survived):
        return dict(earned=self.own, loot=self.stolen if survived else 0,
                    won=[k for k, source in self.items if survived and source == 'stolen'],
                    lost=self.lost, consumed=self.spent, examined=self.examined)


def owned(c, uid):
    return [dict(r) for r in c.execute("""
        SELECT product, SUM(q) AS quantity FROM (
            SELECT product,COUNT(*) q FROM meregrand_purchases WHERE user_id=? GROUP BY product
            UNION ALL SELECT product,delta FROM meregrand_item_changes WHERE user_id=?
        ) GROUP BY product HAVING SUM(q)>0""", (uid, uid))]


def prepare(c, uid, counts):
    if (len(counts) != len(PRODUCTS)
            or any(type(n) not in (int, float) or not 0 <= n <= 5 or int(n) != n for n in counts)
            or sum(counts[:4]) > 3 or sum(counts[4:]) > 5):
        raise ValueError('Limites de la sacoche dépassées.')
    stock = {row['product']: row['quantity'] for row in owned(c, uid)}
    bag = Bag()
    for product, n in zip(PRODUCTS, counts):
        if n > stock.get(product, 0):
            raise ValueError('Stock insuffisant.')
        bag.items.extend([(product, 'profile')] * int(n))
    return bag


def settle(c, match, uid, bag, survived):
    # Called inside the same transaction as the final match record.
    result = bag.result(survived)
    if not c.execute('INSERT OR IGNORE INTO meregrand_settlements VALUES(?,?,?,?)',
                     (match, uid, json.dumps(result), time.time())).rowcount:
        return
    debit = Counter(result['lost'] + result['consumed'])
    stock = {r['product']:r['quantity'] for r in owned(c, uid)}
    if any(n > stock.get(k, 0) for k, n in debit.items()):
        raise ValueError('Stock insuffisant au règlement.')
    delta = Counter(result['won'])
    delta.subtract(debit)
    for product, n in delta.items():
        if n:
            c.execute('INSERT INTO meregrand_item_changes VALUES(?,?,?,?)', (match, uid, product, n))
    c.execute("""INSERT INTO bronze_wallets VALUES(?,?)
                 ON CONFLICT(user_id) DO UPDATE SET balance=balance+excluded.balance""",
              (uid, result['earned'] + result['loot']))

