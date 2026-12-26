"""Check diary privacy, interactions and bundled sound cues without playing audio."""
from datetime import date, timedelta
from pathlib import Path
import tkinter as tk
from unittest.mock import patch, Mock
import wave

from cat_journal import has_journal, read_journal
from lifeos import App, Store


def exercise():
    store = Store(':memory:')
    root = tk.Tk()
    app = App(root, store)
    errors = []
    root.report_callback_exception = lambda *args: errors.append(args)
    today = date.today()
    day = str(today)
    cues = []

    def listen(data):
        cues.append(samples[data])
        voice = Mock()
        voice.header.flags = 0
        voice.close.side_effect = lambda: cues.append('stop')
        return voice

    try:
        samples = {}
        for sample in app.sounds.folder.glob('*.wav'):
            with wave.open(str(sample)) as f:
                assert f.getparams()[:3] == (1, 2, 24000)
                assert 720 <= f.getnframes() < 48000
                data = f.readframes(f.getnframes())
                assert any(data)
                samples[data] = sample.stem
        with patch('sound_player.Voice', side_effect=listen):
            root.update()
            app.planner.open()
            card = app.journal
            root.update()
            assert card.button['state'] == 'disabled'
            app.body.insert('end', '  \n\u3000\u200b')
            root.update()
            assert not card.ready and not card.opened
            app.body.insert('end', '一起散步')
            root.update()
            assert card.ready and not has_journal(store.db, day)
            app.save()
            assert not has_journal(store.db, day) and cues == ['page']
            app.body.insert('end', '，还有晚霞。')
            root.update()
            card.button.invoke()
            root.update()
            first = read_journal(store.db, day)
            assert card.opened and card.story['text'].replace('\n','') == first
            assert store.note(day).endswith('一起散步，还有晚霞。')
            assert cues[-1] == 'journal'
            root.geometry('940x600')
            root.update()
            assert app.body.winfo_height() >= 35
            app.body.delete('1.0', 'end')
            root.update()
            assert not card.opened and not card.story['text'] and not card.ready
            app.save()
            assert read_journal(store.db, day) is None
            app.body.insert('end', '改了一下')
            root.update()
            card.button.invoke()
            assert read_journal(store.db, day) == first and cues[-1] == 'page'
            app.go(today + timedelta(days=1))
            root.update()
            assert not card.opened and not card.ready and not card.story['text']
            app.go(today - timedelta(days=1))
            app.body.insert('end', '补记')
            root.update()
            card.button.invoke()
            assert card.opened and read_journal(store.db, str(app.day)) != first
            app.go(today)
            assert card.saved and not card.opened

            app.studio.change('摸头')
            app.studio.change('摸头')
            app.studio.change('摸头')
            assert cues[-3:] == ['pet1', 'pet2', 'pet3']
            app.play_sound('attack')
            app.play_sound('click')
            assert [name for name, _ in app.sounds.active][-5:] == [
                'pet1', 'pet2', 'pet3', 'attack', 'click']
            app.adventure.pack()
            root.update()
            pack = app.adventure.pack_window.winfo_children()[0]
            assert cues[-1] == 'pack'
            pack.skip()
            assert cues[-1] == 'stop'
            assert any(name == 'attack' for name, _ in app.sounds.active)
            assert all(name != 'pack' for name, _ in app.sounds.active)
            pack.event_generate('<Button-1>', x=150, y=180)
            assert cues[-1] == 'card'
            pack.confirm()
            assert cues[-1] == 'pick'
            app.sound.invoke()
            assert not app.cat.read()['sound'] and cues[-1] == 'stop'
            assert not app.sounds.active
            silent = len(cues)
            app.commissions.buttons[0].invoke()
            app.studio.change('摸头')
            app.play_sound('click')
            assert len(cues) == silent
            app.sound.invoke()
            assert app.cat.read()['sound'] and cues[-1] == 'save'
            app.play_sound('click')
            assert cues[-1] == 'click'
            with patch('sound_player.Voice', side_effect=OSError), patch('winsound.PlaySound', side_effect=RuntimeError):
                app.play_sound('task')
            assert not errors, errors
    finally:
        app.close()
        store.db.close()


if __name__ == '__main__':
    exercise()
    print('PASS V0.8 journal UI and sound')
