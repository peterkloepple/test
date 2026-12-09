import sys, os, importlib.util
dst, data, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [os.path.join(dst, "StudioControlApp_Start.py")]
os.environ["SC_LAUNCHER"] = "1.0.0"
os.environ["SC_APPDIR"] = data
spec = importlib.util.spec_from_file_location("sca", os.path.join(dst, "StudioControlApp_core.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.VERSION = "1.18.1"
r = m.install_scupdate(os.path.join(out, "x.scupdate"))
print("eingespielt", r.get("version"), sorted(os.listdir(os.path.join(data, "versionen", "1.19.0"))))
print("Handbuch gefunden", m.find_doc(m.HANDBOOK_FILE) is not None, "Lizenz gefunden", m.find_doc(m.EULA_FILE) is not None)
