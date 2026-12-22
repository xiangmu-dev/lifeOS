from pathlib import Path
import tempfile
from unittest.mock import patch
from runtime_win import Runtime,restore,daily,snapshot
from lifeos import *

with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    store=Store(folder/'db')
    app=App(tk.Tk(),store)
    root=app.root
    errors=[]
    root.report_callback_exception=lambda *e:errors.append(e)
    runtime=Runtime(app,folder)
    root.after(1300,root.quit)
    root.mainloop()
    print('tray ready',runtime.ready,flush=True)
    try:
        runtime.settings()
        root.update()
        runtime.dialog.destroy()
        runtime.hide()
        root.update()
        assert root.state()==('withdrawn' if runtime.ready else 'iconic')
        app.pet.focus()
        runtime.opts.update(through=True,opacity=70,size=150)
        runtime.apply()
        root.update()
        assert app.pet.scale==6
        import ctypes
        u=ctypes.windll.user32
        def style():
            return u.GetWindowLongW(u.GetAncestor(app.pet.win.winfo_id(),2),-20)
        assert style()&32
        runtime.opts['through']=False
        runtime.apply()
        assert not style()&32
        with patch('runtime_win.fullscreen',return_value=True):
            runtime.screen()
            root.update()
            assert not app.pet.win.winfo_ismapped()
        with patch('runtime_win.fullscreen',return_value=False):
            runtime.screen()
            root.update()
            assert app.pet.win.winfo_ismapped()
        for i in range(10):
            daily(store.db,runtime.folder,date.today()+timedelta(days=i))
        assert len(list(runtime.folder.glob('auto-*.db')))==7
        day=str(date.today())
        store.save(day,'original')
        snapshot(store.db,folder/'copy.db')
        store.save(day,'changed')
        with sqlite3.connect(folder/'wrong.db') as wrong:
            wrong.execute('create table test(id)')
        wrong.close()
        try:
            restore(store.db,folder/'wrong.db',runtime.folder)
            raise AssertionError()
        except ValueError:
            assert store.note(day)=='changed'
        restore(store.db,folder/'copy.db',runtime.folder)
        assert store.note(day)=='original'
        assert list(runtime.folder.glob('before-restore*.db'))
        assert not errors,errors
        print('PASS V0.5')
    finally:
        runtime.exit(restored=True)
        store.db.close()
