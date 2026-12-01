#!/usr/bin/env python3
"""
GrabityMan Unified Local Voice Engine (Portable — Zero Hardcoded Paths).
Supports:
  - Full Studio GPU Tier: Qwen3-TTS 1.7B CustomVoice (with acting instruct) & Qwen3-TTS Base (voice clone)
  - Lite Laptop CPU Tier: Kokoro ONNX v1.0 (fast, natural local neural speech on any Windows/Mac/Linux CPU)

Resolves weights automatically from GRABITYMAN_HOME (defaults to ~/.grabityman).
"""
import argparse
import gc
import os
from pathlib import Path
from typing import List, Optional, Tuple

import soundfile as sf

# Native English presets strictly recommended for English narrators in Qwen3-TTS CustomVoice
SAFE_ENGLISH_NARRATOR_SPEAKERS = {"aiden", "ryan"}
BANNED_ENGLISH_NARRATOR_SPEAKERS = {"eric", "dylan", "uncle_fu", "ono_anna", "sohee"}


def get_grabityman_home() -> Path:
    env = os.environ.get("GRABITYMAN_HOME")
    return Path(env).expanduser().resolve() if env else (Path.home() / ".grabityman").resolve()


class KokoroVoiceEngine:
    """Fast local CPU neural TTS engine (Lite Laptop Tier)."""

    DEFAULT_VOICES = {
        "narrator": "am_michael",
        "hero": "am_adam",
        "sidekick": "af_bella",
        "female": "af_heart",
        "british": "bm_george",
    }

    def __init__(self, model_dir: Optional[Path] = None):
        from kokoro_onnx import Kokoro

        models_root = Path(model_dir) if model_dir else (get_grabityman_home() / "models" / "kokoro")
        model_file = models_root / "kokoro-v1.0.onnx"
        voices_file = models_root / "voices-v1.0.bin"
        if not model_file.exists() or not voices_file.exists():
            raise FileNotFoundError(
                f"Kokoro ONNX weights not found in {models_root}. Run GrabityMan setup first."
            )
        self.kokoro = Kokoro(str(model_file), str(voices_file))

    def synthesize(
        self,
        text: str,
        out_wav: Path,
        speaker: str = "am_michael",
        speed: float = 1.02,
        lang: str = "en-us",
    ) -> Tuple[Path, int, float]:
        out_wav = Path(out_wav)
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        resolved = self.DEFAULT_VOICES.get(speaker.lower(), speaker)
        if "_" not in resolved:
            resolved = "am_michael"
        samples, sr = self.kokoro.create(text, voice=resolved, speed=speed, lang=lang)
        sf.write(str(out_wav), samples, sr)
        return out_wav, int(sr), len(samples) / float(sr)

    def synthesize_batch(
        self,
        items: List[Tuple[str, str, str, Path]],
        language: str = "English",
    ) -> List[Tuple[Path, int, float]]:
        lang_code = "en-us" if language.lower().startswith("en") else "en-us"
        results = []
        for text, speaker, _instruct, out_wav in items:
            results.append(self.synthesize(text=text, out_wav=out_wav, speaker=speaker, lang=lang_code))
        return results

    def unload(self) -> None:
        del self.kokoro
        gc.collect()


class QwenCustomVoiceEngine:
    """Expressive acting & instruction-controlled TTS using Qwen3-TTS 1.7B CustomVoice (Full Studio Tier)."""

    def __init__(self, model_path: Optional[Path] = None, device: str = "cuda:0"):
        import torch
        from qwen_tts import Qwen3TTSModel

        self._torch = torch
        self.model_path = Path(model_path) if model_path else (get_grabityman_home() / "models" / "qwen3-tts-1.7b-customvoice")
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Qwen3-TTS CustomVoice weights not found at {self.model_path}. Run GrabityMan Full Studio setup first."
            )
        use_cuda = device.startswith("cuda") and torch.cuda.is_available()
        self.device = device if use_cuda else "cpu"
        dtype = (
            torch.bfloat16
            if (use_cuda and torch.cuda.is_bf16_supported())
            else (torch.float16 if use_cuda else torch.float32)
        )
        self.model = Qwen3TTSModel.from_pretrained(
            str(self.model_path),
            device_map=self.device,
            dtype=dtype,
            attn_implementation="sdpa",
        )

    def get_supported_speakers(self):
        fn = getattr(self.model.model, "get_supported_speakers", None)
        return fn() if callable(fn) else []

    def synthesize_batch(
        self,
        items: List[Tuple[str, str, str, Path]],
        language: str = "English",
        batch_size: int = 3,
    ) -> List[Tuple[Path, int, float]]:
        supported = self.get_supported_speakers()
        speaker_lookup = {str(s).lower(): str(s) for s in (supported or [])}
        prepared = []
        for text, speaker, instruct, out_wav in items:
            out_wav = Path(out_wav)
            out_wav.parent.mkdir(parents=True, exist_ok=True)
            spk_key = speaker.lower()
            if language.lower().startswith("en") and spk_key in BANNED_ENGLISH_NARRATOR_SPEAKERS:
                spk_key = "aiden"
            resolved_spk = speaker_lookup.get(spk_key, speaker_lookup.get("aiden", speaker))
            prepared.append((
                text,
                resolved_spk,
                instruct or "Warm, lively, clear expressive storytelling voice",
                out_wav,
            ))

        results = []
        bs = max(1, int(batch_size))
        idx = 0
        while idx < len(prepared):
            chunk = prepared[idx:idx + bs]
            try:
                if len(chunk) > 1:
                    wavs, sr = self.model.generate_custom_voice(
                        text=[c[0] for c in chunk],
                        language=[language] * len(chunk),
                        speaker=[c[1] for c in chunk],
                        instruct=[c[2] for c in chunk],
                    )
                else:
                    c = chunk[0]
                    wavs, sr = self.model.generate_custom_voice(
                        text=c[0], language=language, speaker=c[1], instruct=c[2],
                    )
                for (_, _, _, out_wav), audio in zip(chunk, wavs):
                    sf.write(str(out_wav), audio, sr)
                    results.append((out_wav, int(sr), len(audio) / float(sr)))
            except Exception:
                # Safe automatic fallback to batch_size=1 if 6GB GPU hits VRAM peak on long lines!
                if self._torch.cuda.is_available():
                    self._torch.cuda.empty_cache()
                for text, resolved_spk, inst, out_wav in chunk:
                    wavs, sr = self.model.generate_custom_voice(
                        text=text, language=language, speaker=resolved_spk, instruct=inst,
                    )
                    audio = wavs[0]
                    sf.write(str(out_wav), audio, sr)
                    results.append((out_wav, int(sr), len(audio) / float(sr)))
            idx += bs
        return results

    def unload(self) -> None:
        """Always call before WhisperX to avoid GPU VRAM contention on 6 GB GPUs."""
        del self.model
        gc.collect()
        if self._torch.cuda.is_available():
            self._torch.cuda.empty_cache()


def create_voice_engine(engine: str = "auto", home: Optional[Path] = None):
    root = Path(home) if home else get_grabityman_home()
    qwen_dir = root / "models" / "qwen3-tts-1.7b-customvoice"
    kokoro_dir = root / "models" / "kokoro"

    if engine == "qwen_custom":
        return QwenCustomVoiceEngine(model_path=qwen_dir)
    if engine == "kokoro":
        return KokoroVoiceEngine(model_dir=kokoro_dir)

    # Auto mode: prefer Qwen3-TTS CustomVoice if weights + CUDA GPU are present, otherwise Kokoro CPU
    try:
        import torch
        if torch.cuda.is_available() and qwen_dir.exists() and any(qwen_dir.glob("*.safetensors")):
            return QwenCustomVoiceEngine(model_path=qwen_dir)
    except Exception:
        pass
    return KokoroVoiceEngine(model_dir=kokoro_dir)


def main():
    parser = argparse.ArgumentParser(description="GrabityMan Unified Voice Synthesizer")
    parser.add_argument("--engine", default="auto", choices=["auto", "qwen_custom", "kokoro"])
    parser.add_argument("--text", required=True)
    parser.add_argument("--speaker", default="aiden")
    parser.add_argument("--instruct", default="Lively, charismatic, clear expressive storyteller")
    parser.add_argument("--language", default="English")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    eng = create_voice_engine(args.engine)
    try:
        res = eng.synthesize_batch([(args.text, args.speaker, args.instruct, Path(args.out))], language=args.language)
        wav_path, sr, dur = res[0]
        print(f"Synthesized {wav_path} ({sr} Hz, {dur:.2f}s)")
    finally:
        eng.unload()


if __name__ == "__main__":
    main()
