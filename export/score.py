import json, re, math

out = json.load(open('all_songs.json'))
pub = [c for c in out if c.get('is_public') and (c.get('metadata') or {}).get('tags')]

def score(tags):
    t = tags.lower()
    s = 0.0; br = {}
    def add(k, v):
        nonlocal s
        if v:
            s += v; br[k] = round(br.get(k, 0) + v, 2)
    # 1. moving harmony / chord movement (heavily rewarded per muz rules)
    harm = sum(t.count(w) for w in ['chord progression','moving chord','harmonic','modulation','key change',
              'minor key','descending','ascending','counter-line','counter melody','countermelody','arpeggio','changes'])
    add('harmony', min(harm, 3) * 3)
    # 2. dynamic arc language
    arc = sum(t.count(w) for w in ['build','swell','climax','breakdown','crescendo','dynamics','sparse',
             'rises','drop','strips','twists','opens up','sudden','tension'])
    add('arc', min(arc, 4) * 2)
    # 3. instrumentation specificity (named instruments)
    instr = ['808','sub bass','sub-','strings','synth','guitar','piano','brass','koto','oud','sitar',
             'flute','saxophone','sax','organ','rhodes','cello','violin','harp','vinyl','tabla','tamborz',
             'darbuka','mezoued','pad','arp','bassline','percussion','drum']
    ic = len(set(w for w in instr if w in t))
    add('instrumentation', min(ic, 8) * 1.2)
    # 4. mix / production vocabulary
    mix = ['hi-fi','mastered','stereo','close-mic','punchy','crisp','warm','analog','reverb','crystal',
           'radio-ready','layered','stacked','wide','dry vocals','tape','saturated','airy']
    mc = len(set(w for w in mix if w in t))
    add('mix', min(mc, 7) * 1.0)
    # 5. dark / cinematic aesthetic (muz default)
    dark = ['dark','cinematic','nighttime','noir','menacing','eerie','cavernous','moody','shadow',
            'haunting','ominous','cold','neon','smoke','chrome']
    dc = len(set(w for w in dark if w in t))
    add('dark', min(dc, 6) * 1.0)
    # 6. vocal delivery description
    voc = ['breathy','falsetto','deadpan','belted','sultry','whispered','anthemic','chantable',
           'half-sung','harmonies','doubles','vocoder','operatic']
    vc = len(set(w for w in voc if w in t))
    add('vocal', min(vc, 5) * 1.2)
    # 7. BPM specified & discipline
    m = re.search(r'(\d{2,3})\s*bpm', t)
    if m:
        bpm = int(m.group(1)); add('bpm_set', 2)
        if bpm < 100: add('bpm_low', -4)
        elif 110 <= bpm <= 132: add('bpm_sweet', 1.5)
    # 8. genre fusion (multiple genres named)
    genres = ['funk','trap','house','techno','r&b','rnb','soul','ambient','drill','baile',
              'kpop','jazz','synthwave','phonk','hyperpop','garage','dnb','breakbeat','bossa','afro',
              'reggaeton','edm','rock','hip hop','boom-bap','industrial','trip-hop','bolero','disco']
    gc = len(set(g for g in genres if g in t))
    add('fusion', min(gc, 3) * 2)
    # description richness
    add('detail', min(len(tags) / 120.0, 6))
    # ---- penalties ----
    if re.search(r'\b(male|female)\b', t): add('gender_pen', -2)
    if any(w in t for w in ['one-chord','two-chord','single loop','static vamp','filtered french house']): add('vamp_pen', -4)
    if any(w in t for w in ['calliope','carnival','marching band','whimsical']): add('whimsy_pen', -4)
    gl = sum(t.count(w) for w in ['glitch','stutter','granular','chopped-stutter'])
    if gl >= 2: add('glitch_pen', -2)
    if 'acid bass' in t or '303' in t: add('acid_pen', -2)
    return s, br

rows = []
for c in pub:
    tags = c['metadata']['tags']
    s, br = score(tags)
    eng = math.log1p((c.get('play_count') or 0)) + 0.7 * math.log1p((c.get('upvote_count') or 0))
    total = s + min(eng, 3)
    rows.append((total, s, round(eng, 2), c, br))
rows.sort(key=lambda r: r[0], reverse=True)

json.dump([{'title': c['title'], 'score': round(t, 1), 'craft': round(s, 1), 'eng': e,
            'plays': c.get('play_count'), 'likes': c.get('upvote_count'),
            'date': c.get('created_at', '')[:10], 'tags': c['metadata']['tags'], 'breakdown': br}
           for t, s, e, c, br in rows], open('scored.json', 'w'), indent=2, ensure_ascii=False)

print(f'scored {len(rows)} published tracks\n')
print(f"{'#':>2} {'score':>5} {'craft':>5} {'eng':>4} {'pl':>3} {'likes':>5}  title")
for i, (t, s, e, c, br) in enumerate(rows[:30], 1):
    print(f"{i:2} {t:5.1f} {s:5.1f} {e:4.1f} {c.get('play_count') or 0:3} {c.get('upvote_count') or 0:5}  {c['title']}")
