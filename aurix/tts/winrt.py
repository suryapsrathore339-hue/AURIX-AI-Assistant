"""Local one-shot or persistent speech synthesis via a fixed Windows PowerShell helper.

The helper never plays audio. Only pre-playback synthesis errors may trigger
the SAPI fallback. No user text on command lines, disk, logs, or network.
"""
import base64
import io
import json
import os
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path
from threading import RLock
from time import perf_counter

from aurix.config import config
from aurix.core.exceptions import SpeechSynthesisError
from aurix.core.logger import get_logger
from aurix.tts.base import TTSBackend
from aurix.tts.language import prepare_local_speech
from aurix.tts.models import SpeechResult
from aurix.tts.offline import OfflineTTS
from aurix.tts.winrt_worker import PersistentSpeechWorker

logger = get_logger("tts.winrt")
_SCRIPT = Path(__file__).with_name("winrt_speech.ps1").resolve()
_MAX_AUDIO = 16 * 1024 * 1024
_MAX_RESPONSE = 4 * ((_MAX_AUDIO + 2) // 3) + 4096


@dataclass(frozen=True, slots=True)
class LocalAudio:
    voice: str
    locale: str
    wav: bytes = field(repr=False)


def _command():
    if os.name != "nt":
        raise SpeechSynthesisError("WinRT requires Windows.")
    root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    exe = root / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not exe.is_file() or not _SCRIPT.is_file():
        raise SpeechSynthesisError("WinRT helper unavailable.")
    return [str(exe), "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(_SCRIPT)]


def _worker_command():
    command=_command()
    helper=_SCRIPT.with_name("winrt_worker.ps1")
    if not helper.is_file():
        raise SpeechSynthesisError("WinRT worker unavailable.")
    return command[:-1]+[str(helper)]


def _play(wav):
    import winsound
    winsound.PlaySound(wav, winsound.SND_MEMORY | winsound.SND_NODEFAULT)


def _parse_audio(payload, requested):
    if not isinstance(payload, str) or len(payload) > _MAX_RESPONSE:
        raise ValueError("Invalid synthesis output")
    row = json.loads(payload)
    if not isinstance(row, dict):
        raise ValueError("Invalid synthesis output")
    voice, locale, audio = row["voice"], row["locale"], row["audio"]
    if (type(voice) is not str or not voice.strip() or len(voice)>512 or not voice.isprintable()
            or type(locale) is not str or len(locale)>32
            or not locale.lower().startswith("hi-" if requested.startswith("hi") else "en-")
            or type(audio) is not str or len(audio)>_MAX_RESPONSE):
        raise ValueError("Invalid voice metadata")
    wav = base64.b64decode(audio, validate=True)
    if not 44 <= len(wav) <= _MAX_AUDIO:
        raise ValueError("Invalid WAV size")
    with wave.open(io.BytesIO(wav),"rb") as stream:
        if (stream.getnchannels() not in (1,2) or stream.getsampwidth() not in (1,2,3,4)
                or not 8000 <= stream.getframerate() <= 96000 or stream.getnframes() <= 0
                or stream.getnframes()*stream.getnchannels()*stream.getsampwidth()>len(wav)):
            raise ValueError("Invalid WAV metadata")
        if len(stream.readframes(stream.getnframes())) != stream.getnframes()*stream.getnchannels()*stream.getsampwidth():
            raise ValueError("Truncated WAV")
    return LocalAudio(voice,locale,wav)


class WinRTTTS(TTSBackend):
    """Preferred local backend with SAPI fallback on synthesis failure only."""
    def __init__(self, fallback=None, *, runner=None, player=None, persistent=False, worker_factory=None):
        self.fallback = fallback if fallback is not None else OfflineTTS()
        self._runner = runner if runner is not None else subprocess.run
        self._player = player if player is not None else _play
        self._lock = RLock()
        self._persistent = persistent is True
        self._worker = None
        self._worker_factory = worker_factory if worker_factory is not None else PersistentSpeechWorker

    def synthesize(self, text, language="en"):
        """Return validated local WAV without playing audio."""
        if not isinstance(text,str) or not text.strip() or len(text)>min(12000,config.tts_max_text_length):
            raise SpeechSynthesisError("Invalid speech input.")
        try:
            requested = language.lower().strip()
            if requested in ("hinglish","hi-en"):
                text = prepare_local_speech(text, requested)
                requested = "hi"
            elif requested in ("hi","hindi","hi-in"):
                text = prepare_local_speech(text, requested)
                requested = "hi-IN" if requested=="hi-in" else "hi"
            elif requested in ("en-us","en-in"):
                requested = "en-US" if requested=="en-us" else "en-IN"
            else:
                requested = "en"
            if len(text)>min(12000,config.tts_max_text_length):
                raise ValueError("Speech normalization exceeded limit")
            payload = json.dumps({
                "text":text,"language":requested,
                "preferred":config.tts_offline_voice.strip(),
                "female":bool(config.tts_prefer_female),
                "rate":max(0.5,min(2.0,config.tts_offline_rate/175)),
                "volume":max(0.0,min(1.0,config.tts_offline_volume)),
            },ensure_ascii=True)
            timeout=max(1.0,min(30.0,float(config.tts_timeout)))
            if self._persistent:
                with self._lock:
                    if self._worker is None:
                        self._worker=self._worker_factory(_worker_command(),max_response=_MAX_RESPONSE)
                    try:
                        output=self._worker.request(payload,timeout)
                        return _parse_audio(output,requested)
                    except BaseException:
                        self._worker.close()
                        self._worker=None
                        raise
            process = self._runner(_command(),input=payload+"\n",
                encoding="utf-8",capture_output=True,check=True,timeout=timeout,
                shell=False,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            return _parse_audio(process.stdout,requested)
        except Exception:
            # No raw stderr or exception chain that could contain private text.
            raise SpeechSynthesisError("WinRT synthesis failed.") from None

    def speak(self,text,language="en"):
        if not isinstance(text,str) or not text.strip() or len(text)>config.tts_max_text_length:
            raise SpeechSynthesisError("Invalid speech input.")
        with self._lock:
            start=perf_counter()
            try:
                audio=self.synthesize(text,language)
            except SpeechSynthesisError:
                logger.warning("WinRT unavailable; using local SAPI fallback.")
                return self.fallback.speak(text,language)
            synthesis=perf_counter()-start
            started=perf_counter()
            try:
                self._player(audio.wav)
            except Exception:
                # Playback may have partly happened. Never replay via SAPI.
                raise SpeechSynthesisError("WinRT playback failed.") from None
            playback=perf_counter()-started
            logger.info("WinRT speech completed | Voice: %s",audio.voice)
            return SpeechResult(backend="winrt",voice=audio.voice,
                language=audio.locale,synthesis_time=synthesis,
                playback_time=playback,audio_size=len(audio.wav))

    def close(self):
        with self._lock:
            if self._worker is not None:
                self._worker.close()
                self._worker=None
            method=getattr(self.fallback,"close",None)
            if callable(method):
                method()
