"""Hieroglyph data endpoints."""

import json
import random
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Query

router = APIRouter(tags=["glyphs"])

DATA_DIR = Path(__file__).parent.parent / "data"

_glyphs_cache: list[dict] | None = None
_words_cache: list[dict] | None = None


def _load_glyphs() -> list[dict]:
    global _glyphs_cache
    if _glyphs_cache is None:
        with open(DATA_DIR / "gardiner_signs.json", "r", encoding="utf-8") as f:
            _glyphs_cache = json.load(f)
    return _glyphs_cache


def _load_words() -> list[dict]:
    global _words_cache
    if _words_cache is None:
        with open(DATA_DIR / "egyptian_words.json", "r", encoding="utf-8") as f:
            _words_cache = json.load(f)
    return _words_cache


def _resolve_glyphs(glyph_ids: list[str]) -> list[dict]:
    """Resolve glyph IDs to full glyph objects."""
    all_glyphs = _load_glyphs()
    index = {g["id"]: g for g in all_glyphs}
    return [index[gid] for gid in glyph_ids if gid in index]


@router.get("/glyphs")
async def get_glyphs(
    category: Optional[str] = Query(None, description="Filter by category"),
    type: Optional[str] = Query(None, description="Filter by type (uniliteral, biliteral, triliteral, determinative, ideogram)"),
    search: Optional[str] = Query(None, description="Search in description/meaning"),
):
    glyphs = _load_glyphs()

    if category:
        glyphs = [g for g in glyphs if g["category"] == category]
    if type:
        glyphs = [g for g in glyphs if g["type"] == type]
    if search:
        q = search.lower()
        glyphs = [
            g for g in glyphs
            if q in (g.get("description") or "").lower()
            or q in (g.get("meaning") or "").lower()
            or q in (g.get("transliteration") or "").lower()
            or q in (g.get("gardiner") or "").lower()
        ]

    return {"glyphs": glyphs, "total": len(glyphs)}


@router.get("/glyphs/{glyph_id}")
async def get_glyph(glyph_id: str):
    glyphs = _load_glyphs()
    for g in glyphs:
        if g["id"] == glyph_id:
            return g
    return {"error": "Glyph not found"}, 404


@router.get("/glyphs/categories/list")
async def get_categories():
    glyphs = _load_glyphs()
    categories = sorted(set(g["category"] for g in glyphs))
    return {"categories": categories}


@router.get("/words")
async def get_words(
    category: Optional[str] = Query(None, description="Filter by category (gods, concepts, phrases, titles, names, etc.)"),
):
    words = _load_words()
    if category:
        words = [w for w in words if w["category"] == category]
    # Resolve glyph objects for each word
    for w in words:
        w["glyphs"] = _resolve_glyphs(w["glyph_ids"])
    return {"words": words, "total": len(words)}


@router.get("/words/categories")
async def get_word_categories():
    words = _load_words()
    categories = sorted(set(w["category"] for w in words))
    return {"categories": categories}


@router.get("/words/random")
async def get_random_word(
    category: Optional[str] = Query(None),
    count: int = Query(1, ge=1, le=10),
):
    global _recent_word_ids
    words = _load_words()
    if category:
        words = [w for w in words if w["category"] == category]
    if not words:
        return {"words": []}

    # Prefer words not recently shown
    fresh = [w for w in words if w["id"] not in _recent_word_ids]
    if len(fresh) < count:
        _recent_word_ids.clear()
        fresh = words

    picked = random.sample(fresh, min(count, len(fresh)))
    for w in picked:
        _recent_word_ids.append(w["id"])
        w["glyphs"] = _resolve_glyphs(w["glyph_ids"])
        w["pronunciation"] = _live_pronunciation(w["transliteration"])

    # Trim dedup buffer
    if len(_recent_word_ids) > _DEDUP_WORD_SIZE:
        _recent_word_ids = _recent_word_ids[-_DEDUP_WORD_SIZE:]

    return {"words": picked}


# ── Sentence templates for random sentence generation ──
_SENTENCE_TEMPLATES = [
    # === Offering formulae ===
    {"template": ["Htp", "di", "nsw"], "english": "An offering which the king gives", "category": "offering"},
    {"template": ["Htp", "di", "nTr"], "english": "An offering which the god gives", "category": "offering"},
    {"template": ["Htp", "di", "nsw", "n", "kA"], "english": "An offering which the king gives for the spirit", "category": "offering"},
    {"template": ["di", "Htp", "n", "kA"], "english": "Give peace to the spirit", "category": "offering"},
    {"template": ["Htp", "di", "nsw", "ra"], "english": "An offering which the king gives to Ra", "category": "offering"},
    {"template": ["Htp", "di", "imn", "ra"], "english": "An offering which Amun-Ra gives", "category": "offering"},
    {"template": ["di", "anx", "Dd", "wAs"], "english": "Given life, stability, and power", "category": "blessing"},
    {"template": ["di", "anx", "wDA", "snb"], "english": "Given life, prosperity, and health", "category": "blessing"},
    {"template": ["di", "anx", "mi", "ra"], "english": "Given life, like Ra", "category": "blessing"},
    {"template": ["di", "anx", "Dt"], "english": "Given life eternally", "category": "blessing"},
    # === Praise & prayer ===
    {"template": ["dwA", "nTr", "nfr"], "english": "Praise the good god", "category": "praise"},
    {"template": ["dwA", "ra", "m", "Htp"], "english": "Praise Ra in peace", "category": "praise"},
    {"template": ["dwA", "imn", "m", "pr"], "english": "Praise Amun in the temple", "category": "praise"},
    {"template": ["dwA", "nTr", "m", "Axt"], "english": "Praise the god in the horizon", "category": "praise"},
    {"template": ["sDm", "nTr", "n", "kA"], "english": "The god hears the spirit", "category": "prayer"},
    {"template": ["sDm", "imn", "n", "mr"], "english": "Amun hears the beloved", "category": "prayer"},
    {"template": ["rdi", "nTr", "anx"], "english": "May the god grant life", "category": "prayer"},
    {"template": ["rdi", "ra", "Htp"], "english": "May Ra grant peace", "category": "prayer"},
    {"template": ["ii", "n", "nTr", "m", "Htp"], "english": "Come to the god in peace", "category": "prayer"},
    {"template": ["Ssp", "anx", "n", "ra"], "english": "Receive life from Ra", "category": "prayer"},
    # === Moral maxims ===
    {"template": ["ir", "mAat", "n", "nb"], "english": "Do truth for the lord", "category": "moral"},
    {"template": ["ir", "nfr", "m", "tA"], "english": "Make beauty in the land", "category": "moral"},
    {"template": ["ir", "mAat", "bw", "nfr"], "english": "Do truth, and goodness follows", "category": "moral"},
    {"template": ["mr", "mAat", "msD", "isft"], "english": "Love truth, hate falsehood", "category": "moral"},
    {"template": ["sDm", "mdw", "n", "nTr"], "english": "Hear the words of the god", "category": "moral"},
    {"template": ["wAH", "ib", "m", "mAat"], "english": "Be patient in truth", "category": "moral"},
    {"template": ["ir", "nfr", "n", "rmT"], "english": "Do good for the people", "category": "moral"},
    {"template": ["xpr", "nfr", "m", "mAat"], "english": "Goodness comes through truth", "category": "moral"},
    # === Titles & epithets ===
    {"template": ["nTr", "nfr", "nb", "tA"], "english": "The good god, lord of the land", "category": "title"},
    {"template": ["nb", "anx", "Dd", "wAs"], "english": "Lord of life, stability, and power", "category": "title"},
    {"template": ["nb", "mAat", "ra", "di", "anx"], "english": "Lord of truth is Ra, given life", "category": "title"},
    {"template": ["nsw", "bit", "nb", "tA"], "english": "King of Upper and Lower Egypt, lord of the land", "category": "title"},
    {"template": ["sA", "ra", "n", "Xt"], "english": "Son of Ra, of his body", "category": "title"},
    {"template": ["Hm", "nTr", "n", "imn"], "english": "Servant of the god Amun", "category": "title"},
    {"template": ["wr", "n", "pr", "nTr"], "english": "Great one of the temple", "category": "title"},
    {"template": ["kA", "nfr", "n", "ra"], "english": "The beautiful spirit of Ra", "category": "epithet"},
    {"template": ["bA", "n", "nTr"], "english": "Soul of the god", "category": "epithet"},
    {"template": ["mr", "n", "ra"], "english": "Beloved of Ra", "category": "epithet"},
    {"template": ["mr", "n", "imn"], "english": "Beloved of Amun", "category": "epithet"},
    {"template": ["nfr", "Hr", "n", "nb"], "english": "Beautiful of face for the lord", "category": "epithet"},
    {"template": ["wsr", "kA", "n", "ra"], "english": "Powerful is the spirit of Ra", "category": "epithet"},
    {"template": ["aA", "n", "kA"], "english": "Great of spirit", "category": "epithet"},
    {"template": ["Sps", "n", "nTr"], "english": "Noble of the god", "category": "epithet"},
    {"template": ["nxt", "m", "mAat"], "english": "Strong in truth", "category": "epithet"},
    # === Spells & incantations (Book of the Dead / Coffin Texts) ===
    {"template": ["pr", "m", "hrw"], "english": "Going forth by day", "category": "spell"},
    {"template": ["wn", "sbA", "n", "pt"], "english": "Open the gates of heaven", "category": "spell"},
    {"template": ["ii", "n", "Axt"], "english": "Come to the horizon", "category": "spell"},
    {"template": ["Dd", "mdw", "in", "wsir"], "english": "Words spoken by Osiris", "category": "spell"},
    {"template": ["sxm", "m", "xt", "nbt"], "english": "Having power over all things", "category": "spell"},
    {"template": ["wHm", "anx", "m", "nHH"], "english": "Repeating life for eternity", "category": "spell"},
    {"template": ["Ts", "Tw", "wsir"], "english": "Raise yourself, Osiris", "category": "spell"},
    {"template": ["pr", "bA", "m", "pt"], "english": "The soul goes forth to the sky", "category": "spell"},
    {"template": ["ir", "Ax", "m", "Xrt", "nTr"], "english": "Become a spirit in the necropolis", "category": "spell"},
    {"template": ["aq", "m", "dwAt"], "english": "Enter the underworld", "category": "spell"},
    {"template": ["xpr", "m", "nTr"], "english": "Transform into a god", "category": "spell"},
    {"template": ["sAx", "wsir", "m", "Xrt"], "english": "Make Osiris a blessed spirit in the beyond", "category": "spell"},
    {"template": ["wD", "mdw", "n", "nTr"], "english": "Command the words of the god", "category": "spell"},
    {"template": ["mk", "Tw", "m", "anx"], "english": "Protect yourself with life", "category": "spell"},
    # === Curses & protection ===
    {"template": ["xsf", "sbA", "n", "ra"], "english": "Drive back the enemy of Ra", "category": "curse"},
    {"template": ["dr", "isft", "m", "tA"], "english": "Expel evil from the land", "category": "curse"},
    {"template": ["sHr", "xft", "n", "wsir"], "english": "Repel the foe of Osiris", "category": "curse"},
    {"template": ["Hw", "xft", "n", "nTr"], "english": "Strike down the enemy of the god", "category": "curse"},
    {"template": ["mk", "tA", "m", "HkA"], "english": "Protect the land with magic", "category": "curse"},
    {"template": ["wDi", "ra", "m", "nxt"], "english": "Ra commands with strength", "category": "curse"},
    # === Poetic / love poetry ===
    {"template": ["sbA", "n", "tA"], "english": "Star of the land", "category": "poetic"},
    {"template": ["pr", "anx", "n", "nTr"], "english": "House of life of the god", "category": "poetic"},
    {"template": ["nfr", "hrw", "n", "mr"], "english": "Beautiful is the day for the beloved", "category": "poetic"},
    {"template": ["mr", "ib", "n", "st"], "english": "The heart loves her", "category": "poetic"},
    {"template": ["nDm", "ib", "m", "mr"], "english": "The heart is sweet with love", "category": "poetic"},
    {"template": ["sSm", "ib", "n", "nfr"], "english": "The heart leads to beauty", "category": "poetic"},
    {"template": ["wbn", "ra", "m", "nfr"], "english": "Ra rises in beauty", "category": "poetic"},
    {"template": ["iw", "mw", "m", "Htp"], "english": "The waters are at peace", "category": "poetic"},
    {"template": ["HD", "tA", "m", "ra"], "english": "The land brightens with Ra", "category": "poetic"},
    # === Royal decrees ===
    {"template": ["wD", "nsw", "n", "tA"], "english": "The king decrees for the land", "category": "decree"},
    {"template": ["ir", "nsw", "mnw", "n", "nTr"], "english": "The king makes monuments for the god", "category": "decree"},
    {"template": ["smn", "hp", "m", "tA"], "english": "Establish law in the land", "category": "decree"},
    {"template": ["di", "nsw", "Htp", "n", "rmT"], "english": "The king gives peace to the people", "category": "decree"},
    {"template": ["wD", "Hm", "n", "nsw"], "english": "The majesty of the king commands", "category": "decree"},
    # === Medical / scientific texts ===
    {"template": ["pXr", "n", "snb"], "english": "Remedy for healing", "category": "medical"},
    {"template": ["ir", "sSr", "n", "wHdw"], "english": "Apply a bandage for the wound", "category": "medical"},
    {"template": ["rdi", "m", "snb"], "english": "It shall be given in health", "category": "medical"},
    {"template": ["wDA", "m", "nfr"], "english": "Be well in goodness", "category": "medical"},
    # === Astronomical / cosmological ===
    {"template": ["wbn", "ra", "m", "Axt"], "english": "Ra rises in the horizon", "category": "astronomical"},
    {"template": ["sbA", "n", "pt", "Htp"], "english": "The stars of heaven are at peace", "category": "astronomical"},
    {"template": ["xpr", "ra", "m", "dwAt"], "english": "Ra transforms in the underworld", "category": "astronomical"},
    {"template": ["pr", "ra", "m", "pt"], "english": "Ra goes forth into the sky", "category": "astronomical"},
    {"template": ["grH", "m", "dwAt"], "english": "Night in the underworld", "category": "astronomical"},
    {"template": ["iAH", "wbn", "m", "pt"], "english": "The moon rises in the sky", "category": "astronomical"},
    # === Proverbs / wisdom ===
    {"template": ["rx", "nTr", "ib", "n", "rmT"], "english": "The god knows the heart of the people", "category": "proverb"},
    {"template": ["nfr", "mdw", "m", "mAat"], "english": "Good speech is in truth", "category": "proverb"},
    {"template": ["sDm", "mdw", "rx", "mAat"], "english": "Hear the words, know the truth", "category": "proverb"},
    {"template": ["wAH", "ib", "pw", "nfr"], "english": "Patience is good", "category": "proverb"},
    {"template": ["n", "sp", "Ax", "m", "grg"], "english": "Nothing is gained by falsehood", "category": "proverb"},
    {"template": ["rx", "sw", "rx", "nTr"], "english": "Know yourself, know the god", "category": "proverb"},
    # === Names / famous inscriptions ===
    {"template": ["ra", "ms", "sw", "mr", "imn"], "english": "Ramesses, beloved of Amun", "category": "name"},
    {"template": ["mn", "xpr", "ra"], "english": "Menkheperra (Thutmose III)", "category": "name"},
    {"template": ["nb", "mAat", "ra"], "english": "Nebmaatre (Amenhotep III)", "category": "name"},
    {"template": ["wsr", "mAat", "ra", "stp", "n", "ra"], "english": "Usermaatre Setepenre (Ramesses II)", "category": "name"},
    {"template": ["imn", "Htp", "Hqa", "wAst"], "english": "Amenhotep, ruler of Thebes", "category": "name"},
    {"template": ["DHwty", "ms"], "english": "Thutmose — born of Thoth", "category": "name"},
]

# ── Dedup tracking for random endpoints ──
_recent_word_ids: list[str] = []
_recent_sentence_indices: list[int] = []
_DEDUP_WORD_SIZE = 30
_DEDUP_SENTENCE_SIZE = 40


def _live_pronunciation(transliteration: str) -> str:
    """Get pronunciation using the phoneme engine."""
    from services.phoneme_engine import phoneme_engine
    return phoneme_engine.to_speakable(transliteration)


@router.get("/words/sentence")
async def get_random_sentence():
    """Generate a random Egyptian sentence from templates."""
    global _recent_sentence_indices

    # Pick a template not recently shown
    all_indices = list(range(len(_SENTENCE_TEMPLATES)))
    fresh_indices = [i for i in all_indices if i not in _recent_sentence_indices]
    if not fresh_indices:
        _recent_sentence_indices.clear()
        fresh_indices = all_indices

    idx = random.choice(fresh_indices)
    _recent_sentence_indices.append(idx)
    if len(_recent_sentence_indices) > _DEDUP_SENTENCE_SIZE:
        _recent_sentence_indices = _recent_sentence_indices[-_DEDUP_SENTENCE_SIZE:]

    template = _SENTENCE_TEMPLATES[idx]

    from services.phoneme_engine import phoneme_engine

    # Build transliteration
    translit = "-".join(template["template"])
    pronunciation = phoneme_engine.to_speakable(translit)

    # Resolve glyphs for each word in the template
    all_glyphs = _load_glyphs()
    glyph_index = {g["transliteration"]: g for g in all_glyphs if g.get("transliteration")}

    # Also check known word mappings for multi-glyph words
    from services.translator import WORD_MAP
    reverse_map = {}
    for eng, entry in WORD_MAP.items():
        reverse_map[entry["transliteration"]] = entry["glyph_ids"]

    sentence_glyphs = []
    for word in template["template"]:
        if word in reverse_map:
            for gid in reverse_map[word]:
                resolved = _resolve_glyphs([gid])
                sentence_glyphs.extend(resolved)
        elif word in glyph_index:
            sentence_glyphs.append(glyph_index[word])
        else:
            # Try to find glyphs that match this transliteration
            for g in all_glyphs:
                if g.get("transliteration") == word:
                    sentence_glyphs.append(g)
                    break

    return {
        "english": template["english"],
        "transliteration": translit,
        "pronunciation": pronunciation,
        "category": template["category"],
        "glyphs": sentence_glyphs,
        "glyph_ids": [g["id"] for g in sentence_glyphs],
    }
