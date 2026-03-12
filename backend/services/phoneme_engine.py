"""Hieroglyph to phonetic conversion engine.

Produces flowing, Coptic-influenced pronunciation for TTS.
Ancient Egyptian had no written vowels — we reconstruct them using:
  - Coptic (the last stage of Egyptian, written with vowels)
  - Akkadian cuneiform transcriptions of Egyptian names
  - Conventional Egyptological pronunciation
"""

import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

# ── Consonant to TTS-friendly phoneme mapping ──
# These produce sounds that English TTS can handle while sounding
# closer to reconstructed Egyptian than raw transliteration letters
CONSONANT_PHONEMES = {
    "A": "aa",     # glottal stop → open 'ah' sound
    "i": "ee",     # reed → long 'ee'
    "y": "y",      # double reed
    "a": "ah",     # ayin → throaty 'ah'
    "w": "oo",     # quail chick → 'w'/'oo'
    "b": "b",
    "p": "p",
    "f": "f",
    "m": "m",
    "n": "n",
    "r": "r",
    "h": "h",
    "H": "hh",     # emphatic h (Coptic ϩ)
    "x": "kh",     # voiceless velar fricative
    "X": "kh",     # voiceless uvular
    "z": "z",
    "s": "s",
    "S": "sh",     # shin
    "q": "q",      # emphatic k
    "k": "k",
    "g": "g",
    "t": "t",
    "T": "ch",     # voiceless postalveolar
    "d": "d",
    "D": "j",      # voiced postalveolar
}

# ── Known word pronunciations ──
# Full multi-glyph sequences and single words mapped to flowing pronunciation.
# Format: transliteration (hyphens removed) → pronunciation string
# These are based on Coptic reflexes and conventional Egyptological reconstruction.
KNOWN_PRONUNCIATIONS = {
    # Single words
    "ra": "raa",
    "nfr": "neh-fair",
    "anx": "ahnkh",
    "nTr": "net-chair",
    "Htp": "hoh-tep",
    "mAat": "mah-aht",
    "xpr": "kheh-pair",
    "Dd": "jed",
    "wAs": "wahs",
    "nb": "neb",
    "pr": "pair",
    "kA": "kah",
    "bA": "bah",
    "tA": "tah",
    "sDm": "seh-jem",
    "wsr": "weh-sair",
    "mr": "mair",
    "ms": "mess",
    "di": "dee",
    "mn": "men",
    "ir": "eer",
    "wDAt": "oo-jaht",
    "ib": "eeb",
    "st": "set",
    "tp": "tep",
    "wAD": "wahj",
    "HD": "hej",
    "qd": "qed",
    "sp": "sep",
    "sn": "sen",
    "sw": "soo",
    "rd": "red",
    "pd": "ped",
    "xt": "khet",
    "xA": "khah",
    "sbA": "seh-bah",
    "rnp": "ren-ep",
    "iwn": "ee-wen",
    "wAt": "waht",
    "spAt": "seh-paht",
    "fnD": "feh-nej",
    "xrw": "kheh-roo",
    "xnm": "kheh-nem",
    "qbH": "qeh-beh",
    "mDAt": "meh-jaht",
    "wsxt": "weh-seh-khet",
    "mnxt": "men-eh-khet",
    "xAst": "khahs-et",
    "HAt": "haht",
    "snb": "seh-neb",
    "Hm": "hem",
    "nsw": "neh-soo",
    "Ast": "ah-set",
    "inpw": "een-poo",
    "DHwty": "jeh-hoo-tee",
    "imn": "ah-moon",
    "stx": "seh-tekh",
    "iAH": "ee-ahh",
    "wy": "wee",
    "n": "en",
    "m": "em",
    "ii": "ee",
    "t": "et",
    "f": "ef",
    "tAwy": "tah-wee",

    # Multi-word phrases (hyphenated in transliteration)
    "anxwDAsnb": "ahnkh oo-jah seh-neb",
    "Htpdinsw": "hoh-tep dee neh-soo",
    "nbtAwy": "neb tah-wee",
    "sAra": "sah raa",
    "praA": "pair ah",
    "nfrnfrnfr": "neh-fair neh-fair neh-fair",
    "dwAnTr": "doo-ah net-chair",
    "anxDdwAs": "ahnkh jed wahs",
    "nTrnfr": "net-chair neh-fair",
    "nbpt": "neb pet",
    "dianx": "dee ahnkh",
    "irmAat": "eer mah-aht",
    "nfrHr": "neh-fair hor",
    "mrnNTr": "mair en net-chair",
    "wnHr": "wen hor",
    "HmnTr": "hem net-chair",
    "mnnfr": "men neh-fair",
    "iimHtp": "ee em hoh-tep",
    "twtanximn": "toot ahnkh ah-moon",
    "ramssw": "raa mess soo",
    "pranx": "pair ahnkh",
    "sbAtAt": "seh-bah taht",
    "sbAtA": "seh-bah tah",
    "imyir": "ee-mee eer",

    # Partial constructs
    "nfrtiiti": "nef-air-et ee-tee",
    "HwtHr": "hoot hor",
    "qlwpAdrA": "kleh-oh-pah-drah",
}


class PhonemeEngine:
    def __init__(self):
        self._phoneme_map: dict | None = None
        self._glyphs: list[dict] | None = None

    @property
    def phoneme_map(self) -> dict:
        if self._phoneme_map is None:
            with open(DATA_DIR / "phoneme_map.json", "r", encoding="utf-8") as f:
                self._phoneme_map = json.load(f)
        return self._phoneme_map

    @property
    def glyphs(self) -> list[dict]:
        if self._glyphs is None:
            with open(DATA_DIR / "gardiner_signs.json", "r", encoding="utf-8") as f:
                self._glyphs = json.load(f)
        return self._glyphs

    def get_glyph_by_id(self, glyph_id: str) -> dict | None:
        for g in self.glyphs:
            if g["id"] == glyph_id:
                return g
        return None

    def transliterate_sequence(self, glyph_ids: list[str]) -> str:
        parts = []
        for gid in glyph_ids:
            glyph = self.get_glyph_by_id(gid)
            if glyph and glyph.get("transliteration"):
                parts.append(glyph["transliteration"])
        return "-".join(parts)

    def to_speakable(self, transliteration: str) -> str:
        """Convert transliteration string to flowing, Coptic-influenced TTS text.

        The goal: produce something like natural connected speech, not a list of
        isolated syllables. We try progressively:
          1. Full-sequence match (whole phrase)
          2. Greedy longest-match of known sub-sequences
          3. Vowel-inserted consonant rendering for unknowns
        """
        # Normalise: dots are morpheme boundaries (treat like hyphens)
        normalised = transliteration.replace(" ", "-").replace(".", "-")
        segments = [s.strip() for s in normalised.split("-") if s.strip()]
        if not segments:
            return ""

        # 1) Try the whole thing concatenated
        full = "".join(segments)
        if full in KNOWN_PRONUNCIATIONS:
            return KNOWN_PRONUNCIATIONS[full]

        # 2) Greedy forward matching — try joining adjacent segments
        #    to catch multi-word phrases like "anx-Dd-wAs" → "anxDdwAs"
        result_parts = []
        i = 0
        while i < len(segments):
            best_match = None
            best_len = 0
            # Try joining 4, 3, 2, 1 segments from position i
            for window in range(min(4, len(segments) - i), 0, -1):
                joined = "".join(segments[i:i + window])
                if joined in KNOWN_PRONUNCIATIONS:
                    best_match = KNOWN_PRONUNCIATIONS[joined]
                    best_len = window
                    break

            if best_match:
                result_parts.append(best_match)
                i += best_len
            else:
                # Single segment — try known, then synthesise
                seg = segments[i]
                if seg in KNOWN_PRONUNCIATIONS:
                    result_parts.append(KNOWN_PRONUNCIATIONS[seg])
                else:
                    result_parts.append(self._synthesise_pronunciation(seg))
                i += 1

        # 3) Join with brief pauses (commas for TTS) between word groups,
        #    but smooth connection within groups
        return self._flow_join(result_parts)

    def _synthesise_pronunciation(self, translit: str) -> str:
        """Synthesise pronunciation for an unknown transliteration segment.

        Uses Coptic-style vowel insertion rules:
          - Insert 'eh' between consonant clusters
          - Word-final single consonant gets 'eh' or 'ah' suffix
          - Semi-vowels (A, i, w) treated as vowel-like
        """
        if not translit:
            return ""

        # Parse transliteration into phoneme tokens
        # Egyptian transliteration uses uppercase for emphatics: H, S, T, D, X
        tokens = self._tokenise_translit(translit)

        if not tokens:
            return translit

        result = []
        for idx, tok in enumerate(tokens):
            phoneme = CONSONANT_PHONEMES.get(tok, tok)
            result.append(phoneme)

            # Insert vowel between consecutive consonant-like tokens
            if idx < len(tokens) - 1:
                next_tok = tokens[idx + 1]
                curr_is_vowelish = tok in ("A", "i", "w", "y")
                next_is_vowelish = next_tok in ("A", "i", "w", "y")

                if not curr_is_vowelish and not next_is_vowelish:
                    result.append("eh")

        # If ends with a bare consonant, add a light vowel
        last_tok = tokens[-1]
        if last_tok not in ("A", "i", "w", "y") and len(tokens) > 1:
            # Don't double-add if we already have a vowelish ending
            if not result[-1].endswith(("ah", "eh", "ee", "oo")):
                result.append("")  # no extra vowel, let TTS handle it

        # Join and clean up
        text = "".join(result)
        # Insert hyphens between syllables for TTS pacing
        text = self._syllabify(text)
        return text

    def _tokenise_translit(self, translit: str) -> list[str]:
        """Split transliteration into individual phoneme tokens.

        Handles multi-char transliteration like 'Aa' carefully.
        Egyptian transliteration chars: A i y a w b p f m n r h H x X z s S q k g t T d D
        """
        tokens = []
        i = 0
        while i < len(translit):
            ch = translit[i]
            # Check for known single-char transliteration symbols
            if ch in CONSONANT_PHONEMES:
                tokens.append(ch)
                i += 1
            elif ch == '.' or ch == ':':
                # Skip punctuation in transliteration
                i += 1
            else:
                # Unknown char — pass through
                tokens.append(ch)
                i += 1
        return tokens

    def _syllabify(self, text: str) -> str:
        """Add hyphens between syllable-like chunks for TTS pacing."""
        # Already hyphenated from known pronunciations
        if "-" in text:
            return text
        # For synthesised text, break every 3-4 chars roughly
        # But respect existing vowel clusters
        return text

    def _flow_join(self, parts: list[str]) -> str:
        """Join pronunciation parts into flowing connected speech.

        Uses comma pauses between distinct words but smooth
        connection within compound words.
        """
        if not parts:
            return ""
        if len(parts) == 1:
            return parts[0]

        # For short sequences (2-3 parts), join smoothly
        if len(parts) <= 3:
            return " ".join(parts)

        # For longer sequences, add slight TTS pauses every 2-3 words
        result = []
        for i, part in enumerate(parts):
            result.append(part)
            if i < len(parts) - 1:
                # Add comma pause every 3 words for natural rhythm
                if (i + 1) % 3 == 0:
                    result.append(",")
        return " ".join(result)

    def analyze_sequence(self, glyph_ids: list[str]) -> dict:
        """Full analysis of a glyph sequence."""
        glyphs_data = []
        phonetics = []
        translits = []
        meanings = []

        for gid in glyph_ids:
            glyph = self.get_glyph_by_id(gid)
            if not glyph:
                continue
            glyphs_data.append(glyph)
            if glyph.get("phonetic"):
                phonetics.append(glyph["phonetic"])
            if glyph.get("transliteration"):
                translits.append(glyph["transliteration"])
            if glyph.get("meaning"):
                meanings.append(glyph["meaning"])

        transliteration = "-".join(translits)
        speakable = self.to_speakable(transliteration)

        return {
            "glyphs": glyphs_data,
            "transliteration": transliteration,
            "phonetic": " ".join(phonetics),
            "speakable": speakable,
            "known_meanings": meanings,
            "glyph_count": len(glyphs_data),
        }


phoneme_engine = PhonemeEngine()
