"""Translation and meaning inference endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.translator import translator
from services.llm_service import llm_service
from services.phoneme_engine import phoneme_engine
from services.lost_words import lost_words_engine
from services.semitic_vocalization import semitic_engine

router = APIRouter(tags=["translate"])


class TranslateRequest(BaseModel):
    text: str


class AnalyzeRequest(BaseModel):
    glyphs: list[str]
    transliteration: str = ""


@router.post("/translate")
async def translate_text(request: TranslateRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="No text provided")

    result = await translator.english_to_hieroglyphs(request.text)
    return result


@router.post("/analyze")
async def analyze_glyphs(request: AnalyzeRequest):
    if not request.glyphs:
        raise HTTPException(status_code=400, detail="No glyphs provided")

    # Get phonetic analysis
    analysis = phoneme_engine.analyze_sequence(request.glyphs)

    # Get AI meaning inference
    meaning = await llm_service.infer_meaning(
        request.glyphs,
        request.transliteration or analysis.get("transliteration", ""),
    )

    # Check for lost word potential
    lost_word = lost_words_engine.analyze_combination(request.glyphs)
    near_matches = []
    if lost_word.get("root"):
        near_matches = lost_words_engine.find_near_matches(lost_word["root"])

    # Semitic vocalization
    translit = request.transliteration or analysis.get("transliteration", "")
    vocalization = semitic_engine.vocalize_phrase(translit) if translit else None

    return {
        **analysis,
        "ai_meaning": meaning,
        "lost_word_analysis": lost_word,
        "near_matches": near_matches,
        "vocalization": vocalization,
    }


class LostWordRequest(BaseModel):
    glyph_ids: list[str]


@router.post("/lost-words/analyze")
async def analyze_lost_word(request: LostWordRequest):
    """Analyze a glyph combination against 5,030 known Egyptian words."""
    if not request.glyph_ids:
        raise HTTPException(status_code=400, detail="No glyphs provided")

    analysis = lost_words_engine.analyze_combination(request.glyph_ids)
    near_matches = []
    if analysis.get("root"):
        near_matches = lost_words_engine.find_near_matches(analysis["root"])

    # Get pronunciation and vocalization
    if analysis.get("transliteration"):
        analysis["pronunciation"] = phoneme_engine.to_speakable(analysis["transliteration"])
        analysis["vocalization"] = semitic_engine.vocalize_phrase(analysis["transliteration"])

    return {
        **analysis,
        "near_matches": near_matches,
    }


@router.get("/lost-words/stats")
async def lost_word_stats():
    """Return corpus statistics for the lost words engine."""
    return lost_words_engine.get_stats()
