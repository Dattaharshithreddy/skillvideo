"""Probe: load Z-Anatomy heart + body shell, render one EEVEE and one Cycles frame, report timings."""
import bpy, os, sys, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../follow-the-salt')
FBX = os.environ['ZA_FBX']
print('FBX files', len(glob.glob(FBX + '*.fbx')))
for f in sorted(glob.glob(FBX + '*.fbx'))[:200]: print('F', os.path.basename(f), os.path.getsize(f))
import anat
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
from mathutils import Vector
try:
    h = anat.load('heart', 0.5, Vector((0, 0, 1)))
    print('heart ok', h)
except Exception as e: print('heart fail', e)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -1.6, 1.0); cam.rotation_euler = (1.5708, 0, 0)
l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(l); l.data.energy = 3
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
for eng in ['BLENDER_EEVEE_NEXT', 'CYCLES']:
    try:
        sc.render.engine = eng
        if eng == 'CYCLES': sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
        else: sc.eevee.taa_render_samples = 32
        sc.render.filepath = f'/tmp/probe/{eng}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', eng, round(time.time() - t, 1), 's')
    except Exception as e: print('RENDERFAIL', eng, e)
