from lifeos import *
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    path = Path(folder)/'test.db'
    s = Store(path)
    root = tk.Tk()
    app = App(root,s)
    errors=[]
    root.report_callback_exception=lambda *args:errors.append(args)
    root.update()
    app.edit()
    root.update()
    win = root.grab_current()
    entries = [w for w in win.winfo_children() if isinstance(w,tk.Entry)]
    entries[0].insert(0,'练习')
    entries[1].insert(0,'00:00')
    [w for w in win.winfo_children() if isinstance(w,tk.Radiobutton)][1].invoke()
    win.winfo_children()[-1].invoke()
    root.update()
    assert len(app.rows)==1 and s.due(datetime.now())
    app.tick()
    root.update()
    assert not s.due(datetime.now())
    app.toggle()
    assert app.rows[0]['completed']
    app.body.insert('end','日记\n第二行')
    root.after(900,root.quit)
    root.mainloop()
    today=date.today()
    assert s.note(str(today))=='日记\n第二行'
    app.go(today+timedelta(days=1))
    assert not app.rows[0]['completed']
    assert not app.body.get('1.0','end-1c')
    app.history()
    root.update()
    assert not errors,errors
    app.close()
    s.db.close()
    s=Store(path)
    assert s.tasks(str(today))[0]['completed']
    assert s.history(str(today),str(today))[0]['body']=='日记\n第二行'
    s.flag(1,str(today),'done',0)
    assert not s.due(datetime.now())
    s.delete(1)
    for mode,days in [(0,''),(2,'0'),(3,'024')]:
        s.write("INSERT INTO task(title,start,cycle,days,alarm) VALUES ('test','2026-12-21',?,?,'')",(mode,days))
    assert [len(s.tasks('2026-12-'+str(d))) for d in [20,21,22,23,28]]==[0,3,0,1,2]
    s.db.close()
    print('PASS')
