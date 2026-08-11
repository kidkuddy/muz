import time, subprocess, sys, tempfile, os
import librosa, soundfile as sf

MP3 = 'export/audio_cache/18e285cb-fe99-440f-b553-bc0b1ffe05bf.mp3'  # Feed (vocal-heavy)

# --- A: fast metrics (no demucs) ---
t=time.time()
y,sr = librosa.load(MP3, sr=44100, mono=True)
ys,_ = librosa.load(MP3, sr=44100, mono=False)
librosa.beat.beat_track(y=y, sr=sr)
librosa.feature.chroma_cqt(y=y, sr=sr)
librosa.feature.spectral_centroid(y=y, sr=sr)
librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, fmax=sr//2)
print(f'A fast metrics (44.1k, full track): {time.time()-t:.1f}s')

# --- trim middle 90s for demucs ---
dur = librosa.get_duration(y=y, sr=sr)
off = max(0,(dur-90)/2)
yt,_ = librosa.load(MP3, sr=44100, offset=off, duration=90, mono=False)
tmp = tempfile.mkdtemp()
trim = os.path.join(tmp,'trim.wav')
sf.write(trim, yt.T, 44100)
print(f'  trimmed {90}s from {off:.0f}s (track {dur:.0f}s)')

def demucs(dev):
    out=tempfile.mkdtemp()
    t=time.time()
    r=subprocess.run([sys.executable,'-m','demucs','--two-stems','vocals','-d',dev,'-o',out,'--mp3',trim],
                     capture_output=True,text=True,timeout=900)
    el=time.time()-t
    ok=r.returncode==0
    print(f'demucs 90s on {dev}: {el:.1f}s  ok={ok}')
    return el

demucs('cpu')
demucs('mps')
