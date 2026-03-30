# muz

Audio analysis toolkit for comparing AI-generated music outputs (Suno v4.5 vs v5.5). Uses stem separation, spectral analysis, and vocal production detection to produce visual and numerical comparisons.

## Structure

```
analyzer/          # Analysis engine
  analyze.py       # Main script — spectrograms, stem separation, vocal analysis
  requirements.txt # Python dependencies
  skills/          # Claude Code skill definition
prompts/           # Suno prompt templates and tuning notes
analysis/          # Saved analysis results and comparison reports
tracks/            # Audio files (gitignored)
output/            # Generated PNGs and JSON (gitignored)
```

## What it analyzes

- Full mix + isolated vocal spectrograms
- Vocal events: main vocal, adlibs, silence mapping
- Stereo width and phase correlation
- Frequency balance across 7 bands (sub to air)
- Dynamics, loudness, crest factor
- Vocal effects: pitch correction, reverb decay, delay, vocoder likelihood
- Vocal chops and stutter detection
- Harmonic layer count (doubles, harmonies)
- A/B comparison with delta JSON

## Setup

```bash
python3.13 -m venv venv
source venv/bin/activate
pip install -r analyzer/requirements.txt
```

## Usage

```bash
# Single track
python analyzer/analyze.py track.mp3

# Compare two tracks
python analyzer/analyze.py track_a.mp3 track_b.mp3 --output-dir ./output
```

## Claude Code Skill

Copy `analyzer/skills/music-analyze/` to `~/.claude/skills/music-analyze/`, then use `/music-analyze <file>` in Claude Code.

## Stack

Python 3.13, librosa, demucs, matplotlib, scikit-learn, scipy, torch
