
import sys
import os

# Add Core to Path
CORE_PATH = os.path.dirname(os.path.abspath(__file__))
if CORE_PATH not in sys.path:
    sys.path.append(CORE_PATH)

# Import the Sovereign Brain from the new Core
try:
    from brain import brain
except ImportError as e:
    print(f"CRITICAL ERROR: Could not load Sovereign Core from {CORE_PATH}")
    print(f"Details: {e}")
    sys.exit(1)

# Backwards Compatibility aliases if needed by server.py
# server.py imports 'jarvis' and expects 'brain' attribute
# This file IS 'jarvis' module when imported.
# So 'brain' is already here.

def list_active_agents():
    # Try reading from state.json for active roles
    from config import config
    state_file = str(config.MEMORY_DIR / "state.json")
    import json
    try:
        if os.path.exists(state_file):
            with open(state_file, "r") as f:
                state = json.load(f)
            active = state.get("active_agents", [])
            if active:
                return active
    except:
        pass

    # Fallback to file list
    from config import config
    agents_dir = str(config.AGENTS_DIR)
    if os.path.exists(agents_dir):
        return os.listdir(agents_dir)
    return []

if __name__ == "__main__":
    print("Sovereign Bridge Active.")
