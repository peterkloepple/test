# PA CAD - Pruefung Setup mit Produkt-Key (Windows-Test). Autor: T. Pfeiffer
import sys, importlib.util
path, want = sys.argv[1], sys.argv[2]
try:
    spec = importlib.util.spec_from_file_location("k", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    got = "".join(m.KEY_PARTS[i - 1] for i in m.KEY_ORDER)
    print(("OK  " if got == want else "FEHLER  ") + "%s: Key %s... armed=%s" % (path, got[:20], m.armed()))
except Exception as e:
    print("FEHLER  %s: %s" % (path, e))
