"""One-shot: build export/ratings.csv — the shuffled rating ledger, one row per clip.
Idempotent-ish: refuses to overwrite if ratings.csv already exists (protects filled rows)."""
import json, csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'all_songs.json')
OUT = os.path.join(HERE, 'ratings.csv')

if os.path.exists(OUT):
    raise SystemExit(f'{OUT} already exists — refusing to overwrite. Delete it first if you really mean to reset.')

songs = json.load(open(SRC))
rows = []
for c in songs:
    md = c.get('metadata') or {}
    rows.append({
        'id': c['id'],
        'title': c.get('title') or '(untitled)',
        'suno_url': f"https://suno.com/song/{c['id']}",
        'model': c.get('model_name') or c.get('major_model_version') or '',
        'date': (c.get('created_at') or '')[:10],
        'dur_s': md.get('duration') or '',
        'public': 'Y' if c.get('is_public') else 'N',
        'plays': c.get('play_count') or 0,
        'likes': c.get('upvote_count') or 0,
        # rating fields (empty until rated)
        'mood': '', 'energy': '', 'quality': '', 'replay': '', 'publish': '',
        'playlist': '', 'flags': '', 'note': '', 'analysis': '', 'rename': '', 'rated_at': '',
    })

random.seed(42)  # deterministic shuffle; order is frozen into the file anyway
random.shuffle(rows)
for i, r in enumerate(rows, 1):
    r['order'] = i

cols = ['order', 'id', 'title', 'suno_url', 'model', 'date', 'dur_s', 'public',
        'plays', 'likes', 'mood', 'energy', 'quality', 'replay', 'publish', 'playlist',
        'flags', 'note', 'analysis', 'rename', 'rated_at']
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

print(f'wrote {len(rows)} rows -> {OUT}')
