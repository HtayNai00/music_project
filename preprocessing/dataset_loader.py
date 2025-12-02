import os

class MidiDataset:
    """
    Scans directories recursively and returns all .mid/.midi files.
    Supports large scale (1M+ files).
    """

    def __init__(self, root):
        self.root = root

    def scan(self):
        midi_files = []
        for dirpath, _, filenames in os.walk(self.root):
            for fn in filenames:
                if fn.lower().endswith((".mid", ".midi")):
                    midi_files.append(os.path.join(dirpath, fn))
        return midi_files
