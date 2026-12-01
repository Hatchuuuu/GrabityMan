#!/usr/bin/env python3
"""
GrabityMan Environment Health & Readiness Checker (Cross-Platform).
Inspects local runtime availability without modifying anything.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def resolve_home(explicit: str = None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_home = os.environ.get("GRABITYMAN_HOME")
    if env_home:
        return Path(env_home).expanduser().resolve()
    return (Path.home() / ".grabityman").resolve()


def cmd_version(exe: str, args=None) -> str:
    path = shutil.which(exe)
    if not path:
        return ""
    try:
        res = subprocess.run([path] + (args or ["--version"]), capture_output=True, text=True, timeout=8)
        out = (res.stdout or res.stderr or "").strip().splitlines()
        return out[0] if out else "found"
    except Exception:
        return "found"


def find_blender() -> str:
    env_b = os.environ.get("BLENDER_BIN")
    if env_b and Path(env_b).exists():
        return str(Path(env_b).resolve())
    w = shutil.which("blender")
    if w:
        return w
    if platform.system() == "Windows":
        base = Path(r"C:\Program Files\Blender Foundation")
        if base.exists():
            hits = sorted(base.glob("Blender */blender.exe"), reverse=True)
            if hits:
                return str(hits[0])
    elif platform.system() == "Darwin":
        p = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        if p.exists():
            return str(p)
    return ""


def find_rhubarb(home: Path) -> str:
    exe_name = "rhubarb.exe" if platform.system() == "Windows" else "rhubarb"
    candidates = list((home / "tools" / "rhubarb").rglob(exe_name)) if (home / "tools" / "rhubarb").exists() else []
    if candidates:
        return str(candidates[0])
    w = shutil.which("rhubarb")
    return w or ""


def check_venv_python(home: Path) -> Path:
    if platform.system() == "Windows":
        p = home / ".venv" / "Scripts" / "python.exe"
    else:
        p = home / ".venv" / "bin" / "python"
    return p if p.exists() else None


def probe_python_modules(py_exe: Path) -> dict:
    probe = (
        "import json, importlib.util;"
        "mods=['torch','qwen_tts','whisperx','kokoro_onnx','soundfile','scipy','numpy'];"
        "res={m: bool(importlib.util.find_spec(m)) for m in mods};"
        "cuda=False; gpu=''; vram_gb=0.0;"
        "\ntry:\n"
        "  import torch\n"
        "  cuda=bool(torch.cuda.is_available())\n"
        "  if cuda:\n"
        "    gpu=torch.cuda.get_device_name(0)\n"
        "    vram_gb=round(torch.cuda.get_device_properties(0).total_memory/(1024**3), 2)\n"
        "except Exception: pass\n"
        "print(json.dumps({'modules': res, 'cuda': cuda, 'gpu': gpu, 'vram_gb': vram_gb}))"
    )
    try:
        r = subprocess.run([str(py_exe), "-c", probe], capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        pass
    return {"modules": {}, "cuda": False, "gpu": "", "vram_gb": 0.0}


def check_environment(home: Path) -> dict:
    venv_py = check_venv_python(home)
    py_probe = probe_python_modules(venv_py) if venv_py else {"modules": {}, "cuda": False, "gpu": "", "vram_gb": 0.0}

    hf_bin = home / "node_modules" / ".bin" / ("hyperframes.cmd" if platform.system() == "Windows" else "hyperframes")
    three_mod = home / "node_modules" / "three" / "build" / "three.module.js"
    three_core = home / "node_modules" / "three" / "build" / "three.core.js"
    kokoro_onnx = home / "models" / "kokoro" / "kokoro-v1.0.onnx"
    kokoro_voices = home / "models" / "kokoro" / "voices-v1.0.bin"
    qwen_custom = home / "models" / "qwen3-tts-1.7b-customvoice"
    qwen_base = home / "models" / "qwen3-tts-1.7b-base"
    rhubarb = find_rhubarb(home)

    impeccable_paths = [
        Path.home() / ".agents" / "skills" / "impeccable" / "SKILL.md",
        Path.home() / ".gemini" / "config" / "skills" / "impeccable" / "SKILL.md",
    ]
    impeccable_installed = any(p.exists() for p in impeccable_paths)

    ffmpeg_ver = cmd_version("ffmpeg", ["-version"])
    node_ver = cmd_version("node", ["--version"])
    blender_bin = find_blender()
    blender_ver = ""
    if blender_bin:
        try:
            br = subprocess.run([blender_bin, "--version"], capture_output=True, text=True, timeout=8)
            lines = (br.stdout or "").strip().splitlines()
            blender_ver = lines[0] if lines else blender_bin
        except Exception:
            blender_ver = blender_bin

    lite_ready = bool(
        ffmpeg_ver
        and node_ver
        and hf_bin.exists()
        and three_mod.exists()
        and three_core.exists()
        and rhubarb
        and venv_py
        and kokoro_onnx.exists()
        and kokoro_voices.exists()
        and py_probe["modules"].get("kokoro_onnx")
    )

    full_ready = bool(
        ffmpeg_ver
        and node_ver
        and hf_bin.exists()
        and three_mod.exists()
        and three_core.exists()
        and rhubarb
        and venv_py
        and qwen_custom.exists()
        and any(qwen_custom.glob("*.safetensors"))
        and py_probe["modules"].get("qwen_tts")
        and py_probe["modules"].get("whisperx")
    )

    tier_active = "full" if full_ready else ("lite" if lite_ready else "not_installed")

    return {
        "home": str(home),
        "os": platform.system(),
        "tier_ready": tier_active,
        "ready": lite_ready or full_ready,
        "system": {
            "python": platform.python_version(),
            "node": node_ver,
            "ffmpeg": ffmpeg_ver,
            "blender": blender_ver,
            "gpu": py_probe["gpu"],
            "cuda": py_probe["cuda"],
            "vram_gb": py_probe["vram_gb"],
        },
        "components": {
            "venv": str(venv_py) if venv_py else "",
            "hyperframes": hf_bin.exists(),
            "three_js": three_mod.exists() and three_core.exists(),
            "blender_v5_rickstyle": bool(blender_bin),
            "rhubarb": bool(rhubarb),
            "kokoro_weights": kokoro_onnx.exists() and kokoro_voices.exists(),
            "qwen_customvoice_weights": qwen_custom.exists() and any(qwen_custom.glob("*.safetensors")),
            "qwen_base_weights": qwen_base.exists() and any(qwen_base.glob("*.safetensors")),
            "impeccable_skill": impeccable_installed,
            "python_modules": py_probe["modules"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Check GrabityMan local studio environment readiness.")
    parser.add_argument("--home", default=None, help="Path to GrabityMan runtime directory (default: ~/.grabityman)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON report")
    args = parser.parse_args()

    home = resolve_home(args.home)
    report = check_environment(home)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"GrabityMan Runtime Home : {report['home']}")
        print(f"Detected Tier           : {report['tier_ready'].upper()}")
        print(f"System                  : {report['os']} | Python {report['system']['python']} | Node {report['system']['node'] or 'MISSING'}")
        print(f"FFmpeg                  : {report['system']['ffmpeg'] or 'MISSING'}")
        if report["system"]["cuda"]:
            print(f"GPU                     : {report['system']['gpu']} ({report['system']['vram_gb']} GB VRAM)")
        else:
            print("GPU                     : CPU mode (Lite Laptop Tier recommended)")
        print("Components:")
        for k, v in report["components"].items():
            if k == "python_modules":
                continue
            mark = "OK" if v else "MISSING"
            print(f"  - {k:26s}: {mark}")

    sys.exit(0 if report["ready"] else 1)


if __name__ == "__main__":
    main()
