"""Pick CC-BY / CC0 Objaverse models for given LVIS categories and download them as GLB."""
import json, os, sys, shutil, objaverse
def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    lvis = objaverse.load_lvis_annotations()
    pick = {}
    for cat, opt in cfg['cats'].items():
        uids = lvis.get(cat, [])
        print('CAT', cat, len(uids), flush=True)
        if not uids: continue
        ann = objaverse.load_annotations(uids)
        rows = []
        for u, a in ann.items():
            lic = (a.get('license') or '').lower()
            if lic not in ('by', 'cc0'): continue
            fc = a.get('faceCount') or 0
            if fc < opt.get('minf', 2000) or fc > opt.get('maxf', 300000): continue
            kw = opt.get('kw', [])
            name = (a.get('name') or '') + ' ' + ' '.join(t['name'] for t in a.get('tags', []))
            score = (a.get('likeCount') or 0) * 3 + (a.get('viewCount') or 0) / 200 + sum(20 for k in kw if k in name.lower())
            rows.append((score, u, a.get('name'), fc, lic, a.get('user', {}).get('displayName'), a.get('viewerUrl')))
        rows.sort(reverse=True)
        pick[cat] = rows[:opt.get('n', 4)]
        for r in pick[cat]: print('  ', r, flush=True)
    uids = [r[1] for v in pick.values() for r in v]
    paths = objaverse.load_objects(uids=uids, download_processes=4)
    meta = []
    for cat, v in pick.items():
        for i, r in enumerate(v):
            p = paths.get(r[1])
            if not p: continue
            fn = f"{cat.split('_(')[0]}_{i}.glb"; shutil.copy(p, os.path.join(out, fn))
            meta.append(dict(file=fn, cat=cat, uid=r[1], name=r[2], faces=r[3], license='CC-BY 4.0' if r[4] == 'by' else 'CC0', author=r[5], url=r[6]))
    json.dump(meta, open(os.path.join(out, 'credits.json'), 'w'), indent=1)
    print('DONE', len(meta))

if __name__ == '__main__':
    import multiprocessing as mp
    mp.set_start_method('fork', force=True)
    main()
