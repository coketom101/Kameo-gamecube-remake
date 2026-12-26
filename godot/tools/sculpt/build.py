"""Build sculpted characters: python3 godot/tools/sculpt/build.py fenna stonehorn emberclaw tidefin
A script in this folder's models/ wins over the shared one in tools/blender/models/."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sculpt  # noqa: E402

for name in sys.argv[1:]:
    paths = [os.path.join(HERE, "models", name + ".py"), os.path.join(sculpt.ROOT, "tools", "blender", "models", name + ".py")]
    path = next(p for p in paths if os.path.exists(p))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = os.path.join(sculpt.ROOT, "godot", "assets", "models", name + ".glb")
    mod.build().build(out, None)
