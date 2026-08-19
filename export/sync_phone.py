#!/usr/bin/env python3
"""Copy playlist folders (song-named mp3s) to the Suno sync folder. Re-run after rating."""
import csv, json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'audio_cache')
ART = os.path.join(HERE, 'art_cache')
DEST = '/Users/niemand/Downloads/Suno'

def safe(name):
    return re.sub(r'[/:\\]', '-', name).strip() or 'untitled'

led = {r['id']: r for r in csv.DictReader(open(os.path.join(HERE, 'ratings.csv')))}
songs = {s['id']: s for s in json.load(open(os.path.join(HERE, 'all_songs.json')))}

def tagged_copy(src, dst, cid, title):
    """cdn1.suno.ai serves untagged mp3s — Suno tags on its own download endpoint,
    so re-attach cover art + title/artist here."""
    os.makedirs(ART, exist_ok=True)
    art = os.path.join(ART, cid + '.jpg')
    if not os.path.exists(art):
        url = (songs.get(cid) or {}).get('image_large_url') or (songs.get(cid) or {}).get('image_url')
        if url:
            subprocess.run(['curl', '-sSfL', '--retry', '2', '-o', art, url], check=False)
    if not os.path.exists(art) or os.path.getsize(art) == 0:
        shutil.copy2(src, dst); return
    lyrics = ((songs.get(cid) or {}).get('metadata') or {}).get('prompt') or ''
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', art,
           '-map', '0:a', '-map', '1:v', '-c', 'copy', '-id3v2_version', '3',
           '-metadata:s:v', 'title=Album cover', '-metadata:s:v', 'comment=Cover (front)',
           '-metadata', f'title={title}', '-metadata', 'artist=kidkuddy',
           '-metadata', f'comment=made with suno; id={cid}']
    if lyrics:
        cmd += ['-metadata', f'lyrics-eng={lyrics}']
    if subprocess.run(cmd + [dst]).returncode != 0:
        shutil.copy2(src, dst)
lists = json.load(open(os.path.join(HERE, 'playlists', 'ids.json')))

# unrated newer tracks get their own folder, in ledger order
unrated = [r for r in led.values() if int(r['order']) >= 360 and not r['quality']]
lists['99-unrated'] = {'title': 'Unrated — new',
                       'clip_ids': [r['id'] for r in sorted(unrated, key=lambda r: int(r['order']))]}

for slug, d in sorted(lists.items()):
    folder = os.path.join(DEST, safe(d['title']))
    os.makedirs(folder, exist_ok=True)
    kept, missing = set(), []
    seen = [led[c]['title'] for c in d['clip_ids']]
    for n, cid in enumerate(d['clip_ids'], 1):
        src = os.path.join(CACHE, cid + '.mp3')
        if not os.path.exists(src):
            missing.append(led[cid]['title']); continue
        title = led[cid]['title']
        if seen.count(title) > 1:  # two takes of one prompt — tell them apart by length
            secs = int(float(led[cid]['dur_s'] or 0))
            title += f" ({secs // 60}-{secs % 60:02d})"
        name = f"{safe(title)}.mp3"
        dst = os.path.join(folder, name)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            tagged_copy(src, dst, cid, led[cid]['title'])
        kept.add(name)
    for stale in set(os.listdir(folder)) - kept:
        if stale.endswith('.mp3'):
            os.remove(os.path.join(folder, stale))
    print(f"{d['title']:32} {len(kept):3} files" + (f"  MISSING: {missing}" if missing else ''))
