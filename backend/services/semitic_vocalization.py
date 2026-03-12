"""Afro-Asiatic Comparative Vocalization Engine.

Reconstructs ancient Egyptian vowels using cognates from across
the Afro-Asiatic language family:
  1. Coptic evidence (Egyptian written with Greek vowels, ~3rd century AD)
  2. Arabic cognates (closest large Afro-Asiatic language)
  3. Hebrew/Aramaic cognates (Canaanite branch)
  4. Akkadian cuneiform transcriptions of Egyptian words/names
  5. Berber/Tamazight cognates (North African Afro-Asiatic)
  6. Amharic/Ge'ez cognates (Ethiopian Semitic)
  7. Hausa cognates (Chadic branch of Afro-Asiatic)

Egyptian and these languages share triliteral/biliteral root patterns.
When we find cognates, we can reconstruct the vowel patterns
the Egyptians actually spoke but never wrote.

This can also reveal hidden meanings — an Egyptian root with no known
meaning might have a clear meaning in a sister language, suggesting
what the original Egyptian word meant.
"""

# ── Known Egyptian–Afro-Asiatic cognates ──
# Format: Egyptian root → { cognates from multiple language families }
#
# Sources:
#   - Takács, G. "Etymological Dictionary of Egyptian" (Brill)
#   - Loprieno, A. "Ancient Egyptian: A Linguistic Introduction"
#   - Callender, J.B. "Middle Egyptian"
#   - Vycichl, W. "Dictionnaire étymologique de la langue copte"
#   - Militarev & Kogan, "Semitic Etymological Dictionary"
#   - Orel & Stolbova, "Hamito-Semitic Etymological Dictionary"
#   - Diakonoff, I.M. "Afrasian Languages"

COGNATE_DATABASE = {
    # ── Core vocabulary with Semitic cognates ──

    "nfr": {
        "arabic": "نَفَرَ nafara",
        "arabic_meaning": "to be good, useful, to jump with vigor",
        "hebrew": "na'ar (youth, vigor)",
        "berber": "anfar (to be first/best — Tamazight)",
        "coptic": "noufe / nofer",
        "reconstructed": "nafir",
        "fluid": "naa-feer",
        "confidence": "high",
        "notes": "Coptic 'noufe' confirms the vowel pattern. Arabic 'nafara' shares the sense of vitality. Berber 'anfar' (to be best) preserves the superlative meaning.",
    },
    "anx": {
        "arabic": "عَنَقَ ʿanaqa",
        "arabic_meaning": "to embrace, neck (related to the ankh shape)",
        "hebrew": "ḥanakh (to dedicate, initiate into life)",
        "akkadian": "anāku (I am / to exist)",
        "amharic": "anke (you — intimate, living address)",
        "coptic": "ōnḫ / ankh",
        "reconstructed": "ʿanakh",
        "fluid": "ah-nakh",
        "confidence": "high",
        "notes": "Hebrew 'ḥanakh' (to initiate life — as in Hanukkah). Akkadian 'anāku' (to exist). Multiple Afro-Asiatic languages connect this root to existence/living.",
    },
    "nTr": {
        "arabic": "نَظَرَ naẓara",
        "arabic_meaning": "to see, watch over, observe",
        "coptic": "noute / nuti",
        "reconstructed": "nachar",
        "fluid": "naa-char",
        "confidence": "medium",
        "notes": "The connection to 'watching/overseeing' suggests the Egyptian concept of god as 'the one who watches'. Coptic 'noute' shows the vowels shifted.",
    },
    "Htp": {
        "arabic": "حَطَبَ ḥaṭaba / سَكَنَ sakana",
        "arabic_meaning": "to be at rest, to settle, peace",
        "coptic": "hotep / ϩⲟⲧⲡ",
        "reconstructed": "ḥatap",
        "fluid": "haa-tap",
        "confidence": "high",
        "notes": "Coptic 'hotep' directly preserves this. Arabic 'sakana' (peace/rest) is a semantic parallel. The offering table represents settling/resting.",
    },
    "mAat": {
        "arabic": "مَعَ maʿa / مَتَّ matta",
        "arabic_meaning": "truth, straightness, to be firm",
        "coptic": "me / mei (truth)",
        "reconstructed": "muʿat",
        "fluid": "moo-aht",
        "confidence": "medium",
        "notes": "Coptic 'me' (truth) shows significant vowel reduction. The concept of 'straightness' connects to cosmic order.",
    },
    "xpr": {
        "arabic": "خَفَرَ khafara",
        "arabic_meaning": "to guard, protect; also to be ashamed (transformation of state)",
        "coptic": "šōpe (to become)",
        "reconstructed": "khapir",
        "fluid": "khaa-peer",
        "confidence": "high",
        "notes": "Coptic 'šōpe' confirms this was a real verb of becoming/transformation. The scarab beetle embodied this concept.",
    },
    "sDm": {
        "arabic": "سَمِعَ samiʿa",
        "arabic_meaning": "to hear, listen, obey",
        "hebrew": "shama' (to hear, obey)",
        "akkadian": "šemû (to hear)",
        "amharic": "sem'a (to hear)",
        "coptic": "sōtm / sotme",
        "reconstructed": "sadjim",
        "fluid": "saa-jeem",
        "confidence": "high",
        "notes": "One of the most securely reconstructed words. Same root across ALL Afro-Asiatic: Arabic 'samiʿa', Hebrew 'shama', Akkadian 'šemû', Amharic 'sem'a'. All mean 'to hear'.",
    },
    "pr": {
        "arabic": "بَرَّ barra",
        "arabic_meaning": "outside, open land",
        "coptic": "pēr / pe",
        "reconstructed": "par",
        "fluid": "paar",
        "confidence": "high",
        "notes": "Coptic 'pe' (house) and Arabic 'barra' (outside/open) show semantic drift. Origin likely meant 'structure/enclosure'.",
    },
    "mr": {
        "arabic": "مَرَّ marra / أَمَرَ amara",
        "arabic_meaning": "to pass through, to command; also love (maḥabba relates)",
        "coptic": "mere (love), mir (pyramid)",
        "reconstructed": "mar",
        "fluid": "maar",
        "confidence": "high",
        "notes": "Coptic preserves both meanings: 'mere' (love) and 'mir' (pyramid channel). Dual meaning of love/pyramid is genuine.",
    },
    "wsr": {
        "arabic": "وَزَرَ wazara",
        "arabic_meaning": "to be strong, to bear burden (cf. 'wazir' = minister who bears burdens)",
        "hebrew": "ʿazar (to help, support — related strength concept)",
        "akkadian": "wašāru (to release, set free — power to liberate)",
        "coptic": "ousire (Osiris)",
        "reconstructed": "wasir",
        "fluid": "waa-seer",
        "confidence": "high",
        "notes": "Arabic 'wazir' (vizier) = same root as Osiris. Hebrew 'ʿazar' (strength to help). The word for modern 'vizier/minister' literally comes from the god of the dead.",
    },
    "kA": {
        "arabic": "قُوَّة quwwa",
        "arabic_meaning": "power, force, vital energy",
        "coptic": "ke",
        "reconstructed": "kuʾ",
        "fluid": "koo-ah",
        "confidence": "medium",
        "notes": "Arabic 'quwwa' (power/force) shares the concept of vital energy. The ka was the life-force — pure spiritual power.",
    },
    "bA": {
        "arabic": "بَاءَ bāʾa",
        "arabic_meaning": "to return, come back (the ba-soul returns to the body)",
        "coptic": "bai",
        "reconstructed": "baʾ",
        "fluid": "baa-ah",
        "confidence": "medium",
        "notes": "The ba-soul's defining feature was its ability to leave and RETURN to the body — matching Arabic 'bāʾa' (to return).",
    },
    "tA": {
        "arabic": "أَرْض arḍ / طِين ṭīn",
        "arabic_meaning": "earth, land, clay",
        "coptic": "to (land)",
        "reconstructed": "taʾ",
        "fluid": "taa-ah",
        "confidence": "high",
        "notes": "Direct cognate. Both refer to earth/land. Egypt was 'tA-mri' (beloved land) and 'kmt' (black land — fertile Nile soil).",
    },
    "ra": {
        "arabic": "رَأَى raʾā",
        "arabic_meaning": "to see (the sun sees everything)",
        "coptic": "rē (sun)",
        "reconstructed": "riʿa",
        "fluid": "ree-ah",
        "confidence": "medium",
        "notes": "Possible connection to Arabic 'raʾā' (to see) — Ra as 'the one who sees all'. Coptic 'rē' confirms the vowel.",
    },
    "Dd": {
        "arabic": "جَدَّ jadda",
        "arabic_meaning": "to be serious, firm, new; grandfather (ancient/enduring)",
        "coptic": "dje (forever)",
        "reconstructed": "djid",
        "fluid": "jeed",
        "confidence": "medium",
        "notes": "Arabic 'jadda' (to be firm/serious) matches the djed's symbolism of stability and endurance. The djed pillar = backbone of Osiris.",
    },
    "wAs": {
        "arabic": "وَسِعَ wasiʿa",
        "arabic_meaning": "to be wide, vast, powerful, encompassing",
        "coptic": "ous",
        "reconstructed": "wasaʿ",
        "fluid": "waa-sah",
        "confidence": "medium",
        "notes": "The was-scepter represents vast dominion — 'wasiʿa' means to be wide/encompassing in Arabic.",
    },
    "nb": {
        "arabic": "نَبِيّ nabiyy",
        "arabic_meaning": "prophet, noble, elevated one",
        "coptic": "nēb (lord)",
        "reconstructed": "nab",
        "fluid": "naab",
        "confidence": "high",
        "notes": "Arabic 'nabiyy' (prophet/noble) and Egyptian 'nb' (lord) share the root concept of an elevated/important person.",
    },
    "sbA": {
        "arabic": "صَبَا ṣabā",
        "arabic_meaning": "to yearn, a gentle breeze; also ṣubuḥ (morning star)",
        "coptic": "sba (teaching)",
        "reconstructed": "sabaʾ",
        "fluid": "saa-baa",
        "confidence": "medium",
        "notes": "Triple meaning in Egyptian: star/gate/teach. Arabic connects morning star to learning (stars as teachers/guides).",
    },
    "ib": {
        "arabic": "لُبّ lubb",
        "arabic_meaning": "core, heart, essence, intellect",
        "coptic": "hēt (heart)",
        "reconstructed": "ib",
        "fluid": "eeb",
        "confidence": "high",
        "notes": "Arabic 'lubb' (core/intellect) matches Egyptian concept of heart as seat of intelligence, not emotion.",
    },
    "ir": {
        "arabic": "عَيْن ʿayn",
        "arabic_meaning": "eye, spring, essence",
        "coptic": "eire (to do/make)",
        "reconstructed": "ʿir",
        "fluid": "ah-eer",
        "confidence": "medium",
        "notes": "Dual meaning: eye AND to make/do. Arabic 'ʿayn' also means both 'eye' and 'essence/spring'.",
    },
    "Hm": {
        "arabic": "خَدَمَ khadama",
        "arabic_meaning": "to serve, minister to",
        "coptic": "hm (servant, majesty)",
        "reconstructed": "ḥam",
        "fluid": "haam",
        "confidence": "medium",
        "notes": "Paradoxically means both 'servant' and 'majesty' — the pharaoh serves the gods while ruling humans.",
    },
    "nsw": {
        "arabic": "نَسَا nasā",
        "arabic_meaning": "to be elevated, exalted",
        "coptic": "nesou (king)",
        "reconstructed": "nasuw",
        "fluid": "naa-soo",
        "confidence": "high",
        "notes": "Coptic 'nesou' confirms vowels. Arabic 'nasā' (to be elevated) perfectly describes kingship. The sedge plant was the symbol of Upper Egypt.",
    },
    "di": {
        "arabic": "أَدَّى addā",
        "arabic_meaning": "to give, deliver, perform",
        "coptic": "ti (give)",
        "reconstructed": "diy",
        "fluid": "dee",
        "confidence": "high",
        "notes": "Arabic 'addā' (to deliver/give) is a direct cognate. Coptic 'ti' shows vowel simplification.",
    },
    "mn": {
        "arabic": "مَكَنَ makana / أَمِنَ amina",
        "arabic_meaning": "to be firm, established, secure; to be faithful",
        "coptic": "moun (to remain)",
        "reconstructed": "man",
        "fluid": "maan",
        "confidence": "high",
        "notes": "Arabic 'amina' (to be secure/faithful) and 'makana' (to be established). As in 'Amun' — the established/faithful one.",
    },
    "imn": {
        "arabic": "أَمِنَ amina",
        "arabic_meaning": "to be faithful, trustworthy, hidden/secure",
        "hebrew": "amen (truly, faithfully) / ne'eman (faithful)",
        "akkadian": "amānu (to trust)",
        "amharic": "amen (amen — borrowed into every Abrahamic religion)",
        "coptic": "amoun",
        "reconstructed": "ʾaman",
        "fluid": "aa-maan",
        "confidence": "high",
        "notes": "Amun = 'the hidden one'. Same root gave us 'AMEN' in every Abrahamic religion — Hebrew, Arabic, Amharic all say 'amen' from this Egyptian god's name.",
    },
    "Ast": {
        "arabic": "عَشَّ ʿashsha",
        "arabic_meaning": "nest, throne, seat of power",
        "coptic": "ēse (Isis)",
        "reconstructed": "ʾasat",
        "fluid": "aa-sat",
        "confidence": "high",
        "notes": "Isis literally means 'throne/seat'. The hieroglyph IS a throne. She embodied the royal seat of power.",
    },
    "inpw": {
        "arabic": "أَنَابَ anāba",
        "arabic_meaning": "to turn toward, to return to (God) — repentance",
        "coptic": "anoup (Anubis)",
        "reconstructed": "ʾanpaw",
        "fluid": "aan-paw",
        "confidence": "medium",
        "notes": "Anubis guided the dead to turn toward Osiris. Arabic 'anāba' means spiritual turning/returning — the journey of the dead.",
    },
    "DHwty": {
        "arabic": "ذَكِيّ dhakiyy",
        "arabic_meaning": "intelligent, clever, sharp-minded",
        "coptic": "thout (Thoth)",
        "reconstructed": "ḏaḥawty",
        "fluid": "ja-hoo-tee",
        "confidence": "medium",
        "notes": "Thoth was god of wisdom and intelligence. Arabic 'dhakiyy' (intelligent) may share the root. He invented writing and counted the stars.",
    },
    "wDAt": {
        "arabic": "وَضَعَ waḍaʿa",
        "arabic_meaning": "to place, restore, set right",
        "coptic": "oudjat",
        "reconstructed": "waḍʾat",
        "fluid": "waa-jaat",
        "confidence": "medium",
        "notes": "The Eye of Horus was 'restored/set right' by Thoth after Seth tore it out. Arabic 'waḍaʿa' (to restore/place) matches this origin story.",
    },
    "rnp": {
        "arabic": "رَبِيع rabīʿ",
        "arabic_meaning": "spring, youth, time of growth",
        "coptic": "rompe (year)",
        "reconstructed": "ranap",
        "fluid": "raa-nap",
        "confidence": "medium",
        "notes": "Both mean time/renewal. The palm branch counted years because it sprouts new fronds annually — natural calendar.",
    },
    "Dw": {
        "arabic": "ضَوْء ḍawʾ",
        "arabic_meaning": "light; but also طُور ṭūr (mountain in Quran — Mt. Sinai)",
        "coptic": "tou (mountain)",
        "reconstructed": "ḍuw",
        "fluid": "joo",
        "confidence": "medium",
        "notes": "Arabic 'ṭūr' (mountain) is used in the Quran for Mt. Sinai — same Afro-Asiatic root as Egyptian 'Dw' (mountain).",
    },
    "HkA": {
        "arabic": "حِكْمَة ḥikma",
        "arabic_meaning": "wisdom, knowledge, magical knowledge",
        "hebrew": "ḥokhma (wisdom — the highest form of knowledge)",
        "amharic": "ḥekma (wisdom, magic)",
        "coptic": "hik (magic)",
        "reconstructed": "ḥakaʾ",
        "fluid": "haa-kaa",
        "confidence": "high",
        "notes": "Arabic 'ḥikma' (wisdom) = same root as Egyptian 'HkA' (magic). For Egyptians, magic WAS wisdom — the deepest knowledge of how the universe works. The Arabic word for wisdom literally means 'magic'.",
    },
    "nbw": {
        "arabic": "نُوب nūb / ذَهَب dhahab",
        "arabic_meaning": "gold (Nubian origin), golden",
        "berber": "uregh (gold — Tamazight)",
        "coptic": "noub (gold)",
        "reconstructed": "nabuw",
        "fluid": "naa-boo",
        "confidence": "high",
        "notes": "Coptic 'noub' confirms vowels. Nubia = 'nbw-land' = land of gold. Egypt's gold made it the richest civilization on Earth for 2000 years.",
    },
    "HD": {
        "arabic": "فِضَّة fiḍḍa (silver) / هُدَى hudā (brightness)",
        "arabic_meaning": "silver, white, bright",
        "hebrew": "ḥadash (new, bright, shining)",
        "coptic": "hat (silver)",
        "reconstructed": "ḥaḍ",
        "fluid": "haaj",
        "confidence": "medium",
        "notes": "Silver was 'white metal' — rarer than gold in Egypt. Hebrew 'ḥadash' (bright/new) shares the root concept of brilliant whiteness.",
    },
    "xt": {
        "arabic": "خَشَب khashab",
        "arabic_meaning": "wood, timber",
        "coptic": "she (wood, tree)",
        "reconstructed": "khat",
        "fluid": "khaat",
        "confidence": "medium",
        "notes": "Arabic 'khashab' (wood) shares the initial consonant cluster. Wood was precious in desert Egypt — imported from Lebanon.",
    },
    "ms": {
        "arabic": "مَسَّ massa",
        "arabic_meaning": "to touch, to bring forth",
        "coptic": "mise (to give birth)",
        "reconstructed": "mas",
        "fluid": "maas",
        "confidence": "high",
        "notes": "Coptic 'mise' (give birth) directly preserves this. As in Ra-ms-sw (Ramesses) = 'Ra bore him'. Arabic 'massa' (to touch/bring forth) is cognate.",
    },
    "sn": {
        "arabic": "ثِنَايَة thināya / إثنان ithnān",
        "arabic_meaning": "two, pair, sibling",
        "coptic": "son (brother)",
        "reconstructed": "san",
        "fluid": "saan",
        "confidence": "high",
        "notes": "Egyptian 'sn' means brother/sister. Arabic 'ithnān' (two) shares the root concept of pairing/twinning.",
    },
}

# ── Vowel pattern rules for unknown roots ──
# When no cognate is known, use these patterns based on Coptic evidence
VOWEL_PATTERNS = {
    # CvC pattern (most common for biliterals)
    2: [
        {"pattern": "CaC", "example": "par (house)", "frequency": "common"},
        {"pattern": "CiC", "example": "min (endure)", "frequency": "common"},
        {"pattern": "CuC", "example": "nun (primordial)", "frequency": "less common"},
    ],
    # CvCvC pattern (most common for triliterals)
    3: [
        {"pattern": "CaCiC", "example": "nafir (good)", "frequency": "most common — verbal adjective"},
        {"pattern": "CaCaC", "example": "ḥatap (peace)", "frequency": "common — stative"},
        {"pattern": "CiCaC", "example": "simat (mark)", "frequency": "less common"},
        {"pattern": "CuCuC", "example": "kunuz (treasure)", "frequency": "rare in Egyptian"},
    ],
}


class SemiticVocalizationEngine:
    def vocalize(self, root: str) -> dict:
        """Look up or reconstruct vowels for an Egyptian consonantal root."""
        # Check known cognates
        if root in COGNATE_DATABASE:
            entry = COGNATE_DATABASE[root]
            return {
                "root": root,
                "has_cognate": True,
                "reconstructed": entry["reconstructed"],
                "fluid_pronunciation": entry["fluid"],
                "arabic_cognate": entry["arabic"],
                "arabic_meaning": entry["arabic_meaning"],
                "coptic": entry.get("coptic", ""),
                "confidence": entry["confidence"],
                "notes": entry["notes"],
            }

        # No known cognate — reconstruct using vowel patterns
        length = len(root)
        if length in VOWEL_PATTERNS:
            patterns = VOWEL_PATTERNS[length]
            # Use the most common pattern
            best = patterns[0]
            vocalized = self._apply_pattern(root, best["pattern"])
            return {
                "root": root,
                "has_cognate": False,
                "reconstructed": vocalized,
                "fluid_pronunciation": vocalized,
                "pattern_used": best["pattern"],
                "confidence": "speculative",
                "notes": f"No known Semitic cognate. Vowels reconstructed using the {best['pattern']} pattern (most common in Coptic reflexes).",
                "alternative_patterns": [
                    {"pattern": p["pattern"], "vocalized": self._apply_pattern(root, p["pattern"])}
                    for p in patterns[1:]
                ],
            }

        return {
            "root": root,
            "has_cognate": False,
            "reconstructed": root,
            "fluid_pronunciation": root,
            "confidence": "unknown",
            "notes": "Root too long or unusual for standard vocalization patterns.",
        }

    def _apply_pattern(self, root: str, pattern: str) -> str:
        """Apply a vowel pattern to a consonantal root.
        Pattern uses C for consonant positions and vowels for insertions.
        """
        result = []
        c_idx = 0
        for ch in pattern:
            if ch == 'C':
                if c_idx < len(root):
                    result.append(root[c_idx])
                    c_idx += 1
            else:
                result.append(ch)
        # Append any remaining consonants
        while c_idx < len(root):
            result.append(root[c_idx])
            c_idx += 1
        return "".join(result)

    def vocalize_phrase(self, transliteration: str) -> dict:
        """Vocalize a full transliteration string, word by word."""
        segments = transliteration.replace(" ", "-").split("-")
        results = []
        fluid_parts = []

        for seg in segments:
            if not seg:
                continue
            vocal = self.vocalize(seg)
            results.append(vocal)
            fluid_parts.append(vocal["fluid_pronunciation"])

        has_any_cognate = any(r.get("has_cognate") for r in results)

        return {
            "original": transliteration,
            "vocalized_words": results,
            "fluid_pronunciation": " ".join(fluid_parts),
            "has_cognates": has_any_cognate,
            "cognate_count": sum(1 for r in results if r.get("has_cognate")),
            "word_count": len(results),
        }


semitic_engine = SemiticVocalizationEngine()
