"""Daily augment pack, drawn directly in the Tk event loop."""
import math
import random
import time
import tkinter as tk


INK, GREEN, MINT, CREAM, GOLD = '#122f30', '#27594c', '#bdebd1', '#fff6d9', '#ffcf69'
TIERS = {
    '白银': ('#b2dfec', '#46728d', '#24485e'),
    '黄金': ('#ffcf69', '#a06032', '#633b27'),
    '棱彩': ('#ebc0ff', '#a253a1', '#4f3c70'),
}
CENTERS = (150, 380, 610)
ICONS = {
    'coin': (
        '....ooooo....', '..oowwwwwgo..', '.owggggggggo.', '.owggbbgggbo.',
        'owggbwgggggbo', 'owgbwgbgbbgbo', 'owgbwgbgbbgbo', 'owgbggbgbggbo',
        'owggbbgbgggbo', '.oggggggggbo.', '.ogggggggbbo.', '..oobbbbboo..', '....ooooo....'),
    'star': (
        '......o......', '.....owo.....', '.....owo.....', '....owggo....',
        'oooowwgggoooo', 'owwwwggggggbo', '.owgggwgggbo.', '..owgggggbo..',
        '...ogggggbo..', '..owggbggbo..', '..ogbooogbo..', '..obo...obo..', '..o.......o..'),
    'sword': (
        '.........oooo', '........owwco', '.......owwcco', '......owwccbo',
        '.....owwccbo.', '...oowwccbo..', '..ogooccbo...', '...ogbobo....',
        '...oogo......', '..obobgo.....', '.ogbo.o......', 'ogbo.........', '.oo..........'),
    'heart': (
        '.............', '..ooo...ooo..', '.orwro.orrrro', 'orwwrroorrppo',
        'orwrrrrrrrrpo', 'orrrrrrrrrrpo', 'oprrrrrrrrrpo', '.oprrrrrrrpo.',
        '..oprrrrrpo..', '...oprrrpo...', '....oprpo....', '.....opo.....', '......o......'),
    'bolt': (
        '.......ooooo.', '......owwgo..', '.....owwgo...', '....owwgo....',
        '...owwgo.....', '..owwgggoooo.', '.owggggggbo..', '.ooooggkbo...',
        '....owgbo....', '...owgbo.....', '..ogbo.......', '.obo.........', '.o...........'),
    'fish': (
        '.............', '....ooo......', '...occco.....', 'o.ooooooo....',
        'oowwwwwwwooo.', 'occccccccccwo', 'occwcwcwccoko', 'occccccccccwo',
        'oobbbbbboooo.', 'o..occbo.....', '....ooo......', '.............', '.............'),
    'cat': (
        '.oo.........oo.', '.ogo.......ogo.', '.oggoooooooggo.', '.ogrgggggggrgo.',
        'oggggbgggbggggo', 'oggggggbggggggo', 'ogwokgggggokwgo', 'oggkkgggggkkggo',
        'oggggwwrwwggggo', '.owwwwwbwwwwwo.', '..oowwwwwwwoo..', '....ooooooo....'),
}
PIXELS = dict(o='#0b212b', k='#36272c', g=GOLD, b='#d67c39', w='#fffee6',
              c='#6fdfda', r='#ff8780', p='#d94862')


def _ease(value):
    return 1 - (1 - min(1, max(0, value))) ** 3


class _Pack(tk.Canvas):
    """Use a 760 x 480 drawing space, including for pointer hit testing."""
    def __init__(self, win, cards, on_pick, sound):
        super().__init__(win, bg=INK, highlightthickness=0)
        self.cards, self.on_pick = cards, on_pick
        self.sound = sound
        self.win = win
        self.selected = self.hover = None
        self.scale_factor = 1
        self.dx = self.dy = 0
        self.timer = None
        self.ready = False
        self.previous = win.grab_current()
        self.bind('<Configure>', self.resize)
        self.bind('<Destroy>', self.cleanup)
        self.bind('<Button-1>', self.click)
        self.bind('<Motion>', self.motion)
        self.bind('<Leave>', lambda event: self.highlight(None))
        win.bind('<KeyPress>', self.key)
        self.pack(fill='both', expand=True)
        self.start = time.monotonic()
        self.animate()

    def cleanup(self, event):
        self.sound('pack_stop')
        if self.timer is not None:
            self.after_cancel(self.timer)
        if self.previous and self.previous.winfo_exists():
            if self.win.grab_current() in (None, self.win):
                self.previous.grab_set()

    def resize(self, event):
        self.scale_factor = min(event.width/760, event.height/480)
        self.dx = (event.width-760*self.scale_factor)/2
        self.dy = (event.height-480*self.scale_factor)/2
        self.draw()

    def rect(self, x, y, w, h, fill, cut=0):
        self.create_polygon(x+cut, y, x+w-cut, y, x+w, y+cut, x+w, y+h-cut,
                            x+w-cut, y+h, x+cut, y+h, x, y+h-cut, x, y+cut, fill=fill)

    def text(self, x, y, value, size, color=CREAM, bold=False, width=0):
        # Negative Tk font sizes are pixels, independent of Windows point scaling.
        font = ('Microsoft YaHei UI', -max(1, round(size*self.scale_factor)),
                'bold' if bold else 'normal')
        self.create_text(x, y, text=value, font=font, fill=color, justify='center',
                         width=round(width*self.scale_factor))

    def sparkle(self, x, y, radius, color):
        r = radius
        self.create_polygon(x, y-r, x+.22*r, y-.22*r, x+r, y, x+.22*r, y+.22*r,
                            x, y+r, x-.22*r, y+.22*r, x-r, y, x-.22*r, y-.22*r, fill=color)

    def icon(self, name, x, y, unit):
        rows = ICONS[name]
        for row, letters in enumerate(rows):
            for col, mark in enumerate(letters):
                if mark != '.':
                    self.rect(x+(col-len(letters)/2)*unit, y+(row-len(rows)/2)*unit,
                              unit, unit, PIXELS[mark])

    def backdrop(self):
        rng = random.Random(37)
        for _ in range(70):
            x, y = rng.randrange(760), rng.randrange(420)
            if y > 94 or (y < 60 and x < 613 and not 255 < x < 505):
                self.sparkle(x, y, rng.choice((2, 3, 5)), '#568177')
        for i in range(20):
            x = 40*i
            y = 332+rng.randrange(50)
            for j in range(4):
                self.rect(x-9-4*j, y+12*j, 18+8*j, 22, '#1a413e', 8)
            self.rect(x-23, y+57, 46, 156, '#1a413e')
        self.rect(-2, 431, 764, 60, INK)
        self.text(380, 39, '每日海克斯', 27, CREAM, True)
        for x in (274, 486):
            self.sparkle(x, 39, 10, GOLD)
        self.text(380, 75, '三选一    ·    确认后，今天新完成的任务可获得加成', 14, MINT)
        self.text(685, 37, '稍后再选   Esc', 14, GOLD if self.hover == 'exit' else MINT)

    def packet(self, t):
        # Shake, tear the crimped foil, then let the empty wrapper fall away.
        x = 380+math.sin(45*t)*min(6, t*11)
        seal = 112-8*math.sin(min(.48, t)*math.pi/.48)
        y = seal+116+420*max(0, (t-.56)/.48)**2
        if y < 590:
            self.rect(x-82, y-92, 164, 203, '#082429', 7)
            self.rect(x-80, y-95, 160, 202, GOLD, 6)
            self.rect(x-75, y-91, 150, 184, '#327565')
            self.rect(x-66, y-82, 132, 166, '#19433f', 12)
            for n in range(-72, 74, 8):
                self.rect(x+n, y+94, 3, 12, '#d68c41')
            self.text(x, y-54, '冒 险 补 给', 18, GOLD, True)
            self.sparkle(x, y+5, 50, '#437668')
            self.icon('cat', x, y+4, 5)
            self.text(x, y+58, '★    ★    ★', 16, MINT)
            for d in (-1, 1):
                self.sparkle(x+53*d, y+18*d, 9, CREAM)
        tear = _ease((t-.48)/.48)
        x, y = x-156*tear, seal-185*tear
        self.rect(x-80, y, 160, 25, GOLD, 4)
        for n in range(-72, 74, 8):
            self.rect(x+n, y+2, 3, 15, '#d68c41')
            self.rect(x+n, y+22, 6, 5, GOLD)

    def card(self, i, x, y, flip=1, zoom=1):
        card = self.cards[i]
        light, mid, dark = TIERS[card['tier']]
        half = max(2, 104*abs(flip)*zoom)
        if flip < .93:
            h = 128*zoom
            self.rect(x-half, y-h, 2*half, 2*h, light, min(10, half))
            if half > 8:
                self.rect(x-half+4, y-h+4, 2*half-8, 2*h-8, dark, min(10, half-4))
                self.sparkle(x, y, half*.52, light)
            return
        active = self.selected == i
        if active or self.hover == i:
            y -= 8
            self.rect(x-109, y-133, 218, 266, GOLD if active else MINT, 15)
        self.rect(x-104, y-122, 208, 258, '#0a2427', 12)
        self.rect(x-104, y-128, 208, 256, dark, 12)
        self.rect(x-101, y-125, 202, 250, light, 10)
        self.rect(x-97, y-121, 194, 242, CREAM, 8)
        self.rect(x-94, y-118, 188, 120, dark, 7)
        self.rect(x-94, y-6, 188, 8, dark)
        self.rect(x-84, y-109, 42, 22, light, 4)
        self.text(x-63, y-98, card['tier'], 13, INK, True)
        self.text(x+70, y-98, f'0{i+1}', 14, light, True)
        self.rect(x-41, y-94, 82, 82, mid, 24)
        self.rect(x-37, y-90, 74, 74, dark, 22)
        for d in (-1, 1):
            self.sparkle(x+60*d, y-54+14*d, 10, light)
            self.sparkle(x+76*d, y-54-9*d, 4, CREAM)
        self.icon(card['icon'], x, y-53, 4)
        self.rect(x-94, y+2, 188, 3, light)
        if card['tier'] == '棱彩':
            for n, color in enumerate(('#ee9dd8', '#8de8ff', '#8af5c2', GOLD)):
                self.rect(x-94+47*n, y+2, 47, 3, color)
        self.text(x, y+22, card['name'], 19, INK, True)
        desc = card['desc']
        size = 15 if len(desc) <= 24 else 13
        # Keep rewards and their amounts on the same line where possible.
        if '，' in desc:
            desc = desc.replace('，', '\n')
        elif '和' in desc:
            desc = desc.replace('获得 ', '获得\n', 1)
        self.text(x, y+66, desc, size, GREEN, width=182)
        if active:
            self.rect(x-49, y+97, 98, 28, GREEN, 5)
            self.text(x, y+111, '✓  已选中', 14, CREAM, True)
        else:
            self.sparkle(x, y+107, 6, mid)

    def draw(self):
        self.delete('all')
        self.backdrop()
        t = time.monotonic()-self.start
        if not self.ready:
            if t < 1:
                self.packet(t)
            for i, dest in enumerate(CENTERS):
                u = t-.58-i*.095
                if u > 0:
                    lift = _ease(u/.59)
                    flip = -math.cos(math.pi*min(1, max(0, (u-.40)/.46)))
                    y = 237+12*(1-lift)-33*math.sin(math.pi*lift)
                    self.card(i, 380+(dest-380)*lift, y, flip, .57+.43*lift)
            if t >= .48:
                elapsed = t-.48
                for n in range(45):
                    angle = n*2.4
                    speed = 105+n*11
                    self.sparkle(380+speed*math.cos(angle)*elapsed,
                                 132+speed*math.sin(angle)*elapsed+215*elapsed**2,
                                 max(1, (1.6-elapsed)*(3+n%6)), (GOLD, MINT, CREAM)[n%3])
            self.text(380, 450, '点击跳过动画   /   空格', 15, GOLD, True)
        else:
            for i, x in enumerate(CENTERS):
                self.card(i, x, 237)
            if self.selected is not None:
                self.rect(269, 389, 222, 43, '#be854b', 8)
                self.rect(269, 385, 222, 43, CREAM if self.hover == 'ok' else GOLD, 8)
                self.text(380, 406, '确认选择    ↵', 17, INK, True)
            else:
                self.text(380, 407, '点击一张卡牌，再确认选择', 16, CREAM, True)
            self.text(380, 454, '数字键 1–3 或方向键选牌    ·    回车确认    ·    当天无法更换', 14, MINT)
        self.scale('all', 0, 0, self.scale_factor, self.scale_factor)
        self.move('all', self.dx, self.dy)

    def animate(self):
        self.timer = None
        self.ready = time.monotonic()-self.start >= 1.75
        self.draw()
        if not self.ready:
            self.timer = self.after(24, self.animate)

    def skip(self):
        self.sound('pack_stop')
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None
        self.ready = True
        self.draw()

    def target(self, event):
        x, y = (event.x-self.dx)/self.scale_factor, (event.y-self.dy)/self.scale_factor
        if 630 <= x <= 742 and 20 <= y <= 54:
            return 'exit'
        if self.ready:
            if 101 <= y <= 365:
                for i, center in enumerate(CENTERS):
                    if abs(x-center) <= 104:
                        return i
            if self.selected is not None and 269 <= x <= 491 and 385 <= y <= 432:
                return 'ok'

    def motion(self, event):
        self.highlight(self.target(event))

    def highlight(self, target):
        if target != self.hover:
            self.hover = target
            self.configure(cursor='hand2' if target is not None else '')
            self.draw()

    def click(self, event):
        target = self.target(event)
        if target == 'exit':
            self.win.destroy()
        elif not self.ready:
            self.skip()
        elif target == 'ok':
            self.confirm()
        elif target is not None:
            self.selected = target
            self.sound('card')
            self.draw()

    def key(self, event):
        key = event.keysym
        if key == 'Escape':
            self.win.destroy()
        elif key in ('Return', 'KP_Enter', 'space'):
            if not self.ready:
                self.skip()
            elif self.selected is not None:
                self.confirm()
        elif key in ('1', '2', '3', 'Left', 'Right'):
            if key.isdigit():
                self.selected = int(key)-1
            elif self.selected is None:
                self.selected = 0 if key == 'Right' else 2
            else:
                self.selected = (self.selected + (1 if key == 'Right' else -1)) % 3
            self.hover = None
            self.skip()
            self.sound('card')

    def confirm(self):
        choice = self.cards[self.selected]['id']
        self.win.destroy()
        self.on_pick(choice)


def open_pack(parent, cards, on_pick, sound=lambda name: None):
    """Present three offers. Only an explicit confirmation commits the pick."""
    win = tk.Toplevel(parent, bg=INK)
    win.title('LifeOS  ·  每日海克斯')
    owner = parent.winfo_toplevel()
    win.transient(owner)
    win.minsize(608, 384)
    x = owner.winfo_rootx() + (owner.winfo_width()-760)//2
    y = owner.winfo_rooty() + (owner.winfo_height()-480)//2
    win.geometry(f'760x480+{x}+{y}' if x >= 0 and y >= 0 else '760x480')
    pack = _Pack(win, cards, on_pick, sound)
    win.grab_set()
    pack.focus_set()
    return win
