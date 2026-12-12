"""Search ALL Objaverse annotations by keyword (name + tags + description); download the best CC-BY/CC0 hits."""
import json, os, sys, re, shutil, objaverse
def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    ann = objaverse.load_annotations()
    print('TOTAL', len(ann), flush=True)
    res = []
    for q in cfg['queries']:
        rx = re.compile(q['re'], re.I); rows = []
        for u, a in ann.items():
            lic = (a.get('license') or '').lower()
            if lic not in ('by', 'cc0'): continue
            txt = (a.get('name') or '') + ' | ' + ' '.join(t['name'] for t in a.get('tags', [])) + ' | ' + (a.get('description') or '')[:300]
            if not rx.search(txt): continue
            fc = a.get('faceCount') or 0
            if fc > q.get('maxf', 600000): continue
            rows.append(((a.get('likeCount') or 0) * 5 + (a.get('viewCount') or 0) / 100, u, a.get('name'), fc, lic, (a.get('user') or {}).get('displayName'), a.get('viewerUrl'), bool(a.get('animationCount')), txt[:160]))
        rows.sort(reverse=True); print('Q', q['tag'], len(rows), flush=True)
        for r in rows[:q.get('n', 12)]: print('  ', r[2], '|', r[3], '|', r[5], '| anim' if r[7] else '', '|', r[8][:120], flush=True)
        res += [(q['tag'], i, r) for i, r in enumerate(rows[:q.get('n', 12)])]
    paths = objaverse.load_objects(uids=[r[1] for _, _, r in res], download_processes=4)
    meta = []
    for tag, i, r in res:
        p = paths.get(r[1])
        if not p: continue
        fn = f'{tag}_{i:02d}.glb'; shutil.copy(p, os.path.join(out, fn))
        meta.append(dict(file=fn, uid=r[1], name=r[2], faces=r[3], license='CC-BY 4.0' if r[4] == 'by' else 'CC0', author=r[5], url=r[6], animated=r[7]))
    json.dump(meta, open(os.path.join(out, 'credits.json'), 'w'), indent=1); print('DONE', len(meta))
if __name__ == '__main__':
    import multiprocessing as mp; mp.set_start_method('fork', force=True); main()
