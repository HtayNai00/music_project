import os
from metadata_extractor import MetadataExtractor
from tokenizer_wrapper import ControlTokenizer

RAW_MIDI = "../dataset_raw/midis"
RAW_JSON = "../dataset_raw/json"
OUT_DIR = "../dataset_processed/tokens"

# Ensure directories exist
os.makedirs(RAW_JSON, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


# ------------------------------
# GENRE DETECTOR (placeholder)
# ------------------------------
def detect_genre_from_path(fn):
    """
    Example filename pattern:
    jpop_00052_song.mid → genre = jpop
    jazz_song.mid       → genre = jazz
    """

    parts = fn.split("_")
    if len(parts) > 1:
        return parts[0].lower()

    return "unknown"


# ------------------------------
# PROCESSING PIPELINE
# ------------------------------
def process():
    meta = MetadataExtractor()
    tk = ControlTokenizer()

    midi_files = sorted(os.listdir(RAW_MIDI))

    for fn in midi_files:
        if not fn.lower().endswith(".mid"):
            continue

        midi_path = os.path.join(RAW_MIDI, fn)
        json_path = os.path.join(RAW_JSON, fn.replace(".mid", ".json"))
        out_path = os.path.join(OUT_DIR, fn.replace(".mid", ".txt"))

        genre = detect_genre_from_path(fn)  # genre = genre_classifier.predict(midi_path)

        # -------------------------------------------
        # Step 1 — Create JSON (mood, lanes, genre)
        # -------------------------------------------
        if not os.path.exists(json_path):
            meta_data = meta.write_json(midi_path, json_path, genre)

            if meta_data is None:
                print(f"[SKIP] JSON generation failed for {fn} (corrupted MIDI).")
                continue
        else:
            print(f"[INFO] JSON exists, skipping metadata extraction: {fn}")

        # -------------------------------------------
        # Step 2 — Tokenize with controls
        # -------------------------------------------
        try:
            tokens = tk.tokenize_with_controls(midi_path, json_path)
        except Exception as e:
            print(f"[ERROR] Tokenization failed for {fn}: {e}")
            continue

        # -------------------------------------------
        # Step 3 — Save token file
        # -------------------------------------------
        with open(out_path, "w") as f:
            f.write(" ".join(tokens))

        print(f"[OK] Processed: {fn}")


# ------------------------------
# MAIN
# ------------------------------
if __name__ == "__main__":
    print("=== Starting MIDI Processing Pipeline ===")
    process()
    print("=== All Done ===")
