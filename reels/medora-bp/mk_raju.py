"""Install the MakeHuman asset pack into MPFB, then run raju_make.py (writes RAJU_OUT)."""
import bpy, sys, os, importlib, glob
mods = [m for m in sys.modules if m.endswith('mpfb')]
print('MPFB modules', [m for m in sys.modules if 'mpfb' in m][:5])
for z in glob.glob('/tmp/packs/*.zip'):
    try: bpy.ops.mpfb.load_library_pack(filepath=z); print('PACK OK', z)
    except Exception as e: print('PACKFAIL', z, e)
