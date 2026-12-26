"""Run the desktop adventure flow on a disposable SQLite save."""
from datetime import date, timedelta
import tkinter as tk

from adventure import CARDS
from lifeos import App, Store


def exercise():
    store = Store(':memory:')
    root = tk.Tk()
    app = App(root, store)
    errors = []
    root.report_callback_exception = lambda *exc: errors.append(exc)
    try:
        today = date.today()
        day = str(today)
        store.write("INSERT INTO task(title,start,cycle,days,alarm) VALUES ('读书',?,0,'','')", (day,))
        p = app.cat.read()
        p.update(sound=False, coins=20)
        p['boss'].update(id='moss', hp=100, maximum=100)
        p['daily']['offers'] = ['echo', 'combo', 'lunch']
        with store.db:
            app.cat.save(p)
        app.show_cat()
        app.refresh()
        root.geometry('940x600')
        root.update()
        panel = app.adventure
        quests = app.commissions
        assert app.list.winfo_height() >= 35 and quests.body.winfo_ismapped()
        quests.heading.invoke()
        root.update()
        assert not quests.body.winfo_ismapped()
        quests.heading.invoke()
        app.go(today + timedelta(days=1))
        root.update()
        assert not quests.body.winfo_ismapped()
        app.go(today)
        root.geometry('1080x760')
        root.update()
        assert quests.body.winfo_ismapped() and app.detail.winfo_ismapped()
        assert len(app.rows) == 1 and len(quests.buttons) == 3

        panel.hex.invoke()
        root.update()
        panel.pack_window.destroy()
        assert not app.cat.read()['daily']['chosen']
        panel.open()
        panel.open_btn.invoke()
        root.update()
        pack = panel.pack_window.winfo_children()[0]
        assert [c['id'] for c in pack.cards] == p['daily']['offers']
        root.after(1950, root.quit)
        root.mainloop()
        assert pack.ready
        pack.event_generate('<Button-1>', x=150, y=180)
        pack.event_generate('<Button-1>', x=380, y=405)
        root.update()
        assert not panel.pack_window.winfo_exists()
        assert app.cat.read()['daily']['chosen'] == 'echo'
        assert CARDS['echo']['name'] in panel.hex['text']
        assert root.grab_current() is None

        panel.products['bronze_blade'][1].invoke()
        assert app.pet.p['equipment']['weapon'] == 'bronze_blade'
        assert app.cat.read()['coins'] == 8
        app.studio.open(2)
        quest = p['daily']['quests'][0]
        assert quest in app.studio.task['values']
        quests.buttons[0].invoke()
        root.update()
        assert quest not in app.studio.task['values']
        assert app.cat.read()['coins'] == 17
        assert app.cat.read()['boss']['hp'] == 85
        quests.buttons[0].invoke()
        quests.buttons[0].invoke()
        assert app.cat.read()['boss']['hp'] == 85
        app.toggle()
        assert app.cat.read()['boss']['hp'] == 74

        p = app.cat.read()
        p['boss']['hp'] = 1
        with store.db:
            app.cat.save(p)
        quests.buttons[1].invoke()
        root.update()
        win = root.grab_current()
        assert '讨伐成功' in win.title()
        win.destroy()
        quests.buttons[2].invoke()
        root.update()
        assert root.grab_current() is None
        assert app.cat.read()['trophies'] == {'moss': 1}
        assert len(app.cat.read()['armory']) == 2
        assert not errors, errors
    finally:
        app.close()
        store.db.close()


if __name__ == '__main__':
    exercise()
    print('PASS V0.7 adventure UI')
