"""Build one or more models: blender --background --python tools/blender/build.py -- fenna stonehorn
(or `python tools/blender/build.py fenna` with the bpy module). `all` builds every script in models/.
Outputs: assets/models/<name>.glb (loaded by the game) and art/blender/<name>.blend (to edit)."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    names = args or ["all"]
    if names == ["all"]:
        names = sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "models")) if f.endswith(".py") and not f.startswith("_"))
    os.makedirs(os.path.join(ROOT, "assets", "models"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "art", "blender"), exist_ok=True)
    for name in names:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "models", name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        model = mod.build()
        model.build(os.path.join(ROOT, "assets", "models", name + ".glb"), os.path.join(ROOT, "art", "blender", name + ".blend"))


main()
