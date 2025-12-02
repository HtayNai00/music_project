import pretty_midi
import numpy as np


class LaneDetector:
    def __init__(self, lane_file="./lanes.txt"):
        with open(lane_file, "r") as f:
            self.allowed_lanes = [x.strip() for x in f.readlines()]

    # -------------------------------------------
    # 1) GM Program → Lane Mapping (Base rule)
    # -------------------------------------------
    GM_LANES = {
        # Keys / Piano
        **{p: "keys" for p in range(0, 8)},     # Acoustic → Honky-tonk
        **{p: "keys" for p in range(16, 20)},   # Organ
        **{p: "keys" for p in range(80, 88)},   # Synth Leads (soft)

        # Pads
        **{p: "pads" for p in range(88, 96)},   # Synth Pads

        # Guitar
        **{p: "guitar" for p in range(24, 32)},

        # Bass
        **{p: "bass" for p in range(32, 40)},

        # Strings (real/orchestral)
        **{p: "strings" for p in range(40, 48)},

        # Brass
        **{p: "brass" for p in range(56, 64)},

        # Woodwinds
        **{p: "woodwinds" for p in range(64, 72)},

        # Synth FX / Sound effects
        **{p: "fx" for p in range(96, 112)},
    }

    # -------------------------------------------
    # 2) Track names → forced lane
    # -------------------------------------------
    NAME_KEYWORDS = {
        "piano": "keys",
        "epiano": "keys",
        "keyboard": "keys",
        "organ": "keys",

        "bass": "bass",
        "sub": "bass",

        "guitar": "guitar",

        "violin": "strings",
        "viola": "strings",
        "cello": "strings",
        "string": "strings",

        "brass": "brass",
        "trumpet": "brass",
        "trombone": "brass",

        "sax": "woodwinds",
        "flute": "woodwinds",
        "clarinet": "woodwinds",

        "drum": "drums",
        "kick": "drums",
        "snare": "drums",
        "percussion": "percussion",

        "pad": "pads",
        "synth": "synth",
        "lead": "synth",

        "fx": "fx"
    }

    # -------------------------------------------
    # Utility: Detect polyphony (notes per second)
    # -------------------------------------------
    def estimate_polyphony(self, instrument):
        if len(instrument.notes) == 0:
            return 0
        notes = instrument.notes
        times = [n.start for n in notes]
        duration = max(times) - min(times) + 1e-5
        return len(notes) / duration  # notes per second

    # -------------------------------------------
    # Utility: pitch statistics
    # -------------------------------------------
    def pitch_stats(self, instrument):
        if len(instrument.notes) == 0:
            return (60, 0)  # middle C, dummy
        pitches = np.array([n.pitch for n in instrument.notes])
        return pitches.mean(), pitches.std()

    # -------------------------------------------
    # MAIN LANE DETECTION
    # -------------------------------------------
    def detect(self, midi: pretty_midi.PrettyMIDI):
        lanes_found = []

        for inst in midi.instruments:

            # 1) Detect DRUMS
            if inst.is_drum:
                if "drums" in self.allowed_lanes:
                    lanes_found.append("drums")
                continue

            # 2) GM Program-based lane
            lane = self.GM_LANES.get(inst.program, None)

            # 3) Track name override
            if inst.name:
                name_lower = inst.name.lower()
                for kw, ln in self.NAME_KEYWORDS.items():
                    if kw in name_lower:
                        lane = ln

            # 4) Behavior heuristics
            pitch_mean, pitch_std = self.pitch_stats(inst)
            poly = self.estimate_polyphony(inst)

            # Bass correction
            if pitch_mean < 50:
                lane = "bass"

            # Keys / pad / string correction using polyphony
            if poly > 4 and lane in [None, "keys", "pads"]:
                lane = "pads"  # many sustained notes → pads

            # Lead synth correction
            if pitch_mean > 70 and poly < 2 and lane is None:
                lane = "synth"

            # If still undefined, fallback
            if lane is None:
                lane = "other"

            # Ensure it's allowed
            if lane in self.allowed_lanes:
                lanes_found.append(lane)
            else:
                lanes_found.append("other")

        # Deduplicate + sort
        lanes_found = sorted(list(set(lanes_found)))

        return lanes_found
