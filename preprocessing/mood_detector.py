import pretty_midi
import numpy as np

class MoodDetector:
    def __init__(self, mood_file="./moods.txt"):
        with open(mood_file, "r") as f:
            self.allowed_moods = [x.strip() for x in f.readlines()]

    # ------------------------------------
    # Extract symbolic features from MIDI
    # ------------------------------------
    def extract_basic_features(self, midi):
        notes = [n for inst in midi.instruments for n in inst.notes]

        if len(notes) == 0:
            return {
                "avg_vel": 64,
                "tempo": 120,
                "density": 0,
                "polyphony": 0,
                "pitch_range": 0,
                "duration_std": 0
            }

        velocities = np.array([n.velocity for n in notes])
        pitches = np.array([n.pitch for n in notes])
        durations = np.array([n.end - n.start for n in notes])

        # Duration / activity
        duration = midi.get_end_time() or 1.0
        density = len(notes) / duration

        # Polyphony: overlapping notes
        notes_sorted = sorted(notes, key=lambda n: n.start)
        overlap = 0
        for i in range(1, len(notes)):
            if notes_sorted[i].start < notes_sorted[i - 1].end:
                overlap += 1
        polyphony = overlap / duration

        # Tempo
        tempos = midi.get_tempo_changes()[1]
        tempo = tempos[0] if len(tempos) else 120

        return {
            "avg_vel": float(velocities.mean()),
            "tempo": float(tempo),
            "density": float(density),
            "polyphony": float(polyphony),
            "pitch_range": float(pitches.max() - pitches.min()),
            "duration_std": float(durations.std()),
        }

    # ------------------------------------
    # Scoring-Based Mood Detection (Top 2)
    # ------------------------------------
    def detect(self, midi):

        f = self.extract_basic_features(midi)
        v  = f["avg_vel"]
        t  = f["tempo"]
        d  = f["density"]
        pr = f["pitch_range"]
        p  = f["polyphony"]
        ds = f["duration_std"]

        # Supported moods
        moods = [
            "energetic","epic","romantic","calm","melancholic","sad",
            "dark","dreamy","aggressive","groovy","hopeful","peaceful",
            "tense","uplifting","neutral"
        ]
        scores = {m: 0 for m in moods}

        # ----------------------------
        # Scoring Logic
        # ----------------------------

        # TEMPO
        if t > 150:
            scores["energetic"] += 3
            scores["epic"] += 2
            scores["uplifting"] += 2
        elif 120 < t <= 150:
            scores["energetic"] += 1
            scores["uplifting"] += 1
            scores["groovy"] += 1
        elif t < 80:
            scores["sad"] += 2
            scores["calm"] += 2
            scores["dreamy"] += 1
            scores["melancholic"] += 1

        # VELOCITY (intensity)
        if v > 100:
            scores["aggressive"] += 2
            scores["energetic"] += 1
        elif 85 < v <= 100:
            scores["energetic"] += 2
            scores["uplifting"] += 1
            scores["hopeful"] += 1
        elif v < 70:
            scores["sad"] += 1
            scores["melancholic"] += 1
            scores["calm"] += 1
            scores["peaceful"] += 1

        # PITCH RANGE
        if pr > 40:
            scores["epic"] += 2
            scores["hopeful"] += 1
        elif pr < 20:
            scores["melancholic"] += 2
            scores["sad"] += 1
            scores["dark"] += 1

        # DENSITY
        if d > 8:
            scores["epic"] += 2
            scores["energetic"] += 1
            scores["aggressive"] += 1
        elif 4 < d <= 8:
            scores["groovy"] += 1
            scores["tense"] += 1
        elif d < 2:
            scores["calm"] += 2
            scores["peaceful"] += 1

        # POLYPHONY
        if p > 3:
            scores["romantic"] += 2
            scores["epic"] += 1
        elif p < 1:
            scores["peaceful"] += 2

        # DURATION STD (legato vs staccato)
        if ds > 0.2:
            scores["dreamy"] += 2
            scores["romantic"] += 1
        elif ds < 0.05:
            scores["tense"] += 1

        # ----------------------------
        # Pick Top 2 Moods
        # ----------------------------

        # If all zero → neutral
        if max(scores.values()) == 0:
            return ["neutral"]

        # Sort by score (high → low)
        sorted_moods = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # Extract top 2
        top2 = [m for (m, s) in sorted_moods[:2]]

        # Filter only allowed moods
        top2 = [m for m in top2 if m in self.allowed_moods]

        # If nothing valid → neutral
        if len(top2) == 0:
            return ["neutral"]

        # If only one mood passed → add neutral
        if len(top2) == 1:
            top2.append("neutral")

        return top2
