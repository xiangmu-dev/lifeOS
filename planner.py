import calendar
import tkinter as tk
from tkinter import messagebox,ttk
from datetime import date
from studio import BREEDS
from desktop_pet import frame

GREEN='#315f50'
MINT='#dceacf'
GOLD='#f6cc72'
PAPER='#faf6e8'


def btn(parent,text,fn,color=MINT):
    return tk.Button(parent,text=text,command=fn,bg=color,fg='#303e36',relief='flat',
                     font=('Microsoft YaHei UI',10,'bold'),cursor='hand2',pady=4,padx=7)


class Planner:
    def __init__(self,app,page,diary):
        self.app,self.page,self.diary=app,page,diary
        bar=tk.Frame(page,bg=PAPER)
        bar.pack(fill='x')
        self.year=tk.StringVar()
        self.month=tk.StringVar()
        btn(bar,'◀',lambda:self.shift(-1)).pack(side='left')
        for v,width,values in [(self.year,6,range(1900,2201)),(self.month,4,range(1,13))]:
            box=ttk.Combobox(bar,width=width,textvariable=v,values=list(values),font=('Consolas',12))
            box.pack(side='left',padx=3)
            box.bind('<<ComboboxSelected>>',lambda e:self.select())
            box.bind('<Return>',lambda e:self.select())
        btn(bar,'▶',lambda:self.shift(1)).pack(side='left')
        btn(bar,'打开日记',self.open,GOLD).pack(side='right')
        self.grid=tk.Frame(page,bg=PAPER)
        self.grid.pack(fill='both',expand=True,pady=(10,0))
        for i,d in enumerate('一二三四五六日'):
            self.grid.columnconfigure(i,weight=1,uniform='days')
            tk.Label(self.grid,text=d,bg=PAPER,fg=GREEN).grid(row=0,column=i)
        self.days=[]
        for i in range(42):
            self.grid.rowconfigure(i//7+1,weight=1,uniform='weeks')
            b=btn(self.grid,'',None)
            b.grid(row=i//7+1,column=i%7,sticky='nsew',padx=2,pady=2)
            self.days.append(b)
        app.root.bind('<Unmap>',self.unmap,add='+')

    def open(self):
        self.page.grid_remove()
        self.diary.grid()
        self.app.play_sound('page')
        self.app.body.focus_set()

    def hide(self):
        self.diary.grid_remove()
        self.page.grid()

    def unmap(self,event):
        if event.widget==self.app.root:
            self.hide()

    def shift(self,n):
        total=self.app.day.year*12+self.app.day.month-1+n
        y,m=divmod(total,12)
        if 1<=y<=9999:
            self.year.set(y)
            self.month.set(m+1)
            self.select()

    def select(self):
        try:
            y,m=int(self.year.get()),int(self.month.get())
            day=date(y,m,min(self.app.day.day,calendar.monthrange(y,m)[1]))
        except (ValueError,OverflowError):
            self.render()
            return
        self.app.go(day)

    def render(self):
        d=self.app.day
        self.year.set(d.year)
        self.month.set(d.month)
        start,length=calendar.monthrange(d.year,d.month)
        for i,b in enumerate(self.days):
            n=i-start+1
            if 1<=n<=length:
                day=d.replace(day=n)
                b.grid()
                b.config(text=str(n),bg=GOLD if day==d else GREEN if day==date.today() else MINT if i%7>4 else '#f0ecde',
                         fg='white' if day==date.today()!=d else '#303e36',command=lambda x=day:self.app.go(x))
            else:
                b.grid_remove()


def profile(app,first=False):
    p=app.cat.read()
    if not first and not p['dead']:
        app.play_sound('pet')
    w=tk.Toplevel(app.root,bg=PAPER,padx=22,pady=18)
    w.title('欢迎使用 LifeOS' if first else '猫咪档案')
    w.transient(app.root)
    w.grab_set()
    def line(text,size=11):
        tk.Label(w,text=text,bg=PAPER,fg=GREEN,font=('Microsoft YaHei UI',size),justify='left').pack(pady=5)
    line('欢迎来到 LifeOS · 领养第一只猫' if first else '猫咪档案',16)
    if first:
        line('① 先开海克斯卡包，再做每日委托，或在月历安排自己的任务。\n② 完成今日任务让猫咪攻击 Boss，赚鱼币后去「冒险与装备」换装。\n③ 右键桌宠喂饭，连续 7 天未喂会离世。关闭主窗口默认进入托盘。',10)
    breed=tk.StringVar(value=p.get('breed','橘猫'))
    row=tk.Frame(w,bg=PAPER)
    row.pack(pady=10)
    for k in BREEDS:
        img=frame(4,'idle',0,-1,False,k)
        b=tk.Radiobutton(row,image=img,compound='top',text=k,variable=breed,value=k,
                         command=lambda:app.play_sound('pet'),
                         indicatoron=False,selectcolor=GOLD,bg=MINT,relief='flat')
        b.image=img
        b.pack(side='left',padx=3)
    line('给猫咪起个名字（1～8 个字）')
    name=ttk.Entry(w,font=('Microsoft YaHei UI',13),justify='center')
    name.insert(0,p.get('name','小橘'))
    name.pack(pady=6)
    name.select_range(0,'end')
    name.focus_set()
    def finish():
        value=name.get().strip()
        if not 1<=len(value)<=8:
            return messagebox.showwarning('名字长度','请输入 1～8 个字。',parent=w)
        state=app.cat.read()
        if first:
            app.cat.adopt(state,str(date.today()))
        state.update(name=value,breed=breed.get(),welcome=False)
        with app.store.db:
            app.cat.save(state)
        app.show_cat()
        app.play_sound('wake' if first else 'save')
        w.destroy()
    btn(w,'领养并开始使用' if first else '保存档案',finish,GOLD).pack(fill='x',pady=6)
    if first:
        def migrate():
            app.runtime.dialog=w
            try:
                app.runtime.import_data()
            finally:
                app.runtime.dialog=None
        btn(w,'已有存档？从旧电脑导入',migrate).pack(fill='x')
        w.protocol('WM_DELETE_WINDOW',app.runtime.exit)
    return w


def about(app):
    messagebox.showinfo('关于 LifeOS','LifeOS   V0.8.1   ·   Windows\n\n每日委托与海克斯、每周讨伐、月历和交换日记。\n在「商店与规则」里调整桌宠大小。\n点击猫咪头像修改名字，点击顶部日期返回月历。\n\n数据保存在本机 %LOCALAPPDATA%\\LifeOS。\n换电脑时从设置导出数据库，在新电脑导入。\n日记默认隐藏，数据库与备份未加密。',parent=app.root)
