---
name: music-analyze
description: "Analyze mp3/wav audio files for production quality, vocal techniques, stereo imaging, frequency balance, dynamics, and more. Produces PNG spectrograms and a JSON summary. Supports single-file analysis and two-file A/B comparison mode. Use when asked to analyze music, compare tracks, or understand audio production differences."
user-invocable: true
---

# Music Analyzer — Audio Production Analysis Tool

You are an audio production analyst. Use the `analyze.py` script to extract detailed production data from audio files, then interpret the results for the user.

## Setup (first run only)

Check if the venv exists. If not, create it:

```bash
cd /Users/niemand/Desktop/muz
python3.13 -m venv venv
source venv/bin/activate
pip install -r analyzer/requirements.txt
```

## Usage

Parse `$ARGUMENTS` for file paths. Supports:

- **Single file**: `/music-analyze path/to/track.mp3`
- **Comparison**: `/music-analyze path/to/track_v45.mp3 path/to/track_v55.mp3`
- **With output dir**: `/music-analyze path/to/track.mp3 --output-dir ./my-output`

## Execution

Run the analysis script:

```bash
cd /Users/niemand/Desktop/muz
source venv/bin/activate
python analyzer/analyze.py <file1> [file2] --output-dir ./output
```

The script takes 2-5 minutes per track (stem separation is the bottleneck). Inform the user it will take a moment.

## Reading Results

After the script completes:

1. **Read the JSON summary**: `output/summary.json` (or `output/comparison.json` for two files)
2. **Read each PNG image** using the Read tool — these are visual spectrograms and analysis charts that you can interpret
3. The output PNGs are:
   - `spectrogram_full.png` — full mix mel spectrogram
   - `spectrogram_vocals.png` — isolated vocal spectrogram
   - `vocal_timeline.png` — vocal events: main vocal, adlibs, doubles, harmonies
   - `stereo_width.png` — stereo field width over time
   - `vocal_chops.png` — detected vocal stutters/chops
   - `harmonic_layers.png` — number of concurrent vocal layers over time
   - `frequency_balance.png` — energy distribution across frequency bands
   - `dynamics.png` — loudness and dynamic range over time

## Interpretation Guide

When presenting results to the user:

- **BPM/Key**: State directly
- **Spectrograms**: Describe what you see — density of content, frequency range usage, where energy concentrates
- **Vocal timeline**: Point out where adlibs hit, how many layers stack up, gaps between vocal phrases
- **Stereo width**: Note sections that are wide vs narrow, mono vs stereo moments
- **Frequency balance**: Is it bass-heavy? Bright? Muddy in the mids?
- **Dynamics**: Compressed and loud? Dynamic and breathing? Where does it peak?
- **Vocal effects**: Report pitch correction score (high = heavy autotune), reverb decay time, delay detection, vocoder presence

In comparison mode, focus on the **differences** between the two tracks — that is what the user cares about.

## If Setup Fails

If `demucs` or `torch` fail to install on this Python version, try:
```bash
pip install --pre torch demucs
```
If that still fails, inform the user that they may need to install Python 3.12 via Homebrew.
