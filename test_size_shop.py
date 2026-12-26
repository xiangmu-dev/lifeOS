"""Exercise size previews, the shared settings control and persistence on a temporary save."""
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import patch

from desktop_pet import DesktopPet, SPECIAL_SIZES, frame, pet_scale
from lifeos import App, Store
from runtime_win import Runtime


def exercise(folder):
    (folder/'settings.json').write_text('{"size": 120, "opacity": 80}', encoding='utf8')
    store = Store(folder/'test.db')
    root = tk.Tk()
    app = App(root, store)
    sounds, errors = [], []
    root.report_callback_exception = lambda *args: errors.append(args)
    app.play_sound = sounds.append
    with patch.object(Runtime, 'start_tray'):
        runtime = app.runtime = Runtime(app, folder)
    try:
        pet = app.pet
        root.update()
        assert not sounds
        assert pet.size == 120 and app.cat.read()['pet_size'] == 120
        assert pet.last_image.width() == 144
        for xp, width in ((0, 120), (40, 150), (120, 180)):
            for size in (*range(60, 151, 10), *SPECIAL_SIZES):
                image = frame(pet_scale({'xp': xp}, size), 'walk', 1, -1, False)
                assert image.width() == round(width * size / 100)
                assert image.transparency_get(0, 0)

        app.adventure.open()
        app.adventure.open_size()
        shop = app.adventure.size_window
        root.update()
        shop.options[40].invoke()
        assert shop.field.pet.width() == 48 and pet.last_image.width() == 144
        shop.confirm.invoke()
        assert app.cat.read()['coins'] == 8 and pet.size == 120 and sounds[-1] == 'error'
        shop.slider.set(60)
        root.update()
        assert shop.selected == 60 and shop.field.pet.width() == 72
        shop.confirm.invoke()
        assert pet.size == runtime.opts['size'] == 60 and sounds[-1] == 'size'
        assert app.cat.read()['coins'] == 8 and pet.last_image.width() == 72

        p = app.cat.read()
        p.update(coins=100, xp=120)
        with store.db:
            app.cat.save(p)
        app.show_cat()
        assert pet.resize(200)[0] == 'error'
        with patch.object(app.cat, 'save', side_effect=sqlite3.OperationalError('test')):
            try:
                pet.resize(200, purchase=True)
            except sqlite3.OperationalError:
                pass
            else:
                raise AssertionError('Expected the failed purchase to roll back')
        assert app.cat.read() == p and pet.size == 60
        pet.dock()
        pet.show_clock('15:00')
        assert sounds[-1] == 'sleep'
        for size in (40, 180, 200):
            shop.options[size].invoke()
            shop.confirm.invoke()
            assert pet.size == runtime.opts['size'] == size and sounds[-1] == 'buy'
            assert shop.field.pet.width() == pet.last_image.width()
            assert pet.y + pet.last_image.height() == pet.rect.bottom
        assert app.cat.read()['coins'] == 46
        shop.reset()
        root.update()
        assert pet.size == 100 and shop.selected == 100 and sounds[-1] == 'size'
        shop.options[200].invoke()
        shop.confirm.invoke()
        assert pet.size == 200 and app.cat.read()['coins'] == 46
        shop.destroy()
        app.adventure.open_size()
        root.update()
        assert app.adventure.size_window.selected == 200
        app.adventure.size_window.destroy()

        with patch('runtime_win.autostart', return_value=False), patch('runtime_win.set_startup'):
            runtime.settings()
            controls = runtime.dialog.winfo_children()
            choices = next(b for w in controls for b in w.winfo_children() if isinstance(b, ttk.Combobox))
            assert choices.get() == '200'
            choices.set(40)
            next(b for b in controls if isinstance(b, tk.Button) and b['text'] == '保存设置').invoke()
        assert pet.size == runtime.opts['size'] == 40
        assert app.cat.read()['coins'] == 46
        assert json.loads(runtime.path.read_text(encoding='utf8'))['opacity'] == 80
        other = DesktopPet(app)
        assert other.size == 40 and other.last_image.width() == 72
        assert sorted(other.p['sizes']) == [40, 180, 200]
        other.toggle()
        sounds.clear()
        pet.rest()
        pet.press(SimpleNamespace(x_root=100, y_root=100))
        for x in (110, 130, 160):
            pet.motion(SimpleNamespace(x_root=x, y_root=80))
        pet.release(None)
        root.after(600, root.quit)
        root.mainloop()
        assert sounds == ['wake', 'drag', 'drop'], sounds
        assert not errors, errors
    finally:
        runtime.exit(restored=True)
        store.db.close()


if __name__ == '__main__':
    with TemporaryDirectory() as path:
        exercise(Path(path))
    print('PASS size shop')
