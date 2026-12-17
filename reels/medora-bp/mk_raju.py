"""Install the MakeHuman asset pack into MPFB's user data folder."""
import bpy, sys, os, importlib, glob, zipfile
ls = importlib.import_module(next(m for m in sys.modules if m.endswith('mpfb.services.locationservice')))
L = ls.LocationService
ud = L.get_user_data()
print('USERDATA', ud)
for z in glob.glob('/tmp/packs/*.zip'):
    with zipfile.ZipFile(z) as f:
        names = f.namelist(); print('PACK top', sorted({n.split('/')[0] for n in names})[:10])
        f.extractall(ud)
for d in sorted(os.listdir(ud)): print('UD', d, len(os.listdir(os.path.join(ud, d))) if os.path.isdir(os.path.join(ud, d)) else '')
