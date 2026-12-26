import ctypes
from ctypes import wintypes
from contextlib import closing
from datetime import date, datetime
import json
import os
from pathlib import Path
import queue
import sqlite3
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import winreg
from desktop_pet import SPECIAL_SIZES, available_size

RUN=r'Software\Microsoft\Windows\CurrentVersion\Run'
DEFAULTS=dict(tray=True,fullscreen=True,through=False,size=100,opacity=100)


def startup_command():
    args=[sys.executable] if getattr(sys,'frozen',False) else [
        str(Path(sys.executable).with_name('pythonw.exe')),str(Path(__file__).with_name('lifeos.py'))]
    return subprocess.list2cmdline(args+['--tray'])


def autostart():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,RUN) as key:
            return winreg.QueryValueEx(key,'LifeOS')[0]==startup_command()
    except FileNotFoundError:
        return False


def set_startup(on):
    if on==autostart():
        return
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER,RUN) as key:
        if on:
            winreg.SetValueEx(key,'LifeOS',0,winreg.REG_SZ,startup_command())
        else:
            winreg.DeleteValue(key,'LifeOS')


def fullscreen():
    user=ctypes.windll.user32
    hwnd=user.GetForegroundWindow()
    if not hwnd:
        return False
    name=ctypes.create_unicode_buffer(128)
    user.GetClassNameW(hwnd,name,128)
    if name.value in ('Progman','WorkerW','Shell_TrayWnd'):
        return False
    rect=wintypes.RECT()
    return (user.GetWindowRect(hwnd,ctypes.byref(rect)) and rect.left<=0 and rect.top<=0
            and rect.right>=user.GetSystemMetrics(0) and rect.bottom>=user.GetSystemMetrics(1))


def snapshot(db,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    origin=db.execute('PRAGMA database_list').fetchone()[2]
    if origin and path.resolve()==Path(origin).resolve():
        raise ValueError('不能覆盖正在使用的数据库')
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
    try:
        with closing(sqlite3.connect(tmp)) as dest:
            db.backup(dest)
            if dest.execute('PRAGMA quick_check').fetchone()[0]!='ok':
                raise ValueError('备份校验失败')
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def daily(db,folder,today):
    snapshot(db,folder/f'auto-{today}.db')
    for old in sorted(folder.glob('auto-????-??-??.db'),reverse=True)[7:]:
        try:
            date.fromisoformat(old.stem[5:])
        except ValueError:
            continue
        old.unlink()


def restore(db,source,folder):
    if source.resolve()==Path(db.execute('PRAGMA database_list').fetchone()[2]).resolve():
        raise ValueError('请选择其他存档')
    with closing(sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True)) as backup:
        backup.execute('PRAGMA trusted_schema=OFF')
        if backup.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise ValueError('存档损坏')
        schema="SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        if dict(backup.execute(schema))!=dict(db.execute(schema)) or backup.execute(
                "SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')").fetchone():
            raise ValueError('请选择兼容的 LifeOS 完整备份')
        p=json.loads(backup.execute('SELECT data FROM kitten WHERE id=1').fetchone()[0])
        if not isinstance(p,dict) or not {'coins','xp','day','fed','dead','sick','sound','猫粮','药品','逗猫棒'}<=p.keys():
            raise ValueError('猫咪存档不完整')
        safety=folder/('before-restore-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.db')
        snapshot(db,safety)
        backup.backup(db)


class Runtime:
    def __init__(self,app,folder):
        self.app=app
        self.root=app.root
        self.db=app.store.db
        self.folder=folder/'backups'
        self.path=folder/'settings.json'
        self.opts=DEFAULTS.copy()
        if self.path.exists():
            try:
                data=json.loads(self.path.read_text(encoding='utf8'))
                for k,v in DEFAULTS.items():
                    if type(data.get(k)) is type(v):
                        self.opts[k]=data[k]
            except (ValueError,OSError):
                pass
        # Old builds stored size on this PC. Once migrated, the cat record
        # owns both the selected size and its unlocks, including after import.
        p = app.cat.read()
        if 'pet_size' not in p and 60 <= self.opts['size'] <= 150 and self.opts['size'] != 100:
            app.pet.resize(self.opts['size'])
        self.opts['size'] = app.pet.size
        self.icon=None
        self.ready=False
        self.dialog=None
        self.actions=queue.SimpleQueue()
        self.root.protocol('WM_DELETE_WINDOW',self.hide)
        self.app.settings_button.config(command=self.settings)
        self.apply()
        self.start_tray()
        self.root.after(200,self.poll)
        self.root.after(1000,self.screen)
        self.last=None
        self.backup()

    def backup(self):
        try:
            key=(date.today(),self.db.total_changes)
            if self.last!=key:
                daily(self.db,self.folder,key[0])
                self.last=key
        except (OSError,sqlite3.Error,ValueError) as error:
            self.app.status.config(text='备份失败，请检查磁盘')
            self.backup_error=str(error)
        finally:
            self.root.after(300000,self.backup)

    def start_tray(self):
        try:
            import pystray
            from PIL import Image
            image=Image.open(Path(__file__).with_name('lifeos.ico'))
            def item(title,fn,default=False):
                return pystray.MenuItem(title,lambda:self.actions.put(fn),default=default)
            self.icon=pystray.Icon('LifeOS',image,'LifeOS',pystray.Menu(
                item('打开 LifeOS',self.app.pet.focus,True),
                item('显示 / 隐藏桌宠',self.app.pet.toggle),
                item('设置与备份',self.settings),
                item('退出 LifeOS',self.exit)))
            def setup(icon):
                icon.visible=True
                self.actions.put(self.started)
            self.icon.run_detached(setup)
        except Exception:
            self.icon=None

    def started(self):
        self.ready=True
        if '--tray' in sys.argv and not self.app.cat.read().get('welcome'):
            self.hide(force=True)

    def poll(self):
        try:
            while not self.actions.empty():
                self.actions.get()()
                if not self.ready:
                    break
        finally:
            if self.icon or not self.ready:
                self.root.after(200,self.poll)

    def screen(self):
        pet=self.app.pet
        hidden=bool(self.opts['fullscreen'] and fullscreen())
        if hidden!=pet.blocked:
            pet.blocked=hidden
            pet.render_visibility()
        self.root.after(1000,self.screen)

    def apply(self):
        pet=self.app.pet
        p=self.app.cat.read()
        pet.size=self.opts['size'] if available_size(p,self.opts['size']) else 100
        pet.through=self.opts['through']
        pet.win.attributes('-alpha',max(.3,min(1,self.opts['opacity']/100)))
        pet.update(p)
        pet.style()

    def hide(self,force=False):
        if not force and not self.opts['tray']:
            self.exit()
            return
        self.app.save()
        if self.ready:
            self.app.planner.hide()
            self.root.withdraw()
        else:
            self.root.iconify()

    def exit(self,restored=False):
        if not restored:
            self.app.save()
            try:
                daily(self.db,self.folder,date.today())
            except (OSError,sqlite3.Error,ValueError) as e:
                if not messagebox.askyesno('备份失败',f'{e}\n已保存本地数据。仍要退出吗？'):
                    return
        if self.icon:
            self.icon.stop()
            self.icon=None
        self.root.destroy()

    def export(self):
        self.app.save()
        name=filedialog.asksaveasfilename(parent=self.dialog,defaultextension='.db',
            initialfile=f'LifeOS-{date.today()}.db',filetypes=[('LifeOS','*.db')])
        if name:
            snapshot(self.db,Path(name))
            messagebox.showinfo('已备份','已导出完整数据库。',parent=self.dialog)

    def import_data(self):
        name=filedialog.askopenfilename(parent=self.dialog,initialdir=str(self.folder),
            filetypes=[('LifeOS','*.db')])
        if name and messagebox.askyesno('恢复存档','将覆盖任务、日记、猫咪和桌宠记录，并结束专注、退出程序。当前数据会另存一份。继续吗？',parent=self.dialog):
            self.app.save()
            restore(self.db,Path(name),self.folder)
            self.exit(restored=True)

    def settings(self):
        self.app.pet.focus()
        if self.dialog and self.dialog.winfo_exists():
            self.dialog.lift()
            return
        w=self.dialog=tk.Toplevel(self.root,bg='#faf6e8',padx=24,pady=18)
        w.title('LifeOS · 设置与备份')
        w.transient(self.root)
        w.grab_set()
        def title(t):
            tk.Label(w,text=t,font=('Microsoft YaHei UI',13,'bold'),fg='#315f50',bg='#faf6e8').pack(anchor='w',pady=6)
        title('运行方式与桌宠')
        values={}
        for key,text in [('startup','登录 Windows 时启动并进入托盘'),('tray','关闭主窗口时保留桌宠和提醒'),
                         ('fullscreen','主屏全屏时隐藏桌宠和计时框'),('through','鼠标穿透桌宠（从本页关闭）')]:
            v=values[key]=tk.BooleanVar(value=autostart() if key=='startup' else self.opts[key])
            tk.Checkbutton(w,text=text,variable=v,bg='#faf6e8',font=('Microsoft YaHei UI',10)).pack(anchor='w')
        row=tk.Frame(w,bg='#faf6e8')
        row.pack(fill='x',pady=(6,2))
        tk.Label(row,text='桌宠大小 %',bg='#faf6e8').pack(side='left')
        p=self.app.cat.read()
        self.opts['size']=self.app.pet.size
        sizes=set(range(60,151,10)) | {self.opts['size']}
        sizes.update(k for k in SPECIAL_SIZES if available_size(p,k))
        values['size']=tk.IntVar(value=self.opts['size'])
        ttk.Combobox(row,values=sorted(sizes),textvariable=values['size'],
                     state='readonly',width=6).pack(side='left',padx=6)
        tk.Label(row,text='更多体型可在「冒险与装备」中预览',bg='#faf6e8',fg='#315f50').pack(side='left')
        values['opacity']=tk.IntVar(value=self.opts['opacity'])
        tk.Scale(w,label='不透明度 %',bg='#faf6e8',highlightthickness=0,
                 variable=values['opacity'],from_=30,to=100,resolution=10,orient='horizontal').pack(fill='x')
        title('数据迁移与本地备份')
        tk.Label(w,bg='#faf6e8',justify='left',text='迁移时在旧电脑导出，在新电脑导入。保留 7 个使用日备份。\n备份含明文日记，请妥善保管。恢复后需重新打开程序。').pack(anchor='w')
        row=tk.Frame(w,bg='#faf6e8')
        row.pack(pady=10)
        for name,fn in [('导出存档',self.export),('导入 / 恢复',self.import_data),('备份目录',lambda:os.startfile(self.folder))]:
            ttk.Button(row,text=name,command=fn).pack(side='left',padx=4)
        def commit():
            set_startup(values['startup'].get())
            opts={k:values[k].get() for k in DEFAULTS}
            tmp=self.path.with_suffix('.tmp')
            tmp.write_text(json.dumps({k:v for k,v in opts.items() if k!='size'}),encoding='utf8')
            tmp.replace(self.path)
            if opts['size'] != self.app.pet.size:
                sound, msg = self.app.pet.resize(opts['size'])
                self.app.play_sound(sound)
                self.app.show_cat(msg)
            self.opts=opts
            self.apply()
            w.destroy()
        tk.Button(w,text='保存设置',bg='#f6cc72',command=commit,relief='flat',pady=6).pack(fill='x')
        ttk.Button(w,text='退出 LifeOS',command=self.exit).pack(pady=(8,0))
