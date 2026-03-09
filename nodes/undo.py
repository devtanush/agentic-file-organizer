from pathlib import Path
import shutil
import json

def undo(state, manifest_path: str = None):
    base = Path(state["base_path"])

    if manifest_path:
        path = Path(manifest_path)
    else:
        manifest_dir = base / ".organizer"
        manifests = sorted(manifest_dir.glob("manifest_*.json"))

        if not manifests:
            print("No manifests found. Nothing to undo.")
            state["status"] = "error"
            state["error"] = "No manifest found for undo."
            return state

        path = manifests[-1]

    with open(path) as f:
        manifest = json.load(f)

    print(f"[Undo] Reversing {len(manifest)} moves from {path.name}")

    for entry in reversed(manifest):
        src_path = base / entry["from"]
        dst_path = base / entry["to"]

        if not src_path.exists():
            print(f"  SKIP (not found): {entry['from']}")
            continue

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src_path), str(dst_path))
        print(f"  RESTORED: {entry['from']} → {entry['to']}")

    _cleanup_empty_dirs(base)

    path.unlink()
    print(f"[Undo complete] Manifest {path.name} deleted.")

    state["status"] = "undone"
    return state


def _cleanup_empty_dirs(base: Path):
    for folder in sorted(base.rglob("*"), reverse=True):
        if folder.is_dir() and folder.name != ".organizer":
            if not any(folder.iterdir()):
                folder.rmdir()