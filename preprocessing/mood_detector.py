import pretty_midi
import numpy as np

class MoodDetector:
    def __init__(self, mood_file="./moods.txt"):
        with open(mood_file, "r") as f:
            self.allowed_moods = [x.strip() for x in f.readlines()]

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

        # Polyphony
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

    def detect(self, midi: pretty_midi.PrettyMIDI):
        f = self.extract_basic_features(midi)

        v = f["avg_vel"]
        t = f["tempo"]
        d = f["density"]
        pr = f["pitch_range"]
        p = f["polyphony"]
        ds = f["duration_std"]

        # ----------- RULE SET -----------
        # Very expressive & covers 20 moods

        # High intensity, fast, loud
        if v > 90 and t > 140:
            mood = "energetic"

        # Epic (fast OR dense OR wide pitch)
        elif t > 140 or d > 8 or pr > 40:
            mood = "epic"

        # Romantic (soft, legato, medium tempo, high polyphony)
        elif v < 80 and p > 3 and t < 120:
            mood = "romantic"

        # Calm, peaceful (low density + soft)
        elif v < 60 and d < 2:
            mood = "calm"

        # Melancholic (soft + medium tempo + narrow pitch range)
        elif v < 70 and pr < 20:
            mood = "melancholic"

        # Sad (soft + slow)
        elif v < 60 and t < 90:
            mood = "sad"

        # Dark (low pitch or narrow pitch range + heavy)
        elif pr < 20 and v < 80 and d > 4:
            mood = "dark"

        # Dreamy (slow tempo + long durations)
        elif t < 100 and ds > 0.2:
            mood = "dreamy"

        # Aggressive (loud + dense)
        elif v > 100 and d > 6:
            mood = "aggressive"

        # Groovy (medium tempo + rhythmic density)
        elif 90 < t < 130 and 3 < d < 7:
            mood = "groovy"

        # Hopeful (bright + medium tempo + wide pitch)
        elif v > 80 and pr > 25 and t > 100:
            mood = "hopeful"

        # Peaceful (low polyphony + soft)
        elif p < 1 and v < 70 and t < 120:
            mood = "peaceful"

        # Tense (high density + narrow pitch)
        elif d > 6 and pr < 20:
            mood = "tense"

        # Uplifting (bright + fast)
        elif v > 85 and t > 130:
            mood = "uplifting"

        else:
            mood = "neutral"

        # If mood not in list → downgrade
        return mood if mood in self.allowed_moods else "neutral"
