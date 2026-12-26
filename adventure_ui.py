"""Adventure strip and equipment shop, sharing the main Tk event loop."""
from datetime import date, timedelta
import tkinter as tk

from adventure import (BOSSES, BOSS_COINS, BOSS_XP, CARDS, ITEMS, SLOTS,
                       SUITS, level_info, stats)
from adventure_art import draw_boss, draw_item, equipped
from desktop_pet import SPECIAL_SIZES, available_size, frame, pet_scale
from hexpack import open_pack

NIGHT, PINE, LEAF = '#193a39', '#27514a', '#335e50'
PAPER, CREAM, GOLD = '#faf6e8', '#fffdf4', '#f6cc72'
MINT, JADE, CORAL = '#dceacf', '#82dcad', '#ff9174'
INK, SAGE, FONT = '#243d36', '#627b6c', 'Microsoft YaHei UI'


def text(parent, title='', size=14, fg=INK, bold=False, **options):
    return tk.Label(parent, text=title, bg=parent['bg'], fg=fg, padx=0, pady=0,
                    font=(FONT, -size, 'bold' if bold else 'normal'), **options)


def action(parent, title, command, bg=GOLD, **options):
    return tk.Button(parent, text=title, command=command, bg=bg, fg=INK, relief='flat',
                     activebackground='#ffe3a3', activeforeground=INK, bd=0, cursor='hand2',
                     font=(FONT, -14, 'bold'), **options)


class Meter(tk.Canvas):
    def __init__(self, parent, color):
        super().__init__(parent, bg='#102b2c', width=1, height=8, highlightthickness=0)
        self.color = color
        self.ratio = 0
        self.bind('<Configure>', self.paint)

    def set(self, value, maximum):
        self.ratio = value / maximum
        self.paint()

    def paint(self, event=None):
        width = self.winfo_width()
        self.delete('all')
        self.create_rectangle(0, 0, round(width * self.ratio), 8, fill=self.color, outline='')
        for i in range(1, 10):
            x = round(width * i / 10)
            self.create_line(x, 0, x, 8, fill='#102b2c')


class Commissions(tk.Frame):
    """A collapsible list kept separate from editable, scheduled tasks."""
    def __init__(self, app, parent):
        super().__init__(parent, bg=PAPER)
        self.app = app
        self.expanded = True
        self.heading = action(self, '', self.fold, PAPER, anchor='w', padx=0, pady=2)
        self.heading.config(fg=LEAF)
        self.heading.pack(fill='x')
        self.body = tk.Frame(self, bg=PAPER)
        self.buttons = []
        for _ in range(3):
            b = action(self.body, '', None, anchor='w', padx=10, pady=3)
            b.config(font=(FONT, -14, 'normal'))
            b.pack(fill='x', pady=(1, 1))
            self.buttons.append(b)

    def fold(self):
        self.expanded = not self.expanded
        self.refresh()

    def refresh(self):
        day = str(self.app.day)
        rows = self.app.cat.quests(day)
        if not rows:
            self.heading.pack_forget()
            self.body.pack_forget()
            return
        self.heading.pack(fill='x')
        count = sum(row['completed'] for row in rows)
        arrow = '▴' if self.expanded else '▾'
        self.heading.config(text=f'每日委托   {count} / 3      每项额外 +2 鱼币  +2 经验   {arrow}')
        if not self.expanded:
            self.body.pack_forget()
            return
        self.body.pack(fill='x', pady=(0, 6))
        for b, row in zip(self.buttons, rows):
            done = row['completed']
            b.config(text=('✓    ' if done else '□    ') + row['title'],
                     command=lambda r=row: self.app.complete(r, day),
                     bg='#eeefe3' if done else '#e4edda', fg=SAGE if done else INK)


class SizeShop(tk.Toplevel):
    """Preview the actual desktop sprite without spending coins or moving the pet."""
    def __init__(self, app, parent):
        super().__init__(parent, bg=PAPER)
        self.app = app
        self.title('LifeOS  ·  体型商店')
        self.resizable(False, False)
        self.transient(parent)
        self.bind('<Escape>', lambda e: self.destroy())
        self.grab_set()
        p = app.cat.advance(date.today())
        self.selected = app.pet.size

        left = tk.Frame(self, bg=NIGHT, padx=12, pady=12)
        left.pack(side='left', fill='y')
        top = tk.Frame(left, bg=NIGHT)
        top.pack(fill='x', padx=5)
        text(top, '实际大小预览', 15, JADE, True).pack(side='left')
        self.dimensions = text(top, size=15, fg=GOLD, bold=True)
        self.dimensions.pack(side='right')
        self.field = tk.Canvas(left, width=380, height=340, bg=NIGHT, highlightthickness=0)
        self.field.pack(expand=True)
        for x, y in ((33, 124), (352, 92), (104, 50), (275, 120), (235, 72), (66, 196)):
            self.field.create_rectangle(x-3, y, x+5, y+2, fill=GOLD, outline='')
            self.field.create_rectangle(x, y-3, x+2, y+5, fill=GOLD, outline='')
        for x, y in ((5,148), (45,215), (75,250), (300,230), (335,192), (365,152)):
            for i in range(5):
                r = 5 + 6*i
                self.field.create_rectangle(x-r, y+18*i, x+r, 318, fill=PINE, outline='')
        self.field.create_rectangle(0, 318, 380, 340, fill=PINE, outline='')
        self.field.create_rectangle(0, 318, 380, 323, fill=JADE, outline='')
        text(left, '只改变桌宠大小，等级和攻击力保持不变。', 13, MINT).pack()

        shop = tk.Frame(self, bg=PAPER, padx=16, pady=14)
        shop.pack(side='right', fill='both')
        header = tk.Frame(shop, bg=PAPER)
        header.pack(fill='x')
        text(header, '体型商店', 21, LEAF, True).pack(side='left')
        self.balance = text(header, size=16, fg=LEAF, bold=True)
        self.balance.pack(side='right')
        row = tk.Frame(shop, bg=PAPER)
        row.pack(fill='x', pady=(12, 0))
        self.current = text(row, size=14, bold=True)
        self.current.pack(side='left')
        action(row, '还原 100%', self.reset, MINT, padx=10).pack(side='right')
        self.slider = tk.Scale(shop, from_=60, to=150, resolution=10, showvalue=False,
                               orient='horizontal', length=290, bg=PAPER, activebackground=GOLD,
                               troughcolor=MINT, highlightthickness=0, relief='flat')
        self.slider.set(min(150, max(60, self.selected)))
        self.slider.config(command=lambda value: self.choose(int(value)))
        self.slider.bind('<ButtonRelease-1>', lambda e: self.choose(self.slider.get()))
        self.slider.pack(fill='x', pady=(9, 0))
        text(shop, '60%  —  150%    ·    免费调节', 13, LEAF).pack()
        text(shop, '限定体型    ·    解锁后永久可用', 14, LEAF, True).pack(anchor='w', pady=(14, 4))
        self.options = {}
        for size in SPECIAL_SIZES:
            btn = action(shop, '', lambda s=size: self.choose(s), padx=10, pady=5)
            btn.pack(fill='x', pady=2)
            self.options[size] = btn
        self.note = text(shop, '先选一个大小，看看猫咪合不合身。', 13, LEAF)
        self.note.pack(pady=(10, 6))
        self.confirm = action(shop, '', self.apply, pady=8)
        self.confirm.pack(fill='x')
        self.render(p)

    def choose(self, size):
        if size == self.selected:
            return
        self.selected = size
        self.note.config(text='确认后生效，预览不花鱼币。', fg=LEAF)
        self.render(self.app.cat.read())

    def reset(self):
        self.slider.set(100)
        self.selected = 100
        self.apply()

    def render(self, p):
        size = self.selected
        self.balance.config(text=f'鱼币 {p["coins"]}')
        self.current.config(text=f'当前大小    {self.app.pet.size}%')
        for value, btn in self.options.items():
            name, price = SPECIAL_SIZES[value]
            status = '已解锁' if available_size(p, value) else f'{price} 鱼币'
            btn.config(text=f'{name}     {value}%         {status}',
                       bg=LEAF if value == size else MINT, fg=CREAM if value == size else INK)
        if size == self.app.pet.size:
            self.confirm.config(text=f'正在使用  {size}%', state='disabled', bg=MINT)
        elif available_size(p, size):
            self.confirm.config(text=f'应用体型  {size}%', state='normal', bg=GOLD)
        else:
            cost = SPECIAL_SIZES[size][1]
            self.confirm.config(text=f'解锁并应用    {cost} 鱼币', state='normal', bg=GOLD)
        pose = 'dead' if p['dead'] else 'sick' if p['sick'] else 'idle'
        scale = pet_scale(p, size)
        img = frame(scale, pose, 0, -1, False, p.get('breed', '橘猫'), p.get('gear', ''), equipped(p))
        self.dimensions.config(text=f'{size}%     {img.width()} × {img.height()} px')
        self.field.delete('pet')
        self.field.pet = img
        self.field.create_image(190, 318-round(22*scale), image=img, anchor='n', tags='pet')

    def apply(self):
        sound, msg = self.app.pet.resize(self.selected, purchase=True)
        self.app.play_sound(sound)
        self.note.config(text=msg, fg='#a03f32' if sound == 'error' else LEAF)
        self.app.show_cat(msg)


class AdventureUI:
    def __init__(self, app):
        self.app = app
        self.window = self.pack_window = self.size_window = None
        self.animation = None
        bar = tk.Frame(app.root, bg=NIGHT, padx=16, pady=6)
        bar.pack(fill='x', padx=20)
        bar.columnconfigure(0, weight=4, uniform='adventure')
        bar.columnconfigure(2, weight=5, uniform='adventure')
        self.hero = text(bar, fg=CREAM, bold=True)
        self.hero.grid(row=0, column=0, sticky='w', pady=(4, 0))
        self.xp = Meter(bar, JADE)
        self.xp.grid(row=1, column=0, sticky='ew', pady=(0, 5))
        self.icon = tk.Canvas(bar, bg=NIGHT, width=68, height=54, highlightthickness=0)
        self.icon.grid(row=0, column=1, rowspan=2, padx=(14, 6))
        self.enemy = text(bar, fg=CREAM, bold=True)
        self.enemy.grid(row=0, column=2, sticky='w', pady=(4, 0))
        self.hp = Meter(bar, CORAL)
        self.hp.grid(row=1, column=2, sticky='ew', pady=(0, 5))
        for w in (self.hero, self.xp, self.enemy, self.hp, self.icon):
            w.config(cursor='hand2')
            w.bind('<Button-1>', lambda e: self.open())
        self.hex = action(bar, '', self.pack, padx=14, pady=8)
        self.hex.grid(row=0, column=3, rowspan=2, padx=(20, 8))
        action(bar, '冒险与装备', self.open, MINT, padx=14, pady=8).grid(row=0, column=4, rowspan=2)

    def refresh(self, p):
        power = stats(p)
        level, xp, need = level_info(p['xp'])
        self.hero.config(text=f'Lv.{level}    攻击 {power["attack"]}       经验 {xp} / {need}')
        self.xp.set(xp, need)
        boss = p['boss']
        self.icon.delete('all')
        draw_boss(self.icon, boss['id'], 34, 27, 2)
        hp = f'{boss["hp"]} / {boss["maximum"]}' if boss['hp'] else '已击败'
        self.enemy.config(text=f'本周 BOSS    {BOSSES[boss["id"]][0]}     {hp}')
        self.hp.set(boss['hp'], boss['maximum'])
        card = CARDS.get(p['daily']['chosen'])
        self.hex.config(text='◆  ' + card['name'] if card else '◆  海克斯开包',
                        bg='#b7e8d8' if card else GOLD)
        if self.window and self.window.winfo_exists():
            self.render(p)
        if self.size_window and self.size_window.winfo_exists():
            self.size_window.render(p)

    def open_size(self):
        if self.size_window and self.size_window.winfo_exists():
            self.size_window.lift()
            return
        parent = self.window if self.window and self.window.winfo_exists() else self.app.root
        self.size_window = SizeShop(self.app, parent)

    def pack(self):
        if self.pack_window and self.pack_window.winfo_exists():
            self.pack_window.lift()
            return
        p = self.app.cat.advance(date.today())
        daily = p['daily']
        if daily['chosen']:
            self.open()
            return
        parent = self.window if self.window and self.window.winfo_exists() else self.app.root

        def pick(key):
            msg = self.app.cat.pick(daily['day'], key)
            self.app.show_cat(msg)
            if self.app.cat.read()['daily']['chosen'] == key:
                self.app.play_sound('pick')
                self.app.pet.react('love')
            else:
                self.app.play_sound('error')

        self.pack_window = open_pack(parent, [CARDS[key] for key in daily['offers']], pick,
                                     sound=self.app.play_sound)
        self.app.play_sound('pack')

    def attack(self, reward):
        if not reward or not reward.damage:
            return
        if self.animation:
            self.icon.after_cancel(self.animation)
        c = self.icon

        def strike(i):
            c.delete('hit')
            if i < 5:
                c.create_line(12 + i*5, 46, 35 + i*5, 7, fill=CREAM, width=4, tags='hit')
            if i < 17:
                for offset, color in ((2, NIGHT), (0, GOLD)):
                    c.create_text(39 + offset, 39 - i*1.6 + offset, text=f'−{reward.damage}',
                                  font=('Consolas', -22, 'bold'), fill=color, tags='hit')
                self.animation = c.after(35, strike, i+1)
            else:
                self.animation = None
        strike(0)
        if reward.victory:
            self.app.play_sound('victory')
            self.app.pet.say('赢啦！快来看看战利品！')
            self.victory(self.app.cat.read()['boss'])

    def victory(self, boss):
        win = tk.Toplevel(self.app.root, bg=NIGHT, padx=32, pady=22)
        win.title('LifeOS · 本周讨伐成功')
        win.transient(self.app.root)
        win.resizable(False, False)
        text(win, '★    本 周 讨 伐 成 功    ★', 22, GOLD, True).pack()
        name = BOSSES[boss['id']][0]
        text(win, f'击败了{name}，获得讨伐徽章', 15, MINT).pack(pady=8)
        loot = boss['loot']
        c = tk.Canvas(win, width=280, height=94, highlightthickness=0, bg=PINE)
        c.pack()
        draw_boss(c, boss['id'], 58, 47, 3)
        c.create_text(140, 47, text='▶', fill=GOLD, font=(FONT, -18))
        if loot:
            draw_item(c, loot, 216, 47, 5)
        else:
            c.create_text(216, 47, text='猫粮 ×3', fill=GOLD, font=(FONT, -17, 'bold'))
        prize = ITEMS[loot].name if loot else '猫粮 ×3'
        text(win, f'{prize}   ·   {BOSS_COINS} 鱼币   ·   {BOSS_XP} 经验', 16, CREAM, True).pack(pady=(14, 4))
        text(win, '奖励已入袋，下周一再战！', 13, MINT).pack()

        def visit():
            win.destroy()
            self.open()
        action(win, '查看装备', visit, pady=6).pack(fill='x', pady=(14, 0))
        win.bind('<Escape>', lambda e: win.destroy())
        win.grab_set()

    def open(self):
        p = self.app.cat.advance(date.today())
        if self.window and self.window.winfo_exists():
            self.window.deiconify()
            self.window.lift()
            self.render(p)
            return
        w = self.window = tk.Toplevel(self.app.root, bg=PAPER)
        w.title('LifeOS  ·  冒险与装备')
        w.resizable(False, False)
        w.transient(self.app.root)
        w.bind('<Escape>', lambda e: w.destroy())
        left = tk.Frame(w, bg=NIGHT, padx=18, pady=14)
        left.pack(side='left', fill='y')
        self.week = text(left, size=14, fg=JADE, bold=True)
        self.week.pack(anchor='w')
        self.foe = text(left, size=19, fg=CREAM, bold=True)
        self.foe.pack(anchor='w', pady=(8, 4))
        self.enemy_hp = Meter(left, CORAL)
        self.enemy_hp.pack(fill='x')
        self.field = tk.Canvas(left, width=312, height=120, bg=NIGHT, highlightthickness=0)
        self.field.pack(pady=(6, 8))
        self.weakness = text(left, size=14, fg=GOLD, bold=True)
        self.weakness.pack(anchor='w')
        self.prize = text(left, size=13, fg=CREAM, justify='left')
        self.prize.pack(anchor='w', pady=(5, 0))
        self.badges = tk.Canvas(left, bg=PINE, highlightthickness=0, width=312, height=48)
        self.badges.pack(pady=(12, 14))
        self.boost = text(left, size=16, fg=GOLD, bold=True)
        self.boost.pack(anchor='w')
        self.desc = text(left, size=14, fg=CREAM, wraplength=310, justify='left',
                         anchor='nw', height=3)
        self.desc.pack(anchor='w', pady=(5, 0))
        self.open_btn = action(left, '◆   打开今日海克斯卡包', self.pack, pady=7)
        self.open_btn.pack(fill='x')

        shop = tk.Frame(w, bg=PAPER, padx=14, pady=12)
        shop.pack(side='right', fill='both')
        row = tk.Frame(shop, bg=PAPER)
        row.pack(fill='x', padx=4)
        text(row, '装备铺', 21, LEAF, True).pack(side='left')
        action(row, '体型商店', self.open_size, MINT, padx=12).pack(side='left', padx=10)
        self.balance = text(row, size=16, fg=LEAF, bold=True)
        self.balance.pack(side='right')
        self.build = text(shop, size=14, bold=True)
        self.build.pack(anchor='w', padx=4, pady=(4, 0))
        self.suit = text(shop, size=13, fg=SAGE)
        self.suit.pack(anchor='w', padx=4, pady=(0, 5))
        grid = tk.Frame(shop, bg=PAPER)
        grid.pack(fill='x')
        self.products = {}
        for col, (slot, title) in enumerate(SLOTS.items()):
            grid.columnconfigure(col, weight=1, uniform='slots', minsize=154)
            text(grid, title, 13, LEAF, True).grid(row=0, column=col)
            products = [(key, it) for key, it in ITEMS.items() if it.slot == slot]
            for i, (key, item) in enumerate(products, 1):
                tile = tk.Frame(grid, bg=CREAM, highlightthickness=2, padx=6, pady=5)
                tile.grid(row=i, column=col, padx=3, pady=3, sticky='nsew')
                top = tk.Frame(tile, bg=CREAM)
                top.pack()
                art = tk.Canvas(top, bg=CREAM, highlightthickness=0, width=36, height=36)
                art.pack(side='left', padx=(0, 4))
                draw_item(art, key, 18, 18, 2)
                text(top, item.name, 15, INK, True).pack(side='left')
                text(tile, item.effect, 13, LEAF).pack(pady=(0, 4))
                button = action(tile, '', lambda k=key: self.equip(k), pady=3)
                button.pack(fill='x')
                self.products[key] = (tile, button)
        self.notice = text(shop, '购买后自动穿戴，同一部位只能装备一件。', 13, LEAF, True)
        self.notice.pack(pady=(6, 0))
        self.render(p)

    def equip(self, key):
        owned = key in self.app.cat.read().get('armory', [])
        msg = self.app.cat.equip(key)
        p = self.app.cat.read()
        sound = 'equip' if owned else 'buy'
        self.app.play_sound('error' if p['dead'] or key not in p.get('armory', []) else sound)
        self.app.show_cat(msg)
        self.notice.config(text=msg)

    def render(self, p):
        boss = p['boss']
        monday = date.fromisoformat(boss['week'])
        end = monday + timedelta(days=6)
        name, rule = BOSSES[boss['id']]
        self.week.config(text=f'每周讨伐     {monday:%m.%d} — {end:%m.%d}    ·    周一刷新')
        self.foe.config(text=f'{name}      {boss["hp"]} / {boss["maximum"]} HP')
        self.enemy_hp.set(boss['hp'], boss['maximum'])
        self.scene(p)
        alive = boss['hp'] > 0
        self.weakness.config(text=rule if alive else '本周已击败   ·   ' + name)
        if alive:
            loot = '随机未持有装备' if len(p.get('armory', [])) < len(ITEMS) else '猫粮 ×3'
            attack = stats(p)['attack']
            estimate = (boss['hp'] + attack - 1) // attack
            hint = f'约需 {estimate} 次普攻，利用弱点和海克斯可加速'
        else:
            loot = ITEMS[boss['loot']].name if boss['loot'] else '猫粮 ×3'
            hint = '战利品已领取，完成任务仍可获得成长奖励'
        if p['dead']:
            hint = '请先重新领养猫咪，恢复经验和战斗奖励'
        self.prize.config(text=f'{hint}\n击败奖励   {BOSS_COINS} 鱼币  ·  {BOSS_XP} 经验  ·  {loot}')
        self.badges.delete('all')
        for i, key in enumerate(BOSSES):
            x = 78*i + 21
            draw_boss(self.badges, key, x, 24, 1)
            count = p.get('trophies', {}).get(key, 0)
            self.badges.create_text(x+32, 24, text=f'×{count}', fill=GOLD if count else MINT,
                                    font=('Consolas', -15, 'bold'))

        daily = p['daily']
        card = CARDS.get(daily['chosen'])
        if card:
            self.open_btn.pack_forget()
            self.boost.config(text=f'◆  {card["name"]}   ·   {card["tier"]}海克斯')
            self.desc.config(text=f'{card["desc"]}\n今日已触发 {daily["boosted"]} 次，午夜失效')
        else:
            self.boost.config(text='◆  每日海克斯')
            self.desc.config(text='每天随机三选一，给今天接下来的任务增加奖励或伤害。')
            self.open_btn.pack(fill='x')

        power = stats(p)
        self.balance.config(text=f'收藏 {len(p.get("armory", []))} / {len(ITEMS)}      鱼币 {p["coins"]}')
        self.build.config(text=f'Lv.{level_info(p["xp"])[0]}    攻击 {power["attack"]}    ·    每项基础奖励   '
                               f'{power["coins"]} 鱼币   {power["xp"]} 经验    ·    每级攻击 +1')
        suit = power['suit']
        status = f'已激活{suit}套装，攻击 +{SUITS[suit]}' if suit else '穿齐同系列三件可激活套装'
        self.suit.config(text=status + '    ·    铜叶 +3 攻击    /    星辉 +6 攻击')
        for key, (tile, button) in self.products.items():
            wearing = key in equipped(p)
            owned = key in p.get('armory', [])
            tile.config(highlightbackground=LEAF if wearing else '#dbd9c6')
            label = '已穿戴 · 卸下' if wearing else '穿戴' if owned else f'购买  {ITEMS[key].cost} 鱼币'
            button.config(text=label, bg=LEAF if wearing else MINT if owned else GOLD,
                          fg=CREAM if wearing else INK, state='disabled' if p['dead'] else 'normal')

    def scene(self, p):
        c = self.field
        c.delete('all')
        # Stepped hills, pines and fireflies behind both sprites.
        for x, y in ((13, 21), (130, 15), (88, 36), (191, 8), (287, 31), (206, 48)):
            c.create_rectangle(x-2, y, x+4, y+2, fill=GOLD, outline='')
            c.create_rectangle(x, y-2, x+2, y+4, fill=GOLD, outline='')
        for i, h in enumerate((40, 52, 48, 36, 26, 30, 38, 46, 56, 44, 34, 24, 30, 38, 48, 60)):
            c.create_rectangle(i*20, 108-h, i*20+20, 108, fill='#285147', outline='')
        for x, y in ((0, 26), (25, 55), (118, 53), (147, 32), (176, 47), (285, 47), (310, 22)):
            for j in range(6):
                r = 3 + j*3
                c.create_rectangle(x-r, y+j*10, x+r, 106, fill='#2f6857', outline='')
        c.create_rectangle(0, 102, 312, 120, fill=PINE, outline='')
        c.create_rectangle(0, 102, 312, 106, fill='#7aba80', outline='')
        pose = 'dead' if p['dead'] else 'jump' if not p['boss']['hp'] else 'idle'
        c.pet = frame(4, pose, 1, 1, False, p.get('breed', '橘猫'), p.get('gear', ''), equipped(p))
        c.create_image(66, 65, image=c.pet)
        draw_boss(c, p['boss']['id'], 240, 53, 4)
