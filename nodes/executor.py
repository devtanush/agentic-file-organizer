from pathlib import Path
from datetime import datetime
import shutil
import json

def execute(state):
    base = Path(state["base_path"])
    manifest = []

    for folder in state["plan"]["create-folders"]:
        (base / folder).mkdir(parents=True, exist_ok=True)

    for src, dst in state["plan"]["move-files"].items():
        src_path = base / src
        dst_path = base / dst
        dst_path.parent.mkdir(parents=True, exist_ok=True)

        if not src_path.exists():
            state["log"].append(f"SKIP (not found): {src}")
            continue

        if dst_path.exists():
            state["log"].append(f"SKIP (conflict): {dst}")
            continue

        try:
            if not state["dry_run"]:
                shutil.move(str(src_path), str(dst_path))
                manifest.append({"from": dst, "to": src})
            state["log"].append(f"MOVE: {src} → {dst}")
        except Exception as e:
            state["log"].append(f"ERROR: {src} — {e}")

    if not state["dry_run"] and manifest:
        _save_manifest(base, manifest)
        state["last_manifest"] = manifest

    state["status"] = "done"
    return state


def _save_manifest(base: Path, manifest: list):
    manifest_dir = base / ".organizer"
    manifest_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    manifest_path = manifest_dir / f"manifest_{timestamp}.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)