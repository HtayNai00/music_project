import json
from safe_midi_loader import safe_load_midi
from lane_detector import LaneDetector
from mood_detector import MoodDetector


class MetadataExtractor:
    def __init__(self, lane_file="./lanes.txt", mood_file="./moods.txt"):
        self.lane_detector = LaneDetector(lane_file)
        self.mood_detector = MoodDetector(mood_file)

    def extract(self, midi_path, genre):
        midi = safe_load_midi(midi_path)
        if midi is None:
            return None  # skip corrupted files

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
            return None  # nothing to save

        with open(json_path, "w") as f:
            json.dump(data, f, indent=2)

        return data
