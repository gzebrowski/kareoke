import os
import subprocess
import whisper
from django.conf import settings
from pathlib import Path


def process_karaoke_song(song, file_path):
    # Step 1: Vocal removal
    engine = getattr(settings, 'VOCAL_REMOVER_ENGINE', 'demucs')
    
    file_dir = os.path.dirname(file_path)
    file_name = os.path.basename(file_path)
    base_name = os.path.splitext(file_name)[0]
    out_dir = os.path.join(file_dir, "separated")

    # Paths for generated files
    vocals_path = os.path.join(out_dir, "htdemucs", base_name, "vocals.wav")
    instrumental_path = os.path.join(out_dir, "htdemucs", base_name, "no_vocals.wav")

    if engine == 'demucs':
        # Run demucs using subprocess
        # NOTE: Using htdemucs model by default, which yields `vocals.wav` and `no_vocals.wav`
        cmd = ["demucs", "--two-stems=vocals", "-n", "htdemucs", "--out", out_dir, file_path]
        print("Running Demucs:", " ".join(cmd))
        subprocess.run(cmd, check=True)
    elif engine == 'uvr':
        # Placeholder for Ultimate Vocal Remover
        # You'd call uvr CLI or API here. For now, we fallback to demucs if uvr fails/unimplemented.
        print("UVR configured, but using Demucs as fallback for demonstration.")
        cmd = ["demucs", "--two-stems=vocals", "-n", "htdemucs", "--out", out_dir, file_path]
        subprocess.run(cmd, check=True)
    else:
        raise ValueError("Unsupported vocal remover engine")

    # Step 2: Transcribe vocals with words timestamps
    if os.path.exists(vocals_path):
        print("Extracting lyrics with Whisper...")
        model = whisper.load_model("base")  # using base for speed in development, change to large for prod

        # Using built-in whisper word timestamps if whisperx isn't strictly requested to replace it yet,
        # but whisperx usage would simply be replacing this whisper load with whisperx calls.
        result = model.transcribe(vocals_path, word_timestamps=True)

        # Save results to db
        song.lyrics_json = result

        # Link files to Django model fields (relative to MEDIA_ROOT)
        media_root = Path(settings.MEDIA_ROOT)

        # Make paths relative to MEDIA_ROOT to save in FileField
        rel_vocals = Path(vocals_path).relative_to(media_root)
        rel_inst = Path(instrumental_path).relative_to(media_root)

        song.vocal_audio.name = str(rel_vocals).replace('\\', '/')
        song.instrumental_audio.name = str(rel_inst).replace('\\', '/')
        song.save()
        print("Processing complete for:", song.title)
    else:
        raise FileNotFoundError(f"Vocals file not found at {vocals_path}")
