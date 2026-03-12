"""TTS voice generation endpoints."""

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from services.tts_service import tts_service
from services.phoneme_engine import phoneme_engine

router = APIRouter(tags=["speak"])

AUDIO_OUTPUT_DIR = Path(__file__).parent.parent / "audio" / "output"
AUDIO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class SpeakRequest(BaseModel):
    transliteration: str
    glyphs: list[str] = []
    voice: str = "deep_male"  # "deep_male" or "coptic"


@router.post("/speak")
async def speak(request: SpeakRequest):
    if not request.transliteration.strip():
        raise HTTPException(status_code=400, detail="No transliteration provided")

    # Convert transliteration to speakable text
    speakable = phoneme_engine.to_speakable(request.transliteration)

    # Generate audio
    filename = f"glyph_{uuid.uuid4().hex[:8]}.wav"
    output_path = AUDIO_OUTPUT_DIR / filename

    success = await tts_service.generate(speakable, str(output_path), voice=request.voice)

    if not success:
        raise HTTPException(status_code=500, detail="TTS generation failed")

    return {
        "audio_url": f"/audio/output/{filename}",
        "speakable_text": speakable,
        "transliteration": request.transliteration,
    }


@router.get("/speak/status")
async def speak_status():
    return {
        "model_loaded": tts_service.model_loaded,
        "model_loading": tts_service.model_loading,
    }
