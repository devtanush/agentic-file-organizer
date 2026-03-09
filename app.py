import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import keyboard
import pystray
from PIL import Image, ImageDraw
from agent_state import state as base_state
from nodes.list_directory import list_directory_node
from nodes.organizer import organize
from nodes.executor import execute
from nodes.undo import undo
import copy
from pathlib import Path

HOTKEY = "ctrl+shift+o"


def pick_and_organize():
    root = tk.Tk()
    root.withdraw()
    root.lift()
    root.focus_force()

    folder = filedialog.askdirectory(title="Select folder to organize")

    if not folder:
        root.destroy()
        return

    confirmed = messagebox.askyesno(
        "Organize Folder",
        f"Organize this folder?\n\n{folder}"
    )

    root.destroy()

    if not confirmed:
        return

    threading.Thread(target=_run_pipeline, args=(folder,), daemon=True).start()


def pick_and_undo():
    root = tk.Tk()
    root.withdraw()
    root.lift()
    root.focus_force()

    folder = filedialog.askdirectory(title="Select folder to undo")

    if not folder:
        root.destroy()
        return

    manifest_dir = Path(folder) / ".organizer"
    manifests = sorted(manifest_dir.glob("manifest_*.json")) if manifest_dir.exists() else []

    if not manifests:
        messagebox.showwarning("No History", f"No organization history found for:\n\n{folder}")
        root.destroy()
        return

    latest = manifests[-1].stem.replace("manifest_", "")
    formatted = f"{latest[6:8]}/{latest[4:6]}/{latest[0:4]} {latest[9:11]}:{latest[11:13]}:{latest[13:15]}"

    confirmed = messagebox.askyesno(
        "Undo Organization",
        f"Undo the organization from {formatted}?\n\n{folder}\n\n{len(manifests)} session(s) available."
    )

    root.destroy()

    if not confirmed:
        return

    threading.Thread(target=_run_undo, args=(folder,), daemon=True).start()


def _run_pipeline(folder):
    state = copy.deepcopy(base_state)
    state["base_path"] = folder
    state["dry_run"] = False

    state = list_directory_node(state)
    state = organize(state)

    if state["status"] == "error":
        _show_message("Error", state["error"])
        return

    state = execute(state)

    moved = len([l for l in state["log"] if l.startswith("MOVE")])
    skipped = len([l for l in state["log"] if l.startswith("SKIP")])
    _show_message("Done", f"Organization complete!\n\n✓ Moved:   {moved}\n⚠ Skipped: {skipped}")


def _run_undo(folder):
    state = copy.deepcopy(base_state)
    state["base_path"] = folder

    state = undo(state)

    if state["status"] == "error":
        _show_message("Error", state["error"])
    else:
        _show_message("Undo Complete", f"Successfully restored:\n\n{folder}")


def _show_message(title, message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(title, message)
    root.destroy()


def _create_tray_icon():
    img = Image.new("RGB", (64, 64), color=(30, 30, 30))
    draw = ImageDraw.Draw(img)
    draw.rectangle([16, 20, 48, 50], outline="white", width=3)
    draw.line([24, 32, 40, 32], fill="white", width=2)
    draw.line([24, 40, 40, 40], fill="white", width=2)

    menu = pystray.Menu(
        pystray.MenuItem("Organize Folder", lambda icon, item: pick_and_organize()),
        pystray.MenuItem("Undo Last Organization", lambda icon, item: pick_and_undo()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", lambda icon, item: icon.stop())
    )

    icon = pystray.Icon("File Organizer", img, "File Organizer", menu)
    return icon


def main():
    keyboard.add_hotkey(HOTKEY, pick_and_organize)
    print(f"[File Organizer] Running. Press {HOTKEY} to organize.")

    icon = _create_tray_icon()
    icon.run()


if __name__ == "__main__":
    main()