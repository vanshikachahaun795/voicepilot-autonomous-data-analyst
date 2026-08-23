# core/voice.py

import os
import tempfile

from faster_whisper import WhisperModel


# =========================================================
# CONFIGURATION
# =========================================================

MODEL_SIZE = "tiny"

_model = None


# =========================================================
# LOAD MODEL
# =========================================================

def get_model():

    global _model

    if _model is not None:
        return _model

    try:

        _model = WhisperModel(
            MODEL_SIZE,
            device="cpu",
            compute_type="int8",
            cpu_threads=2,
            num_workers=1
        )

        return _model

    except Exception as e:

        _model = None

        raise RuntimeError(
            "Could not load Whisper model. "
            f"Details: {e}"
        )


# =========================================================
# TRANSCRIBE
# =========================================================

def transcribe_audio(audio_bytes):

    if not audio_bytes:
        return ""

    temp_path = None

    try:

        # -------------------------------------------------
        # SAVE AUDIO
        # -------------------------------------------------

        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".wav",
            delete=False
        ) as temp_file:

            temp_file.write(audio_bytes)

            temp_path = temp_file.name

        # -------------------------------------------------
        # LOAD MODEL
        # -------------------------------------------------

        model = get_model()

        # -------------------------------------------------
        # TRANSCRIBE
        # -------------------------------------------------

        segments, info = model.transcribe(
            temp_path,
            beam_size=1,
            vad_filter=True,
            condition_on_previous_text=False,
            language="en"
        )

        # -------------------------------------------------
        # COLLECT TEXT
        # -------------------------------------------------

        text_parts = []

        for segment in segments:

            text = segment.text.strip()

            if text:
                text_parts.append(text)

        return " ".join(
            text_parts
        ).strip()

    except Exception as e:

        raise RuntimeError(
            f"Speech-to-text failed: {e}"
        )

    finally:

        # -------------------------------------------------
        # DELETE AUDIO FILE
        # -------------------------------------------------

        if temp_path:

            try:

                if os.path.exists(temp_path):
                    os.remove(temp_path)

            except Exception:
                pass