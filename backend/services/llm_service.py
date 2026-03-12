"""Ollama LLM integration for meaning inference."""

import logging
import httpx

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434"


class LLMService:
    def __init__(self):
        self.model = "llama3.2"
        self.available = False
        self._checked = False

    async def _check_availability(self):
        if self._checked:
            return
        self._checked = True
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                resp = await client.get(f"{OLLAMA_URL}/api/tags")
                if resp.status_code == 200:
                    models = [m["name"] for m in resp.json().get("models", [])]
                    # Try preferred models in order
                    for preferred in ["llama3.2", "llama3.1", "llama3", "mistral", "phi3"]:
                        if any(preferred in m for m in models):
                            self.model = preferred
                            self.available = True
                            logger.info(f"Ollama available with model: {self.model}")
                            return
                    if models:
                        self.model = models[0].split(":")[0]
                        self.available = True
                        logger.info(f"Ollama available with model: {self.model}")
        except Exception:
            logger.info("Ollama not available — AI meaning inference disabled")

    async def infer_meaning(self, glyph_ids: list[str], transliteration: str) -> dict:
        await self._check_availability()

        if not self.available:
            return {
                "available": False,
                "message": "Ollama not running. Start Ollama to enable AI meaning inference.",
            }

        prompt = f"""You are an expert Egyptologist. Given these ancient Egyptian hieroglyphs:

Glyph IDs (Gardiner): {', '.join(glyph_ids)}
Transliteration: {transliteration}

Provide a brief analysis:
1. Most likely meaning or translation
2. Any known Egyptian words this could represent
3. Historical context if applicable

Keep your response concise (2-3 sentences)."""

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False},
                )
                if resp.status_code == 200:
                    return {
                        "available": True,
                        "meaning": resp.json().get("response", ""),
                        "model": self.model,
                    }
        except Exception as e:
            logger.error(f"Ollama inference failed: {e}")

        return {"available": False, "message": "Inference failed"}

    async def translate_english(self, text: str) -> str | None:
        await self._check_availability()

        if not self.available:
            return None

        prompt = f"""You are an expert Egyptologist. Translate this English text to ancient Egyptian transliteration.
Use standard Egyptological transliteration (Gardiner system).

English: {text}

Return ONLY the transliteration, nothing else. Use hyphens between words.
Example: "life and prosperity" -> "anx-wDA-snb"
"""

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False},
                )
                if resp.status_code == 200:
                    return resp.json().get("response", "").strip()
        except Exception:
            pass
        return None


llm_service = LLMService()
