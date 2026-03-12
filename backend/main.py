"""The Rosetta Engine Backend — FastAPI server for hieroglyph exploration."""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routers import glyphs, speak, translate


AUDIO_OUTPUT_DIR = Path(__file__).parent / "audio" / "output"
AUDIO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: pre-load TTS model in background
    from services.tts_service import tts_service
    asyncio.create_task(tts_service.load_model())
    yield
    # Shutdown cleanup
    pass


app = FastAPI(
    title="The Rosetta Engine API",
    description="AI-powered Ancient Egyptian hieroglyph explorer",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated audio files
app.mount("/audio/output", StaticFiles(directory=str(AUDIO_OUTPUT_DIR)), name="audio_output")

app.include_router(glyphs.router, prefix="/api")
app.include_router(speak.router, prefix="/api")
app.include_router(translate.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "The Rosetta Engine"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8042, reload=True)
