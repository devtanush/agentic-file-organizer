from pathlib import Path

def list_directory_node(state):
    base_path = Path(state["base_path"])
    
    files = [
        str(f.relative_to(base_path))
        for f in base_path.rglob("*")
        if f.is_file()
    ]
    
    state["files"] = files
    return state