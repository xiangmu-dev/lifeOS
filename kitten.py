import json
from studio import bond
import random
from datetime import date
from adventure import choose, outfit, prepare, reward_task

SHOP = {'猫粮':4, '逗猫棒':6, '药品':8}


class Cat:
    def __init__(self, db):
        self.db = db
        self.last_reward = None
        db.executescript("""
        CREATE TABLE IF NOT EXISTS kitten(id INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS paid(task INTEGER, day TEXT, PRIMARY KEY(task,day));
        INSERT OR IGNORE INTO paid SELECT task,day FROM state WHERE done=1;
        """)
        self.advance(date.today())

    def read(self):
        row = self.db.execute('SELECT data FROM kitten WHERE id=1').fetchone()
        return json.loads(row[0]) if row else None

    def save(self,p):
        self.db.execute('INSERT OR REPLACE INTO kitten VALUES(1,?)',(json.dumps(p),))

    def advance(self, today):
        day = str(today)
        with self.db:
            p = self.read()
            if not p:
                p = dict(coins=8,sound=True,猫粮=2,逗猫棒=0,药品=0)
                self.adopt(p,day)
            elif day<=p['day'] or p['dead']:
                if prepare(p, today):
                    self.save(p)
                return p
            else:
                p['day'] = day
                gap = (today-date.fromisoformat(p['fed'])).days
                if gap>=7:
                    p.update(dead=True,event='小橘离开了，感谢你们一起度过的时光。')
                elif gap>=3 or p['sick']:
                    p.update(sick=True,event='小橘生病了，请喂饭并使用药品。')
                else:
                    event = random.randrange(4)
                    p['event'] = ['窗边来了一只小麻雀。','翻到沙发下的 2 枚鱼币！','邻居送来一袋猫粮。','学会了击掌，经验 +2！'][event]
                    p['coins'] += 2*(event==1)
                    p['猫粮'] += event==2
                    p['xp'] += 2*(event==3)
            prepare(p, today)
            self.save(p)
            return p

    @staticmethod
    def adopt(p,day):
        p.update(bond=0,day=day,fed=day,played='',sick=False,dead=False,xp=0,event='小橘到家啦，今天已吃饱。')

    def quests(self, day):
        if day != str(date.today()):
            return []
        daily = self.advance(date.today())['daily']
        if daily['day'] != day:
            return []
        # Negative keys share the existing task ledger without colliding with AUTOINCREMENT.
        done = dict(self.db.execute('SELECT task,done FROM state WHERE day=? AND task<0', (day,)))
        return [dict(id=-i, title=q, completed=done.get(-i, 0))
                for i, q in enumerate(daily['quests'], 1)]

    def pick(self, day, key):
        p = self.advance(date.today())
        if day != str(date.today()):
            return '卡包已过期，请打开今天的卡包'
        with self.db:
            msg = choose(p, day, key)
            self.save(p)
        return msg

    def equip(self, key):
        p = self.advance(date.today())
        with self.db:
            msg = outfit(p, key)
            self.save(p)
        return msg

    def toggle(self,key,day,done):
        self.last_reward = None
        today = date.today()
        p = self.advance(today)
        if day>str(today):
            return '未来任务到当天才能完成'
        if key < 0 and (day != str(today) or not -len(p['daily']['quests']) <= key < 0):
            return '委托已过期，请查看今天的任务'
        if day == str(today) and p['daily']['day'] != day:
            return '系统日期早于存档日期，请检查电脑时间'
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO state(task,day) VALUES (?,?)',(key,day))
            self.db.execute('UPDATE state SET done=? WHERE task=? AND day=?',(done,key,day))
            if done and day==str(today):
                if self.db.execute('INSERT OR IGNORE INTO paid VALUES (?,?)',(key,day)).rowcount:
                    p = self.read()
                    reward = reward_task(p, key < 0)
                    if not p['dead']:
                        bond(p,1)
                    self.save(p)
                    self.last_reward = reward
                    return reward.message()
        return '仅当天首次完成发放奖励' if done else '已撤销完成，奖励不会重复发放'

    def act(self,action):
        p = self.advance(date.today())
        day = p['day']
        with self.db:
            if action=='音效':
                p['sound'] = not p['sound']
            elif p['dead']:
                if action!='重新领养':
                    return '请先重新领养'
                self.adopt(p,str(date.today()))
            elif action in SHOP:
                if p['coins']<SHOP[action]:
                    return '鱼币不足，试试完成今天的任务'
                p['coins'] -= SHOP[action]
                p[action] += 1
            elif action=='喂饭':
                if p['fed']==day:
                    return '今天已经吃饱了'
                if not p['猫粮']:
                    return '需要先购买猫粮'
                p['猫粮'] -= 1
                p['fed'] = day
                p['xp'] += 5
                bond(p,2)
            elif action=='陪玩':
                if p['sick'] or p['fed']!=day:
                    return '请先让小橘吃饱并恢复健康'
                if p['played']==day:
                    return '今天已经玩过啦'
                if not p['逗猫棒']:
                    return '需要先购买逗猫棒'
                p['逗猫棒'] -= 1
                p['played'] = day
                p['xp'] += 8
                bond(p,2)
            elif action=='用药':
                if not p['sick'] or p['fed']!=day:
                    return '生病时先喂饭再用药'
                if not p['药品']:
                    return '需要先购买药品'
                p.update(sick=False,event='小橘恢复健康了！')
                p['药品'] -= 1
            self.save(p)
        return {'喂饭':'呼噜呼噜，经验 +5','陪玩':'扑到羽毛了！经验 +8','音效':'','重新领养':p['event']}.get(action,action+'成功')


