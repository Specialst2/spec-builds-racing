"""Rebuild the Spec Builds V8 banks with Python, numpy, scipy and soundfile.

All waveforms start from mathematical pulses, oscillators and seeded noise.
Run python scripts/audio/synth_spec_v8.py from any working directory.
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from synth_f1_2025_bank import RATE, circular_filter, level_loop, resonant_formants, rms


OUTPUT = Path(__file__).resolve().parents[2] / "public/spec-builds/engines"
SECONDS = 1.6


def engine(rpm, view, layer, hybrid):
    # Close the loop on whole 720-degree cycles at the requested firing frequency.
    cycles = round(SECONDS * rpm / 120)
    samples = round(cycles * RATE * 120 / rpm)
    phase = np.arange(samples) * cycles / samples
    loaded = layer == "on"
    inside = view == "int"
    # A cross-plane V8 fires unevenly in each exhaust manifold. The prototype
    # alternates banks on its flat crank, and the turbines soften the pulse attack.
    banks = (0, 1, 0, 1, 0, 1, 0, 1) if hybrid else (0, 1, 0, 1, 1, 0, 1, 0)
    signal = np.zeros(samples)
    for cylinder, bank in enumerate(banks):
        delay = bank * (0.006 if hybrid else 0.012)
        pulse = (phase - cylinder / 8 - delay) % 1
        width = (0.021 if hybrid else 0.014) * (1 if loaded else 1.3)
        signal += (1 - 0.27 * bank) * (np.exp(-pulse / width) - np.exp(-pulse / (width * 0.15)))
    rng = np.random.default_rng(rpm + 37 * inside + 173 * hybrid + 7 * loaded)
    exhaust = [(170, 1.1, 0.9), (480, 1.5, 1.1), (1100, 1.4, 0.8)]
    intake = [(330, 1.2, 0.9), (900, 1.8, 1.3), (1800, 1.8, 0.65)]
    formants = intake if hybrid else exhaust
    cutoff = (2400 if hybrid else 3800) * (1 if loaded else 0.65) * (0.60 if inside else 1)
    signal += rng.normal(0, 0.035 if loaded else 0.018, samples) * (0.3 + signal)
    signal = circular_filter(signal, lambda hz: resonant_formants(hz, formants) / (1 + (hz / cutoff) ** 3))
    return level_loop(signal, (0.165 if loaded else 0.11) + rpm / 180000)


def write_loop(folder, name, wave, **parameters):
    filename = name + ".ogg"
    sf.write(folder / filename, wave, RATE, format="OGG", subtype="VORBIS")
    return dict(file=filename, channels=1, rms=round(rms(wave), 4), **parameters)


def build(car, rpms, hybrid):
    folder = OUTPUT / car
    folder.mkdir(parents=True, exist_ok=True)
    throttle_curve = [[0, 0], [0.15, 0.32], [0.5, 0.79], [1, 1]]
    manifest = dict(source="Spec Builds original synthesis (scripts/audio/synth_spec_v8.py)",
                    license="AGPL-3.0-or-later", sampleRate=RATE, loopSeconds=SECONDS,
                    engine={}, throttleCurve=dict(ext=throttle_curve, int=throttle_curve),
                    turbo=[], transmission=[], oneshots=[], shift=dict(style="sequential", cutS=0.035))
    for view in ("ext", "int"):
        manifest["engine"][view] = [
            write_loop(folder, f"engine_{view}_{layer}_{rpm}", engine(rpm, view, layer, hybrid), rpm=rpm, layer=layer)
            for layer in ("on", "off") for rpm in rpms
        ]
    # Gear mesh and electric motor tones rise with the actual road speed and ERS power.
    t = np.arange(round(SECONDS * RATE)) / RATE
    for layer, hz in (("on", 620), ("off", 650)):
        tone = np.sin(2 * np.pi * hz * t) + 0.29 * np.sin(4 * np.pi * hz * t)
        manifest["transmission"].append(write_loop(folder, "gears_" + layer, level_loop(tone, 0.038),
                                                   drivetrainSpeed=150, layer=layer))
    if hybrid:
        motor = np.sin(2 * np.pi * 1170 * t) * (1 + 0.21 * np.cos(2 * np.pi * 90 * t))
        manifest["mgu"] = write_loop(folder, "motor", level_loop(motor, 0.08), baseRpm=6000, fullKw=50,
                                     gain=dict(int=0.46, ext=0.20))
        rng = np.random.default_rng(963)
        for layer in ("on", "off"):
            rush = circular_filter(rng.normal(size=len(t)), lambda hz: np.exp(-((hz - 2900) / 950) ** 2))
            whistle = np.sin(2 * np.pi * 2350 * t) * (0.08 if layer == "on" else 0.03)
            manifest["turbo"].append(write_loop(folder, "turbo_" + layer, level_loop(rush + whistle, 0.045),
                                                boost=1.1, layer=layer))
    for role, start_hz, duration in (("gear_up", 205, 0.10), ("gear_down", 160, 0.14), ("limiter", 480, 0.40)):
        t = np.arange(round(duration * RATE)) / RATE
        freq = start_hz * (1.18 if hybrid else 1)
        wave = (np.sin(2 * np.pi * (freq * t - 0.35 * freq * t**2 / duration))
                + 0.2 * np.sin(2 * np.pi * 2.8 * freq * t))
        if role == "limiter":
            wave *= 0.5 + 0.5 * np.tanh(4 * np.sin(2 * np.pi * 20 * t))
        wave *= np.minimum(1, t / 0.003) * np.exp(-4 * t / duration) * np.minimum(1, (duration - t) / 0.012)
        wave *= 0.73 / np.max(np.abs(wave))
        sf.write(folder / (role + ".ogg"), wave, RATE, format="OGG", subtype="VORBIS")
        manifest["oneshots"].append(dict(file=role + ".ogg", role=role, channels=1, seconds=duration, peak=0.73))
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build("amg-gt3", (2100, 3600, 5200, 6600, 7450), hybrid=False)
    build("lc-lmdh", (2000, 3600, 5400, 7000, 8300), hybrid=True)
