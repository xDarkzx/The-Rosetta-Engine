"""English to hieroglyph translation service."""

import json
from pathlib import Path

from services.llm_service import llm_service

DATA_DIR = Path(__file__).parent.parent / "data"

# Common English-to-Egyptian word mappings
WORD_MAP = {
    "life": {"transliteration": "anx", "glyph_ids": ["S34"]},
    "live": {"transliteration": "anx", "glyph_ids": ["S34"]},
    "god": {"transliteration": "nTr", "glyph_ids": ["R8"]},
    "divine": {"transliteration": "nTr", "glyph_ids": ["R8"]},
    "good": {"transliteration": "nfr", "glyph_ids": ["F35"]},
    "beautiful": {"transliteration": "nfr", "glyph_ids": ["F35"]},
    "peace": {"transliteration": "Htp", "glyph_ids": ["R4"]},
    "offering": {"transliteration": "Htp", "glyph_ids": ["R4"]},
    "truth": {"transliteration": "mAat", "glyph_ids": ["Aa11", "H6"]},
    "order": {"transliteration": "mAat", "glyph_ids": ["Aa11"]},
    "sun": {"transliteration": "ra", "glyph_ids": ["N5"]},
    "ra": {"transliteration": "ra", "glyph_ids": ["N5", "C1"]},
    "lord": {"transliteration": "nb", "glyph_ids": ["V30"]},
    "all": {"transliteration": "nb", "glyph_ids": ["V30"]},
    "house": {"transliteration": "pr", "glyph_ids": ["O1"]},
    "love": {"transliteration": "mr", "glyph_ids": ["U6"]},
    "power": {"transliteration": "wAs", "glyph_ids": ["S42"]},
    "stability": {"transliteration": "Dd", "glyph_ids": ["R11"]},
    "endure": {"transliteration": "Dd", "glyph_ids": ["R11"]},
    "become": {"transliteration": "xpr", "glyph_ids": ["L1"]},
    "scarab": {"transliteration": "xpr", "glyph_ids": ["L1"]},
    "eye": {"transliteration": "ir", "glyph_ids": ["D4"]},
    "protection": {"transliteration": "wDAt", "glyph_ids": ["D10"]},
    "soul": {"transliteration": "bA", "glyph_ids": ["G29"]},
    "spirit": {"transliteration": "kA", "glyph_ids": ["D28"]},
    "land": {"transliteration": "tA", "glyph_ids": ["N16"]},
    "earth": {"transliteration": "tA", "glyph_ids": ["N16"]},
    "water": {"transliteration": "nw", "glyph_ids": ["N35", "W24"]},
    "king": {"transliteration": "nsw", "glyph_ids": ["M23", "N35", "G43"]},
    "man": {"transliteration": "s", "glyph_ids": ["A1"]},
    "woman": {"transliteration": "st", "glyph_ids": ["B1"]},
    "hear": {"transliteration": "sDm", "glyph_ids": ["F21"]},
    "listen": {"transliteration": "sDm", "glyph_ids": ["F21"]},
    "give": {"transliteration": "di", "glyph_ids": ["X8"]},
    "year": {"transliteration": "rnp", "glyph_ids": ["M4"]},
    "star": {"transliteration": "sbA", "glyph_ids": ["N14"]},
    "book": {"transliteration": "mDAt", "glyph_ids": ["Y1"]},
    "write": {"transliteration": "mDAt", "glyph_ids": ["Y1"]},
    "strong": {"transliteration": "wsr", "glyph_ids": ["F12"]},
    "powerful": {"transliteration": "wsr", "glyph_ids": ["F12"]},
    "green": {"transliteration": "wAD", "glyph_ids": ["M13"]},
    "moon": {"transliteration": "iAH", "glyph_ids": ["N11"]},
    "road": {"transliteration": "wAt", "glyph_ids": ["N31"]},
    "path": {"transliteration": "wAt", "glyph_ids": ["N31"]},
    "heart": {"transliteration": "ib", "glyph_ids": ["F34"]},
    "horus": {"transliteration": "Hr", "glyph_ids": ["G5"]},
    "isis": {"transliteration": "Ast", "glyph_ids": ["C11"]},
    "anubis": {"transliteration": "inpw", "glyph_ids": ["C6"]},
    "thoth": {"transliteration": "DHwty", "glyph_ids": ["C3"]},
    "amun": {"transliteration": "imn", "glyph_ids": ["C2"]},
    "hathor": {"transliteration": "Hwt-Hr", "glyph_ids": ["C10"]},
    "seth": {"transliteration": "stx", "glyph_ids": ["C7"]},
}


class Translator:
    def __init__(self):
        self._glyphs: list[dict] | None = None

    @property
    def glyphs(self) -> list[dict]:
        if self._glyphs is None:
            with open(DATA_DIR / "gardiner_signs.json", "r", encoding="utf-8") as f:
                self._glyphs = json.load(f)
        return self._glyphs

    def _get_glyph(self, glyph_id: str) -> dict | None:
        for g in self.glyphs:
            if g["id"] == glyph_id:
                return g
        return None

    async def english_to_hieroglyphs(self, text: str) -> dict:
        words = text.lower().strip().split()
        result_glyphs = []
        result_transliteration = []
        unmatched = []

        for word in words:
            word = word.strip(".,!?;:'\"")
            if word in WORD_MAP:
                entry = WORD_MAP[word]
                result_transliteration.append(entry["transliteration"])
                for gid in entry["glyph_ids"]:
                    glyph = self._get_glyph(gid)
                    if glyph:
                        result_glyphs.append(glyph)
            else:
                unmatched.append(word)

        # Try LLM for unmatched words
        ai_translation = None
        if unmatched:
            ai_result = await llm_service.translate_english(" ".join(unmatched))
            if ai_result:
                ai_translation = ai_result

        return {
            "input": text,
            "glyphs": result_glyphs,
            "transliteration": "-".join(result_transliteration),
            "unmatched_words": unmatched,
            "ai_translation": ai_translation,
            "match_count": len(result_glyphs),
            "total_words": len(words),
        }


translator = Translator()
