🎵 Music Project — Preprocessing Pipeline

This project prepares raw MIDI files for training a hierarchical music generation model (REMI-z based).
The pipeline automatically extracts:

genre (placeholder for now, later replaced by transformer classifier)

mood (rule-based detector)

instrument lanes (Suno-style 13-lane mapping)

REMI-z token sequence with injected control tokens

📁 Project Structure
music_project/
│
├── preprocessing/
│   ├── process_data.py
│   ├── tokenizer_wrapper.py
│   ├── metadata_extractor.py
│   ├── lane_detector.py
│   ├── mood_detector.py
│   ├── genres.txt
│   ├── lanes.txt
│   └── moods.txt
│
├── dataset_raw/
│   ├── midis/
│   └── json/
│
└── dataset_processed/
    └── tokens/

🚀 1. Setup Environment
python3 -m venv .venv
source .venv/bin/activate   # Linux/macOS
# OR
.\.venv\Scripts\activate    # Windows

pip install -r requirements.txt


If using REMI-z locally:

pip install -e REMI-z-plus

🎼 2. Add Your Raw MIDIs

Place .mid files into:

dataset_raw/midis/


Your pipeline will automatically create:

JSON metadata in dataset_raw/json/

Token files in dataset_processed/tokens/

⚙️ 3. Run Preprocessing

Inside preprocessing/:

python process_data.py


The pipeline:

Loads each MIDI safely

Skips corrupted files

Generates metadata JSON

Extracts mood + lanes

Converts MIDI to REMI-z tokens

Injects control tokens:

<genre=jpop> <mood=energetic> <lane=keys> <lane=drums> ...

🧠 4. Current Genre System (Temporary)

Genres are currently inferred from filename patterns:

jpop_song.mid  → genre=jpop
00093_song.mid → genre=00093


This will later be replaced by:

✔ a 120-genre transformer classifier
✔ which predicts <genre=XXX> automatically

The pipeline is fully prepared for this upgrade.

🔧 5. Customizing Lanes & Moods

You can edit these files to expand or modify categories:

preprocessing/lanes.txt
preprocessing/moods.txt
preprocessing/genres.txt


The detectors load them dynamically — no code changes required.

📦 6. Output Example

A processed sequence looks like:

<genre=jpop> <mood=energetic> <lane=bass> <lane=drums> <lane=keys>
b-0 o-0 p-65 d-4 i-0 ...


This is the final training-ready format for your future Transformer.

⭐ 7. Next Steps (future work)

Train 120-genre classifier

Train hierarchical structure transformer

Train bar-level decoder

Build Suno-style inference engine

❤️ Credits

REMI-z (Longshen Ou)

pretty_midi / miditoolkit