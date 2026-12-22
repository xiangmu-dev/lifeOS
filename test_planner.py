from lifeos import *
from runtime_win import Runtime
from tempfile import TemporaryDirectory
from tkinter import ttk

with TemporaryDirectory() as t:
    db=Store(Path(t)/'test.db')
    r=tk.Tk()
    a=App(r,db)
    a.runtime=Runtime(a,Path(t))
    errors=[]
    r.report_callback_exception=lambda *e:errors.append(e)
    r.update()
    try:
        assert not a.body.winfo_ismapped()
        a.go(date(2024,1,31))
        a.planner.shift(1)
        assert a.day==date(2024,2,29)
        a.planner.open()
        r.update()
        assert a.body.winfo_ismapped()
        a.runtime.hide()
        r.update()
        a.pet.focus()
        r.update()
        assert not a.body.winfo_ismapped()
        w=profile(a,True)
        r.update()
        for b in w.winfo_children():
            if isinstance(b,ttk.Entry):
                b.delete(0,'end')
                b.insert(0,'芝麻')
            if isinstance(b,tk.Button) and b['text']=='领养并开始使用':
                b.invoke()
                break
        assert a.cat.read()['name']=='芝麻' and not a.cat.read()['welcome']
        u=a.studio
        u.open(2)
        u.duration.set('0')
        u.pause()
        assert not u.left
        u.duration.set('47')
        u.pause()
        assert u.left==2820 and a.pet.clock_text=='47:00' and a.cat.read()['minutes']==47
        u.stop()
        assert not errors,errors
        print('PASS V0.6')
    finally:
        a.runtime.exit(True)
        db.db.close()
