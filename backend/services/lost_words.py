"""Lost Words Discovery Engine.

Analyzes glyph combinations against 5,030 known Egyptian words from the
Thesaurus Linguae Aegyptiae to find plausible undiscovered words.

Egyptian uses consonantal roots (like Arabic/Hebrew):
  - 2-consonant roots (biliteral): 248 known
  - 3-consonant roots (triliteral): 895 known — the most productive pattern
  - 4-consonant roots: 759 known

We generate possible roots, subtract known ones, and score the remainder
by how "Egyptian" they look based on phonotactic rules.
"""

import json
import re
from itertools import product
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

# Egyptian consonants in Leiden Unified Transliteration
# Mapped to our Gardiner transliteration system
EGYPTIAN_CONSONANTS = [
    "A", "i", "y", "a", "w", "b", "p", "f", "m", "n",
    "r", "h", "H", "x", "X", "z", "s", "S", "q", "k",
    "g", "t", "T", "d", "D",
]

# TLA uses Leiden transliteration — map to our Gardiner system
LEIDEN_TO_GARDINER = {
    "ꜣ": "A", "ꞽ": "i", "j": "y", "ꜥ": "a", "w": "w",
    "b": "b", "p": "p", "f": "f", "m": "m", "n": "n",
    "r": "r", "h": "h", "ḥ": "H", "ḫ": "x", "ẖ": "X",
    "z": "z", "s": "s", "š": "S", "ḳ": "q", "k": "k",
    "g": "g", "t": "t", "ṯ": "T", "d": "d", "ḏ": "D",
}

# Consonant clusters that are common/natural in Egyptian
# Based on observed patterns in the corpus
COMMON_ONSETS = {"pr", "mr", "nb", "nf", "sn", "st", "sp", "xr", "wr", "mn"}
COMMON_CODAS = {"r", "t", "w", "n", "m", "b", "s"}

# Consonant pairs that NEVER appear adjacent in known Egyptian
# (Based on phonotactic constraints)
FORBIDDEN_PAIRS = {
    ("q", "g"), ("g", "q"),  # Can't mix emphatic and voiced velars
    ("T", "D"), ("D", "T"),  # Rarely mix these postalveolars
    ("X", "x"),              # Redundant uvular pair
}


class LostWordsEngine:
    def __init__(self):
        self._known_roots: set[str] | None = None
        self._known_lemmas: list[dict] | None = None
        self._glyphs: list[dict] | None = None

    @property
    def known_lemmas(self) -> list[dict]:
        if self._known_lemmas is None:
            path = DATA_DIR / "tla_known_lemmas.json"
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    self._known_lemmas = json.load(f)
            else:
                self._known_lemmas = []
        return self._known_lemmas

    @property
    def known_roots(self) -> set[str]:
        """Extract consonantal roots from all known lemmas."""
        if self._known_roots is None:
            self._known_roots = set()
            for lem in self.known_lemmas:
                translit = lem["transliteration"]
                # Normalize: convert Leiden to Gardiner
                root = self._to_gardiner(translit)
                if root and 2 <= len(root) <= 4:
                    self._known_roots.add(root)
        return self._known_roots

    @property
    def glyphs(self) -> list[dict]:
        if self._glyphs is None:
            with open(DATA_DIR / "gardiner_signs.json", "r", encoding="utf-8") as f:
                self._glyphs = json.load(f)
        return self._glyphs

    def _to_gardiner(self, leiden_translit: str) -> str:
        """Convert Leiden Unified Transliteration to our Gardiner system."""
        result = []
        # Strip morphological markers
        clean = leiden_translit.replace(".", "").replace("-", "").replace(":", "")
        clean = re.sub(r"[.ꞽ̯]", "", clean)  # Remove combining marks

        for ch in clean:
            if ch in LEIDEN_TO_GARDINER:
                result.append(LEIDEN_TO_GARDINER[ch])
            elif ch in EGYPTIAN_CONSONANTS:
                result.append(ch)
            # Skip vowel markers, numbers, etc.
        return "".join(result)

    def analyze_combination(self, glyph_ids: list[str]) -> dict:
        """Analyze a glyph combination for 'lost word' potential."""
        # Get transliterations
        translit_parts = []
        for gid in glyph_ids:
            for g in self.glyphs:
                if g["id"] == gid and g.get("transliteration"):
                    translit_parts.append(g["transliteration"])
                    break

        if not translit_parts:
            return {"is_lost_word": False, "reason": "No phonetic values found"}

        root = "".join(translit_parts)

        # Check if it's a known word
        if root in self.known_roots:
            # Find the known word details
            freq = 0
            for lem in self.known_lemmas:
                gardiner = self._to_gardiner(lem["transliteration"])
                if gardiner == root:
                    freq = lem["count"]
                    break
            return {
                "is_lost_word": False,
                "root": root,
                "reason": f"Known Egyptian word (appears {freq}x in corpus)",
                "status": "known",
                "frequency": freq,
            }

        # Score how "Egyptian" this combination looks
        score, reasons = self._score_root(root)

        return {
            "is_lost_word": score >= 50,
            "root": root,
            "score": score,
            "transliteration": "-".join(translit_parts),
            "analysis": reasons,
            "status": "possible_lost_word" if score >= 50 else "unlikely",
            "total_known_words": len(self.known_roots),
        }

    def _score_root(self, root: str) -> tuple[int, list[str]]:
        """Score how likely a root is to be a real Egyptian word (0-100)."""
        score = 50  # Start neutral
        reasons = []

        length = len(root)

        # Length scoring
        if length == 3:
            score += 15
            reasons.append("Triliteral root — the most common Egyptian word pattern")
        elif length == 2:
            score += 10
            reasons.append("Biliteral root — common pattern")
        elif length == 4:
            score += 5
            reasons.append("Quadriliteral root — less common but valid")
        elif length < 2:
            score -= 30
            reasons.append("Too short to be a root")
        elif length > 5:
            score -= 20
            reasons.append("Very long — likely a compound, not a single root")

        # Check for forbidden pairs
        for i in range(len(root) - 1):
            pair = (root[i], root[i + 1])
            if pair in FORBIDDEN_PAIRS:
                score -= 20
                reasons.append(f"Unlikely consonant pair: {pair[0]}{pair[1]}")

        # Check for doubled consonants (gemination — valid in Egyptian)
        for i in range(len(root) - 1):
            if root[i] == root[i + 1]:
                score += 5
                reasons.append(f"Gemination ({root[i]}{root[i]}) — valid Egyptian pattern")
                break

        # Check if sub-roots are known (2-consonant subsets of a 3+ root)
        if length >= 3:
            for i in range(length - 1):
                sub = root[i:i + 2]
                if sub in self.known_roots:
                    score += 8
                    reasons.append(f"Contains known biliteral root '{sub}'")
                    break

        # Check for common consonant combinations
        if length >= 2:
            onset = root[:2]
            if onset in COMMON_ONSETS:
                score += 10
                reasons.append(f"Common Egyptian word opening: {onset}-")

            coda = root[-1]
            if coda in COMMON_CODAS:
                score += 5
                reasons.append(f"Common word ending: -{coda}")

        # Penalize triple same consonant
        for i in range(len(root) - 2):
            if root[i] == root[i + 1] == root[i + 2]:
                score -= 25
                reasons.append(f"Triple consonant — not found in Egyptian")

        # Check for Semitic cognate potential (shared roots with Arabic/Hebrew)
        semitic_common = {"ktb", "slm", "mlk", "qds", "Hkm", "nsr", "Dbr"}
        if root in semitic_common:
            score += 15
            reasons.append("Matches known Semitic root pattern — could be a shared Afro-Asiatic word")

        # Cap score
        score = max(0, min(100, score))

        return score, reasons

    def find_near_matches(self, root: str, max_results: int = 5) -> list[dict]:
        """Find known words that are similar to this root (1 consonant different)."""
        matches = []
        for known in self.known_roots:
            if len(known) != len(root):
                continue
            diff = sum(1 for a, b in zip(root, known) if a != b)
            if diff == 1:
                # Find frequency
                freq = 0
                for lem in self.known_lemmas:
                    if self._to_gardiner(lem["transliteration"]) == known:
                        freq = lem["count"]
                        break
                matches.append({
                    "root": known,
                    "frequency": freq,
                    "distance": 1,
                })

        matches.sort(key=lambda x: -x["frequency"])
        return matches[:max_results]

    def get_stats(self) -> dict:
        """Return corpus statistics."""
        roots = self.known_roots
        bi = sum(1 for r in roots if len(r) == 2)
        tri = sum(1 for r in roots if len(r) == 3)
        quad = sum(1 for r in roots if len(r) == 4)

        # Calculate total possible vs known
        n = len(EGYPTIAN_CONSONANTS)
        possible_bi = n * n
        possible_tri = n * n * n

        return {
            "total_known_words": len(self.known_lemmas),
            "unique_roots": len(roots),
            "biliteral_known": bi,
            "biliteral_possible": possible_bi,
            "biliteral_undiscovered": possible_bi - bi,
            "triliteral_known": tri,
            "triliteral_possible": possible_tri,
            "triliteral_undiscovered": possible_tri - tri,
            "quadriliteral_known": quad,
            "corpus": "Thesaurus Linguae Aegyptiae (Berlin-Brandenburg Academy)",
            "sentences_analyzed": 12773,
        }


lost_words_engine = LostWordsEngine()
