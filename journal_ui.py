"""A letter tucked under the user's diary, on the same calendar page."""
from datetime import date
import tkinter as tk

from adventure_art import equipped
from adventure_ui import action, text, CREAM, GOLD, INK, LEAF, MINT, NIGHT
from cat_journal import has_content, has_journal, read_journal
from desktop_pet import frame


class JournalCard(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=NIGHT, padx=10, pady=7)
        self.app = app
        self.day = None
        self.opened = self.saved = self.ready = False
        self.columnconfigure(1, weight=1)
        self.icon = tk.Canvas(self, width=52, height=46, bg=NIGHT, highlightthickness=0)
        self.icon.grid(row=0, column=0, rowspan=2, padx=(0, 9))
        self.title = text(self, '猫咪的冒险日记', 15, GOLD, True)
        self.title.grid(row=0, column=1, sticky='w')
        self.hint = text(self, '', 13, CREAM)
        self.hint.grid(row=1, column=1, sticky='w')
        self.button = action(self, '', self.exchange, padx=10, pady=6)
        self.button.grid(row=0, column=2, rowspan=2, sticky='e', padx=(4, 0))
        self.story = text(self, '', 15, INK, justify='left', anchor='w')
        self.story.config(bg='#fff4d4', padx=12, pady=7)
        self.bind('<Configure>', self.wrap)

    def wrap(self, event):
        self.story.config(wraplength=max(220, event.width - 50))

    def load(self, day, body):
        self.day = day
        self.opened = False
        self.ready = day <= date.today() and has_content(body)
        self.saved = has_journal(self.app.store.db, str(day))
        self.refresh()

    def changed(self):
        # Typing and autosaving never generate or reveal the cat's story.
        ready = self.day <= date.today() and has_content(self.app.body.get('1.0','end-1c'))
        if self.ready != ready:
            self.ready = ready
            self.opened = False
            self.refresh()

    def exchange(self):
        if self.opened:
            self.opened = False
            self.refresh()
            self.app.play_sound('page')
            return
        self.app.save()
        story = read_journal(self.app.store.db, str(self.day))
        if not story:
            self.changed()
            return
        self.app.play_sound('page' if self.saved else 'journal')
        self.saved = self.opened = True
        # Keep a short punchline with its punctuation and give it a line of its own.
        breaks = [i+1 for i, ch in enumerate(story) if ch in '。！？' and 6 <= i < len(story)-4]
        if breaks:
            split = min(breaks, key=lambda n: abs(len(story) - n*2))
            if max(split, len(story)-split) <= 26:
                story = story[:split] + '\n' + story[split:]
        self.story.config(text=story)
        self.refresh()
        if self.day == date.today() and not self.app.cat.read()['dead']:
            self.app.pet.react('love')

    def refresh(self):
        c = self.icon
        c.delete('all')
        if self.opened:
            p = self.app.cat.read()
            c.pet = frame(2, 'idle', 0, 1, False, p.get('breed', '橘猫'), p.get('gear', ''), equipped(p))
            c.create_image(26, 23, image=c.pet)
            self.hint.config(text=f'{self.day:%Y 年 %m 月 %d 日}   ·   肉垫亲签')
            self.button.config(text='收起', bg=MINT, state='normal')
            self.story.grid(row=2, column=0, columnspan=3, pady=(5, 3), sticky='ew')
            return

        self.story.grid_remove()
        self.story.config(text='')
        # A tiny wax-sealed envelope. The red heart lights when an entry is ready.
        c.create_rectangle(4, 10, 48, 39, fill=GOLD if self.ready else MINT, outline='')
        c.create_rectangle(6, 12, 46, 37, fill=CREAM, outline='')
        for i in range(6):
            for x in (6+3*i, 42-3*i):
                c.create_rectangle(x, 13+2*i, x+4, 15+2*i, fill='#c59958', outline='')
        for y, row in enumerate(('0110110','1111111','1111111','0111110','0011100','0001000')):
            for x, bit in enumerate(row):
                if bit == '1':
                    c.create_rectangle(19+2*x, 20+2*y, 21+2*x, 22+2*y,
                                       fill='#db5d46' if self.ready else '#839887', outline='')
        if self.ready:
            self.hint.config(text='那天的故事，已经收好啦。' if self.saved else '我也写好啦，换着看吧！')
            self.button.config(text='再读一遍' if self.saved else '写完了，交换日记',
                               bg=GOLD, state='normal')
        else:
            future = self.day > date.today()
            self.hint.config(text='等这一天到来再交换吧。' if future else '写下你的故事，就能交换日记。')
            self.button.config(text='尚未解锁', bg=LEAF, disabledforeground=MINT, state='disabled')
