import os
import json
from remi_z.legacy_tokenizer import RemiTokenizer

class ControlTokenizer:
    def __init__(self):
        self.tk = RemiTokenizer()

    def load_metadata(self, meta_path):
        if not os.path.exists(meta_path):
            return None, None, []
        with open(meta_path, "r") as f:
            d = json.load(f)
        return d.get("genre"), d.get("mood"), d.get("lanes", [])

    def tokenize_with_controls(self, midi_path, json_path):
        genre, mood, lanes = self.load_metadata(json_path)
        lanes = lanes or []  # ensure list

        remi_tokens = self.tk.midi_to_remi(
            midi_path,
            normalize_pitch=True,
            reorder_by_inst=True,
            include_ts=True,
            include_tempo=True,
            include_velocity=True,
        )

        controls = []
        if genre: controls.append(f"<genre={genre}>")
        if mood: controls.append(f"<mood={mood}>")
        for lane in lanes:
            controls.append(f"<lane={lane}>")

        return controls + remi_tokens
