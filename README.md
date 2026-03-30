# muz — Music Production Analyzer

Audio analysis toolkit for comparing AI-generated music outputs (Suno v4.5 vs v5.5). Uses stem separation, spectral analysis, and vocal production detection to produce visual and numerical comparisons.

## What it does

- Full mix spectrogram generation
- Vocal stem isolation via Demucs
- Vocal event timeline (main vocal, adlibs, silence)
- Stereo width and phase analysis
- Frequency balance across 7 bands
- Dynamics and loudness analysis
- Vocal effects detection: pitch correction, reverb, delay, vocoder
- Vocal chop/stutter detection
- Harmonic layer counting (vocal doubles, harmonies)
- A/B comparison mode with delta JSON

## Setup

```bash
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

Single track:
```bash
python analyze.py track.mp3 --output-dir ./output
```

Compare two tracks:
```bash
python analyze.py track_a.mp3 track_b.mp3 --output-dir ./output
```

## Claude Code Skill

Install as a Claude Code skill by copying `skills/music-analyze/SKILL.md` to `~/.claude/skills/music-analyze/SKILL.md`. Then use `/music-analyze <file>` in Claude Code.

## Output

- PNG spectrograms and analysis charts (dark theme, high contrast)
- `summary.json` — full numerical analysis
- `comparison.json` — delta between two tracks (comparison mode)

## Stack

Python 3.13, librosa, demucs, matplotlib, scikit-learn, scipy
