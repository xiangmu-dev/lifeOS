"""Render LifeOS's original one-shot chiptunes. Only needed when editing the score.

Run with Python 3 on Windows. The three trimmed kitten samples are also playable
effects and are left untouched. The app ships the rendered WAVs for instant playback.
"""
from array import array
from math import pi, sin
from pathlib import Path
from random import Random
import wave

OUT = Path(__file__).with_name('sounds')
RATE = 24000


class Cue:
    def __init__(self):
        self.track = []

    def mix(self, ms, signal):
        start = ms * 24
        self.track.extend([0.] * (start + len(signal) - len(self.track)))
        for i, sample in enumerate(signal, start):
            self.track[i] += sample
        return self

    def mew(self, ms, variant, gain=0.8):
        with wave.open(str(OUT / f'pet{variant}.wav')) as f:
            assert f.getparams()[:3] == (1, 2, RATE)
            samples = array('h', f.readframes(f.getnframes()))
        return self.mix(ms, [v * gain / 10000 for v in samples])

    def tone(self, ms, pitch, length, amp=0.7, shape='pulse', bend=0):
        # Pitch is a MIDI note and bend is the destination offset in semitones.
        count = length * 24
        phase = last = noise = 0.
        rng = Random(ms)
        signal = []
        for i in range(count):
            t = i / count
            phase = (phase + 440 * 2**((pitch - 69 + bend*t)/12) / RATE) % 1
            tri = 4 * abs(phase - 0.5) - 1
            if shape == 'dust':
                if i % 4 == 0:
                    noise = rng.uniform(-1, 1)
                v = noise
            elif shape == 'round':
                v = .66 * sin(2*pi*phase) + .34 * sin(4*pi*phase)
            elif shape == 'triangle':
                v = round(7 * tri) / 7
            else:
                v = .55 * tri + (.62 if phase < .25 else -.2067)
            last += .38 * (v - last)
            env = min(1, i / 85, (count-i) / 200) * (1-t)**(.9 if shape == 'dust' else .57)
            signal.append(last * amp * env)
        return self.mix(ms, signal)

    def run(self, ms, steps, interval, amp=.62, shape='pulse'):
        for i, note in enumerate(steps):
            if note:
                self.tone(ms + interval*i, note, round(interval*1.37), amp, shape)
        return self

    def save(self, name, gain=1):
        peak = max(map(abs, self.track))
        scale = min(gain * 9200, 13200 / peak)
        signal = array('h', (round(scale*v) for v in self.track))
        with wave.open(str(OUT / (name+'.wav')), 'wb') as f:
            f.setparams((1, 2, RATE, 0, 'NONE', 'none'))
            f.writeframes(signal.tobytes())


def render():
    Cue().tone(0, 76, 42, .55, 'triangle', -5).save('click', .56)
    Cue().tone(0, 60, 88, .52, 'round', -6).tone(64, 53, 110, .42, 'triangle').save('error')
    Cue().run(0, [76, 69], 58, .45, 'triangle').save('undo')
    Cue().run(0, [69, 76], 58, .43, 'triangle').save('size')
    Cue().run(0, [79, 86, 91], 56, .46).tone(132, 79, 150, .45, 'round').save('buy')
    Cue().tone(0, 53, 76, .58, 'dust').run(24, [62, 74, 81], 62).save('equip')
    Cue().tone(0, 77, 58, .36, 'dust').tone(50, 79, 101, .32, 'dust').save('page', .73)
    Cue().run(0, [74, 81], 74, .50, 'round').save('save')
    Cue().tone(0, 62, 90, .28, 'dust').run(36, [69, 74, 78, 81], 96, .5, 'triangle').mew(426, 1, .68).save('journal')
    Cue().tone(0, 61, 158, .52, 'round', 13).save('drag')
    Cue().tone(0, 55, 125, .8, 'triangle', -16).tone(73, 63, 84, .46, 'round', -5).save('drop')
    Cue().run(0, [76, 71, 67], 126, .4, 'round').mew(282, 3, .52).save('sleep')
    Cue().run(0, [67, 74], 81, .45, 'triangle').mew(118, 2, .76).save('wake')
    Cue().tone(0, 59, 100, .7, 'pulse', 21).tone(109, 66, 85, .6, 'pulse', 17).mew(201, 2).save('play')
    eat = Cue()
    for ms in (0, 118, 222):
        eat.tone(ms, 57, 73, .56, 'round', -7).tone(ms, 68, 51, .32, 'dust')
    eat.mew(310, 1, .66).save('eat')
    Cue().run(0, [66, 71, 74, 78], 77, .59, 'triangle').run(87, [66, 71, 74, 78], 77, .23).save('heal')
    Cue().run(0, [67, 71, 74, 79], 68).tone(204, 86, 180, .36, 'triangle').save('discover')
    Cue().run(0, [74, 81], 85, .48).tone(85, 69, 172, .45, 'triangle').save('task')
    Cue().tone(0, 76, 98, .47, 'dust').tone(0, 78, 105, .54, 'pulse', -29).tone(79, 49, 102, .8, 'triangle', -8).run(103, [74, 81], 76, .51).save('attack')
    Cue().run(0, [62, 66, 69, 74, 78, 81], 71).run(0, [50, 57, 62], 142, .53, 'triangle').tone(426, 86, 275, .49).save('level')
    win = Cue().run(0, [62, 69, 74, 0, 73, 74, 78, 81, 0, 78, 86], 98)
    win.run(0, [50, 57, 54, 55, 57, 62], 196, .68, 'triangle')
    win.tone(980, 78, 405, .45, 'round').tone(980, 86, 395, .42).save('victory')
    # The crimp tears at 480 ms. Faces turn up one by one at the end of the fan.
    pack = Cue()
    for i in range(6):
        pack.tone(70*i, 50+i*2, 90, .38, 'triangle').tone(70*i, 70, 40, .13, 'dust')
    pack.tone(480, 76, 291, .6, 'dust').tone(490, 49, 265, .56, 'pulse', 29)
    pack.run(640, [62, 66, 69, 74, 76, 78, 81, 86], 63, .41, 'triangle')
    pack.run(1380, [74, 78, 81], 95, .52).tone(1570, 86, 178, .37, 'round').save('pack')
    Cue().tone(0, 77, 76, .42, 'triangle', 5).save('card')
    Cue().run(0, [74, 78, 81, 86], 68).tone(205, 74, 268, .5, 'round').save('pick')
    Cue().run(0, [62, 69, 74], 90, .48, 'triangle').save('focus')
    Cue().run(0, [74, 78, 81, 0, 86], 121, .48).tone(480, 74, 382, .44, 'round').save('chime')
    Cue().run(0, [79, 74, 0, 79, 74], 140, .55, 'round').save('remind')


if __name__ == '__main__':
    render()
