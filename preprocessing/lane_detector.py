import pretty_midi
import numpy as np

class LaneDetector:
    def __init__(self, lane_file="./lanes.txt"):
        with open(lane_file, "r") as f:
            self.allowed_lanes = [x.strip() for x in f.readlines()]

    # ---------------------------
    # Feature utilities
    # ---------------------------
    def estimate_polyphony(self, inst):
        if len(inst.notes) == 0:
            return 0
        duration = inst.notes[-1].end - inst.notes[0].start + 1e-5
        return len(inst.notes) / duration

    def pitch_stats(self, inst):
        if len(inst.notes) == 0:
            return (60, 0, 60, 60)
        pitches = np.array([n.pitch for n in inst.notes])
        return pitches.mean(), pitches.std(), pitches.min(), pitches.max()

    def duration_stats(self, inst):
        if len(inst.notes) == 0:
            return (0, 0)
        durations = np.array([n.end - n.start for n in inst.notes])
        return durations.mean(), durations.std()

    # ---------------------------
    # MAIN lane detection
    # ---------------------------
    def detect(self, midi: pretty_midi.PrettyMIDI):
        lanes_found = []

        for inst in midi.instruments:

            # DRUMS → direct classification
            if inst.is_drum:
                lanes_found.append("drums")
                continue

            # Scoring dictionary (per instrument)
            scores = {
                "keys": 0,
                "pads": 0,
                "guitar": 0,
                "bass": 0,
                "strings": 0,
                "brass": 0,
                "woodwinds": 0,
                "synth": 0,
                "fx": 0,
                "percussion": 0,
                "other": 0
            }

            program = inst.program
            name = inst.name.lower() if inst.name else ""

            # Extract features
            poly = self.estimate_polyphony(inst)
            dur_mean, dur_std = self.duration_stats(inst)
            pitch_mean, pitch_std, pitch_min, pitch_max = self.pitch_stats(inst)

            # ---------------------------
            # 1) GM Program scoring
            # ---------------------------
            if 0 <= program <= 7 or 16 <= program <= 19:
                scores["keys"] += 3
            if 88 <= program <= 95:
                scores["pads"] += 3
            if 80 <= program <= 87:
                scores["synth"] += 3
            if 24 <= program <= 31:
                scores["guitar"] += 3
            if 32 <= program <= 39:
                scores["bass"] += 4
            if 40 <= program <= 47:
                scores["strings"] += 4
            if 56 <= program <= 63:
                scores["brass"] += 4
            if 64 <= program <= 71:
                scores["woodwinds"] += 3
            if 96 <= program <= 111:
                scores["fx"] += 4

            # ---------------------------
            # 2) Track name scoring
            # ---------------------------
            name_map = {
                "piano": "keys", "epiano": "keys", "keyboard": "keys", "organ": "keys",
                "pad": "pads", "synth": "synth", "lead": "synth",
                "bass": "bass", "sub": "bass",
                "guitar": "guitar",
                "viol": "strings", "cello": "strings", "string": "strings",
                "brass": "brass", "trumpet": "brass",
                "sax": "woodwinds", "flute": "woodwinds",
                "fx": "fx", "perc": "percussion"
            }

            for kw, ln in name_map.items():
                if kw in name:
                    scores[ln] += 3

            # ---------------------------
            # 3) Heuristic scoring
            # ---------------------------
            # Bass (strong rule)
            if pitch_min < 45:
                scores["bass"] += 5

            # Pads: long sustained notes + polyphony
            if dur_mean > 0.5 and poly > 3:
                scores["pads"] += 3

            # Strings: long notes but acoustic range
            if 40 <= program <= 47 and dur_mean > 0.3:
                scores["strings"] += 2

            # Lead synth: high pitch + monophonic + short notes
            if pitch_mean > 72 and poly < 2 and dur_mean < 0.25:
                scores["synth"] += 3

            # Short jittery sounds → FX
            if pitch_std > 18 or dur_mean < 0.1:
                scores["fx"] += 1

            # Few notes → fallback to other
            if len(inst.notes) < 4:
                scores["other"] += 2

            # ---------------------------
            # Choose best lane for THIS instrument
            # ---------------------------
            best_lane = max(scores, key=scores.get)

            # Validate
            if best_lane not in self.allowed_lanes:
                best_lane = "other"

            lanes_found.append(best_lane)

        # ---------------------------
        # Return unique list of lanes
        # ---------------------------
        return sorted(list(set(lanes_found)))
