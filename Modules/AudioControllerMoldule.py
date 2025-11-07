# simple_audio.py
import pulsectl

class AudioController:
    def __init__(self):
        self.pulse = pulsectl.Pulse('audio-control')

    def get_default_sink(self):
        default_name = self.pulse.server_info().default_sink_name
        for sink in self.pulse.sink_list():
            if sink.name == default_name:
                return sink
        return None

    def get_volume(self):
        sink = self.get_default_sink()
        if not sink:
            return 0
        avg = sum(sink.volume.values) / len(sink.volume.values)
        return round(avg * 100)

    def set_volume(self, percent):
        percent = max(0, percent)  
        sink = self.get_default_sink()
        if not sink:
            return
        self.pulse.volume_set_all_chans(sink, percent / 100)


    def increase_volume(self, delta=5):
        self.set_volume(self.get_volume() + delta)

    def decrease_volume(self, delta=5):
        self.set_volume(self.get_volume() - delta)

    def get_mute(self):
        sink = self.get_default_sink()
        if not sink:
            return False
        return bool(sink.mute)

    def set_mute(self, mute=True):
        sink = self.get_default_sink()
        if not sink:
            return
        self.pulse.mute(sink, mute)

    def toggle_mute(self):
        self.set_mute(not self.get_mute())

if __name__ == "__main__":
    print('gm')
