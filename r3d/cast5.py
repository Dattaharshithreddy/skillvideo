# Cast v1 for the history channel: five reusable realistic characters (king, mantri, soldier, woman in saree, old man).
# Renders a lineup sheet + face close-ups for review, and exports each character as a rigged GLB (for three.js / NOVA).
import bpy, sys, os, math, random, traceback
sys.path.insert(0, os.path.dirname(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
from kitlib import *
random.seed(21)
OUT = os.environ.get('OUT', '/opt/r3d/out'); os.makedirs(OUT, exist_ok=True)
SHIRT = G('toigo_fisherman_sweater') or G('janexx_old_female_sweater')
FAIR_M, FAIR_F = (0.9, 0.68, 0.52), (1.0, 0.84, 0.72)            # fair Indian skin (viewer feedback: not too dark, not orange)

# ---------- materials
WHITE_ROSE = brocade('kabayi_white', (0.93, 0.91, 0.85), scale=22, dot=0.12)
CAP = brocade('kullayi_brocade', (0.88, 0.8, 0.6), motif=(1.0, 0.75, 0.35), scale=40, dot=0.12, hem=0)
GOLD_PATKA = cloth('patka_gold3', (0.85, 0.6, 0.18), border=(0.55, 0.03, 0.06), bw=0.15, sheen=0.5, metal_border=False)
MW = cloth('mantri_dhoti', (0.92, 0.9, 0.84), bw=0.05); MU = cloth('mantri_utt', (0.9, 0.86, 0.72), mode='edge')
MT = turban_mat('mantri_turban2', (0.95, 0.93, 0.86), band=(0.98, 0.96, 0.9), bump=0.6); JN = cloth('janeu', (0.95, 0.94, 0.9), bw=0, metal_border=False)
SD = cloth('sold_dhoti', (0.85, 0.45, 0.08), border=(0.55, 0.05, 0.04), bw=0.06, metal_border=False); SU = cloth('sold_utt', (0.6, 0.06, 0.05), mode='edge', metal_border=False)
ST = turban_mat('sold_turban', (0.75, 0.1, 0.06), band=(0.95, 0.7, 0.2))
WS = cloth('woman_saree', (0.06, 0.32, 0.16), border=(0.85, 0.6, 0.18), bw=0.08, sheen=0.35); WP = cloth('woman_pallu', (0.06, 0.32, 0.16), border=(0.85, 0.6, 0.18), mode='edge', bw=0.07, sheen=0.35)
WB = cloth('woman_blouse', (0.6, 0.08, 0.1), bw=0, sheen=0.3, metal_border=False)
OD = cloth('old_dhoti', (0.9, 0.88, 0.8), bw=0.03, metal_border=False); OU = cloth('old_utt', (0.86, 0.82, 0.7), mode='edge', bw=0.03, metal_border=False)

def dhal(rig):
    e = bone_pos(rig, 'lowerarm01.L'); w = bone_pos(rig, 'wrist.L'); mid = (e + w) / 2
    o = merge(kit('shield_dhal', (mid.x + 0.05, mid.y - 0.1, mid.z - 1.0), 1.0)); attach([o], rig, 'lowerarm02.L'); return o
def spear(rig, s=1.0):
    w = bone_pos(rig, 'wrist.R'); o = merge(kit('spear_bhala', (w.x, w.y - 0.03, 0.0), s)); attach([o], rig, 'wrist.R'); return o

CAST = {}
def build(name, fn):
    before = set(bpy.data.objects)
    try: fn(); print('CHAR', name, 'ok')
    except Exception: traceback.print_exc(limit=5); print('CHAR', name, 'FAIL')
    CAST[name] = [o for o in bpy.data.objects if o not in before]

X = {'king': -2.0, 'mantri': -1.0, 'soldier': 0.0, 'woman': 1.0, 'oldman': 2.0}
def king():
    bm, rig, P = person(X['king'], 0, 0, True, [('ind_jama_long', WHITE_ROSE), ('ind_patka', GOLD_PATKA)], muscle=0.6, weight=0.6, hair=False)
    tint_skin(bm, FAIR_M); add(SHIRT, bm, 'Clothes', WHITE_ROSE); add(G('ind_uttariya_diag'), bm, 'Clothes', brocade('flap_white', (0.95, 0.93, 0.87), scale=22, dot=0.12, hem=0))
    bpy.context.view_layer.update(); P = body_pts(bm); kullayi(P, rig, CAP); pearl_ropes(bm, rig, 2); earrings(P, rig); moustache(bm, rig, P); tilak(P, rig)
def mantri():
    bm, rig, P = person(X['mantri'], 0, 0, True, [('ind_dhoti', MW), ('ind_uttariya_diag', MU), ('ind_janeu', JN)], age=0.8, weight=0.55, hair=False)
    tint_skin(bm, FAIR_M); turban2(P, rig, MT, 'pagdi', jewel=True, kalgi=False, pearls=False); moustache(bm, rig, P, 0.006); tilak(P, rig, (0.9, 0.9, 0.85))
def soldier():
    bm, rig, P = person(X['soldier'], 0, 0, True, [('ind_dhoti', SD), ('ind_uttariya_diag', SU)], muscle=0.8, weight=0.55, hair=False)
    tint_skin(bm, FAIR_M); turban2(P, rig, ST, 'pagdi', jewel=False, kalgi=False, pearls=False); moustache(bm, rig, P, 0.009); dhal(rig); spear(rig)
def woman():
    bm, rig, P = person(X['woman'], 0, 0, False, [('ind_sareeskirt', WS), ('toigo_camisole_top', WB), ('ind_pallu_full', WP)], age=0.45)
    tint_skin(bm, FAIR_F); necklace(bm, rig, layers=((0.06, 0.075, 28),)); earrings(P, rig); tilak(P, rig)
def oldman():
    bm, rig, P = person(X['oldman'], 0, 0, True, [('ind_dhoti', OD), ('ind_uttariyam', OU), ('ind_janeu', JN)], age=0.97, weight=0.4, muscle=0.3, hair=True)
    tint_skin(bm, FAIR_M); hair_fix(bm, solid('hair_grey', (0.62, 0.6, 0.57), 0.5)); moustache(bm, rig, P, 0.007); tilak(P, rig, (0.95, 0.95, 0.9))
for n, f in (('king', king), ('mantri', mantri), ('soldier', soldier), ('woman', woman), ('oldman', oldman)): build(n, f)
print('CAST', {k: len(v) for k, v in CAST.items()})

# ---------- studio: warm wall, soft key + rim
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(solid('floor_s', (0.45, 0.38, 0.31), 0.35, tex='ground', tscale=0.3))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 3.5, 5), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(solid('wall_s', (0.7, 0.58, 0.46), 0.8, tex='plaster', tscale=0.5))
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.45, 0.4, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
for loc, e, sz, col in (((-2.5, -5, 4), 1500, 5, (1, 0.92, 0.82)), ((3.5, -3, 2.5), 450, 3, (0.85, 0.9, 1.0)), ((0, 2.5, 3.2), 700, 4, (1, 0.82, 0.62))):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.data.energy = e; L.data.size = sz; L.data.color = col
    k = L.constraints.new('TRACK_TO'); bpy.ops.object.empty_add(location=(0, 0, 1.2)); k.target = bpy.context.object; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SPP', 128)); s.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = dt; pr.get_devices(); devs = [d for d in pr.devices if d.type == dt]
        except Exception: devs = []
        if devs:
            for d in pr.devices: d.use = d.type == dt
            s.cycles.device = 'GPU'; print('GPU', dt, [d.name for d in devs]); break
except Exception as e: print('GPU setup failed', e)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EV', -0.4))
def head_of(name):
    rigs = [o for o in CAST.get(name, []) if o.type == 'ARMATURE']
    if not rigs: return None
    return bone_pos(rigs[0], 'head')
shots = [('sheet', (0, -7.4, 1.05), (0, 0, 0.95), 35, 1920, 1080)]
for n in X:
    h = head_of(n)
    if h: shots += [(f'face_{n}', (h.x + 0.18, h.y - 0.75, h.z + 0.08), (h.x, h.y, h.z + 0.05), 70, 1080, 1350), (f'body_{n}', (h.x + 0.9, -3.4, 1.2), (h.x, 0, 1.0), 50, 1080, 1920)]
for name, loc, tgt, lens, rx, ry in shots:
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; bpy.ops.object.empty_add(location=tgt); e = bpy.context.object
    c = cam.constraints.new('TRACK_TO'); c.target = e; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; cam.data.lens = lens
    s.camera = cam; s.render.resolution_x, s.render.resolution_y = rx, ry; s.render.resolution_percentage = int(os.environ.get('PCT', 60))
    s.render.filepath = f'{OUT}/cast_{name}.jpg'; s.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True); print('RENDERED', name)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/cast5.blend')
# ---------- rigged GLB per character (skin + shape keys) for three.js / NOVA
for n, objs in CAST.items():
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            if o.name in bpy.data.objects: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/char_{n}.glb', use_selection=True, export_format='GLB', export_skins=True, export_morph=True, export_animations=False, export_apply=False)
        print('GLB', n, os.path.getsize(f'{OUT}/char_{n}.glb') // 1024, 'KB')
    except Exception: traceback.print_exc(limit=3); print('GLB', n, 'FAIL')
print('CAST_DONE')
