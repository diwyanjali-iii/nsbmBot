"""Piper Text-to-Speech microservice (:8200)."""

import io
import shutil
import subprocess
import wave

from fastapi import FastAPI, Header, HTTPException, Response

from shared.schemas import HealthResponse, TtsRequest
from shared.settings import get_settings

app = FastAPI(title="NSBM Bot TTS Service", version="1.0.0")


def _silent_wav(duration_s: float = 0.25, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * int(duration_s * sample_rate))
    return buf.getvalue()


@app.get("/v1/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/v1/tts")
async def synthesize(
    body: TtsRequest,
    x_internal_key: str | None = Header(default=None),
) -> Response:
    settings = get_settings()
    if x_internal_key != settings.internal_api_key:
        raise HTTPException(status_code=401, detail="Invalid internal API key")

    voice = body.voice or settings.tts_voice
    piper_bin = shutil.which("piper")

    if settings.app_env == "test" or piper_bin is None:
        return Response(content=_silent_wav(), media_type="audio/wav")

    proc = subprocess.run(
        [piper_bin, "--model", f"/models/{voice}.onnx", "--output-raw"],
        input=body.text.encode("utf-8"),
        capture_output=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout:
        raise HTTPException(status_code=500, detail="Piper synthesis failed")

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(proc.stdout)
    return Response(content=buf.getvalue(), media_type="audio/wav")
