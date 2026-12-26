import tkinter as tk
from tkinter import ttk
import time
import random
from datetime import date, datetime

BREEDS=('橘猫','银渐层','黑猫','奶牛猫')
GEAR={'蝴蝶结':30,'铃铛':50,'毛线球':60,'草帽':80,'猫窝':100,'书桌':150,'猫爬架':300}
STORIES=['窗边多了一个纸箱，里面沙沙作响。','草丛里藏着一个布袋，露出一截丝带。','门口放着一个神秘小包裹。']


def bond(p,n):
    if p.get('bond_day')!=p['day']:
        p.update(bond_day=p['day'],earned=0)
    gain=min(n,10-p['earned'],100-p.get('bond',0))
    p['earned']+=gain
    p['bond']=p.get('bond',0)+gain


def relationship(p):
    return ('陌生','熟悉','喜欢','亲密','依赖')[min(4,p.get('bond',0)//20)]


class Studio:
    def __init__(self,app,bar,button):
        self.app=app
        self.cat=app.cat
        self.panel=None
        self.deadline=None
        self.minutes=self.cat.read().get("minutes",25)
        self.left=0
        self.next_chat=time.monotonic()+12
        self.tab=button(bar,'猫屋',self.open)
        self.tab.pack(side='left',padx=5)
        self.timer=button(bar,'专注',lambda:self.open(2))
        self.timer.pack(side='left')
        app.root.after(500,self.tick)

    def change(self,key):
        p=self.cat.advance(date.today())
        if p['dead']:
            return
        msg=''
        cue = None
        if key in BREEDS:
            p['breed']=key
            cue = 'pet'
        elif key in GEAR:
            owned=p.setdefault('owned',[])
            cue = 'equip'
            if key not in owned:
                if p['coins']<GEAR[key]:
                    self.app.play_sound('error')
                    return self.say('鱼币不足，先完成一些任务吧')
                owned.append(key)
                p['coins']-=GEAR[key]
                cue = 'buy'
            p['gear']='' if p.get('gear')==key else key
        elif key=='摸头':
            bond(p,1)
            cue = 'pet'
            msg=random.choice(['呼噜呼噜～','再摸一下嘛','你的手好暖呀'] if p['bond']>=40 else ['喵～','你好呀！'])
        elif key=='聊天':
            p['chat']=not p.get('chat',True)
        elif key in ('拆开','一起玩','收起来'):
            if p.get('explored')==p['day']:
                return
            p['explored']=p['day']
            if key=='拆开':
                n=random.randint(2,6)
                p['coins']+=n
                msg=f'发现了 {n} 枚鱼币！'
            elif key=='一起玩':
                before=p.get('bond',0)
                bond(p,4)
                msg=f"玩得好开心！好感 +{p['bond']-before}"
            else:
                p['猫粮']+=1
                msg='整理时找到了一袋猫粮！'
            p['discovery']=msg
            cue = 'play' if key=='一起玩' else 'discover'
        with self.cat.db:
            self.cat.save(p)
        self.app.show_cat(msg)
        if cue:
            self.app.play_sound(cue)
        if msg:
            self.say(msg)
        self.refresh()

    def say(self,msg):
        if self.panel and self.panel.winfo_exists():
            self.info.config(text=msg)
        if not self.deadline:
            self.app.pet.say(msg)

    def focus_tasks(self):
        day = str(date.today())
        rows = self.app.store.tasks(day) + self.cat.quests(day)
        return ['自由专注'] + [r['title'] for r in rows if not r['completed']]

    def refresh_tasks(self):
        if not self.left and self.panel and self.panel.winfo_exists():
            tasks = self.focus_tasks()
            self.task.config(values=tasks)
            if self.task.get() not in tasks:
                self.task.current(0)

    def refresh(self):
        if not self.panel or not self.panel.winfo_exists():
            return
        p=self.cat.read()
        self.summary.config(text=f"{p.get('name',p.get('breed','橘猫'))}    ♥ {p.get('bond',0)} / 100 · {relationship(p)}     鱼币 {p['coins']}")
        self.chat.config(text='气泡 '+('开' if p.get('chat',True) else '关'))
        for name,b in self.buttons.items():
            if name in GEAR:
                suffix='卸下' if p.get('gear')==name else '装备' if name in p.get('owned',[]) else str(GEAR[name])+' 鱼币'
                b.config(text=name+' · '+suffix)
            else:
                b.config(bg='#f6cc72' if p.get('breed','橘猫')==name else '#e3edd8')
        done=p.get('explored')==p['day']
        self.story.config(text=p.get('discovery','') if done else random.Random(p['day']).choice(STORIES))
        for b in self.options:
            b.config(state='disabled' if done or p['dead'] else 'normal')
        self.update_clock()

    def open(self,index=0):
        from desktop_pet import frame
        if self.panel and self.panel.winfo_exists():
            self.refresh_tasks()
            self.book.select(index)
            self.panel.lift()
            self.refresh()
            return
        w=self.panel=tk.Toplevel(self.app.root,bg='#faf6e8',padx=15,pady=14)
        w.title('LifeOS  /  猫屋')
        w.resizable(False,False)
        def label(parent,text='',size=11):
            l=tk.Label(parent,text=text,bg='#faf6e8',fg='#315f50',font=('Microsoft YaHei UI',size))
            l.pack(pady=6)
            return l
        def btn(parent,text,fn):
            return tk.Button(parent,text=text,command=fn,bg='#e3edd8',relief='flat',font=('Microsoft YaHei UI',10),padx=10,pady=6)
        self.summary=label(w,size=14)
        self.book=ttk.Notebook(w)
        self.book.pack(fill='both')
        tabs=[]
        for title in ('  猫型与装饰  ','  每日探索  ','  专注陪伴  '):
            page=tk.Frame(self.book,bg='#faf6e8',padx=10,pady=10)
            self.book.add(page,text=title)
            tabs.append(page)
        a,b,c=tabs
        grid=tk.Frame(a,bg='#faf6e8')
        grid.pack()
        self.buttons={}
        for i,name in enumerate((*BREEDS,*GEAR)):
            item=btn(grid,name,lambda k=name:self.change(k))
            self.buttons[name]=item
            if name in BREEDS:
                item.image=frame(4,'idle',0,-1,False,name)
                item.config(image=item.image,compound='top')
            item.grid(row=i//4,column=i%4,padx=3,pady=4,sticky='ew')
        label(a,'换猫型免费。点击未拥有的装饰会购买并装备，每次展示一件。',10)
        label(a,'摸头、喂饭、陪玩和任务增加好感，每天最多 10 点。',10)
        self.chat=btn(a,'',lambda:self.change('聊天'))
        self.chat.pack()
        label(b,'今天的奇遇',15)
        self.story=label(b)
        self.options=[]
        for k in ('拆开','一起玩','收起来'):
            item=btn(b,k,lambda name=k:self.change(name))
            item.pack(pady=4)
            self.options.append(item)
        label(b,'每天只能选择一次，明天再来看看。')
        self.clock=label(c,'25:00',30)
        length=tk.Frame(c,bg='#faf6e8')
        length.pack()
        tk.Label(length,text='本轮时长（分钟）',bg='#faf6e8').pack(side='left')
        self.duration=ttk.Spinbox(length,from_=1,to=180,width=7,font=('Consolas',13))
        self.duration.set(str(self.minutes))
        self.duration.pack(side='left')
        self.duration.bind('<KeyRelease>',lambda e:self.update_clock())
        self.duration.config(command=self.update_clock)
        tasks=self.focus_tasks()
        self.task=ttk.Combobox(c,values=tasks,state='readonly',width=34)
        self.task.set(getattr(self,'subject',tasks[0]) if self.left else tasks[0])
        self.task.pack(pady=8)
        self.start=btn(c,'开始',self.pause)
        self.start.pack(pady=6)
        btn(c,'结束本轮',self.stop).pack()
        self.badge_switch=btn(c,'',self.app.pet.toggle_clock)
        self.badge_switch.pack(pady=5)
        label(c,'可设 1～180 分钟，每轮完成 +3 鱼币。任务需自行勾选。')
        label(c,'关闭猫屋可继续计时，退出 LifeOS 会结束本轮。',10)
        self.info=label(w,'')
        self.book.select(index)
        self.refresh()

    def pause(self):
        if self.deadline:
            self.left=max(.01,self.deadline-time.monotonic())
            self.deadline=None
        else:
            if not self.left:
                self.subject=self.task.get()
                try:
                    minutes=int(self.duration.get())
                    if not 1<=minutes<=180:
                        raise ValueError()
                except ValueError:
                    self.info.config(text='请输入 1 到 180 的整数分钟数')
                    return
                self.info.config(text='')
                self.minutes=minutes
                p=self.cat.read()
                p['minutes']=minutes
                with self.cat.db:
                    self.cat.save(p)
                self.left=minutes*60
            self.deadline=time.monotonic()+self.left
            self.app.pet.bubble.withdraw()
            self.app.play_sound('focus')
        self.update_clock()

    def stop(self):
        self.left=0
        self.deadline=None
        self.refresh_tasks()
        self.update_clock()

    def update_clock(self):
        seconds=int(self.left+.999)
        text=f'{seconds//60:02}:{seconds%60:02}'
        self.timer.config(text=text if self.left else '专注')
        self.app.pet.show_clock((text if self.deadline else 'Ⅱ '+text) if self.left else '')
        if self.panel and self.panel.winfo_exists():
            self.badge_switch.config(text='隐藏头顶计时' if self.app.pet.clock_enabled else '显示头顶计时')
            self.duration.config(state='disabled' if self.left else 'normal')
            n=self.duration.get().strip()
            preview=f'{int(n):02}:00' if n.isdecimal() and len(n)<=3 and 1<=int(n)<=180 else '--:--'
            self.clock.config(text=text if self.left else preview)
            if self.left:
                self.task.set(self.subject)
            self.task.config(state='disabled' if self.left else 'readonly')
            self.start.config(text='暂停' if self.deadline else '继续' if self.left else '开始')

    def tick(self):
        now=time.monotonic()
        if self.deadline:
            self.left=self.deadline-now
            if self.left<=0:
                self.stop()
                p=self.cat.advance(date.today())
                p['coins']+=3
                with self.cat.db:
                    self.cat.save(p)
                msg='专注完成，鱼币 +3，伸个懒腰吧！'
                self.app.show_cat(msg)
                self.app.pet.react('stretch')
                self.say(msg)
                self.app.play_sound('chime')
                self.next_chat=now+120
            self.update_clock()
        elif now>=self.next_chat:
            self.next_chat=now+random.randint(240,480)
            p=self.cat.read()
            hour=datetime.now().hour
            msg='今天一起加油喵！' if hour<12 else '起来活动一下吧～'
            if hour>=20 and not self.app.store.note(str(date.today())):
                msg='今天有什么想记下来的吗？'
            if hour>=23 or hour<6:
                msg='好困呀，早点休息吧。'
            if p['fed']!=str(date.today()):
                msg='我的饭碗空啦～'
            if p['sick']:
                msg='我不舒服，需要吃饭和用药。'
            self.app.pet.say(msg)
        self.app.root.after(500,self.tick)
