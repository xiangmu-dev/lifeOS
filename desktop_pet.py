import math
"""Transparent Windows companion, sharing the main application's event loop."""
import ctypes
from ctypes import wintypes
from datetime import date
from datetime import datetime
import random
import time
import tkinter as tk
from adventure_art import PET_PALETTE, dress, equipped

KEY = '#ff00fe'
PALETTE = dict(k='#48302c',o='#ef953c',c='#ffbd64',b='#ba5528',
               w='#fff2d6',p='#f88185',r='#e94d62',g='#569c8d')
SPECIAL_SIZES = {40: ('口袋猫', 12), 180: ('抱枕猫', 18), 200: ('巨猫', 24)}


def available_size(p, size):
    return type(size) is int and (60 <= size <= 150 or
                                  size in SPECIAL_SIZES and size in p.get('sizes', ()))


def pet_scale(p, size):
    return (4 + (p['xp'] >= 40) + (p['xp'] >= 120)) * size / 100


def frame(scale, pose, step, facing, blink, breed='橘猫', gear='', equipment=()):
    """Compose pixel art on a 30 x 26 grid, then nearest-neighbour upscale."""
    grid = [['.' for _ in range(30)] for _ in range(26)]

    def stamp(x,y,*rows):
        for j,row in enumerate(rows,y):
            for i,ch in enumerate(row,x):
                if ch!='.' and 0<=i<30 and 0<=j<26:
                    grid[j][i]=ch

    def heart():
        stamp(18,2-step%2,'.rr.rr','rrrrrrr','rrrrrrr','.rrrrr','..rrr','...r')

    if gear=='猫爬架':
        for j in range(6,23):
            stamp(25,j,'bbb')
        stamp(22,6,'gggggggg','bbbbbbbb')
    if pose=='dead':
        heart()
        stamp(8,14,'...kkk','..kwwwk','.kwwwwwk','kwwwgwwwk','kwwgggwwk','kwwwgwwwk','kwwwwwwwk','kkkkkkkkk')
    else:
        walk = pose in ('walk','stretch','peek')
        asleep = pose in ('sleep','sick','curl')
        lift = [0,2,3,1][step] if pose=='jump' else 0
        y = 22-lift-(3 if pose=='carry' else 0)
        # Curving tail with a cream tip
        tail=[]
        for n in range(9):
            x = 18+min(n,5)+round(math.sin(step*math.pi/2)*max(0,n-4)/2)
            ty = y-5-max(0,n-4)+(2 if asleep else 0)
            tail.append((x,ty,n))
            stamp(x,ty,'kkk','kkk','kkk')
        for x,ty,n in tail:
            stamp(x+1,ty+1,'w' if n>5 else 'o')
        if walk or asleep or pose=='eat':
            stamp(7,y-8,'..kkkkkkkkkkk','.kcobcoobcoock','kccoobooobooock',
                  'kcooooooooooook','kcooooooooooook','kwwwwooooooook','.kkkkkkkkkkkk')
            for i,x in enumerate([8,11,16,19]):
                dx = [0,1,0,-1][(step+2*(i in (0,3)))%4] if walk else 0
                stamp(x+dx,y-3,'kok','kwk','kkk')
        else:
            stamp(8,y-10,'..kkkkkkkk','.kcoooooook','kcoowwwwoook','koowwwwwwoook',
                  'koowwwwwwoook','koowwwwwwoook','koowwwwwwoook','koowwwwwwoook',
                  'kowwkwwkwwook','kkkkkkkkkkkkk')
        if any(equipment):
            dress(stamp, equipment, y, step, walk or asleep or pose=='eat', asleep)
        hx = 3 if walk or asleep or pose=='eat' else 7
        hy = y-(12 if asleep else 13+step%2 if pose=='eat' else 16+step%2 if walk else 17+int(step==2))
        if pose in ('stretch','lick'):
            hy+=2+step%2
        if pose=='peek':
            hy+=[4,3,1,3][step]
        if pose=='curl':
            hx,hy=7,y-12
        stamp(hx,hy,'.kk........kk','.kck......kck','.kppkkkkkkppk','.kpcobbobbcpk',
              'kcccooboobccck','kcccccccccccck','kcckcccccckcck','kcckcwwwwckcck',
              'kcppwwppwwppck','.kcwwwkkwwwck','..kkwwwwwwkk','....kkkkkk')
        if asleep or blink or pose in ('love','eat'):
            stamp(hx+2,hy+6,'ccc......ccc','kkk......kkk')
        if pose=='carry':
            for x in (9,16):
                stamp(x+step%2,y-1,'kok','kok','kwk','kkk')
        if pose=='lick':
            stamp(hx+6,hy+9,'pp','wwk','wwk')
        if pose=='yawn':
            stamp(hx+5,hy+8,'kkkk','kppk','kkkk')
        if pose=='love':
            heart()
        if pose=='curl':
            stamp(6,19,'kkk.....kkkkkk','kwwkkkkkoooock','.kwooooooook','..kkkkkkkkk')
        if pose=='sleep':
            stamp(4,4,'ggg','..g','.g','ggg')
        if pose=='sick':
            stamp(8,5,'.r.','rrr','.r.')
        if pose=='eat':
            stamp(4,20,'.bbbbbb','kkkkkkkk','kggggggk','.kkkkkk')
        if pose=='jump':
            stamp(4,11,'.w.','www','.w.')
            stamp(23,6,'.p.','ppp','.p.')
        if gear=='蝴蝶结':
            stamp(hx+4,hy+11,'rr..rr','rprrpr','rr..rr')
        elif gear=='铃铛':
            stamp(hx+4,hy+11,'rrrrrr','..cc..','..ck..')
        elif gear=='草帽':
            stamp(hx+3,hy-1,'cccccccc','crrrrrrc','cccccccc')
            stamp(hx,hy+2,'cccccccccccccc')
        elif gear=='毛线球':
            stamp(1,19,'.rrr','rpppr','rrprr','.rrr')
        elif gear=='书桌':
            stamp(1,18,'wwwwwwwwwww','bbbbbbbbbbb','bb.......bb','bb.......bb','bb.......bb')
        elif gear=='猫窝':
            stamp(4,21,'gppppppppppppppppppg','.gggggggggggggggggg.')
    palette={**PALETTE, **PET_PALETTE}
    if breed=='黑猫':
        palette.update(o='#292937',b='#1d1c29',c='#444359',w='#353647',k='#141420')
    if breed=='银渐层':
        palette.update(o='#d3d9e2',b='#818ca2',c='#aab6c8',w='#fffdf9')
    # Round the edges of each pixel, not the entire scale factor. Even small
    # changes in the shop then produce a crisp sprite at its advertised size.
    xs=[round(x*scale) for x in range(31)]
    ys=[round(y*scale) for y in range(27)]
    img=tk.PhotoImage(width=xs[-1],height=ys[-1])
    for j,row in enumerate(grid):
        for i,ch in enumerate(row if facing<0 else reversed(row)):
            if ch!='.':
                x=i if facing<0 else 29-i
                color=palette[ch]
                if pose!='dead':
                    if breed=='奶牛猫' and ch in 'ocbw':
                        patch=((x-hx-3)**2+(j-hy-4)**2<17 or
                               (x-hx-11)**2+(j-hy-2)**2<12 or
                               (x-18)**2+(j-17)**2<14 or x>21)
                        color='#242635' if patch else '#fffdf4'
                    if breed=='银渐层' and ch in 'oc' and hy+5<=j<hy+10:
                        color=('#c2cbd8','#d2d9e1','#dde3ea','#e9edf0','#f4f6f7')[j-hy-5]
                    if breed in ('黑猫','奶牛猫') and not blink and pose not in ('sleep','sick','eat','love') and ch=='k' and x-hx in (3,10) and j-hy in (6,7):
                        color='#fadb6f' if breed=='黑猫' else '#75bfa0'
                img.put(color,(xs[i],ys[j],xs[i+1],ys[j+1]))
    return img


class DesktopPet:
    def __init__(self,app):
        self.app=app
        self.db=app.store.db
        self.db.execute('CREATE TABLE IF NOT EXISTS desktop(id INTEGER PRIMARY KEY,x INTEGER,y INTEGER,visible INTEGER,roam INTEGER)')
        self.win = w=tk.Toplevel(app.root,bg=KEY)
        w.withdraw()
        w.overrideredirect(True)
        w.attributes('-transparentcolor',KEY,'-topmost',True)
        self.view=tk.Label(w,bg=KEY,bd=0,highlightthickness=0,cursor='hand2')
        self.view.pack()
        self.rect=wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(48,0,ctypes.byref(self.rect),0)
        saved=self.db.execute('SELECT x,y,visible,roam FROM desktop WHERE id=1').fetchone()
        self.x,self.y,self.visible,self.roam=saved or (self.rect.right-210,self.rect.bottom-175,1,1)
        self.anchor=self.x
        self.bubble=tk.Toplevel(app.root,bg='#315f50')
        self.bubble.withdraw()
        self.bubble.overrideredirect(True)
        self.bubble.attributes('-topmost',True)
        self.words=tk.Label(self.bubble,bg='#fff8de',fg='#315f50',padx=9,pady=5,font=('Microsoft YaHei UI',10))
        self.words.pack(padx=2,pady=2)
        self.popup=tk.Menu(w,tearoff=False)
        self.clock_text=''
        self.clock_enabled=app.cat.read().get('show_clock',True)
        self.badge=tk.Toplevel(app.root,bg='#f6cc72',takefocus=False)
        self.badge.withdraw()
        self.badge.overrideredirect(True)
        self.badge.attributes('-topmost',True,'-alpha',0.88)
        self.digits=tk.Label(self.badge,font=('Consolas',11,'bold'),bg='#25483e',
                             fg='#fff8de',padx=6,pady=1,takefocus=False)
        self.digits.pack(padx=1,pady=1)
        self.badge.bind('<Map>',self.pass_clicks)
        self.hide_id=None
        self.drop=0
        self.blocked=False
        p=app.cat.read()
        self.size=p['pet_size'] if available_size(p, p.get('pet_size')) else 100
        self.through=False
        w.bind('<Map>',self.style)
        self.drag=None
        self.cache={}
        self.facing=-1
        self.pose='idle'
        self.until=time.monotonic()+5
        self.step=0
        self.update(p)
        self.move(self.x,self.y)
        self.anchor=self.x
        self.view.bind('<ButtonPress-1>',self.press)
        self.view.bind('<B1-Motion>',self.motion)
        self.view.bind('<ButtonRelease-1>',self.release)
        self.view.bind('<Double-Button-1>',self.double)
        self.view.bind('<Button-3>',self.menu)
        self.apply()
        self.loop()

    def resize(self, size, purchase=False):
        """Save the selection and any one-time purchase in the same cat record."""
        p = self.app.cat.advance(date.today())
        cost = 0
        if not available_size(p, size):
            if not purchase or size not in SPECIAL_SIZES:
                return 'error', '请先在体型商店解锁这个大小'
            if p['dead']:
                return 'error', '请重新领养猫咪后再解锁新体型'
            name, cost = SPECIAL_SIZES[size]
            if p['coins'] < cost:
                return 'error', f'还差 {cost - p["coins"]} 鱼币，做个任务再来吧'
            p['coins'] -= cost
            p.setdefault('sizes', []).append(size)
        p['pet_size'] = size
        with self.db:
            self.app.cat.save(p)
        self.size = size
        if hasattr(self.app, 'runtime'):
            self.app.runtime.opts['size'] = size
        self.update(p)
        self.apply()
        if cost:
            return 'buy', f'已解锁并使用{name}，下次切换免费'
        return 'size', f'桌宠大小已调整为 {size}%'

    def update(self,p):
        look=(p.get('breed','橘猫'),p.get('gear',''),equipped(p))
        if getattr(self,'look',None)!=look:
            self.cache.clear()
            self.look=look
        self.p=p
        scale=pet_scale(p, self.size)
        if getattr(self,'scale',None)!=scale:
            old=getattr(self,'scale',scale)
            self.scale=scale
            self.cache.clear()
            # Keep the paws in place when growing or switching sizes.
            self.move(self.x+round(15*(old-scale)), self.y+round(26*old)-round(26*scale))
            self.anchor=self.x
            self.draw('dead' if p['dead'] else 'sick' if p['sick'] else self.pose)
        if p['dead'] or p['sick']:
            self.pose='idle'

    def move(self,x,y):
        self.x=max(self.rect.left,min(x,self.rect.right-round(30*self.scale)))
        self.y=max(self.rect.top,min(y,self.rect.bottom-round(26*self.scale)))
        self.win.geometry(f'+{self.x}+{self.y}')
        self.position_clock()

    def style(self,event=None):
        if event and event.widget!=self.win:
            return
        user=ctypes.windll.user32
        hwnd=wintypes.HWND(user.GetAncestor(self.win.winfo_id(),2))
        style=user.GetWindowLongW(hwnd,-20)
        user.SetWindowLongW(hwnd,-20,style|0x20 if self.through else style & ~0x20)

    def pass_clicks(self,event):
        if event.widget!=self.badge:
            return
        user=ctypes.windll.user32
        hwnd=wintypes.HWND(user.GetAncestor(self.badge.winfo_id(),2))
        # WS_EX_LAYERED | TRANSPARENT | NOACTIVATE | TOOLWINDOW
        style=user.GetWindowLongW(hwnd,-20)
        user.SetWindowLongW(hwnd,-20,style | 0x080800a0)

    def position_clock(self):
        if not (self.clock_enabled and self.visible and not self.blocked and self.clock_text):
            if self.badge.state()!='withdrawn':
                self.badge.withdraw()
            return
        width=self.digits.winfo_reqwidth()+2
        height=self.digits.winfo_reqheight()+2
        x=max(self.rect.left,min(self.x+round(15*self.scale)-width//2,self.rect.right-width))
        y=max(self.rect.top,self.y+round(3*self.scale)-height-3)
        self.badge.geometry(f'{width}x{height}+{x}+{y}')
        if self.badge.state()=='withdrawn':
            self.badge.deiconify()

    def show_clock(self,text):
        if text!=self.clock_text:
            self.clock_text=text
            self.digits.config(text=text)
            self.position_clock()

    def toggle_clock(self):
        self.clock_enabled=not self.clock_enabled
        with self.db:
            p=self.app.cat.read()
            p['show_clock']=self.clock_enabled
            self.app.cat.save(p)
        self.position_clock()
        self.app.studio.update_clock()

    def apply(self):
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO desktop VALUES(1,?,?,?,?)',
                            (self.anchor,self.y,self.visible,self.roam))
        self.render_visibility()

    def render_visibility(self):
        self.position_clock()
        self.app.pet_button.config(text='隐藏桌宠' if self.visible else '显示桌宠')
        if self.visible and not self.blocked:
            self.win.deiconify()
        else:
            self.win.withdraw()
            self.bubble.withdraw()

    def toggle(self):
        self.visible=not self.visible
        self.apply()

    def say(self,text):
        if self.blocked or not self.visible or not self.p.get('chat',True) or self.p['dead'] or getattr(getattr(self.app,'studio',None),'deadline',None):
            return
        self.words.config(text=text)
        self.bubble.update_idletasks()
        x=max(0,min(self.x,self.rect.right-self.bubble.winfo_reqwidth()))
        self.bubble.geometry(f'+{x}+{max(0,self.y-32)}')
        self.bubble.deiconify()
        if self.hide_id:
            self.win.after_cancel(self.hide_id)
        self.hide_id=self.win.after(3400,self.bubble.withdraw)

    def double(self,e):
        self.drag=None
        self.rest()
        self.say('晚安～' if not self.roam else '睡醒啦！')

    def press(self,e):
        self.bubble.withdraw()
        self.drop=0
        self.drag=(e.x_root,e.y_root,self.x,self.y)
        self.moved=False

    def motion(self,e):
        if self.drag:
            a,b,x,y=self.drag
            if abs(e.x_root-a)+abs(e.y_root-b)>4:
                if not self.moved:
                    self.app.play_sound('drag')
                self.moved=True
                self.move(x+e.x_root-a,y+e.y_root-b)

    def release(self,e):
        if self.drag:
            self.drag=None
            if self.moved:
                self.drop=1
                self.anchor=self.x
                self.apply()
            else:
                self.app.studio.change('摸头')
                self.react('love')

    def react(self,pose):
        self.pose=pose
        self.step=0
        self.until=time.monotonic()+1.8

    def focus(self):
        self.app.root.deiconify()
        self.app.root.lift()
        self.app.root.focus_force()

    def menu(self,e):
        # Windows may dispatch the menu command after tk_popup returns.
        m=self.popup
        m.delete(0,'end')
        m.add_command(label='打开 LifeOS',command=self.focus)
        m.add_command(label='猫屋与换装',command=lambda:self.open_tab(0))
        m.add_command(label='冒险与装备',command=self.open_adventure)
        m.add_command(label='每日探索',command=lambda:self.open_tab(1))
        m.add_command(label='专注计时',command=lambda:self.open_tab(2))
        m.add_command(label='隐藏头顶计时' if self.clock_enabled else '显示头顶计时',command=self.toggle_clock)
        if not self.p['dead']:
            m.add_command(label='今天已吃饱' if self.p['fed']==str(date.today()) else '今天还未喂饭',state='disabled')
            for item in ('喂饭','陪玩','用药'):
                m.add_command(label=item,command=lambda i=item:self.action(i))
            m.add_command(label='商店与规则',command=self.shop)
        m.add_command(label='趴到任务栏边',command=self.dock)
        m.add_separator()
        m.add_command(label='原地休息' if self.roam else '恢复散步',command=self.rest)
        m.add_command(label='隐藏桌宠',command=self.toggle)
        try:
            m.tk_popup(e.x_root,e.y_root)
        finally:
            m.grab_release()


    def open_tab(self,index):
        self.focus()
        self.win.after(80,lambda:self.app.studio.open(index))

    def open_adventure(self):
        self.focus()
        self.win.after(80,self.app.adventure.open)

    def shop(self):
        self.focus()
        self.win.after(100,self.app.shop)

    def action(self,item):
        msg=self.app.care(item)
        self.say(msg)
        if '经验' not in msg and '成功' not in msg:
            self.focus()

    def dock(self):
        self.move(self.x,self.rect.bottom)
        self.anchor=self.x
        if self.roam:
            self.app.play_sound('sleep')
        self.roam=False
        self.until=0
        self.apply()

    def rest(self):
        self.roam=not self.roam
        self.app.play_sound('wake' if self.roam else 'sleep')
        self.pose='idle'
        self.anchor=self.x
        self.until=0
        self.apply()

    def loop(self):
        if self.blocked or not self.visible:
            self.win.after(350,self.loop)
            return
        now=time.monotonic()
        if self.drop:
            distance=min(20,self.drop**2)
            self.move(self.x,self.y+distance)
            self.drop+=1
            if self.drop>4 or self.y>=self.rect.bottom-round(26*self.scale):
                self.drop=0
                self.apply()
                self.app.play_sound('drop')
        if now>=self.until and not self.drag:
            choices=['walk','idle','lick','yawn','stretch','peek']
            if datetime.now().hour not in range(7,22):
                choices+=['sleep']*10
            if self.p.get('bond',0)>=20:
                choices+=['follow']*(3 if self.p['bond']>=80 else 1)
            self.pose=random.choice(choices) if self.roam else 'sleep'
            if self.pose=='sleep' and self.p.get('bond',0)>=60:
                self.pose='curl'
            self.until=now+(random.uniform(2,4) if self.pose=='walk' else random.uniform(5,12))
            if self.pose=='walk':
                self.facing=random.choice([-1,1])
        pose='dead' if self.p['dead'] else 'sick' if self.p['sick'] else 'idle' if self.drag else self.pose
        if not self.p['dead'] and not self.p['sick']:
            if self.drag or self.drop:
                pose='carry'
            elif getattr(getattr(self.app,'studio',None),'deadline',None):
                pose='sleep'
            elif pose=='follow':
                dx=self.win.winfo_pointerx()-self.x-15*self.scale
                self.facing=1 if dx>0 else -1
                pose='walk' if abs(dx)>35 else 'love'
                if self.p.get('bond',0)>=80 and pose=='walk':
                    self.anchor=self.x
            elif self.roam and pose=='idle' and self.p.get('bond',0)>=40:
                x,y=self.win.winfo_pointerxy()
                if abs(x-self.x-15*self.scale)<70 and abs(y-self.y-13*self.scale)<65:
                    pose='love'
        if pose=='walk':
            x=self.x+self.facing*3
            if abs(x-self.anchor)>110 or x<0 or x>self.rect.right-round(30*self.scale):
                self.facing*=-1
            self.move(self.x+self.facing*3,self.y)
        self.draw(pose)
        self.step+=1
        self.win.after(35 if self.drop else 120 if pose in ('walk','jump','eat') else 260,self.loop)

    def draw(self,pose):
        key=(self.scale,pose,self.step%4,self.facing,self.step%17==13,*self.look)
        if key not in self.cache:
            self.cache[key]=frame(*key)
        if len(self.cache)>40:
            self.cache.pop(next(iter(self.cache)))
        if getattr(self,'last_image',None) is not self.cache[key]:
            self.last_image=self.cache[key]
            self.view.config(image=self.last_image)


