from nodes.list_directory import list_directory_node
from nodes.organizer import organize
from nodes.executor import execute
from nodes.confirm import confirm
from nodes.undo import undo
from agent_state import state
import sys

if len(sys.argv) > 1 and sys.argv[1] == "undo":
    state["base_path"] = "D:/Media/Videos/Test"
    undo(state)

else:
    state["base_path"] = "D:/Media/Videos/Test"
    state = list_directory_node(state)
    state = organize(state)

    if state["status"] == "error":
        print(f"Aborting: {state['error']}")

    else:
        state = confirm(state)

        if state["status"] == "confirmed":
            state = execute(state)

            print("\n[Log]")
            for entry in state["log"]:
                print(f"  {entry}")

        elif state["status"] == "cancelled":
            pass