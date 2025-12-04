import pretty_midi
import mido
import tempfile
import os


def strip_invalid_bytes(path):
    """Remove invalid MIDI bytes (>127)."""
    with open(path, "rb") as f:
        data = f.read()

    cleaned = bytes([b if b <= 0x7F else 0x7F for b in data])

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mid")
    tmp.write(cleaned)
    tmp.close()
    return tmp.name


def repair_with_mido(path):
    """Attempt to repair with mido (handles running-status issues)."""
    mid = mido.MidiFile(path, clip=True)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mid")
    mid.save(tmp.name)
    tmp.close()
    return tmp.name


def safe_load_midi(path):
    """Robust loader with 3 attempts."""
    # Attempt 1: normal load
    try:
        return pretty_midi.PrettyMIDI(path)
    except Exception as e1:
        print(f"[WARN] PrettyMIDI failed: {e1}")

    # Attempt 2: clean invalid bytes
    try:
        cleaned = strip_invalid_bytes(path)
        print(f"[INFO] Trying cleaned MIDI: {cleaned}")
        return pretty_midi.PrettyMIDI(cleaned)
    except Exception as e2:
        print(f"[WARN] Cleaning failed: {e2}")

    # Attempt 3: mido repair
    try:
        repaired = repair_with_mido(path)
        print(f"[INFO] Trying mido-repaired MIDI: {repaired}")
        return pretty_midi.PrettyMIDI(repaired)
    except Exception as e3:
        print(f"[ERROR] Mido repair failed: {e3}")

    # Failed completely
    print(f"[FATAL] Corrupted MIDI skipped: {path}")
    return None
