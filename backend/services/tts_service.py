"""XTTS v2 TTS service — adapted from YourTTS_Project CachedXTTSWrapper pattern."""

import asyncio
import logging
import os
import pickle
from pathlib import Path

logger = logging.getLogger(__name__)

REFERENCE_DIR = Path(__file__).parent.parent / "audio" / "reference"
CACHE_FILE = Path(__file__).parent.parent / "audio" / "latents_cache.pkl"


def _apply_compatibility_patches():
    """Apply patches for PyTorch 2.10+ / torchaudio compatibility."""
    import torch

    # Patch 1: torch.load weights_only default changed in PyTorch 2.6+
    _original_load = torch.load
    def _patched_load(*args, **kwargs):
        if "weights_only" not in kwargs:
            kwargs["weights_only"] = False
        return _original_load(*args, **kwargs)
    torch.load = _patched_load

    # Patch 2: torchaudio.load needs soundfile fallback (torchcodec requires FFmpeg)
    try:
        import torchaudio
        import soundfile as sf
        import numpy as np

        _orig_ta_load = torchaudio.load
        def _patched_ta_load(filepath, *args, **kwargs):
            try:
                return _orig_ta_load(filepath, *args, **kwargs)
            except (ImportError, RuntimeError, OSError):
                data, sr = sf.read(str(filepath), dtype="float32")
                if data.ndim == 1:
                    data = data[np.newaxis, :]
                else:
                    data = data.T
                return torch.from_numpy(data), sr
        torchaudio.load = _patched_ta_load
    except ImportError:
        pass


class TTSService:
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self.model_loading = False
        self._latents_cache: dict = {}
        self._load_latents_cache()

    def _load_latents_cache(self):
        """Load cached conditioning latents from disk."""
        try:
            if CACHE_FILE.exists():
                with open(CACHE_FILE, "rb") as f:
                    self._latents_cache = pickle.load(f)
                logger.info(f"Loaded {len(self._latents_cache)} cached voice latents")
        except Exception as e:
            logger.warning(f"Could not load latents cache: {e}")

    def _save_latents_cache(self):
        """Persist conditioning latents to disk."""
        try:
            CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(CACHE_FILE, "wb") as f:
                pickle.dump(self._latents_cache, f)
        except Exception as e:
            logger.warning(f"Could not save latents cache: {e}")

    async def load_model(self):
        """Load XTTS v2 model in background."""
        if self.model_loaded or self.model_loading:
            return

        self.model_loading = True
        logger.info("Loading XTTS v2 model...")

        try:
            await asyncio.to_thread(self._load_model_sync)
            self.model_loaded = True
            logger.info("XTTS v2 model loaded successfully!")
        except Exception as e:
            logger.error(f"Failed to load XTTS v2: {e}")
            import traceback
            traceback.print_exc()
            logger.info("TTS will use fallback mode")
        finally:
            self.model_loading = False

    def _load_model_sync(self):
        """Synchronous model loading."""
        os.environ["COQUI_TOS_AGREED"] = "1"
        _apply_compatibility_patches()

        import torch
        from TTS.api import TTS

        gpu = torch.cuda.is_available()
        logger.info(f"GPU available: {gpu}")
        if gpu:
            logger.info(f"GPU: {torch.cuda.get_device_name(0)}")

        self.model = TTS(
            model_name="tts_models/multilingual/multi-dataset/xtts_v2",
            gpu=gpu,
        )

        if gpu:
            torch.backends.cudnn.benchmark = True
            torch.backends.cuda.matmul.allow_tf32 = True

        # Pre-cache conditioning latents for the reference audio
        ref = self._get_reference_audio()
        if ref:
            logger.info(f"Pre-caching voice from: {Path(ref).name}")
            self._get_cached_latents(ref)

        logger.info(f"XTTS v2 ready (GPU: {gpu})")

    def _get_reference_audio(self, voice: str | None = None) -> str | None:
        """Find reference audio for voice cloning.

        voice: 'coptic' or 'deep_male' or None (auto-detect).
        """
        if not REFERENCE_DIR.exists():
            return None
        if voice == "coptic":
            f = REFERENCE_DIR / "coptic_reference.wav"
            if f.exists():
                return str(f)
        if voice == "deep_male" or voice is None:
            f = REFERENCE_DIR / "deep_male_reference.wav"
            if f.exists():
                return str(f)
        # Fallback: any audio file
        for ext in ("*.wav", "*.mp3", "*.flac"):
            files = list(REFERENCE_DIR.glob(ext))
            if files:
                return str(files[0])
        return None

    def _get_cached_latents(self, speaker_wav: str):
        """Get or compute conditioning latents for a speaker."""
        import torch

        if not os.path.exists(speaker_wav):
            return None

        stat = os.stat(speaker_wav)
        cache_key = f"{speaker_wav}:{stat.st_mtime}:{stat.st_size}"

        if cache_key in self._latents_cache:
            logger.info("Using cached voice latents (instant)")
            return self._latents_cache[cache_key]

        logger.info(f"Extracting voice latents from {Path(speaker_wav).name}...")
        try:
            xtts_model = self.model.synthesizer.tts_model
            if hasattr(xtts_model, "get_conditioning_latents"):
                config = getattr(xtts_model, "config", None)
                gpt_cond_len = min(getattr(config, "gpt_cond_len", 30), 20) if config else 20
                max_ref_len = min(getattr(config, "max_ref_len", 300), 150) if config else 150

                with torch.inference_mode():
                    gpt_cond_latent, speaker_embedding = xtts_model.get_conditioning_latents(
                        audio_path=speaker_wav,
                        gpt_cond_len=gpt_cond_len,
                        max_ref_length=max_ref_len,
                        sound_norm_refs=True,
                    )

                self._latents_cache[cache_key] = (gpt_cond_latent, speaker_embedding)
                self._save_latents_cache()
                logger.info("Voice latents cached!")
                return (gpt_cond_latent, speaker_embedding)
        except Exception as e:
            logger.warning(f"Could not extract latents: {e}")

        return None

    async def generate(self, text: str, output_path: str, voice: str | None = None) -> bool:
        """Generate speech audio from text."""
        if self.model_loading:
            for _ in range(120):
                await asyncio.sleep(1)
                if not self.model_loading:
                    break

        if self.model:
            return await asyncio.to_thread(self._generate_xtts, text, output_path, voice)
        else:
            return await asyncio.to_thread(self._generate_fallback, text, output_path)

    def _generate_xtts(self, text: str, output_path: str, voice: str | None = None) -> bool:
        """Generate using XTTS v2 voice cloning with optimized settings."""
        try:
            import torch

            ref_audio = self._get_reference_audio(voice)

            if not ref_audio:
                logger.warning("No reference audio — using default speaker")
                self.model.tts_to_file(
                    text=text,
                    file_path=output_path,
                    language="ar",
                    speaker="Ana Florence",
                )
                return True

            # Use the low-level XTTS model API for better control
            xtts_model = self.model.synthesizer.tts_model
            latents = self._get_cached_latents(ref_audio)

            if latents and hasattr(xtts_model, "inference"):
                gpt_cond_latent, speaker_embedding = latents

                with torch.inference_mode():
                    result = xtts_model.inference(
                        text=text,
                        language="ar",
                        gpt_cond_latent=gpt_cond_latent,
                        speaker_embedding=speaker_embedding,
                        temperature=0.15,         # Very low = stable, no glitches
                        length_penalty=1.0,
                        repetition_penalty=10.0,  # Prevent stuttering/loops
                        top_k=20,                 # Tight sampling
                        top_p=0.75,
                        speed=1.3,                # Faster, more natural pace
                        enable_text_splitting=True,
                    )

                # Save WAV
                import numpy as np
                wav_data = result.get("wav", None)
                if wav_data is not None:
                    if isinstance(wav_data, torch.Tensor):
                        wav_data = wav_data.cpu().numpy()
                    wav_data = np.squeeze(wav_data)
                    # Normalize
                    if np.max(np.abs(wav_data)) > 0:
                        wav_data = wav_data / np.max(np.abs(wav_data)) * 0.9

                    import soundfile as sf
                    sf.write(output_path, wav_data, 24000, subtype="PCM_16")
                    logger.info(f"Generated (direct): '{text[:50]}' -> {Path(output_path).name}")
                    return True

            # Fallback to high-level API
            self.model.tts_to_file(
                text=text,
                speaker_wav=ref_audio,
                language="ar",
                file_path=output_path,
            )
            logger.info(f"Generated: '{text[:50]}' -> {Path(output_path).name}")
            return True
        except Exception as e:
            logger.error(f"XTTS generation failed: {e}")
            import traceback
            traceback.print_exc()
            return self._generate_fallback(text, output_path)

    def _generate_fallback(self, text: str, output_path: str) -> bool:
        """Fallback TTS using gTTS or tone generator."""
        try:
            from gtts import gTTS
            tts = gTTS(text=text, lang="en", slow=True)
            tts.save(output_path)
            return True
        except ImportError:
            pass

        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 120)
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            return True
        except Exception:
            pass

        # Last resort: tone placeholder
        try:
            import math
            import struct
            import wave
            sample_rate = 22050
            duration = max(0.5, len(text) * 0.08)
            n_samples = int(sample_rate * duration)
            with wave.open(output_path, "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                for i in range(n_samples):
                    val = int(4000 * math.sin(2 * math.pi * 220 * i / sample_rate))
                    envelope = min(i / 2000, (n_samples - i) / 2000, 1.0)
                    wf.writeframes(struct.pack("<h", int(val * envelope)))
            return True
        except Exception as e:
            logger.error(f"All TTS methods failed: {e}")
            return False


tts_service = TTSService()
