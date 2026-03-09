from pathlib import Path

def confirm(state):
    plan = state["plan"]
    moves = plan["move-files"]
    folders = plan["create-folders"]

    print("\n" + "="*60)
    print("📁 ORGANIZATION PLAN")
    print("="*60)

    print(f"\n[Folders to create: {len(folders)}]")
    for folder in sorted(folders):
        print(f"  + {folder}")

    print(f"\n[Files to move: {len(moves)}]")
    grouped = {}
    for src, dst in moves.items():
        folder = str(Path(dst).parent)
        grouped.setdefault(folder, []).append((src, dst))

    for folder in sorted(grouped):
        print(f"\n  {folder}/")
        for src, dst in grouped[folder]:
            print(f"    {src}")
            print(f"      → {Path(dst).name}")

    skipped = [log for log in state["log"] if log.startswith("SKIP")]
    if skipped:
        print(f"\n[Skipped: {len(skipped)}]")
        for entry in skipped:
            print(f"  ⚠ {entry}")

    print("\n" + "="*60)
    print(f"  {len(moves)} files will be moved into {len(folders)} folders.")
    print("="*60)

    while True:
        choice = input("\nProceed? [y]es / [n]o / [d]etail : ").strip().lower()

        if choice == "y":
            state["dry_run"] = False
            state["status"] = "confirmed"
            print("\n[Confirmed] Executing plan...\n")
            return state

        elif choice == "n":
            state["status"] = "cancelled"
            print("\n[Cancelled] No files were moved.")
            return state

        elif choice == "d":
            print("\n[Full move list]")
            for src, dst in moves.items():
                print(f"  {src} → {dst}")

        else:
            print("  Please enter y, n, or d.")