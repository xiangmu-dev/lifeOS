"""LifeOS adventure rules. The save travels with the existing kitten JSON."""
from dataclasses import dataclass
from datetime import timedelta
from itertools import combinations
import random


# Each day has a small chore, a short break and a creative challenge.
QUESTS = (
    ('收好桌上的 3 件物品', '给一个文件起个好找的名字', '整理今天的待办顺序',
     '归档一份用完的资料', '清理 3 个闲置的浏览器标签', '擦一擦键盘或屏幕',
     '把一个大任务拆成 3 步', '给常用物品找个固定位置'),
    ('离开屏幕，看看远处的风景', '给自己倒一杯水', '听完一首喜欢的歌',
     '放松肩膀，伸个懒腰', '到窗边看看天空的颜色', '找出身边 3 种绿色',
     '安静地休息 2 分钟', '在房间里走一小圈'),
    ('读两页感兴趣的书', '写下今天最开心的一件事', '随手画一只小动物',
     '记下一个想弄懂的问题', '写下今天学到的一个知识点', '给明天的自己留句话',
     '用 3 个词形容今天', '花 5 分钟尝试一件新鲜事'),
)


@dataclass(frozen=True)
class Item:
    name: str
    slot: str
    cost: int
    attack: int = 0
    coins: int = 0
    xp: int = 0
    suit: str = ''

    @property
    def effect(self):
        return '  '.join(f'{name}+{n}' for name, n in
                         [('攻击', self.attack), ('鱼币', self.coins), ('经验', self.xp)] if n)


SLOTS = {'weapon': '武器', 'armor': '护甲', 'charm': '饰品'}
ITEMS = {
    'bronze_blade': Item('铜叶短剑', 'weapon', 12, attack=3, suit='铜叶'),
    'bronze_mail': Item('铜叶轻甲', 'armor', 18, attack=1, xp=1, suit='铜叶'),
    'bronze_bell': Item('铜叶铃', 'charm', 20, coins=1, suit='铜叶'),
    'star_blade': Item('星辉长剑', 'weapon', 65, attack=7, suit='星辉'),
    'star_mail': Item('星辉战甲', 'armor', 55, attack=2, xp=2, suit='星辉'),
    'star_bell': Item('星辉铃', 'charm', 50, attack=1, coins=2, suit='星辉'),
    'tide_wand': Item('潮汐杖', 'weapon', 45, attack=4, xp=2),
    'cloud_cloak': Item('云朵披风', 'armor', 40, xp=3),
    'lucky_fish': Item('招财鱼符', 'charm', 75, coins=4),
}
SUITS = {'铜叶': 3, '星辉': 6}


def outfit(p, item_id):
    item = ITEMS[item_id]
    if p['dead']:
        return '请先重新领养猫咪'
    owned = p.setdefault('armory', [])
    slots = p.setdefault('equipment', {})
    if slots.get(item.slot) == item_id:
        del slots[item.slot]
        return f'已卸下{item.name}'
    action = '已装备'
    if item_id not in owned:
        if p['coins'] < item.cost:
            return f'还差 {item.cost - p["coins"]} 鱼币，完成今天的任务即可赚取'
        p['coins'] -= item.cost
        owned.append(item_id)
        action = '已购买并装备'
    slots[item.slot] = item_id
    return f'{action}{item.name}'


def level_info(xp):
    """Return level, earned XP in this level and XP needed to advance."""
    level, needed = 1, 15
    while xp >= needed:
        xp -= needed
        needed += 5
        level += 1
    return level, xp, needed


def stats(p):
    items = [ITEMS[key] for key in p.get('equipment', {}).values() if key in ITEMS]
    suit = next((name for name in SUITS if sum(i.suit == name for i in items) == 3), '')
    return dict(attack=7 + level_info(p['xp'])[0] + sum(i.attack for i in items) + SUITS.get(suit, 0),
                coins=5 + sum(i.coins for i in items), xp=3 + sum(i.xp for i in items), suit=suit)


def card(key, name, desc, tier, icon):
    return dict(id=key, name=name, desc=desc, tier=tier, icon=icon)


CARDS = {c['id']: c for c in (
    card('purse', '叮当口袋', '每个任务额外获得 3 鱼币', '白银', 'coin'),
    card('study', '猫步研习', '每个任务额外获得 3 经验', '白银', 'star'),
    card('claw', '磨爪时刻', '每次攻击追加 7 伤害，击败后每项改送 3 鱼币', '白银', 'sword'),
    card('errand', '跑腿能手', '每个任务多得 1 鱼币，委托再多得 3 经验', '白银', 'fish'),
    card('lunch', '丰盛午餐', '每个任务额外获得 1 鱼币和 1 袋猫粮', '黄金', 'fish'),
    card('combo', '连环爪击', '每个任务多得 1 经验，每两项再获 6 鱼币，追加 10 伤害', '黄金', 'bolt'),
    card('echo', '星光回响', '每个任务额外获得 2 鱼币和 2 经验', '黄金', 'star'),
    card('ramp', '越战越勇', '每项伤害和经验各加 1，逐次叠加至各加 6', '黄金', 'heart'),
    card('double', '黄金鱼塘', '任务鱼币翻倍，包含装备和委托加成', '棱彩', 'coin'),
    card('burst', '彗星突袭', '任务伤害翻倍，每个任务额外获得 4 经验', '棱彩', 'sword'),
    card('jackpot', '幸运星雨', '每个任务随机额外获得 3～9 鱼币和 1～5 经验', '棱彩', 'bolt'),
    card('nova', '星火共鸣', '每项多得 3 鱼币和 3 经验，委托再追加 8 伤害', '棱彩', 'star'),
)}

BOSSES = {
    'moss': ('苔角巨兽', '完成每日委托时额外造成 4 伤害'),
    'ember': ('烬羽火鸟', '每个自建任务额外造成 4 伤害'),
    'tide': ('潮汐水母', '每天第 2、4、6… 个任务额外造成 6 伤害'),
    'moon': ('月影蝠王', '每天首个任务额外造成 10 伤害'),
}
BOSS_COINS, BOSS_XP = 30, 18


def boss_health(p, days):
    """Budget four tasks per day. Lock the target when the encounter starts."""
    attack = stats(p)['attack']
    if days == 1:
        return attack * 3
    # A new cat can earn a sword on day one. Keep some of each equipment
    # improvement as a real advantage even after the next weekly reset.
    base = 7 + level_info(p['xp'])[0]
    expected = base + 5 + round((attack - base) * .55)
    return days * 4 * expected


def prepare(p, today):
    """Roll on the first visit, skipping absent days. Monday keys also work across New Year."""
    day = today.isoformat()
    daily = p.get('daily', {})
    changed = False
    if daily.get('day', '') < day:
        prev = daily.get('quests', ())
        quests = [random.choice([q for q in pool if q not in prev]) for pool in QUESTS]
        tier = random.choices(('白银', '黄金', '棱彩'), weights=(4, 4, 2))[0]
        pool = [key for key, c in CARDS.items() if c['tier'] == tier]
        previous = set(daily.get('offers', ()))
        offers = list(random.choice([hand for hand in combinations(pool, 3) if set(hand) != previous]))
        random.shuffle(offers)
        p['daily'] = dict(day=day, quests=quests, offers=offers,
                          chosen='', count=0, boosted=0)
        changed = True
    monday = (today - timedelta(days=today.weekday())).isoformat()
    old = p.get('boss', {})
    if old.get('week', '') < monday:
        key = random.choice([k for k in BOSSES if k != old.get('id')])
        hp = boss_health(p, 7 - today.weekday())
        p['boss'] = dict(week=monday, id=key, hp=hp, maximum=hp, loot='', balance=2)
        changed = True
    elif old.get('week') == monday and 'balance' not in old:
        # Upgrade once. Keep damage already dealt and cap the extra work for
        # late upgrades. Cleared fights and Sunday fights stay settled.
        old['balance'] = 2
        days = 7 - today.weekday()
        if old['hp'] and days > 1:
            remaining = min(boss_health(p, days), round(old['hp'] * 2.25))
            increase = max(0, remaining - old['hp'])
            old['maximum'] += increase
            old['hp'] += increase
        changed = True
    return changed


def choose(p, day, key):
    daily = p['daily']
    if daily['day'] != day or key not in daily['offers']:
        return '卡包已过期，请打开今天的卡包'
    if daily['chosen']:
        return '今天已经选过海克斯了'
    daily['chosen'] = key
    return '已激活「' + CARDS[key]['name'] + '」，今天接下来的任务生效'


@dataclass
class Reward:
    coins: int
    xp: int = 0
    damage: int = 0
    food: int = 0
    level_up: int = 0
    victory: bool = False

    def message(self):
        parts = [f'鱼币 +{self.coins}']
        if self.xp:
            parts.append(f'经验 +{self.xp}')
        if self.food:
            parts.append(f'猫粮 +{self.food}')
        if self.damage:
            parts.append('击败 Boss' if self.victory else f'伤害 {self.damage}')
        if self.level_up:
            parts.append(f'升至 Lv.{self.level_up}')
        return '任务完成！' + '  '.join(parts)


def apply_hex(key, n, reward, quest=False):
    if key == 'purse' or (key == 'claw' and not reward.damage):
        reward.coins += 3
    elif key == 'study':
        reward.xp += 3
    elif key == 'claw':
        reward.damage += 7
    elif key == 'errand':
        reward.coins += 1
        if quest:
            reward.xp += 3
    elif key == 'lunch':
        reward.coins += 1
        reward.food += 1
    elif key == 'combo':
        reward.xp += 1
        if n % 2 == 0:
            reward.coins += 6
            reward.damage += 10
    elif key == 'echo':
        reward.coins += 2
        reward.xp += 2
    elif key == 'ramp':
        reward.damage += min(n, 6)
        reward.xp += min(n, 6)
    elif key == 'double':
        reward.coins *= 2
    elif key == 'burst':
        reward.damage *= 2
        reward.xp += 4
    elif key == 'jackpot':
        reward.coins += random.randint(3, 9)
        reward.xp += random.randint(1, 5)
    elif key == 'nova':
        reward.coins += 3
        reward.xp += 3
        if quest:
            reward.damage += 8


def reward_task(p, quest):
    """Apply once inside the transaction that adds the paid(task, day) row."""
    extra = 2 if quest else 0
    if p['dead']:
        p['coins'] += 5 + extra
        return Reward(5 + extra)
    daily, boss = p['daily'], p['boss']
    daily['count'] += 1
    level = level_info(p['xp'])[0]
    base = stats(p)
    n = daily['count']
    bonus = {'moss': 4 * quest, 'ember': 4 * (not quest),
             'tide': 6 * (n % 2 == 0), 'moon': 10 * (n == 1)}
    attack = base['attack'] + bonus[boss['id']] if boss['hp'] else 0
    r = Reward(base['coins'] + extra, base['xp'] + extra, attack)
    if daily['chosen']:
        daily['boosted'] += 1
        apply_hex(daily['chosen'], daily['boosted'], r, quest)
    r.damage = min(boss['hp'], r.damage)
    boss['hp'] -= r.damage
    if r.damage and not boss['hp']:
        r.victory = True
        r.coins += BOSS_COINS
        r.xp += BOSS_XP
        wins = p.setdefault('trophies', {})
        wins[boss['id']] = wins.get(boss['id'], 0) + 1
        owned = p.setdefault('armory', [])
        drops = [key for key in ITEMS if key not in owned]
        if drops:
            boss['loot'] = random.choice(drops)
            owned.append(boss['loot'])
        else:
            r.food += 3
    p['coins'] += r.coins
    p['xp'] += r.xp
    p['猫粮'] += r.food
    if level_info(p['xp'])[0] > level:
        r.level_up = level_info(p['xp'])[0]
    return r
