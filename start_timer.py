import sys, os, time, importlib.util
core, tag = sys.argv[1], sys.argv[2]
t0 = time.time()
work = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zeit_" + tag); os.makedirs(work, exist_ok=True)
sys.argv = [os.path.join(work, "StudioControlApp_Start.py")]
spec = importlib.util.spec_from_file_location("sca", core)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.lic_gate_start = lambda: True
print("IMPORT %.3f" % (time.time()-t0)); app = m.StudioApp(); print("CTOR %.3f" % (time.time()-t0))
def check():
    try:
        vis = app.winfo_viewable()
    except Exception:
        vis = 0
    if vis:
        app.update_idletasks()
        print("ZEIT %.3f" % (time.time() - t0)); sys.stdout.flush()
        def fin():
            if getattr(app, "_pending", None):
                app.after(10, fin); return
            app.update_idletasks()
            print("ALLE %.3f" % (time.time() - t0)); sys.stdout.flush(); app.after(300, app.destroy)
        fin()
    else:
        app.after(10, check)
app.after(10, check)
app.mainloop()
