"""
generate_subtitles.py

🎥 Extract audio from a video
🤖 Transcribe & translate using Faster-Whisper (word-level timestamps)
📝 Generate .srt subtitle file

Requirements:
    - pip install faster-whisper ffmpeg-python
    - FFmpeg installed (brew install ffmpeg on macOS)
"""
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


import subprocess
from faster_whisper import WhisperModel
import os


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FILES_DIR = os.path.join(BASE_DIR, "files")

VIDEO_FILE = os.path.join(FILES_DIR, "input_video.mp4")
AUDIO_FILE = os.path.join(FILES_DIR, "temp_audio.mp3")
OUTPUT_SRT = os.path.join(FILES_DIR, "translated_subtitles.srt")
WHISPER_MODEL_SIZE = "medium"   # base, small, medium, large-v2, etc.
DEVICE = "cpu"                  # or "cuda" if you have GPU


# ================================
# UTILS
# ================================

def extract_audio(video_file: str, audio_file: str):
    """Extract audio from video using FFmpeg"""
    print(f"🔊 Extracting audio from {video_file}...")
    cmd = [
        "ffmpeg",
        "-i", video_file,
        "-vn",
        "-acodec", "mp3",
        "-y",
        audio_file
    ]
    subprocess.run(cmd, check=True)
    print(f"✅ Audio saved to {audio_file}")


def format_timestamp(seconds: float) -> str:
    """Format seconds to SRT timestamp"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{hrs:02}:{mins:02}:{secs:02},{ms:03}"


def write_srt(segments, output_file: str):
    """Write segments to SRT subtitle file"""
    with open(output_file, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments):
            start = segment.start
            end = segment.end
            text = segment.text.strip().replace("-->", "->")

            f.write(f"{i+1}\n")
            f.write(f"{format_timestamp(start)} --> {format_timestamp(end)}\n")
            f.write(f"{text}\n\n")

    print(f"✅ Subtitles saved to {output_file}")


def transcribe_and_translate(audio_file: str):
    """Run Faster-Whisper with translation"""
    print(f"🤖 Loading Faster-Whisper model: {WHISPER_MODEL_SIZE}...")
    model = WhisperModel(
        WHISPER_MODEL_SIZE,
        device=DEVICE,
        compute_type="int8" if DEVICE == "cpu" else "float16"
    )

    print(f"🎙️ Transcribing & translating {audio_file}...")
    segments, info = model.transcribe(
        audio_file,
        beam_size=5,
        task="translate",
        language="en",  # ✅ Use actual language code
        word_timestamps=True,
        vad_filter=True
    )
    print(f"Detected language: {info.language}")
    return segments


# ================================
# MAIN
# ================================

def main():
    extract_audio(VIDEO_FILE, AUDIO_FILE)
    segments = transcribe_and_translate(AUDIO_FILE)
    write_srt(segments, OUTPUT_SRT)
    print("🎉 Done! Attach your .srt to the video.")


if __name__ == "__main__":
    main()
