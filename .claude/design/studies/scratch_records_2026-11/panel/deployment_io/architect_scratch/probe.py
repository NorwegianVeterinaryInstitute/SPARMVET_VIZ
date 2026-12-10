import os, sys
sys.path.insert(0, "/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/SPARMVET_VIZ")
from pathlib import Path
from app.modules.session_manager import SessionManager
ro = Path(__file__).parent / "ro"
print("W_OK", os.access(ro, os.W_OK))
try:
    SessionManager(ro / "user")   # user_data absent under a read-only parent
except Exception as e:
    print("SessionManager on absent user_data under read-only parent:", type(e).__name__, str(e)[:90])
