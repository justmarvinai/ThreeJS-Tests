"""Build assets: python forge/build.py <id> [<id> ...] [--sheet] [--draft]

--sheet [rest|clips]  also render .forge/<id>/<rest|clips>.png (Cycles contact sheet)
--audit  report clips that sink into the ground (always printed with --sheet)
--draft  skip AO and GLB export; use with --sheet while modelling
"""
import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "forge"))

from kit.export import forge  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--sheet", nargs="?", const="rest", choices=["rest", "clips"])
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--audit", action="store_true")
    a = ap.parse_args()
    for aid in a.ids:
        folder = ROOT / "library" / "assets" / aid
        spec = importlib.util.spec_from_file_location(f"asset_{aid.replace('-', '_')}", folder / "build.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        d = mod.build()
        forge(folder, d["meshes"], d["rig"], d.get("clips", []), d.get("springs", ()),
              sheet=a.sheet, draft=a.draft, check=a.audit, sheet_poses=d.get("clip_sheet" if a.sheet == "clips" else "sheet", ()), **d.get("options", {}))


main()
