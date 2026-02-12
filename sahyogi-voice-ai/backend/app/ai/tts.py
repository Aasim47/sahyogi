from gtts import gTTS
from pathlib import Path
import uuid


def generate_audio(text: str, language: str) -> str:

    # gTTS language mapping
    LANGUAGE_MAP = {
        "en": "en",
        "hi": "hi",
        "or": "hi"  # fallback to Hindi voice for Odia
    }

    tts_lang = LANGUAGE_MAP.get(language, "en")

    audio_folder = Path("audio")
    audio_folder.mkdir(exist_ok=True)

    filename = f"{uuid.uuid4()}.mp3"
    file_path = audio_folder / filename

    tts = gTTS(text=text, lang=tts_lang)
    tts.save(str(file_path))

    return str(file_path)
