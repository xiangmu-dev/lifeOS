import os
import sys
if getattr(sys,'frozen',False):
    for key in ('TCL_LIBRARY','TK_LIBRARY'):
        if key in os.environ:
            os.environ[key]=os.environ[key].replace(chr(92),'/')
from sound_player import SoundPlayer
from planner import Planner,profile,about
from desktop_pet import DesktopPet
from kitten import Cat, SHOP
from studio import Studio
from desktop_pet import frame
from adventure_art import equipped
from adventure_ui import AdventureUI, Commissions
from journal_ui import JournalCard
import sqlite3
import tkinter as tk
from tkinter import messagebox
from datetime import date, datetime, timedelta
from pathlib import Path

PAPER, INK, GREEN, MINT, GOLD = '#faf6e8','#303e36','#315f50','#dceacf','#f6cc72'
FONT = 'Microsoft YaHei UI'
CYCLES = ('仅当天','每天','每周同一天','自选星期')
WEEK = '一二三四五六日'


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS diary(day TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE IF NOT EXISTS task(id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT, start TEXT, cycle INTEGER, days TEXT, alarm TEXT);
        CREATE TABLE IF NOT EXISTS state(task INTEGER, day TEXT, done INTEGER DEFAULT 0,
          alerted INTEGER DEFAULT 0, PRIMARY KEY(task,day));
        """)

    def write(self, sql, args):
        with self.db:
            self.db.execute(sql, args)

    def note(self, day):
        row = self.db.execute('SELECT body FROM diary WHERE day=?',(day,)).fetchone()
        return row[0] if row else ''

    def save(self, day, body):
        if day>str(date.today()):
            raise ValueError('不能编写未来日记')
        self.write('INSERT OR REPLACE INTO diary VALUES (?,?)',(day,body))

    def history(self, start, end):
        return self.db.execute("SELECT * FROM diary WHERE day BETWEEN ? AND ? AND body!='' ORDER BY day DESC",(start,end)).fetchall()

    def tasks(self, day):
        return self.db.execute("""SELECT t.*, COALESCE(s.done,0) completed, COALESCE(s.alerted,0) sent
          FROM task t LEFT JOIN state s ON t.id=s.task AND s.day=?
          WHERE (cycle=0 AND start=?) OR (cycle!=0 AND start<=? AND instr(days,?)>0)
          ORDER BY completed, alarm='', alarm, id""",(day,day,day,str(date.fromisoformat(day).weekday()))).fetchall()

    def flag(self, key, day, field, value):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO state(task,day) VALUES (?,?)',(key,day))
            self.db.execute(f'UPDATE state SET {field}=? WHERE task=? AND day=?',(value,key,day))

    def due(self, now):
        day = now.date().isoformat()
        return [r for r in self.tasks(day) if r['alarm'] and r['alarm']<=now.strftime('%H:%M')
                and not r['completed'] and not r['sent']]

    def delete(self, key):
        with self.db:
            self.db.execute('DELETE FROM task WHERE id=?',(key,))
            self.db.execute('DELETE FROM state WHERE task=?',(key,))


def label(parent, text, size=11, color=INK, bold=False):
    return tk.Label(parent,text=text,bg=parent['bg'],fg=color,font=(FONT,size,'bold' if bold else 'normal'))


def button(parent, text, command, bg=MINT):
    return tk.Button(parent,text=text,command=command,bg=bg,fg=INK,activebackground=GOLD,
                     font=(FONT,10,'bold'),relief='flat',cursor='hand2',padx=10,pady=4)


def panel(parent, bg=PAPER):
    return tk.Frame(parent,bg=bg,highlightbackground=INK,highlightthickness=2,padx=16,pady=14)


def scrollbox(parent, kind, **kw):
    wrap = tk.Frame(parent,bg=PAPER)
    wrap.pack(fill='both',expand=True,pady=10)
    bar = tk.Scrollbar(wrap)
    box = kind(wrap,yscrollcommand=bar.set,relief='flat',fg=INK,bg='#fffdf5',
               font=(FONT,11),highlightthickness=0,**kw)
    bar.config(command=box.yview)
    bar.pack(side='right',fill='y')
    box.pack(fill='both',expand=True)
    return box


class App:
    def __init__(self, root, store):
        self.root, self.store = root, store
        self.today = self.day = date.today()
        self.pending = None
        root.title('LifeOS  ·  任务与日记')
        root.geometry('1080x760')
        root.minsize(940,600)
        root.configure(bg='#e6e2cf')
        root.report_callback_exception = lambda typ, err, tb: messagebox.showerror('操作失败',str(err))
        header = tk.Frame(root,bg=GREEN,padx=20,pady=9)
        header.pack(fill='x')
        icon = tk.Canvas(header,width=40,height=40,bg=GREEN,highlightthickness=0)
        icon.pack(side='left')
        for y,line in enumerate(['     xxx',' xx  xxx',' xxxx x ','  xxx   ','   x    ',' xxxxxx ','  xxxx  ','  xxxx  ']):
            for x,c in enumerate(line):
                if c=='x':
                    icon.create_rectangle(x*5,y*5,x*5+5,y*5+5,fill=MINT if y<5 else GOLD,outline='')
        label(header,' LifeOS',19,PAPER,True).pack(side='left')
        button(header,'今天',lambda:self.go(date.today()),GOLD).pack(side='right',padx=8)
        button(header,'▶',lambda:self.go(self.day+timedelta(days=1))).pack(side='right')
        self.heading = label(header,'',13,PAPER,True)
        self.heading.pack(side='right',padx=12)
        button(header,'◀',lambda:self.go(self.day-timedelta(days=1))).pack(side='right')
        footer=tk.Frame(root,bg=root['bg'])
        footer.pack(side='bottom',fill='x',padx=20,pady=4)
        self.settings_button=button(footer,'设置与备份',lambda:None)
        self.settings_button.pack(side='right')
        button(footer,'关于',lambda:about(self)).pack(side='right',padx=6)
        button(footer,'猫咪档案',lambda:profile(self)).pack(side='right')
        label(footer,'单击摸头，右键照料。可从托盘或设置退出 LifeOS。',10,GREEN).pack(side='left')
        self.cat = Cat(store.db)
        self.sounds = SoundPlayer(root)
        self.sound = button(header,'',lambda:self.care('音效'))
        self.sound.pack(side='left',padx=16)
        root.bind_all('<ButtonRelease-1>',self.click,add='+')
        home = panel(root,MINT)
        home.config(pady=6)
        home.pack(fill='x',padx=20,pady=(10,0))
        self.picture = tk.Canvas(home,width=120,height=104,bg=MINT,highlightthickness=0)
        self.picture.pack(side='left')
        self.picture.config(cursor='hand2')
        self.picture.bind('<Button-1>',lambda e:profile(self))
        info = tk.Frame(home,bg=MINT)
        info.pack(side='left',padx=8)
        self.stats = label(info,'',13,GREEN,True)
        self.health = label(info,'',10)
        self.event = label(info,'',10,GREEN)
        self.feedback = label(info,'',10,GREEN,True)
        for line in (self.stats,self.health,self.event,self.feedback):
            line.pack(anchor='w')
        controls = tk.Frame(home,bg=MINT)
        controls.pack(side='right')
        self.inventory = label(controls,'',10)
        self.inventory.pack()
        row = tk.Frame(controls,bg=MINT)
        row.pack()
        self.feed = button(row,'喂饭',self.feed_or_adopt,GOLD)
        self.feed.pack(side='left')
        for action in ('陪玩','用药'):
            button(row,action,lambda a=action:self.care(a),PAPER).pack(side='left',padx=3)
        button(row,'商店与规则',self.shop,GOLD).pack(side='left')
        self.adventure = AdventureUI(self)
        self.show_cat()
        main = tk.Frame(root,bg=root['bg'])
        main.pack(fill='both',expand=True,padx=20,pady=(10,0))
        main.columnconfigure(0,weight=4,uniform='cards')
        main.columnconfigure(1,weight=5,uniform='cards')
        main.rowconfigure(0,weight=1)
        left,right = panel(main),panel(main)
        left.grid(row=0,column=0,sticky='nsew',padx=(0,8))
        right.grid(row=0,column=1,sticky='nsew',padx=(8,0))
        page=panel(main)
        page.grid(row=0,column=1,sticky='nsew',padx=(8,0))
        self.planner=Planner(self,page,right)
        self.planner.hide()
        self.heading.config(cursor='hand2')
        self.heading.bind('<Button-1>',lambda e:self.planner.hide())
        left.config(pady=8,padx=12)
        actions = tk.Frame(left,bg=PAPER)
        actions.pack(side='bottom',fill='x')
        for name,action in [('＋ 新建',self.edit),('完成 / 撤销',self.toggle),('编辑',lambda:self.edit(self.selected()) if self.selected() else None),('删除',self.remove)]:
            b = button(actions,name,action,GOLD if name.startswith('＋') else MINT)
            b.config(padx=6)
            b.pack(side='left',padx=2,expand=True,fill='x')
        self.commissions = Commissions(self,left)
        self.commissions.pack(fill='x')
        self.progress = label(left,'',13,GREEN,True)
        self.progress.pack(anchor='w')
        self.detail = label(left,'',10,GREEN)
        self.detail.config(wraplength=330,justify='left')
        self.detail.pack(side='bottom',anchor='w',pady=(0,4))
        self.list = scrollbox(left,tk.Listbox,width=1,height=4,selectbackground=MINT,
                              selectforeground=INK,activestyle='none',exportselection=False)
        self.compact = False
        left.bind('<Configure>', self.resize_tasks)
        self.list.bind('<Double-Button-1>',lambda e:self.toggle())
        self.list.bind('<space>',lambda e:self.toggle())
        self.list.bind('<<ListboxSelect>>',lambda e:self.describe())
        top = tk.Frame(right,bg=PAPER)
        top.pack(fill='x')
        label(top,'我的日记',15,GREEN,True).pack(side='left')
        button(top,'返回月历',self.planner.hide,GOLD).pack(side='right',padx=4)
        button(top,'历史回看',self.history).pack(side='right')
        bottom = tk.Frame(right,bg=PAPER)
        bottom.pack(side='bottom',fill='x',pady=(6,0))
        self.status = label(bottom,'',10,GREEN)
        self.status.pack(side='left')
        self.save_button = button(bottom,'保存  Ctrl+S',lambda:self.save(explicit=True),GOLD)
        self.save_button.pack(side='right')
        self.journal = JournalCard(right,self)
        self.journal.pack(side='bottom',fill='x')
        self.body = scrollbox(right,tk.Text,width=1,height=4,wrap='char',undo=True,padx=12,pady=8,spacing3=5)
        right.bind('<Configure>',self.resize_diary)
        self.body.bind('<<Modified>>',self.changed)
        root.bind('<Control-s>',lambda e:self.save(explicit=True))
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.load()
        self.pet_button = button(header,'桌宠',lambda:self.pet.toggle())
        self.pet_button.pack(side='left')
        self.pet = DesktopPet(self)
        self.studio = Studio(self,header,button)
        root.after(500,self.tick)

    def click(self,event):
        if isinstance(event.widget,(tk.Button,tk.Checkbutton,tk.Radiobutton,tk.Listbox)):
            self.play_sound('click')

    def play_sound(self, name):
        self.sounds.play(name)

    def show_cat(self,msg=None):
        p = self.cat.advance(date.today())
        if hasattr(self,'pet'):
            self.pet.update(p)
            if msg and msg.startswith('任务完成'):
                self.pet.react('jump')
                self.pet.say('又完成一件事啦！')
        if hasattr(self,'studio'):
            self.studio.refresh()
        self.adventure.refresh(p)
        self.enabled = p['sound']
        self.sounds.enable(self.enabled)
        self.sound.config(text='音效 '+('开' if self.enabled else '关'))
        stage = int(p['xp']>=40)+int(p['xp']>=120)
        age = ('幼猫','少年猫','成年猫')[stage]
        breed=p.get('breed','橘猫')
        self.picture.image=frame(3+int(stage>0),'dead' if p['dead'] else 'sick' if p['sick'] else 'idle',0,-1,False,breed,p.get('gear',''),equipped(p))
        self.picture.delete('all')
        self.picture.create_image(60,52,image=self.picture.image)
        gap = (date.today()-date.fromisoformat(p['fed'])).days
        state = '今天已吃饱' if gap<=0 else f'已 {gap} 天未喂，距离世 {7-gap} 天'
        if p['sick']:
            state = '生病中 · '+state+'，请喂饱后用药'
        self.stats.config(text=f"{p.get('name',breed)} · {age}  ♥{p.get('bond',0)}    总经验 {p['xp']}    鱼币 {p['coins']}")
        self.health.config(text='已离世' if p['dead'] else state,fg='#983b30' if gap or p['sick'] else INK)
        self.event.config(text=p['event'].replace('小橘',p.get('name',breed)))
        hint = '每项今日任务首次完成时，猫咪自动攻击 Boss'
        if not p['daily']['chosen']:
            hint = '先开海克斯卡包，今天完成任务有加成'
        elif not p['boss']['hp']:
            hint = '本周 Boss 已击败，任务仍有鱼币和经验奖励'
        if p['dead']:
            hint = '目前任务只奖励基础鱼币，重新领养后恢复冒险'
        self.feedback.config(text=msg or hint)
        self.inventory.config(text='     '.join(f'{k} × {p[k]}' for k in SHOP))
        self.feed.config(text='重新领养' if p['dead'] else '喂饭')

    def feed_or_adopt(self):
        if self.cat.advance(date.today())['dead']:
            if messagebox.askyesno('重新领养','领养新猫咪？经验清零，保留鱼币和物品。'):
                self.care('重新领养')
        else:
            self.care('喂饭')

    def care(self,action):
        msg = self.cat.act(action).replace('小橘',self.cat.read().get('name','小橘'))
        self.show_cat(msg)
        if '经验' in msg:
            self.pet.react('eat' if action=='喂饭' else 'jump')
            self.play_sound('eat' if action=='喂饭' else 'play')
        elif action in ('重新领养', '音效'):
            self.play_sound('wake' if action=='重新领养' else 'save')
        else:
            self.play_sound('heal' if msg=='用药成功' else 'error')
        return msg

    def shop(self):
        win = tk.Toplevel(self.root,bg=PAPER,padx=20,pady=16)
        win.title('猫咪杂货铺')
        win.transient(self.root)
        win.grab_set()
        balance = label(win,'',12,GREEN,True)
        balance.pack(pady=8)
        def buy(item=None):
            msg = self.cat.act(item) if item else ''
            p = self.cat.read()
            balance.config(text=f"鱼币 {p['coins']}  "+msg)
            self.show_cat(msg)
            if item:
                self.play_sound('buy' if msg.endswith('成功') else 'error')
        buy()
        for item,price in SHOP.items():
            button(win,f'购买 {item}   /   {price} 鱼币',lambda i=item:buy(i),GOLD).pack(fill='x',pady=3)
        def size_shop():
            win.destroy()
            self.adventure.open_size()
        button(win,'桌宠体型商店   ·   调整大小',size_shop).pack(fill='x',pady=(4,9))
        for line in ('每次购买或使用 1 件，喂饭和陪玩每天各一次。',
                     '喂饭 +5 经验，吃饱后用逗猫棒陪玩 +8 经验。',
                     '40 经验长成少年猫，120 经验长成成年猫。',
                     '按自然日计算，关闭程序期间也计时。',
                     '距上次喂饭满 3 天生病，喂饱后用药康复。',
                     '连续 7 天未喂会离世，之后可以重新领养。'):
            label(win,line,10).pack(anchor='w',pady=2)

    def changed(self,event):
        if self.body.edit_modified():
            self.body.edit_modified(False)
            if self.day>date.today():
                return
            self.journal.changed()
            self.status.config(text='等待保存…')
            if self.pending:
                self.root.after_cancel(self.pending)
            self.pending = self.root.after(700,self.save)

    def save(self,explicit=False):
        if self.pending:
            self.root.after_cancel(self.pending)
            self.pending = None
        if self.day>date.today() or self.body['state']=='disabled':
            return
        body = self.body.get('1.0','end-1c')
        self.status.config(text='尚未保存')
        if body!=self.store.note(str(self.day)):
            self.store.save(str(self.day),body)
        if explicit:
            self.play_sound('save')
        self.status.config(text=f'{len(body)} 字  ·  已保存')

    def close(self):
        self.save()
        self.root.destroy()

    def go(self, day):
        self.save()
        self.day = day
        self.load()

    def load(self):
        self.planner.render()
        self.heading.config(text=f'{self.day}  周{WEEK[self.day.weekday()]}')
        body = self.store.note(str(self.day))
        self.body.config(state='normal')
        self.body.delete('1.0','end')
        self.body.insert('1.0',body)
        self.body.edit_reset()
        self.body.edit_modified(False)
        self.journal.load(self.day,body)
        self.status.config(text=f'{len(body)} 字  ·  自动保存')
        future = self.day>date.today()
        self.save_button.config(state='disabled' if future else 'normal')
        if future:
            self.body.config(state='disabled')
            self.status.config(text='未来日记只读，可提前安排任务')
        self.refresh()

    def resize_tasks(self, event):
        # Reserve space for personal tasks on 600px-high windows.
        compact = event.height < 380
        if self.compact == compact:
            return
        self.compact = compact
        for b in self.commissions.buttons:
            b.config(pady=0 if compact else 3, highlightthickness=0 if compact else 1)
        self.list.master.pack_configure(pady=2 if compact else 10)
        if compact:
            self.detail.pack_forget()
        else:
            self.detail.pack(side='bottom', anchor='w', pady=(0,4), before=self.list.master)

    def resize_diary(self, event):
        compact = event.height < 370
        if getattr(self, 'diary_compact', None) == compact:
            return
        self.diary_compact = compact
        event.widget.config(pady=4 if compact else 14)
        self.body.master.pack_configure(pady=2 if compact else 10)
        self.body.config(pady=2 if compact else 8, spacing3=1 if compact else 5)

    def refresh(self):
        self.commissions.refresh()
        if hasattr(self,'studio'):
            self.studio.refresh_tasks()
        self.rows = self.store.tasks(str(self.day))
        self.list.delete(0,'end')
        for r in self.rows:
            self.list.insert('end',('  ✓  ' if r['completed'] else '  □  ')+(r['alarm'] or '--:--')+'   '+r['title'])
            if r['completed']:
                self.list.itemconfig('end',fg='#728574')
        self.progress.config(text=f"我的任务    {sum(r['completed'] for r in self.rows)} / {len(self.rows)}")
        if self.rows:
            self.list.selection_set(0)
        self.describe()

    def selected(self):
        idx = self.list.curselection()
        return self.rows[idx[0]] if idx else None

    def describe(self):
        r = self.selected()
        self.detail.config(text=r['title'][:45]+'  ·  '+CYCLES[r['cycle']]+'  ·  双击切换完成状态' if r else '点击新建，安排这一天')

    def toggle(self):
        r = self.selected()
        if r:
            self.complete(r, str(self.day))

    def complete(self, row, day):
        msg = self.cat.toggle(row['id'], day, int(not row['completed']))
        self.show_cat(msg)
        reward = self.cat.last_reward
        if reward:
            if not reward.victory:
                self.play_sound('level' if reward.level_up else 'attack' if reward.damage else 'task')
        else:
            self.play_sound('undo' if row['completed'] else 'error' if day > str(date.today()) else 'save')
        self.adventure.attack(reward)
        if row['id'] < 0:
            self.commissions.refresh()
            self.studio.refresh_tasks()
        else:
            self.refresh()

    def remove(self):
        r = self.selected()
        if r and messagebox.askyesno('删除任务','删除「'+r['title']+'」？重复任务会删除整个系列及完成记录。'):
            self.store.delete(r['id'])
            self.refresh()

    def edit(self,r=None):
        win = tk.Toplevel(self.root,bg=PAPER,padx=20,pady=20)
        win.title('编辑整个任务系列' if r else '新建任务')
        win.transient(self.root)
        win.grab_set()
        start = r['start'] if r else str(self.day)
        label(win,'任务名称   ·   起始日 '+start).pack(anchor='w')
        title = tk.Entry(win,font=(FONT,12),width=36)
        title.pack(fill='x',pady=8)
        title.focus_set()
        cycle = tk.IntVar(value=r['cycle'] if r else 0)
        for i,name in enumerate(CYCLES):
            tk.Radiobutton(win,text=name,variable=cycle,value=i,bg=PAPER,font=(FONT,10)).pack(anchor='w')
        week = tk.Frame(win,bg=PAPER)
        week.pack(pady=6)
        checks = []
        for i,name in enumerate(WEEK):
            var = tk.BooleanVar(value=str(i) in r['days'] if r else i==self.day.weekday())
            checks.append(var)
            tk.Checkbutton(week,text=name,variable=var,bg=PAPER).pack(side='left')
        label(win,'提醒时间（24 小时制，如 09:30，留空不提醒）',10).pack(anchor='w')
        alarm = tk.Entry(win,font=(FONT,12))
        alarm.pack(fill='x',pady=8)
        if r:
            title.insert(0,r['title'])
            alarm.insert(0,r['alarm'])

        def commit():
            name = title.get().strip()
            when = alarm.get().strip()
            mode = cycle.get()
            days = ['', '0123456',str(date.fromisoformat(start).weekday()),
                    ''.join(str(i) for i,v in enumerate(checks) if v.get())][mode]
            if not name or (mode==3 and not days):
                return messagebox.showwarning('请补充','请输入任务名称，自选星期至少选择一天。',parent=win)
            if when:
                try:
                    when = datetime.strptime(when,'%H:%M').strftime('%H:%M')
                except ValueError:
                    return messagebox.showwarning('时间有误','请输入 00:00 至 23:59。',parent=win)
            db = self.store.db
            with db:
                if r:
                    db.execute('UPDATE task SET title=?,cycle=?,days=?,alarm=? WHERE id=?',(name,mode,days,when,r['id']))
                    if when!=r['alarm']:
                        db.execute('UPDATE state SET alerted=0 WHERE task=? AND day>=?',(r['id'],str(date.today())))
                else:
                    db.execute('INSERT INTO task(title,start,cycle,days,alarm) VALUES (?,?,?,?,?)',(name,start,mode,days,when))
            win.destroy()
            self.refresh()
        button(win,'保存整个系列' if r else '添加任务',commit,GOLD).pack(fill='x')
        win.bind('<Return>',lambda e:commit())

    def history(self):
        self.save()
        win = tk.Toplevel(self.root,bg=PAPER,padx=16,pady=16)
        win.title('日记回看  ·  双击打开原文')
        win.geometry('650x480')
        win.transient(self.root)
        win.grab_set()
        bar = tk.Frame(win,bg=PAPER)
        bar.pack(fill='x')
        start,end = [tk.Entry(bar,width=12,font=(FONT,11)) for _ in range(2)]
        start.pack(side='left')
        label(bar,' 至 ').pack(side='left')
        end.pack(side='left')
        items = scrollbox(win,tk.Listbox,width=1,height=5,selectbackground=MINT,selectforeground=INK)
        rows = []

        def query():
            try:
                a,b = [date.fromisoformat(x.get().strip()) for x in (start,end)]
                if a>b:
                    raise ValueError()
            except ValueError:
                return messagebox.showwarning('日期有误','请输入 YYYY-MM-DD，起始日不能晚于结束日。',parent=win)
            rows[:] = self.store.history(str(a),str(b))
            items.delete(0,'end')
            for row in rows:
                items.insert('end',row['day']+'    '+' '.join(row['body'].split())[:40])
            if not rows:
                items.insert('end','这段时间还没有日记')

        def period(n):
            for field,d in [(start,self.day-timedelta(days=n-1)),(end,self.day)]:
                field.delete(0,'end')
                field.insert(0,str(d))
            query()

        def jump(event):
            if rows and items.curselection():
                self.go(date.fromisoformat(rows[items.curselection()[0]]['day']))
                win.destroy()
        button(bar,'查询',query,GOLD).pack(side='left',padx=6)
        for n in (7,30):
            button(bar,f'近 {n} 天',lambda n=n:period(n)).pack(side='left',padx=2)
        items.bind('<Double-Button-1>',jump)
        items.bind('<Return>',jump)
        button(win,'跳到结束日期',lambda: self.open_date(end.get(),win),GOLD).pack(side='right')
        label(win,'可修改结束日期并直接跳转',10).pack(side='left')
        period(30)

    def open_date(self,value,win):
        try:
            day = date.fromisoformat(value.strip())
        except ValueError:
            return messagebox.showwarning('日期有误','请输入 YYYY-MM-DD',parent=win)
        self.go(day)
        win.destroy()

    def tick(self):
        try:
            now = datetime.now()
            if self.today!=now.date():
                if self.day==self.today:
                    self.go(now.date())
                elif self.day==now.date():
                    self.load()
                self.today = now.date()
                self.show_cat()
                self.studio.refresh_tasks()
            due = self.store.due(now)
            if due:
                self.pet.say('任务到时间啦！')
                popup = tk.Toplevel(self.root,bg=PAPER,padx=18,pady=18)
                popup.title('LifeOS · 任务提醒')
                popup.attributes('-topmost',True)
                label(popup,'到时间了',15,GREEN,True).pack(anchor='w')
                lines = scrollbox(popup,tk.Text,width=38,height=6,wrap='char')
                lines.insert('end','\n'.join(r['alarm']+'  '+r['title'] for r in due))
                lines.config(state='disabled')
                button(popup,'知道了',popup.destroy,GOLD).pack()
                self.play_sound('remind')
                for row in due:
                    self.store.flag(row['id'],str(now.date()),'alerted',1)
        finally:
            self.root.after(10000,self.tick)


if __name__=='__main__':
    import ctypes
    kernel = ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    import tempfile
    benchmark='--benchmark' in sys.argv
    if benchmark:
        sandbox=tempfile.TemporaryDirectory()
        os.environ['LOCALAPPDATA']=sandbox.name
    lock = kernel.CreateMutexW(None,False,'Local\\LifeOS_Diary_Task'+('_bench' if benchmark else ''))
    if ctypes.get_last_error()==183:
        messagebox.showinfo('LifeOS','程序已运行，请从任务栏打开。')
    else:
        try:

            folder = Path(os.environ['LOCALAPPDATA'])/'LifeOS'
            folder.mkdir(exist_ok=True)
            store = Store(folder/'lifeos.db')
            try:
                from runtime_win import Runtime
                fresh=not store.db.execute("SELECT 1 FROM sqlite_master WHERE name='kitten'").fetchone()
                app=App(tk.Tk(),store)
                if fresh and not benchmark:
                    with store.db:
                        p=app.cat.read()
                        p['welcome']=True
                        app.cat.save(p)
                app.root.iconbitmap(str(Path(__file__).with_name('lifeos.ico')))
                app.runtime=Runtime(app,folder)
                if app.cat.read().get('welcome'):
                    app.root.update_idletasks()
                    profile(app,True)
                if benchmark:
                    import time
                    import json
                    result=Path.cwd()/'benchmark.json'
                    def measure():
                        app.runtime.hide(force=True)
                        start=time.process_time()
                        def finish():
                            result.write_text(json.dumps(dict(cpu=time.process_time()-start,
                                tray=app.runtime.ready,window=app.root.state(),pet=app.pet.win.winfo_ismapped())))
                            app.runtime.exit()
                        app.root.after(15000,finish)
                    app.root.after(1500,measure)
                app.root.mainloop()
            finally:
                store.db.close()
        except Exception as exc:
            messagebox.showerror('LifeOS',str(exc))




