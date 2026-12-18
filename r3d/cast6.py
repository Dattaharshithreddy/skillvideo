# Cast v2: distinct Indian faces (MPFB face targets), real strand hair/moustache/beard (particle hair, Principled Hair BSDF),
# aged old man, softer woman's bun. Renders a sheet + 3/4 face close-ups; exports rigged GLBs.
import bpy, sys, os, math, random, glob, traceback
sys.path.insert(0, os.path.dirname(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
from kitlib import *
from mathutils import Vector
random.seed(33)
OUT = os.environ.get('OUT', '/opt/r3d/out'); os.makedirs(OUT, exist_ok=True)
SHIRT = G('toigo_fisherman_sweater') or G('janexx_old_female_sweater')
print('SKINS', [os.path.basename(s) for s in SKINS])
FAIR_M, FAIR_F = (0.86, 0.64, 0.5), (0.98, 0.8, 0.68)

# ---------------- face shaping with MakeHuman targets
TS = None
try:
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    print('TS_API', [m for m in dir(TS) if not m.startswith('_')])
except Exception as e: print('TS_IMPORT_FAIL', e)
TGT = sorted(set(glob.glob(os.path.join(SD, 'targets', '**', '*.target.gz'), recursive=True) + glob.glob(os.path.join(UD, 'targets', '**', '*.target.gz'), recursive=True)))
print('TARGETS', len(TGT), sorted({os.path.basename(os.path.dirname(t)) for t in TGT}))
def tfind(key):
    c = [t for t in TGT if key in os.path.basename(t)]
    return c[0] if c else None
def shape(bm, spec):
    ok = 0
    for key, w in spec:
        p = tfind(key)
        if not p or not TS: print('TGT_MISS', key); continue
        try: TS.load_target(bm, p, weight=w, name=os.path.basename(p).replace('.target.gz', '')); ok += 1
        except Exception as e:
            try: TS.load_target(bm, p, w); ok += 1
            except Exception as e2: print('TGT_FAIL', key, str(e2)[:120])
    print('SHAPED', ok, 'of', len(spec))
# shared "South Indian" tendencies + per-character variation
BASE_IN = [('nose-flaring-incr', 0.35), ('nose-width1-incr', 0.3), ('mouth-lowerlip-volume-incr', 0.35), ('mouth-upperlip-volume-incr', 0.25), ('eyes-bags-out', 0.0)]
FACES = {
  'king':    [('chin-prominent-incr', 0.4), ('jaw-scale-horiz-incr', 0.3), ('nose-scale-vert-incr', 0.25), ('eyebrows-angle-up', 0.2), ('cheek-bones-incr', 0.3)],
  'mantri':  [('head-oval', 0.4), ('nose-hump-incr', 0.35), ('cheek-volume-decr', 0.35), ('chin-width-decr', 0.25), ('eyes-size-small', 0.15)],
  'soldier': [('head-square', 0.45), ('jaw-scale-horiz-incr', 0.45), ('neck-scale-horiz-incr', 0.3), ('nose-width2-incr', 0.3), ('eyebrows-trans-down', 0.25)],
  'woman':   [('head-oval', 0.35), ('eyes-scale-horiz-incr', 0.25), ('nose-scale-horiz-decr', 0.25), ('mouth-scale-horiz-decr', 0.15), ('chin-width-decr', 0.3)],
  'oldman':  [('cheek-volume-decr', 0.6), ('chin-cleft', 0.0), ('nose-scale-vert-incr', 0.35), ('eyes-bags-out', 0.5), ('neck-scale-horiz-decr', 0.4)],
}

# ---------------- particle hair
def hair_mat(name, melanin, redness=0.2, rough=0.35):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']
    for n in list(nt.nodes):
        if n != out: nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = melanin; h.inputs['Melanin Redness'].default_value = redness; h.inputs['Roughness'].default_value = rough
    try: h.inputs['Random Color'].default_value = 0.15
    except Exception: pass
    nt.links.new(h.outputs[0], out.inputs['Surface']); return m
def vgroup(bm, name, pred):
    M = bm.matrix_world; g = bm.vertex_groups.new(name=name); idx = [v.index for v in bm.data.vertices if pred(M @ v.co)]
    g.add(idx, 1.0, 'REPLACE'); print('VG', name, len(idx)); return g
def rest_head(bm):
    M = bm.matrix_world; vg = bm.vertex_groups['body'].index
    pts = [M @ v.co for v in bm.data.vertices if any(g.group == vg and g.weight > 0.5 for g in v.groups)]
    top = max(p.z for p in pts); hd = [p for p in pts if p.z > top - 0.12]
    return Vector((sum(p.x for p in hd) / len(hd), sum(p.y for p in hd) / len(hd), top))
def hair(bm, name, pred, mat, count, length, children=40, normal=0.05, back=0.0, down=0.0, clump=0.4, rough=0.02, root=0.6, tip=0.2, kink=0.0):
    g = vgroup(bm, name, pred)
    if not g or not len([1 for v in bm.data.vertices if any(x.group == g.index for x in v.groups)]): return
    bpy.context.view_layer.objects.active = bm
    mod = bm.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = mod.particle_system; st = ps.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.emit_from = 'FACE'
    st.normal_factor = normal; st.object_align_factor = (0.0, back, down)
    st.child_type = 'INTERPOLATED'; st.child_percent = 6; st.rendered_child_count = children; st.clump_factor = clump; st.roughness_1 = rough; st.roughness_endpoint = rough * 0.5
    st.root_radius = root; st.tip_radius = tip; st.radius_scale = 0.004; st.display_step = 4; st.render_step = 5
    if kink: st.kink = 'WAVE'; st.kink_amplitude = kink; st.kink_frequency = 3
    ps.vertex_group_density = name
    bpy.context.view_layer.update()
    try:   # measure a real strand in world space and correct for the human's object scale
        dg = bpy.context.evaluated_depsgraph_get(); ev = bm.evaluated_get(dg); pe = ev.particle_systems[mod.particle_system.name]; pt = pe.particles[0]
        L = (bm.matrix_world.to_3x3() @ (pt.hair_keys[-1].co - pt.hair_keys[0].co)).length
        if L > 1e-6: st.hair_length *= length / L
        print('HAIRLEN', name, round(L, 4), '->', round(st.hair_length, 4), 'scale', tuple(round(x, 3) for x in bm.matrix_world.to_scale()))
    except Exception as e: print('HAIRLEN_FAIL', name, e)
    bm.data.materials.append(mat); st.material = len(bm.data.materials)
    # keep the particle modifier before the armature so the hair follows the pose
    try:
        while bm.modifiers.find(name) > 0: bpy.ops.object.modifier_move_up({'object': bm}, modifier=name)
    except Exception:
        try: bm.modifiers.move(bm.modifiers.find(name), 0)
        except Exception: pass
BLACK = hair_mat('hair_black_s', 0.92, 0.25); GREY = hair_mat('hair_grey_s', 0.08, 0.05, 0.4); WHITE = hair_mat('hair_white_s', 0.02, 0.0, 0.45)
def moustache_hair(bm, mat, h, thick=1.0):
    hair(bm, 'mst', lambda p: (h.z - 0.165 < p.z < h.z - 0.138) and p.y < h.y - 0.06 and abs(p.x - h.x) < 0.04, mat, int(500 * thick), 0.016, 30, normal=0.4, down=-0.01, clump=0.5, root=0.8, tip=0.3)
def beard_hair(bm, mat, h, l=0.035):
    hair(bm, 'brd', lambda p: (h.z - 0.27 < p.z < h.z - 0.16) and p.y < h.y + 0.01 and not (abs(p.x - h.x) < 0.028 and h.z - 0.185 < p.z < h.z - 0.155 and p.y < h.y - 0.07), mat, 2500, l, 30, normal=0.5, down=-0.02, clump=0.3)
def scalp_hair(bm, mat, h, length=0.06, count=6000, back=0.04, down=-0.01, kink=0.0):
    hair(bm, 'scalp', lambda p: (p.z > h.z - 0.075 and not (p.y < h.y - 0.06 and p.z < h.z - 0.035)) or (p.y > h.y + 0.02 and p.z > h.z - 0.15), mat, count, length, 40, normal=0.12, back=back, down=down, clump=0.25, kink=kink)

# ---------------- materials (as v1)
WHITE_ROSE = brocade('kabayi_white', (0.93, 0.91, 0.85), scale=22, dot=0.12)
CAP = brocade('kullayi_brocade', (0.88, 0.8, 0.6), motif=(1.0, 0.75, 0.35), scale=40, dot=0.12, hem=0)
GOLD_PATKA = cloth('patka_gold3', (0.85, 0.6, 0.18), border=(0.55, 0.03, 0.06), bw=0.15, sheen=0.5, metal_border=False)
MW = cloth('mantri_dhoti', (0.92, 0.9, 0.84), bw=0.05); MU = cloth('mantri_utt', (0.9, 0.86, 0.72), mode='edge')
MT = turban_mat('mantri_turban2', (0.95, 0.93, 0.86), band=(0.98, 0.96, 0.9), bump=0.6); JN = cloth('janeu', (0.95, 0.94, 0.9), bw=0, metal_border=False)
SD_ = cloth('sold_dhoti', (0.85, 0.45, 0.08), border=(0.55, 0.05, 0.04), bw=0.06, metal_border=False); SU = cloth('sold_utt', (0.6, 0.06, 0.05), mode='edge', metal_border=False)
ST = turban_mat('sold_turban', (0.75, 0.1, 0.06), band=(0.95, 0.7, 0.2))
WS = cloth('woman_saree', (0.05, 0.3, 0.15), border=(0.85, 0.6, 0.18), bw=0.08, sheen=0.35); WP = cloth('woman_pallu', (0.05, 0.3, 0.15), border=(0.85, 0.6, 0.18), mode='edge', bw=0.07, sheen=0.35)
WB = cloth('woman_blouse', (0.55, 0.05, 0.08), bw=0, sheen=0.35, metal_border=False)
OD = cloth('old_dhoti', (0.9, 0.88, 0.8), bw=0.03, metal_border=False); OU = cloth('old_utt', (0.86, 0.82, 0.7), mode='edge', bw=0.03, metal_border=False)
def dhal(rig):
    e = bone_pos(rig, 'lowerarm01.L'); w = bone_pos(rig, 'wrist.L'); mid = (e + w) / 2
    o = merge(kit('shield_dhal', (mid.x + 0.05, mid.y - 0.1, mid.z - 1.0), 1.0)); attach([o], rig, 'lowerarm02.L'); return o
def spear(rig, s=1.0):
    w = bone_pos(rig, 'wrist.R'); o = merge(kit('spear_bhala', (w.x, w.y - 0.03, 0.0), s)); attach([o], rig, 'wrist.R'); return o
OLD_SKIN = [s for s in SKINS if 'old' in os.path.basename(s).lower() and 'female' not in os.path.basename(s).lower()]
print('OLD_SKIN', [os.path.basename(s) for s in OLD_SKIN])

CAST = {}
def build(name, fn):
    before = set(bpy.data.objects)
    try: fn(); print('CHAR', name, 'ok')
    except Exception: traceback.print_exc(limit=6); print('CHAR', name, 'FAIL')
    CAST[name] = [o for o in bpy.data.objects if o not in before]
X = {'king': -2.0, 'mantri': -1.0, 'soldier': 0.0, 'woman': 1.0, 'oldman': 2.0}
def king():
    bm, rig, P = person(X['king'], 0, 0, True, [('ind_jama_long', WHITE_ROSE), ('ind_patka', GOLD_PATKA)], muscle=0.6, weight=0.6, hair=False)
    shape(bm, BASE_IN + FACES['king']); tint_skin(bm, FAIR_M); add(SHIRT, bm, 'Clothes', WHITE_ROSE); add(G('ind_uttariya_diag'), bm, 'Clothes', brocade('flap_white', (0.95, 0.93, 0.87), scale=22, dot=0.12, hem=0))
    bpy.context.view_layer.update(); P = body_pts(bm); kullayi(P, rig, CAP); pearl_ropes(bm, rig, 2); earrings(P, rig); tilak(P, rig)
    h = rest_head(bm); moustache_hair(bm, BLACK, h, 1.3); hair(bm, 'side', lambda p: p.y > h.y - 0.02 and h.z - 0.17 < p.z < h.z - 0.07, BLACK, 2500, 0.09, 30, normal=0.1, down=-0.03, clump=0.3)
def mantri():
    bm, rig, P = person(X['mantri'], 0, 0, True, [('ind_dhoti', MW), ('ind_uttariya_diag', MU), ('ind_janeu', JN)], age=0.82, weight=0.5, hair=False, skin=(OLD_SKIN[0] if OLD_SKIN else None))
    shape(bm, BASE_IN + FACES['mantri']); tint_skin(bm, FAIR_M); turban2(P, rig, MT, 'pagdi', jewel=True, kalgi=False, pearls=False); tilak(P, rig, (0.9, 0.9, 0.85))
    h = rest_head(bm); moustache_hair(bm, GREY, h, 0.8)
def soldier():
    bm, rig, P = person(X['soldier'], 0, 0, True, [('ind_dhoti', SD_), ('ind_uttariya_diag', SU)], muscle=0.8, weight=0.55, hair=False)
    shape(bm, BASE_IN + FACES['soldier']); tint_skin(bm, FAIR_M); turban2(P, rig, ST, 'pagdi', jewel=False, kalgi=False, pearls=False); dhal(rig); spear(rig)
    h = rest_head(bm); moustache_hair(bm, BLACK, h, 1.4); beard_hair(bm, BLACK, h, 0.006)       # stubble
def woman():
    bm, rig, P = person(X['woman'], 0, 0, False, [('ind_sareeskirt', WS), ('toigo_camisole_top', WB), ('ind_pallu_full', WP)], age=0.45, hair=False)
    shape(bm, BASE_IN[:4] + FACES['woman']); tint_skin(bm, FAIR_F); necklace(bm, rig, layers=((0.06, 0.075, 28),)); earrings(P, rig); tilak(P, rig)
    h = rest_head(bm); scalp_hair(bm, BLACK, h, 0.1, 9000, back=0.06, down=-0.03)
    # low bun at the nape: a small hidden emitter covered in long wavy hair
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(h.x, h.y + 0.09, h.z - 0.13)); bun = bpy.context.object; bun.scale = (1.3, 0.8, 0.9)
    bun.data.materials.append(solid('bun_core', (0.02, 0.015, 0.012), 0.6)); attach([bun], rig, 'head')
    mod = bun.modifiers.new('bunhair', 'PARTICLE_SYSTEM'); st = mod.particle_system.settings; st.type = 'HAIR'; st.count = 2500; st.hair_length = 0.04; st.use_advanced_hair = True
    st.normal_factor = 0.3; bun.show_instancer_for_render = True; st.child_type = 'INTERPOLATED'; st.rendered_child_count = 30; st.clump_factor = 0.6; st.kink = 'CURL'; st.kink_amplitude = 0.01; st.radius_scale = 0.004
    bun.data.materials.append(BLACK); st.material = 2
def oldman():
    bm, rig, P = person(X['oldman'], 0, 0, True, [('ind_dhoti', OD), ('ind_uttariyam', OU), ('ind_janeu', JN)], age=1.0, weight=0.35, muscle=0.25, hair=False, skin=(OLD_SKIN[0] if OLD_SKIN else None))
    shape(bm, BASE_IN + FACES['oldman']); tint_skin(bm, FAIR_M); tilak(P, rig, (0.95, 0.95, 0.9))
    h = rest_head(bm)   # receding white hair at the back and sides, white beard and moustache
    hair(bm, 'scalp', lambda p: p.y > h.y - 0.01 and h.z - 0.16 < p.z < h.z - 0.02, WHITE, 4000, 0.05, 40, normal=0.15, back=0.03, down=-0.02, clump=0.2)
    moustache_hair(bm, WHITE, h, 1.0); beard_hair(bm, WHITE, h, 0.04)
for n, f in (('king', king), ('mantri', mantri), ('soldier', soldier), ('woman', woman), ('oldman', oldman)): build(n, f)
print('CAST', {k: len(v) for k, v in CAST.items()})

# ---------------- studio
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(solid('floor_s', (0.45, 0.38, 0.31), 0.35, tex='ground', tscale=0.3))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 3.5, 5), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(solid('wall_s', (0.42, 0.33, 0.26), 0.8, tex='plaster', tscale=0.5))
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.45, 0.4, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.3
for loc, e, sz, col in (((-2.2, -4.5, 3.2), 1300, 4, (1, 0.9, 0.78)), ((3.2, -2.6, 2.2), 380, 3, (0.82, 0.88, 1.0)), ((0.5, 2.6, 3.0), 900, 3, (1, 0.8, 0.6))):
    bpy.ops.object.light_add(type='AREA', location=loc); L = bpy.context.object; L.data.energy = e; L.data.size = sz; L.data.color = col
    k = L.constraints.new('TRACK_TO'); bpy.ops.object.empty_add(location=(0, 0, 1.4)); k.target = bpy.context.object; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SPP', 160)); s.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = dt; pr.get_devices(); devs = [d for d in pr.devices if d.type == dt]
        except Exception: devs = []
        if devs:
            for d in pr.devices: d.use = d.type == dt
            s.cycles.device = 'GPU'; print('GPU', dt, [d.name for d in devs]); break
except Exception as e: print('GPU setup failed', e)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EV', -0.3))
def head_of(name):
    rigs = [o for o in CAST.get(name, []) if o.type == 'ARMATURE']
    return bone_pos(rigs[0], 'head') if rigs else None
shots = [('sheet', (0, -7.4, 1.05), (0, 0, 0.95), 35, 1920, 1080)]
for n in X:
    h = head_of(n)
    if h: shots += [(f'face_{n}', (h.x + 0.36, h.y - 0.68, h.z + 0.1), (h.x, h.y, h.z + 0.06), 75, 1080, 1350)]
for name, loc, tgt, lens, rx, ry in shots:
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; bpy.ops.object.empty_add(location=tgt); e = bpy.context.object
    c = cam.constraints.new('TRACK_TO'); c.target = e; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; cam.data.lens = lens
    if name.startswith('face'): cam.data.dof.use_dof = True; cam.data.dof.focus_object = e; cam.data.dof.aperture_fstop = 2.8
    s.camera = cam; s.render.resolution_x, s.render.resolution_y = rx, ry; s.render.resolution_percentage = int(os.environ.get('PCT', 70))
    s.render.filepath = f'{OUT}/cast_{name}.jpg'; s.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True); print('RENDERED', name)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/cast6.blend')
print('CAST_DONE')
