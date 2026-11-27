import importlib.util, pathlib, sys, traceback
here = pathlib.Path(__file__).parent
fails = 0; total = 0
for f in sorted(here.glob("test_*.py")):
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    for name in sorted(dir(mod)):
        if name.startswith("test_"):
            total += 1
            try:
                getattr(mod, name)(); print("PASS", name)
            except Exception:
                fails += 1; traceback.print_exc()
print(f"{total-fails}/{total} passed")
sys.exit(1 if fails else 0)
