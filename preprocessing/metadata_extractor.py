import pretty_midi
import tempfile
from lane_detector import LaneDetector
from mood_detector import MoodDetector

# ------------------------------------------
# SAFE MIDI LOADER (handles corrupted files)
# ------------------------------------------
def safe_load_midi(path):
    # Try normal load first
    try:
        return pretty_midi.PrettyMIDI(path)
    except Exception as e1:
        print(f"[WARN] PrettyMIDI failed, attempting repair… ({path})")

    # Attempt byte repair
    try:
        data = open(path, "rb").read()
        cleaned = bytearray(b if b <= 0x7F else 0x7F for b in data)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mid") as tmp:
            tmp.write(cleaned)
            temp_path = tmp.name

        return pretty_midi.PrettyMIDI(temp_path)

    except Exception as e2:
        print(f"[ERROR] MIDI fully corrupted, skipping: {path}")
        return None


# ------------------------------------------
# METADATA EXTRACTOR
# ------------------------------------------
class MetadataExtractor:
    def __init__(self, lane_file="./lanes.txt", mood_file="./moods.txt"):
        self.lane_detector = LaneDetector(lane_file)
        self.mood_detector = MoodDetector(mood_file)

    def extract(self, midi_path, genre):
        midi = safe_load_midi(midi_path)
        if midi is None:
            return None  # SKIP corrupted midi

        lanes = self.lane_detector.detect(midi)
        mood = self.mood_detector.detect(midi)

        return {
            "genre": genre,
            "mood": mood,
            "lanes": lanes
        }

    def write_json(self, midi_path, json_path, genre):
        data = self.extract(midi_path, genre)
        if data is None:
            return None  # nothing to write

        import json
        with open(json_path, "w") as f:
            json.dump(data, f, indent=2)
        return data
