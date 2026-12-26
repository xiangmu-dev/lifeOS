"""Independent Windows waveOut voices for overlapping desktop effects."""
import ctypes as ct
from pathlib import Path
import wave
import winsound


class WaveFormat(ct.Structure):
    _fields_ = [('type', ct.c_ushort), ('channels', ct.c_ushort),
                ('rate', ct.c_uint32), ('bytes_sec', ct.c_uint32),
                ('align', ct.c_ushort), ('bits', ct.c_ushort), ('extra', ct.c_ushort)]


class Header(ct.Structure):
    _fields_ = [('data', ct.c_void_p), ('size', ct.c_uint32), ('recorded', ct.c_uint32),
                ('user', ct.c_size_t), ('flags', ct.c_uint32), ('loops', ct.c_uint32),
                ('next', ct.c_void_p), ('reserved', ct.c_size_t)]


def check(code):
    if code:
        raise OSError(f'Windows waveOut error {code}')


class Voice:
    """Keep the PCM and WAVEHDR alive until the audio driver releases them."""
    api = ct.WinDLL('winmm')

    def __init__(self, data):
        self.handle = ct.c_void_p()
        self.buffer = ct.create_string_buffer(data)
        self.header = Header(ct.addressof(self.buffer), len(data))
        fmt = WaveFormat(1, 1, 24000, 48000, 2, 16, 0)
        check(self.api.waveOutOpen(ct.byref(self.handle), -1, ct.byref(fmt), 0, 0, 0))
        try:
            self.submit(self.api.waveOutPrepareHeader)
            self.submit(self.api.waveOutWrite)
        except OSError:
            self.close()
            raise

    def submit(self, fn):
        check(fn(self.handle, ct.byref(self.header), ct.sizeof(self.header)))

    def close(self):
        if not self.header.flags & 1:  # WHDR_DONE
            self.api.waveOutReset(self.handle)
        if self.header.flags & 2:  # WHDR_PREPARED
            self.submit(self.api.waveOutUnprepareHeader)
        check(self.api.waveOutClose(self.handle))


class SoundPlayer:
    def __init__(self, root):
        self.root = root
        self.folder = Path(__file__).with_name('sounds')
        self.samples = {}
        self.active = []
        self.timer = None
        self.fallback = None
        self.enabled = False
        self.pet_variant = 0
        root.bind('<Destroy>', self.shutdown, add='+')

    def shutdown(self, event):
        if event.widget is self.root:
            self.stop()

    def enable(self, on):
        if self.enabled and not on:
            self.stop()
        self.enabled = bool(on)

    def stop(self, only=None):
        for pair in self.active[:]:
            name, voice = pair
            if only in (None, name, voice) or voice.header.flags & 1:
                try:
                    voice.close()
                except OSError:
                    continue
                self.active.remove(pair)
        if self.fallback and only in (None, self.fallback):
            try:
                winsound.PlaySound(None, 0)
            except RuntimeError:
                pass
            self.fallback = None
        if not self.active and self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None

    def collect(self):
        self.timer = None
        self.stop('finished')
        if self.active:
            self.timer = self.root.after(80, self.collect)

    def play(self, name):
        if not self.enabled:
            return
        if name == 'pack_stop':
            self.stop('pack')
            return
        if name == 'pet':
            self.pet_variant = self.pet_variant % 3 + 1
            name = f'pet{self.pet_variant}'
        path = self.folder / (name+'.wav')
        try:
            if name not in self.samples:
                with wave.open(str(path)) as sample:
                    self.samples[name] = sample.readframes(sample.getnframes())
            if len(self.active) >= 12:
                self.stop(self.active[0][1])
            self.active.append((name, Voice(self.samples[name])))
            if not self.timer:
                self.timer = self.root.after(80, self.collect)
        except (OSError, wave.Error, EOFError):
            # Fall back on machines where the default waveOut device is unavailable.
            try:
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                self.fallback = name
            except RuntimeError:
                pass
