#!/usr/bin/env python3
"""Music production analyzer — extracts visual and numerical production data from audio files."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal as scipy_signal
from scipy.ndimage import uniform_filter1d


# ── Globals ──────────────────────────────────────────────────────────────────

FIGURE_DPI = 150
FIGURE_SIZE = (16, 8)
DARK_BG = "#0d1117"
TEXT_COLOR = "#e6edf3"
ACCENT_COLOR = "#58a6ff"

plt.rcParams.update({
    "figure.facecolor": DARK_BG,
    "axes.facecolor": DARK_BG,
    "axes.edgecolor": TEXT_COLOR,
    "axes.labelcolor": TEXT_COLOR,
    "xtick.color": TEXT_COLOR,
    "ytick.color": TEXT_COLOR,
    "text.color": TEXT_COLOR,
    "font.size": 12,
})


# ── Utilities ────────────────────────────────────────────────────────────────

def time_format(seconds):
    """Convert seconds to MM:SS.ms string."""
    m, s = divmod(seconds, 60)
    return f"{int(m)}:{s:05.2f}"


def load_audio(path, sr=44100):
    """Load audio file, return mono and stereo versions.

    sr=44100 so frequency-balance covers the real top octave (Suno masters are 44.1k).
    At the old 22050 default, Nyquist was 11k so 'air (12-20k)' always read -100 (an artifact,
    not the master). ponytail: 44.1k roughly doubles FFT work but analysis is on-demand now."""
    print(f"  Loading {path}...")
    y_mono, sr_out = librosa.load(path, sr=sr, mono=True)
    y_stereo, _ = librosa.load(path, sr=sr, mono=False)
    if y_stereo.ndim == 1:
        y_stereo = np.stack([y_stereo, y_stereo])
    duration = librosa.get_duration(y=y_mono, sr=sr_out)
    print(f"  Loaded: {duration:.1f}s, sr={sr_out}")
    return y_mono, y_stereo, sr_out, duration


def save_figure(fig, path):
    """Save figure and close."""
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches="tight", facecolor=DARK_BG)
    plt.close(fig)
    print(f"  Saved: {path}")


# ── BPM & Key Detection ─────────────────────────────────────────────────────

KEY_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def detect_bpm_key(y, sr):
    """Detect BPM and musical key."""
    print("  Detecting BPM and key...")
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    if hasattr(tempo, "__len__"):
        tempo = float(tempo[0])
    else:
        tempo = float(tempo)

    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = chroma.mean(axis=1)

    # Krumhansl-Schmuckler key profiles
    major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

    best_corr = -1
    best_key = "C"
    best_mode = "major"

    for i in range(12):
        rolled = np.roll(chroma_mean, -i)
        corr_maj = np.corrcoef(rolled, major_profile)[0, 1]
        corr_min = np.corrcoef(rolled, minor_profile)[0, 1]
        if corr_maj > best_corr:
            best_corr = corr_maj
            best_key = KEY_NAMES[i]
            best_mode = "major"
        if corr_min > best_corr:
            best_corr = corr_min
            best_key = KEY_NAMES[i]
            best_mode = "minor"

    return tempo, f"{best_key} {best_mode}"


# ── Spectrogram Generation ───────────────────────────────────────────────────

def generate_spectrogram(y, sr, output_path, title="Full Mix Spectrogram"):
    """Generate mel spectrogram PNG."""
    print(f"  Generating spectrogram: {title}...")
    fig, ax = plt.subplots(1, 1, figsize=FIGURE_SIZE)

    S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, fmax=sr // 2)
    S_db = librosa.power_to_db(S, ref=np.max)

    img = librosa.display.specshow(S_db, sr=sr, x_axis="time", y_axis="mel",
                                    ax=ax, cmap="magma")
    fig.colorbar(img, ax=ax, format="%+2.0f dB", label="Power (dB)")
    ax.set_title(title, fontsize=16, fontweight="bold")
    ax.set_xlabel("Time")
    ax.set_ylabel("Frequency (Hz)")

    save_figure(fig, output_path)


# ── Stem Separation (Demucs) ────────────────────────────────────────────────

def separate_stems(audio_path, output_dir):
    """Run demucs stem separation, return path to vocal stem."""
    print("  Running stem separation (this takes a few minutes)...")
    tmp_dir = tempfile.mkdtemp(prefix="demucs_")

    try:
        # Route demucs to the Apple GPU (MPS) if present — on CPU the htdemucs model
        # runs >10min/track and hits the timeout, which zeroed out all vocal analysis.
        device = "cpu"
        try:
            import torch
            if torch.backends.mps.is_available():
                device = "mps"
            elif torch.cuda.is_available():
                device = "cuda"
        except Exception:
            pass
        cmd = [
            sys.executable, "-m", "demucs",
            "--two-stems", "vocals",
            "-d", device,
            "-o", tmp_dir,
            "--mp3",
            str(audio_path)
        ]
        print(f"  demucs device: {device}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        if result.returncode != 0:
            print(f"  Demucs stderr: {result.stderr}")
            # Try to find output anyway

        # Find the vocals file
        stem_name = Path(audio_path).stem
        vocals_patterns = [
            os.path.join(tmp_dir, "htdemucs", stem_name, "vocals.mp3"),
            os.path.join(tmp_dir, "htdemucs", stem_name, "vocals.wav"),
        ]

        # Search more broadly if not found
        vocals_path = None
        for p in vocals_patterns:
            if os.path.exists(p):
                vocals_path = p
                break

        if vocals_path is None:
            # Search recursively
            for root, dirs, files in os.walk(tmp_dir):
                for f in files:
                    if "vocal" in f.lower():
                        vocals_path = os.path.join(root, f)
                        break
                if vocals_path:
                    break

        if vocals_path is None:
            print("  WARNING: Could not find vocal stem. Skipping vocal analysis.")
            return None, None, tmp_dir

        # Also find the no_vocals (instrumental) stem
        no_vocals_path = None
        no_vocals_patterns = [
            os.path.join(tmp_dir, "htdemucs", stem_name, "no_vocals.mp3"),
            os.path.join(tmp_dir, "htdemucs", stem_name, "no_vocals.wav"),
        ]
        for p in no_vocals_patterns:
            if os.path.exists(p):
                no_vocals_path = p
                break

        print(f"  Vocal stem found: {vocals_path}")
        return vocals_path, no_vocals_path, tmp_dir

    except subprocess.TimeoutExpired:
        print("  ERROR: Demucs timed out after 10 minutes.")
        return None, None, tmp_dir


# ── Vocal Event Analysis ─────────────────────────────────────────────────────

def analyze_vocal_events(y_vocals, sr, output_path, duration):
    """Detect vocal events: main vocal, adlibs, doubles, silence."""
    print("  Analyzing vocal events...")

    hop_length = 512
    frame_length = 2048

    # RMS energy envelope
    rms = librosa.feature.rms(y=y_vocals, frame_length=frame_length, hop_length=hop_length)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)

    # Onset detection
    onset_env = librosa.onset.onset_strength(y=y_vocals, sr=sr, hop_length=hop_length)
    onsets = librosa.onset.onset_detect(y=y_vocals, sr=sr, hop_length=hop_length,
                                         onset_envelope=onset_env, backtrack=True)
    onset_times = librosa.frames_to_time(onsets, sr=sr, hop_length=hop_length)

    # Spectral centroid (helps distinguish main vs adlib — adlibs often higher pitched or different timbre)
    spectral_centroid = librosa.feature.spectral_centroid(y=y_vocals, sr=sr, hop_length=hop_length)[0]

    # Spectral bandwidth
    spectral_bw = librosa.feature.spectral_bandwidth(y=y_vocals, sr=sr, hop_length=hop_length)[0]

    # Classify regions
    rms_threshold = np.percentile(rms[rms > 0], 25) if np.any(rms > 0) else 0.001
    rms_high = np.percentile(rms[rms > rms_threshold], 70) if np.any(rms > rms_threshold) else rms_threshold * 2

    events = []
    window_size = int(0.5 * sr / hop_length)  # 500ms windows

    for i in range(0, len(rms), window_size):
        chunk_rms = rms[i:i + window_size]
        chunk_sc = spectral_centroid[i:i + window_size]
        t_start = times[i] if i < len(times) else duration
        t_end = times[min(i + window_size, len(times) - 1)] if (i + window_size) < len(times) else duration

        mean_rms = chunk_rms.mean()
        mean_sc = chunk_sc.mean() if len(chunk_sc) > 0 else 0

        if mean_rms < rms_threshold:
            event_type = "silence"
        elif mean_rms < rms_high * 0.5:
            event_type = "adlib"
        else:
            event_type = "main_vocal"

        events.append({
            "start": round(float(t_start), 2),
            "end": round(float(t_end), 2),
            "type": event_type,
            "energy_db": round(float(20 * np.log10(mean_rms + 1e-10)), 1),
            "spectral_centroid_hz": round(float(mean_sc), 0),
        })

    # Merge consecutive same-type events
    merged = []
    for e in events:
        if merged and merged[-1]["type"] == e["type"]:
            merged[-1]["end"] = e["end"]
            merged[-1]["energy_db"] = max(merged[-1]["energy_db"], e["energy_db"])
        else:
            merged.append(e)

    # Plot
    fig, axes = plt.subplots(3, 1, figsize=FIGURE_SIZE, sharex=True)

    # RMS envelope
    axes[0].plot(times, rms, color=ACCENT_COLOR, linewidth=0.8)
    axes[0].axhline(y=rms_threshold, color="#f85149", linestyle="--", alpha=0.7, label="Silence threshold")
    axes[0].axhline(y=rms_high * 0.5, color="#f0883e", linestyle="--", alpha=0.7, label="Adlib threshold")
    axes[0].set_ylabel("RMS Energy")
    axes[0].set_title("Vocal Event Timeline", fontsize=16, fontweight="bold")
    axes[0].legend(fontsize=9)

    # Spectral centroid
    axes[1].plot(times[:len(spectral_centroid)], spectral_centroid, color="#7ee787", linewidth=0.8)
    axes[1].set_ylabel("Spectral Centroid (Hz)")

    # Event regions
    color_map = {"silence": "#30363d", "main_vocal": ACCENT_COLOR, "adlib": "#f0883e"}
    for e in merged:
        axes[2].axvspan(e["start"], e["end"], color=color_map.get(e["type"], "#30363d"), alpha=0.6)
    axes[2].set_ylabel("Event Type")
    axes[2].set_xlabel("Time (s)")
    axes[2].set_yticks([])

    # Add legend for event types
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=ACCENT_COLOR, alpha=0.6, label="Main Vocal"),
        Patch(facecolor="#f0883e", alpha=0.6, label="Adlib / Layer"),
        Patch(facecolor="#30363d", alpha=0.6, label="Silence"),
    ]
    axes[2].legend(handles=legend_elements, fontsize=9)

    # Mark onsets
    for t in onset_times:
        axes[0].axvline(x=t, color="#f85149", alpha=0.2, linewidth=0.5)

    plt.tight_layout()
    save_figure(fig, output_path)

    return merged, onset_times.tolist()


# ── Stereo Width Analysis ────────────────────────────────────────────────────

def analyze_stereo_width(y_stereo, sr, output_path):
    """Analyze stereo width using mid/side technique."""
    print("  Analyzing stereo width...")

    left = y_stereo[0]
    right = y_stereo[1]
    mid = (left + right) / 2.0
    side = (left - right) / 2.0

    hop_length = 512
    frame_length = 2048

    rms_mid = librosa.feature.rms(y=mid, frame_length=frame_length, hop_length=hop_length)[0]
    rms_side = librosa.feature.rms(y=side, frame_length=frame_length, hop_length=hop_length)[0]

    # Width = ratio of side to total energy
    total = rms_mid + rms_side + 1e-10
    width = rms_side / total
    times = librosa.frames_to_time(np.arange(len(width)), sr=sr, hop_length=hop_length)

    # Correlation between left and right (1 = mono, 0 = uncorrelated, -1 = out of phase)
    window_samples = int(0.1 * sr)  # 100ms windows
    correlations = []
    corr_times = []
    for i in range(0, min(len(left), len(right)) - window_samples, window_samples):
        l_win = left[i:i + window_samples]
        r_win = right[i:i + window_samples]
        if np.std(l_win) > 1e-10 and np.std(r_win) > 1e-10:
            corr = np.corrcoef(l_win, r_win)[0, 1]
        else:
            corr = 1.0
        correlations.append(corr)
        corr_times.append(i / sr)

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=FIGURE_SIZE, sharex=True)

    axes[0].fill_between(times, width, color=ACCENT_COLOR, alpha=0.6)
    axes[0].plot(times, width, color=ACCENT_COLOR, linewidth=0.8)
    axes[0].set_ylabel("Stereo Width")
    axes[0].set_title("Stereo Field Analysis", fontsize=16, fontweight="bold")
    axes[0].set_ylim(0, 1)

    axes[1].plot(corr_times, correlations, color="#7ee787", linewidth=0.8)
    axes[1].axhline(y=0, color="#f85149", linestyle="--", alpha=0.5)
    axes[1].set_ylabel("L/R Correlation")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylim(-1, 1)

    plt.tight_layout()
    save_figure(fig, output_path)

    return {
        "mean_width": round(float(np.mean(width)), 3),
        "max_width": round(float(np.max(width)), 3),
        "mean_correlation": round(float(np.mean(correlations)), 3),
    }


# ── Vocal Effects Analysis ───────────────────────────────────────────────────

def analyze_vocal_effects(y_vocals, y_full, sr):
    """Analyze vocal effects: pitch correction, reverb, delay, vocoder."""
    print("  Analyzing vocal effects...")

    results = {}

    # ── Pitch correction detection ──
    # Use pyin for pitch tracking
    f0, voiced_flag, voiced_prob = librosa.pyin(
        y_vocals, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C7"),
        sr=sr
    )

    # Measure pitch "snap" — how close to exact semitones
    if f0 is not None and np.any(~np.isnan(f0)):
        valid_f0 = f0[~np.isnan(f0)]
        if len(valid_f0) > 0:
            # Convert to cents relative to nearest semitone
            midi = librosa.hz_to_midi(valid_f0)
            cents_deviation = (midi - np.round(midi)) * 100  # cents from nearest note
            # Pitch correction score: low deviation = heavy correction
            # Natural singing: std ~20-40 cents, autotune: std ~5-10 cents
            pitch_std = float(np.std(cents_deviation))
            # Normalize: 0 = natural (40+ cents std), 1 = heavy autotune (< 5 cents std)
            pitch_correction_score = max(0, min(1, 1 - (pitch_std - 5) / 35))
            results["pitch_correction_score"] = round(pitch_correction_score, 2)
            results["pitch_deviation_cents_std"] = round(pitch_std, 1)
        else:
            results["pitch_correction_score"] = 0.0
            results["pitch_deviation_cents_std"] = 0.0
    else:
        results["pitch_correction_score"] = 0.0
        results["pitch_deviation_cents_std"] = 0.0

    # ── Reverb estimation ──
    # Compare energy decay after vocal offsets
    hop = 512
    rms = librosa.feature.rms(y=y_vocals, hop_length=hop)[0]
    onsets = librosa.onset.onset_detect(y=y_vocals, sr=sr, hop_length=hop, backtrack=True)

    # Find offsets (where RMS drops below threshold after being above)
    threshold = np.percentile(rms[rms > 0], 30) if np.any(rms > 0) else 0.001
    decay_times = []

    above = rms > threshold
    for i in range(1, len(above)):
        if above[i - 1] and not above[i]:
            # Found an offset, measure how long until energy drops to -20dB
            offset_energy = rms[i - 1]
            target = offset_energy * 0.1  # -20dB
            for j in range(i, min(i + int(3 * sr / hop), len(rms))):
                if rms[j] < target:
                    decay_frames = j - i
                    decay_time_ms = decay_frames * hop / sr * 1000
                    decay_times.append(decay_time_ms)
                    break

    if decay_times:
        results["reverb_decay_mean_ms"] = round(float(np.mean(decay_times)), 0)
        results["reverb_decay_max_ms"] = round(float(np.max(decay_times)), 0)
        results["reverb_detected"] = float(np.mean(decay_times)) > 100
    else:
        results["reverb_decay_mean_ms"] = 0
        results["reverb_decay_max_ms"] = 0
        results["reverb_detected"] = False

    # ── Delay detection ──
    # Autocorrelation of vocal envelope — periodic peaks suggest delay
    if len(rms) > 100:
        rms_centered = rms - np.mean(rms)
        autocorr = np.correlate(rms_centered, rms_centered, mode="full")
        autocorr = autocorr[len(autocorr) // 2:]
        if autocorr[0] != 0:
            autocorr = autocorr / autocorr[0]

        # Look for peaks in autocorrelation (skip the first peak which is always 1.0)
        min_lag = int(0.1 * sr / hop)  # 100ms minimum
        max_lag = int(1.0 * sr / hop)  # 1s maximum

        if max_lag < len(autocorr):
            search_region = autocorr[min_lag:max_lag]
            peaks, properties = scipy_signal.find_peaks(search_region, height=0.3, prominence=0.1)

            if len(peaks) > 0:
                best_peak = peaks[np.argmax(properties["peak_heights"])]
                delay_time_ms = (best_peak + min_lag) * hop / sr * 1000
                results["delay_detected"] = True
                results["delay_time_ms"] = round(float(delay_time_ms), 0)
            else:
                results["delay_detected"] = False
                results["delay_time_ms"] = 0
        else:
            results["delay_detected"] = False
            results["delay_time_ms"] = 0
    else:
        results["delay_detected"] = False
        results["delay_time_ms"] = 0

    # ── Vocoder detection ──
    # Vocoders produce unnaturally regular harmonic spacing
    S = np.abs(librosa.stft(y_vocals))
    spectral_flatness = librosa.feature.spectral_flatness(S=S)[0]
    mean_flatness = float(np.mean(spectral_flatness))

    # High spectral flatness + detected pitch = possible vocoder
    results["spectral_flatness"] = round(mean_flatness, 4)
    results["vocoder_likelihood"] = round(min(1.0, mean_flatness * 5), 2) if results["pitch_correction_score"] > 0.5 else 0.0

    return results


# ── Vocal Chop / Stutter Detection ──────────────────────────────────────────

def detect_vocal_chops(y_vocals, sr, output_path):
    """Detect rapid vocal chops, stutters, and glitch edits."""
    print("  Detecting vocal chops and stutters...")

    hop_length = 256  # Higher resolution for chop detection
    onset_env = librosa.onset.onset_strength(y=y_vocals, sr=sr, hop_length=hop_length)
    times = librosa.frames_to_time(np.arange(len(onset_env)), sr=sr, hop_length=hop_length)

    # Detect onsets
    onsets = librosa.onset.onset_detect(
        y=y_vocals, sr=sr, hop_length=hop_length,
        onset_envelope=onset_env, backtrack=False
    )
    onset_times = librosa.frames_to_time(onsets, sr=sr, hop_length=hop_length)

    # Find rapid onset clusters (chops = many onsets in short time)
    chop_regions = []
    if len(onset_times) > 2:
        intervals = np.diff(onset_times)
        # Chops: onsets less than 200ms apart
        chop_threshold = 0.2
        in_chop = False
        chop_start = 0

        for i, interval in enumerate(intervals):
            if interval < chop_threshold:
                if not in_chop:
                    chop_start = onset_times[i]
                    in_chop = True
            else:
                if in_chop:
                    chop_regions.append({
                        "start": round(float(chop_start), 2),
                        "end": round(float(onset_times[i]), 2),
                        "density": round(float(1.0 / np.mean(intervals[max(0, i-3):i])), 1)
                    })
                    in_chop = False
        if in_chop:
            chop_regions.append({
                "start": round(float(chop_start), 2),
                "end": round(float(onset_times[-1]), 2),
                "density": 0
            })

    # Transient density over time (sliding window)
    window_sec = 0.5
    window_frames = int(window_sec * sr / hop_length)
    density = np.zeros(len(onset_env))
    for idx in onsets:
        start = max(0, idx - window_frames // 2)
        end = min(len(density), idx + window_frames // 2)
        density[start:end] += 1

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=FIGURE_SIZE, sharex=True)

    axes[0].plot(times, onset_env, color=ACCENT_COLOR, linewidth=0.8)
    for t in onset_times:
        axes[0].axvline(x=t, color="#f85149", alpha=0.4, linewidth=0.5)
    axes[0].set_ylabel("Onset Strength")
    axes[0].set_title("Vocal Chop / Stutter Detection", fontsize=16, fontweight="bold")

    axes[1].fill_between(times[:len(density)], density[:len(times)], color="#f0883e", alpha=0.5)
    axes[1].plot(times[:len(density)], density[:len(times)], color="#f0883e", linewidth=0.8)
    for region in chop_regions:
        axes[1].axvspan(region["start"], region["end"], color="#f85149", alpha=0.3)
    axes[1].set_ylabel("Transient Density")
    axes[1].set_xlabel("Time (s)")

    plt.tight_layout()
    save_figure(fig, output_path)

    return chop_regions


# ── Harmonic Layer Count ─────────────────────────────────────────────────────

def count_harmonic_layers(y_vocals, sr, output_path):
    """Estimate number of concurrent vocal layers over time."""
    print("  Estimating harmonic layers...")

    hop_length = 512

    # Use NMF on the vocal spectrogram to estimate components
    S = np.abs(librosa.stft(y_vocals, hop_length=hop_length))

    # Try different numbers of components, measure reconstruction error
    max_components = 6
    errors = []

    from sklearn.decomposition import NMF as SkNMF

    for n in range(1, max_components + 1):
        model = SkNMF(n_components=n, max_iter=200, random_state=42)
        W = model.fit_transform(S)
        H = model.components_
        reconstruction = W @ H
        error = np.mean((S - reconstruction) ** 2)
        errors.append(error)

    # Estimate active layers over time using best decomposition
    # Use 4 components as a reasonable middle ground
    n_comp = min(4, max_components)
    model = SkNMF(n_components=n_comp, max_iter=300, random_state=42)
    W = model.fit_transform(S)
    H = model.components_

    # Count "active" components per frame
    times = librosa.frames_to_time(np.arange(H.shape[1]), sr=sr, hop_length=hop_length)

    # Normalize each component's activation
    H_norm = H / (H.max(axis=1, keepdims=True) + 1e-10)

    # A component is "active" if its activation is above a threshold
    active_threshold = 0.15
    active_counts = (H_norm > active_threshold).sum(axis=0)

    # Smooth
    from scipy.ndimage import uniform_filter1d
    active_smooth = uniform_filter1d(active_counts.astype(float), size=20)

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=FIGURE_SIZE, sharex=True)

    # Component activations
    colors = ["#58a6ff", "#7ee787", "#f0883e", "#f85149", "#d2a8ff", "#a5d6ff"]
    for i in range(n_comp):
        axes[0].plot(times, H_norm[i, :len(times)], color=colors[i % len(colors)],
                     linewidth=0.8, alpha=0.8, label=f"Layer {i+1}")
    axes[0].set_ylabel("Component Activation")
    axes[0].set_title("Harmonic Layer Analysis", fontsize=16, fontweight="bold")
    axes[0].legend(fontsize=9)

    # Active count
    axes[1].fill_between(times, active_smooth[:len(times)], color=ACCENT_COLOR, alpha=0.5)
    axes[1].plot(times, active_smooth[:len(times)], color=ACCENT_COLOR, linewidth=1)
    axes[1].set_ylabel("Active Layers")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylim(0, n_comp + 0.5)

    plt.tight_layout()
    save_figure(fig, output_path)

    return {
        "mean_layers": round(float(np.mean(active_smooth)), 1),
        "max_layers": int(np.max(active_counts)),
        "nmf_reconstruction_errors": [round(float(e), 4) for e in errors],
    }


# ── Frequency Balance ────────────────────────────────────────────────────────

def analyze_frequency_balance(y, sr, output_path):
    """Analyze energy distribution across frequency bands."""
    print("  Analyzing frequency balance...")

    S = np.abs(librosa.stft(y))
    freqs = librosa.fft_frequencies(sr=sr)

    bands = {
        "sub (20-60 Hz)": (20, 60),
        "low (60-250 Hz)": (60, 250),
        "low-mid (250-500 Hz)": (250, 500),
        "mid (500-2k Hz)": (500, 2000),
        "high-mid (2k-6k Hz)": (2000, 6000),
        "high (6k-12k Hz)": (6000, 12000),
        "air (12k-20k Hz)": (12000, 20000),
    }

    band_energies = {}
    band_timeseries = {}
    hop_length = 512
    times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop_length)

    for name, (lo, hi) in bands.items():
        mask = (freqs >= lo) & (freqs < hi)
        if np.any(mask):
            band_energy = np.mean(S[mask, :] ** 2)
            band_db = 10 * np.log10(band_energy + 1e-10)
            band_energies[name] = round(float(band_db), 1)
            band_timeseries[name] = np.mean(S[mask, :] ** 2, axis=0)
        else:
            band_energies[name] = -100.0
            band_timeseries[name] = np.zeros(S.shape[1])

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=FIGURE_SIZE)

    # Bar chart
    names = list(band_energies.keys())
    values = list(band_energies.values())
    colors = ["#f85149", "#f0883e", "#d29922", "#7ee787", "#58a6ff", "#d2a8ff", "#a5d6ff"]
    axes[0].barh(names, values, color=colors[:len(names)], alpha=0.8)
    axes[0].set_xlabel("Energy (dB)")
    axes[0].set_title("Frequency Balance", fontsize=16, fontweight="bold")

    # Time series
    for i, (name, ts) in enumerate(band_timeseries.items()):
        ts_db = 10 * np.log10(ts + 1e-10)
        smooth = uniform_filter1d(ts_db, size=50)
        axes[1].plot(times[:len(smooth)], smooth[:len(times)], color=colors[i],
                     linewidth=0.8, alpha=0.8, label=name.split(" ")[0])
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Energy (dB)")
    axes[1].legend(fontsize=8, ncol=4)

    plt.tight_layout()
    save_figure(fig, output_path)

    return band_energies


# ── Dynamics Analysis ────────────────────────────────────────────────────────

def analyze_dynamics(y, sr, output_path):
    """Analyze loudness, dynamic range, and waveform shape."""
    print("  Analyzing dynamics...")

    hop_length = 512
    frame_length = 2048

    rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
    rms_db = 20 * np.log10(rms + 1e-10)
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)

    # Peak amplitude
    peak = float(np.max(np.abs(y)))
    peak_db = 20 * np.log10(peak + 1e-10)

    # RMS stats
    rms_mean = float(np.mean(rms))
    rms_mean_db = 20 * np.log10(rms_mean + 1e-10)

    # Crest factor (peak to RMS ratio — higher = more dynamic)
    crest_factor_db = peak_db - rms_mean_db

    # Dynamic range (difference between loud and quiet RMS sections)
    rms_sorted = np.sort(rms_db[rms_db > -60])
    if len(rms_sorted) > 10:
        dynamic_range = float(rms_sorted[int(len(rms_sorted) * 0.95)] - rms_sorted[int(len(rms_sorted) * 0.05)])
    else:
        dynamic_range = 0.0

    # Plot
    fig, axes = plt.subplots(2, 1, figsize=FIGURE_SIZE, sharex=True)

    # Waveform
    waveform_times = np.linspace(0, len(y) / sr, len(y))
    axes[0].plot(waveform_times, y, color=ACCENT_COLOR, linewidth=0.1, alpha=0.5)
    axes[0].set_ylabel("Amplitude")
    axes[0].set_title("Dynamics Analysis", fontsize=16, fontweight="bold")
    axes[0].set_ylim(-1, 1)

    # RMS envelope in dB
    axes[1].fill_between(times, rms_db, -60, color=ACCENT_COLOR, alpha=0.4)
    axes[1].plot(times, rms_db, color=ACCENT_COLOR, linewidth=0.8)
    axes[1].axhline(y=rms_mean_db, color="#f0883e", linestyle="--", alpha=0.7, label=f"Mean: {rms_mean_db:.1f} dB")
    axes[1].set_ylabel("Loudness (dB)")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylim(-60, 0)
    axes[1].legend(fontsize=9)

    plt.tight_layout()
    save_figure(fig, output_path)

    return {
        "peak_db": round(peak_db, 1),
        "rms_mean_db": round(rms_mean_db, 1),
        "rms_std_db": round(float(np.std(rms_db[rms_db > -60])), 1) if np.any(rms_db > -60) else 0.0,
        "crest_factor_db": round(crest_factor_db, 1),
        "dynamic_range_db": round(dynamic_range, 1),
    }


# ── Comparison Mode ──────────────────────────────────────────────────────────

def generate_comparison(summary_a, summary_b, output_dir):
    """Generate comparison JSON and delta visuals."""
    print("  Generating comparison...")

    comparison = {
        "file_a": summary_a["file"],
        "file_b": summary_b["file"],
        "deltas": {},
    }

    # BPM
    comparison["deltas"]["bpm"] = {
        "a": summary_a["bpm"],
        "b": summary_b["bpm"],
        "diff": round(summary_b["bpm"] - summary_a["bpm"], 1),
    }

    # Key
    comparison["deltas"]["key"] = {
        "a": summary_a["key"],
        "b": summary_b["key"],
        "match": summary_a["key"] == summary_b["key"],
    }

    # Dynamics
    for k in summary_a.get("dynamics", {}):
        comparison["deltas"][f"dynamics_{k}"] = {
            "a": summary_a["dynamics"][k],
            "b": summary_b["dynamics"].get(k, 0),
            "diff": round(summary_b["dynamics"].get(k, 0) - summary_a["dynamics"][k], 1),
        }

    # Frequency balance
    for k in summary_a.get("frequency_balance", {}):
        comparison["deltas"][f"freq_{k}"] = {
            "a": summary_a["frequency_balance"][k],
            "b": summary_b["frequency_balance"].get(k, -100),
            "diff": round(summary_b["frequency_balance"].get(k, -100) - summary_a["frequency_balance"][k], 1),
        }

    # Stereo
    for k in summary_a.get("stereo_width", {}):
        comparison["deltas"][f"stereo_{k}"] = {
            "a": summary_a["stereo_width"][k],
            "b": summary_b["stereo_width"].get(k, 0),
            "diff": round(summary_b["stereo_width"].get(k, 0) - summary_a["stereo_width"][k], 3),
        }

    # Vocal effects
    if "vocal_effects" in summary_a and "vocal_effects" in summary_b:
        for k in summary_a["vocal_effects"]:
            va = summary_a["vocal_effects"][k]
            vb = summary_b["vocal_effects"].get(k, 0)
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                comparison["deltas"][f"vocal_{k}"] = {
                    "a": va, "b": vb,
                    "diff": round(vb - va, 2),
                }
            else:
                comparison["deltas"][f"vocal_{k}"] = {"a": va, "b": vb}

    # Harmonic layers
    if "harmonic_layers" in summary_a and "harmonic_layers" in summary_b:
        comparison["deltas"]["harmonic_mean_layers"] = {
            "a": summary_a["harmonic_layers"]["mean_layers"],
            "b": summary_b["harmonic_layers"]["mean_layers"],
            "diff": round(summary_b["harmonic_layers"]["mean_layers"] - summary_a["harmonic_layers"]["mean_layers"], 1),
        }

    comp_path = os.path.join(output_dir, "comparison.json")
    with open(comp_path, "w") as f:
        json.dump(comparison, f, indent=2)
    print(f"  Saved: {comp_path}")

    return comparison


# ── Main Pipeline ────────────────────────────────────────────────────────────

def analyze_single(audio_path, output_dir, prefix="", do_vocals=False):
    """Run analysis on a single audio file.

    do_vocals=False (default) is FAST mode (~4s): BPM, key, dynamics, frequency balance,
    stereo. Skips demucs stem separation, which on this machine runs ~10x slower than
    realtime and times out even on a 90s trim — so vocal timeline/effects/layers are opt-in
    (--vocals) only, for a box where demucs actually works."""
    p = prefix + "_" if prefix else ""
    audio_path = str(audio_path)

    print(f"\n{'='*60}")
    print(f"Analyzing: {audio_path}")
    print(f"{'='*60}\n")

    # Load
    y_mono, y_stereo, sr, duration = load_audio(audio_path)

    # BPM & Key
    bpm, key = detect_bpm_key(y_mono, sr)
    print(f"  BPM: {bpm:.1f}, Key: {key}")

    # Full spectrogram
    generate_spectrogram(y_mono, sr,
                         os.path.join(output_dir, f"{p}spectrogram_full.png"),
                         title=f"Full Mix — {Path(audio_path).name}")

    # Dynamics
    dynamics = analyze_dynamics(y_mono, sr,
                                os.path.join(output_dir, f"{p}dynamics.png"))

    # Frequency balance
    freq_balance = analyze_frequency_balance(y_mono, sr,
                                              os.path.join(output_dir, f"{p}frequency_balance.png"))

    # Stereo width
    stereo = analyze_stereo_width(y_stereo, sr,
                                   os.path.join(output_dir, f"{p}stereo_width.png"))

    # Stem separation (opt-in: demucs is unusably slow on this machine)
    vocal_events = []
    vocal_onsets = []
    vocal_effects = {}
    chop_regions = []
    harmonic_layers = {}
    tmp_dir = None

    vocals_path = instrumental_path = None
    if do_vocals:
        vocals_path, instrumental_path, tmp_dir = separate_stems(audio_path, output_dir)

    if vocals_path:
        y_vocals, _, sr_v, _ = load_audio(vocals_path)

        # Vocal spectrogram
        generate_spectrogram(y_vocals, sr_v,
                             os.path.join(output_dir, f"{p}spectrogram_vocals.png"),
                             title=f"Isolated Vocals — {Path(audio_path).name}")

        # Vocal events
        vocal_events, vocal_onsets = analyze_vocal_events(
            y_vocals, sr_v,
            os.path.join(output_dir, f"{p}vocal_timeline.png"),
            duration
        )

        # Vocal effects
        vocal_effects = analyze_vocal_effects(y_vocals, y_mono, sr_v)

        # Vocal chops
        chop_regions = detect_vocal_chops(y_vocals, sr_v,
                                           os.path.join(output_dir, f"{p}vocal_chops.png"))

        # Harmonic layers
        try:
            harmonic_layers = count_harmonic_layers(y_vocals, sr_v,
                                                     os.path.join(output_dir, f"{p}harmonic_layers.png"))
        except ImportError:
            print("  WARNING: scikit-learn not available, skipping harmonic layer analysis")
            harmonic_layers = {"mean_layers": 0, "max_layers": 0}

    # Cleanup demucs temp dir
    if tmp_dir and os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # Build summary
    summary = {
        "file": Path(audio_path).name,
        "duration_seconds": round(duration, 1),
        "sample_rate": sr,
        "bpm": round(bpm, 1),
        "key": key,
        "dynamics": dynamics,
        "frequency_balance": freq_balance,
        "stereo_width": stereo,
        "vocal_effects": vocal_effects,
        "vocal_events": vocal_events,
        "vocal_onset_count": len(vocal_onsets),
        "chop_regions": chop_regions,
        "harmonic_layers": harmonic_layers,
        "output_files": {
            "spectrogram_full": f"{p}spectrogram_full.png",
            "spectrogram_vocals": f"{p}spectrogram_vocals.png",
            "vocal_timeline": f"{p}vocal_timeline.png",
            "stereo_width": f"{p}stereo_width.png",
            "vocal_chops": f"{p}vocal_chops.png",
            "harmonic_layers": f"{p}harmonic_layers.png",
            "frequency_balance": f"{p}frequency_balance.png",
            "dynamics": f"{p}dynamics.png",
        },
    }

    return summary


def main():
    parser = argparse.ArgumentParser(description="Music production analyzer")
    parser.add_argument("files", nargs="+", help="Audio file(s) to analyze (1 or 2)")
    parser.add_argument("--output-dir", default="./output", help="Output directory")
    parser.add_argument("--vocals", action="store_true",
                        help="Also run demucs vocal separation (SLOW/unreliable on this machine — opt-in)")
    args = parser.parse_args()

    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)

    if len(args.files) == 1:
        summary = analyze_single(args.files[0], output_dir, do_vocals=args.vocals)
        summary_path = os.path.join(output_dir, "summary.json")
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"\n{'='*60}")
        print(f"Analysis complete! Summary: {summary_path}")
        print(f"Output directory: {output_dir}")
        print(f"{'='*60}")

    elif len(args.files) == 2:
        summary_a = analyze_single(args.files[0], output_dir, prefix="A", do_vocals=args.vocals)
        summary_b = analyze_single(args.files[1], output_dir, prefix="B", do_vocals=args.vocals)

        # Save individual summaries
        for label, s in [("A", summary_a), ("B", summary_b)]:
            path = os.path.join(output_dir, f"summary_{label}.json")
            with open(path, "w") as f:
                json.dump(s, f, indent=2)

        # Generate comparison
        comparison = generate_comparison(summary_a, summary_b, output_dir)

        print(f"\n{'='*60}")
        print(f"Comparison complete!")
        print(f"Output directory: {output_dir}")
        print(f"{'='*60}")

    else:
        print("ERROR: Provide 1 or 2 audio files.")
        sys.exit(1)


if __name__ == "__main__":
    main()
