"""Rating loop driver. State lives in ratings.csv; prompt tags stay in all_songs.json (joined on demand).

  python rate.py next [N]        show next N unrated tracks (default 5) + progress
  python rate.py show <order>    full detail for one track incl. prompt tags
  python rate.py set <order> mood=.. energy=.. quality=.. publish=.. playlist=.. note=.. analysis=..
  python rate.py fetch <order>   download the mp3 to audio_cache/<id>.mp3
  python rate.py analyze <order> fetch + fast production analysis (~4s): BPM/key/dynamics/freq/stereo
  python rate.py stats           progress + breakdown by quality/mood/publish

Fields: mood(free e.g. comforting/active/celebration/dark/melancholy/hype) energy(low/mid/high)
        quality(good/alright/bad) publish(yes/no/maybe) playlist(free tag) note(free) analysis(free)
"""
import csv, json, os, sys, subprocess, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, 'ratings.csv')
SRC = os.path.join(HERE, 'all_songs.json')
CACHE = os.path.join(HERE, 'audio_cache')
RATE_FIELDS = ['mood', 'energy', 'quality', 'replay', 'publish', 'playlist', 'flags', 'note', 'analysis', 'rename']

def load():
    with open(LEDGER) as f:
        return list(csv.DictReader(f)), None

def save(rows):
    cols = list(rows[0].keys())
    with open(LEDGER, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(rows)

def now():
    return subprocess.check_output(['date', '+%Y-%m-%dT%H:%M']).decode().strip()

def rated(r):
    return bool(r['quality'].strip())

def tags_for(cid):
    for c in json.load(open(SRC)):
        if c['id'] == cid:
            return (c.get('metadata') or {}).get('tags', '')
    return ''

def cmd_next(n=5):
    rows, _ = load()
    done = sum(rated(r) for r in rows)
    todo = [r for r in rows if not rated(r)]
    print(f'progress: {done}/{len(rows)} rated  ({len(todo)} left)\n')
    for r in todo[:int(n)]:
        pub = 'public' if r['public'] == 'Y' else 'private'
        print(f"[{r['order']}] {r['title']}  ·  {r['model']} · {r['date']} · {pub} · {r['plays']}▶ {r['likes']}♥ · {r['dur_s']}s")
        print(f"      {r['suno_url']}\n")

def cmd_show(order):
    rows, _ = load()
    r = next(x for x in rows if x['order'] == str(order))
    for k, v in r.items():
        print(f'{k:10}: {v}')
    print('\nprompt tags:\n' + tags_for(r['id']))

def cmd_set(order, kvs):
    rows, _ = load()
    r = next(x for x in rows if x['order'] == str(order))
    for kv in kvs:
        k, _, v = kv.partition('=')
        if k not in RATE_FIELDS:
            raise SystemExit(f'unknown field {k!r}; allowed: {RATE_FIELDS}')
        r[k] = v
    r['rated_at'] = now()
    save(rows)
    print(f"saved [{order}] {r['title']}: " + ' '.join(f'{k}={r[k]}' for k in RATE_FIELDS if r[k]))

def cmd_fetch(order):
    rows, _ = load()
    r = next(x for x in rows if x['order'] == str(order))
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, r['id'] + '.mp3')
    if not os.path.exists(dst):
        # curl over urllib: py3.13 on this Mac has a broken cert store
        subprocess.check_call(['curl', '-sSfL', '--retry', '4', '--retry-all-errors', '-o', dst, f"https://cdn1.suno.ai/{r['id']}.mp3"])
    print(dst)

def cmd_analyze(order):
    rows, _ = load()
    r = next(x for x in rows if x['order'] == str(order))
    os.makedirs(CACHE, exist_ok=True)
    mp3 = os.path.join(CACHE, r['id'] + '.mp3')
    if not os.path.exists(mp3):
        subprocess.check_call(['curl', '-sSfL', '--retry', '4', '--retry-all-errors', '-o', mp3, f"https://cdn1.suno.ai/{r['id']}.mp3"])
    root = os.path.dirname(HERE)
    outdir = os.path.join(root, 'output', 'rate', str(order))
    py = os.path.join(root, 'venv', 'bin', 'python')
    subprocess.check_call([py, os.path.join(root, 'analyzer', 'analyze.py'), mp3, '--output-dir', outdir],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.load(open(os.path.join(outdir, 'summary.json')))
    fb = d['frequency_balance']; dy = d['dynamics']
    print(f"[{order}] {r['title']}")
    print(f"  BPM {d['bpm']:.0f}  key {d['key']}  dur {d['duration_seconds']:.0f}s")
    print(f"  dynamics: range {dy['dynamic_range_db']:.0f}dB  crest {dy['crest_factor_db']:.0f}dB  peak {dy['peak_db']:.1f}dB")
    print(f"  freq: sub {fb['sub (20-60 Hz)']:.0f}  low {fb['low (60-250 Hz)']:.0f}  lowmid {fb['low-mid (250-500 Hz)']:.0f}  "
          f"mid {fb['mid (500-2k Hz)']:.0f}  himid {fb['high-mid (2k-6k Hz)']:.0f}  high {fb['high (6k-12k Hz)']:.0f}  air {fb['air (12k-20k Hz)']:.0f}")
    print(f"  stereo width {d['stereo_width']['mean_width']:.2f}")

def cmd_stats():
    rows, _ = load()
    done = [r for r in rows if rated(r)]
    print(f'progress: {len(done)}/{len(rows)} rated ({100*len(done)//len(rows)}%)\n')
    for field in ['quality', 'mood', 'energy', 'replay', 'publish', 'playlist', 'flags']:
        if field == 'flags':  # multi-valued: count each ;-code
            c = Counter(f.strip() for r in done for f in r['flags'].split(';') if f.strip())
        else:
            c = Counter(r[field].strip() for r in done if r[field].strip())
        if c:
            print(f'{field}: ' + ', '.join(f'{k}={v}' for k, v in c.most_common()))

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    cmd = a[0]
    if cmd == 'next': cmd_next(a[1] if len(a) > 1 else 5)
    elif cmd == 'show': cmd_show(a[1])
    elif cmd == 'set': cmd_set(a[1], a[2:])
    elif cmd == 'fetch': cmd_fetch(a[1])
    elif cmd == 'analyze': cmd_analyze(a[1])
    elif cmd == 'stats': cmd_stats()
    else: raise SystemExit(__doc__)
